"""V9.29: vigilancia semanal del entrenamiento con las reglas acordadas con el atleta.

* ``balance``: series de fuerza por patrón (empuje, tirón, rodilla, bisagra, olímpicos) en 7 y 28 días y, para el
  equilibrio, repeticiones de fuerza + WOD (V9.32); sesiones aeróbicas de 20 min o más en 7 días; avisos si el tirón
  se queda muy por debajo del empuje o falta la zona 2. Olímpicos: solo barra; mancuernas y kettlebell, a tirón.
* ``deload``: señales de fatiga acumulada con los criterios del atleta (19/12/2026): varios días con HRV < 50 ms, FC en
  reposo > 58 lpm o la decisión en ámbar/rojo fuera de los días post-TN, o molestias nuevas. V9.69: es un dato para
  cuando decida descargar; la app ya no lo recomienda.
* ``grip``: repeticiones con agarre exigente (tirones gimnásticos, snatch/swing/peso muerto, olímpicos y tirones de
  fuerza) de los últimos 7 días frente a la media de las 3 semanas anteriores, junto con las molestias de antebrazo,
  codo o muñeca de la encuesta y el dolor durante el entreno (V9.69).

Todo es descriptivo y sale de datos ya registrados (hoja RPE, Intervals, encuesta, decisión diaria). No es un
diagnóstico. Nunca falla: si falta un dato, lo dice.
"""
from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path

from . import discomfort, exercise_catalog, sensations

# Criterios del atleta para hablar de fatiga acumulada (se pueden ajustar aquí)
DELOAD = {"hrv_below": 50.0, "rhr_above": 58.0, "window_days": 5, "min_days": 3, "molestia_level": 2,
          "molestia_recent_days": 3, "molestia_lookback_days": 14}
PULL_PUSH_MIN = 0.5  # tirón / empuje en 28 días por debajo de esto → aviso
AEROBIC_TYPES = {"Run", "VirtualRun", "Ride", "VirtualRide", "EBikeRide", "Rowing", "Walk", "Hike", "Swim", "Elliptical",
                 "NordicSki", "Workout"}
AEROBIC_MIN = 20.0
GRIP_RE = re.compile(r"chest|pull|muscle|toes|t2b|ttb|snatch|swing|deadlift|peso muerto|farmer|rope|cuerda|clean|"
                     r"kettlebell|devil|dominad|ring row|remo con|jal[oó]n", re.I)
GRIP_ZONES = re.compile(r"antebrazo|codo|mu[ñn]eca|mano", re.I)


# V9.32: clasificación de los movimientos de los WOD (claves de performed.totals o nombres). Orden = prioridad.
WOD_SKIP = re.compile(r"^du$|run|carrera|row_?m|row_?cal|remo_?(m|cal)|ski|bike|echo|assault|du_|double|single|"
                      r"calor|_m$|_cal$|volume|distance|jump_rope|comba", re.I)
WOD_RULES = [
    (re.compile(r"burpee", re.I), ("empuje",)),  # V9.33: todas las variantes llevan flexión (regla del atleta)
    # V9.34, reglas del atleta: devil press = tirón + empuje; wall ball = pierna + empuje; toes to bar = core + tirón
    (re.compile(r"devil", re.I), ("tiron", "empuje")),
    (re.compile(r"wall_?ball", re.I), ("rodilla", "empuje")),
    (re.compile(r"toes|t2b|ttb", re.I), ("core", "tiron")),
    (re.compile(r"(db|dumbbell|mancuerna|kb|kettlebell).*clean.*(s2oh|jerk|press)|clean_?(and_?)?jerk.*(db|dumbbell)", re.I),
     ("tiron", "empuje")),
    (re.compile(r"(db|dumbbell|mancuerna|kb|kettlebell).*(snatch|clean|high_?pull)|sdhp|high_?pull", re.I), ("tiron",)),
    (re.compile(r"thruster", re.I), ("rodilla", "empuje")),
    (re.compile(r"snatch|clean|jerk", re.I), ("olimpico",)),
    (re.compile(r"deadlift|peso_?muerto|swing|rdl|good_?morning", re.I), ("bisagra",)),
    (re.compile(r"chest|c2b|pull_?up|muscle|bmu|ring_?row|rope|cuerda|dominad|remo_con", re.I), ("tiron",)),
    (re.compile(r"hspu|handstand|push_?up|flexion|push_?press|s2oh|shoulder|dip|fondos|wall_?walk|press", re.I), ("empuje",)),
    (re.compile(r"squat|sentadilla|lunge|zancada|step|wall_?ball|box|pistol", re.I), ("rodilla",)),
    (re.compile(r"sit_?up|v_?sit|plank|plancha|ghd|abdom", re.I), ("core",)),
]


CLASS_FILE = "clasificacion_movimientos.json"
VALID_GROUPS = ("tiron", "empuje", "rodilla", "bisagra", "olimpico", "core", "brazos")
UNKNOWN = ("?",)  # V9.35: sin clasificar → se pregunta al atleta; nunca cuenta como «otro»


def class_key(name) -> str:
    return exercise_catalog.norm(str(name or "").replace("_", " ").replace("-", " "))


def load_classes(root: str | Path = ".") -> dict:
    """Clasificaciones que decide el atleta (``clasificacion_movimientos.json``): nombre → grupos (vacío = no cuenta)."""
    try:
        data = json.loads((Path(root) / CLASS_FILE).read_text(encoding="utf-8")).get("movimientos") or {}
    except (OSError, ValueError, AttributeError):
        return {}
    out = {}
    for k, v in data.items() if isinstance(data, dict) else []:
        groups = v.get("grupos") if isinstance(v, dict) else v
        if isinstance(groups, list):
            out[class_key(k)] = tuple(g for g in groups if g in VALID_GROUPS)
    return out


def wod_groups(movement: str, classes: dict | None = None) -> tuple:
    if classes and class_key(movement) in classes:  # lo que decide el atleta manda
        return classes[class_key(movement)]
    m = str(movement or "").strip().lower().replace(" ", "_").replace("-", "_")
    if not m or WOD_SKIP.search(m):
        return ()
    for rx, groups in WOD_RULES:
        if rx.search(m):
            return groups
    return UNKNOWN


def _totals(detail) -> list[dict]:
    out = []
    if isinstance(detail, dict):
        for k, v in detail.items():
            if k == "totals" and isinstance(v, dict):
                out.append(v)
            else:
                out += _totals(v)
    elif isinstance(detail, list):
        for x in detail:
            out += _totals(x)
    return out


def wod_rows(crossfit: dict, root: str | Path = ".") -> list[dict]:
    """Repeticiones de cada movimiento de los WOD: de ``performed.totals`` (registro completo) y, si un WOD no los
    tiene, de la lista resumida ``training_extensions.metcon_exposure``."""
    rows, with_totals = [], set()
    classes = load_classes(root)
    for a in (crossfit or {}).get("activities") or []:
        day = _d(a.get("date"))
        for b in a.get("manual_blocks") or []:
            dj = b.get("detail_json") or {}
            if not isinstance(dj, dict) or dj.get("type") not in ("metcon", "mixed_strength"):
                continue
            for tot in _totals(dj):
                for k, v in tot.items():
                    n = _num(v)
                    if not str(k).endswith("_reps") or not n:
                        continue
                    mov = str(k)[:-5]
                    rows.append({"date": day, "movement": mov, "groups": wod_groups(mov, classes), "reps": int(n)})
                    with_totals.add(str(a.get("activity_id")))
    entries = (((crossfit or {}).get("training_extensions") or {}).get("metcon_exposure") or {}).get("entries") or []
    for e in entries:
        if str(e.get("activity_id")) in with_totals:
            continue
        n = _num(e.get("verified_reps"))
        if n:
            rows.append({"date": _d(e.get("date")), "movement": e.get("movement"), "groups": wod_groups(e.get("movement"), classes),
                         "reps": int(n)})
    return [r for r in rows if r["date"]]


def _d(s):
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def _num(v):
    try:
        x = float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None
    return x if x == x else None


def group(name: str, root: str | Path = ".") -> str:
    """Grupo de patrón para el equilibrio (a partir del catálogo; los curl femoral cuentan como bisagra)."""
    p = (exercise_catalog.pattern(name, root) or "").lower()
    low = str(name or "").lower()
    if "femoral" in low or p == "bisagra":
        return "bisagra"
    # V9.32: «olímpicos» solo con barra (y complex con barra); con mancuerna o kettlebell, snatch/clean son tirón
    if "mancuerna" in p or re.search(r"\b(db|dumbbell|mancuerna|kb|kettlebell)\b", low):
        if re.search(r"snatch|clean|high pull", low) or p.startswith("olímpico") or p.startswith("olimpico"):
            return "tiron"
    if p.startswith("empuje") or p == "accesorio pecho":
        return "empuje"
    if p.startswith("tirón") or p.startswith("tiron"):
        return "tiron"
    if p in ("sentadilla", "unilateral pierna", "accesorio pierna"):
        return "rodilla"
    if p.startswith("olímpico") or p.startswith("olimpico"):
        return "olimpico"
    if p == "accesorio brazo":
        return "brazos"
    if p in ("core", "comba", "combinado"):
        return p
    return "otro"


def _exercises(detail):
    """(nombre, series) de cada ejercicio de fuerza del Detalle JSON, también dentro de bloques."""
    if not isinstance(detail, dict) or detail.get("type") in ("warmup", "skill"):
        return
    exs, blocks = detail.get("exercises"), detail.get("blocks")
    for ex in exs if isinstance(exs, list) else []:
        if isinstance(ex, dict):
            yield ex.get("name"), ex.get("sets")
    for block in blocks if isinstance(blocks, list) else []:  # en algún registro «blocks» es un número
        if isinstance(block, dict):
            yield from _exercises({"exercises": block.get("exercises")})


def _set_count(sets) -> tuple[int, int]:
    """(series, repeticiones) sin contar la barra vacía; ``count`` repite la serie."""
    n = reps = 0
    for s in sets if isinstance(sets, list) else []:
        if not isinstance(s, dict) or s.get("bar_empty") or s.get("warmup"):
            continue
        c = int(_num(s.get("count")) or 1)
        n += c
        reps += c * int(_num(s.get("reps")) or 0)
    return n, reps


def strength_rows(crossfit: dict, root: str | Path = ".") -> list[dict]:
    rows = []
    classes = load_classes(root)
    for a in (crossfit or {}).get("activities") or []:
        day = _d(a.get("date"))
        for b in a.get("manual_blocks") or []:
            for name, sets in _exercises(b.get("detail_json")):
                n, reps = _set_count(sets)
                if n:
                    g = group(name, root)
                    # V9.34: combinados (thruster, wall ball, devil press) y core (toes to bar) como en los WOD
                    if class_key(name) in classes:
                        groups = classes[class_key(name)]
                    elif g in ("combinado", "core", "otro"):
                        groups = wod_groups(name)
                        groups = (g,) if g != "otro" and groups == UNKNOWN else groups
                    else:
                        groups = (g,)
                    rows.append({"date": day, "name": name, "group": g, "groups": groups, "sets": n, "reps": reps})
    return [r for r in rows if r["date"]]


def balance(crossfit: dict, activities: list, today: str, root: str | Path = ".") -> dict:
    """Series de fuerza por patrón y, para el equilibrio, repeticiones de fuerza + WOD (V9.32)."""
    t = _d(today)
    rows = strength_rows(crossfit, root)
    wods = wod_rows(crossfit, root)
    pending: dict = {}
    for r in [*rows, *wods]:
        if tuple(r.get("groups") or ()) == UNKNOWN:
            name = str(r.get("movement") or r.get("name") or "").replace("_", " ")
            p_ = pending.setdefault(class_key(name), {"movimiento": name, "veces": 0, "ultima": None})
            p_["veces"] += 1
            p_["ultima"] = max(filter(None, [p_["ultima"], r["date"].isoformat()]))

    def tally(days):
        since = t - timedelta(days=days - 1)
        sets: dict = {}
        reps = {"fuerza": {}, "wod": {}, "total": {}}
        for r in rows:
            if since <= r["date"] <= t:
                for g in r.get("groups") or ():
                    if g == "?":
                        continue
                    sets[g] = sets.get(g, 0) + r["sets"]
                    reps["fuerza"][g] = reps["fuerza"].get(g, 0) + r["reps"]
        for r in wods:
            if since <= r["date"] <= t:
                for g in r["groups"]:
                    if g != "?":
                        reps["wod"][g] = reps["wod"].get(g, 0) + r["reps"]
        for part in ("fuerza", "wod"):
            for g, n in reps[part].items():
                reps["total"][g] = reps["total"].get(g, 0) + n
        return sets, reps
    (w7, r7), (w28, r28) = tally(7), tally(28)
    since7 = t - timedelta(days=6)
    aerobic = []
    for a in activities or []:
        d = _d(a.get("start_date_local"))
        mins = (_num(a.get("moving_time")) or _num(a.get("elapsed_time")) or 0) / 60
        if d and since7 <= d <= t and a.get("type") in AEROBIC_TYPES and mins >= AEROBIC_MIN:
            aerobic.append({"date": d.isoformat(), "type": a.get("type"), "minutes": round(mins)})
    for a in (crossfit or {}).get("activities") or []:  # sesiones marcadas «aerobic» en la hoja
        d = _d(a.get("date"))
        if d and since7 <= d <= t and any((b.get("detail_json") or {}).get("type") == "aerobic" for b in a.get("manual_blocks") or []):
            if not any(x["date"] == d.isoformat() for x in aerobic):
                aerobic.append({"date": d.isoformat(), "type": "aerobic (hoja)", "minutes": None})
    push, pull = r28["total"].get("empuje", 0), r28["total"].get("tiron", 0)
    ratio = round(pull / push, 2) if push else None
    alerts = []
    if push >= 50 and (ratio or 0) < PULL_PUSH_MIN:
        alerts.append(f"En 28 días, contando fuerza y WOD: {pull} repeticiones de tirón por {push} de empuje. "
                      "Si haces trabajo extra por tu cuenta, que sea tirón estricto y sin dolor (remo con apoyo, jalón, chin-up).")
    if not aerobic:
        alerts.append("Ninguna sesión aeróbica de 20 min o más en los últimos 7 días: una de zona 2 (30–40 min de "
                      "bici, carrera suave o caminar rápido) ayuda a recuperar.")
    obs = []
    s_push, s_pull = w28.get("empuje", 0), w28.get("tiron", 0)
    if s_push >= 10 and s_pull < PULL_PUSH_MIN * s_push and pull >= PULL_PUSH_MIN * push:
        obs.append(f"En las series de fuerza el tirón es bajo ({s_pull} series frente a {s_push} de empuje en 28 días): "
                   "tu tirón llega sobre todo de los WOD, gimnástico y con agarre. Si haces trabajo extra, algo de tirón "
                   "estricto con apoyo reparte mejor la carga del antebrazo.")
    return {"sin_clasificar": sorted(pending.values(), key=lambda x: x["ultima"] or "", reverse=True),
            "observaciones": obs, "series_7d": w7, "series_28d": w28, "reps_7d": r7, "reps_28d": r28, "tiron_empuje_28d": ratio,
            "aerobicas_7d": aerobic, "avisos": alerts,
            "nota": ("Equilibrio en repeticiones de fuerza (series registradas, sin la barra vacía) más las de los WOD. "
                     "Olímpicos: solo con barra; snatch y clean con mancuerna o kettlebell cuentan como tirón; los que "
                     "mezclan dos patrones (clean + shoulder to overhead, thruster) cuentan en los dos; los burpees, como empuje. Carrera, remo, bici y comba no entran.")}


def _zones_on(entry) -> list[str]:
    return sensations.zones_of(entry) if entry else []


def deload(trend: list, survey: list, today: str) -> dict:
    cfg = DELOAD
    t = _d(today)
    rows = {r.get("date"): r for r in trend or [] if isinstance(r, dict)}
    days = []
    for i in range(cfg["window_days"] - 1, -1, -1):
        d = (t - timedelta(days=i)).isoformat()
        r = rows.get(d) or {}
        prev = rows.get((t - timedelta(days=i + 1)).isoformat()) or {}
        post_tn = prev.get("shift") == "TN"
        hrv, rhr, zone = _num(r.get("hrv_ms")), _num(r.get("resting_hr")), r.get("decision_zone")
        flags = []
        if hrv is not None and hrv < cfg["hrv_below"]:
            flags.append("HRV")
        if rhr is not None and rhr > cfg["rhr_above"]:
            flags.append("FC reposo")
        if zone in ("yellow", "red") and not post_tn:
            flags.append("zona " + ("ámbar" if zone == "yellow" else "roja"))
        days.append({"date": d, "hrv": hrv, "rhr": rhr, "zone": zone, "post_tn": post_tn, "flags": flags})
    count = {k: sum(1 for x in days if any(f.startswith(k) for f in x["flags"])) for k in ("HRV", "FC reposo", "zona")}
    reasons = []
    if count["HRV"] >= cfg["min_days"]:
        reasons.append(f"HRV por debajo de {cfg['hrv_below']:.0f} ms en {count['HRV']} de los últimos {cfg['window_days']} días")
    if count["FC reposo"] >= cfg["min_days"]:
        reasons.append(f"FC en reposo por encima de {cfg['rhr_above']:.0f} lpm en {count['FC reposo']} de los últimos "
                       f"{cfg['window_days']} días")
    if count["zona"] >= cfg["min_days"]:
        reasons.append(f"decisión en ámbar o rojo fuera de los días post-TN en {count['zona']} de los últimos "
                       f"{cfg['window_days']} días")
    # molestias nuevas: nivel ≥ moderadas en los últimos días en una zona que no aparecía antes. V9.69: también las que
    # salen durante el entreno; hasta el 22/12/2026 se apuntaban como molestias de la encuesta y ya contaban.
    bd, pains = sensations.by_date(survey or [], today), discomfort.pain_by_day(survey or [], today)
    recent_from = t - timedelta(days=cfg["molestia_recent_days"] - 1)
    look_from = recent_from - timedelta(days=cfg["molestia_lookback_days"])
    before = {z.lower() for d, e in bd.items() if look_from <= _d(d) < recent_from for z in _zones_on(e)}
    before |= {x["zona"].lower() for d, items in pains.items() if look_from <= _d(d) < recent_from for x in items}
    seen = [(d, z) for d, e in bd.items() if (sensations.level(e, "molestias") or 0) >= cfg["molestia_level"]
            for z in _zones_on(e) or ["sin zona"]]
    seen += [(d, x["zona"]) for d, items in pains.items() for x in items if x["level"] >= cfg["molestia_level"]]
    nuevas = []
    for d, z in sorted(seen):
        if _d(d) >= recent_from and z.lower() not in before and z not in [n["zona"] for n in nuevas]:
            nuevas.append({"fecha": d, "zona": z})
    if nuevas:
        reasons.append("molestias nuevas: " + ", ".join(f"{n['zona']} ({n['fecha'][8:10]}/{n['fecha'][5:7]})" for n in nuevas))
    return {"cumple": bool(reasons), "motivos": reasons, "dias": days, "molestias_nuevas": nuevas,
            "criterio": (f"Se señala si en {cfg['min_days']} de los últimos {cfg['window_days']} días "
                         f"la HRV está por debajo de {cfg['hrv_below']:.0f} ms, la FC en reposo por encima de "
                         f"{cfg['rhr_above']:.0f} lpm o la decisión en ámbar/rojo fuera de los días post-TN, o si aparecen "
                         "molestias nuevas (moderadas o más en una zona que no se había marcado en las 2 semanas previas).")}


def grip(crossfit: dict, survey: list, today: str, root: str | Path = ".") -> dict:
    t = _d(today)
    per_day: dict = {}
    for r in wod_rows(crossfit, root):  # V9.32: del registro completo del WOD
        if set(r["groups"]) & {"tiron", "bisagra", "olimpico"} or re.search(r"toes|t2b|ttb", str(r["movement"]), re.I):
            per_day[r["date"]] = per_day.get(r["date"], 0) + r["reps"]
    for r in strength_rows(crossfit, root):
        gs = set(r.get("groups") or (r["group"],))
        if gs & {"tiron", "olimpico"} or ("bisagra" in gs and "femoral" not in str(r["name"]).lower()):
            per_day[r["date"]] = per_day.get(r["date"], 0) + r["reps"]
    last7 = sum(v for d, v in per_day.items() if t - timedelta(days=6) <= d <= t)
    prev = [sum(v for d, v in per_day.items() if t - timedelta(days=6 + 7 * w) <= d <= t - timedelta(days=7 * w))
            for w in (1, 2, 3)]
    mean_prev = round(sum(prev) / 3) if any(prev) else None
    bd = sensations.by_date(survey or [], today)
    zonas = [{"fecha": d, "zona": z, "nivel": sensations.level(e, "molestias")}
             for d, e in sorted(bd.items()) if _d(d) >= t - timedelta(days=13) for z in _zones_on(e) if GRIP_ZONES.search(z)]
    zonas += [{"fecha": d, "zona": x["zona"], "nivel": x["level"]} for d, items in discomfort.pain_by_day(survey or [], today).items()
              if _d(d) >= t - timedelta(days=13) for x in items if GRIP_ZONES.search(x["zona"])]
    uniq: dict = {}
    for m in sorted(zonas, key=lambda m: (m["fecha"], -(m["nivel"] or 0))):  # la misma zona y día, una vez
        uniq.setdefault((m["fecha"], m["zona"]), m)
    zonas = list(uniq.values())
    high = mean_prev is not None and mean_prev > 0 and last7 > 1.5 * mean_prev
    aviso = None
    if high and zonas:
        aviso = (f"Agarre alto: {last7} repeticiones en 7 días frente a {mean_prev} de media semanal, con molestias de "
                 f"antebrazo, codo o muñeca en las últimas 2 semanas. En la pizarra, parte antes las series de dominadas y agarre.")
    elif high:
        aviso = f"Agarre alto: {last7} repeticiones en 7 días frente a {mean_prev} de media semanal."
    return {"reps_7d": last7, "media_3_semanas": mean_prev, "semanas_previas": prev, "molestias": zonas, "aviso": aviso,
            "nota": "Repeticiones de los WOD con agarre (tirones gimnásticos, snatch y clean con mancuerna, swing, peso "
                    "muerto, olímpicos, toes to bar) más los tirones, peso muerto y olímpicos de fuerza. Solo lo registrado."}


def analyze(root: str | Path, result: dict, crossfit: dict | None = None) -> dict:
    root = Path(root)
    today = result.get("date") or date.today().isoformat()
    if crossfit is None:
        try:
            crossfit = json.loads((root / "crossfit_insights.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            crossfit = {}
    try:
        activities = json.loads((root / "activities.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        activities = []
    survey = sensations.load(root)
    return {"equilibrio": balance(crossfit, activities if isinstance(activities, list) else [], today, root),
            "descarga": deload(result.get("trend_28d") or [], survey, today),
            "agarre": grip(crossfit, survey, today, root)}
