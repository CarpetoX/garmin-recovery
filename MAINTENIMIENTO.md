# Política de mantenimiento — Garmin Recovery V5.7

Revisión: 17/10/2026 · Europe/Madrid. Complementa `README.md` (qué hace la app) y `OPERACION_Y_VALIDACION.md` (operación y trazabilidad).

## Workflows permanentes (nueve)

| Workflow | Disparo | Función |
|---|---|---|
| `sync.yml` (Garmin Recovery Sync) | Apps Script firmado (`repository_dispatch`), cron de respaldo diario (08:30, llega ~13:00), manual | Intervals.icu y RPE; inicia la cadena |
| `garmin-heart-rate.yml` | tras Sync | Garmin: FC, HRV, sueño, estrés, Body Battery |
| `advanced-analytics-rpe.yml` | tras Heart Rate | Recuperación v2, calidad de datos, instantánea de RPE |
| `crossfit-insights.yml` | tras Advanced | Fuerza/WOD, certificado del ciclo, **app V5** (`garmin_recovery`), validación y publicación |
| `monitor-monthly.yml` | watchdog 11:05/19:20/01:20 y dispatch | Salud de la cadena, origen, resumen mensual |
| `garmin-ci.yml` | push/PR | Tests, compilación y validación de topología de workflows |
| `pages.yml` | push a `main`, tras el monitor y manual | Genera y publica la web (GitHub Pages) |
| `backup-monthly.yml` | día 1 de cada mes y manual | Copia verificada de registros e históricos como Release |
| `longterm-history.yml` | programado y manual | Historial largo de Garmin |

Los cron usan `timezone: Europe/Madrid`. GitHub los retrasa 2–5 h: Apps Script es el disparador de las tres franjas (código en `apps_script/`) y el cron de Sync queda como un único respaldo diario.

## Invariantes

1. Un cambio de código va en rama + PR, con CI verde antes de fusionar, y se comprueba con un Sync real después.
2. Los IDs de actividad y las marcas temporales de medición se conservan. No se borran filas de `history/*.csv`, sesiones, sueño ni certificados: una sesión eliminada en Intervals se marca `removed=1`.
3. `report_cycles.json` guarda snapshots con SHA-256: conservar todos. No truncar, comprimir ni archivar sin prueba de reconstrucción y reversión.
4. `training_feedback.json` es una instantánea de RPE: en Advanced → CrossFit se usa una sola vez, validada por huella, run ID y frescura.
5. No estimar 1RM desde el RPE de la sesión ni completar repeticiones de WOD con lo prescrito.
6. Un informe generado no es un aviso recibido: sin acuse externo, la entrega a ChatGPT es "no verificada".
7. El origen de un `repository_dispatch` o `workflow_dispatch` requiere evidencia (firma HMAC de Apps Script); no deducirlo del tipo de evento.
8. La decisión del día es siempre `decision.guidance` (la más conservadora de v2 y v3; el híbrido la baja como mucho un nivel, V8.19); `readiness.guidance` es solo del v3 en pruebas. Un rojo prevalece; si falta un modelo o es de otro día, queda pendiente.
9. La app nunca publica salidas sin validar: si `python -m garmin_recovery validate` falla, se restauran `app/` e `history/` anteriores y el motivo queda en `app/validation.json`.
10. Los archivos generados (`app/`, `history/`) solo los escribe la cadena; no se suben a mano.
11. El repositorio es público por decisión del propietario (ChatGPT lo lee). No es un hallazgo de calidad; lo obligatorio es que no haya secretos en el código ni en los datos.

## Decisiones hasta el 31/01/2027

Tomadas por el atleta el 25/12/2026. Se revisan el domingo 31/01/2027. Si antes pide algo que las contradiga, recuérdaselas y decide él.

1. **Para qué sirve la app:** saber si mejora.
2. **Cambios:** solo arreglos de fallos. Las ideas nuevas se apuntan en «Para febrero», aquí abajo, y no se programan antes.
3. **Tests:** la primera batería, los días 24, 26, 28 y 31 de enero, en el orden de `coaching.BATTERY_PLAN`. Ninguno cae tras un TN y hay al menos 48 h entre uno y otro. El 26 y el 31 entra a las 15:00: por la mañana. La descarga, antes del 24, cuando él decida.
4. **Color del día:** solo informa, no pone tope. El dolor sí le hace parar, también en los tests. La app sigue calculando y guardando la decisión igual, porque hace falta para el punto 5.
5. **El 31/01 el color sale de la portada** si la app no gana a Garmin en acertar cómo se levanta (`model_validation.rival`, juez `manana`, V9.66). Un empate también lo quita. El veredicto necesita 15 mañanas con nota de 0 a 10 antes de entrenar; a 25/12 hay 3.
6. **Portada, desde febrero:** su semana y cómo ha amanecido (sueño, pulso y VFC frente a su normal). Si mejora se mira en un repaso los domingos, no a diario.
7. **Registro:** todo, como hasta ahora, también los días malos: entreno, encuesta al despertar y encuesta de después de entrenar.

Sin decidir, preguntarle cuando toque:

- Un test hecho con la app en rojo esa mañana no entra en el veredicto del índice (V9.49), aunque el color solo informe. Si uno de los cuatro días amanece en rojo, ¿lo mueve?
- Si el 31/01 no hay 15 mañanas contestadas, ¿qué pasa con el color?

### Para febrero

- Rehacer la portada con el punto 6.

## Código obsoleto

`sync.yml` ya no tiene código Python en línea: `garmin_recovery/sync_fetch_wellness.py`, `garmin_recovery/sync_fetch_activities.py` y `garmin_recovery/sync_daily_analysis.py` (salida idéntica comprobada byte a byte; tests `test_garmin_recovery/sync_daily_analysis.py` y `test_structure_v59.py`).

`garmin_recovery/garmin_metrics.py`, `garmin_recovery/garmin_activity_metrics.py` y `garmin_recovery/validate_pipeline.py` ya no se ejecutan al importarlos (`main()` + `if __name__ == "__main__"`); misma salida al ejecutarlos.

Un número de versión en el nombre (`recovery_v231.py`, `monitor_v231.py`…) no significa que sobre: muchos siguen importados. Antes de borrar un módulo, comprobar que ningún workflow lo ejecuta y que ningún módulo en uso lo importa (análisis de imports desde los scripts que ejecutan los workflows), y quitar sus tests y referencias en los YAML en el mismo PR.

## Validación local

```bash
python -m compileall -q .
python -m unittest discover -p 'test_*.py'      # batería completa (~700 tests)
python -m garmin_recovery run --dry-run         # calcula sin escribir
python -m garmin_recovery validate              # contrato y coherencia de app/ e history/
```

## Vigilancia continua

- Tamaño del repositorio. Medido el 17/10/2026 (historial completo): 6,4 MB comprimidos tras 11 días y 1.232 commits, unos 0,5 MB/día (~180 MB/año). Git comprime bien las versiones sucesivas de los JSON grandes (165 versiones de `garmin_stress.json` ocupan 282 KB), así que **no hace falta compactar todavía**; revisar al superar ~500 MB.
- Retraso real del cron de GitHub: en 60 ejecuciones llegó entre 2,3 y 5,7 h tarde. El disparador fiable es Apps Script; un vigilante basado en cron de GitHub no recuperaría a tiempo una franja perdida.
- Duración de los workflows.
- Frescura de datos por marca temporal de cada muestra, no por `generated_at`.
- Fallos del disparador de Apps Script (huecos entre ciclos firmados).
- Cobertura de RPE: la monotonía, el strain y el ACWR solo se calculan con ≥ 75 % de sesiones con RPE.
- El v3 sigue en sombra (`model_validated: false`) hasta contrastarlo 4–6 semanas con RPE y rendimiento reales.

La puntuación de calidad fisiológica de Garmin no es el porcentaje de CI de GitHub. Un historial de HRV/sueño inmaduro requiere más mediciones, no estimaciones.

## Plan de migración al paquete `garmin_recovery`

Hoy conviven la cadena antigua (≈ 40 scripts ejecutados por los workflows, más sus dependencias) y el paquete V5, que genera el informe vigente. Se migra **una pieza por PR**, siempre con una prueba de salida idéntica sobre datos reales y sin cambiar los JSON que leen ChatGPT o Apps Script (`report_ready.json`, `recovery_assessment.json`, `shift_calendar.json`, `morning_sleep_status.json`, `app/*`).

| Paso | Qué | Estado |
|---|---|---|
| 0 | `sync.yml` sin código en línea; scripts sin efectos al importarlos | Hecho (V5.9) |
| 1 | Retirar del monitor los informes previos que solo generaban artefactos (V3.9.2.2 enriquecido, V4.0.2 visual) | Hecho (V5.9); sus 9 módulos y 8 tests, borrados en V6.0 |
| 2 | Calcular el v2 dentro del paquete, con pruebas *golden*; el archivo se sigue publicando igual | Hecho (V6.2): `advanced.py`, `reliability.py`, `recovery_v23.py`, `recovery_v231.py` y `convergence_domains.py` viven en `garmin_recovery/`; los nombres antiguos son alias del mismo módulo. Pruebas de salida idéntica sobre el día congelado |
| 3 | Pasar al paquete la extracción de fuerza y WOD de `garmin_recovery/crossfit.py` (mismas reglas de unidades e implementos) | Hecho (V6.2): `crossfit.py`, `garmin_recovery/muscle_load.py`, `garmin_recovery/data_quality.py`, `garmin_recovery/training_extensions.py`, `report_audit.py` y `garmin_recovery/rpe_cycle_snapshot.py` viven en `garmin_recovery/`; los nombres antiguos son alias. Prueba de salida idéntica con 18 ejercicios de fuerza |
| 4 | Unificar certificados y monitor (`report_cycles.json`, `report_ready.json`) en el paquete, conservando el historial con SHA-256 | Hecho (V6.4): 4a informe opcional V3.6 retirado (`cycle_observation_v373.json` pierde `standalone_report` y `report_v36_link`); 4b `delivery_gate.py` y `sleep_integration.py`; 4c monitor (`monitor`, `monitor_v231`, `ops_metrics`, `origin_monitor`, `origin_integration`, `report_monitor`, `cycle_observer`, `cycle_integration`, `cycle_guard`, `monitor_clarity`, `reliability_history`). Los nombres antiguos son alias del mismo módulo; pruebas de salida idéntica con la API de GitHub simulada |
| 5 | Borrar los módulos que ya no ejecute ningún workflow ni importe ningún módulo en uso, con sus tests | Hecho (V7.25): 15 módulos borrados en V6.0, 7 alias en V6.4 y 10 alias más en V6.7 (`monitor_monthly`, `monitor_v231`, `monitor_origin_integration_v292`, `report_monitor_v34`, `cycle_observer_v373`, `monitor_clarity_v297`, `reliability_history_v294`, `report_delivery_gate`, `report_sleep_integration`, `convergence_domains_v242`): los workflows llaman ya a `python -m garmin_recovery.<módulo>`. Los 7 alias restantes también se borraron. En V7.25, análisis de imports desde los workflows: los 111 módulos del paquete se usan; no queda nada que borrar. `advanced.py` (1.127 → ~450 líneas) reparte las funciones que dependen del día en `advanced_baselines`, `advanced_load`, `advanced_recovery` y `advanced_quality`, sin reloj (reciben `today_date`/`now_dt`); `advanced` las envuelve con su `TODAY`/`NOW`, así que las pruebas *golden* no cambian |

Regla: si una salida pública cambia, aunque sea un campo, el PR lo declara y se valida antes con un Sync real.

## V6.5 — Informe completo

`fullreport.py` genera `app/informe_completo.md` desde `report.write_report`; `site.build_site` lo publica como HTML (`mdhtml.py`); `validate.py` exige su estructura. Si cambia un campo de los JSON de origen, ajustar `fullreport.py` y `test_fullreport_v65.py`.

## Registro de entrenamientos

`REGISTRO_ENTRENAMIENTOS.md` fija cómo Claude apunta en la hoja (pestaña `RPE`, columnas A–H) lo que el atleta cuenta. El pipeline solo lee filas con fecha, ID de actividad y RPE válidos; el resto se ignora, así que cambiar el esquema de la hoja exige cambiar `garmin_recovery/rpe_enrichment.py`.

## V6.10 — Vigilante del despertar (Apps Script v2.9.5)

Si te levantas tarde, el informe definitivo ya no espera a una hora fija. Entre las 08:50 y las 18:29:

- Sueño sin confirmar: un Sync cada 30 min (cada 60 min tras un TN).
- Despertar confirmado: se pide el Sync en cuanto se cumple el margen de 30 min (`earliest_definitive_at`), a más tardar en el siguiente paso del activador de 5 min.
- Sueño confirmado pero recuperación sin sincronizar: reintento a los 15 min.
- Tope de 10 solicitudes al día.

Para activarlo hay que pegar `apps_script/GarminPostSueno.gs` en el archivo del proyecto de Apps Script que ya define `vigilarPostSuenoGarmin` (sustituyendo su contenido; no crear un segundo archivo ni tocar los activadores). Después, ejecutar una vez `diagnosticarPostSuenoGarmin` para ver la decisión sin lanzar nada. La lógica de decisión (`_postSuenoPlan_`) se comprueba en `test_postsueno_v69.py` (requiere Node).

El cron de GitHub llega horas tarde (el de las 08:30 de ayer arrancó a las 13:01), por eso no sirve como respaldo de las franjas: el respaldo es Apps Script.

### Sueño provisional tras un turno de noche

Si ayer fue TN y el sueño de hoy acaba antes de las 10:00 con menos de 5 h (`sleep_hours`), `garmin_recovery/morning_sleep_gate.py` lo marca
`post_night_shift_short_sleep_pending`: no es definitivo, no autoriza intensidad alta y el vigilante sigue consultando
(cada 60 min) por si Garmin añade el descanso principal. Si no hay `sleep_hours`, no bloquea. Un episodio que acaba antes de
las 07:00 ya se trataba así (`post_night_shift_early_sleep_pending`). Los umbrales (5 h, 10:00) están en el propio archivo.
Aún no está comprobado cómo registra Garmin un segundo sueño del mismo día: cuando ocurra, conviene revisar los datos reales.

## V6.12 — Limpieza de estructura

- Ya no queda ningún script en la raíz: todo vive en `garmin_recovery/` y los workflows ejecutan `python -m garmin_recovery.<módulo>`. Los alias antiguos (`advanced_analytics.py`, `crossfit_insights.py`…) se han borrado.
- `advanced.py` (antes 2.519 líneas) conserva lo que depende de la hora (`NOW`, `TODAY`) y `main`; las funciones puras están en `advanced_core` (constantes y estadística), `advanced_context`, `advanced_hrr` y `advanced_models`, y `advanced` las reexporta, así que `advanced.<nombre>` sigue funcionando. Los tests dorados sustituyen `advanced.NOW/TODAY`, por eso esos módulos no pueden leer el reloj (lo comprueba `test_advanced_split_v69.py`).
- Cobertura de tests medida en CI: 70 %; mínimo exigido 68 % (`pyproject.toml`).
- Las comprobaciones de estructura del CI buscan el nombre del módulo en el `run` de cada paso (`garmin_recovery.<módulo>`): si renombras un módulo, actualiza también `garmin-ci.yml`.

## V6.13 — Ingesta resistente y estado de fuentes

- `garmin_recovery/ingest.py`: Intervals.icu se descarga con hasta 3 intentos (esperas de 2 y 6 s) ante 429, 5xx o fallo de red. Si sigue fallando y ya hay datos previos, el Sync continúa con ellos y lo anota en `intervals_status.json` (tipo de fallo, HTTP, fallos seguidos). Los fallos de acceso (401/403) o de petición no se toleran: el Sync falla como antes y salta el aviso enseguida.
- Tras 3 fallos seguidos de una fuente de Intervals se abre/actualiza el aviso de GitHub («intervals»).
- El informe completo tiene en la sección 1 una tabla «Fuentes de datos» con el último dato y el estado de cada fuente (la fecha de la última actividad no cuenta como salud de la fuente: puede no haber entrenado).
- Pendiente (no hecho): importar desde archivos FIT/CSV de Garmin como respaldo si Intervals dejara de recibir datos de Garmin. Hoy el sueño y la FC se leen de Garmin Connect directamente (`GARMIN_TOKENS_B64`), así que solo dependen de Intervals el bienestar (HRV, FC en reposo) y las actividades.

## V6.14 — Mejoras de análisis y robustez

Bloques nuevos del informe completo (todos opcionales: si fallan, el informe sigue):

- **Necesidad y deuda de sueño** (`sleep_need.py`, sección 3): base 7,5 h + recargo por la carga de ayer (≤ 0,5 h) + recargo por la deuda de las últimas 3 noches (≤ 1 h) − siesta de hoy. Heurística sin validar. Las siestas salen de `garmin_extended.json → sleep_detail.nap_minutes`. La deuda de 7 noches también alimenta `improvement._sleep`.
- **Qué ha cambiado desde ayer** (`why_changed.py`, sección 2): diferencias observadas de HRV, FC en reposo, FC nocturna, sueño, puntuación de sueño y estrés; sin causalidad.
- **Diario de correlaciones** (`correlations.py`, sección 4): HRV de la noche siguiente según sesión, TN o noche corta del día anterior; exige ≥ 5 días con y ≥ 5 sin en 90 días.
- **Calibración de la zona** (`zone_calibration.py`, sección 4): HRV posterior por zona de decisión; solo descriptivo, no cambia umbrales.
- **Carga de fuerza por patrón** (`strength_patterns.py`, sección 6): bloques, series y volumen de barra (solo barra con carga total y volumen completo).
- **Contraste Garmin ↔ Intervals** (`activity_crosscheck.py`, sección 5): actividades de Garmin (±2 min de inicio) que aún no constan en Intervals. Es el respaldo de visibilidad si Intervals falla; no crea actividades.

Aviso al móvil: `notify.night_shift_tip` añade una línea de consejo de sueño/siesta los días de TN antes de las 15:00, sin cifras fisiológicas.

Calidad: la cobertura medida en CI es del 79 % y `fail_under` es 77.

### Plan de 7 días, progresión de fuerza, aviso de token y copia de seguridad

- **Plan orientativo de 7 días** (`week_plan.py`, dentro del apartado 8): reglas explícitas con turnos (`shift_calendar.json`), sesiones duras recientes (RPE ≥ 8) y la decisión del día.
- **Progresión por ejercicio** (`strength_progress.py`, sección 6): mejor serie y 1RM mínimo por semana ISO, solo barra con carga total.
- **Caducidad del acceso a Garmin** (`token_health.py`): `garmin_status.json → token_expiry` guarda solo la fecha hallada (nunca el token); si queda ≤ 14 días abre el aviso `garmin_token`. Con el token actual solo consta la caducidad de un token de acceso corto (`access_token_only`), así que hoy no avisa.
- **Copia de seguridad mensual** (`backup.py` + `.github/workflows/backup-monthly.yml`, día 1 a las 03:20 UTC): `tar.gz` con manifiesto SHA-256 de una lista cerrada de archivos de datos (sin secretos ni código), publicada como Release `backup-AAAA-MM`; se conservan las últimas 12. Como el repositorio es público, los Releases también lo son.
- CI: el paso de cobertura anota los 12 módulos menos cubiertos.

## V7.0 — Panel web
- Tarjetas «Qué ha cambiado», «Esta noche» y «Próximos 7 días» (`site._live_extras`: `why_changed`, `sleep_need`, `improvement._plan`), navegación fija y secciones plegables.
- **Días anteriores:** `site.day_snapshots` toma de Git el último `readiness_v3.json` de cada uno de los 14 días previos y `build_site` genera `dia/AAAA-MM-DD.html` (solo en la web, no en el repositorio). Requiere `fetch-depth: 0` en `pages.yml`.
- El registro de RPE sigue haciéndose por el chat (ver `REGISTRO_ENTRENAMIENTOS.md`); se descartó el formulario web con endpoint de Apps Script.
- **Deuda de sueño (etiquetas):** la tarjeta «Esta noche» y el informe muestran la deuda de 3 y de 7 noches (con sueño diurno y siestas) y aclaran que el modelo v3 cuenta solo 3 noches sin descontar siestas (`debt_3n_model_h`). Las definiciones siguen siendo dos, pero ya no se contradicen a la vista.
- **Aviso de RPE pendiente:** `notify.rpe_pending_tip` añade a la notificación de cada ciclo las sesiones de hoy sin RPE (a partir de las 12:00) o las de ayer (por la mañana). No hay disparador propio a las 21:00 porque Apps Script solo lanza las tres franjas de Sync; el aviso viaja en la notificación de las 17:10 y de las 09:05.

## V7.1 — Auditoría (18-10-2026)
- **Bloques opcionales:** `optional_blocks.failed(bloque, exc)` sustituye a los `except … pass` del informe completo y de la web: anota el fallo en Actions (`::warning::`) y el informe añade «Bloques opcionales no disponibles en este ciclo: …». Todo bloque opcional nuevo debe registrar así su fallo.
- **Certificación:** un Sync lanzado a mano fuera de franja marca el ciclo con «Sync fuera de franja». No se lanzan Sync de verificación salvo que un cambio de producción lo exija (probar con la suite y simulaciones).
- **Acciones de GitHub:** versiones mezcladas (`checkout`/`setup-python` v4–v5 y v7 en `sync.yml` y `advanced-analytics-rpe.yml`) y sin fijar por hash: no se unifican sin poder verificar los hashes desde el entorno de desarrollo; `dependabot.yml` propone las actualizaciones semanalmente. Los permisos ya son mínimos (escritura solo donde se hace commit o se abren avisos).
- **Pendiente:** relleno histórico de 60–90 días de sueño/HRV desde Garmin (cobertura de 28 días: HRV 46 %, sueño 43 %, puntuación 36 %).

## V7.2 — Estado final del ciclo
- `garmin_recovery/cycle_delivery.py` (paso «V7.2» del monitor, solo con `repository_dispatch`, `continue-on-error`) escribe `delivery_status.json`: etapas del certificado (Sync, FC, analítica, CrossFit) + **web publicada** (primer despliegue de `pages.yml` posterior al inicio de CrossFit, esperando hasta 5 min) + **notificación** (lee la línea `{"notify": …}` del registro del paso ntfy del job de CrossFit).
- Estados: `complete`, `complete_without_notification` (sin tema o sin informe nuevo que avisar), `pending`, `failed`, `unconfirmed`.
- **Alcance:** «notificación enviada» = ntfy aceptó el mensaje (HTTP 2xx); no hay acuse de lectura. El registro del paso se descarga sin enviar el token a la URL firmada; si no se puede leer, la etapa queda `unknown` (→ `unconfirmed`), nunca «ok».
- La web lo muestra en la tarjeta «Ciclo …» (chips ✓ … ✗). `delivery_status.json` está en los `paths` de `pages.yml`: el commit del monitor republica la web con el estado ya calculado.
- Primer ciclo real con esta función: verificar `delivery_status.json` y, si la descarga del registro falla, ajustar `api_text`.
- **Tonelaje (18-10-2026):** `crossfit.sets_volume` suma solo ejercicios `kg_total_barra` (o sin unidad, registros antiguos). Antes sumaba también máquinas, mancuernas y cargas por lado, y el informe llamaba «volumen de barra» a 12.943 kg cuando la barra eran 5.415 kg. Los volúmenes semanales y de 28 días bajan en consecuencia; los hashes golden de `report_cycles.json` se actualizaron por este cambio de datos heredados (`training_feedback.json`).
- **Margen de piernas (18-10-2026):** `muscle_recovery.compute` busca ejercicios de tren inferior (squat, hinge, lunge, flexión/extensión de rodilla, olímpicos) con RPE de ejercicio ≥ 9 (bloquea piernas pesadas 48 h) o 8–8,9 (24 h), tomados de `detail_json` (el RPE global de la sesión puede ser menor). Alimenta una recomendación en la sección 7 del informe y el plan de 7 días (`week_plan.plan(..., legs)`: los días libres dentro del margen pasan de «exigente» a «moderada»). Regla heurística sin validar; la decisión del día sigue mandando.

## V7.3 — Panel por pestañas (fase 1)
- El panel se organiza en cuatro pestañas con barra inferior: **Hoy** (decisión, qué ha cambiado, esta noche, próximos 7 días, indicadores y factores), **Tendencias** (calendario, semana, gráficas), **Entrenos** (sesiones, fuerza) y **Sistema** (estado del ciclo, puntualidad, días e informes anteriores, calidad, modelos). `dashboard._extra_sections` devuelve un diccionario con las partes de cada pestaña y la plantilla las coloca con `{{HOY}}`, `{{TEND}}`, `{{ENT}}`, `{{SIS}}` y `{{BANNER}}`.
- Sin JavaScript se ven todas las secciones seguidas (la clase `js` solo se añade con JS). Los enlaces antiguos (`#plan`, `#noche`, `#calidad`…) activan su pestaña. Las gráficas se dibujan al mostrarse la pestaña (ResizeObserver).
- Fase 2 pendiente: tres indicadores (Recuperación, Sueño, Carga), una sola puntuación arriba y vocabulario simplificado.

### V7.3 fase 2 · Hoy en dos pantallas
- Hoy: puntuación única, tres indicadores (Recuperación y Sueño en anillo; Carga 7 días con barras de sRPE, sin comparar semanas), «Por qué esta puntuación» (drivers y notas), luego tarjetas de cambios, esta noche y plan.
- Etiqueta «Los modelos discrepan» solo si `decision.agreement != 'total'`. Los chips por modelo y los medidores v3 pasan a Sistema; los indicadores clave (tiles) pasan a Tendencias.
- Sin cambios en decisión, reglas de seguridad ni cifras; TSB/CTL se muestran como «carga reciente vs. habitual».

### V7.3 fase 3 · Informe completo ordenado
- Solo «Resumen ejecutivo» abierto; el resto de secciones plegadas, con un subtítulo de una línea (`webreport.SUBTITLES`). Botón «Expandir todo» y chips cortos (`SHORT`). El Markdown sigue siendo la fuente de verdad: no cambia ninguna cifra.
- Altura en móvil: de ~18 200 px a ~1 950 px al abrir.
- Orden de lectura (`webreport.ORDER`): Balance y orientación (qué hacer), Recuperación, Sueño, CrossFit, Mejora, FC, Fuerza, Resumen, Calidad y Conclusión; abiertas por defecto Balance y Recuperación (`OPEN`). Los títulos se muestran sin número porque el orden ya no es el del Markdown, que no cambia.

### V7.3 fase 4 · Vocabulario sin v2/v3
- En panel, informe y avisos: v2 → «oficial», v3 → «experimental» (híbrido se mantiene). Solo cambian los textos mostrados; nombres de archivo, claves JSON (`v2_score`, `readiness_v3`…) y el motor no cambian.

### V7.3 fase 5 · FC por sesión
- `hr_curves.py` (puro, sin red ni reloj): `refresh` guarda en `activity_hr_curves.json` la curva de FC de cada sesión de los últimos 28 días (stream de Intervals.icu, un punto cada 10 s, máx. 10 descargas por ejecución, más recientes primero; sin FC → `available: false`; fallo de red → se reintenta). Se ejecuta en Advanced (envuelto en try/except con `::warning::`) y el workflow lo versiona.
- Web: en Entrenos, las filas con curva llevan ♥ y se abren con detalle (gráfica con zonas, valores al tocar, tiempo por zona). `icu_hr_zones` son límites superiores de zona. Solo visualización: no entra en ninguna puntuación ni en la decisión.

### V7.4 · Retoque visual
- Hoy: anillo grande de la puntuación con tinte de zona; mini-curvas de 14 días en los indicadores clave; líneas suavizadas y área bajo la puntuación; iconos SVG propios en la barra inferior; plan de 7 días como tira horizontal; sesiones como tarjetas en móvil (≤640 px, `data-l` en las celdas); animación de entrada y del anillo (desactivada con `prefers-reduced-motion`).
- Informe completo: icono por sección (`webreport.ICONS`), KPI más grandes y filas alternas en tablas. Solo presentación: no cambia ninguna cifra ni la decisión.

### V7.5 · Hoy: cambios arriba y explicación breve
- Orden de Hoy: puntuación → «Qué ha cambiado desde ayer» (recuperación oficial y lista de indicadores) → «Hoy en breve» → anillos (Sueño, HRV, Carga) → «Por qué» → informe → esta noche → plan. La recuperación ya no se repite en los anillos.
- `brief.py` (puro): redacta por reglas 2-3 frases con veredicto, lo que conviene vigilar (peor factor y nota del día) y la recomendación de esta noche; solo cifras de los datos, sin IA ni causalidad.

### V7.6 · «En breve» de Claude en Hoy
- `ai_analysis.lead` extrae el párrafo `**En breve:** …` del análisis (solo ciclo vigente); el panel lo muestra en Hoy («Análisis de Claude») y en el informe completo la sección «Análisis de Claude» sube tras «Balance y orientación» y se abre por defecto. Instrucciones actualizadas en `INSTRUCCIONES_INFORME.md` y `RUTINA_INFORME_CLAUDE.md`.

### V7.7 · Héroe compacto
- La puntuación oficial es un anillo más pequeño junto a la decisión; los cambios frente a ayer pasan a tarjetas pequeñas dentro del héroe (recuperación oficial primero, luego cada indicador que cambia; ↑ favorable / ↓ desfavorable). Sin cambios de cifras ni de reglas.

### V7.8 · Sin gráfica de 1RM
- Retirada la gráfica «Progresión de fuerza» (1RM mínimo estimado) del panel, del informe completo y del informe base; ya no se genera `charts/strength.svg`. Se conserva la tabla de fuerza y `report.chart_strength` por si se quisiera recuperar. Foto e2e actualizada (`--update`) porque desaparece ese archivo.

### V7.9 · Tendencias y Sistema más legibles
- Cada gráfica de Tendencias (HRV, FC en reposo, sueño, carga) lleva una línea de lectura: media de los últimos 7 días frente a la de 28 (sube / baja / estable, con ↑↓ y color según si es favorable; umbrales de «estable»: HRV 1,5 ms, FC 0,8 lpm, sueño 0,25 h, carga 4). Solo con ≥ 4 días recientes y ≥ 10 en 28.
- Nueva gráfica «Sueño por fases» (barras apiladas profundo/REM/resto, línea de necesidad; noches sin fases, vacías) y tarjeta «Carga semanal»: semana actual frente al rango de las anteriores completas (≥ 6 de 7 días con dato y alguna carga; una semana sin registro no prueba descanso). Con menos de 2 semanas previas completas se dice que aún no hay datos; nunca se calculan porcentajes entre semanas.
- Sistema: el estado del ciclo es una línea de semáforos (✓ / … / ✗) con la hora local cuando consta.

### V7.10 · Mapa de calor, insignias y zonas de FC
- Tendencias: «Mapa de 28 días» (recuperación y sueño por color, carga por intensidad; vacío = sin dato, nunca 0 inventado).
- Informe completo: las celdas de estado (Correcto, READY, Disponible, high…, y las que empiezan por 🟢/🟡/🔴) se muestran como insignias de color (`webreport.badges`); el texto no cambia.
- Detalle de sesión: anillo con el reparto del tiempo por zonas de FC junto a la lista.

### V7.11 · Apartado «Cambios recientes»
- Los cambios frente a ayer salen de la cabecera y tienen su propio apartado, justo debajo: una tarjeta por indicador (recuperación oficial y cada uno que cambia) con valor de hoy, diferencia con signo, flecha según el sentido real del cambio (↑ sube / ↓ baja), color según sea favorable o no, y la curva de 7 días. Diferencias observadas, sin causas.

## V7.12 — Resumen de hoy redactado por Claude

`ai_analysis.lead` devuelve ahora el bloque «**En breve:**» completo (líneas hasta la primera en blanco, máx. 8). En Hoy, la tarjeta «Resumen de hoy · Claude» sustituye a «Hoy en breve» (reglas) cuando el análisis es del ciclo vigente; sin él, se muestra el resumen por reglas. La rutina debe escribir el formato con emojis y «Orientación:» (ver INSTRUCCIONES_INFORME.md).

## V7.14 — Correcciones manuales de sueño y avisos

- **`manual_sleep_overrides.json`:** correcciones por fecha de despertar (`days → "AAAA-MM-DD" → campos`; `reason` explica el motivo). `garmin_sleep_history.collect` las aplica después de lo que devuelva Garmin Connect en cada Sync, y el origen pasa a «Garmin Connect + corrección manual desde el reloj». Úsalo cuando el reloj muestre un dato distinto o más completo que la nube (p. ej. 19/10: Garmin dio la ventana completa, 5,63 h, sin descontar 31 min despierto).
- **Sueño efectivo:** si Garmin informa `awakeSleepSeconds`, el sueño efectivo no puede ocupar toda la ventana (se descuenta el tiempo despierto).
- **Avisos:** una franja cuyo alert es `cron_missed_dispatch_recovered` (el cron de GitHub no disparó pero el Apps Script lanzó el Sync) ya no abre issue ni manda correo; solo `sync_slot_not_recovered` o franjas del certificado sin recuperar lo hacen.
- **Hoy:** «En tres líneas» no se muestra si ya hay «Resumen de hoy · Claude»; la pauta usa «modelo experimental» en lugar de «v3».

## V7.15 — Progresión por ejercicio

- **`garmin_recovery/progression.py`** (puro; `main` es el único que toca ficheros): extrae de `crossfit_insights.json` los ejercicios de fuerza con cargas confirmadas (`detail_json.exercises`, `exercise` + `sets` y `blocks[].exercises`), excluye metcons, calentamientos, habilidades, barra vacía y ejercicios de peso corporal, y los acumula en **`exercise_history.json`** para que no desaparezcan al salir de la ventana de Garmin. Una actividad vigente sustituye a sus entradas anteriores (si se corrige el registro); las demás se conservan.
- **Qué compara:** la mejor carga de cada sesión (con sus repeticiones), el volumen (solo si todas las series tienen carga) y las series, por ejercicio y unidad (barra, máquina, mancuernas no se mezclan). Veredicto: sube / igual / baja frente a la sesión anterior; avisa si las repeticiones de la mejor serie cambian en 2 o más. No estima 1RM ni atribuye causas.
- **Dónde se ve:** tarjeta «Progresión por ejercicio» arriba de Entrenos, con gráfica por ejercicio y detalle por sesión; los ejercicios que aún no se han repetido van en un desplegable. El paso «Historial de ejercicios» del workflow de CrossFit lo actualiza y lo sube con `crossfit_insights.json`.
- **Para que un ejercicio sea comparable**, dicta siempre el mismo nombre y la carga total de barra (o la unidad indicada en `load_unit`).

## V7.16 — «De un vistazo» en Hoy

`glance.compose(result, turnos, progresión)` (puro) devuelve fichas con tono (bueno / atención / neutro) para: último entreno y su RPE, registros de la semana (cuántas sesiones tienen RPE), últimos 7 días (sin porcentaje si no hay dos semanas completas), turno de hoy y mañana (compacto, desde `shift_calendar.json`) y resumen de la progresión de cargas. Se muestra justo debajo de la decisión de hoy; `dashboard._glance_html` la pinta y `site._live_extras` aporta los turnos.

## V7.17 — Marcas de contexto en Tendencias

Las gráficas de series temporales (`chart()` en `dashboard.py`) dibujan una franja tenue en los días de turno de noche (`trend_28d[].shift == 'TN'`) y un triángulo ▲ en los días con alguna sesión de RPE ≥ 8 (`sessions_28d`). Se puede desactivar por gráfica con `noMarks`. Solo son marcas descriptivas, sin causalidad. El historial diario se sigue guardando en `history/daily.csv`; el selector 7/28/90 días se añadirá cuando haya más de 28 días de datos.

## V7.18 — Entrenos: fuerza, halterofilia y metcons

`training_blocks.build(crossfit, entradas_del_historial, hoy)` (puro) separa lo confirmado en `detail_json`: **fuerza**, **halterofilia** (ejercicios con snatch/clean/jerk/arrancada/cargada/envión en el nombre) y **metcons**; técnica y calentamientos quedan aparte y no cuentan. Devuelve volumen semanal de barra (mínimo verificado, se omiten las semanas anteriores al primer registro), sesiones con series («reps @ kg», `3× 8 @ 60` = tres series) y tarjetas de metcon con fórmula, resultado, tiempos (cronómetro oficial y reloj por separado, nunca mezclados), RPE, FC y repeticiones por ronda si constan y varían. `dashboard._training_html` pinta el resumen de 7 días y un selector Fuerza · Halterofilia · Metcons · Sesiones (la pestaña elegida se recuerda en `sessionStorage`); la progresión por ejercicio se filtra por tipo. Los metcons solo salen de la ventana de `crossfit_insights.json` (no se acumulan como el historial de ejercicios).

## V7.19 — Peso corporal

`peso_registro.json` guarda el peso que el atleta muestra o dicta (báscula Xiaomi Mi Body Composition Scale 2 / Zepp Life); se apunta también en la pestaña «Peso» de la hoja «RPE CrossFit - Registro». La hoja es privada y no hay endpoint para esa pestaña, por lo que el repositorio es la fuente de la app. `weight.build` (puro) saca la serie, la media de 7 días (solo con ≥ 2 lecturas directas), el cambio frente a la lectura anterior y el total del periodo; las lecturas «derivadas» se marcan con punto hueco y no entran en la media. La tarjeta «Peso» está arriba de Tendencias. Para añadir una medición: nueva entrada en `entries` (`date`, `time`, `weight_kg`, `source`, `note`; `fat_pct`, `muscle_kg`, `water_pct` si el atleta los da) y fila en la hoja.

## V7.23 — CSS y JS de la web en archivos propios

El estilo y el script del panel viven en `garmin_recovery/web/dashboard.css` y `garmin_recovery/web/dashboard.js`. `dashboard.py` los incrusta al importar (`TEMPLATE`), así que la web sigue siendo un único HTML sin red y el resultado es idéntico al anterior (comprobado byte a byte con `build_site`). La CI revisa la sintaxis del JS con `node --check`. No usar marcadores `{{…}}` dentro de esos archivos.

## V8.4 — Ahorro de minutos de Actions

Medido el 26/10/2026: ~4.250 min/mes, sobre todo porque tras el sueño hay ~10 cadenas al día en vez de 3 y cada una lanzaba monitor, web y rutina de Claude. Ahora `garmin_recovery.publish_gate` (paso «Control de publicación» de CrossFit, antes del commit) compara la huella de lo visible (decisión, puntuación, estado del sueño, ciclo, sesiones de 3 días con su RPE) con la última publicación (`publish_gate.json`): si no cambió nada y no hay certificado nuevo, no se dispara el monitor (ni la web que cuelga de él) ni la rutina. Falla abierto. Pages cancela la publicación en curso si llega otra (`cancel-in-progress: true`). Los vigías del monitor (3 cron al día) siguen igual.

## V8.6 — Sync de respaldo del cron y motivos del certificador

- El cron «30 8» de GitHub llega cada día entre las 12:20 y las 15:30. Si el ciclo de las 08:30 de hoy ya está en `report_cycles.json`, `garmin_recovery.sync_guard` lo detecta y el Sync se cancela a sí mismo (aparece como «cancelled» con la anotación «Sync de respaldo innecesario»); la cadena no arranca porque Heart solo sigue a un Sync con éxito. Si el ciclo no consta (Apps Script caído), el respaldo sincroniza como siempre.
- El certificador deja el motivo de un «NOT READY» o de una excepción como anotación de GitHub (`Certificado no emitido`, `Certificador: excepción`), legible por la API sin descargar los logs.

## V8.7 — Sesiones enteras, complex y cifras únicas

- **Tipo de sesión, una sola regla** (`garmin_recovery.session_kind`, usada por los informes, la app y el esfuerzo relativo): manda el prefijo del nombre de la hoja. Un WOD o metcon es WOD aunque lleve hang clean o squat snatch; «Calentamiento - WOD…» es Calentamiento (categoría nueva); una sesión de halterofilia va entera a Halterofilia, también su front squat; «Fuerza - Squat snatch» es halterofilia; el resto de «Fuerza - …», fuerza.
- **Entrenos no parte sesiones:** Fuerza y Halterofilia (tarjetas, recuentos de 7 días y volumen semanal) se deciden por sesión. Si el detalle trae `complexes`, la tarjeta los muestra como se entrenaron (repeticiones por serie, intervalo y cargas) y el desglose por movimiento queda plegado.
- **Metcons:** EMOM/E3MO3M por rondas muestran «8 de 8 rondas completas»; un AMRAP con distancia y repeticiones extra, las dos («6 rondas + 200 m + 10 reps»); los totales declarados salen en una línea.
- **Web:** un despliegue de Pages cancelado porque llegó otro más nuevo ya no cuenta como fallo del ciclo (`cycle_delivery.find_pages_run`).
- **Cifras iguales en todas partes:** la HRV de 7 días del análisis de mejora usa la media de ln(rMSSD) y la base de la puntuación; el informe completo toma la monotonía y el strain de `readiness_v3.json`; la barra vacía de calentamiento no suma volumen en ningún sitio (desde la V9.80 suma en todos); la tabla de patrones cuenta las series declaradas (también las de peso corporal) y reconoce tirones, bíceps, aperturas y levantamientos olímpicos.
- **Textos:** el informe completo dice cuándo incluye datos de un Sync posterior al ciclo; en los meses confirmados un día sin turno es «libre» y el plan va en español; los nombres largos se recortan con «…» en una palabra.

## V8.8 — Carrera aparte, con todos los datos de Garmin

- **Tipo «Carrera»** (`session_kind`): «Carrera - 8 km» o una actividad de carrera sin fila en la hoja. Un WOD con carrera sigue siendo WOD.
- **Historial propio** (`running_history.json`, paso `garmin_recovery.garmin_runs` en la cadena Heart Rate): carreras de 120 días desde Garmin Connect con distancia, tiempos, velocidad y ritmo ajustado a pendiente, FC y zonas, cadencia, zancada, oscilación y ratio vertical, contacto con el suelo, desnivel, potencia, calorías, efecto de entrenamiento, carga, VO2max y km/5 km más rápidos, más los parciales por km (una llamada por carrera nueva, máx. 6 por ejecución). Se conserva entre ejecuciones, porque Intervals solo tiene actividades desde el 6/10/2026. Nunca rompe la cadena.
- **`running.py`** une Garmin e Intervals por el ID de Garmin (Garmin manda; Intervals añade carga, TRIMP y desacople) y calcula ritmo, metros por latido (m/min ÷ FC) y desacople aeróbico por parciales. Compara cada carrera con la anterior de distancia parecida (±25 %, desde 3 km). Descarta fragmentos de menos de 1 km.
- **App:** pestaña «Carrera» en Entrenos (tabla comparativa, ficha por carrera con parciales plegados y curva de FC) y recuento en «Últimos 7 días»; las carreras salen de «Técnica y otras». **Informe completo:** apartado «Carrera» al final de la sección 5.
- En el móvil, las seis pestañas de Entrenos ocupan dos filas.
- **V8.8.2 — RPE de carreras solo de Garmin:** `manual_run_overrides.json` (`runs → ID de Garmin → rpe, label`) para carreras que no están en Intervals (anteriores al 6/10/2026). No va en la hoja: una fila con un ID que no existe en Intervals hace fallar `manual_feedback_without_actual_activity` y para la cadena de CrossFit. La hoja manda si la carrera llega a Intervals.

## V8.9 — Salvaguarda del híbrido y copias ligeras del registro

- **Híbrido:** `reliability.patch_hybrid` recalculaba la puntuación desde la cifra anterior a los topes de Garmin, así que «Garmin < 35 fuerza rojo» no se cumplía (2/11: Garmin 15 → híbrido 49 rojo → volvía a 61 ámbar; también 31/10 y 1/11). Ahora parte de la puntuación ya limitada (≤ 49 si Garmin < 35; ≤ 74 si Garmin < 50 o recuperación ≥ 24 h).
- **Registro de ciclos legible por cualquier herramienta:** `report_cycles.json` sigue siendo el original completo y sin pérdidas (V2.8), pero pasa de 4 MB y la API de GitHub entrega vacío cualquier archivo de más de 1 MB. `garmin_recovery.ledger_light` (paso de CrossFit, no bloqueante, solo lectura) escribe `report_cycles_recent.json` (ciclos de las últimas 72 h completos, con instantánea y huella, < 0,9 MB) y `report_cycles_index.json` (todos los ciclos sin instantánea). Verifica cada huella antes de copiar; si una falla, no escribe nada. (El espejo por días de la rama `garmin-v296-shadow` se retiró en V8.19.)

## V8.10 — «Cambios recientes» tras un turno de noche

Antes, si el sueño de hoy era de día (después de un TN), el bloque «Cambios recientes» desaparecía con un motivo engañoso («el día anterior no tiene una medición completa»). Ahora `why_changed` compara sueño con sueño del mismo tipo: un sueño de día tras TN con el último sueño de día tras TN de las tres últimas semanas, y una noche normal con la última noche normal aunque ayer durmieras de día. La tarjeta y el informe completo dicen con qué fecha se compara. La recuperación oficial se compara con ese mismo día.

## V8.19 (01/12/2026)
- **Vigilante del Sync:** una tarea programada de Claude comprueba a las 08:52, 16:52 y 22:52 si Apps Script lanzó el Sync de la franja. Si no, lo lanza con `watchdog_slot=HH:MM` y el Sync avisa al móvil (ntfy) para revisar los permisos de Apps Script.
- **Aviso al móvil de la vigilancia (V9.10):** el monitor programado (11:05, 19:20 y 01:20) avisa por ntfy, una sola vez por problema, si queda una franja sin recuperar, no hay informe en 11 h o Garmin/Intervals dejan de aportar datos. Además abre el issue de GitHub, como antes.
- **Retirados:** el espejo V2.9.6 (`garmin-shadow-publish-v296.yml`, `shadow_*`, `cycle_shards`, `ledger_reader/access/compact_preview`) y los informes certificados V3.8.8 (`garmin-certified-reports.yml`, `cycle_report_*`, `cycle_snapshot_report`, `cycle_visual_report`). El informe vigente es `app/informe.md`; `report_cycles.json` y su versión ligera se mantienen.
- **Decisión del día:** oficial (v2) y experimental (v3) deciden; el híbrido baja la zona como mucho un nivel (backtest: 6 de 7 rojos los imponía solo «Garmin < 35»).
- **Molestias:** la tarjeta compara qué movimientos aparecen más en los 2 días previos a una molestia que antes de los días sin ella (`discomfort.movement_contrast`).
- **Mis récords:** `pr_records.py` guarda la carga real más alta por repeticiones (barra); el aviso al móvil incluye el récord del día.
- **Plan de 7 días:** usa tu recuperación media según los días tras la TN (`week_plan.cycle_profile`); los días libres flojos quedan en moderado.
- **Portada:** vistazo con carga 7 días, molestias, récords y próxima sesión exigente.
- **Peso:** además de `peso_registro.json`, entra el peso de Garmin Connect que llega por Intervals (`wellness.json`).

## V9.15 — Aviso inmediato si Garmin falla
- **Fallo de Garmin al momento:** si la descarga de Garmin del *Heart Rate Enrichment* falla, ese mismo run abre o actualiza el issue de aviso (clave `garmin_fail`) y manda un ntfy al móvil. Si el error es de acceso, el texto pide renovar `GARMIN_TOKENS_B64`. Antes no avisaba nadie: el estado del fallo no se publicaba y la cadena se detenía. Lo cierra la cadena en cuanto Garmin vuelve a funcionar; la vigilancia programada no lo toca.
- **Sin falsa alarma tras renovar el token:** con `garminconnect` 0.3 el secreto solo trae la caducidad del token de acceso (~1 día), que se renueva solo. Si la descarga funciona y esa fecha está a menos de 2 días, se marca `access_token_only` y no abre el aviso `garmin_token`.
- **Renovar el token:** en un ordenador, la versión de `garminconnect` que fija `requirements.txt` (pasos en `GUIA_TOKEN_GARMIN.md`), iniciar sesión con `Garmin(email, contraseña, prompt_mfa=…)` y `login(<carpeta>)`, y guardar en `GARMIN_TOKENS_B64` el base64 de `<carpeta>/garmin_tokens.json`. El token anterior duró unos dos meses (08/10 → 14/12/2026).

## V9.16 — El token de Garmin renovado se guarda solo
- **Por qué:** Garmin entrega un *refresh token* nuevo cada vez que renueva la sesión (una vez al día) y poco después deja de aceptar el anterior. La app releía siempre el secreto original y Garmin lo rechazó: el 14/12 y otra vez el 16/12/2026, a los dos días de renovarlo.
- **Qué hace:** dentro de un mismo job, los scripts de Garmin ya no sobrescriben `~/.garminconnect/garmin_tokens.json` si existe, así que usan el token que la librería acaba de renovar. Al final, el paso `token_writeback` (en *Heart Rate Enrichment* y *Historial largo*) cifra el token con la clave pública del repositorio y lo guarda en `GARMIN_TOKENS_B64`, pero solo si cambió y trae un `di_refresh_token`. No imprime el token y nunca hace fallar la cadena.
- **Requisito:** secreto `GARMIN_SECRET_WRITER`, un token *fine-grained* de GitHub con acceso solo a `garmin-recovery` y permiso **Secrets: Read and write**. Sin él, el paso avisa en el log (`missing_writer`) y no guarda nada. Desde V9.20 la app avisa de su caducidad.

## V9.20 — Avisos del guardado del token
- **Resultado publicado:** `token_writeback` añade a `garmin_status.json` la clave `token_writeback` (`result`, `detail`, `checked_at` y `writer`). Ese archivo lo publica el *Heart Rate Enrichment*, así que la cadena y la vigilancia lo leen sin cambiar ningún workflow. `garmin_metrics` lo reescribe en cada Sync: el aviso refleja siempre el último guardado.
- **`token_save`:** salta si el guardado falla (`error`), si falta `GARMIN_SECRET_WRITER` o si GitHub lo rechaza (401/403, caducado o revocado).
- **`writer_expiry`:** salta 14 días antes de que caduque `GARMIN_SECRET_WRITER`. La fecha sale de la cabecera `GitHub-Authentication-Token-Expiration` de una consulta a la clave pública del repositorio; sin cabecera, el token no caduca (`no_expiry`). Un fallo de red se apunta como `error` y no avisa.
- Ambas claves están en los ámbitos `chain` (issue) y `watchdog` (issue + ntfy al móvil, una vez por problema). Pasos para renovar: `GUIA_TOKEN_GARMIN.md`.

## V9.73 — Una respuesta vacía no borra las actividades
- **Fallo** (revisión del 24/12): si Intervals.icu respondía bien pero sin actividades, `sync_fetch_activities` guardaba `activities.json` vacío y marcaba la descarga como correcta: la semana quedaba con 0 sesiones y carga 0. Bienestar ya estaba protegido.
- **Arreglo** (`ingest.suspicious_empty`): si lo guardado tiene actividades dentro de los 90 días pedidos, un vacío cuenta como fallo de la fuente (`kind: empty`). Se conservan `activities.json` y `activities.csv`, la cadena sigue y, al tercer fallo seguido, salta el aviso de siempre.
- Un vacío sigue valiendo si no hay nada guardado o todo es de hace más de 90 días. Límite: no detecta una respuesta incompleta, solo la vacía.
- Pruebas: `test_actividades_vacias_v973.py`.

## V9.72 — WOD por parejas en la estimación y la calculadora
- Pedido por el atleta el 24/12, tras un AMRAP de 30' por parejas. Solo vale si es todo **a repartir**: trabaja uno mientras el otro descansa. Si hay algo a la vez (sincronizado, correr juntos) o son más de dos, dice por qué no lo estima.
- **La cuenta** (`wod_estimate.pair_factor`): lo que tardaría él solo, por la parte de ese tiempo que tardan entre los dos. Esa parte es la media de sus WOD a repartir y de un valor de partida, 0,60, que cuenta como uno más. A 24/12 hay dos: 0,60 el 31/10 y 0,62 el 24/12. Si el compañero tarda un 20 % más o menos que él, el tiempo cambia un 10 %, porque hace la mitad.
- **El rango** es el que usa el método cuando tiene menos de cinco errores (0,30 en logaritmo). Desde el quinto WOD por parejas sale de sus propios errores, y nunca es más estrecho que el individual.
- **No toca lo individual.** Estos WOD siguen sin contar para su ritmo, el marcador de la web ni la comparación con Garmin, así que la prueba limpia del 23/12 sigue su curso.
- Límite: el 0,60 se fijó conociendo esos dos WOD, y que los clave no prueba nada. La prueba son los siguientes.
- **Calculadora:** botón «Por parejas» y ritmo de la pareja; entiende «PAREJAS a repartir» en foto o texto, y en «60/45 cal» se queda con el mayor. Si la pizarra no dice cómo se reparte, cuenta que trabaja uno mientras el otro descansa y lo avisa.
- Desde el chat, se añade `"team":"parejas","split":"a repartir"` al WOD. Cómo registrarlos: `REGISTRO_ENTRENAMIENTOS.md`, «WOD por parejas».

## V9.71 — La web se publica sola al acabar cada ciclo
- **Fallo** (visto el 23/12, aprobado el arreglo por el atleta): la publicación de fin de ciclo de V9.28 no saltaba. `pages.yml` esperaba con `workflow_run` a que acabara el monitor, pero GitHub no encadena ese evento a un workflow lanzado con el token de la propia cadena: 0 veces en 21 ciclos (20 a 23/12).
  - La web se actualizaba porque la tarea que escribe `app/analisis_ia.md` lo sube unos 30 s después de CrossFit. Sin análisis nuevo, se quedaba con los datos del ciclo anterior. Pasó una vez, el 23/12 a las 17:16, tras un Sync a mano sin novedades.
  - Además, esa publicación sale antes de que acabe el monitor: la tarjeta «Ciclo …» de Sistema enseñaba el estado del ciclo anterior hasta que algo volviera a publicar la web.
- **Ahora** el monitor la lanza con `workflow_dispatch` como último paso, después de guardar `delivery_status.json` y `workflow_health.json`. Necesita `actions: write`. En un ciclo normal la web se publica dos veces: al llegar el análisis, unos 70 s después de CrossFit, y al acabar el monitor.
- Si a los 90 s nadie la ha publicado, `cycle_delivery` la pide él mismo y espera a que termine, en vez de esperar 5 minutos y dar «Web publicada: sin confirmar».
- `pages.yml` deja de escuchar `workflow_run`: solo servía para lanzar publicaciones que se saltaban tras los vigilantes programados.

## V9.70 — La calculadora de WOD y halterofilia
- Pedida por el atleta el 23/12: estimar la pizarra él mismo por la mañana. Es un artefacto privado de Claude, aparte de la web; el código está en `calculadora/` y cómo actualizarlo, en `calculadora/README.md`. No cambia la decisión del día ni el Sync.
- **El mismo método en dos sitios.** La página calcula en el móvil con la hoja recién leída, así que `calculadora/wod.js` y `halterofilia.js` repiten `wod_estimate.py` y `lift_estimate.py`. `test_calculadora_v970.py` pasa por los dos todo el historial, 200 WOD y 200 sesiones inventados: si cambia un método y no su copia, la CI falla. También comprueba que la página solo lee la hoja y que entiende las pizarras tal como las pone la app del box.
- Lo que la CI no puede ver es si el artefacto publicado está al día: tras cambiar `calculadora/`, hay que publicarlo otra vez.
- La CI se lanza también cuando solo cambia `calculadora/`.
- En la web, enlace en la decisión de Hoy y en los dos marcadores de Entrenos. A quien no sea el atleta no se le abre.

## V9.69 — La app se adapta a la pizarra del box
Dicho por el atleta el 23/12/2026: no elige sus entrenamientos. Los programa el entrenador del box, salen a las 6:00 y no los conoce hasta ese día. La app sugería sesiones para 7 días, en rojo decía «sin WOD» y aconsejaba separar los días duros: consejos que no puede seguir. Ninguno de estos cambios toca la puntuación, el color, el RPE máximo ni el volumen (comprobado: con los mismos datos, `history/` sale idéntico).
- **Cómo adaptar la pizarra** (`decision.BOARD`): cada color dice qué hacer con olímpicos, fuerza, WOD, gimnásticos y técnica. En la web va dentro de la decisión, abierto si el día no es verde; en el informe sustituye a «En el box hoy» y a la tabla de reglas por tipo de sesión, que en rojo ponía RPE 4 aunque la decisión permite 6 desde V9.22. La regla del rojo sigue igual hasta la revisión de final de enero.
- **Dolor durante el entreno** (`sensations.PAIN`, `discomfort.open_pain`): se pregunta solo al registrar una sesión (zona, nivel y movimiento). Motivo: el 23/12 la encuesta decía «Ninguna» y el antebrazo izquierdo dolió desde el complex. Sale en Hoy, en el informe, en `readiness_v3.json → pain` y en `panel_claude.json → dolor`; no en el aviso del móvil (decisión del atleta).
  - Se quita al entrenar la zona sin dolor (sesión con movimientos que la cargan, `LOADS`, y la pregunta contestada) o a los 3, 7 o 14 días (leve, moderado, fuerte). Una mañana sin molestias no lo quita. Los días y los consejos por zona (`ADAPT`) son orientativos, sin validar.
  - Cuenta como molestia nueva y en la carga de agarre, porque hasta el 22/12 se apuntaba como molestia de la encuesta. No cuenta en la validación de los modelos.
  - Segunda vez en 28 días: sugiere un fisio si no mejora en una semana; tercera, o dolor fuerte, que lo consulte.
  - De paso: antebrazo y trapecio entran en las zonas con movimientos propios, y «Espalda baja» y «Espalda alta» vuelven a enseñar las sesiones que las cargan (desde V9.8 no encontraban ninguna).
- **Tu margen** (`week_plan`, antes «Tu plan»): cuánto apretar los próximos 7 días, no qué hacer: «puedes apretar», «con control», «suave» o «descanso». Solo cuenta lo que ya ha pasado; antes suponía sesiones duras futuras para espaciarlas.
  - Tras una TN la app no decide si entrena: pone «suave» y ese día manda el color. Si la TN fue en viernes o sábado, «descanso». Regla del atleta, confirmada el 23/12; hasta ese día entrenó 10 de 11 veces tras una TN de domingo a jueves y 0 de 4 tras una de viernes o sábado.
  - Hoy nunca da más margen que la decisión (antes podía decir «exigente» en ámbar). En `panel_claude.json`, `mejora.plan[].tipo` pasa a `mejora.margen[].margen`.
- **Descarga:** un dato, no un consejo. Fuera el aviso de Hoy; en Entrenos y en la sección 8 («Fatiga acumulada») se dice sin recomendarla y sin ocupar una prioridad. `weekly_checks.deload` devuelve `cumple` (antes `adelantar`). El aviso del móvil solo la menciona por HRV, FC en reposo o días en ámbar o rojo.
- **Fuera las sesiones planificadas** (`planned.py`, secreto `PLANNED_CSV_URL`): nunca se activaron. La pestaña `Planificados` de la hoja no se toca; el secreto, si existe, se puede borrar.
- Textos corregidos: la gráfica de RPE decía «rojo 4» y dos explicaciones aún contaban el híbrido entre los modelos que deciden (no lo hace desde V9.59).

## V9.68 — El aviso de sensaciones mira la encuesta del chat
- **Fallo corregido** (visto por el atleta el 22/12): tres textos pedían apuntar las sensaciones en Intervals aunque la encuesta del día estuviera hecha: «Acciones pendientes» de `informe.md`, las recomendaciones de `informe_completo.md` y las notas del v3 (`readiness.notes`, que también salen en el resumen). Solo miraban los campos de Intervals, siempre vacíos.
- **Ahora** usan `sensations.answered` (`sensaciones_registro.json`, vale la completa o la de al despertar). Si está hecha, no sale nada; si no, «Falta la encuesta de sensaciones de hoy: respóndela en el chat».
- **No cambia** la puntuación, la zona ni el RPE máximo. La encuesta no se copia a Intervals ni entra en el v3 a propósito: se usa para validar los modelos, y meterla en la nota haría que se examinaran con sus propias respuestas.

## V9.67 — Estimar las cargas de halterofilia
- Decisión del atleta (22/12): lo mismo que con los WOD, para sus sesiones de halterofilia. No cambia la decisión del día ni las cargas orientativas de Progreso.
- **Qué hace** (`lift_estimate.py`): de cada bloque con barra (un movimiento o un complex) predice la carga de la última serie a su esfuerzo habitual (la mediana de sus últimos RPE, hoy 7), con un rango en el que caben 8 de cada 10 errores ya vistos, y cómo subir hasta ahí. Una sola regresión sobre el logaritmo de la carga aprende su nivel, cada levantamiento, cada complex, las repeticiones, si después viene otro bloque de lo mismo, el RPE y la mejora por semana, frenada hacia los valores de partida (`BASES`, `LIFTS`, `PRIORS`) cuando hay pocos datos. Una sesión pesa la mitad a los 60 días.
  - Entran las series con barra de snatch, clean, jerk, push press y sus complex, en filas `strength` o `mixed_strength` de la hoja (18 sesiones y 30 bloques hasta el 22/12). No entran los WOD, el calentamiento, los intentos de RM, los `benchmark` ni los bloques con RPE por debajo de 5,5 (la descarga no debe bajar lo previsto después). Una versión poco habitual («tall snatch») se aprende aparte.
  - Si sube de peso dentro de la última serie (2×73 + 1×76 en un 5x3), cuenta como una serie de 3 con la carga media; solo si el nombre o las notas dicen el esquema.
  - Prueba hacia delante, cada bloque solo con las sesiones anteriores (15 bloques de movimientos ya hechos, 04/11 a 21/12): error medio del 6 %, unos 5 kg, y 12 dentro del rango. Repitiendo la carga de la última vez, 9 %. Sabiendo el RPE, 5 %. La primera vez con un movimiento o complex, 11 % (6 casos, hasta un 30 %); no cuenta en la media.
  - Límites: el método se fijó el 22/12 conociendo ya esas sesiones. Cambiando los valores de partida al azar, el error queda entre el 5 y el 9 %, y siempre por debajo de repetir la última carga. La prueba limpia son las sesiones desde el 23/12 (`CLEAN_FROM`); no retocar esos valores sin volver a empezarla. Casi todo es RPE 7 y solo consta un fallo, así que no predice máximos (con RPE por encima de 9 no responde). Tampoco mira turno ni sueño: solo 2 de las sesiones probadas eran tras una TN.
  - Las cargas orientativas de los olímpicos (75, 80, 85 y 90 % del mejor single) siguen igual, pero no son la última serie: en 5 casos comparables acabó entre un 5 y un 23 % por encima.
  - Desde el chat, con la foto de la pizarra: `python -m garmin_recovery.lift_estimate '{"rpe":7,"exercises":[{"name":"3-position squat snatch","scheme":"5x1"},{"name":"squat snatch","scheme":"5x3"}]}'`. Sin argumentos, enseña el marcador.
  - En la web, Entrenos → «¿Acierta la estimación de halterofilia?».

## V9.66 — Estimar un WOD y comparar tu puntuación con la de Garmin
- Decisión del atleta (22/12), tras el estudio de otras apps. Ninguna de las dos cosas cambia la decisión del día.
- **Estimación de WOD** (`wod_estimate.py`): cada WOD se pasa a segundos (cantidad × segundos de partida de cada movimiento, `MOVES` y `CARDIO`, ajustados a la carga). De sus WOD anteriores se aprenden un factor personal y un ajuste por movimiento, frenados hacia el valor de partida cuando hay pocos datos. Sale un valor central y un rango en el que caben 8 de cada 10 errores ya vistos.
  - Entran los WOD individuales por tiempo, por rondas y AMRAP con resultado claro (28 hasta el 22/12). No entran EMOM, intervalos, parejas, un For Time sin tiempo ni un AMRAP sin saber dónde acabó la última ronda.
  - Prueba hacia delante, cada WOD solo con los anteriores (20 WOD, 29/10 a 22/12): error medio del 16 %, mediana del 13 % y 17 dentro del rango. Sumando tiempos teóricos, 37 %; con un único factor personal, 20 %; con el ritmo de los WOD más parecidos, 18 %.
  - Límite: los tiempos de partida se fijaron el 22/12 conociendo ya esos WOD. Cambiándolos al azar (±25 %), el error queda entre el 15 y el 23 %. La prueba limpia son los WOD desde el 23/12 (`CLEAN_FROM`); no retocar los tiempos de partida sin volver a empezarla.
  - Desde el chat, con la foto de la pizarra: `python -m garmin_recovery.wod_estimate '{"format":"AMRAP","duration_minutes":12,"prescribed_round":[{"name":"wall ball","reps":20,"load_kg":9}]}'`. Sin argumentos, enseña el marcador.
  - En la web, Entrenos: lo estimado bajo cada WOD y «¿Acierta la estimación de los WOD?». Si un WOD queda fuera por un movimiento que no reconoce, la web lo dice; se añade en `MOVES`.
- **Tu app frente a Garmin** (`backtest.rival`): la puntuación oficial (v2) y el Training Readiness de la misma mañana, sobre los mismos días. El juez es la recuperación de 0 a 10 al despertar, con veredicto desde 15 mañanas; sueño sentido, cansancio, esfuerzo relativo y rendimiento en el WOD frente a lo estimado solo describen. Gana una si acierta algo (ρ > 0) y el IC 90 % de la diferencia (remuestreo por bloques, semilla fija) no incluye el 0.
  - A 22/12: sueño sentido 0,64 frente a 0,23 (36 días, gana la app); cansancio 0,28 y 0,26, esfuerzo 0,21 y −0,09, rendimiento en el WOD 0,06 y 0,33 (20 días), sin diferencia clara. No cuentan los días en que Garmin calculó su puntuación con el entreno ya empezado.
  - Está en Sistema → «¿Funcionan los modelos?», en el informe del ciclo y en `panel_claude.json → mejora.validacion_garmin`.

## V9.65 — Dormir poco resta una sola vez
- Decisión del atleta (22/12): adelantar esta corrección, sin esperar a la revisión del rojo de final de enero.
- En la puntuación oficial (`reliability.recovery_assessment`), dormir menos de 6 h restaba por las horas (−25 con < 5 h, −15 con < 6 h) y otra vez por la puntuación de sueño de Garmin (−12 con < 60, −6 con < 75), que ya cuenta la duración. Ahora, con menos de 6 h restan solo las horas. Con 6 h o más no cambia nada: una puntuación baja indica mala calidad, no pocas horas.
- Efecto en los 63 días con puntuación (20/10 a 22/12): 13 días suben 6 o 12 puntos y 2 de 12 rojos pasan a ámbar, el 13/11 y el 22/12, los dos tras una TN y con la VFC normal. Los otros 10 rojos siguen: tenían la VFC al menos un 20 % por debajo. Ningún día pasa a verde.
- Lo ya guardado no se rehace: `history/model_predictions.csv` conserva lo que dijo la app cada mañana.

## V9.64 — El aviso de la mañana pregunta cómo te has levantado
- Mientras no haya encuesta «al despertar» con la recuperación de 0 a 10, el aviso de la app (ntfy) pasa a ser «¿Cómo te has levantado?», con el botón **Contestar**, que abre el chat de Claude donde espera el formulario (`notify.SURVEY_CHAT_URL`; tocar el aviso también lo abre).
- **No enseña la decisión** (ni etiqueta, ni RPE máximo, ni el color o la prioridad que la delatan, ni el aviso de descarga). Verla antes influye en la respuesta, y con esa respuesta se comprueba si la app acierta. El chat se la dice al contestar, desde `app/readiness_v3.json`.
- Cuándo (`survey_state`): antes de las 12:00 con M, MT, TN o libre. Tras una TN, cuando el reloj confirma que ha acabado el sueño principal (`wake_confirmed` de `morning_sleep_status.json`) o, si no lo detecta, desde las 14:00. Comprobado con las 12 TN del 24/10 al 22/12: habría preguntado siempre después de despertarse. Nunca si ya ha entrenado hoy.
- Tras una TN, el aviso de las 08:35 tampoco enseña la decisión: en 6 de esas 12 ya salía en rojo antes de dormir. Dice «primero duerme».
- Si sale otro aviso antes de contestar, vuelve a preguntar. Una vez contestada (la importa el Sync desde la pestaña `Registros`), el aviso es el de siempre.
- El chat: uno solo del proyecto, con un formulario siempre al final (`claude/encuesta-despertar.md` del proyecto). Si algún día se cambia de chat, basta con cambiar `SURVEY_CHAT_URL`. Vacío, el aviso es el de siempre.

## V9.63 — Se retira la página de registro; todo por el chat y la web
- Decisión del atleta (22/12): la página de Claude repetía la web y el chat. En tres días la usó para 6 encuestas y 1 descanso; los entrenos, el peso, el sueño y los tests siempre por el chat. Se retira entera: `pagina_registro/`, `apps_script/HojaApp.gs`, su revisión en la CI y todos los enlaces (web, avisos del móvil e instrucciones del informe). Lo registrado se conserva.
- **Encuesta al despertar:** pasa al chat (ver V9.64). El primer intento, con tareas programadas de Claude, se descartó el mismo día: sus chats solo admiten texto y su notificación no llegaba al móvil.
- Se conserva `registros_hoja.py` (pestaña `Registros` → JSON, secreto `REGISTROS_CSV_URL`): es por donde entra lo que registra un chat que no tiene el repositorio, como el de la encuesta. Las entradas nuevas llevan `source: "chat (pestaña Registros)"`. El formato de cada tipo está en `REGISTRO_ENTRENAMIENTOS.md` y una prueba importa esos ejemplos.
- Se conserva `app/panel_claude.json`: lo lee Claude para redactar el informe.
- La web gana en Entrenos la tarjeta **«¿Equilibro tirón y empuje?»** (repeticiones por patrón a 7 y 28 días, fuerza y WOD) con la carga de agarre de las últimas semanas; hasta ahora solo estaban en la página y en el informe.
- Aviso del móvil: dos botones, Panel e Informe.
- Paso manual opcional: en Apps Script, borrar el activador `actualizarHojaApp` y el archivo `HojaApp.gs`; después sobran las pestañas `Actividades`, `Hoy` y `Panel` de la hoja (nunca `Registros` ni `RPE`).

## V9.62 — Cinco preguntas al despertar y mejor registro
- La mini-encuesta al despertar añade agujetas y **«¿Cómo de recuperado te sientes ahora, de 0 a 10?»** (`recuperacion`, entero). Desde ahora es la respuesta con la que se validan los modelos por la mañana (`morning_index` = 10 − recuperación); antes, la media de tres preguntas, que no llegó a dar veredicto. Motivo: en el estudio de Rothschild (2024) la recuperación percibida, las agujetas, el estrés y el sueño eran lo que más ayudaba a predecir.
- Una respuesta «al despertar» dada después de empezar a entrenar ese día se guarda, pero no entra en la validación (se compara con el inicio de la primera sesión).
- Corrige: la encuesta que representa el día es la última **completa**. Una mini-encuesta guardada por la tarde tapaba la completa (pasó el 22/12) y dejaba el panel sin índice de bienestar.
- Panel: recuperación percibida junto a la oficial en «¿Cómo te sientes?» y, con dos o más mañanas, en la gráfica «¿Coincide lo que siento con lo que mide el reloj?». Página de Claude: las cinco preguntas, aviso si ya se ha entrenado, la previsión en el plan de 7 días y los dos ejercicios nuevos del catálogo.
- WOD: `performed.rx` y `limiting_factor` (respiración, agarre, fuerza o técnica) se enseñan en cada WOD; con 5 o más, qué frena más. `REGISTRO_ENTRENAMIENTOS.md` pide además `top_set_rpe` en el ejercicio principal.

## V9.61 — Previsión de la recuperación a 7 días
- `recovery_forecast.py`: recuperación oficial (v2) prevista para los próximos 7 días según el turno (tras TN, 2.º y 3.er día, turno de mañana, día de TN o libre), acercada a la media general cuando hay pocos días (3 días de peso) y corregida con la mitad del desvío de la última semana. Da un valor, el rango p10–p90 y un aviso: «flojo probable» (≥ 50 % de quedar por debajo de 60, o previsión por debajo de 60), «irregular» (25–50 %) o «normal».
- No usa la carga: en la prueba del 22/12, descontado el turno, el sRPE de 1, 2 y 7 días no tenía relación clara con la mañana siguiente (66–70 mañanas).
- Solo informa. No toca la zona, el RPE máximo ni el tipo de sesión del plan (`_with_forecast` se aplica después de decidirlo); en un día exigente que suele salir irregular, el motivo recuerda decidir por la mañana.
- Se comprueba sola: `replay` rehace las previsiones de los últimos 90 días con lo que se sabía entonces (una prueba verifica que no ven el futuro) y `check` las compara con «tu media» y «mañana como hoy». Se enseña solo con 20 días comprobados y si gana a las dos. A 22/12: 12,9 puntos de error frente a 17,8 y 19,9 (45 días; IC90 de la mejora frente a la media, 3,3 a 6,5); el rango acertó el 84 %.
- Sale en «Tu plan» (barra por día y «¿Acierta la previsión?»), en la tabla de 7 días del informe completo, en la previsión para mañana del informe de la noche y en `app/panel_claude.json → mejora.plan[].prevista/rango/aviso` y `mejora.prevision`.

## V9.60 — La regla de piernas vuelve a saltar
- Fallo: `muscle_recovery` (24–48 h sin piernas pesadas tras un ejercicio a RPE ≥ 8) no había saltado ni una vez desde el 28/10. Leía `rpe` en el ejercicio y la hoja guarda `top_set_rpe`; además esperaba los patrones `olympic` y `lunge`, que la app llama `olympic_lift` y `single_leg`. Sus pruebas usaban los nombres antiguos y no lo detectaban.
- Ahora el esfuerzo sale de `rpe`, `top_set_rpe`, el RPE de cualquier serie o, si solo consta la reserva, 10 − RIR; nunca del RPE de la sesión. El tren inferior lo decide el catálogo de ejercicios (`weekly_checks.group`: rodilla, bisagra y olímpicos con barra). Con el registro real habría saltado el 14/12 (complex con 105 kg, RPE 9) y el 19/12 (peso muerto 190 kg, RPE 8,5).
- `test_regla_piernas_v960.py` comprueba la regla contra `crossfit_insights.json`: todo ejercicio con un campo de esfuerzo tiene que leerse. Si la hoja cambia de nombres, la prueba falla.
- `exercise_catalog` guarda en caché por ruta absoluta: con la relativa, un proceso que cambia de carpeta (las pruebas) podía leer un catálogo vacío.

## V9.59 — El híbrido pasa a solo informativo
- Decisión del usuario (20/12). Motivo: frente al esfuerzo relativo es el peor de los cuatro (ρ +0,02, p Holm 1,0); con la regla anterior bajó la zona 24 de 64 días; desde V9.22 solo podía bajarla con la VFC de 7 días bajo el rango o la FC en reposo alta, señales que ya entran en el v2 y el v3.
- Ahora: zona = la más prudente entre el v2 (oficial) y el v3 (experimental). El híbrido sale en el registro con rol «informativo» y `used_in_decision: false`; si marca una zona peor, aparece como información. Si la VFC de 7 días está bajo el rango o la FC en reposo alta, sale «Aviso, sin cambiar la zona». Sin datos del híbrido la decisión ya no queda pendiente.
- La foto congelada del 17/10 (`e2e_2026-10-17.expected.json`) solo cambia en `decided_by` (ya no incluye el híbrido); la zona es la misma. Instrucciones del informe, panel, informe completo y README al día.

## V9.58 — Documentación y prueba de la web generada
- README al día (decía V9.23): estado, documentos de referencia y una sección «Qué hay ahora» con el panel, el informe visual, la página de Claude, la validación, el índice, el estado del ciclo, los datos de Garmin y las pruebas.
- `test_web_generada_v958.py` construye la web completa con los datos reales del repositorio: páginas principales y redirecciones, ningún bloque opcional roto, las 5 pestañas con sus tarjetas clave (Progreso y Sistema), días anteriores (se salta si el clon no tiene historial de Git, como en la CI) y todos los enlaces internos apuntan a un archivo que existe.

## V9.57 — Estadística: permutación por bloques y comparaciones múltiples
- Los días seguidos se parecen (autocorrelación) y se comparan cuatro modelos a la vez: los intervalos de Fisher salían optimistas. Ahora cada correlación de la validación (esfuerzo y respuesta fisiológica a 24/48 h) lleva un p por permutación de bloques de 7 días (Freedman–Lane cuando hay controles; bloques que empiezan en un punto al azar y al menos ~6 por serie; 999 permutaciones, semilla fija 20261220, así que el mismo histórico da siempre el mismo p) y el p corregido de Holm para la familia de modelos.
- Un modelo solo cuenta como útil si, además del intervalo, su p Holm es < 0,10. Efecto el 20/12: el v3 frente al esfuerzo (ρ −0,30, p bloques 0,11, p Holm 0,44) pasa de «útil» a «no probado»; el v2 sigue como oficial y la decisión no cambia (el estado de la validación no interviene en ella). A 48 h, la parcial del v2 resiste (p Holm 0,05), pero la relación directa no (ρ −0,13), así que el veredicto sigue sin decir «al revés».
- El informe nocturno muestra p bloques y p Holm en la tabla de validación.

## V9.56 — Papel del v3, completitud y frescura, franjas recuperadas
- El v3 ya limitaba la zona del día (la regla toma la más prudente entre el oficial y el experimental), pero la validación decía «se mantiene el v2» y el registro lo llamaba «sombra». Ahora: rol «experimental (limita)»; la validación dice que el v2 sigue como oficial y el v3 como experimental, que los dos limitan la zona y que el v3 no sustituye al v2. Sin cambios en la decisión.
- `data_quality.json` añade `completeness` (media de cobertura de 28 días, métricas por debajo del 90 %, lo que falta o está pendiente hoy) y `freshness` (edad de cada fuente, último día con VFC, FC en reposo y sueño; «al día», «con retraso» o «antigua» si alguna fuente tiene más de 6 h). Se ven en Sistema → Calidad y trazabilidad. Cambian los hashes de las pruebas golden (solo por estos campos, comprobado comparando la salida sin ellos, y por el nuevo nombre del rol).
- Puntualidad: columna «Lanzó» (cron, Apps Script, sin firma, perdida) con los datos del monitor, y recuento de recuperadas y perdidas. El monitor solo guarda el último día: las franjas anteriores salen con «—» en vez de adivinar.

## V9.55 — Dependencias menores y más datos para validar
- PyYAML 6.0.4 (validación de workflows en la CI) y `actions/configure-pages` v6 en Pages, en lugar de las PR de Dependabot #181 y #176 (cerradas, igual que #185, ya cubierta por V9.51). Comprobado con la CI y con la publicación de Pages tras fusionar.
- Aviso de la mañana: si aún no está la mini-encuesta al despertar, una línea «☀️ ¿Cómo te has levantado?» con cuántas mañanas van de las 15 que hacen falta para validar los modelos. En la página, junto a «Momento» de la encuesta, se explica que la de antes de entrenar es la que sirve para comprobar la puntuación.

## V9.54 — Pruebas de punta a punta de la lectura de Garmin
- `test_lectura_garmin_v954.py` ejecuta `garmin_metrics.main` y `garmin_activity_metrics.main` como en el Sync (carpeta propia, token en el entorno) con una API simulada que devuelve respuestas con la forma de las reales: escribe todos los JSON, una llamada opcional que falla no tumba la descarga, la segunda pasada es incremental y no pisa el token renovado en el job, el token queda con permisos 600 y un fallo de inicio de sesión deja el estado «error» sin archivos a medias.
- Cobertura: `garmin_metrics` 53 → 86 %, `garmin_activity_metrics` 52 → 85 %; total del paquete 84 → 86 %. El suelo de la CI sube al 84 %.

## V9.53 — Resto de la API de Garmin y récords personales (antes PR #202)
- `garmin_full.py` (de la PR #202 de otra sesión, puesta al día sobre V9.52 y garminconnect 0.3.22): en Garmin FC, tras el resto de descargas, guarda `garmin_full.json` (por día: resumen, SpO2, respiración, FC en reposo, Training Readiness completo, VO2max, hidratación, pisos; rangos: composición, pesajes, tensión, VO2max de 365 días, tendencias semanales, tolerancia de carrera, progreso anual; perfil: zonas, dispositivo, insignias, objetivos) y `garmin_records.json` (récords personales de Garmin, mejor y último VO2max, FC máx y umbral, máximos diarios). Quita datos personales y series intradía largas. Nunca rompe la cadena.
- Cambio respecto a la PR: rangos y perfil solo una vez al día (`ranges_date`); el resto de Syncs del día solo piden hoy y ayer (~18 llamadas en vez de ~35), para no acercarse al límite de peticiones de Garmin.
- `garmin_records.json` entra en las fuentes del análisis de Claude y en la copia mensual.

## V9.52 — Qué había detrás del resultado a 48 h, encuestas limpias y limpieza
- Análisis del «al revés» a 48 h (20/12, n 36): la puntuación v2 se explica en buena parte (ρ 0,78) por la VFC y la FC de esa misma mañana. Sin descontar nada, puntuación frente a respuesta a 48 h da ρ −0,18 (IC90 −0,44 a +0,11, sin relación clara). El −0,46 sale al quitar la respuesta de esa mañana: es la parte de la puntuación que no es fisiología del día (sueño, carga previa). No hay encadenamiento de carga: la puntuación no predice la carga del día siguiente (ρ 0,07) y solo 2 de 24 días con puntuación alta fueron seguidos de dos días fuertes. Conclusión: nada que cambiar en la decisión; el veredicto ya no dice «al revés» salvo que también lo diga la relación directa.
- La validación con la encuesta solo usa encuestas de antes de entrenar: las de después mezclaban el entreno del día (27 de 37). El ρ +0,39 «al contrario» que salía antes era ese efecto; ahora va por 10/15 días.
- En Hoy, si no hay mini-encuesta al despertar, un acceso directo («¿Cómo te has levantado?», 3 preguntas).
- Retirado `glance.py` (sin uso desde V9.45) con sus pruebas.

## V9.51 — garminconnect 0.3.22
- Sustituye a la 0.3.17 en `requirements.txt` y en los workflows de FC y del histórico largo. Revisado antes de subir: la librería se reorganizó por dentro (paquetes `client/` y `api/`), pero el archivo del token es el mismo (`garmin_tokens.json` con `di_token`, `di_refresh_token` y `di_client_id`, mismos `dumps`/`loads`), así que no hace falta renovarlo y volver a la 0.3.17 no lo rompe. Los 24 métodos que usa la app existen con los mismos argumentos (`get_endurance_score` solo añade `aggregation` opcional). `Garmin()` comprueba el perfil al iniciar sesión (`verify_login`). Las pruebas pasan con la 0.3.22 instalada. Comprobado con un Sync real (ver PR).
- Si algo fallara: revertir este PR. Para renovar el token, la guía `GUIA_TOKEN_GARMIN.md` vale con cualquiera de las dos versiones.

## V9.50 — Validación con la respuesta fisiológica a 24–48 h
- `backtest.physiology`: respuesta de cada mañana = VFC en z − FC en reposo en z frente a los 28 días anteriores (mediana y MAD; mañanas tras sueño de día fuera). Se compara la puntuación de la mañana de cada modelo con la respuesta de la mañana siguiente (24 h) y la otra (48 h): ρ de Spearman y ρ parcial que descuenta la respuesta de esa mañana (la puntuación ya la incluye) y el sRPE del día (y del intermedio a 48 h). Se espera ρ positiva; veredicto con ≥ 20 días.
- Primer resultado (20/12, n 33): a 24 h ningún modelo anticipa nada (v2 +0,02); a 48 h el v2 va al revés (ρ parcial −0,46, IC90 −0,68 a −0,16), igual que el híbrido y la decisión. Comprobado con 500 permutaciones de la puntuación: el método no tiene sesgo (mediana 0,01) y algo así sale por azar el 0,2 % de las veces. Es descriptivo: puede ser que los días buenos encadenes más carga en los dos días siguientes o que una VFC alta tienda a volver a su nivel.
- Se ve en Sistema → Regla de decisión → «¿Funcionan los modelos?» (con tabla 24/48 h), en la validación del informe, en la página de Claude y en `INSTRUCCIONES_INFORME.md`.

## V9.49 — Índice longitudinal por dominio
- `longitudinal.py`: cada test de la batería se compara con tu primera marca válida (misma versión) y con la ronda anterior. Un cambio solo es real si supera su cambio mínimo detectable, CMD = 1,28·√2·error típico (80 % de confianza). Errores típicos prudentes por test (3RM 2 %, 1RM olímpico 2,5 %, dominadas 6 %, HSPU 8 %, remo 2000 m 1,2 %, Fran 4 %): CMD 3,6 %, 4,5 %, 10,9 %, 14,5 %, 2,2 % y 7,2 %. Se eligió el 80 % porque con una batería cada 6–8 semanas el 90 % casi nunca vería un cambio real.
- Veredicto por dominio: mejora, retrocede, mixto, se mantiene, solo línea base o sin datos. No cuentan los tests hechos tras un TN o con la app en rojo por la mañana (primer informe del día).
- Señal de apoyo, orientativa y fuera del veredicto: e1RM (sentadilla, peso muerto) o singles (squat snatch, squat clean) de los entrenos, últimas 4 semanas frente a las 4 anteriores.
- Se ve como primera tarjeta de Progreso («¿Mejoro de verdad en cada dominio?», con la evolución de cada test y su banda de ruido), en la página de Claude (Tests, desde `panel_claude.json → indice`) y en el informe de Claude (`INSTRUCCIONES_INFORME.md`). Arranca con la primera batería tras la descarga de enero.

## V9.48 — Cobertura real y mapa de dependencias
- Cobertura medida solo sobre el paquete (`--source=garmin_recovery`): 84 % (17.915 líneas, 2.831 sin cubrir) el 20/12. Antes la CI contaba también los ficheros de prueba y la cifra salía inflada. La CI falla si baja del 82 %: una parte nueva tiene que entrar con pruebas.
- Sin cubrir por diseño: `pipeline_regression_tests.py` (es una prueba que la CI ejecuta aparte) y `sync_daily_analysis.py`, `sync_fetch_*` (solo corren con Garmin real en Sync). Los huecos de verdad: `garmin_metrics` (53 %), `garmin_activity_metrics` (52 %), `recovery_v23` (60 %), `monitor_v231` (66 %), `delivery_gate` (69 %).
- `DEPENDENCIAS.md`, generado por `python -m garmin_recovery.deps_map`: capas, qué workflow lanza cada módulo, qué importa y los módulos de los que más dependen otros (`optional_blocks`, `sensations`, `advanced_core`, `shift_calendar`). Una prueba falla si el mapa no está al día o un módulo nuevo no tiene capa.
- Sin uso en la cadena: `glance` (solo lo usan pruebas antiguas). Retirados de `site.py` siete datos que ya no leía ninguna página (turnos de «glance», progresión, curvas de FC, esfuerzo por sesión, sensaciones de hoy, pwa e informe completo); la web generada sale idéntica.

## V9.47 — Un único estado del ciclo
- Antes, el certificado decía «ready», la entrega «complete» y el monitor «attention» a la vez (20/12): el monitor contaba como aviso una franja que el cron de GitHub no lanzó pero sí Apps Script o un lanzamiento sin firma, aunque la cadena terminase bien. Ahora una franja recuperada es siempre información (`monitor_v231`).
- `cycle_delivery.unified` escribe `delivery_status.json → ciclo`: «correcto», «con avisos», «fallido» o «en curso», con sus motivos, a partir del certificado, las etapas (cadena, web, aviso) y el monitor (ciclo actual y alertas de aviso o error). Lo muestra la tarjeta del ciclo en Sistema y lo lee el informe de Claude. Un aviso omitido por no haber novedades (V9.46) no es un fallo.

## V9.46 — Índice del informe visual y menos avisos
- Informe visual: tras la decisión, «En breve» (las líneas del resumen de Claude del ciclo vigente, `ai_analysis.lead`) y una fila fija de botones que salta a cada tarjeta presente (`NAV`) y al análisis de Claude (`#analisis`).
- Avisos (`notify.quiet_reason`): no se avisa si `publish_gate.json` dice que no hay nada nuevo (un Sync repetido ya no avisa), y el aviso de la tarde (ciclo de las 16:45) solo sale si hay sesiones nuevas o cambia la decisión frente a lo ya publicado (`previous_published_fingerprint`, nuevo en el control de publicación). Mañana y noche avisan siempre con informe nuevo; un fallo de la cadena avisa siempre.

## V9.45 — Panel antiguo retirado
- Fuera `dashboard.py`, `dashboard_v813.py`, `web/dashboard.css`, `web/dashboard.js` y `app/dashboard.html` (unas 2.300 líneas). Las 6 tarjetas que aún usa la portada (respiración, carreras, ciclo y aviso, puntualidad, días e informes anteriores) están, sin cambios, en `legacy_cards.py`.
- Días anteriores (`dia/AAAA-MM-DD.html`): el informe visual de ese día (`informe_noche.build(root, rv3=instantánea)`, con `<base href="../">`). Si la portada fallara, se publica el informe visual.
- Pruebas del panel antiguo retiradas o adaptadas (la lógica que comprobaban sigue probada).

## V9.44 — Archivo mensual del registro de ciclos
- `report_cycles.json` pesaba 7,8 MB (252 ciclos con su instantánea de ~30 KB) y se reescribía 3 veces al día. Ahora `garmin_recovery/ledger_archive.py` (paso no bloqueante de CrossFit Insights, antes de las copias ligeras) mueve los ciclos con más de 21 días a `archive/report_cycles/AAAA-MM.json`. Con los datos del 20/12: 177 ciclos archivados (octubre 2,4 MB, noviembre 3,1 MB) y 75 en el registro (2,3 MB).
- Sin pérdidas: cada certificado se valida, el archivo mensual se escribe de forma atómica y se relee por huella SHA-256, y `ledger_safety.atomic_write_ledger(..., archived=…)` solo deja salir del registro los certificados que están idénticos en el archivo. Cualquier otro borrado o cambio sigue prohibido.
- Para toda la historia: `ledger_archive.all_cycles(root)`. La usan el informe mensual de fiabilidad (`reliability_history`, mismo resultado que antes) y el índice de `ledger_light`. Los demás lectores (puerta del informe, monitor, sync_guard, informe completo) solo miran ciclos recientes.
- Los JSON grandes de Garmin (`garmin_extended.json`, `garmin_stress.json`, `activities.json`…) empiezan el 06/10/2026: recortarlos a 90 días aún no reduce nada. Revisarlo hacia marzo de 2027.

## V9.43 — Mini-encuesta al despertar
- Tres preguntas al levantarse (sueño percibido, cansancio, molestias, con zona), guardadas con `moment="al despertar"` en `sensaciones_registro.json` (`sensations.MORNING`, `morning_by_date`, `morning_index`). No sustituye a la completa: `by_date` sigue quedándose con la última del día.
- Validación: `backtest.morning_survey_index` y, por modelo, `morning_survey` (puntuación de la mañana frente a la mini-encuesta del mismo día, ρ esperada negativa); veredicto en `model_validation.morning_verdict`, en el informe y en `panel_claude.json` (`mejora.validacion_manana`). Veredicto a partir de 15 mañanas.
- Página de registro: pestaña «Al despertar» (`#manana`). Aviso del móvil antes de las 12:00: botón «Al despertar» si aún no está la de hoy. El cierre matinal de Claude la recuerda si falta.

## V9.42 — Batería de tests del atleta
- Elegida el 20/12/2026: Fuerza (sentadilla trasera y peso muerto 3RM), Halterofilia (squat snatch y squat clean 1RM), Gimnasia (dominadas estrictas y HSPU, máximo seguido), Motor aeróbico (remo 2000 m) y Metcon (Fran). En `coaching.BATTERY`, con el orden de la semana de tests (`BATTERY_PLAN`, lo pesado separado 48 h) y las reglas de comparabilidad (`BATTERY_RULES`). Tests nuevos en el catálogo: `squat_clean_1rm`, `squat_snatch_1rm`, `hspu_max`.
- El panel (Progreso → «¿Mejoro en las pruebas de referencia?») muestra el estado de cada test (sin hacer, hecho, toca repetirlo a las 8 semanas). La página de registro de Claude pone la batería al principio de la lista de tests. La primera batería, tras la descarga de enero.

## V9.41 — Instrucciones del informe en una sola fuente
- `INSTRUCCIONES_INFORME.md` recoge todo (también el análisis de la app de cada franja y el registro de entrenamientos); las instrucciones del proyecto en claude.ai solo dicen que se lea y se siga.

## V9.40 — Portada más corta y sin datos repetidos
- **Hoy:** héroe, «Tu semana» (con la carga frente a tu media, antes «¿Cuánto estás entrenando?»), «¿Cómo estás frente a tu normal?» (con la línea «Frente a ayer», antes «Cambios recientes»), «¿Cómo te sientes?» y «Tu plan» (sesiones de hoy y próximos 7 días, antes «Hoy y mañana» + «Próximos 7 días»). Fuera «Ver todo el detalle» y el vistazo rápido: cada dato estaba repetido en otra tarjeta.
- **Recuperación:** las señales a favor y en contra van plegadas en «¿Qué dicen los modelos?» (sin repetir puntuaciones); «Esta noche» dentro del sueño; una sola tarjeta «¿Cómo me afectan los turnos?» (tipo de día + post-TN mes a mes plegado); la respiración va abajo salvo que esté alterada.
- **Entrenos:** el aviso de grupo muscular solo aparece si hay algo; «Carrera» y «Carreras» en una tarjeta.
- **Progreso:** absorbe Rendimiento (5 pestañas); HRV y FC mes a mes y semana a semana en una tarjeta; la proyección de halterofilia junto a los olímpicos; récords, fuerza y olímpicos muestran 4 y pliegan el resto (`fold_after`).
- **Sistema:** la lista de informes anteriores, plegada.

## V9.39 — Fusión de duplicados en la web
- **Un solo informe visual:** `informe_visual.html` lo genera ahora `informe_noche.py` con las tarjetas del antiguo informe visual del ciclo (`visual_report.build(root, parts=True)`: modelos, sueño con fases, HRV y FC, estrés y Body Battery, carga con balance Garmin, sesiones de hoy, sensaciones y turnos) más las gráficas de V9.38 y, por la noche, el texto de Claude. `informe_noche.html` redirige a `informe_visual.html`. Si el informe unificado fallara, se publica el sencillo del ciclo. Marcas nuevas: `modelos`, `energia`, `hoy`, `sensaciones`, `turnos`.
- **Un solo panel:** lo que solo estaba en el panel antiguo pasa a la portada: respiración nocturna (Recuperación), carreras (Entrenos) y una pestaña **Sistema** (ciclo y aviso, puntualidad, modelos y regla de decisión, calidad y trazabilidad, panel de días anteriores, informes anteriores). `panel_completo.html` redirige a `./#sistema`; el panel antiguo solo se publica si la portada falla, y sigue usándose para `dia/AAAA-MM-DD.html`.
- **Sensaciones una vez:** en «Hoy», la tarjeta «¿Cómo te sientes?» se despliega con la encuesta completa (antes había un resumen y la misma tarjeta otra vez en «Ver todo el detalle»).
- **Sin copias en Markdown en la web:** `informe.md`, `informe_semanal.md` e `informe_completo.md` ya no se copian al sitio (siguen en `app/` del repositorio y el informe completo se publica en HTML).

## V9.38 — Informe de la noche con gráficas
- `garmin_recovery/informe_noche.py` genera `informe_noche.html` en la web (lo llama `site.py`): decisión con anillo de puntuación, VFC/FC en reposo/sueño/carga frente a su referencia, y el texto que Claude guarda a las 23:10 en `app/informe_noche.md`. Las líneas `<!-- grafica:CLAVE -->` del texto se sustituyen por gráficas SVG (recuperacion, vfc, fc, sueno, carga, calendario, semanas, progreso, patrones); la lectura que sigue a la marca va dentro de la tarjeta, y las gráficas no citadas salen al final. Sin texto del día (primera línea `<!-- cycle_id: … -->` de otra fecha), la página muestra solo las gráficas.
- `pages.yml` publica también con los cambios de `app/informe_noche.md`. El aviso del ciclo de las 22:45 lleva el botón «Informe noche» en lugar de «Informe». Instrucciones para Claude en `INSTRUCCIONES_INFORME.md` (sección «Informe de la noche en el panel»).
- Ojo (V9.28): un Sync repetido en la misma franja ya no republica el panel, porque CrossFit solo lanza el monitor si `publish_gate` ve cambios.

## V9.35 — Preguntar cómo clasificar un movimiento nuevo
- Regla del atleta (19/12/2026): un movimiento que la app no sabe clasificar **no se cuenta como «otro»**: queda fuera del equilibrio y se pregunta. `weekly_checks.wod_groups` devuelve `UNKNOWN` (`("?",)`) y `balance` lo lista en `sin_clasificar`.
- Se pregunta en la sección 8 («Movimientos por clasificar», prioridad 2), en el aviso del móvil (❓) y en la página (Análisis), donde se elige con un toque. La respuesta va a `Registros` (tipo `clasificacion`) y `registros_hoja` la guarda en `clasificacion_movimientos.json`, que manda sobre las reglas automáticas en los WOD y en las series de fuerza. Desde el chat se edita ese archivo directo a `main` (añadido a `CLAUDE.md`).

## V9.34 — Clasificación de los movimientos combinados
- Reglas del atleta (19/12/2026) para el equilibrio: **wall ball** = pierna + empuje; **devil press** = tirón + empuje; **SDHP** = tirón; **toes to bar** = core + tirón.
- En las series de fuerza, los combinados (thruster, wall ball, devil press) y el core (toes to bar) cuentan igual que en los WOD; antes no entraban en ningún patrón.

## V9.33 — Los burpees cuentan como empuje
- Regla del atleta (19/12/2026): todas las variantes de burpee (sobre la barra, sobre la mancuerna, al cajón, al disco, sin salto) cuentan como **empuje** en el equilibrio, porque todas llevan la flexión. Antes no entraban en ningún patrón.

## V9.32 — El equilibrio tirón/empuje cuenta los WOD
- **Regla del atleta (19/12/2026):** el equilibrio total tirón/empuje cuenta los WOD, y «olímpicos» son solo los movimientos con barra y los complex con barra; snatch y clean con mancuerna o kettlebell son tirón.
- `weekly_checks.wod_rows` lee las repeticiones de cada movimiento de `performed.totals` del Detalle JSON (antes la lista resumida perdía, p. ej., los 38 chest to bar escalados del 18/12 y los 30 pesos muertos del WOD del 14/12) y usa `metcon_exposure` solo para los WOD sin totales, sin contar dos veces. `wod_groups` clasifica: los que mezclan dos patrones (clean + shoulder to overhead, clean & jerk con mancuerna, thruster) suman en los dos; burpees, carrera, remo, bici y comba no entran; toes to bar, sit-ups y V-sit van a core.
- El equilibrio y su aviso usan **repeticiones de fuerza + WOD** (tirón/empuje < 0,5 con ≥ 50 de empuje en 28 días); las series de fuerza se conservan aparte y, si solo ahí el tirón es bajo, sale como observación (el tirón llega de los WOD, gimnástico y con agarre). El agarre también lee los WOD completos.
- Con los datos del 19/12: 28 días, tirón 785 y empuje 1.069 repeticiones (0,73); 7 días, 327 y 296. En fuerza sola, 20 frente a 74 series.

## V9.31 — Los días de MT son de descanso
- Desde el 19/12/2026 el atleta no entrena los días de turno MT (08–22). `rest_days.load` añade esos días del calendario de turnos (`MT_REST_FROM`) como descansos confirmados (`source: "turno MT"`), sin tocar `descansos_registro.json`; si ese día aparecen sesiones, es un conflicto y no cuenta, como siempre.
- El plan de 7 días (`week_plan`) pone «descanso» los días de MT (antes, «movilidad o descanso»).

## V9.30 — Página: sueño desde fotos, tests, corregir filas y aviso del puente
- **Sueño tras TN desde la página:** fotos del reloj → Claude lee inicio, fin, horas, puntuación, fases y VFC → se revisa → fila `sueno` en `Registros`. `registros_hoja` lo convierte en una entrada de `manual_sleep_overrides.json` con el mismo formato que las del chat (`sleep_start_local`/`sleep_end_local` con zona horaria, `window_confirmed`, `reason`, `registro_id`); valida rangos; **nunca sustituye una corrección hecha por chat** y sí una anterior de la página. El importador se ejecuta también al principio del **Sync** (antes de Garmin), así que la corrección cuenta en ese mismo ciclo.
- **Tests de referencia desde la página** (fila `test`) → `tests_registro.json` con `coaching.record_test` (ahora admite `extra`: `registro_id`, `source`). El panel de Claude recibe `tests` (`coaching.tests_summary`).
- **Corregir una fila de la pestaña RPE** desde «Últimos»: carga la fila completa, se edita y se sustituye esa misma fila (`update_values`), comprobando antes que el ID no ha cambiado. Nunca borra.
- **Aviso si el puente se para:** la página avisa si la pestaña `Hoy` lleva más de 60 min sin actualizarse o si el Apps Script anota errores.
- **Fallo evitado antes de publicar:** el importador leía `manual_sleep_overrides.json` como si tuviera `entries` y, al guardar, habría borrado las correcciones del chat; ahora lo lee por `days` y, si el archivo es ilegible, no lo toca.

## V9.29 — Vigilancia semanal, validación con la encuesta y resumen del domingo
- **`garmin_recovery/weekly_checks.py`:**
  - *Equilibrio*: series de fuerza por patrón (empuje, tirón, rodilla, bisagra con los curl femoral, olímpicos) en 7 y 28 días, a partir del catálogo; sesiones aeróbicas de ≥ 20 min en 7 días (Intervals o `type: aerobic` en la hoja). Avisa si tirón/empuje < 0,5 en 28 días o no hay aeróbico en 7.
  - *Descarga*: los criterios del atleta (19/12/2026), en `DELOAD`: en 3 de los últimos 5 días HRV < 50 ms, FC en reposo > 58 lpm o decisión ámbar/roja fuera de los post-TN, o molestias nuevas (moderadas o más en una zona no marcada en las 2 semanas previas, en los últimos 3 días).
  - *Agarre*: repeticiones de tirones gimnásticos, snatch/swing/peso muerto y olímpicos (metcons y fuerza) en 7 días frente a la media de 3 semanas, con las molestias de antebrazo, codo o muñeca; avisa por encima de 1,5×.
- Entran en la **sección 8** (Descarga con prioridad 3 si se cumple; Equilibrio y Agarre con 1–2), en `app/panel_claude.json` (`semana`) y en el **aviso del móvil** (solo el tipo de señal, sin cifras).
- **Validación con la encuesta** (`backtest`): cada modelo frente al índice de la encuesta del día siguiente (media de los 7 ítems, ≥ 5 respondidos); `survey_verdict` en `model_validation`, en la sección de validación del informe y en el panel. Avisa si la mayoría de encuestas son de después de entrenar (19/12: 27 de 36; la correlación sale positiva, probablemente porque los días buenos se entrena más fuerte).
- **Resumen semanal** (`notify.weekly_message`): con el informe de las 22:45 del domingo, un segundo aviso con sesiones, sRPE frente a la semana anterior, series por patrón, aeróbicas, récords de la semana, criterio de descarga y la propuesta de la semana siguiente según los turnos. Sin datos fisiológicos.
- Nota a V9.28: CrossFit solo lanza el monitor (y con él la publicación del panel) si `publish_gate` ve cambios; un Sync repetido en la misma franja sin cambios no republica.

## V9.28 — Una publicación del panel por ciclo
- `pages.yml` ya no se lanza con el aviso `garmin-monitor` ni con los commits de los bots de la cadena («Garmin Recovery Bot», «github-actions[bot]»): publica cuando termina el monitor que lanza CrossFit Insights (`workflow_run`, solo si ese monitor vino de `repository_dispatch`, no de los vigilantes programados), así que incluye también `delivery_status.json` y `workflow_health.json` del ciclo. Antes cada commit de datos lanzaba otra publicación que cancelaba la anterior: 99 de 244 desde el 30/11.
- Sigue publicando al momento con los commits que no son de la cadena: análisis de Claude, registros dictados en el chat, fusiones de código y la ejecución manual.

## V9.27 — Botones en el aviso del informe (cambiados en V9.63)
- El aviso al móvil de cada informe nuevo lleva hasta tres botones (acciones `view` de ntfy): **Registrar** (o **Apuntar RPE** si hay sesiones sin RPE) abre la página de Claude en «Entreno»; **Encuesta** si hoy aún no hay encuesta (si ya la hay, **Panel**); **Informe** abre el informe completo. Solo enlaces: ningún dato fisiológico.

## V9.26 — Recuperación, progreso y análisis en la página de Claude (retirado en V9.63)
- **`garmin_recovery/panel_claude.py`** (paso no bloqueante en *CrossFit Insights*, tras validar la app) escribe `app/panel_claude.json` (~30 KB): decisión y modelos, señales, HRV/FC/sueño de hoy frente a tu rango, 28 días de tendencia, carga (forma, ACWR, monotonía, sRPE de 10 semanas), progreso de los ejercicios (primero los de barra, con 1RM mínimo Epley ≤ 10 reps) y récords por repeticiones, prioridades y plan de la sección 8, adherencia y validación de modelos, análisis de Claude, encuesta de 14 días y peso de 90 días. Solo copia cifras ya calculadas; si una parte falla queda vacía.
- **`HojaApp.gs` V9.26** copia ese archivo a la pestaña `Panel` (trozos de 40.000 caracteres, con apóstrofo para que la hoja no lo interprete).
- **La página** tiene tres secciones nuevas: Recuperación (modelos, señales, gráficas de HRV con rango, FC, sueño, franja de decisiones, carga semanal, mapa de sensaciones y peso), Progreso (evolución por ejercicio y récords) y Análisis (texto de Claude, prioridades, lo que va bien, plan de 7 días, adherencia).

## V9.25 — Fechas de la página como texto y descansos previstos
- **Fallo:** al añadir filas, Google Sheets convertía las fechas y horas que enviaba la página en números de serie («46375», «0,89»), y el importador las habría descartado. La página escribe ahora fechas y horas con apóstrofo (texto), y el importador convierte además cualquier número de serie que llegue.
- **Descansos previstos:** la página deja marcar descanso hasta una semana por delante; el importador cuenta esas filas como `futuros` y las importa cuando llega el día (antes eran «ignorados»).

## V9.24 — Página de registro en Claude (retirada en V9.63)
Una página de Claude (privada, «Registro Garmin Recovery») para registrar sin chat: entrenos, encuesta de sensaciones, peso y descansos. **No sustituye nada:** el registro por chat, la hoja, los workflows y el panel siguen igual; la página es otra forma de escribir en los mismos sitios. Copia del código en `pagina_registro/index.html` (la que se usa es la de Claude).

- **Entrenos:** eliges la actividad de Garmin del día (pestaña `Actividades`), dictas o escribes lo que hiciste (y, si quieres, una foto de la pizarra), Claude lo estructura con las reglas de `REGISTRO_ENTRENAMIENTOS.md` y el catálogo de ejercicios, contesta lo que falte, revisas y se añade una fila a la pestaña `RPE` (o a `Pendientes` si la actividad aún no ha llegado). Avisa si el ID ya tiene fila y nunca borra. Relee la fila al guardar.
- **Encuesta, peso y descanso:** van a la pestaña `Registros` (`ID registro | Fecha | Hora | Tipo | Datos JSON | Registrado`); el peso también a `Peso`. Las mismas preguntas y opciones que `sensations.QUESTIONS`.
- **Puente hoja ← GitHub** (`apps_script/HojaApp.gs`, activador cada 15 min): copia `activities.json` (21 días) a `Actividades` y la decisión y los turnos a `Hoy`, leyendo los archivos públicos del repositorio. Nunca toca `RPE`, `Planificados`, `Pendientes` ni `Peso`. Necesita el permiso `spreadsheets` en `appsscript.json` y ejecutar una vez `instalarHojaApp()`.
- **Hoja → GitHub** (`garmin_recovery/registros_hoja.py`, paso no bloqueante al principio de *Advanced Analytics*): lee `Registros` publicada como CSV (secreto `REGISTROS_CSV_URL`) y añade a `sensaciones_registro.json`, `peso_registro.json` y `descansos_registro.json` lo que falte, con `source: "página de registro"` y `registro_id` (nunca importa dos veces la misma fila; un descanso ya registrado ese día no se duplica). Sin secreto, no hace nada. Si no puede publicar, deja el árbol como estaba y lo reintenta el siguiente ciclo.
- Los entrenos no pasan por el importador: la cadena ya lee la pestaña `RPE`.

## V9.23 — Catálogo de ejercicios completo y README al día
- **Catálogo:** 35 ejercicios nuevos y alias para los que se apuntaban con varios nombres (p. ej. «sentadilla frontal» → front squat; «feet elevated ring row» y «ring row feet elevated» → ring row pies elevados; «chest-to-bar pull-ups» → chest to bar). Patrones nuevos: «tirón horizontal», «combinado», «comba», «olímpico (mancuerna)».
- **Prueba nueva** (`test_catalogo_v923.py`): falla si un ejercicio registrado (`exercise_history.json` o el detalle de `crossfit_insights.json`) no está en el catálogo o si un alias apunta a dos ejercicios. Si falla tras un registro nuevo, añade el nombre al catálogo.
- **README:** cabecera con el estado actual, la regla de decisión vigente y los 9 workflows reales. `pyproject.toml` pasa a 9.23.0.

## V9.22 — El híbrido necesita confirmación y el rojo es realista
- **Híbrido:** solo baja la zona un nivel si lo confirma una señal propia: la HRV de 7 días por debajo de tu rango normal (`components.hrv.band == "suprimida"`) o la FC en reposo/nocturna alta (`components.cardiac.z ≤ −1`). Si no, se mantiene la zona base y `divergence` explica que el híbrido no se confirma. El registro del híbrido guarda `corroborated` y `corroboration`; `decision_zone` (y el validador) lo respetan, y sin el campo se comporta como antes.
- **Por qué:** en la validación del 17/10 al 19/12 (37 días), el híbrido no se relaciona con el esfuerzo relativo real (ρ = 0,02) ni la decisión operativa tampoco (ρ = 0,06); v2 y v3 sí (−0,23 y −0,30). El 19/12, con base ámbar, el híbrido la bajó a rojo sin que la HRV ni la FC lo apoyaran.
- **Rojo:** RPE máx. 6 y volumen 40–60 %: técnica con barra ligera, zona 2 o fuerza ligera, sin WOD, cargas pesadas ni series al fallo. Antes era RPE 4 y en 28 días se superó 7 veces sin peor recuperación al día siguiente. Los topes guardados en el historial (`rpe_cap`) no cambian.
- Foto e2e regenerada (`tests_fixtures/e2e_2026-10-17.expected.json`): solo cambian el RPE máximo y la primera línea del resumen en rojo.

## V9.21 — La sección 8 cuenta la encuesta de sensaciones
- **Fallo corregido:** «Registro de sensaciones» solo miraba las columnas de Intervals de `history/daily.csv`, así que decía «0 de los últimos 14 días» aunque la encuesta del chat (`sensaciones_registro.json`) se hiciera casi a diario, y ocupaba una de las tres prioridades con un consejo falso (apuntarlas en Intervals).
- **Ahora:** cuenta los días de calendario de los últimos 14 con encuesta o con datos de Intervals, sin contar dos veces el mismo día, y muestra el desglose. Prioridad 2 si no hay ninguno, 1 si hay menos de 7. La regla 4 del informe pide la encuesta, no Intervals.

## V9.18 — Pestaña «Hoy» compacta
- Arriba: anillo con la recuperación oficial (v2) y el color de la decisión, la decisión, RPE máximo, volumen y si los modelos coinciden.
- **Tu semana:** los 7 últimos días con la carga (sRPE), el turno según el calendario y un punto con la zona de la decisión de cada día.
- **Frente a tu normal:** cada indicador con su línea de 7 días sobre la banda habitual (p10–p90, la misma de antes). Las barras de rango siguen dentro de «Rangos al detalle».
- **Cómo te sientes:** el índice de bienestar y los ítems peores de la encuesta. La tarjeta completa, el vistazo (carga, molestias, récords, próxima exigente), la carga semanal y «Hoy y mañana» siguen dentro de «Ver todo el detalle»: no se ha quitado nada.
- Clases nuevas con prefijo propio (`wkx-`, `tx-`) para no chocar con las barras semanales de Entrenos.

## V9.74 — La tabla de levantamientos no desborda el móvil
- En pantallas de 320 px la pestaña Progreso se salía 64 px por la derecha por la tabla «Halterofilia: ¿voy según lo previsto?». Ahora la tabla se desplaza dentro de su tarjeta (`.tbl-x`, enfocable con teclado).

## V9.75 — Arreglos de la revisión del 28/12

- **Garmin:** un Sync con la API caída ya no pisa los datos del día; un día sin ningún dato no cuenta como «al día», y el aviso salta si cualquiera de las fuentes (FC, estrés o extendidas) se atrasa.
- **Copia mensual:** entran los registros del atleta, los históricos y `archive/report_cycles/`.
- **Calculadora:** «1.000 m» son mil metros; las series «5x(2+1)» y «5x3 70%» se leen bien; las sentadillas con mancuerna no se toman por barra; las reps sueltas de un AMRAP no se descuentan de metros o calorías.
- **Web:** el service worker no guarda páginas de error y el panel avisa si sus datos no son de hoy.
- **Avisos:** Sync y Advanced avisan al fallar; el post-sueño deja de salir «con avisos» por su hora objetivo.
- **Otros:** turnos resueltos desde el inicio del historial, tope de rojo tomado de `readiness.GUIDANCE` y `pipefail` en la copia y el histórico largo.

## V9.76 — El color del día solo informa

Decisión 4 del 25/12, aplicada: el color ya no pone RPE ni volumen máximos, no rebaja el margen semanal ni cambia las pautas por partes; se quita la tarjeta «¿Respeto el tope del día?». El dolor y los turnos limitan como antes. La decisión (con `rpe_max` y `volume`) se sigue calculando y guardando para el veredicto del 31/01.

## V9.77 — Actualizaciones y prueba frágil

`garminconnect` 0.3.23 (una caída de Garmin ya no parece contraseña errónea y un token rechazado no rompe el resto de llamadas), `pynacl` 1.6.2 (libsodium, CVE-2025-69277) y `PyYAML` 6.0.5. La prueba de la pestaña Hoy ya no falla cuando faltan los datos del día.

## V9.78 — Cambio de pestaña y prueba del aviso

- En el móvil, al cambiar de pestaña se aparecía a la altura de la anterior (a veces en blanco): ahora cada una empieza arriba.
- La prueba del aviso usaba un informe sin fecha y dejaba dos bloques caídos sin que nada lo notara.

## V9.80 — La aproximación y la barra vacía suman kilos

- **Fallo:** las series de aproximación apuntadas en `warmup_sets` no sumaban kilos en ningún sitio, y las dictadas entre las series normales, sí. En 13 sesiones de halterofilia faltaban unos 8.700 kg. El 13/10 y el 14/10 sumaban 0 kg en el total semanal por estar apuntados con otro formato.
- **Regla (decisión del atleta, 28/12/2026):** suma todo lo que levanta, también la barra vacía, en fuerza y en halterofilia. Sustituye a la de la V8.7. Recordada la decisión 2 del 25/12 (solo arreglos hasta el 31/01), eligió hacerlo ya para que los kilos cambien una sola vez.
- **Cálculo:** `garmin_recovery/tonnage.py`, que usan el total semanal (`rendimiento`), el informe (`crossfit`, `muscle_load`) y el historial (`progression`, con `warmup_volume` aparte). Solo cambian los kilos: ni series, ni repeticiones, ni marcas, ni 1RM, ni estimaciones, ni la decisión del día.
- **La hoja no se reescribe:** `verified_volume_kg` sigue siendo lo efectivo y la app le suma lo demás. No añadir la aproximación a mano: se contaría dos veces.
- Sin desglose no se suma nada: 26/10, 02/11 y 04/11. En `exercise_history.json`, las sesiones que ya han salido de `crossfit_insights.json` (antes del 03/11) conservan su volumen anterior; el total semanal sí las corrige, porque lee la hoja entera.

## V9.81 — Lo hecho a un lado suma los dos

- **Fallo:** con las repeticiones apuntadas por pierna o por brazo, el historial de cada ejercicio (`progression`) y el informe (`muscle_load`) sumaban los kilos de un solo lado. El curl femoral, que en octubre se apuntaba con los dos lados en el número de series, parecía haber bajado a la mitad.
- **Regla:** `tonnage.sides`, la misma en toda la app. Se dobla solo si las repeticiones son de un lado y consta que se hicieron los dos. No se dobla lo que ya es el total: 16 zancadas con `reps_per_leg` 8, 8 series con `count_per_leg` 4 o una máquina con `kg_total_dos_lados`.
- **Comprobado con la hoja entera:** cambian 18 registros, y solo sus kilos. En el total semanal, solo el split squat del 20/10 (1.800 → 3.600 kg).
- **`exercise_history.json`:** las tres sesiones que la cadena ya no recalcula (20/10, 26/10 y 04/11) se corrigen a mano en este cambio. La del 04/11 sigue la interpretación apuntada ese día: repeticiones por brazo, como el 26/10.
- Pedido por el atleta el 30/12/2026; es un arreglo, así que cabe en la decisión 2 del 25/12.

## V9.82 — El alcohol, fuera del informe

- Decisión del atleta (01/01/2027): la respuesta de alcohol de la encuesta se sigue guardando en `sensaciones_registro.json`, pero no sale en el informe visual, en la web ni en el análisis. Antes salía en «Contexto a tener en cuenta» (`sensations.analysis`).
- No cambia puntuación, color, índice de bienestar ni validación: el alcohol nunca ha entrado ahí.
- Al registrar la encuesta, no ponerlo tampoco en la nota: la nota llega a `app/panel_claude.json`.
- En el mismo cambio, una prueba de V9.20 (`test_aviso_token_v920.py`) tenía como caducidad el 01/01/2027 y empezó a fallar ese día: ahora usa 2099. El token real no estaba afectado.
