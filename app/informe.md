# Cierre diario · 03/12/2026

`GR-2026-12-03-2249-a40074` · cita este identificador al reenviar el informe.

> ⚠️ Certificado con avisos: mediciones no recientes: body_battery_live.

> **Hoy: 🔴 rojo — Prioriza recuperar.** RPE ≤ 4 · volumen 0–50 %.
>
> **Por qué:** lo marcan Recuperación oficial (26) y Híbrido Garmin + local (14); señales: Forma -90 % (riesgo_alto) · Sueño 4,7 h, puntuación 56, deuda 3,0 h en 3 noches.
>
> **Qué hacer:** Movilidad, zona 2 suave (30–40 min) o descanso. Sin cargas máximas ni WOD intensos.

## 🔴 Decisión: rojo — Prioriza recuperar

| RPE máximo | Volumen | HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|--:|--:|
| 4 | 0–50 % | 41 ms | 55 lpm | 4,70 h | 3/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 26 | rojo | oficial |
| Híbrido Garmin + local | 14 | rojo | salvaguarda |
| Modelo experimental | 62 | ámbar | sombra |
| Modelo de compatibilidad | 21 | rojo | compatibilidad |
| Garmin Training Readiness | 3 | — | contexto |

_Las puntuaciones no son equivalentes entre sí. Zona operativa = la más conservadora entre el modelo oficial y el experimental; el híbrido (Garmin + local) puede bajarla un nivel, pero no impone un rojo él solo. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de otro día sigue limitando hasta que llegue el dato de hoy._

</details>

## En el box hoy

- Sin WOD ni cargas pesadas: movilidad, técnica con PVC o barra vacía.
- Si te mueves, zona 2 suave en remo, bici o caminata (30–40 min, poder hablar).

## Cómo ajustar tu sesión de hoy

<details><summary>Reglas por tipo de sesión</summary>

Aplica la regla del tipo de sesión que decidas hacer (sobre tu prescripción habitual):

| Tipo | Ajuste de hoy | RPE máx. |
|---|---|--:|
| Fuerza | **Sustituir:** Técnica del patrón con barra vacía o PVC (15–20 min) + movilidad. Sin cargas. | 4 |
| Halterofilia | **Sustituir:** Técnica con PVC o barra vacía (15–20 min): posiciones y recepciones. Sin cargas. | 4 |
| WOD | **Sustituir:** Zona 2 suave 30–40 min (remo, bici o caminata), pudiendo hablar. | 4 |
| Técnica | **Reducir:** Técnica ligera ≤ 15 min, sin fatiga. | 4 |
| Aeróbico | **Reducir:** Zona 2 suave ≤ 40 min. | 4 |
| Movilidad | **Mantener:** Movilidad tal como está planificada. | 4 |

_Ejemplo en ámbar: sentadilla 5 × 3 a 150–160 kg → 4 × 3 a 135–142,5 kg. Para ajustar una sesión concreta, pregunta con este informe._

</details>

## Qué ha cambiado desde el informe anterior

Frente al informe GR-2026-12-03-1944-1017d7 (03/12 19:44):
- Sesiones con RPE: 16 → 18.

## Balance del día

| Fecha | Tipo | Sesión | Min | Carga | FC media / máx. | RPE | sRPE |
|---|---|---|--:|--:|--:|--:|--:|
| 3/12 16:45 | WOD | WOD 3 RFT (TC 15') - carrera / power snatch / wall walk | 18 | 13 | 135 / 182 | 8,5 | 153 |
| 3/12 16:19 | Fuerza | Fuerza - EMOM 8' shoulder press + push press DB / V-sit up | 9 | 4 | 120 / 152 | 6,0 | 53 |
| 3/12 16:03 | Calentamiento | Calentamiento | 15 | 4 | 106 / 137 | — | — |

- ⚠️ WOD 3 RFT (TC 15') - carrera / power snatch / wall walk: RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión.

_RPE frente a FC: esfuerzo relativo frente a tu historial del mismo tipo de sesión; descriptivo, no cambia la decisión._

## Balance de la semana

- Carga 7 días: **228** en 14 sesiones (+19 % vs. semana previa).
- sRPE 7 días 2.062 · monotonía 1,25 · strain 2.568.
- Fatiga acumulada: ATL 31,5, CTL 16,6, TSB -14,9.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,5 h** (necesidad + parte de la deuda de 3,0 h).
- La decisión de mañana dependerá del sueño y la HRV de esta noche; no se anticipa.

## Gráficas

![RPE frente al máximo del día](charts/rpe.svg)

_Barras: RPE de la sesión más dura de cada día, por tipo. Raya gris: máximo que permitía la decisión de ese día (verde 9, ámbar 7, rojo 4, pendiente 6); en días verdes un WOD a RPE 8–9 está dentro. Punto rojo: por encima del máximo. Franja superior: decisión del día._

![Carga](charts/load.svg)

![Disponibilidad](charts/readiness.svg)

## Validación de modelos

_¿La puntuación de la mañana anticipa cuánto te cuesta entrenar? Se compara con tu esfuerzo relativo (RPE × duración frente a la carga cardiaca, dentro de cada tipo de sesión). Un modelo útil tiene correlación negativa: puntuación baja → el mismo trabajo te cuesta más._

**El v3 todavía no muestra relación clara con el esfuerzo: se mantiene el v2.**

| Modelo | ρ esfuerzo | IC 90 % | Días |
|---|--:|---|--:|
| Oficial v2 | -0,21 | -0,51 a 0,13 | 26 |
| Híbrido | -0,21 | -0,51 a 0,13 | 26 |
| v3 (en pruebas) | -0,20 | -0,50 a 0,14 | 26 |
| Decisión operativa | -0,17 | -0,47 a 0,17 | 26 |

- Días entrenados con predicción: 27; por encima del RPE máximo del día: 17.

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
| 3/12 | shoulder press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 4 | 51,0 kg | 720 kg | 4/4 | 6,0 |
| 3/12 | push press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 6 | 54,0 kg | 1.080 kg | 4/4 | 6,0 |
| 3/12 | V-sit up | peso corporal | peso corporal | — | — | — | —/4 | 6,0 |
| 2/12 | 3-position squat snatch | barra | 58,0 kg con barra | 58 × 3 | 63,8 kg | 771 kg | 5/5 | 7,0 |
| 2/12 | squat snatch | barra | 76,0 kg con barra | 73 × 2 | 77,9 kg | 1.014 kg | 6/6 | 7,0 |
| 30/11 | dominadas estrictas | peso corporal | peso corporal | — | — | — | —/4 | 5,0 |
| 30/11 | jalón frontal isolateral | máquina de discos | 80,0 kg total (dos lados) | — | — | 2.600 kg | 4/4 | 5,0 |
| 30/11 | remo isolateral | máquina de discos | 120,0 kg total (dos lados) | — | — | 5.160 kg | 5/5 | 5,0 |
| 30/11 | remo en polea sentado | máquina de placas | 70,0 kg indicados en máquina | — | — | 2.680 kg | 4/4 | 5,0 |
| 30/11 | extensión de cuádriceps | máquina de placas | 25,0 kg indicados en máquina | — | — | 1.125 kg | 3/3 | 5,0 |
| 30/11 | sentadilla isométrica en pared | peso corporal | peso corporal | — | — | — | —/3 | 5,0 |
| 30/11 | curl de bíceps sentado en banco a 45° con mancuernas | mancuernas (par) | 30,0 kg total (2 × 15,0 kg) | 30 × 8 | 38,0 kg | 720 kg | 3/3 | — |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-03-2249-a40074`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-03-2245 · datos sincronizados a las 22:48
- **Antigüedad:** fin del sueño hace 9,8 h ✓ · última HRV hace 9,9 h ✓ · última FC hace 2,0 h ✓ · último Body Battery hace 3,0 h !
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 18/18 (+4 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** con avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-03 22:49 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
