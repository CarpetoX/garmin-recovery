"""V9.16: guarda en el secreto ``GARMIN_TOKENS_B64`` el token que Garmin renovó durante este job.

Garmin entrega un *refresh token* nuevo cada vez que renueva la sesión y, poco después, deja de aceptar el
anterior. Los scripts leen el secreto al empezar y ``garminconnect`` escribe el token renovado en
``~/.garminconnect/garmin_tokens.json``; si no se guarda de vuelta en el secreto, el siguiente Sync vuelve a usar
el antiguo y Garmin acaba rechazándolo (14/12 y 16/12/2026).

Necesita el secreto ``GARMIN_SECRET_WRITER``: un token de GitHub *fine-grained* con permiso «Secrets: Read and
write» solo sobre este repositorio. Nunca imprime ningún token y nunca hace fallar la cadena.
"""
from __future__ import annotations

import base64
import json
import os
import urllib.request
from pathlib import Path

SECRET = "GARMIN_TOKENS_B64"
TOKEN_FILE = Path.home() / ".garminconnect" / "garmin_tokens.json"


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


def write_secret(value: str, repo: str, token: str, api=None, seal=None) -> None:
    api, seal = api or _api, seal or _seal
    key = api("GET", f"/repos/{repo}/actions/secrets/public-key", token)
    api("PUT", f"/repos/{repo}/actions/secrets/{SECRET}", token,
        {"encrypted_value": seal(key["key"], value), "key_id": key["key_id"]})


def main(env=None, path: Path = TOKEN_FILE, api=None, seal=None) -> dict:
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
    print(json.dumps(out))
    return out


if __name__ == "__main__":
    main()
