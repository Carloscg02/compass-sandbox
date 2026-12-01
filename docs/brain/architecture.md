# Arquitectura de `compass-sandbox`

## 1. Estilo Arquitectonico
Paquete Python minimalista en `src/sandbox_app/` para pruebas piloto de `compass-factory`.

- `calculator.py`: funciones puras (`add`) y `Calculator`, que registra operaciones.
- `history.py`: `CalculationHistory` y `CalculationRecord`; persisten el historial en JSON con escrituras atómicas (ADR 0001).

## 2. Verification Commands
- **Unit & Integration Tests (In-Loop TDD)**: `.venv/bin/pytest -q`
- **Static / Lint Gate**: `.venv/bin/ruff check src tests`
- **E2E / Browser UI Tests (Optional)**: `N/A`
