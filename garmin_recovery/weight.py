"""Peso corporal (V7.19): serie, media de 7 días y cambios. Puro (sin reloj ni red); `main` no existe: lo carga `site`.

Los valores vienen de `peso_registro.json` (lo que el atleta muestra o dicta). Las lecturas «derivadas» se marcan y no
cuentan para la media; no hay causalidad ni interpretación médica.
"""
from __future__ import annotations

from datetime import date as _date, timedelta


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and 20 <= float(v) <= 400 else None


def from_wellness(rows, today: str) -> list[dict]:
    """V8.19: pesos de Garmin Connect que llegan por Intervals.icu (wellness.json), como entradas del registro."""
    out = []
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        d, w = str(r.get("id") or "")[:10], _num(r.get("weight"))
        if d and w is not None and d <= today:
            bf = r.get("bodyFat")
            fat = float(bf) if isinstance(bf, (int, float)) and not isinstance(bf, bool) and 2 <= bf <= 70 else None
            out.append({"date": d, "weight_kg": w, "source": "báscula vía Garmin", "fat_pct": fat})
    return out


def merge(registro: dict | None, wellness_rows, today: str) -> dict:
    """Registro dictado + pesos de Garmin; si un día tiene ambos, manda lo que dijo el atleta."""
    entries = [e for e in (registro or {}).get("entries") or [] if isinstance(e, dict)]
    have = {str(e.get("date")) for e in entries}
    extra = [e for e in from_wellness(wellness_rows, today) if e["date"] not in have]
    return {"entries": entries + extra}


def build(registro: dict | None, today: str) -> dict | None:
    pts = []
    for e in (registro or {}).get("entries") or []:
        if not isinstance(e, dict) or not e.get("date") or _num(e.get("weight_kg")) is None or str(e["date"]) > today:
            continue
        pts.append({"date": str(e["date"]), "time": e.get("time"), "weight": _num(e["weight_kg"]),
                    "derived": str(e.get("source") or "").lower().startswith("deriv"),
                    "source": e.get("source") or "", "note": e.get("note") or "",
                    "fat_pct": (float(e["fat_pct"]) if isinstance(e.get("fat_pct"), (int, float)) and not isinstance(e.get("fat_pct"), bool)
                                and 2 <= e["fat_pct"] <= 70 else None),
                    "muscle_kg": e.get("muscle_kg"), "water_pct": e.get("water_pct")})
    if not pts:
        return None
    pts.sort(key=lambda p: (p["date"], p.get("time") or ""))
    last = pts[-1]
    t = _date.fromisoformat(today)
    direct7 = [p["weight"] for p in pts if not p["derived"] and _date.fromisoformat(p["date"]) >= t - timedelta(days=6)]
    out = {"points": pts, "current": last["weight"], "current_date": last["date"],
           "age_days": (t - _date.fromisoformat(last["date"])).days,
           "mean7": round(sum(direct7) / len(direct7), 1) if len(direct7) >= 2 else None, "n7": len(direct7)}
    if len(pts) >= 2:
        prev, first = pts[-2], pts[0]
        out["delta_prev"] = round(last["weight"] - prev["weight"], 1)
        out["prev_date"] = prev["date"]
        out["delta_first"] = round(last["weight"] - first["weight"], 1)
        out["first_date"] = first["date"]
        out["span_days"] = (_date.fromisoformat(last["date"]) - _date.fromisoformat(first["date"])).days
        out["has_derived"] = any(p["derived"] for p in pts)
    out["stale"] = out["age_days"] > 7
    return out
