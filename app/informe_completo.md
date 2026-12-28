# Garmin Recovery · Informe de tarde

Lunes, 28 de diciembre de 2026 · 20:07 · `GR-2026-12-28-2007-4d91f9`

```cards
Decisión|Has amanecido algo por debajo de tu normal|solo informa|yellow
Recuperación oficial|60/100|confianza high|yellow
HRV|54 ms|-3 % vs mediana|green
Sueño|3 h 55 min|puntuación 57|unavailable
FC en reposo|56 lpm|mediana 55|unavailable
Carga 7 días|11 sesiones|sRPE 1857|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-28-1645 validado; 4 de 4 procesos finalizados correctamente.
- 🟡 **Recuperación:** 60/100 (oficial, confianza high). Híbrido: 45/100. **Has amanecido algo por debajo de tu normal** (el color solo informa).
- 🌙 **Sueño:** 3 h 55 min, puntuación 57/100.
- ❤️ **Principal alerta:** HRV 54 ms, 2,7 % por debajo de tu mediana de 28 días.
- 🏋️ **Qué hacer:** El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-28-1645 |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 16:50:35 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. Incluye datos de un Sync posterior al ciclo (20:07), sin certificado de franja propio: sesiones, FC diurna y Body Battery pueden ser más recientes que el certificado.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-28 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-28 | 🟢 descarga correcta (2026-12-28) |
| Garmin · FC diurna y nocturna | 2026-12-28 | 🟢 al día |
| Garmin · estrés | 2026-12-28 | 🟢 al día |
| Garmin · Body Battery | 2026-12-28 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-28 | 🟢 al día |
| Garmin · sueño | 2026-12-28 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 54 ms | 56 ms | 28 |
| FC en reposo | 56 lpm | 55 lpm | 28 |
| FC nocturna | 63,2 lpm | 61,4 lpm | 28 |
| Duración del sueño | 3 h 55 min | 7 h 23 min | 28 |
| Puntuación de sueño | 57 | 80 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 3 % por debajo de su mediana; la FC en reposo está 1 lpm por encima.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🟡 60/100 | oficial |
| Híbrido Garmin + local | 🔴 45/100 | informativo |
| Modelo experimental | 🟡 63/100 | experimental (limita) |
| Modelo de compatibilidad | 🔴 40/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 53/100 | contexto |
| Tiempo de recuperación Garmin | 0,7 h | contexto |
| Índice personal experimental | 31/100 | provisional |

_Divergencia entre modelos:_ El híbrido (Garmin + local) marca rojo; es solo informativo y no cambia la zona.

**Qué ha cambiado frente a tu último sueño tras turno de noche (22/12)**

Hoy dormiste de día tras el turno de noche: se compara con tu último sueño tras turno, no con la noche anterior. Modelo experimental: 64 → 63 (yellow → yellow). Cambios notables frente a tu último sueño tras turno de noche (22/12):

- FC en reposo: 53 → 56 lpm (desfavorable)
- FC nocturna: 60,1 → 63,2 lpm (desfavorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental (el híbrido es solo informativo); un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 28 de diciembre de 2026, 07:53 → 28 de diciembre de 2026, 11:49.

| Dato | Valor |
|---|---|
| Duración efectiva | 3 h 55 min |
| Puntuación | 57/100 |
| Sueño profundo | 1 h 09 min |
| Sueño REM | 37 min |

El REM representa un 16 % y el sueño profundo un 29 % del episodio.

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
| Deuda de las últimas 3 noches (siestas descontadas) | 3,6 h |
| Deuda de 7 noches (siestas descontadas) | 9,6 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (3,6 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 76,5 lpm | 63,2 lpm |
| 3 días | 73,9 lpm | 59,0 lpm |
| 7 días | 74,5 lpm | 60,6 lpm |
| 28 días | 76,3 lpm | 61,6 lpm |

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

- Estrés medio: 32, máximo 86.
- Body Battery: último valor 17/100, medido a las 19:33.
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 24,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 54 | 35 | 52,1 / 59,7 ms | **-7,6 ms** |
| Día anterior con turno de noche (TN) | 17 | 18 | 48,7 / 65,8 ms | **-17,1 ms** |
| Noche anterior de menos de 6,5 h | 26 | 63 | 55,2 / 55,1 ms | +0,1 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (54,5 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 22 | 0,0 ms |
| 🟡 Amarillo | 24 | +1,0 ms |
| 🔴 Rojo | 26 | +1,8 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 28 dic. Descansos confirmados por ti: 2 en 7 días y 8 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 11 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 11 |
| Días con actividad | 5 |
| RPE medio | 7,50 |
| Sesiones de RPE ≥ 8 | 4 |
| Minutos grabados (Garmin) | 354,8 min |
| sRPE por duración registrada | 1856 |
| TRIMP | 302,2 |
| Carga de actividades (Intervals) | 185 |
| Volumen externo mínimo verificado | 13.207 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 47 sesiones, RPE medio 7,35, TRIMP 1262,0 y 1515,5 minutos grabados.

### sRPE diario registrado

```
22 dic ████████      318
23 dic ███████████   433
24 dic ██████        250
25 dic —             descanso
26 dic —             descanso
27 dic ████████████  475
28 dic ██████████    381
```

El 27 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,36 · strain 2521 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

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
- **23 dic — Halterofilia - complex clean pull + hang power clean + power clean 3x1, power clean 3x3,…** · RPE 6,5 · volumen de barra cuantificado 3465 kg · FC media 117 / máx. 145 lpm · TRIMP 33
  Complex 3x1 cada 1'30", un complejo por serie: aproximación con barra vacía, 40, 60 y 70 kg; efectivas 80, 90 y 95 kg (795 kg). Power clean 3x3 cada 2': 3x95, 2x100 (fallo en la 3.ª) y 3x80 kg, bajando por dolor en el antebrazo izquierdo (725 kg). RPE 7. Push press 3x5 sin forzar: aproximación 3x40, 3x50, 3x60; efectivas 5x60, 5x60 y 5x65 kg (925 kg). RPE 6. RPE de sesión 6,5. Garmin 50,1 min.
- **23 dic — WOD AMRAP 12' - DB hang clean + S2OH / chest to bar / burpee over DB** · RPE 8 · FC media 147 / máx. 175 lpm · TRIMP 20
  AMRAP 12': 14 DB hang clean + S2OH con una mancuerna de 22,5 kg + 12 chest to bar + 10 burpees over DB (Rx). Resultado: 4 rondas + 19 reps (14 clean + S2OH y 5 C2B) = 163 repeticiones. Totales: 70 clean + S2OH (1.575 kg), 53 C2B, 40 burpees. RPE 8. Le frenaron la respiración y el agarre. Garmin 13,4 min (FC media 147, máx. 175).
  Para comparar: parecido el 4 dic (5 RFT, RPE 9, 126 reps en total); parecido el 20 nov (AMRAP, RPE 7, 4 rondas + 15 reps · 111 reps en total); parecido el 15 dic (AMRAP, RPE 8, 4 rondas · 244 reps en total). Orientativo.
- **23 dic — Técnica - kipping y butterfly pull-up (+ calentamiento)** · FC media 108 / máx. 142 lpm · TRIMP 16
  Calentamiento + técnica de pull-up (pizarra: kipping y butterfly). Series y repeticiones no indicadas. Sin RPE: técnica no puntuada. Garmin 32,7 min.
- **22 dic — WOD AMRAP 12' - handstand push-ups / box jump / swing americano** · RPE 8 · FC media 155 / máx. 179 lpm · TRIMP 24
  AMRAP 12': 4 HSPU (con kipping) + 8 box jumps a 60 cm + 16 swing americano con kettlebell de 24 kg (Rx). Resultado: 7 rondas + 2 HSPU. Totales: 30 HSPU, 56 box jumps, 112 swing americano (2.688 kg). RPE 8. Garmin 12,8 min (FC media 155, máx. 179).
- **22 dic — Fuerza - calentamiento + goblet reverse lunge / remo con mancuerna** · RPE 6 · FC media 118 / máx. 154 lpm · TRIMP 26
  Calentamiento + fuerza cada 2'30", 3 series: 20 goblet reverse lunges alternos (10 por pierna) + 10 remos con mancuerna por brazo, con una mancuerna de 32,5 kg (3.900 kg). Previas: 10 lunges (5 por pierna) + 5 remos por brazo con 17,5 y 27,5 kg. RPE 6. Garmin 35,9 min.

RPE frente a FC: se marcan las sesiones cuyo esfuerzo relativo, ln(sRPE / carga de FC) frente a tu historial del mismo tipo, se aleja ±1,5 desviaciones robustas. Es descriptivo y no cambia la decisión del día.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | — | — | 1 · 4 | — |
| Pecho (aislamiento) | — | — | 2 · 8 | — |
| Core | — | — | 1 · 4 | — |
| Bisagra de cadera | — | — | 1 · 9 | 6.870 |
| Tirón horizontal | 1 · 3 | — | 1 · 3 | — |
| Empuje horizontal | — | — | 6 · 28 | 8.640 |
| Flexión de rodilla | 1 · 4 | — | 8 · 29 | — |
| Halterofilia | 4 · 14 | 4.282 | 13 · 57 | 15.765 |
| Otros | 1 · 3 | — | 9 · 32 | — |
| Unilateral de pierna | 1 · 3 | — | 1 · 3 | — |
| Sentadilla | 2 · 15 | 7.550 | 13 · 75 | 36.234 |
| Tríceps (aislamiento) | — | — | 1 · 4 | — |
| Tirón vertical | — | — | 1 · 3 | — |
| Empuje vertical | 1 · 3 | 1.375 | 8 · 30 | 2.875 |

Solo series declaradas; «+» indica bloques sin número de series. El volumen en kg cuenta únicamente barra con carga total y volumen completo; no se suma entre equipos. Un patrón sin registros no demuestra que no se entrenara.

**Progresión por ejercicio (barra)**

| Ejercicio | Semana | Mejor serie | 1RM mínimo | Sesiones |
|---|---|---|---|---|
| 3 position squat snatch | 2026-S51 | 58 kg × 3 | 63,8 kg | 1 |
| 3-position squat snatch | 2026-S47 | 48 kg × 3 | 52,8 kg | 1 |
| 3-position squat snatch | 2026-S49 | 58 kg × 3 | 63,8 kg | 1 |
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
| split jerk | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat clean | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |
| squat snatch | 2026-S51 | 66 kg × 3 | 72,6 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo +11 kg entre 2026-S47 y 2026-S49; clean pull + hang power clean + power clean: 1RM mínimo -5,5 kg entre 2026-S52 y 2026-S53; front squat: 1RM mínimo +1 kg entre 2026-S49 y 2026-S51; peso muerto: 1RM mínimo -5,3 kg entre 2026-S46 y 2026-S51; power clean: 1RM mínimo +3,3 kg entre 2026-S52 y 2026-S53; power snatch: 1RM mínimo +3 kg entre 2026-S50 y 2026-S52; press banca: 1RM mínimo 0 kg entre 2026-S49 y 2026-S51; push press: 1RM mínimo -11,7 kg entre 2026-S50 y 2026-S52; sentadilla con safety bar: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; sentadilla trasera: 1RM mínimo +6,3 kg entre 2026-S50 y 2026-S52; squat snatch: 1RM mínimo -5,3 kg entre 2026-S49 y 2026-S51.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre tras la noche, mañana libre.
- Señales adversas: Body Battery bajo (17/100).

### Recomendaciones

1. **Has amanecido algo por debajo de tu normal** — El color solo informa: entrena según la pizarra y cómo te notes. Si algo duele, para o adapta ese movimiento.
2. Prioriza el próximo sueño y comprueba al despertar si HRV, FC en reposo y puntuación de sueño se acercan a tus referencias.

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Sueño | Media de 7 noches: 7,2 h (necesidad configurada 7,5 h); 3 de 7 noches más de media hora por debajo; deuda acumulada 9,6 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Recupera la deuda poco a poco: 30–45 min más cada noche, no una sola noche larga. |
| 2 | Distribución de la intensidad | 14 de 37 sesiones con RPE registrado fueron de RPE ≥ 8 (38 %); 6 veces hubo dos días duros seguidos. | Las clases las programa el box: si ayer fue a RPE 8 o más, hoy controla la carga y el ritmo (RPE 7 como mucho). |
| 3 | Equilibrio de patrones | Repeticiones en 28 días, fuerza + WOD: tirón 833, empuje 1689, pierna 1592, bisagra 660, olímpicos con barra 340; sesiones aeróbicas de 20 min o más en 7 días: 0. | En 28 días, contando fuerza y WOD: 833 repeticiones de tirón por 1689 de empuje. Si haces trabajo extra por tu cuenta, que sea tirón estricto y sin dolor (remo con apoyo, jalón, chin-up). Ninguna sesión aeróbica de 20 min o más en los últimos 7 días: una de zona 2 (30–40 min de bici, carrera suave o caminar rápido) ayuda a recuperar. |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 59,9 ms frente a tu base de 53 ms (+13 %); tu rango normal es 47,4–59,2 ms. Es la misma media (logarítmica) que usa la puntuación. Tendencia por encima de tu referencia: buena señal de recuperación.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 54,7 lpm frente a 55,0 de referencia (-0,3 lpm). En línea con tu referencia.
- 🔴 **Sueño.** Media de 7 noches: 7,2 h (necesidad configurada 7,5 h); 3 de 7 noches más de media hora por debajo; deuda acumulada 9,6 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:34) con una variación típica de ±50 min en 14 noches; 3 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 14 de 37 sesiones con RPE registrado fueron de RPE ≥ 8 (38 %); 6 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 53 ms tras sesión de RPE ≥ 8 (n=11) frente a 52 ms tras las demás (n=7); diferencia +1 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ✅ **Registro.** Sensaciones registradas en 14 de los últimos 14 días (encuesta: 14; Intervals: 0). Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.
- ✅ **Fatiga acumulada.** Sin señales. Se señala si en 3 de los últimos 5 días la HRV está por debajo de 50 ms, la FC en reposo por encima de 58 lpm o la decisión en ámbar/rojo fuera de los días post-TN, o si aparecen molestias nuevas (moderadas o más en una zona que no se había marcado en las 2 semanas previas).
- ⚠️ **Equilibrio de patrones.** Repeticiones en 28 días, fuerza + WOD: tirón 833, empuje 1689, pierna 1592, bisagra 660, olímpicos con barra 340; sesiones aeróbicas de 20 min o más en 7 días: 0. Equilibrio en repeticiones de fuerza (series registradas, sin la barra vacía) más las de los WOD. Olímpicos: solo con barra; snatch y clean con mancuerna o kettlebell cuentan como tirón; los que mezclan dos patrones (clean + shoulder to overhead, thruster) cuentan en los dos; los burpees, como empuje. Carrera, remo, bici y comba no entran.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 07/12 | 10 | 4 | 2115 |
| 14/12 | 12 | 5 | 2377 |
| 21/12 | 12 | 5 | 1838 |
| 28/12 | 3 | 1 | 381 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 21/12) frente a la anterior (lunes 14/12). La semana en curso (1 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 14/12 | Sem. 21/12 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 56 (7 d) | 63 (7 d) | ✅ +7 ms (+12 %) | 54 (1 d) | `▁▃█▂` |
| FC en reposo | 56,0 (7 d) | 54,3 (7 d) | ≈ −1,7 lpm | 56,0 (1 d) | `▆█▁█` |
| Sueño | 7,0 (7 d) | 6,8 (7 d) | ≈ −0,2 h | 3,9 (1 d) | `█▇▇▁` |
| Puntuación de sueño | 77 (7 d) | 81 (7 d) | ≈ +4 | 57 (1 d) | `▆▇█▁` |
| Sesiones | 12 | 12 | ±0 | 3 |  |
| Días con actividad | 5 | 5 | ±0 | 1 |  |
| sRPE total | 2377 | 1838 | −539 (−23 %) | 381 | `▇█▆▁` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Tu margen: los próximos 7 días

| Día | Turno | Recuperación prevista | Margen | Motivo |
|---|---|---|---|---|
| lun 28/12 | tras TN | — | 🔵 Suave | ya has entrenado; si haces algo más, suave |
| mar 29/12 | libre | 81 (49–94) | 🟡 Con control | el 28/12 fue duro (RPE 9): controla el ritmo |
| mié 30/12 | libre | 72 (40–85), irregular | 🟢 Puedes apretar | día libre, sin nada que lo limite · ese día tu recuperación suele ser irregular: decide por la mañana |
| jue 31/12 | libre | 80 (48–93) | 🟢 Puedes apretar | día libre, sin nada que lo limite |
| vie 01/01 | libre | 80 (48–93) | 🟢 Puedes apretar | día libre, sin nada que lo limite |
| sáb 02/01 | libre | 80 (48–93) | 🟢 Puedes apretar | día libre, sin nada que lo limite |
| dom 03/01 | libre | 80 (48–93) | 🟢 Puedes apretar | día libre, sin nada que lo limite |

La clase la pone el box; esto solo dice cuánto apretar en ella. Con control: el día después de una sesión a RPE ≥ 8, con 3 días duros en 7, tras una serie dura de piernas o con una zona que duela. Se recalcula en cada informe y la decisión del día manda sobre él.

La previsión falla 12,8 puntos de media; tu media fallaría 16,9 y «mañana como hoy», 19,2 (51 días comprobados). El rango acertó el 86 % de las veces. La víspera avisó de 7 días flojos y acertó 3; se le escaparon 4. Orientativa: sale de tus turnos y de cómo has recuperado antes; no cambia la decisión de cada día.

### Reglas para los próximos 7 días

1. **Hoy:** Has amanecido algo por debajo de tu normal. El color solo informa; si algo duele, para.
2. **Días duros seguidos:** si ayer fue a RPE ≥ 8, hoy controla la carga y el ritmo, venga lo que venga en la pizarra.
3. **Sueño:** suma 30–45 min cada noche en lugar de una sola noche larga; antes de un turno de noche, siesta corta.
4. **Registro:** el mismo día, el RPE de cada sesión, la encuesta de sensaciones y si algo te ha dolido en el entreno.
5. **Reevaluación:** dentro de 7 días compara tu HRV media y tu FC en reposo con la referencia de 28 días.

_Los puntos 2 y 3 son criterios generales de entrenamiento y descanso, no una prescripción personalizada._

## Conclusión

Datos suficientes para evaluar la recuperación de hoy: la decisión es **🟡 Has amanecido algo por debajo de tu normal**. No es un diagnóstico médico. Que el informe esté publicado no prueba que se haya leído una notificación.

---

Traza: informe de tarde · ciclo 2026-12-28-1645 · generado 28/12/2026 20:07 Europe/Madrid · certificado READY · sync_run_id 52329872173.
