"""V9.67: estimar las cargas de una sesión de halterofilia con el historial del atleta. Funciones puras, solo biblioteca estándar.

De cada bloque con barra (un movimiento o un complex) cuenta la carga de la última serie. Una regresión sobre su logaritmo aprende
el nivel del atleta, cada levantamiento, cada complex, las repeticiones, si después viene otro bloque de lo mismo, el RPE y la mejora
por semana. Con pocos datos mandan los valores de partida, y lo antiguo pesa menos. La subida sale de por dónde suele empezar él.

Predice con cuánto acabará a su esfuerzo habitual, no su máximo. No cuentan los intentos de RM, las marcas de referencia ni los
bloques suaves (RPE por debajo de ``MIN_RPE``).

Marcador de aciertos: cada bloque se estima solo con las sesiones anteriores y se compara con lo que levantó. En el rango caben 8 de
cada 10 errores ya vistos. El método y los valores de partida quedaron fijados el 22/12/2026, conociendo ya esas sesiones: la prueba
limpia son las que haga desde ``CLEAN_FROM``.

Desde el chat, con la foto de la pizarra (sin argumentos enseña el marcador):

    python -m garmin_recovery.lift_estimate '{"rpe": 7, "exercises": [{"name": "3-position squat snatch", "scheme": "5x1"},
        {"name": "squat snatch", "scheme": "5x3"}]}'
"""
from __future__ import annotations

import json
import math
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean, median
from zoneinfo import ZoneInfo

from .wod_compare import _plain
from .wod_estimate import _num, _solve

# Nivel de partida de cada levantamiento frente al squat clean a 1 repetición. Orientativo: manda lo que levante él.
BASES = {"squat clean": 1.0, "power clean": 0.88, "squat snatch": 0.78, "power snatch": 0.68, "push press": 0.72, "split jerk": 1.0}
_HANG = r"(\bhang\b|colgad|cadera|\bhip\b)"
# (movimiento, patrón, levantamiento del que parte, cuánto se carga frente a él). El orden manda.
LIFTS = [
    ("hang squat snatch", rf"{_HANG}.*squat snatch|squat snatch.*{_HANG}", "squat snatch", 0.95),
    ("snatch pull", r"snatch.*\bpull|tiron.*arrancada", "squat snatch", 1.10),
    ("hang power snatch", rf"{_HANG}.*(snatch|arrancada)|(snatch|arrancada).*{_HANG}", "power snatch", 0.95),
    ("power snatch", r"power snatch|arrancada.*potencia", "power snatch", 1.0),
    ("squat snatch", r"snatch|arrancada", "squat snatch", 1.0),
    ("hang squat clean", rf"{_HANG}.*squat clean|squat clean.*{_HANG}", "squat clean", 0.95),
    ("clean pull", r"clean.*\bpull|tiron.*cargada", "squat clean", 1.10),
    ("hang power clean", rf"{_HANG}.*(clean|cargada)|(clean|cargada).*{_HANG}", "power clean", 0.95),
    ("power clean", r"power clean|cargada.*potencia", "power clean", 1.0),
    ("squat clean", r"clean|cargada", "squat clean", 1.0),
    ("push press", r"push press", "push press", 1.0),
    ("push jerk", r"(push|power) jerk", "split jerk", 0.93),
    ("split jerk", r"jerk|envion", "split jerk", 1.0),
    ("overhead squat", r"overhead squat|\bohs\b", "squat snatch", 1.05),
    ("front squat", r"front squat|sentadilla frontal", "squat clean", 1.15),
]
INFO = {name: (base, factor) for name, _, base, factor in LIFTS}
ONLY_IN_COMPLEX = {"front squat", "overhead squat"}   # sueltos son fuerza, no halterofilia
NOT_A_LIFT = re.compile(r"\bdb\b|dumbbell|mancuerna|\bkb\b|kettlebell|landmine|deadlift|peso muerto|\bgrip\b|agarre|\bdip\b|thruster|snatch (push )?press")
WORDS = set("squat power hang hip snatch clean jerk push split press pull high front overhead ohs arrancada cargada envion tiron potencia "
            "sentadilla frontal colgado colgada cadera suelo floor barra barbell bb con de desde el la the from".split())
HOW = re.compile(r"\b(touch|drop) ?(&|and|y|n) ?go\b|\bt ?& ?g\b|\btng\b|\bunbroken\b")   # forma de hacerlo, no otro movimiento
SKIP = re.compile(r"calentamiento|aproximacion|warm ?up|\b\d?rm\b|\bmaxim[oa]\b")   # ni el calentamiento ni los intentos de máximo

# Regresión sobre el logaritmo de la carga: (valor de partida, cuánto puede moverse); 0,04 ≈ 4 %
PRIORS = {"level": (math.log(100), 0.40), "complex": (-0.12, 0.10), "reps": (-0.04, 0.015), "prep": (-0.05, 0.06), "rpe": (0.035, 0.02),
          "weeks": (0.004, 0.006)}
SD_BASE, SD_VARIANT, NOISE = 0.12, 0.07, 0.05
OTHER_VARIANT = (-0.08, 0.12)   # «tall snatch», «power clean con pausa»: se aprende aparte
HALF_LIFE, MAX_GAP = 60, 14     # días en que una sesión pasa a pesar la mitad; sin entrenar no se suma mejora más allá de 14
REF_RPE, MIN_RPE, MAX_RPE = 7.0, 5.5, 9.0
MIN_SESSIONS = 5                # sin 5 sesiones anteriores no se estima
RANGE_Q, RANGE_K, RANGE_K_DEFAULT = 0.80, 1.28, 1.6
START_STEP = 0.05               # cuánto menos pesa cada serie que la siguiente, sin historial
BAR = 20
CLEAN_FROM = "2026-12-23"       # sesiones posteriores a fijar el método


# ------------------------------------------------------------------ leer un bloque
def _find(plain: str) -> str | None:
    return next((n for n, rx, _, _ in LIFTS if re.search(rx, plain)), None)


def movement(name) -> str | None:
    """Nombre canónico de un movimiento de halterofilia con barra, o None. Con palabras de más («tall snatch») es una variante aparte."""
    p = re.sub(r"\b(snatch|press)es\b|\b(clean|jerk|pull|squat)s\b", lambda m: m.group(1) or m.group(2), _plain(name).replace("-", " "))
    p = " ".join(re.sub(r"\b\d+ ?x ?\d+\b|\bemom\b", " ", p).split())
    hit = None if NOT_A_LIFT.search(p) else _find(p)
    return p if hit and any(w not in WORDS for w in re.findall(r"[a-z0-9]+", p)) else hit


def parts(name) -> list[tuple[int, str]]:
    """Movimientos de un bloque con sus repeticiones: «2 squat cleans + split jerk» → [(2, squat clean), (1, split jerk)]; [] si no es de barra."""
    p = HOW.sub(" ", _plain(re.sub(r"\([^)]*\)", " ", str(name or ""))))
    p = re.sub(r"\b(complex|complejo)\b:?|(\s(?:&|and|y)\s|/)", lambda m: " + " if m.group(2) else " ", p)
    m = re.search(r"\b(\d) ?-? ?posi(?:tions?|cion(?:es)?)\b(.*)", p)
    if m:
        lift = movement(m.group(2))
        return [(int(m.group(1)), f"{m.group(1)}-position {lift}")] if lift else []
    out = []
    for piece in p.split("+"):
        m = re.match(r"\s*(\d+)\s+(.+)", piece)
        out.append((int(m.group(1)) if m else 1, movement(m.group(2) if m else piece)))
    return out if all(n for _, n in out) else []


def _info(name: str) -> tuple[str, float]:
    """(levantamiento del que parte, cuánto se carga frente a él)."""
    n = name.split("-position ")[-1]
    return INFO.get(n) or (INFO[_find(n) or "squat clean"][0], math.exp(OTHER_VARIANT[0]))


def lift_of(pieces: list[tuple[int, str]]) -> dict | None:
    """Clave, repeticiones de una vuelta y levantamiento que limita (el que menos carga admite); None si no es halterofilia."""
    names = [n for _, n in pieces]
    if not names or all(n in ONLY_IN_COMPLEX for n in names):
        return None
    base = min((_info(n) for n in names), key=lambda x: BASES[x[0]] * x[1])[0]
    if len(pieces) == 1:
        is_complex = "-position " in names[0]
        return {"key": names[0], "size": pieces[0][0] if is_complex else 1, "base": base, "complex": is_complex}
    return {"key": " + ".join(f"{k} {n}" if k > 1 else n for k, n in pieces), "size": sum(k for k, _ in pieces), "base": base, "complex": True}


def _rounds(reps, lift: dict) -> int:
    """Repeticiones de una serie; en un complex, cuántas vueltas (la hoja apunta 3 en un complex de 1+1+1)."""
    n = int(_num(reps) or 1)
    return n // lift["size"] if lift["complex"] and n % lift["size"] == 0 else n


def _raw(d: dict):
    """(nombre, movimientos, series, RPE) de cada bloque, en las formas que usa el Detalle JSON."""
    def dicts(x):
        return [e for e in x if isinstance(e, dict)] if isinstance(x, list) else []

    def rpe(e):
        return next((v for v in (_num(e.get("top_set_rpe")), _num(e.get("rpe")), _num(d.get("rpe"))) if v), None)
    complexes = dicts(d.get("complexes"))
    for c in complexes:
        if not c.get("approach"):
            reps = c.get("reps") if isinstance(c.get("reps"), dict) else {}
            name = " + ".join(f"{n} {m}" for m, n in reps.items()) or c.get("name")
            yield c.get("name"), parts(name), [{"load_kg": w} for w in c.get("loads_kg") or []], rpe(c)
    items = ([d] if d.get("exercise") else []) + [e | {"rpe": e.get("rpe") or b.get("rpe")} for b in dicts(d.get("blocks")) for e in dicts(b.get("exercises"))]
    for e in items + dicts(d.get("exercises")):
        sets = [s for s in dicts(e.get("sets")) if not s.get("approach") and not (complexes and s.get("complex"))
                and not s.get("failed") and s.get("reps") != 0]   # un fallo no es una carga levantada
        if sets and e.get("load_unit") in (None, "kg_total_barra"):
            name = e.get("exercise") or e.get("name")
            yield name, parts(name), sets, rpe(e)


def scheme_text(reps: list[int]) -> str:
    """[3, 3, 3] → «3x3»; [5, 4, 3] → «5-4-3»."""
    return f"{len(reps)}x{reps[0]}" if len(set(reps)) == 1 else "-".join(map(str, reps))


def _mark_prep(out: list[dict]) -> list[dict]:
    """Marca los bloques a los que sigue otro de lo mismo (arrancada; cargada y jerk): suelen ir más ligeros."""
    def family(b):
        return "snatch" if "snatch" in b["base"] else "press" if b["base"] == "push press" else "clean"
    return [b | {"prep": any(family(b) == family(x) for x in out[i + 1:])} for i, b in enumerate(out)]


def blocks(detail: dict | None, title: str = "", notes: str = "") -> list[dict]:
    """Bloques de halterofilia de una sesión, con la carga (``top``), las repeticiones y el RPE de la serie más pesada."""
    d = detail if isinstance(detail, dict) else {}
    if d.get("type") not in ("strength", "mixed_strength") or d.get("benchmark"):
        return []
    found: list[dict] = []
    for name, pieces, raw, rpe in _raw(d):
        lift = lift_of(pieces)
        sets = [(_rounds(s.get("reps"), lift), _num(s.get("load_kg"))) for s in raw for _ in range(int(_num(s.get("count")) or 1))] if lift else []
        sets = [(r, w) for r, w in sets if w]
        if not sets or SKIP.search(_plain(name)):
            continue
        # subió de peso dentro de la última serie (2×73 + 1×76 en un 5×3): es una serie de 3 con la carga media
        n, r0, split = len(sets) - 1, sets[0][0], {}
        if n > 1 and r0 > 1 and all(r == r0 for r, _ in sets[:-2]) and sets[-2][0] + sets[-1][0] == r0 \
                and re.search(rf"\b{n} ?x ?{r0}\b", f"{title} {notes}".lower().replace("×", "x")):
            load = sum(r * w for r, w in sets[-2:]) / r0
            split = {load: " + ".join(f"{r}×{_kg(w)}" for r, w in sets[-2:])}
            sets = sets[:-2] + [(r0, load)]
        if found and (found[-1]["key"], found[-1]["sets"][-1][0]) == (lift["key"], sets[-1][0]):  # el mismo bloque en dos tramos
            found[-1]["sets"] += sets
            found[-1]["split"] |= split
        else:
            found.append(lift | {"sets": sets, "rpe": rpe, "split": split})
    out = []
    for b in found:
        reps, top = max(b["sets"], key=lambda s: (s[1], s[0]))
        loads = [w for _, w in b["sets"]]
        out.append({k: b[k] for k in ("key", "size", "base", "complex", "rpe")}
                   | {"top": top, "reps": reps, "scheme": scheme_text([r for r, _ in b["sets"]]), "loads": loads[:loads.index(top) + 1],
                      "result": b["split"].get(top) or _kg(top)})
    return _mark_prep(out)


def load_history(root: str | Path) -> list[dict]:
    """Los bloques de halterofilia de la hoja (training_feedback.json), de más antiguo a más reciente."""
    try:
        rows = json.loads((Path(root) / "training_feedback.json").read_text(encoding="utf-8")).get("source_rows_AH") or []
    except (OSError, ValueError, AttributeError):
        return []
    out = []
    for i, r in enumerate(rows):
        try:
            day = date.fromisoformat(str(r.get("Fecha") or "")[:10]).isoformat()
            got = blocks(json.loads(r.get("Detalle JSON") or "{}"), str(r.get("Actividad") or ""), str(r.get("Notas") or ""))
        except (ValueError, AttributeError, TypeError, KeyError):
            continue  # una fila rara no deja al resto sin estimación
        out += [b | {"date": day, "order": (i, j)} for j, b in enumerate(got) if b["rpe"] is None or b["rpe"] >= MIN_RPE]
    return sorted(out, key=lambda b: (b["date"], b["order"]))


# ------------------------------------------------------------------ aprender de las sesiones anteriores
def _prior(part: str) -> tuple[float, float]:
    kind, _, key = part.partition(":")
    if kind == "base":
        return math.log(BASES[key]), SD_BASE
    if kind == "variant":
        return (math.log(INFO[key][1]), SD_VARIANT) if key in INFO else OTHER_VARIANT
    return PRIORS[kind]


def _features(b: dict, rpe: float | None, weeks: float) -> dict[str, float]:
    f = {"level": 1.0, f"base:{b['base']}": 1.0, "reps": float((b["reps"] - 1) * b["size"]), "prep": float(b["prep"]),
         "rpe": (rpe or REF_RPE) - REF_RPE, "weeks": weeks}
    if b["complex"] or b["key"] != b["base"]:
        f[f"{'complex' if b['complex'] else 'variant'}:{b['key']}"] = 1.0
    return f


def fit(history: list[dict], today: str) -> dict:
    """Regresión lineal frenada hacia los valores de partida. ``mean``: cuánto suma cada parte; ``a``: precisión, para la incertidumbre."""
    now = date.fromisoformat(today)
    ref = min(now, max(date.fromisoformat(h["date"]) for h in history) + timedelta(days=MAX_GAP))
    rows = []
    for h in history:
        d = date.fromisoformat(h["date"])
        rows.append((_features(h, h["rpe"], (d - ref).days / 7), math.log(h["top"]), 0.5 ** ((now - d).days / HALF_LIFE) / NOISE ** 2))
    names = sorted({k for f, _, _ in rows for k in f})
    pos, prior = {k: i for i, k in enumerate(names)}, [_prior(k) for k in names]
    a = [[1 / sd ** 2 if i == j else 0.0 for j in range(len(names))] for i, (_, sd) in enumerate(prior)]
    c = [m / sd ** 2 for m, sd in prior]
    for f, y, w in rows:
        for k, v in f.items():
            c[pos[k]] += w * v * y
            for q, u in f.items():
                a[pos[k]][pos[q]] += w * v * u
    return {"names": names, "a": a, "mean": dict(zip(names, _solve(a, c), strict=True))}


def predict(b: dict, model: dict, rpe: float | None = None) -> tuple[float, float]:
    """(carga de la última serie en kg, incertidumbre en logaritmo). Lo que nunca ha hecho entra con su valor de partida."""
    f = _features(b, rpe, 0.0)
    x = [f.get(k, 0.0) for k in model["names"]]
    new = [(v, *_prior(k)) for k, v in f.items() if k not in model["mean"]]
    log = sum(v * model["mean"][k] for k, v in f.items() if k in model["mean"]) + sum(v * m for v, m, _ in new)
    var = sum(p * q for p, q in zip(x, _solve(model["a"], x), strict=True)) + sum((v * sd) ** 2 for v, _, sd in new) + NOISE ** 2
    return math.exp(log), math.sqrt(var)


def usual_rpe(history: list[dict]) -> float:
    """Su esfuerzo habitual: la mediana de los últimos 12 bloques con RPE, de medio en medio punto."""
    got = [h["rpe"] for h in history if h["rpe"] is not None][-12:]
    return round(median(got) * 2) / 2 if got else REF_RPE


def _r25(kg: float) -> float:
    return round(kg / 2.5) * 2.5


def _kg(kg: float) -> str:
    return f"{round(kg, 1):g}".replace(".", ",")


def ramp(top: float, n: int, history: list[dict]) -> list[float]:
    """Cargas de las ``n`` series hasta la última, de 2,5 en 2,5 kg, empezando donde suele empezar él con ese número de series."""
    if n < 2:
        return [_r25(top)]
    steps = [(abs(len(h["loads"]) - n), (1 - h["loads"][0] / h["top"]) / (len(h["loads"]) - 1)) for h in reversed(history) if len(h["loads"]) > 2]
    near = [s for gap, s in steps if gap <= 1][:6] or [s for _, s in steps][:6] or [START_STEP]
    start = max(min(BAR, top), top * max(0.5, 1 - median(near) * (n - 1)))
    return [_r25(start + (top - start) * i / (n - 1)) for i in range(n)]


# ------------------------------------------------------------------ marcador de aciertos
def _width(done: list[dict]) -> float:
    """Medio ancho del rango, en desviaciones: 8 de cada 10 errores anteriores quedan dentro."""
    z = sorted(abs(x["error"]) / x["sd"] for x in done)
    return RANGE_K_DEFAULT if len(z) < 5 else max(RANGE_K, z[math.ceil(RANGE_Q * len(z)) - 1])


def _forecast(b: dict, model: dict, rpe: float, width: float) -> dict:
    """Carga prevista, redondeada a 2,5 kg, y su rango."""
    kg, sd = predict(b, model, rpe)
    kg = _r25(kg)
    return {"estimate": kg, "low": math.floor(kg * math.exp(-width * sd)), "high": math.ceil(kg * math.exp(width * sd)), "sd": sd}


def backtest(history: list[dict]) -> list[dict]:
    """Cada bloque estimado solo con las sesiones anteriores, a su esfuerzo habitual. ``error`` = ln(real / estimado)."""
    out: list[dict] = []
    for day in sorted({h["date"] for h in history})[MIN_SESSIONS:]:
        past = [h for h in history if h["date"] < day]
        model, rpe, width = fit(past, day), usual_rpe(past), _width(out)
        got = []
        for b in (h for h in history if h["date"] == day):
            f = _forecast(b, model, rpe, width)
            same = [h["top"] for h in past if h["key"] == b["key"] and h["reps"] == b["reps"]]
            got.append(b | f | {"error": math.log(b["top"] / f["estimate"]), "hit": f["low"] <= b["top"] <= f["high"], "last": same[-1] if same else None,
                                "seen": any(h["key"] == b["key"] for h in past), "diff_pct": round((b["top"] / f["estimate"] - 1) * 100),
                                "known": _r25(predict(b, model, b["rpe"] or rpe)[0]), "usual_rpe": rpe})
        out += got
    return out


def n_blocks(n: int) -> str:
    return f"{n} bloque" + ("" if n == 1 else "s")


def _mae(rows: list[dict], key: str = "estimate") -> int | None:
    """Error medio en %: cuánto se separa lo estimado de lo que levantó."""
    return round(mean(abs(x[key] / x["top"] - 1) for x in rows) * 100) if rows else None


def scoreboard(root: str | Path = ".", history: list[dict] | None = None) -> dict:
    """Marcador de aciertos para la web y el chat. La cifra principal, con los movimientos y complex que ya había hecho antes."""
    h = load_history(root) if history is None else history
    bt, sessions = backtest(h), len({x["date"] for x in h})
    rows = [{k: x[k] for k in ("date", "key", "scheme", "estimate", "low", "high", "result", "diff_pct", "hit", "seen", "rpe", "usual_rpe")} for x in reversed(bt)]
    out = {"sessions": sessions, "blocks": len(h), "rows": rows, "n": 0, "clean_from": CLEAN_FROM}
    seen, new = [x for x in bt if x["seen"]], [x for x in bt if not x["seen"]]
    if not seen:
        return out | {"text": f"Estimación de halterofilia: hacen falta más de {MIN_SESSIONS} sesiones con cargas ({sessions} hasta ahora)."}
    again, clean = [x for x in seen if x["last"]], [x for x in seen if x["date"] >= CLEAN_FROM]
    out |= {"n": len(seen), "mae_pct": _mae(seen), "mae_kg": round(mean(abs(x["estimate"] - x["top"]) for x in seen)), "inside": sum(x["hit"] for x in seen),
            "known_mae_pct": _mae(seen, "known"), "new": {"n": len(new), "mae_pct": _mae(new)},
            "repeat": {"n": len(again), "mae_pct": _mae(again), "last_mae_pct": _mae(again, "last")},
            "clean": {"n": len(clean), "mae_pct": _mae(clean), "inside": sum(x["hit"] for x in clean)}}
    out["text"] = (f"En {n_blocks(len(seen))}, la estimación falla un {out['mae_pct']} % de media (unos {out['mae_kg']} kg); "
                   f"{out['inside']} quedaron dentro del rango.")
    return out


# ------------------------------------------------------------------ estimar una sesión nueva
def planned(e: dict) -> list[int]:
    """Repeticiones de cada serie: «5x3», «5/4/3/2/1», «2x3, 2x2, 2x1», reps_scheme [5, 4, 3] o sets y reps."""
    v = e.get("scheme") or e.get("reps_scheme") or ""
    if isinstance(v, str):
        v = re.sub(r"(?:\d{2,3}(?:[.,]\d+)?\s*-\s*)?\d+(?:[.,]\d+)?\s*%", " ", v.lower())      # «5x3 70%»: el porcentaje no son reps
        v = re.sub(r"([x×]\s*)\(?\s*(\d+(?:\s*\+\s*\d+)+)(?!\d|\s*[x×+])\s*\)?",       # «5x(2+1)»: complejo de 3 reps
                   lambda m: m.group(1) + str(sum(map(int, re.findall(r"\d+", m.group(2))))), v)
        v = re.match(r"[\d\sx×/,+-]*", v.lower()).group(0)        # solo el esquema: «6x1 cada 1'15"» → «6x1»
        got = [(int(a), int(b)) if b else (1, int(a)) for a, b in re.findall(r"(\d+)(?:\s*[x×]\s*(\d+))?", v)]
        v = [r for n, r in got for _ in range(min(n, 30))]
    sets = e.get("sets")
    if not v and isinstance(sets, list):
        v = [s.get("reps") or 1 for s in sets if isinstance(s, dict) for _ in range(int(_num(s.get("count")) or 1))]
    if not v and _num(sets):
        v = [e.get("reps") or 1] * min(int(sets), 30)
    return [int(r) for r in v if _num(r)]


def estimate(detail: dict, history: list[dict], today: str | None = None) -> dict:
    """Cargas de una sesión que aún no ha hecho: {"rpe"?, "exercises": [{"name", "scheme"}]}, en el orden de la pizarra."""
    sessions = len({h["date"] for h in history})
    if sessions < MIN_SESSIONS:
        return {"ok": False, "why": f"solo hay {sessions} sesiones anteriores con cargas"}
    rpe = max(_num(detail.get("rpe")) or usual_rpe(history), MIN_RPE)
    if rpe > MAX_RPE:
        return {"ok": False, "why": "es un máximo, y casi todas tus sesiones son a RPE 7"}
    todo, unknown = [], []
    for e in [x for x in detail.get("exercises") or [detail] if isinstance(x, dict)]:
        lift, reps = lift_of(parts(e.get("name"))), planned(e)
        if not lift or not reps:
            unknown.append(f"{e.get('name') or 'sin nombre'} ({'faltan las series' if lift else 'no es halterofilia con barra'})")
            continue
        reps = [_rounds(r, lift) for r in reps]
        last = max(i for i, r in enumerate(reps) if r == min(reps))    # la más pesada: la última con menos repeticiones
        todo.append(lift | {"reps": reps[last], "scheme": scheme_text(reps), "until": last + 1, "lighter": len(reps) - last - 1})
    if not todo:
        return {"ok": False, "why": "; ".join(unknown) or "falta la lista de movimientos"}
    bt = backtest(history)
    model, width, out = fit(history, today or datetime.now(ZoneInfo("Europe/Madrid")).date().isoformat()), _width(bt), []
    for b in _mark_prep(todo):
        f = _forecast(b, model, rpe, width)
        same = [h for h in reversed(history) if h["key"] == b["key"]]
        near = same + [h for h in reversed(history) if h["base"] == b["base"] and h["key"] != b["key"]]
        out.append(b | f | {"loads": ramp(f["estimate"], b["until"], history), "first_time": not same,
                            "similar": [{k: h[k] for k in ("date", "key", "scheme", "result", "rpe")} for h in near[:3]]})
    return {"ok": True, "rpe": rpe, "blocks": out, "unknown": unknown, "scoreboard": scoreboard(history=history)}


def label(key: str) -> str:
    return key[:1].upper() + key[1:]


def describe(e: dict) -> str:
    """La estimación en texto, para el chat."""
    if not e["ok"]:
        return f"No puedo estimarlo con este método: {e['why']}."
    out = [f"A RPE {_kg(e['rpe'])}, con cuánto acabarías (no es tu máximo):"]
    for b in e["blocks"]:
        out.append(f"{label(b['key'])} {b['scheme']}: última serie {_kg(b['estimate'])} kg (de {b['low']} a {b['high']}, 8 de cada 10 veces)")
        out.append("  Subida: " + " · ".join(_kg(w) for w in b["loads"]) + " kg" + (f"; después, más ligero ({b['lighter']})" if b["lighter"] else ""))
        if b["first_time"]:
            out.append("  Primera vez con este movimiento o complex: menos fiable")
        for h in b["similar"]:
            other = f"{label(h['key'])} " if h["key"] != b["key"] else ""
            out.append(f"  Tuyo: {h['date'][8:]}/{h['date'][5:7]} {other}{h['scheme']} → {h['result']} kg" + (f", RPE {_kg(h['rpe'])}" if h["rpe"] else ""))
    if e["unknown"]:
        out.append("Sin estimar: " + "; ".join(e["unknown"]))
    return "\n".join(out + [describe_scoreboard(e["scoreboard"], 0)])


def describe_scoreboard(s: dict, rows: int = 12) -> str:
    out = ["Marcador: " + s["text"]]
    if s["n"]:
        r, c = s["repeat"], s["clean"]
        out[0] += (f" Sabiendo el RPE, un {s['known_mae_pct']} %." + (f" Repitiendo la carga de la última vez, un {r['last_mae_pct']} %." if r["n"] else "")
                   + (f" En movimientos nuevos, un {s['new']['mae_pct']} % ({s['new']['n']})." if s["new"]["n"] else "")
                   + f" Prueba limpia (desde el {CLEAN_FROM[8:]}/{CLEAN_FROM[5:7]}): "
                   + (f"{n_blocks(c['n'])}, {c['mae_pct']} %, {c['inside']} dentro." if c["n"] else "aún sin sesiones."))
    for x in s["rows"][:rows]:
        out.append(f"{x['date'][8:]}/{x['date'][5:7]} {label(x['key'])} {x['scheme']} · estimado {_kg(x['estimate'])} ({x['low']}-{x['high']}) · "
                   f"hiciste {x['result']} kg (" + (f"{x['diff_pct']:+d} %" if x["diff_pct"] else "lo estimado") + ")" + ("" if x["hit"] else ", fuera del rango") + ("" if x["seen"] else ", movimiento nuevo"))
    return "\n".join(out)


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
        print(f"No entiendo la sesión: {exc}")
        return 2
    print(describe(estimate(detail, load_history(root))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
