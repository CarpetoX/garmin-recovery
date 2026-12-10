# Garmin Recovery · Cierre matinal

Jueves, 10 de diciembre de 2026 · 11:44 · `GR-2026-12-10-1144-e80086`

```cards
Decisión|Entrenar con control|RPE máx. 7|yellow
Recuperación oficial|63/100|confianza high|yellow
HRV|49 ms|-14 % vs mediana|red
Sueño|7 h 36 min|puntuación 81|unavailable
FC en reposo|59 lpm|mediana 54|unavailable
Carga 7 días|13 sesiones|sRPE 2898|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-10-0830-post-sleep validado; 4 de 4 procesos finalizados correctamente.
- 🟡 **Recuperación:** 63/100 (oficial, confianza high). Híbrido: 72/100. **Decisión: Entrenar con control**, RPE máx. 7.
- 🌙 **Sueño:** 7 h 36 min, puntuación 81/100.
- ❤️ **Principal alerta:** HRV 49 ms, 14,0 % por debajo de tu mediana de 28 días; FC nocturna 63,9 lpm (3,8 sobre la mediana).
- 🏋️ **Qué hacer:** Mantén técnica y fuerza submáxima; reduce volumen un 20–30 % y evita series al fallo y WOD máximos.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-10-0830-post-sleep |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 08:55:35 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. Incluye datos de un Sync posterior al ciclo (11:43), sin certificado de franja propio: sesiones, FC diurna y Body Battery pueden ser más recientes que el certificado.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-10 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-10 | 🟢 descarga correcta (2026-12-10) |
| Garmin · FC diurna y nocturna | 2026-12-10 | 🟢 al día |
| Garmin · estrés | 2026-12-10 | 🟢 al día |
| Garmin · Body Battery | 2026-12-10 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-10 | 🟢 al día |
| Garmin · sueño | 2026-12-10 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 49 ms | 57 ms | 28 |
| FC en reposo | 59 lpm | 54 lpm | 28 |
| FC nocturna | 63,9 lpm | 60,1 lpm | 28 |
| Duración del sueño | 7 h 36 min | 7 h 16 min | 28 |
| Puntuación de sueño | 81 | 78 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 14 % por debajo de su mediana; la FC en reposo está 5 lpm por encima.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🟡 63/100 | oficial |
| Híbrido Garmin + local | 🟡 72/100 | salvaguarda |
| Modelo experimental | 🟡 66/100 | sombra |
| Modelo de compatibilidad | 🟡 74/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 56/100 | contexto |
| Tiempo de recuperación Garmin | 16,8 h | contexto |
| Índice personal experimental | 39/100 | provisional |

**Qué ha cambiado desde ayer**

Modelo experimental: 72 → 66 (green → yellow). Cambios notables frente a ayer:

- HRV: 63 → 49 ms (desfavorable)
- FC en reposo: 55 → 59 lpm (desfavorable)
- FC nocturna: 59,7 → 63,9 lpm (desfavorable)
- Estrés medio: 36 → 26 (favorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental, que el híbrido puede bajar un nivel; un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 10 de diciembre de 2026, 00:32 → 10 de diciembre de 2026, 08:15.

| Dato | Valor |
|---|---|
| Duración efectiva | 7 h 36 min |
| Puntuación | 81/100 |
| Sueño profundo | 55 min |
| Sueño REM | 57 min |

El REM representa un 12 % y el sueño profundo un 12 % del episodio.

![Sueño por noche frente a tu necesidad](charts/sleep.svg)

![Sueño por fases](charts/sleep_stages.svg)

**Necesidad y deuda de sueño**

| Componente | Horas |
|---|---|
| Base configurada | 7,5 |
| Recargo por carga de ayer | +0,5 |
| Recargo por deuda de las últimas 3 noches | +1,0 |
| Siesta de hoy | −0,0 |
| **Necesidad estimada esta noche** | **9,0 h** |
| Deuda de las últimas 3 noches (siestas descontadas) | 3,5 h |
| Deuda de 7 noches (siestas descontadas) | 4,2 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (3,5 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 69,0 lpm | 63,9 lpm |
| 3 días | 76,3 lpm | 63,0 lpm |
| 7 días | 78,4 lpm | 62,7 lpm |
| 28 días | 77,0 lpm | 60,5 lpm |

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

- Estrés medio: 26, máximo 81.
- Body Battery: último valor 59/100, medido a las 08:33 (hace 3 h 12 min: no es una medición nueva).
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 24,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 42 | 34 | 51,0 / 59,1 ms | **-8,2 ms** |
| Día anterior con turno de noche (TN) | 14 | 13 | 48,8 / 65,9 ms | **-17,1 ms** |
| Noche anterior de menos de 6,5 h | 23 | 52 | 54,9 / 54,4 ms | +0,5 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (53,5 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 12 | -3,3 ms |
| 🟡 Amarillo | 17 | +0,7 ms |
| 🔴 Rojo | 25 | +3,2 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 10 dic. Descansos confirmados por ti: 1 en 7 días y 8 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 13 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 13 |
| Días con actividad | 5 |
| RPE medio | 7,50 |
| Sesiones de RPE ≥ 8 | 4 |
| Minutos grabados (Garmin) | 460,3 min |
| sRPE por duración registrada | 2897 |
| TRIMP | 386,5 |
| Carga de actividades (Intervals) | 231 |
| Volumen externo mínimo verificado | 24.152 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 46 sesiones, RPE medio 7,23, TRIMP 1314,8 y 1429,6 minutos grabados.

### sRPE diario registrado

```
4 dic  █████████     727
5 dic  █████████     680
6 dic  —             descanso
7 dic  ████          334
8 dic  —             sin registro
9 dic  ████████████  934
10 dic ███           223
```

El 9 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,12 · strain 3236 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

- **10 dic — WOD 7 RFT (TC 12') - wall walk / DB hang clean + S2OH / DB goblet lunges** · RPE 9 · FC media 153 / máx. 178 lpm · TRIMP 4 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  7 rondas por tiempo (TC 12'): 3 wall walks + 12 DB hang clean + S2OH (6+6) + 12 DB goblet lunges, mancuerna 22,5 kg. Completado en 11:45. Totales: 21 wall walks, 84 hang clean + S2OH, 84 lunges (3.780 kg). RPE 9. WOD NO GRABADO: la actividad de Garmin son 2,4 min de recuperación iniciados al acabar (FC media 153, máx. 178); FC media del WOD estimada en 150-160 ppm.
- **10 dic — Fuerza - calentamiento + EMOM 8' shoulder press + push press DB / toes to bar** · RPE 7 · FC media 129 / máx. 154 lpm · TRIMP 15
  Calentamiento + EMOM 8' (4 rondas): min 1 3 press estricto + 7 push press con dos mancuernas de 22,5 kg; min 2 10 toes to bar. Totales: 12 press, 28 push press (1.800 kg), 40 toes to bar. RPE 7. Garmin 16,8 min.
- **9 dic — Fuerza - pierna: sentadilla trasera, péndulo, extensión de cuádriceps, curl femoral de pie** · RPE 7 · volumen de barra cuantificado 6380 kg · FC media 119 / máx. 150 lpm · TRIMP 35
  Sentadilla trasera: 20x20 (barra vacía), 15x40, 12x60, 12x80, 10x100, 8x120, 6x130, 4x140, 10x80 kg (6.780 kg); 3-4 reps en reserva. Péndulo: 12x40, 2x8x60. Extensión de cuádriceps unilateral 20x25, 15x30, 15x35 kg con cada pierna. Curl femoral de pie 10x45, 2x10x50 kg con cada pierna. RPE 7. Garmin 49,4 min.
- **9 dic — Halterofilia - complex clean pull + hang power clean + power clean 3x1, power clean 3x3,…** · RPE 7,5 · volumen de barra cuantificado 2675 kg · FC media 123 / máx. 162 lpm · TRIMP 41
  Complex 3x1 cada 1'30": calentamiento 40, 50, 60, 70; efectivas 80, 85, 90 kg (765 kg). Power clean 3x3: 90, 95, 2x100 + 1x105 kg (860 kg). Nuevo máximo de power clean: 105 kg. Push press 3x5: calentamiento 3x40, 3x50, 3x60; efectivas 5x65, 5x70, 5x75 kg (1.050 kg). RPE 7,5. Garmin 50,8 min.
- **9 dic — WOD EMOM 24' - wall ball / swing americano / burpee-DU** · RPE 8 · FC media 155 / máx. 185 lpm · TRIMP 47
  EMOM 24' (6 rondas): 20 wall balls 9 kg + 20 swing americano 24 kg + máx. burpees sin salto / máx. DU alternando + 1' descanso. Burpees 17, 15, 14 (46); DU 50, 40, 40 (130). Totales: 120 wall balls (1.080 kg), 120 swings (2.880 kg). RPE 8. Garmin 25,9 min.
- **9 dic — Calentamiento - WOD** · FC media 124 / máx. 167 lpm · TRIMP 9
  Calentamiento del WOD. Sin RPE: sesión no puntuada por decisión del atleta. Garmin 10,6 min.
- **7 dic — Técnica - chest to bar** · FC media 113 / máx. 146 lpm · TRIMP 34
  Técnica de chest to bar. Sin RPE: sesión no puntuada por decisión del atleta. Garmin 57,7 min.
- **7 dic — WOD For Time 25-20-15-10-5 - sit-ups / power snatch / push-ups** · RPE 7 · FC media 133 / máx. 171 lpm · TRIMP 12 · ⚠️ RPE alto para tu FC: te costó más de lo habitual en este tipo de sesión
  25-20-15-10-5 (TC 13'): sit-ups, power snatch 35 kg, push-ups. Terminado en 10:31. Totales: 75 sit-ups, 75 power snatch (2.625 kg), 75 push-ups. RPE 7. Garmin 11,4 min.
- **7 dic — Halterofilia - power snatch EMOM 90" 5/4/3/2/1 (+ calentamiento)** · RPE 7 · volumen de barra cuantificado 887 kg · FC media 122 / máx. 176 lpm · TRIMP 28
  Calentamiento + power snatch. Aproximación de 3 reps: barra vacía, 30, 40, 45, 50 kg. EMOM 90": 5x55, 4x58, 3x60, 2x65, 1x70 kg (887 kg). Power snatch más pesado registrado: 70 kg. RPE 7. Garmin 36,3 min.
- **5 dic — Fuerza - pierna: sentadilla trasera, péndulo, extensión de cuádriceps + isométrica, curl…** · RPE 7 · volumen de barra cuantificado 8020 kg · FC media 119 / máx. 154 lpm · TRIMP 68
  Sentadilla trasera: 20x20 (barra vacía), 15x40, 12x60, 12x80, 10x100, 8x120, 8x130, 5x140, 4x150, 3x160, 12x80 kg (8.420 kg). Sentadilla péndulo: 12x40, 10x60, 10x70, 8x80. Extensión de cuádriceps unilateral 15x25, 15x30, 15x35 kg con cada pierna, cada serie + 60 s de sentadilla isométrica en pared. Curl femoral tumbado: 12x60, 12x67, 2x8x74. Curl femoral de pie: 4x12x40 kg con cada pierna. Curl femoral sentado: 3x1…
- **4 dic — Fuerza - pecho: press banca, inclinado con mancuernas, superinclinado isolateral, apertur…** · RPE 6 · volumen de barra cuantificado 4480 kg · FC media 116 / máx. 157 lpm · TRIMP 33
  Press banca: 50x20 (barra vacía), 30x40, 20x60, 12x70, 8x80, 10x60 kg (5.480 kg). Press inclinado con mancuernas: 10x26, 10x28,5, 2x8x31 kg por mancuerna (2.082 kg). Press superinclinado isolateral: 12x20, 3x8x25 kg por lado (1.680 kg). Aperturas en máquina sentado: 2x10x45, 2x10x50 kg (1.900 kg). Curl de bíceps sentado a 45° con mancuernas, 3 s de bajada, los dos brazos a la vez: 8x16, 3x8x13,5 kg por mancuerna (90…
- **4 dic — WOD 5 RFT (TC 13') - power clean / chest to bar / DB hang clean + S2OH** · RPE 9 · FC media 159 / máx. 178 lpm · TRIMP 29
  5 rondas por tiempo (TC 13'): 5 power clean 50 kg + 10 chest to bar + 15 DB hang clean + S2OH con dos mancuernas de 22,5 kg. Resultado: 4 rondas + 5 power clean + 1 chest to bar (126 reps). Totales: 25 power clean (1.250 kg), 41 chest to bar, 60 DB hang clean + S2OH (2.700 kg). RPE 9. Garmin 14,6 min.
  Para comparar: parecido el 20 nov (AMRAP, RPE 7, 4 rondas + 15 reps · 111 reps en total). Orientativo.
- **4 dic — Fuerza - Front squat 5x3** · RPE 8 · volumen de barra cuantificado 1710 kg · FC media 127 / máx. 177 lpm · TRIMP 32
  Calentamiento + front squat. Aproximación de 3 reps: barra vacía, 60, 80, 90, 95 kg. Series efectivas 5x3: 95, 105, 115, 125, 130 kg (1.710 kg). Nuevo mejor 3x: 130 kg. RPE 8. Garmin 35,8 min.

RPE frente a FC: se marcan las sesiones cuyo esfuerzo relativo, ln(sRPE / carga de FC) frente a tu historial del mismo tipo, se aleja ±1,5 desviaciones robustas. Es descriptivo y no cambia la decisión del día.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | 1 · 4 | — | 2 · 7 | — |
| Pecho (aislamiento) | 1 · 4 | — | 1 · 4 | — |
| Core | — | — | 1 · 4 | — |
| Bisagra de cadera | — | — | 2 · 14 | 8.800 |
| Tirón horizontal | — | — | 3 · 13 | — |
| Empuje horizontal | 3 · 13 | 4.480 | 5 · 21 | 8.320 |
| Flexión de rodilla | 4 · 14 | — | 8 · 29 | — |
| Halterofilia | 3 · 12 | 2.512 | 11 · 50 | 9.966 |
| Otros | 3 · 10 | — | 7 · 23 | — |
| Sentadilla | 6 · 33 | 16.110 | 13 · 70 | 31.611 |
| Tirón vertical | — | — | 5 · 27 | — |
| Empuje vertical | 3 · 11 | 1.050 | 6 · 22 | 2.165 |

Solo series declaradas; «+» indica bloques sin número de series. El volumen en kg cuenta únicamente barra con carga total y volumen completo; no se suma entre equipos. Un patrón sin registros no demuestra que no se entrenara.

**Progresión por ejercicio (barra)**

| Ejercicio | Semana | Mejor serie | 1RM mínimo | Sesiones |
|---|---|---|---|---|
| 3-position squat snatch | 2026-S47 | 48 kg × 3 | 52,8 kg | 1 |
| 3-position squat snatch | 2026-S49 | 58 kg × 3 | 63,8 kg | 1 |
| clean pull | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S48 | 75 kg × 3 | 82,5 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S49 | 90 kg × 3 | 99 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S50 | 90 kg × 3 | 99 kg | 1 |
| front squat | 2026-S44 | 70 kg × 1 | 70 kg | 1 |
| front squat | 2026-S48 | 125 kg × 3 | 137,5 kg | 1 |
| front squat | 2026-S49 | 130 kg × 3 | 143 kg | 1 |
| hang power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| peso muerto | 2026-S46 | 180 kg × 3 | 198 kg | 1 |
| power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| power clean | 2026-S48 | 90 kg × 3 | 99 kg | 1 |
| power clean | 2026-S50 | 100 kg × 2 | 106,7 kg | 1 |
| power clean + squat clean (complex 1+1) | 2026-S43 | 90 kg × 1 | 90 kg | 1 |
| power snatch | 2026-S46 | 60 kg × 5 | 70 kg | 1 |
| power snatch | 2026-S48 | 60 kg × 5 | 70 kg | 1 |
| power snatch | 2026-S50 | 70 kg × 1 | 70 kg | 1 |
| press banca | 2026-S45 | 90 kg × 6 | 108 kg | 1 |
| press banca | 2026-S46 | 90 kg × 6 | 108 kg | 1 |
| press banca | 2026-S48 | 80 kg × 8 | 101,3 kg | 1 |
| press banca | 2026-S49 | 80 kg × 8 | 101,3 kg | 1 |
| push press | 2026-S48 | 78 kg × 5 | 91 kg | 1 |
| push press | 2026-S50 | 75 kg × 5 | 87,5 kg | 1 |
| sentadilla con safety bar | 2026-S45 | 133 kg × 8 | 168,5 kg | 1 |
| sentadilla con safety bar | 2026-S48 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla trasera | 2026-S46 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S48 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S49 | 160 kg × 3 | 176 kg | 1 |
| sentadilla trasera | 2026-S50 | 140 kg × 4 | 158,7 kg | 1 |
| split jerk | 2026-S44 | 100 kg × 1 | 100 kg | 1 |
| split jerk | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat clean | 2026-S43 | 110 kg × 1 | 110 kg | 1 |
| squat clean | 2026-S44 | 100 kg × 1 | 100 kg | 1 |
| squat clean | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat snatch | 2026-S44 | 75 kg × 1 | 75 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo +11 kg entre 2026-S47 y 2026-S49; clean pull + hang power clean + power clean: 1RM mínimo 0 kg entre 2026-S49 y 2026-S50; front squat: 1RM mínimo +5,5 kg entre 2026-S48 y 2026-S49; power clean: 1RM mínimo +7,7 kg entre 2026-S48 y 2026-S50; power snatch: 1RM mínimo 0 kg entre 2026-S48 y 2026-S50; press banca: 1RM mínimo 0 kg entre 2026-S48 y 2026-S49; push press: 1RM mínimo -3,5 kg entre 2026-S48 y 2026-S50; sentadilla con safety bar: 1RM mínimo +3,1 kg entre 2026-S45 y 2026-S48; sentadilla trasera: 1RM mínimo -17,3 kg entre 2026-S49 y 2026-S50; split jerk: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat clean: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat snatch: 1RM mínimo +8,6 kg entre 2026-S47 y 2026-S49.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre, mañana M (08–15).
- Señales favorables: duración del sueño igual o superior a tu referencia.
- Señales adversas: HRV baja respecto a tu historial; FC nocturna elevada.

### Recomendaciones

1. **Entrenar con control** — Mantén técnica y fuerza submáxima; reduce volumen un 20–30 % y evita series al fallo y WOD máximos.
2. Ajusta la sesión de hoy con las reglas por tipo del informe del ciclo (`app/informe.md`).
3. Registra sensaciones y fatiga percibida en Intervals: ayudan a contextualizar la recuperación tras varios entrenamientos exigentes.

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | HRV | HRV media de los últimos 7 días: 49,6 ms frente a tu base de 53 ms (-6 %); tu rango normal es 46,2–60,8 ms. Es la misma media (logarítmica) que usa la puntuación. | Evita acumular días muy exigentes seguidos y vigila el sueño. |
| 2 | Sueño | Media de 7 noches: 7,8 h (necesidad configurada 7,5 h); 1 de 7 noches más de media hora por debajo; deuda acumulada 4,2 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Adelanta la hora de acostarte 30–45 min esta semana, sobre todo antes de un turno. |
| 3 | Distribución de la intensidad | 12 de 37 sesiones con RPE registrado fueron de RPE ≥ 8 (32 %); 5 veces hubo dos días duros seguidos. | Intercala sesiones de RPE 5–6 entre las duras y deja ≥ 48 h entre dos esfuerzos máximos. |

### Detalle por área

- ⚠️ **HRV.** HRV media de los últimos 7 días: 49,6 ms frente a tu base de 53 ms (-6 %); tu rango normal es 46,2–60,8 ms. Es la misma media (logarítmica) que usa la puntuación. Tendencia algo por debajo de tu referencia.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 55,1 lpm frente a 53,0 de referencia (+2,1 lpm). En línea con tu referencia.
- ⚠️ **Sueño.** Media de 7 noches: 7,8 h (necesidad configurada 7,5 h); 1 de 7 noches más de media hora por debajo; deuda acumulada 4,2 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:34) con una variación típica de ±27 min en 14 noches; 3 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 12 de 37 sesiones con RPE registrado fueron de RPE ≥ 8 (32 %); 5 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 58 ms tras sesión de RPE ≥ 8 (n=10) frente a 48 ms tras las demás (n=8); diferencia +10 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ⚠️ **Registro de sensaciones.** Sensaciones (fatiga, agujetas, estrés, ánimo, motivación) registradas en 0 de los últimos 14 días. Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 16/11 | 9 | 4 | 889 |
| 23/11 | 11 | 5 | 2228 |
| 30/11 | 14 | 5 | 2721 |
| 07/12 | 9 | 3 | 1491 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 30/11) frente a la anterior (lunes 23/11). La semana en curso (4 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 23/11 | Sem. 30/11 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 63 (7 d) | 55 (7 d) | ⚠️ −7 ms (−12 %) | 50 (4 d) | `██▄▁` |
| FC en reposo | 52,3 (7 d) | 53,9 (7 d) | ≈ +1,6 lpm | 56,2 (4 d) | `▁▁▄█` |
| Sueño | 6,8 (7 d) | 7,4 (7 d) | ✅ +0,6 h | 6,7 (4 d) | `▃▂█▁` |
| Puntuación de sueño | 73 (7 d) | 78 (7 d) | ✅ +5 | 70 (4 d) | `▂▃█▁` |
| Sesiones | 11 | 14 | +3 | 9 |  |
| Días con actividad | 5 | 5 | ±0 | 3 |  |
| sRPE total | 2228 | 2721 | +493 (+22 %) | 1491 | `▁▆█▃` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Plan orientativo de 7 días

| Día | Turno | Sesión sugerida | Motivo |
|---|---|---|---|
| jue 10/12 | libre | 🟢 Suave / movilidad | ya has entrenado hoy |
| vie 11/12 | M | 🟡 Moderada | turno de mañana (08–15): si entrenas, por la tarde y moderado |
| sáb 12/12 | libre | 🔥 Exigente | día libre con margen para una sesión exigente |
| dom 13/12 | libre | 🟡 Moderada | día libre; sesión moderada para respetar el espaciado |
| lun 14/12 | libre | 🟡 Moderada | día libre; ya hay 3 sesiones duras en los últimos 7 días |
| mar 15/12 | libre | 🟡 Moderada | día libre; ya hay 3 sesiones duras en los últimos 7 días |
| mié 16/12 | MT | 🟢 Suave / movilidad | turno largo: movilidad o descanso |

Plan orientativo por reglas (máx. 3 sesiones con RPE ≥ 8 por semana, separadas ≥ 48 h, solo en días libres). Los días libres en los que tu recuperación media tras la TN es baja quedan en moderado. Se recalcula en cada informe y la decisión del día manda sobre él.

### Reglas para los próximos 7 días

1. **Hoy:** respeta la decisión del día (Entrenar con control, RPE máx. 7).
2. **Esfuerzos máximos:** como mucho 2–3 sesiones de RPE ≥ 8 en la semana y separadas ≥ 48 h.
3. **Sueño:** suma 30–45 min cada noche en lugar de una sola noche larga; antes de un turno de noche, siesta corta.
4. **Registro:** fatiga, agujetas y ánimo cada mañana en Intervals; RPE de cada sesión el mismo día.
5. **Reevaluación:** dentro de 7 días compara tu HRV media y tu FC en reposo con la referencia de 28 días.

_Los puntos 2 y 3 son criterios generales de entrenamiento y descanso, no una prescripción personalizada._

## Conclusión

Datos suficientes para evaluar la recuperación de hoy: la decisión es **🟡 Entrenar con control**. No es un diagnóstico médico. Que el informe esté publicado no prueba que se haya leído una notificación.

---

Traza: cierre matinal · ciclo 2026-12-10-0830-post-sleep · generado 10/12/2026 11:44 Europe/Madrid · certificado READY · sync_run_id 48499650385.
