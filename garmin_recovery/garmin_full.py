"""V9.19: descarga ampliada de Garmin Connect y récords personales.

Saca todo lo útil de la API que el resto del Sync no usaba (SpO2, respiración, FC en
reposo, resumen diario, readiness completo, VO2max, hidratación, composición corporal,
tensión, tendencias semanales, zonas, dispositivo, insignias y récords personales).

- Cada llamada es opcional: si una falla, se apunta en ``fetch_errors`` y se sigue.
- El módulo nunca rompe la cadena: ``main()`` devuelve 0 aunque Garmin falle.
- El repo es público, así que se quitan datos personales (nombre, correo, fecha de
  nacimiento, ubicación, números de serie...) y las series intradía largas.

Escribe ``garmin_full.json`` (todo) y ``garmin_records.json`` (máximos y récords).
"""

import base64
import os
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery.garmin_metrics import call_optional, load_json, save_json

TZ = ZoneInfo("Europe/Madrid")

FULL_PATH = Path("garmin_full.json")
RECORDS_PATH = Path("garmin_records.json")

KEEP_DAYS = 120          # días de datos diarios que se conservan
BACKFILL_DAYS = 7        # la primera vez rellena una semana
MAX_LIST = 40            # listas más largas = series intradía -> se resumen
MAX_DEPTH = 6

# Claves con datos personales que no deben acabar en un repo público.
PII_WORDS = (
    "email", "fullname", "full_name", "firstname", "lastname", "displayname",
    "username", "birth", "address", "location", "latitude", "longitude", "lat", "lon",
    "serial", "unitid", "deviceid", "userprofileid", "profileid", "ownerid", "userid",
    "profileimage", "imageurl", "phone", "gcj02", "ipaddress", "token", "password",
    "uuid", "macaddress",
)

# typeId de get_personal_record -> nombre legible (los no listados se guardan con su id).
PR_TYPES = {
    1: ("Carrera 1 km", "time"),
    2: ("Carrera 1 milla", "time"),
    3: ("Carrera 5 km", "time"),
    4: ("Carrera 10 km", "time"),
    5: ("Media maratón", "time"),
    6: ("Maratón", "time"),
    7: ("Carrera más larga", "distance"),
    8: ("Bici más larga", "distance"),
    9: ("Mayor desnivel en bici", "elevation"),
    10: ("Mejor potencia media 20 min", "power"),
    11: ("Bici 40 km", "time"),
    12: ("Más pasos en un día", "count"),
    13: ("Más pasos en una semana", "count"),
    14: ("Más pasos en un mes", "count"),
    15: ("Racha más larga de objetivo de pasos", "count"),
    16: ("Racha actual de objetivo de pasos", "count"),
    17: ("Natación más larga", "distance"),
    18: ("Natación 100 m", "time"),
    19: ("Natación 400 m", "time"),
    20: ("Natación 750 m", "time"),
    21: ("Natación 1000 m", "time"),
    22: ("Natación 1500 m", "time"),
}


def is_pii(key):
    k = str(key).lower().replace("_", "")
    if k in ("lat", "lon"):
        return True
    return any(w.replace("_", "") in k for w in PII_WORDS if len(w) > 3)


def compact(value, depth=0):
    """Quita datos personales y series intradía; conserva escalares y listas cortas."""
    if depth > MAX_DEPTH:
        return None
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if is_pii(k):
                continue
            c = compact(v, depth + 1)
            if c not in (None, {}, []):
                out[k] = c
        return out
    if isinstance(value, list):
        if len(value) > MAX_LIST:
            nums = [x for x in value if isinstance(x, (int, float)) and not isinstance(x, bool)]
            return {"series_omitted": True, "points": len(value),
                    **({"min": min(nums), "max": max(nums)} if nums else {})}
        return [c for c in (compact(v, depth + 1) for v in value) if c not in (None, {}, [])]
    if isinstance(value, bool) or value is None or isinstance(value, (int, float, str)):
        return value
    return str(value)


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def fmt_seconds(s):
    s = _num(s)
    if s is None:
        return None
    s = int(round(s))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def summarize_personal_records(raw):
    """Convierte la lista de récords de Garmin en filas legibles."""
    if not isinstance(raw, list):
        return []
    rows = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        type_id = item.get("typeId")
        name, kind = PR_TYPES.get(type_id, (f"Récord tipo {type_id}", "value"))
        value = _num(item.get("value"))
        row = {
            "type_id": type_id,
            "name": name,
            "kind": kind,
            "value": value,
            "activity_type": item.get("activityType"),
            "activity_id": item.get("activityId"),
            "activity_name": item.get("activityName"),
            "date": (str(item.get("actStartDateTimeInGMTFormatted")
                         or item.get("prStartTimeGmtFormatted") or "")[:10] or None),
        }
        if kind == "time":
            row["display"] = fmt_seconds(value)
        elif kind == "distance" and value is not None:
            row["display"] = f"{value / 1000:.2f} km"
        elif kind == "elevation" and value is not None:
            row["display"] = f"{value:.0f} m"
        elif kind == "power" and value is not None:
            row["display"] = f"{value:.0f} W"
        elif value is not None:
            row["display"] = f"{value:.0f}"
        rows.append(row)
    rows.sort(key=lambda r: (r["type_id"] if isinstance(r["type_id"], int) else 999))
    return rows


def _walk_numbers(obj, keys, found, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}" if path else k
            if str(k).lower() in keys and _num(v) is not None:
                found.append((p, v))
            _walk_numbers(v, keys, found, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _walk_numbers(v, keys, found, f"{path}[{i}]")


def best_vo2max(max_metrics_range):
    """Mejor VO2max (correr/bici) y el último, a partir de get_max_metrics_range."""
    out = {}
    items = max_metrics_range if isinstance(max_metrics_range, list) else [max_metrics_range]
    for sport, key in (("running", "generic"), ("cycling", "cycling")):
        series = []
        for it in items:
            if not isinstance(it, dict):
                continue
            block = it.get(key) or {}
            v = _num(block.get("vo2MaxPreciseValue")) or _num(block.get("vo2MaxValue"))
            d = block.get("calendarDate")
            if v is not None:
                series.append((str(d or ""), v))
        if series:
            series.sort()
            best = max(series, key=lambda x: x[1])
            out[sport] = {"best": best[1], "best_date": best[0] or None,
                          "latest": series[-1][1], "latest_date": series[-1][0] or None}
    return out


def daily_maxima(days):
    """Máximos y mínimos útiles sobre los días guardados (FC reposo más baja, más pasos...)."""
    picks = {
        "min_resting_hr": ("user_summary", "restingHeartRate", min),
        "max_hr_day": ("user_summary", "maxHeartRate", max),
        "max_steps_day": ("user_summary", "totalSteps", max),
        "max_active_kcal_day": ("user_summary", "activeKilocalories", max),
        "max_floors_day": ("user_summary", "floorsAscended", max),
        "max_intensity_vigorous_min": ("user_summary", "vigorousIntensityMinutes", max),
        "min_spo2": ("spo2", "lowestSpO2", min),
        "max_avg_spo2": ("spo2", "averageSpO2", max),
        "max_body_battery": ("user_summary", "bodyBatteryHighestValue", max),
        "max_training_readiness": ("training_readiness", "score", max),
    }
    out = {}
    for label, (section, key, fn) in picks.items():
        vals = []
        for day, row in (days or {}).items():
            block = (row or {}).get(section)
            if isinstance(block, list):  # training_readiness llega como lista de lecturas
                for b in block:
                    if isinstance(b, dict) and _num(b.get(key)) is not None:
                        vals.append((b[key], day))
            elif isinstance(block, dict) and _num(block.get(key)) is not None:
                vals.append((block[key], day))
        if vals:
            v, d = fn(vals, key=lambda x: x[0])
            out[label] = {"value": v, "date": d}
    return out


def build_records(full, now):
    profile = full.get("profile") or {}
    ranges = full.get("ranges") or {}
    max_hr = []
    _walk_numbers(profile.get("heart_rate_zones"), {"maxheartrateused", "maxhr"}, max_hr)
    lthr = []
    _walk_numbers(profile.get("heart_rate_zones"), {"lactatethresholdheartrateused"}, lthr)
    return {
        "generated_at": now.isoformat(),
        "timezone": "Europe/Madrid",
        "personal_records": summarize_personal_records(profile.get("personal_records_raw")),
        "vo2max": best_vo2max(ranges.get("max_metrics_365d")),
        "max_hr_configured": max((v for _, v in max_hr), default=None),
        "lactate_threshold_hr": max((v for _, v in lthr), default=None),
        "daily_maxima": daily_maxima(full.get("days")),
        "note": "Récords de Garmin Connect. Los máximos de halterofilia y WOD salen de la hoja RPE, no de Garmin.",
    }


def fetch_day(api, day_str, errors):
    calls = {
        "user_summary": lambda: api.get_user_summary(day_str),
        "spo2": lambda: api.get_spo2_data(day_str),
        "respiration": lambda: api.get_respiration_data(day_str),
        "resting_hr": lambda: api.get_rhr_day(day_str),
        "training_readiness": lambda: api.get_training_readiness(day_str),
        "max_metrics": lambda: api.get_max_metrics(day_str),
        "hydration": lambda: api.get_hydration_data(day_str),
        "floors": lambda: api.get_floors(day_str),
    }
    row = {}
    for label, fn in calls.items():
        raw = call_optional(f"{day_str}:{label}", fn, errors)
        if raw not in (None, {}, []):
            row[label] = compact(raw)
    return row


def fetch_ranges(api, today, errors):
    t = today.isoformat()
    d = lambda n: (today - timedelta(days=n)).isoformat()  # noqa: E731
    calls = {
        "body_composition_90d": lambda: api.get_body_composition(d(90), t),
        "weigh_ins_90d": lambda: api.get_weigh_ins(d(90), t),
        "blood_pressure_90d": lambda: api.get_blood_pressure(d(90), t),
        "max_metrics_365d": lambda: api.get_max_metrics_range(d(365), t),
        "weekly_stress_26w": lambda: api.get_weekly_stress(t, 26),
        "weekly_steps_26w": lambda: api.get_weekly_steps(t, 26),
        "weekly_intensity_minutes_26w": lambda: api.get_weekly_intensity_minutes(d(182), t),
        "running_tolerance_26w": lambda: api.get_running_tolerance(d(182), t),
        "progress_distance_365d": lambda: api.get_progress_summary_between_dates(d(365), t, "distance"),
        "progress_duration_365d": lambda: api.get_progress_summary_between_dates(d(365), t, "duration"),
    }
    out = {}
    for label, fn in calls.items():
        raw = call_optional(label, fn, errors)
        if raw not in (None, {}, []):
            # max_metrics se guarda entero (sin recortar la lista) para poder sacar el mejor VO2max
            out[label] = compact(raw) if label != "max_metrics_365d" else _strip_pii(raw)
    return out


def _strip_pii(value):
    if isinstance(value, dict):
        return {k: _strip_pii(v) for k, v in value.items() if not is_pii(k)}
    if isinstance(value, list):
        return [_strip_pii(v) for v in value]
    return value


def fetch_profile(api, errors):
    calls = {
        "personal_records_raw": api.get_personal_record,
        "heart_rate_zones": api.get_heart_rate_zones,
        "power_zones": api.get_power_zones,
        "user_settings": api.get_userprofile_settings,
        "primary_device": api.get_primary_training_device,
        "earned_badges": api.get_earned_badges,
        "goals": api.get_goals,
    }
    out = {}
    for label, fn in calls.items():
        raw = call_optional(label, fn, errors)
        if raw in (None, {}, []):
            continue
        if label == "personal_records_raw":
            out[label] = _strip_pii(raw)
        elif label == "earned_badges" and isinstance(raw, list):
            out["badges"] = {
                "count": len(raw),
                "recent": [compact({k: b.get(k) for k in ("badgeName", "badgeEarnedDate", "badgePoints")})
                           for b in sorted((x for x in raw if isinstance(x, dict)),
                                           key=lambda b: str(b.get("badgeEarnedDate") or ""), reverse=True)[:15]],
            }
        else:
            out[label] = compact(raw)
    return out


def run(api, now, full=None):
    """Hace todas las llamadas con ``api`` ya autenticado y devuelve (full, records)."""
    today = now.date()
    full = full if isinstance(full, dict) else {}
    days = full.get("days") if isinstance(full.get("days"), dict) else {}
    errors = {}

    n = 2 if days else BACKFILL_DAYS
    for i in range(n - 1, -1, -1):
        ds = (today - timedelta(days=i)).isoformat()
        row = fetch_day(api, ds, errors)
        if row:
            days[ds] = {**row, "fetched_at": now.isoformat()}

    cutoff = (today - timedelta(days=KEEP_DAYS)).isoformat()
    days = {k: v for k, v in sorted(days.items()) if k >= cutoff}

    # V9.53: rangos y perfil cambian poco: una vez al día (el Sync corre varias veces) para no acercarse al límite de Garmin
    fresh = str(full.get("ranges_date") or "") == today.isoformat() and full.get("ranges")
    ranges = full.get("ranges") if fresh else (fetch_ranges(api, today, errors) or full.get("ranges") or {})
    profile = full.get("profile") if fresh else (fetch_profile(api, errors) or full.get("profile") or {})
    full = {
        "generated_at": now.isoformat(),
        "timezone": "Europe/Madrid",
        "days": days,
        "ranges": ranges,
        "profile": profile,
        "ranges_date": today.isoformat() if not fresh and ranges else full.get("ranges_date"),
        "fetch_errors": errors,
    }
    full["availability"] = {
        "days": len(days),
        "ranges": sorted(full["ranges"].keys()),
        "profile": sorted(full["profile"].keys()),
        "errors": len(errors),
    }
    return full, build_records(full, now)


def main():
    now = datetime.now(TZ)
    try:
        token_b64 = os.environ.get("GARMIN_TOKENS_B64", "").strip()
        if not token_b64:
            raise RuntimeError("GARMIN_TOKENS_B64 no está disponible")
        token_dir = Path.home() / ".garminconnect"
        token_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        token_file = token_dir / "garmin_tokens.json"
        if not token_file.exists():  # conserva el token ya renovado en este job
            token_file.write_bytes(base64.b64decode(token_b64))
        token_file.chmod(0o600)

        from garminconnect import Garmin

        api = Garmin()
        api.login(str(token_dir))
        full, records = run(api, now, load_json(FULL_PATH, {}))
        save_json(FULL_PATH, full, compact=True)
        save_json(RECORDS_PATH, records)
        print(f"garmin_full: {full['availability']}")
        print(f"garmin_records: {len(records['personal_records'])} récords")
    except Exception as exc:  # noqa: BLE001 — opcional: nunca para la cadena del Sync
        print(f"garmin_full: no se pudo actualizar ({type(exc).__name__}: {exc})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
