"""V9.61: previsión orientativa de la recuperación oficial (v2) para los próximos 7 días.

Qué usa: el calendario de turnos (se conoce con semanas de antelación), la recuperación que el atleta ha tenido en esa
posición del ciclo (tras TN, +2, +3, día de mañana, día de TN o libre), acercada a su media general cuando hay pocos
días, y si la última semana va por encima o por debajo de lo esperado. No usa la carga de entreno: en la prueba del
22/12/2026, descontado el turno, la carga previa no mejoraba la previsión.

Qué no hace: no cambia la decisión del día, su RPE máximo ni el tipo de sesión del plan. La lectura de cada mañana manda.

Se vigila sola: en cada ciclo rehace las previsiones pasadas usando solo lo que se sabía ese día y las compara con dos
referencias, tu media hasta entonces y «mañana será como hoy». Si no gana a las dos, no se enseña.
"""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from . import shift_calendar

HORIZON = 7
MIN_HISTORY = 21      # días con puntuación antes de prever nada
MIN_CHECKS = 20       # días comprobados antes de enseñarla
CHECK_WINDOW = 90     # días que se repasan
SHRINK = 3            # «días» de la media general que se suman a cada posición: frena las medias de pocos días
TREND_DAYS, TREND_WEIGHT = 7, 0.5  # la mitad de lo que se desvía la última semana
LOW = 60              # por debajo, día flojo
BAND = (0.1, 0.9)     # rango en el que cae la recuperación 8 de cada 10 veces
RISK_HIGH, RISK_MID = 0.5, 0.25
BLOCK, BOOT, SEED = 7, 1000, 20261222

POSITIONS = {"tras_tn": "tras TN", "mas2": "2.º día tras TN", "mas3": "3.er día tras TN", "manana": "turno de mañana",
             "tn": "día de TN", "libre": "libre"}


def position(day: str, cal: dict) -> str | None:
    """Posición en el ciclo de turnos; None si el turno de ese día no está confirmado."""
    d = date.fromisoformat(day)
    info = shift_calendar.resolve_day(day, cal)
    if info["post_tn"]:
        return "tras_tn"
    if info["shift"] in ("MT", "M"):
        return "manana"
    if info["shift"] == "TN":
        return "tn"
    if info["shift"] != "free":
        return None
    for k, name in ((2, "mas2"), (3, "mas3")):
        if shift_calendar.primary_shift(d - timedelta(days=k), cal)[0] == "TN":
            return name
    return "libre"


def _quantile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    pos = (len(s) - 1) * q
    lo, hi = int(pos), min(int(pos) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def series(rows: list[dict], cal: dict, today: str) -> list[tuple[str, str, float]]:
    """(fecha, posición, puntuación) de los días con recuperación oficial y turno confirmado, en orden."""
    out = {}
    for r in rows:
        d = str(r.get("date") or "")[:10]
        try:
            v = float(r.get("v2_score"))
            pos = position(d, cal) if d <= today else None
        except (TypeError, ValueError):
            continue
        if pos and 0 <= v <= 100:
            out[d] = (d, pos, v)
    return [out[d] for d in sorted(out)]


class _Model:
    """Lo aprendido hasta un día concreto (incluido)."""

    def __init__(self, hist: list[tuple[str, str, float]]):
        self.last = hist[-1][2]
        self.mean = sum(v for _, _, v in hist) / len(hist)
        groups: dict[str, list[float]] = {}
        for _, p, v in hist:
            groups.setdefault(p, []).append(v)
        self.level = {p: (sum(v) + SHRINK * self.mean) / (len(v) + SHRINK) for p, v in groups.items()}
        low = sum(v < LOW for _, _, v in hist) / len(hist)
        self.risk = {p: (sum(x < LOW for x in v) + SHRINK * low) / (len(v) + SHRINK) for p, v in groups.items()}
        self.low, self.n = low, {p: len(v) for p, v in groups.items()}
        res = [(d, v - self.level[p]) for d, p, v in hist]
        start = (date.fromisoformat(hist[-1][0]) - timedelta(days=TREND_DAYS - 1)).isoformat()
        recent = [e for d, e in res if d >= start]
        self.trend = TREND_WEIGHT * sum(recent) / len(recent)
        self.band = tuple(_quantile([e for _, e in res], q) for q in BAND)

    def predict(self, pos: str) -> dict:
        v = max(0.0, min(100.0, self.level.get(pos, self.mean) + self.trend))
        lo, hi = max(0.0, v + self.band[0]), min(100.0, v + self.band[1])
        risk = self.risk.get(pos, self.low)
        label = "flojo" if risk >= RISK_HIGH or v < LOW else "irregular" if risk >= RISK_MID else "normal"
        return {"score": v, "low": lo, "high": hi, "risk": risk, "label": label, "n": self.n.get(pos, 0)}


def _ci(diffs: list[float]) -> list[float] | None:
    """IC 90 % de la mejora media con bloques de días seguidos (los días vecinos se parecen)."""
    n = len(diffs)
    if n < MIN_CHECKS:
        return None
    rnd, means = random.Random(SEED), []
    for _ in range(BOOT):
        tot = cnt = 0
        while cnt < n:
            i = rnd.randrange(n)
            for k in range(min(BLOCK, n - cnt)):
                tot += diffs[(i + k) % n]
                cnt += 1
        means.append(tot / n)
    return [round(_quantile(means, 0.05), 1), round(_quantile(means, 0.95), 1)]


def replay(ser: list[tuple[str, str, float]], today: str) -> list[dict]:
    """Rehace cada previsión pasada (1–7 días antes) usando solo los días anteriores, y guarda su error y el de las referencias."""
    real = {d: (p, v) for d, p, v in ser}
    start = (date.fromisoformat(today) - timedelta(days=CHECK_WINDOW)).isoformat()
    rows = []
    for i in range(MIN_HISTORY - 1, len(ser)):
        origin = ser[i][0]
        targets = [((date.fromisoformat(origin) + timedelta(days=h)).isoformat(), h) for h in range(1, HORIZON + 1)]
        targets = [(d, h) for d, h in targets if d in real and d >= start]
        if not targets:
            continue
        m = _Model(ser[:i + 1])
        for d, h in targets:
            pos, v = real[d]
            f = m.predict(pos)
            rows.append({"date": d, "h": h, "real": v, "model": abs(f["score"] - v), "mean": abs(m.mean - v),
                         "today": abs(m.last - v), "inside": f["low"] <= v <= f["high"], "warned": f["label"] == "flojo",
                         "forecast": f})
    return rows


def check(ser: list[tuple[str, str, float]], today: str) -> dict:
    """Cuánto han acertado las previsiones de los últimos ``CHECK_WINDOW`` días."""
    rows = replay(ser, today)
    avg = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731
    by_h = [{"h": h, "n": len(x)} | {k: round(avg([r[k] for r in x]), 1) for k in ("model", "mean", "today")}
            for h in range(1, HORIZON + 1) if (x := [r for r in rows if r["h"] == h])]
    days: dict[str, list[dict]] = {}
    for r in rows:
        days.setdefault(r["date"], []).append(r)
    per_day = [{k: avg([r[k] for r in days[d]]) for k in ("model", "mean", "today")} for d in sorted(days)]
    n = len(per_day)
    mae = {k: avg([x[k] for x in per_day]) for k in ("model", "mean", "today")}
    eve = {r["date"]: r for r in rows if r["h"] == 1}
    lows = {"warned": sum(r["warned"] for r in eve.values()), "hit": sum(r["warned"] and r["real"] < LOW for r in eve.values()),
            "missed": sum(not r["warned"] and r["real"] < LOW for r in eve.values()), "n": len(eve)}
    wins = n >= MIN_CHECKS and mae["model"] < mae["mean"] and mae["model"] < mae["today"]
    last = eve.get(today)
    return {"n_days": n, "mae": {k: round(v, 1) if v is not None else None for k, v in mae.items()}, "by_horizon": by_h,
            "inside_pct": round(100 * avg([r["inside"] for r in rows])) if rows else None,
            "ci90_vs_mean": _ci([x["mean"] - x["model"] for x in per_day]), "low_days": lows, "wins": wins,
            "today": {"score": round(last["forecast"]["score"]), "low": round(last["forecast"]["low"]),
                      "high": round(last["forecast"]["high"]), "real": round(last["real"])} if last else None}


def summary(c: dict) -> str:
    """El marcador en una o dos frases, sin adornos."""
    f = lambda v: f"{v:.1f}".replace(".", ",")  # noqa: E731
    m = c.get("mae") or {}
    if c.get("n_days", 0) < MIN_CHECKS:
        return f"Previsión en pruebas: {c.get('n_days', 0)} de {MIN_CHECKS} días comprobados."
    base = (f"falla {f(m['model'])} puntos de media; tu media fallaría {f(m['mean'])} y «mañana como hoy», {f(m['today'])} "
            f"({c['n_days']} días comprobados)")
    if not c.get("wins"):
        return f"Previsión en pausa: {base}. No se enseña mientras no gane a las dos."
    low = c["low_days"]
    return (f"La previsión {base}. El rango acertó el {c['inside_pct']} % de las veces. La víspera avisó de {low['warned']} días "
            f"flojos y acertó {low['hit']}; se le escaparon {low['missed']}.")


def build(root: str | Path = ".", today: str | None = None, rows: list[dict] | None = None, cal: dict | None = None) -> dict:
    root = Path(root)
    if rows is None:
        try:
            with open(root / "history" / "daily.csv", encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh))
        except OSError:
            rows = []
    cal = cal if cal is not None else shift_calendar.load_calendar(root / "shift_calendar.json")
    today = today or date.today().isoformat()
    ser = series(rows, cal, today)
    if len(ser) < MIN_HISTORY:
        return {"show": False, "days": [], "check": None,
                "text": f"Previsión: faltan datos ({len(ser)} de {MIN_HISTORY} días con recuperación oficial y turno confirmado)."}
    c = check(ser, today)
    model, days = _Model(ser), []
    for k in range(1, HORIZON + 1):
        d = (date.fromisoformat(today) + timedelta(days=k)).isoformat()
        pos = position(d, cal)
        if pos is None:
            continue  # turno sin confirmar: sin previsión
        f = model.predict(pos)
        days.append({"date": d, "position": pos, "position_label": POSITIONS[pos], "score": round(f["score"]), "low": round(f["low"]),
                     "high": round(f["high"]), "risk_pct": round(100 * f["risk"]), "label": f["label"], "days_seen": f["n"]})
    return {"show": c["wins"], "days": days if c["wins"] else [], "check": c, "text": summary(c)}


if __name__ == "__main__":
    import json
    print(json.dumps(build(), ensure_ascii=False, indent=1))
