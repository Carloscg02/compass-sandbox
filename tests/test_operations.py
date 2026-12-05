"""Tests for subtract and multiply operations in sandbox_app.calculator."""

from sandbox_app.calculator import add, multiply, subtract


def test_subtract_positive_numbers() -> None:
    assert subtract(5, 3) == 2


def test_subtract_negative_result() -> None:
    assert subtract(3, 5) == -2


def test_multiply_positive_numbers() -> None:
    assert multiply(4, 3) == 12


def test_multiply_by_zero() -> None:
    assert multiply(7, 0) == 0


def test_add_regression() -> None:
    assert add(2, 3) == 5
