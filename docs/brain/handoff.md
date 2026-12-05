# Handoff: `compass-sandbox`
- **Estado Actual**: Repositorio sandbox inicializado para pruebas piloto VPS.
- **Cambio Reciente**: Añadidas `subtract(a, b)` y `multiply(a, b)` con type hints en `src/sandbox_app/calculator.py`; tests nuevos en `tests/test_operations.py` (sin tocar `tests/test_calculator.py`).
- **Verificación**: `pytest -q` (6 passed) y `ruff check src tests` (OK). `compass check` no disponible en el entorno.
- **Siguiente Paso**: Recibir la próxima tarea de prueba desde Telegram o CLI.
