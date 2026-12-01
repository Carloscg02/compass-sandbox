# ADR 0001: Persistir el historial de cálculos en archivos JSON

- **Estado**: Aceptado
- **Fecha**: 2026-12-01
- **Contexto**: El historial de cálculos debe sobrevivir a los reinicios de la
  aplicación. El repositorio es un sandbox minimalista y no debe incorporar
  dependencias externas sin una necesidad clara.

## Decisión

Persistir el historial en un archivo JSON mediante la biblioteca estándar de
Python (`json`, `pathlib`, `tempfile`). Cada cálculo se guarda como un registro
con operación, operandos, resultado y marca de tiempo UTC. Las escrituras son
atómicas (`os.replace` sobre un archivo temporal) para no corromper el historial
ante interrupciones.

## Alternativas consideradas

| Alternativa | Motivo de descarte |
|---|---|
| SQLite | Aporta transacciones y consultas que el historial pequeño no necesita; añade complejidad operativa (esquema, migraciones). |
| Dependencia externa (ORM, base documental, etc.) | Contradice el objetivo de mantener el sandbox sin dependencias y aumenta la superficie de mantenimiento. |

## Consecuencias

- El historial es legible e inspeccionable con cualquier editor de texto.
- No se añaden dependencias al proyecto.
- Un archivo JSON corrupto o ilegible se trata como historial vacío; la
  siguiente escritura lo reemplaza por un documento válido.
- El enfoque es adecuado para volúmenes pequeños. Si el historial crece mucho o
  se necesitan consultas concurrentes, se reevaluará SQLite.
