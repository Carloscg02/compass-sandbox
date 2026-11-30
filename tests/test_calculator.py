"""Tests for sandbox_app.calculator."""

from sandbox_app.calculator import add


def test_add_positive_numbers() -> None:
    assert add(2, 3) == 5
