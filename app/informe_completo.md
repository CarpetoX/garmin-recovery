# Garmin Recovery · Cierre nocturno

Viernes, 18 de diciembre de 2026 · 22:50 · `GR-2026-12-18-2250-72df5f`

```cards
Decisión|Prioriza recuperar|RPE máx. 4|red
Recuperación oficial|14/100|confianza high|red
HRV|36 ms|-35 % vs mediana|red
Sueño|3 h 45 min|puntuación 43|unavailable
FC en reposo|58 lpm|mediana 54|unavailable
Carga 7 días|12 sesiones|sRPE 2649|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-18-2245 validado; 4 de 4 procesos finalizados correctamente.
- 🔴 **Recuperación:** 14/100 (oficial, confianza high). Híbrido: 21/100. **Decisión: Prioriza recuperar**, RPE máx. 4.
- 🌙 **Sueño:** 3 h 45 min, puntuación 43/100.
- ❤️ **Principal alerta:** HRV 36 ms, 35,1 % por debajo de tu mediana de 28 días; FC nocturna 67,5 lpm (6,8 sobre la mediana).
- 🏋️ **Qué hacer:** Movilidad, zona 2 suave (30–40 min) o descanso. Sin cargas máximas ni WOD intensos.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-18-2245 |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 22:50:43 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. No se han incorporado mediciones posteriores al ciclo.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-18 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-18 | 🟢 descarga correcta (2026-12-18) |
| Garmin · FC diurna y nocturna | 2026-12-18 | 🟢 al día |
| Garmin · estrés | 2026-12-18 | 🟢 al día |
| Garmin · Body Battery | 2026-12-18 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-18 | 🟢 al día |
| Garmin · sueño | 2026-12-18 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 36 ms | 56 ms | 28 |
| FC en reposo | 58 lpm | 54 lpm | 28 |
| FC nocturna | 67,5 lpm | 60,7 lpm | 28 |
| Duración del sueño | 3 h 45 min | 7 h 13 min | 28 |
| Puntuación de sueño | 43 | 80 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 35 % por debajo de su mediana; la FC en reposo está 4 lpm por encima.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🔴 14/100 | oficial |
| Híbrido Garmin + local | 🔴 21/100 | salvaguarda |
| Modelo experimental | 🟡 53/100 | sombra |
| Modelo de compatibilidad | 🔴 34/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 1/100 | contexto |
| Tiempo de recuperación Garmin | 56,2 h | contexto |
| Índice personal experimental | 0/100 | provisional |

_Divergencia entre modelos:_ El modelo experimental (ámbar) es más permisivo que la decisión (rojo); se aplica la más conservadora.

**Qué ha cambiado frente a tu último sueño tras turno de noche (08/12)**

Hoy dormiste de día tras el turno de noche: se compara con tu último sueño tras turno, no con la noche anterior. Modelo experimental: 54 → 53 (yellow → yellow). Cambios notables frente a tu último sueño tras turno de noche (08/12):

- HRV: 31 → 36 ms (favorable)
- FC en reposo: 55 → 58 lpm (desfavorable)
- Estrés medio: 30 → 41 (desfavorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental, que el híbrido puede bajar un nivel; un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 18 de diciembre de 2026, 09:06 → 18 de diciembre de 2026, 13:00.

| Dato | Valor |
|---|---|
| Duración efectiva | 3 h 45 min |
| Puntuación | 43/100 |
| Sueño profundo | 1 h 11 min |
| Sueño REM | 10 min |

El REM representa un 4 % y el sueño profundo un 32 % del episodio.

![Sueño por noche frente a tu necesidad](charts/sleep.svg)

![Sueño por fases](charts/sleep_stages.svg)

**Necesidad y deuda de sueño**

| Componente | Horas |
|---|---|
| Base configurada | 7,5 |
| Recargo por carga de ayer | +0,1 |
| Recargo por deuda de las últimas 3 noches | +1,0 |
| Siesta de hoy | −0,0 |
| **Necesidad estimada esta noche** | **8,6 h** |
| Deuda de las últimas 3 noches (siestas descontadas) | 5,3 h |
| Deuda de 7 noches (siestas descontadas) | 6,9 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (5,3 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 76,8 lpm | 67,5 lpm |
| 3 días | 76,6 lpm | 64,0 lpm |
| 7 días | 76,3 lpm | 61,7 lpm |
| 28 días | 75,7 lpm | 60,6 lpm |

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

- Estrés medio: 41, máximo 97.
- Body Battery: último valor 5/100, medido a las 21:51.
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 29,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 47 | 37 | 51,5 / 58,8 ms | **-7,3 ms** |
| Día anterior con turno de noche (TN) | 15 | 15 | 47,9 / 64,5 ms | **-16,6 ms** |
| Noche anterior de menos de 6,5 h | 24 | 59 | 54,8 / 54,6 ms | +0,3 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (54,0 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 17 | -2,1 ms |
| 🟡 Amarillo | 20 | +0,2 ms |
| 🔴 Rojo | 25 | +2,7 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 18 dic. Descansos confirmados por ti: 2 en 7 días y 9 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 12 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 12 |
| Días con actividad | 5 |
| RPE medio | 7,70 |
| Sesiones de RPE ≥ 8 | 4 |
| Minutos grabados (Garmin) | 380,2 min |
| sRPE por duración registrada | 2649 |
| TRIMP | 284,5 |
| Carga de actividades (Intervals) | 171 |
| Volumen externo mínimo verificado | 16.057 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 46 sesiones, RPE medio 7,33, TRIMP 1315,5 y 1491,9 minutos grabados.

### sRPE diario registrado

```
12 dic —             descanso
13 dic █████████     624
14 dic ████████████  866
15 dic █████████     619
16 dic —             descanso
17 dic ██            163
18 dic █████         377
```

El 14 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,12 · strain 2958 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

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
- **15 dic — Halterofilia - 3 position squat snatch 5x1 + squat snatch 3x3** · RPE 7 · volumen de barra cuantificado 1353 kg · FC media 119 / máx. 152 lpm · TRIMP 26
  Calentamiento de halterofilia. 3 position squat snatch cada 1:15: calentamiento 20, 30, 40; efectivas 45, 50, 53, 56, 58 kg (786 kg). Squat snatch cada 1:30, 3 reps (≥10" entre reps): 60, 63, 66 kg (567 kg). RPE 7. Garmin 36,4 min.
- **15 dic — WOD AMRAP 12' - chest to bar / DB hang clean / handstand push-ups** · RPE 8 · FC media 133 / máx. 178 lpm · TRIMP 14 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  AMRAP 12': 10 chest to bar + 30 DB hang clean (una mancuerna de 22,5 kg) + 10 HSPU (Rx). Resultado: 4 rondas + 44 reps. Totales: 50 C2B, 150 hang clean (3.375 kg), 44 HSPU. RPE 8. Garmin 13,4 min (FC media 133, máx. 178).
  Para comparar: parecido el 4 dic (5 RFT, RPE 9, 126 reps en total); parecido el 20 nov (AMRAP, RPE 7, 4 rondas + 15 reps · 111 reps en total). Orientativo.
- **15 dic — Fuerza - calentamiento + EMOM 8' shoulder press + push press DB / toes to bar + plancha** · RPE 7,5 · FC media 113 / máx. 157 lpm · TRIMP 21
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

RPE frente a FC: se marcan las sesiones cuyo esfuerzo relativo, ln(sRPE / carga de FC) frente a tu historial del mismo tipo, se aleja ±1,5 desviaciones robustas. Es descriptivo y no cambia la decisión del día.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | — | — | 2 · 7 | — |
| Pecho (aislamiento) | 1 · 4 | — | 2 · 8 | — |
| Core | 1 · 4 | — | 2 · 8 | — |
| Tirón horizontal | — | — | 2 · 9 | — |
| Empuje horizontal | 3 · 15 | 3.160 | 8 · 36 | 11.480 |
| Flexión de rodilla | 2 · 7 | — | 9 · 32 | — |
| Halterofilia | 3 · 14 | 3.018 | 12 · 54 | 11.484 |
| Otros | 3 · 11 | — | 10 · 34 | — |
| Sentadilla | 4 · 23 | 9.879 | 16 · 89 | 41.490 |
| Tríceps (aislamiento) | 1 · 4 | — | 1 · 4 | — |
| Tirón vertical | — | — | 2 · 8 | — |
| Empuje vertical | 2 · 8 | — | 8 · 30 | 2.165 |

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

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo +11 kg entre 2026-S47 y 2026-S49; clean pull + hang power clean + power clean: 1RM mínimo +16,5 kg entre 2026-S50 y 2026-S51; front squat: 1RM mínimo +1 kg entre 2026-S49 y 2026-S51; power clean: 1RM mínimo +7,7 kg entre 2026-S48 y 2026-S50; power snatch: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; press banca: 1RM mínimo 0 kg entre 2026-S49 y 2026-S51; push press: 1RM mínimo -3,5 kg entre 2026-S48 y 2026-S50; sentadilla con safety bar: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; sentadilla trasera: 1RM mínimo -17,3 kg entre 2026-S49 y 2026-S50; split jerk: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat clean: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat snatch: 1RM mínimo -5,3 kg entre 2026-S49 y 2026-S51.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre tras la noche, mañana libre.
- Señales adversas: HRV baja respecto a tu historial; FC nocturna elevada; Training Readiness de Garmin bajo (1/100); Body Battery bajo (5/100).

### Recomendaciones

1. **Prioriza recuperar** — Movilidad, zona 2 suave (30–40 min) o descanso. Sin cargas máximas ni WOD intensos.
2. Prioriza el próximo sueño y comprueba al despertar si HRV, FC en reposo y puntuación de sueño se acercan a tus referencias.
3. Registra sensaciones y fatiga percibida en Intervals: ayudan a contextualizar la recuperación tras varios entrenamientos exigentes.

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Sueño | Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 3 de 7 noches más de media hora por debajo; deuda acumulada 6,9 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Adelanta la hora de acostarte 30–45 min esta semana, sobre todo antes de un turno. |
| 2 | Distribución de la intensidad | 13 de 38 sesiones con RPE registrado fueron de RPE ≥ 8 (34 %); 5 veces hubo dos días duros seguidos. | Intercala sesiones de RPE 5–6 entre las duras y deja ≥ 48 h entre dos esfuerzos máximos. |
| 3 | Registro de sensaciones | Sensaciones (fatiga, agujetas, estrés, ánimo, motivación) registradas en 0 de los últimos 14 días. | Apunta cada mañana en Intervals 1–5 de fatiga, agujetas y ánimo (20 segundos). |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 54,4 ms frente a tu base de 53 ms (+3 %); tu rango normal es 47,7–58,9 ms. Es la misma media (logarítmica) que usa la puntuación. Estable respecto a tu referencia.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 55,9 lpm frente a 54,0 de referencia (+1,9 lpm). En línea con tu referencia.
- ⚠️ **Sueño.** Media de 7 noches: 7,6 h (necesidad configurada 7,5 h); 3 de 7 noches más de media hora por debajo; deuda acumulada 6,9 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:32) con una variación típica de ±32 min en 14 noches; 2 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 13 de 38 sesiones con RPE registrado fueron de RPE ≥ 8 (34 %); 5 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 57 ms tras sesión de RPE ≥ 8 (n=11) frente a 52 ms tras las demás (n=6); diferencia +5 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ⚠️ **Registro de sensaciones.** Sensaciones (fatiga, agujetas, estrés, ánimo, motivación) registradas en 0 de los últimos 14 días. Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 23/11 | 11 | 5 | 2228 |
| 30/11 | 14 | 5 | 2721 |
| 07/12 | 10 | 4 | 2115 |
| 14/12 | 11 | 4 | 2025 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 07/12) frente a la anterior (lunes 30/11). La semana en curso (5 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 30/11 | Sem. 07/12 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 55 (7 d) | 52 (7 d) | ⚠️ −3 ms (−6 %) | 56 (5 d) | `█▃▁▃` |
| FC en reposo | 53,9 (7 d) | 55,6 (7 d) | ≈ +1,7 lpm | 56,0 (5 d) | `▁▄▇█` |
| Sueño | 7,4 (7 d) | 7,4 (7 d) | ≈ +0,0 h | 6,4 (5 d) | `▄██▁` |
| Puntuación de sueño | 78 (7 d) | 74 (7 d) | ≈ −4 | 74 (5 d) | `▁█▂▃` |
| Sesiones | 14 | 10 | −4 | 11 |  |
| Días con actividad | 5 | 4 | −1 | 4 |  |
| sRPE total | 2721 | 2115 | −606 (−22 %) | 2025 | `▃█▂▁` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Plan orientativo de 7 días

| Día | Turno | Sesión sugerida | Motivo |
|---|---|---|---|
| vie 18/12 | tras TN | 🟢 Suave / movilidad | ya has entrenado hoy |
| sáb 19/12 | libre | 🟡 Moderada | día libre; ya hay 3 sesiones duras en los últimos 7 días |
| dom 20/12 | MT | 🟢 Suave / movilidad | turno largo: movilidad o descanso |
| lun 21/12 | TN | 🟡 Moderada | TN por la tarde: si entrenas, por la mañana y moderado |
| mar 22/12 | tras TN | 🛌 Descanso | día posterior a una TN: prioriza dormir |
| mié 23/12 | libre | 🔥 Exigente | día libre con margen para una sesión exigente |
| jue 24/12 | libre | 🟡 Moderada | día libre; sesión moderada para respetar el espaciado |

Plan orientativo por reglas (máx. 3 sesiones con RPE ≥ 8 por semana, separadas ≥ 48 h, solo en días libres). Los días libres en los que tu recuperación media tras la TN es baja quedan en moderado. Se recalcula en cada informe y la decisión del día manda sobre él.

### Reglas para los próximos 7 días

1. **Hoy:** respeta la decisión del día (Prioriza recuperar, RPE máx. 4).
2. **Esfuerzos máximos:** como mucho 2–3 sesiones de RPE ≥ 8 en la semana y separadas ≥ 48 h.
3. **Sueño:** suma 30–45 min cada noche en lugar de una sola noche larga; antes de un turno de noche, siesta corta.
4. **Registro:** fatiga, agujetas y ánimo cada mañana en Intervals; RPE de cada sesión el mismo día.
5. **Reevaluación:** dentro de 7 días compara tu HRV media y tu FC en reposo con la referencia de 28 días.

_Los puntos 2 y 3 son criterios generales de entrenamiento y descanso, no una prescripción personalizada._

## Conclusión

Datos suficientes para evaluar la recuperación de hoy: la decisión es **🔴 Prioriza recuperar**. No es un diagnóstico médico. Que el informe esté publicado no prueba que se haya leído una notificación.

---

Traza: cierre nocturno · ciclo 2026-12-18-2245 · generado 18/12/2026 22:50 Europe/Madrid · certificado READY · sync_run_id 50395496819.
