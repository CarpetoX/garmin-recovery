"""V9.24: importa lo que la página de registro de Claude guarda en la pestaña «Registros» de la hoja.

La página escribe una fila por registro: ``ID registro | Fecha | Hora | Tipo | Datos JSON | Registrado``. Este módulo
lee esa pestaña publicada como CSV (secreto ``REGISTROS_CSV_URL``) y añade a los JSON del repositorio lo que aún no
esté, con el mismo formato que usa el chat:

* ``sensaciones`` → ``sensaciones_registro.json`` (vía ``sensations.record``; etiquetas validadas).
* ``peso`` → ``peso_registro.json``.
* ``descanso`` → ``descansos_registro.json`` (un descanso por día; si el día ya está, no se duplica).

Cada entrada lleva ``registro_id`` y ``source: "página de registro"``; una fila ya importada no se vuelve a importar.
No borra nada, ignora filas mal formadas o con fecha futura y nunca hace fallar la cadena: imprime un resumen JSON.
Los entrenamientos no pasan por aquí: la página los escribe directamente en la pestaña RPE, que la cadena ya lee.
"""
from __future__ import annotations

import csv
import io
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import sensations

TZ = ZoneInfo("Europe/Madrid")
SOURCE = "página de registro"
HEADER = ["ID registro", "Fecha", "Hora", "Tipo", "Datos JSON", "Registrado"]
PESO_FILE, DESCANSO_FILE = "peso_registro.json", "descansos_registro.json"
PESO_KEYS = ("weight_kg", "fat_pct", "muscle_kg", "water_pct")


def fresh_url(url: str) -> str:
    """Evita la copia en caché de la hoja publicada (igual que la lectura de la pestaña RPE)."""
    parts = urllib.parse.urlsplit(url)
    query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True) + [("_garmin_cache_bust", str(time.time_ns()))]
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(query), parts.fragment))


def parse_csv(raw: str) -> list[dict]:
    rows = list(csv.reader(io.StringIO(raw)))
    if not rows or [c.strip() for c in rows[0][:len(HEADER)]] != HEADER:
        raise ValueError("la pestaña Registros no tiene la cabecera esperada")
    return [dict(zip(HEADER, ([c.strip() for c in r] + [""] * len(HEADER))[:len(HEADER)], strict=True))
            for r in rows[1:] if any(c.strip() for c in r)]


def _load(path: Path, comment: str) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("entries"), list):
            return data
    except (OSError, ValueError):
        pass
    return {"_comentario": comment, "entries": []}


def _save(path: Path, data: dict) -> None:
    data["entries"].sort(key=lambda e: (str(e.get("date")), str(e.get("time") or "")))
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _ids(data: dict) -> set[str]:
    return {str(e.get("registro_id")) for e in data["entries"] if isinstance(e, dict) and e.get("registro_id")}


def _num(v):
    try:
        x = float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None
    return x if x == x else None


def _serial(v: str):
    """Número de serie de Google Sheets («46375», «0,8909») o None."""
    x = _num(v)
    return x if x is not None and str(v).strip()[:1].isdigit() else None


def norm_day(v: str) -> str:
    """V9.25: «2026-12-19» tal cual; una fecha guardada como número de serie (46375) se convierte."""
    v = str(v or "").strip()
    x = _serial(v)
    if x is not None and 30000 <= x < 80000 and "-" not in v:
        return (date(1899, 12, 30) + timedelta(days=int(x))).isoformat()
    return v[:10]


def norm_time(v: str) -> str:
    v = str(v or "").strip()
    x = _serial(v)
    if x is not None and ":" not in v and 0 <= x % 1 < 1:
        mins = round((x % 1) * 1440)
        return f"{mins // 60 % 24:02d}:{mins % 60:02d}"
    return v[:5]


def _valid_day(s: str) -> bool:
    try:
        return date.fromisoformat(s).isoformat() == s
    except ValueError:
        return False


def importar(root: str | Path, rows: list[dict], today: str | None = None) -> dict:
    root = Path(root)
    today = today or datetime.now(TZ).date().isoformat()
    sens_ids = {str(e.get("registro_id")) for e in sensations.load(root) if e.get("registro_id")}
    peso = _load(root / PESO_FILE, "Registro de peso corporal.")
    desc = _load(root / DESCANSO_FILE, "Días de descanso confirmados por el atleta.")
    peso_ids, desc_ids = _ids(peso), _ids(desc)
    desc_days = {e.get("date") for e in desc["entries"] if isinstance(e, dict)}
    out = {"sensaciones": 0, "peso": 0, "descanso": 0, "ya_importados": 0, "futuros": 0, "ignorados": []}
    changed_peso = changed_desc = False
    for r in rows:
        rid, tipo = r.get("ID registro", ""), r.get("Tipo", "").lower()
        day, hora = norm_day(r.get("Fecha", "")), norm_time(r.get("Hora", ""))
        if not rid or not _valid_day(day):
            out["ignorados"].append({"id": rid[:40], "motivo": "sin ID o fecha inválida"})
            continue
        if day > today:  # p. ej. un descanso previsto: se importa cuando llega ese día
            out["futuros"] += 1
            continue
        try:
            datos = json.loads(r.get("Datos JSON") or "{}")
            if not isinstance(datos, dict):
                raise ValueError
        except ValueError:
            out["ignorados"].append({"id": rid[:40], "motivo": "Datos JSON ilegible"})
            continue
        note = str(datos.get("note") or "").strip()[:500] or None
        reg = str(r.get("Registrado") or "").strip()
        if _serial(reg) is not None and "-" not in reg:
            reg = f"{norm_day(reg)} {norm_time(reg)}"
        extra = {"registro_id": rid, "registered": reg[:16] or None}
        extra = {k: v for k, v in extra.items() if v}
        if tipo == "sensaciones":
            if rid in sens_ids:
                out["ya_importados"] += 1
                continue
            answers = {k: v for k, v in (datos.get("answers") or {}).items() if isinstance(v, str)}
            moment = datos.get("moment") if datos.get("moment") in sensations.MOMENTS else None
            try:
                sensations.record(root, day, answers, time=hora or None, note=note,
                                  zones=[z for z in datos.get("zones") or [] if isinstance(z, str)],
                                  moment=moment, source=SOURCE, extra=extra)
            except ValueError as exc:
                out["ignorados"].append({"id": rid[:40], "motivo": str(exc)[:120]})
                continue
            sens_ids.add(rid)
            out["sensaciones"] += 1
        elif tipo == "peso":
            if rid in peso_ids:
                out["ya_importados"] += 1
                continue
            vals = {k: _num(datos.get(k)) for k in PESO_KEYS}
            if vals["weight_kg"] is None or not 30 <= vals["weight_kg"] <= 250:
                out["ignorados"].append({"id": rid[:40], "motivo": "peso ausente o fuera de rango"})
                continue
            entry = {"date": day, **({"time": hora} if hora else {}),
                     **{k: v for k, v in vals.items() if v is not None}, "source": SOURCE, **extra}
            if note:
                entry["note"] = note
            peso["entries"].append(entry)
            peso_ids.add(rid)
            changed_peso = True
            out["peso"] += 1
        elif tipo == "descanso":
            if rid in desc_ids or day in desc_days:
                out["ya_importados"] += 1
                continue
            entry = {"date": day, "source": SOURCE, "registered": extra.get("registered", today)[:10], "registro_id": rid}
            if note:
                entry["note"] = note
            desc["entries"].append(entry)
            desc_ids.add(rid)
            desc_days.add(day)
            changed_desc = True
            out["descanso"] += 1
        else:
            out["ignorados"].append({"id": rid[:40], "motivo": f"tipo desconocido: {tipo[:20]}"})
    if changed_peso:
        _save(root / PESO_FILE, peso)
    if changed_desc:
        _save(root / DESCANSO_FILE, desc)
    return out


def main(root: str = ".", env=None, opener=urllib.request.urlopen) -> dict:
    env = os.environ if env is None else env
    url = (env.get("REGISTROS_CSV_URL") or "").strip()
    if not url:
        out = {"registros": "not_configured"}
    else:
        try:
            with opener(fresh_url(url), timeout=20) as resp:
                raw = resp.read().decode("utf-8-sig")
            if "<html" in raw[:500].lower():
                raise ValueError("la URL devolvió HTML, no CSV")
            out = {"registros": "ok", **importar(root, parse_csv(raw))}
        except Exception as exc:  # noqa: BLE001 — nunca rompe la cadena
            out = {"registros": "error", "detail": f"{type(exc).__name__}: {exc}"[:200]}
    print(json.dumps(out, ensure_ascii=False))
    return out


if __name__ == "__main__":
    main()
