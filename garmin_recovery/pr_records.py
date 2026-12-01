"""V8.19: tablero de récords personales con cargas REALES (no estimadas). Puro, sin red.

Lee ``exercise_history.json`` (series confirmadas por el atleta) y, por ejercicio de barra, guarda la carga más alta
levantada para cada número de repeticiones (1, 2, 3, 5, 8, 10). Un récord es una carga mayor que cualquier anterior
para esas mismas repeticiones o más. Solo barra con carga total, para que las cifras sean comparables.
"""
from __future__ import annotations

import json
from datetime import date as _date, timedelta
from pathlib import Path

REP_BUCKETS = (1, 2, 3, 5, 8, 10)
UNITS = {"kg_total_barra"}
RECENT_DAYS = 7


def _sets(entry: dict):
    for s in entry.get("sets") or []:
        try:
            reps, load = float(s.get("reps")), float(s.get("load"))
        except (TypeError, ValueError):
            continue
        if reps >= 1 and load > 0:
            yield int(reps), load


def build(history: dict, today: str | None = None) -> list[dict]:
    """Por ejercicio: mejor carga por repeticiones, récords batidos y si hay alguno de los últimos 7 días."""
    entries = [e for e in ((history or {}).get("entries") or {}).values()
               if isinstance(e, dict) and e.get("unit") in UNITS and e.get("exercise") and e.get("date")]
    entries.sort(key=lambda e: (e["date"], str(e.get("activity_id"))))
    today = today or max((e["date"] for e in entries), default=_date.today().isoformat())
    since = (_date.fromisoformat(today) - timedelta(days=RECENT_DAYS - 1)).isoformat()
    by: dict[str, dict] = {}
    for e in entries:
        ex = by.setdefault(e["exercise"], {"exercise": e["exercise"], "best": {}, "prs": [], "sessions": 0, "last": None})
        ex["sessions"] += 1
        ex["last"] = e["date"]
        session_best: dict[int, float] = {}
        for reps, load in _sets(e):
            for b in REP_BUCKETS:
                if reps < b:
                    break
                session_best[b] = max(session_best.get(b, 0.0), load)
        session_prs = {}
        for b, load in session_best.items():
            cur = ex["best"].get(b)
            if cur is not None and load > cur["load"]:
                session_prs[b] = {"reps": b, "load": load, "prev": cur["load"], "date": e["date"]}
            if cur is None or load > cur["load"]:
                ex["best"][b] = {"load": load, "date": e["date"]}
        if session_prs:  # un récord por sesión: la mayor carga y, a igual carga, más repeticiones
            top = max(session_prs.values(), key=lambda x: (x["load"], x["reps"]))
            reps_at = max(b for b, v in session_best.items() if v >= top["load"])
            ex["prs"].append(dict(top, reps=reps_at))
    out = []
    for ex in by.values():
        best = [{"reps": b, **ex["best"][b]} for b in REP_BUCKETS if b in ex["best"]]
        # quita filas que no aportan (misma carga que con más repeticiones)
        best = [r for i, r in enumerate(best) if not any(o["load"] >= r["load"] for o in best[i + 1:])]
        top = max(best, key=lambda r: r["load"]) if best else None
        recent = [p for p in ex["prs"] if p["date"] >= since]
        out.append({"exercise": ex["exercise"], "sessions": ex["sessions"], "last": ex["last"], "best": best, "top": top,
                    "prs_total": len(ex["prs"]), "recent_prs": recent})
    out.sort(key=lambda x: (-len(x["recent_prs"]), -(x["top"] or {}).get("load", 0)))
    return out


def load(root) -> list[dict]:
    p = Path(root) / "exercise_history.json"
    if not p.exists():
        return []
    return build(json.loads(p.read_text(encoding="utf-8")))


def recent_lines(records: list[dict], day: str) -> list[str]:
    """Textos cortos de los récords batidos un día concreto (para el aviso al móvil)."""
    out = []
    for r in records:
        prs = [p for p in r["recent_prs"] if p["date"] == day]
        if prs:
            p = max(prs, key=lambda x: (x["load"], x["reps"]))
            out.append(f'{r["exercise"]} {p["load"]:g} kg × {p["reps"]} (antes {p["prev"]:g})')
    return out
