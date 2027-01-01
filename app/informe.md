# Cierre diario · 01/01/2027

`GR-2027-01-01-2250-77cd69` · cita este identificador al reenviar el informe.

> **Hoy: 🔴 rojo — Has amanecido bastante por debajo de tu normal.** El color solo informa.
>
> **Por qué:** lo marca Recuperación oficial (36); señales: FC en reposo 58 lpm (+3 vs. tu mediana) · Forma -39 % (riesgo_alto).
>
> **Qué hacer:** El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.

## 🔴 Decisión: rojo — Has amanecido bastante por debajo de tu normal

| HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|
| 22 ms | 58 lpm | 5,90 h | 1/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 36 | rojo | oficial |
| Híbrido Garmin + local | 20 | rojo | informativo |
| Modelo experimental | 53 | ámbar | experimental (limita) |
| Modelo de compatibilidad | 32 | rojo | compatibilidad |
| Garmin Training Readiness | 1 | — | contexto |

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

Frente al informe GR-2027-01-01-1650-b8ca98 (01/01 16:50):
- Sin cambios en los datos.

## Balance del día

_Sin sesiones registradas._

## Balance de la semana

- Carga 7 días: **187** en 12 sesiones (-6 % vs. semana previa).
- sRPE 7 días 1.875 · monotonía 1,17 · strain 2.203.
- Fatiga acumulada: ATL 26,4, CTL 19,0, TSB -7,4.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,0 h** (necesidad + parte de la deuda de 1,6 h).
- Recuperación prevista mañana (libre): **76 (44–91)**. Sale de tus turnos; es orientativa.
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

- Encuesta: acumulando datos (11/15 días con predicción y encuesta al día siguiente). Solo cuentan las encuestas de antes de entrenar: 36 de 60 son de después y mezclan el entreno de ese día. Hazla por la mañana, antes de entrenar.

- Encuesta al despertar: acumulando datos (7/15 mañanas con puntuación y tu recuperación de 0 a 10, antes de entrenar).

- Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo amaneciste y de lo que entrenaste (el más cercano, Oficial v2: ρ parcial +0.01, IC90 -0.26 a +0.28, n 40). A 48 h, la parte de la puntuación del Oficial v2 que no viene de tu VFC y FC de esa mañana va en contra (ρ parcial -0.50), pero sin descontar no hay relación clara (ρ -0.13): no indica que tras un día bueno encadenes carga.

| Modelo | ρ parcial 24 h | ρ parcial 48 h |
|---|--:|--:|
| Oficial v2 | 0,01 (n 40, p Holm 0,95) | -0,50 (n 40, p Holm 0,01) |
| Híbrido | -0,32 (n 40, p Holm 0,24) | -0,37 (n 40, p Holm 0,21) |
| v3 (en pruebas) | -0,26 (n 40, p Holm 0,44) | -0,24 (n 40, p Holm 0,44) |
| Decisión operativa | -0,10 (n 40, p Holm —) | -0,41 (n 40, p Holm —) |

- Tu app frente a Garmin: acumulando datos (7/15 mañanas con tu recuperación de 0 a 10, antes de entrenar). De momento, tu app refleja mejor cómo sientes que has dormido (0,67 frente a 0,26, 46 días); en lo demás no hay diferencia clara.

| Tu app frente a Garmin | Tu app | Garmin | Acierta más |
|---|--:|--:|---|
| Cómo te levantas, de 0 a 10 (7 días) | 0,97 | 0,75 | faltan días |
| Cómo sientes que has dormido (46 días) | 0,67 | 0,26 | tu app |
| Cansancio (46 días) | 0,44 | 0,26 | empate |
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

- **Identificador del informe:** `GR-2027-01-01-2250-77cd69`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2027-01-01-2245 · datos sincronizados a las 22:49
- **Antigüedad:** fin del sueño hace 9,6 h ✓ · última HRV hace 9,7 h ✓ · última FC hace 41 min ✓ · último Body Battery hace 1,9 h ✓
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 18/18 (+6 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** sin avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2027-01-01 22:50 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
