"""Smoke test ensuring the package imports and config resolves."""

from averon.config import get_settings


def test_settings_resolve_project_root() -> None:
    settings = get_settings()
    assert settings.project_root.exists()
    assert settings.data_path.name == "data"