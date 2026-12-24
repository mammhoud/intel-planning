"""Shared helpers for spec-plan-docs scripts. Standard library only."""
import json, os, re, subprocess
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", "target", ".venv",
             "venv", "__pycache__", "graphify-out", ".next", ".turbo", "coverage"}
TAG_RE = re.compile(r"\bPL-(\d{3,})\b")
DEFAULT_CONFIG = {
    "docs_root": None,                 # auto-detected when null
    "specs_dir": "specs",
    "tag_prefix": "PL",
    "reserved_tags": {},               # {"PL-019": "why it is reserved"}
    "plan_exclude_dirs": ["specs", "archive", "planinc", "workspace-*", "by-*"],
    "analysis_engine": "auto",         # auto | graphify | grep
}

def project_root(start=None):
    start = Path(start or os.getcwd()).resolve()
    try:
        out = subprocess.run(["git", "-C", str(start), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return start

def walk(root, suffixes=None, names=None):
    """Yield files under root, pruning SKIP_DIRS. Filters by suffix or exact name."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if names and fn not in names:
                continue
            if suffixes and not fn.endswith(tuple(suffixes)):
                continue
            yield Path(dirpath) / fn

def frontmatter(path):
    """Return top-level `key: value` pairs of a leading YAML block ('' on failure)."""
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    data = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)   # top-level keys only
        if m:
            data[m.group(1)] = m.group(2).strip().strip("'\"")
    return data

def strip_jsonc(text):
    """Remove // and /* */ comments that are not inside strings, plus trailing commas."""
    out, i, in_str, esc = [], 0, False, False
    while i < len(text):
        c = text[i]
        if in_str:
            out.append(c)
            esc = (c == "\\" and not esc)
            if c == '"' and not esc:
                in_str = False
            elif c != "\\":
                esc = False
        elif c == '"':
            in_str = True; out.append(c)
        elif text.startswith("//", i):
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = len(text) if j == -1 else j + 2
            continue
        else:
            out.append(c)
        i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))

def load_config(root, explicit=None):
    cfg = dict(DEFAULT_CONFIG)
    candidates = [explicit] if explicit else [
        root / ".spec-plan.json", root / "docs" / "plans" / "specs" / ".spec-plan.json"]
    for c in candidates:
        if c and Path(c).is_file():
            cfg.update(json.loads(strip_jsonc(Path(c).read_text(encoding="utf-8"))))
            cfg["_config_path"] = str(c)
            break
    if not cfg["docs_root"]:
        for guess in ("docs/plans", "docs/plan", "docs/specs", "docs"):
            if (root / guess).is_dir():
                cfg["docs_root"] = guess
                break
        else:
            cfg["docs_root"] = "docs/plans"
    return cfg

def collect_tags(docs_root):
    """Map tag -> sorted list of files mentioning it (md files under docs_root)."""
    found = {}
    for f in walk(docs_root, suffixes=(".md",)):
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for n in set(TAG_RE.findall(text)) | set(TAG_RE.findall(f.name)):
            found.setdefault(f"PL-{n}", set()).add(str(f))
    return {k: sorted(v) for k, v in found.items()}
