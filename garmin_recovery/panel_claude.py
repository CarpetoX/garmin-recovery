"""V9.26: resumen compacto que usa Claude para redactar el informe (``app/panel_claude.json``).

Reúne en un solo archivo lo que muestra la web, ya calculado por la cadena, para que Claude lo lea al redactar el informe
(``INSTRUCCIONES_INFORME.md``). Hasta el 22/12/2026 también alimentaba la página de registro, ya retirada:

* ``hoy``: decisión, modelos, señales que más pesan y valores de hoy frente a tu rango.
* ``tendencia``: 28 días de HRV (con rango normal), FC en reposo, sueño, sRPE y zona.
* ``carga``: forma, ACWR, monotonía y sRPE de las últimas semanas completas.
* ``progreso``: evolución de los ejercicios con más sesiones y tus récords por repeticiones.
* ``mejora``: prioridades y margen de 7 días del análisis por reglas (sección 8), adherencia y validación de modelos. V9.69:
  ``margen`` dice cuánto apretar cada día, no qué sesión hacer (la programa el box).
* ``dolor`` (V9.69): zonas que siguen doloridas al entrenar y qué adaptar de la pizarra (``discomfort.open_pain``).
* ``analisis_ia``: el texto del análisis de Claude publicado en la app.
* ``sensaciones`` y ``peso``: encuesta de 14 días y peso de 90 días.
* ``semana`` (V9.29): equilibrio de patrones, señales de fatiga acumulada y carga de agarre (``weekly_checks``).
* ``estimacion_wod`` (V9.66): cuánto acierta la estimación de WOD y los tres últimos (``wod_estimate``).

Solo copia o resume cifras que ya existen; nunca falla la cadena (si algo falta, esa parte queda vacía).
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from . import coaching, improvement, pr_records, progression, sensations, week_plan, weekly_checks

OUT = Path("app") / "panel_claude.json"
MAX_EXERCISES, MAX_POINTS, WEEKS = 16, 20, 10


def _load(root: Path, name: str, default):
    try:
        return json.loads((root / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return round(x, 1) if x == x else None


def _hoy(result: dict) -> dict:
    dec = result.get("decision") or {}
    g = dec.get("guidance") or {}
    comp = (result.get("readiness") or {}).get("components") or {}
    hrv, card, slp = comp.get("hrv") or {}, comp.get("cardiac") or {}, comp.get("sleep") or {}
    labels = {"recovery_assessment_v2": "Oficial (v2)", "readiness_v3": "Experimental (v3)",
              "readiness_hybrid": "Híbrido Garmin + local", "garmin_training_readiness": "Garmin Training Readiness"}
    return {
        "fecha": result.get("date"), "generado": result.get("generated_at"),
        "zona": dec.get("zone"), "zona_es": dec.get("zone_es"), "zona_base": dec.get("base_zone"),
        "etiqueta": g.get("label"), "rpe_max": None, "volumen": None, "pauta": g.get("text"),  # V9.76: sin tope por color
        "crossfit": dec.get("crossfit") or [], "divergencias": dec.get("divergence") or [],
        "modelos": [{"nombre": labels[m["id"]], "puntuacion": _num(m.get("score")), "zona": m.get("zone"),
                     "decide": m["id"] in (dec.get("decided_by") or [])}
                    for m in dec.get("registry") or [] if isinstance(m, dict) and m.get("id") in labels],
        "senales": [d.get("text") for d in (result.get("readiness") or {}).get("drivers") or [] if d.get("text")][:5],
        "hrv": {"hoy": _num(hrv.get("today_ms")), "media7": _num(hrv.get("rolling_ms")), "base": _num(hrv.get("baseline_ms")),
                "bajo": _num(hrv.get("normal_low_ms")), "alto": _num(hrv.get("normal_high_ms")), "banda": hrv.get("band")},
        "fc_reposo": {"hoy": _num(card.get("resting_hr")), "base": _num(card.get("baseline_resting_hr")),
                      "nocturna": _num(card.get("night_hr")), "base_nocturna": _num(card.get("baseline_night_hr"))},
        "sueno": {"horas": _num(slp.get("hours")), "puntuacion": _num(slp.get("sleep_score")),
                  "necesidad": _num(slp.get("need_hours")), "deuda": _num(slp.get("debt_hours"))},
    }


def _tendencia(result: dict) -> list[dict]:
    keys = {"hrv_ms": "hrv", "hrv_rolling_ms": "hrv7", "hrv_low_ms": "hrv_bajo", "hrv_high_ms": "hrv_alto",
            "resting_hr": "fc", "night_hr": "fc_noche", "sleep_hours": "sueno", "sleep_score": "sueno_pts",
            "srpe": "srpe", "v2_score": "v2", "garmin_readiness": "garmin", "stress_avg": "estres"}
    out = []
    for r in result.get("trend_28d") or []:
        if isinstance(r, dict) and r.get("date"):
            row = {"fecha": r["date"], "zona": r.get("decision_zone"), "turno": r.get("shift")}
            row.update({v: _num(r.get(k)) for k, v in keys.items()})
            out.append(row)
    return out


def _semanas(root: Path, today: str) -> list[dict]:
    try:
        with open(root / "history" / "sessions.csv", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    except OSError:
        return []
    t = date.fromisoformat(today)
    monday = t - timedelta(days=t.weekday())
    agg = defaultdict(lambda: {"srpe": 0.0, "sesiones": 0, "dias": set(), "duras": 0})
    for r in rows:
        if str(r.get("removed")) not in ("0", "", "False") or not r.get("date"):
            continue
        try:
            d = date.fromisoformat(r["date"][:10])
        except ValueError:
            continue
        wk = d - timedelta(days=d.weekday())
        if wk > monday or wk < monday - timedelta(weeks=WEEKS):
            continue
        a = agg[wk.isoformat()]
        a["srpe"] += _num(r.get("srpe")) or 0
        a["sesiones"] += 1
        a["dias"].add(d)
        rpe = _num(r.get("rpe"))
        a["duras"] += 1 if rpe is not None and rpe >= 8 else 0
    return [{"semana": k, "srpe": round(v["srpe"]), "sesiones": v["sesiones"], "dias": len(v["dias"]),
             "rpe_8_o_mas": v["duras"], "en_curso": k == monday.isoformat()} for k, v in sorted(agg.items())]


def _carga(result: dict, root: Path, today: str) -> dict:
    ld = result.get("load") or {}
    keep = ("ctl", "atl", "tsb", "form_pct", "form_zone", "acwr", "monotony", "strain", "week_srpe", "week_sessions",
            "week_load", "prev_week_load", "consecutive_training_days")
    return {**{k: ld.get(k) for k in keep}, "semanas": _semanas(root, today)}


def _progreso(root: Path) -> dict:
    hist = _load(root, "exercise_history.json", {})
    series = progression.series((hist or {}).get("entries") or {})
    # primero los ejercicios con barra (los que tienen 1RM mínimo), después el resto; dentro, los más repetidos
    series = sorted(series, key=lambda s: (s.get("unit") != "barra", -len(s.get("points") or [])))[:MAX_EXERCISES]
    ejercicios = []
    for s in series:
        pts = []
        for p in (s.get("points") or [])[-MAX_POINTS:]:
            load, reps = _num(p.get("top_load")), _num(p.get("top_reps"))
            e1rm = round(load * (1 + reps / 30), 1) if s.get("unit") == "barra" and load and reps and reps <= 10 else None
            pts.append({"fecha": p.get("date"), "carga": load, "reps": reps, "e1rm_min": e1rm,
                        "volumen": _num(p.get("volume")), "rpe": _num(p.get("rpe"))})
        ejercicios.append({"nombre": s.get("name"), "unidad": s.get("unit"), "puntos": pts})
    recs = []
    for r in pr_records.load(root):
        recs.append({"ejercicio": r.get("exercise"), "sesiones": r.get("sessions"), "ultimo": r.get("last"),
                     "mejores": [{"reps": b.get("reps"), "carga": b.get("load"), "fecha": b.get("date")}
                                 for b in (r.get("best") or [])[:6]],
                     "recientes": [{"reps": b.get("reps"), "carga": b.get("load"), "antes": b.get("prev"), "fecha": b.get("date")}
                                   for b in (r.get("recent_prs") or [])[:3]]})
    return {"ejercicios": ejercicios, "records": recs}


def _prevision(f: dict | None) -> dict:
    """V9.61: recuperación oficial prevista para un día del plan (orientativa, por turnos)."""
    return {"prevista": f["score"], "rango": [f["low"], f["high"]], "aviso": f["label"]} if f else {}


def _mejora(root: Path, result: dict, crossfit: dict) -> dict:
    a = improvement.analyze(root, result, crossfit)
    f = lambda x: {"area": x.get("area"), "observado": x.get("observed"), "accion": x.get("action"),  # noqa: E731
                   "nivel": x.get("severity")}
    mv = result.get("model_validation") or {}
    adh = mv.get("adherence") or {}
    return {"prioridades": [f(x) for x in a.get("priorities") or []],
            "bien": [f(x) for x in a.get("good") or []],
            "margen": [{"fecha": p.get("date"), "dia": p.get("dow"), "turno": p.get("shift"),
                        "margen": week_plan.KIND_ES.get(p.get("kind"), p.get("kind")).lower(), "motivo": p.get("why")}
                       | _prevision(p.get("forecast")) for p in a.get("plan") or []],
            "prevision": a.get("forecast_text"),
            "adherencia": {k: adh.get(k) for k in ("window_days", "trained_days", "over", "over_pct", "over_red",
                                                    "next_v2_after_over", "next_v2_after_within",
                                                    "next_hrv_after_over", "next_hrv_after_within")},
            "validacion": mv.get("verdict"), "validacion_encuesta": mv.get("survey_verdict"),
            "validacion_manana": mv.get("morning_verdict"),
            "validacion_fisiologica": (mv.get("physiology") or {}).get("verdict"),
            "validacion_garmin": (mv.get("rival") or {}).get("verdict")}


def _dolor(result: dict) -> list[dict]:
    """V9.69: lo que sigue doliendo al entrenar y qué adaptar (lo mismo que enseña la web)."""
    return [{"zona": p["zone"], "nivel": p["label"], "fecha": p["date"], "movimiento": p.get("move"), "hasta": p["until"],
             "veces_28d": p["episodes_28d"], "adaptar": {a: b for a, b in p["adapt"]}, "parar": p["stop"], "consulta": p.get("ask")}
            for p in result.get("pain") or []]


def _estimacion_wod(root: Path) -> dict:
    """V9.66: cuánto acierta la estimación de WOD y los tres últimos."""
    from . import wod_estimate
    s = wod_estimate.scoreboard(root)
    return {"resumen": s.get("text"), "ultimos": [
        {"fecha": r["date"], "wod": r["title"][:90], "estimado": r["estimate"], "rango": r["range"], "resultado": r["result"],
         "ritmo_pct": r["faster_pct"], "dentro_del_rango": r["hit"]} for r in s["rows"][:3]]}


def _analisis(root: Path) -> dict:
    try:
        lines = (root / "app" / "analisis_ia.md").read_text(encoding="utf-8").splitlines()
    except OSError:
        return {}
    ciclo = lines[0].split("cycle_id:")[1].strip(" ->") if lines and "cycle_id:" in lines[0] else None
    return {"ciclo": ciclo, "texto": "\n".join(lines[1:] if ciclo else lines).strip()[:6000]}


def _sensaciones(root: Path, today: str) -> list[dict]:
    entries = sensations.load(root)
    m = sensations.morning_by_date(entries)  # V9.62
    return [dict(r, recuperacion=sensations.recovery(m.get(r["date"]))) for r in sensations.window(entries, today, 14)]


def _peso(root: Path, today: str) -> list[dict]:
    start = (date.fromisoformat(today) - timedelta(days=90)).isoformat()
    entries = (_load(root, "peso_registro.json", {}) or {}).get("entries") or []
    return [{"fecha": e.get("date"), "kg": _num(e.get("weight_kg"))} for e in entries
            if isinstance(e, dict) and start <= str(e.get("date")) <= today and _num(e.get("weight_kg"))]


def _indice(root: Path, today: str) -> dict:
    """V9.49: índice longitudinal por dominio, en corto para la página de Claude."""
    from . import longitudinal
    idx = longitudinal.build(root, today, progress={})  # sin la señal de los entrenos: la página ya muestra la progresión
    return {"resumen": idx["summary"], "dominios": [{"dominio": d["domain"], "veredicto": d["verdict"], "porque": d["why"]}
                                                     for d in idx["domains"]]}


def build(root: str | Path = ".", result: dict | None = None) -> dict:
    root = Path(root)
    result = result if result is not None else _load(root, "app/readiness_v3.json", {})
    today = result.get("date") or datetime.now().date().isoformat()
    crossfit = _load(root, "crossfit_insights.json", {})
    out = {"version": 1, "fecha": today, "generado": result.get("generated_at"), "errores": []}
    parts = (("hoy", lambda: _hoy(result)), ("tendencia", lambda: _tendencia(result)),
             ("carga", lambda: _carga(result, root, today)), ("progreso", lambda: _progreso(root)),
             ("mejora", lambda: _mejora(root, result, crossfit)), ("dolor", lambda: _dolor(result)),
             ("analisis_ia", lambda: _analisis(root)),
             ("sensaciones", lambda: _sensaciones(root, today)), ("peso", lambda: _peso(root, today)),
             ("semana", lambda: weekly_checks.analyze(root, result, crossfit)),
             ("tests", lambda: coaching.tests_summary(coaching.load_tests(root), today)),
             ("indice", lambda: _indice(root, today)), ("estimacion_wod", lambda: _estimacion_wod(root)))
    for key, fn in parts:
        try:
            out[key] = fn()
        except Exception as exc:  # noqa: BLE001 — una parte rota no deja la página sin el resto
            out[key] = None
            out["errores"].append(f"{key}: {type(exc).__name__}")
    return out


def main(root: str = ".") -> int:
    try:
        data = build(root)
        path = Path(root) / OUT
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(json.dumps({"panel_claude": "ok", "bytes": path.stat().st_size, "errores": data["errores"]}))
    except Exception as exc:  # noqa: BLE001 — nunca bloquea la cadena
        print(json.dumps({"panel_claude": "error", "detail": f"{type(exc).__name__}: {exc}"[:200]}))
    return 0


if __name__ == "__main__":
    main()
