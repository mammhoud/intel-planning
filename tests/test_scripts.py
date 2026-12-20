"""Tests for the helper scripts and the dashboard."""

import importlib.util
import json
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def load(script_name: str):
    path = REPO_ROOT / "scripts" / script_name
    spec = importlib.util.spec_from_file_location(script_name[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_spec(root: pathlib.Path, name: str, tags: list[str], status: str = "done"):
    spec = root / "docs" / "plans" / "specs" / name
    spec.mkdir(parents=True)
    (spec / "meta.json").write_text(
        json.dumps(
            {
                "feature": name,
                "name": name.title(),
                "state": "done",
                "profile": "standard",
                "gates": {"G1": True, "G2": False},
            }
        )
    )
    plan = "# Plan\n\n"
    for tag in tags:
        plan += (
            f"### {tag}\nFeature: {name}\nPhase: P1\nTags: {tag}\n"
            "Depends on: -\nPaths: docs/x.md (new)\nScope: s\nChange: c\n"
            "Sample: s\nVerify: v\nRemarks: r\n\n"
        )
    (spec / "plan.md").write_text(plan)
    rows = "".join(
        f"| {t} | {status} | x | - | e | 2026-01-01 |\n" for t in tags
    )
    (spec / "progress.md").write_text(
        "| Tag | Status | Added | Not Added | Evidence | Last Verified |\n"
        "|-----|--------|-------|-----------|----------|---------------|\n" + rows
    )
    return spec


def test_cross_spec_tags_detects_collision(tmp_path):
    write_spec(tmp_path, "alpha", ["PL-001", "PL-002"])
    write_spec(tmp_path, "beta", ["PL-001"])
    mod = load("cross_spec_tags.py")
    usage = mod.scan(tmp_path)
    assert usage["PL-001"]["specs"] == ["alpha", "beta"]
    assert usage["PL-002"]["specs"] == ["alpha"]


def test_cross_spec_tags_next_free(tmp_path):
    spec = write_spec(tmp_path, "alpha", ["PL-001", "PL-004"])
    mod = load("cross_spec_tags.py")
    assert mod.next_free(tmp_path, spec, 2) == ["PL-005", "PL-006"]


def test_export_import_roundtrip(tmp_path):
    spec = write_spec(tmp_path, "alpha", ["PL-001"])
    export = load("spec_export.py")
    bundle = export.export_spec(spec)
    assert bundle["feature"] == "alpha"
    assert "plan.md" in bundle["files"]

    bundle_path = tmp_path / "alpha.spec.json"
    bundle_path.write_text(json.dumps(bundle))

    importer = load("spec_import.py")
    target = tmp_path / "restored"
    written, skipped = importer.import_spec(bundle_path, target)
    assert written == len(bundle["files"])
    assert skipped == 0
    assert (target / "plan.md").read_text() == (spec / "plan.md").read_text()

    # Second import skips existing files
    written2, skipped2 = importer.import_spec(bundle_path, target)
    assert written2 == 0
    assert skipped2 == len(bundle["files"])


def test_import_rejects_path_traversal(tmp_path):
    bundle_path = tmp_path / "evil.json"
    bundle_path.write_text(
        json.dumps(
            {
                "bundle_version": 1,
                "feature": "evil",
                "files": {"../escape.md": "pwned"},
            }
        )
    )
    importer = load("spec_import.py")
    try:
        importer.import_spec(bundle_path, tmp_path / "target")
    except ValueError as e:
        assert "unsafe path" in str(e)
    else:
        raise AssertionError("path traversal was not rejected")
    assert not (tmp_path / "escape.md").exists()


def test_dashboard_markdown_and_json(tmp_path):
    from intel_planning.dashboard import build

    write_spec(tmp_path, "alpha", ["PL-001", "PL-002"], status="done")
    md = build(tmp_path, "md")
    assert "Progress Dashboard" in md
    assert "alpha" in md
    assert "100%" in md

    payload = json.loads(build(tmp_path, "json"))
    assert payload["count"] == 1
    assert payload["specs"][0]["tags_done"] == 2
    assert payload["specs"][0]["gates_passed"] == 1

    html = build(tmp_path, "html")
    assert html.startswith("<!doctype html>")
    assert "alpha" in html
