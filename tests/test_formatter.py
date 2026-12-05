"""Tests for sandbox_app.formatter."""

import pytest

from sandbox_app.formatter import format_number, format_summary


@pytest.mark.parametrize(
    ("value", "precision", "expected"),
    [
        (3.14159, 2, "3.14"),
        (3.14159, 0, "3"),
        (2.5, 1, "2.5"),
        (1.0, 3, "1.000"),
        (-1.234, 2, "-1.23"),
        (0.0, 2, "0.00"),
    ],
)
def test_format_number(value: float, precision: int, expected: str) -> None:
    assert format_number(value, precision) == expected


def test_format_number_uses_two_decimals_by_default() -> None:
    assert format_number(1.5) == "1.50"


def test_format_number_negative_precision_raises_value_error() -> None:
    with pytest.raises(ValueError):
        format_number(1.0, -1)


def test_format_summary_mixed_int_and_float() -> None:
    stats: dict[str, float | int] = {"count": 3, "mean": 2.5}
    assert format_summary(stats) == "count: 3\nmean: 2.50"


def test_format_summary_formats_floats_with_two_decimals() -> None:
    assert format_summary({"total": 1.0}) == "total: 1.00"


def test_format_summary_preserves_insertion_order() -> None:
    stats: dict[str, float | int] = {"b": 2, "a": 1, "c": 3}
    assert format_summary(stats) == "b: 2\na: 1\nc: 3"


def test_format_summary_empty_dict_returns_empty_string() -> None:
    assert format_summary({}) == ""
