# Garmin Recovery · Informe de tarde

Martes, 22 de diciembre de 2026 · 20:03 · `GR-2026-12-22-2003-027a15`

```cards
Decisión|Prioriza recuperar|RPE máx. 6|red
Recuperación oficial|48/100|confianza high|red
HRV|55 ms|-1 % vs mediana|green
Sueño|3 h 44 min|puntuación 58|unavailable
FC en reposo|53 lpm|mediana 55|unavailable
Carga 7 días|12 sesiones|sRPE 1572|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-22-1645 validado; 4 de 4 procesos finalizados correctamente.
- 🔴 **Recuperación:** 48/100 (oficial, confianza high). Híbrido: 42/100. **Decisión: Prioriza recuperar**, RPE máx. 6.
- 🌙 **Sueño:** 3 h 44 min, puntuación 58/100.
- ❤️ **Principal alerta:** HRV 55 ms, 0,9 % por debajo de tu mediana de 28 días.
- 🏋️ **Qué hacer:** Técnica con barra ligera, zona 2 (30–40 min) o fuerza ligera a RPE ≤ 6. Sin WOD, cargas pesadas ni series al fallo.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-22-1645 |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 16:50:49 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. Incluye datos de un Sync posterior al ciclo (20:02), sin certificado de franja propio: sesiones, FC diurna y Body Battery pueden ser más recientes que el certificado.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-22 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-22 | 🟢 descarga correcta (2026-12-22) |
| Garmin · FC diurna y nocturna | 2026-12-22 | 🟢 al día |
| Garmin · estrés | 2026-12-22 | 🟢 al día |
| Garmin · Body Battery | 2026-12-22 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-22 | 🟢 al día |
| Garmin · sueño | 2026-12-22 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 55 ms | 56 ms | 28 |
| FC en reposo | 53 lpm | 55 lpm | 28 |
| FC nocturna | 60,1 lpm | 61,4 lpm | 28 |
| Duración del sueño | 3 h 44 min | 7 h 16 min | 28 |
| Puntuación de sueño | 58 | 80 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 1 % por debajo de su mediana; la FC en reposo está 2 lpm por debajo.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🔴 48/100 | oficial |
| Híbrido Garmin + local | 🔴 42/100 | informativo |
| Modelo experimental | 🟡 64/100 | experimental (limita) |
| Modelo de compatibilidad | 🔴 49/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 23/100 | contexto |
| Tiempo de recuperación Garmin | 38,8 h | contexto |
| Índice personal experimental | 34/100 | provisional |

_Divergencia entre modelos:_ El modelo experimental (ámbar) es más permisivo que la decisión (rojo); se aplica la más conservadora.

**Qué ha cambiado frente a tu último sueño tras turno de noche (18/12)**

Hoy dormiste de día tras el turno de noche: se compara con tu último sueño tras turno, no con la noche anterior. Modelo experimental: 53 → 64 (yellow → yellow). Cambios notables frente a tu último sueño tras turno de noche (18/12):

- HRV: 36 → 55 ms (favorable)
- FC en reposo: 58 → 53 lpm (favorable)
- FC nocturna: 67,5 → 60,1 lpm (favorable)
- Puntuación de sueño: 43 → 58 (favorable)
- Estrés medio: 42 → 32 (favorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental (el híbrido es solo informativo); un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 22 de diciembre de 2026, 09:34 → 22 de diciembre de 2026, 13:21.

| Dato | Valor |
|---|---|
| Duración efectiva | 3 h 44 min |
| Puntuación | 58/100 |
| Sueño profundo | 1 h 10 min |
| Sueño REM | 29 min |

El REM representa un 13 % y el sueño profundo un 31 % del episodio.

![Sueño por noche frente a tu necesidad](charts/sleep.svg)

![Sueño por fases](charts/sleep_stages.svg)

**Necesidad y deuda de sueño**

| Componente | Horas |
|---|---|
| Base configurada | 7,5 |
| Recargo por carga de ayer | +0,2 |
| Recargo por deuda de las últimas 3 noches | +1,0 |
| Siesta de hoy | −0,0 |
| **Necesidad estimada esta noche** | **8,7 h** |
| Deuda de las últimas 3 noches (siestas descontadas) | 4,4 h |
| Deuda de 7 noches (siestas descontadas) | 9,7 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (4,4 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 75,5 lpm | 60,1 lpm |
| 3 días | 76,6 lpm | 59,1 lpm |
| 7 días | 76,4 lpm | 62,0 lpm |
| 28 días | 76,7 lpm | 61,2 lpm |

\* La FC diurna de hoy es de un día parcial: no es FC en reposo.

Cobertura histórica fusionada (días con dato de 28):

| Indicador | Datos disponibles |
|---|---|
| HRV | 28/28 días |
| Sueño | 28/28 días |
| Puntuación de sueño | 28/28 días |
| FC en reposo | 28/28 días |

![FC en reposo y nocturna](charts/rhr.svg)

### Estrés y Body Battery

- Estrés medio: 32, máximo 96.
- Body Battery: último valor 27/100, medido a las 18:12 (hace 1 h 52 min: no es una medición nueva).
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 29,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 50 | 38 | 51,8 / 59,2 ms | **-7,4 ms** |
| Día anterior con turno de noche (TN) | 16 | 16 | 48,4 / 65,1 ms | **-16,8 ms** |
| Noche anterior de menos de 6,5 h | 25 | 62 | 54,5 / 55,1 ms | -0,6 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (54,5 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 19 | -1,2 ms |
| 🟡 Amarillo | 21 | +0,4 ms |
| 🔴 Rojo | 26 | +1,8 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 22 dic. Descansos confirmados por ti: 2 en 7 días y 8 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 12 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 12 |
| Días con actividad | 5 |
| RPE medio | 6,83 |
| Sesiones de RPE ≥ 8 | 3 |
| Minutos grabados (Garmin) | 326,0 min |
| sRPE por duración registrada | 1572 |
| TRIMP | 292,2 |
| Carga de actividades (Intervals) | 176 |
| Volumen externo mínimo verificado | 8423 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 49 sesiones, RPE medio 7,13, TRIMP 1401,5 y 1637,3 minutos grabados.

### sRPE diario registrado

```
16 dic —             descanso
17 dic █████         163
18 dic ████████████  377
19 dic ███████████   352
20 dic —             descanso
21 dic ████████████  362
22 dic ██████████    318
```

El 18 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,33 · strain 2087 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

- **22 dic — WOD AMRAP 12' - handstand push-ups / box jump / swing americano** · RPE 8 · FC media 155 / máx. 179 lpm · TRIMP 24
  AMRAP 12': 4 HSPU (con kipping) + 8 box jumps a 60 cm + 16 swing americano con kettlebell de 24 kg (Rx). Resultado: 7 rondas + 2 HSPU. Totales: 30 HSPU, 56 box jumps, 112 swing americano (2.688 kg). RPE 8. Garmin 12,8 min (FC media 155, máx. 179).
- **22 dic — Fuerza - calentamiento + goblet reverse lunge / remo con mancuerna** · RPE 6 · FC media 118 / máx. 154 lpm · TRIMP 26
  Calentamiento + fuerza cada 2'30", 3 series: 20 goblet reverse lunges alternos (10 por pierna) + 10 remos con mancuerna por brazo, con una mancuerna de 32,5 kg (3.900 kg). Previas: 10 lunges (5 por pierna) + 5 remos por brazo con 17,5 y 27,5 kg. RPE 6. Garmin 35,9 min.
- **21 dic — Aeróbico - BikeErg suave 20 min** · RPE 3,5 · FC media 118 / máx. 129 lpm · TRIMP 14
  BikeErg muy suave 20 min, 9.000 m, sin esfuerzo (podía hablar). RPE 3,5. Garmin 20,2 min (FC media 118, máx. 129).
- **21 dic — Técnica - bar muscle-up** · FC media 118 / máx. 155 lpm · TRIMP 43
  Técnica de bar muscle-up: 20-25 en total en series de 1-2; en los últimos 10 min, 4 seguidos. Sin RPE: técnica no puntuada. Garmin 59,6 min.
- **21 dic — WOD For Time 10-8-6-4-2 / 30-25-20-15-10 (TC 11') - power snatch / wall ball** · RPE 8,5 · FC media 159 / máx. 177 lpm · TRIMP 21
  WOD de la pizarra: 10-8-6-4-2 power snatch 55 kg + 30-25-20-15-10 wall ball 9 kg, TC 11'. Terminado en 10:18 (Rx). Totales: 30 power snatch (1.650 kg), 100 wall balls (900 kg). RPE 8,5. Garmin 10,5 min (FC media 159, máx. 177).
- **21 dic — Halterofilia - calentamiento + power snatch 2x3, 2x2, 2x1 hasta 73 kg** · RPE 7 · volumen de barra cuantificado 763 kg · FC media 131 / máx. 165 lpm · TRIMP 30
  Calentamiento + power snatch (2x3, 2x2, 2x1). Aproximación de 3: barra vacía (20), 40, 45, 50, 55 kg. Efectivas: 3x58, 3x60, 2x65, 2x68, 1x70, 1x73 kg (763 kg). Power snatch más pesado registrado: 73 kg (antes 70). RPE 7. Garmin 28,9 min.
- **19 dic — Fuerza - peso muerto hasta 190 kg, jalón al pecho, extensión de cuádriceps + isométrica,…** · RPE 5 · volumen de barra cuantificado 6470 kg · FC media 112 / máx. 141 lpm · TRIMP 39
  Peso muerto: 20x20 (barra vacía), 12x50, 10x70, 10x90, 10x110, 8x130, 6x150, 4x170, 2x180, 1x190 kg (6.870 kg), RPE 8,5: nuevo máximo levantado. Jalón al pecho agarre ancho: 15x50, 10x65, 8x75 (2.000 kg). Extensión de cuádriceps unilateral: 15x30, 15x35, 15x40, 10x45 kg con cada pierna, cada serie + 60" de sentadilla isométrica en pared (4.050 kg). Curl femoral tumbado: 12x60, 3x8x67 (2.328 kg). Volumen 15.248 kg. R…
- **18 dic — WOD AMRAP 13' - bar muscle-up (escalado a C2B) / DB snatch / goblet squat** · RPE 7 · FC media 142 / máx. 168 lpm · TRIMP 21
  AMRAP 13': 5 BMU + 10 DB snatch + 15 goblet squat, 22,5 kg. BMU: ronda 1 en 3+2, ronda 2 solo 1; después escalado a chest to bar (8 en la ronda 2, 10 en las siguientes). Resultado: 4 rondas + 28 (10 C2B, 10 snatch, 8 goblet). Totales: 6 BMU, 38 C2B, 50 snatch, 68 goblet (2.655 kg). RPE 7, ritmo limitado por el antebrazo izquierdo muy cargado (dolor en el braquiorradial al acabar). Garmin 15,9 min (FC media 142, máx.…
- **18 dic — Fuerza - calentamiento + front squat 5x2 hasta 135 kg** · RPE 7,5 · volumen de barra cuantificado 1190 kg · FC media 118 / máx. 161 lpm · TRIMP 23
  Calentamiento + front squat. Calentamiento en series de 2: barra vacía (20), 40, 60, 80 kg. Efectivas 5x2: 100, 110, 120, 130, 135 kg (1.190 kg). RPE 7,5. Garmin 35,4 min.
- **17 dic — WOD 25-20-15-10-5 (TC 13') - DB step up / burpee over DB / 10 TTB** · RPE 9 · FC media 157 / máx. 181 lpm · TRIMP 35
  25-20-15-10-5 de single DB step up (22,5 kg, Rx) + burpee over DB, con 10 toes to bar tras cada serie, TC 13'. Hecho hasta la serie de 10 incluida: 70 step ups (1.575 kg), 70 burpees, 40 TTB (180 de 200 reps; faltaron 5+5+10). RPE 9. Garmin 18,1 min; el WOD empieza hacia el 2:10 (FC media 157, máx. 181).
  Para comparar: parecido el 30 oct (4 Rounds For Time, RPE 8, 3 rondas + 18 reps · 153 reps en total). Orientativo.
- **17 dic — Técnica - comba (single/double unders, crossovers)** · FC media 133 / máx. 175 lpm · TRIMP 13
  Técnica de comba: single unders, double unders, crossover single y double unders; algún triple under suelto. Sin RPE: sesión no puntuada. Garmin 12,9 min (registrada como «Comba»).
- **17 dic — Calentamiento general** · FC media 120 / máx. 146 lpm · TRIMP 4
  Calentamiento general. Sin RPE: sesión no puntuada por decisión del atleta. Garmin 5,4 min.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | — | — | 2 · 7 | — |
| Pecho (aislamiento) | — | — | 2 · 8 | — |
| Core | — | — | 2 · 8 | — |
| Bisagra de cadera | 1 · 9 | 6.470 | 1 · 9 | 6.470 |
| Tirón horizontal | 1 · 3 | — | 3 · 12 | — |
| Empuje horizontal | — | — | 8 · 36 | 11.480 |
| Flexión de rodilla | 1 · 4 | — | 10 · 36 | — |
| Halterofilia | 1 · 6 | 763 | 12 · 55 | 10.907 |
| Otros | 1 · 4 | — | 11 · 38 | — |
| Unilateral de pierna | 1 · 3 | — | 1 · 3 | — |
| Sentadilla | 2 · 9 | 1.190 | 17 · 93 | 41.490 |
| Tríceps (aislamiento) | — | — | 1 · 4 | — |
| Tirón vertical | 1 · 3 | — | 3 · 11 | — |
| Empuje vertical | — | — | 8 · 30 | 2.165 |

Solo series declaradas; «+» indica bloques sin número de series. El volumen en kg cuenta únicamente barra con carga total y volumen completo; no se suma entre equipos. Un patrón sin registros no demuestra que no se entrenara.

**Progresión por ejercicio (barra)**

| Ejercicio | Semana | Mejor serie | 1RM mínimo | Sesiones |
|---|---|---|---|---|
| 3 position squat snatch | 2026-S51 | 58 kg × 3 | 63,8 kg | 1 |
| 3-position squat snatch | 2026-S47 | 48 kg × 3 | 52,8 kg | 1 |
| 3-position squat snatch | 2026-S49 | 58 kg × 3 | 63,8 kg | 1 |
| clean pull | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S48 | 75 kg × 3 | 82,5 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S49 | 90 kg × 3 | 99 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S50 | 90 kg × 3 | 99 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S51 | 105 kg × 3 | 115,5 kg | 1 |
| front squat | 2026-S44 | 70 kg × 1 | 70 kg | 1 |
| front squat | 2026-S48 | 125 kg × 3 | 137,5 kg | 1 |
| front squat | 2026-S49 | 130 kg × 3 | 143 kg | 1 |
| front squat | 2026-S51 | 135 kg × 2 | 144 kg | 1 |
| hang power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| peso muerto | 2026-S46 | 180 kg × 3 | 198 kg | 1 |
| peso muerto | 2026-S51 | 170 kg × 4 | 192,7 kg | 1 |
| power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| power clean | 2026-S48 | 90 kg × 3 | 99 kg | 1 |
| power clean | 2026-S50 | 100 kg × 2 | 106,7 kg | 1 |
| power snatch | 2026-S46 | 60 kg × 5 | 70 kg | 1 |
| power snatch | 2026-S48 | 60 kg × 5 | 70 kg | 1 |
| power snatch | 2026-S50 | 70 kg × 1 | 70 kg | 1 |
| power snatch | 2026-S52 | 73 kg × 1 | 73 kg | 1 |
| press banca | 2026-S46 | 90 kg × 6 | 108 kg | 1 |
| press banca | 2026-S48 | 80 kg × 8 | 101,3 kg | 1 |
| press banca | 2026-S49 | 80 kg × 8 | 101,3 kg | 1 |
| press banca | 2026-S51 | 80 kg × 8 | 101,3 kg | 1 |
| push press | 2026-S48 | 78 kg × 5 | 91 kg | 1 |
| push press | 2026-S50 | 75 kg × 5 | 87,5 kg | 1 |
| sentadilla con safety bar | 2026-S45 | 133 kg × 8 | 168,5 kg | 1 |
| sentadilla con safety bar | 2026-S48 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla con safety bar | 2026-S50 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla trasera | 2026-S46 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S48 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S49 | 160 kg × 3 | 176 kg | 1 |
| sentadilla trasera | 2026-S50 | 140 kg × 4 | 158,7 kg | 1 |
| split jerk | 2026-S44 | 100 kg × 1 | 100 kg | 1 |
| split jerk | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat clean | 2026-S44 | 100 kg × 1 | 100 kg | 1 |
| squat clean | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |
| squat snatch | 2026-S51 | 66 kg × 3 | 72,6 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo +11 kg entre 2026-S47 y 2026-S49; clean pull + hang power clean + power clean: 1RM mínimo +16,5 kg entre 2026-S50 y 2026-S51; front squat: 1RM mínimo +1 kg entre 2026-S49 y 2026-S51; peso muerto: 1RM mínimo -5,3 kg entre 2026-S46 y 2026-S51; power clean: 1RM mínimo +7,7 kg entre 2026-S48 y 2026-S50; power snatch: 1RM mínimo +3 kg entre 2026-S50 y 2026-S52; press banca: 1RM mínimo 0 kg entre 2026-S49 y 2026-S51; push press: 1RM mínimo -3,5 kg entre 2026-S48 y 2026-S50; sentadilla con safety bar: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; sentadilla trasera: 1RM mínimo -17,3 kg entre 2026-S49 y 2026-S50; split jerk: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat clean: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat snatch: 1RM mínimo -5,3 kg entre 2026-S49 y 2026-S51.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre tras la noche, mañana libre.
- Señales adversas: Training Readiness de Garmin bajo (23/100).

### Recomendaciones

1. **Prioriza recuperar** — Técnica con barra ligera, zona 2 (30–40 min) o fuerza ligera a RPE ≤ 6. Sin WOD, cargas pesadas ni series al fallo.
2. Prioriza el próximo sueño y comprueba al despertar si HRV, FC en reposo y puntuación de sueño se acercan a tus referencias.
3. Registra sensaciones y fatiga percibida en Intervals: ayudan a contextualizar la recuperación tras varios entrenamientos exigentes.

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Sueño | Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 3 de 7 noches más de media hora por debajo; deuda acumulada 9,7 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Recupera la deuda poco a poco: 30–45 min más cada noche, no una sola noche larga. |
| 2 | Distribución de la intensidad | 13 de 41 sesiones con RPE registrado fueron de RPE ≥ 8 (32 %); 4 veces hubo dos días duros seguidos. | Intercala sesiones de RPE 5–6 entre las duras y deja ≥ 48 h entre dos esfuerzos máximos. |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 54,0 ms frente a tu base de 53 ms (+2 %); tu rango normal es 47,7–58,8 ms. Es la misma media (logarítmica) que usa la puntuación. Estable respecto a tu referencia.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 55,7 lpm frente a 54,0 de referencia (+1,7 lpm). En línea con tu referencia.
- 🔴 **Sueño.** Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 3 de 7 noches más de media hora por debajo; deuda acumulada 9,7 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:32) con una variación típica de ±32 min en 14 noches; 2 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 13 de 41 sesiones con RPE registrado fueron de RPE ≥ 8 (32 %); 4 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 53 ms tras sesión de RPE ≥ 8 (n=10) frente a 54 ms tras las demás (n=8); diferencia -1 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ✅ **Registro.** Sensaciones registradas en 12 de los últimos 14 días (encuesta: 12; Intervals: 0). Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.
- ✅ **Descarga.** No se cumplen tus criterios para adelantar la descarga. Se valora adelantar la descarga si en 3 de los últimos 5 días la HRV está por debajo de 50 ms, la FC en reposo por encima de 58 lpm o la decisión en ámbar/rojo fuera de los días post-TN, o si aparecen molestias nuevas (moderadas o más en una zona que no se había marcado en las 2 semanas previas).
- ✅ **Equilibrio de patrones.** Repeticiones en 28 días, fuerza + WOD: tirón 997, empuje 1593, pierna 1619, bisagra 709, olímpicos con barra 343; sesiones aeróbicas de 20 min o más en 7 días: 1. Equilibrio en repeticiones de fuerza (series registradas, sin la barra vacía) más las de los WOD. Olímpicos: solo con barra; snatch y clean con mancuerna o kettlebell cuentan como tirón; los que mezclan dos patrones (clean + shoulder to overhead, thruster) cuentan en los dos; los burpees, como empuje. Carrera, remo, bici y comba no entran.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 30/11 | 14 | 5 | 2721 |
| 07/12 | 10 | 4 | 2115 |
| 14/12 | 12 | 5 | 2377 |
| 21/12 | 6 | 2 | 680 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 14/12) frente a la anterior (lunes 07/12). La semana en curso (2 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 07/12 | Sem. 14/12 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 52 (7 d) | 56 (7 d) | ✅ +4 ms (+7 %) | 64 (2 d) | `▃▁▃█` |
| FC en reposo | 55,6 (7 d) | 56,0 (7 d) | ≈ +0,4 lpm | 53,0 (2 d) | `▃▇█▁` |
| Sueño | 7,4 (7 d) | 7,0 (7 d) | ≈ −0,4 h | 5,8 (2 d) | `██▆▁` |
| Puntuación de sueño | 74 (7 d) | 77 (7 d) | ≈ +3 | 76 (2 d) | `█▁▆▅` |
| Sesiones | 10 | 12 | +2 | 6 |  |
| Días con actividad | 4 | 5 | +1 | 2 |  |
| sRPE total | 2115 | 2377 | +262 (+12 %) | 680 | `█▆▇▁` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Plan orientativo de 7 días

| Día | Turno | Recuperación prevista | Sesión sugerida | Motivo |
|---|---|---|---|---|
| mar 22/12 | tras TN | — | 🟢 Suave / movilidad | ya has entrenado hoy |
| mié 23/12 | libre | 74 (44–91) | 🟡 Moderada | día libre; sesión moderada para respetar el espaciado |
| jue 24/12 | libre | 65 (35–81), irregular | 🔥 Exigente | día libre con margen para una sesión exigente · ese día tu recuperación suele ser irregular: decide por la mañana |
| vie 25/12 | M | 74 (43–90) | 🟡 Moderada | turno de mañana (08–15): si entrenas, por la tarde y moderado |
| sáb 26/12 | MT | 74 (43–90) | 🛌 Descanso | turno MT: día de descanso |
| dom 27/12 | TN | 78 (48–94) | 🟡 Moderada | TN por la tarde: si entrenas, por la mañana y moderado |
| lun 28/12 | tras TN | 47 (16–63), flojo probable | 🛌 Descanso | día posterior a una TN: prioriza dormir |

Plan orientativo por reglas (máx. 3 sesiones con RPE ≥ 8 por semana, separadas ≥ 48 h, solo en días libres). Los días libres en los que tu recuperación media tras la TN es baja quedan en moderado. Se recalcula en cada informe y la decisión del día manda sobre él.

La previsión falla 12,9 puntos de media; tu media fallaría 17,8 y «mañana como hoy», 19,9 (45 días comprobados). El rango acertó el 84 % de las veces. La víspera avisó de 6 días flojos y acertó 4; se le escaparon 4. Orientativa: sale de tus turnos y de cómo has recuperado antes; no cambia la decisión de cada día.

### Reglas para los próximos 7 días

1. **Hoy:** respeta la decisión del día (Prioriza recuperar, RPE máx. 6).
2. **Esfuerzos máximos:** como mucho 2–3 sesiones de RPE ≥ 8 en la semana y separadas ≥ 48 h.
3. **Sueño:** suma 30–45 min cada noche en lugar de una sola noche larga; antes de un turno de noche, siesta corta.
4. **Registro:** la encuesta de sensaciones cada día que entrenes y el RPE de cada sesión el mismo día.
5. **Reevaluación:** dentro de 7 días compara tu HRV media y tu FC en reposo con la referencia de 28 días.

_Los puntos 2 y 3 son criterios generales de entrenamiento y descanso, no una prescripción personalizada._

## Conclusión

Datos suficientes para evaluar la recuperación de hoy: la decisión es **🔴 Prioriza recuperar**. No es un diagnóstico médico. Que el informe esté publicado no prueba que se haya leído una notificación.

---

Traza: informe de tarde · ciclo 2026-12-22-1645 · generado 22/12/2026 20:03 Europe/Madrid · certificado READY · sync_run_id 51100772131.
