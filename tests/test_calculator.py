"""Tests for sandbox_app.calculator."""

import pytest

from sandbox_app.calculator import add, divide, multiply


def test_add_positive_numbers() -> None:
    assert add(2, 3) == 5


def test_multiply_positive_numbers() -> None:
    assert multiply(2, 3) == 6


def test_multiply_negative_numbers() -> None:
    assert multiply(-2, 3) == -6


def test_multiply_decimal_numbers() -> None:
    assert multiply(2.5, 4) == 10.0


def test_multiply_by_zero() -> None:
    assert multiply(5, 0) == 0


def test_divide_positive_numbers() -> None:
    assert divide(6, 3) == 2


def test_divide_negative_numbers() -> None:
    assert divide(-6, 3) == -2


def test_divide_decimal_numbers() -> None:
    assert divide(7.5, 2.5) == 3.0


def test_divide_by_zero_raises_zero_division_error() -> None:
    with pytest.raises(ZeroDivisionError):
        divide(1, 0)
