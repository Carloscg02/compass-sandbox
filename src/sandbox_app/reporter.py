"""Human-readable reports for evaluated expression history."""

from __future__ import annotations

from sandbox_app.evaluator import ExpressionHistory
from sandbox_app.formatter import format_number, format_summary


def build_calculation_report(history: ExpressionHistory) -> str:
    """Return a human-readable report of summary stats and recent calculations."""
    summary = history.summary()
    if summary.count == 0:
        return "No calculations recorded."

    stats: dict[str, float | int] = {
        "count": summary.count,
        "mean": float(summary.mean),
        "median": float(summary.median),
        "min": float(summary.min),
        "max": float(summary.max),
    }
    lines = [format_summary(stats), "", "Calculations:"]
    for entry in history.recent():
        lines.append(f"{entry.expression} = {format_number(float(entry.result))}")
    return "\n".join(lines)
