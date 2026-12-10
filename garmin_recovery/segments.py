"""Tramos dentro de una misma actividad de Garmin (V8.10).

Cuando el reloj graba dos partes en una sola actividad (p. ej. técnica y después un WOD), cada parte va en
su propia fila de la hoja con el mismo ID y, en el Detalle JSON, ``"segment": {"start_s": 2420, "end_s": 2656}``
(segundos desde el inicio de la actividad de Garmin). Así:

* el sRPE se calcula solo con los tramos que tienen RPE (RPE × minutos del tramo), no con toda la grabación;
* la tarjeta del metcon muestra los minutos y la FC de su tramo;
* el ID repetido no se avisa como duplicado, porque es intencionado.

V9.9: si Garmin no grabó la sesión entera (p. ej. el reloj se puso en marcha al acabar el WOD), la fila declara la
duración real en el Detalle JSON: ``"recording": {"complete": false, "actual_seconds": 705}``. Entonces el sRPE usa
esa duración (RPE × minutos reales) en lugar de los minutos grabados. Solo para una actividad con una sola fila.

V9.11: con ``"recorded_part": "after"`` (el reloj se puso en marcha al acabar) o ``"before"`` (se paró antes de
acabar), la ventana real del WOD se deduce del inicio de la actividad y su FC se busca en la FC de todo el día
de Garmin (``garmin_hr_timeline.json``), que el reloj registra aunque no haya actividad.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")


def _num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str) and v.strip():
        try:
            return float(v.strip().replace(",", "."))
        except ValueError:
            return None
    return None


def _detail(d):
    if isinstance(d, str) and d.strip():
        try:
            d = json.loads(d)
        except ValueError:
            return {}
    return d if isinstance(d, dict) else {}


def segment(detail) -> tuple[float, float] | None:
    """(inicio, fin) en segundos si el detalle declara un tramo válido."""
    seg = _detail(detail).get("segment")
    if not isinstance(seg, dict):
        return None
    a, b = _num(seg.get("start_s")), _num(seg.get("end_s"))
    if a is None or b is None or a < 0 or b <= a:
        return None
    return a, b


def declared_seconds(detail) -> float | None:
    """V9.9: duración real (s) de una sesión que Garmin no grabó entera, si el detalle la declara."""
    rec = _detail(detail).get("recording")
    if not isinstance(rec, dict) or rec.get("complete") is not False:
        return None
    s = _num(rec.get("actual_seconds"))
    return s if s is not None and 0 < s <= 86400 else None


def unrecorded_window(detail, start_local) -> tuple[datetime, datetime] | None:
    """V9.11: (inicio, fin) del WOD no grabado, a partir del inicio de la actividad de Garmin."""
    secs = declared_seconds(detail)
    part = (_detail(detail).get("recording") or {}).get("recorded_part")
    try:
        t = datetime.fromisoformat(str(start_local))
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=TZ)
    if not secs or part not in ("after", "before"):
        return None
    span = timedelta(seconds=secs)
    return (t - span, t) if part == "after" else (t, t + span)


def hr_from_timeline(days: dict | None, start: datetime, end: datetime) -> dict | None:
    """V9.11: FC media y máxima de la FC de todo el día entre ``start`` y ``end`` (mínimo 3 muestras)."""
    lo, hi = start.timestamp() * 1000, end.timestamp() * 1000
    vals = []
    for d in {start.astimezone(TZ).date().isoformat(), end.astimezone(TZ).date().isoformat()}:
        for p in ((days or {}).get(d) or {}).get("samples") or []:
            if isinstance(p, (list, tuple)) and len(p) >= 2 and isinstance(p[0], (int, float)) \
                    and isinstance(p[1], (int, float)) and lo <= p[0] <= hi:
                vals.append(p[1])
    if len(vals) < 3:
        return None
    return {"average": round(sum(vals) / len(vals)), "max": max(vals), "samples": len(vals), "source": "all_day"}


def scored_seconds(blocks) -> float | None:
    """Segundos con RPE cuando la actividad está dividida en tramos.

    ``blocks``: pares (rpe, detalle). Devuelve ``None`` (usar la duración grabada) si no hay tramos o si
    algún bloque con RPE no declara el suyo.
    """
    blocks = [(_num(r), _detail(d)) for r, d in blocks or []]
    if not any(segment(d) for _, d in blocks):
        return None
    scored = [(r, segment(d)) for r, d in blocks if r is not None]
    if not scored or any(s is None for _, s in scored):
        return None
    return sum(b - a for _, (a, b) in scored)


def scored_seconds_from_rows(rows, activity_id) -> float | None:
    """Igual que ``scored_seconds`` a partir de las filas A–H de la hoja (``source_rows_AH``)."""
    aid = str(activity_id)
    blocks = [(r.get("RPE"), r.get("Detalle JSON")) for r in rows or []
              if isinstance(r, dict) and str(r.get("ID actividad") or "").strip() == aid]
    return scored_seconds(blocks)


def declared_seconds_from_rows(rows, activity_id) -> float | None:
    """V9.9: duración real declarada cuando la actividad tiene una sola fila, con RPE, y Garmin no la grabó entera."""
    aid = str(activity_id)
    mine = [r for r in rows or [] if isinstance(r, dict) and str(r.get("ID actividad") or "").strip() == aid]
    if len(mine) != 1 or _num(mine[0].get("RPE")) is None:
        return None
    return declared_seconds(mine[0].get("Detalle JSON"))


def srpe_seconds_from_rows(rows, activity_id, split: set[str] | None = None) -> float | None:
    """Segundos que cuentan para el sRPE si no son los grabados: tramos con RPE (V8.10) o duración real (V9.9)."""
    aid = str(activity_id)
    if aid in (split if split is not None else split_ids(rows)):
        return scored_seconds_from_rows(rows, aid)
    return declared_seconds_from_rows(rows, aid)


def split_ids(rows) -> set[str]:
    """IDs con varias filas en la hoja y todas con tramo declarado: duplicado intencionado."""
    by: dict[str, list] = {}
    for r in rows or []:
        if isinstance(r, dict) and str(r.get("ID actividad") or "").strip():
            by.setdefault(str(r["ID actividad"]).strip(), []).append(r)
    def ok(r):  # V8.11: un hito o una parte fuera de la grabación («outside_segments») no necesita tramo
        d = _detail(r.get("Detalle JSON"))
        return segment(d) or (d.get("outside_segments") is True and _num(r.get("RPE")) is None)
    return {k for k, v in by.items() if len(v) > 1 and all(ok(r) for r in v)
            and any(segment(r.get("Detalle JSON")) for r in v)}


def hr_in(curve: dict | None, start: float, end: float) -> dict | None:
    """FC media y máxima del tramo a partir de la curva de Intervals ([[segundo, lpm], …]).

    El tramo se dicta con el cronómetro de Garmin (sin pausas) y la curva va en tiempo total: los huecos de la
    curva (pausas) se descuentan para que los dos relojes coincidan.
    """
    pts = (curve or {}).get("points") if isinstance(curve, dict) else None
    pts = [p for p in pts or [] if isinstance(p, (list, tuple)) and len(p) >= 2
           and isinstance(p[0], (int, float)) and isinstance(p[1], (int, float))]
    if not pts:
        return None
    step = _num((curve or {}).get("step_s")) or 10
    vals, moving, prev = [], pts[0][0], pts[0][0]
    for t, hr in ((p[0], p[1]) for p in pts):
        dt = t - prev
        moving += dt if dt <= step * 1.5 else step  # hueco = pausa: el cronómetro solo avanza un paso
        prev = t
        if start <= moving <= end:
            vals.append(hr)
    if len(vals) < 3:
        return None
    return {"average": sum(vals) / len(vals), "max": max(vals)}


def mmss(seconds) -> str:
    s = int(round(seconds))
    return f"{s // 60}:{s % 60:02d}"
