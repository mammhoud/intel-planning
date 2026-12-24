#!/usr/bin/env python3
"""Lint a spec folder against the skill's rubric (Step 6 / gate G2).

Usage: lint_plan.py <spec-dir> [--root DIR] [--no-paths] [--json] [--allow-open-followups]

Checks (E = error, W = warning):
  E  every task has Feature, Phase, Tags, Depends on, Paths, Scope, Change, Sample, Verify, Follow-up
  E  header tag == Tags field; tag defined once; never PL-000; not reserved; not defined in another spec
  E  Depends on points to defined tags; no dependency cycles
  E  Phase exists in the phase map
  E  no "see above" style references (No-reference rule); Verify is concrete (not TBD)
  E  every path exists unless suffixed "(new)"  [skip with --no-paths]
  E  Follow-up tags exist in the plan or followups.md
  E  tag map rows == tasks (and checkbox status agrees)
  W  leaf tasks without an explicit Follow-up decision, missing Remarks/Comments/Suggest/Enhancement
Leaf = a task outside the first (research) and last (close) phases that no non-close task depends on.
Prints leaf tasks so Step 9 can start from them. Exit 1 on any error.
"""
import argparse, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from _common import *

REQUIRED = ["feature", "phase", "tags", "depends on", "paths", "scope", "change", "sample", "verify", "follow-up"]
RECOMMENDED = ["remarks", "comments", "suggest", "enhancement"]
HEADER = re.compile(r"^####\s+\[( |x|!)\]\s+(PL-\d{3,})\s+[—–-]\s+(.+?)\s*$")
FIELD = re.compile(r"^-\s+([A-Za-z][A-Za-z -]*?):\s*(.*)$")
NOREF = re.compile(r"\bsee\s+(above|below|design\.md|usecase\.md|the\s+use\s*case|plan\.md)\b|"
                   r"\bas\s+(described|mentioned|noted)\s+(above|earlier|before)\b|\bsame\s+as\s+PL-\d+", re.I)
PLACEHOLDER = re.compile(r"^(tbd|todo|\?|n/?a)?$", re.I)

def parse_tasks(text):
    tasks, cur = [], None
    for raw in text.splitlines():
        h = HEADER.match(raw)
        if h:
            cur = {"status": h.group(1), "tag": h.group(2), "title": h.group(3), "fields": {}, "_last": None}
            tasks.append(cur); continue
        if raw.startswith("## ") or raw.startswith("### "):
            cur = None; continue
        if cur is None:
            continue
        f = FIELD.match(raw)
        if f:
            key = f.group(1).strip().lower()
            cur["fields"][key] = f.group(2).strip(); cur["_last"] = key
        elif cur["_last"] and raw.startswith(("  ", "\t")):
            cur["fields"][cur["_last"]] += "\n" + raw.strip()
    return tasks

def tags_in(s):
    return [f"PL-{n}" for n in TAG_RE.findall(s)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("--root"); ap.add_argument("--config")
    ap.add_argument("--no-paths", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    spec = Path(a.spec).resolve()
    root = project_root(a.root or spec); cfg = load_config(root, a.config)
    plan_f = spec / "plan.md"
    errs, warns = [], []
    if not plan_f.is_file():
        print(f"E: {plan_f} not found"); sys.exit(1)
    text = plan_f.read_text(encoding="utf-8")
    tasks = parse_tasks(text)
    if not tasks: errs.append("no tasks found (expected '#### [ ] PL-001 — Title' headers)")

    defined = {}
    for t in tasks:
        if t["tag"] in defined: errs.append(f"{t['tag']}: defined more than once")
        defined[t["tag"]] = t
    if "PL-000" in defined: errs.append("PL-000 is reserved for plan-level remarks, not tasks")
    for tag in defined:
        if tag in cfg["reserved_tags"]: errs.append(f"{tag}: reserved ({cfg['reserved_tags'][tag]})")
    specs_root = spec.parent
    for other in specs_root.glob("*/plan.md"):
        if other.parent.name in (spec.name, "archive"): continue
        for t in parse_tasks(other.read_text(encoding="utf-8")):
            if t["tag"] in defined: errs.append(f"{t['tag']}: already defined in spec '{other.parent.name}'")

    fu_f = spec / "followups.md"
    fu_text = fu_f.read_text(encoding="utf-8") if fu_f.is_file() else ""
    fu_defined = set(re.findall(r"^\|\s*(PL-\d{3,})\s*\|", text + "\n" + fu_text, re.M))

    phases = set(re.findall(r"^\|\s*(P\d+)\s*\|", text, re.M))
    planned_new = set()
    for t in tasks:
        for p in re.findall(r"`([^`]+)`", t["fields"].get("paths", "")):
            if "(new)" in p: planned_new.add(re.sub(r"\s*\(new\)\s*$", "", p.strip()))
    for t in tasks:
        tag, f = t["tag"], t["fields"]
        for k in REQUIRED:
            if k not in f: errs.append(f"{tag}: missing field '{k}'")
            elif PLACEHOLDER.match(f[k].strip()) and k not in ("depends on", "follow-up", "sample"):
                errs.append(f"{tag}: field '{k}' is empty/placeholder")
        for k in RECOMMENDED:
            if k not in f: warns.append(f"{tag}: missing optional field '{k}'")
        if f.get("tags", "").strip("` ") != tag: errs.append(f"{tag}: Tags field '{f.get('tags')}' != header tag")
        if phases and f.get("phase", "").strip("` ") not in phases: errs.append(f"{tag}: phase '{f.get('phase')}' not in phase map")
        for k in ("change", "sample", "verify", "remarks"):
            if NOREF.search(f.get(k, "")): errs.append(f"{tag}: '{k}' defers to another section (No-reference rule): repeat the context here")
        if re.search(r"\b(tbd|todo)\b", f.get("verify", ""), re.I): errs.append(f"{tag}: Verify is not concrete")
        deps = [] if f.get("depends on", "none").strip().lower() in ("none", "") else tags_in(f.get("depends on", ""))
        t["deps"] = deps
        for d in deps:
            if d not in defined: errs.append(f"{tag}: depends on undefined {d}")
        if not a.no_paths:
            for p in re.findall(r"`([^`]+)`", f.get("paths", "")) or [x.strip() for x in f.get("paths", "").split(",")]:
                p = p.strip()
                if not p or p.lower() in ("none", "n/a"): continue
                if p.endswith("(new)") or "(new)" in p: continue
                clean = re.sub(r"\s*\(.*?\)\s*$", "", p)
                if any(ch in clean for ch in "*<>{}"):  # glob or placeholder
                    if "<" in clean or ">" in clean: errs.append(f"{tag}: path '{p}' still has a placeholder")
                    continue
                if clean in planned_new: continue          # created by an earlier task in this plan
                if not (root / clean).exists(): errs.append(f"{tag}: path not found '{clean}' (append '(new)' if it will be created)")
        for fu in tags_in(f.get("follow-up", "")):
            if fu not in fu_defined and fu not in defined: errs.append(f"{tag}: follow-up {fu} is not defined in plan.md or followups.md")

    # cycles (DFS)
    state = {}
    def dfs(n, stack):
        state[n] = 1
        for d in defined[n]["deps"]:
            if d not in defined: continue
            if state.get(d) == 1: errs.append("dependency cycle: " + " -> ".join(stack + [n, d])); continue
            if d not in state: dfs(d, stack + [n])
        state[n] = 2
    for n in defined:
        if n not in state: dfs(n, [])

    # Leaf = an implementation task (not in the first research phase nor the final close phase) that no other non-close task needs.
    # Close-phase tasks (docs, re-analysis, learning log) consume output, so they never make a task "non-leaf".
    pnum = lambda t: int(re.sub(r"\D", "", t["fields"].get("phase", "P0")) or 0)
    close = max((pnum(t) for t in tasks), default=0)
    first = min((pnum(t) for t in tasks), default=0)
    needed = {d for t in tasks if pnum(t) != close for d in t["deps"]}
    leaves = [t["tag"] for t in tasks if pnum(t) not in (first, close) and t["tag"] not in needed]
    for l in leaves:
        fu = defined[l]["fields"].get("follow-up", "").strip()
        if not fu: warns.append(f"{l}: leaf task without a Follow-up decision (write 'none' explicitly if intended)")

    # tag map
    m = re.search(r"^##\s+\d*\.?\s*Tag map\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S | re.I)
    if not m: errs.append("missing '## Tag map' section")
    else:
        rows = re.findall(r"^\|\s*(PL-\d{3,})\s*\|[^|]*\|[^|]*\|\s*(\[[ x!]\])\s*\|", m.group(1), re.M)
        mapped = {t: s for t, s in rows}
        for tag, t in defined.items():
            if tag not in mapped: errs.append(f"{tag}: missing from tag map")
            elif mapped[tag] != f"[{t['status']}]": errs.append(f"{tag}: tag map status {mapped[tag]} != task status [{t['status']}]")
        for tag in mapped:
            if tag not in defined: errs.append(f"{tag}: in tag map but no task defines it")
    if not re.search(r"Completion gates", text, re.I): errs.append("missing 'Completion gates' section")
    for name in ("usecase.md", "meta.json"):
        if not (spec / name).is_file(): warns.append(f"{name} not found in spec folder")

    rep = {"spec": str(spec), "tasks": len(tasks), "leaf_tasks": leaves, "errors": errs, "warnings": warns}
    if a.json: print(json.dumps(rep, indent=2))
    else:
        print(f"{spec.name}: {len(tasks)} tasks, {len(leaves)} leaf: {', '.join(leaves) or 'none'}")
        for e in errs: print("E:", e)
        for w in warns: print("W:", w)
        print("PASS" if not errs else f"FAIL ({len(errs)} error(s))")
    sys.exit(1 if errs else 0)

if __name__ == "__main__":
    main()
