"""V9.7: seguimiento de molestias por zona. Puro, sin red.

Lee las zonas que el atleta marca en la encuesta («Rodilla derecha», «Hombro»…) cuando dice tener molestias, las
agrupa por articulación y las sigue en el tiempo. Lo cruza con las sesiones de los dos días anteriores que llevan
movimientos que cargan esa zona. Solo describe coincidencias: no prueba que una sesión cause la molestia.

V9.69: añade el dolor **durante** el entreno (``sensations.PAIN``) y, mientras siga abierto, qué adaptar de lo que traiga la
pizarra (``open_pain``). El atleta no elige la sesión: la programa el box y la conoce ese mismo día.
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import date as _date, timedelta
from pathlib import Path

from . import sensations as sn

PERSISTENT_DAYS = 3  # días con molestia en la misma zona, en 7, para avisar de que se repite
LOOKBACK_DAYS = 2  # sesiones previas que se miran antes de cada día con molestia
LEVELS = dict((k, labels) for k, _, labels in sn.ITEMS)["molestias"]

# Movimientos que cargan cada articulación (orientativo). Claves = primera palabra de la zona, sin tildes.
LOADS = {
    "rodilla": r"squat|sentadilla|snatch|clean|lunge|zancada|box|jump|salto|wall ?ball|thruster|pistol|split|bulgara|prensa"
               r"|cuadriceps|step|carrera|run|burpee|double ?under|comba",
    "hombro": r"press|jerk|snatch|hspu|handstand|push|pull|dominad|chin|muscle|toes|ring|dip|banca|bench|wall ?walk|overhead"
              r"|thruster|jalon|apertura",
    "espalda": r"deadlift|peso muerto|clean|snatch|swing|row\b|remo|good ?morning|squat|sentadilla|devil",
    "muneca": r"front squat|clean|snatch|hspu|handstand|push-?up|wall ?walk|burpee|dip|press|devil",
    "codo": r"pull|chin|dominad|curl|press|muscle|dip|triceps|jalon",
    "antebrazo": r"pull-?up|chest[- ]to[- ]bar|c2b|chin|dominad|muscle|toes|ring row|snatch|clean|deadlift|peso muerto|swing"
                 r"|kettlebell|devil|farmer|rope|cuerda|curl de biceps|curl biceps|jalon|remo|dumbbell|\bdb\b",
    "trapecio": r"clean|snatch|deadlift|peso muerto|high pull|farmer|jerk|press|pull|remo|swing",
    "tobillo": r"jump|salto|carrera|run|double ?under|comba|box|squat|sentadilla|snatch|clean",
    "cadera": r"squat|sentadilla|deadlift|peso muerto|lunge|zancada|snatch|clean|swing|hip|carrera|run|v-?sit|sit-?up|toes",
}


LOADS["cuello"] = LOADS["trapecio"]


def _loads(joint: str) -> str | None:
    """Movimientos que cargan una zona. V9.69: «espalda baja» usa los de «espalda» (antes no encontraba ninguno)."""
    return LOADS.get(joint) or LOADS.get(str(joint or "").split(" ")[0])


def norm(text) -> str:
    s = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def joint_of(zone) -> str:
    """Articulación de una zona: «Rodilla derecha» → «rodilla»; «Espalda baja» → «espalda»."""
    words = norm(zone).replace(",", " ").split()
    return JOINT_ALIASES.get(words[0], words[0]) if words else ""


JOINT_ALIASES = {"trapecios": "trapecio", "antebrazos": "antebrazo", "rodillas": "rodilla", "hombros": "hombro", "codos": "codo",
                 "munecas": "muneca", "tobillos": "tobillo", "cervicales": "cuello", "lumbar": "espalda", "lumbares": "espalda"}


def _group(zone) -> tuple[str, str, str | None]:
    """(clave, nombre sin lado, lado) — V9.8: «Espalda baja» y «Espalda alta» son zonas distintas."""
    z = sn.normalize_zone(zone)
    side = sn.side_of(z)
    for m in sn.MIDLINE:
        if norm(z) == norm(m):
            return norm(m), m, None
    j = joint_of(z)
    base = next((x for x in sn.JOINTS if norm(x) == j), z.replace(",", " ").split()[0] if z.replace(",", " ").split() else z)
    return j, base, side


def pain_by_day(entries: list[dict], today: str) -> dict[str, list[dict]]:
    """V9.69: dolor durante el entreno de cada día en que se preguntó (lista vacía = no dolió nada).

    Si se registran dos entrenos el mismo día, se juntan: de cada zona queda el nivel más alto."""
    out: dict[str, dict[str, dict]] = {}
    for e in sorted(entries, key=lambda x: (str(x.get("date")), str(x.get("time") or ""))):
        items, d = sn.pain_of(e), str(e.get("date") or "")[:10]
        try:
            _date.fromisoformat(d)
        except ValueError:
            continue
        if items is None or d > today:
            continue
        day = out.setdefault(d, {})
        for x in items:
            k = norm(x["zona"])
            if k not in day or x["level"] > day[k]["level"]:
                day[k] = x
    return {d: list(v.values()) for d, v in sorted(out.items())}


def zone_history(entries: list[dict], today: str, days: int = 28) -> list[dict]:
    """Por articulación: días con molestia en 7 y en 28 días, último día, nivel máximo y fechas (28 días).

    V9.69: cuentan las molestias de la encuesta y el dolor durante el entreno (``trained``: esos días, con el movimiento)."""
    t = _date.fromisoformat(today)
    since28, since7 = (t - timedelta(days=days - 1)).isoformat(), (t - timedelta(days=6)).isoformat()
    by: dict[str, dict] = {}

    def add(d: str, zone: str, lv: int) -> dict | None:
        j, base, side = _group(zone)
        if not j:
            return None
        g = by.setdefault(j, {"joint": j, "base": base, "dates": set(), "max_level": 0, "last": d, "sides": {}, "trained": []})
        g["dates"].add(d)
        g["max_level"] = max(g["max_level"], lv)
        g["last"] = max(g["last"], d)
        g["sides"].setdefault(side, set()).add(d)
        return g

    for d, e in sn.by_date(entries, today).items():
        lv = sn.level(e, "molestias")
        if not lv or d < since28 or d > today:
            continue
        for z in sn.zones_of(e):
            add(d, z, lv)
    for d, items in pain_by_day(entries, today).items():
        for x in items if d >= since28 else []:
            g = add(d, x["zona"], x["level"])
            if g:
                g["trained"].append({"date": d, "label": x["label"].lower(), "move": x.get("movimiento")})
    out = []
    for g in by.values():
        ds = sorted(g["dates"])
        known = sorted(s for s in g["sides"] if s)
        label = g["base"] if not known else (f'{g["base"]} {sn.normalize_zone(g["base"] + " " + known[0]).split(" ", 1)[1]}'
                                             if len(known) == 1 and known[0] != "ambos lados" else f'{g["base"]} (ambos lados)')
        unsided = len(g["sides"].get(None, set()) - set().union(*(g["sides"][s] for s in known))) if known and g["base"] in sn.JOINTS else 0
        out.append({"joint": g["joint"], "label": label, "dates": ds, "days_28": len(ds), "sides": known, "unsided_days": unsided,
                    "days_7": sum(1 for d in ds if d >= since7), "last": g["last"], "max_level": g["max_level"],
                    "max_label": LEVELS[g["max_level"]], "trained": sorted(g["trained"], key=lambda x: x["date"], reverse=True)})
    out.sort(key=lambda g: (-g["days_7"], -g["days_28"], g["joint"]))
    return out


def _session_text(s: dict) -> str:
    parts = [s.get("label"), s.get("name")]
    for b in s.get("blocks") or []:
        if isinstance(b, dict):
            parts.append(b.get("activity"))
            det = b.get("detail_json") if isinstance(b.get("detail_json"), dict) else {}
            for k in ("exercises", "prescribed_round", "performed_round", "skills", "complex"):
                for x in det.get(k) or []:
                    if isinstance(x, dict):
                        parts.append(x.get("name"))
                        for y in x.get("exercises") or []:
                            if isinstance(y, dict):
                                parts.append(y.get("name"))
            parts.append(det.get("exercise"))
    return norm(" · ".join(str(p) for p in parts if p))


def loading_sessions(joint: str, dates: list[str], sessions: list[dict]) -> list[dict]:
    """Sesiones de los 2 días previos (y el mismo día) a cada molestia con movimientos que cargan esa zona."""
    pat = _loads(joint)
    if not pat or not dates:
        return []
    rx = re.compile(pat)
    want = set()
    for d in dates:
        t = _date.fromisoformat(d)
        want.update((t - timedelta(days=i)).isoformat() for i in range(0, LOOKBACK_DAYS + 1))
    out, seen = [], set()
    for s in sessions:
        d = str(s.get("date") or "")[:10]
        if d not in want or s.get("id") in seen:
            continue
        hits = sorted(set(m.group(0) for m in rx.finditer(_session_text(s))))
        if hits:
            seen.add(s.get("id"))
            out.append({"date": d, "id": s.get("id"), "label": s.get("label") or s.get("name"), "rpe": s.get("rpe"), "moves": hits[:6]})
    out.sort(key=lambda x: x["date"], reverse=True)
    return out


def sessions_from(crossfit_insights: dict, sessions_28d: list[dict]) -> list[dict]:
    """Sesiones de 28 días con su detalle de la hoja (bloques de crossfit_insights) para buscar movimientos."""
    blocks = {str(a.get("activity_id")): a.get("manual_blocks") or [] for a in (crossfit_insights or {}).get("activities") or []
              if isinstance(a, dict)}
    out = []
    for s in sessions_28d or []:
        if isinstance(s, dict) and not s.get("removed"):
            out.append(dict(s, blocks=blocks.get(str(s.get("id")), [])))
    return out


def observation(history: list[dict]) -> list[dict]:
    """Avisos para la tarjeta de sensaciones: una zona con molestias que se repite."""
    obs = []
    for g in history:
        if g["days_7"] >= PERSISTENT_DAYS:
            obs.append({"level": "warn", "text": f"Molestia en {g['label'].lower()} {g['days_7']} de los últimos 7 días: se repite. "
                                                 "Reduce lo que carga esa zona y, si sigue, consúltalo con un profesional."})
    return obs


MOVE_LABELS = {"bulgara": "sentadilla búlgara", "lunge": "zancadas (lunge)", "zancada": "zancadas", "cuadriceps": "extensión de cuádriceps",
               "jalon": "jalón", "muneca": "muñeca", "prensa": "prensa de piernas", "box": "box jump / step-up", "jump": "saltos"}
CONTRAST_MIN_PAIN_DAYS = 4   # días con molestia mínimos para comparar
CONTRAST_MIN_GAP = 0.25      # diferencia mínima de frecuencia (25 puntos) para señalar un movimiento


def free_dates(entries: list[dict], today: str, days: int = 28) -> list[str]:
    """Días de encuesta sin molestias (nivel 0) ni dolor durante el entreno en la ventana: el grupo de comparación."""
    since = (_date.fromisoformat(today) - timedelta(days=days - 1)).isoformat()
    hurt = {d for d, items in pain_by_day(entries, today).items() if items}  # V9.69
    return sorted(d for d, e in sn.by_date(entries, today).items()
                  if since <= d <= today and sn.level(e, "molestias") == 0 and d not in hurt)


def _moves_before(joint: str, d: str, sessions: list[dict]) -> set[str]:
    rx = re.compile(_loads(joint) or "$^")
    t = _date.fromisoformat(d)
    want = {(t - timedelta(days=i)).isoformat() for i in range(0, LOOKBACK_DAYS + 1)}
    out: set[str] = set()
    for s in sessions:
        if str(s.get("date") or "")[:10] in want:
            out.update(m.group(0) for m in rx.finditer(_session_text(s)))
    return out


def movement_contrast(joint: str, pain: list[str], free: list[str], sessions: list[dict]) -> list[dict]:
    """V8.19: movimientos que aparecen más en los 2 días previos a una molestia que antes de los días sin ella.

    Compara frecuencias (días con el movimiento / días del grupo). Solo describe coincidencias con pocos días:
    no prueba causa. Devuelve [] si no hay suficientes días en alguno de los dos grupos.
    """
    if not _loads(joint) or len(pain) < CONTRAST_MIN_PAIN_DAYS or len(free) < CONTRAST_MIN_PAIN_DAYS:
        return []
    cp: dict[str, int] = {}
    cf: dict[str, int] = {}
    for d in pain:
        for m in _moves_before(joint, d, sessions):
            cp[m] = cp.get(m, 0) + 1
    for d in free:
        for m in _moves_before(joint, d, sessions):
            cf[m] = cf.get(m, 0) + 1
    out = []
    for m, n in cp.items():
        rp, rf = n / len(pain), cf.get(m, 0) / len(free)
        if n >= 2 and rp - rf >= CONTRAST_MIN_GAP:
            out.append({"move": MOVE_LABELS.get(m, m), "pain_days": n, "pain_n": len(pain), "free_days": cf.get(m, 0), "free_n": len(free),
                        "pain_pct": round(rp * 100), "free_pct": round(rf * 100)})
    out.sort(key=lambda x: (-(x["pain_pct"] - x["free_pct"]), x["move"]))
    return out[:5]


# ---------------------------------------------------------------- V9.69: qué adaptar mientras una zona siga dolorida

PAIN_DAYS = {1: 3, 2: 7, 3: 14}  # tope de días que se recuerda según el nivel (decisión del atleta, 23/12/2026; sin validar)
EPISODE_GAP = 2                  # más de estos días sin dolor entre dos avisos: es otra vez, no la misma
NOUN = {1: "leve", 2: "moderado", 3: "fuerte"}
STOP = "Para si el dolor aparece en las aproximaciones o sube de una serie a otra."
INTRO = {1: "Haz la clase y, si vuelve a notarse, adapta así.",
         2: "Adapta desde la primera serie.",
         3: "No hagas lo que cargue la zona. Lo demás, así."}

# Qué hacer con cada parte de la clase según la zona. Orientativo, no es una pauta de rehabilitación.
ADAPT = {
    "antebrazo": [
        ("Dominadas, C2B, T2B y muscle-ups", "menos repeticiones y series cortas; si duele, algo sin agarre (V-sit, flexiones)"),
        ("Olímpicos", "menos carga, sin buscar la serie pesada; straps en los tirones, no en las cargadas"),
        ("Mancuerna, kettlebell y peso muerto", "menos peso, straps en el peso muerto y más trabajo con el otro brazo"),
        ("Pierna, empuje, carrera y bici", "normal si sujetar no molesta")],
    "codo": [
        ("Dominadas, C2B, T2B y muscle-ups", "menos repeticiones y sin kipping; si duele, core o pierna"),
        ("Press, flexiones, fondos y HSPU", "menos carga y sin bloquear de golpe"),
        ("Olímpicos y mancuerna", "menos carga; agarre neutro cuando se pueda"),
        ("Pierna, carrera y bici", "normal")],
    "muneca": [
        ("Cargadas y front squat", "menos carga; rack con straps o brazos cruzados"),
        ("Flexiones, burpees, HSPU y wall walks", "apoya en mancuernas o puños; si duele, press con mancuerna en agarre neutro"),
        ("Arrancada y trabajo por encima de la cabeza", "menos carga; si duele, solo tirones"),
        ("Pierna, carrera y bici", "normal")],
    "hombro": [
        ("Press, jerk, arrancada, HSPU y wall ball", "menos carga y hasta donde no duela; si duele, empuje a la altura del pecho"),
        ("Dominadas, C2B, T2B y muscle-ups", "sin kipping: estrictas con goma o ring row"),
        ("Olímpicos", "cargada en vez de arrancada, sin jerk pesado"),
        ("Pierna, carrera y bici", "normal")],
    "rodilla": [
        ("Sentadilla, zancada, thruster y wall ball", "menos carga y hasta la profundidad que no duela"),
        ("Olímpicos", "versión power, sin recibir abajo"),
        ("Saltos, box jump, comba y carrera", "step-up bajo, bici o remo"),
        ("Empuje, tirón y core", "normal")],
    "tobillo": [
        ("Saltos, box jump, comba y carrera", "step-up, bici o remo"),
        ("Sentadilla y olímpicos", "menos carga, con los talones en discos si ayuda"),
        ("Empuje, tirón y core", "normal")],
    "cadera": [
        ("Sentadilla, zancada y olímpicos", "menos carga y solo el recorrido sin dolor"),
        ("Peso muerto y swing", "menos carga, sin acercarte al fallo"),
        ("T2B, V-sit y sit-up", "rodillas al pecho o plancha"),
        ("Empuje y tirón", "normal")],
    "espalda baja": [
        ("Peso muerto, swing y olímpicos", "menos carga, desde bloques si se puede y lejos del fallo"),
        ("Sentadilla", "menos carga; goblet o frontal en vez de trasera"),
        ("T2B, V-sit y GHD", "plancha"),
        ("Empuje, dominadas y bici", "normal si no molesta")],
    "espalda alta": [
        ("Olímpicos y peso muerto", "menos carga, sin buscar la serie pesada"),
        ("Dominadas, C2B y remo", "menos repeticiones y sin kipping"),
        ("Por encima de la cabeza", "menos carga"),
        ("Pierna, carrera y bici", "normal")],
}
ADAPT["trapecio"] = ADAPT["cuello"] = ADAPT["espalda alta"]
ADAPT["espalda"] = ADAPT["espalda baja"]
ADAPT_OTHER = [("Lo que cargue la zona", "menos carga y series cortas; si duele, cambia el movimiento"), ("Lo demás", "normal")]


def _key(zone: str) -> str:
    """Zona con su lado: el antebrazo izquierdo y el derecho se siguen por separado."""
    j, _, side = _group(zone)
    return f"{j}|{side or ''}"


def _events(entries: list[dict], today: str) -> list[dict]:
    """Cada vez que una zona ha dolido: durante un entreno o como molestia en la encuesta (solo zonas que la app conoce)."""
    out = [{"date": d, "zone": x["zona"], "level": x["level"], "move": x.get("movimiento"), "trained": True, "stamp": d}
           for d, items in pain_by_day(entries, today).items() for x in items]
    for e in entries:
        d, lv = str(e.get("date") or "")[:10], sn.level(e, "molestias")
        if lv and d <= today:
            out += [{"date": d, "zone": z, "level": lv, "move": None, "trained": False, "stamp": f"{d} {e.get('time') or ''}"}
                    for z in map(sn.normalize_zone, sn.zones_of(e)) if _group(z)[0] in ADAPT]
    return sorted(out, key=lambda x: (x["stamp"], x["trained"]))


def _cleared(ev: dict, entries: list[dict], pains: dict[str, list[dict]], sessions: list[dict], today: str) -> bool:
    """¿Se ha ido? Lo dice un entreno posterior que cargó la zona sin dolor. Una molestia que solo salió en la encuesta se
    cierra también con una encuesta posterior sin molestias; un dolor de entrenar, no: en reposo puede no notarse."""
    key, joint = _key(ev["zone"]), _group(ev["zone"])[0]
    pat = _loads(joint)
    for d, items in pains.items():
        if d <= ev["date"] or d > today or any(_key(x["zona"]) == key for x in items):
            continue
        day = [s for s in sessions if str(s.get("date") or "")[:10] == d]
        if any(re.search(pat, _session_text(s)) for s in day) if pat else day:
            return True
    return not ev["trained"] and any(sn.level(e, "molestias") == 0 and ev["stamp"] < f"{str(e.get('date') or '')[:10]} {e.get('time') or ''}"
                                     and str(e.get("date") or "")[:10] <= today for e in entries)


def _episodes(dates: list[str]) -> int:
    n, prev = 0, None
    for d in sorted(set(dates)):
        t = _date.fromisoformat(d)
        if prev is None or (t - prev).days > EPISODE_GAP:
            n += 1
        prev = t
    return n


def open_pain(entries: list[dict], today: str, sessions: list[dict] | None = None) -> list[dict]:
    """V9.69: zonas doloridas que siguen abiertas hoy y qué adaptar de la pizarra. Vacío si no hay ninguna.

    Una zona se cierra al entrenarla sin dolor o al pasar ``PAIN_DAYS`` días. No cambia la decisión del día."""
    t, events = _date.fromisoformat(today), _events(entries, today)
    pains, since = pain_by_day(entries, today), (_date.fromisoformat(today) - timedelta(days=27)).isoformat()
    best: dict[str, tuple] = {}
    for ev in events:
        until = _date.fromisoformat(ev["date"]) + timedelta(days=PAIN_DAYS[ev["level"]])
        if until < t or _cleared(ev, entries, pains, sessions or [], today):
            continue
        k = _key(ev["zone"])
        if k not in best or (until, ev["stamp"]) >= best[k][:2]:
            best[k] = (until, ev["stamp"], ev)
    out = []
    for k, (until, _, ev) in best.items():
        joint, n = _group(ev["zone"])[0], _episodes([x["date"] for x in events if _key(x["zone"]) == k and x["date"] >= since])
        ask = ("Consúltalo con un fisio antes de volver a cargarla." if ev["level"] == 3 else
               f"Es la {n}.ª vez en 28 días: consúltalo con un fisio." if n >= 3 else
               "Es la 2.ª vez en 28 días: si vuelve o no mejora en una semana, consúltalo con un fisio." if n == 2 else None)
        out.append({"zone": ev["zone"], "joint": joint, "level": ev["level"], "label": NOUN[ev["level"]], "date": ev["date"],
                    "move": ev["move"], "trained": ev["trained"], "until": until.isoformat(), "episodes_28d": n,
                    "intro": INTRO[ev["level"]], "adapt": [list(x) for x in ADAPT.get(joint, ADAPT_OTHER)], "stop": STOP, "ask": ask})
    return sorted(out, key=lambda x: (-x["level"], x["date"], x["zone"]))


def pain_today(root: str | Path, result: dict, today: str | None = None) -> list[dict]:
    """``open_pain`` con lo que hay en el repositorio: encuesta, detalle de la hoja y sesiones. Nunca rompe la cadena."""
    try:
        day = today or str(result.get("date") or "")[:10]
        try:
            cf = json.loads((Path(root) / "crossfit_insights.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cf = {}
        return open_pain(sn.load(root), day, sessions_from(cf, result.get("sessions_28d") or []))
    except Exception as exc:  # noqa: BLE001 — opcional: sin esto, la decisión y las pautas son las mismas
        from .optional_blocks import failed
        failed("dolor:abierto", exc)
        return []


def pain_line(p: dict) -> str:
    """Una zona dolorida en una línea: «Antebrazo izquierdo, dolor moderado el 23/12 (complex de cargada)»."""
    f = lambda d: f"{d[8:10]}/{d[5:7]}"  # noqa: E731
    return (f"{p['zone']}, {'dolor' if p.get('trained') else 'molestia'} {_agree(p)} el {f(p['date'])}"
            + (f" ({p['move']})" if p.get("move") else ""))


def _agree(p: dict) -> str:
    """«dolor moderado», «molestia moderada»."""
    return p["label"] if p.get("trained") or p["label"] != "moderado" else "moderada"


def pain_markdown(pains: list[dict]) -> list[str]:
    """Bloque del informe: cada zona dolorida, qué adaptar y hasta cuándo se recuerda."""
    out: list[str] = []
    for p in pains or []:
        u = p["until"]
        out += [f"**📍 {pain_line(p)}.** {p['intro']}", ""] + [f"- **{a}:** {b}." for a, b in p["adapt"]]
        out += [f"- {p['stop']}" + (f" {p['ask']}" if p.get("ask") else ""), "",
                f"_Se quita cuando entrenes la zona sin dolor o, como tarde, después del {u[8:10]}/{u[5:7]}. Orientativo._", ""]
    return out
