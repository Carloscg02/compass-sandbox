"""Simple calculator utilities for testing autonomous SDD cycles."""

from __future__ import annotations

import os

from sandbox_app.history import CalculationHistory, CalculationRecord


def add(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


class Calculator:
    """Calculator that can persist every operation to a history file."""

    def __init__(
        self,
        history: CalculationHistory | None = None,
        *,
        history_path: str | os.PathLike[str] | None = None,
    ) -> None:
        if history is not None and history_path is not None:
            raise ValueError("Provide either history or history_path, not both.")
        if history is not None:
            self._history = history
        elif history_path is not None:
            self._history = CalculationHistory(history_path)
        else:
            self._history = None

    def add(self, a: float, b: float) -> float:
        """Return the sum of two numbers, recording it when history is enabled."""
        result = add(a, b)
        if self._history is not None:
            self._history.add("add", (a, b), result)
        return result

    @property
    def history(self) -> list[CalculationRecord]:
        """Return the persisted calculation history, oldest first."""
        if self._history is None:
            return []
        return self._history.all()
