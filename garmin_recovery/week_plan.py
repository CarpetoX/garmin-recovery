"""Tu margen de los próximos 7 días: cuánto apretar en lo que ponga la pizarra (V9.69; antes, plan con sesiones sugeridas).

El atleta no elige sus entrenamientos: los programa el box, salen a las 6:00 y no los conoce hasta ese día. Por eso la app
no propone sesiones ni reparte la semana; solo dice cuánto apretar, con reglas simples (no es una prescripción):
- libre, puedes apretar; TN (por la mañana) y M (por la tarde), con control; MT, descanso (V9.31);
- el día después de una TN entrena por la tarde (10 de 11 veces hasta el 23/12/2026), salvo si la TN fue en viernes o
  sábado (0 de 4): entonces, descanso. La app no decide si va: para los días que vienen pone «suave» y ese día manda el color;
- con control el día después de una sesión a RPE ≥ 8, con 3 días duros en los últimos 7, tras una serie dura de piernas y con
  una zona que duela al entrenar (``discomfort.open_pain``);
- hoy nunca da más margen que la decisión del día; un turno sin confirmar se trata con prudencia.
"""
from __future__ import annotations

from datetime import date, timedelta

HARD_RPE = 8
MAX_HARD_PER_WEEK = 3
ORDER = ("rest", "light", "moderate", "hard")
NO_CLASS_AFTER_TN = {4: "viernes", 5: "sábado"}  # al día siguiente no entrena (regla del atleta, 23/12/2026)
DAYS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


SHIFT_ES = {"free": "libre", "post-TN": "tras TN", "unknown": "sin registrar"}  # V8.7: la tabla, en español


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


PROFILE_MIN_DAYS = 5      # días de historial mínimos en una posición del ciclo para usarla
PROFILE_LOW_SCORE = 65    # recuperación oficial media por debajo de la cual, con control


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


def _cap(kind: str, why: str, limit: str, reason: str) -> tuple[str, str]:
    """Baja el margen hasta ``limit`` y dice por qué; si ya era igual o menor, no cambia nada."""
    return (limit, reason) if ORDER.index(kind) > ORDER.index(limit) else (kind, why)


def _f(v) -> str:
    return f"{v:g}".replace(".", ",")


def _dm(d: str) -> str:
    return f"{d[8:10]}/{d[5:7]}"


def plan(today: str, shifts: dict, sessions: list, zone: str | None, rpe_max, legs: dict | None = None,
         profile: dict | None = None, raw_shifts: dict | None = None, pains: list[dict] | None = None) -> list[dict]:
    """Margen de hoy y de los 6 días siguientes: ``hard`` (puedes apretar), ``moderate`` (con control), ``light`` (suave) o
    ``rest`` (no entrena). Solo cuenta lo que ya ha pasado: no supone qué sesión pondrá el box los próximos días."""
    t0 = date.fromisoformat(today)
    hard: dict[date, float] = {}
    for s in sessions:
        if isinstance(s, dict) and _num(s.get("rpe")) is not None and s["rpe"] >= HARD_RPE and s.get("date"):
            d = date.fromisoformat(s["date"])
            if t0 - timedelta(days=6) <= d <= t0:
                hard[d] = max(hard.get(d, 0), s["rpe"])
    trained_today = any(isinstance(s, dict) and s.get("date") == today for s in sessions)
    out = []
    for i in range(7):
        d, day = t0 + timedelta(days=i), (t0 + timedelta(days=i)).isoformat()
        info = shifts.get(day) or {}
        shift, post_tn = info.get("shift", "unknown"), bool(info.get("post_tn"))
        label = "post-TN" if post_tn and shift in ("free", "unknown") else shift
        kind, why = "hard", "día libre, sin nada que lo limite"
        # 1) el turno
        if shift == "MT":
            kind, why = "rest", "turno MT: día de descanso"  # V9.31: el atleta no entrena los días de MT
        elif post_tn and (d - timedelta(days=1)).weekday() in NO_CLASS_AFTER_TN:
            kind, why = "rest", f"TN el {NO_CLASS_AFTER_TN[(d - timedelta(days=1)).weekday()]}: al día siguiente no entrenas"
        elif post_tn:  # entrena por la tarde, al despertar: la app no decide si va, solo cuánto apretar
            kind, why = ("hard", "primero duerme") if i == 0 else ("light", "primero duerme; ese día manda el color")
        elif shift == "TN":
            kind, why = "moderate", "TN por la tarde: si entrenas, por la mañana y con control"
        elif shift == "M":
            kind, why = "moderate", "turno de mañana (08–15): si entrenas, por la tarde y con control"
        elif shift == "free":
            k = days_after_tn(day, raw_shifts or {}) if profile else None
            prof = (profile or {}).get(f"+{k}") if k else None
            if prof and prof["days"] >= PROFILE_MIN_DAYS and prof["score"] < PROFILE_LOW_SCORE:
                kind, why = "moderate", (f"día libre +{k} tras TN: en tu historial recuperas peor ese día "
                                         f"(media {_f(prof['score'])}, {prof['days']} días)")
        else:
            kind, why = "moderate", "turno sin confirmar: con control por prudencia"
        # 2) lo que ya llevas encima
        yday, window = hard.get(d - timedelta(days=1)), sum(1 for h in hard if d - timedelta(days=6) <= h < d)
        if yday:
            kind, why = _cap(kind, why, "moderate", f"el {_dm((d - timedelta(days=1)).isoformat())} fue duro (RPE {_f(yday)}): controla el ritmo")
        if window >= MAX_HARD_PER_WEEK:
            kind, why = _cap(kind, why, "moderate", f"ya llevas {window} días duros en 7 días")
        if legs and day < legs["until"]:
            kind, why = _cap(kind, why, "moderate", f"piernas cargadas: {legs['exercise']} a RPE {_f(legs['rpe'])} el {_dm(legs['date'])}")
        for p in pains or []:
            if p["level"] >= 2 and day <= p["until"]:
                kind, why = _cap(kind, why, "moderate", f"{p['zone'].lower()} con dolor: aprieta solo donde no moleste")
        # 3) hoy manda la decisión del día
        if i == 0:
            first = "primero duerme · " if post_tn else ""
            if trained_today:
                kind, why = _cap(kind, why, "light", "ya has entrenado; si haces algo más, suave")
            elif zone in ("red", "unavailable") or (_num(rpe_max) is not None and rpe_max <= 6):
                kind, why = _cap(kind, why, "light", first + "la decisión de hoy limita la intensidad")
            elif zone == "yellow":
                kind, why = _cap(kind, why, "moderate", first + "la decisión de hoy pide control")
        if kind == "hard" and (shifts.get((d + timedelta(days=1)).isoformat()) or {}).get("shift") == "TN":
            why += " (mañana TN: acuéstate pronto)"
        if kind != "rest" and legs and day < legs["until"] and "piernas cargadas" not in why:
            why += f" · si tocan piernas pesadas, baja la carga hasta el {_dm(legs['until'])}"
        out.append({"date": day, "dow": DAYS[d.weekday()], "shift": label, "kind": kind, "why": why})
    return out


# V9.69: el margen, no la sesión. La clase la programa el entrenador del box y el atleta la conoce esa misma mañana.
KIND_ES = {"hard": "Puedes apretar", "moderate": "Con control", "light": "Suave", "rest": "Descanso"}
KIND_ICON = {"hard": "🟢", "moderate": "🟡", "light": "🔵", "rest": "🛌"}


FORECAST_ES = {"flojo": "flojo probable", "irregular": "irregular", "normal": ""}


def forecast_text(f: dict | None) -> str:
    """V9.61: «47 (16–63), flojo probable»; vacío sin previsión."""
    if not f:
        return "—"
    return f"{f['score']} ({f['low']}–{f['high']})" + (f", {FORECAST_ES[f['label']]}" if FORECAST_ES.get(f["label"]) else "")


def to_markdown(rows: list[dict]) -> str:
    fc = any(r.get("forecast") for r in rows)  # V9.61: columna solo si hay previsión
    lines = ["| Día | Turno |" + (" Recuperación prevista |" if fc else "") + " Margen | Motivo |",
             "|---|---|" + ("---|" if fc else "") + "---|---|"]
    for r in rows:
        lines.append(f"| {r['dow']} {r['date'][8:]}/{r['date'][5:7]} | {SHIFT_ES.get(r['shift'], r['shift'])} |"
                     + (f" {forecast_text(r.get('forecast'))} |" if fc else "") + f" {KIND_ICON[r['kind']]} {KIND_ES[r['kind']]} | {r['why']} |")
    return "\n".join(lines) + ("\n\nLa clase la pone el box; esto solo dice cuánto apretar en ella. Con control: el día después de una sesión a "
                              "RPE ≥ 8, con 3 días duros en 7, tras una serie dura de piernas o con una zona que duela. "
                              "Se recalcula en cada informe y la decisión del día manda sobre él.")
