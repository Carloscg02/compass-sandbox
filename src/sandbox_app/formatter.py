"""Formatting helpers for sandbox statistics and summaries."""

from __future__ import annotations


def format_number(value: float, precision: int = 2) -> str:
    """Return value formatted with a fixed number of decimal places."""
    if precision < 0:
        raise ValueError("precision must be non-negative")
    return f"{value:.{precision}f}"


def format_summary(stats: dict[str, float | int]) -> str:
    """Return a newline-separated ``key: value`` summary of stats."""
    lines = []
    for key, value in stats.items():
        rendered = format_number(value) if isinstance(value, float) else str(value)
        lines.append(f"{key}: {rendered}")
    return "\n".join(lines)
