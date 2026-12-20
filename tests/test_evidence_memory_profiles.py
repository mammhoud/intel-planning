"""Tests for evidence fingerprints, linked project memory, and profiles."""
from dataclasses import replace

import pytest

from intel_planning.evidence import snapshot_files, verify_manifest
from intel_planning.memory import ProjectMemory
from intel_planning.profiles import (
    get_planning_profile, get_tasking_profile, recommend_profiles,
)


def test_evidence_snapshot_and_verification(tmp_path):
    source = tmp_path / "app.py"
    source.write_text("VALUE = 1\n", encoding="utf-8")
    manifest = snapshot_files(tmp_path, ["app.py"], base_commit="abc123")
    assert manifest["files"][0]["sha256"]
    assert verify_manifest(tmp_path, manifest) == (True, ["all recorded file fingerprints match"])
    source.write_text("VALUE = 2\n", encoding="utf-8")
    valid, findings = verify_manifest(tmp_path, manifest)
    assert not valid
    assert "SHA-256 mismatch" in findings[0]


def test_evidence_rejects_path_escape(tmp_path):
    with pytest.raises(ValueError, match="path escapes"):
        snapshot_files(tmp_path, ["../outside.py"])


def test_manifest_digest_is_stable(tmp_path):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    manifest = snapshot_files(tmp_path, ["a.txt"])
    assert manifest_digest(manifest) == manifest_digest(manifest)


def test_project_memory_links_to_code_evidence(tmp_path):
    (tmp_path / "module.py").write_text("x = 1", encoding="utf-8")
    manifest = snapshot_files(tmp_path, ["module.py"])
    memory = ProjectMemory()
    memory.remember_from_manifest(
        "Keep the public API stable", "Existing clients depend on the response shape",
        manifest, tags=["api", "compatibility"],
    )
    restored = ProjectMemory.from_jsonl(memory.to_jsonl())
    assert restored.verify() == (True, "chain verified")
    assert restored.verify_against_manifest(str(tmp_path), manifest)[0]
    assert len(restored.find("public api")) == 1


def test_project_memory_rejects_invalid_digest():
    memory = ProjectMemory()
    with pytest.raises(ValueError, match="SHA-256"):
        memory.remember("decision", "reason", evidence_manifest_sha256="bad",
                        source_hashes={"a.py": "0" * 64})


def test_profiles_and_recommendations():
    assert get_planning_profile("critical").name == "critical"
    assert get_tasking_profile("gated").name == "gated"
    assert recommend_profiles(risk="critical", scope="cross-system",
                               uncertainty="high") == ("critical", "gated")
    assert recommend_profiles(risk="low", scope="single",
                               uncertainty="low") == ("micro", "atomic")

    
def test_project_memory_detects_stale_source_evidence(tmp_path):
    source = tmp_path / "module.py"
    source.write_text("x = 1", encoding="utf-8")
    manifest = snapshot_files(tmp_path, ["module.py"])
    memory = ProjectMemory()
    memory.remember_from_manifest("Preserve behavior", "Compatibility requirement", manifest)
    source.write_text("x = 2", encoding="utf-8")
    valid, findings = memory.verify_against_manifest(str(tmp_path), manifest)
    assert not valid
    assert "SHA-256 mismatch" in findings[0]
