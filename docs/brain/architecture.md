# Arquitectura de `compass-sandbox`

## 1. Estilo Arquitectonico
Paquete Python minimalista en `src/sandbox_app/` para pruebas piloto de `compass-factory`.

## 2. Verification Commands
- **Unit & Integration Tests (In-Loop TDD)**: `pytest -q`
- **Static / Lint Gate**: `ruff check src tests`
- **E2E / Browser UI Tests (Optional)**: `PYTHONPATH=src python3 -m sandbox_app.smoke`
