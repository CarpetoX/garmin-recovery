# Cierre diario · 25/12/2026

`GR-2026-12-25-2250-ff6944` · cita este identificador al reenviar el informe.

> ⚠️ Certificado con avisos: mediciones no recientes: heart_rate_live, body_battery_live.

> **Hoy: 🟠 ámbar — Entrenar con control.** RPE ≤ 7 · volumen 70–80 %.
>
> **Por qué:** lo marcan Recuperación oficial (65) y Modelo experimental (65); señales: Forma -48 % (riesgo_alto) · Sueño 5,3 h, puntuación 72, deuda 3,0 h en 3 noches.
>
> **Qué hacer:** Haz la clase con control: un 20–30 % menos de volumen, sin series al fallo ni WOD a tope.

## 🟠 Decisión: ámbar — Entrenar con control

| RPE máximo | Volumen | HRV | FC reposo | Sueño | Garmin Readiness |
|--:|--:|--:|--:|--:|--:|
| 7 | 70–80 % | 54 ms | 59 lpm | 5,28 h | 9/100 |

<details><summary>Cómo se decide (modelos)</summary>

| Modelo | Puntuación | Zona | Papel |
|---|--:|---|---|
| Recuperación oficial | 65 | ámbar | oficial |
| Híbrido Garmin + local | 48 | rojo | informativo |
| Modelo experimental | 65 | ámbar | experimental (limita) |
| Modelo de compatibilidad | 74 | ámbar | compatibilidad |
| Garmin Training Readiness | 9 | — | contexto |

_Las puntuaciones no son equivalentes entre sí. Zona operativa = la más conservadora entre el modelo oficial y el experimental. El híbrido (Garmin + local) es solo informativo desde V9.59. Si tu HRV de 7 días está bajo tu rango o tu FC en reposo alta, sale un aviso sin cambiar la zona. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de otro día sigue limitando hasta que llegue el dato de hoy._

</details>

## Cómo adaptar la pizarra

**📍 Antebrazo izquierdo, dolor moderado el 23/12 (complex clean pull + hang power clean + power clean).** Adapta desde la primera serie.

- **Dominadas, C2B, T2B y muscle-ups:** menos repeticiones y series cortas; si duele, algo sin agarre (V-sit, flexiones).
- **Olímpicos:** menos carga, sin buscar la serie pesada; straps en los tirones, no en las cargadas.
- **Mancuerna, kettlebell y peso muerto:** menos peso, straps en el peso muerto y más trabajo con el otro brazo.
- **Pierna, empuje, carrera y bici:** normal si sujetar no molesta.
- Para si el dolor aparece en las aproximaciones o sube de una serie a otra. Es la 2.ª vez en 28 días: si vuelve o no mejora en una semana, consúltalo con un fisio.

_Se quita cuando entrenes la zona sin dolor o, como tarde, después del 30/12. Orientativo._

<details open><summary>Por partes de la clase · RPE ≤ 7</summary>

| Parte | Hoy |
|---|---|
| Olímpicos | Una serie menos y hasta el 80 % de tu carga habitual, sin singles pesados. |
| Fuerza | Una serie menos y un 10 % menos de carga; 2–3 repeticiones en reserva, nada al fallo. |
| WOD | Un 20–30 % menos de repeticiones o de tiempo y un 10–20 % menos de carga; ritmo controlado, sin luchar contra el cap. |
| Gimnásticos | Series de la mitad de tu máximo seguido; pasa a la variante fácil antes del fallo. |
| Técnica y bici suave | Sí, sin buscar intensidad. |

_Las cargas y las series son sobre lo que marque la pizarra. Para una clase concreta, manda la foto al chat._

</details>

## Qué ha cambiado desde el informe anterior

Frente al informe GR-2026-12-25-1650-dad423 (25/12 16:50):
- Sin cambios en los datos.

## Balance del día

_Sin sesiones registradas._

## Balance de la semana

- Carga 7 días: **199** en 12 sesiones (+16 % vs. semana previa).
- sRPE 7 días 1.716 · monotonía 1,39 · strain 2.389.
- Fatiga acumulada: ATL 27,1, CTL 18,2, TSB -8,8.

## Previsión orientativa para mañana

- Objetivo de sueño esta noche: **8,5 h** (necesidad + parte de la deuda de 3,0 h).
- Mañana turno **MT**.
- Recuperación prevista mañana (turno de mañana): **77 (47–92)**. Sale de tus turnos; es orientativa.
- La decisión de mañana la marcarán el sueño y la HRV de esta noche.

## Gráficas

![RPE frente al máximo del día](charts/rpe.svg)

_Barras: RPE de la sesión más dura de cada día, por tipo. Raya gris: máximo que permitía la decisión de ese día (verde 9, ámbar 7, rojo 6, pendiente 6); en días verdes un WOD a RPE 8–9 está dentro. Punto rojo: por encima del máximo. Franja superior: decisión del día._

![Carga](charts/load.svg)

![Disponibilidad](charts/readiness.svg)

## Validación de modelos

_¿La puntuación de la mañana anticipa cuánto te cuesta entrenar? Se compara con tu esfuerzo relativo (RPE × duración frente a la carga cardiaca, dentro de cada tipo de sesión). Un modelo útil tiene correlación negativa: puntuación baja → el mismo trabajo te cuesta más._

**El v3 parece relacionarse con el esfuerzo (ρ -0.27), pero no resiste la prueba por bloques con corrección por comparaciones múltiples (p 0.46): los días seguidos se parecen y hay cuatro modelos comparados. El v2 sigue como oficial; el v3 solo puede hacer más prudente la zona del día.**

| Modelo | ρ esfuerzo | IC 90 % | p bloques | p Holm | Días |
|---|--:|---|--:|--:|--:|
| Oficial v2 | -0,21 | -0,44 a 0,06 | 0,18 | 0,54 | 41 |
| Híbrido | 0,02 | -0,24 a 0,28 | 0,91 | 1,00 | 41 |
| v3 (en pruebas) | -0,27 | -0,50 a -0,01 | 0,12 | 0,46 | 41 |
| Decisión operativa | 0,08 | -0,19 a 0,33 | 0,62 | 1,00 | 41 |

_p bloques: permutando semanas enteras (los días seguidos se parecen), con semilla fija. p Holm: ajustada porque se comparan cuatro modelos a la vez. Un modelo solo cuenta como útil con p Holm < 0,10._

- Encuesta: acumulando datos (10/15 días con predicción y encuesta al día siguiente). Solo cuentan las encuestas de antes de entrenar: 31 de 48 son de después y mezclan el entreno de ese día. Hazla por la mañana, antes de entrenar.

- Encuesta al despertar: acumulando datos (0/15 mañanas con puntuación y tu recuperación de 0 a 10, antes de entrenar).

- Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo amaneciste y de lo que entrenaste (el más cercano, Oficial v2: ρ parcial +0.05, IC90 -0.25 a +0.33, n 36). A 48 h, la parte de la puntuación del Oficial v2 que no viene de tu VFC y FC de esa mañana va en contra (ρ parcial -0.47), pero sin descontar no hay relación clara (ρ -0.18): no indica que tras un día bueno encadenes carga.

| Modelo | ρ parcial 24 h | ρ parcial 48 h |
|---|--:|--:|
| Oficial v2 | 0,05 (n 36, p Holm 1,00) | -0,47 (n 36, p Holm 0,11) |
| Híbrido | -0,26 (n 36, p Holm 0,64) | -0,31 (n 36, p Holm 0,64) |
| v3 (en pruebas) | -0,15 (n 36, p Holm 0,91) | -0,08 (n 36, p Holm 1,00) |
| Decisión operativa | -0,16 (n 36, p Holm —) | -0,49 (n 36, p Holm —) |

- Tu app frente a Garmin: acumulando datos (3/15 mañanas con tu recuperación de 0 a 10, antes de entrenar). De momento, tu app refleja mejor cómo sientes que has dormido (0,65 frente a 0,26, 39 días); en lo demás no hay diferencia clara.

| Tu app frente a Garmin | Tu app | Garmin | Acierta más |
|---|--:|--:|---|
| Cómo te levantas, de 0 a 10 (3 días) | — | — | faltan días |
| Cómo sientes que has dormido (39 días) | 0,65 | 0,26 | tu app |
| Cansancio (39 días) | 0,28 | 0,24 | empate |
| Lo que te cuesta la sesión (39 días) | 0,20 | -0,08 | empate |
| Rendir en el WOD frente a lo estimado (21 días) | 0,06 | 0,30 | empate |

- Días entrenados con predicción: 42; por encima del RPE máximo del día: 23.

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
| 23/12 | clean pull + hang power clean + power clean | barra | 95,0 kg con barra | 95 × 3 | 104,5 kg | 795 kg | 3/3 | 6,5 |
| 23/12 | power clean | barra | 100,0 kg con barra | 100 × 2 | 106,7 kg | 725 kg | 3/3 | 6,5 |
| 23/12 | push press | barra | 65,0 kg con barra | 65 × 5 | 75,8 kg | 925 kg | 3/3 | 6,5 |
| 22/12 | goblet reverse lunge | sin especificar | 32,5 kg (unidad sin especificar) | — | — | 1.950 kg | 3/3 | 6,0 |
| 22/12 | remo con mancuerna | sin especificar | 32,5 kg (unidad sin especificar) | — | — | 975 kg | 3/3 | 6,0 |
| 21/12 | power snatch | barra | 73,0 kg con barra | 73 × 1 | 73,0 kg | 763 kg | 6/6 | 7,0 |
| 19/12 | peso muerto | barra | 190,0 kg con barra | 170 × 4 | 192,7 kg | 6.470 kg | 9/9 | 5,0 |
| 19/12 | jalón al pecho en polea, agarre ancho | máquina de placas | 75,0 kg indicados en máquina | — | — | 2.000 kg | 3/3 | 5,0 |
| 19/12 | extensión de cuádriceps sentado unilateral | máquina de placas | 45,0 kg indicados en máquina | — | — | 2.025 kg | 4/4 | 5,0 |
| 19/12 | sentadilla isométrica en pared | peso corporal | peso corporal | — | — | — | —/4 | 5,0 |
| 19/12 | curl femoral tumbado | máquina de placas | 67,0 kg indicados en máquina | — | — | 2.328 kg | 4/4 | 5,0 |
| 18/12 | front squat | barra | 135,0 kg con barra | 135 × 2 | 144,0 kg | 1.190 kg | 5/5 | 7,5 |

_1RM mín. = Epley con tu mejor serie (kg × repeticiones, hasta 10). Si la serie no fue al fallo, tu 1RM real es igual o mayor: es un mínimo, no un máximo. No usa el RPE de la sesión._
_Volumen = kg × repeticiones de las series con carga conocida. No se comparan implementos distintos (barra, mancuernas, máquinas); las máquinas no son comparables con peso libre; el RPE es de la sesión, no de cada serie._

</details>

## Certificado

- **Identificador del informe:** `GR-2026-12-25-2250-ff6944`

<details><summary>Detalle del certificado</summary>

- **Ciclo:** 2026-12-25-2245 · datos sincronizados a las 22:49
- **Antigüedad:** fin del sueño hace 15,4 h ✓ · última HRV hace 15,5 h ✓ · última FC hace 6,0 h ! · último Body Battery hace 6,2 h !
- **Integridad:** coherencia experimental/oficial ✓ · sesiones con RPE 19/19 (+5 sin RPE por diseño: calentamiento/técnica)
- **Ejecución:** 0 franja(s) de Sync perdidas
- **Estado:** con avisos · fuentes con huella SHA-256: 17 · entrega: no verificable desde los datos

</details>

_Herramienta de entrenamiento basada en tendencias personales; no es un diagnóstico médico. Generado 2026-12-25 22:50 · app 6.1.0 · modelo readiness-v3.2. Fuente única: `app/readiness_v3.json`._
