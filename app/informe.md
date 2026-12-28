# Cierre diario · 28/12/2026

`GR-2026-12-28-2007-4d91f9` · cita este identificador al reenviar el informe.

> **Hoy: 🟠 ámbar — Has amanecido algo por debajo de tu normal.** El color solo informa.
>
> **Por qué:** lo marcan Recuperación oficial (60) y Modelo experimental (63); señales: Forma -48 % (riesgo_alto) · Sueño 3,9 h, puntuación 57, deuda 3,6 h en 3 noches.
>
> **Qué hacer:** El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.

## 🟠 Decisión: ámbar — Has amanecido algo por debajo de tu normal

| HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|
| 54 ms | 56 lpm | 3,92 h | 53/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 60 | ámbar | oficial |
| Híbrido Garmin + local | 45 | rojo | informativo |
| Modelo experimental | 63 | ámbar | experimental (limita) |
| Modelo de compatibilidad | 40 | rojo | compatibilidad |
| Garmin Training Readiness | 53 | — | contexto |

_Las puntuaciones no son equivalentes entre sí. Zona operativa = la más conservadora entre el modelo oficial y el experimental. El híbrido (Garmin + local) es solo informativo desde V9.59. Si tu HRV de 7 días está bajo tu rango o tu FC en reposo alta, sale un aviso sin cambiar la zona. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de otro día sigue limitando hasta que llegue el dato de hoy._

</details>

## Cómo adaptar la pizarra

<details open><summary>Por partes de la clase</summary>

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

Frente al informe GR-2026-12-28-1941-60e475 (28/12 19:41):
- Sesiones con RPE: 16 → 18.

## Balance del día

| Fecha | Tipo | Sesión | Min | Carga | FC media / máx. | RPE | sRPE |
|---|---|---|--:|--:|--:|--:|--:|
| 28/12 18:21 | Técnica | Técnica - bar muscle-up | 51 | 24 | 124 / 154 | — | — |
| 28/12 17:55 | WOD | WOD AMRAP 10' - peso muerto / wall ball / burpee over the bar | 10 | 10 | 144 / 178 | 9,0 | 94 |
| 28/12 17:15 | Halterofilia | Halterofilia - complex clean pull + hang power clean + power clean 4x1, power clean 4x1 hasta 110 kg | 38 | 13 | 109 / 152 | 7,5 | 286 |

- ⚠️ WOD AMRAP 10' - peso muerto / wall ball / burpee over the bar: RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión.
- ⚠️ Halterofilia - complex clean pull + hang power clean + power clean 4x1, power clean 4x1 hasta 110 kg: RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión.

_RPE frente a FC: esfuerzo relativo frente a tu historial del mismo tipo de sesión; descriptivo, no cambia la decisión._

## Balance de la semana

- Carga 7 días: **185** en 11 sesiones (+2 % vs. semana previa).
- sRPE 7 días 1.857 · monotonía 1,36 · strain 2.521.
- Fatiga acumulada: ATL 26,8, CTL 18,1, TSB -8,7.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,5 h** (necesidad + parte de la deuda de 3,6 h).
- Recuperación prevista mañana (2.º día tras TN): **81 (49–94)**. Sale de tus turnos; es orientativa.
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
| Oficial v2 | -0,19 | -0,43 a 0,07 | 0,18 | 0,54 | 43 |
| Híbrido | 0,02 | -0,24 a 0,27 | 0,92 | 1,00 | 43 |
| v3 (en pruebas) | -0,24 | -0,47 a 0,02 | 0,13 | 0,51 | 43 |
| Decisión operativa | 0,10 | -0,16 a 0,35 | 0,56 | 1,00 | 43 |

_p bloques: permutando semanas enteras (los días seguidos se parecen), con semilla fija. p Holm: ajustada porque se comparan cuatro modelos a la vez. Un modelo solo cuenta como útil con p Holm < 0,10._

- Encuesta: acumulando datos (10/15 días con predicción y encuesta al día siguiente). Solo cuentan las encuestas de antes de entrenar: 33 de 53 son de después y mezclan el entreno de ese día. Hazla por la mañana, antes de entrenar.

- Encuesta al despertar: acumulando datos (0/15 mañanas con puntuación y tu recuperación de 0 a 10, antes de entrenar).

- Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo amaneciste y de lo que entrenaste (el más cercano, Oficial v2: ρ parcial -0.03, IC90 -0.31 a +0.25, n 38). A 48 h, la parte de la puntuación del Oficial v2 que no viene de tu VFC y FC de esa mañana va en contra (ρ parcial -0.49), pero sin descontar no hay relación clara (ρ -0.18): no indica que tras un día bueno encadenes carga.

| Modelo | ρ parcial 24 h | ρ parcial 48 h |
|---|--:|--:|
| Oficial v2 | -0,03 (n 38, p Holm 0,84) | -0,49 (n 38, p Holm 0,02) |
| Híbrido | -0,33 (n 38, p Holm 0,20) | -0,39 (n 38, p Holm 0,22) |
| v3 (en pruebas) | -0,30 (n 38, p Holm 0,27) | -0,21 (n 38, p Holm 0,34) |
| Decisión operativa | -0,13 (n 38, p Holm —) | -0,45 (n 38, p Holm —) |

- Tu app frente a Garmin: acumulando datos (4/15 mañanas con tu recuperación de 0 a 10, antes de entrenar). De momento, tu app refleja mejor cómo sientes que has dormido (0,67 frente a 0,22, 42 días); en lo demás no hay diferencia clara.

| Tu app frente a Garmin | Tu app | Garmin | Acierta más |
|---|--:|--:|---|
| Cómo te levantas, de 0 a 10 (4 días) | — | — | faltan días |
| Cómo sientes que has dormido (42 días) | 0,67 | 0,22 | tu app |
| Cansancio (42 días) | 0,39 | 0,24 | empate |
| Lo que te cuesta la sesión (41 días) | 0,19 | -0,11 | empate |
| Rendir en el WOD frente a lo estimado (22 días) | 0,03 | 0,30 | empate |

- Días entrenados con predicción: 44; por encima del RPE máximo del día: 24.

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
| 28/12 | clean pull + hang power clean + power clean | barra | 90,0 kg con barra | 90 × 3 | 99,0 kg | 1.782 kg | 4/4 | 7,5 |
| 28/12 | power clean | barra | 110,0 kg con barra | 110 × 1 | 110,0 kg | 410 kg | 4/4 | 7,5 |
| 27/12 | sentadilla trasera | barra | 150,0 kg con barra | 150 × 3 | 165,0 kg | 7.550 kg | 11/11 | 7,0 |
| 27/12 | sentadilla péndulo | máquina de placas | 80,0 kg indicados en máquina | — | — | 1.840 kg | 4/4 | 7,0 |
| 27/12 | extensión de cuádriceps sentado unilateral | máquina de placas | 35,0 kg indicados en máquina | — | — | 1.350 kg | 3/3 | 7,0 |
| 27/12 | curl femoral tumbado | máquina de placas | 74,0 kg indicados en máquina | — | — | 2.580 kg | 4/4 | 7,0 |
| 23/12 | clean pull + hang power clean + power clean | barra | 95,0 kg con barra | 95 × 3 | 104,5 kg | 1.365 kg | 3/3 | 6,5 |
| 23/12 | power clean | barra | 100,0 kg con barra | 100 × 2 | 106,7 kg | 725 kg | 3/3 | 6,5 |
| 23/12 | push press | barra | 65,0 kg con barra | 65 × 5 | 75,8 kg | 1.375 kg | 3/3 | 6,5 |
| 22/12 | goblet reverse lunge | sin especificar | 32,5 kg (unidad sin especificar) | — | — | 2.400 kg | 3/3 | 6,0 |
| 22/12 | remo con mancuerna | sin especificar | 32,5 kg (unidad sin especificar) | — | — | 1.200 kg | 3/3 | 6,0 |
| 21/12 | power snatch | barra | 73,0 kg con barra | 73 × 1 | 73,0 kg | 1.393 kg | 6/6 | 7,0 |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida, con la aproximación y la barra vacía. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-28-2007-4d91f9`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-28-1645 · datos sincronizados a las 20:07 · Sync fuera de franja
- **Antigüedad:** fin del sueño hace 8,3 h ✓ · última HRV hace 8,3 h ✓ · última FC hace 34 min ✓ · último Body Battery hace 35 min ✓
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 18/18 (+6 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** sin avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-28 20:07 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
