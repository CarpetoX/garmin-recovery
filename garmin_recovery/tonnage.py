"""V9.80: los kilos de la aproximación y de la barra vacía, con la misma regla en toda la app.

Las series de aproximación van en ``warmup_sets`` y no en ``sets``, para que no cuenten como series efectivas, marcas ni
1RM. Hasta la V9.79 tampoco sumaban kilos, mientras que en las sesiones de fuerza dictadas serie a serie sí sumaban. Y la
barra vacía contaba en el total semanal de fuerza, pero no en las tarjetas ni en el informe. Decisión del atleta
(28/12/2026): todo lo que levanta suma kilos. Solo cambian los kilos.

V9.81: lo hecho a una pierna o a un brazo suma los dos lados (``sides``). Antes, el historial de cada ejercicio y el
informe contaban uno solo cuando las repeticiones se apuntan por lado.

Puro: no lee ficheros ni reloj. No inventa: una serie sin repeticiones o sin carga no suma.
"""
from __future__ import annotations

import math

NOT_REPS = {"failed_reps"}
LIMBS = ("side", "leg", "arm")


def _num(v) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        n = float(str(v).replace(",", "."))
    except ValueError:
        return None
    return n if math.isfinite(n) and n > 0 else None


def _reps(s: dict) -> float | None:
    r = _num(s.get("reps"))
    if r is not None:
        return r
    parts = [_num(v) for k, v in s.items() if k.endswith("_reps") and k not in NOT_REPS]  # complex con cada movimiento aparte
    return sum(p for p in parts if p) or None


def sides(s, ex=None) -> int:
    """Por cuánto multiplicar una serie: 2 si sus repeticiones son de un solo lado y se hicieron los dos; si no, 1.

    Hay series que ya cuentan los dos lados y no se doblan: las repeticiones son el total (16 zancadas, ``reps_per_leg`` 8)
    o lo es el número de series (8 series, ``count_per_leg`` 4). Una máquina con carga total de los dos lados tampoco."""
    s, ex = (x if isinstance(x, dict) else {} for x in (s, ex))
    count = _num(s.get("count")) or 1
    if any((_num(s.get(f"count_per_{k}")) or count) < count for k in LIMBS):
        return 1
    per = next((n for n in (_num(s.get(f"reps_per_{k}")) for k in LIMBS) if n), None)
    if per is None:  # registros antiguos: el ejercicio dice «reps_per_arm: true»
        return 2 if any(ex.get(f"reps_per_{k}") is True for k in LIMBS) else 1
    both = (_num(s.get("side_count")) or 0) >= 2 or str(ex.get("side_assignment") or "").startswith("both_")
    return 2 if both and _reps(s) == per else 1


def set_kg(s, ex=None) -> float:
    """Repeticiones × carga × veces que se repite la serie, con los dos lados si se hizo a uno (``ex``: su ejercicio)."""
    if not isinstance(s, dict):
        return 0.0
    load, reps = _num(s.get("load_kg")) or _num(s.get("weight_kg")), _reps(s)
    if load is None or reps is None:
        return 0.0
    return load * reps * (_num(s.get("count")) or 1) * sides(s, ex)


def _list(ex, key: str) -> list:
    raw = ex.get(key) if isinstance(ex, dict) else None
    return raw if isinstance(raw, list) else []


def warmup_kg(ex) -> float:
    """Kilos de las series de aproximación (``warmup_sets``), incluida la barra vacía."""
    return sum(set_kg(s, ex) for s in _list(ex, "warmup_sets"))


def empty_bar_kg(ex) -> float:
    """Kilos de las series con la barra vacía apuntadas entre las efectivas (``bar_empty``)."""
    return sum(set_kg(s, ex) for s in _list(ex, "sets") if isinstance(s, dict) and s.get("bar_empty"))


def extra_kg(ex) -> float:
    """Lo que falta por sumar a las series efectivas: aproximación y barra vacía."""
    return warmup_kg(ex) + empty_bar_kg(ex)


def exercise_kg(ex) -> float:
    """Kilos de un ejercicio. ``verified_volume_kg`` son sus series efectivas: se le suma la aproximación y, si se apuntó
    sin ella, la barra vacía."""
    if not isinstance(ex, dict):
        return 0.0
    verified = _num(ex.get("verified_volume_kg"))
    sets = _list(ex, "sets") or _list(ex, "working_sets")
    if verified is None:
        return sum(set_kg(s, ex) for s in sets) + warmup_kg(ex)
    bar = empty_bar_kg(ex)
    without_bar = sum(set_kg(s, ex) for s in sets) - bar
    return verified + warmup_kg(ex) + (bar if bar and abs(verified - without_bar) < 1 else 0.0)


def exercises(detail) -> list[dict]:
    """Los ejercicios de una sesión, estén en ``exercises``, en ``blocks`` o sueltos en el propio detalle."""
    if not isinstance(detail, dict):
        return []
    out = [e for e in _list(detail, "exercises") if isinstance(e, dict)]
    if not out and _list(detail, "sets") and detail.get("type") != "skill":
        out.append(detail)
    for b in _list(detail, "blocks"):
        if isinstance(b, dict):
            inner = [e for e in _list(b, "exercises") if isinstance(e, dict)]
            out += inner or ([b] if _list(b, "sets") or _list(b, "working_sets") else [])
    return out
