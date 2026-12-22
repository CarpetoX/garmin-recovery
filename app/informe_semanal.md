# Resumen semanal · 16/12–22/12

_Semana móvil que termina hoy, comparada con los 7 días anteriores. Fuente: `app/readiness_v3.json` (informe `GR-2026-12-22-2313-ef82f7`)._

## En una frase

- 12 sesiones (−1); HRV de 7 días dentro de tu rango normal; 5 de 7 noches con datos por debajo de 7,5 h de sueño; 2 de 5 días comprobados por encima del RPE máximo.
- Decisión registrada en 7/7 días: verde 3 · ámbar 3 · rojo 1.

## Gráficas de la semana

![RPE frente al máximo del día](charts/rpe.svg)

_Barras: RPE de la sesión más dura de cada día; raya gris: máximo que permitía la decisión; punto rojo: por encima._

![Carga por sesión y tipo](charts/sessions.svg)

![Disponibilidad](charts/readiness.svg)

![HRV](charts/hrv.svg)

![Sueño](charts/sleep.svg)

## Entrenamiento

| | Esta semana | Semana previa |
|---|--:|--:|
| Sesiones | 12 | 13 |
| Minutos | 326 | 448 |
| Carga (Intervals) | 176 | 203 |
| sRPE (RPE × min) | 1572 | 3266 |

Monotonía 1,33 · strain 2087 · ACWR 0,65 · RPE registrado en 9/12 sesiones.

**Días por encima del RPE máximo de la decisión:** 18/12 (RPE 7,5 > 6), 22/12 (RPE 8,0 > 7).

## Recuperación

| | Esta semana | Semana previa |
|---|--:|--:|
| HRV media | 55,3 ms | 58,9 ms |
| FC en reposo media | 55,7 lpm | 55,1 lpm |
| Sueño medio | 6,52 h | 7,93 h |

HRV de 7 días hoy: 54,0 ms (rango normal 47,7–58,8 ms). Turnos: MT, TN, MT, TN.

## Fuerza de la semana

| Fecha | Ejercicio | Carga máx. declarada | Mejor serie | 1RM mín. | Series |
|---|---|--:|--:|--:|--:|
| 18/12 | front squat | 135,0 kg | 135 × 2 | 144,0 kg | 5/5 |
| 19/12 | peso muerto | 190,0 kg | 170 × 4 | 192,7 kg | 9/9 |
| 19/12 | jalón al pecho en polea, agarre ancho | 75,0 kg | — | — | 3/3 |
| 19/12 | extensión de cuádriceps sentado unilateral | 45,0 kg | — | — | 4/4 |
| 19/12 | curl femoral tumbado | 67,0 kg | — | — | 4/4 |
| 21/12 | power snatch | 73,0 kg | 73 × 1 | 73,0 kg | 6/6 |
| 22/12 | goblet reverse lunge | 32,5 kg | — | — | 3/3 |
| 22/12 | remo con mancuerna | 32,5 kg | — | — | 3/3 |

_1RM mín. = Epley con la mejor serie (hasta 10 repeticiones): tu 1RM real es igual o mayor. Solo es comparable con el mismo ejercicio e implemento._

## Puntualidad de los informes

**19 de 21** franjas con el informe listo antes de que ChatGPT lo lea (09:05, 17:10 y 23:10).

| Fecha | Franja | Sync | Informe listo | Margen |
|---|---|--:|--:|--:|
| 16/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 16/12 | 16:45 | 16:53 | 16:54 | 16 min ✓ |
| 16/12 | 22:45 | 00:18 | 00:18 | -69 min ⚠️ tarde |
| 17/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 17/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 17/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 18/12 | 08:30 | 08:34 | 08:35 | 30 min ✓ |
| 18/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 18/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 19/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 19/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 19/12 | 22:45 | 22:43 | 22:44 | 25 min ✓ |
| 20/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 20/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 20/12 | 22:45 | 23:34 | 23:35 | -26 min ⚠️ tarde |
| 21/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 21/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 21/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 22/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 22/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 22/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |

## Calidad de los datos

- Noches con HRV: 7/7 · con sueño: 7/7.
- Sesiones con RPE: 9/12.

## Validación de modelos

El v3 parece relacionarse con el esfuerzo (ρ -0.28), pero no resiste la prueba por bloques con corrección por comparaciones múltiples (p 0.44): los días seguidos se parecen y hay cuatro modelos comparados. El v2 sigue como oficial; el v3 solo puede hacer más prudente la zona del día.

_No es un diagnóstico médico._
