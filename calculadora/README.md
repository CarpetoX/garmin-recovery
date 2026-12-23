# Calculadora de WOD y halterofilia

Artefacto privado de Claude: https://claude.ai/artifact/LRKXGKsy4vTHJuRtZKwpjZ (slug `9d42e644-81aa-4f53-bc34-095b7d36ff90`). Lo pidió el atleta el 23/12/2026 para estimar la pizarra por la mañana, sin pasar por el chat. Aquí está su código.

| Archivo | Qué es |
|---|---|
| `index.html` | Estructura y estilo |
| `app.js` | La página: pizarra, versiones, reloj por rondas, lectura de la hoja y de las fotos |
| `leer.js` | Pasa a datos el texto pegado y lo que Claude lee en las fotos |
| `wod.js` | **Copia** de `garmin_recovery/wod_estimate.py` |
| `halterofilia.js` | **Copia** de `garmin_recovery/lift_estimate.py`; el calentamiento y los mejores singles solo están aquí |
| `comparar.js` | Pasa los mismos casos por las dos copias, para `test_calculadora_v970.py` |
| `copia.js` | Rehace `datos.json`, lo que usa la página si no puede leer la hoja (no va al repositorio) |

## Si cambias algo

1. Si es un método (`wod_estimate.py` o `lift_estimate.py`), haz el mismo cambio en su copia. `python -m unittest test_calculadora_v970` dice en qué no coinciden.
2. PR y CI en verde, como cualquier cambio de código.
3. Rehaz la copia de seguridad: `node calculadora/copia.js`.
4. Publica una versión nueva del artefacto desde un chat de Claude del atleta, sobre la que esté publicada: `index.html`, `app.js`, `leer.js`, `wod.js`, `halterofilia.js` y `datos.json`. Los permisos se conservan. La CI no puede ver si el artefacto está al día: este paso es a mano.

## Qué usa

- La pestaña RPE de la hoja, con el conector Google Sheets del atleta y solo `get_values`: no puede escribir. La lee cada vez que se abre, así que un entreno cuenta en cuanto se registra, sin esperar al Sync.
- Claude, para leer hasta 4 fotos o capturas a la vez; gasta del plan del atleta. Escribir o tocar los movimientos no gasta.
- Declaración del artefacto: `{"mcp":{"servers":[{"server":"Google Sheets","tools":["get_values"]}]},"sample":{"images":true}}`.

No mira turno, sueño ni dolor, y lo dice: eso lo añade el chat.
