"""Tests for sandbox_app.calculator."""

import pytest

from sandbox_app.calculator import add


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (2, 3, 5),
        (-2, -3, -5),
        (0, 0, 0),
        (0, 5, 5),
    ],
)
def test_add(a: float, b: float, expected: float) -> None:
    assert add(a, b) == expected
