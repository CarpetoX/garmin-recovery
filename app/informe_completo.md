# Garmin Recovery · Informe de tarde

Miércoles, 30 de diciembre de 2026 · 14:35 · `GR-2026-12-30-1435-00a2d9`

```cards
Decisión|Has amanecido en tu normal|solo informa|green
Recuperación oficial|85/100|confianza high|green
HRV|54 ms|-2 % vs mediana|green
Sueño|8 h 00 min|puntuación 87|unavailable
FC en reposo|57 lpm|mediana 55|unavailable
Carga 7 días|12 sesiones|sRPE 1954|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-30-0830-post-sleep validado; 4 de 4 procesos finalizados correctamente.
- 🟢 **Recuperación:** 85/100 (oficial, confianza high). Híbrido: 59/100. **Has amanecido en tu normal** (el color solo informa).
- 🌙 **Sueño:** 8 h 00 min, puntuación 87/100.
- ❤️ **Principal alerta:** HRV 54 ms, 1,8 % por debajo de tu mediana de 28 días.
- 🏋️ **Qué hacer:** El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-30-0830-post-sleep |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 09:08:29 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. Incluye datos de un Sync posterior al ciclo (14:34), sin certificado de franja propio: sesiones, FC diurna y Body Battery pueden ser más recientes que el certificado.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-30 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-30 | 🟢 descarga correcta (2026-12-30) |
| Garmin · FC diurna y nocturna | 2026-12-30 | 🟢 al día |
| Garmin · estrés | 2026-12-30 | 🟢 al día |
| Garmin · Body Battery | 2026-12-30 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-30 | 🟢 al día |
| Garmin · sueño | 2026-12-30 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 54 ms | 55 ms | 28 |
| FC en reposo | 57 lpm | 55 lpm | 28 |
| FC nocturna | 61,9 lpm | 62,0 lpm | 28 |
| Duración del sueño | 8 h 00 min | 7 h 19 min | 28 |
| Puntuación de sueño | 87 | 80 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 2 % por debajo de su mediana; la FC en reposo está 2 lpm por encima.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🟢 85/100 | oficial |
| Híbrido Garmin + local | 🟡 59/100 | informativo |
| Modelo experimental | 🟢 72/100 | experimental (limita) |
| Modelo de compatibilidad | 🟢 75/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 36/100 | contexto |
| Tiempo de recuperación Garmin | 51,5 h | contexto |
| Índice personal experimental | 47/100 | provisional |

_Divergencia entre modelos:_ El híbrido (Garmin + local) marca ámbar; es solo informativo y no cambia la zona.

**Qué ha cambiado desde ayer**

Modelo experimental: 74 → 72 (green → green). Cambios notables frente a ayer:

- HRV: 60 → 54 ms (desfavorable)
- FC en reposo: 54 → 57 lpm (desfavorable)
- Sueño: 9,1 → 8,0 h (desfavorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental (el híbrido es solo informativo); un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 30 de diciembre de 2026, 00:18 → 30 de diciembre de 2026, 08:34.

| Dato | Valor |
|---|---|
| Duración efectiva | 8 h 00 min |
| Puntuación | 87/100 |
| Sueño profundo | 58 min |
| Sueño REM | 2 h 00 min |

El REM representa un 25 % y el sueño profundo un 12 % del episodio.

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
| Deuda de las últimas 3 noches (siestas descontadas) | 3,6 h |
| Deuda de 7 noches (siestas descontadas) | 5,8 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (3,6 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 90,9 lpm | 61,9 lpm |
| 3 días | 76,0 lpm | 61,2 lpm |
| 7 días | 74,2 lpm | 60,3 lpm |
| 28 días | 75,9 lpm | 61,7 lpm |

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

- Estrés medio: 26, máximo 86.
- Body Battery: último valor 50/100, medido a las 13:21.
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 24,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 56 | 33 | 52,3 / 60,9 ms | **-8,6 ms** |
| Día anterior con turno de noche (TN) | 17 | 18 | 48,7 / 65,8 ms | **-17,1 ms** |
| Noche anterior de menos de 6,5 h | 26 | 63 | 55,2 / 55,6 ms | -0,5 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (54,0 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 23 | +0,5 ms |
| 🟡 Amarillo | 25 | +1,7 ms |
| 🔴 Rojo | 26 | +2,3 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 30 dic. Descansos confirmados por ti: 2 en 7 días y 7 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 12 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 12 |
| Días con actividad | 5 |
| RPE medio | 7,28 |
| Sesiones de RPE ≥ 8 | 4 |
| Minutos grabados (Garmin) | 385,3 min |
| sRPE por duración registrada | 1954 |
| TRIMP | 330,0 |
| Carga de actividades (Intervals) | 201 |
| Volumen externo mínimo verificado | 11.905 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 50 sesiones, RPE medio 7,30, TRIMP 1300,6 y 1602,4 minutos grabados.

### sRPE diario registrado

```
24 dic █████         250
25 dic —             descanso
26 dic —             descanso
27 dic ██████████    475
28 dic ████████      381
29 dic █████         258
30 dic ████████████  590
```

El 30 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,24 · strain 2430 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

- **30 dic — Halterofilia - 3-position squat snatch 5x1 + squat snatch 5x3 + RM squat snatch 85 kg** · RPE 8 · volumen de barra cuantificado 2163 kg · FC media 121 / máx. 152 lpm · TRIMP 40
  3-position squat snatch cada 1'30", un complejo por serie: aproximación con barra vacía (2 series) y 30 kg; efectivas 40, 45, 45, 50 y 55 kg (705 kg). Squat snatch 5x3 cada 2' (10" entre reps): 60, 65, 68, 70 y 73 kg (1.008 kg). RM en 6': 75, 80 y 85 kg; 3 fallos con 88 kg. Squat snatch más pesado registrado: 85 kg (antes 76), RPE 8,5. RPE 8 la sesión, salvo el RM. No cuenta como test. Sin dolor. Garmin 54,9 min.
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
- **24 dic — WOD parejas AMRAP 30' - DB thruster / cal SkiErg / burpee to plate / lunge / goblet squat…** · RPE 8 · FC media 157 / máx. 176 lpm · TRIMP 60
  Parejas, AMRAP 30' a repartir por series: 70 DB thruster a una mano + 60 cal SkiErg + 50 burpees to plate + 40 reverse lunges + 20 goblet squats + 30 sit-ups, con una mancuerna de 22,5 kg. Resultado de la pareja: 2 rondas + 70 thrusters + 60 cal + 33 burpees. Su parte: 100 thrusters (los dos brazos por igual), 115 cal, 50 burpees, 50 lunges, 20 goblet squats y 30 sit-ups (2.700 kg). RPE 8. Le frenó la respiración. D…
- **24 dic — Calentamiento - previo al WOD por parejas** · FC media 114 / máx. 142 lpm · TRIMP 7
  Calentamiento general antes del WOD. Sin RPE: sesión no puntuada por decisión del atleta. Garmin 11,5 min.

RPE frente a FC: se marcan las sesiones cuyo esfuerzo relativo, ln(sRPE / carga de FC) frente a tu historial del mismo tipo, se aleja ±1,5 desviaciones robustas. Es descriptivo y no cambia la decisión del día.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | — | — | 1 · 4 | — |
| Pecho (aislamiento) | — | — | 2 · 8 | — |
| Core | — | — | 1 · 4 | — |
| Bisagra de cadera | — | — | 1 · 9 | 6.870 |
| Tirón horizontal | 1 · 4 | — | 2 · 7 | — |
| Empuje horizontal | — | — | 6 · 28 | 8.640 |
| Flexión de rodilla | 1 · 4 | — | 8 · 29 | — |
| Halterofilia | 4 · 18 | 4.115 | 13 · 56 | 15.408 |
| Otros | 1 · 3 | — | 9 · 32 | — |
| Unilateral de pierna | 1 · 4 | — | 2 · 7 | — |
| Sentadilla | 2 · 15 | 7.550 | 13 · 75 | 36.234 |
| Tríceps (aislamiento) | — | — | 1 · 4 | — |
| Tirón vertical | — | — | 1 · 3 | — |
| Empuje vertical | — | — | 8 · 30 | 2.875 |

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
| sentadilla con safety bar | 2026-S45 | 133 kg × 8 | 168,5 kg | 1 |
| sentadilla con safety bar | 2026-S48 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla con safety bar | 2026-S50 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla trasera | 2026-S48 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S49 | 160 kg × 3 | 176 kg | 1 |
| sentadilla trasera | 2026-S50 | 140 kg × 4 | 158,7 kg | 1 |
| sentadilla trasera | 2026-S52 | 150 kg × 3 | 165 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |
| squat snatch | 2026-S51 | 66 kg × 3 | 72,6 kg | 1 |
| squat snatch | 2026-S53 | 73 kg × 3 | 80,3 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo -3,3 kg entre 2026-S49 y 2026-S53; clean pull + hang power clean + power clean: 1RM mínimo -5,5 kg entre 2026-S52 y 2026-S53; front squat: 1RM mínimo +1 kg entre 2026-S49 y 2026-S51; peso muerto: 1RM mínimo -5,3 kg entre 2026-S46 y 2026-S51; power clean: 1RM mínimo +3,3 kg entre 2026-S52 y 2026-S53; power snatch: 1RM mínimo +3 kg entre 2026-S50 y 2026-S52; press banca: 1RM mínimo 0 kg entre 2026-S49 y 2026-S51; push press: 1RM mínimo -11,7 kg entre 2026-S50 y 2026-S52; sentadilla con safety bar: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; sentadilla trasera: 1RM mínimo +6,3 kg entre 2026-S50 y 2026-S52; squat snatch: 1RM mínimo +7,7 kg entre 2026-S51 y 2026-S53.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre, mañana libre.
- Señales favorables: duración del sueño igual o superior a tu referencia.
- Señales adversas: Training Readiness de Garmin bajo (36/100).

### Recomendaciones

1. **Has amanecido en tu normal** — El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.
2. **Piernas.** Squat snatch a RPE 8,5 el 30/12: si la pizarra trae piernas pesadas, baja la carga hasta el 31/12 (margen orientativo de 24 h, sin validar). Tren superior, técnica y bici suave, normal.
3. Adapta la pizarra parte por parte con «Cómo adaptar la pizarra» del informe del ciclo (`app/informe.md`).

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Sueño | Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 2 de 7 noches más de media hora por debajo; deuda acumulada 5,8 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Adelanta la hora de acostarte 30–45 min esta semana, sobre todo antes de un turno. |
| 2 | Distribución de la intensidad | 16 de 40 sesiones con RPE registrado fueron de RPE ≥ 8 (40 %); 8 veces hubo dos días duros seguidos. | Las clases las programa el box: si ayer fue a RPE 8 o más, hoy controla la carga y el ritmo (RPE 7 como mucho). |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 60,3 ms frente a tu base de 54 ms (+13 %); tu rango normal es 48,2–59,4 ms. Es la misma media (logarítmica) que usa la puntuación. Tendencia por encima de tu referencia: buena señal de recuperación.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 54,9 lpm frente a 55,0 de referencia (-0,1 lpm). En línea con tu referencia.
- ⚠️ **Sueño.** Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 2 de 7 noches más de media hora por debajo; deuda acumulada 5,8 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:28) con una variación típica de ±43 min en 14 noches; 3 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 16 de 40 sesiones con RPE registrado fueron de RPE ≥ 8 (40 %); 8 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 54 ms tras sesión de RPE ≥ 8 (n=13) frente a 54 ms tras las demás (n=6); diferencia +0 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ✅ **Registro.** Sensaciones registradas en 14 de los últimos 14 días (encuesta: 14; Intervals: 0). Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.
- ✅ **Fatiga acumulada.** Sin señales. Se señala si en 3 de los últimos 5 días la HRV está por debajo de 50 ms, la FC en reposo por encima de 58 lpm o la decisión en ámbar/rojo fuera de los días post-TN, o si aparecen molestias nuevas (moderadas o más en una zona que no se había marcado en las 2 semanas previas).
- ✅ **Equilibrio de patrones.** Repeticiones en 28 días, fuerza + WOD: tirón 1027, empuje 1677, pierna 1734, bisagra 660, olímpicos con barra 343; sesiones aeróbicas de 20 min o más en 7 días: 1. Equilibrio en repeticiones de fuerza (series registradas, sin la barra vacía) más las de los WOD. Olímpicos: solo con barra; snatch y clean con mancuerna o kettlebell cuentan como tirón; los que mezclan dos patrones (clean + shoulder to overhead, thruster) cuentan en los dos; los burpees, como empuje. Carrera, remo, bici y comba no entran.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 07/12 | 10 | 4 | 2115 |
| 14/12 | 12 | 5 | 2377 |
| 21/12 | 12 | 5 | 1838 |
| 28/12 | 9 | 3 | 1229 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 21/12) frente a la anterior (lunes 14/12). La semana en curso (3 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 14/12 | Sem. 21/12 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 56 (7 d) | 63 (7 d) | ✅ +7 ms (+12 %) | 56 (3 d) | `▁▃█▃` |
| FC en reposo | 56,0 (7 d) | 54,3 (7 d) | ≈ −1,7 lpm | 55,7 (3 d) | `▆█▁▇` |
| Sueño | 7,0 (7 d) | 6,8 (7 d) | ≈ −0,2 h | 7,0 (3 d) | `█▃▁▃` |
| Puntuación de sueño | 77 (7 d) | 81 (7 d) | ≈ +4 | 76 (3 d) | `▁▄█▄` |
| Sesiones | 12 | 12 | ±0 | 9 |  |
| Días con actividad | 5 | 5 | ±0 | 3 |  |
| sRPE total | 2377 | 1838 | −539 (−23 %) | 1229 | `▆█▅▁` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Tu margen: los próximos 7 días

| Día | Turno | Recuperación prevista | Margen | Motivo |
|---|---|---|---|---|
| mié 30/12 | libre | — | 🔵 Suave | ya has entrenado; si haces algo más, suave · si tocan piernas pesadas, baja la carga hasta el 31/12 |
| jue 31/12 | libre | 80 (49–95) | 🟡 Con control | el 30/12 fue duro (RPE 8): controla el ritmo |
| vie 01/01 | libre | 80 (49–95) | 🟡 Con control | ya llevas 3 días duros en 7 días |
| sáb 02/01 | libre | 80 (49–95) | 🟡 Con control | ya llevas 3 días duros en 7 días |
| dom 03/01 | libre | 80 (49–95) | 🟡 Con control | ya llevas 3 días duros en 7 días |
| lun 04/01 | libre | 80 (49–95) | 🟢 Puedes apretar | día libre, sin nada que lo limite |
| mar 05/01 | MT | 80 (48–95) | 🛌 Descanso | turno MT: día de descanso |

La clase la pone el box; esto solo dice cuánto apretar en ella. Con control: el día después de una sesión a RPE ≥ 8, con 3 días duros en 7, tras una serie dura de piernas o con una zona que duela. Se recalcula en cada informe y la decisión del día manda sobre él.

La previsión falla 12,7 puntos de media; tu media fallaría 16,8 y «mañana como hoy», 18,9 (53 días comprobados). El rango acertó el 86 % de las veces. La víspera avisó de 7 días flojos y acertó 3; se le escaparon 4. Orientativa: sale de tus turnos y de cómo has recuperado antes; no cambia la decisión de cada día.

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

Traza: informe de tarde · ciclo 2026-12-30-0830-post-sleep · generado 30/12/2026 14:35 Europe/Madrid · certificado READY · sync_run_id 52708732236.
