"""Repair: my pricing block was inserted into DEFAULT_PAGE_TRANSLATIONS
instead of DEFAULT_ABOUT_SECTIONS. Restore the translation block from HEAD and
put the plan tiers in the About block."""
import subprocess
from pathlib import Path

SEED = Path("Clients/structa.cloud/backend/apps/pages/management/commands/seed_pages.py")
REL = "Clients/structa.cloud/backend/apps/pages/management/commands/seed_pages.py"


def block_bounds(text: str, key: str, occurrence: int = 0):
    marker = '\n    "%s": ' % key
    pos = -1
    for _ in range(occurrence + 1):
        pos = text.index(marker, pos + 1)
    start = pos + 1
    i = start
    depth = 0
    in_str = None
    while i < len(text):
        ch = text[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if text.startswith(in_str, i):
                i += len(in_str)
                in_str = None
                continue
            i += 1
            continue
        if ch in "\"'":
            in_str = ch
            i += 1
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth == 0:
                end = i + 1
                if end < len(text) and text[end] == ",":
                    end += 1
                return start, end
        i += 1
    raise SystemExit(f"end not found for {key}")


head = subprocess.run(["git", "show", f"HEAD:{REL}"], capture_output=True, text=True, check=True).stdout
cur = SEED.read_text(encoding="utf-8")

orig_start, orig_end = block_bounds(head, "pricing", 0)
original_pricing = head[orig_start:orig_end]

# Current file: first occurrence is my mistake, second is the About block.
bad_start, bad_end = block_bounds(cur, "pricing", 0)
about_start, about_end = block_bounds(cur, "pricing", 1)
new_pricing = cur[bad_start:bad_end]

# Sanity: the second block must be the About one (comes after DEFAULT_ABOUT_SECTIONS).
assert cur.index("DEFAULT_SITE_LANGUAGES") > bad_start, "first pricing block is not the translations overlay"
assert cur.index("DEFAULT_ABOUT_SECTIONS") < about_start, "second pricing block is not About"

cur = cur[:about_start] + new_pricing + cur[about_end:]
cur = cur[:bad_start] + original_pricing + cur[bad_end:]

SEED.write_text(cur, encoding="utf-8")
print("restored translation pricing block; About pricing now uses plan tiers")
