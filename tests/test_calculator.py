"""Tests for sandbox_app.calculator."""

from sandbox_app.calculator import add, subtract


def test_add_positive_numbers() -> None:
    assert add(2, 3) == 5


def test_subtract_positive_numbers() -> None:
    assert subtract(5, 3) == 2


def test_subtract_negative_result() -> None:
    assert subtract(3, 5) == -2


def test_subtract_with_negative_number() -> None:
    assert subtract(2, -3) == 5


def test_subtract_zero() -> None:
    assert subtract(7, 0) == 7


def test_subtract_floats() -> None:
    assert subtract(5.5, 2.0) == 3.5
