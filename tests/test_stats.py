"""Tests for sandbox_app.stats."""

import pytest

from sandbox_app.stats import mean, median, safe_divide


def test_mean_positive_integers() -> None:
    assert mean([1, 2, 3, 4]) == 2.5


def test_mean_floats_and_negatives() -> None:
    assert mean([-2.0, 0.0, 2.0]) == 0.0


def test_mean_single_element() -> None:
    assert mean([42]) == 42.0


def test_mean_accepts_iterable() -> None:
    assert mean(iter([1, 2, 3])) == 2.0


def test_mean_empty_raises_value_error() -> None:
    with pytest.raises(ValueError):
        mean([])


def test_median_odd_length() -> None:
    assert median([3, 1, 2]) == 2.0


def test_median_even_length() -> None:
    assert median([4, 1, 3, 2]) == 2.5


def test_median_single_element() -> None:
    assert median([7]) == 7.0


def test_median_unsorted_does_not_mutate_input() -> None:
    values = [5, 1, 4, 2, 3]
    assert median(values) == 3.0
    assert values == [5, 1, 4, 2, 3]


def test_median_negative_floats() -> None:
    assert median([-1.5, -3.5]) == -2.5


def test_median_empty_raises_value_error() -> None:
    with pytest.raises(ValueError):
        median([])


def test_safe_divide_positive_numbers() -> None:
    assert safe_divide(6, 3) == 2.0


def test_safe_divide_negative_and_float() -> None:
    assert safe_divide(-7.5, 2.5) == -3.0


def test_safe_divide_by_zero_raises_zero_division_error() -> None:
    with pytest.raises(ZeroDivisionError):
        safe_divide(1, 0)


def test_safe_divide_by_zero_float_raises_zero_division_error() -> None:
    with pytest.raises(ZeroDivisionError):
        safe_divide(1.0, 0.0)
