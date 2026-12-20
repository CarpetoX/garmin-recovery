# Cierre diario · 20/12/2026

`GR-2026-12-20-2335-78bf4a` · cita este identificador al reenviar el informe.

> **Hoy: 🟢 verde — Listo para entrenar.** RPE ≤ 9 · volumen 100 %.
>
> **Por qué:** lo marcan Recuperación oficial (81) y Modelo experimental (73); señales: Forma -37 % (riesgo_alto) · Sueño 6,9 h, puntuación 79, deuda 4,4 h en 3 noches.
>
> **Qué hacer:** Entrena según lo planificado. Intensidad alta permitida si el calentamiento responde bien.

## 🟢 Decisión: verde — Listo para entrenar

| RPE máximo | Volumen | HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|--:|--:|
| 9 | 100 % | 69 ms | 55 lpm | 6,87 h | 17/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 81 | verde | oficial |
| Híbrido Garmin + local | 49 | rojo | informativo |
| Modelo experimental | 73 | verde | experimental (limita) |
| Modelo de compatibilidad | 93 | verde | compatibilidad |
| Garmin Training Readiness | 17 | — | contexto |

_Las puntuaciones no son equivalentes entre sí. Zona operativa = la más conservadora entre el modelo oficial y el experimental. El híbrido (Garmin + local) es solo informativo desde V9.59. Si tu HRV de 7 días está bajo tu rango o tu FC en reposo alta, sale un aviso sin cambiar la zona. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de otro día sigue limitando hasta que llegue el dato de hoy._

</details>

## En el box hoy

- Sesión planificada completa: halterofilia pesada, fuerza y WOD a intensidad alta si el calentamiento responde.
- Calentamiento progresivo; si la barra va lenta en las aproximaciones, baja a la pauta ámbar.

## Cómo ajustar tu sesión de hoy

<details><summary>Reglas por tipo de sesión</summary>

Aplica la regla del tipo de sesión que decidas hacer (sobre tu prescripción habitual):

| Tipo | Ajuste de hoy | RPE máx. |
|---|---|--:|
| Fuerza | **Mantener:** Según lo planificado. | 9 |
| Halterofilia | **Mantener:** Según lo planificado. | 9 |
| WOD | **Mantener:** Según lo planificado. | 9 |
| Técnica | **Mantener:** Según lo planificado. | 9 |
| Aeróbico | **Mantener:** Según lo planificado. | 9 |
| Movilidad | **Mantener:** Según lo planificado. | 9 |

_Ejemplo en ámbar: sentadilla 5 × 3 a 150–160 kg → 4 × 3 a 135–142,5 kg. Para ajustar una sesión concreta, pregunta con este informe._

</details>

## Qué ha cambiado desde el informe anterior

Frente al informe GR-2026-12-20-1717-a3e43f (20/12 17:17):
- Sin cambios en los datos.

## Balance del día

_Sin sesiones registradas._

## Balance de la semana

- Carga 7 días: **156** en 12 sesiones (-9 % vs. semana previa).
- sRPE 7 días 2.377 · monotonía 1,06 · strain 2.514.
- Fatiga acumulada: ATL 22,1, CTL 16,2, TSB -6,0.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,5 h** (necesidad + parte de la deuda de 4,4 h).
- Mañana turno **TN**: si entrenas, antes del turno, corto y sin máximos.
- La decisión de mañana dependerá del sueño y la HRV de esta noche; no se anticipa.

## Gráficas

![RPE frente al máximo del día](charts/rpe.svg)

_Barras: RPE de la sesión más dura de cada día, por tipo. Raya gris: máximo que permitía la decisión de ese día (verde 9, ámbar 7, rojo 4, pendiente 6); en días verdes un WOD a RPE 8–9 está dentro. Punto rojo: por encima del máximo. Franja superior: decisión del día._

![Carga](charts/load.svg)

![Disponibilidad](charts/readiness.svg)

## Validación de modelos

_¿La puntuación de la mañana anticipa cuánto te cuesta entrenar? Se compara con tu esfuerzo relativo (RPE × duración frente a la carga cardiaca, dentro de cada tipo de sesión). Un modelo útil tiene correlación negativa: puntuación baja → el mismo trabajo te cuesta más._

**El v3 parece relacionarse con el esfuerzo (ρ -0.30), pero no resiste la prueba por bloques con corrección por comparaciones múltiples (p 0.44): los días seguidos se parecen y hay cuatro modelos comparados. El v2 sigue como oficial; el v3 solo puede hacer más prudente la zona del día.**

| Modelo | ρ esfuerzo | IC 90 % | p bloques | p Holm | Días |
|---|--:|---|--:|--:|--:|
| Oficial v2 | -0,23 | -0,48 a 0,05 | 0,17 | 0,50 | 37 |
| Híbrido | 0,02 | -0,26 a 0,29 | 0,93 | 1,00 | 37 |
| v3 (en pruebas) | -0,30 | -0,53 a -0,02 | 0,11 | 0,44 | 37 |
| Decisión operativa | 0,06 | -0,22 a 0,33 | 0,78 | 1,00 | 37 |

_p bloques: permutando semanas enteras (los días seguidos se parecen), con semilla fija. p Holm: ajustada porque se comparan cuatro modelos a la vez. Un modelo solo cuenta como útil con p Holm < 0,10._

- Encuesta: acumulando datos (10/15 días con predicción y encuesta al día siguiente). Solo cuentan las encuestas de antes de entrenar: 27 de 39 son de después y mezclan el entreno de ese día. Hazla por la mañana, antes de entrenar.

- Encuesta al despertar: acumulando datos (0/15 mañanas con puntuación y mini-encuesta).

- Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo amaneciste y de lo que entrenaste (el más cercano, Oficial v2: ρ parcial +0.02, IC90 -0.28 a +0.32, n 33). A 48 h, la parte de la puntuación del Oficial v2 que no viene de tu VFC y FC de esa mañana va en contra (ρ parcial -0.46), pero sin descontar no hay relación clara (ρ -0.13): no indica que tras un día bueno encadenes carga.

| Modelo | ρ parcial 24 h | ρ parcial 48 h |
|---|--:|--:|
| Oficial v2 | 0,02 (n 33, p Holm 0,93) | -0,46 (n 33, p Holm 0,05) |
| Híbrido | -0,30 (n 33, p Holm 0,45) | -0,37 (n 33, p Holm 0,45) |
| v3 (en pruebas) | -0,26 (n 33, p Holm 0,45) | -0,16 (n 33, p Holm 0,93) |
| Decisión operativa | -0,24 (n 33, p Holm —) | -0,42 (n 33, p Holm —) |

- Días entrenados con predicción: 38; por encima del RPE máximo del día: 21.

## Recuperación: tendencias de 28 días

<details><summary>HRV, FC y sueño</summary>

![HRV](charts/hrv.svg)

![FC](charts/rhr.svg)

![Sueño](charts/sleep.svg)

</details>

## Acciones pendientes

- Registra en Intervals.icu fatiga, agujetas, estrés, ánimo y motivación (1 = mejor, 4 = peor).

## Fuerza (últimos 28 días)

<details><summary>Tabla y progresión</summary>

| Fecha | Ejercicio | Implemento | Carga máx. | Mejor serie | 1RM mín. | Volumen verificado | Series | RPE sesión |
|---|---|---|---|--:|--:|--:|--:|--:|
| 19/12 | peso muerto | barra | 190,0 kg con barra | 170 × 4 | 192,7 kg | 6.470 kg | 9/9 | 5,0 |
| 19/12 | jalón al pecho en polea, agarre ancho | máquina de placas | 75,0 kg indicados en máquina | — | — | 2.000 kg | 3/3 | 5,0 |
| 19/12 | extensión de cuádriceps sentado unilateral | máquina de placas | 45,0 kg indicados en máquina | — | — | 2.025 kg | 4/4 | 5,0 |
| 19/12 | sentadilla isométrica en pared | peso corporal | peso corporal | — | — | — | —/4 | 5,0 |
| 19/12 | curl femoral tumbado | máquina de placas | 67,0 kg indicados en máquina | — | — | 2.328 kg | 4/4 | 5,0 |
| 18/12 | front squat | barra | 135,0 kg con barra | 135 × 2 | 144,0 kg | 1.190 kg | 5/5 | 7,5 |
| 15/12 | 3 position squat snatch | barra | 58,0 kg con barra | 58 × 3 | 63,8 kg | 786 kg | 5/5 | 7,0 |
| 15/12 | squat snatch | barra | 66,0 kg con barra | 66 × 3 | 72,6 kg | 567 kg | 3/3 | 7,0 |
| 15/12 | shoulder press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 5 | 52,5 kg | 900 kg | 4/4 | 7,5 |
| 15/12 | push press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 5 | 52,5 kg | 900 kg | 4/4 | 7,5 |
| 15/12 | toes to bar | peso corporal | peso corporal | — | — | — | —/4 | 7,5 |
| 15/12 | plancha | peso corporal | peso corporal | — | — | — | —/4 | 7,5 |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-20-2335-78bf4a`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-20-2245 · datos sincronizados a las 23:34
- **Antigüedad:** fin del sueño hace 16,1 h ✓ · última HRV hace 16,1 h ✓ · última FC hace 8 min ✓ · último Body Battery hace 45 min ✓
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 18/18 (+4 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** sin avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-20 23:35 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
