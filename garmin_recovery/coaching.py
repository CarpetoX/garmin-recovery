"""Criterio de entrenamiento sobre el historial completo (V9.1). Funciones puras salvo `load_*`.

- Carga estimada de sesiones sin RPE: TRIMP × tu relación mediana sRPE/TRIMP (de tus sesiones con RPE). Se muestra
  aparte y marcada como estimada; no cambia el sRPE oficial ni tu decisión de no puntuar esas sesiones.
- Semanas completas (lunes–domingo) con carga oficial + estimada y aviso orientativo de semana de descarga.
- Días post-TN: comparación mes a mes de recuperación y RPE frente al resto de días, y aviso para hoy.
- Tests de referencia periódicos (tests_registro.json y filas de la hoja con «benchmark»): catálogo, mejor marca,
  cambio y próximo test sugerido (V9.13: con pruebas aeróbicas y la que toca hacer).
"""
from __future__ import annotations

import csv
import json
from datetime import date as _date, timedelta
from pathlib import Path
from statistics import median

RATIO_MIN_N = 8          # sesiones con RPE y TRIMP necesarias para estimar
LIGHT_WEEK = 0.70        # semana ligera: ≤ 70 % de tu semana media
HEAVY_RUN = 3            # semanas seguidas sin semana ligera para sugerir descarga
TEST_EVERY_DAYS = 56     # repetir cada test hacia las 8 semanas


def _f(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if x == x else None


def _d(v):
    s = str(v or "")[:10]
    try:
        _date.fromisoformat(s)
    except ValueError:
        return None
    return s


def load_sessions(root: str | Path) -> list[dict]:
    p = Path(root) / "history" / "sessions.csv"
    try:
        with p.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
    except OSError:
        return []
    out = []
    for r in rows:
        if str(r.get("removed") or "").strip().lower() in ("1", "1.0", "true", "yes") or not _d(r.get("date")):
            continue
        out.append({"id": r.get("id"), "date": _d(r["date"]), "label": r.get("label") or r.get("name"),
                    "minutes": _f(r.get("duration_min")), "trimp": _f(r.get("trimp")), "rpe": _f(r.get("rpe")), "srpe": _f(r.get("srpe"))})
    return out


def load_daily(root: str | Path) -> dict[str, dict]:
    p = Path(root) / "history" / "daily.csv"
    try:
        with p.open(encoding="utf-8", newline="") as fh:
            return {r["date"]: r for r in csv.DictReader(fh) if _d(r.get("date"))}
    except (OSError, KeyError):
        return {}


# ---------------------------------------------------------------- carga

def srpe_trimp_ratio(sessions: list[dict]) -> dict | None:
    rs = [s["srpe"] / s["trimp"] for s in sessions if s.get("rpe") is not None and (s.get("srpe") or 0) > 0 and (s.get("trimp") or 0) > 0]
    if len(rs) < RATIO_MIN_N:
        return None
    return {"ratio": median(rs), "n": len(rs)}


def with_estimate(sessions: list[dict], ratio: dict | None) -> list[dict]:
    """Cada sesión con `load_official` (sRPE) y `load_estimated` (solo sin RPE y con TRIMP)."""
    out = []
    for s in sessions:
        est = None
        if s.get("rpe") is None and ratio and (s.get("trimp") or 0) > 0:
            est = s["trimp"] * ratio["ratio"]
        out.append(dict(s, load_official=(s.get("srpe") or 0) if s.get("rpe") is not None else 0, load_estimated=est))
    return out


def complete_weeks(sessions: list[dict], today: str, n: int = 8) -> list[dict]:
    """Semanas lunes–domingo completas y cubiertas por el historial (nunca la semana en curso)."""
    t = _date.fromisoformat(today)
    monday = t - timedelta(days=t.weekday())
    first = min((s["date"] for s in sessions), default=None)
    out = []
    for i in range(n, 0, -1):
        mon = monday - timedelta(days=7 * i)
        sun = mon + timedelta(days=6)
        if not first or mon.isoformat() < first:
            continue
        ws = [s for s in sessions if mon.isoformat() <= s["date"] <= sun.isoformat()]
        off = sum(s.get("load_official") or 0 for s in ws)
        est = sum(s.get("load_estimated") or 0 for s in ws)
        out.append({"monday": mon.isoformat(), "sessions": len(ws), "days": len({s["date"] for s in ws}),
                    "official": round(off), "estimated": round(est), "total": round(off + est),
                    "hard": sum(1 for s in ws if (s.get("rpe") or 0) >= 8), "unscored": sum(1 for s in ws if s.get("rpe") is None)})
    return out


def deload(weeks: list[dict]) -> dict:
    """Sugerencia orientativa: ≥ 3 semanas completas seguidas sin semana ligera (≤ 70 % de tu media)."""
    if len(weeks) < 4:
        return {"status": "insufficient", "weeks": len(weeks)}
    mean = sum(w["total"] for w in weeks) / len(weeks)
    if mean <= 0:
        return {"status": "insufficient", "weeks": len(weeks)}
    light = [w for w in weeks if w["total"] <= LIGHT_WEEK * mean]
    last_light = light[-1]["monday"] if light else None
    run = 0
    for w in reversed(weeks):
        if w["total"] <= LIGHT_WEEK * mean:
            break
        run += 1
    return {"status": "due" if run >= HEAVY_RUN else "ok", "run": run, "mean": round(mean), "last_light": last_light,
            "threshold": round(LIGHT_WEEK * mean), "weeks": len(weeks)}


# ---------------------------------------------------------------- post-TN

def post_tn_months(daily: dict[str, dict], sessions: list[dict], context_of) -> list[dict]:
    """Por mes: días post-TN frente al resto (recuperación oficial media y RPE medio de las sesiones de esos días)."""
    rpe_by_day: dict[str, list] = {}
    for s in sessions:
        if s.get("rpe") is not None:
            rpe_by_day.setdefault(s["date"], []).append(s["rpe"])
    months: dict[str, dict] = {}
    for d, r in daily.items():
        ctx = context_of(d)
        if ctx is None:
            continue
        m = months.setdefault(d[:7], {"post": {"score": [], "rpe": []}, "rest": {"score": [], "rpe": []}})
        g = m["post" if ctx == "post-TN" else "rest"]
        sc = _f(r.get("v2_score"))
        if sc is not None:
            g["score"].append(sc)
        g["rpe"] += rpe_by_day.get(d, [])
    out = []
    for m in sorted(months):
        row = {"month": m}
        for k in ("post", "rest"):
            g = months[m][k]
            row[k] = {"days_scored": len(g["score"]), "score": round(sum(g["score"]) / len(g["score"])) if g["score"] else None,
                      "rpe": round(sum(g["rpe"]) / len(g["rpe"]), 1) if g["rpe"] else None, "sessions": len(g["rpe"]),
                      "score_sum": sum(g["score"]), "rpe_sum": sum(g["rpe"])}  # sumas sin redondear para juntar meses
        if row["post"]["days_scored"] or row["post"]["sessions"]:
            out.append(row)
    return out


def post_tn_today(months: list[dict]) -> dict | None:
    """Resumen de todos los meses para el aviso de hoy (solo si hay al menos 3 días post-TN con puntuación)."""
    def pooled(group, total, count):
        n = sum(r[group][count] for r in months)
        return (round(sum(r[group][total] for r in months) / n, 1) if n else None), n
    score, n = pooled("post", "score_sum", "days_scored")
    if n < 3:
        return None
    rpe, n_rpe = pooled("post", "rpe_sum", "sessions")
    rest, n_rest = pooled("rest", "score_sum", "days_scored")
    return {"days": n, "score": score, "rpe": rpe, "rpe_sessions": n_rpe, "rest_score": rest, "rest_days": n_rest}


# ---------------------------------------------------------------- tests

TESTS = {  # clave: (nombre, unidad, mejor = "low" | "high", descripción)
    "fran": ("Fran", "s", "low", "21-15-9 thrusters 43 kg + dominadas"),
    "grace": ("Grace", "s", "low", "30 clean & jerk 61 kg"),
    "helen": ("Helen", "s", "low", "3 rondas: 400 m carrera, 21 swings 24 kg, 12 dominadas"),
    "remo_500": ("Remo 500 m", "s", "low", "500 m a máxima intensidad"),
    "dominadas_max": ("Dominadas estrictas", "reps", "high", "máximo seguido, sin kipping"),
    "sentadilla_3rm": ("Sentadilla trasera 3RM", "kg", "high", "3 repeticiones máximas"),
    "peso_muerto_3rm": ("Peso muerto 3RM", "kg", "high", "3 repeticiones máximas"),
    "banca_3rm": ("Press banca 3RM", "kg", "high", "3 repeticiones máximas"),
    # V9.13: pruebas de motor aeróbico (forma física general), para repetir cada 6–8 semanas
    "cindy": ("Cindy", "reps", "high", "AMRAP 20 min: 5 dominadas, 10 flexiones, 15 sentadillas al aire (total de repeticiones)"),
    "jackie": ("Jackie", "s", "low", "1000 m remo, 50 thrusters 20 kg, 30 dominadas"),
    "karen": ("Karen", "s", "low", "150 wall balls 9 kg"),
    "remo_2000": ("Remo 2000 m", "s", "low", "2000 m a ritmo de prueba"),
    # V9.42: la batería elegida por el atleta (20/12/2026)
    "squat_clean_1rm": ("Squat clean 1RM", "kg", "high", "1 repetición máxima, recepción en sentadilla completa"),
    "squat_snatch_1rm": ("Squat snatch 1RM", "kg", "high", "1 repetición máxima, recepción en sentadilla completa"),
    "hspu_max": ("HSPU, máximo seguido", "reps", "high", "handstand push-ups seguidos sin bajar de la pared; anota si son estrictas o con kipping"),
}
# V9.42: batería de tests elegida por el atleta, uno o dos por dominio, a repetir cada 6–8 semanas en las mismas condiciones
BATTERY = (("Fuerza", ("sentadilla_3rm", "peso_muerto_3rm")), ("Halterofilia", ("squat_snatch_1rm", "squat_clean_1rm")),
           ("Gimnasia", ("dominadas_max", "hspu_max")), ("Motor aeróbico", ("remo_2000",)), ("Metcon", ("fran",)))
# Orden de la semana de tests: lo pesado separado al menos 48 h; nada tras un TN ni con la app en rojo
BATTERY_PLAN = (("Día 1", ("sentadilla_3rm", "dominadas_max")),
                ("Día 2 (48 h después)", ("squat_snatch_1rm", "squat_clean_1rm", "hspu_max")),
                ("Día 3 (48 h después)", ("peso_muerto_3rm", "remo_2000")),
                ("Día 4 (48 h después)", ("fran",)))
BATTERY_RULES = ("Mismo calentamiento cada vez, descansado (no tras un TN ni con la app en rojo) y a la misma hora aproximada.",
                 "3RM y 1RM: aproximaciones fijas; máximo 3 intentos a la carga final.",
                 "Anota si algo cambia (escalado, kipping, otro remo): el test solo es comparable consigo mismo.")
AEROBIC = ("remo_2000", "helen", "cindy", "jackie", "karen")  # V9.42: el remo 2000 m es el de la batería  # V9.13: los que mejor reflejan la forma aeróbica
TESTS_FILE = "tests_registro.json"



def battery_status(entries: list[dict], today: str) -> list[dict]:
    """V9.42: estado de cada test de la batería: sin hacer, hecho (último valor y fecha) o «toca repetirlo» (≥ 8 semanas)."""
    t = _date.fromisoformat(today)
    last: dict[str, dict] = {}
    for e in entries:
        k = e.get("test")
        if k in TESTS and str(e.get("date")) > str((last.get(k) or {}).get("date") or ""):
            last[k] = e
    out = []
    for domain, keys in BATTERY:
        for k in keys:
            e = last.get(k)
            days = (t - _date.fromisoformat(str(e["date"]))).days if e else None
            out.append({"domain": domain, "test": k, "name": TESTS[k][0], "unit": TESTS[k][1], "desc": TESTS[k][3],
                        "last": e.get("value") if e else None, "date": e.get("date") if e else None,
                        "state": "pendiente" if not e else ("toca" if days >= TEST_EVERY_DAYS else "hecho"), "days": days})
    return out


def load_tests(root: str | Path) -> list[dict]:
    try:
        data = json.loads((Path(root) / TESTS_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = None
    e = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(e, list):
        e = []
    out = []
    for x in e:
        v = _f(x.get("value")) if isinstance(x, dict) else None
        if isinstance(x, dict) and x.get("test") in TESTS and _d(x.get("date")) and v is not None and abs(v) < 1e7:
            out.append(dict(x, date=_d(x["date"]), value=v, scaled=x.get("scaled") if isinstance(x.get("scaled"), str) else ""))
    return out + sheet_tests(root)  # V9.13: también los marcados como benchmark en la hoja


def sheet_tests(root: str | Path) -> list[dict]:
    """V9.13: tests apuntados en la hoja: filas con ``"benchmark": "<clave>"`` en el Detalle JSON.

    Valor: tiempo oficial (``finish_time_seconds``) si el test es por tiempo y se terminó; repeticiones totales
    (``performed.total_reps``) si es por repeticiones; ``benchmark_load_kg`` si es por carga.
    """
    try:
        tf = json.loads((Path(root) / "training_feedback.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = []
    for r in (tf.get("source_rows_AH") if isinstance(tf, dict) else None) or []:
        if not isinstance(r, dict):
            continue
        try:
            d = json.loads(r.get("Detalle JSON") or "{}")
        except (TypeError, ValueError):
            continue
        key = d.get("benchmark") if isinstance(d, dict) else None
        if key not in TESTS or not _d(r.get("Fecha")):
            continue
        unit = TESTS[key][1]
        perf = d.get("performed") if isinstance(d.get("performed"), dict) else {}
        if unit == "s":
            v = _f(d.get("finish_time_seconds")) if perf.get("completed", True) is not False else None
        elif unit == "reps":
            v = _f(perf.get("total_reps"))
        else:
            v = _f(d.get("benchmark_load_kg"))
        if v is None or abs(v) >= 1e7:
            continue
        out.append({"date": _d(r["Fecha"]), "test": key, "value": v, "source": "sheet",
                    "scaled": d.get("scaled") if isinstance(d.get("scaled"), str) else ""})
    return out


def next_aerobic_test(entries: list[dict], today: str) -> dict | None:
    """V9.13: la prueba aeróbica que toca: la primera sin hacer o la que más tiempo lleva sin repetirse (≥ 8 semanas)."""
    t = _date.fromisoformat(today)
    last: dict[str, str] = {}
    for e in entries:
        if e.get("test") in AEROBIC and str(e.get("date")) > last.get(e["test"], ""):
            last[e["test"]] = str(e["date"])
    never = [k for k in AEROBIC if k not in last]
    if not last and never:
        k = never[0]
        return {"test": k, "name": TESTS[k][0], "desc": TESTS[k][3], "reason": "first", "days_since": None}
    due = sorted(((t - _date.fromisoformat(d)).days, k) for k, d in last.items())
    if due and due[-1][0] >= TEST_EVERY_DAYS:
        k = due[-1][1]
        return {"test": k, "name": TESTS[k][0], "desc": TESTS[k][3], "reason": "due", "days_since": due[-1][0]}
    if never:
        k = never[0]
        return {"test": k, "name": TESTS[k][0], "desc": TESTS[k][3], "reason": "new", "days_since": None}
    return None


def record_test(root: str | Path, day: str, test: str, value: float, note: str | None = None, scaled: str | None = None,
                extra: dict | None = None) -> dict:
    if test not in TESTS:
        raise ValueError(f"test desconocido: {test}")
    if not _d(day) or _f(value) is None or abs(_f(value)) >= 1e7:
        raise ValueError("fecha o valor no válidos")
    p = Path(root) / TESTS_FILE
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
            raise ValueError
    except (OSError, ValueError):
        data = {"_comentario": "Tests de referencia periódicos (cada 6–8 semanas). Tiempos en segundos, cargas en kg.", "entries": []}
    entry = {"date": _d(day), "test": test, "value": float(value), **(extra or {})}  # V9.30: registro_id, source
    if scaled:
        entry["scaled"] = scaled  # p. ej. «thrusters 35 kg»: solo se compara con la misma versión
    if note:
        entry["note"] = note
    data["entries"].append(entry)
    data["entries"].sort(key=lambda e: (str(e.get("date")), str(e.get("test"))))
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return entry


def tests_summary(entries: list[dict], today: str) -> list[dict]:
    """Por test (y versión): última marca, la anterior, la mejor, el cambio y si toca repetirlo."""
    t = _date.fromisoformat(today)
    groups: dict[tuple, list] = {}
    for e in entries:
        groups.setdefault((e["test"], e.get("scaled") or ""), []).append(e)
    out = []
    for (key, scaled), es in groups.items():
        es = sorted(es, key=lambda e: e["date"])
        name, unit, better, desc = TESTS[key]
        vals = [_f(e["value"]) for e in es]
        best = min(vals) if better == "low" else max(vals)
        last, prev = es[-1], (es[-2] if len(es) >= 2 else None)
        change = (_f(last["value"]) - _f(prev["value"])) if prev else None
        improved = None if change is None or change == 0 else ((change < 0) if better == "low" else (change > 0))
        days_since = (t - _date.fromisoformat(last["date"])).days
        out.append({"test": key, "name": name, "unit": unit, "better": better, "scaled": scaled, "desc": desc,
                    "last": _f(last["value"]), "last_date": last["date"], "prev": _f(prev["value"]) if prev else None,
                    "prev_date": prev["date"] if prev else None, "best": best, "change": change, "improved": improved,
                    "count": len(es), "due": days_since >= TEST_EVERY_DAYS, "days_since": days_since})
    out.sort(key=lambda r: list(TESTS).index(r["test"]))
    return out


def fmt_value(v, unit: str) -> str:
    if v is None:
        return "—"
    if unit == "s":
        v = int(round(v))
        return f"{v // 60}:{v % 60:02d}"
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return s.replace(".", ",") + (" kg" if unit == "kg" else "")
