"""Minimal sandbox package for Compass Factory VPS pilot tests."""

from sandbox_app.calculator import Calculator, add
from sandbox_app.history import CalculationHistory, CalculationRecord

__all__ = ["CalculationHistory", "CalculationRecord", "Calculator", "add"]
