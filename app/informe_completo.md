# Garmin Recovery · Informe de tarde

Jueves, 24 de diciembre de 2026 · 12:00 · `GR-2026-12-24-1200-f26ff3`

```cards
Decisión|Entrenar con control|RPE máx. 7|yellow
Recuperación oficial|81/100|confianza high|green
HRV|61 ms|+11 % vs mediana|green
Sueño|6 h 44 min|puntuación 80|unavailable
FC en reposo|56 lpm|mediana 55|unavailable
Carga 7 días|14 sesiones|sRPE 2093|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-24-0830-post-sleep validado; 4 de 4 procesos finalizados correctamente.
- 🟡 **Recuperación:** 81/100 (oficial, confianza high). Híbrido: 49/100. **Decisión: Entrenar con control**, RPE máx. 7.
- 🌙 **Sueño:** 6 h 44 min, puntuación 80/100.
- ❤️ **Principal alerta:** HRV 61 ms, 10,9 % por encima de tu mediana de 28 días.
- 🏋️ **Qué hacer:** Haz la clase con control: un 20–30 % menos de volumen, sin series al fallo ni WOD a tope.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-24-0830-post-sleep |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 09:43:23 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. Incluye datos de un Sync posterior al ciclo (11:59), sin certificado de franja propio: sesiones, FC diurna y Body Battery pueden ser más recientes que el certificado.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-24 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-24 | 🟢 descarga correcta (2026-12-24) |
| Garmin · FC diurna y nocturna | 2026-12-24 | 🟢 al día |
| Garmin · estrés | 2026-12-24 | 🟢 al día |
| Garmin · Body Battery | 2026-12-24 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-24 | 🟢 al día |
| Garmin · sueño | 2026-12-24 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 61 ms | 55 ms | 28 |
| FC en reposo | 56 lpm | 55 lpm | 28 |
| FC nocturna | 60,3 lpm | 62,0 lpm | 28 |
| Duración del sueño | 6 h 44 min | 7 h 23 min | 28 |
| Puntuación de sueño | 80 | 80 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 11 % por encima de su mediana; la FC en reposo está 1 lpm por encima.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🟢 81/100 | oficial |
| Híbrido Garmin + local | 🔴 49/100 | informativo |
| Modelo experimental | 🟡 69/100 | experimental (limita) |
| Modelo de compatibilidad | 🟢 87/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 7/100 | contexto |
| Tiempo de recuperación Garmin | 67,0 h | contexto |
| Índice personal experimental | 33/100 | provisional |

_Divergencia entre modelos:_ El híbrido (Garmin + local) marca rojo; es solo informativo y no cambia la zona.

**Qué ha cambiado desde ayer**

Modelo experimental: 70 → 69 (green → yellow). Cambios notables frente a ayer:

- HRV: 56 → 61 ms (favorable)
- Sueño: 8,1 → 6,7 h (desfavorable)
- Estrés medio: 38 → 25 (favorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental (el híbrido es solo informativo); un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 24 de diciembre de 2026, 02:04 → 24 de diciembre de 2026, 09:03.

| Dato | Valor |
|---|---|
| Duración efectiva | 6 h 44 min |
| Puntuación | 80/100 |
| Sueño profundo | 1 h 09 min |
| Sueño REM | 50 min |

El REM representa un 12 % y el sueño profundo un 17 % del episodio.

![Sueño por noche frente a tu necesidad](charts/sleep.svg)

![Sueño por fases](charts/sleep_stages.svg)

**Necesidad y deuda de sueño**

| Componente | Horas |
|---|---|
| Base configurada | 7,5 |
| Recargo por carga de ayer | +0,3 |
| Recargo por deuda de las últimas 3 noches | +1,0 |
| Siesta de hoy | −0,0 |
| **Necesidad estimada esta noche** | **8,8 h** |
| Deuda de las últimas 3 noches (siestas descontadas) | 4,5 h |
| Deuda de 7 noches (siestas descontadas) | 8,9 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (4,5 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 89,6 lpm | 60,3 lpm |
| 3 días | 76,7 lpm | 61,2 lpm |
| 7 días | 76,4 lpm | 61,6 lpm |
| 28 días | 76,7 lpm | 61,4 lpm |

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

- Estrés medio: 25, máximo 85.
- Body Battery: último valor 54/100, medido a las 11:06.
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 24,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 52 | 37 | 52,0 / 59,2 ms | **-7,2 ms** |
| Día anterior con turno de noche (TN) | 16 | 16 | 48,4 / 65,1 ms | **-16,8 ms** |
| Noche anterior de menos de 6,5 h | 26 | 63 | 54,5 / 55,2 ms | -0,7 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (55,0 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 20 | -1,4 ms |
| 🟡 Amarillo | 22 | -0,0 ms |
| 🔴 Rojo | 26 | +1,3 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 24 dic. Descansos confirmados por ti: 1 en 7 días y 7 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 14 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 14 |
| Días con actividad | 6 |
| RPE medio | 6,82 |
| Sesiones de RPE ≥ 8 | 4 |
| Minutos grabados (Garmin) | 428,5 min |
| sRPE por duración registrada | 2092 |
| TRIMP | 375,4 |
| Carga de actividades (Intervals) | 227 |
| Volumen externo mínimo verificado | 10.868 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 51 sesiones, RPE medio 7,17, TRIMP 1381,9 y 1612,5 minutos grabados.

### sRPE diario registrado

```
18 dic ██████████    377
19 dic ██████████    352
20 dic —             descanso
21 dic ██████████    362
22 dic █████████     318
23 dic ████████████  433
24 dic ███████       250
```

El 23 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 2,09 · strain 4370 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

- **24 dic — WOD parejas AMRAP 30' - DB thruster / cal SkiErg / burpee to plate / lunge / goblet squat…** · RPE 8 · FC media 157 / máx. 176 lpm · TRIMP 60
  Parejas, AMRAP 30' a repartir por series: 70 DB thruster a una mano + 60 cal SkiErg + 50 burpees to plate + 40 reverse lunges + 20 goblet squats + 30 sit-ups, con una mancuerna de 22,5 kg. Resultado de la pareja: 2 rondas + 70 thrusters + 60 cal + 33 burpees. Su parte: 100 thrusters (los dos brazos por igual), 115 cal, 50 burpees, 50 lunges, 20 goblet squats y 30 sit-ups (2.700 kg). RPE 8. Le frenó la respiración. D…
- **24 dic — Calentamiento - previo al WOD por parejas** · FC media 114 / máx. 142 lpm · TRIMP 7
  Calentamiento general antes del WOD. Sin RPE: sesión no puntuada por decisión del atleta. Garmin 11,5 min.
- **23 dic — Halterofilia - complex clean pull + hang power clean + power clean 3x1, power clean 3x3,…** · RPE 6,5 · volumen de barra cuantificado 2445 kg · FC media 117 / máx. 145 lpm · TRIMP 33
  Complex 3x1 cada 1'30": aproximación con barra vacía, 40, 60 y 70 kg; efectivas 80, 90 y 95 kg (795 kg). Power clean 3x3 cada 2': 3x95, 2x100 (fallo en la 3.ª) y 3x80 kg, bajando por dolor en el antebrazo izquierdo (725 kg). RPE 7. Push press 3x5 sin forzar: aproximación 3x40, 3x50, 3x60; efectivas 5x60, 5x60 y 5x65 kg (925 kg). RPE 6. RPE de sesión 6,5. Garmin 50,1 min.
- **23 dic — WOD AMRAP 12' - DB hang clean + S2OH / chest to bar / burpee over DB** · RPE 8 · FC media 147 / máx. 175 lpm · TRIMP 20
  AMRAP 12': 14 DB hang clean + S2OH con una mancuerna de 22,5 kg + 12 chest to bar + 10 burpees over DB (Rx). Resultado: 4 rondas + 19 reps (14 clean + S2OH y 5 C2B) = 163 repeticiones. Totales: 70 clean + S2OH (1.575 kg), 53 C2B, 40 burpees. RPE 8. Le frenaron la respiración y el agarre. Garmin 13,4 min (FC media 147, máx. 175).
  Para comparar: parecido el 4 dic (5 RFT, RPE 9, 126 reps en total); parecido el 20 nov (AMRAP, RPE 7, 4 rondas + 15 reps · 111 reps en total); parecido el 15 dic (AMRAP, RPE 8, 4 rondas · 244 reps en total). Orientativo.
- **23 dic — Técnica - kipping y butterfly pull-up (+ calentamiento)** · FC media 108 / máx. 142 lpm · TRIMP 16
  Calentamiento + técnica de pull-up (pizarra: kipping y butterfly). Series y repeticiones no indicadas. Sin RPE: técnica no puntuada. Garmin 32,7 min.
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

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | — | — | 2 · 7 | — |
| Pecho (aislamiento) | — | — | 2 · 8 | — |
| Core | — | — | 1 · 4 | — |
| Bisagra de cadera | 1 · 9 | 6.470 | 1 · 9 | 6.470 |
| Tirón horizontal | 1 · 3 | — | 3 · 12 | — |
| Empuje horizontal | — | — | 8 · 36 | 11.480 |
| Flexión de rodilla | 1 · 4 | — | 8 · 29 | — |
| Halterofilia | 3 · 12 | 2.283 | 12 · 55 | 11.062 |
| Otros | 1 · 4 | — | 10 · 35 | — |
| Unilateral de pierna | 1 · 3 | — | 1 · 3 | — |
| Sentadilla | 2 · 9 | 1.190 | 15 · 81 | 35.200 |
| Tríceps (aislamiento) | — | — | 1 · 4 | — |
| Tirón vertical | 1 · 3 | — | 3 · 11 | — |
| Empuje vertical | 1 · 3 | 925 | 8 · 30 | 1.975 |

Solo series declaradas; «+» indica bloques sin número de series. El volumen en kg cuenta únicamente barra con carga total y volumen completo; no se suma entre equipos. Un patrón sin registros no demuestra que no se entrenara.

**Progresión por ejercicio (barra)**

| Ejercicio | Semana | Mejor serie | 1RM mínimo | Sesiones |
|---|---|---|---|---|
| 3 position squat snatch | 2026-S51 | 58 kg × 3 | 63,8 kg | 1 |
| 3-position squat snatch | 2026-S47 | 48 kg × 3 | 52,8 kg | 1 |
| 3-position squat snatch | 2026-S49 | 58 kg × 3 | 63,8 kg | 1 |
| clean pull | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S49 | 90 kg × 3 | 99 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S50 | 90 kg × 3 | 99 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S51 | 105 kg × 3 | 115,5 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S52 | 95 kg × 3 | 104,5 kg | 1 |
| front squat | 2026-S48 | 125 kg × 3 | 137,5 kg | 1 |
| front squat | 2026-S49 | 130 kg × 3 | 143 kg | 1 |
| front squat | 2026-S51 | 135 kg × 2 | 144 kg | 1 |
| hang power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| peso muerto | 2026-S46 | 180 kg × 3 | 198 kg | 1 |
| peso muerto | 2026-S51 | 170 kg × 4 | 192,7 kg | 1 |
| power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| power clean | 2026-S48 | 90 kg × 3 | 99 kg | 1 |
| power clean | 2026-S50 | 100 kg × 2 | 106,7 kg | 1 |
| power clean | 2026-S52 | 100 kg × 2 | 106,7 kg | 1 |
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
| push press | 2026-S52 | 65 kg × 5 | 75,8 kg | 1 |
| sentadilla con safety bar | 2026-S45 | 133 kg × 8 | 168,5 kg | 1 |
| sentadilla con safety bar | 2026-S48 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla con safety bar | 2026-S50 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla trasera | 2026-S46 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S48 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S49 | 160 kg × 3 | 176 kg | 1 |
| sentadilla trasera | 2026-S50 | 140 kg × 4 | 158,7 kg | 1 |
| split jerk | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat clean | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |
| squat snatch | 2026-S51 | 66 kg × 3 | 72,6 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo +11 kg entre 2026-S47 y 2026-S49; clean pull + hang power clean + power clean: 1RM mínimo -11 kg entre 2026-S51 y 2026-S52; front squat: 1RM mínimo +1 kg entre 2026-S49 y 2026-S51; peso muerto: 1RM mínimo -5,3 kg entre 2026-S46 y 2026-S51; power clean: 1RM mínimo 0 kg entre 2026-S50 y 2026-S52; power snatch: 1RM mínimo +3 kg entre 2026-S50 y 2026-S52; press banca: 1RM mínimo 0 kg entre 2026-S49 y 2026-S51; push press: 1RM mínimo -11,7 kg entre 2026-S50 y 2026-S52; sentadilla con safety bar: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; sentadilla trasera: 1RM mínimo -17,3 kg entre 2026-S49 y 2026-S50; squat snatch: 1RM mínimo -5,3 kg entre 2026-S49 y 2026-S51.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre, mañana M (08–15).
- Señales favorables: HRV en rango respecto a tu historial.
- Señales adversas: Training Readiness de Garmin bajo (7/100).

### Recomendaciones

1. **Entrenar con control** — Haz la clase con control: un 20–30 % menos de volumen, sin series al fallo ni WOD a tope.
2. **Antebrazo izquierdo, dolor moderado el 23/12 (complex clean pull + hang power clean + power clean).** Adapta desde la primera serie. Dominadas, C2B, T2B y muscle-ups: menos repeticiones y series cortas; si duele, algo sin agarre (V-sit, flexiones). Olímpicos: menos carga, sin buscar la serie pesada; straps en los tirones, no en las cargadas. Mancuerna, kettlebell y peso muerto: menos peso, straps en el peso muerto y más trabajo con el otro brazo. Pierna, empuje, carrera y bici: normal si sujetar no molesta. Para si el dolor aparece en las aproximaciones o sube de una serie a otra. Es la 2.ª vez en 28 días: si vuelve o no mejora en una semana, consúltalo con un fisio.
3. **Rodilla derecha, molestia leve el 24/12.** Haz la clase y, si vuelve a notarse, adapta así. Sentadilla, zancada, thruster y wall ball: menos carga y hasta la profundidad que no duela. Olímpicos: versión power, sin recibir abajo. Saltos, box jump, comba y carrera: step-up bajo, bici o remo. Empuje, tirón y core: normal. Para si el dolor aparece en las aproximaciones o sube de una serie a otra. Es la 2.ª vez en 28 días: si vuelve o no mejora en una semana, consúltalo con un fisio.
4. Adapta la pizarra parte por parte con «Cómo adaptar la pizarra» del informe del ciclo (`app/informe.md`).

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Sueño | Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 4 de 7 noches más de media hora por debajo; deuda acumulada 8,9 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Recupera la deuda poco a poco: 30–45 min más cada noche, no una sola noche larga. |
| 2 | Distribución de la intensidad | 14 de 41 sesiones con RPE registrado fueron de RPE ≥ 8 (34 %); 6 veces hubo dos días duros seguidos. | Las clases las programa el box: si ayer fue a RPE 8 o más, hoy controla la carga y el ritmo (RPE 7 como mucho). |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 55,3 ms frente a tu base de 53 ms (+4 %); tu rango normal es 48,3–58,1 ms. Es la misma media (logarítmica) que usa la puntuación. Estable respecto a tu referencia.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 55,6 lpm frente a 55,0 de referencia (+0,6 lpm). En línea con tu referencia.
- 🔴 **Sueño.** Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 4 de 7 noches más de media hora por debajo; deuda acumulada 8,9 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:32) con una variación típica de ±43 min en 14 noches; 2 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 14 de 41 sesiones con RPE registrado fueron de RPE ≥ 8 (34 %); 6 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 54 ms tras sesión de RPE ≥ 8 (n=11) frente a 54 ms tras las demás (n=8); diferencia +0 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ✅ **Registro.** Sensaciones registradas en 12 de los últimos 14 días (encuesta: 12; Intervals: 0). Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.
- ✅ **Fatiga acumulada.** Sin señales. Se señala si en 3 de los últimos 5 días la HRV está por debajo de 50 ms, la FC en reposo por encima de 58 lpm o la decisión en ámbar/rojo fuera de los días post-TN, o si aparecen molestias nuevas (moderadas o más en una zona que no se había marcado en las 2 semanas previas).
- ✅ **Equilibrio de patrones.** Repeticiones en 28 días, fuerza + WOD: tirón 1078, empuje 1769, pierna 1639, bisagra 649, olímpicos con barra 342; sesiones aeróbicas de 20 min o más en 7 días: 1. Equilibrio en repeticiones de fuerza (series registradas, sin la barra vacía) más las de los WOD. Olímpicos: solo con barra; snatch y clean con mancuerna o kettlebell cuentan como tirón; los que mezclan dos patrones (clean + shoulder to overhead, thruster) cuentan en los dos; los burpees, como empuje. Carrera, remo, bici y comba no entran.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 30/11 | 14 | 5 | 2721 |
| 07/12 | 10 | 4 | 2115 |
| 14/12 | 12 | 5 | 2377 |
| 21/12 | 11 | 4 | 1363 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 14/12) frente a la anterior (lunes 07/12). La semana en curso (4 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 07/12 | Sem. 14/12 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 52 (7 d) | 56 (7 d) | ✅ +4 ms (+7 %) | 62 (4 d) | `▃▁▄█` |
| FC en reposo | 55,6 (7 d) | 56,0 (7 d) | ≈ +0,4 lpm | 54,8 (4 d) | `▁▇█▄` |
| Sueño | 7,4 (7 d) | 7,0 (7 d) | ≈ −0,4 h | 6,6 (4 d) | `██▄▁` |
| Puntuación de sueño | 74 (7 d) | 77 (7 d) | ≈ +3 | 79 (4 d) | `▇▁▅█` |
| Sesiones | 10 | 12 | +2 | 11 |  |
| Días con actividad | 4 | 5 | +1 | 4 |  |
| sRPE total | 2115 | 2377 | +262 (+12 %) | 1363 | `█▅▆▁` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Tu margen: los próximos 7 días

| Día | Turno | Recuperación prevista | Margen | Motivo |
|---|---|---|---|---|
| jue 24/12 | libre | — | 🔵 Suave | ya has entrenado; si haces algo más, suave |
| vie 25/12 | M | 76 (45–91) | 🟡 Con control | turno de mañana (08–15): si entrenas, por la tarde y con control |
| sáb 26/12 | MT | 76 (45–91) | 🛌 Descanso | turno MT: día de descanso |
| dom 27/12 | TN | 81 (50–96) | 🟡 Con control | TN por la tarde: si entrenas, por la mañana y con control |
| lun 28/12 | tras TN | 50 (19–65), flojo probable | 🔵 Suave | primero duerme; ese día manda el color |
| mar 29/12 | libre | 77 (47–92) | 🟡 Con control | antebrazo izquierdo con dolor: aprieta solo donde no moleste |
| mié 30/12 | libre | 68 (38–83), irregular | 🟡 Con control | antebrazo izquierdo con dolor: aprieta solo donde no moleste |

La clase la pone el box; esto solo dice cuánto apretar en ella. Con control: el día después de una sesión a RPE ≥ 8, con 3 días duros en 7, tras una serie dura de piernas o con una zona que duela. Se recalcula en cada informe y la decisión del día manda sobre él.

La previsión falla 13,0 puntos de media; tu media fallaría 17,3 y «mañana como hoy», 19,6 (47 días comprobados). El rango acertó el 85 % de las veces. La víspera avisó de 6 días flojos y acertó 3; se le escaparon 4. Orientativa: sale de tus turnos y de cómo has recuperado antes; no cambia la decisión de cada día.

### Reglas para los próximos 7 días

1. **Hoy:** respeta la decisión del día (Entrenar con control, RPE máx. 7).
2. **Días duros seguidos:** si ayer fue a RPE ≥ 8, hoy controla la carga y el ritmo, venga lo que venga en la pizarra.
3. **Sueño:** suma 30–45 min cada noche en lugar de una sola noche larga; antes de un turno de noche, siesta corta.
4. **Registro:** el mismo día, el RPE de cada sesión, la encuesta de sensaciones y si algo te ha dolido en el entreno.
5. **Reevaluación:** dentro de 7 días compara tu HRV media y tu FC en reposo con la referencia de 28 días.

_Los puntos 2 y 3 son criterios generales de entrenamiento y descanso, no una prescripción personalizada._

## Conclusión

Datos suficientes para evaluar la recuperación de hoy: la decisión es **🟡 Entrenar con control**. No es un diagnóstico médico. Que el informe esté publicado no prueba que se haya leído una notificación.

---

Traza: informe de tarde · ciclo 2026-12-24-0830-post-sleep · generado 24/12/2026 12:00 Europe/Madrid · certificado READY · sync_run_id 51547931128.
