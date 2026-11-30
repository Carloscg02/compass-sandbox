"""Tests for project metadata in pyproject.toml."""

from __future__ import annotations

import tomllib
from pathlib import Path

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def _project_metadata() -> dict[str, object]:
    with PYPROJECT.open("rb") as file:
        return tomllib.load(file)["project"]


def test_project_has_description() -> None:
    description = _project_metadata().get("description")

    assert isinstance(description, str)
    assert description.strip()


def test_description_mentions_sandbox_purpose() -> None:
    description = str(_project_metadata()["description"]).lower()

    assert "sandbox" in description
    assert "compass" in description
