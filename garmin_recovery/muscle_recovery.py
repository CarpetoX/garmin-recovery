"""Margen para el tren inferior tras una serie o ejercicio de piernas muy duro (regla orientativa, sin validar).

El RPE global de una sesión puede ser moderado (7,5) aunque una serie de sentadilla haya sido casi máxima (9,5): la
recuperación general del día no mide esa fatiga muscular. Regla: un ejercicio de tren inferior con RPE >= 9 bloquea otra
sesión pesada de piernas 48 h; con RPE 8–8,9, 24 h. Solo usa el esfuerzo declarado por el atleta.

V9.60: la regla no saltaba. Buscaba ``rpe`` en el ejercicio, pero la hoja guarda ``top_set_rpe`` (la serie más dura), y
esperaba patrones (``olympic``, ``lunge``) que la app llama de otra forma. Ahora lee todos los nombres con los que se
apunta el esfuerzo y decide si es tren inferior con el catálogo de ejercicios, como el equilibrio semanal.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from . import muscle_load, weekly_checks
from .progression import _rir

LOWER_GROUPS = {"rodilla", "bisagra", "olimpico"}  # grupos del catálogo (weekly_checks.group)
LOWER_PATTERNS = {"squat", "hinge", "knee_flexion", "single_leg", "olympic_lift"}  # sin catalogar: muscle_load.classify
HARD, VERY_HARD = 8.0, 9.0


def _num(v):
    if isinstance(v, bool):
        return None
    try:
        return float(str(v).strip().replace(",", ".")) if v is not None else None
    except ValueError:
        return None


def is_lower(name, root: str | Path = ".") -> bool:
    """¿Carga el tren inferior? Manda el catálogo; si el ejercicio no está, la clasificación por nombre."""
    group = weekly_checks.group(name, root)
    return group in LOWER_GROUPS if group != "otro" else muscle_load.classify(name) in LOWER_PATTERNS


def effort(exercise: dict) -> float | None:
    """RPE más alto declarado para un ejercicio: el suyo, el de su serie más dura o el de cualquier serie.

    Si solo consta la reserva (RIR), RPE = 10 − RIR. Sin esfuerzo declarado, None: no se deduce del RPE de la sesión.
    """
    sets = [s for s in exercise.get("sets") or [] if isinstance(s, dict)]
    rpes = [_num(exercise.get(k)) for k in ("rpe", "top_set_rpe")] + [_num(s.get(k)) for s in sets for k in ("rpe", "set_rpe")]
    rpes = [r for r in rpes if r is not None and 0 <= r <= 10]
    if rpes:
        return max(rpes)
    rirs = [r for r in [_rir({"rir": exercise.get("top_set_rir")}), *map(_rir, sets)] if r is not None]
    return 10 - min(rirs) if rirs else None


def _exercises(detail):
    """Ejercicios de fuerza del Detalle JSON, también dentro de bloques; ni calentamientos ni técnica."""
    if not isinstance(detail, dict) or detail.get("type") in ("warmup", "skill"):
        return
    groups = [detail.get("exercises")]
    blocks = detail.get("blocks")
    groups += [b.get("exercises") for b in blocks if isinstance(b, dict)] if isinstance(blocks, list) else []
    for g in groups:
        for e in g if isinstance(g, list) else []:
            if isinstance(e, dict):
                yield e


def compute(crossfit: dict | None, today: str, lookback_days: int = 3, root: str | Path = ".") -> dict:
    cf = crossfit if isinstance(crossfit, dict) else {}
    t = date.fromisoformat(today)
    best = None
    for a in cf.get("activities") or []:
        if not isinstance(a, dict) or not a.get("date"):
            continue
        try:
            d = date.fromisoformat(str(a["date"])[:10])
        except ValueError:
            continue
        if d > t or (t - d).days > lookback_days:
            continue
        for b in a.get("manual_blocks") or []:
            for e in _exercises(b.get("detail_json") if isinstance(b, dict) else None):
                rpe, name = effort(e), str(e.get("name") or "").strip()
                if rpe is None or rpe < HARD or not name or not is_lower(name, root):
                    continue
                until = d + timedelta(days=2 if rpe >= VERY_HARD else 1)
                cand = {"until": until.isoformat(), "date": d.isoformat(), "exercise": name, "rpe": rpe,
                        "hours": 48 if rpe >= VERY_HARD else 24}
                if best is None or cand["until"] > best["until"] or (cand["until"] == best["until"] and rpe > best["rpe"]):
                    best = cand
    if best and best["until"] <= today:
        best = None  # el margen ya terminó
    return {"legs": best}


def note(legs: dict | None) -> str | None:
    if not legs:
        return None
    f = lambda v: f"{v:.1f}".replace(".", ",").replace(",0", "")  # noqa: E731
    u = legs["until"]
    return (f"{legs['exercise'].capitalize()} a RPE {f(legs['rpe'])} el {legs['date'][8:]}/{legs['date'][5:7]}: si la pizarra trae "
            f"piernas pesadas, baja la carga hasta el {u[8:]}/{u[5:7]} (margen orientativo de {legs['hours']} h, sin validar). "
            "Tren superior, técnica y bici suave, normal.")
