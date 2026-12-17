#!/usr/bin/env python3
"""Discover the planning landscape of a project at runtime (no hardcoded paths).

Usage:
  discover.py [--root DIR] [--config FILE] [--json]
              [--area backend|frontend|testing|data|release|design|planning]
              [--tags PL-030,PL-031] [--edition solo|main|cloud]

Reports: docs root, categories (from `category:` frontmatter), tags in use and
reserved, ALL nested AGENTS.md/CLAUDE.md, .opencode agents (ID = path under
agents/ without .md), opencode.json(c) keys, skills, verification commands, and
the graphify state. With --area/--tags it also scores where a new doc belongs.
"""
import argparse, json, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from _common import *

def agents(root):
    out = []
    base = root / ".opencode" / "agents"
    if base.is_dir():
        for f in sorted(base.rglob("*.md")):
            fm = frontmatter(f)
            text = f.read_text(encoding="utf-8", errors="replace")
            edit = None
            for line in text.splitlines():
                s = line.strip()
                if s.startswith("edit:"):
                    edit = s.split(":", 1)[1].strip(); break
            out.append({"id": str(f.relative_to(base).with_suffix("")).replace("\\", "/"),
                        "path": str(f.relative_to(root)), "mode": fm.get("mode"),
                        "edit_permission": edit})
    return out

def instruction_files(root):
    names = {"AGENTS.md", "CLAUDE.md"}
    return sorted(str(p.relative_to(root)) for p in walk(root, names=names))

def opencode_config(root):
    for name in ("opencode.jsonc", "opencode.json"):
        p = root / name
        if p.is_file():
            try:
                data = json.loads(strip_jsonc(p.read_text(encoding="utf-8")))
            except json.JSONDecodeError as e:
                return {"path": name, "error": f"unparseable: {e}"}
            keys = ["agent", "agents", "skills", "instructions", "default_agent", "permission", "mcp"]
            return {"path": name, **{k: data[k] for k in keys if k in data}}
    return None

def verify_commands(root):
    cmds = []
    pj = root / "package.json"
    if pj.is_file():
        try:
            scripts = json.loads(pj.read_text()).get("scripts", {})
        except json.JSONDecodeError:
            scripts = {}
        pm = "pnpm" if (root / "pnpm-lock.yaml").exists() else "yarn" if (root / "yarn.lock").exists() else "npm"
        for s in ("test", "lint", "typecheck", "build"):
            if s in scripts:
                cmds.append(f"{pm} {'test' if s == 'test' else 'run ' + s}")
    if (root / "Cargo.toml").exists(): cmds.append("cargo test")
    if (root / "pyproject.toml").exists() or (root / "pytest.ini").exists(): cmds.append("pytest")
    if (root / "go.mod").exists(): cmds.append("go test ./...")
    return cmds

def categories(root, cfg):
    docs = root / cfg["docs_root"]
    cats, dirs = {}, {}
    if not docs.is_dir():
        return cats, dirs
    excl = [e.rstrip("*") for e in cfg["plan_exclude_dirs"]]
    for f in walk(docs, suffixes=(".md",)):
        rel = f.relative_to(docs)
        if rel.parts and any(rel.parts[0].startswith(e) for e in excl):
            continue
        fm = frontmatter(f)
        d = str(f.parent.relative_to(root))
        entry = dirs.setdefault(d, {"files": 0, "categories": {}})
        entry["files"] += 1
        cat = fm.get("category")
        if cat:
            entry["categories"][cat] = entry["categories"].get(cat, 0) + 1
            cats.setdefault(cat, set()).add(d)
    return {k: sorted(v) for k, v in cats.items()}, dirs

def place(dirs, tags_index, area, tags, edition, root):
    """Score candidate directories: tag matches*3 + category match*2 + edition/name match*1."""
    scored = []
    for d, info in dirs.items():
        score, why = 0, []
        hits = sum(1 for t in (tags or []) for f in tags_index.get(t, []) if str(Path(f).parent.relative_to(root)) == d)
        if hits: score += 3 * hits; why.append(f"{hits} tag match(es)")
        if area and info["categories"].get(area): score += 2; why.append(f"category:{area}")
        name = Path(d).name.lower()
        if area and area in name: score += 1; why.append("dir name matches area")
        if edition and edition in name: score += 1; why.append("dir name matches edition")
        if score: scored.append({"dir": d, "score": score, "why": why})
    return sorted(scored, key=lambda x: -x["score"])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root"); ap.add_argument("--config"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--area"); ap.add_argument("--tags", default=""); ap.add_argument("--edition")
    a = ap.parse_args()
    root = project_root(a.root)
    cfg = load_config(root, a.config)
    docs = root / cfg["docs_root"]
    tags_index = collect_tags(docs) if docs.is_dir() else {}
    cats, dirs = categories(root, cfg)
    nums = [int(t.split("-")[1]) for t in tags_index]
    rep = {
        "root": str(root), "config": cfg.get("_config_path", "(defaults)"),
        "docs_root": cfg["docs_root"], "docs_root_exists": docs.is_dir(),
        "spec_root": f"{cfg['docs_root']}/{cfg['specs_dir']}",
        "categories": cats, "directories": dirs,
        "tags_in_use": len(tags_index), "highest_tag": f"PL-{max(nums):03d}" if nums else None,
        "reserved_tags": cfg["reserved_tags"],
        "instruction_files": instruction_files(root),
        "agents": agents(root), "opencode_config": opencode_config(root),
        "skills": sorted(str(p.parent.relative_to(root)) for p in walk(root / ".opencode", names={"SKILL.md"})) if (root / ".opencode").is_dir() else [],
        "verify_commands": verify_commands(root),
        "graphify": {"cli": bool(shutil.which("graphify")), "graph": (root / "graphify-out" / "graph.json").is_file()},
    }
    if a.area or a.tags or a.edition:
        tl = [t.strip() for t in a.tags.split(",") if t.strip()]
        rep["placement"] = place(dirs, tags_index, a.area, tl, a.edition, root) or "no match: create <feature-slug>.md in closest category dir"
    if a.json:
        print(json.dumps(rep, indent=2)); return
    print(f"root          {rep['root']}\nconfig        {rep['config']}\ndocs_root     {rep['docs_root']} (exists={rep['docs_root_exists']})")
    print(f"tags          {rep['tags_in_use']} in use, highest {rep['highest_tag']}; reserved: {', '.join(cfg['reserved_tags']) or 'none'}")
    print("categories    " + ("; ".join(f"{k}: {', '.join(v)}" for k, v in cats.items()) or "none found (add `category:` frontmatter)"))
    print(f"instructions  {len(rep['instruction_files'])} file(s)"); [print("  -", f) for f in rep["instruction_files"]]
    print(f"agents        {len(rep['agents'])}"); [print(f"  - {x['id']}  mode={x['mode']} edit={x['edit_permission']}") for x in rep["agents"]]
    print(f"opencode cfg  {rep['opencode_config']}")
    print(f"verify cmds   {', '.join(rep['verify_commands']) or 'none detected'}")
    print(f"graphify      cli={rep['graphify']['cli']} graph={rep['graphify']['graph']}")
    if "placement" in rep: print("placement     ", json.dumps(rep["placement"]))

if __name__ == "__main__":
    main()
