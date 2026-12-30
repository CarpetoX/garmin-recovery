# Cierre diario · 30/12/2026

`GR-2026-12-30-2250-89f4f7` · cita este identificador al reenviar el informe.

> **Hoy: 🟢 verde — Has amanecido en tu normal.** El color solo informa.
>
> **Por qué:** lo marcan Recuperación oficial (85) y Modelo experimental (72); señales: Forma -62 % (riesgo_alto) · FC en reposo 57 lpm (+2 vs. tu mediana).
>
> **Qué hacer:** El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.

## 🟢 Decisión: verde — Has amanecido en tu normal

| HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|
| 54 ms | 57 lpm | 8,00 h | 36/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 85 | verde | oficial |
| Híbrido Garmin + local | 59 | ámbar | informativo |
| Modelo experimental | 72 | verde | experimental (limita) |
| Modelo de compatibilidad | 75 | verde | compatibilidad |
| Garmin Training Readiness | 36 | — | contexto |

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

Frente al informe GR-2026-12-30-1650-f0776e (30/12 16:50):
- Sin cambios en los datos.

## Balance del día

| Fecha | Tipo | Sesión | Min | Carga | FC media / máx. | RPE | sRPE |
|---|---|---|--:|--:|--:|--:|--:|
| 30/12 10:15 | Halterofilia | Halterofilia - 3-position squat snatch 5x1 + squat snatch 5x3 + RM squat snatch 85 kg | 55 | 24 | 121 / 152 | 8,0 | 439 |
| 30/12 09:52 | WOD | WOD EMOM 8' - thruster / bar muscle-up + Calentamiento - WOD | 22 | 14 | 129 / 168 | 7,0 | 56 |
| 30/12 09:36 | Fuerza | Fuerza - remo con mancuerna / goblet reverse lunge (EMOM 8') | 16 | 8 | 127 / 156 | 6,0 | 95 |

- ⚠️ WOD EMOM 8' - thruster / bar muscle-up + Calentamiento - WOD: RPE bajo para tu FC: la FC fue alta para el esfuerzo que marcaste.

_RPE frente a FC: esfuerzo relativo frente a tu historial del mismo tipo de sesión; descriptivo, no cambia la decisión._

## Balance de la semana

- Carga 7 días: **201** en 12 sesiones (-8 % vs. semana previa).
- sRPE 7 días 1.954 · monotonía 1,24 · strain 2.430.
- Fatiga acumulada: ATL 31,3, CTL 19,3, TSB -12,0.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,5 h** (necesidad + parte de la deuda de 3,6 h).
- Recuperación prevista mañana (libre): **80 (49–95)**. Sale de tus turnos; es orientativa.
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
| Oficial v2 | -0,19 | -0,42 a 0,07 | 0,18 | 0,59 | 45 |
| Híbrido | 0,04 | -0,22 a 0,28 | 0,86 | 1,00 | 45 |
| v3 (en pruebas) | -0,23 | -0,46 a 0,02 | 0,15 | 0,59 | 45 |
| Decisión operativa | 0,07 | -0,18 a 0,31 | 0,70 | 1,00 | 45 |

_p bloques: permutando semanas enteras (los días seguidos se parecen), con semilla fija. p Holm: ajustada porque se comparan cuatro modelos a la vez. Un modelo solo cuenta como útil con p Holm < 0,10._

- Encuesta: acumulando datos (10/15 días con predicción y encuesta al día siguiente). Solo cuentan las encuestas de antes de entrenar: 35 de 56 son de después y mezclan el entreno de ese día. Hazla por la mañana, antes de entrenar.

- Encuesta al despertar: acumulando datos (5/15 mañanas con puntuación y tu recuperación de 0 a 10, antes de entrenar).

- Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo amaneciste y de lo que entrenaste (el más cercano, Oficial v2: ρ parcial -0.01, IC90 -0.28 a +0.27, n 39). A 48 h, la parte de la puntuación del Oficial v2 que no viene de tu VFC y FC de esa mañana va en contra (ρ parcial -0.48), pero sin descontar no hay relación clara (ρ -0.13): no indica que tras un día bueno encadenes carga.

| Modelo | ρ parcial 24 h | ρ parcial 48 h |
|---|--:|--:|
| Oficial v2 | -0,01 (n 39, p Holm 0,96) | -0,48 (n 39, p Holm 0,02) |
| Híbrido | -0,32 (n 39, p Holm 0,30) | -0,36 (n 39, p Holm 0,30) |
| v3 (en pruebas) | -0,28 (n 39, p Holm 0,30) | -0,20 (n 39, p Holm 0,49) |
| Decisión operativa | -0,16 (n 39, p Holm —) | -0,43 (n 39, p Holm —) |

- Tu app frente a Garmin: acumulando datos (5/15 mañanas con tu recuperación de 0 a 10, antes de entrenar). De momento, tu app refleja mejor cómo sientes que has dormido (0,66 frente a 0,22, 44 días); en lo demás no hay diferencia clara.

| Tu app frente a Garmin | Tu app | Garmin | Acierta más |
|---|--:|--:|---|
| Cómo te levantas, de 0 a 10 (5 días) | 0,92 | 0,57 | faltan días |
| Cómo sientes que has dormido (44 días) | 0,66 | 0,22 | tu app |
| Cansancio (44 días) | 0,38 | 0,23 | empate |
| Lo que te cuesta la sesión (43 días) | 0,18 | -0,12 | empate |
| Rendir en el WOD frente a lo estimado (23 días) | 0,05 | 0,29 | empate |

- Días entrenados con predicción: 46; por encima del RPE máximo del día: 24.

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

- **Identificador del informe:** `GR-2026-12-30-2250-89f4f7`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-30-2245 · datos sincronizados a las 22:49
- **Antigüedad:** fin del sueño hace 14,3 h ✓ · última HRV hace 14,3 h ✓ · última FC hace 63 min ✓ · último Body Battery hace 2,0 h ✓
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 20/20 (+7 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** sin avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-30 22:50 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
