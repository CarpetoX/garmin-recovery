# Cierre diario · 15/12/2026

`GR-2026-12-15-2250-6c2f90` · cita este identificador al reenviar el informe.

> ⚠️ Certificado con avisos: mediciones no recientes: body_battery_live.

> **Hoy: 🟢 verde — Listo para entrenar.** RPE ≤ 9 · volumen 100 %.
>
> **Por qué:** lo marcan Recuperación oficial (88) y Híbrido Garmin + local (91) y Modelo experimental (77); señales: Forma -71 % (riesgo_alto).
>
> **Qué hacer:** Entrena según lo planificado. Intensidad alta permitida si el calentamiento responde bien.

## 🟢 Decisión: verde — Listo para entrenar

| RPE máximo | Volumen | HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|--:|--:|
| 9 | 100 % | 64 ms | 54 lpm | 7,90 h | 93/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 88 | verde | oficial |
| Híbrido Garmin + local | 91 | verde | salvaguarda |
| Modelo experimental | 77 | verde | sombra |
| Modelo de compatibilidad | 90 | verde | compatibilidad |
| Garmin Training Readiness | 93 | — | contexto |

_Las puntuaciones no son equivalentes entre sí. Zona operativa = la más conservadora entre el modelo oficial y el experimental; el híbrido (Garmin + local) puede bajarla un nivel, pero no impone un rojo él solo. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de otro día sigue limitando hasta que llegue el dato de hoy._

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

Frente al informe GR-2026-12-15-1650-f483c5 (15/12 16:50):
- Oficial v2: 83 → 88 (+5).
- v3: 76 → 77 (+1).

## Balance del día

| Fecha | Tipo | Sesión | Min | Carga | FC media / máx. | RPE | sRPE |
|---|---|---|--:|--:|--:|--:|--:|
| 15/12 10:25 | Halterofilia | Halterofilia - 3 position squat snatch 5x1 + squat snatch 3x3 | 36 | 15 | 119 / 152 | 7,0 | 255 |
| 15/12 09:57 | WOD | WOD AMRAP 12' - chest to bar / DB hang clean / handstand push-ups | 13 | 9 | 133 / 178 | 8,0 | 107 |
| 15/12 09:22 | Fuerza | Fuerza - calentamiento + EMOM 8' shoulder press + push press DB / toes to bar + plancha | 34 | 12 | 113 / 157 | 7,5 | 257 |

- ⚠️ WOD AMRAP 12' - chest to bar / DB hang clean / handstand push-ups: RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión.

_RPE frente a FC: esfuerzo relativo frente a tu historial del mismo tipo de sesión; descriptivo, no cambia la decisión._

## Balance de la semana

- Carga 7 días: **203** en 13 sesiones (-10 % vs. semana previa).
- sRPE 7 días 3.266 · monotonía 1,19 · strain 3.892.
- Fatiga acumulada: ATL 28,6, CTL 16,7, TSB -11,8.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **7,7 h** (necesidad + parte de la deuda de 0,5 h).
- Mañana turno **MT**.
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
| Oficial v2 | -0,17 | -0,44 a 0,12 | 34 |
| Híbrido | 0,08 | -0,21 a 0,36 | 34 |
| v3 (en pruebas) | -0,26 | -0,51 a 0,03 | 34 |
| Decisión operativa | 0,11 | -0,19 a 0,38 | 34 |

- Días entrenados con predicción: 35; por encima del RPE máximo del día: 19.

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
| 15/12 | 3 position squat snatch | barra | 58,0 kg con barra | 58 × 3 | 63,8 kg | 786 kg | 5/5 | 7,0 |
| 15/12 | squat snatch | barra | 66,0 kg con barra | 66 × 3 | 72,6 kg | 567 kg | 3/3 | 7,0 |
| 15/12 | shoulder press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 5 | 52,5 kg | 900 kg | 4/4 | 7,5 |
| 15/12 | push press con mancuernas | mancuernas (par) | 45,0 kg total (2 × 22,5 kg) | 45 × 5 | 52,5 kg | 900 kg | 4/4 | 7,5 |
| 15/12 | toes to bar | peso corporal | peso corporal | — | — | — | —/4 | 7,5 |
| 15/12 | plancha | peso corporal | peso corporal | — | — | — | —/4 | 7,5 |
| 14/12 | press inclinado con mancuernas | mancuernas (par) | 69,0 kg total (2 × 34,5 kg) | 69 × 8 | 87,4 kg | 4.108 kg | 6/6 | 6,0 |
| 14/12 | press banca | barra | 80,0 kg con barra | 80 × 8 | 101,3 kg | 3.160 kg | 5/5 | 6,0 |
| 14/12 | aperturas de pecho en máquina sentado | máquina de placas | 50,0 kg indicados en máquina | — | — | 1.900 kg | 4/4 | 6,0 |
| 14/12 | press superinclinado isolateral | máquina de discos | 60,0 kg total (dos lados) | — | — | 1.940 kg | 4/4 | 6,0 |
| 14/12 | extensión de tríceps en máquina sentado | máquina de placas | 60,0 kg indicados en máquina | — | — | 2.042 kg | 4/4 | 6,0 |
| 14/12 | clean pull + hang power clean + power clean | barra | 105,0 kg con barra | 105 × 3 | 115,5 kg | 1.665 kg | 6/6 | 9,0 |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-15-2250-6c2f90`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-15-2245 · datos sincronizados a las 22:49
- **Antigüedad:** fin del sueño hace 14,6 h ✓ · última HRV hace 14,6 h ✓ · última FC hace 2,2 h ✓ · último Body Battery hace 3,4 h !
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 22/22 (+4 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** con avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-15 22:50 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
