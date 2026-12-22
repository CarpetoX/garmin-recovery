# Cierre diario · 22/12/2026

`GR-2026-12-22-2250-07e541` · cita este identificador al reenviar el informe.

> ⚠️ Certificado con avisos: mediciones no recientes: body_battery_live.

> **Hoy: 🟠 ámbar — Entrenar con control.** RPE ≤ 7 · volumen 70–80 %.
>
> **Por qué:** lo marcan Recuperación oficial (60) y Modelo experimental (64); señales: Forma -59 % (riesgo_alto) · Sueño 3,7 h, puntuación 58, deuda 4,4 h en 3 noches.
>
> **Qué hacer:** Mantén técnica y fuerza submáxima; reduce volumen un 20–30 % y evita series al fallo y WOD máximos.

## 🟠 Decisión: ámbar — Entrenar con control

| RPE máximo | Volumen | HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|--:|--:|
| 7 | 70–80 % | 55 ms | 53 lpm | 3,73 h | 23/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 60 | ámbar | oficial |
| Híbrido Garmin + local | 42 | rojo | informativo |
| Modelo experimental | 64 | ámbar | experimental (limita) |
| Modelo de compatibilidad | 54 | ámbar | compatibilidad |
| Garmin Training Readiness | 23 | — | contexto |

_Las puntuaciones no son equivalentes entre sí. Zona operativa = la más conservadora entre el modelo oficial y el experimental. El híbrido (Garmin + local) es solo informativo desde V9.59. Si tu HRV de 7 días está bajo tu rango o tu FC en reposo alta, sale un aviso sin cambiar la zona. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de otro día sigue limitando hasta que llegue el dato de hoy._

</details>

## En el box hoy

- Halterofilia técnica al ≤ 80 % de tus cargas habituales, sin singles pesados.
- Fuerza submáxima: deja 2–3 repeticiones en reserva, sin series al fallo.
- WOD a ritmo controlado (sin all-out ni lucha contra el cap); recorta un 20–30 % de volumen.

## Cómo ajustar tu sesión de hoy

<details><summary>Reglas por tipo de sesión</summary>

Aplica la regla del tipo de sesión que decidas hacer (sobre tu prescripción habitual):

| Tipo | Ajuste de hoy | RPE máx. |
|---|---|--:|
| Fuerza | **Reducir:** −25 % de series; cargas al 90 % de lo habitual; 2–3 repeticiones en reserva, sin fallo. | 7 |
| Halterofilia | **Reducir:** −25 % de series; cargas al 80 % de lo habitual; técnica, sin singles pesados. | 7 |
| WOD | **Reducir:** −20–30 % de volumen o tiempo; ritmo controlado, sin all-out; escala cargas un 10–20 %. | 7 |
| Técnica | **Reducir:** según lo planificado, sin buscar intensidad. | 7 |
| Aeróbico | **Reducir:** según lo planificado, sin buscar intensidad. | 7 |
| Movilidad | **Reducir:** según lo planificado, sin buscar intensidad. | 7 |

_Ejemplo en ámbar: sentadilla 5 × 3 a 150–160 kg → 4 × 3 a 135–142,5 kg. Para ajustar una sesión concreta, pregunta con este informe._

</details>

## Qué ha cambiado desde el informe anterior

Frente al informe GR-2026-12-22-2207-594814 (22/12 22:07):
- Sin cambios en los datos.

## Balance del día

| Fecha | Tipo | Sesión | Min | Carga | FC media / máx. | RPE | sRPE |
|---|---|---|--:|--:|--:|--:|--:|
| 22/12 16:42 | WOD | WOD AMRAP 12' - handstand push-ups / box jump / swing americano | 13 | 14 | 155 / 179 | 8,0 | 102 |
| 22/12 16:04 | Fuerza | Fuerza - calentamiento + goblet reverse lunge / remo con mancuerna | 36 | 17 | 118 / 154 | 6,0 | 215 |

## Balance de la semana

- Carga 7 días: **176** en 12 sesiones (-13 % vs. semana previa).
- sRPE 7 días 1.572 · monotonía 1,33 · strain 2.087.
- Fatiga acumulada: ATL 28,0, CTL 17,6, TSB -10,4.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,5 h** (necesidad + parte de la deuda de 4,4 h).
- Recuperación prevista mañana (2.º día tras TN): **75 (44–91)**. Sale de tus turnos; es orientativa.
- La decisión de mañana la marcarán el sueño y la HRV de esta noche.

## Gráficas

![RPE frente al máximo del día](charts/rpe.svg)

_Barras: RPE de la sesión más dura de cada día, por tipo. Raya gris: máximo que permitía la decisión de ese día (verde 9, ámbar 7, rojo 4, pendiente 6); en días verdes un WOD a RPE 8–9 está dentro. Punto rojo: por encima del máximo. Franja superior: decisión del día._

![Carga](charts/load.svg)

![Disponibilidad](charts/readiness.svg)

## Validación de modelos

_¿La puntuación de la mañana anticipa cuánto te cuesta entrenar? Se compara con tu esfuerzo relativo (RPE × duración frente a la carga cardiaca, dentro de cada tipo de sesión). Un modelo útil tiene correlación negativa: puntuación baja → el mismo trabajo te cuesta más._

**El v3 parece relacionarse con el esfuerzo (ρ -0.28), pero no resiste la prueba por bloques con corrección por comparaciones múltiples (p 0.44): los días seguidos se parecen y hay cuatro modelos comparados. El v2 sigue como oficial; el v3 solo puede hacer más prudente la zona del día.**

| Modelo | ρ esfuerzo | IC 90 % | p bloques | p Holm | Días |
|---|--:|---|--:|--:|--:|
| Oficial v2 | -0,22 | -0,46 a 0,06 | 0,19 | 0,57 | 39 |
| Híbrido | 0,04 | -0,23 a 0,30 | 0,86 | 1,00 | 39 |
| v3 (en pruebas) | -0,28 | -0,51 a -0,01 | 0,11 | 0,44 | 39 |
| Decisión operativa | 0,05 | -0,22 a 0,32 | 0,78 | 1,00 | 39 |

_p bloques: permutando semanas enteras (los días seguidos se parecen), con semilla fija. p Holm: ajustada porque se comparan cuatro modelos a la vez. Un modelo solo cuenta como útil con p Holm < 0,10._

- Encuesta: acumulando datos (10/15 días con predicción y encuesta al día siguiente). Solo cuentan las encuestas de antes de entrenar: 29 de 43 son de después y mezclan el entreno de ese día. Hazla por la mañana, antes de entrenar.

- Encuesta al despertar: acumulando datos (0/15 mañanas con puntuación y tu recuperación de 0 a 10, antes de entrenar).

- Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo amaneciste y de lo que entrenaste (el más cercano, Oficial v2: ρ parcial -0.02, IC90 -0.31 a +0.28, n 34). A 48 h, la parte de la puntuación del Oficial v2 que no viene de tu VFC y FC de esa mañana va en contra (ρ parcial -0.46), pero sin descontar no hay relación clara (ρ -0.15): no indica que tras un día bueno encadenes carga.

| Modelo | ρ parcial 24 h | ρ parcial 48 h |
|---|--:|--:|
| Oficial v2 | -0,02 (n 34, p Holm 1,00) | -0,46 (n 34, p Holm 0,12) |
| Híbrido | -0,32 (n 34, p Holm 0,35) | -0,38 (n 34, p Holm 0,35) |
| v3 (en pruebas) | -0,29 (n 34, p Holm 0,35) | -0,10 (n 34, p Holm 1,00) |
| Decisión operativa | -0,19 (n 34, p Holm —) | -0,46 (n 34, p Holm —) |

- Tu app frente a Garmin: acumulando datos (0/15 mañanas con tu recuperación de 0 a 10, antes de entrenar). De momento, tu app refleja mejor cómo sientes que has dormido (0,64 frente a 0,23, 36 días); en lo demás no hay diferencia clara.

| Tu app frente a Garmin | Tu app | Garmin | Acierta más |
|---|--:|--:|---|
| Cómo sientes que has dormido (36 días) | 0,64 | 0,23 | tu app |
| Cansancio (36 días) | 0,28 | 0,26 | empate |
| Lo que te cuesta la sesión (37 días) | 0,21 | -0,09 | empate |
| Rendir en el WOD frente a lo estimado (20 días) | 0,06 | 0,33 | empate |

- Días entrenados con predicción: 40; por encima del RPE máximo del día: 22.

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
| 22/12 | goblet reverse lunge | sin especificar | 32,5 kg (unidad sin especificar) | — | — | 1.950 kg | 3/3 | 6,0 |
| 22/12 | remo con mancuerna | sin especificar | 32,5 kg (unidad sin especificar) | — | — | 975 kg | 3/3 | 6,0 |
| 21/12 | power snatch | barra | 73,0 kg con barra | 73 × 1 | 73,0 kg | 763 kg | 6/6 | 7,0 |
| 19/12 | peso muerto | barra | 190,0 kg con barra | 170 × 4 | 192,7 kg | 6.470 kg | 9/9 | 5,0 |
| 19/12 | jalón al pecho en polea, agarre ancho | máquina de placas | 75,0 kg indicados en máquina | — | — | 2.000 kg | 3/3 | 5,0 |
| 19/12 | extensión de cuádriceps sentado unilateral | máquina de placas | 45,0 kg indicados en máquina | — | — | 2.025 kg | 4/4 | 5,0 |
| 19/12 | sentadilla isométrica en pared | peso corporal | peso corporal | — | — | — | —/4 | 5,0 |
| 19/12 | curl femoral tumbado | máquina de placas | 67,0 kg indicados en máquina | — | — | 2.328 kg | 4/4 | 5,0 |
| 18/12 | front squat | barra | 135,0 kg con barra | 135 × 2 | 144,0 kg | 1.190 kg | 5/5 | 7,5 |
| 15/12 | 3 position squat snatch | barra | 58,0 kg con barra | 58 × 3 | 63,8 kg | 786 kg | 5/5 | 7,0 |
| 15/12 | squat snatch | barra | 66,0 kg con barra | 66 × 3 | 72,6 kg | 567 kg | 3/3 | 7,0 |
| 15/12 | shoulder press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 5 | 52,5 kg | 900 kg | 4/4 | 7,5 |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-22-2250-07e541`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-22-2245 · datos sincronizados a las 22:49
- **Antigüedad:** fin del sueño hace 9,5 h ✓ · última HRV hace 9,5 h ✓ · última FC hace 2,0 h ✓ · último Body Battery hace 3,5 h !
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 21/21 (+4 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** con avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-22 22:50 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
