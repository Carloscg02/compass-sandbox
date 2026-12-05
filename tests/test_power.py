"""Tests for sandbox_app.calculator.power."""

import pytest

from sandbox_app.calculator import add, multiply, power


@pytest.mark.parametrize(
    ("base", "exp", "expected"),
    [
        (2, 3, 8),
        (2, 0, 1),
        (5, 1, 5),
        (2.5, 2, 6.25),
        (-2, 3, -8),
        (4, 0.5, 2.0),
    ],
)
def test_power(base: float, exp: float, expected: float) -> None:
    assert power(base, exp) == pytest.approx(expected)


def test_calculator_regression_still_exports_existing_functions() -> None:
    assert add(2, 3) == 5
    assert multiply(3, 4) == 12
