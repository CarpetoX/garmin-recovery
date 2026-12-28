"""V9.66: estimar un WOD con el historial del atleta. Funciones puras, solo biblioteca estándar.

Un WOD continuo (por tiempo, por rondas o AMRAP) se convierte en segundos: cantidad de cada movimiento × sus segundos de
partida. De los WOD anteriores se aprenden un factor personal (cuánto tarda de verdad, con descansos y cambios) y un ajuste
por movimiento; con pocos datos manda el valor de partida. No entran EMOM, intervalos con descanso ni WOD sin un resultado
claro.

V9.72: los WOD por parejas a repartir (trabaja uno mientras el otro descansa) se estiman aparte, con lo que tardaría él solo
y cuánto les cunde ir en pareja, que sale de los que ya ha hecho así. No cuentan para su ritmo ni para el marcador. En el
chat se añade {"team": "parejas", "split": "a repartir"} y, si el compañero va más lento o más rápido, "partner_pace": 1.2 o 0.8.

Marcador de aciertos: cada WOD se estima solo con los anteriores y se compara con lo que hizo. En el rango caben 8 de cada
10 errores ya vistos. Los tiempos de partida y la regla de la carga quedaron fijados el 22/12/2026, conociendo ya esos WOD:
la prueba limpia son los que haga desde ``CLEAN_FROM``.

Desde el chat, con la foto de la pizarra (sin argumentos enseña el marcador):

    python -m garmin_recovery.wod_estimate '{"format": "AMRAP", "duration_minutes": 12, "prescribed_round":
        [{"name": "wall ball", "reps": 20, "load_kg": 9}, {"name": "chest to bar", "reps": 10}]}'
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

from .wod_compare import _plain

# (clave, nombre, patrón, segundos por repetición, kg de referencia). Orientativos, para un atleta intermedio. El orden manda.
_DB = r"(\bdb\b|dumbbell|mancuerna|\bkb\b|kettlebell)"
MOVES = [
    ("burpee_pull", "burpee pull-up", r"burpee.*(pull|dominada|muscle)", 6.5, None),
    ("burpee_box", "burpee box jump", r"burpee.*(box|cajon)", 6.0, None),
    ("burpee", "burpee", r"burpee", 4.5, None),
    ("high_pull", "sumo deadlift high pull", r"high pull|sdhp", 2.0, 24),
    ("swing", "swing", r"swing", 2.1, 24),
    ("wall_walk", "wall walk", r"wall ?walk", 10.0, None),
    ("hspu", "handstand push-up", r"hspu|handstand push|flexion.*pino", 2.5, None),
    ("devil_press", "devil press", r"devil", 5.0, 22.5),
    ("man_maker", "man maker", r"man ?maker", 9.0, 22.5),
    ("db_clean_oh", "clean y hombro con mancuerna", rf"{_DB}.*clean.*(s2oh|shoulder|jerk|overhead)|clean.*(jerk|s2oh).*{_DB}", 3.0, 22.5),
    ("db_clean", "hang clean con mancuerna", rf"{_DB}.*clean|clean.*{_DB}", 1.8, 22.5),
    ("db_snatch", "snatch con mancuerna", rf"{_DB}.*snatch|snatch.*{_DB}", 2.3, 22.5),
    ("db_thruster", "thruster con mancuerna", rf"({_DB}|single arm|alterno).*thruster|thruster.*{_DB}", 2.8, 22.5),
    ("db_push_press", "push press con mancuerna", rf"{_DB}.*(press|jerk|s2oh|overhead(?!\s*squat))|(press|jerk|s2oh).*{_DB}", 1.8, 22.5),
    ("db_deadlift", "peso muerto con mancuernas", rf"{_DB}.*(deadlift|peso muerto)|(deadlift|peso muerto).*{_DB}", 2.0, 45),
    ("step_up", "step up", r"step ?(up|over)", 3.1, None),
    ("cluster", "cluster", r"cluster", 6.0, 50),
    ("squat_snatch", "squat snatch", r"squat snatch", 6.0, 50),
    ("snatch", "power snatch", r"snatch|arrancada", 2.6, 35),
    ("thruster", "thruster", r"thruster", 2.5, 40),
    ("clean_jerk", "clean & jerk", r"(clean|cargada).*(jerk|envion|s2oh|overhead)", 5.0, 60),
    ("squat_clean", "squat clean", r"squat clean", 4.5, 60),
    ("clean", "power clean", r"clean|cargada", 2.6, 47),
    ("deadlift", "peso muerto", r"deadlift|peso muerto", 2.3, 80),
    ("bench", "press de banca", r"bench|banca", 2.2, 60),
    ("push_press", "push press o jerk", r"push press|jerk|shoulder to overhead|s2oh|envion", 2.0, 50),
    ("press", "press de hombro", r"(strict|shoulder|military) press|press (militar|estricto)", 2.0, 40),
    ("muscle_up", "muscle-up", r"muscle ?up|\bbmu\b|\brmu\b", 4.0, None),
    ("c2b", "chest to bar", r"chest ?to ?bar|c2b|\bctb\b", 2.2, None),
    ("rope_climb", "subida a la cuerda", r"rope ?climb|trepa|subida.*cuerda", 12.0, None),
    ("pull_up", "dominada", r"pull ?up|dominada|butterfly", 1.55, None),
    ("t2b", "toes to bar", r"toes ?to ?(bar|ring)|t2b|ttb|knees? ?to ?elbow", 2.2, None),
    ("box_jump", "box jump", r"box ?jump|cajon", 2.8, None),
    ("wall_ball", "wall ball", r"wall ?ball", 2.4, 9),
    ("lunge", "zancada", r"lunge|zancada", 1.8, 22.5),
    ("pistol", "pistol", r"pistol", 2.6, None),
    ("bar_squat", "sentadilla con barra", rf"^(?!.*{_DB}).*?((front|back|overhead) ?squat|\bohs\b|sentadilla (frontal|trasera|con barra))", 3.0, 60),
    ("air_squat", "sentadilla sin peso", r"air ?squat|sentadillas? (al aire|libres?|sin peso)", 1.3, None),
    ("squat", "sentadilla goblet", r"squat|sentadilla", 2.2, 22.5),
    ("ghd", "GHD sit-up", r"\bghd\b", 3.0, None),
    ("sit_up", "abdominales", r"sit ?up|abdominal|v ?(sit|up)|tuck ?up", 2.05, None),
    ("dip", "fondos", r"\bdips?\b|fondos", 2.0, None),
    ("ring_row", "remo en anillas", r"ring row|remo.*anilla", 1.8, None),
    ("push_up", "flexiones", r"push ?up|flexion", 1.4, None),
    ("double_under", "double under", r"double ?under|\bdu\b", 0.6, None),
    ("single_under", "comba simple", r"single ?under|comba", 0.45, None),
]
# (clave, nombre, patrón, segundos por metro, segundos por caloría)
CARDIO = [("run", "carrera", r"carrera|\brun|correr", 0.29, None), ("row", "remo", r"\bremo|\brow", 0.24, 3.2),
          ("ski", "SkiErg", r"ski", 0.26, 3.4), ("bike", "bici", r"bike|bici|assault|echo", 0.10, 2.6),
          ("farmer", "farmer carry", r"farmer|carry", 0.55, None), ("hs_walk", "caminar en pino", r"handstand walk|pino", 1.2, None),
          ("lunge", "zancada", r"lunge|zancada", 1.5, None), ("machine", "calorías", r"calor|maquina|\bcal\b", None, 3.0)]
NAMES = {c[0]: c[1] for c in CARDIO} | {m[0]: m[1] for m in MOVES}
BARBELL = {"squat_snatch", "snatch", "thruster", "cluster", "clean_jerk", "squat_clean", "clean", "deadlift", "push_press", "press", "bench",
           "bar_squat"}
LOAD_CLAMP = (0.6, 2.2)
PRIOR_K, SD_K, SD_MOVE, NOISE = 1.4, 0.4, 0.35, 0.10   # factor personal, cuánto puede variar por movimiento y ruido de un WOD
MIN_WODS = 8                    # sin 8 WOD anteriores no se estima
RANGE_Q, RANGE_MIN, RANGE_DEFAULT = 0.80, 0.12, 0.30
SIMILAR_MIN = 0.30              # parte del tiempo que dos WOD comparten para decir que se parecen
CLEAN_FROM = "2026-12-23"       # WOD posteriores a fijar los tiempos de partida
UNFINISHED = "sin terminar, "
SHARED = "a repartir"
PAIR_START = 0.60               # por parejas, parte de lo que tardaría solo: fijado el 24/12/2026 con sus dos primeros; cuenta como uno más
INTERVALS = re.compile(r"emom|\be\d+ ?mo|cada \d|descanso|\d ?x ?amrap|amrap ?x ?\d|\bx ?\d+\b|acumulado|tabata")


# ------------------------------------------------------------------ leer un WOD
def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 else None


def _words(name) -> str:
    return _plain(str(name or "").replace("_", " ")).replace("-", " ")


def _load_factor(key: str, load, ref) -> float:
    """Más peso, más tiempo por repetición: casi proporcional con barra, menos con mancuerna, kettlebell o balón."""
    return min(LOAD_CLAMP[1], max(LOAD_CLAMP[0], (load / ref) ** (0.9 if key in BARBELL else 0.5))) if load and ref else 1.0


def movement(name) -> tuple[str, float, float | None] | None:
    """(clave, segundos por repetición, kg de referencia) o None si no se reconoce."""
    p = _words(name)
    return next(((k, s, ref) for k, _, rx, s, ref in MOVES if re.search(rx, p)), None)


def line(item: dict, reps=None) -> dict | None:
    """Una línea del WOD ({name, reps | distance_m | calories, load_kg}) en segundos de partida; None si no se reconoce."""
    name, dist, cal = item.get("name"), _num(item.get("distance_m")), _num(item.get("calories"))
    if dist or cal:
        c = next((c for c in CARDIO if re.search(c[2], _words(name)) and c[3 if dist else 4]), None)
        return {"key": c[0], "qty": dist or cal, "unit": "m" if dist else "cal", "sec": (dist or cal) * c[3 if dist else 4]} if c else None
    n, m = _num(reps if reps is not None else item.get("reps")), movement(name)
    if not n or not m:
        return None
    return {"key": m[0], "qty": n, "unit": "reps", "sec": n * m[1] * _load_factor(m[0], _num(item.get("load_kg")), m[2])}


def _lines(d: dict) -> list[dict]:
    """Las líneas del WOD: lo que hizo en cada ronda si cambió algo; si no, lo que pedía."""
    got = next((d[k] for k in ("performed_round", "prescribed_round", "exercises", "prescribed") if isinstance(d.get(k), list) and d[k]), [])
    return [x for x in got if isinstance(x, dict) and x.get("name")]


def _work(items: list[dict | None]) -> dict | None:
    """Segundos de partida por movimiento; None si falta reconocer alguna línea."""
    if not items or any(x is None for x in items):
        return None
    out: dict[str, float] = {}
    for x in items:
        out[x["key"]] = out.get(x["key"], 0.0) + x["sec"]
    return out


def plan(detail: dict) -> dict:
    """Lo que pide el WOD: {"kind": "amrap" | "time", "round": líneas en orden, "n": rondas, "limit": segundos o None, "unknown": [...]}.

    Con un esquema (21-15-9) toda la secuencia va en ``round`` y ``n`` es 1."""
    d, fmt, lines = detail, _plain(detail.get("format")), _lines(detail)
    amrap = "amrap" in fmt
    m = re.search(r"amrap ?(\d+)", fmt)
    limit = ((_num(d.get("duration_minutes")) or (float(m.group(1)) if m else 0)) * 60 if amrap else
             _num(d.get("time_cap_seconds")) or (_num(d.get("time_cap_minutes")) or 0) * 60) or None
    m = re.search(r"(\d+) ?(?:x\b|rft|rounds?|rondas?)", fmt)
    n = 1 if amrap else int(_num(d.get("rounds")) or (float(m.group(1)) if m else 1))
    m = re.search(r"\d+(?:-\d+){1,}", fmt)
    common = d.get("prescribed_rounds") if isinstance(d.get("prescribed_rounds"), list) else [int(x) for x in m.group(0).split("-")] if m else []
    free = [x for x in lines if not any(_num(x.get(k)) for k in ("reps", "distance_m", "calories")) and not isinstance(x.get("reps_scheme"), list)]
    schemes = [x["reps_scheme"] for x in lines if isinstance(x.get("reps_scheme"), list)]
    sets = max([len(s) for s in schemes] + ([len(common)] if free else []) + [0])
    items, unknown = [], []
    for i in range(sets or 1):
        for x in lines:
            s = x.get("reps_scheme") if isinstance(x.get("reps_scheme"), list) else common if x in free else None
            if s is not None and i >= len(s):
                continue
            got = line(x, s[i] if s is not None else None)
            if got:
                items.append(got | {"name": str(x["name"])})
            elif str(x["name"]) not in unknown:
                unknown.append(str(x["name"]))
    return {"kind": "amrap" if amrap else "time", "round": items, "n": 1 if sets else max(1, n), "limit": limit, "unknown": unknown}


def _partial(perf: dict) -> list[dict]:
    p = perf.get("partial_round") or perf.get("partial") or []
    p = [x for x in p if isinstance(x, dict)] if isinstance(p, list) else []
    if not p and _num(perf.get("extra_distance_m")):
        p = [{"name": perf.get("extra_exercise"), "distance_m": perf["extra_distance_m"]}]
    return p


def _extra(perf: dict) -> float:
    x = perf.get("extra_reps")
    return sum(v for v in x.values() if _num(v)) if isinstance(x, dict) else _num(x) or 0


def _done(detail: dict, perf: dict) -> dict | None:
    """Trabajo hecho, en segundos de partida por movimiento."""
    lines = _lines(detail)

    def line_of(total):
        """La línea del WOD a la que corresponde un total («thruster» → «thruster alterno con mancuerna»)."""
        key, words = (movement(total) or ("",))[0], set(_words(total).split())
        same = [x for x in lines if (movement(x["name"]) or ("",))[0] == key]
        near = [x for x in lines if words <= set(_words(x["name"]).split())]
        return (same or near or [None])[0]

    items = []
    for k, v in (perf.get("totals") if isinstance(perf.get("totals"), dict) else {}).items():
        n, k = _num(v), str(k)
        if not n or k.endswith("_kg") or k.startswith("calories"):
            continue
        if k.endswith("_reps"):
            x = line_of(k[:-5]) or {"name": k[:-5]}
            items.append(line({"name": x["name"], "reps": n, "load_kg": x.get("load_kg")}))
        elif k.endswith("_m"):
            items.append(line({"name": k[:-2], "distance_m": n}))
        elif k.endswith("_cal"):
            items.append(line({"name": k[:-4], "calories": n}))
    if items:
        return _work(items)
    rounds = _num(perf.get("rounds_complete"))
    if rounds and lines:
        items = [line(x, (_num(x.get("reps")) or 0) * rounds or None) if not (x.get("distance_m") or x.get("calories")) else
                 line(x | {k: x[k] * rounds for k in ("distance_m", "calories") if _num(x.get(k))}) for x in lines]
        part, left = _partial(perf), _extra(perf)
        by = {_plain(x["name"]): x.get("load_kg") for x in lines}
        items += [line({"load_kg": by.get(_plain(x.get("name") or "")), **x}) for x in part]
        for x in lines if left and not part else []:  # repeticiones sueltas sin desglose: por el orden de la ronda
            q = min(left, _num(x.get("reps")) or 0)
            if q:
                items.append(line(x, q))
                left -= q
        return _work(items)
    if perf.get("completed") is True:
        p = plan(detail)
        return None if p["unknown"] else _work(p["round"] * p["n"])
    return None


def mmss(sec: float) -> str:
    s = int(round(sec))
    return f"{s // 60}:{s % 60:02d}"


def _progress_text(rounds: float, part: list[tuple[str, float]]) -> str:
    """«6 rondas + 200 m + 12 reps»."""
    out = [f"{rounds:g} {'ronda' if rounds == 1 else 'rondas'}"]
    for unit in ("m", "cal", "reps"):
        q = sum(v for u, v in part if u == unit)
        if q:
            out.append(f"{q:g} {'rep' if unit == 'reps' and q == 1 else unit}")
    return " + ".join(out)


def _result_text(perf: dict, kind: str, sec: float) -> str:
    """Lo que hizo: «10:18», «7 rondas + 2 reps», «sin terminar, 4 rondas + 6 reps»."""
    if kind == "time":
        return mmss(sec)
    rounds = next((perf[k] for k in ("rounds_complete", "rounds_completed") if isinstance(perf.get(k), (int, float))), None)
    if rounds is not None:
        part = [("m", x["distance_m"]) if _num(x.get("distance_m")) else ("cal", x["calories"]) if _num(x.get("calories")) else
                ("reps", _num(x.get("reps")) or 0) for x in _partial(perf)]
        if not any(u == "reps" and v for u, v in part):
            part.append(("reps", _extra(perf)))
        txt = _progress_text(rounds, part)
    else:
        n = _num(perf.get("reps_done")) or _num(perf.get("total_reps"))
        txt = f"{n:g} reps" if n else "sin detalle"
    return txt if kind == "amrap" else UNFINISHED + txt


def shared(d: dict) -> bool:
    """Por parejas y todo a repartir: trabaja uno mientras el otro descansa. No vale lo que hacen a la vez ni un equipo mayor."""
    lines = _lines(d)
    return "pareja" in _plain(d.get("team")) and bool(lines) and all(_plain(x.get("split") or d.get("split")) == SHARED for x in lines)


def _excluded(d: dict, title: str, pairs: bool = False) -> str | None:
    """Por qué un WOD no se puede estimar así (None si se puede). ``pairs``: con la cuenta por parejas."""
    t, fmt = _plain(title), _plain(d.get("format"))
    several = d.get("team") or d.get("partner_workout") or "pareja" in t + fmt or "equipo" in t + fmt
    if (not shared(d)) if pairs else several:
        return "es por equipos, o por parejas sin ser todo a repartir"
    if INTERVALS.search(fmt) or any(d.get(k) for k in ("interval_seconds", "rest_seconds", "work_seconds", "intervals_per_round")):
        return "lleva intervalos o descansos marcados"
    return None


def parse(detail: dict | None, title: str = "", pairs: bool = False) -> dict | None:
    """Un WOD registrado → {"seconds", "work", "kind", "result", "detail"} o None si no sirve de referencia."""
    d = detail if isinstance(detail, dict) else {}
    perf = d.get("performed") if isinstance(d.get("performed"), dict) else {}
    if d.get("type") != "metcon" or _excluded(d, title, pairs):
        return None
    if pairs:
        perf = {k: v for k, v in perf.items() if k != "totals"}  # los totales son solo su parte; las rondas, de los dos
    finish = _num(d.get("finish_time_seconds")) or _num(perf.get("finish_time_seconds"))
    p = plan(d)
    if finish:
        kind, sec = "time", finish
    elif p["kind"] == "amrap" and p["limit"]:
        if not (_partial(perf) or _extra(perf) or perf.get("extra_reps") == 0):
            return None  # no consta hasta dónde llegó en la última ronda
        kind, sec = "amrap", p["limit"]
    elif p["limit"] and perf.get("completed") is False:
        kind, sec = "cap", p["limit"]
    else:
        return None
    work = _done(d, perf)
    if not work:
        return None
    return {"seconds": float(sec), "work": work, "kind": kind, "result": _result_text(perf, kind, sec), "detail": d}


def load_history(root: str | Path, unknown: list | None = None, pairs: bool = False) -> list[dict]:
    """Los WOD de la hoja que sirven de referencia (training_feedback.json), de más antiguo a más reciente.

    En ``unknown`` se apuntan los movimientos que no reconoce, para preguntarlos en vez de dejar fuera el WOD sin decirlo.
    Con ``pairs``, los que hizo por parejas a repartir, en lugar de los individuales."""
    try:
        rows = json.loads((Path(root) / "training_feedback.json").read_text(encoding="utf-8")).get("source_rows_AH") or []
    except (OSError, ValueError, AttributeError):
        return []
    out = []
    for i, r in enumerate(rows):
        try:
            d = json.loads(r.get("Detalle JSON") or "{}")
            p = parse(d, r.get("Actividad") or "", pairs)
            if p is None and unknown is not None and d.get("type") == "metcon" and not _excluded(d, r.get("Actividad") or "", pairs):
                unknown += [x for x in plan(d)["unknown"] if x not in unknown]
        except (ValueError, AttributeError, TypeError, KeyError):
            continue  # una fila rara no deja al resto sin estimación
        if p:
            out.append(p | {"date": str(r.get("Fecha") or "")[:10], "title": str(r.get("Actividad") or ""), "order": i,
                            "activity_id": str(r.get("ID actividad") or ""), "rpe": _num(p["detail"].get("rpe"))})
    return sorted(out, key=lambda x: (x["date"], x["order"]))


# ------------------------------------------------------------------ aprender de los WOD anteriores
def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Eliminación de Gauss con pivote (la ligadura hace que la matriz siempre tenga solución)."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            if f:
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (m[r][n] - sum(m[r][k] * x[k] for k in range(r + 1, n))) / m[r][r]
    return x


def fit(history: list[dict]) -> dict:
    """Factor personal (``k``) y ajuste de cada movimiento, con mínimos cuadrados sobre el error relativo y ligadura a los
    valores de partida. ``seen``: en cuántos de esos WOD sale cada movimiento."""
    keys = sorted({k for w in history for k in w["work"]})
    n = len(keys) + 1
    pen = [1 / SD_K ** 2] + [1 / SD_MOVE ** 2] * len(keys)
    a = [[pen[i] if i == j else 0.0 for j in range(n)] for i in range(n)]
    b = [PRIOR_K * pen[0]] + [0.0] * len(keys)
    for w in history:
        x = [sum(w["work"].values()) / w["seconds"]] + [w["work"].get(k, 0.0) / w["seconds"] for k in keys]
        for i in range(n):
            if x[i]:
                b[i] += x[i] / NOISE ** 2
                for j in range(n):
                    a[i][j] += x[i] * x[j] / NOISE ** 2
    s = _solve(a, b)
    return {"k": s[0], "moves": dict(zip(keys, s[1:], strict=True)), "n": len(history),
            "seen": {k: sum(k in w["work"] for w in history) for k in keys}}


def pace(model: dict, key: str) -> float:
    return max(0.3, model["k"] + model["moves"].get(key, 0.0))


def seconds_for(work: dict, model: dict) -> float:
    return sum(v * pace(model, k) for k, v in work.items())


def spread(errors: list[float]) -> float:
    """Medio ancho del rango (en logaritmo): 8 de cada 10 errores anteriores quedan dentro."""
    if len(errors) < 5:
        return RANGE_DEFAULT
    e = sorted(abs(x) for x in errors)
    return max(RANGE_MIN, e[min(len(e) - 1, math.ceil(RANGE_Q * len(e)) - 1)])


def overlap(a: dict, b: dict) -> float:
    """Parte del tiempo que comparten dos WOD (0–1), por movimientos."""
    ta, tb = sum(a.values()), sum(b.values())
    return sum(min(v / ta, b.get(k, 0.0) / tb) for k, v in a.items()) if ta and tb else 0.0


def similar_seconds(work: dict, history: list[dict]) -> float:
    """La regla sencilla: el ritmo de sus WOD, con más peso cuanto más se parecen."""
    ws = [(overlap(work, h["work"]) + 0.15, h["seconds"] / sum(h["work"].values())) for h in history]
    return sum(work.values()) * sum(w * r for w, r in ws) / sum(w for w, _ in ws)


# ------------------------------------------------------------------ estimar
def _times(p: dict, k: float) -> dict:
    """El mismo WOD, con ``k`` veces el tiempo."""
    return p | {"round": [x | {"sec": x["sec"] * k} for x in p["round"]]}


def _at(p: dict, model: dict) -> str:
    """Resultado de un WOD al ritmo aprendido."""
    sec = [x["sec"] * pace(model, x["key"]) for x in p["round"]]
    one, limit = sum(sec), p["limit"]
    if p["kind"] == "time" and (not limit or one * p["n"] <= limit):
        return mmss(one * p["n"])
    rounds, t = divmod(limit, one)
    part = []
    for x, s in zip(p["round"], sec, strict=True):
        q = x["qty"] * min(1.0, t / s)
        part.append((x["unit"], (10 * math.floor(q / 10 + 1e-9) if x["unit"] == "m" else math.floor(q + 1e-9))))
        t -= s
        if t <= 0:
            break
    if p["kind"] == "amrap" or p["n"] > 1:
        txt = _progress_text(int(rounds), part)
    elif all(x["unit"] == "reps" for x in p["round"]):
        txt = f"{sum(v for _, v in part):g} de {sum(x['qty'] for x in p['round']):g} reps"
    else:
        txt = f"{round(limit / one * 100)} % del WOD"
    return txt if p["kind"] == "amrap" else UNFINISHED + txt


def _range(p: dict, model: dict, half: float) -> str:
    """El rango, redondeado: «de 5,5 a 9,5 rondas», «de 7:30 a 12:10», «de 9:30 a quedarte en el 72 %»."""
    one, limit = sum(x["sec"] * pace(model, x["key"]) for x in p["round"]), p["limit"]
    fast, slow = one * math.exp(-half), one * math.exp(half)
    if p["kind"] == "amrap":
        a, b = (f"{round(limit / x * 2) / 2:g}".replace(".", ",") for x in (slow, fast))
        return f"de {a} a {b} rondas"
    done = [None if limit and x * p["n"] > limit else mmss(10 * round(x * p["n"] / 10)) for x in (fast, slow)]
    pct = [round(limit / (x * p["n"]) * 100) if limit else None for x in (fast, slow)]
    if done[1]:
        return f"de {done[0]} a {done[1]}"
    return f"de {done[0]} a quedarte en el {pct[1]} %" if done[0] else f"sin terminar, del {pct[1]} al {pct[0]} %"


def forecast(p: dict, model: dict, half: float) -> dict:
    """Estimación central y rango (vacíos si al WOD le falta algún dato)."""
    if not p["round"] or p["unknown"] or (p["kind"] == "amrap" and not p["limit"]):
        return {"estimate": None, "range": None}
    return {"estimate": _at(p, model), "range": _range(p, model, half)}


def _outcome(w: dict, model: dict, half: float, k: float = 1.0) -> dict:
    """Un WOD ya hecho frente a lo estimado. ``error`` = ln(real / estimado): positivo, tardó más (o hizo menos)."""
    est = seconds_for(w["work"], model) * k
    err = math.log(w["seconds"] / est)
    return {**w, "expected": est, "error": err, "half": half, "hit": abs(err) <= half, "faster_pct": round((est / w["seconds"] - 1) * 100),
            **forecast(_times(plan(w["detail"]), k), model, half)}


def backtest(history: list[dict]) -> list[dict]:
    """Cada WOD estimado solo con los anteriores."""
    out = []
    for i in range(MIN_WODS, len(history)):
        w, past = history[i], history[:i]
        out.append(_outcome(w, fit(past), spread([x["error"] for x in out]))
                   | {"similar_error": math.log(w["seconds"] / similar_seconds(w["work"], past))})
    return out


# ------------------------------------------------------------------ por parejas, a repartir
def _partner(d: dict) -> float:
    """Cuánto cambia el tiempo según el compañero (1,2: tarda un 20 % más que él), que hace la mitad."""
    return 1 + ((_num(d.get("partner_pace")) or 1) - 1) / 2


def pair_factor(pairs: list[dict], model: dict) -> float:
    """Parte de lo que tardaría solo que tardan entre los dos: media (en logaritmo) de sus WOD por parejas y el valor de partida."""
    logs = [math.log(w["seconds"] / seconds_for(w["work"], model) / _partner(w["detail"])) for w in pairs]
    return math.exp((math.log(PAIR_START) + sum(logs)) / (1 + len(logs)))


def pair_backtest(pairs: list[dict], history: list[dict], bt: list[dict]) -> list[dict]:
    """Cada WOD por parejas estimado solo con lo anterior a ese día."""
    out = []
    for i, w in enumerate(pairs):
        past = [h for h in history if h["date"] < w["date"]]
        if len(past) < MIN_WODS:
            continue
        model = fit(past)
        half = max(spread([x["error"] for x in bt if x["date"] < w["date"]]), spread([x["error"] for x in out]))
        out.append(_outcome(w, model, half, pair_factor(pairs[:i], model) * _partner(w["detail"])))
    return out


def _rows(bt: list[dict]) -> list[dict]:
    """Lo estimado y lo hecho, de más reciente a más antiguo."""
    return [{k: x.get(k) for k in ("date", "title", "activity_id", "kind", "result", "estimate", "range", "faster_pct", "hit", "rpe")}
            for x in reversed(bt)]


def _mae(errors: list[float]) -> float:
    """Error medio en %: cuánto se separa lo estimado de lo que hizo."""
    return sum(abs(math.exp(-e) - 1) for e in errors) / len(errors) * 100


def scoreboard(root: str | Path = ".", history: list[dict] | None = None) -> dict:
    """Marcador de aciertos para la web, el informe y el chat."""
    unknown: list[str] = []
    h = load_history(root, unknown) if history is None else history
    if history is None:
        load_history(root, unknown, pairs=True)  # por parejas no cuentan aquí, pero también se avisa de lo que no reconoce
    bt = backtest(h)
    out = {"wods": len(h), "n": len(bt), "min_wods": MIN_WODS, "unknown": unknown, "rows": _rows(bt)}
    if not bt:
        return out | {"text": f"Estimación de WOD: hacen falta más de {MIN_WODS} WOD con resultado claro ({len(h)} hasta ahora)."}
    new = [x for x in bt if x["date"] >= CLEAN_FROM]
    out |= {"mae_pct": round(_mae([x["error"] for x in bt])), "similar_mae_pct": round(_mae([x["similar_error"] for x in bt])),
            "inside": sum(x["hit"] for x in bt), "clean_from": CLEAN_FROM,
            "clean": {"n": len(new), "mae_pct": round(_mae([x["error"] for x in new])) if new else None, "inside": sum(x["hit"] for x in new)}}
    out["text"] = (f"En {len(bt)} WOD, la estimación falla un {out['mae_pct']} % de media; {out['inside']} quedaron dentro del rango.")
    return out


def performance_by_day(history: list[dict]) -> dict[str, float]:
    """Rendimiento en el WOD frente a lo estimado, por día (positivo = mejor de lo estimado). Para comparar modelos."""
    days: dict[str, list[float]] = {}
    for x in backtest(history):
        days.setdefault(x["date"], []).append(-x["error"])
    return {d: sum(v) / len(v) for d, v in days.items()}


def estimate(detail: dict, history: list[dict], pairs: list[dict] | None = None) -> dict:
    """Estimación de un WOD que aún no ha hecho. ``detail`` va como el Detalle JSON de la hoja, sin ``performed``.

    ``pairs``: los que hizo por parejas (``load_history(root, pairs=True)``), para estimar otro igual."""
    pair, pairs = shared(detail), pairs or []
    why = _excluded(detail, str(detail.get("title") or ""), pair)
    p = plan(detail)
    if not why and p["unknown"]:
        why = "no reconozco (o les falta la cantidad): " + ", ".join(p["unknown"])
    if not why and (not p["round"] or (p["kind"] == "amrap" and not p["limit"])):
        why = "falta la lista de movimientos o la duración"
    if not why and len(history) < MIN_WODS:
        why = f"solo hay {len(history)} WOD anteriores con resultado claro"
    if why:
        return {"ok": False, "why": why}
    bt, model = backtest(history), fit(history)
    half, duo, seen = spread([x["error"] for x in bt]), None, set(model["seen"])
    if pair:
        seen |= {k for w in pairs for k in w["work"]}
        done, k = pair_backtest(pairs, history, bt), pair_factor(pairs, model) * _partner(detail)
        half, p = max(half, spread([x["error"] for x in done])), _times(p, k)
        duo = {"factor": k, "n": len(pairs), "rows": _rows(done)}
    one = _work(p["round"])
    sims = sorted(((overlap(one, h["work"]), h) for h in history), key=lambda x: (x[0], x[1]["date"]), reverse=True)
    lines: dict[str, float] = {}
    for x in p["round"]:
        lines[x["name"]] = lines.get(x["name"], 0.0) + x["sec"] * pace(model, x["key"])
    return {"ok": True, "kind": p["kind"], "rounds": p["n"], "limit": p["limit"], "pair": duo, **forecast(p, model, half),
            "round_seconds": sum(lines.values()), "lines": lines,
            "similar_estimate": _at(p, {"k": similar_seconds(one, history) / sum(one.values()), "moves": {}}),
            "no_history": sorted({NAMES[x["key"]] for x in p["round"] if x["key"] not in seen}),
            "similar": [{"date": h["date"], "title": h["title"], "result": h["result"], "rpe": h["rpe"], "overlap": round(s, 2)}
                        for s, h in sims[:3] if s >= SIMILAR_MIN], "scoreboard": scoreboard(history=history)}


def versus(r: dict) -> str:
    """«un 24 % más lento de lo estimado, dentro del rango»."""
    v = r["faster_pct"]
    return ("lo estimado" if abs(v) < 1 else f"un {abs(v)} % más {'rápido' if v > 0 else 'lento'} de lo estimado") + (", dentro del rango" if r["hit"] else ", fuera del rango")


def describe(e: dict) -> str:
    """La estimación en texto, para el chat."""
    if not e["ok"]:
        return f"No puedo estimarlo con este método: {e['why']}."
    duo = e["pair"]
    known = "8 de cada 10 veces" if not duo or len(duo["rows"]) >= 5 else "ancho: aún hay pocos WOD suyos por parejas"
    out = [f"Estimación{' de los dos juntos' if duo else ''}: {e['estimate']}", f"Rango ({known}): {e['range']}",
           ("Una ronda" if e["kind"] == "amrap" or e["rounds"] > 1 else "Todo el WOD") + f": {mmss(e['round_seconds'])} · "
           + ", ".join(f"{k} {mmss(v)}" for k, v in e["lines"].items()) + " (con sus descansos)",
           f"Solo con WOD parecidos saldría: {e['similar_estimate']}"]
    if e["no_history"]:
        out.append("Sin WOD tuyos con: " + ", ".join(e["no_history"]) + " (tiempo de partida, menos fiable)")
    for s in e["similar"]:
        rpe = f", RPE {s['rpe']:g}".replace(".", ",") if s["rpe"] else ""
        out.append(f"Parecido ({round(s['overlap'] * 100)} % del tiempo en común): {s['date'][8:]}/{s['date'][5:7]} {s['title']} → {s['result']}{rpe}")
    if not e["similar"]:
        out.append("Sin WOD parecidos en el historial")
    if duo:
        out.append(f"Por parejas, a repartir: el {round(duo['factor'] * 100)} % de lo que tardaría solo ({mmss(e['round_seconds'] / duo['factor'])}), "
                   f"según sus {duo['n']} WOD así. Son:")
        return "\n".join(out + [_row_text(r) for r in duo["rows"]])
    return "\n".join(out + [describe_scoreboard(e["scoreboard"], 0)])


def _row_text(r: dict) -> str:
    return f"{r['date'][8:]}/{r['date'][5:7]} {r['title'][:60]} · estimado {r['estimate']} ({r['range']}) · hiciste {r['result']} · {versus(r)}"


def describe_scoreboard(s: dict, rows: int = 10) -> str:
    out = ["Marcador: " + s["text"]]
    if s["n"]:
        c = s["clean"]
        out[0] += f" Solo con WOD parecidos fallaría un {s['similar_mae_pct']} %."
        out[0] += (f" Prueba limpia (desde el {CLEAN_FROM[8:]}/{CLEAN_FROM[5:7]}): " + (f"{c['n']} WOD, {c['mae_pct']} %, {c['inside']} dentro."
                                                                                    if c["n"] else "aún sin WOD."))
    return "\n".join(out + [_row_text(r) for r in s["rows"][:rows]])


def main(argv: list[str]) -> int:
    root = Path(".") if Path("training_feedback.json").exists() else Path(__file__).resolve().parents[1]
    if not argv:
        print(describe_scoreboard(scoreboard(root), 30))
        return 0
    try:
        detail = json.loads(argv[0])
        if not isinstance(detail, dict):
            raise ValueError("tiene que ser un objeto JSON")
    except ValueError as exc:
        print(f"No entiendo el WOD: {exc}")
        return 2
    print(describe(estimate(detail, load_history(root), load_history(root, pairs=True))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
