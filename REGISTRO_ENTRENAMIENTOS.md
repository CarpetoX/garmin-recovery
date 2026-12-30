# Registro de entrenamientos y RPE (para Claude)

Cómo se apuntan los entrenamientos que el atleta cuenta hablando o por escrito, para que todos los informes los lean igual.
Los datos objetivos (tiempo, FC, carga) llegan solos desde Garmin e Intervals.icu; lo que se registra aquí es lo que el reloj no sabe:
**qué se hizo, con qué cargas, qué resultado y qué RPE**.

## Dónde se registra (V9.63)

Todo se registra por el chat. La página de Claude «Registro Garmin Recovery» se retiró el 22/12/2026 por decisión del atleta; lo que se guardó desde ella se conserva (`source: "página de registro"`).

**Desde un chat sin el repositorio a mano** (por ejemplo, el de la encuesta al despertar), los registros que no son entrenos van a la pestaña **`Registros`** de la hoja, con el conector de Google Sheets, y GitHub los pasa a los JSON en el siguiente ciclo (`registros_hoja.py`; una fila ya importada no se repite). Seis columnas: `ID registro | Fecha | Hora | Tipo | Datos JSON | Registrado`. Fechas y horas, con un apóstrofo delante (`'2026-12-23`, `'08:50`), para que la hoja no las convierta en números. El ID, único: `sen-chat-20261223-0850`.

| Tipo | Datos JSON |
|---|---|
| `sensaciones` | `{"answers":{"recuperacion":"7","sueno":"Bien","cansancio":"Fresco","agujetas":"Leves","molestias":"Ninguna"},"moment":"al despertar","zones":["Piernas"],"note":""}` (respuestas siempre entre comillas) |
| `peso` | `{"weight_kg":88.6,"fat_pct":18.2,"note":"en ayunas"}` |
| `descanso` | `{"note":"Descanso"}` |
| `sueno` | `{"horas":4.2,"puntuacion":62,"inicio":"09:06","fin":"13:38","contexto":"day_sleep","note":""}` |
| `test` | `{"test":"fran","value":252,"scaled":"","note":""}` |
| `clasificacion` | `{"movimiento":"remo renegado","grupos":["tiron"]}` |

Con el repositorio a mano se guarda directamente en los JSON, como se explica más abajo. Los entrenos van siempre a la pestaña `RPE`.

## Movimientos nuevos: preguntar cómo se clasifican (V9.35)

Si el atleta cuenta un movimiento que no está en `catalogo_ejercicios.json` ni lo reconoce `weekly_checks.wod_groups` (devuelve `("?",)`), **pregúntale cómo contarlo** en el equilibrio: tirón, empuje, pierna (rodilla), bisagra, olímpico (solo con barra), core, brazos, varios a la vez o que no cuente. Nunca lo cuentes como «otro». Guarda su respuesta en `clasificacion_movimientos.json` (`{"movimientos": {"<nombre normalizado>": {"nombre": ..., "grupos": [...], "registrado": "AAAA-MM-DD"}}}`; lista vacía = no cuenta), directo a `main`. Reglas ya decididas: mancuernas y kettlebell nunca son olímpicos (snatch y clean con mancuerna = tirón); burpees = empuje; wall ball y thruster = pierna + empuje; devil press = tirón + empuje; SDHP = tirón; toes to bar = core + tirón.

## Dónde

Hoja de Google «RPE CrossFit - Registro», pestaña **`RPE`**, columnas A–H (una fila por actividad):

| Col. | Campo | Contenido |
|---|---|---|
| A | Fecha | `AAAA-MM-DD` de la actividad |
| B | ID actividad | ID exacto de Intervals (`i197499385`). Sin ID la fila se ignora |
| C | Actividad | Nombre corto: `Tipo - ejercicio o formato` (p. ej. `WOD AMRAP 12 min - carrera / swing`) |
| D | RPE | Número de 0 a 10; admite medios (`8,5`). Solo el que dice el atleta |
| E | Sensaciones | Lo que cuenta antes de entrenar (`Cansado antes; sin dolor`). Vacío si no dice nada |
| F | Notas | 1–3 frases: formato, cargas, resultado, tiempo Garmin y, si hay, tiempo oficial |
| G | Registrado | Fecha en que se apunta (hoy) |
| H | Detalle JSON | Estructura de la sesión (ver abajo); vacío si no hay detalle |

## Flujo cuando el atleta cuenta un entrenamiento

1. **Identificar la actividad.** Busca las actividades de ese día (Intervals / `activities.csv` / `app/readiness_v3.json → sessions_28d`) y propón qué dictado corresponde a cada ID (hora, duración, tipo). Si hay duda, pregunta antes de escribir. Sin actividad sincronizada no se escribe: se espera al siguiente Sync.
2. **Montar la fila** con las ocho columnas. El calentamiento, la técnica y cada bloque con RPE propio son filas aparte si Garmin los registra como actividades distintas.
   **Si Garmin lo grabó todo en una sola actividad** (p. ej. técnica y después el WOD), se escribe una fila por parte **con el mismo ID** y, en el Detalle JSON de cada una, `"segment":{"start_s":…,"end_s":…}` con los segundos del cronómetro de Garmin, sin pausas (minuto 40:20 → `2420`). Todas las filas de ese ID llevan su tramo; la parte sin RPE va con la columna D vacía. Así el sRPE usa solo los tramos con RPE, el WOD muestra los minutos y la FC de su tramo, y el ID repetido no se avisa como duplicado (V8.10).
   **Hitos** (primer bar muscle up, primer HSPU estricto…) hechos fuera del WOD y de la técnica pero el mismo día y sin actividad propia: fila más con el mismo ID, `Actividad` = `Hito - <logro>`, RPE vacío y en el JSON `"type":"skill","outside_segments":true,"milestone":"<logro>"` con `exercise`, `reps` y si fueron enlazados (`unbroken`). No lleva tramo ni cuenta en el sRPE; sale con 🏅 en «Técnica y otras» (V8.11).
   **Benchmarks** (V8.13): si el atleta dice que una sesión o un single es benchmark (prueba de referencia), en el Detalle JSON va `"benchmark":"<nombre estable>"` (mismo nombre cada vez que se repita, p. ej. `"Chin up lastrado 1RM"`); para una carga máxima, `"benchmark_load_kg"`. Un WOD idéntico repetido (mismo nombre de actividad) ya sale solo en «Entrenos → Progreso».
   **Kg de los WOD** (V9.14): la pestaña Rendimiento suma los kg de un WOD solo si el Detalle JSON los declara en una clave que acabe en `volume_kg` (p. ej. `performed.totals.power_clean_volume_kg`, `performed.db_volume_kg`); si hay `"wod_volume_kg"` en la raíz del Detalle JSON, ese es el total del WOD y no se suman los parciales (V9.14.2; 0 = WOD solo con peso corporal o máquinas): repeticiones hechas × carga del implemento (una mancuerna o kettlebell cuenta su peso; dos, las dos; balón de wall ball, su peso). Sin peso corporal ni máquinas.
  **Tests de referencia** (V9.13): si el WOD es uno de los tests (`fran`, `grace`, `helen`, `remo_500`, `cindy`, `jackie`, `karen`, `remo_2000`, `dominadas_max`, `sentadilla_3rm`, `peso_muerto_3rm`, `banca_3rm`), se añade `"benchmark":"<clave>"` al Detalle JSON, con `finish_time_seconds` (por tiempo), `performed.total_reps` (Cindy: rondas × 30 + extra) o `benchmark_load_kg` (por carga), y `"scaled":"<qué cambió>"` si no fue Rx. La app lo compara con la vez anterior y avisa de la prueba aeróbica que toca.
  **Repeticiones en reserva** (V9.12): si el atleta dice cuántas le quedaban en una serie, va en esa serie como `"rir": 3` (o `"rir": "3-4"`, o `"set_rpe": 9`); si solo lo dice de la serie más pesada, vale `"top_set_rir"` en el ejercicio. La app calcula entonces el 1RM con reps + RIR (aproximado si el RIR es mayor de 2; se ignora por encima de 4) y las cargas orientativas. Nunca se deduce del RPE de la sesión.
  **RPE de la serie más dura** (V9.62): en cada sesión de fuerza u olímpicos, el ejercicio principal lleva `"top_set_rpe"`. Si el atleta no lo dice, pregúntalo una vez («¿RPE de la serie más dura de peso muerto?»); si no contesta, se omite y nunca se copia del RPE de la sesión. Con RPE ≥ 8 en un ejercicio de piernas, bisagra u olímpico con barra, la app avisa de 24–48 h sin piernas pesadas (V9.60).
  **Rx o escalado y qué frenó** (V9.62): en cada WOD, `"performed":{"rx":true|false}` (si se escaló, qué cambió en `"scaling":{"note":"…"}`) y `"limiting_factor"`: `"respiración"`, `"agarre"`, `"fuerza"` o `"técnica"`, o una lista si fueron dos. Pregúntalo con opciones cuando no lo diga; si no contesta, se omite. La app lo enseña en cada WOD y, con 5 o más, qué frena más; también sirve para estimar WOD parecidos.
  **Sesión sin grabar entera** (V9.9): si el reloj no grabó la sesión completa (p. ej. se le dio a iniciar al acabar el WOD), la fila va con el ID de lo que sí se grabó y en el Detalle JSON `"recording":{"complete":false,"actual_seconds":<duración real en s>}`. El sRPE usa entonces RPE × la duración real y la tarjeta del WOD muestra esos minutos sin FC (la grabada no es la del WOD). Solo para una actividad con una sola fila; una FC estimada va en `hr_estimate` con `"estimated":true`, nunca como medida. Si se sabe qué parte grabó el reloj, añade `"recorded_part":"after"` (se puso en marcha al acabar) o `"before"` (se paró antes de acabar): la app busca la FC del WOD en la FC de todo el día de Garmin (V9.11).
  **Tramos sugeridos** (V8.13): si «Entrenos» muestra «¿Dos partes en una actividad?», es una propuesta por la FC; solo se parte la actividad (filas con `segment`) cuando el atleta lo confirma.
   **Foto de la pizarra**: el atleta la manda en el chat; Claude lee movimientos, formato, time cap y cargas prescritas y solo pregunta lo que no está en la foto (cargas reales, resultado, RPE).
3. **Añadir al final** de la pestaña. Si ya existe una fila con ese ID, se actualiza esa fila tras avisar; nunca se borran filas.
4. **Releer la fila escrita** y confirmar al atleta con un resumen de una línea. Recordar que entra en el informe del siguiente ciclo (Sync de las 08:30, 16:45 o 22:45; para el cierre nocturno, antes de las 22:45).

## Reglas de calidad

- **No inventar.** Carga que no se dijo = `null` en el JSON y se anota en las notas. Series por carga sin confirmar se dejan como «pendientes».
- **Marcar interpretaciones** del dictado («167,5 kg interpretado de transcripción oral») y lo no confirmado («desglose de las 35 repeticiones extra no confirmado»).
- **No mezclar medidas:** cronómetro oficial del WOD y tiempo grabado por el reloj se guardan los dos.
- **Unidad de carga explícita:** `kg_total_barra`, `kg_total_dos_mancuernas` (con `load_per_dumbbell_kg`), `kg_indicado_maquina`, `peso_corporal`. Las cargas de máquina no son comparables con la barra.
- **RPE:** solo el que dice el atleta; si lo da por bloque, cada bloque con el suyo y en la columna D el del bloque principal. No estimar 1RM desde el RPE.
- **Sesión sin puntuar:** si el atleta no quiere dar RPE (calentamiento, técnica o un bloque suave), la columna D queda vacía, `"rpe": null` en el JSON y las notas dicen «Sin RPE: sesión no puntuada por decisión del atleta». Nunca se pone 1 como marcador.
- **Nombre del ejercicio del catálogo** (V9.8): usar el nombre canónico de `catalogo_ejercicios.json` (p. ej. «press inclinado con mancuernas», no «press banca inclinado con mancuernas»). Si el ejercicio no está, se usa el nombre dictado y, si es el mismo que uno del catálogo con otro nombre, se añade a sus `aliases`; si es distinto, se añade como ejercicio nuevo. El historial agrupa por el nombre canónico y conserva el original. Lastre: `lastre_kg`.
- **Unilaterales:** confirmar con el atleta si la carga y las repeticiones son por pierna/brazo y si se hicieron ambos lados. Repeticiones por lado: `reps` y `reps_per_side` iguales y `side_count: 2`; la app suma los kilos de los dos (V9.81). Repeticiones totales alternando: `reps` con el total y `reps_per_leg` con la mitad, y no se doblan. Las reverse lunges con una mancuerna en cada mano son progresión del goblet: «goblet reverse lunge», `kg_mancuerna`, con la carga total (2×20 = 40) y `implements: 2`.
- **Sensaciones diarias** (cansancio, agujetas, estrés, ánimo) no van a esta hoja: se guardan con la encuesta de sensaciones en `sensaciones_registro.json` (ver abajo). La columna E es solo para lo previo a esa sesión.

## Detalle JSON (esquema v1)

Siempre `"schema_version":1`, `"source":"user_in_chat"`, `"type"` (`strength`, `metcon`, `mixed_strength`, `warmup`, `skill`, `aerobic`), `"garmin_activity_id"`, `"rpe"` y `"recorded_garmin_minutes"` cuando se conozcan.

- **strength:** `exercises:[{name, load_unit, sets:[{reps, load_kg, interval_seconds?}]}]`; series repetidas con `count`; `top_set_rpe` en el ejercicio principal (V9.62). Opcional: `total_sets`, `total_reps`, `bodyweight_kg_morning`, `notes`.
- **metcon:** `format` (AMRAP, EMOM, For Time, 21-15-9…), `duration_minutes` o `time_cap_*`, `prescribed_round:[{name, reps, load_kg}]`, `performed:{rounds_complete, extra_reps, totals, rx}`; en For Time, `finish_time_seconds`. `limiting_factor`: qué frenó (V9.62). Para que el WOD cuente en la estimación (V9.66): en un AMRAP, hasta dónde llegó en la última ronda (`partial_round:[{name, reps}]`, o `extra_reps:0` si acabó justo); si no terminó un For Time, `"completed":false`, el tope y lo que hizo; en `prescribed_round` o `exercises`, las repeticiones o la distancia de cada movimiento (`reps_scheme:[21,15,9]` si cambian por serie).
- **WOD por parejas** (V9.72): un metcon con `"team":"parejas"` y, en cada movimiento de `prescribed_round`, `"split":"a repartir"` (trabaja uno mientras el otro descansa) o `"split":"juntos"`. La ronda, `rounds_complete`, `partial_round`, `finish_time_seconds` y `team_totals` son de los dos; `performed.totals` y `wod_volume_kg`, solo del atleta. Pregunta quién empezó y de cuántas repeticiones eran las series: con eso sale su parte, y se le confirma. Si dice que su compañero iba más lento o más rápido que él, `"partner_pace"`: 1.2 o 0.8. Sin el nombre del compañero: el repositorio es público. Si es todo a repartir y consta hasta dónde llegaron, sirve para estimar otros por parejas; en su ritmo individual no cuenta.
- **Series de aproximación** (V9.80): en `"warmup_sets":[{reps, load_kg}]` del ejercicio, con las repeticiones de cada una (en un complex, las de todos sus movimientos) y `"bar_empty":true` en las de barra vacía. La app suma sus kilos, pero no las cuenta como series, marcas ni 1RM. Pregunta las repeticiones si no las dice: `warmup_loads_kg`, solo con cargas, no suma. `verified_volume_kg` es lo de `sets`, sin la aproximación: la suma la app, y a mano se contaría dos veces.
- **mixed_strength:** `blocks:[{name, rpe, exercises|working_sets}]`.
- **warmup / skill:** `exercise`, `rpe`, `notes`.
- **aerobic** (carrera, V8.8): `exercise` («carrera»), `rpe`, `distance_km` dictada y, si se quiere, `recorded_distance_km` y `recorded_garmin_minutes`. Nombre en la columna C: `Carrera - 8 km`. El ritmo, la cadencia, la zancada, el desnivel y los parciales los pone Garmin solo; no se dictan. Si la carrera solo está en Garmin (anterior al 6/10/2026, sin ID de Intervals), su RPE no va en la hoja —una fila sin actividad de Intervals detiene la cadena—: se guarda en `manual_run_overrides.json` por ID de Garmin.

Ejemplo mínimo (metcon):

```json
{"schema_version":1,"source":"user_in_chat","type":"metcon","format":"AMRAP","garmin_activity_id":"i197353076","duration_minutes":12,"rpe":9,"prescribed_round":[{"name":"carrera","distance_m":200},{"name":"kettlebell swing americano","reps":20,"load_kg":24},{"name":"sit-ups","reps":20}],"performed":{"rounds_complete":4,"extra_distance_m":200,"rx":true},"limiting_factor":"agarre"}
```

## Texto para las instrucciones del Proyecto

```
Registro de entrenamientos: cuando el usuario cuente un entrenamiento o un RPE, apúntalo en la hoja «RPE CrossFit - Registro», pestaña RPE (columnas Fecha, ID actividad, Actividad, RPE, Sensaciones, Notas, Registrado, Detalle JSON), siguiendo REGISTRO_ENTRENAMIENTOS.md del repositorio. Primero empareja el dictado con la actividad por su ID exacto (pregunta si hay duda), añade una fila por actividad sin borrar nada, no inventes cargas ni RPE, marca lo no confirmado, relee la fila y confirma en una línea.
```

## Peso corporal

Cuando el atleta dicte o muestre una pesada: añade una fila en la pestaña **`Peso`** (Fecha, Hora, Peso kg, Grasa %, Músculo kg, Agua %, Fuente, Notas) y una entrada en `peso_registro.json` del repositorio (la app lee de ahí). Solo valores reales; lo calculado a partir de diferencias se marca como `derivado`.

## Días de descanso

Desde el 19/12/2026 los días de turno MT son de descanso automáticamente (V9.31): no hace falta registrarlos.

Cuando el atleta diga que un día ha sido de descanso («hoy descanso»): añade una entrada en `descansos_registro.json` del repositorio (`{"date": "AAAA-MM-DD", "source": "dictado en el chat", "registered": "<hoy>", "note": "..."}`), sin fila en la hoja RPE (no hay ID de actividad). Solo esos días cuentan como descanso en la app y los informes; un día sin registro sigue sin demostrar descanso. Si ese día acaba teniendo sesiones sincronizadas, la app lo marca como conflicto y no lo cuenta: pregunta al atleta.

## Encuesta de sensaciones

**Cuándo:** cada vez que el atleta mande sus entrenamientos del día, si ese día aún no hay encuesta, envíale la encuesta en la misma respuesta en que empiezas a registrarlos (preguntas con opciones, no texto libre). También cuando la pida («encuesta de sensaciones») o cuente cómo llega. Una vez al día basta; en un día de descanso confirmado también se puede hacer.

Pregúntale con opciones cerradas y guarda la respuesta en `sensaciones_registro.json` con `garmin_recovery.sensations.record(root, fecha, respuestas, time="HH:MM", note=...)`:

Para que sea fiable, **siempre las mismas preguntas, con el mismo texto y en el mismo orden** (`sensations.QUESTIONS`), con la etiqueta de cada opción y su descripción como ancla:

| Pregunta (texto exacto) | Clave | Opciones (nivel 0 → 3) · descripción |
|---|---|---|
| ¿Cómo sientes que dormiste anoche? | `sueno` | Muy bien («Descansado, sin despertares») · Bien («Bien, algún despertar») · Regular («Regular, me cuesta arrancar») · Mal («Mal, apenas descansé») |
| Antes de entrenar hoy (o ahora, si no entrenas), ¿cuánta fatiga general notas? | `cansancio` | Fresco («Ninguna, fresco») · Algo cansado («Ligera, no afecta») · Cansado («Clara, me pesa») · Muy cansado («Mucha, agotado») |
| ¿Agujetas o dolor muscular? | `agujetas` | Nada («Ninguna») · Leves («Se notan, no molestan») · Moderadas («Molestan al moverme») · Fuertes («Limitan el movimiento») |
| ¿Molestias en articulaciones o tendones (no agujetas)? | `molestias` | Ninguna («Ninguna») · Leves («Se notan, no limitan») · Moderadas («Limitan algún ejercicio») · Fuertes («Duelen al entrenar») |
| ¿Estrés de trabajo o vida hoy? | `estres` | Bajo («Bajo, tranquilo») · Normal («Normal») · Alto («Alto, me pesa») · Muy alto («Muy alto, me desborda») |
| ¿Ánimo en general (aparte del entreno)? | `animo` | Muy bueno («Muy bueno») · Bueno («Bueno») · Regular («Regular») · Malo («Malo») |
| ¿Ganas de entrenar hoy? | `motivacion` | Con muchas ganas («Muchas») · Normal («Normales») · Pocas ganas («Pocas») · Sin ganas («Ninguna») |

- **Periodo de referencia:** cómo estaba **antes de entrenar hoy** (o ahora si no entrena); el sueño, la última noche. Nunca «en general».
- **Momento:** guardar `moment` = `antes del entreno`, `después del entreno` o `sin entreno`. Lo más fiable es responder por la mañana, antes de entrenar; si responde tras la sesión, se marca y la lectura lo advierte.
- **Completa:** las 7 preguntas siempre; el índice solo se calcula con la encuesta completa. Zonas solo si hay agujetas o molestias (respuesta libre, `zones=[...]`).
- **No mostrar** las respuestas de días anteriores antes de contestar (evita anclarse).
- **Cuándo:** al meter el entrenamiento del día, lanzarla siempre completa (salvo que ya exista la de ese día).
- **Tandas:** 1) sueño, cansancio, agujetas, molestias; 2) estrés, ánimo, ganas, zonas (si hay agujetas o molestias); 3) contexto: alimentación, hidratación, alcohol y, si ya entrenó, rendimiento percibido. Si registra un entreno, además, el dolor durante la sesión (apartado siguiente).

Preguntas de **contexto** (`sensations.CONTEXT`): ayudan a explicar el día y aparecen en la lectura, pero **no entran en el índice de bienestar**:

| Pregunta (texto exacto) | Clave | Opciones (nivel 0 → 3) · descripción |
|---|---|---|
| ¿Cómo comiste ayer (cantidad y calidad)? | `alimentacion` | Bien («Suficiente y de calidad») · Normal («Lo habitual») · Regular («Poco o desordenado») · Mal («Muy poco o muy mal») |
| ¿Cuánto bebiste ayer? | `hidratacion` | Bien («Bebí de sobra») · Normal («Lo habitual») · Poco («Menos de lo normal») · Muy poco («Casi nada») |
| ¿Tomaste alcohol ayer? | `alcohol` | Nada («Sin alcohol») · Una bebida («Una cerveza o copa») · Dos o tres («Dos o tres bebidas») · Más de tres («Más de tres bebidas») |
| ¿Cómo te salió el entreno de hoy frente a lo que esperabas? | `rendimiento` | Mejor de lo esperado («Me sentí fuerte y rápido») · Como esperaba («Normal para mí») · Peor de lo esperado («Me costó más de lo normal») · Mucho peor («Muy por debajo de lo normal») |
- **Normalidad personal:** con 10 encuestas, la lectura compara cada respuesta con tu media y desviación (no con umbrales fijos); antes, se indica «calibrando». También señala si el sueño percibido no coincide con la puntuación de Garmin.

Una encuesta por momento del día (si se repite a la misma hora, se sustituye). Se ve en el informe visual (sección Sensaciones: hoy y matriz de 14 días). Es descriptiva: no entra en los modelos de recuperación. Lo que diga sobre una sesión concreta sigue yendo en la columna «Sensaciones» de la hoja RPE.


**Zonas de molestia con lado (V9.8).** Si hay molestias, se ofrecen las zonas de `sensations.ZONE_OPTIONS` (rodilla derecha / izquierda, hombro derecho / izquierdo, codo, antebrazo, muñeca, tobillo, cadera, espalda baja, espalda alta, cuello) y, si el atleta dice otra, se guarda tal cual. `record()` normaliza «rodilla dcha» → «Rodilla derecha»; una articulación sin lado se queda sin lado y el panel la cuenta como «sin indicar lado».

## Dolor durante el entreno (V9.69)

Decisión del atleta (23/12/2026): se pregunta **solo al registrar un entreno**, en la misma tanda que el RPE, nunca por la mañana. La encuesta pregunta por las molestias de *antes* de entrenar y ese día un antebrazo «sin molestias» le dolió a mitad de la sesión: la app no se enteró.

| Pregunta (texto exacto) | Opciones (nivel 0 → 3) · descripción |
|---|---|
| ¿Te ha dolido algo durante el entreno? | Nada («Nada») · Leve («Se nota, pero no cambio nada») · Moderado («Bajo la carga, el ritmo o las repeticiones») · Fuerte («Paro o dejo el movimiento») |
| ¿Dónde? | Zonas con lado de `sensations.ZONE_OPTIONS` (desde V9.69, también antebrazo) o la que diga |
| ¿Con qué movimiento empezó? | Los movimientos de la sesión que acaba de contar |

- Va en la misma entrada de la encuesta: `sensations.record(root, día, respuestas, time=…, pain=[{"zona": "Antebrazo izquierdo", "nivel": "Moderado", "movimiento": "power clean"}])`. **Sin dolor, `pain=[]`**: hay que guardarlo, porque es lo que quita el recordatorio. Si no se preguntó, se omite `pain`.
- Si la encuesta de ese día ya estaba hecha, se guarda con `respuestas={}` y la hora de ese momento: no la sustituye.
- Desde un chat sin el repositorio, en la fila `sensaciones` de la pestaña `Registros`: `"answers":{}` y `"dolor_entreno":[{"zona":"Antebrazo izquierdo","nivel":"Moderado","movimiento":"power clean"}]` (o `[]`).
- No es una agujeta ni entra en el índice de bienestar, los modelos o la decisión del día. Si ya lo ha contado al dictar el entreno, no se le vuelve a preguntar.
- **Qué hace la app** (`discomfort.open_pain`): enseña qué adaptar de la pizarra en Hoy, en el informe y en `app/readiness_v3.json → pain`, hasta que **entrene esa zona sin dolor** o, como tope, 3 días si fue leve, 7 si moderado y 14 si fuerte. No sale en el aviso del móvil (decisión del atleta).

## Tests de referencia

Cada 6–8 semanas, el atleta repite pruebas fijas para medir progreso real. Cuando diga un resultado («test Fran 4:12», «remo 500 m 1:38», «3RM sentadilla 150»), guárdalo con `garmin_recovery.coaching.record_test(root, fecha, test, valor, note=..., scaled=...)` en `tests_registro.json` y confírmalo; también puede ir su fila normal en la hoja RPE si es una sesión de Garmin.

| Clave | Prueba | Valor |
|---|---|---|
| `fran` | 21-15-9 thrusters 43 kg + dominadas | segundos |
| `grace` | 30 clean & jerk 61 kg | segundos |
| `helen` | 3 rondas: 400 m carrera, 21 swings 24 kg, 12 dominadas | segundos |
| `remo_500` | 500 m de remo | segundos |
| `dominadas_max` | dominadas estrictas seguidas | repeticiones |
| `sentadilla_3rm` / `peso_muerto_3rm` / `banca_3rm` | 3 repeticiones máximas | kg |

Si se hace con otra carga o variante, guárdalo con `scaled` («thrusters 35 kg»): solo se compara con la misma versión. El panel (Progreso) muestra la última marca, el cambio frente a la anterior y avisa cuando toca repetir (≥ 56 días).


## Mini-encuesta al despertar (V9.43, cinco preguntas desde V9.62)

Si el usuario cuenta cómo se ha levantado antes de entrenar o de ir al turno, guárdalo como encuesta aparte con `moment="al despertar"`: `sensations.record(root, día, {"recuperacion": 7, "sueno": …, "cansancio": …, "agujetas": …, "molestias": …}, time=hora, zones=[…], moment="al despertar")`. Cuatro llevan las mismas etiquetas que la encuesta completa; la nueva es **«¿Cómo de recuperado te sientes ahora, de 0 a 10?»** (0 = agotado, sin recuperar; 10 = recuperado del todo, con energía), un número entero.

- Es la respuesta con la que se comprueba si la puntuación de la mañana acierta (15 mañanas para el primer veredicto). Si contesta después de empezar a entrenar ese día, se guarda pero no cuenta para eso.
- No la deduzcas de otras respuestas ni la preguntes por la tarde como si fuera de la mañana.
- No sustituye a la encuesta completa: si ese día hay una completa, es la que representa el día, aunque la mini-encuesta se guarde más tarde.
- Cada mañana, el aviso de la app pregunta cómo se ha levantado y abre el chat de la encuesta, donde le espera un formulario (V9.64): 08:35 con M, MT, TN o libre; tras una TN, cuando el reloj confirma que se ha despertado. Las instrucciones de ese chat están en `claude/encuesta-despertar.md`, en el proyecto de Claude.
