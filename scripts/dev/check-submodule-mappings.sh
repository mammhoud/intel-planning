#!/bin/bash
#
# check-submodule-mappings.sh
#
# Verify the repository's submodule declarations match its gitlinks.
#
# Two failure modes have already happened in this monorepo:
#   - a .gitmodules entry with no gitlink, where the directory is vendored as
#     a plain tracked tree (Clients/structa.cloud before it was fixed)
#   - a gitlink with no .gitmodules entry, which a fresh clone cannot resolve
#     (Clients/evidara before its mapping was added)
#
# Usage:
#   ./check-submodule-mappings.sh
#
# Exits non-zero and lists every mismatch found, so it is safe to run in CI
# and in pre-push hooks. It only reads the index and .gitmodules — no network.
#
# Written for bash 3.2 (the macOS default), so no associative arrays.
# Run from the repository root (the Makefile target does this for you).

set -euo pipefail

git rev-parse --git-dir >/dev/null 2>&1 || {
    echo "check-submodule-mappings: not a git repository" >&2
    exit 2
}

root=$(git rev-parse --show-toplevel)
cd "$root"

[ -f .gitmodules ] || {
    echo "check-submodule-mappings: no .gitmodules at $root" >&2
    exit 2
}

declared_file=$(mktemp "${TMPDIR:-/tmp}/submodule-paths.XXXXXX")
trap 'rm -f "$declared_file"' EXIT

errors=0

# 1. Every declared submodule must be a gitlink (mode 160000) in the index.
# --get-regexp prints "key value" separated by a space, not "key=value".
while read -r key path; do
    [ -n "${key:-}" ] || continue
    [ -n "${path:-}" ] || continue
    name=${key#submodule.}
    name=${name%.path}
    printf '%s\n' "$path" >>"$declared_file"

    # No `| head -1`: with pipefail, head closing the pipe makes git exit 141.
    entry=$(git ls-files -s -- "$path")
    entry=${entry%%$'\n'*}
    if [ -z "$entry" ]; then
        echo "✗ $path ($name): declared in .gitmodules but absent from the index" >&2
        errors=$((errors + 1))
        continue
    fi

    mode=${entry%% *}
    if [ "$mode" != "160000" ]; then
        echo "✗ $path ($name): declared in .gitmodules but tracked as mode $mode instead of a gitlink" >&2
        errors=$((errors + 1))
    fi
done < <(git config -f .gitmodules --get-regexp '^submodule\..*\.path$' || true)

# 2. Every gitlink in the index must have a .gitmodules mapping.
while read -r mode path; do
    [ "$mode" = "160000" ] || continue
    if ! grep -Fxq -- "$path" "$declared_file"; then
        echo "✗ $path: gitlink in the index but no .gitmodules mapping (fresh clones cannot resolve it)" >&2
        errors=$((errors + 1))
    fi
done < <(git ls-files -s | awk '$1 == "160000" {print $1, $4}')

if [ "$errors" -gt 0 ]; then
    echo "" >&2
    echo "check-submodule-mappings: $errors mismatch(es) — see above" >&2
    exit 1
fi

count=$(wc -l <"$declared_file" | tr -d ' ')
echo "✅ check-submodule-mappings: $count submodule(s) declared and pinned consistently"
