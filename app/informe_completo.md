# Garmin Recovery · Informe de tarde

Viernes, 4 de diciembre de 2026 · 15:53 · `GR-2026-12-04-1553-71810d`

```cards
Decisión|Prioriza recuperar|RPE máx. 4|red
Recuperación oficial|73/100|confianza high|yellow
HRV|49 ms|-12 % vs mediana|red
Sueño|8 h 16 min|puntuación 80|unavailable
FC en reposo|56 lpm|mediana 54|unavailable
Carga 7 días|14 sesiones|sRPE 2367|unavailable
```

## Resumen ejecutivo

- 🟢 **Certificación:** ciclo 2026-12-04-0830-post-sleep validado; 4 de 4 procesos finalizados correctamente.
- 🔴 **Recuperación:** 73/100 (oficial, confianza high). Híbrido: 38/100. **Decisión: Prioriza recuperar**, RPE máx. 4.
- 🌙 **Sueño:** 8 h 16 min, puntuación 80/100.
- ❤️ **Principal alerta:** HRV 49 ms, 11,7 % por debajo de tu mediana de 28 días; FC nocturna 63,4 lpm (3,3 sobre la mediana).
- 🏋️ **Qué hacer:** Movilidad, zona 2 suave (30–40 min) o descanso. Sin cargas máximas ni WOD intensos.

## 1. Certificación y calidad

| Comprobación | Resultado |
|---|---|
| Ciclo | 2026-12-04-0830-post-sleep |
| Estado del certificado | READY |
| Sync | Correcto |
| Heart Rate | Correcto |
| Advanced Analytics | Correcto |
| CrossFit Insights | Correcto (publicando en este mismo ciclo) |
| Certificado generado | 10:01:13 |
| Instantánea inmutable (SHA-256) | Disponible |
| Confianza de recuperación | high |
| Calidad fisiológica de los datos | 100/100 (good) |

La calidad describe los datos disponibles, no el software. Incluye datos de un Sync posterior al ciclo (15:52), sin certificado de franja propio: sesiones, FC diurna y Body Battery pueden ser más recientes que el certificado.

### Fuentes de datos

| Fuente | Último dato | Estado |
|---|---|---|
| Intervals.icu · bienestar (HRV, FC reposo, sueño) | 2026-12-04 | 🟢 al día |
| Intervals.icu · actividades | 2026-12-04 | 🟢 descarga correcta (2026-12-04) |
| Garmin · FC diurna y nocturna | 2026-12-04 | 🟢 al día |
| Garmin · estrés | 2026-12-04 | 🟢 al día |
| Garmin · Body Battery | 2026-12-04 | 🟢 al día |
| Garmin · Training Readiness y tiempo de recuperación | 2026-12-04 | 🟢 al día |
| Garmin · sueño | 2026-12-04 | 🟢 al día |

_Un retraso de un día es normal a primera hora; se avisa por GitHub si Intervals falla tres veces seguidas._

## 2. Recuperación fisiológica

| Indicador | Hoy | Mediana fusionada 28 días | Días |
|---|---|---|---|
| HRV | 49 ms | 56 ms | 28 |
| FC en reposo | 56 lpm | 54 lpm | 28 |
| FC nocturna | 63,4 lpm | 60,1 lpm | 28 |
| Duración del sueño | 8 h 16 min | 7 h 16 min | 28 |
| Puntuación de sueño | 80 | 80 | 28 |

Las referencias son medianas históricas, no objetivos.

La HRV está 12 % por debajo de su mediana; la FC en reposo está 2 lpm por encima.

![HRV nocturna con tu rango normal](charts/hrv.svg)

![Disponibilidad: oficial frente a experimental](charts/readiness.svg)

### Modelos de recuperación

| Modelo | Resultado | Papel |
|---|---|---|
| Recuperación oficial | 🟡 73/100 | oficial |
| Híbrido Garmin + local | 🔴 38/100 | salvaguarda |
| Modelo experimental | 🟡 69/100 | sombra |
| Modelo de compatibilidad | 🟡 61/100 | compatibilidad |
| Garmin Training Readiness | ⚪ 4/100 | contexto |
| Tiempo de recuperación Garmin | 65,7 h | contexto |
| Índice personal experimental | 26/100 | provisional |

_Divergencia entre modelos:_ El modelo experimental (ámbar) es más permisivo que la decisión (rojo); se aplica la más conservadora. El híbrido (Garmin Training Readiness + local) baja la zona un nivel: de ámbar a rojo.

**Qué ha cambiado frente a tu última noche comparable (02/12)**

Modelo experimental: 76 → 69 (green → yellow). Cambios notables frente a tu última noche comparable (02/12):

- HRV: 61 → 49 ms (desfavorable)
- FC en reposo: 54 → 56 lpm (desfavorable)
- FC nocturna: 59,7 → 63,4 lpm (desfavorable)
- Puntuación de sueño: 89 → 80 (desfavorable)

Son diferencias observadas, no causas.

Las puntuaciones no son equivalentes entre sí. La decisión es la zona más conservadora entre el modelo oficial y el experimental, que el híbrido puede bajar un nivel; un rojo del oficial o del experimental prevalece. El índice personal es provisional y no es una medida clínica.

## 3. Sueño y recuperación nocturna

Episodio confirmado: 4 de diciembre de 2026, 00:53 → 4 de diciembre de 2026, 09:28.

| Dato | Valor |
|---|---|
| Duración efectiva | 8 h 16 min |
| Puntuación | 80/100 |
| Sueño profundo | 40 min |
| Sueño REM | 1 h 09 min |

El REM representa un 14 % y el sueño profundo un 8 % del episodio.
La duración supera tu referencia, pero la puntuación queda por debajo: más horas no se acompañan de una recuperación igual de favorable.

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
| Deuda de las últimas 3 noches (siestas descontadas) | 2,8 h |
| Deuda de 7 noches (siestas descontadas) | 5,4 h |

Es una estimación heurística, no validada; los recargos tienen tope y no sustituyen tu percepción. Solo cuentan siestas registradas por Garmin. El modelo experimental usa solo las últimas 3 noches y no descuenta siestas: por eso su deuda (2,8 h) puede ser mayor que la de 3 noches de esta tabla.

No se incorporan siestas no confirmadas.

## 4. Frecuencia cardíaca y tendencias

| Ventana | FC diurna | FC nocturna |
|---|---|---|
| Hoy* | 91,3 lpm | 63,4 lpm |
| 3 días | 80,6 lpm | 62,4 lpm |
| 7 días | 76,6 lpm | 60,9 lpm |
| 28 días | 77,0 lpm | 60,2 lpm |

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

- Estrés medio: 30, máximo 90.
- Body Battery: último valor 39/100, medido a las 15:30.
- Recuperación de FC a 1 min tras el ejercicio: 7 observaciones recientes, mediana 28,0 lpm.

**Diario de correlaciones (HRV del día siguiente)**

| Factor | Con | Sin | HRV siguiente día (con / sin) | Diferencia |
|---|---|---|---|---|
| Día anterior con sesión registrada | 38 | 32 | 51,5 / 59,1 ms | **-7,6 ms** |
| Día anterior con turno de noche (TN) | 13 | 12 | 50,2 / 66,6 ms | **-16,4 ms** |
| Noche anterior de menos de 6,5 h | 22 | 47 | 54,5 / 55,1 ms | -0,5 ms (pequeña) |

Son asociaciones en tus propios datos de los últimos 90 días, sin causalidad ni prueba estadística; con pocos días pueden ser casualidad.

**Calibración de la zona del día**

HRV de la noche siguiente frente a tu mediana de 90 días (54,5 ms):

| Zona del día | Días | HRV siguiente noche vs mediana |
|---|---|---|
| 🟢 Verde | 11 | -2,6 ms |
| 🟡 Amarillo | 14 | +0,1 ms |
| 🔴 Rojo | 23 | +2,1 ms |

Solo descriptivo: sirve para ver si la zona se corresponde con tu recuperación posterior; no cambia umbrales.

## 5. Rendimiento CrossFit

Última actividad registrada: 4 dic. Descansos confirmados por ti: 2 en 7 días y 8 en 28. Un día sin registro y sin confirmar no demuestra que fuera de descanso.

Contraste Garmin ↔ Intervals: las 14 actividades de Garmin de los últimos 7 días constan también en Intervals.

![Sesiones de los últimos 14 días](charts/sessions.svg)

![RPE frente al máximo del día](charts/rpe.svg)

![Carga diaria, ATL y CTL](charts/load.svg)

### Últimos 7 días

| Métrica | Resultado |
|---|---|
| Sesiones registradas | 14 |
| Días con actividad | 5 |
| RPE medio | 7,05 |
| Sesiones de RPE ≥ 8 | 4 |
| Minutos grabados (Garmin) | 431,0 min |
| sRPE por duración registrada | 2366 |
| TRIMP | 416,0 |
| Carga de actividades (Intervals) | 250 |
| Volumen externo mínimo verificado | 16.065 kg |

El volumen es un mínimo cuantificable, no un tonelaje comparable entre barra, mancuernas y máquinas.

Últimos 28 días: 46 sesiones, RPE medio 7,22, TRIMP 1329,2 y 1431,6 minutos grabados.

### sRPE diario registrado

```
28 nov —             descanso
29 nov █████         325
30 nov ██████████    588
1 dic  —             descanso
2 dic  █████████     520
3 dic  ███           206
4 dic  ████████████  727
```

El 4 dic concentra la mayor carga sRPE de la semana. La relación con las señales de recuperación es descriptiva, no causal.

Monotonía 1,18 · strain 2792 (descriptores de contexto, sin umbral médico).

### Carrera

| Fecha | km | Tiempo | Ritmo (min/km) | FC media / máx. | m/latido | Cadencia (ppm) | Desnivel + | RPE |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 28/10 | 8,02 | 41:13 | 5:09 | 157 / 177 | 1,24 | 163 | 54 m | 7,0 |
| 04/10 | 8,09 | 42:58 | 5:19 | 154 / 173 | 1,22 | 164 | 69 m | 8,0 |

Frente a la del 04/10 (8,09 km): 10 s/km más rápido, FC media +3 lpm; eficiencia parecida.

Metros por latido = velocidad (m/min) ÷ FC media. Comparaciones descriptivas entre carreras de distancia parecida (±25 %); el calor, el desnivel, el cansancio previo y el sensor también influyen.

## 6. Fuerza, halterofilia y metcons

- **2 dic — Halterofilia - 3-position squat snatch 5x1 + squat snatch 5x3** · RPE 7 · volumen de barra cuantificado 1785 kg · FC media 132 / máx. 171 lpm · TRIMP 52
  3-position squat snatch cada 1'30" (complejo cadera + hang + suelo): calentamiento 3 con barra vacía y 1 con 30, 35 y 40 kg; trabajo 45, 48, 51, 55 y 58 kg (771 kg). Squat snatch 5x3 cada 2' (10" entre reps): 61, 65, 68, 70 kg; última serie 2 reps a 73 kg + 1 a 76 kg (1.014 kg). Nuevo máximo de squat snatch: 76 kg. Volumen de trabajo 1.785 kg. RPE 7. Garmin 50,3 min.
- **2 dic — WOD 3' AMRAP x6 - cal Echo bike-SkiErg / DU-SU / burpee to plate** · RPE 7 · FC media 154 / máx. 192 lpm · TRIMP 43
  6 rondas de AMRAP 3' con 1' de descanso: 17 cal alternando Echo bike y SkiErg (empieza Echo bike) + 50 double unders (rondas 1–2) o 100 single unders (rondas 3–6) + máx. burpees to plate. Burpees por ronda: 8, 9, 10, 9, 9, 9 = 54. Totales: 102 cal, 100 DU, 400 single unders, 54 burpees. RPE 7. Garmin 24,0 min.
- **2 dic — Calentamiento - WOD** · FC media 123 / máx. 157 lpm · TRIMP 11
  Calentamiento del WOD. Sin RPE: sesión no puntuada por decisión del atleta. Garmin 14,1 min.
- **30 nov — Fuerza - espalda: dominadas estrictas, jalón y remo isolateral, remo en polea + extensión…** · RPE 5 · FC media 116 / máx. 149 lpm · TRIMP 30
  Dominadas estrictas 4x8 con peso corporal. Jalón frontal isolateral (dos brazos a la vez, kg por lado): 15x20, 12x30, 2x8x40. Remo isolateral (kg por lado): 15x20, 12x40, 12x50, 2x10x60. Remo en polea sentado: 2x12x65, 2x8x70 kg. Extensión de cuádriceps 3x15 con 25 kg y 3 s de bajada + 3x45" de sentadilla isométrica en pared. RPE 5 de toda la sesión. Garmin 45,2 min.
- **30 nov — Técnica - butterfly pull-up + curl de bíceps sentado a 45°** · FC media 123 / máx. 153 lpm · TRIMP 41
  Técnica de butterfly pull-up + curl de bíceps sentado a 45° con mancuernas de 15 kg, 3x8 con 3 s de bajada. Sin RPE: bloque no puntuado por decisión del atleta. Garmin 49,3 min.
- **30 nov — WOD EMOM 12' - deadlift / burpee over the bar / bar muscle-up** · RPE 8 · FC media 152 / máx. 175 lpm · TRIMP 22
  EMOM 12' (4 rondas de 3 min): M1 9 deadlift 110 kg; M2 12 burpees over the bar (pizarra 15; escala 12-15); M3 4 bar muscle-ups (pizarra 6; escala 4-6). Bar muscle-ups: R1 2+2, R2 4 seguidos, R3 4 seguidos, R4 3 seguidos y el 4.º fallado. Deadlift y burpees completos en todas las rondas (confirmado). Totales: 36 deadlift (3.960 kg), 48 burpees, 15 bar muscle-ups. RPE 8. Garmin 12,9 min.
- **30 nov — Halterofilia - complex clean pull + hang power clean + power clean 6x1 (+ calentamiento)** · RPE 7 · volumen de barra cuantificado 1464 kg · FC media 135 / máx. 165 lpm · TRIMP 42
  Calentamiento + complex 6x1 cada 1'15" (clean pull + hang power clean + power clean): calentamiento 2 con barra vacía (20 kg), 1 con 40, 50 y 60 kg; trabajo 70, 75, 80, 85, 88 y 90 kg. Volumen de trabajo 1.464 kg. RPE 7. Garmin 37,0 min.
- **29 nov — Fuerza - pierna: sentadilla safety bar, sentadilla péndulo, extensión de cuádriceps y cur…** · RPE 6 · volumen de barra cuantificado 6626 kg · FC media 124 / máx. 153 lpm · TRIMP 46
  Sentadilla con safety bar (barra 23 kg): 15x23 (vacía), 15x43, 12x63, 10x83, 10x103, 8x123, 8x133, 6x143, 3x153 kg; volumen 6.626 kg sin barra vacía (6.971 con ella). Sentadilla péndulo: 12x40, 10x50, 8x60, 8x70 kg. Extensión de cuádriceps unilateral: 15x25, 15x30, 15x35 kg por pierna. Curl femoral tumbado: 10x60, 2x10x67, 8x74 kg. RPE 6 de toda la sesión. Garmin 54,2 min.

**Carga de fuerza por patrón**

| Patrón | 7 d: bloques · series | 7 d: barra (kg) | 28 d: bloques · series | 28 d: barra (kg) |
|---|---|---|---|---|
| Bíceps (aislamiento) | 2 · 7 | — | 3 · 11 | — |
| Pecho (aislamiento) | 1 · 4 | — | 2 · 8 | — |
| Core | — | — | 2 · 8 | — |
| Bisagra de cadera | — | — | 3 · 18 | 8.800 |
| Tirón horizontal | 2 · 9 | — | 4 · 17 | — |
| Empuje horizontal | 3 · 13 | 4.480 | 8 · 37 | 14.350 |
| Flexión de rodilla | 1 · 4 | — | 6 · 27 | — |
| Halterofilia | 3 · 17 | 3.249 | 9 · 43 | 8.704 |
| Otros | 3 · 10 | — | 5 · 17 | — |
| Sentadilla | 4 · 20 | 8.336 | 14 · 76 | 29.393 |
| Tirón vertical | 2 · 8 | — | 5 · 27 | — |
| Empuje vertical | 2 · 8 | — | 3 · 11 | 1.115 |

Solo series declaradas; «+» indica bloques sin número de series. El volumen en kg cuenta únicamente barra con carga total y volumen completo; no se suma entre equipos. Un patrón sin registros no demuestra que no se entrenara.

**Progresión por ejercicio (barra)**

| Ejercicio | Semana | Mejor serie | 1RM mínimo | Sesiones |
|---|---|---|---|---|
| 3-position squat snatch | 2026-S47 | 48 kg × 3 | 52,8 kg | 1 |
| 3-position squat snatch | 2026-S49 | 58 kg × 3 | 63,8 kg | 1 |
| clean pull | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S48 | 75 kg × 3 | 82,5 kg | 1 |
| clean pull + hang power clean + power clean | 2026-S49 | 90 kg × 3 | 99 kg | 1 |
| front squat | 2026-S44 | 70 kg × 1 | 70 kg | 1 |
| front squat | 2026-S48 | 125 kg × 3 | 137,5 kg | 1 |
| front squat | 2026-S49 | 130 kg × 3 | 143 kg | 1 |
| hang power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| peso muerto | 2026-S46 | 180 kg × 3 | 198 kg | 1 |
| power clean | 2026-S45 | 90 kg × 1 | 90 kg | 1 |
| power clean | 2026-S48 | 90 kg × 3 | 99 kg | 1 |
| power clean + squat clean (complex 1+1) | 2026-S43 | 90 kg × 1 | 90 kg | 1 |
| power snatch | 2026-S46 | 60 kg × 5 | 70 kg | 1 |
| power snatch | 2026-S48 | 60 kg × 5 | 70 kg | 1 |
| press banca | 2026-S45 | 90 kg × 6 | 108 kg | 1 |
| press banca | 2026-S46 | 90 kg × 6 | 108 kg | 1 |
| press banca | 2026-S48 | 80 kg × 8 | 101,3 kg | 1 |
| press banca | 2026-S49 | 80 kg × 8 | 101,3 kg | 1 |
| push press | 2026-S48 | 78 kg × 5 | 91 kg | 1 |
| sentadilla con safety bar | 2026-S45 | 133 kg × 8 | 168,5 kg | 1 |
| sentadilla con safety bar | 2026-S48 | 143 kg × 6 | 171,6 kg | 1 |
| sentadilla trasera | 2026-S41 | 120 kg × 8 | 152 kg | 1 |
| sentadilla trasera | 2026-S42 | 185 kg × 1 | 185 kg | 1 |
| sentadilla trasera | 2026-S46 | 140 kg × 6 | 168 kg | 1 |
| sentadilla trasera | 2026-S48 | 140 kg × 6 | 168 kg | 1 |
| split jerk | 2026-S44 | 100 kg × 1 | 100 kg | 1 |
| split jerk | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat clean | 2026-S43 | 110 kg × 1 | 110 kg | 1 |
| squat clean | 2026-S44 | 100 kg × 1 | 100 kg | 1 |
| squat clean | 2026-S45 | 103 kg × 1 | 103 kg | 1 |
| squat snatch | 2026-S42 | 68 kg × 1 | 68 kg | 1 |
| squat snatch | 2026-S44 | 75 kg × 1 | 75 kg | 1 |
| squat snatch | 2026-S47 | 63 kg × 3 | 69,3 kg | 1 |
| squat snatch | 2026-S49 | 73 kg × 2 | 77,9 kg | 1 |

Diferencias entre las dos últimas semanas con datos: 3-position squat snatch: 1RM mínimo +11 kg entre 2026-S47 y 2026-S49; clean pull + hang power clean + power clean: 1RM mínimo +16,5 kg entre 2026-S48 y 2026-S49; front squat: 1RM mínimo +5,5 kg entre 2026-S48 y 2026-S49; power clean: 1RM mínimo +9 kg entre 2026-S45 y 2026-S48; power snatch: 1RM mínimo 0 kg entre 2026-S46 y 2026-S48; press banca: 1RM mínimo 0 kg entre 2026-S48 y 2026-S49; sentadilla con safety bar: 1RM mínimo +3,1 kg entre 2026-S45 y 2026-S48; sentadilla trasera: 1RM mínimo 0 kg entre 2026-S46 y 2026-S48; split jerk: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat clean: 1RM mínimo +3 kg entre 2026-S44 y 2026-S45; squat snatch: 1RM mínimo +8,6 kg entre 2026-S47 y 2026-S49.

Solo barra con carga total. El 1RM es un límite inferior (Epley sin RIR) y no se deduce del RPE; las semanas sin registro no implican que no se entrenara ese ejercicio.

No se atribuyen desgloses no confirmados ni se comparan récords no equivalentes; se conserva la diferencia entre cronómetro oficial y reloj.

## 7. Balance y orientación

Turno: hoy libre, mañana libre.
- Señales favorables: duración del sueño igual o superior a tu referencia.
- Señales adversas: HRV baja respecto a tu historial; FC nocturna elevada; Training Readiness de Garmin bajo (4/100).

### Recomendaciones

1. **Prioriza recuperar** — Movilidad, zona 2 suave (30–40 min) o descanso. Sin cargas máximas ni WOD intensos.
2. Ajusta la sesión de hoy con las reglas por tipo del informe del ciclo (`app/informe.md`).
3. Registra sensaciones y fatiga percibida en Intervals: ayudan a contextualizar la recuperación tras varios entrenamientos exigentes.

## 8. Análisis de mejora física y recuperación

Reglas explícitas sobre tus últimos 28 días, sin IA. Son criterios generales de entrenamiento y descanso, no un diagnóstico médico. Cuando los datos no bastan, lo dice y no concluye.

### Prioridades

| # | Área | Qué muestran tus datos | Qué hacer |
|---|---|---|---|
| 1 | Sueño | Media de 7 noches: 8,1 h (necesidad configurada 7,5 h); 1 de 7 noches más de media hora por debajo; deuda acumulada 5,4 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). | Adelanta la hora de acostarte 30–45 min esta semana, sobre todo antes de un turno. |
| 2 | Distribución de la intensidad | 13 de 36 sesiones con RPE registrado fueron de RPE ≥ 8 (36 %); 6 veces hubo dos días duros seguidos. | Intercala sesiones de RPE 5–6 entre las duras y deja ≥ 48 h entre dos esfuerzos máximos. |
| 3 | Registro de sensaciones | Sensaciones (fatiga, agujetas, estrés, ánimo, motivación) registradas en 0 de los últimos 14 días. | Apunta cada mañana en Intervals 1–5 de fatiga, agujetas y ánimo (20 segundos). |

### Detalle por área

- ✅ **HRV.** HRV media de los últimos 7 días: 55,1 ms frente a tu base de 53 ms (+4 %); tu rango normal es 47,2–59,5 ms. Es la misma media (logarítmica) que usa la puntuación. Estable respecto a tu referencia.
- ✅ **FC en reposo.** FC en reposo de los últimos 7 días: 53,9 lpm frente a 54,0 de referencia (-0,1 lpm). En línea con tu referencia.
- ⚠️ **Sueño.** Media de 7 noches: 8,1 h (necesidad configurada 7,5 h); 1 de 7 noches más de media hora por debajo; deuda acumulada 5,4 h (cuenta también el sueño diurno tras turno y descuenta las siestas registradas). El sueño es el principal factor de recuperación y de adaptación al entrenamiento.
- ✅ **Regularidad del sueño.** Hora de acostarte (mediana 00:44) con una variación típica de ±40 min en 14 noches; 3 turnos TN en los últimos 14 días. Un horario irregular reduce la calidad del sueño; con turnos rotativos es difícil, pero el ancla (hora de despertar o de la siesta) ayuda.
- ⚠️ **Distribución de la intensidad.** 13 de 36 sesiones con RPE registrado fueron de RPE ≥ 8 (36 %); 6 veces hubo dos días duros seguidos. Una parte alta de sesiones muy duras, sobre todo en días consecutivos, deja poco margen de recuperación y limita la mejora.
- ✅ **Respuesta a las sesiones duras.** HRV la mañana siguiente: 58 ms tras sesión de RPE ≥ 8 (n=11) frente a 50 ms tras las demás (n=7); diferencia +8 ms. Es una relación descriptiva con pocos días, no demuestra causa.
- ✅ **Fuerza.** Mejor valor registrado en 28 días: peso muerto 198 kg; sentadilla trasera 185 kg; sentadilla con safety bar 172 kg. Es un mínimo estimado (Epley sin RIR) o la carga máxima declarada: solo se comparan series con las mismas repeticiones.
- ⚠️ **Registro de sensaciones.** Sensaciones (fatiga, agujetas, estrés, ánimo, motivación) registradas en 0 de los últimos 14 días. Las sensaciones son el contraste más barato frente a los números del reloj: sin ellas, la app solo ve la parte objetiva. Además: 0 sesiones de 28 días sin RPE y HRV con dato en 14 de 14 días.

### Constancia semanal (últimas 4 semanas)

| Semana (lunes) | Sesiones | Días con actividad | sRPE |
|---|---|---|---|
| 09/11 | 12 | 5 | 2140 |
| 16/11 | 9 | 4 | 889 |
| 23/11 | 11 | 5 | 2228 |
| 30/11 | 13 | 4 | 2042 |

_La semana en curso está incompleta; compara solo semanas completas._

### Semana a semana

Última semana completa (lunes 23/11) frente a la anterior (lunes 16/11). La semana en curso (5 de 7 días, hoy incluido) se muestra aparte y no se compara. Son diferencias descriptivas, no explican causas.

| Métrica | Sem. 16/11 | Sem. 23/11 | Cambio | En curso | 4 semanas |
|---|---|---|---|---|---|
| HRV nocturna | 63 (7 d) | 63 (7 d) | ≈ ±0 ms (±0 %) | 57 (5 d) | `▁██▄` |
| FC en reposo | 52,1 (7 d) | 52,3 (7 d) | ≈ +0,1 lpm | 54,4 (5 d) | `█▁▁▅` |
| Sueño | 6,9 (7 d) | 6,8 (7 d) | ≈ −0,1 h | 7,3 (5 d) | `▇▂▁█` |
| Puntuación de sueño | 71 (7 d) | 73 (7 d) | ≈ +1 | 78 (5 d) | `▂▁▂█` |
| Sesiones | 9 | 11 | +2 | 13 |  |
| Días con actividad | 4 | 5 | +1 | 4 |  |
| sRPE total | 889 | 2228 | +1339 (+151 %) | 2042 | `█▁█▇` |

_Barras: ▁ valor más bajo, █ más alto de las últimas 4 semanas; «·» sin datos suficientes._

### Plan orientativo de 7 días

| Día | Turno | Sesión sugerida | Motivo |
|---|---|---|---|
| vie 04/12 | libre | 🟢 Suave / movilidad | ya has entrenado hoy |
| sáb 05/12 | libre | 🟡 Moderada | día libre +3 tras TN: en tu historial recuperas peor ese día (media 62,9, 8 días) |
| dom 06/12 | MT | 🟢 Suave / movilidad | turno largo: movilidad o descanso |
| lun 07/12 | TN | 🟡 Moderada | TN por la tarde: si entrenas, por la mañana y moderado |
| mar 08/12 | tras TN | 🛌 Descanso | día posterior a una TN: prioriza dormir |
| mié 09/12 | libre | 🔥 Exigente | día libre con margen para una sesión exigente |
| jue 10/12 | libre | 🟡 Moderada | día libre +3 tras TN: en tu historial recuperas peor ese día (media 62,9, 8 días) |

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

Traza: informe de tarde · ciclo 2026-12-04-0830-post-sleep · generado 04/12/2026 15:53 Europe/Madrid · certificado READY · sync_run_id 47302340222.
