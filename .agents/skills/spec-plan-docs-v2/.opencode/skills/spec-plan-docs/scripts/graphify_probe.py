#!/usr/bin/env python3
"""Decide whether Graphify can be used for analysis right now.

Prints JSON: {engine, reason, commands[]} where engine is one of
  graphify  - CLI present and graph.json matches HEAD: query it
  update    - CLI present, graph exists but is stale: run `graphify update .` first
  build     - CLI present, no graph yet: run `graphify extract . --code-only` (offline)
  grep      - CLI absent (or config says grep): fall back to rg/grep/git
Never installs anything and never writes files.
"""
import json, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from _common import *

def head(root):
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None

def main():
    root = project_root(sys.argv[1] if len(sys.argv) > 1 else None)
    cfg = load_config(root)
    gp = root / "graphify-out" / "graph.json"
    res = {"engine": "grep", "reason": "", "commands": []}
    if cfg["analysis_engine"] == "grep":
        res["reason"] = "analysis_engine=grep in config"
    elif not shutil.which("graphify"):
        res["reason"] = "graphify CLI not on PATH; install with: uv tool install graphifyy"
        res["commands"] = ["uv tool install graphifyy", "graphify install --platform opencode"]
    elif not gp.is_file():
        res.update(engine="build", reason="no graphify-out/graph.json",
                   commands=["graphify extract . --code-only   # local AST, no API key"])
    else:
        try:
            g = json.loads(gp.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            g = {}
        built, cur = g.get("built_at_commit"), head(root)
        meta = g.get("graph", {})
        res["graph"] = {"graphify_version": meta.get("graphify_version"),
                        "schema_version": meta.get("schema_version"),
                        "built_at_commit": built, "head": cur, "nodes": len(g.get("nodes", []))}
        if built and cur and built != cur:
            res.update(engine="update", reason="graph built at a different commit than HEAD",
                       commands=["graphify update ."])
        else:
            res.update(engine="graphify", reason="graph matches HEAD" if built else
                       "graph has no built_at_commit; treat results as leads and verify with rg")
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
