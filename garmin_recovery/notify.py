"""Aviso al móvil (ntfy) cuando hay un informe nuevo publicado.

Solo se envía si hay un tema configurado (secreto ``NTFY_TOPIC``), el informe pasó la validación y
es de este ciclo (generado hace menos de ``max_age_min`` minutos): una ejecución que no publicó nada
nuevo no repite el aviso del informe anterior. El mensaje lleva solo la decisión y el enlace al panel,
nunca datos fisiológicos. Nunca bloquea la cadena.

V9.27: hasta tres botones (acciones «view» de ntfy): registrar en la página de Claude (o apuntar el RPE si hay
sesiones sin él), hacer la encuesta si hoy aún no hay, y ver el informe o el panel.
"""
from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
SITE_URL = "https://carpetox.github.io/garmin-recovery/"
REGISTRO_URL = "https://claude.ai/artifact/AELhwPaRWSdethABamy9WJ"  # página privada de registro (V9.24)
LOOK = {"red": (4, "red_circle"), "yellow": (3, "yellow_circle"), "green": (3, "green_circle")}


def _read(path: Path) -> dict:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else {}
    except (OSError, ValueError):
        return {}


def night_shift_tip(root: Path, result: dict, now: datetime) -> str | None:
    """Consejo de sueño antes de un turno de noche (TN), sin cifras fisiológicas en el aviso.

    Solo si hoy hay TN y aún no ha empezado (15:00). La condición usa internamente la deuda de sueño
    reciente; el texto no la expone.
    """
    trend = result.get("trend_28d") or []
    today = result.get("date") or now.date().isoformat()
    row = next((t for t in reversed(trend) if isinstance(t, dict) and t.get("date") == today), None)
    if not row or row.get("shift") != "TN" or now.hour >= 15:
        return None
    from . import sleep_need
    from .config import DEFAULTS
    ext = _read(root / "garmin_extended.json").get("days")
    need = sleep_need.compute(trend, ext if isinstance(ext, dict) else {}, today, DEFAULTS["sleep_need_hours"])
    debt = need.get("debt_7n_h") if need.get("available") else None
    short = (row.get("sleep_hours") or 99) < DEFAULTS["sleep_need_hours"] - 1
    if short or (debt is not None and debt >= 3):
        return "Hoy TN: valora una siesta de 20–90 min antes de las 15:00 y evita cargas altas antes del turno."
    return "Hoy TN: si entrenas, que sea antes del mediodía y deja margen para descansar antes del turno."


def rpe_pending_tip(result: dict, now: datetime) -> str | None:
    """Aviso de sesiones sin RPE: las de hoy a partir de las 12:00; antes, las de ayer. Sin cifras fisiológicas."""
    today = result.get("date") or now.date().isoformat()
    day = today if now.hour >= 12 else (datetime.fromisoformat(today) - timedelta(days=1)).date().isoformat()
    pending = [x for x in result.get("sessions_28d") or []
               if isinstance(x, dict) and x.get("date") == day and x.get("rpe") is None and not x.get("removed")
               and not x.get("rpe_na")]  # técnica y calentamientos no llevan RPE
    if not pending:
        return None
    n = len(pending)
    when = "de hoy" if day == today else "de ayer"
    cierre = "antes del cierre de las 22:45" if day == today else "para que entre en el informe"
    return f"{n} {'sesiones' if n > 1 else 'sesión'} {when} sin RPE: cuéntamelo {cierre}."


def build_message(root: Path, now: datetime | None = None, max_age_min: float = 90) -> dict | None:
    """Mensaje a enviar o ``None`` si no hay informe nuevo y válido."""
    root, now = Path(root), (now or datetime.now(TZ)).astimezone(TZ)
    result, val = _read(root / "app" / "readiness_v3.json"), _read(root / "app" / "validation.json")
    if not result or val.get("status") == "failed":
        return None
    try:
        age = (now - datetime.fromisoformat(str(result.get("generated_at"))).astimezone(TZ)).total_seconds() / 60
    except (TypeError, ValueError):
        return None
    if not 0 <= age <= max_age_min:
        return None
    dec = result.get("decision") or {}
    zone = dec.get("zone") or "unavailable"
    priority, tag = LOOK.get(zone, (2, "white_circle"))
    label = (dec.get("guidance") or {}).get("label") or dec.get("zone_es") or "Informe disponible"
    rpe = (dec.get("guidance") or {}).get("rpe_max")
    body = label + (f" · RPE máx. {rpe}" if rpe is not None else "")
    try:
        tip = night_shift_tip(root, result, now)
    except Exception as exc:  # noqa: BLE001 — el consejo es opcional
        from .optional_blocks import failed
        failed("aviso:consejo_turno", exc)
        tip = None
    if tip:
        body += "\n" + tip
    try:  # V8.19: récords batidos hoy
        from .pr_records import load as _load_records, recent_lines
        prs = recent_lines(_load_records(root), now.date().isoformat())
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("aviso:records", exc)
        prs = []
    if prs:
        body += "\n🏆 Récord: " + "; ".join(prs[:3])
    try:
        pend = rpe_pending_tip(result, now)
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("aviso:rpe_pendiente", exc)
        pend = None
    if pend:
        body += "\n" + pend
    try:  # V9.29: criterios del atleta para adelantar la descarga (sin cifras en el aviso)
        dl = deload_tip(root, result)
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("aviso:descarga", exc)
        dl = None
    if dl:
        body += "\n" + dl
    try:  # V9.35: movimientos que la app no sabe clasificar
        from . import weekly_checks
        unclassified = weekly_checks.balance(_read(root / "crossfit_insights.json"), [], result.get("date") or "",
                                             root).get("sin_clasificar") or []
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("aviso:sin_clasificar", exc)
        unclassified = []
    if unclassified:
        body += "\n❓ ¿Cómo cuento " + ", ".join(x["movimiento"] for x in unclassified[:3]) + "? Clasifícalo en la página (Análisis)."
    try:  # V9.55: por la mañana, recordar la mini-encuesta con cuántas mañanas faltan para validar los modelos
        line = morning_line(root, result, now)
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("aviso:linea_manana", exc)
        line = None
    if line:
        body += "\n" + line
    return {"title": "Informe nuevo · " + now.strftime("%H:%M"), "message": body,
            "priority": priority, "tags": [tag], "click": SITE_URL + "informe_completo.html",
            "actions": actions(root, result, now, bool(pend))}


def deload_tip(root: Path, result: dict) -> str | None:
    """V9.29: aviso si se cumplen los criterios de descarga; solo el tipo de señal, nunca cifras fisiológicas."""
    from . import sensations, weekly_checks
    d = weekly_checks.deload(result.get("trend_28d") or [], sensations.load(root), result.get("date") or "")
    if not d["adelantar"]:
        return None
    kinds = []
    for m in d["motivos"]:
        kinds.append("HRV baja varios días" if m.startswith("HRV") else "FC en reposo alta varios días" if m.startswith("FC")
                     else "varios días en ámbar o rojo" if m.startswith("decisión") else
                     "molestia nueva (" + ", ".join(n["zona"] for n in d["molestias_nuevas"]) + ")")
    return "⚠️ Se cumplen tus criterios para valorar adelantar la descarga: " + "; ".join(kinds) + "."


def morning_line(root: Path, result: dict, now: datetime) -> str | None:
    """V9.55: antes de las 12, si no hay mini-encuesta al despertar, una línea con el progreso de la validación."""
    if now.hour >= 12:
        return None
    from . import sensations
    today = result.get("date") or now.date().isoformat()
    if today in sensations.morning_by_date(sensations.load(root)):
        return None
    mv = result.get("model_validation") or {}
    n = max((((m.get("morning_survey") or {}).get("n") or m.get("n_morning") or 0)
             for m in mv.get("models") or [] if m.get("id") != "decision"), default=0)
    need = 15
    tail = f" ({n} de {need} mañanas para saber qué modelo acierta contigo)" if n < need else ""
    return "☀️ ¿Cómo te has levantado? 5 preguntas en «Al despertar», antes de entrenar" + tail + "."


def actions(root: Path, result: dict, now: datetime, rpe_pending: bool = False) -> list[dict]:
    """V9.27: botones del aviso (máx. 3, el límite de ntfy). Solo enlaces; nunca datos."""
    view = lambda label, url: {"action": "view", "label": label, "url": url, "clear": True}  # noqa: E731
    out = [view("Apuntar RPE" if rpe_pending else "Registrar", REGISTRO_URL + "#entreno")]
    try:
        from . import sensations
        today = result.get("date") or now.date().isoformat()
        survey_today = today in sensations.by_date(sensations.load(root), today)
    except Exception as exc:  # noqa: BLE001 — sin datos de encuesta, se ofrece igual
        from .optional_blocks import failed
        failed("aviso:botones_encuesta", exc)
        survey_today = False
    morning_done = False
    try:  # V9.43: por la mañana, la mini-encuesta al despertar (5 preguntas) si aún no está
        from . import sensations as _sn
        morning_done = (result.get("date") or now.date().isoformat()) in _sn.morning_by_date(_sn.load(root))
    except Exception as exc:  # noqa: BLE001 — sin datos, se ofrece igual
        from .optional_blocks import failed
        failed("aviso:encuesta_manana", exc)
    if now.hour < 12 and not morning_done:
        out.append(view("Al despertar", REGISTRO_URL + "#manana"))
    else:
        out.append(view("Panel", SITE_URL) if survey_today else view("Encuesta", REGISTRO_URL + "#encuesta"))
    night = now.hour >= 22 or str(_read(root / "report_ready.json").get("cycle_id") or "").endswith("-2245")
    out.append(view("Informe noche", SITE_URL + "informe_visual.html") if night
               else view("Informe", SITE_URL + "informe_completo.html"))  # V9.38
    return out


def send(msg: dict, topic: str, server: str = "https://ntfy.sh", opener=urllib.request.urlopen) -> int:
    body = json.dumps({"topic": topic, **msg}, ensure_ascii=False).encode()
    req = urllib.request.Request(server.rstrip("/"), data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with opener(req, timeout=15) as r:
        return r.status


def failure_message(run_url: str | None, now: datetime | None = None) -> dict:
    """V8.12: aviso cuando la cadena falla y no se publica informe (se conserva el anterior)."""
    now = (now or datetime.now(TZ)).astimezone(TZ)
    body = "La actualización de las " + now.strftime("%H:%M") + " falló y no se publicó informe nuevo; la app muestra el anterior."
    return {"title": "Fallo en la actualización", "message": body, "priority": 4, "tags": ["warning"],
            "click": run_url or SITE_URL}


def watchdog_message(slot: str) -> dict:
    """V8.19: el vigilante de Claude lanzó el Sync porque Apps Script no lo hizo a la hora de la franja."""
    slot = (slot or "").strip()[:5] or "?"
    body = ("Apps Script no lanzó el Sync de las " + slot + ". Lo ha lanzado el vigilante de respaldo, "
            "así que el informe llegará igual. Si se repite, abre Apps Script y vuelve a autorizar los permisos "
            "(ejecuta instalarActivadoresGarmin).")
    return {"title": "Apps Script no lanzó el Sync de las " + slot, "message": body, "priority": 4,
            "tags": ["warning"], "click": "https://script.google.com/home"}


DOW = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
KIND = {"light": "suave", "moderate": "moderada", "hard": "exigente", "rest": "descanso"}


def is_weekly_slot(root: Path, now: datetime) -> bool:
    """V9.29: el resumen semanal sale con el informe de las 22:45 del domingo."""
    cycle = str(_read(root / "report_ready.json").get("cycle_id") or "")
    return now.weekday() == 6 and cycle.startswith(now.date().isoformat()) and cycle.endswith("-2245")


def weekly_message(root: Path, now: datetime | None = None) -> dict | None:
    """V9.29: resumen de la semana (lunes–domingo) y propuesta para la siguiente, sin datos fisiológicos."""
    root, now = Path(root), (now or datetime.now(TZ)).astimezone(TZ)
    result = _read(root / "app" / "readiness_v3.json")
    if not result:
        return None
    from . import improvement, panel_claude, weekly_checks
    today = result.get("date") or now.date().isoformat()
    weeks = panel_claude._semanas(root, today)
    cur = weeks[-1] if weeks and weeks[-1].get("en_curso") else None
    prev = weeks[-2] if cur and len(weeks) > 1 else None
    lines = []
    if cur:
        txt = f"{cur['sesiones']} sesiones en {cur['dias']} días; sRPE {cur['srpe']:,}".replace(",", ".")
        if prev and prev.get("srpe"):
            txt += f" ({(cur['srpe'] - prev['srpe']) / prev['srpe'] * 100:+.0f} % frente a la anterior)"
        lines.append(txt + f"; {cur['rpe_8_o_mas']} con RPE ≥ 8.")
    crossfit = _read(root / "crossfit_insights.json")
    w = weekly_checks.analyze(root, result, crossfit)
    r7 = (w["equilibrio"].get("reps_7d") or {}).get("total") or {}
    lines.append(f"Repeticiones (fuerza + WOD): tirón {r7.get('tiron', 0)}, empuje {r7.get('empuje', 0)}, "
                 f"pierna {r7.get('rodilla', 0)}, bisagra {r7.get('bisagra', 0)}; aeróbicas de 20 min o más: "
                 f"{len(w['equilibrio']['aerobicas_7d'])}.")
    try:
        from .pr_records import load as _lr
        monday = (datetime.fromisoformat(today) - timedelta(days=datetime.fromisoformat(today).weekday())).date().isoformat()
        prs = [f"{r['exercise']} {b['reps']}×{b['load']:g} kg" for r in _lr(root) for b in r.get("recent_prs") or []
               if str(b.get("date")) >= monday]
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("aviso:semanal_records", exc)
        prs = []
    if prs:
        lines.append("🏆 " + "; ".join(prs[:4]) + ".")
    if w["descarga"]["adelantar"]:
        lines.append("⚠️ Se cumplen tus criterios para valorar adelantar la descarga.")
    for a in w["equilibrio"]["avisos"][:2]:
        lines.append("• " + a.split(". ")[0].rstrip(".") + ".")
    plan = [d for d in improvement.analyze(root, result, crossfit).get("plan") or [] if str(d.get("date")) > today][:7]
    if plan:
        sh = {"free": "libre"}
        lines.append("Próxima semana: " + "; ".join(
            f"{d.get('dow') or DOW[datetime.fromisoformat(d['date']).weekday()]} {sh.get(d.get('shift'), d.get('shift'))} → "
            f"{KIND.get(d.get('kind'), d.get('kind'))}" for d in plan) + ".")
    return {"title": "Resumen de la semana", "message": "\n".join(lines)[:1500], "priority": 3, "tags": ["calendar"],
            "click": REGISTRO_URL + "#analisis",
            "actions": [{"action": "view", "label": "Análisis", "url": REGISTRO_URL + "#analisis", "clear": True},
                        {"action": "view", "label": "Progreso", "url": REGISTRO_URL + "#progreso", "clear": True},
                        {"action": "view", "label": "Panel", "url": SITE_URL, "clear": True}]}


def main_watchdog(slot: str) -> int:
    topic = (os.environ.get("NTFY_TOPIC") or "").strip()
    if not topic:
        print(json.dumps({"notify": "sin_tema"}))
        return 0
    try:
        status = send(watchdog_message(slot), topic, os.environ.get("NTFY_SERVER") or "https://ntfy.sh")
        print(json.dumps({"notify": "vigilante_enviado", "http": status}))
    except Exception as exc:  # noqa: BLE001 — un aviso nunca bloquea la cadena
        print(json.dumps({"notify": "error", "detail": f"{type(exc).__name__}"}))
    return 0


def quiet_reason(root: Path, now: datetime) -> str | None:
    """V9.46: por qué no hace falta avisar (o ``None`` si hay que hacerlo).

    * Nada nuevo desde la última publicación (``publish_gate.json``): un Sync repetido no vuelve a avisar.
    * Por la tarde (ciclo de las 16:45), solo si hay sesiones nuevas o cambia la decisión frente a lo ya publicado.
    Mañana y noche avisan siempre que haya informe nuevo. Sin ``publish_gate.json`` se avisa como antes."""
    gate = _read(Path(root) / "publish_gate.json")
    if not gate:
        return None
    if gate.get("publish") is False:
        return "sin cambios desde la última publicación"
    cycle = str(_read(Path(root) / "report_ready.json").get("cycle_id") or "")
    afternoon = cycle.endswith("-1645") or (not cycle and 12 <= now.hour < 22)
    cur, prev = gate.get("fingerprint") or {}, gate.get("previous_published_fingerprint") or {}
    if afternoon and prev and cur.get("date") == prev.get("date") and cur.get("zone") == prev.get("zone") \
            and cur.get("sessions") == prev.get("sessions"):
        return "tarde sin sesiones nuevas ni cambio de decisión"
    return None


def main(root: str = ".") -> int:
    topic = (os.environ.get("NTFY_TOPIC") or "").strip()
    if not topic:
        print(json.dumps({"notify": "sin_tema"}))
        return 0
    try:
        if (os.environ.get("CHAIN_STATUS") or "").strip().lower() == "failure":
            status = send(failure_message(os.environ.get("RUN_URL")), topic,
                          os.environ.get("NTFY_SERVER") or "https://ntfy.sh")
            print(json.dumps({"notify": "fallo_enviado", "http": status}))
            return 0
        quiet = quiet_reason(Path(root), datetime.now(TZ))
        if quiet:  # V9.46: menos avisos
            print(json.dumps({"notify": "sin_aviso", "reason": quiet}, ensure_ascii=False))
            return 0
        msg = build_message(Path(root))
        if msg is None:
            print(json.dumps({"notify": "sin_informe_nuevo"}))
            return 0
        status = send(msg, topic, os.environ.get("NTFY_SERVER") or "https://ntfy.sh")
        print(json.dumps({"notify": "enviado", "http": status}))
        if is_weekly_slot(Path(root), datetime.now(TZ)):  # V9.29: domingo, informe de las 22:45
            weekly = weekly_message(Path(root))
            if weekly:
                status = send(weekly, topic, os.environ.get("NTFY_SERVER") or "https://ntfy.sh")
                print(json.dumps({"notify": "semanal_enviado", "http": status}))
    except Exception as exc:  # noqa: BLE001 — un aviso nunca bloquea la cadena
        print(json.dumps({"notify": "error", "detail": f"{type(exc).__name__}"}))
    return 0
