"""V9.12: aviso cuando un grupo muscular acumula sesiones pesadas seguidas.

Una sesión pesada para un grupo = un bloque de fuerza (``type: strength``) con RPE ≥ 7 y algún ejercicio con barra o
mancuernas de ese grupo. Si un grupo suma 2 o más días así en los últimos 4 (hoy incluido; halterofilia, 3), se avisa con las fechas
y los ejercicios tal como constan en la hoja. Es descriptivo: no mide fatiga ni da diagnósticos.
"""
from __future__ import annotations

from datetime import date, timedelta

from .exercise_catalog import canonical
from .muscle_load import classify, equipment_for

GROUPS = {
    "piernas": ("Piernas (sentadilla y zancadas)", {"squat", "single_leg"}),
    "posterior": ("Cadena posterior (peso muerto y femoral)", {"hinge", "knee_flexion"}),
    "halterofilia": ("Halterofilia", {"olympic_lift"}),
    "empuje": ("Empuje (press y banca)", {"horizontal_push", "vertical_push"}),
    "tiron": ("Tirón (dominadas y remo)", {"vertical_pull", "horizontal_pull"}),
}
HEAVY_RPE = 7
WINDOW_DAYS = 4
MIN_DAYS = {"halterofilia": 3}  # dos sesiones técnicas en 4 días son habituales; se avisa a partir de 3
FREE = {"barbell", "dumbbell_pair"}


def _num(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def heavy_days(crossfit: dict | None) -> dict[str, dict[str, set[str]]]:
    """{grupo: {fecha: {ejercicios}}} de las sesiones pesadas."""
    out: dict[str, dict[str, set[str]]] = {}
    for act in (crossfit or {}).get("activities") or []:
        if not isinstance(act, dict) or not act.get("date"):
            continue
        for block in act.get("manual_blocks") or []:
            d = block.get("detail_json") if isinstance(block, dict) else None
            if not isinstance(d, dict) or d.get("type") != "strength":
                continue
            rpe = _num(block.get("rpe") if block.get("rpe") is not None else d.get("rpe"))
            if rpe is None or rpe < HEAVY_RPE:
                continue
            for ex in d.get("exercises") or []:
                if not isinstance(ex, dict) or equipment_for(ex) not in FREE:
                    continue
                name = canonical(str(ex.get("name") or ""))
                pattern = classify(name)
                for key, (_, patterns) in GROUPS.items():
                    if pattern in patterns:
                        out.setdefault(key, {}).setdefault(str(act["date"])[:10], set()).add(name)
    return out


def alerts(crossfit: dict | None, today: str) -> list[dict]:
    t = date.fromisoformat(today)
    start = (t - timedelta(days=WINDOW_DAYS - 1)).isoformat()
    out = []
    for key, days in heavy_days(crossfit).items():
        recent = sorted(d for d in days if start <= d <= today)
        if len(recent) >= MIN_DAYS.get(key, 2):
            out.append({"group": key, "label": GROUPS[key][0], "days": recent, "window_days": WINDOW_DAYS,
                        "exercises": {d: sorted(days[d]) for d in recent}})
    out.sort(key=lambda a: (-len(a["days"]), a["group"]))
    return out
