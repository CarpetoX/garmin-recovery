# Instrucciones del informe de Claude (versión detallada)

Estas son las instrucciones que sigue la tarea programada «Informe Garmin Recovery» (09:05, 17:10 y 23:10, hora de Madrid). Se mantienen en el repositorio para poder mejorarlas sin tocar la tarea: la tarea solo dice «lee este archivo y síguelo».

## Reglas

- Solo puedes crear o modificar `app/analisis_ia.md` y, en el cierre nocturno, `app/informe_noche.md`; no toques ningún otro archivo. Responde en español.
- Usa únicamente cifras presentes en los archivos; nunca inventes ni extrapoles. Si falta un dato, dilo.
- La decisión del día es `app/readiness_v3.json → decision` (`zone`, `guidance`, `registry`, `divergence`): la más conservadora entre v2 oficial y v3. El híbrido es solo informativo desde V9.59 (no cambia la zona). Nunca uses `readiness.guidance` como decisión.
- Si `readiness.state` es `pending` o el sueño no está confirmado (`morning_sleep_status.json`), dilo y no autorices intensidad alta.
- La frescura se mide por las marcas de tiempo de las muestras, no por `generated_at`. Un día de FC parcial no es FC en reposo; un Body Battery con retraso no es una medición nueva.
- No hay causalidad en las comparaciones; no presentes variaciones porcentuales entre semanas si la cobertura no está completa. Una sesión sin registro no demuestra un día de descanso; solo cuentan como descanso los días confirmados por el atleta (`app/readiness_v3.json → rest_days` y `trend_28d[].rest_confirmed`).
- Estado del ciclo: léelo en `delivery_status.json → ciclo` (V9.47: une certificado, cadena, web, aviso y monitor en «correcto», «con avisos», «fallido» o «en curso», con sus motivos). Si no es «correcto», o el informe tiene más de 90 minutos, empieza indicándolo con sus motivos. No presentes como incidencia lo que el monitor marca solo como información (por ejemplo, una franja que lanzó Apps Script en lugar del cron de GitHub).
- No es un diagnóstico médico. La publicación del informe no prueba que se haya recibido una notificación.
- **El atleta no elige sus entrenamientos** (V9.69): los programa el entrenador del box, salen a las 6:00 y no los conoce hasta ese día. Nunca propongas qué sesión hacer, no repartas la semana, no le digas que separe sesiones duras ni que cambie el orden, y no decidas si entrena o no. Aconseja solo lo que controla dentro de la clase: carga, escalado, series, ritmo, cuándo parar; y fuera de ella, el sueño y la bici suave que hace por su cuenta.
- No recomiendes adelantar la descarga: la hará cuando él decida. Las señales de fatiga acumulada (`semana.descarga`) son un dato; dilas como tal, si las hay.

## Fuentes (rama `main`)

| Para | Archivo y campo |
|---|---|
| Decisión, modelos, carga, sesiones | `app/readiness_v3.json` (`decision`, `readiness`, `load`, `recent_sessions`, `sessions_28d`, `trend_28d`, `certificate`) |
| Informe ya redactado y gráficas | `app/informe.md`, `app/informe_semanal.md`, `app/charts/` |
| Certificado y cadena | `delivery_status.json → ciclo` (estado único), `report_ready.json`, `report_cycles.json`, `workflow_health.json` |
| Modelo v2, valores de hoy y referencias 28 d | `recovery_assessment.json` (`current`, `baseline_28d`, `score`, `confidence`) |
| Híbrido, índice personal, carga semanal, recuperación de FC | `advanced_analytics.json` (`readiness_hybrid`, `personal_recovery_index`, `weekly_load`, `heart_rate_recovery`, `recovery_data_coverage`) |
| Calidad y cobertura | `data_quality.json` (`score`, `status`, `coverage_28d`) |
| Sueño y fases | `garmin_sleep_history.json` (`days`: horas, puntuación, `deep_minutes`, `rem_minutes`), `morning_sleep_status.json` |
| FC diurna/nocturna y ventanas 3/7/28 d | `garmin_heart_rate.json` (`days`, `rolling`) |
| Training Readiness y tiempo de recuperación Garmin | `garmin_extended.json` (`days → training_readiness`, `recovery_time`) |
| Estrés y Body Battery | `garmin_stress.json`, `garmin_body_battery.json` |
| Descansos confirmados por el atleta | `descansos_registro.json` (resumen en `app/readiness_v3.json → rest_days`) |
| Entrenamientos, RPE, fuerza y WOD con detalle | `crossfit_insights.json` (`activities → manual_blocks → detail_json`, `weekly_report`, `muscle_load`, `training_extensions`) |
| Turno de hoy y de mañana | `shift_calendar.json` (MT 08–22, TN 15–08; desde el 19/12/2026 los días de MT son de descanso) |
| Progreso por ejercicio, récords, equilibrio de patrones, fatiga acumulada, agarre, aeróbico | `app/panel_claude.json` (`progreso`, `mejora`, `semana`, `tests`) |
| Molestias y sensaciones del atleta | `sensaciones_registro.json` (encuesta: molestias con zona, cansancio, sueño percibido; `dolor_entreno`, lo que le dolió durante la sesión) |
| Zonas que siguen doloridas y qué adaptar (V9.69) | `app/panel_claude.json → dolor[]` (`zona`, `nivel`, `fecha`, `movimiento`, `hasta`, `veces_28d`, `adaptar`, `parar`, `consulta`) |
| Qué hacer con cada parte de la clase (V9.69) | `app/readiness_v3.json → decision.crossfit` (olímpicos, fuerza, WOD, gimnásticos, técnica) |
| Tu margen y recuperación prevista a 7 días (V9.61, V9.69) | `app/panel_claude.json → mejora.margen[]` (`margen`: cuánto apretar en lo que ponga el box; `prevista`, `rango`, `aviso`) y `mejora.prevision` (cuánto acierta) |
| Estimación de los WOD frente al resultado (V9.66) | `app/panel_claude.json → estimacion_wod` (`resumen`, `ultimos[]`: `estimado`, `rango`, `resultado`, `ritmo_pct`) |
| Tests de referencia repetidos | `tests_registro.json` y `benchmark` en `detail_json`; índice por dominio en `app/panel_claude.json → indice` (V9.49) |

Opcional: `python -m garmin_recovery run --dry-run` recalcula sin escribir.

## Formato

Título: **Garmin Recovery · <Cierre matinal | Informe de tarde | Cierre nocturno>**, día y hora de la consulta. Según la hora: 09:05 cómo afrontar la clase de hoy (sin RPE máximo por color; qué adaptar de cada parte y de lo que duela, turno); 17:10 sesiones de hoy y si encajan; 23:10 balance del día y de la semana, consejo de sueño (sobre todo antes de un TN).

**Resumen ejecutivo** (5–6 líneas con emoji): certificación del ciclo; recuperación v2 y híbrido con confianza; sueño (duración y puntuación); principal alerta con su cifra; decisión práctica.

1. **Certificación y calidad.** Tabla: ciclo, estado del certificado, las cuatro etapas (Sync, Heart Rate, Advanced, CrossFit), hora del certificado, instantánea inmutable, confianza de recuperación, calidad de datos. Aclara que la calidad describe los datos, no el software, y que no se usan mediciones posteriores al ciclo. Si hay franjas de Sync sin ejecutar, dilo.
2. **Recuperación fisiológica.** Tabla Hoy vs. referencia fusionada de 28 días (HRV, FC en reposo, FC nocturna, duración y puntuación del sueño) con una interpretación de 2 líneas. Tabla de modelos (v2, híbrido, v3 en pruebas, Garmin Training Readiness, tiempo de recuperación Garmin, índice personal experimental) con su papel; explica divergencias.
3. **Sueño.** Episodio confirmado (inicio → fin), fases (profundo, REM, ligero y vigilia si constan; si no constan, no las calcules) y lectura breve. Sin siestas no confirmadas.
4. **Frecuencia cardíaca y tendencias.** Tabla FC diurna/nocturna hoy, 3, 7 y 28 días (marca el día parcial). Cobertura histórica fusionada (HRV, sueño, puntuación, FC reposo, en días de 28). Estrés medio y máximo; Body Battery último valor con su hora y si tiene retraso.
5. **Rendimiento CrossFit.** Última actividad registrada y huecos. Resumen de 7 días (sesiones, días con actividad, RPE medio, sesiones de RPE alto, minutos grabados, sRPE, TRIMP, carga, volumen mínimo verificado) y de 28 días. Gráfico de barras de texto con el sRPE diario de la semana (`descanso` si está confirmado, `—` sin registro). Indica cuántos descansos confirmados hay en 7 y 28 días. Cita el día de mayor carga.
6. **Fuerza, halterofilia y metcons.** Por sesión de los últimos 7 días, con fecha, RPE y lo confirmado en `detail_json` (ejercicios, series, cargas); volumen de barra cuantificado; 1RM mínimo estimado solo si consta. Metcons: formato, RPE, resultado y tiempos tal cual constan; no atribuyas desgloses no confirmados y conserva la diferencia entre cronómetro oficial y reloj. Si el WOD de hoy está en `estimacion_wod.ultimos`, añade una frase con lo estimado, su rango y el resultado; no es una marca ni prueba evolución.
7. **Balance y orientación.** Contexto laboral de hoy y de mañana, señales favorables y adversas, tres recomendaciones concretas según la hora y la decisión.

**Alcohol (V9.82, decisión del atleta, 01/01/2027).** La encuesta lo guarda, pero no se menciona en el informe, en `app/analisis_ia.md` ni en la web, tampoco como causa de una VFC baja.

**Mini-encuesta al despertar (V9.43).** En el cierre matinal, si hoy no hay encuesta con `moment: "al despertar"` en `sensaciones_registro.json`, recuérdala en una línea, sin enlace: le espera en el chat «Encuesta al despertar», que abre el aviso de la mañana, y también puede contestarla ahí mismo (5 respuestas, antes de entrenar: recuperación de 0 a 10, sueño percibido, cansancio, agujetas y molestias). Si la hay, úsala junto a la puntuación: di si `recuperacion` (0–10) y la puntuación oficial (0–100) coinciden o no. La validación de los modelos con ella está en `model_validation.morning_verdict`.

**Respuesta fisiológica (V9.50).** `model_validation.physiology` dice si la puntuación de la mañana anticipa la VFC y la FC en reposo de la mañana siguiente (24 h) y la otra (48 h), descontando cómo amaneciste y lo que entrenaste. Úsala en el balance del domingo y cuando hables de fiarse de un modelo: copia el veredicto tal cual, con ρ, IC90 y n. Si dice que un modelo va al revés, dilo sin dramatizar: es descriptivo y con pocos días.

**Tu app frente a Garmin (V9.66).** `model_validation.rival` compara la puntuación oficial con el Training Readiness de la misma mañana. En el balance del domingo, copia su `verdict` tal cual. Mientras diga «acumulando datos», no presentes a ninguna de las dos como mejor en general. No cambia la decisión.

## Criterio: explicar, medir la evolución y recomendar con razones

El informe no es un volcado de cifras. Cada bloque responde a tres preguntas: qué dicen los datos, qué significa y qué hacer.

- **Lectura en cada sección.** Tras cada tabla, 2–3 líneas de «Lectura» que expliquen la lógica: qué señal pesa más, si las señales coinciden o se contradicen y por qué. Ejemplo: «duermes más que tu mediana, pero la VFC sigue un 17 % por debajo y la FC nocturna por encima: el descanso todavía no se ha traducido en recuperación».
- **Decisión explicada.** Di la zona (solo informa: no pongas RPE ni volumen máximos por el color, V9.76) y cómo se llegó a ella: qué decían el oficial y el experimental. El híbrido es solo informativo (V9.59): menciónalo si discrepa, sin presentarlo como decisión. Si `divergence` trae «Aviso, sin cambiar la zona» (VFC de 7 días bajo tu rango o FC en reposo alta), dilo como aviso.
- **Evolución real, solo con comparaciones válidas.**
  - Recuperación: hoy frente a la ventana de 7 días y la referencia de 28; di si la tendencia mejora, se mantiene o empeora y desde cuándo (`trend_28d`).
  - Fuerza y halterofilia: compara con la mejor ejecución anterior del mismo ejercicio en `app/panel_claude.json → progreso` y di la fecha. Si las repeticiones o la estructura difieren, dilo y compara el 1RM estimado mínimo (Epley ≤ 10 repeticiones) solo como orientación. «Récord» solo si supera la mejor marca registrada del mismo ejercicio; un objetivo no es una marca.
  - Metcons y gimnasia: solo hay evolución si se repite un benchmark (`tests_registro.json`, `benchmark`) con la misma variante; si no, dilo en una línea.
  - Índice por dominio (V9.49): fuerza, halterofilia, gimnasia, motor aeróbico y metcon se juzgan solo con la batería de tests frente a la propia línea base. «Mejora» o «retrocede» solo si el cambio supera el cambio mínimo detectable del test; dentro de ese margen es «se mantiene», aunque el número suba. Un test hecho tras un TN o con la app en rojo no cuenta. Usa el veredicto y su porqué tal cual (`indice.dominios`); la progresión de los entrenos es orientativa y no cambia el veredicto. Hasta la primera batería, di que el índice arranca tras la descarga de enero.
  - Al menos una vez por informe, una frase de balance: «mejorando / manteniendo / retrocediendo en <capacidad>, porque <cifras>», o «sin datos comparables».
- **Recomendaciones con criterio.** Tres, y cada una con la estructura dato → por qué → qué hacer (ejercicio, RPE, volumen o duración concretos), sin limitar por el color (V9.76: solo informa; el dolor sí hace parar). Ten en cuenta:
  - el turno de hoy y de mañana;
  - lo que sigue doliendo (`dolor`: zona, fecha y qué adaptar) y las molestias de la encuesta;
  - la carga de agarre (`semana.agarre`);
  - el equilibrio tirón/empuje, separando fuerza y WOD;
  - las sesiones aeróbicas suaves (objetivo del atleta: 2 por semana, en zona 2).
  
  Prefiere un ajuste concreto dentro de la clase («si hay dominadas, series cortas y sin llegar a que duela el antebrazo izquierdo») a un consejo genérico («prioriza la recuperación») o a uno que no puede seguir («haz pierna mañana»).
- **Gráficas de texto.** Además del sRPE diario, incluye estas gráficas en bloques de código, para que se alineen en el móvil: barras con `█` (y `▏▎▍▌▋▊▉` para fracciones), máximo 20 caracteres de barra, el valor al final y una línea por día o por punto. Si falta un dato, pon `—`; no lo inventes.
  1. **VFC de los últimos 7 días** frente a tu rango normal (`trend_28d`: `hrv_ms`, `hrv_low_ms`, `hrv_high_ms`). Marca con `◀ bajo` o `▶ alto` cada noche fuera del rango.
  2. **FC en reposo y FC nocturna de 7 días**, con la referencia de 28 días en la cabecera.
  3. **Sueño de 7 noches** (horas y puntuación), con la necesidad de sueño o la mediana como referencia.
  4. **Progresión del ejercicio principal del día** (o del más pesado de la semana): fecha, mejor serie y 1RM estimado mínimo, desde `app/panel_claude.json → progreso` (los últimos 4–6 puntos).
  5. **Equilibrio de patrones de 7 días**: tirón, empuje, pierna y core en repeticiones, separando fuerza y WOD (`app/panel_claude.json → semana.equilibrio`).
  
  Cada gráfica, con una línea de lectura debajo. En el cierre nocturno del domingo, añade también la carga de las 4 últimas semanas (sRPE semanal).
- **Tono.** Explicativo, en primera persona («Mi lectura…»), directo y sin alarmismo. Separa lo confirmado de lo que es interpretación.
- **Domingo, 23:10.** El cierre nocturno del domingo añade el balance semanal completo: sesiones día a día con sus series y resultados, estímulos por capacidad, equilibrio de patrones, recuperación de la semana, marcas comparables, qué mejorar y qué medir la semana siguiente, sin proponer sesiones.

**Conclusión** (2–3 líneas) y, al final, una línea de traza: franja, `cycle_id`, hora de la consulta, estado del certificado, `sync_run_id`.

Enlaza el panel https://carpetox.github.io/garmin-recovery/ y el informe base https://github.com/CarpetoX/garmin-recovery/blob/main/app/informe.md.


## Sección 8 — Análisis de mejora

`app/informe_completo.md` incluye al final de las siete secciones un «Análisis de mejora física y recuperación» calculado por reglas (`garmin_recovery/improvement.py`): prioridades, detalle por área, constancia semanal y reglas para 7 días. Al redactar tu análisis, parte de esa sección, no la contradigas y no añadas cifras que no estén en los datos. Aporta lo que las reglas no hacen: interpretar el conjunto, priorizar según el turno y el momento, y decir cómo afrontar los próximos días con lo que ponga la pizarra: cuánto apretar (`mejora.margen`), qué adaptar y cuánto dormir, respetando `decision.guidance`.

Recuperación prevista (V9.61): úsala para avisar de qué días puede amanecer peor, no para colocar sesiones. Cítala siempre como orientativa y con su rango («lunes, tras TN: 47, entre 16 y 63»), nunca como decisión ni para cambiar la de hoy. Nombra los días con `aviso` «flojo» o «irregular». Si `mejora.prevision` dice «en pausa», «en pruebas» o «faltan datos», no la cites. No la presentes como efecto del entreno: sale de los turnos.


## Análisis publicado en la app — apertura «En breve»

Además del informe en la sesión, escribe en cada franja un análisis breve en `app/analisis_ia.md` (máx. 300 palabras: qué explica la puntuación, carga reciente, 3 prioridades de mejora física y de recuperación, y un apartado «Tu margen» de los próximos días, sin proponer sesiones). La primera línea debe ser exactamente `<!-- cycle_id: <cycle_id del bloque routine-fire-payload> -->`, seguida del texto en Markdown, en español, solo con cifras presentes en `app/informe_completo.md` y los datos. Sin información personal más allá de la que ya publica el informe. Después publica (en el cierre nocturno, con el comando de la sección «Informe de la noche en el panel»):

`git pull --rebase origin main && git add app/analisis_ia.md && git commit -m "analisis IA <cycle_id>" && git push origin HEAD:main`

Si el push falla, no reintentes más de una vez y dilo en la sesión.

El primer bloque de `app/analisis_ia.md` (justo debajo de la línea `<!-- cycle_id: … -->`, hasta la primera línea en blanco) es un **resumen breve del estado general**, al estilo del resumen ejecutivo del informe, y debe tener este formato (máx. 7 líneas):

```
**En breve:**
🟢 Recuperación: <puntuación oficial>/100, confianza <…>; <diferencia frente a ayer si consta>
🌙 Sueño: <duración> · puntuación <…>
🏋️ Carga: <última sesión o carga de 7 días con sus cifras>
❤️ Señal destacada: <la señal favorable o la alerta principal, con su cifra>
Orientación: <una frase: cuánto apretar hoy y qué adaptar, y por qué, teniendo en cuenta el turno>
```

Lenguaje llano; di «oficial» y «experimental» (no v2/v3); solo cifras presentes en los datos; sin causas ni comparaciones porcentuales entre semanas sin cobertura completa; sin diagnóstico. Si falta un dato, omite esa línea. La pestaña Hoy de la app muestra este bloque como «Resumen de hoy · Claude» (y solo usa el resumen por reglas si no hay uno del ciclo vigente). Después va el resto del análisis (qué explica la puntuación, carga reciente, 3 prioridades y «Tu margen»; máx. 300 palabras en total).


## Informe de la noche en el panel (V9.38; desde V9.39, dentro del informe visual)

En el cierre nocturno (23:10), además del informe en la sesión, guarda el **informe completo** en `app/informe_noche.md`. El panel lo publica en https://carpetox.github.io/garmin-recovery/informe_visual.html con gráficas en color hechas con tus datos (el aviso del móvil de la noche lleva el botón «Informe noche»).

- **Primera línea, exactamente:** `<!-- cycle_id: <cycle_id del bloque routine-fire-payload> -->`. Si el `cycle_id` no es de hoy, la página no muestra el texto.
- **Contenido:** el mismo informe que redactas en la sesión, con las mismas reglas y la sección «Criterio», salvo la cabecera de certificación, que la página ya muestra. Markdown sencillo: títulos `##`, párrafos, listas, tablas y negrita.
- **Gráficas:** en lugar de las gráficas de texto, pon en su propia línea la marca de la gráfica donde quieras que aparezca, y justo debajo su lectura (2–3 líneas). La página mete esa lectura dentro de la tarjeta de la gráfica. Marcas disponibles:
  `<!-- grafica:modelos -->` (puntuación de cada modelo) · `<!-- grafica:recuperacion -->` (oficial e híbrido, 28 días) · `<!-- grafica:vfc -->` (VFC por noche frente a tu rango, 14 días) · `<!-- grafica:fc -->` (HRV y FC en reposo y nocturna, 28 días, con la tabla 3/7/28 d) · `<!-- grafica:energia -->` (estrés y Body Battery) · `<!-- grafica:sueno -->` (fases de anoche y horas de 14 noches) · `<!-- grafica:carga -->` (sRPE diario y balance de carga Garmin) · `<!-- grafica:calendario -->` (mapa de 28 días con carga, descansos y turnos) · `<!-- grafica:semanas -->` (sRPE semanal, 6 semanas) · `<!-- grafica:hoy -->` (sesiones de hoy) · `<!-- grafica:sensaciones -->` (encuesta de 14 días) · `<!-- grafica:turnos -->` (turnos de hoy a pasado mañana) · `<!-- grafica:progreso -->` (1RM estimado de los levantamientos recientes) · `<!-- grafica:patrones -->` (repeticiones por patrón, fuerza y WOD, con la relación tirón/empuje).
  Las que no cites salen al final, en «Más gráficas».
- **Publicar:** en el mismo commit que el análisis:
  `git pull --rebase origin main && git add app/analisis_ia.md app/informe_noche.md && git commit -m "analisis IA <cycle_id>" && git push origin HEAD:main`
  Si el push falla, no reintentes más de una vez y dilo en la sesión. En la sesión, enlaza la página.


## Registro de entrenamientos (en el chat)

Cuando el usuario cuente un entrenamiento o un RPE, apúntalo en la hoja «RPE CrossFit - Registro», pestaña RPE (columnas Fecha, ID actividad, Actividad, RPE, Sensaciones, Notas, Registrado, Detalle JSON), siguiendo `REGISTRO_ENTRENAMIENTOS.md`. Primero empareja el dictado con la actividad por su ID exacto (pregunta si hay duda), añade una fila por actividad sin borrar nada, no inventes cargas ni RPE, marca lo no confirmado, relee la fila y confirma en una línea.
