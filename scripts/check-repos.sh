#!/usr/bin/env bash
# Up-to-date status report for all git modules under projects/
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/tmp/git-modules-status.md}"
python3 - "$ROOT" "$OUT" <<'PY'
import sys, subprocess, os, datetime, pathlib, re
root, out_path = sys.argv[1], sys.argv[2]
root = pathlib.Path(root)
proj = root / "projects"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def git(p, *args, **kw):
    r = subprocess.run(["git", "-C", str(p), *args], capture_output=True, text=True, **kw)
    return r.stdout.strip(), r.returncode

lines = []
lines.append("# Git Module Status — projects/\n")
lines.append("Generated: %s\n\n" % now)

lines.append("## Independent repos (own remote)\n")
lines.append("| Repo | Remote | Branch | Local Dir | Uncommitted | Latest commit |\n")
lines.append("|------|--------|--------|-----------|-------------|---------------|\n")
for name in ("CMS", "CRM", "POS", "PlanInc"):
    p = proj / name
    if not p.is_dir():
        continue
    remote, _ = git(p, "remote", "get-url", "origin")
    branch, _ = git(p, "rev-parse", "--abbrev-ref", "HEAD")
    status, _ = git(p, "status", "--porcelain")
    stat = "clean" if not status.strip() else "%d changes" % len(status.strip().splitlines())
    commit, _ = git(p, "log", "-1", "--format=%h %s")
    sha, desc = commit.split(" ", 1)
    desc = desc.replace("|", "\\|")
    lines.append("| [%s](%s) | %s | [projects/%s/](file://%s) | %s | %s — %s |\n"
                 % (name, remote, branch, name, p, stat, sha, desc))

lines.append("\n## Submodules (tracked in this workspace repo)\n")
lines.append("| Path | URL | Branch | Status | Commit |\n")
lines.append("|------|-----|--------|--------|--------|\n")
cwd = os.getcwd()
os.chdir(str(proj))
try:
    status_out, _ = git(proj, "submodule", "status")
finally:
    os.chdir(cwd)

mods = {}
cur = None
gm = open(proj / ".gitmodules").read()
for line in gm.splitlines():
    m = re.match(r'^\[(?:submodule )?"([^"]+)"\]$', line)
    if m:
        cur = m.group(1)
        mods.setdefault(cur, {"url": "-", "branch": "-", "path": cur})
    elif cur and re.match(r'\s*(path|url|branch)\s*=', line):
        m2 = re.match(r'^\s*(path|url|branch)\s*=', line)
        key = m2.group(1) if m2 else None
        if not key:
            continue
        val = re.search(r'=\s*(?:"([^"]+)"|([^"\n]+))', line)
        mods[cur][key] = (val.group(1) or val.group(2) or "-").strip()
    else:
        cur = None

for line in status_out.strip().splitlines():
    if not line.strip():
        continue
    m = re.match(r'^([-+~ ]?)([0-9a-f]{40}) (.+)$', line)
    if not m:
        continue
    prefix, sha, path = m.groups()
    # Strip git describe suffix: "projects/libs/django-fusion (v2.0.2-7-g31e...)"
    path = path.strip().split(" (")[0].strip()
    url = mods.get(path, {}).get("url", "-")
    branch = mods.get(path, {}).get("branch", "-")
    smdir = proj / path
    head = subprocess.run(["git", "-C", str(smdir), "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    lstree = subprocess.run(["git", "-C", str(proj), "ls-tree", "-r", "HEAD", path],
                            capture_output=True, text=True).stdout
    recorded = lstree.split()[2] if lstree.strip() else "-"
    changes = subprocess.run(["git", "-C", str(smdir), "status", "--porcelain"],
                             capture_output=True, text=True).stdout.strip()
    n = len(changes.splitlines()) if changes else 0
    if head == recorded and n == 0:
        status = "at recorded commit"
    elif head != recorded:
        status = "HEAD %s vs recorded %s" % (head[:8], recorded[:8])
    else:
        status = "at recorded commit, %d uncommitted" % n
    lines.append("| %s | %s | %s | %s | %s |\n" % (path, url, branch, status, sha))
lines.append("\n## Other folders in projects/\n")
lines.append("| Folder | Remote | Branch | Uncommitted | Note |\n")
lines.append("|--------|--------|--------|-------------|------|\n")
# Folders tracked by the workspace root repo (not separate modules)
ROOT_TRACKED = {
    "application",  # Django app root
    "assets",       # static assets
    "docs",         # documentation source
    "libs",         # libs (django-fusion submodule sits here)
    "logs",         # application logs
    "scripts",      # shared scripts
    "tests",        # test suite
    "webpack",      # webpack build artifacts / config
    "Clients",      # parent of Clients/* submodules
    ".devcontainer",  # dev container setup
}
NOISE = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".DS_Store"}
for f in sorted(proj.iterdir(), key=lambda x: x.name):
    if f.name in NOISE:
        continue
    if not f.is_dir():
        continue
    rel = f.name
    if rel not in ROOT_TRACKED:
        continue
    gdir, _ = git(f, "rev-parse", "--git-dir")
    if gdir and str(gdir).rstrip("/") == str(proj / ".git"):
        # .git file points to parent; just a tracked folder of the workspace root repo
        lines.append("| [projects/%s/](file://%s) | - | - | - | tracked by workspace root repo |\n" % (rel, f))
    elif gdir:
        remote, _ = git(f, "remote", "get-url", "origin")
        branch, _ = git(f, "rev-parse", "--abbrev-ref", "HEAD")
        status, _ = git(f, "status", "--porcelain")
        stat = "clean" if not status.strip() else "%d changes" % len(status.strip().splitlines())
        lines.append("| [projects/%s/](file://%s) | %s | %s | %s | local git dir inside folder |\n"
                     % (rel, f, remote, branch, stat))
    else:
        lines.append("| [projects/%s/](file://%s) | - | - | - | tracked by workspace root repo |\n" % (rel, f))

lines.append("\n")
lines.append("See [cross-projects.md](%s/projects/cross-projects.md) for module relationship docs.\n\n" % root)
lines.append("Re-run: `scripts/check-repos.sh [output-file]`\n")
lines.append("Added to Makefile: make check-repos\n")
lines.append("Added to Justfile: just check-repos\n")

pathlib.Path(out_path).write_text("".join(lines))
print("Wrote %s" % out_path)
PY
