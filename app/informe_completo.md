# Garmin Recovery · Informe de tarde

Sábado, 2 de enero de 2027 · 16:50 · `GR-2027-01-02-1650-f5f952`

```cards
Decisión|Has amanecido en tu normal|solo informa|green
Recuperación oficial|88/100|confianza high|green
HRV|73 ms|+33 % vs mediana|green
Sueño|10 h 13 min|puntuación 90|unavailable
FC en reposo|50 lpm|mediana 55|unavailable
Carga 7 días|13 sesiones|sRPE 2464|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2027-01-02-1645 validado; 4 de 4 procesos finalizados correctamente.
- 🟢 **Recuperación:** 88/100 (oficial, confianza high). Híbrido: 49/100. **Has amanecido en tu normal** (el color solo informa).
- 🌙 **Sueño:** 10 h 13 min, puntuación 90/100.
- ❤️ **Principal alerta:** HRV 73 ms, 32,7 % por encima de tu mediana de 28 días.
- 🏋️ **Qué hacer:** El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2027-01-02-1645 |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 16:50:34 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. No se han incorporado mediciones posteriores al ciclo.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2027-01-02 | 🟢 al día |
| Intervals.icu · actividades | 2027-01-02 | 🟢 descarga correcta (2027-01-02) |
| Garmin · FC diurna y nocturna | 2027-01-02 | 🟢 al día |
| Garmin · estrés | 2027-01-02 | 🟢 al día |
| Garmin · Body Battery | 2027-01-02 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2027-01-02 | 🟢 al día |
| Garmin · sueño | 2027-01-02 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 73 ms | 55 ms | 28 |
| FC en reposo | 50 lpm | 55 lpm | 28 |
| FC nocturna | 55,6 lpm | 61,9 lpm | 28 |
| Duración del sueño | 10 h 13 min | 7 h 19 min | 28 |
| Puntuación de sueño | 90 | 80 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 33 % por encima de su mediana; la FC en reposo está 5 lpm por debajo.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🟢 88/100 | oficial |
| Híbrido Garmin + local | 🔴 49/100 | informativo |
| Modelo experimental | 🟢 72/100 | experimental (limita) |
| Modelo de compatibilidad | 🟢 100/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 17/100 | contexto |
| Tiempo de recuperación Garmin | 50,3 h | contexto |
| Índice personal experimental | 87/100 | provisional |

_Divergencia entre modelos:_ El híbrido (Garmin + local) marca rojo; es solo informativo y no cambia la zona.

**Qué ha cambiado frente a tu última noche comparable (31/12)**

Modelo experimental: 78 → 72 (green → green). Cambios notables frente a tu última noche comparable (31/12):

- HRV: 67 → 73 ms (favorable)
- FC en reposo: 55 → 50 lpm (favorable)
- FC nocturna: 59,3 → 55,6 lpm (favorable)
- Sueño: 8,4 → 10,2 h (favorable)
- Estrés medio: 28 → 11 (favorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental (el híbrido es solo informativo); un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 1 de enero de 2027, 23:09 → 2 de enero de 2027, 09:36.

| Dato | Valor |
|---|---|
| Duración efectiva | 10 h 13 min |
| Puntuación | 90/100 |
| Sueño profundo | 49 min |
| Sueño REM | 2 h 27 min |

El REM representa un 24 % y el sueño profundo un 8 % del episodio.

![Sueño por noche frente a tu necesidad](charts/sleep.svg)

![Sueño por fases](charts/sleep_stages.svg)

**Necesidad y deuda de sueño**

| Componente | Horas |
|---|---|
| Base configurada | 7,5 |
| Recargo por carga de ayer | +0,0 |
| Recargo por deuda de las últimas 3 noches | +0,8 |
| Siesta de hoy | −0,0 |
| **Necesidad estimada esta noche** | **8,3 h** |
| Deuda de las últimas 3 noches (siestas descontadas) | 1,6 h |
| Deuda de 7 noches (siestas descontadas) | 5,2 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (1,6 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 87,4 lpm | 55,6 lpm |
| 3 días | 76,3 lpm | 62,1 lpm |
| 7 días | 76,6 lpm | 61,1 lpm |
| 28 días | 75,7 lpm | 61,5 lpm |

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

- Estrés medio: 11, máximo 73.
- Body Battery: último valor 75/100, medido a las 12:57 (hace 3 h 54 min: no es una medición nueva).
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 25,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 58 | 31 | 52,0 / 61,1 ms | **-9,1 ms** |
| Día anterior con turno de noche (TN) | 16 | 17 | 48,0 / 65,8 ms | **-17,8 ms** |
| Noche anterior de menos de 6,5 h | 27 | 62 | 55,8 / 54,9 ms | +0,9 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (54,0 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 25 | -0,3 ms |
| 🟡 Amarillo | 25 | +1,7 ms |
| 🔴 Rojo | 27 | +2,9 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 2 ene. Descansos confirmados por ti: 1 en 7 días y 8 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 13 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 13 |
| Días con actividad | 6 |
| RPE medio | 7,20 |
| Sesiones de RPE ≥ 8 | 3 |
| Minutos grabados (Garmin) | 465,6 min |
| sRPE por duración registrada | 2464 |
| TRIMP | 355,4 |
| Carga de actividades (Intervals) | 217 |
| Volumen externo mínimo verificado | 19.325 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 46 sesiones, RPE medio 7,28, TRIMP 1196,9 y 1484,3 minutos grabados.

### sRPE diario registrado

```
27 dic ██████████    475
28 dic ████████      381
29 dic █████         258
30 dic ████████████  590
31 dic ███           172
1 ene  —             descanso
2 ene  ████████████  589
```

El 30 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,59 · strain 3920 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

- **2 ene — Fuerza - sentadilla trasera 2x170 kg, sentadilla péndulo, extensión de cuádriceps, curl f…** · RPE 7 · volumen de barra cuantificado 7420 kg · FC media 110 / máx. 152 lpm · TRIMP 50
  Sentadilla trasera: 20 air squats, 15x20 (barra vacía), 10x40, 10x60, 10x80, 8x100, 4x120, 2x130, 3x140, 2x150, 2x160, 2x170 y 2x10x120 kg (7.420 kg); RPE 8,5 en la de 170, con 1,5 repeticiones en reserva, quizá 2. Sentadilla péndulo: 8x50, 8x60, 8x70, 8x80 kg (2.080 kg). Extensión de cuádriceps unilateral: 15x30, 15x35, 15x40 kg con cada pierna (3.150 kg). Curl femoral tumbado: 12x67, 3x8x74 kg (2.580 kg). Curl fem…
- **31 dic — WOD tríos AMRAP 21' - burpee / sit-up / DB snatch / cal remo** · RPE 7,5 · FC media 146 / máx. 179 lpm · TRIMP 34
  Tríos, AMRAP (pizarra 22'; duró 21): 10 burpees los tres + 20 sit-ups de dos en dos sincronizados + 30 DB snatch de dos en dos sincronizados con 22,5 kg + 40 cal de remo de uno en uno (Rx). Resultado del trío: 5 rondas + 30 reps (10 burpees y 20 sit-ups). Su parte: 60 burpees, 90 sit-ups, 100 DB snatch (2.250 kg) y 60 cal de remo. RPE 7,5. No le frenó nada: iba bien. Sin dolor. Garmin 22,9 min (FC media 146, máx. 17…
- **31 dic — Calentamiento - previo al WOD de tríos** · FC media 100 / máx. 139 lpm · TRIMP 6
  Calentamiento antes del WOD. Sin RPE: calentamiento no puntuado. Garmin 16,0 min (FC media 100, máx. 139).
- **30 dic — Halterofilia - 3-position squat snatch 5x1 + squat snatch 5x3 + RM squat snatch 85 kg** · RPE 8 · volumen de barra cuantificado 2163 kg · FC media 121 / máx. 152 lpm · TRIMP 41
  3-position squat snatch cada 1'30", un complejo por serie: aproximación con barra vacía (2 series) y 30 kg; efectivas 40, 45, 45, 50 y 55 kg (705 kg). Squat snatch 5x3 cada 2' (10" entre reps): 60, 65, 68, 70 y 73 kg (1.008 kg). RM en 6': 75, 80 y 85 kg; 3 fallos con 88 kg (1.º, codo derecho al bloquear; 2.º, se fue hacia delante; 3.º, codo izquierdo). Squat snatch más pesado registrado: 85 kg (antes 76), RPE 8,5. R…
- **30 dic — WOD EMOM 8' - thruster / bar muscle-up** · RPE 7 · FC media 129 / máx. 168 lpm · TRIMP 21 · ⚠️ RPE bajo para tu FC: la FC fue alta para el esfuerzo que marcaste
  EMOM 8' (4 rondas de 2 min): M1 thrusters a 40 kg, 12-10-10-10 (42; pizarra 15-10); M2 bar muscle-ups, 3-3-3-1 (10; pizarra 8-6) y 8 butterfly pull-ups en la 4.ª ronda. Escalado en los bar muscle-ups. RPE 7. Le frenó la técnica: falló bar muscle-ups; de respiración, bien. Sin dolor. Tramo 6:30-14:30 de la actividad de Garmin, sacado de la FC (FC media 152, máx. 165).
- **30 dic — Calentamiento - WOD**
  Calentamiento del WOD. Sin RPE: calentamiento no puntuado. Tramo 0:00-6:30 de la actividad de Garmin (6,5 min).
- **30 dic — Fuerza - remo con mancuerna / goblet reverse lunge (EMOM 8')** · RPE 6 · FC media 127 / máx. 156 lpm · TRIMP 14
  EMOM 8', 4 series de cada: remo con mancuerna de 32,5 kg, 8 por brazo (2.080 kg), y 16 reverse lunges alternas (8 por pierna) con 20 kg en cada mano, 40 kg en total (2.560 kg); cuentan como progresión del goblet, porque no había una mancuerna más pesada. Volumen 4.640 kg. RPE 6. Sin dolor. Garmin 15,9 min (FC media 127, máx. 156).
- **29 dic — Aeróbico - BikeErg suave 35 min** · RPE 5 · FC media 129 / máx. 150 lpm · TRIMP 34
  BikeErg suave después del WOD: 35:32 y 16.266 m, media de 2:11,1 cada 1.000 m, ventilador a 7. Podía hablar sin problema. RPE 5. Sin dolor. Garmin 35,6 min (FC media 129, máx. 150).
- **29 dic — WOD 4 Rounds For Time - DB snatch / toes to bar / goblet squat** · RPE 8 · FC media 147 / máx. 175 lpm · TRIMP 15
  4 RFT (TC 11'): 21 DB snatch + 15 toes to bar + 9 goblet squats, con una mancuerna de 22,5 kg (Rx). Terminado en 9:23. Totales: 84 DB snatch (1.890 kg), 60 toes to bar, 36 goblet squats (810 kg). RPE 8. Le frenó la respiración. Sin dolor. Garmin 10,0 min (FC media 147, máx. 175).
  Para comparar: parecido el 18 dic (AMRAP, RPE 7, 4 rondas · 162 reps en total). Orientativo.
- **29 dic — Técnica - rope climb (+ calentamiento del WOD)** · FC media 112 / máx. 165 lpm · TRIMP 21
  Técnica de rope climb, unas 12 subidas en 5 minutos, y calentamiento del WOD. Sin RPE: técnica no puntuada. Sin dolor. Garmin 36,5 min (FC media 112, máx. 165).
- **28 dic — Técnica - bar muscle-up** · FC media 124 / máx. 154 lpm · TRIMP 41
  Calentamiento, ejercicios específicos y bar muscle-up: 3x1, 2x2, 4x5, 1x4 y 1x2 (33 en total), cada serie sin soltarse. 5 seguidos: nuevo máximo (antes 4). Sin RPE: técnica no puntuada. Sin dolor. Garmin 50,8 min.
- **28 dic — WOD AMRAP 10' - peso muerto / wall ball / burpee over the bar** · RPE 9 · FC media 144 / máx. 178 lpm · TRIMP 15 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  AMRAP 10': 10 peso muerto a 100 kg + 20 wall balls de 9 kg + 10 burpees over the bar (Rx). Resultado: 4 rondas + 9 pesos muertos = 169 repeticiones. Totales: 49 peso muerto (4.900 kg), 80 wall balls (720 kg), 40 burpees. RPE 9. Le frenó la respiración. Sin dolor. Garmin 10,5 min (FC media 144, máx. 178).
  Para comparar: parecido el 14 dic (6 RFT, RPE 8,5, completado · 66 reps en total); parecido el 9 dic (EMOM 24' (6 rondas de 4'), RPE 8, completado · 416 reps en total); parecido el 30 nov (EMOM, RPE 8, 99 reps en total). Orientativo.
- **28 dic — Halterofilia - complex clean pull + hang power clean + power clean 4x1, power clean 4x1 h…** · RPE 7,5 · volumen de barra cuantificado 2192 kg · FC media 109 / máx. 152 lpm · TRIMP 20 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  Calentamiento + complex 4x1 cada 1'15", un complejo por serie: aproximación con barra vacía (2 series), 40, 50, 60 y 70 kg; efectivas 75, 82, 87 y 90 kg (1.002 kg). Power clean 4x1, EMOM 4': 95, 100, 105 y 110 kg (410 kg), muy fáciles, con al menos 7 kg de margen según el atleta. Power clean más pesado registrado: 110 kg (antes 105). RPE 7,5 la sesión y el single de 110. Sin dolor. Garmin 38,2 min.
- **27 dic — Fuerza - sentadilla trasera 3x3x150 kg, sentadilla péndulo, extensión de cuádriceps, curl…** · RPE 7 · volumen de barra cuantificado 7550 kg · FC media 114 / máx. 147 lpm · TRIMP 42
  Sentadilla trasera: 15 air squats, 15x20 (barra vacía), 12x40, 12x60, 10x80, 8x100, 8x120, 6x130, 4x140, 3x3x150 y 10x80 kg (7.550 kg), RPE 7 con 3 repeticiones en reserva. Sentadilla péndulo: 8x50, 8x60, 8x70, 5x80 kg (1.840 kg). Extensión de cuádriceps unilateral: 15x25, 15x30, 15x35 kg con cada pierna (2.700 kg). Curl femoral tumbado: 12x67, 3x8x74 kg (2.580 kg). Volumen 14.670 kg. RPE 7 toda la sesión. Sin dolor…

RPE frente a FC: se marcan las sesiones cuyo esfuerzo relativo, ln(sRPE / carga de FC) frente a tu historial del mismo tipo, se aleja ±1,5 desviaciones robustas. Es descriptivo y no cambia la decisión del día.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Pecho (aislamiento) | — | — | 1 · 4 | — |
| Core | 1 · 4 | — | 2 · 8 | — |
| Bisagra de cadera | — | — | 1 · 9 | 6.870 |
| Tirón horizontal | 1 · 4 | — | 2 · 7 | — |
| Empuje horizontal | — | — | 3 · 15 | 3.160 |
| Flexión de rodilla | 3 · 11 | — | 7 · 25 | — |
| Halterofilia | 4 · 18 | 4.115 | 13 · 56 | 15.408 |
| Otros | 2 · 6 | — | 8 · 28 | — |
| Unilateral de pierna | 1 · 4 | — | 2 · 7 | — |
| Sentadilla | 4 · 31 | 14.970 | 11 · 69 | 32.489 |
| Tríceps (aislamiento) | — | — | 1 · 4 | — |
| Tirón vertical | — | — | 1 · 3 | — |
| Empuje vertical | — | — | 6 · 22 | 2.875 |

Solo series declaradas; «+» indica bloques sin número de series. El volumen en kg cuenta únicamente barra con carga total y volumen completo; no se suma entre equipos. Un patrón sin registros no demuestra que no se entrenara.

**Progresión por ejercicio (barra)**

| Ejercicio | Semana | Mejor serie | 1RM mínimo | Sesiones |
|---|---|---|---|---|
| 3 position squat snatch | 2026-S51 | 58 kg × 3 | 63,8 kg | 1 |
| 3-position squat snatch | 2026-S47 | 48 kg × 3 | 52,8 kg | 1 |
| 3-position squat snatch | 2026-S49 | 58 kg × 3 | 63,8 kg | 1 |
| 3-position squat snatch | 2026-S53 | 55 kg × 3 | 60,5 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S50 | 90 kg × 3 | 99 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S51 | 105 kg × 3 | 115,5 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S52 | 95 kg × 3 | 104,5 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S53 | 90 kg × 3 | 99 kg | 1 |
| front squat | 2026-S48 | 125 kg × 3 | 137,5 kg | 1 |
| front squat | 2026-S49 | 130 kg × 3 | 143 kg | 1 |
| front squat | 2026-S51 | 135 kg × 2 | 144 kg | 1 |
| peso muerto | 2026-S46 | 180 kg × 3 | 198 kg | 1 |
| peso muerto | 2026-S51 | 170 kg × 4 | 192,7 kg | 1 |
| power clean | 2026-S48 | 90 kg × 3 | 99 kg | 1 |
| power clean | 2026-S50 | 100 kg × 2 | 106,7 kg | 1 |
| power clean | 2026-S52 | 100 kg × 2 | 106,7 kg | 1 |
| power clean | 2026-S53 | 110 kg × 1 | 110 kg | 1 |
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
| sentadilla con safety bar | 2026-S48 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla con safety bar | 2026-S50 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla trasera | 2026-S49 | 160 kg × 3 | 176 kg | 1 |
| sentadilla trasera | 2026-S50 | 140 kg × 4 | 158,7 kg | 1 |
| sentadilla trasera | 2026-S52 | 150 kg × 3 | 165 kg | 1 |
| sentadilla trasera | 2026-S53 | 170 kg × 2 | 181,3 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |
| squat snatch | 2026-S51 | 66 kg × 3 | 72,6 kg | 1 |
| squat snatch | 2026-S53 | 73 kg × 3 | 80,3 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo -3,3 kg entre 2026-S49 y 2026-S53; clean pull + hang power clean + power clean: 1RM mínimo -5,5 kg entre 2026-S52 y 2026-S53; front squat: 1RM mínimo +1 kg entre 2026-S49 y 2026-S51; peso muerto: 1RM mínimo -5,3 kg entre 2026-S46 y 2026-S51; power clean: 1RM mínimo +3,3 kg entre 2026-S52 y 2026-S53; power snatch: 1RM mínimo +3 kg entre 2026-S50 y 2026-S52; press banca: 1RM mínimo 0 kg entre 2026-S49 y 2026-S51; push press: 1RM mínimo -11,7 kg entre 2026-S50 y 2026-S52; sentadilla con safety bar: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; sentadilla trasera: 1RM mínimo +16,3 kg entre 2026-S52 y 2026-S53; squat snatch: 1RM mínimo +7,7 kg entre 2026-S51 y 2026-S53.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre, mañana libre.
- Señales favorables: duración del sueño igual o superior a tu referencia; HRV en rango respecto a tu historial.
- Señales adversas: Training Readiness de Garmin bajo (17/100).

### Recomendaciones

1. **Has amanecido en tu normal** — El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.
2. **Piernas.** Sentadilla trasera a RPE 8,5 el 02/01: si la pizarra trae piernas pesadas, baja la carga hasta el 03/01 (margen orientativo de 24 h, sin validar). Tren superior, técnica y bici suave, normal.
3. Adapta la pizarra parte por parte con «Cómo adaptar la pizarra» del informe del ciclo (`app/informe.md`).

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Sueño | Media de 7 noches: 8,1 h (necesidad configurada 7,5 h); 1 de 7 noches más de media hora por debajo; deuda acumulada 5,2 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Adelanta la hora de acostarte 30–45 min esta semana, sobre todo antes de un turno. |
| 2 | Distribución de la intensidad | 13 de 36 sesiones con RPE registrado fueron de RPE ≥ 8 (36 %); 7 veces hubo dos días duros seguidos. | Las clases las programa el box: si ayer fue a RPE 8 o más, hoy controla la carga y el ritmo (RPE 7 como mucho). |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 54,1 ms frente a tu base de 54 ms (+0 %); tu rango normal es 49,3–59,1 ms. Es la misma media (logarítmica) que usa la puntuación. Estable respecto a tu referencia.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 54,6 lpm frente a 55,0 de referencia (-0,4 lpm). En línea con tu referencia.
- ⚠️ **Sueño.** Media de 7 noches: 8,1 h (necesidad configurada 7,5 h); 1 de 7 noches más de media hora por debajo; deuda acumulada 5,2 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:18) con una variación típica de ±49 min en 14 noches; 2 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 13 de 36 sesiones con RPE registrado fueron de RPE ≥ 8 (36 %); 7 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 55 ms tras sesión de RPE ≥ 8 (n=12) frente a 49 ms tras las demás (n=6); diferencia +6 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ✅ **Registro.** Sensaciones registradas en 14 de los últimos 14 días (encuesta: 14; Intervals: 0). Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.
- ✅ **Fatiga acumulada.** Sin señales. Se señala si en 3 de los últimos 5 días la HRV está por debajo de 50 ms, la FC en reposo por encima de 58 lpm o la decisión en ámbar/rojo fuera de los días post-TN, o si aparecen molestias nuevas (moderadas o más en una zona que no se había marcado en las 2 semanas previas).
- ✅ **Equilibrio de patrones.** Repeticiones en 28 días, fuerza + WOD: tirón 1026, empuje 1430, pierna 1695, bisagra 596, olímpicos con barra 258; sesiones aeróbicas de 20 min o más en 7 días: 1. Equilibrio en repeticiones de fuerza (series registradas, sin la barra vacía) más las de los WOD. Olímpicos: solo con barra; snatch y clean con mancuerna o kettlebell cuentan como tirón; los que mezclan dos patrones (clean + shoulder to overhead, thruster) cuentan en los dos; los burpees, como empuje. Carrera, remo, bici y comba no entran.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 07/12 | 10 | 4 | 2115 |
| 14/12 | 12 | 5 | 2377 |
| 21/12 | 12 | 5 | 1838 |
| 28/12 | 12 | 5 | 1990 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 21/12) frente a la anterior (lunes 14/12). La semana en curso (6 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 14/12 | Sem. 21/12 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 56 (7 d) | 63 (7 d) | ✅ +7 ms (+12 %) | 55 (6 d) | `▁▃█▃` |
| FC en reposo | 56,0 (7 d) | 54,3 (7 d) | ≈ −1,7 lpm | 54,7 (6 d) | `▆█▁▃` |
| Sueño | 7,0 (7 d) | 6,8 (7 d) | ≈ −0,2 h | 7,6 (6 d) | `▇▃▁█` |
| Puntuación de sueño | 77 (7 d) | 81 (7 d) | ≈ +4 | 75 (6 d) | `▁▄█▂` |
| Sesiones | 12 | 12 | ±0 | 12 |  |
| Días con actividad | 5 | 5 | ±0 | 5 |  |
| sRPE total | 2377 | 1838 | −539 (−23 %) | 1990 | `▅█▁▃` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Tu margen: los próximos 7 días

| Día | Turno | Recuperación prevista | Margen | Motivo |
|---|---|---|---|---|
| sáb 02/01 | libre | — | 🔵 Suave | ya has entrenado; si haces algo más, suave · si tocan piernas pesadas, baja la carga hasta el 03/01 |
| dom 03/01 | libre | 77 (45–91) | 🟡 Con control | ya llevas 3 días duros en 7 días |
| lun 04/01 | libre | 77 (45–91) | 🟢 Puedes apretar | día libre, sin nada que lo limite |
| mar 05/01 | MT | 78 (46–92) | 🛌 Descanso | turno MT: día de descanso |
| mié 06/01 | TN | 83 (51–97) | 🟡 Con control | TN por la tarde: si entrenas, por la mañana y con control |
| jue 07/01 | tras TN | 52 (21–67), flojo probable | 🔵 Suave | primero duerme; decide según cómo te notes |
| vie 08/01 | libre | 80 (48–94) | 🟢 Puedes apretar | día libre, sin nada que lo limite |

La clase la pone el box; esto solo dice cuánto apretar en ella. Con control: el día después de una sesión a RPE ≥ 8, con 3 días duros en 7, tras una serie dura de piernas o con una zona que duela. Se recalcula en cada informe y la decisión del día manda sobre él.

La previsión falla 13,1 puntos de media; tu media fallaría 17,1 y «mañana como hoy», 19,0 (56 días comprobados). El rango acertó el 85 % de las veces. La víspera avisó de 7 días flojos y acertó 3; se le escaparon 5. Orientativa: sale de tus turnos y de cómo has recuperado antes; no cambia la decisión de cada día.

### Reglas para los próximos 7 días

1. **Hoy:** Has amanecido en tu normal. El color solo informa; si algo duele, para.
2. **Días duros seguidos:** si ayer fue a RPE ≥ 8, hoy controla la carga y el ritmo, venga lo que venga en la pizarra.
3. **Sueño:** suma 30–45 min cada noche en lugar de una sola noche larga; antes de un turno de noche, siesta corta.
4. **Registro:** el mismo día, el RPE de cada sesión, la encuesta de sensaciones y si algo te ha dolido en el entreno.
5. **Reevaluación:** dentro de 7 días compara tu HRV media y tu FC en reposo con la referencia de 28 días.

_Los puntos 2 y 3 son criterios generales de entrenamiento y descanso, no una prescripción personalizada._

## Conclusión

Datos suficientes para evaluar la recuperación de hoy: la decisión es **🟢 Has amanecido en tu normal**. No es un diagnóstico médico. Que el informe esté publicado no prueba que se haya leído una notificación.

---

Traza: informe de tarde · ciclo 2027-01-02-1645 · generado 02/01/2027 16:50 Europe/Madrid · certificado READY · sync_run_id 53320034616.
