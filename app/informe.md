# Cierre diario · 31/12/2026

`GR-2026-12-31-2250-1ce220` · cita este identificador al reenviar el informe.

> ⚠️ Certificado con avisos: mediciones no recientes: body_battery_live.

> **Hoy: 🟢 verde — Has amanecido en tu normal.** El color solo informa.
>
> **Por qué:** lo marcan Recuperación oficial (88) y Modelo experimental (78); señales: Forma -56 % (riesgo_alto).
>
> **Qué hacer:** El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.

## 🟢 Decisión: verde — Has amanecido en tu normal

| HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|
| 67 ms | 55 lpm | 8,40 h | 38/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 88 | verde | oficial |
| Híbrido Garmin + local | 69 | ámbar | informativo |
| Modelo experimental | 78 | verde | experimental (limita) |
| Modelo de compatibilidad | 90 | verde | compatibilidad |
| Garmin Training Readiness | 38 | — | contexto |

_Las puntuaciones no son equivalentes entre sí. Zona operativa = la más conservadora entre el modelo oficial y el experimental. El híbrido (Garmin + local) es solo informativo desde V9.59. Si tu HRV de 7 días está bajo tu rango o tu FC en reposo alta, sale un aviso sin cambiar la zona. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de otro día sigue limitando hasta que llegue el dato de hoy._

</details>

## Cómo adaptar la pizarra

<details><summary>Por partes de la clase</summary>

| Parte | Hoy |
|---|---|
| Olímpicos | Lo que marque la pizarra; si la barra va lenta en las aproximaciones, quédate en el 80 % de tu carga habitual. |
| Fuerza | Las cargas de la pizarra, con al menos 1 repetición en reserva. |
| WOD | Rx si lo tienes; puedes apretar si el calentamiento responde. |
| Gimnásticos | Tu variante habitual; parte las series antes del fallo. |
| Técnica y bici suave | Sin límite especial. |

_Las cargas y las series son sobre lo que marque la pizarra. Para una clase concreta, manda la foto al chat._

</details>

## Qué ha cambiado desde el informe anterior

Frente al informe GR-2026-12-31-1834-605b0a (31/12 18:34):
- Sesiones con RPE: 19 → 20.

## Balance del día

| Fecha | Tipo | Sesión | Min | Carga | FC media / máx. | RPE | sRPE |
|---|---|---|--:|--:|--:|--:|--:|
| 31/12 10:37 | WOD | WOD tríos AMRAP 21' - burpee / sit-up / DB snatch / cal remo | 23 | 21 | 146 / 179 | 7,5 | 172 |
| 31/12 10:21 | Calentamiento | Calentamiento - previo al WOD de tríos | 16 | 4 | 100 / 139 | — | — |

## Balance de la semana

- Carga 7 días: **187** en 12 sesiones (-18 % vs. semana previa).
- sRPE 7 días 1.875 · monotonía 1,17 · strain 2.203.
- Fatiga acumulada: ATL 30,5, CTL 19,5, TSB -11,0.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **7,5 h** (necesidad + parte de la deuda de 0,0 h).
- Recuperación prevista mañana (libre): **81 (50–96)**. Sale de tus turnos; es orientativa.
- La decisión de mañana la marcarán el sueño y la HRV de esta noche.

## Gráficas

![RPE más alto de cada día](charts/rpe.svg)

_Barras: RPE de la sesión más dura de cada día, por tipo. Franja superior: color de ese día (solo informa)._

![Carga](charts/load.svg)

![Disponibilidad](charts/readiness.svg)

## Validación de modelos

_¿La puntuación de la mañana anticipa cuánto te cuesta entrenar? Se compara con tu esfuerzo relativo (RPE × duración frente a la carga cardiaca, dentro de cada tipo de sesión). Un modelo útil tiene correlación negativa: puntuación baja → el mismo trabajo te cuesta más._

**El v3 todavía no muestra relación clara con el esfuerzo: el v2 sigue como oficial. El v3 solo puede hacer más prudente la zona del día, nunca subirla.**

| Modelo | ρ esfuerzo | IC 90 % | p bloques | p Holm | Días |
|---|--:|---|--:|--:|--:|
| Oficial v2 | -0,16 | -0,39 a 0,09 | 0,30 | 0,89 | 46 |
| Híbrido | 0,04 | -0,21 a 0,28 | 0,80 | 1,00 | 46 |
| v3 (en pruebas) | -0,21 | -0,44 a 0,04 | 0,21 | 0,83 | 46 |
| Decisión operativa | 0,08 | -0,17 a 0,32 | 0,62 | 1,00 | 46 |

_p bloques: permutando semanas enteras (los días seguidos se parecen), con semilla fija. p Holm: ajustada porque se comparan cuatro modelos a la vez. Un modelo solo cuenta como útil con p Holm < 0,10._

- Encuesta: acumulando datos (10/15 días con predicción y encuesta al día siguiente). Solo cuentan las encuestas de antes de entrenar: 36 de 58 son de después y mezclan el entreno de ese día. Hazla por la mañana, antes de entrenar.

- Encuesta al despertar: acumulando datos (6/15 mañanas con puntuación y tu recuperación de 0 a 10, antes de entrenar).

- Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo amaneciste y de lo que entrenaste (el más cercano, Oficial v2: ρ parcial +0.01, IC90 -0.26 a +0.28, n 40). A 48 h, la parte de la puntuación del Oficial v2 que no viene de tu VFC y FC de esa mañana va en contra (ρ parcial -0.50), pero sin descontar no hay relación clara (ρ -0.13): no indica que tras un día bueno encadenes carga.

| Modelo | ρ parcial 24 h | ρ parcial 48 h |
|---|--:|--:|
| Oficial v2 | 0,01 (n 40, p Holm 0,95) | -0,50 (n 40, p Holm 0,01) |
| Híbrido | -0,32 (n 40, p Holm 0,24) | -0,37 (n 40, p Holm 0,21) |
| v3 (en pruebas) | -0,26 (n 40, p Holm 0,44) | -0,24 (n 40, p Holm 0,44) |
| Decisión operativa | -0,10 (n 40, p Holm —) | -0,41 (n 40, p Holm —) |

- Tu app frente a Garmin: acumulando datos (6/15 mañanas con tu recuperación de 0 a 10, antes de entrenar). De momento, tu app refleja mejor cómo sientes que has dormido (0,65 frente a 0,22, 45 días); en lo demás no hay diferencia clara.

| Tu app frente a Garmin | Tu app | Garmin | Acierta más |
|---|--:|--:|---|
| Cómo te levantas, de 0 a 10 (6 días) | 0,95 | 0,58 | faltan días |
| Cómo sientes que has dormido (45 días) | 0,65 | 0,22 | tu app |
| Cansancio (45 días) | 0,41 | 0,22 | empate |
| Lo que te cuesta la sesión (44 días) | 0,15 | -0,12 | empate |
| Rendir en el WOD frente a lo estimado (23 días) | 0,05 | 0,29 | empate |

- Días entrenados con predicción: 47; por encima del RPE máximo del día: 24.

## Recuperación: tendencias de 28 días

<details><summary>HRV, FC y sueño</summary>

![HRV](charts/hrv.svg)

![FC](charts/rhr.svg)

![Sueño](charts/sleep.svg)

</details>

## Fuerza (últimos 28 días)

<details><summary>Tabla y progresión</summary>

| Fecha | Ejercicio | Implemento | Carga máx. | Mejor serie | 1RM mín. | Volumen verificado | Series | RPE sesión |
|---|---|---|---|--:|--:|--:|--:|--:|
| 30/12 | 3-position squat snatch | barra | 55,0 kg con barra | 55 × 3 | 60,5 kg | 915 kg | 5/5 | 8,0 |
| 30/12 | squat snatch | barra | 73,0 kg con barra | 73 × 3 | 80,3 kg | 1.008 kg | 5/5 | 8,0 |
| 30/12 | squat snatch | barra | 85,0 kg con barra | 85 × 1 | 85,0 kg | 240 kg | 3/3 | 8,0 |
| 30/12 | remo con mancuerna | sin especificar | 32,5 kg (unidad sin especificar) | — | — | 2.080 kg | 4/4 | 6,0 |
| 30/12 | goblet reverse lunge | sin especificar | 40,0 kg (unidad sin especificar) | — | — | 2.560 kg | 4/4 | 6,0 |
| 28/12 | clean pull + hang power clean + power clean | barra | 90,0 kg con barra | 90 × 3 | 99,0 kg | 1.782 kg | 4/4 | 7,5 |
| 28/12 | power clean | barra | 110,0 kg con barra | 110 × 1 | 110,0 kg | 410 kg | 4/4 | 7,5 |
| 27/12 | sentadilla trasera | barra | 150,0 kg con barra | 150 × 3 | 165,0 kg | 7.550 kg | 11/11 | 7,0 |
| 27/12 | sentadilla péndulo | máquina de placas | 80,0 kg indicados en máquina | — | — | 1.840 kg | 4/4 | 7,0 |
| 27/12 | extensión de cuádriceps sentado unilateral | máquina de placas | 35,0 kg indicados en máquina | — | — | 2.700 kg | 3/3 | 7,0 |
| 27/12 | curl femoral tumbado | máquina de placas | 74,0 kg indicados en máquina | — | — | 2.580 kg | 4/4 | 7,0 |
| 23/12 | clean pull + hang power clean + power clean | barra | 95,0 kg con barra | 95 × 3 | 104,5 kg | 1.365 kg | 3/3 | 6,5 |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida, con la aproximación y la barra vacía. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-31-2250-1ce220`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-31-2245 · datos sincronizados a las 22:49
- **Antigüedad:** fin del sueño hace 14,2 h ✓ · última HRV hace 14,2 h ✓ · última FC hace 1,9 h ✓ · último Body Battery hace 3,6 h !
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 20/20 (+6 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** con avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-31 22:50 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
