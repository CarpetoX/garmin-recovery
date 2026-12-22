"""Plan orientativo de 7 días que combina turnos, sesiones duras recientes y la decisión del día.

Reglas simples y explícitas (no es una prescripción personalizada):
- como máximo 3 sesiones duras (RPE ≥ 8) por semana móvil, separadas ≥ 48 h;
- las duras solo en días libres con turno confirmado; nunca tras una TN; los días de MT son de descanso (V9.31);
- con zona roja o RPE máximo ≤ 6 hoy no se planifica nada duro;
- un turno sin confirmar se trata con prudencia (moderado).
"""
from __future__ import annotations

from datetime import date, timedelta

HARD_RPE = 8
MAX_HARD_PER_WEEK = 3
MIN_GAP_DAYS = 2
DAYS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


SHIFT_ES = {"free": "libre", "post-TN": "tras TN", "unknown": "sin registrar"}  # V8.7: la tabla, en español


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


PROFILE_MIN_DAYS = 5      # días de historial mínimos en una posición del ciclo para usarla
PROFILE_LOW_SCORE = 65    # recuperación oficial media por debajo de la cual no se planifica duro


def days_after_tn(day: str, shifts_by_day: dict) -> int | None:
    """Días transcurridos desde la última TN (1 = el día siguiente); None si no hay TN en los 4 días previos."""
    t = date.fromisoformat(day)
    for k in range(1, 5):
        if shifts_by_day.get((t - timedelta(days=k)).isoformat()) == "TN":
            return k
    return None


def cycle_profile(daily_rows: list[dict], shifts_by_day: dict) -> dict:
    """V8.19: recuperación oficial media de TUS días libres según los días tras la última TN («+2», «+3»…)."""
    acc: dict[str, list[float]] = {}
    for r in daily_rows:
        d = str(r.get("date") or "")[:10]
        try:
            v = float(r.get("v2_score"))
        except (TypeError, ValueError):
            continue
        if not d or shifts_by_day.get(d):
            continue
        k = days_after_tn(d, shifts_by_day)
        if k and k >= 2:
            acc.setdefault(f"+{k}", []).append(v)
    return {k: {"score": round(sum(v) / len(v), 1), "days": len(v)} for k, v in acc.items()}


def plan(today: str, shifts: dict, sessions: list, zone: str | None, rpe_max, legs: dict | None = None,
         profile: dict | None = None, raw_shifts: dict | None = None) -> list[dict]:
    t0 = date.fromisoformat(today)
    hard_days = sorted({date.fromisoformat(s["date"]) for s in sessions
                        if isinstance(s, dict) and _num(s.get("rpe")) is not None and s["rpe"] >= HARD_RPE
                        and s.get("date") and t0 - timedelta(days=6) <= date.fromisoformat(s["date"]) <= t0})
    trained_today = any(isinstance(s, dict) and s.get("date") == today for s in sessions)
    last_hard = hard_days[-1] if hard_days else None
    restricted_today = zone in ("red", "unavailable") or (_num(rpe_max) is not None and rpe_max <= 6)
    out = []
    for i in range(7):
        d = t0 + timedelta(days=i)
        info = shifts.get(d.isoformat()) or {}
        shift, post_tn = info.get("shift", "unknown"), bool(info.get("post_tn"))
        label = "post-TN" if post_tn and shift in ("free", "unknown") else shift
        kind, why = "moderate", "turno sin confirmar: prudencia"
        if i == 0 and trained_today:
            kind, why = "light", "ya has entrenado hoy"
        elif i == 0 and restricted_today:
            kind, why = "light", "la decisión de hoy limita la intensidad"
        elif post_tn:
            kind, why = "rest", "día posterior a una TN: prioriza dormir"
        elif shift == "TN":
            kind, why = "moderate", "TN por la tarde: si entrenas, por la mañana y moderado"
        elif shift == "MT":
            kind, why = "rest", "turno MT: día de descanso"  # V9.31: el atleta no entrena los días de MT
        elif shift == "M":
            kind, why = "moderate", "turno de mañana (08–15): si entrenas, por la tarde y moderado"
        elif shift == "free":
            gap_ok = last_hard is None or (d - last_hard).days >= MIN_GAP_DAYS
            in_window = sum(1 for h in hard_days if d - timedelta(days=6) <= h < d)
            next_info = shifts.get((d + timedelta(days=1)).isoformat()) or {}
            legs_blocked = bool(legs) and d.isoformat() < legs["until"]
            k = days_after_tn(d.isoformat(), raw_shifts or {}) if profile else None
            prof = (profile or {}).get(f"+{k}") if k else None
            weak_day = bool(prof) and prof["days"] >= PROFILE_MIN_DAYS and prof["score"] < PROFILE_LOW_SCORE
            if legs_blocked:
                kind, why = "moderate", "día libre; tren superior o aeróbico tras la serie dura reciente de piernas"
            elif weak_day:
                kind, why = "moderate", (f"día libre +{k} tras TN: en tu historial recuperas peor ese día "
                                         f"(media {str(prof['score']).replace('.', ',')}, {prof['days']} días)")
            elif in_window < MAX_HARD_PER_WEEK and gap_ok:
                kind, why = "hard", "día libre con margen para una sesión exigente"
                hard_days.append(d)
                last_hard = d
            else:
                kind, why = "moderate", "día libre; sesión moderada para respetar el espaciado" if not gap_ok else "día libre; ya hay 3 sesiones duras en los últimos 7 días"
            if next_info.get("shift") == "TN" and kind == "hard":
                why += " (mañana TN: acuéstate pronto)"
        if legs and d.isoformat() < legs["until"]:
            u = legs["until"]
            why += f" · sin piernas pesadas hasta el {u[8:]}/{u[5:7]}"
        out.append({"date": d.isoformat(), "dow": DAYS[d.weekday()], "shift": label, "kind": kind, "why": why})
    return out


KIND_ES = {"hard": "🔥 Exigente", "moderate": "🟡 Moderada", "light": "🟢 Suave / movilidad", "rest": "🛌 Descanso"}


FORECAST_ES = {"flojo": "flojo probable", "irregular": "irregular", "normal": ""}


def forecast_text(f: dict | None) -> str:
    """V9.61: «47 (16–63), flojo probable»; vacío sin previsión."""
    if not f:
        return "—"
    return f"{f['score']} ({f['low']}–{f['high']})" + (f", {FORECAST_ES[f['label']]}" if FORECAST_ES.get(f["label"]) else "")


def to_markdown(rows: list[dict]) -> str:
    fc = any(r.get("forecast") for r in rows)  # V9.61: columna solo si hay previsión
    lines = ["| Día | Turno |" + (" Recuperación prevista |" if fc else "") + " Sesión sugerida | Motivo |",
             "|---|---|" + ("---|" if fc else "") + "---|---|"]
    for r in rows:
        lines.append(f"| {r['dow']} {r['date'][8:]}/{r['date'][5:7]} | {SHIFT_ES.get(r['shift'], r['shift'])} |"
                     + (f" {forecast_text(r.get('forecast'))} |" if fc else "") + f" {KIND_ES[r['kind']]} | {r['why']} |")
    return "\n".join(lines) + ("\n\nPlan orientativo por reglas (máx. 3 sesiones con RPE ≥ 8 por semana, separadas ≥ 48 h, solo en días libres). "
                              "Los días libres en los que tu recuperación media tras la TN es baja quedan en moderado. "
                              "Se recalcula en cada informe y la decisión del día manda sobre él.")
