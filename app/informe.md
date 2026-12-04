# Cierre diario · 04/12/2026

`GR-2026-12-04-2249-63dd80` · cita este identificador al reenviar el informe.

> ⚠️ Certificado con avisos: mediciones no recientes: heart_rate_live, body_battery_live.

> **Hoy: 🔴 rojo — Prioriza recuperar.** RPE ≤ 4 · volumen 0–50 %.
>
> **Por qué:** lo marca Híbrido Garmin + local (38); señales: Forma -104 % (riesgo_alto) · Estrés Garmin ayer 36 de media (tu mediana 33).
>
> **Qué hacer:** Movilidad, zona 2 suave (30–40 min) o descanso. Sin cargas máximas ni WOD intensos.

## 🔴 Decisión: rojo — Prioriza recuperar

| RPE máximo | Volumen | HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|--:|--:|
| 4 | 0–50 % | 49 ms | 56 lpm | 8,26 h | 4/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 73 | ámbar | oficial |
| Híbrido Garmin + local | 38 | rojo | salvaguarda |
| Modelo experimental | 69 | ámbar | sombra |
| Modelo de compatibilidad | 61 | ámbar | compatibilidad |
| Garmin Training Readiness | 4 | — | contexto |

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

Frente al informe GR-2026-12-04-1649-93d6b8 (04/12 16:49):
- Sin cambios en los datos.

## Balance del día

| Fecha | Tipo | Sesión | Min | Carga | FC media / máx. | RPE | sRPE |
|---|---|---|--:|--:|--:|--:|--:|
| 4/12 14:58 | Fuerza | Fuerza - pecho: press banca, inclinado con mancuernas, superinclinado isolateral, aperturas y curl de bíceps | 52 | 19 | 116 / 157 | 6,0 | 309 |
| 4/12 10:59 | WOD | WOD 5 RFT (TC 13') - power clean / chest to bar / DB hang clean + S2OH | 15 | 17 | 159 / 178 | 9,0 | 131 |
| 4/12 10:23 | Fuerza | Fuerza - Front squat 5x3 | 36 | 20 | 127 / 177 | 8,0 | 286 |

## Balance de la semana

- Carga 7 días: **250** en 14 sesiones (+30 % vs. semana previa).
- sRPE 7 días 2.367 · monotonía 1,18 · strain 2.792.
- Fatiga acumulada: ATL 34,8, CTL 17,1, TSB -17,7.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,4 h** (necesidad + parte de la deuda de 2,8 h).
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
| Oficial v2 | -0,23 | -0,52 a 0,10 | 27 |
| Híbrido | -0,24 | -0,52 a 0,10 | 27 |
| v3 (en pruebas) | -0,23 | -0,52 a 0,11 | 27 |
| Decisión operativa | -0,19 | -0,49 a 0,15 | 27 |

- Días entrenados con predicción: 28; por encima del RPE máximo del día: 18.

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
| 4/12 | press banca | barra | 80,0 kg con barra | 80 × 8 | 101,3 kg | 4.480 kg | 5/5 | 6,0 |
| 4/12 | press inclinado con mancuernas | mancuernas (par) | 62,0 kg total (2 × 31,0 kg) | 62 × 8 | 78,5 kg | 2.082 kg | 4/4 | 6,0 |
| 4/12 | press superinclinado isolateral | máquina de discos | 50,0 kg total (dos lados) | — | — | 1.680 kg | 4/4 | 6,0 |
| 4/12 | aperturas de pecho en máquina sentado | máquina de placas | 50,0 kg indicados en máquina | — | — | 1.900 kg | 4/4 | 6,0 |
| 4/12 | curl de bíceps sentado a 45° con mancuernas | mancuernas (par) | 32,0 kg total (2 × 16,0 kg) | 32 × 8 | 40,5 kg | 904 kg | 4/4 | 6,0 |
| 4/12 | front squat | barra | 130,0 kg con barra | 130 × 3 | 143,0 kg | 1.710 kg | 5/5 | 8,0 |
| 3/12 | shoulder press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 4 | 51,0 kg | 720 kg | 4/4 | 6,0 |
| 3/12 | push press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 6 | 54,0 kg | 1.080 kg | 4/4 | 6,0 |
| 3/12 | V-sit up | peso corporal | peso corporal | — | — | — | —/4 | 6,0 |
| 2/12 | 3-position squat snatch | barra | 58,0 kg con barra | 58 × 3 | 63,8 kg | 771 kg | 5/5 | 7,0 |
| 2/12 | squat snatch | barra | 76,0 kg con barra | 73 × 2 | 77,9 kg | 1.014 kg | 6/6 | 7,0 |
| 30/11 | dominadas estrictas | peso corporal | peso corporal | — | — | — | —/4 | 5,0 |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-04-2249-63dd80`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-04-2245 · datos sincronizados a las 22:48
- **Antigüedad:** fin del sueño hace 13,3 h ✓ · última HRV hace 13,4 h ✓ · última FC hace 3,9 h ! · último Body Battery hace 3,9 h !
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 20/20 (+4 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** con avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-04 22:49 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
