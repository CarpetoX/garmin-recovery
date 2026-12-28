"""Avisos automáticos en GitHub (issue) cuando algo necesita atención.

Un único issue abierto a la vez («⚠️ Garmin Recovery: atención necesaria»):

* **cadena** (CrossFit Insights, cada ciclo): avisa si el job falló antes de publicar o si
  el informe no pasó la validación. Solo un ciclo que publica bien puede cerrar estos avisos.
* **vigilancia** (monitor programado, tras calcular `workflow_health.json`): avisa si no hay
  informe nuevo en 11 h (el hueco normal 22:45→08:30 es de casi 10 h) o si se perdió una
  franja de Sync en las últimas 12 h. No puede cerrar avisos de la cadena.
* Cada ejecución solo cambia los problemas de su ámbito; el issue guarda los problemas
  activos en una marca oculta, comenta solo si cambian y se cierra cuando no queda ninguno.

GitHub notifica los issues nuevos al propietario (mención). Nunca bloquea la cadena.

V9.10: en la vigilancia programada, un problema nuevo (franja perdida, informe atrasado, Garmin o Intervals
desconectados) también avisa al móvil por ntfy si hay tema configurado, una sola vez por problema.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TITLE = "⚠️ Garmin Recovery: atención necesaria"
TZ = ZoneInfo("Europe/Madrid")
KEYS_RE = re.compile(r"<!-- garmin-keys:([^>]*) -->")
SCOPES = {"chain": ("chain_failed", "validation", "stale", "missed:", "garmin", "garmin_token", "garmin_fail",
                    "intervals", "sheet_dupes", "token_save", "writer_expiry"),
          "watchdog": ("stale", "missed:", "garmin", "garmin_token", "intervals", "token_save", "writer_expiry"),
          # V9.15: el propio Heart Rate avisa al fallar. «garmin_fail» lo cierra la cadena cuando Garmin vuelve a
          # funcionar; la vigilancia no lo toca porque no ve el estado del fallo (no se publica).
          "heart": ("garmin_fail", "chain_failed"),
          "stage": ("chain_failed",)}  # V9.75: Sync y Advanced avisan al fallar; lo cierra la cadena al ir bien
AUTH_WORDS = ("token", "auth", "401", "403", "login", "garmin_tokens")
TOKEN_WARN_DAYS = 14


def _in_scope(key: str, scope: str) -> bool:
    return any(key == k or (k.endswith(":") and key.startswith(k)) for k in SCOPES[scope])


def _read(path: Path) -> dict:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else {}
    except (OSError, ValueError):
        return {}


def _dt(v):
    try:
        d = datetime.fromisoformat(str(v))
    except (TypeError, ValueError):
        return None
    return d if d.tzinfo else d.replace(tzinfo=TZ)


def problems(root: Path, now: datetime, scope: str = "chain", job_status: str = "success",
             stale_hours: float = 11, missed_hours: float = 12) -> list[dict]:
    root, now = Path(root), now.astimezone(TZ)
    ok_job = job_status in ("", "success")
    stage = {"key": "chain_failed", "text": "Una etapa de la cadena falló en este ciclo: sigue visible el informe anterior. "
             "Revisa la ejecución enlazada."}
    if scope == "heart":
        return garmin_failure(root) or ([] if ok_job else [stage])
    if scope == "stage":
        return [] if ok_job else [stage]
    out: list[dict] = []
    if scope == "chain" and not ok_job:
        out.append({"key": "chain_failed", "text": "La cadena *CrossFit Insights* falló en este ciclo antes de publicar: "
                    "sigue visible el informe anterior. Revisa la ejecución enlazada."})
    if scope == "chain" and ok_job:
        val = _read(root / "app" / "validation.json")
        if val.get("status") == "failed":
            out.append({"key": "validation", "text": "El informe de este ciclo **no se publicó** porque no pasó la validación; "
                        "sigue visible el anterior. Motivos: " + "; ".join(str(e) for e in (val.get("errors") or [])[:5])})
    if scope == "chain" and ok_job:  # V8.15: la misma actividad apuntada dos veces en la hoja RPE
        flags = ((_read(root / "crossfit_insights.json").get("data_quality") or {}).get("flags")) or []
        for f in flags:
            if isinstance(f, dict) and f.get("code") == "duplicate_sheet_ids" and f.get("ids"):
                ids = [str(i) for i in f["ids"]][:10]
                out.append({"key": "sheet_dupes", "text": "La hoja RPE tiene filas repetidas para la misma actividad: "
                            + ", ".join(ids) + ". Revisa y borra la sobrante (si son tramos distintos, "
                            "declara `segment` en el Detalle JSON de cada fila)."})
    data = _read(root / "app" / "readiness_v3.json")
    gen = _dt(data.get("generated_at"))
    if ok_job and (gen is None or now - gen > timedelta(hours=stale_hours)):
        when = gen.astimezone(TZ).strftime("%d/%m %H:%M") if gen else "desconocido"
        out.append({"key": "stale", "text": f"No hay informe nuevo desde {when}. Revisa los activadores de Apps Script "
                    "y las ejecuciones de *Garmin Recovery Sync*."})
    out += source_problems(root, now)
    missed_unrecovered: set[str] = set()
    missed = set((((data.get("certificate") or {}).get("execution_health") or {}).get("missed_slots")) or [])
    for alert in _read(root / "workflow_health.json").get("alerts") or []:
        if isinstance(alert, dict) and alert.get("code") == "sync_slot_not_recovered":
            missed |= {s for s in alert.get("slots") or [] if isinstance(s, str)}
            missed_unrecovered |= {s for s in alert.get("slots") or [] if isinstance(s, str)}
    # una franja que el Apps Script recuperó (el cron de GitHub no disparó pero el Sync se ejecutó) no es un fallo
    recovered = set()
    for alert in _read(root / "workflow_health.json").get("alerts") or []:
        if isinstance(alert, dict) and alert.get("code") == "cron_missed_dispatch_recovered":
            recovered |= {s for s in alert.get("slots") or [] if isinstance(s, str)}
    missed -= recovered - {s for s in missed_unrecovered}
    recent = sorted(t.astimezone(TZ) for t in (_dt(s) for s in missed)
                    if t is not None and timedelta(0) <= now - t <= timedelta(hours=missed_hours))
    for t in recent:
        out.append({"key": "missed:" + t.strftime("%Y-%m-%dT%H:%M"),
                    "text": f"Franja de Sync perdida: {t.strftime('%d/%m %H:%M')} (Apps Script no lanzó el Sync o la cadena no terminó)."})
    return out


def garmin_failure(root: Path) -> list[dict]:
    """V9.15: la descarga de Garmin de este Heart Rate falló (``garmin_status.json`` local, aún sin publicar)."""
    gs = _read(Path(root) / "garmin_status.json")
    if gs.get("status") != "error":
        return []
    err = str(gs.get("error") or "error desconocido")[:160]
    if any(w in err.lower() for w in AUTH_WORDS):
        text = ("Garmin rechaza el acceso: hay que renovar el secreto `GARMIN_TOKENS_B64` en GitHub "
                f"(error: {err}). Mientras tanto no entran sueño, FC, estrés ni Body Battery de Garmin.")
    else:
        text = f"La descarga de Garmin falló en este Sync (error: {err}). Si se repite, revisa la ejecución enlazada."
    return [{"key": "garmin_fail", "text": text}]


def source_problems(root: Path, now: datetime) -> list[dict]:
    """Garmin o Intervals.icu desconectados: sus datos publicados dejan de avanzar."""
    out = []
    limit = (now - timedelta(days=1)).date().isoformat()
    gs = _read(root / "garmin_status.json")
    # V9.75: manda la fuente más atrasada; que una avance no tapa que otra se haya parado
    last = min((str(gs[k]) for k in ("latest_heart_rate_date", "latest_stress_date", "latest_extended_date") if gs.get(k)), default="")
    # un error aislado (p. ej. 429) vale solo si los datos publicados ya están atrasados
    if gs and last and last < limit:
        err = str(gs.get("error") or "")[:160]
        hint = (" Parece un problema de acceso: renueva el secreto `GARMIN_TOKENS_B64` en GitHub."
                if any(w in err.lower() for w in AUTH_WORDS) else "")
        out.append({"key": "garmin", "text": f"Garmin no aporta datos nuevos (último día {last or '—'}"
                    + (f"; error: {err}" if err else "") + ")." + hint})
    exp = gs.get("token_expiry") if isinstance(gs.get("token_expiry"), dict) else {}
    days = exp.get("days_left")
    if exp.get("state") == "ok" and isinstance(days, (int, float)) and 0 <= days <= TOKEN_WARN_DAYS:
        out.append({"key": "garmin_token", "text": f"El acceso a Garmin caduca el {exp.get('latest_expiry')} (en {days:g} días). "
                    "Renueva el secreto `GARMIN_TOKENS_B64` en GitHub antes de esa fecha."})
    out += writeback_problems(gs)
    try:
        wellness = json.loads((root / "wellness.json").read_text(encoding="utf-8"))
        # solo cuentan filas con datos de Garmin (HRV, FC en reposo o sueño), no las que traen solo carga
        newest = max((str(x.get("id") or "") for x in wellness if isinstance(x, dict)
                      and any(x.get(k) not in (None, "", 0) for k in ("hrv", "restingHR", "sleepSecs"))), default="")
    except (OSError, ValueError, TypeError):
        newest = None
    if newest is not None and newest < limit:
        out.append({"key": "intervals", "text": f"Intervals.icu no aporta datos nuevos (último día {newest or '—'}). "
                    "Revisa el secreto `INTERVALS_API_KEY` y la sincronización Garmin → Intervals."})
    status = _read(root / "intervals_status.json")
    failing = [f"{name} ({e.get('kind') or '?'}{', HTTP ' + str(e['http']) if e.get('http') else ''}, "
               f"{e.get('consecutive_failures')} seguidos)"
               for name, e in status.items()
               if isinstance(e, dict) and e.get("status") == "error" and int(e.get("consecutive_failures") or 0) >= 3]
    if failing:
        text = ("Intervals.icu falla de forma repetida: " + "; ".join(failing)
                + ". Se están usando los últimos datos descargados.")
        hit = next((p for p in out if p["key"] == "intervals"), None)
        if hit:
            hit["text"] += " " + text
        else:
            out.append({"key": "intervals", "text": text})
    return out


GUIDE = "Pasos en `GUIA_TOKEN_GARMIN.md`."


def writeback_problems(gs: dict) -> list[dict]:
    """V9.20: el token renovado no se pudo guardar, o ``GARMIN_SECRET_WRITER`` caduca pronto o ya no sirve."""
    wb = gs.get("token_writeback") if isinstance(gs.get("token_writeback"), dict) else {}
    if not wb:
        return []
    out = []
    writer = wb.get("writer") if isinstance(wb.get("writer"), dict) else {}
    result, state = wb.get("result"), writer.get("state")
    if result == "error":
        out.append({"key": "token_save", "text": "Garmin renovó el token pero **no se pudo guardar** en `GARMIN_TOKENS_B64` "
                    f"({wb.get('detail') or 'error'}). Si se repite, Garmin acabará rechazando el antiguo. " + GUIDE})
    elif result == "missing_writer" or state == "missing":
        out.append({"key": "token_save", "text": "Falta el secreto `GARMIN_SECRET_WRITER`: el token de Garmin renovado no se "
                    "guarda y Garmin acabará rechazando el antiguo. " + GUIDE})
    elif state in ("invalid", "expired"):
        out.append({"key": "token_save", "text": "`GARMIN_SECRET_WRITER` ya no funciona (caducado o revocado"
                    + (f", {writer['detail']}" if writer.get("detail") else "") + "): crea uno nuevo. " + GUIDE})
    days = writer.get("days_left")
    if state == "ok" and isinstance(days, (int, float)) and 0 <= days <= TOKEN_WARN_DAYS:
        out.append({"key": "writer_expiry", "text": f"`GARMIN_SECRET_WRITER` caduca el {writer.get('expires')} (en {days:g} días). "
                    "Créalo de nuevo en GitHub y actualiza el secreto antes de esa fecha. " + GUIDE})
    return out


def _api(method: str, path: str, token: str, body: dict | None = None):
    req = urllib.request.Request(
        "https://api.github.com" + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read().decode()
        return json.loads(raw) if raw else None


def _find_issue(api, repo, token):
    for page in range(1, 6):
        batch = api("GET", f"/repos/{repo}/issues?state=open&per_page=100&page={page}", token) or []
        hit = next((i for i in batch if i.get("title") == TITLE and "pull_request" not in i), None)
        if hit or len(batch) < 100:
            return hit
    return None


def _active_keys(api, repo, token, issue) -> set[str]:
    texts = [issue.get("body") or ""] + [c.get("body") or "" for c in
                                         api("GET", f"/repos/{repo}/issues/{issue['number']}/comments?per_page=100", token) or []]
    for t in reversed(texts):  # la marca más reciente manda
        m = KEYS_RE.search(t)
        if m:
            return {k for k in m.group(1).split(",") if k}
    return set()


def sync_issue(found: list[dict], repo: str, token: str, owner: str, scope: str = "chain",
               api=None, run_url: str = "", on_new=None) -> str:
    """Abre, comenta o cierra el issue de aviso. Devuelve la acción realizada.

    ``on_new`` (V9.10) recibe los textos de los problemas que no estaban activos antes.
    """
    api = api or _api
    current = _find_issue(api, repo, token)
    previous = _active_keys(api, repo, token, current) if current else set()
    texts = {p["key"]: p["text"] for p in found}
    fresh = [texts[k] for k in sorted(texts) if k not in previous]
    if fresh and on_new is not None:
        try:
            on_new(fresh)
        except Exception as exc:  # noqa: BLE001 — el aviso al móvil nunca impide actualizar el issue
            print(json.dumps({"notify": "error", "detail": type(exc).__name__}))
    active = {k for k in previous if not _in_scope(k, scope)} | set(texts)
    tail = f"\n\n[Ejecución]({run_url})" if run_url else ""
    marker = f"\n\n<!-- garmin-keys:{','.join(sorted(active))} -->"
    if active:
        kept = sorted(active - set(texts))
        lines = [f"- {texts[k]}" for k in sorted(texts)] + [f"- Sigue pendiente: `{k}`" for k in kept]
        if current is None:
            api("POST", f"/repos/{repo}/issues", token,
                {"title": TITLE, "body": f"@{owner}\n\n" + "\n".join(lines) + tail
                 + "\n\n_Este aviso se cierra solo cuando todo vuelve a ir bien._" + marker})
            return "opened"
        if active == previous:
            return "unchanged"
        api("POST", f"/repos/{repo}/issues/{current['number']}/comments", token,
            {"body": "Cambio en los avisos:\n\n" + "\n".join(lines) + tail + marker})
        return "commented"
    if current is not None:
        api("POST", f"/repos/{repo}/issues/{current['number']}/comments", token,
            {"body": "✅ Sin avisos activos: el último informe se publicó y no hay franjas perdidas en las últimas 12 h." + tail
             + "\n\n<!-- garmin-keys: -->"})
        api("PATCH", f"/repos/{repo}/issues/{current['number']}", token, {"state": "closed", "state_reason": "completed"})
        return "closed"
    return "ok"


def phone_message(texts: list[str]) -> dict:
    """V9.10: aviso al móvil con los problemas nuevos de la vigilancia (sin datos fisiológicos)."""
    clean = [re.sub(r"[*`]", "", t) for t in texts][:4]
    return {"title": "Garmin Recovery necesita atención", "message": "\n".join("• " + t for t in clean)[:900],
            "priority": 4, "tags": ["warning"], "click": "https://github.com/CarpetoX/garmin-recovery/issues"}


def _phone_sender(topic: str, server: str):
    from .notify import send
    return lambda texts: send(phone_message(texts), topic, server)


def main(root: str = ".", scope: str = "chain") -> int:
    token, repo = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER") or (repo or "/").split("/")[0]
    run_url = (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{repo}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
               if os.environ.get("GITHUB_RUN_ID") and repo else "")
    try:
        found = problems(Path(root), datetime.now(TZ), scope=scope, job_status=os.environ.get("CHAIN_STATUS", "success"))
        if not token or not repo:
            print(json.dumps({"alert": "sin_credenciales", "problems": [p["key"] for p in found]}))
            return 0
        topic = (os.environ.get("NTFY_TOPIC") or "").strip()
        on_new = (_phone_sender(topic, os.environ.get("NTFY_SERVER") or "https://ntfy.sh")
                  if scope in ("watchdog", "heart", "stage") and topic else None)
        action = sync_issue(found, repo, token, owner, scope=scope, run_url=run_url, on_new=on_new)
    except Exception as exc:  # noqa: BLE001 — un aviso nunca bloquea la cadena
        print(json.dumps({"alert": "error", "detail": f"{type(exc).__name__}: {exc}"[:200]}))
        return 0
    print(json.dumps({"alert": action, "scope": scope, "problems": [p["key"] for p in found]}, ensure_ascii=False))
    return 0
