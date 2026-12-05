"""Simple statistics utilities for testing autonomous SDD cycles."""

from __future__ import annotations

from collections.abc import Iterable, Sequence


def mean(values: Sequence[float] | Iterable[float]) -> float:
    """Return the arithmetic mean of values."""
    items = list(values)
    if not items:
        raise ValueError("mean() requires at least one value")
    return sum(items) / len(items)


def median(values: Sequence[float] | Iterable[float]) -> float:
    """Return the median of values without mutating the input."""
    items = sorted(values)
    if not items:
        raise ValueError("median() requires at least one value")
    middle = len(items) // 2
    if len(items) % 2 == 1:
        return float(items[middle])
    return (items[middle - 1] + items[middle]) / 2


def safe_divide(a: float, b: float) -> float:
    """Return a divided by b, rejecting zero divisors."""
    if b == 0:
        raise ZeroDivisionError("cannot divide by zero")
    return a / b
