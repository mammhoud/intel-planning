"""Unit tests for cli.py — site resolution, env helpers, lock-SHA updater."""

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import cli  # noqa: E402


# ---------------------------------------------------------------------------
# SiteCLI.resolve_site
# ---------------------------------------------------------------------------

class TestResolveSite:
    def test_canonical_name_passes_through(self):
        assert cli.SiteCLI.resolve_site("lms") == "lms"
        assert cli.SiteCLI.resolve_site("structa-ctc") == "structa-ctc"

    @pytest.mark.parametrize(
        "alias,expected",
        [
            ("ctc", "structa-ctc"),
            ("ctc-website", "structa-ctc"),
            ("ctc-research.com", "structa-ctc"),
            ("structa", "lms"),
            ("custom-platform", "lms"),
            ("lms", "lms"),
            ("core", "lms"),
            ("www", "shared"),
        ],
    )
    def test_alias_resolves(self, alias, expected):
        assert cli.SiteCLI.resolve_site(alias) == expected

    def test_unknown_site_exits(self):
        with pytest.raises(SystemExit):
            cli.SiteCLI.resolve_site("nonexistent-site")

    def test_env_var_is_used(self):
        with patch.dict(os.environ, {"DJANGO_SITE": "crm"}):
            assert cli.SiteCLI.resolve_site(None) == "crm"

    def test_default_is_ctc(self):
        env = {k: v for k, v in os.environ.items() if k not in {"DJANGO_SITE", "DJANGO_WEBSITE", "WEBSITE", "SITE"}}
        with patch.dict(os.environ, env, clear=True):
            assert cli.SiteCLI.resolve_site(None) == "structa-ctc"


# ---------------------------------------------------------------------------
# SiteCLI.site / config
# ---------------------------------------------------------------------------

class TestSiteConfig:
    def test_site_is_resolved(self):
        assert cli.SiteCLI("ctc").site == "structa-ctc"

    def test_config_has_expected_keys(self):
        cfg = cli.SiteCLI("lms").config
        assert cfg["path"] == "Clients/custom-platform"
        assert cfg["port"] == 5071
        assert cfg["db_name"] == "db_structa_lms"

    def test_ports_unique(self):
        ports = [cfg["port"] for cfg in cli.SITES.values()]
        assert len(ports) == len(set(ports))

    def test_aliases_point_to_known_sites(self):
        for alias, target in cli.SITE_ALIASES.items():
            assert target in cli.SITES, f"Alias '{alias}' -> '{target}' not in SITES"


# ---------------------------------------------------------------------------
# SiteCLI.site_env
# ---------------------------------------------------------------------------

class TestSiteEnv:
    def test_ctc_research_env(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DJANGO_SETTINGS_MODULE", None)
            os.environ.pop("DJANGO_WEBSITE_DIR", None)
            os.environ.pop("WEBSITE_DIR", None)
            env = cli.SiteCLI("structa-ctc").site_env()
        assert env["DJANGO_SETTINGS_MODULE"] == "settings"
        assert env["DJANGO_SITE"] == "structa-ctc"
        assert env["WEBSITE"] == "structa-ctc"
        assert env["DB_NAME"] == "db_structa_ctc"
        assert env["ALLOWED_HOSTS"] == "*"
        assert env["DJANGO_WEBSITE_DIR"] == str(cli.REPO_ROOT / "Clients/ctc-research")

    def test_lms_env(self):
        env = cli.SiteCLI("lms").site_env()
        assert env["DB_NAME"] == "db_structa_lms"
        assert env["PROJECT_PATH"] == "lms"

    def test_existing_env_vars_preserved(self):
        with patch.dict(os.environ, {"DB_HOST": "custom-host", "REDIS_URL": "redis://custom:6379"}):
            env = cli.SiteCLI("lms").site_env()
            assert env["DB_HOST"] == "custom-host"
            assert env["REDIS_URL"] == "redis://custom:6379"

    def test_django_secret_key_removed(self):
        with patch.dict(os.environ, {"DJANGO_SECRET_KEY": "secret123"}):
            env = cli.SiteCLI("lms").site_env()
            assert "DJANGO_SECRET_KEY" not in env

    def test_explicit_db_name_wins(self):
        with patch.dict(os.environ, {"DB_NAME": "db_custom"}):
            env = cli.SiteCLI("lms").site_env()
            assert env["DB_NAME"] == "db_custom"

    def test_sentinel_site_requires_db_name(self):
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(SystemExit):
                cli.SiteCLI("shared").site_env()


# ---------------------------------------------------------------------------
# SiteCLI helpers
# ---------------------------------------------------------------------------

class TestHelpers:
    def test_run_invokes_subprocess(self):
        with patch("cli.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0)
            cli.SiteCLI._run(["echo", "hi"], cwd=Path("/tmp"))
            mock_run.assert_called_once()
            assert mock_run.call_args[0][0] == ["echo", "hi"]
            assert mock_run.call_args[1]["cwd"] == "/tmp"

    def test_pop_site_arg_equals_form(self):
        argv = ["cmd", "--site=lms", "deploy"]
        assert cli.SiteCLI.pop_site_arg(argv) == "lms"
        assert argv == ["cmd", "deploy"]

    def test_pop_site_arg_space_form(self):
        argv = ["cmd", "--site", "crm", "deploy"]
        assert cli.SiteCLI.pop_site_arg(argv) == "crm"
        assert argv == ["cmd", "deploy"]

    def test_pop_site_arg_absent(self):
        argv = ["cmd", "deploy"]
        assert cli.SiteCLI.pop_site_arg(argv) is None
        assert argv == ["cmd", "deploy"]


# ---------------------------------------------------------------------------
# build_assets
# ---------------------------------------------------------------------------

class TestBuildAssets:
    @patch("cli.subprocess.run")
    def test_skips_missing_manage_py(self, mock_run, tmp_path):
        with patch.object(cli, "REPO_ROOT", tmp_path):
            assert cli.SiteCLI("lms").build_assets([]) == 1
        mock_run.assert_not_called()

    @patch("cli.subprocess.run")
    def test_runs_for_site_with_manage_py(self, mock_run, tmp_path):
        site_dir = tmp_path / "Clients" / "custom-platform"
        site_dir.mkdir(parents=True)
        (site_dir / "manage.py").write_text("pass")
        mock_run.return_value = MagicMock(returncode=0)
        with patch.object(cli, "REPO_ROOT", tmp_path):
            assert cli.SiteCLI("lms").build_assets([]) == 0
        cmd = mock_run.call_args[0][0]
        assert cmd[-1] == "--no-input"
        assert "--production" in cmd

    @patch("cli.subprocess.run")
    def test_development_mode(self, mock_run, tmp_path):
        site_dir = tmp_path / "Clients" / "custom-platform"
        site_dir.mkdir(parents=True)
        (site_dir / "manage.py").write_text("pass")
        mock_run.return_value = MagicMock(returncode=0)
        with patch.object(cli, "REPO_ROOT", tmp_path):
            cli.SiteCLI("lms").build_assets(["--development"])
        assert "--development" in mock_run.call_args[0][0]

    @patch("cli.subprocess.run")
    def test_failure_returns_one(self, mock_run, tmp_path):
        site_dir = tmp_path / "Clients" / "custom-platform"
        site_dir.mkdir(parents=True)
        (site_dir / "manage.py").write_text("pass")
        mock_run.return_value = MagicMock(returncode=1)
        with patch.object(cli, "REPO_ROOT", tmp_path):
            assert cli.SiteCLI("lms").build_assets([]) == 1


# ---------------------------------------------------------------------------
# _update_lock_shas
# ---------------------------------------------------------------------------

class TestUpdateLockShas:
    def test_updates_sha_in_lock_file(self, tmp_path):
        old_sha = "a" * 40
        new_sha = "b" * 40
        site_dir = tmp_path / "site"
        site_dir.mkdir()
        lock_file = site_dir / "uv.lock"
        lock_file.write_text(
            '[[package]]\n'
            'name = "django-fusion"\n'
            f'source = {{ git = "https://github.com/mammhoud/django-fusion?branch=generic#{old_sha}" }}\n'
        )
        with patch.object(cli, "REPO_ROOT", tmp_path):
            cli.SiteCLI("lms")._update_lock_shas({"django-fusion": new_sha})
        result = lock_file.read_text()
        assert new_sha in result
        assert old_sha not in result

    def test_no_lock_files_is_noop(self, tmp_path):
        with patch.object(cli, "REPO_ROOT", tmp_path):
            cli.SiteCLI("lms")._update_lock_shas({"django-fusion": "b" * 40})

    def test_unknown_lib_ignored(self, tmp_path):
        site_dir = tmp_path / "site"
        site_dir.mkdir()
        lock_file = site_dir / "uv.lock"
        lock_file.write_text("some content")
        with patch.object(cli, "REPO_ROOT", tmp_path):
            cli.SiteCLI("lms")._update_lock_shas({"unknown-lib": "b" * 40})
        assert lock_file.read_text() == "some content"


# ---------------------------------------------------------------------------
# push
# ---------------------------------------------------------------------------

class TestPush:
    def test_push_unknown_lib_returns_one(self):
        assert cli.SiteCLI("lms").push(["--lib", "nonexistent-lib"]) == 1

    @patch("cli.subprocess.run")
    def test_push_no_changes_skips(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stdout="")
        with patch.object(cli.SiteCLI, "_update_lock_shas") as mock_update:
            assert cli.SiteCLI("lms").push(["--lib", "django-fusion"]) == 0
        mock_update.assert_not_called()

    @patch("cli.subprocess.run")
    def test_push_with_changes_updates_locks(self, mock_run):
        def side_effect(cmd, **kwargs):
            result = MagicMock()
            if cmd == ["git", "status", "--porcelain"]:
                result.stdout = " M src/file.py"
                result.returncode = 0
            elif cmd == ["git", "diff", "--cached", "--quiet"]:
                result.returncode = 1
            elif cmd == ["git", "rev-parse", "HEAD"]:
                result.stdout = "a" * 40
                result.returncode = 0
            else:
                result.returncode = 0
                result.stdout = ""
            return result

        mock_run.side_effect = side_effect
        with patch.object(cli.SiteCLI, "_update_lock_shas") as mock_update:
            assert cli.SiteCLI("lms").push(["--lib", "django-fusion"]) == 0
        mock_update.assert_called_once()
