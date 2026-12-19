# Reglas para Claude en este repositorio

- **Código, nunca directo a `main`.** Cualquier cambio de código, pruebas, workflows o documentación técnica va en una rama y un PR. Solo se fusiona con la CI (`garmin-ci.yml`) en verde, y después se comprueba con un Sync real.
- **Directo a `main` solo los registros del atleta:** `sensaciones_registro.json`, `descansos_registro.json`, `peso_registro.json`, `shift_calendar.json`, `clasificacion_movimientos.json` (cómo cuenta el atleta cada movimiento) y `app/analisis_ia.md` (tarea del informe). Un commit por registro, con `git pull --rebase` antes de subir.
- **Una sesión de código a la vez.** Antes de empezar, `git pull` y mira si hay ramas o PR abiertos de otra sesión (`gh pr list`); si los hay, no toques los mismos archivos hasta que se fusionen.
- **Pruebas con `unittest`**, no `pytest` (la CI ejecuta `python -m unittest`). `ruff check .` limpio antes del PR.
- Detalle de operación y migración: `MAINTENIMIENTO.md`. Registro de entrenamientos: `REGISTRO_ENTRENAMIENTOS.md`.
