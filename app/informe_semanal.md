# Resumen semanal · 20/12–26/12

_Semana móvil que termina hoy, comparada con los 7 días anteriores. Fuente: `app/readiness_v3.json` (informe `GR-2026-12-26-2250-9e4d74`)._

## En una frase

- 11 sesiones (−2); HRV de 7 días por encima de tu rango normal; 4 de 7 noches con datos por debajo de 7,5 h de sueño; 2 de 4 días comprobados por encima del RPE máximo.
- Decisión registrada en 7/7 días: verde 4 · ámbar 3.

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
| Sesiones | 11 | 13 |
| Minutos | 307 | 451 |
| Carga (Intervals) | 176 | 194 |
| sRPE (RPE × min) | 1363 | 3001 |

Monotonía 1,02 · strain 1397 · ACWR 0,61 · RPE registrado en 8/11 sesiones.

**Días por encima del RPE máximo de la decisión:** 22/12 (RPE 8,0 > 7), 24/12 (RPE 8,0 > 7).

## Recuperación

| | Esta semana | Semana previa |
|---|--:|--:|
| HRV media | 62,7 ms | 53,9 ms |
| FC en reposo media | 54,4 lpm | 55,9 lpm |
| Sueño medio | 6,58 h | 7,67 h |

HRV de 7 días hoy: 62,3 ms (rango normal 47,7–58,8 ms). Turnos: MT, TN, M, MT.

## Fuerza de la semana

| Fecha | Ejercicio | Carga máx. declarada | Mejor serie | 1RM mín. | Series |
|---|---|--:|--:|--:|--:|
| 21/12 | power snatch | 73,0 kg | 73 × 1 | 73,0 kg | 6/6 |
| 22/12 | goblet reverse lunge | 32,5 kg | — | — | 3/3 |
| 22/12 | remo con mancuerna | 32,5 kg | — | — | 3/3 |
| 23/12 | clean pull + hang power clean + power clean | 95,0 kg | 95 × 3 | 104,5 kg | 3/3 |
| 23/12 | power clean | 100,0 kg | 100 × 2 | 106,7 kg | 3/3 |
| 23/12 | push press | 65,0 kg | 65 × 5 | 75,8 kg | 3/3 |

_1RM mín. = Epley con la mejor serie (hasta 10 repeticiones): tu 1RM real es igual o mayor. Solo es comparable con el mismo ejercicio e implemento._

## Puntualidad de los informes

**20 de 21** franjas con el informe listo antes de que ChatGPT lo lea (09:05, 17:10 y 23:10).

| Fecha | Franja | Sync | Informe listo | Margen |
|---|---|--:|--:|--:|
| 20/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 20/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 20/12 | 22:45 | 23:34 | 23:35 | -26 min ⚠️ tarde |
| 21/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 21/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 21/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 22/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 22/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 22/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 23/12 | 08:30 | 08:34 | 08:35 | 30 min ✓ |
| 23/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 23/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 24/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 24/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 24/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 25/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 25/12 | 16:45 | 16:49 | 16:50 | 19 min ✓ |
| 25/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |
| 26/12 | 08:30 | 08:34 | 08:35 | 29 min ✓ |
| 26/12 | 16:45 | 16:49 | 16:50 | 20 min ✓ |
| 26/12 | 22:45 | 22:49 | 22:50 | 19 min ✓ |

## Calidad de los datos

- Noches con HRV: 7/7 · con sueño: 7/7.
- Sesiones con RPE: 8/11.

## Validación de modelos

El v3 parece relacionarse con el esfuerzo (ρ -0.27), pero no resiste la prueba por bloques con corrección por comparaciones múltiples (p 0.46): los días seguidos se parecen y hay cuatro modelos comparados. El v2 sigue como oficial; el v3 solo puede hacer más prudente la zona del día.

_No es un diagnóstico médico._
