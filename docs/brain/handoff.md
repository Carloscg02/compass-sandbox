# Handoff: `compass-sandbox`
- **Estado Actual**: Repositorio sandbox inicializado para pruebas piloto VPS (`calculator.py` y `stats.py` en `src/sandbox_app/`).
- **Cambio Reciente**: Añadido módulo `src/sandbox_app/stats.py` con `mean(values)`, `median(values)` y `safe_divide(a, b)` (type hints y manejo explícito de `ValueError`/`ZeroDivisionError`); tests unitarios en `tests/test_stats.py`.
- **Verificación**: `pytest -q` (21 passed) y `ruff check src tests` (OK). `compass check` no disponible en el entorno.
- **Siguiente Paso**: Recibir la próxima tarea de prueba desde Telegram o CLI.
