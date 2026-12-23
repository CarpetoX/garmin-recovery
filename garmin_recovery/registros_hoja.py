"""V9.24: importa lo que un chat de Claude guarda en la pestaña «Registros» de la hoja.

Sirve para registrar desde un chat que no tiene el repositorio a mano, como el de la encuesta al despertar (V9.63).
Hasta el 22/12/2026 esas filas las escribía la página de registro, ya retirada; sus registros se conservan. Cada fila
es un registro: ``ID registro | Fecha | Hora | Tipo | Datos JSON | Registrado``. Este módulo
lee esa pestaña publicada como CSV (secreto ``REGISTROS_CSV_URL``) y añade a los JSON del repositorio lo que aún no
esté, con el mismo formato que usa el chat:

* ``sensaciones`` → ``sensaciones_registro.json`` (vía ``sensations.record``; etiquetas validadas). V9.69: también el dolor
  durante el entreno (``dolor_entreno``).
* ``peso`` → ``peso_registro.json``.
* ``descanso`` → ``descansos_registro.json`` (un descanso por día; si el día ya está, no se duplica).
* ``sueno`` (V9.30) → ``manual_sleep_overrides.json``: sueño que Garmin Connect no detecta y el reloj sí (foto del reloj
  leída en el chat). Nunca sustituye una corrección hecha en el repositorio; sí una anterior de esta pestaña.
* ``test`` (V9.30) → ``tests_registro.json`` (vía ``coaching.record_test``).
* ``clasificacion`` (V9.35) → ``clasificacion_movimientos.json``: cómo cuenta el atleta un movimiento en el equilibrio
  (grupos de ``weekly_checks.VALID_GROUPS``; lista vacía = no cuenta). La última respuesta de un movimiento manda.

Cada entrada lleva ``registro_id`` y ``source: "chat (pestaña Registros)"``; una fila ya importada no se vuelve a importar.
No borra nada, ignora filas mal formadas o con fecha futura y nunca hace fallar la cadena: imprime un resumen JSON.
Los entrenamientos no pasan por aquí: van directamente a la pestaña RPE, que la cadena ya lee.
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

from . import coaching, sensations, weekly_checks

TZ = ZoneInfo("Europe/Madrid")
SOURCE = "chat (pestaña Registros)"  # hasta el 22/12/2026, «página de registro»
HEADER = ["ID registro", "Fecha", "Hora", "Tipo", "Datos JSON", "Registrado"]
PESO_FILE, DESCANSO_FILE = "peso_registro.json", "descansos_registro.json"
SLEEP_FILE = "manual_sleep_overrides.json"
SLEEP_LIMITS = {"sleep_hours": (0.5, 16), "sleep_score": (0, 100), "deep_minutes": (0, 900), "rem_minutes": (0, 900),
                "light_minutes": (0, 900), "awake_minutes": (0, 600), "hrv_ms": (10, 250)}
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


def _load_sleep(path: Path) -> dict | None:
    """``manual_sleep_overrides.json`` tiene ``days`` (no ``entries``). None si existe pero no se puede leer."""
    if not path.exists():
        return {"_comentario": "Correcciones manuales por fecha de despertar; se aplican sobre lo que devuelva "
                               "Garmin Connect en cada Sync.", "days": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("days", {}), dict):
        return None
    data.setdefault("days", {})
    return data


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


def sleep_override(day: str, datos: dict, rid: str) -> dict:
    """Corrección de sueño con el mismo formato que las del chat. Lanza ValueError si algo está fuera de rango."""
    keys = {"horas": "sleep_hours", "puntuacion": "sleep_score", "profundo": "deep_minutes", "rem": "rem_minutes",
            "ligero": "light_minutes", "despierto": "awake_minutes", "vfc": "hrv_ms"}
    fix: dict = {}
    for src, dst in keys.items():
        v = _num(datos.get(src))
        if v is None:
            continue
        lo, hi = SLEEP_LIMITS[dst]
        if not lo <= v <= hi:
            raise ValueError(f"{src} fuera de rango")
        fix[dst] = round(v, 2) if dst == "sleep_hours" else round(v, 1)
    ini, fin = str(datos.get("inicio") or "")[:5], str(datos.get("fin") or "")[:5]
    if ini and fin:
        try:
            end = datetime.fromisoformat(f"{day}T{fin}").replace(tzinfo=TZ)
            start = datetime.fromisoformat(f"{day}T{ini}").replace(tzinfo=TZ)
        except ValueError as exc:
            raise ValueError("hora de inicio o fin no válida") from exc
        if start >= end:
            start -= timedelta(days=1)  # empezó la noche anterior
        fix["sleep_start_local"], fix["sleep_end_local"] = start.isoformat(), end.isoformat()
        fix["window_confirmed"] = True
        if "sleep_hours" not in fix:
            mins = (end - start).total_seconds() / 60 - (fix.get("awake_minutes") or 0)
            fix["sleep_hours"] = round(mins / 60, 2)
    if "sleep_hours" not in fix:
        raise ValueError("faltan las horas de sueño o la ventana inicio–fin")
    if datos.get("contexto") in ("day_sleep", "night_sleep"):
        fix["sleep_context"] = datos["contexto"]
    note = str(datos.get("note") or "").strip()[:300]
    fix["reason"] = "Desde la pestaña Registros (foto del reloj)" + (f": {note}" if note else ".")
    fix["registro_id"] = rid
    return fix


def importar(root: str | Path, rows: list[dict], today: str | None = None) -> dict:
    root = Path(root)
    today = today or datetime.now(TZ).date().isoformat()
    sens_ids = {str(e.get("registro_id")) for e in sensations.load(root) if e.get("registro_id")}
    peso = _load(root / PESO_FILE, "Registro de peso corporal.")
    desc = _load(root / DESCANSO_FILE, "Días de descanso confirmados por el atleta.")
    peso_ids, desc_ids = _ids(peso), _ids(desc)
    desc_days = {e.get("date") for e in desc["entries"] if isinstance(e, dict)}
    sleep = _load_sleep(root / SLEEP_FILE)
    if sleep is None:  # archivo ilegible: no se toca (nunca se reescribe perdiendo las correcciones del chat)
        sleep, sleep_locked = {"days": {}}, True
    else:
        sleep_locked = False
    sleep_days = sleep["days"]
    sleep_ids = {str(v.get("registro_id")) for v in sleep_days.values() if isinstance(v, dict) and v.get("registro_id")}
    tests_ids = {str(e.get("registro_id")) for e in coaching.load_tests(root) if isinstance(e, dict) and e.get("registro_id")}
    out = {"sensaciones": 0, "peso": 0, "descanso": 0, "sueno": 0, "test": 0, "ya_importados": 0, "futuros": 0,
           "ignorados": []}
    changed_sleep = False
    cls_path = root / weekly_checks.CLASS_FILE
    try:
        cls = json.loads(cls_path.read_text(encoding="utf-8")) if cls_path.exists() else {}
    except (OSError, ValueError):
        cls = None  # ilegible: no se toca
    if cls is not None and not isinstance(cls.get("movimientos"), dict):
        cls = {"_comentario": "Cómo cuenta el atleta cada movimiento en el equilibrio tirón/empuje (V9.35). "
                              "Lista vacía = no cuenta.", "movimientos": {}}
    cls_ids = {str(v.get("registro_id")) for v in (cls or {}).get("movimientos", {}).values() if isinstance(v, dict)}
    out["clasificacion"] = 0
    changed_cls = False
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
                                  moment=moment, source=SOURCE, extra=extra, pain=datos.get(sensations.PAIN))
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
        elif tipo == "sueno":
            if sleep_locked:
                out["ignorados"].append({"id": rid[:40], "motivo": "manual_sleep_overrides.json ilegible"})
                continue
            if rid in sleep_ids:
                out["ya_importados"] += 1
                continue
            prev = sleep_days.get(day)
            if isinstance(prev, dict) and not prev.get("registro_id"):
                out["ignorados"].append({"id": rid[:40], "motivo": "ya hay una corrección de ese día en el repositorio"})
                continue
            try:
                sleep_days[day] = sleep_override(day, datos, rid)
            except ValueError as exc:
                out["ignorados"].append({"id": rid[:40], "motivo": str(exc)[:120]})
                continue
            sleep_ids.add(rid)
            changed_sleep = True
            out["sueno"] += 1
        elif tipo == "test":
            if rid in tests_ids:
                out["ya_importados"] += 1
                continue
            try:
                coaching.record_test(root, day, str(datos.get("test") or ""), _num(datos.get("value")),
                                     note=note, scaled=str(datos.get("scaled") or "").strip()[:80] or None,
                                     extra={"registro_id": rid, "source": SOURCE})
            except (ValueError, TypeError) as exc:
                out["ignorados"].append({"id": rid[:40], "motivo": str(exc)[:120]})
                continue
            tests_ids.add(rid)
            out["test"] += 1
        elif tipo == "clasificacion":
            if rid in cls_ids:
                out["ya_importados"] += 1
                continue
            mov = str(datos.get("movimiento") or "").strip()[:80]
            grupos = datos.get("grupos")
            if cls is None or not mov or not isinstance(grupos, list) or any(g not in weekly_checks.VALID_GROUPS for g in grupos):
                out["ignorados"].append({"id": rid[:40], "motivo": "clasificación no válida"})
                continue
            cls["movimientos"][weekly_checks.class_key(mov)] = {"nombre": mov, "grupos": list(dict.fromkeys(grupos)),
                                                                 "registrado": extra.get("registered", today), "registro_id": rid}
            cls_ids.add(rid)
            changed_cls = True
            out["clasificacion"] += 1
        else:
            out["ignorados"].append({"id": rid[:40], "motivo": f"tipo desconocido: {tipo[:20]}"})
    if changed_cls:
        cls["movimientos"] = dict(sorted(cls["movimientos"].items()))
        cls_path.write_text(json.dumps(cls, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if changed_sleep:
        sleep["days"] = dict(sorted(sleep_days.items()))
        (root / SLEEP_FILE).write_text(json.dumps(sleep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
