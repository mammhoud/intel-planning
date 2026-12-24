#!/usr/bin/env python3
"""Allocate collision-free PL tags.

  tags.py next [-n 5] [--root DIR]   print the next N unused tags (never PL-000,
                                     never reserved, never used anywhere under docs_root)
  tags.py used [--root DIR]          list every tag in use with file counts
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from _common import *

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["next", "used"]); ap.add_argument("-n", type=int, default=1)
    ap.add_argument("--root"); ap.add_argument("--config")
    a = ap.parse_args()
    root = project_root(a.root); cfg = load_config(root, a.config)
    docs = root / cfg["docs_root"]
    used = collect_tags(docs) if docs.is_dir() else {}
    if a.cmd == "used":
        for t in sorted(used): print(f"{t}\t{len(used[t])} file(s)")
        return
    taken = {int(t.split("-")[1]) for t in used} | {int(t.split("-")[1]) for t in cfg["reserved_tags"]} | {0}
    n, out = max(taken) + 1, []
    while len(out) < a.n:
        if n not in taken: out.append(f"{cfg['tag_prefix']}-{n:03d}")
        n += 1
    print("\n".join(out))

if __name__ == "__main__":
    main()
