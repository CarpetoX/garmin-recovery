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
    return {"title": "Informe nuevo · " + now.strftime("%H:%M"), "message": body,
            "priority": priority, "tags": [tag], "click": SITE_URL + "informe_completo.html",
            "actions": actions(root, result, now, bool(pend))}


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
    out.append(view("Panel", SITE_URL) if survey_today else view("Encuesta", REGISTRO_URL + "#encuesta"))
    out.append(view("Informe", SITE_URL + "informe_completo.html"))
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
        msg = build_message(Path(root))
        if msg is None:
            print(json.dumps({"notify": "sin_informe_nuevo"}))
            return 0
        status = send(msg, topic, os.environ.get("NTFY_SERVER") or "https://ntfy.sh")
        print(json.dumps({"notify": "enviado", "http": status}))
    except Exception as exc:  # noqa: BLE001 — un aviso nunca bloquea la cadena
        print(json.dumps({"notify": "error", "detail": f"{type(exc).__name__}"}))
    return 0
