"""Decisión operativa del día y registro de modelos.

En el repositorio conviven varias puntuaciones con escalas y propósitos
distintos. Este módulo declara explícitamente cuál es cada una (versión,
rol, regla) y deriva UNA decisión operativa con una regla conservadora:

* Modelo oficial: ``recovery_assessment_v2`` (política del repositorio),
  hasta que el v3 se valide frente al rendimiento real.
* Zona base = la MÁS CONSERVADORA entre el oficial (v2) y el v3 experimental (V9.56: antes «en sombra», pero ya limitaba).
* V8.19: el híbrido (que incorpora Garmin Training Readiness) es una
  salvaguarda que puede BAJAR la zona base un nivel (verde → ámbar,
  ámbar → rojo), pero ya no impone un rojo él solo. Motivo (backtest
  18/10–30/11, 24 mañanas): 6 de 7 rojos los forzó la regla «Garmin < 35»,
  con v2 en verde y sensaciones «algo cansado / como esperaba»; Garmin
  Training Readiness ya incluye la carga aguda, que la app cuenta aparte.
* V9.59: el híbrido pasa a solo informativo (decisión del usuario, 20/12); lo de abajo es historia.
* V9.22: el híbrido solo baja la zona si lo confirma una señal propia: la HRV
  (media de 7 días) por debajo de tu rango normal o la FC en reposo/nocturna
  claramente alta (z ≤ −1). Motivo (validación 17/10–19/12, 37 días): el
  híbrido no se relaciona con el esfuerzo relativo real (ρ = 0,02) y la
  decisión operativa tampoco (ρ = 0,06), mientras que v2 y v3 sí (−0,23 y −0,30).
* Orden de prudencia (de más a menos estricto): rojo → pendiente → ámbar →
  verde. Un rojo de cualquier modelo prevalece siempre; si ninguno es rojo y
  alguno está pendiente, sin datos o es de otro día, la decisión es "pendiente"
  (no autoriza intensidad alta).

Así una discrepancia entre modelos nunca produce una recomendación más
exigente que la del modelo más prudente.
"""
from __future__ import annotations

# Orden de prudencia (rojo, pendiente, ámbar, verde): el menor gana.
ORDER = {"red": 0, "unavailable": 1, "yellow": 2, "green": 3}
ZONE_ES = {"unavailable": "pendiente", "red": "rojo", "yellow": "ámbar", "green": "verde"}


# V9.69: qué hacer con cada parte de la clase según el color del día. El atleta no elige la sesión: la programa el box y la
# conoce esa mañana, así que «sin WOD» no le servía. Cambia solo el texto: el RPE máximo y el volumen siguen en
# ``readiness.GUIDANCE`` y la regla del rojo no se toca (se revisa a final de enero de 2027). Sustituye además a las reglas
# por tipo de sesión del informe, que en rojo decían RPE 4 cuando la decisión permite 6.
PARTS = ("Olímpicos", "Fuerza", "WOD", "Gimnásticos", "Técnica y bici suave")
_EASY = {
    "Olímpicos": "solo técnica con barra ligera, sin subir la carga.",
    "Fuerza": "la mitad de las series y carga ligera; nada pesado ni al fallo.",
    "WOD": "no a tope: la mitad de las rondas o del tiempo, con carga ligera y pudiendo hablar. Si no, 30–40 min de bici suave.",
    "Gimnásticos": "la variante fácil (ring row, dominada con goma) en series cortas, lejos del fallo.",
    "Técnica y bici suave": "sí, sin acabar cansado.",
}
BOARD = {
    "green": {
        "Olímpicos": "lo que marque la pizarra; si la barra va lenta en las aproximaciones, quédate en el 80 % de tu carga habitual.",
        "Fuerza": "las cargas de la pizarra, con al menos 1 repetición en reserva.",
        "WOD": "Rx si lo tienes; puedes apretar si el calentamiento responde.",
        "Gimnásticos": "tu variante habitual; parte las series antes del fallo.",
        "Técnica y bici suave": "sin límite especial.",
    },
    "yellow": {
        "Olímpicos": "una serie menos y hasta el 80 % de tu carga habitual, sin singles pesados.",
        "Fuerza": "una serie menos y un 10 % menos de carga; 2–3 repeticiones en reserva, nada al fallo.",
        "WOD": "un 20–30 % menos de repeticiones o de tiempo y un 10–20 % menos de carga; ritmo controlado, sin luchar contra el cap.",
        "Gimnásticos": "series de la mitad de tu máximo seguido; pasa a la variante fácil antes del fallo.",
        "Técnica y bici suave": "sí, sin buscar intensidad.",
    },
    "red": _EASY,
    "unavailable": _EASY,
}
CROSSFIT = {z: [f"{part}: {rows[part]}" for part in PARTS] for z, rows in BOARD.items()}
CROSSFIT["unavailable"] = ["Hasta tener los datos de hoy: como en rojo.", *CROSSFIT["unavailable"]]


def split_part(line) -> tuple[str | None, str]:
    """«WOD: no a tope…» → («WOD», «no a tope…»); una pauta de antes de V9.69 se queda entera."""
    part, sep, text = str(line or "").partition(": ")
    return (part, text) if sep and part in PARTS else (None, str(line or ""))


def _zone(status, state=None) -> str | None:
    if state == "pending":
        return "unavailable"
    s = str(status or "").lower()
    return s if s in ORDER else None


def model_registry(readiness_v3: dict, legacy: dict, daily_summary: dict, garmin_readiness,
                   today: str | None = None) -> list[dict]:
    ds = daily_summary or {}
    hybrid = ds.get("readiness_hybrid") or {}
    compat = ds.get("readiness_model") or {}
    v2_date = (legacy.get("current") or {}).get("date")
    ds_date = ds.get("date")
    v2_stale = bool(today and v2_date and v2_date != today)
    ds_stale = bool(today and ds_date and ds_date != today)
    registry = [
        {"id": "recovery_assessment_v2", "label": "Recuperación oficial",
         "version": legacy.get("methodology_version"), "role": "oficial", "used_in_decision": True,
         "score": legacy.get("score"), "zone": _zone(legacy.get("status"), legacy.get("state")),
         "state": legacy.get("state"), "confidence": legacy.get("confidence"),
         "rule": "85 menos penalizaciones por HRV, FC reposo, sueño (con < 6 h, solo las horas) y FC nocturna; salvaguardas de frescura."},
        {"id": "readiness_hybrid", "label": "Híbrido Garmin + local",
         "version": "V2.2", "role": "informativo", "used_in_decision": False,  # V9.59: decisión del usuario
         "score": hybrid.get("score"), "zone": _zone(hybrid.get("status")),
         "state": None, "confidence": hybrid.get("local_confidence"),
         "rule": "55 % Garmin Training Readiness + 45 % local; Garmin < 35 fuerza rojo."},
        {"id": "readiness_v3", "label": "Modelo experimental",
         "version": readiness_v3.get("model_version"), "role": "experimental (limita)", "used_in_decision": True,
         "score": readiness_v3.get("score"), "zone": readiness_v3.get("zone"),
         "state": readiness_v3.get("state"), "confidence": readiness_v3.get("confidence"),
         "rule": "Componentes continuos: HRV 7 días vs. rango normal, FC, sueño, estrés, carga y sensaciones."},
        {"id": "readiness_model", "label": "Modelo de compatibilidad",
         "version": "V2.2", "role": "compatibilidad", "used_in_decision": False,
         "score": compat.get("score"), "zone": _zone(compat.get("status")),
         "state": None, "confidence": compat.get("confidence"),
         "rule": "Puntuación heredada; el propio repo indica no usarla para decidir."},
        {"id": "garmin_training_readiness", "label": "Garmin Training Readiness",
         "version": "Garmin", "role": "contexto", "used_in_decision": False,
         "score": garmin_readiness, "zone": None, "state": None, "confidence": None,
         "rule": "Métrica propietaria (ya incluida en el híbrido); escala distinta, solo contexto."},
    ]
    # Un modelo de otro día no autoriza nada hoy: cuenta como sin datos (→ pendiente). Su puntuación
    # no se registra como de hoy; un rojo de ayer sí sigue limitando (criterio prudente).
    for m, stale, d in ((registry[0], v2_stale, v2_date), (registry[1], ds_stale, ds_date), (registry[3], ds_stale, ds_date)):
        if stale:
            m.update(stale_score=m["score"], stale_zone=m["zone"], score=None,
                     zone="red" if m["zone"] == "red" else None, state="desactualizado", stale_date=d)
    return registry


def operative_zone(zones: list) -> str:
    """Zona más prudente; un modelo sin datos cuenta como "pendiente", nunca anula un rojo."""
    effective = [z if z in ORDER else "unavailable" for z in zones] or ["unavailable"]
    return min(effective, key=lambda z: ORDER[z])


CARDIAC_Z_HIGH = -1.0  # FC en reposo/nocturna claramente por encima de tu mediana (z del componente, negativo = peor)


def corroboration(readiness_v3: dict) -> list[str]:
    """V9.22: señales propias que confirman un día peor (vacío si ninguna)."""
    comp = (readiness_v3 or {}).get("components") or {}
    hrv, card = comp.get("hrv") or {}, comp.get("cardiac") or {}
    out = []
    if hrv.get("band") == "suprimida":
        out.append("HRV de 7 días por debajo de tu rango normal")
    z = card.get("z")
    if isinstance(z, (int, float)) and not isinstance(z, bool) and z <= CARDIAC_Z_HIGH:
        out.append("FC en reposo o nocturna alta frente a tu mediana")
    return out


def apply_safeguard(base: str, hybrid_zone, corroborated: bool = True) -> str:
    """El híbrido baja la zona base como mucho un nivel y solo si lo confirma una señal propia (V9.22);
    sin dato, la decisión queda pendiente."""
    if hybrid_zone not in ORDER or hybrid_zone == "unavailable":
        return operative_zone([base, "unavailable"])
    if base == "unavailable":
        # Sin el oficial no hay nada que matizar: el rojo del híbrido se mantiene (criterio prudente).
        return "red" if hybrid_zone == "red" else base
    if base == "red" or ORDER[hybrid_zone] >= ORDER[base] or not corroborated:
        return base
    return "yellow" if base == "green" else "red"


def decision_zone(voting: list[dict]) -> str:
    """Zona operativa a partir de los modelos que votan (misma regla que operative_decision)."""
    base = operative_zone([m.get("zone") for m in voting if m.get("id") != "readiness_hybrid"])
    hybrid = next((m for m in voting if m.get("id") == "readiness_hybrid"), None)
    return apply_safeguard(base, hybrid.get("zone"), hybrid.get("corroborated", True)) if hybrid else base


def operative_decision(readiness_v3: dict, legacy: dict, daily_summary: dict,
                       garmin_readiness, guidance_table: dict, model_validated: bool,
                       today: str | None = None) -> dict:
    registry = model_registry(readiness_v3, legacy, daily_summary, garmin_readiness, today)
    signals = corroboration(readiness_v3)
    for m in registry:
        if m["id"] == "readiness_hybrid":
            m.update(corroborated=bool(signals), corroboration=signals)
    voting = [m for m in registry if m["used_in_decision"]]
    missing = [m["id"] for m in voting if m["zone"] is None]
    base_models = [m for m in voting if m["id"] != "readiness_hybrid"]
    base = operative_zone([m["zone"] for m in base_models])
    zone = decision_zone(voting)
    deciding = [m["id"] for m in voting if (m["zone"] or "unavailable") == zone]
    if zone != base and "readiness_hybrid" not in deciding:
        deciding.append("readiness_hybrid")
    v3_zone = readiness_v3.get("zone")
    divergence = []
    if v3_zone in ORDER and zone in ORDER and ORDER[v3_zone] > ORDER[zone]:
        divergence.append(f"El modelo experimental ({ZONE_ES[v3_zone]}) es más permisivo que la decisión ({ZONE_ES[zone]}); "
                          "se aplica la más conservadora.")
    # V9.59: el híbrido ya no decide (no ha demostrado anticipar tu esfuerzo, ρ +0,02); se muestra como información
    hyb = next((m for m in registry if m["id"] == "readiness_hybrid"), {})
    if hyb.get("zone") in ORDER and hyb.get("zone") != "unavailable" and zone in ORDER and ORDER[hyb["zone"]] < ORDER[zone]:
        divergence.append(f"El híbrido (Garmin + local) marca {ZONE_ES[hyb['zone']]}; es solo informativo y no cambia la zona.")
    if signals and zone in ("green", "yellow"):
        divergence.append(f"Aviso, sin cambiar la zona: {'; '.join(signals)}. Si además te notas cansado, ve a lo bajo de la pauta.")
    spread = [m["zone"] for m in voting if m["zone"] in ORDER]
    agreement = "total" if len(set(spread)) == 1 and not missing else "parcial"
    guidance = dict(guidance_table[zone])
    return {
        "zone": zone, "zone_es": ZONE_ES[zone], "guidance": guidance, "crossfit": CROSSFIT[zone],
        "official_model": "recovery_assessment_v2" if not model_validated else "readiness_v3",
        "rule": ("Zona operativa = la más conservadora entre el modelo oficial y el experimental. El híbrido (Garmin + local) "
                 "es solo informativo desde V9.59. Si tu HRV de 7 días está bajo tu rango o tu FC en reposo alta, sale un aviso "
                 "sin cambiar la zona. Si algún modelo está pendiente, sin datos o es de otro día, queda pendiente. Un rojo de "
                 "otro día sigue limitando hasta que llegue el dato de hoy."),
        "base_zone": base,
        "decided_by": deciding, "missing_models": missing,
        "agreement": agreement, "divergence": divergence,
        "registry": registry,
    }
