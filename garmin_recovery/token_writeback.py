"""V9.16: guarda en el secreto ``GARMIN_TOKENS_B64`` el token que Garmin renovó durante este job.

Garmin entrega un *refresh token* nuevo cada vez que renueva la sesión y, poco después, deja de aceptar el
anterior. Los scripts leen el secreto al empezar y ``garminconnect`` escribe el token renovado en
``~/.garminconnect/garmin_tokens.json``; si no se guarda de vuelta en el secreto, el siguiente Sync vuelve a usar
el antiguo y Garmin acaba rechazándolo (14/12 y 16/12/2026).

Necesita el secreto ``GARMIN_SECRET_WRITER``: un token de GitHub *fine-grained* con permiso «Secrets: Read and
write» solo sobre este repositorio. Nunca imprime ningún token y nunca hace fallar la cadena.

V9.20: deja el resultado en ``garmin_status.json`` (clave ``token_writeback``), que el Heart Rate publica, para que
los avisos (issue y móvil) salten si el guardado falla o si ``GARMIN_SECRET_WRITER`` caduca en 14 días o menos. La
caducidad la da GitHub en la cabecera ``GitHub-Authentication-Token-Expiration`` de cualquier respuesta.
"""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SECRET = "GARMIN_TOKENS_B64"
TOKEN_FILE = Path.home() / ".garminconnect" / "garmin_tokens.json"
STATUS_FILE = Path("garmin_status.json")


def _parse(raw: bytes) -> dict | None:
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def renewed(old_b64: str, path: Path = TOKEN_FILE) -> str | None:
    """Base64 del token del archivo si es válido y distinto del secreto; ``None`` si no hay nada que guardar."""
    if not path.exists():
        return None
    new = _parse(path.read_bytes())
    if not new or not any(k for k in new if "refresh" in k.lower() and new.get(k)):
        return None  # sin refresh token no sirve para el siguiente Sync
    try:
        old = _parse(base64.b64decode(old_b64 or "", validate=False))
    except ValueError:
        old = None
    if old == new:
        return None
    return base64.b64encode(json.dumps(new, separators=(",", ":")).encode("utf-8")).decode("ascii")


def _api(method: str, path: str, token: str, body: dict | None = None):
    req = urllib.request.Request(
        "https://api.github.com" + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read().decode()
        return json.loads(raw) if raw else None


def _seal(public_key_b64: str, value: str) -> str:
    from nacl import encoding, public
    box = public.SealedBox(public.PublicKey(public_key_b64.encode("utf-8"), encoding.Base64Encoder()))
    return base64.b64encode(box.encrypt(value.encode("utf-8"))).decode("ascii")


def _expiry_header(repo: str, token: str) -> str | None:
    """Cabecera de caducidad del token de GitHub (``None`` si no caduca). Lanza ``HTTPError`` si GitHub lo rechaza."""
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/actions/secrets/public-key",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.headers.get("GitHub-Authentication-Token-Expiration")


def _parse_expiry(raw: str) -> datetime | None:
    raw = raw.strip().replace(" UTC", " +0000")
    for fmt in ("%Y-%m-%d %H:%M:%S %z", "%Y-%m-%d %H:%M:%S"):
        try:
            d = datetime.strptime(raw, fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def writer_health(repo: str, token: str, header=None, now: datetime | None = None) -> dict:
    """Estado de ``GARMIN_SECRET_WRITER``: ``ok`` (con días que faltan), ``no_expiry``, ``invalid`` o ``error``."""
    if not token:
        return {"state": "missing"}
    if header is None:
        return {"state": "unchecked"}
    now = now or datetime.now(timezone.utc)
    try:
        raw = header(repo, token)
    except urllib.error.HTTPError as exc:
        return {"state": "invalid" if exc.code in (401, 403) else "error", "detail": f"HTTP {exc.code}"}
    except Exception as exc:  # noqa: BLE001 — la red no debe romper nada
        return {"state": "error", "detail": type(exc).__name__}
    if not raw:
        return {"state": "no_expiry"}
    when = _parse_expiry(raw)
    if when is None:
        return {"state": "error", "detail": "cabecera ilegible"}
    days = (when - now).total_seconds() / 86400
    return {"state": "expired" if days < 0 else "ok", "expires": when.date().isoformat(), "days_left": round(days, 1)}


def record(out: dict, writer: dict, status_path: Path = STATUS_FILE, now: datetime | None = None) -> None:
    """Añade el resultado a ``garmin_status.json`` si existe (lo crea ``garmin_metrics`` en cada Sync)."""
    try:
        if not status_path.exists():
            return
        status = json.loads(status_path.read_text(encoding="utf-8"))
        if not isinstance(status, dict):
            return
        status["token_writeback"] = {"result": out.get("token_writeback"), **({"detail": out["detail"]} if out.get("detail") else {}),
                                     "checked_at": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
                                     "writer": writer}
        status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError):
        pass


def write_secret(value: str, repo: str, token: str, api=None, seal=None) -> None:
    api, seal = api or _api, seal or _seal
    key = api("GET", f"/repos/{repo}/actions/secrets/public-key", token)
    api("PUT", f"/repos/{repo}/actions/secrets/{SECRET}", token,
        {"encrypted_value": seal(key["key"], value), "key_id": key["key_id"]})


def main(env=None, path: Path = TOKEN_FILE, api=None, seal=None, header=None,
         status_path: Path | None = None) -> dict:
    """``header`` y ``status_path`` solo se pasan desde el workflow: en pruebas no hay red ni se toca el repositorio."""
    env = os.environ if env is None else env
    value = renewed(env.get(SECRET, "").strip(), path)
    if value is None:
        out = {"token_writeback": "unchanged"}
    elif not env.get("GARMIN_SECRET_WRITER", "").strip():
        out = {"token_writeback": "missing_writer"}
        print("::warning title=Token de Garmin renovado sin guardar::Falta el secreto GARMIN_SECRET_WRITER; "
              "Garmin acabará rechazando el token antiguo.")
    else:
        try:
            write_secret(value, env.get("GITHUB_REPOSITORY", ""), env["GARMIN_SECRET_WRITER"].strip(), api, seal)
            out = {"token_writeback": "updated"}
        except Exception as exc:  # noqa: BLE001 — nunca rompe la cadena; el detalle no incluye el token
            out = {"token_writeback": "error", "detail": type(exc).__name__}
            print(f"::warning title=No se pudo guardar el token de Garmin renovado::{type(exc).__name__}")
    writer = writer_health(env.get("GITHUB_REPOSITORY", ""), env.get("GARMIN_SECRET_WRITER", "").strip(), header)
    if writer.get("state") in ("invalid", "expired"):
        print("::warning title=GARMIN_SECRET_WRITER no funciona::Renuévalo; sin él el token de Garmin no se guarda.")
    if status_path is not None:
        record(out, writer, status_path)
    print(json.dumps({**out, "writer": writer}))
    return out


if __name__ == "__main__":
    main(header=_expiry_header, status_path=STATUS_FILE)
