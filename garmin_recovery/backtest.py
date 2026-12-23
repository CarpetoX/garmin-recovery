"""Validación prospectiva de los modelos (v2 oficial, híbrido, v3 y decisión).

Pregunta: ¿la puntuación de la mañana anticipa cómo te sienta el entrenamiento ese día?

* **Predicción** (``history/model_predictions.csv``): la puntuación y zona de cada modelo
  *antes* de la primera sesión del día. Se actualiza mientras no hayas entrenado (p. ej.
  cuando se confirma el sueño) y se congela en cuanto aparece una sesión. Nunca se
  reconstruye hacia atrás: solo cuenta lo que el modelo dijo de verdad en su momento.
* **Resultado principal: esfuerzo percibido relativo.** Para cada sesión con RPE y carga de
  FC: ln(sRPE / carga), estandarizado dentro de su tipo de sesión (WOD, fuerza…) con tu
  propio historial (mediana/MAD). Si el mismo trabajo cardiaco te cuesta más de lo
  habitual, el valor es positivo. Un modelo útil tiene correlación **negativa** con él.
* **Resultado secundario:** sensaciones de la mañana siguiente en Intervals (1 = mejor,
  4 = peor), solo si las registras.
* **Adherencia:** días entrenados por encima del RPE máximo de la decisión.
* **Rival (V9.66):** el Training Readiness de Garmin de esa misma mañana, comparado con el v2 en los mismos días.

La correlación es la de Spearman con intervalo al 90 % (aproximación de Fisher). No se
emite veredicto hasta tener ``min_validation_days`` días con entrenamiento y RPE, y la
promoción del v3 sigue siendo manual (``model_validated`` en la configuración).
"""
from __future__ import annotations

import csv
import math
from datetime import date, timedelta
from pathlib import Path

from .stats import mad_sigma, median

PRED_FIELDS = ["date", "recorded_at", "slot", "frozen", "after_training", "decision_zone", "rpe_cap",
               "v2_score", "v2_zone", "hybrid_score", "hybrid_zone", "v3_score", "v3_zone", "v3_state"]
MODELS = [("recovery_assessment_v2", "v2", "Oficial v2"), ("readiness_hybrid", "hybrid", "Híbrido"),
          ("readiness_v3", "v3", "v3 (en pruebas)")]
ZONE_SCORE = {"red": 0, "yellow": 1, "green": 2}  # "pendiente" no es un nivel de disponibilidad: se excluye


# ------------------------------------------------------------------ predicciones
def read_predictions(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as fh:
        return {r["date"]: r for r in csv.DictReader(fh) if r.get("date")}


def write_predictions(path: Path, rows: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=PRED_FIELDS, lineterminator="\n")
        w.writeheader()
        for d in sorted(rows):
            w.writerow({k: ("" if rows[d].get(k) is None else rows[d].get(k)) for k in PRED_FIELDS})
    tmp.replace(path)


def prediction_row(result: dict, slot: str, trained: bool) -> dict:
    dec = result.get("decision") or {}
    reg = {m["id"]: m for m in dec.get("registry") or []}
    row = {"date": result.get("date"), "recorded_at": result.get("generated_at"), "slot": slot,
           "frozen": 1 if trained else 0, "after_training": 1 if trained else 0,
           "decision_zone": dec.get("zone"), "rpe_cap": (dec.get("guidance") or {}).get("rpe_max"),
           "v3_state": (result.get("readiness") or {}).get("state")}
    for mid, key, _ in MODELS:
        m = reg.get(mid) or {}
        row[f"{key}_score"] = m.get("score")
        row[f"{key}_zone"] = m.get("zone")
    return row


def record_prediction(rows: dict, result: dict, slot: str) -> dict:
    """Añade o actualiza la predicción de hoy; nunca toca una predicción congelada."""
    today = result.get("date")
    trained = any(s.get("date") == today for s in result.get("sessions_28d") or [])
    current = rows.get(today)
    if current is None:
        rows[today] = prediction_row(result, slot, trained)
    elif str(current.get("frozen")) != "1":
        if trained:
            current["frozen"] = 1  # conserva la última predicción previa al entrenamiento
        else:
            rows[today] = prediction_row(result, slot, False)
    return rows


# ------------------------------------------------------------------ resultados
def _f(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def effort_by_session(sessions: dict, categorize) -> dict:
    """Esfuerzo relativo de cada sesión: z = ln(sRPE/carga) estandarizado por tipo de sesión.

    Devuelve ``{id: {"date", "category", "z", "n_ref"}}``. Solo entran sesiones con RPE y carga
    de FC; un tipo de sesión necesita al menos 5 sesiones de referencia.
    """
    raw = []
    for sid, s in sessions.items():
        srpe, load = _f(s.get("srpe")), _f(s.get("load"))
        if s.get("removed") or not s.get("date") or not srpe or not load or srpe <= 0 or load <= 0:
            continue
        raw.append((str(s.get("id") or sid), s["date"], categorize(s), math.log(srpe / load)))
    by_cat: dict = {}
    for _, _, cat, v in raw:
        by_cat.setdefault(cat, []).append(v)
    out: dict = {}
    for sid, d, cat, v in raw:
        ref = by_cat[cat]
        if len(ref) < 5:
            continue  # sin referencia suficiente para ese tipo de sesión
        sigma = mad_sigma(ref)
        if not sigma:
            continue
        out[sid] = {"date": d, "category": cat, "z": (v - median(ref)) / sigma, "n_ref": len(ref)}
    return out


def effort_by_day(sessions: dict, categorize) -> dict:
    """Media diaria del esfuerzo relativo z = ln(sRPE/carga) estandarizado por tipo de sesión."""
    days: dict = {}
    for e in effort_by_session(sessions, categorize).values():
        days.setdefault(e["date"], []).append(e["z"])
    return {d: sum(z) / len(z) for d, z in days.items()}


def first_session_start(sessions: dict) -> dict:
    out: dict = {}
    for s in sessions.values():
        st = (s.get("start_local") or "")[:19]
        if s.get("removed") or not s.get("date") or not st:
            continue
        out[s["date"]] = min(out.get(s["date"], st), st)
    return out


def _after(recorded_at, start_local) -> bool:
    """¿La predicción se registró después de empezar a entrenar? (ambas en hora local de Madrid)."""
    if not recorded_at or not start_local:
        return False
    return str(recorded_at)[:19] >= str(start_local)[:19]


def max_rpe_by_day(sessions: dict) -> dict:
    out: dict = {}
    for s in sessions.values():
        rpe = _f(s.get("rpe"))
        if s.get("removed") or rpe is None or not s.get("date"):
            continue
        out[s["date"]] = max(out.get(s["date"], 0), rpe)
    return out


def next_morning_feel(daily: dict, d: str):
    nxt = daily.get((date.fromisoformat(d) + timedelta(days=1)).isoformat()) or {}
    vals = [_f(nxt.get(k)) for k in ("fatigue", "soreness", "mood", "motivation")]
    vals = [v for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else None


SURVEY_MIN_DAYS = 15  # V9.29: días con predicción y encuesta al día siguiente para dar un veredicto


def survey_index(root: Path) -> dict:
    """V9.29: índice de la encuesta por día (media de los 7 ítems, 0 = lo mejor, 3 = lo peor); exige ≥ 5 ítems."""
    from . import sensations
    out = {}
    # V9.52: las encuestas de después de entrenar mezclan el entreno de ese día: no sirven para validar la puntuación
    clean = [e for e in sensations.load(root) if e.get("moment") not in ("después del entreno", sensations.MORNING)]
    for d, e in sensations.by_date(clean, "9999-12-31").items():
        vals = [sensations.level(e, k) for k, _, _ in sensations.ITEMS]
        vals = [v for v in vals if v is not None]
        if len(vals) >= 5:
            out[d] = sum(vals) / len(vals)
    return out


def morning_survey_index(root: Path, sessions: dict | None = None) -> dict:
    """Cómo dices que te levantas, por día (0 = lo mejor, 10 = lo peor; V9.62: recuperación percibida de 0 a 10).

    V9.62: si ese día ya habías empezado a entrenar cuando contestaste, no cuenta: mezcla la sesión con cómo amaneciste.
    Con varias en el mismo día vale la última de antes de entrenar."""
    from . import sensations
    first = first_session_start(sessions) if sessions else {}
    out = {}
    for e in sorted(sensations.load(root), key=lambda x: (str(x.get("date")), str(x.get("time") or ""))):
        d, v = str(e.get("date") or "")[:10], sensations.morning_index(e)
        if e.get("moment") == sensations.MORNING and d and v is not None \
                and not (e.get("time") and _after(f"{d}T{e['time']}:00", first.get(d))):
            out[d] = v
    return out


def survey_after_share(root: Path) -> tuple[int, int]:
    """(encuestas respondidas después de entrenar, total con momento indicado)."""
    from . import sensations
    es = [e for e in sensations.load(root) if e.get("moment") and not sensations.only_pain(e)]
    return sum(1 for e in es if e.get("moment") == "después del entreno"), len(es)


def morning_verdict(models: list[dict]) -> str:
    """V9.43: ¿coincide la puntuación de la mañana con cómo dices que te levantas? (se espera ρ negativa)."""
    usable = [m for m in models if m.get("morning_survey") and m["id"] != "decision"]
    n = max((m["morning_survey"]["n"] for m in usable), default=0)
    if n < SURVEY_MIN_DAYS:
        return f"Encuesta al despertar: acumulando datos ({n}/{SURVEY_MIN_DAYS} mañanas con puntuación y tu recuperación de 0 a 10, antes de entrenar)."
    best = min(usable, key=lambda m: m["morning_survey"]["rho"])
    rho, ci = best["morning_survey"]["rho"], best["morning_survey"]["ci90"]
    if ci[1] < 0:
        return (f"Encuesta al despertar: el {best['label']} coincide con cómo dices que te levantas (ρ {rho:+.2f}, "
                f"IC90 {ci[0]:+.2f} a {ci[1]:+.2f}, n {best['morning_survey']['n']}). Es descriptivo.")
    return (f"Encuesta al despertar: ningún modelo coincide todavía con cómo dices que te levantas "
            f"(el más cercano, {best['label']}: ρ {rho:+.2f}, n {best['morning_survey']['n']}).")


def survey_verdict(models: list[dict], after: tuple[int, int] = (0, 0)) -> str:
    """Qué modelo anticipa mejor cómo te encuentras al día siguiente (se espera correlación negativa: mejor
    puntuación → encuesta mejor, más baja). Dice si la mayoría de encuestas son de después de entrenar."""
    usable = [m for m in models if m.get("next_survey") and m["id"] != "decision"]
    n = max((m["next_survey"]["n"] for m in usable), default=0)
    n_after, n_total = after
    tip = (f" Solo cuentan las encuestas de antes de entrenar: {n_after} de {n_total} son de después y mezclan el entreno de "
           "ese día. Hazla por la mañana, antes de entrenar.") if n_total and n_after * 2 > n_total else ""
    if n < SURVEY_MIN_DAYS:
        return f"Encuesta: acumulando datos ({n}/{SURVEY_MIN_DAYS} días con predicción y encuesta al día siguiente).{tip}"
    best = min(usable, key=lambda m: m["next_survey"]["rho"])
    rho, ci = best["next_survey"]["rho"], best["next_survey"]["ci90"]
    if rho >= 0:
        return ("Encuesta: ningún modelo anticipa todavía cómo te encuentras al día siguiente; al contrario, los días con "
                f"mejor puntuación suelen ir seguidos de una encuesta peor (el más cercano, {best['label']}: ρ {rho:+.2f}, "
                f"n {best['next_survey']['n']}). Probablemente esos días entrenas más fuerte. Es descriptivo.{tip}")
    return (f"Encuesta: el modelo que mejor anticipa cómo te encuentras al día siguiente es {best['label']} "
            f"(ρ {rho:+.2f}, n {best['next_survey']['n']})"
            + ("." if ci[1] < 0 else ", aunque la relación aún no es clara (el intervalo incluye 0).") + tip)


ADHERENCE_DAYS = 28
ADHERENCE_MIN_GROUP = 3


def adherence(usable: dict, predictions: dict, daily: dict, max_rpe: dict, today: str, days: int = ADHERENCE_DAYS) -> dict:
    """V9.7: ¿respetas el RPE máximo de la decisión del día? y qué marca el día siguiente.

    Solo días entrenados con RPE y con decisión registrada ANTES de entrenar. El día siguiente se describe con la
    recuperación oficial (v2) y la HRV de la mañana siguiente. Describe coincidencias, no prueba causa.
    """
    since = (date.fromisoformat(today) - timedelta(days=days - 1)).isoformat()
    rows = []
    for d in sorted(usable):
        cap, rpe = _f(usable[d].get("rpe_cap")), max_rpe.get(d)
        if d < since or d > today or cap is None or rpe is None:
            continue
        nxt = (date.fromisoformat(d) + timedelta(days=1)).isoformat()
        np_ = predictions.get(nxt) or {}
        rows.append({"date": d, "zone": usable[d].get("decision_zone"), "rpe_cap": cap, "max_rpe": rpe,
                     "over": rpe > cap, "excess": round(rpe - cap, 1) if rpe > cap else 0.0,
                     "next_v2": _f(np_.get("v2_score")) if nxt <= today else None,
                     "next_hrv": _f((daily.get(nxt) or {}).get("hrv_ms")) if nxt <= today else None})

    def mean(xs):
        xs = [x for x in xs if x is not None]
        return round(sum(xs) / len(xs), 1) if len(xs) >= ADHERENCE_MIN_GROUP else None
    over = [r for r in rows if r["over"]]
    within = [r for r in rows if not r["over"]]
    trained = len(rows)
    return {
        "window_days": days, "trained_days": trained, "over": len(over), "within": len(within),
        "over_pct": round(len(over) / trained * 100) if trained else None,
        "over_red": sum(1 for r in over if r["zone"] == "red"),
        "next_v2_after_over": mean(r["next_v2"] for r in over), "next_v2_after_within": mean(r["next_v2"] for r in within),
        "next_hrv_after_over": mean(r["next_hrv"] for r in over), "next_hrv_after_within": mean(r["next_hrv"] for r in within),
        "min_group": ADHERENCE_MIN_GROUP, "days": rows,
        "note": "Días entrenados con RPE y decisión previa al entreno. Coincidencias descriptivas: no prueban causa.",
    }


# ------------------------------------------------------------------ estadística
def _ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(pairs):
    """ρ de Spearman con IC 90 % (Fisher con error de Bonett–Wright). None si n < 5 o sin variación."""
    n = len(pairs)
    if n < 5:
        return None
    rx, ry = _ranks([p[0] for p in pairs]), _ranks([p[1] for p in pairs])
    mx, my = sum(rx) / n, sum(ry) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    if not sxx or not syy:
        return None
    rho = max(-0.999, min(0.999, sxy / math.sqrt(sxx * syy)))
    se = math.sqrt((1 + rho ** 2 / 2) / (n - 3))  # Bonett y Wright (2000), adecuado para Spearman
    z = math.atanh(rho)
    lo, hi = math.tanh(z - 1.645 * se), math.tanh(z + 1.645 * se)
    return {"rho": round(rho, 2), "ci90": [round(lo, 2), round(hi, 2)], "n": n}


# ------------------------------------------------------------------ V9.57: permutaciones por bloques y Holm
PERM_SEED = 20261220   # semilla fija: el mismo histórico da siempre el mismo p
PERM_N = 999
PERM_BLOCK = 7         # días seguidos se parecen (autocorrelación): se barajan semanas, no días sueltos


def _corr(a: list[float], b: list[float]) -> float | None:
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b, strict=True))
    saa, sbb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    return sab / math.sqrt(saa * sbb) if saa and sbb else None


def block_perm_p(rows: list[tuple], block: int = PERM_BLOCK, n_perm: int = PERM_N, seed: int = PERM_SEED) -> float | None:
    """p bilateral de la ρ de Spearman (parcial si hay controles) barajando bloques de días seguidos.

    ``rows`` en orden de fecha: (puntuación, resultado, *controles). Freedman–Lane: se baraja el residuo de la
    puntuación (descontados los controles) por bloques y se recalcula la correlación con el residuo del resultado.
    """
    import random
    n = len(rows)
    if n < 10:
        return None
    block = min(block, max(2, n // 6))  # al menos ~6 bloques; con pocos, apenas hay ordenaciones distintas
    ranks = [_ranks([r[i] for r in rows]) for i in range(len(rows[0]))]
    ctrl = ranks[2:]
    ex = _residuals(ranks[0], ctrl) if ctrl else ranks[0]
    ey = _residuals(ranks[1], ctrl) if ctrl else ranks[1]
    obs = _corr(ex, ey)
    if obs is None:
        return None
    rnd = random.Random(seed)
    hits = 0
    for _ in range(n_perm):
        off = rnd.randrange(n)  # bloques que empiezan en un punto al azar (circular): más ordenaciones posibles
        rot = ex[off:] + ex[:off]
        blocks = [rot[i:i + block] for i in range(0, n, block)]
        rnd.shuffle(blocks)
        px = [v for b in blocks for v in b]
        px = px[n - off:] + px[:n - off] if off else px
        c = _corr(px, ey)
        if c is not None and abs(c) >= abs(obs) - 1e-12:
            hits += 1
    return round((hits + 1) / (n_perm + 1), 3)


def holm(ps: dict) -> dict:
    """Corrección de Holm–Bonferroni para varias comparaciones a la vez (clave → p)."""
    items = sorted(((p, k) for k, p in ps.items() if p is not None))
    m, out, run = len(items), {}, 0.0
    for i, (p, k) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = round(run, 3)
    return out


# ------------------------------------------------------------------ V9.50: respuesta fisiológica a 24–48 h
PHYSIO_MIN_DAYS = 20
PHYSIO_BASE_DAYS = 28


def response_index(daily: dict) -> dict:
    """Respuesta de cada mañana: VFC en z menos FC en reposo en z, frente a tus 28 días anteriores (mediana y MAD).

    Más alto = mejor recuperado. Se excluyen las mañanas tras sueño de día (después de un TN): su VFC no es comparable.
    """
    days = sorted(daily)
    out = {}
    for i, d in enumerate(days):
        r = daily[d] or {}
        if r.get("sleep_context") == "day_sleep":
            continue
        lo = (date.fromisoformat(d) - timedelta(days=PHYSIO_BASE_DAYS)).isoformat()
        prev = [daily[x] for x in days[:i] if x >= lo and (daily[x] or {}).get("sleep_context") != "day_sleep"]
        zs = []
        for key, sign in (("hrv_ms", 1), ("resting_hr", -1)):
            v = _f(r.get(key))
            base = [x for x in (_f(p.get(key)) for p in prev) if x is not None]
            if v is None or len(base) < 10:
                continue
            sd = mad_sigma(base) or 0
            if sd > 0:
                zs.append(sign * (v - median(base)) / sd)
        if zs:
            out[d] = round(sum(zs) / len(zs), 3)
    return out


def _residuals(y: list[float], xs: list[list[float]]) -> list[float]:
    """Residuos de una regresión lineal de y sobre xs (con constante), por mínimos cuadrados."""
    cols = [[1.0] * len(y)] + xs
    k = len(cols)
    a = [[sum(ci * cj for ci, cj in zip(cols[i], cols[j], strict=True)) for j in range(k)] for i in range(k)]
    b = [sum(ci * yi for ci, yi in zip(cols[i], y, strict=True)) for i in range(k)]
    for i in range(k):  # eliminación de Gauss con pivote parcial
        piv = max(range(i, k), key=lambda r: abs(a[r][i]))
        if abs(a[piv][i]) < 1e-12:
            return y[:]
        a[i], a[piv], b[i], b[piv] = a[piv], a[i], b[piv], b[i]
        for r in range(i + 1, k):
            f = a[r][i] / a[i][i]
            a[r] = [x - f * yv for x, yv in zip(a[r], a[i], strict=True)]
            b[r] -= f * b[i]
    beta = [0.0] * k
    for i in reversed(range(k)):
        beta[i] = (b[i] - sum(a[i][j] * beta[j] for j in range(i + 1, k))) / a[i][i]
    return [yi - sum(beta[j] * cols[j][n] for j in range(k)) for n, yi in enumerate(y)]


def partial_spearman(rows: list[tuple]) -> dict | None:
    """ρ parcial de Spearman entre los dos primeros valores, descontando el resto (rangos y residuos), con IC 90 %."""
    n = len(rows)
    if n < 8:
        return None
    ranks = [_ranks([r[i] for r in rows]) for i in range(len(rows[0]))]
    ctrl = ranks[2:]
    ex, ey = _residuals(ranks[0], ctrl), _residuals(ranks[1], ctrl)
    mx, my = sum(ex) / n, sum(ey) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(ex, ey, strict=True))
    sxx, syy = sum((a - mx) ** 2 for a in ex), sum((b - my) ** 2 for b in ey)
    if not sxx or not syy:
        return None
    rho = max(-0.999, min(0.999, sxy / math.sqrt(sxx * syy)))
    se = math.sqrt((1 + rho ** 2 / 2) / (n - 3 - len(ctrl)))
    z = math.atanh(rho)
    return {"rho": round(rho, 2), "ci90": [round(math.tanh(z - 1.645 * se), 2), round(math.tanh(z + 1.645 * se), 2)], "n": n}


def physiology(usable: dict, daily: dict, today: str, scorer) -> dict:
    """¿Anticipa la puntuación de la mañana cómo responde tu cuerpo 24 y 48 h después?

    Se espera ρ positiva (mejor puntuación → mejor respuesta). La parcial descuenta la respuesta de esa misma mañana
    (la puntuación ya la incluye) y la carga de ese día (los días buenos sueles entrenar más fuerte).
    """
    resp = response_index(daily)
    srpe = {d: (_f((daily.get(d) or {}).get("srpe")) or 0.0) for d in daily}
    out = []
    for _, key, label in MODELS + [("decision", "decision", "Decisión operativa")]:
        score = scorer(key)
        row = {"id": key, "label": label}
        for h in (1, 2):
            raw, part = [], []
            for d, p in sorted(usable.items()):
                t = (date.fromisoformat(d) + timedelta(days=h)).isoformat()
                sc = score(p)
                if t > today or sc is None or t not in resp:
                    continue
                raw.append((sc, resp[t]))
                if d in resp:  # a 48 h también se descuenta lo que entrenaste el día intermedio
                    loads = [srpe.get((date.fromisoformat(d) + timedelta(days=k)).isoformat(), 0.0) for k in range(h)]
                    part.append((sc, resp[t], resp[d], *loads))
            row[f"h{24 * h}"] = spearman(raw)
            row[f"h{24 * h}_parcial"] = partial_spearman(part)
            if row[f"h{24 * h}_parcial"]:  # V9.57: p por bloques de una semana (Freedman–Lane)
                row[f"h{24 * h}_parcial"]["p_bloques"] = block_perm_p(part)
        out.append(row)
    fam = {(m["id"], h): m[h]["p_bloques"] for m in out for h in ("h24_parcial", "h48_parcial")
           if m["id"] != "decision" and m.get(h) and m[h].get("p_bloques") is not None}
    for (mid, h), ph in holm(fam).items():
        next(m for m in out if m["id"] == mid)[h]["p_holm"] = ph
    return {"models": out, "verdict": physiology_verdict(out),
            "outcome": "VFC (z) − FC en reposo (z) frente a los 28 días previos; sin mañanas tras sueño de día",
            "expected_sign": "positivo", "min_days": PHYSIO_MIN_DAYS}


def physiology_verdict(models: list[dict]) -> str:
    usable = [m for m in models if m["id"] != "decision" and m.get("h24_parcial")]
    n = max((m["h24_parcial"]["n"] for m in usable), default=0)
    if n < PHYSIO_MIN_DAYS:
        return f"Respuesta fisiológica: acumulando datos ({n}/{PHYSIO_MIN_DAYS} días con puntuación y VFC y FC de la mañana siguiente)."
    best = max(usable, key=lambda m: m["h24_parcial"]["rho"])
    r24 = best["h24_parcial"]
    tail = ""
    cand = [(m, h) for m in usable for h in ("h24_parcial", "h48_parcial") if m.get(h) and m[h]["ci90"][1] < 0]
    if cand:
        m, h = min(cand, key=lambda x: x[0][x[1]]["rho"])
        r, raw, hh = m[h], m.get(h.replace("_parcial", "")), h[1:3]
        if raw and raw["ci90"][1] < 0 and (r.get("p_holm") is None or r["p_holm"] < 0.10):  # V9.52/V9.57
            tail = (f". Ojo: con el {m['label']} pasa lo contrario a {hh} h (ρ {raw['rho']:+.2f}; parcial {r['rho']:+.2f}, IC90 "
                    f"{r['ci90'][0]:+.2f} a {r['ci90'][1]:+.2f}): los días con mejor puntuación van seguidos de peor respuesta. "
                    "Es descriptivo, no causal")
        else:
            tail = (f". A {hh} h, la parte de la puntuación del {m['label']} que no viene de tu VFC y FC de esa mañana va en "
                    f"contra (ρ parcial {r['rho']:+.2f}), pero sin descontar no hay relación clara (ρ "
                    f"{raw['rho'] if raw else 0:+.2f}): no indica que tras un día bueno encadenes carga")
    if r24["ci90"][0] > 0 and (r24.get("p_holm") is None or r24["p_holm"] < 0.10):  # V9.57: también por bloques y Holm
        return (f"Respuesta fisiológica: el {best['label']} anticipa cómo responde tu cuerpo al día siguiente, más allá de cómo "
                f"amaneciste y de lo que entrenaste (ρ parcial {r24['rho']:+.2f}, IC90 {r24['ci90'][0]:+.2f} a "
                f"{r24['ci90'][1]:+.2f}, n {r24['n']}){tail}.")
    return (f"Respuesta fisiológica: ningún modelo anticipa todavía la VFC y la FC de la mañana siguiente más allá de cómo "
            f"amaneciste y de lo que entrenaste (el más cercano, {best['label']}: ρ parcial {r24['rho']:+.2f}, IC90 "
            f"{r24['ci90'][0]:+.2f} a {r24['ci90'][1]:+.2f}, n {r24['n']}){tail}.")


# ------------------------------------------------------------------ V9.66: tu app (v2) frente a Garmin
RIVAL_BOOT = 600
# el juez es «manana»: lo que contestas al despertar, antes de entrenar; lo demás solo describe
RIVAL = [("manana", "Cómo te levantas, de 0 a 10", "cómo dices que te levantas"),
         ("sueno", "Cómo sientes que has dormido", "cómo sientes que has dormido"),
         ("cansancio", "Cansancio", "tu cansancio"),
         ("esfuerzo", "Lo que te cuesta la sesión", "lo que te cuesta la sesión"),
         ("wod", "Rendir en el WOD frente a lo estimado", "cómo rindes en el WOD")]


def garmin_morning(root: Path, daily: dict, sessions: dict) -> dict:
    """Training Readiness de la mañana, por día. No cuenta si Garmin lo calculó con el entreno de ese día ya empezado."""
    import json
    try:
        ext = json.loads((Path(root) / "garmin_extended.json").read_text(encoding="utf-8")).get("days") or {}
    except (OSError, ValueError, AttributeError):
        ext = {}
    first, out = first_session_start(sessions), {}
    for d, r in daily.items():
        v = _f((r or {}).get("garmin_readiness"))
        t = ((ext.get(d) or {}).get("training_readiness") or {}).get("timestamp_local")
        if v is not None and not _after(t, first.get(d)):
            out[d] = v
    return out


def survey_items(root: Path, sessions: dict) -> tuple[dict, set]:
    """Sueño sentido y cansancio de cada día (más alto = mejor) y los días contestados después de entrenar.

    Manda la encuesta al despertar; si no hay, la del día."""
    from . import sensations
    entries, first = sensations.load(root), first_session_start(sessions)
    full, morning = sensations.by_date(entries, "9999-12-31"), sensations.morning_by_date(entries)
    out: dict = {"sueno": {}, "cansancio": {}}
    after = set()
    for d in sorted(set(full) | set(morning)):
        m = morning.get(d) or {}
        early = not (m.get("time") and _after(f"{d}T{m['time']}:00", first.get(d)))
        for k, vals in out.items():
            v = sensations.level(m, k) if early else None
            if v is None:
                v = sensations.level(full.get(d) or {}, k)
                if v is not None and (full[d].get("moment") == "después del entreno" or not early):
                    after.add(d)
            if v is not None:
                vals[d] = -v
    return out, after


def _diff_ci(rows: list[tuple], n_boot: int = RIVAL_BOOT, seed: int = PERM_SEED) -> list[float] | None:
    """IC 90 % de ρ(app) − ρ(Garmin) con los mismos días, remuestreando bloques de días seguidos (semilla fija)."""
    import random
    n, rnd, out = len(rows), random.Random(seed), []
    block = min(PERM_BLOCK, max(2, n // 6))
    for _ in range(n_boot):
        s: list[tuple] = []
        while len(s) < n:
            k = rnd.randrange(n)
            s += [rows[(k + j) % n] for j in range(block)]
        a, b, y = (_ranks([r[i] for r in s[:n]]) for i in range(3))
        ca, cb = _corr(a, y), _corr(b, y)
        if ca is not None and cb is not None:
            out.append(ca - cb)
    if len(out) < n_boot * 0.8:
        return None  # casi todos los días iguales: no hay nada que comparar
    out.sort()
    return [round(out[int(len(out) * 0.05)], 2), round(out[int(len(out) * 0.95) - 1], 2)]


def rival(usable: dict, garmin: dict, outcomes: dict, after: set | None = None) -> dict:
    """¿Qué puntuación acierta más, la tuya (v2) o la de Garmin? Mismos días para las dos; ρ positiva = acierta.

    Gana una solo si acierta algo (ρ > 0) y el intervalo de la diferencia no incluye el 0. Nunca cambia la decisión."""
    items = []
    for key, label, short in RIVAL:
        y = outcomes.get(key) or {}
        rows = [(d, _f(usable[d].get("v2_score")), garmin.get(d), y[d]) for d in sorted(usable) if d in y]
        rows = [r for r in rows if r[1] is not None and r[2] is not None]
        a, b = spearman([(r[1], r[3]) for r in rows]), spearman([(r[2], r[3]) for r in rows])
        it = {"id": key, "label": label, "short": short, "n": len(rows), "app": a["rho"] if a else None,
              "garmin": b["rho"] if b else None, "diff_ci90": None, "winner": None}
        if after and key in ("sueno", "cansancio"):
            it["n_after"] = sum(r[0] in after for r in rows)
        if a and b and len(rows) >= SURVEY_MIN_DAYS:
            ci = it["diff_ci90"] = _diff_ci([r[1:] for r in rows])
            it["winner"] = ("app" if ci and ci[0] > 0 and a["rho"] > 0 else
                            "garmin" if ci and ci[1] < 0 and b["rho"] > 0 else "empate")
        items.append(it)
    return {"items": items, "judge": RIVAL[0][0], "min_days": SURVEY_MIN_DAYS, "verdict": rival_verdict(items)}


def rival_verdict(items: list[dict]) -> str:
    f = lambda x: f"{x:.2f}".replace(".", ",").replace("-", "−")  # noqa: E731
    who = {"app": "tu app", "garmin": "Garmin"}
    judge = items[0]
    clear = [x for x in items[1:] if x["winner"] in who]
    rest = "; ".join(f"{who[x['winner']]} refleja mejor {x['short']} ({f(x['app'])} frente a {f(x['garmin'])}, {x['n']} días)" for x in clear)
    seen = [x for x in items[1:] if x["winner"]]
    if judge["winner"] is None:
        tail = (f" De momento, {rest}" + ("; en lo demás no hay diferencia clara." if len(clear) < len(seen) else ".") if rest else
                " De momento no hay diferencia clara en lo demás." if seen else "")
        return (f"Tu app frente a Garmin: acumulando datos ({judge['n']}/{SURVEY_MIN_DAYS} mañanas con tu recuperación de 0 a 10, "
                f"antes de entrenar).{tail}")
    head = {"app": "gana tu app", "garmin": "gana Garmin", "empate": "empate"}[judge["winner"]]
    return (f"Tu app frente a Garmin: {head} al reflejar {judge['short']} ({f(judge['app'])} frente a {f(judge['garmin'])}, "
            f"{judge['n']} mañanas)." + (f" Además, {rest}." if rest else ""))


# ------------------------------------------------------------------ evaluación
def evaluate(predictions: dict, daily: dict, sessions: dict, today: str, cfg: dict, categorize,
             survey: dict | None = None, survey_after: tuple[int, int] | None = None, morning: dict | None = None,
             garmin: dict | None = None, outcomes: dict | None = None, after: set | None = None) -> dict:
    need = cfg.get("min_validation_days", 20)
    effort = effort_by_day(sessions, categorize)
    max_rpe = max_rpe_by_day(sessions)
    first_start = first_session_start(sessions)
    usable = {d: p for d, p in predictions.items()
              if d <= today and str(p.get("after_training")) != "1"
              and not _after(p.get("recorded_at"), first_start.get(d))}

    def scorer(key):
        if key == "decision":
            return lambda p: ZONE_SCORE.get(p.get("decision_zone"))
        return lambda p: _f(p.get(f"{key}_score"))

    models = []
    for _, key, label in MODELS + [("decision", "decision", "Decisión operativa")]:
        score = scorer(key)
        eff = [(score(p), effort[d]) for d, p in usable.items() if score(p) is not None and d in effort]
        feel = [(score(p), next_morning_feel(daily, d)) for d, p in usable.items()
                if d < today and score(p) is not None and next_morning_feel(daily, d) is not None]
        by_zone: dict = {}
        zkey = "decision_zone" if key == "decision" else f"{key}_zone"
        for d, p in usable.items():
            if d in effort and p.get(zkey):
                by_zone.setdefault(p[zkey], []).append(effort[d])
        nxt = lambda d: (date.fromisoformat(d) + timedelta(days=1)).isoformat()  # noqa: E731
        surv = [(score(p), (survey or {})[nxt(d)]) for d, p in usable.items()
                if d < today and score(p) is not None and nxt(d) in (survey or {})]
        morn = [(score(p), (morning or {})[d]) for d, p in usable.items() if score(p) is not None and d in (morning or {})]
        models.append({"id": key, "label": label, "effort": spearman(eff), "next_feel": spearman(feel),
                       "next_survey": spearman(surv), "n_survey": len(surv),
                       "morning_survey": spearman(morn), "n_morning": len(morn),
                       "n_effort": len(eff), "n_feel": len(feel),
                       "effort_by_zone": {z: {"n": len(v), "mean_z": round(sum(v) / len(v), 2)}
                                          for z, v in sorted(by_zone.items())}})
    trained_days = [d for d in usable if d in max_rpe]
    exceeded = [d for d in trained_days
                if _f(usable[d].get("rpe_cap")) is not None and max_rpe[d] > _f(usable[d]["rpe_cap"])]
    # Comparación justa: v2 y v3 sobre los mismos días (ambos con puntuación y resultado)
    s2, s3 = scorer("v2"), scorer("v3")
    common = sorted(d for d, p in usable.items() if d in effort and s2(p) is not None and s3(p) is not None)
    e2 = spearman([(s2(usable[d]), effort[d]) for d in common])
    e3 = spearman([(s3(usable[d]), effort[d]) for d in common])
    # V9.57: p por bloques de una semana para cada modelo y Holm sobre los cuatro (comparaciones múltiples)
    fam = {}
    for m in models:
        sc = scorer(m["id"])
        rows = [(sc(usable[d]), effort[d]) for d in sorted(usable) if d in effort and sc(usable[d]) is not None]
        fam[m["id"]] = block_perm_p(rows)
        if m.get("effort"):
            m["effort"]["p_bloques"] = fam[m["id"]]
    for mid, ph in holm(fam).items():
        m = next(x for x in models if x["id"] == mid)
        if m.get("effort"):
            m["effort"]["p_holm"] = ph
    p3 = next((m["effort"].get("p_holm") for m in models if m["id"] == "v3" and m.get("effort")), None)
    n_eff = len(common)
    if n_eff < need:
        status, verdict = "acumulando", (f"Acumulando datos: {n_eff}/{need} días con entrenamiento, RPE y "
                                          "predicción de la mañana del v2 y del v3. Aún no hay veredicto.")
    else:
        # V9.57: además del intervalo, que resista días seguidos parecidos y las cuatro comparaciones (p Holm < 0,10)
        useful3 = e3 is not None and e3["ci90"][1] < 0 and (p3 is None or p3 < 0.10)
        better = useful3 and e2 is not None and e3["rho"] <= e2["rho"] - 0.10
        if better:
            status, verdict = "v3_mejor", ("El v3 anticipa mejor que el v2 el esfuerzo relativo. Puede "
                                           "valorarse promoverlo (model_validated: true).")
        elif useful3:
            status, verdict = "v3_util", ("El v3 es útil, pero no claramente mejor que el v2: el v2 sigue como oficial y el v3 como experimental. "
                                           "Los dos limitan la zona del día (manda el más prudente); el v3 no sustituye al v2.")
        elif e3 is not None and e3["ci90"][1] < 0:
            status, verdict = "v3_no_probado", (f"El v3 parece relacionarse con el esfuerzo (ρ {e3['rho']:+.2f}), pero no resiste la "
                                                 f"prueba por bloques con corrección por comparaciones múltiples (p {p3:.2f}): los "
                                                 "días seguidos se parecen y hay cuatro modelos comparados. El v2 sigue como oficial; "
                                                 "el v3 solo puede hacer más prudente la zona del día.")
        else:
            status, verdict = "v3_no_probado", ("El v3 todavía no muestra relación clara con el esfuerzo: el v2 sigue como oficial. El v3 solo puede "
                                                 "hacer más prudente la zona del día, nunca subirla.")
    return {
        "method": "spearman_ic90_fisher + permutación por bloques de 7 días (semilla fija) + Holm", "outcome": "esfuerzo_relativo_ln_srpe_por_carga_z_por_tipo",
        "expected_sign": "negativo", "min_days": need, "status": status, "verdict": verdict,
        "predictions": len(predictions), "first_prediction": min(predictions) if predictions else None,
        "training_days": len(trained_days), "days_over_cap": len(exceeded), "models": models,
        "adherence": adherence(usable, predictions, daily, max_rpe, today),
        "survey_verdict": survey_verdict(models, survey_after or (0, 0)),
        "morning_verdict": morning_verdict(models),
        "physiology": physiology(usable, daily, today, scorer),
        "paired": {"n": n_eff, "v2": e2, "v3": e3},
        "rival": rival(usable, garmin, {**(outcomes or {}), "manana": {d: -v for d, v in (morning or {}).items()},
                                        "esfuerzo": {d: -z for d, z in effort.items()}}, after) if garmin else None,
    }


def update(root: Path, result: dict, slot: str, daily: dict, sessions: dict, cfg: dict, write: bool) -> dict:
    from .report import categorize
    path = Path(root) / cfg["history_dir"] / "model_predictions.csv"
    rows = record_prediction(read_predictions(path), result, slot)
    if write:
        write_predictions(path, rows)
    garmin, items, after = {}, {}, set()
    try:  # V9.66: la comparación con Garmin es un extra; un dato raro no deja al día sin decisión
        from .wod_estimate import load_history, performance_by_day
        items, after = survey_items(Path(root), sessions)
        items["wod"] = performance_by_day(load_history(root))
        garmin = garmin_morning(Path(root), daily, sessions)
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("validacion:garmin", exc)
    return evaluate(rows, daily, sessions, result["date"], cfg, categorize, survey_index(Path(root)),
                    survey_after_share(Path(root)), morning_survey_index(Path(root), sessions), garmin, items, after)
