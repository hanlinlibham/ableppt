"""Tests for ableppt.config.Settings robustness in host/container environments."""

from __future__ import annotations

from pathlib import Path

from ableppt.config import Settings


def test_settings_ignores_unrelated_dotenv_keys(tmp_path: Path, monkeypatch):
    (tmp_path / ".env").write_text("UNRELATED_APP_SECRET=abc\nFOO=bar\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    cfg = Settings()
    assert cfg.api_title == "PPTFI API"


def test_settings_tolerates_read_only_install_directories(tmp_path: Path, monkeypatch):
    def deny_mkdir(self, *args, **kwargs):
        raise PermissionError("read-only filesystem")

    monkeypatch.setattr(Path, "mkdir", deny_mkdir)
    cfg = Settings(
        templates_dir=tmp_path / "ro-templates",
        output_dir=tmp_path / "ro-output",
        data_dir=tmp_path / "ro-data",
    )
    assert cfg.templates_dir == tmp_path / "ro-templates"
