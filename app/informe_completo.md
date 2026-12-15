# Garmin Recovery · Informe de tarde

Martes, 15 de diciembre de 2026 · 16:50 · `GR-2026-12-15-1650-f483c5`

```cards
Decisión|Listo para entrenar|RPE máx. 9|green
Recuperación oficial|83/100|confianza high|green
HRV|64 ms|+15 % vs mediana|green
Sueño|7 h 54 min|puntuación 84|unavailable
FC en reposo|57 lpm|mediana 54|unavailable
Carga 7 días|13 sesiones|sRPE 3266|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-15-1645 validado; 4 de 4 procesos finalizados correctamente.
- 🟢 **Recuperación:** 83/100 (oficial, confianza high). Híbrido: 91/100. **Decisión: Listo para entrenar**, RPE máx. 9.
- 🌙 **Sueño:** 7 h 54 min, puntuación 84/100.
- ❤️ **Principal alerta:** HRV 64 ms, 15,3 % por encima de tu mediana de 28 días.
- 🏋️ **Qué hacer:** Entrena según lo planificado. Intensidad alta permitida si el calentamiento responde bien.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-15-1645 |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 16:50:55 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. No se han incorporado mediciones posteriores al ciclo.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-15 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-15 | 🟢 descarga correcta (2026-12-15) |
| Garmin · FC diurna y nocturna | 2026-12-15 | 🟢 al día |
| Garmin · estrés | 2026-12-15 | 🟢 al día |
| Garmin · Body Battery | 2026-12-15 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-15 | 🟢 al día |
| Garmin · sueño | 2026-12-15 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 64 ms | 56 ms | 28 |
| FC en reposo | 57 lpm | 54 lpm | 28 |
| FC nocturna | 60,2 lpm | 60,9 lpm | 28 |
| Duración del sueño | 7 h 54 min | 7 h 16 min | 28 |
| Puntuación de sueño | 84 | 78 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 15 % por encima de su mediana; la FC en reposo está 3 lpm por encima.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🟢 83/100 | oficial |
| Híbrido Garmin + local | 🟢 91/100 | salvaguarda |
| Modelo experimental | 🟢 76/100 | sombra |
| Modelo de compatibilidad | 🟢 90/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 93/100 | contexto |
| Tiempo de recuperación Garmin | 0,0 h | contexto |
| Índice personal experimental | 72/100 | provisional |

**Qué ha cambiado desde ayer**

Modelo experimental: 77 → 76 (green → green). Cambios notables frente a ayer:

- HRV: 71 → 64 ms (desfavorable)
- FC en reposo: 54 → 57 lpm (desfavorable)
- FC nocturna: 57,1 → 60,2 lpm (desfavorable)
- Sueño: 7,0 → 7,9 h (favorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental, que el híbrido puede bajar un nivel; un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 15 de diciembre de 2026, 00:23 → 15 de diciembre de 2026, 08:17.

| Dato | Valor |
|---|---|
| Duración efectiva | 7 h 54 min |
| Puntuación | 84/100 |
| Sueño profundo | 30 min |
| Sueño REM | 1 h 13 min |

El REM representa un 15 % y el sueño profundo un 6 % del episodio.

![Sueño por noche frente a tu necesidad](charts/sleep.svg)

![Sueño por fases](charts/sleep_stages.svg)

**Necesidad y deuda de sueño**

| Componente | Horas |
|---|---|
| Base configurada | 7,5 |
| Recargo por carga de ayer | +0,5 |
| Recargo por deuda de las últimas 3 noches | +0,2 |
| Siesta de hoy | −0,0 |
| **Necesidad estimada esta noche** | **8,2 h** |
| Deuda de las últimas 3 noches (siestas descontadas) | 0,5 h |
| Deuda de 7 noches (siestas descontadas) | 1,9 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (0,5 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 83,7 lpm | 60,2 lpm |
| 3 días | 75,0 lpm | 60,2 lpm |
| 7 días | 76,8 lpm | 61,2 lpm |
| 28 días | 76,5 lpm | 60,6 lpm |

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

- Estrés medio: 21, máximo 83.
- Body Battery: último valor 57/100, medido a las 13:33 (hace 3 h 18 min: no es una medición nueva).
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 29,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 45 | 36 | 51,8 / 58,9 ms | **-7,1 ms** |
| Día anterior con turno de noche (TN) | 14 | 14 | 48,8 / 65,3 ms | **-16,5 ms** |
| Noche anterior de menos de 6,5 h | 24 | 56 | 54,8 / 54,9 ms | -0,1 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (55,0 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 15 | -2,1 ms |
| 🟡 Amarillo | 19 | -0,8 ms |
| 🔴 Rojo | 25 | +1,7 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 15 dic. Descansos confirmados por ti: 2 en 7 días y 8 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 13 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 13 |
| Días con actividad | 5 |
| RPE medio | 7,67 |
| Sesiones de RPE ≥ 8 | 5 |
| Minutos grabados (Garmin) | 448,5 min |
| sRPE por duración registrada | 3266 |
| TRIMP | 338,0 |
| Carga de actividades (Intervals) | 203 |
| Volumen externo mínimo verificado | 23.922 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 48 sesiones, RPE medio 7,28, TRIMP 1370,7 y 1571,7 minutos grabados.

### sRPE diario registrado

```
9 dic  ████████████  934
10 dic ███           223
11 dic —             descanso
12 dic —             descanso
13 dic ████████      624
14 dic ███████████   866
15 dic ████████      619
```

El 9 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,19 · strain 3892 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

- **15 dic — Halterofilia - 3 position squat snatch 5x1 + squat snatch 3x3** · RPE 7 · volumen de barra cuantificado 1353 kg · FC media 119 / máx. 152 lpm · TRIMP 25
  Calentamiento de halterofilia. 3 position squat snatch cada 1:15: calentamiento 20, 30, 40; efectivas 45, 50, 53, 56, 58 kg (786 kg). Squat snatch cada 1:30, 3 reps (≥10" entre reps): 60, 63, 66 kg (567 kg). RPE 7. Garmin 36,4 min.
- **15 dic — WOD AMRAP 12' - chest to bar / DB hang clean / handstand push-ups** · RPE 8 · FC media 133 / máx. 178 lpm · TRIMP 14 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  AMRAP 12': 10 chest to bar + 30 DB hang clean (una mancuerna de 22,5 kg) + 10 HSPU (Rx). Resultado: 4 rondas + 44 reps. Totales: 50 C2B, 150 hang clean (3.375 kg), 44 HSPU. RPE 8. Garmin 13,4 min (FC media 133, máx. 178).
  Para comparar: parecido el 4 dic (5 RFT, RPE 9, 126 reps en total); parecido el 20 nov (AMRAP, RPE 7, 4 rondas + 15 reps · 111 reps en total). Orientativo.
- **15 dic — Fuerza - calentamiento + EMOM 8' shoulder press + push press DB / toes to bar + plancha** · RPE 7,5 · FC media 113 / máx. 157 lpm · TRIMP 20
  Calentamiento + EMOM 8' (4 rondas): min 1 5 shoulder press + 5 push press con dos mancuernas de 22,5 kg; min 2 6 toes to bar + 20" plancha. Totales: 20 press, 20 push press (1.800 kg), 24 toes to bar, 80" de plancha. RPE 7,5. Garmin 34,3 min.
- **14 dic — Fuerza - pecho: press inclinado con mancuernas, press banca, aperturas, superinclinado is…** · RPE 6 · volumen de barra cuantificado 3160 kg · FC media 94 / máx. 155 lpm · TRIMP 27 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  Press inclinado con mancuernas: 20x16, 20x21, 15x26, 12x31, 2x8x34,5 kg por mancuerna (4.108 kg). Press banca: 15x40, 12x60, 8x70, 2x8x80 kg (3.160 kg). Aperturas en máquina sentado: 2x10x45, 2x10x50 kg (1.900 kg). Press superinclinado isolateral: 12x20, 10x25, 2x8x30 kg por lado (1.940 kg). Extensión de tríceps en máquina sentado: 12x46, 10x53, 2x8x60 kg (2.042 kg). Volumen 13.150 kg. RPE 6. Garmin 85,6 min.
- **14 dic — WOD 6 RFT (TC 12') - 200 m carrera / peso muerto 100 kg / burpee over the bar** · RPE 8,5 · FC media 138 / máx. 190 lpm · TRIMP 12 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  6 rondas por tiempo (TC 12'): 200 m carrera + 5 peso muerto 100 kg + 6 burpees sobre la barra. Completado en 8:42 (Rx). Totales: 1.200 m, 30 pesos muertos (3.000 kg), 36 burpees. RPE 8,5. Garmin 10,1 min (FC media 138, máx. 190).
  Para comparar: parecido el 30 nov (EMOM, RPE 8, 99 reps en total); parecido el 3 nov (AMRAP, RPE 8,5, 5 rondas · 150 reps en total); parecido el 31 oct (AMRAP, RPE 8, 2 rondas). Orientativo.
- **14 dic — Halterofilia - calentamiento + complex clean pull + hang power clean + power clean 6x1 ca…** · RPE 9 · volumen de barra cuantificado 1665 kg · FC media 123 / máx. 169 lpm · TRIMP 24
  Calentamiento + complex 6x1 cada 1'15": calentamiento con barra vacía (20), 40, 60, 70, 75 kg; efectivas 80, 85, 90, 95, 100, 105 kg (1.665 kg). Complex completo con 105 kg. RPE 9. Garmin 29,7 min.
- **13 dic — Fuerza - pierna: sentadilla safety bar, péndulo, extensión de cuádriceps, curl femoral tu…** · RPE 7,5 · volumen de barra cuantificado 8689 kg · FC media 121 / máx. 157 lpm · TRIMP 64
  Calentamiento: extensión de cuádriceps bilateral 4x12x15 kg, sentadilla isométrica en pared 3x45". Sentadilla con safety bar (barra 23 kg): 20x23, 15x43, 12x63, 12x83, 12x103, 8x123, 8x133, 6x143, 3x3x150, 10x80 kg (9.149 kg); 2 reps en reserva, quizá 3 forzando. Péndulo: 12x40, 12x50, 8x60, 8x65. Extensión de cuádriceps unilateral 15x30, 15x35 (+45" isométrica en pared), 12x40 kg con cada pierna. Curl femoral tumba…
- **10 dic — WOD 7 RFT (TC 12') - wall walk / DB hang clean + S2OH / DB goblet lunges** · RPE 9 · FC media 153 / máx. 178 lpm · TRIMP 4 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  7 rondas por tiempo (TC 12'): 3 wall walks + 12 DB hang clean + S2OH (6+6) + 12 DB goblet lunges, mancuerna 22,5 kg. Completado en 11:45. Totales: 21 wall walks, 84 hang clean + S2OH, 84 lunges (3.780 kg). RPE 9. WOD NO GRABADO: la actividad de Garmin son 2,4 min de recuperación iniciados al acabar (FC media 153, máx. 178); FC media del WOD estimada en 150-160 ppm.
- **10 dic — Fuerza - calentamiento + EMOM 8' shoulder press + push press DB / toes to bar** · RPE 7 · FC media 129 / máx. 154 lpm · TRIMP 16
  Calentamiento + EMOM 8' (4 rondas): min 1 3 press estricto + 7 push press con dos mancuernas de 22,5 kg; min 2 10 toes to bar. Totales: 12 press, 28 push press (1.800 kg), 40 toes to bar. RPE 7. Garmin 16,8 min.
- **9 dic — Fuerza - pierna: sentadilla trasera, péndulo, extensión de cuádriceps, curl femoral de pie** · RPE 7 · volumen de barra cuantificado 6380 kg · FC media 119 / máx. 150 lpm · TRIMP 35
  Sentadilla trasera: 20x20 (barra vacía), 15x40, 12x60, 12x80, 10x100, 8x120, 6x130, 4x140, 10x80 kg (6.780 kg); 3-4 reps en reserva. Péndulo: 12x40, 2x8x60. Extensión de cuádriceps unilateral 20x25, 15x30, 15x35 kg con cada pierna. Curl femoral de pie 10x45, 2x10x50 kg con cada pierna. RPE 7. Garmin 49,4 min.
- **9 dic — Halterofilia - complex clean pull + hang power clean + power clean 3x1, power clean 3x3,…** · RPE 7,5 · volumen de barra cuantificado 2675 kg · FC media 123 / máx. 162 lpm · TRIMP 41
  Complex 3x1 cada 1'30": calentamiento 40, 50, 60, 70; efectivas 80, 85, 90 kg (765 kg). Power clean 3x3: 90, 95, 2x100 + 1x105 kg (860 kg). Nuevo máximo de power clean: 105 kg. Push press 3x5: calentamiento 3x40, 3x50, 3x60; efectivas 5x65, 5x70, 5x75 kg (1.050 kg). RPE 7,5. Garmin 50,8 min.
- **9 dic — WOD EMOM 24' - wall ball / swing americano / burpee-DU** · RPE 8 · FC media 155 / máx. 185 lpm · TRIMP 47
  EMOM 24' (6 rondas): 20 wall balls 9 kg + 20 swing americano 24 kg + máx. burpees sin salto / máx. DU alternando + 1' descanso. Burpees 17, 15, 14 (46); DU 50, 40, 40 (130). Totales: 120 wall balls (1.080 kg), 120 swings (2.880 kg). RPE 8. Garmin 25,9 min.
- **9 dic — Calentamiento - WOD** · FC media 124 / máx. 167 lpm · TRIMP 9
  Calentamiento del WOD. Sin RPE: sesión no puntuada por decisión del atleta. Garmin 10,6 min.

RPE frente a FC: se marcan las sesiones cuyo esfuerzo relativo, ln(sRPE / carga de FC) frente a tu historial del mismo tipo, se aleja ±1,5 desviaciones robustas. Es descriptivo y no cambia la decisión del día.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | — | — | 2 · 7 | — |
| Pecho (aislamiento) | 1 · 4 | — | 2 · 8 | — |
| Core | 1 · 4 | — | 2 · 8 | — |
| Tirón horizontal | — | — | 3 · 13 | — |
| Empuje horizontal | 3 · 15 | 3.160 | 8 · 36 | 11.480 |
| Flexión de rodilla | 3 · 10 | — | 9 · 32 | — |
| Halterofilia | 5 · 21 | 4.643 | 14 · 64 | 12.984 |
| Otros | 5 · 18 | — | 10 · 34 | — |
| Sentadilla | 5 · 29 | 15.069 | 16 · 88 | 40.300 |
| Tríceps (aislamiento) | 1 · 4 | — | 1 · 4 | — |
| Tirón vertical | — | — | 3 · 16 | — |
| Empuje vertical | 5 · 19 | 1.050 | 8 · 30 | 2.165 |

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
| hang power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| peso muerto | 2026-S46 | 180 kg × 3 | 198 kg | 1 |
| power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| power clean | 2026-S48 | 90 kg × 3 | 99 kg | 1 |
| power clean | 2026-S50 | 100 kg × 2 | 106,7 kg | 1 |
| power snatch | 2026-S46 | 60 kg × 5 | 70 kg | 1 |
| power snatch | 2026-S48 | 60 kg × 5 | 70 kg | 1 |
| power snatch | 2026-S50 | 70 kg × 1 | 70 kg | 1 |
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
| squat snatch | 2026-S44 | 75 kg × 1 | 75 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |
| squat snatch | 2026-S51 | 66 kg × 3 | 72,6 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo +11 kg entre 2026-S47 y 2026-S49; clean pull + hang power clean + power clean: 1RM mínimo +16,5 kg entre 2026-S50 y 2026-S51; front squat: 1RM mínimo +5,5 kg entre 2026-S48 y 2026-S49; power clean: 1RM mínimo +7,7 kg entre 2026-S48 y 2026-S50; power snatch: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; press banca: 1RM mínimo 0 kg entre 2026-S49 y 2026-S51; push press: 1RM mínimo -3,5 kg entre 2026-S48 y 2026-S50; sentadilla con safety bar: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; sentadilla trasera: 1RM mínimo -17,3 kg entre 2026-S49 y 2026-S50; split jerk: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat clean: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat snatch: 1RM mínimo -5,3 kg entre 2026-S49 y 2026-S51.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre, mañana MT (08–22).
- Señales favorables: duración del sueño igual o superior a tu referencia; HRV en rango respecto a tu historial.

### Recomendaciones

1. **Listo para entrenar** — Entrena según lo planificado. Intensidad alta permitida si el calentamiento responde bien.
2. Ajusta la sesión de hoy con las reglas por tipo del informe del ciclo (`app/informe.md`).
3. Registra sensaciones y fatiga percibida en Intervals: ayudan a contextualizar la recuperación tras varios entrenamientos exigentes.

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Distribución de la intensidad | 13 de 40 sesiones con RPE registrado fueron de RPE ≥ 8 (32 %); 5 veces hubo dos días duros seguidos. | Intercala sesiones de RPE 5–6 entre las duras y deja ≥ 48 h entre dos esfuerzos máximos. |
| 2 | Registro de sensaciones | Sensaciones (fatiga, agujetas, estrés, ánimo, motivación) registradas en 0 de los últimos 14 días. | Apunta cada mañana en Intervals 1–5 de fatiga, agujetas y ánimo (20 segundos). |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 58,4 ms frente a tu base de 53 ms (+10 %); tu rango normal es 47,2–59,5 ms. Es la misma media (logarítmica) que usa la puntuación. Tendencia por encima de tu referencia: buena señal de recuperación.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 55,6 lpm frente a 54,0 de referencia (+1,6 lpm). En línea con tu referencia.
- ✅ **Sueño.** Media de 7 noches: 7,9 h (necesidad configurada 7,5 h); 1 de 7 noches más de media hora por debajo; deuda acumulada 1,9 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:32) con una variación típica de ±33 min en 14 noches; 2 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 13 de 40 sesiones con RPE registrado fueron de RPE ≥ 8 (32 %); 5 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 59 ms tras sesión de RPE ≥ 8 (n=10) frente a 54 ms tras las demás (n=8); diferencia +6 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ⚠️ **Registro de sensaciones.** Sensaciones (fatiga, agujetas, estrés, ánimo, motivación) registradas en 0 de los últimos 14 días. Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 23/11 | 11 | 5 | 2228 |
| 30/11 | 14 | 5 | 2721 |
| 07/12 | 10 | 4 | 2115 |
| 14/12 | 6 | 2 | 1485 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 07/12) frente a la anterior (lunes 30/11). La semana en curso (2 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 30/11 | Sem. 07/12 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 55 (7 d) | 52 (7 d) | ⚠️ −3 ms (−6 %) | 68 (2 d) | `▆▂▁█` |
| FC en reposo | 53,9 (7 d) | 55,6 (7 d) | ≈ +1,7 lpm | 55,5 (2 d) | `▁▄██` |
| Sueño | 7,4 (7 d) | 7,4 (7 d) | ≈ +0,0 h | 7,5 (2 d) | `▁███` |
| Puntuación de sueño | 78 (7 d) | 74 (7 d) | ≈ −4 | 86 (2 d) | `▁▄▁█` |
| Sesiones | 14 | 10 | −4 | 6 |  |
| Días con actividad | 5 | 4 | −1 | 2 |  |
| sRPE total | 2721 | 2115 | −606 (−22 %) | 1485 | `▅█▅▁` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Plan orientativo de 7 días

| Día | Turno | Sesión sugerida | Motivo |
|---|---|---|---|
| mar 15/12 | libre | 🟢 Suave / movilidad | ya has entrenado hoy |
| mié 16/12 | MT | 🟢 Suave / movilidad | turno largo: movilidad o descanso |
| jue 17/12 | TN | 🟡 Moderada | TN por la tarde: si entrenas, por la mañana y moderado |
| vie 18/12 | tras TN | 🛌 Descanso | día posterior a una TN: prioriza dormir |
| sáb 19/12 | libre | 🔥 Exigente | día libre con margen para una sesión exigente |
| dom 20/12 | MT | 🟢 Suave / movilidad | turno largo: movilidad o descanso |
| lun 21/12 | TN | 🟡 Moderada | TN por la tarde: si entrenas, por la mañana y moderado |

Plan orientativo por reglas (máx. 3 sesiones con RPE ≥ 8 por semana, separadas ≥ 48 h, solo en días libres). Los días libres en los que tu recuperación media tras la TN es baja quedan en moderado. Se recalcula en cada informe y la decisión del día manda sobre él.

### Reglas para los próximos 7 días

1. **Hoy:** respeta la decisión del día (Listo para entrenar, RPE máx. 9).
2. **Esfuerzos máximos:** como mucho 2–3 sesiones de RPE ≥ 8 en la semana y separadas ≥ 48 h.
3. **Sueño:** suma 30–45 min cada noche en lugar de una sola noche larga; antes de un turno de noche, siesta corta.
4. **Registro:** fatiga, agujetas y ánimo cada mañana en Intervals; RPE de cada sesión el mismo día.
5. **Reevaluación:** dentro de 7 días compara tu HRV media y tu FC en reposo con la referencia de 28 días.

_Los puntos 2 y 3 son criterios generales de entrenamiento y descanso, no una prescripción personalizada._

## Conclusión

Datos suficientes para evaluar la recuperación de hoy: la decisión es **🟢 Listo para entrenar**. No es un diagnóstico médico. Que el informe esté publicado no prueba que se haya leído una notificación.

---

Traza: informe de tarde · ciclo 2026-12-15-1645 · generado 15/12/2026 16:50 Europe/Madrid · certificado READY · sync_run_id 49580936095.
