"""Tests for cross-platform standalone launcher and lite ML fallback."""

import os
import subprocess
import sys
from pathlib import Path

import flask_ml_service.services.classifier as classifier_mod
from release_packaging import desktop_launcher


def test_get_bundle_root_points_to_repo_root():
    root = desktop_launcher.get_bundle_root()
    assert (root / "django_backend").is_dir()
    assert (root / "flask_ml_service").is_dir()


def test_ensure_secret_key_persists_locally(tmp_path, monkeypatch):
    monkeypatch.delenv("DJANGO_SECRET_KEY", raising=False)
    first_key = desktop_launcher.ensure_secret_key(tmp_path)
    second_key = desktop_launcher.ensure_secret_key(tmp_path)
    assert len(first_key) >= 50
    assert first_key == second_key
    assert (tmp_path / ".secret_key").exists()


def test_desktop_launcher_check_mode_succeeds(tmp_path):
    root = Path(__file__).resolve().parent.parent
    env = os.environ.copy()
    env["TASKFLOW_DATA_DIR"] = str(tmp_path)
    env["TASKFLOW_NO_BROWSER"] = "1"
    env.pop("DJANGO_SECRET_KEY", None)
    env["DB_ENGINE"] = "sqlite"

    launcher = root / "release_packaging" / "desktop_launcher.py"
    result = subprocess.run(
        [sys.executable, str(launcher), "--check", "--no-browser"],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "taskflow.sqlite3").exists()
    assert (tmp_path / ".secret_key").exists()


def test_classifier_handles_missing_fastai_gracefully(monkeypatch):
    monkeypatch.setattr(classifier_mod, "load_learner", None)
    service = classifier_mod.PriorityClassifierService()
    assert service.load() is False
    assert service.is_loaded is False


def test_release_packaging_and_android_release_files_exist():
    root = Path(__file__).resolve().parent.parent
    assert (root / "release_packaging" / "taskflow.spec").is_file()
    assert (root / "release_packaging" / "requirements-lite.txt").is_file()
    assert (root / "mobile_android" / "app" / "build.gradle.kts").is_file()
    assert (root / ".github" / "workflows" / "release.yml").is_file()
    assert sys.version_info >= (3, 11)
