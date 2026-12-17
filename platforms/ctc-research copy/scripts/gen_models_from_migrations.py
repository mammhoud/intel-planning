#!/usr/bin/env python3
"""Reconstruct Django model source files from an app's migrations.

This checkout is missing many model modules; the committed migrations are the
only remaining source of truth for their schema. This script parses the
migration files with the ``ast`` module (no Django import required), replays
CreateModel/AlterModelField/AddField/... as state, and emits one Python file
per requested model with the field expressions unparsed verbatim from the
migration source (so StreamField block definitions survive unchanged).

Usage:
    python scripts/gen_models_from_migrations.py <app_dir> --map "Model=file.py,..." \
        [--out <models_dir>] [--only Model,Model] [--no-imports]

The ``--map`` argument decides which file each reconstructed model lands in
(e.g. "Course=course.py,Lesson=specification.py"). Models not listed are
skipped unless ``--all`` is given (then they go to <model_name_snake>.py).
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path


def _const(node):
    if isinstance(node, ast.Constant):
        return node.value
    return None


def _kw(op: ast.Call, name: str):
    for kw in op.keywords:
        if kw.arg == name:
            return kw.value
    return None


def _dict_src(node: ast.Dict | None) -> str | None:
    if node is None:
        return None
    return ast.unparse(node)


class ModelState:
    def __init__(self, name, fields, options, bases, managers):
        self.name = name
        self.fields = fields  # OrderedDict-like list of (name, src)
        self.options = options or {}
        self.bases = bases or ["models.Model"]
        self.managers = managers or []


class MigrationParser:
    def __init__(self, migration_files: list[Path]):
        self.migration_files = migration_files
        self.models: dict[str, ModelState] = {}
        self.imports: list[str] = []

    # ── import collection ────────────────────────────────────────────
    def _collect_imports(self, tree: ast.Module):
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                src = ast.unparse(node)
                if src not in self.imports:
                    self.imports.append(src)

    # ── operation replay ─────────────────────────────────────────────
    def _apply_op(self, op: ast.Call):
        fname = ast.unparse(op.func)  # e.g. migrations.CreateModel

        if fname.endswith("CreateModel"):
            name = _const(_kw(op, "name"))
            fields_node = _kw(op, "fields")
            fields = []
            if fields_node is not None:
                for elt in fields_node.elts:
                    if isinstance(elt, ast.Tuple) and len(elt.elts) == 2:
                        fields.append((_const(elt.elts[0]), ast.unparse(elt.elts[1])))
            options_node = _kw(op, "options")
            options = {}
            if isinstance(options_node, ast.Dict):
                for k, v in zip(options_node.keys, options_node.values):
                    key = _const(k)
                    if key is not None:
                        options[key] = ast.unparse(v)
            bases_node = _kw(op, "bases")
            bases = []
            if isinstance(bases_node, ast.Tuple) and bases_node.elts:
                for b in bases_node.elts:
                    src = ast.unparse(b)
                    if src.startswith("'") or src.startswith('"'):
                        # string reference to another model (e.g. 'wagtailcore.page')
                        ref = src.strip("'\"")
                        if ref == "wagtailcore.page":
                            src = "wagtail.models.Page"
                            if "import wagtail.models" not in self.imports:
                                self.imports.append("import wagtail.models")
                        else:
                            src = "models.Model"
                    bases.append(src)
            else:
                bases = ["models.Model"]
            for base in bases:
                if "." in base and not base.startswith("models."):
                    stmt = f"import {base.rsplit('.', 1)[0]}"
                    if stmt not in self.imports:
                        self.imports.append(stmt)
            managers_node = _kw(op, "managers")
            managers = []
            if isinstance(managers_node, ast.List):
                for elt in managers_node.elts:
                    if isinstance(elt, ast.Tuple) and len(elt.elts) == 2:
                        managers.append((_const(elt.elts[0]), ast.unparse(elt.elts[1])))
            self.models[name] = ModelState(name, fields, options, bases, managers)

        elif fname.endswith("AlterModelField"):
            model = _const(_kw(op, "model_name"))
            field = _const(_kw(op, "name"))
            value = _kw(op, "field")
            st = self.models.get(model)
            if st and value is not None:
                st.fields = [(n, ast.unparse(value) if n == field else s) for n, s in st.fields]

        elif fname.endswith("AddField"):
            model = _const(_kw(op, "model_name"))
            field = _const(_kw(op, "name"))
            value = _kw(op, "field")
            st = self.models.get(model)
            if st and value is not None:
                st.fields = [(n, s) for n, s in st.fields if n != field]
                st.fields.append((field, ast.unparse(value)))

        elif fname.endswith("RemoveField"):
            model = _const(_kw(op, "model_name"))
            field = _const(_kw(op, "name"))
            st = self.models.get(model)
            if st:
                st.fields = [(n, s) for n, s in st.fields if n != field]

        elif fname.endswith("RenameField"):
            model = _const(_kw(op, "model_name"))
            old = _const(_kw(op, "old_name"))
            new = _const(_kw(op, "new_name"))
            st = self.models.get(model)
            if st:
                st.fields = [(new if n == old else n, s) for n, s in st.fields]

        elif fname.endswith("RenameModel"):
            old = _const(_kw(op, "old_name"))
            new = _const(_kw(op, "new_name"))
            if old in self.models:
                st = self.models.pop(old)
                st.name = new
                self.models[new] = st

        elif fname.endswith("AlterModelOptions"):
            name = _const(_kw(op, "name"))
            options_node = _kw(op, "options")
            st = self.models.get(name)
            if st and isinstance(options_node, ast.Dict):
                for k, v in zip(options_node.keys, options_node.values):
                    key = _const(k)
                    if key is not None:
                        st.options[key] = ast.unparse(v)

        elif fname.endswith("DeleteModel"):
            name = _const(_kw(op, "name"))
            self.models.pop(name, None)

        elif fname.endswith("SeparateDatabaseAndState"):
            state_ops = _kw(op, "state_operations")
            if isinstance(state_ops, ast.List):
                for sub in state_ops.elts:
                    if isinstance(sub, ast.Call):
                        self._apply_op(sub)

        elif fname.endswith("AlterModelManagers"):
            model = _const(_kw(op, "name"))
            managers_node = _kw(op, "managers")
            st = self.models.get(model)
            if st and isinstance(managers_node, ast.List):
                managers = []
                for elt in managers_node.elts:
                    if isinstance(elt, ast.Tuple) and len(elt.elts) == 2:
                        managers.append((_const(elt.elts[0]), ast.unparse(elt.elts[1])))
                st.managers = managers

        # AddIndex/AddConstraint/RunPython/... don't change model source.

    def parse(self):
        for path in self.migration_files:
            tree = ast.parse(path.read_text())
            self._collect_imports(tree)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and ast.unparse(node.func).endswith("SeparateDatabaseAndState"):
                    pass  # handled via operations walk below
            # find the operations list on the Migration class
            for node in tree.body:
                if isinstance(node, ast.ClassDef) and node.name == "Migration":
                    for stmt in node.body:
                        if isinstance(stmt, ast.Assign):
                            targets = [ast.unparse(t) for t in stmt.targets]
                            if "operations" in targets and isinstance(stmt.value, ast.List):
                                for op in stmt.value.elts:
                                    if isinstance(op, ast.Call):
                                        self._apply_op(op)
        return self.models


# ── code emission ────────────────────────────────────────────────────
def _normalize_import(imp: str) -> str | None:
    """Drop migration-only imports; keep model-relevant ones."""
    if imp == "from django.db import migrations":
        return None
    if imp == "from django.db import migrations, models":
        return "from django.db import models"
    if imp.startswith("import migrations"):
        return None
    return imp


def emit(models: dict[str, ModelState], names: list[str], imports: list[str], module_doc: str) -> str:
    out: list[str] = [module_doc.strip(), ""]

    seen: set[str] = set()
    for imp in imports:
        imp = _normalize_import(imp)
        if imp is None or imp in seen:
            continue
        seen.add(imp)
        out.append(imp)
    out.append("")

    for name in names:
        st = models[name]
        bases = ", ".join(st.bases)
        out.append(f"class {name}({bases}):")
        if st.fields:
            for fname, fsrc in st.fields:
                out.append(f"    {fname} = {fsrc}")
        else:
            out.append("    pass")
        for mname, msrc in st.managers:
            out.append(f"    {mname} = {msrc}")
        meta_keys = dict(st.options)
        if meta_keys:
            out.append("")
            out.append("    class Meta:")
            for k, v in meta_keys.items():
                out.append(f"        {k} = {v}")
        out.append("")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def snake(name: str) -> str:
    out = []
    for i, ch in enumerate(name):
        if ch.isupper() and i and not name[i - 1].isupper():
            out.append("_")
        out.append(ch.lower())
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("app_dir")
    ap.add_argument("--migrations", default="migrations")
    ap.add_argument("--out", default=None, help="output models dir (default: <app_dir>/models)")
    ap.add_argument("--map", default="", dest="mapping", help="Model=file.py,...")
    ap.add_argument("--only", default="", help="comma list of models to emit")
    ap.add_argument("--all", action="store_true", dest="emit_all")
    ap.add_argument("--doc", default='"""Reconstructed from migrations — original source missing from checkout."""')
    args = ap.parse_args()

    app_dir = Path(args.app_dir)
    mig_dir = app_dir / args.migrations
    mig_files = sorted(p for p in mig_dir.glob("*.py") if p.name != "__init__.py")
    if not mig_files:
        print(f"no migrations in {mig_dir}", file=sys.stderr)
        return 1

    parser = MigrationParser(mig_files)
    models = parser.parse()

    mapping: dict[str, str] = {}
    for part in filter(None, args.mapping.split(",")):
        model, _, fname = part.partition("=")
        mapping[model.strip()] = fname.strip()

    only = [m.strip() for m in args.only.split(",") if m.strip()]
    if only:
        targets = {m: mapping.get(m, snake(m) + ".py") for m in only}
    elif args.emit_all:
        targets = {m: mapping.get(m, snake(m) + ".py") for m in models}
    else:
        targets = mapping

    out_dir = args.out and Path(args.out) or (app_dir / "models")

    by_file: dict[str, list[str]] = {}
    for model, fname in targets.items():
        if model not in models:
            print(f"!! model {model} not found in migrations — skipped", file=sys.stderr)
            continue
        by_file.setdefault(fname, []).append(model)

    for fname, names in sorted(by_file.items()):
        dest = out_dir / fname
        dest.parent.mkdir(parents=True, exist_ok=True)
        code = emit(models, names, parser.imports, args.doc)
        dest.write_text(code)
        print(f"wrote {dest}  ({', '.join(names)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
