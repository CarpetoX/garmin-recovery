"""V9.14: «¿Estoy mejorando?» en la web: semana a semana, antes y ahora, y halterofilia frente a lo previsto.

Todo sale de los datos del repositorio en cada Sync:

* Sesiones, días y sRPE: ``records.build_sessions`` (activities.json + training_feedback.json).
* Kg con peso libre: series de fuerza de la hoja (barra, mancuernas, kettlebell, balón, lastre; sin máquinas ni peso
  corporal) y, en los WOD, solo los kg que constan en el Detalle JSON: ``wod_volume_kg`` (total del WOD) o, si no está,
  la suma de las claves ``*_volume_kg``. Un WOD sin ese dato no suma.
* FC en reposo, VFC y sueño: medias semanales de garmin_heart_rate.json y garmin_sleep_history.json.
* Halterofilia: mejor single real (``athlete_progress.olympic_lifts``) frente a la proyección guardada en
  ``proyeccion_halterofilia.json`` (una estimación, no una medición).
"""
from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path

FREE_UNITS = {"kg_total_barra", "kg_total_dos_mancuernas", "kg_mancuerna", "kg_kettlebell", "kg_balon", "lastre_kg"}
COMPARE_WEEKS = 4


def _read(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v else None


def _monday(d: str) -> str:
    x = date.fromisoformat(d[:10])
    return (x - timedelta(days=x.weekday())).isoformat()


def strength_kg(detail: dict) -> float:
    """Kg de las series de fuerza con peso libre (verified_volume_kg si consta; si no, reps × carga × series)."""
    if not isinstance(detail, dict) or detail.get("type") == "metcon":
        return 0.0
    total = 0.0
    for ex in detail.get("exercises") or []:
        if not isinstance(ex, dict) or ex.get("load_unit") not in FREE_UNITS:
            continue
        v = _num(ex.get("verified_volume_kg"))
        if v is not None:
            total += v
            continue
        for s in ex.get("sets") or []:
            if isinstance(s, dict) and not s.get("bar_empty"):
                load, reps = _num(s.get("load_kg")), _num(s.get("reps"))
                if load and reps:
                    total += load * reps * (_num(s.get("count")) or 1)
    return total


def wod_kg(detail: dict) -> float | None:
    """Kg de un WOD solo si el Detalle JSON los declara (claves que acaban en ``volume_kg``)."""
    if not isinstance(detail, dict) or detail.get("type") != "metcon":
        return None
    total = _num(detail.get("wod_volume_kg"))  # V9.14.2: total del WOD apuntado en la fila; manda sobre los parciales
    if total is not None:
        return total
    found = []
    perf = detail.get("performed") if isinstance(detail.get("performed"), dict) else {}
    for obj in (detail, perf, perf.get("totals") if isinstance(perf.get("totals"), dict) else {}):
        for k, v in obj.items():
            if k.endswith("volume_kg") and _num(v) is not None:
                found.append(_num(v))
    return sum(found) if found else None


def _sheet(feedback: dict) -> list[tuple[str, dict]]:
    out = []
    for r in (feedback or {}).get("source_rows_AH") or []:
        if not isinstance(r, dict) or not r.get("Fecha"):
            continue
        try:
            d = json.loads(r.get("Detalle JSON") or "{}")
        except (TypeError, ValueError):
            d = {}
        out.append((str(r["Fecha"])[:10], d if isinstance(d, dict) else {}))
    return out


def weeks(root: Path, today: str) -> list[dict]:
    from .records import build_sessions
    feedback = _read(root / "training_feedback.json") or {}
    acts = _read(root / "activities.json")
    sessions = build_sessions({"activities": acts if isinstance(acts, list) else [], "feedback": feedback})
    w: dict[str, dict] = {}
    def get(m):
        return w.setdefault(m, {"monday": m, "days": set(), "sessions": 0, "srpe": 0.0, "kg_fuerza": 0.0, "kg_wod": 0.0,
                                "wod_sin_kg": 0, "rhr": [], "hrv": [], "sleep": []})
    for s in sessions:
        if s.get("date") and s["date"] <= today:
            g = get(_monday(s["date"]))
            g["days"].add(s["date"])
            g["sessions"] += 1
            g["srpe"] += _num(s.get("srpe")) or 0
    for d, det in _sheet(feedback):
        if d > today:
            continue
        g = get(_monday(d))
        g["kg_fuerza"] += strength_kg(det)
        kg = wod_kg(det)
        if kg is not None:
            g["kg_wod"] += kg
        elif det.get("type") == "metcon":
            g["wod_sin_kg"] += 1
    first = min(w) if w else None
    hr = (_read(root / "garmin_heart_rate.json") or {}).get("days") or {}
    sl = (_read(root / "garmin_sleep_history.json") or {}).get("days") or {}
    for d, v in hr.items():
        if first and isinstance(v, dict) and _num(v.get("resting_hr")) and first <= _monday(d) and d <= today:
            get(_monday(d))["rhr"].append(v["resting_hr"])
    for d, v in sl.items():
        if first and isinstance(v, dict) and first <= _monday(d) and d <= today:
            if _num(v.get("hrv_ms")):
                get(_monday(d))["hrv"].append(v["hrv_ms"])
            if _num(v.get("sleep_hours")):
                get(_monday(d))["sleep"].append(v["sleep_hours"])
    cur = _monday(today)
    avg = lambda xs: round(sum(xs) / len(xs), 1) if xs else None  # noqa: E731
    out = []
    for m in sorted(w):
        g = w[m]
        out.append({"monday": m, "date": m, "partial": m == cur, "days": len(g["days"]), "sessions": g["sessions"],
                    "srpe": round(g["srpe"]), "kg_fuerza": round(g["kg_fuerza"]), "kg_wod": round(g["kg_wod"]),
                    "kg_total": round(g["kg_fuerza"] + g["kg_wod"]), "wod_sin_kg": g["wod_sin_kg"],
                    "fc_reposo": avg(g["rhr"]), "vfc_ms": avg(g["hrv"]), "sueno_h": avg(g["sleep"])})
    return out


INDICATORS = (("days", "Días de entreno por semana", "", "higher", 1), ("kg_total", "Kg con peso libre por semana", "kg", "higher", 0),
              ("srpe", "Carga semanal (RPE × min)", "", "higher", 0), ("fc_reposo", "FC en reposo", "ppm", "lower", 1),
              ("vfc_ms", "VFC nocturna", "ms", "higher", 1), ("sueno_h", "Sueño por noche", "h", "higher", 1))


def compare(ws: list[dict], n: int = COMPARE_WEEKS) -> dict | None:
    """Primeras ``n`` semanas completas con entreno frente a las últimas ``n`` completas (sin solaparse)."""
    full = [x for x in ws if not x["partial"] and x["sessions"]]
    if len(full) < 2 * n:
        return None
    a, b = full[:n], full[-n:]
    rows = []
    for key, name, unit, better, dec in INDICATORS:
        va = [x[key] for x in a if x.get(key) is not None]
        vb = [x[key] for x in b if x.get(key) is not None]
        if not va or not vb:
            continue
        ma, mb = sum(va) / len(va), sum(vb) / len(vb)
        delta = mb - ma
        good = None if abs(delta) < 10 ** -dec else ((delta > 0) == (better == "higher"))
        rows.append({"key": key, "name": name, "unit": unit, "before": round(ma, dec), "now": round(mb, dec),
                     "delta": round(delta, dec), "good": good})
    return {"before_from": a[0]["monday"], "before_to": a[-1]["monday"], "now_from": b[0]["monday"], "now_to": b[-1]["monday"],
            "rows": rows}


def projection(root: Path, olympic: list[dict], today: str) -> dict | None:
    """Cada levantamiento frente a la curva probable de la proyección guardada."""
    p = _read(root / "proyeccion_halterofilia.json")
    if not isinstance(p, dict) or not p.get("lifts"):
        return None
    start, end = date.fromisoformat(p["estimated_on"]), date.fromisoformat(p["target_date"])
    tau = _num(p.get("tau_months")) or 4
    tm = (end - start).days / 30.44
    t = date.fromisoformat(today)
    k = 1.0 if t >= end else max(0.0, (1 - math.exp(-((t - start).days / 30.44) / tau)) / (1 - math.exp(-tm / tau)))
    by = {str(o.get("name") or "").lower(): o for o in olympic or [] if isinstance(o, dict)}
    rows = []
    for x in p["lifts"]:
        o = by.get(str(x.get("key") or "").lower()) or {}
        singles = [r for r in o.get("by_reps") or [] if r.get("reps") == 1]
        best = max(singles, key=lambda r: r["load"]) if singles else None
        now = best["load"] if best else x["actual_kg"]
        expected = x["actual_kg"] + (x["probable"] - x["actual_kg"]) * k
        new = bool(best and best.get("date", "") > p["estimated_on"])
        state = ("sin_intento" if not new else "por_delante" if now >= expected + 1 else "en_linea" if now >= expected - 1 else "por_detras")
        rows.append({"name": x["movimiento"], "now": now, "now_date": best.get("date") if best else None, "expected": round(expected, 1),
                     "range": [x["conservador"], x["optimista"]], "probable": x["probable"], "state": state})
    return {"estimated_on": p["estimated_on"], "target_date": p["target_date"], "rows": rows}


def build(root: str | Path, today: str, olympic: list[dict] | None = None) -> dict:
    root = Path(root)
    ws = weeks(root, today)
    return {"weeks": ws, "compare": compare(ws), "projection": projection(root, olympic or [], today)}
