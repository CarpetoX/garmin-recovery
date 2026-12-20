"""Archivo mensual del registro de ciclos (V9.44).

``report_cycles.json`` guarda cada certificado con su instantánea inmutable (~30 KB por ciclo) y crecía sin límite
(7,8 MB a 20/12/2026), reescrito tres veces al día. Este módulo mueve los ciclos con más de ``KEEP_DAYS`` días a
``archive/report_cycles/AAAA-MM.json`` sin perder ni cambiar ninguno:

1. Cada ciclo se valida y se añade a su archivo mensual (unión por ``cycle_id``; si ya estaba, debe ser idéntico).
2. Cada archivo mensual se escribe de forma atómica y se relee comprobando su huella SHA-256.
3. Solo entonces se reescribe ``report_cycles.json`` sin esos ciclos (``ledger_safety`` exige que cada certificado
   que sale esté, idéntico, en el archivo).

Si algo falla, el registro queda como estaba (como mucho, un ciclo aparece en los dos sitios; ``all_cycles`` lo
cuenta una vez). Para leer toda la historia: ``all_cycles(root)``.
"""
from __future__ import annotations

import json
import os
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .archive_report_cycles import ArchiveError, digest, validate_cycle

TZ = ZoneInfo("Europe/Madrid")
LEDGER = "report_cycles.json"
ARCHIVE_DIR = Path("archive") / "report_cycles"
KEEP_DAYS = 21


class LedgerArchiveError(ValueError):
    pass


def month_path(root: Path, month: str) -> Path:
    return Path(root) / ARCHIVE_DIR / f"{month}.json"


def load_month(path: Path) -> list[dict]:
    """Ciclos de un archivo mensual, comprobando su huella y cada certificado."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = data.get("cycles") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise LedgerArchiveError(f"{path.name}: sin lista de ciclos")
    if data.get("count") != len(rows) or data.get("cycles_digest_sha256") != digest(rows):
        raise LedgerArchiveError(f"{path.name}: la huella o el recuento no cuadran")
    for r in rows:
        try:
            validate_cycle(r)
        except ArchiveError as exc:
            raise LedgerArchiveError(f"{path.name}: certificado no válido") from exc
    return rows


def archived_cycles(root: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    d = Path(root) / ARCHIVE_DIR
    for p in sorted(d.glob("????-??.json")) if d.is_dir() else []:
        for r in load_month(p):
            out[r["cycle_id"]] = r
    return out


def all_cycles(root: Path, ledger: dict | None = None) -> list[dict]:
    """Toda la historia: lo archivado y lo que sigue en ``report_cycles.json`` (cada ciclo una vez)."""
    if ledger is None:
        ledger = json.loads((Path(root) / LEDGER).read_text(encoding="utf-8"))
    rows = archived_cycles(root)
    for r in (ledger or {}).get("cycles") or []:
        if isinstance(r, dict) and r.get("cycle_id"):
            rows[r["cycle_id"]] = r
    return sorted(rows.values(), key=lambda x: str(x.get("slot_at") or ""))


def _write_month(path: Path, month: str, rows: list[dict]) -> None:
    rows = sorted(rows, key=lambda x: str(x.get("slot_at") or ""))
    payload = {"month": month, "purpose": "Certificados archivados de report_cycles.json (inmutables, sin cambios)",
               "count": len(rows), "cycles_digest_sha256": digest(rows), "cycles": rows}
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{month}-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        if digest(load_month(Path(tmp))) != digest(rows):
            raise LedgerArchiveError(f"{month}: la relectura no coincide")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def archive(root: str | Path = ".", today: date | None = None, keep_days: int = KEEP_DAYS) -> dict:
    """Mueve al archivo mensual los ciclos con fecha de franja anterior a hoy − ``keep_days``."""
    from .ledger_safety import atomic_write_ledger, read_ledger
    root = Path(root)
    today = today or datetime.now(TZ).date()
    data, version = read_ledger(root / LEDGER)
    if not data or version < 2:
        return {"archived": 0, "reason": "sin registro v2"}
    rows = data["cycles"]
    cutoff = (today - timedelta(days=keep_days)).isoformat()
    old = [r for r in rows if str(r.get("slot_at") or "")[:10] < cutoff]
    if not old:
        return {"archived": 0, "kept": len(rows)}
    by_month: dict[str, list[dict]] = {}
    for r in old:
        validate_cycle(r)
        by_month.setdefault(str(r["slot_at"])[:7], []).append(r)
    for month, new in sorted(by_month.items()):
        p = month_path(root, month)
        merged = {r["cycle_id"]: r for r in (load_month(p) if p.exists() else [])}
        for r in new:
            if r["cycle_id"] in merged and digest(merged[r["cycle_id"]]) != digest(r):
                raise LedgerArchiveError(f"{r['cycle_id']}: ya archivado con otro contenido")
            merged[r["cycle_id"]] = r
        _write_month(p, month, list(merged.values()))
    archived = archived_cycles(root)  # relectura de lo escrito: lo que sale del registro debe estar aquí, idéntico
    keep = [r for r in rows if str(r.get("slot_at") or "")[:10] >= cutoff]
    atomic_write_ledger(root / LEDGER, keep, archived=archived)
    return {"archived": len(old), "kept": len(keep), "months": sorted(by_month), "cutoff": cutoff}


def main(argv=None) -> int:
    try:
        print(json.dumps(archive("."), ensure_ascii=False))
        return 0
    except Exception as exc:  # noqa: BLE001 — no bloquea la cadena: el registro queda como estaba
        from .optional_blocks import failed
        failed("registro:archivo_mensual", exc)
        print(json.dumps({"archived": 0, "error": f"{type(exc).__name__}: {exc}"[:200]}, ensure_ascii=False))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
