"""Panel V9: la portada de la web, rediseñada para leerse de un vistazo.

Cuatro pestañas (Hoy · Recuperación · Entrenos · Progreso). Cada tarjeta responde a una pregunta y dice su conclusión.
Las comparaciones se hacen contra la **misma serie** de la que sale el valor de hoy (tendencia de 28 días) y, por turno,
solo con al menos 5 días comparables; semana contra semana solo con semanas completas. Sin fuentes mezcladas, sin
porcentajes entre ventanas incompletas. V9.40: cinco pestañas (Rendimiento dentro de Progreso) y sin tarjetas repetidas. V9.39: lo que solo estaba en el panel anterior (respiración, carreras y la pestaña
Sistema) está aquí; `panel_completo.html` redirige a «Sistema».
"""
from __future__ import annotations

import json
import re
from datetime import date as _date, timedelta
from pathlib import Path

from . import coaching as co
from . import longterm_history as lh
from . import sensations as sn
from . import discomfort as dsc
from . import sleep_stages as sstages
from .visual_report import (MES, ZONE, _bb_points, _day, _fnum, _iso, _load, _ms_local, _sessions_today, bars_h,
                            bb_curve, day_bars, ddmm, esc, hhmm, line_chart, num, stacked)
from .visual_report import PAGE as _VR_PAGE

MIN_N = 10          # días mínimos para dar un rango habitual
MIN_CONTEXT = 5     # días del mismo turno para compararlos aparte


# ---------------------------------------------------------------- comparaciones

def _quantile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    if len(s) == 1:
        return s[0]
    pos = (len(s) - 1) * q
    lo, hi = int(pos), min(int(pos) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def _cal(cal: dict) -> dict:
    return {"days": cal.get("days") if isinstance(cal.get("days"), dict) else {},
            "confirmed_months": [m for m in cal.get("confirmed_months") or [] if isinstance(m, str)]
            if isinstance(cal.get("confirmed_months"), list) else []}


def context_of(day: str, cal: dict) -> str | None:
    """Contexto laboral con la regla de la app (shift_calendar.resolve_day): TN, MT, post-TN o libre.

    Un MT tras un TN sigue siendo MT; un día de un mes sin confirmar es desconocido (None) y no cuenta como libre.
    """
    from .shift_calendar import resolve_day
    try:
        label = resolve_day(day, _cal(cal))["label"]
    except (TypeError, ValueError, KeyError):
        return None
    return {"free": "libre", "TN": "TN", "MT": "MT", "M": "M", "post-TN": "post-TN"}.get(label)


CONTEXT_LABEL = {"TN": "días de TN", "post-TN": "días post-TN", "MT": "días de MT", "libre": "días libres"}


def normal_range(rows: list[dict], key: str, today: str, cal: dict | None = None) -> dict | None:
    """Rango habitual (p10–p90 y mediana) de los días previos a hoy en la misma serie; y el del mismo turno si hay ≥ 5."""
    prev = [r for r in rows if r.get("date") and r["date"] < today and _fnum(r.get(key)) is not None]
    xs = [r[key] for r in prev]
    if len(xs) < MIN_N:
        return None
    out = {"n": len(xs), "p10": _quantile(xs, 0.1), "p50": _quantile(xs, 0.5), "p90": _quantile(xs, 0.9)}
    if cal:
        ctx = context_of(today, cal)
        same = [r[key] for r in prev if ctx and context_of(r["date"], cal) == ctx]
        if ctx and len(same) >= MIN_CONTEXT:
            out["context"] = {"label": CONTEXT_LABEL[ctx], "n": len(same), "p50": _quantile(same, 0.5)}
    return out


def verdict(value, rng: dict | None, higher_is_better: bool) -> tuple[str, str]:
    """(clase, texto) de un valor frente a su rango habitual."""
    if _fnum(value) is None or not rng:
        return "na", "sin referencia suficiente"
    if rng["p10"] <= value <= rng["p90"]:
        return "ok", "dentro de lo habitual"
    better = (value > rng["p90"]) == higher_is_better
    return ("good", "mejor que lo habitual") if better else ("bad", "peor que lo habitual")


def range_row(name: str, value, unit: str, rng: dict | None, higher_is_better: bool, dec: int = 0) -> str:
    cls, txt = verdict(value, rng, higher_is_better)
    if rng and _fnum(value) is not None:
        lo = min(rng["p10"], value)
        hi = max(rng["p90"], value)
        pad = (hi - lo) * 0.15 or 1
        lo, hi = lo - pad, hi + pad
        pos = lambda v: (v - lo) / (hi - lo) * 100  # noqa: E731
        track = (f'<span class="rr-t"><em style="left:{pos(rng["p10"]):.1f}%;width:{pos(rng["p90"]) - pos(rng["p10"]):.1f}%"></em>'
                 f'<b class="rr-m" style="left:{pos(rng["p50"]):.1f}%"></b><i class="rr-d {cls}" style="left:{pos(value):.1f}%"></i></span>')
        ref = f'habitual {num(rng["p10"], dec)}–{num(rng["p90"], dec)} · mediana {num(rng["p50"], dec)} · {rng["n"]} días'
        if rng.get("context"):
            c = rng["context"]
            ref += f' · tus {esc(c["label"])}: {num(c["p50"], dec)} ({c["n"]})'
    else:
        track, ref = '<span class="rr-t empty"></span>', "aún no hay suficientes días para un rango habitual"
    return (f'<div class="rr"><div class="rr-h"><span class="rr-n">{esc(name)}</span><span class="rr-v">{num(value, dec)}'
            f'<small>{esc(unit)}</small></span><span class="rr-s {cls}">{esc(txt)}</span></div>{track}<p class="rr-r">{ref}</p></div>')


def complete_weeks(sessions: list[dict], today: str, n: int = 4) -> list[dict]:
    """Semanas lunes–domingo completas dentro de la ventana de sesiones, con sRPE, sesiones y días entrenados."""
    t = _date.fromisoformat(today)
    this_monday = t - timedelta(days=t.weekday())
    dated = [s for s in sessions if isinstance(s, dict) and _iso(s.get("date")) and not s.get("removed")]
    first = min((_iso(s["date"]) for s in dated), default=None)
    out = []
    for i in range(n, 0, -1):
        mon = this_monday - timedelta(days=7 * i)
        sun = mon + timedelta(days=6)
        if not first or mon.isoformat() < first:
            continue  # semana no cubierta entera por los datos
        ws = [s for s in dated if mon.isoformat() <= _iso(s["date"]) <= sun.isoformat()]
        out.append({"monday": mon.isoformat(), "sessions": len(ws), "days": len({_iso(s["date"]) for s in ws}),
                    "srpe": round(sum(s.get("srpe") or 0 for s in ws)),
                    "hard": sum(1 for s in ws if (_fnum(s.get("rpe")) or 0) >= 8)})
    return out


# ---------------------------------------------------------------- bloques

def card(title: str, body: str, sub: str = "", cls: str = "", ident: str = "") -> str:
    return (f'<section class="card {cls}"{f" id={chr(34)}{ident}{chr(34)}" if ident else ""}><h2>{esc(title)}</h2>'
            + (f'<p class="sub">{sub}</p>' if sub else "") + body + "</section>")


def takeaway(text: str, cls: str = "") -> str:
    return f'<p class="tk {cls}">{text}</p>'


# V9.18: piezas de la pestaña «Hoy» compacta (anillo, tira semanal, indicadores con tendencia)
ZCOL = {"ok": "var(--ok)", "warn": "var(--warn)", "bad": "var(--bad)"}


def ring(score, zcls: str) -> str:
    v = _fnum(score)
    if v is None:
        return ""
    r, c = 40, 2 * 3.14159 * 40
    col = ZCOL.get(zcls, "var(--text-3)")
    return (f'<svg class="ring" viewBox="0 0 100 100" role="img" aria-label="Recuperación {num(v)} de 100">'
            f'<circle cx="50" cy="50" r="{r}" fill="none" stroke="var(--surface-2)" stroke-width="10"></circle>'
            f'<circle cx="50" cy="50" r="{r}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" '
            f'stroke-dasharray="{c * max(0, min(v, 100)) / 100:.1f} {c:.1f}" transform="rotate(-90 50 50)"></circle>'
            f'<text x="50" y="54" text-anchor="middle" class="ring-v">{num(v)}</text>'
            f'<text x="50" y="70" text-anchor="middle" class="ring-l">de 100</text></svg>')


def spark(vals: list, rng: dict | None) -> str:
    """Línea de los últimos días sobre la banda habitual (p10–p90); el último punto es hoy."""
    pts = [(i, _fnum(v)) for i, v in enumerate(vals)]
    ys = [y for _, y in pts if y is not None] + ([rng["p10"], rng["p90"]] if rng else [])
    if len([1 for _, y in pts if y is not None]) < 2 or not ys:
        return '<span class="spk empty"></span>'
    w, h, n = 110, 34, max(len(vals) - 1, 1)
    lo, hi = min(ys), max(ys)
    pad = (hi - lo) * 0.12 or 1
    lo, hi = lo - pad, hi + pad
    X = lambda i: 4 + i * (w - 8) / n  # noqa: E731
    Y = lambda v: h - 3 - (v - lo) / (hi - lo) * (h - 6)  # noqa: E731
    band = (f'<rect x="0" y="{Y(rng["p90"]):.1f}" width="{w}" height="{Y(rng["p10"]) - Y(rng["p90"]):.1f}" rx="4" class="spk-b"></rect>'
            if rng else "")
    line = " ".join(f"{X(i):.1f},{Y(y):.1f}" for i, y in pts if y is not None)
    last = next(((i, y) for i, y in reversed(pts) if y is not None), None)
    dot = f'<circle cx="{X(last[0]):.1f}" cy="{Y(last[1]):.1f}" r="3.5" class="spk-d"></circle>' if last else ""
    return (f'<svg class="spk" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true">{band}'
            f'<polyline points="{line}" class="spk-l"></polyline>{dot}</svg>')


def trend_row(name: str, value, unit: str, rng: dict | None, higher_is_better: bool, last7: list, dec: int = 0) -> str:
    cls, txt = verdict(value, rng, higher_is_better)
    return (f'<div class="tx"><div class="tx-n"><b>{esc(name)}</b><span class="rr-s {cls}">{esc(txt)}</span></div>'
            f'{spark(last7, rng)}<div class="tx-v">{num(value, dec)}<small>{esc(unit)}</small></div></div>')


def _ses(n, zero: str = "sin sesiones") -> str:
    n = _fnum(n) or 0
    return zero if not n else ("1 sesión" if n == 1 else f"{num(n)} sesiones")


def _week_bars(weeks: list[dict]) -> str:
    if not weeks:
        return '<p class="muted">Aún no hay semanas completas en la ventana de datos.</p>'
    hi = max((w.get("total", w.get("srpe")) or 0) for w in weeks) or 1
    rows = ""
    for w in weeks:
        m = _date.fromisoformat(w["monday"])
        off = w.get("official", w.get("srpe")) or 0
        est = w.get("estimated") or 0
        rows += (f'<div class="wk"><span class="wk-l">{m.day} {MES[m.month - 1]}</span><span class="wk-t"><i style="width:{off / hi * 100:.1f}%"></i>'
                 f'<i class="est" style="width:{est / hi * 100:.1f}%"></i></span><span class="wk-v">{num(off + est)}</span>'
                 f'<span class="wk-s">{_ses(w["sessions"])} · {w["days"]} días · {w["hard"]} con RPE ≥ 8'
                 + (f' · {num(est)} estimada' if est else "") + '</span></div>')
    return (f'<div class="wks">{rows}</div><p class="legend"><span><i class="sw s1b"></i>con RPE (sRPE)</span>'
            '<span><i class="sw estb"></i>estimada (sin RPE)</span></p>')


def _metcon_compare(m: dict) -> str:
    sim = (m.get("similar") or [None])[0]
    if not sim:
        return ""

    def res(c):
        t = next((x.split(" ", 1)[1] for x in c.get("timing") or [] if isinstance(x, str) and x.startswith("Oficial ")), None)
        return t or str(c.get("result") or "—").split(" · ")[0]
    head = ("Mismo WOD que el " if sim.get("repeat") else "Parecido al ") + ddmm(sim.get("date"))
    return (f'<div class="cmp"><p class="cmp-h">{head} · comparten {esc(", ".join(sim.get("shared") or []))}</p>'
            f'<div class="cmp-g"><span></span><b>Este</b><b>{ddmm(sim.get("date"))}</b>'
            f'<span>Formato</span><span>{esc(m.get("format") or "—")}</span><span>{esc(sim.get("format") or "—")}</span>'
            f'<span>Resultado</span><span>{esc(res(m))}</span><span>{esc(res(sim))}</span>'
            f'<span>RPE</span><span>{num(m.get("rpe"), 1)}</span><span>{num(sim.get("rpe"), 1)}</span></div></div>')


def _metcon_estimate(m: dict, score: dict | None) -> str:
    """V9.66: lo que se habría estimado para ese WOD solo con los anteriores."""
    from .training_blocks import clip
    r = next((x for x in (score or {}).get("rows") or [] if x.get("date") == m.get("date") and clip(x.get("title"), 90) == m.get("title")), None)
    if not r or not r.get("estimate"):
        return ""
    v = r.get("faster_pct") or 0
    how = ", lo estimado" if not v else f"; un {abs(v)} % más {'rápido' if v > 0 else 'lento'}"
    return (f'<p class="muted">Estimado con tus WOD anteriores: <b>{esc(r["estimate"])}</b> ({esc(r["range"])}). '
            f'Resultado: <b>{esc(r["result"])}</b>{how}.</p>')


# V9.70: artefacto privado del atleta en Claude; el código está en calculadora/. Solo se le abre a él.
CALCULATOR_URL = "https://claude.ai/artifact/LRKXGKsy4vTHJuRtZKwpjZ"


def calculator_link(text: str) -> str:
    return f'<a class="calc" href="{CALCULATOR_URL}" target="_blank" rel="noopener">{esc(text)}</a>'


def wod_estimate_details(s: dict | None) -> str:
    """V9.66: marcador de aciertos de la estimación de WOD, plegado bajo la lista."""
    s = s if isinstance(s, dict) else {}
    if not s.get("rows"):
        return f'<p class="muted">{esc(s["text"])}</p>' if s.get("text") else ""
    def pct(v):
        return "=" if not v else f'{"+" if v > 0 else "−"}{abs(v)}&nbsp;%'

    def short(x):
        return esc(str(x or "—").removeprefix("sin terminar, "))
    rows = "".join(
        f'<tr><th>{r["date"][8:]}/{r["date"][5:7]}</th><td>{short(r.get("estimate"))}</td><td>{short(r.get("result"))}</td>'
        f'<td{"" if r.get("hit") else " class=bad"}>{pct(r.get("faster_pct"))}</td></tr>' for r in s["rows"][:8])
    unknown = ", ".join(esc(x) for x in s.get("unknown") or [])
    c = s.get("clean") or {}
    clean = (f'{c["n"]} WOD, {c["mae_pct"]} % de error y {c["inside"]} dentro del rango' if c.get("n") else "aún sin WOD")
    return ('<details class="det"><summary>¿Acierta la estimación de los WOD?</summary>'
            + takeaway(f'Falla un <b>{num(s["mae_pct"])} %</b> de media en {s["n"]} WOD; <b>{s["inside"]}</b> quedaron dentro del rango.', "ok")
            + (f'<p class="alert info">No sé cuánto tardas en: <b>{unknown}</b>. Esos WOD no cuentan; dímelo en el chat.</p>' if unknown else "")
            + f'<table class="tbl"><tr><th>Día</th><th>Estimado</th><th>Hiciste</th><th>Ritmo</th></tr>{rows}</table>'
            f'<p class="muted">Ritmo: cuánto más rápido (+) o más lento (−) de lo estimado; en rojo, fuera del rango. Rondas o repeticiones en un '
            f'WOD por tiempo: no se terminaba. Cada WOD se estima solo con los anteriores, con lo que tardas en cada movimiento, descansos '
            f'incluidos. Usando solo WOD parecidos fallaría un {num(s["similar_mae_pct"])} %. No entran EMOM ni intervalos; los de parejas se estiman aparte, en la calculadora.</p>'
            f'<p class="muted">El método se fijó el 22/12 conociendo ya esos WOD. Prueba limpia, desde el {ddmm(s.get("clean_from"))}: {clean}. '
            f'Para estimar uno nuevo, usa la {calculator_link("calculadora")} o manda la foto de la pizarra al chat.</p></details>')


def lift_estimate_card(s: dict | None) -> str:
    """V9.67: marcador de aciertos de la estimación de cargas de halterofilia."""
    from .lift_estimate import label, n_blocks
    s = s if isinstance(s, dict) else {}
    if not s.get("text"):
        return ""
    title, sub = "¿Acierta la estimación de halterofilia?", "carga de la última serie de cada bloque, a tu esfuerzo habitual"
    if not s.get("n"):
        return card(title, f'<p class="muted">{esc(s["text"])}</p>', sub)

    def pct(v):
        return "=" if not v else f'{"+" if v > 0 else "−"}{abs(v)}&nbsp;%'
    rows = "".join(
        f'<tr><th>{esc(label(r["key"]))} <span style="white-space:nowrap">{esc(r["scheme"])}</span>'
        f'<br><small>{r["date"][8:]}/{r["date"][5:7]}{"" if r["seen"] else " · primera vez"}</small></th>'
        f'<td>{num(r["estimate"], 1)}<br><small>{r["low"]}–{r["high"]}</small></td><td>{esc(r["result"])}</td>'
        f'<td{"" if r["hit"] else " class=bad"}>{pct(r["diff_pct"])}</td></tr>' for r in s["rows"][:8])
    c, again, new = s["clean"], s["repeat"], s["new"]
    clean = f'{n_blocks(c["n"])}, {c["mae_pct"]} % de error y {c["inside"]} dentro del rango' if c["n"] else "aún sin sesiones"
    return card(title, takeaway(f'Falla un <b>{num(s["mae_pct"])} %</b> de media (unos {num(s["mae_kg"])} kg) en {n_blocks(s["n"])}; '
                                f'<b>{s["inside"]}</b> quedaron dentro del rango.', "ok")
                + '<details class="det"><summary>Ver los últimos bloques</summary>'
                f'<table class="tbl"><tr><th>Bloque</th><th>Estimado</th><th>Hiciste</th><th>Dif.</th></tr>{rows}</table>'
                '<p class="muted">Kilos de la última serie, con su rango. Dif.: cuánto más (+) o menos (−) de lo estimado; en rojo, fuera del rango. '
                f'Cada bloque se estima solo con las sesiones anteriores. Sabiendo el RPE fallaría un {num(s["known_mae_pct"])} %'
                + (f'; repitiendo la carga de la última vez, un {num(again["last_mae_pct"])} %' if again["n"] else "")
                + (f'. La primera vez que haces un movimiento o un complex falla más: un {num(new["mae_pct"])} %, y no cuenta en la media' if new["n"] else "")
                + '. No predice tu máximo.</p>'
                f'<p class="muted">El método se fijó el 22/12 conociendo ya esas sesiones. Prueba limpia, desde el {ddmm(s["clean_from"])}: {clean}. '
                f'Para estimar una nueva, usa la {calculator_link("calculadora")} o manda la foto de la pizarra al chat.</p></details>', sub)


def _spark(points: list[tuple[str, float]], w: int = 160, h: int = 40) -> str:
    pts = [(d, v) for d, v in points if _iso(d) and _fnum(v) is not None]
    if len(pts) < 2:
        return ""
    vs = [v for _, v in pts]
    lo, hi = min(vs), max(vs)
    rng = (hi - lo) or 1
    xs = [i / (len(pts) - 1) * (w - 8) + 4 for i in range(len(pts))]
    ys = [h - 6 - (v - lo) / rng * (h - 12) for v in vs]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys, strict=True))
    return (f'<svg class="spark" viewBox="0 0 {w} {h}" role="img"><polyline class="ln s1" points="{line}"/>'
            f'<circle class="dot s1" cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3"/></svg>')


def _pick(flat: dict | None, *suffixes: str):
    """Primer valor cuyo nombre de campo (última parte de la ruta) coincide con alguno de los sufijos, sin distinguir mayúsculas."""
    if not isinstance(flat, dict):
        return None
    for suf in suffixes:
        for k, v in flat.items():
            if str(k).rsplit(".", 1)[-1].lower() == suf.lower() and v not in (None, ""):
                return v
    return None


def _hms(sec) -> str:
    sec = _fnum(sec)
    if sec is None or sec <= 0:
        return "—"
    sec = int(round(sec))
    h, m, s_ = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s_:02d}" if h else f"{m}:{s_:02d}"


def garmin_performance(ext: dict) -> list[tuple[str, str, str]]:
    """(métrica, valor, detalle) de lo que Garmin publica en su panel de rendimiento; solo lo que haya llegado."""
    ts = ext.get("training_status") or {}
    pf = ext.get("performance") if isinstance(ext.get("performance"), dict) else {}
    out = []
    vo2 = _pick(ts, "vo2MaxPreciseValue", "vo2MaxValue")
    if _fnum(vo2) is not None:
        out.append(("VO₂ máx.", num(vo2, 1), "estimación de Garmin"))
    fa = _pick(pf.get("fitness_age"), "fitnessAge") or _pick(ts, "fitnessAge")
    ca = _pick(pf.get("fitness_age"), "chronologicalAge")
    if _fnum(fa) is not None:
        ach = _pick(pf.get("fitness_age"), "achievableFitnessAge")
        det = [f"edad real {num(ca)}"] if _fnum(ca) is not None else []
        if _fnum(ach) is not None:
            det.append(f"alcanzable {num(ach, 1)}")
        out.append(("Edad física", num(fa, 1), " · ".join(det)))
    es = _pick(pf.get("endurance_score"), "overallScore", "enduranceScore")
    if _fnum(es) is not None:
        cls = _pick(pf.get("endurance_score"), "classification")
        out.append(("Resistencia (Endurance Score)", num(es), f"clase {esc(cls)}" if cls not in (None, "") else ""))
    hs = _pick(pf.get("hill_score"), "overallScore", "hillScore")
    if _fnum(hs) is not None:
        out.append(("Cuestas (Hill Score)", num(hs), ""))
    rp = pf.get("race_predictions")
    races = [(n, _pick(rp, k)) for n, k in (("5 km", "time5K"), ("10 km", "time10K"), ("Media", "timeHalfMarathon"), ("Maratón", "timeMarathon"))]
    races = [(n, v) for n, v in races if _fnum(v)]
    if races:
        out.append(("Predicción de carrera", " · ".join(f"{n} {_hms(v)}" for n, v in races[:2]), " · ".join(f"{n} {_hms(v)}" for n, v in races[2:])))
    lt = _pick(pf.get("lactate_threshold"), "heartRate", "lactateThresholdHeartRate", "hrValue")
    if _fnum(lt) is not None:
        out.append(("Umbral de lactato", f"{num(lt)} lpm", "carrera"))
    ftp, pw = _pick(pf.get("lactate_threshold"), "functionalThresholdPower"), _pick(pf.get("lactate_threshold"), "powerToWeight")
    if _fnum(ftp) is not None:
        out.append(("Potencia umbral (carrera)", f"{num(ftp)} W", f"{num(pw, 1)} W/kg" if _fnum(pw) is not None else ""))
    dts = ext.get("daily_training_status") or {}
    acute, chronic = _pick(dts, "dailyTrainingLoadAcute"), _pick(dts, "dailyTrainingLoadChronic")
    if _fnum(acute) is not None:
        ratio = _pick(dts, "dailyAcuteChronicWorkloadRatio")
        stt = {"OPTIMAL": "óptimo", "HIGH": "alto", "VERY_HIGH": "muy alto", "LOW": "bajo"}.get(str(_pick(dts, "acwrStatus") or "").upper(), "")
        det = [f"crónica {num(chronic)}"] if _fnum(chronic) is not None else []
        if _fnum(ratio) is not None:
            det.append(f"ratio {num(ratio, 1)}" + (f" ({stt})" if stt else ""))
        out.append(("Carga aguda (7 d)", num(acute), " · ".join(det)))
    lb = ext.get("four_week_load_balance") or {}
    parts = []
    for name, key in (("aeróbica baja", "monthlyLoadAerobicLow"), ("aeróbica alta", "monthlyLoadAerobicHigh"), ("anaeróbica", "monthlyLoadAnaerobic")):
        v, lo, hi = _pick(lb, key), _pick(lb, key + "TargetMin"), _pick(lb, key + "TargetMax")
        if _fnum(v) is not None:
            tag = " ↑" if _fnum(hi) is not None and _fnum(v) > _fnum(hi) else " ↓" if _fnum(lo) is not None and _fnum(v) < _fnum(lo) else ""
            parts.append(f"{name} {num(v)}" + (f" ({num(lo)}–{num(hi)})" if _fnum(lo) is not None and _fnum(hi) is not None else "") + tag)
    if parts:
        ph = re.sub(r"_\d+$", "", str(_pick(lb, "trainingBalanceFeedbackPhrase") or "")).upper()
        es_ph = {"BALANCED": "Equilibrado", "ANAEROBIC_FOCUS": "Enfoque anaeróbico", "AEROBIC_HIGH_FOCUS": "Enfoque aeróbico alto",
                 "AEROBIC_LOW_FOCUS": "Enfoque aeróbico bajo", "ANAEROBIC_SHORTAGE": "Falta anaeróbica", "AEROBIC_HIGH_SHORTAGE": "Falta aeróbica alta",
                 "AEROBIC_LOW_SHORTAGE": "Falta aeróbica baja"}.get(ph, ph.replace("_", " ").lower().capitalize() or "—")
        out.append(("Enfoque de carga (4 sem.)", esc(es_ph), " · ".join(parts)))
    rt = (ext.get("recovery_time") or {}).get("hours")
    if _fnum(rt) is not None:
        out.append(("Tiempo de recuperación", f"{num(rt)} h", "según Garmin"))
    hv = ext.get("hrv_status") or {}
    if _fnum(hv.get("last_night_avg")) is not None:
        hst = {"BALANCED": "Equilibrado", "UNBALANCED": "Desequilibrado", "LOW": "Bajo", "POOR": "Bajo"}.get(str(hv.get("status") or "").upper(), esc(hv.get("status") or ""))
        out.append(("Estado VFC", hst or "—", f'noche {num(hv.get("last_night_avg"))} ms · semana {num(hv.get("weekly_avg"))} ms'))
    im = pf.get("intensity_minutes")
    goal = _pick(im, "weekGoal", "weeklyGoal")
    mod = _pick(im, "weeklyModerate", "moderateMinutes", "moderateValue")
    vig = _pick(im, "weeklyVigorous", "vigorousMinutes", "vigorousValue")
    if _fnum(mod) is not None or _fnum(vig) is not None:
        tot = (_fnum(mod) or 0) + 2 * (_fnum(vig) or 0)
        out.append(("Minutos de intensidad", num(tot), (f"objetivo {num(goal)} · " if _fnum(goal) else "") + "moderados + 2 × vigorosos"))
    st = _pick(ts, "trainingStatusFeedbackPhrase")
    if st:
        key = re.sub(r"_\d+$", "", str(st)).upper()
        es_st = {"PRODUCTIVE": "Productivo", "MAINTAINING": "Mantenimiento", "RECOVERY": "Recuperación", "UNPRODUCTIVE": "Improductivo",
                 "DETRAINING": "Pérdida de forma", "OVERREACHING": "Sobrecarga", "PEAKING": "En pico", "STRAINED": "Exigido",
                 "NO_STATUS": "Sin estado"}.get(key, key.replace("_", " ").lower().capitalize())
        out.append(("Estado de entrenamiento", esc(es_st), "según Garmin"))
    return out


def naps_line(root, today: str) -> str:
    """V9.6: siestas de hoy según Garmin. Se muestran aparte: no suman al sueño ni a la recuperación."""
    try:
        day = (json.loads((Path(root) / "garmin_sleep_history.json").read_text(encoding="utf-8")).get("days") or {}).get(today) or {}
    except (OSError, ValueError, AttributeError):
        return ""
    naps = [x for x in day.get("naps") or [] if isinstance(x, dict) and x.get("minutes")]
    if not naps:
        return ""
    parts = [f'{hhmm(x.get("start_local"))} → {hhmm(x.get("end_local"))} ({int(x["minutes"]) // 60} h {int(x["minutes"]) % 60:02d} min)'
             if x["minutes"] >= 60 else f'{hhmm(x.get("start_local"))} → {hhmm(x.get("end_local"))} ({int(x["minutes"])} min)' for x in naps]
    return ('<p class="muted">Siesta' + ("s" if len(naps) > 1 else "") + " de hoy: " + esc("; ".join(parts))
            + ". Va aparte: no suma al sueño de la noche ni cambia la recuperación.</p>")


def longterm_card(root, today: str) -> str:
    """V9.4: medianas mensuales desde marzo (historial largo + daily.csv). Describe la evolución; no decide nada."""
    months = lh.monthly(root)
    cur = (today or "")[:7]

    def mlabel(k: str) -> str:
        return MES[int(k[5:7]) - 1] + (" (en curso)" if k == cur else "")

    rows = ""
    for f, name, unit, dec, higher in lh.METRICS:
        pts = [(m["month"], m[f]) for m in months if m.get(f) is not None]
        if len(pts) < 2:
            continue
        first, last = pts[0], pts[-1]
        delta = last[1] - first[1]
        better = None if round(delta, dec) == 0 else (delta > 0) == higher
        chg = (f'<span class="{"up" if better else "down"}">{"+" if delta > 0 else ""}{num(delta, dec)} '
               f'{"mejor" if better else "peor" if better is False else ""}</span>') if better is not None else '<span class="down">igual</span>'
        rows += (f'<div class="mx1"><div><b>{esc(name)}</b><small>{esc(mlabel(first[0]))} → {esc(mlabel(last[0]))} · mediana mensual</small></div>'
                 + _spark([(k + "-15", v) for k, v in pts]) + f'<div class="mx1-v">{num(last[1], dec)}{(" " + unit) if unit else ""}{chg}</div></div>')
    if not rows:
        return card("¿Cómo he cambiado mes a mes?",
                    '<p class="muted">Aparecerá cuando se descargue el historial largo de Garmin (al menos dos meses con datos).</p>')
    head = "".join(f"<th>{esc(n)}</th>" for _, n, *_ in lh.METRICS[:4])
    body = "".join(f'<tr><td>{esc(MES[int(m["month"][5:7]) - 1])} {m["month"][2:4]}</td>'
                   + "".join(f"<td>{num(m.get(f), d)}</td>" for f, _, _, d, _ in lh.METRICS[:4]) + f'<td>{m["days"]}</td></tr>'
                   for m in months if any(m.get(f) is not None for f, *_ in lh.METRICS))
    first_m = next((m["month"] for m in months if any(m.get(f) is not None for f, *_ in lh.METRICS)), None)
    return card("¿Cómo he cambiado mes a mes?", rows
                + f'<details><summary>Mes a mes</summary><table class="tbl"><thead><tr><th>Mes</th>{head}<th>días</th></tr></thead><tbody>{body}</tbody></table></details>'
                + f'<p class="muted">Mediana de cada mes con al menos {lh.MIN_DAYS_PER_MONTH} días con dato; el sueño solo cuenta noches. '
                  'El cambio compara el primer mes con el último; describe, no prueba causa.</p>',
                f"desde {MES[int(first_m[5:7]) - 1]} {first_m[:4]}" if first_m else "")


# ---------------------------------------------------------------- página

def render(root: str | Path, result: dict, extras: dict | None = None) -> str:
    root, ex = Path(root), extras or {}
    today = _iso(result.get("date"))
    if not today:
        raise ValueError("resultado sin fecha")
    ready = _load(root, "report_ready.json")
    ra = _load(root, "recovery_assessment.json")
    aa = _load(root, "advanced_analytics.json")
    ext = _day(_load(root, "garmin_extended.json").get("days"), today)
    bb = _day(_load(root, "garmin_body_battery.json").get("days"), today)
    st = _day(_load(root, "garmin_stress.json").get("days"), today)
    cf, cal = _load(root, "crossfit_insights.json"), _load(root, "shift_calendar.json")
    dec = result.get("decision") or {}
    gd = dec.get("guidance") if isinstance(dec.get("guidance"), dict) else {}
    zone = dec.get("zone")
    zc = ZONE.get(zone or "", ("—", "na"))
    trend = [dict(r, date=_iso(r.get("date"))) for r in result.get("trend_28d") or [] if isinstance(r, dict) and _iso(r.get("date"))]
    tday = next((r for r in trend if r["date"] == today), {})
    cur = ra.get("current") or {}
    sess = _sessions_today(cf, result, today)
    survey = sn.load(root)
    s_by = sn.by_date(survey, today)
    m_by = sn.morning_by_date(survey)  # V9.62: cómo dices que te levantas (0–10)
    m_rec = sn.recovery(m_by.get(today))
    an = sn.analysis(survey, today, trend, zone)
    zhist = dsc.zone_history(survey, today)  # V9.7: molestias por zona
    an["observations"] = (an.get("observations") or []) + dsc.observation(zhist)
    t = _date.fromisoformat(today)
    # criterio sobre el historial completo (V9.1)
    hist = co.load_sessions(root)
    est_ratio = co.srpe_trimp_ratio(hist)
    weeks = co.complete_weeks(co.with_estimate(hist, est_ratio), today)
    dl = co.deload(weeks)
    ptn_months = co.post_tn_months(co.load_daily(root), hist, lambda d: context_of(d, cal))
    ptn = co.post_tn_today(ptn_months)
    is_post_tn = context_of(today, cal) == "post-TN"
    alerts = ""
    if is_post_tn:
        alerts += ('<div class="alert warn"><b>Hoy es día post-TN.</b> '
                   + (f'En tus días post-TN la recuperación media es {num(ptn["score"])} ({ptn["days"]} días; el resto, {num(ptn["rest_score"])}) '
                      f'y entrenas a RPE {num(ptn["rpe"], 1)} ({ptn["rpe_sessions"]} sesiones). ' if ptn else "")
                   + 'Primero duerme. Si entrenas, manda el color de hoy: adapta la carga y el ritmo.</div>')

    # =================== HOY
    agree = {"total": "modelos de acuerdo", "partial": "modelos en parte de acuerdo"}.get(dec.get("agreement"), "")
    hero = (f'<section class="card hero z-{zc[1]}"><div class="hero-r">{ring(ra.get("score"), zc[1])}<div class="hero-m">'
            f'<span class="pill {zc[1]}">{esc(zc[0])}</span><p class="eyebrow">Qué hacer hoy</p><h2>{esc(gd.get("label") or "—")}</h2>'
            f'<p class="hero-l">RPE máx. <b>{num(gd.get("rpe_max"))}</b> · volumen <b>{esc(gd.get("volume") or "—")}</b>'
            + (f' · {esc(agree)}' if agree else "") + '</p></div></div>'
            f'<p>{esc(gd.get("text") or "")}</p>'
            + "".join(f'<p class="muted">{esc(x)}</p>' for x in dec.get("divergence") or [] if "híbrido" in str(x) or str(x).startswith("Aviso"))
            + board_html(dec, gd) + f'<p class="calc-p">{calculator_link("Estimar la pizarra con la calculadora")}</p></section>')
    # V9.69: lo que siga doliendo al entrenar, con lo que hay que adaptar de la pizarra
    zsess = dsc.sessions_from(cf, result.get("sessions_28d") or [])
    pains = dsc.open_pain(survey, today, zsess)
    hero += pain_html(pains)

    # récords (los usa «Mis récords» en Progreso)
    try:
        from . import pr_records as _rec
        recs = _rec.load(root)
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("web:records", exc)
        recs = []
    n_new = sum(len(r["recent_prs"]) for r in recs)
    # cómo estás frente a tu normal (misma serie que el valor de hoy)
    rows_norm = [
        range_row("HRV", tday.get("hrv_ms"), " ms", normal_range(trend, "hrv_ms", today, cal), True),
        range_row("FC en reposo", tday.get("resting_hr"), " lpm", normal_range(trend, "resting_hr", today, cal), False),
        range_row("Sueño", tday.get("sleep_hours"), " h", normal_range(trend, "sleep_hours", today, cal), True, 1),
        range_row("Puntuación de sueño", tday.get("sleep_score"), "", normal_range(trend, "sleep_score", today, cal), True),
    ]
    last7 = [(t - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    by_d = {r["date"]: r for r in trend}
    series = lambda k: [(by_d.get(d) or {}).get(k) for d in last7]  # noqa: E731
    rows_tr = [
        trend_row("VFC", tday.get("hrv_ms"), " ms", normal_range(trend, "hrv_ms", today, cal), True, series("hrv_ms")),
        trend_row("FC en reposo", tday.get("resting_hr"), " lpm", normal_range(trend, "resting_hr", today, cal), False, series("resting_hr")),
        trend_row("Sueño", tday.get("sleep_hours"), " h", normal_range(trend, "sleep_hours", today, cal), True, series("sleep_hours"), 1),
        trend_row("Puntuación sueño", tday.get("sleep_score"), "", normal_range(trend, "sleep_score", today, cal), True, series("sleep_score")),
    ]
    zmap = {"green": "ok", "yellow": "warn", "red": "bad"}
    sr = [_fnum((by_d.get(d) or {}).get("srpe")) or 0 for d in last7]
    top = max(sr) or 1
    cells = ""
    for d, v in zip(last7, sr, strict=True):
        dd = _date.fromisoformat(d)
        ctx = context_of(d, cal)
        sh = ctx if ctx in ("TN", "MT", "M") else ("post" if ctx == "post-TN" else "—" if ctx == "libre" else "?")
        zc_d = zmap.get((by_d.get(d) or {}).get("decision_zone") or "", "na")
        cells += (f'<div class="wkx-d{" today" if d == today else ""}"><span class="wkx-l">{"LMXJVSD"[dd.weekday()]} {dd.day}</span>'
                  f'<span class="wkx-b"><i style="height:{max(3, round(v / top * 52)) if v else 3}px"{" class=" + chr(34) + "z" + chr(34) if not v else ""}></i></span>'
                  f'<span class="wkx-n">{num(v) if v else "—"}</span><span class="wkx-s s-{esc(sh)}">{esc(sh)}</span>'
                  f'<span class="wkx-z {zc_d}"></span></div>')
    week_card = card("Tu semana", f'<div class="wkx">{cells}</div><p class="muted">7 días: <b>{num(sum(sr))}</b> de sRPE · '
                     'barra = carga del día · debajo, turno y color de la decisión</p>')
    bad = sum(1 for r in rows_norm if 'rr-s bad' in r)
    good = sum(1 for r in rows_norm if 'rr-s good' in r)
    tk = ("Todo dentro de tu rango habitual." if not bad and not good else
          f"{bad} indicador{'es' if bad != 1 else ''} peor que lo habitual." if bad else f"{good} indicador{'es' if good != 1 else ''} mejor que lo habitual.")
    normal_card = card("¿Cómo estás frente a tu normal?", takeaway(esc(tk), "bad" if bad else "ok") + vs_yesterday(ex, result, today) + "".join(rows_tr)
                       + '<details class="det"><summary>Rangos al detalle</summary>' + "".join(rows_norm)
                       + '<p class="legend"><span><i class="sw band"></i>tu rango habitual (10.º–90.º percentil, 28 días)</span>'
                         '<span><i class="sw med"></i>mediana</span><span><i class="sw dot"></i>hoy</span></p></details>',
                       "últimos 7 días · la banda es lo normal para ti; el punto, hoy")

    # carga de 7 días frente a la media semanal de 28 días
    s28 = sum(_fnum(r.get("srpe")) or 0 for r in trend)
    s7 = sum(_fnum(r.get("srpe")) or 0 for r in trend if r["date"] > (t - timedelta(days=7)).isoformat())
    weekly_mean = s28 / 4 if len(trend) >= 28 else None
    ratio = s7 / weekly_mean if weekly_mean else None
    load_body = ""
    if ratio is not None:
        w = min(ratio / 2, 1) * 100
        cls = "ok" if 0.8 <= ratio <= 1.3 else "warn"
        load_body = (takeaway(f'Últimos 7 días: <b>{num(s7)}</b> de sRPE, <b>{num(ratio, 2)}×</b> tu semana media de las 4 últimas ({num(weekly_mean)}).', cls)
                     + f'<div class="ratio"><span class="ratio-t"><em style="left:40%;width:25%"></em><b style="left:50%"></b>'
                       f'<i class="{cls}" style="width:{w:.1f}%"></i></span><span class="ratio-l"><span>0×</span><span>1× tu media</span><span>2×</span></span></div>'
                     + '<p class="muted">La franja marca 0,8–1,3×, una referencia orientativa habitual; no es un límite médico.</p>')
    else:
        load_body = '<p class="muted">Aún no hay 28 días de carga para comparar.</p>'
    week_card = week_card[:-len("</section>")] + load_body + "</section>"  # V9.40: antes, tarjeta aparte «¿Cuánto estás entrenando?»

    # sensaciones
    e_today = s_by.get(today)
    hurt = dsc.pain_by_day(survey, today).get(today) or []  # V9.69
    hurt_chips = "".join(f'<span class="chip-l l{x["level"]}">Dolor al entrenar: {esc(x["label"])} · {esc(x["zona"])}</span>' for x in hurt)
    if e_today:
        chips = "".join(
            f'<span class="chip-l l{sn.level(e_today, k)}">{esc(n)}: {esc(labels[sn.level(e_today, k)])}</span>'
            for k, n, labels in sn.ITEMS if sn.level(e_today, k) is not None)
        zones = ", ".join(esc(z) for z in sn.zones_of(e_today))
        obs = "".join(f'<li class="o-{esc(o["level"])}">{esc(o["text"])}</li>' for o in an.get("observations") or [])
        cal_txt = an.get("calibration") or {}
        sens_body = (f'<div class="wb"><span class="wb-v {"ok" if (an.get("today") or 0) >= 70 else "warn" if (an.get("today") or 0) >= 50 else "bad"}">'
                     f'{num(an.get("today"))}</span><span class="wb-l">índice de bienestar<small>0–100 · solo con la encuesta completa</small></span></div>'
                     f'<div class="chips">{chips}{hurt_chips}</div>' + (f'<p class="zones">📍 {zones}</p>' if zones else "")
                     + (f'<ul class="obs">{obs}</ul>' if obs else "")
                     + (f'<p class="muted">Calibrando tu normalidad: {cal_txt.get("surveys", 0)} de {cal_txt.get("needed", 10)} encuestas previas.</p>'
                        if not cal_txt.get("personal") else ""))
    else:
        sens_body = '<p class="hint">Sin encuesta hoy. Te la mando cuando me dictes el entreno.</p>'
    if e_today:
        worst = sorted(((sn.level(e_today, k), n, labels) for k, n, labels in sn.ITEMS if (sn.level(e_today, k) or 0) >= 2),
                       key=lambda x: -x[0])[:3]
        summary = " · ".join([f'dolor {x["label"].lower()} al entrenar: {x["zona"].lower()}' for x in hurt]
                             + [f"{n.lower()}: {lab[lv].lower()}" for lv, n, lab in worst]) or "sin nada destacable"
        wbv = an.get("today") or 0
        feel_head = (f'<div><h2>¿Cómo te sientes?</h2><p class="muted">{esc(summary)} · toca para ver la encuesta</p></div>'
                     f'<span class="wb-v {"ok" if wbv >= 70 else "warn" if wbv >= 50 else "bad"}">{num(an.get("today"))}</span>')
    else:
        feel_head = '<div><h2>¿Cómo te sientes?</h2><p class="muted">Sin encuesta hoy.</p></div>'
    if m_rec is not None:  # V9.62
        sens_body = (f'<p class="tk">Al despertar te sentías recuperado a un <b>{m_rec} de 10</b>; la app te daba <b>{num(ra.get("score"))}</b> de 100.</p>'
                     + sens_body)
    # V9.39: una sola tarjeta de sensaciones (antes, un resumen arriba y la misma tarjeta otra vez en el detalle)
    feel_short = (f'<details class="card feel-x"><summary class="feel">{feel_head}</summary>'
                  f'<p class="sub">lo que tú dices · no cambia la puntuación de recuperación</p>{sens_body}</details>')

    # hoy y mañana
    lines = "".join(f'<li><span class="s-t">{hhmm(s.get("start_local"))}</span><span class="s-n">{esc(s.get("label") or s.get("name"))}'
                    f'<small>{num(s.get("duration_min"))} min · sRPE {num(s.get("srpe"))}</small></span>'
                    + (f'<span class="pill {"bad" if s["rpe"] >= 9 else "warn" if s["rpe"] >= 7.5 else "ok"}">RPE {num(s["rpe"], 1)}</span>'
                       if _fnum(s.get("rpe")) is not None else '<span class="pill na">sin RPE</span>') + "</li>" for s in sess)
    hours = cal.get("shift_hours") if isinstance(cal.get("shift_hours"), dict) else {}

    def shift(d):
        ctx = context_of(d.isoformat(), cal)
        if ctx in ("TN", "MT", "M"):
            hh = hours.get(ctx) if isinstance(hours.get(ctx), dict) else {}
            return f'<span class="chip strong">{esc(ctx)} {esc(hh.get("start", ""))}–{esc(hh.get("end", ""))}</span>'
        if ctx is None:
            return '<span class="chip">sin confirmar</span>'
        return f'<span class="chip">{"libre tras TN" if ctx == "post-TN" else "libre"}</span>'
    lead = ex.get("ai_lead") or []
    lead_html = f'<p class="lead">{esc(lead[0])}</p>' if lead and isinstance(lead[0], str) else ""
    plan_card = card("Tu margen", lead_html
                     + (f'<ul class="sess-l">{lines}</ul>' if lines else "")
                     + week_plan_html(ex.get("plan")) + forecast_details(ex.get("forecast")) if ex.get("plan") else
                     lead_html + f'<div class="shifts"><div><span class="s-d">Hoy</span>{shift(t)}</div>'
                     f'<div><span class="s-d">Mañana</span>{shift(t + timedelta(days=1))}</div><div><span class="s-d">Pasado</span>{shift(t + timedelta(days=2))}</div></div>',
                     "cuánto apretar en lo que ponga la pizarra · orientativo, por reglas")
    # V9.40: Hoy corto. Lo que antes iba en «Ver todo el detalle» está en su sitio: carga en «Tu semana», molestias en
    # Recuperación, récords en Progreso, los próximos días en «Tu margen», «Esta noche» en el sueño y las señales en los modelos.
    tab_hoy = (hero + alerts + week_card + '<div class="grid">' + normal_card + '<div class="col">' + feel_short + "</div></div>" + plan_card)

    # =================== RECUPERACIÓN
    hyb, pri = aa.get("readiness_hybrid") or {}, aa.get("personal_recovery_index") or {}
    tr = ext.get("training_readiness") or {}

    def zcls(v):
        return "ok" if (v or 0) >= 70 else "warn" if (v or 0) >= 50 else "bad"
    v2, v3 = tday.get("v2_score"), (result.get("readiness") or {}).get("score")
    models = card("¿Qué dicen los modelos?", takeaway(f'Decisión: <b>{esc(zc[0])}</b>.')
                  + bars_h([("Oficial", v2, zcls(v2)), ("Híbrido", hyb.get("score"), zcls(hyb.get("score"))), ("Experimental", v3, zcls(v3)),
                            ("Índice personal", pri.get("score"), "s2"), ("Garmin Readiness", tr.get("score"), "s2")]),
                  "0–100 · deciden oficial y experimental (el más prudente); el híbrido y el resto son referencia")
    sd = ext.get("sleep_detail") or {}
    st_flag = sstages.check(tday.get("sleep_hours"), sd.get("deep_minutes"), sd.get("rem_minutes"))  # V9.7
    sl_rng = normal_range(trend, "sleep_hours", today, cal)
    naps_html = naps_line(root, today)
    sleep = card("¿He dormido lo suficiente?",
                 takeaway(f'{num(tday.get("sleep_hours"), 1)} h ({hhmm(cur.get("sleep_start_local"))} → {hhmm(cur.get("sleep_end_local"))}), '
                          f'{verdict(tday.get("sleep_hours"), sl_rng, True)[1]}.')
                 + naps_html
                 + (f'<p class="alert warn">{esc(st_flag["text"])} {esc(sstages.NOTE)}</p>' if st_flag else
                    stacked([("Profundo", sd.get("deep_minutes"), "c-deep"), ("Ligero", sd.get("light_minutes"), "c-light"),
                             ("REM", sd.get("rem_minutes"), "c-rem"), ("Despierto", sd.get("awake_minutes"), "c-awake")]))
                 + "<h3>14 noches</h3>" + day_bars(trend[-14:], "sleep_hours", w=420, h=160, ref=sl_rng["p50"] if sl_rng else None, ref_label="mediana",
                                                   cls_fn=lambda r: "warn" if (r.get("sleep_score") or 100) < 60 else "s1")
                 + '<p class="muted">Ámbar: puntuación de sueño por debajo de 60.</p>')
    hrv_rng = normal_range(trend, "hrv_ms", today, cal)
    hrv = card("¿Cómo está mi sistema nervioso?",
               takeaway(f'HRV {num(tday.get("hrv_ms"))} ms, {verdict(tday.get("hrv_ms"), hrv_rng, True)[1]}; '
                        f'FC en reposo {num(tday.get("resting_hr"))} lpm, {verdict(tday.get("resting_hr"), normal_range(trend, "resting_hr", today, cal), False)[1]}.')
               + line_chart(trend, [("hrv_ms", "HRV (ms)", "s1"), ("hrv_rolling_ms", "media 7 días", "s3")], band=("hrv_low_ms", "hrv_high_ms"), w=420, h=190)
               + "<h3>FC en reposo y nocturna</h3>" + line_chart(trend, [("resting_hr", "FC reposo", "s2"), ("night_hr", "FC nocturna", "s4")], h=160, w=420),
               "28 días · banda = tu rango normal de HRV")
    dt = ((ex.get("recovery_context") or {}).get("day_types") or {}).get("rows") or []
    dt_rows = "".join(f'<tr><th>{esc(r.get("label"))}</th><td>{num(r.get("score"))}</td><td>{num(r.get("hrv"))}</td><td>{num(r.get("sleep"), 1)}</td>'
                      f'<td>{num(r.get("rpe"), 1)}</td><td>{num(r.get("days"))}</td></tr>' for r in dt if isinstance(r, dict) and r.get("enough"))
    vals = bb.get("bodyBatteryValuesArray") or []
    bbp = _bb_points(vals)
    last_dt = _ms_local(bbp[-1][0]) if bbp else None
    energy = card("¿Cuánta energía me queda?",
                  takeaway(f'Body Battery {num(bbp[-1][1] if bbp else None)} a las {last_dt.strftime("%H:%M") if last_dt else "—"} · '
                           f'estrés medio {num(st.get("avgStressLevel"))}, máximo {num(st.get("maxStressLevel"))}.') + bb_curve(vals, w=420)
                  + '<p class="muted">Última medición sincronizada, no en directo.</p>')
    ptn_rows = "".join(
        f'<tr><th>{MES[int(r["month"][5:7]) - 1]} {r["month"][:4]}</th><td>{num(r["post"]["score"])}</td><td>{num(r["rest"]["score"])}</td>'
        f'<td>{num(r["post"]["rpe"], 1)}</td><td>{num(r["rest"]["rpe"], 1)}</td><td>{r["post"]["days_scored"]} / {r["post"]["sessions"]}</td></tr>' for r in ptn_months)
    # V9.7: molestias por zona, cruzadas con las sesiones que cargan esa zona
    z_html = ""
    zfree = dsc.free_dates(survey, today)
    for g in zhist[:4]:
        ls = dsc.loading_sessions(g["joint"], g["dates"], zsess)
        ctr = dsc.movement_contrast(g["joint"], g["dates"], zfree, zsess)  # V8.19
        ctr_html = ("".join(f'<li><span class="s-n">{esc(c["move"])}<small>antes de {c["pain_days"]} de {c["pain_n"]} días con molestia '
                            f'({c["pain_pct"]} %) frente a {c["free_days"]} de {c["free_n"]} sin molestia ({c["free_pct"]} %)</small></span></li>'
                            for c in ctr))
        items = "".join(f'<li><span class="s-t">{ddmm(x["date"])}</span><span class="s-n">{esc(x["label"])}'
                        f'<small>{esc(", ".join(x["moves"]))}</small></span>'
                        + (f'<span class="pill {"bad" if x["rpe"] >= 9 else "warn" if x["rpe"] >= 7.5 else "ok"}">RPE {num(x["rpe"], 1)}</span>'
                           if _fnum(x.get("rpe")) is not None else '<span class="pill na">sin RPE</span>') + "</li>" for x in ls[:6])
        z_html += (f'<div class="sk"><b>{esc(g["label"])}</b><small>{g["days_7"]} de los últimos 7 días · {g["days_28"]} en 28 · '
                   f'máximo {esc(g["max_label"].lower())} · última {ddmm(g["last"])}'
                   + (f' · {g["unsided_days"]} {"día" if g["unsided_days"] == 1 else "días"} sin indicar lado' if g.get("unsided_days") else "")
                   + '</small>'
                   + "".join(f'<p>Dolor {esc(x["label"])} durante el entreno del {ddmm(x["date"])}'
                             + (f', con {esc(x["move"])}' if x.get("move") else "") + '.</p>' for x in g.get("trained") or [])
                   + (f'<p class="muted">Lo que más se repite antes de los días con molestia (y menos antes de los días sin ella):</p>'
                      f'<ul class="sess-l">{ctr_html}</ul>' if ctr_html else "")
                   + (f'<p class="muted">Sesiones de ese día o de los 2 anteriores que cargan la zona:</p><ul class="sess-l">{items}</ul>' if items else "")
                   + "</div>")
    zone_card = card("¿Dónde tengo molestias?",
                     (takeaway(esc(f'{zhist[0]["label"]}: {zhist[0]["days_7"]} de los últimos 7 días.'),
                               "warn" if zhist[0]["days_7"] >= dsc.PERSISTENT_DAYS or any(p["level"] >= 2 for p in pains) else "ok") + z_html
                      + '<p class="muted">Zonas que marcas en la encuesta o que te duelen al entrenar. Coincidir con una sesión no prueba que la cause.</p>')
                     if zhist else '<p class="muted">Sin molestias por zona en 28 días.</p>', "28 días · lo que dices en la encuesta y al registrar un entreno")
    try:  # V9.39: respiración nocturna (antes solo en el panel antiguo)
        from .legacy_cards import _respiration_html
        resp_card = _respiration_html((ex.get("garmin_insights") or {}).get("respiration"))
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("panel_v9:respiracion", exc)
        resp_card = ""
    models = models[:-len("</section>")] + signals_details(ex) + "</section>"
    sleep = sleep[:-len("</section>")] + tonight_html(ex.get("tonight")) + "</section>"
    shifts_card = card("¿Cómo me afectan los turnos?",
                       (takeaway(f'Tras un TN tu recuperación media es <b>{num(ptn["score"])}</b> ({ptn["days"]} días; resto {num(ptn["rest_score"])}), '
                                 f'pero entrenas a RPE <b>{num(ptn["rpe"], 1)}</b> ({ptn["rpe_sessions"]} sesiones). Esos días, baja la carga y el ritmo de la clase.', "warn")
                        if ptn and (ptn["score"] or 0) < (ptn["rest_score"] or 0) else "")
                       + (('<table class="tbl"><thead><tr><th></th><th>Recup.</th><th>HRV</th><th>Sueño h</th><th>RPE</th><th>días</th></tr></thead>'
                           f'<tbody>{dt_rows}</tbody></table>') if dt_rows else '<p class="muted">Aún no hay días suficientes por turno.</p>')
                       + (('<details class="det"><summary>Tras el turno de noche, mes a mes</summary><table class="tbl"><thead><tr><th>Mes</th><th>Recup. post-TN</th>'
                           f'<th>Recup. resto</th><th>RPE post-TN</th><th>RPE resto</th><th>días / ses.</th></tr></thead><tbody>{ptn_rows}</tbody></table></details>')
                          if ptn_rows else "")
                       + '<p class="muted">Medias por tipo de día (recuperación oficial y RPE de las sesiones con RPE). Describe, no prueba causa.</p>',
                       "recuperación, HRV, sueño y esfuerzo según el turno")
    resp = resp_card.replace('<section class="card', '<section class="card old', 1) if resp_card else ""
    resp_alert = any(x in resp for x in ("rs-alert", "tone-warn", "tone-bad"))  # arriba solo si está alterada
    tab_rec = ((resp if resp_alert else "") + '<div class="grid">' + models + sleep + "</div>" + hrv + '<div class="grid">' + shifts_card + energy + "</div>"
               + zone_card + ("" if resp_alert else resp))

    # =================== ENTRENOS
    wk_tk = ""
    if len(weeks) >= 2:
        a, b = weeks[-1], weeks[-2]
        wk_tk = takeaway(f'Última semana completa: {a["sessions"]} sesiones y {num(a["total"])} de carga; la anterior, {b["sessions"]} y {num(b["total"])}.')
    # V9.69: un dato, no un consejo (antes, además, aviso en Hoy). Cuándo descargar lo decide el atleta.
    dl_txt = ({"due": f'<p class="alert info">Llevas <b>{dl.get("run")} semanas completas</b> sin una ligera (≤ {num(dl.get("threshold"))} de carga, el 70 % de tu media). '
                      'Es un dato para cuando decidas tu descarga.</p>',
               "ok": f'<p class="muted">Última semana ligera (≤ {num(dl.get("threshold"))}): {ddmm(dl.get("last_light")) if dl.get("last_light") else "ninguna en el historial"}. '
                     f'Se señala a partir de {co.HEAVY_RUN} semanas seguidas sin una ligera.</p>'}.get(dl.get("status"), '<p class="muted">Aún no hay 4 semanas completas para valorar la descarga.</p>'))
    ratio_txt = (f'Las sesiones sin RPE se estiman con su TRIMP × {num(est_ratio["ratio"], 1)} (tu relación mediana sRPE/TRIMP en {est_ratio["n"]} sesiones).'
                 if est_ratio else "Aún no hay sesiones suficientes con RPE y TRIMP para estimar la carga de las sesiones sin RPE.")

    def rest_label(r):
        return "D" if r.get("rest_confirmed") else "—"
    train_load = card("¿Cómo se reparte mi carga?",
                      day_bars(trend[-14:], "srpe", label=rest_label, h=170, w=420)
                      + "<h3>Semanas completas (lunes a domingo)</h3>" + wk_tk + _week_bars(weeks) + dl_txt
                      + f'<p class="muted">{ratio_txt}</p>',
                      "sRPE = RPE × minutos (solo sesiones con RPE) · «D» descanso confirmado · «—» sin registro")
    by_day: dict[str, list] = {}
    for s in result.get("sessions_28d") or []:
        if isinstance(s, dict) and _iso(s.get("date")) and _iso(s["date"]) > (t - timedelta(days=7)).isoformat() and not s.get("removed"):
            by_day.setdefault(_iso(s["date"]), []).append(s)
    notes = {}
    for a in cf.get("activities") or []:
        if isinstance(a, dict):
            notes[str(a.get("activity_id"))] = [b.get("notes") for b in a.get("manual_blocks") or [] if isinstance(b, dict) and b.get("notes")]
    curves = (_load(root, "activity_hr_curves.json").get("activities") or {})  # V9.39: curva de FC (antes solo en el panel antiguo)
    days_html = ""
    for d in sorted(by_day, reverse=True):
        items = ""
        for s in sorted(by_day[d], key=lambda x: str(x.get("start_local") or "")):
            rp = s.get("rpe")
            pill = (f'<span class="pill {"bad" if rp >= 9 else "warn" if rp >= 7.5 else "ok"}">RPE {num(rp, 1)}</span>'
                    if _fnum(rp) is not None else '<span class="pill na">sin RPE</span>')
            nt = "".join(f"<p>{esc(n)}</p>" for n in notes.get(str(s.get("id"))) or [])
            items += (f'<details class="sess"><summary><span class="s-t">{hhmm(s.get("start_local"))}</span><span class="s-n">'
                      f'{esc(s.get("label") or s.get("name"))}<small>'
                      + (f'{num(s.get("scored_min"))} min reales · reloj sin grabar el WOD' if s.get("not_fully_recorded") else
                         f'{num(s.get("duration_min"))} min · FC {num(s.get("avg_hr"))}/{num(s.get("max_hr"))}')
                      + f' · sRPE {num(s.get("srpe"))}</small></span>{pill}</summary><div class="s-b">{hr_curve(curves.get(str(s.get("id"))))}'
                      f'{nt or "<p class=muted>Sin detalle.</p>"}</div></details>')
        days_html += f'<h3 class="day-h">{ddmm(d)}</h3>{items}'
    sessions = card("¿Qué he hecho esta semana?", days_html or '<p class="muted">Sin sesiones en 7 días.</p>', "toca una sesión para ver el detalle")
    mets = [m for m in ((ex.get("training_blocks") or {}).get("metcons") or []) if isinstance(m, dict)][:6]
    met_html = "".join(f'<div class="met"><div class="met-h"><b>{esc(m.get("format") or "Metcon")}</b><span>{ddmm(m.get("date"))}</span>'
                       + (f'<span class="pill {"bad" if m["rpe"] >= 9 else "warn" if m["rpe"] >= 7.5 else "ok"}">RPE {num(m["rpe"], 1)}</span>' if _fnum(m.get("rpe")) is not None else "")
                       + ({True: '<span class="pill na">Rx</span>', False: '<span class="pill na">Escalado</span>'}.get(m.get("rx"), ""))
                       + f'</div><p class="met-r">{esc(str(m.get("result") or "—"))}</p>'
                       + _metcon_estimate(m, ex.get("wod_estimate"))
                       + (f'<p class="muted">Te frenó: {esc(" y ".join(m["limiters"]))}.</p>' if m.get("limiters") else "")
                       + (f'<p class="muted">{esc(m.get("note") or "")}'
                          + (f' FC media {num(m["hr"]["average"])} · máx. {num(m["hr"]["max"])}.' if isinstance(m.get("hr"), dict) else "") + '</p>'
                          if m.get("not_fully_recorded") else "")
                       + f'{_metcon_compare(m)}</div>' for m in mets)
    from .training_blocks import limiter_summary  # V9.62: qué frena más, con al menos 5 WOD con el dato
    lim = limiter_summary(cf)
    if lim and met_html:
        met_html = takeaway(f'En {lim["wods"]} WOD con el dato, lo que más te frena: '
                            + ", ".join(f'<b>{esc(k)}</b> ({v})' for k, v in lim["items"][:3]) + ".") + met_html
    if met_html:
        met_html += wod_estimate_details(ex.get("wod_estimate"))
    metcons = card("¿Cómo me fueron los WODs?", met_html or '<p class="muted">Sin metcons registrados.</p>',
                   "cada WOD con lo estimado y el más parecido que hayas hecho · orientativo")
    # V9.7: ¿respeto la decisión del día? y qué marca el día siguiente
    adh = (result.get("model_validation") or {}).get("adherence") or {}
    adh_days = [x for x in adh.get("days") or [] if isinstance(x, dict)]
    if adh_days:
        ZES = {"green": "verde", "yellow": "ámbar", "red": "rojo"}
        rows_a = "".join(
            f'<tr><th>{ddmm(x["date"])}</th><td><span class="pill {ZONE.get(x.get("zone") or "", ("", "na"))[1]}">{esc(ZES.get(x.get("zone"), "—"))}</span></td>'
            f'<td>{num(x.get("rpe_cap"))}</td><td{" class=bad" if x.get("over") else ""}>{num(x.get("max_rpe"), 1)}</td>'
            f'<td>{num(x.get("next_v2"))}</td><td>{num(x.get("next_hrv"))}</td></tr>' for x in reversed(adh_days[-14:]))
        cmp_txt = ""
        if adh.get("next_v2_after_over") is not None and adh.get("next_v2_after_within") is not None:
            cmp_txt = (f' Al día siguiente, la recuperación oficial media fue <b>{num(adh["next_v2_after_over"])}</b> tras pasarte y '
                       f'<b>{num(adh["next_v2_after_within"])}</b> tras respetarlo; la HRV, {num(adh.get("next_hrv_after_over"))} y '
                       f'{num(adh.get("next_hrv_after_within"))} ms.')
        else:
            cmp_txt = f' Para comparar el día siguiente hacen falta al menos {adh.get("min_group", 3)} días en cada grupo.'
        adh_card = card("¿Respeto el tope del día?",
                        takeaway(f'En {adh.get("window_days")} días entrenaste <b>{adh.get("trained_days")}</b> días con RPE; en '
                                 f'<b>{adh.get("over")}</b> superaste el RPE máximo recomendado ({num(adh.get("over_pct"))} %), '
                                 f'{adh.get("over_red")} de ellos en rojo.' + cmp_txt,
                                 "warn" if (adh.get("over_pct") or 0) >= 40 else "ok")
                        + '<table class="tbl"><thead><tr><th>Día</th><th>Decisión</th><th>RPE máx.</th><th>RPE real</th>'
                          '<th>Recup. día sig.</th><th>HRV día sig.</th></tr></thead>'
                        f'<tbody>{rows_a}</tbody></table>'
                        + '<p class="muted">Solo días con la decisión registrada antes de entrenar. Si pasarte no empeora el día siguiente, '
                          'quizá el rojo es demasiado prudente contigo; si lo empeora, acierta. Son coincidencias, no prueban causa: '
                          'los días en rojo suelen ser tras un turno de noche y el siguiente suele ser de descanso.</p>',
                        "RPE más alto del día frente al máximo recomendado")
    else:
        adh_card = card("¿Respeto el tope del día?", '<p class="muted">Aún no hay días con decisión previa al entreno y RPE.</p>')
    # V9.12: grupo muscular con sesiones pesadas seguidas
    from . import heavy_streak as hs
    try:
        hv = hs.alerts(cf, today)
    except (TypeError, ValueError):
        hv = []
    hv_rows = "".join(
        f'<li><b>{esc(a["label"])}</b>: {len(a["days"])} sesiones pesadas en {a["window_days"]} días · '
        + " · ".join(f'{ddmm(d)} {esc(", ".join(a["exercises"][d]))}' for d in a["days"]) + "</li>" for a in hv)
    heavy_card = card("¿Estoy cargando demasiado un grupo muscular?",
                      (takeaway("Si la pizarra vuelve a cargar ese grupo, hazlo ligero.", "warn")
                       + f'<ul class="obs">{hv_rows}</ul>') if hv else
                      takeaway("Ningún grupo muscular acumula sesiones pesadas seguidas en los últimos 4 días.", "ok"),
                      "sesiones de fuerza con RPE 7 o más, barra o mancuernas")
    try:  # V9.39: carreras (antes solo en el panel antiguo)
        from .legacy_cards import _runs_html
        runs = _runs_html(ex.get("running")).replace('<section class="card"', '<section class="card old"')
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("panel_v9:carreras", exc)
        runs = ""
    if "Carreras</h2>" in runs:  # V9.40: el detalle de cada carrera, plegado dentro de la tarjeta de carrera
        runs = runs.replace('</section><section class="card old"><h2>Carreras</h2>', '<details class="det"><summary>Detalle de cada carrera</summary>', 1)
        runs = runs[:-len("</section>")] + "</details></section>"
    tab_ent = train_load + (heavy_card if hv else "") + adh_card + '<div class="grid">' + sessions + metcons + "</div>" + lift_estimate_card(ex.get("lift_estimate")) + balance_card(ex.get("weekly_checks")) + runs

    # =================== PROGRESO
    # V8.19: récords con cargas reales (no estimadas) por repeticiones
    rec_rows = ""
    for r in [x for x in recs if x.get("best")][:10]:
        cells = " · ".join(f'{b["reps"]}×<b>{num(b["load"], 1)}</b>' for b in r["best"])
        new = "".join(f'<span class="up">🏆 {num(p["load"], 1)} kg × {p["reps"]} el {ddmm(p["date"])} (antes {num(p["prev"], 1)})</span>'
                      for p in r["recent_prs"])
        rec_rows += (f'<div class="sk"><b>{esc(str(r["exercise"]).capitalize())}</b>'
                     f'<small>{_ses(r["sessions"])} · última {ddmm(r["last"])} · {r["prs_total"]} '
                     f'{"récord batido" if r["prs_total"] == 1 else "récords batidos"}</small><p>{cells} kg</p>{new}</div>')
    rec_rows = fold_after(rec_rows, '<div class="sk">', 4, "Ver los demás levantamientos")  # V9.40: lo reciente arriba
    records_card = card("Mis récords",
                        (takeaway(f'<b>{n_new}</b> {"récord nuevo" if n_new == 1 else "récords nuevos"} en los últimos 7 días.', "ok") if n_new else "")
                        + (rec_rows + '<p class="muted">Carga real más alta levantada para cada número de repeticiones (barra, kg totales). '
                           'Un récord es superar tu mejor carga anterior con esas repeticiones o más.</p>' if rec_rows else
                           '<p class="muted">Aún no hay series de barra registradas.</p>'),
                        "lo que has levantado de verdad, sin estimar")
    ap = ex.get("athlete_progress") or {}
    mx_rows = ""
    for m in [x for x in ap.get("maxes") or [] if isinstance(x, dict)][:8]:
        ser = [(x.get("date"), x.get("e1rm")) for x in m.get("series") or [] if isinstance(x, dict)]
        dlt = m.get("delta")
        mx_rows += (f'<div class="mx1"><div><b>{esc(str(m.get("name", "")).capitalize())}</b><small>{_ses(m.get("sessions"))} · mejor {num(m.get("e1rm"), 1)} kg</small></div>'
                    f'{_spark(ser)}<div class="mx1-v">{num(ser[-1][1] if ser else m.get("e1rm"), 1)}<small> kg</small>'
                    + (f'<span class="{"up" if dlt > 0 else "down"}">{"+" if dlt > 0 else ""}{num(dlt, 1)}</span>' if _fnum(dlt) else "") + "</div></div>")
    sug = ap.get("suggested") or {}
    sg_rows = "".join(
        f'<li><b>{esc(str(x["name"]).capitalize())}</b> · 1RM ≈ {num(x["base"], 1)} kg{" (con RIR)" if x.get("base_source") == "rir" else ""}: '
        f'3 reps {num(x["loads"]["3"], 1)} · 5 reps {num(x["loads"]["5"], 1)} · 8 reps {num(x["loads"]["8"], 1)} kg</li>'
        for x in sug.get("strength") or [] if isinstance(x, dict))
    for m in [x for x in ap.get("maxes") or [] if isinstance(x, dict) and x.get("e1rm_rir")][:8]:
        f = m.get("e1rm_rir_from") or {}
        mx_rows += (f'<p class="muted">{esc(str(m.get("name", "")).capitalize())} con repeticiones en reserva: 1RM ≈ <b>{num(m["e1rm_rir"], 1)} kg</b> '
                    f'({f.get("reps"):g}×{num(f.get("load"), 1)} con {num(f.get("rir"), 1)} en reserva, {ddmm(f.get("date"))})'
                    + (" · aproximado: con más de 2 en reserva la estimación es menos precisa" if f.get("approx") else "") + "</p>")
    mx_rows = fold_after(mx_rows, '<div class="mx1">', 4, "Ver los demás ejercicios")
    maxes = card("¿Me estoy haciendo más fuerte?", (mx_rows or '<p class="muted">Aún no hay series suficientes.</p>')
                 + (f'<details><summary>Cargas orientativas para la próxima sesión</summary><ul class="obs">{sg_rows}</ul>'
                    '<p class="muted">Para dejar 2 repeticiones en reserva, con tu 1RM estimado de las últimas 6 semanas. '
                    'Ajusta según cómo te encuentres ese día.</p></details>' if sg_rows else "")
                 + '<p class="muted">1RM estimado (Epley, series de 10 repeticiones o menos) de cada sesión, sin los olímpicos (van aparte); una sesión de volumen sale más baja sin perder fuerza.</p>',
                 "último valor y cambio frente a la sesión anterior")
    # V9.7: levantamientos olímpicos por carga real (sin Epley) y complejos aparte
    ol_rows = ""
    for o in [x for x in ap.get("olympic") or [] if isinstance(x, dict)][:10]:
        b, last = o.get("best") or {}, o.get("last") or {}
        is_cx = o.get("kind") == "complex"
        reps_txt = "" if is_cx else " · ".join(f'{r["reps"]}×{num(r["load"], 1)}' for r in o.get("by_reps") or [])
        ser = [(x.get("date"), x.get("load")) for x in o.get("series") or [] if isinstance(x, dict)]
        last_txt = f'{num(last.get("load"), 1)} kg' + ("" if is_cx else f' × {last.get("reps")}')
        ol_rows += (f'<div class="mx1"><div><b>{esc(str(o.get("name", "")).capitalize())}</b>'
                    f'<small>{"complejo · " if is_cx else ""}{_ses(o.get("sessions"))} · mejor {num(b.get("load"), 1)} kg'
                    + ("" if is_cx else f' × {b.get("reps")}') + f' ({ddmm(b.get("date"))})'
                    + (f'<br>mejor por repeticiones: {esc(reps_txt)}' if reps_txt else "") + '</small></div>'
                    f'{_spark(ser)}<div class="mx1-v">{esc(last_txt)}<small> {ddmm(last.get("date"))}</small>'
                    + ('<span class="up">mejor marca</span>' if o.get("last_is_best") and o.get("sessions", 0) > 1 else "") + "</div></div>")
    so_rows = "".join(
        f'<li><b>{esc(str(x["name"]).capitalize())}</b> (mejor single {num(x["base"], 1)} kg): técnica {num(x["loads"]["tecnica"], 1)} · '
        f'series de 3 {num(x["loads"]["x3"], 1)} · de 2 {num(x["loads"]["x2"], 1)} · singles {num(x["loads"]["x1"], 1)} kg</li>'
        for x in sug.get("olympic") or [] if isinstance(x, dict))
    ol_rows = fold_after(ol_rows, '<div class="mx1">', 4, "Ver los demás levantamientos olímpicos")
    olympic = card("¿Cómo van mis levantamientos olímpicos?",
                   (ol_rows + '<p class="muted">Carga real más alta de cada sesión (sin estimar el 1RM: en los olímpicos manda la técnica). '
                    'Los complejos se comparan solo consigo mismos.</p>'
                    + (f'<details><summary>Cargas orientativas</summary><ul class="obs">{so_rows}</ul>'
                       '<p class="muted">Porcentajes de tu mejor single de los últimos 90 días (75, 80, 85 y 90 %), redondeados a 2,5 kg.</p></details>'
                       if so_rows else "")) if ol_rows else
                   '<p class="muted">Aún no hay levantamientos olímpicos con cargas en la hoja.</p>',
                   "última sesión y su mejor serie")
    sk_rows = ""
    for g in (ap.get("skill_groups") or [])[:8]:
        if not isinstance(g, dict):
            continue
        hitos = " ".join(f'<span class="chip">🏅 {esc(h.get("title"))} · {ddmm(h.get("date"))}</span>' for h in g.get("hitos") or [] if isinstance(h, dict))
        sk_rows += (f'<div class="sk"><b>{esc(g.get("skill"))}</b><small>{_ses(g.get("sessions"), "sin sesiones de técnica")} · última {ddmm(g.get("last"))}</small>'
                    + (f'<p>{esc(g.get("level"))}</p>' if g.get("level") else "") + (f'<div class="chips">{hitos}</div>' if hitos else "") + "</div>")
    skills = card("¿Qué habilidades estoy ganando?", sk_rows or '<p class="muted">Sin sesiones de técnica registradas.</p>')
    wt = ex.get("weight") or {}
    wpts = [{"date": _iso(p.get("date")), "w": p.get("weight")} for p in wt.get("points") or [] if isinstance(p, dict) and _iso(p.get("date"))]
    weight = card("¿Cómo va mi peso?",
                  (takeaway(f'{num(wt.get("current"), 1)} kg el {ddmm(wt.get("current_date"))}'
                            + (f' · {"+" if (wt.get("delta_first") or 0) > 0 else ""}{num(wt.get("delta_first"), 1)} kg desde el {ddmm(wt.get("first_date"))}' if _fnum(wt.get("delta_first")) is not None else "") + ".")
                   + line_chart(wpts, [("w", "Peso (kg)", "s4")], h=150, w=420)) if len(wpts) >= 2 else '<p class="muted">Sin registros de peso suficientes.</p>')
    wb28 = [{"date": r["date"], "wb": sn.wellbeing(s_by.get(r["date"])), "rec": r.get("v2_score"),
             "prs": None if (p0 := sn.recovery(m_by.get(r["date"]))) is None else 10 * p0} for r in trend]
    prs_line = [("prs", "Al despertar (0–10, ×10)", "s2")] if sum(r["prs"] is not None for r in wb28) >= 2 else []  # V9.62
    wbc = card("¿Coincide lo que siento con lo que mide el reloj?",
               line_chart(wb28, [("wb", "Bienestar (encuesta)", "s4"), ("rec", "Recuperación oficial", "s1"), *prs_line], h=170, w=420)
               if sum(1 for r in wb28 if r["wb"] is not None) >= 2 else
               '<p class="muted">Aparecerá cuando haya al menos dos días con encuesta completa.</p>', "28 días")
    t_entries = co.load_tests(root)
    tsum = co.tests_summary(t_entries, today)
    nxt = co.next_aerobic_test(t_entries, today)  # V9.13: la prueba aeróbica que toca
    t_rows = ""
    for r in tsum:
        chg = ""
        if r["change"] == 0:
            chg = '<span class="down">igual</span>'
        elif r["change"] is not None:
            sign = "−" if r["change"] < 0 else "+"
            mag = co.fmt_value(abs(r["change"]), r["unit"])
            chg = f'<span class="{"up" if r["improved"] else "down"}">{sign}{esc(mag)} {"mejor" if r["improved"] else "peor" if r["improved"] is False else ""}</span>'
        t_rows += (f'<div class="mx1"><div><b>{esc(r["name"])}</b><small>{esc(r["scaled"] or "Rx")} · {r["count"]} {"vez" if r["count"] == 1 else "veces"} · '
                   f'última {ddmm(r["last_date"])}{" · <em class=due>toca repetirlo</em>" if r["due"] else ""}</small></div><span></span>'
                   f'<div class="mx1-v">{esc(co.fmt_value(r["last"], r["unit"]))}{chg}</div></div>')
    bst = co.battery_status(t_entries, today)  # V9.42: la batería elegida, con su estado
    st_lbl = {"pendiente": ("sin hacer", "na"), "hecho": ("hecho", "ok"), "toca": ("toca repetirlo", "warn")}
    battery = "".join(f'<li><b>{esc(x["domain"])}</b> · {esc(x["name"])}: '
                      + (f'{esc(co.fmt_value(x["last"], x["unit"]))} ({ddmm(x["date"])}) ' if x["last"] is not None else "")
                      + f'<span class="pill {st_lbl[x["state"]][1]}">{st_lbl[x["state"]][0]}</span></li>' for x in bst)
    plan = "".join(f'<li><b>{esc(d)}</b>: ' + " + ".join(esc(co.TESTS[k][0]) for k in ks) + "</li>" for d, ks in co.BATTERY_PLAN)
    battery += ('</ul><h3>Semana de tests</h3><ul class="obs">' + plan + '</ul><ul class="obs">'
                + "".join(f"<li>{esc(r)}</li>" for r in co.BATTERY_RULES))
    nxt_txt = ""
    if nxt:
        why = {"first": "Para saber si mejora tu forma aeróbica hace falta una primera referencia",
               "new": "Para completar tus referencias aeróbicas",
               "due": f"Hace {nxt['days_since']} días de la última vez: toca repetirla"}[nxt["reason"]]
        nxt_txt = takeaway(f'{why}: <b>{esc(nxt["name"])}</b> ({esc(nxt["desc"])}). Dime el resultado y lo comparo con el siguiente.', "")
    tests = card("¿Mejoro en las pruebas de referencia?",
                 nxt_txt + (t_rows or '<p class="hint">Aún no hay tests. Cada 6–8 semanas, haz uno o varios de esta batería y dímelo («test Fran 4:12») para comparar de verdad.</p>')
                 + f'<details><summary>Tu batería de tests ({sum(1 for x in bst if x["state"] != "pendiente")} de {len(bst)} hechos)</summary><ul class="obs">{battery}</ul></details>',
                 "lo único que demuestra progreso: repetir la misma prueba")
    try:  # V9.49: índice longitudinal por dominio (evolución real frente a tu línea base)
        from . import longitudinal as lx
        lx_card = card("¿Mejoro de verdad en cada dominio?", lx.card_html(lx.build(root, today, t_entries)),
                       "solo cuenta lo que supera el ruido del test")
    except Exception as exc:  # noqa: BLE001 — opcional
        from .optional_blocks import failed
        failed("web:indice_longitudinal", exc)
        lx_card = ""
    gp = garmin_performance(ext)
    gp_card = card("¿Qué dice Garmin de mi forma física?",
                   ('<div class="gp">' + "".join(f'<div class="gp-i"><span>{esc(n)}</span><b>{v}</b><small>{d}</small></div>' for n, v, d in gp) + "</div>"
                    + '<p class="muted">Datos del panel de rendimiento de Garmin Connect, tal como los publica Garmin. Las predicciones de carrera y el umbral de lactato '
                      'se basan en carrera, no en CrossFit.</p>') if gp else '<p class="muted">Aún no han llegado datos del panel de rendimiento de Garmin.</p>')
    tab_pro = (records_card + '<div class="grid">' + maxes + tests + "</div>" + olympic + longterm_card(root, today) + gp_card + '<div class="grid">' + skills + weight + "</div>" + wbc)

    # =================== V9.14: pestaña Rendimiento
    rd = ex.get("rendimiento") or {}
    cmpd = rd.get("compare") or {}
    c_rows = ""
    for r in cmpd.get("rows") or []:
        dec = 0 if r["key"] in ("kg_total", "srpe") else 1
        d = r["delta"]
        cls = "up" if r["good"] else ("down" if r["good"] is False else "")
        c_rows += (f'<tr><td>{esc(r["name"])}</td><td class="num">{num(r["before"], dec)}</td><td class="num"><b>{num(r["now"], dec)}</b></td>'
                   + (f'<td class="num"><span class="{cls}">{"+" if d > 0 else "−"}{num(abs(d), dec)}{(" " + esc(r["unit"])) if r["unit"] else ""}</span></td></tr>'
                      if r["good"] is not None else '<td class="num"><span>igual</span></td></tr>'))
    good_n = sum(1 for r in cmpd.get("rows") or [] if r["good"])
    cmp_card = card("¿Estoy mejorando?",
                    (takeaway(f'<b>{good_n}</b> de {len(cmpd.get("rows") or [])} indicadores van mejor que al principio.', "ok" if good_n * 2 >= len(cmpd.get("rows") or [1]) else "warn")
                     + '<table class="tbl"><thead><tr><th>Media semanal</th><th>Al principio</th><th>Ahora</th><th>Cambio</th></tr></thead>'
                     f'<tbody>{c_rows}</tbody></table>'
                     f'<p class="muted">Semanas del {ddmm(cmpd.get("before_from"))} al {ddmm(_date.fromisoformat(cmpd["before_to"]) + timedelta(days=6)) if cmpd.get("before_to") else "—"} '
                     f'frente a las del {ddmm(cmpd.get("now_from"))} al {ddmm(_date.fromisoformat(cmpd["now_to"]) + timedelta(days=6)) if cmpd.get("now_to") else "—"}. '
                     'La FC en reposo cuanto más baja mejor; el resto, cuanto más alto. Son tendencias, no causas.</p>')
                    if c_rows else '<p class="muted">Hacen falta al menos 8 semanas completas de registro para comparar.</p>',
                    "tus primeras 4 semanas completas frente a las 4 últimas")
    wk = [w for w in rd.get("weeks") or [] if w.get("sessions")]
    hi = max((w["kg_total"] for w in wk), default=0) or 1
    k_rows = ""
    for w in wk:
        m = _date.fromisoformat(w["monday"])
        k_rows += (f'<div class="wk"><span class="wk-l">{m.day} {MES[m.month - 1]}</span><span class="wk-t"><i style="width:{w["kg_fuerza"] / hi * 100:.1f}%"></i>'
                   f'<i class="est" style="width:{w["kg_wod"] / hi * 100:.1f}%"></i></span><span class="wk-v">{num(w["kg_total"] / 1000, 1)}k</span>'
                   f'<span class="wk-s">{w["days"]} días · {_ses(w["sessions"])} · carga {num(w["srpe"])}'
                   + (f' · {w["wod_sin_kg"]} WOD sin kg apuntados' if w["wod_sin_kg"] else "") + (" · semana en curso" if w["partial"] else "") + '</span></div>')
    kg_card = card("¿Cuánto muevo cada semana?",
                   (f'<div class="wks">{k_rows}</div><p class="legend"><span><i class="sw s1b"></i>fuerza y halterofilia</span>'
                    '<span><i class="sw estb"></i>WOD</span></p><p class="muted">Kilos con peso libre (barra, mancuernas, kettlebell, balón, lastre): '
                    'repeticiones × carga. Sin máquinas ni peso corporal. En los WOD solo cuentan los kg apuntados en la hoja.</p>')
                   if k_rows else '<p class="muted">Aún no hay semanas con entrenos.</p>', "kg con peso libre por semana")
    fis = [w for w in rd.get("weeks") or [] if w.get("fc_reposo") is not None or w.get("vfc_ms") is not None]
    pj = rd.get("projection") or {}
    st_txt = {"sin_intento": ("sin intento nuevo", ""), "por_delante": ("por delante", "up"), "en_linea": ("según lo previsto", "up"),
              "por_detras": ("por detrás", "down")}
    p_rows = "".join(
        f'<tr><td>{esc(r["name"])}</td><td class="num"><b>{num(r["now"], 1)}</b> <small>{ddmm(r["now_date"])}</small></td>'
        f'<td class="num">{num(r["expected"], 1)}</td><td><span class="{st_txt[r["state"]][1]}">{st_txt[r["state"]][0]}</span></td>'
        f'<td class="num">{num(r["probable"], 1)} <small>({num(r["range"][0], 1)}–{num(r["range"][1], 1)})</small></td></tr>'
        for r in pj.get("rows") or [])
    proj_card = card("Halterofilia: ¿voy según lo previsto?",
                     ('<div class="tbl-x" tabindex="0" role="region" aria-label="Tabla de levantamientos">'
                      '<table class="tbl"><thead><tr><th>Levantamiento</th><th>Mejor single</th><th>Previsto hoy</th><th>Estado</th>'
                      f'<th>Verano {esc(str(pj.get("target_date", ""))[:4])}</th></tr></thead><tbody>{p_rows}</tbody></table></div>'
                      f'<p class="muted">Proyección estimada el {ddmm(pj.get("estimated_on"))} (escenario probable y rango conservador–optimista hasta el '
                      f'{ddmm(pj.get("target_date"))}); el progreso se frena con el tiempo. Es una estimación, no una medición: '
                      'el estado compara tu mejor single nuevo con lo previsto para hoy.</p>') if p_rows else
                     '<p class="muted">Sin proyección guardada.</p>', "mejor single real frente a la curva probable")
    lt = longterm_card(root, today)
    if fis:  # V9.40: HRV y FC mes a mes y semana a semana, en una tarjeta
        lt = (lt[:-len("</section>")] + '<details class="det"><summary>Semana a semana</summary>'
              + line_chart(fis, [("fc_reposo", "FC en reposo (ppm)", "s2")], h=150, w=420)
              + line_chart(fis, [("vfc_ms", "VFC nocturna (ms)", "s1")], h=150, w=420)
              + '<p class="muted">Medias semanales de Garmin. Una FC en reposo más baja y una VFC más alta suelen acompañar a una mejor forma '
                'aeróbica, pero también cambian con el sueño, los turnos y el estrés.</p></details></section>')
    tab_pro = (lx_card + cmp_card + records_card + '<div class="grid">' + maxes + tests + "</div>" + olympic + proj_card + kg_card + lt + gp_card
               + '<div class="grid">' + skills + weight + "</div>" + wbc)

    # =================== montaje
    cert_ok = ready.get("status") == "ready"
    head = (f'<header class="top"><div><p class="eyebrow">Garmin Recovery</p><h1>{ddmm(today)}</h1></div>'
            f'<div class="chips"><span class="pill {"ok" if cert_ok else "warn"}">{"datos certificados" if cert_ok else "datos sin certificar"}</span>'
            f'<span class="chip">actualizado {hhmm(ready.get("verified_at") or result.get("generated_at"))}</span></div></header>')
    tab_sis = system_tab(root, result, ex, ready)
    tabs = [("hoy", "Hoy", tab_hoy), ("recuperacion", "Recuperación", tab_rec), ("entrenos", "Entrenos", tab_ent), ("progreso", "Progreso", tab_pro),
            ("sistema", "Sistema", tab_sis)]
    nav = '<nav class="tabs" role="tablist">' + "".join(
        f'<a role="tab" href="#{k}" data-t="{k}">{esc(n)}</a>' for k, n, _ in tabs) + "</nav>"
    panes = "".join(f'<div class="pane" id="p-{k}" data-p="{k}">{body}</div>' for k, _, body in tabs)
    foot = ('<footer class="trace"><p><a href="informe_visual.html">Informe visual</a> · <a href="informe_completo.html">Informe completo</a> · '
            '<a href="#sistema">Sistema</a></p>'
            f'<p>Ciclo {esc(ready.get("cycle_id") or "—")} · comparaciones con tu propia serie de 28 días · no es un diagnóstico médico.</p></footer>')
    old = (f'<p class="old-data" role="status" data-day="{esc(str(today)[:10])}" hidden>'
           f'Estos datos son del {ddmm(today)}, no de hoy.</p>')  # V9.75: una copia guardada no pasa por la de hoy
    body = head + old + nav + panes + foot
    css = re.search(r"<style>(.*?)</style>", _VR_PAGE, re.S).group(1) + CSS + CSS_THEME + _lx_css() + _patterns_css()
    return PAGE.replace("{{CSS}}", css).replace("{{TITLE}}", esc(f"Garmin Recovery · {ddmm(today)}")).replace("{{BODY}}", body)




def hr_curve(e: dict | None, w: int = 600, h: int = 130) -> str:
    """Curva de FC de una sesión (``activity_hr_curves.json``) con las zonas de FC de fondo. Sin curva, nada."""
    if not isinstance(e, dict) or not e.get("available"):
        return ""
    pts = [p for p in e.get("points") or [] if isinstance(p, list) and len(p) == 2 and _fnum(p[0]) is not None and _fnum(p[1]) is not None]
    if len(pts) < 3:
        return ""
    t1 = max(p[0] for p in pts) or 1
    lo = min(p[1] for p in pts) - 5
    hi = max(p[1] for p in pts) + 5
    L, R, T, B = 34, 8, 8, 20

    def X(t):
        return L + (w - L - R) * t / t1

    def Y(v):
        return T + (h - T - B) * (1 - (v - lo) / max(1, hi - lo))
    g = ""
    zb = [z for z in e.get("zone_bounds") or [] if _fnum(z) is not None]
    for i, top in enumerate(zb[:5]):  # límites superiores de las zonas 1–5 (Intervals)
        bottom = zb[i - 1] if i else 0
        if bottom >= hi or top <= lo:
            continue
        y1, y2 = Y(min(top, hi)), Y(max(bottom, lo))
        g += f'<rect class="hzb hzb{i + 1}" x="{L}" y="{y1:.1f}" width="{w - L - R}" height="{max(0, y2 - y1):.1f}"/>'
    for v in (lo + 5, (lo + hi) / 2, hi - 5):
        g += f'<text class="tick" x="{L - 4}" y="{Y(v) + 4:.1f}" text-anchor="end">{num(v)}</text>'
    line = " ".join(f"{X(p[0]):.1f},{Y(p[1]):.1f}" for p in pts)
    g += f'<polyline class="ln s4" points="{line}"/>'
    for m in range(0, int(t1 // 60) + 1, max(10, int(t1 // 60 // 5) // 10 * 10 or 10)):
        g += f'<text class="tick" x="{X(m * 60):.1f}" y="{h - 4}" text-anchor="middle">{m}′</text>'
    return (f'<svg class="chart hrc" viewBox="0 0 {w} {h}" role="img" aria-label="Curva de frecuencia cardiaca">{g}</svg>'
            f'<p class="muted">FC media {num(_fnum(e.get("avg_hr")))} · máxima {num(_fnum(e.get("max_hr")))} lpm · bandas = tus zonas de FC</p>')




def fold_after(rows: str, marker: str, n: int, label: str) -> str:
    """V9.40: deja a la vista los ``n`` primeros bloques que empiezan por ``marker`` y pliega el resto."""
    parts = rows.split(marker)
    if len(parts) - 1 <= n + 1:
        return rows
    head = parts[0] + "".join(marker + x for x in parts[1:n + 1])
    rest = "".join(marker + x for x in parts[n + 1:])
    return f'{head}<details class="det"><summary>{esc(label)} ({len(parts) - 1 - n})</summary>{rest}</details>'


def vs_yesterday(ex: dict, result: dict, today: str) -> str:
    """V9.40: diferencia frente a ayer en una línea (antes, tarjeta «Cambios recientes»)."""
    c = ex.get("changes") or {}
    chips = []
    try:
        from .brief import official_change
        off = ((c["official_from"], c["official_to"]) if c.get("official_from") is not None and c.get("official_to") is not None
               else official_change(result.get("trend_28d") or [], today))
    except Exception:  # noqa: BLE001 — sin la oficial de ayer, solo los indicadores
        from .optional_blocks import failed
        failed("panel_v9:frente_a_ayer", RuntimeError("sin recuperación de ayer"))
        off = None
    if off and _fnum(off[0]) is not None and _fnum(off[1]) is not None:
        d = off[1] - off[0]
        chips.append(("Recuperación", f"{d:+.0f}".replace("-", "−"), d >= 0))
    for it in c.get("items") or [] if c.get("available") else []:
        if not isinstance(it, dict):
            continue
        d = it.get("delta") if it.get("delta") is not None else (it.get("to") or 0) - (it.get("from") or 0)
        dec = it.get("dec") or 0
        chips.append((it.get("label") or "", f"{d:+.{dec}f}".replace(".", ",").replace("-", "−") + (it.get("unit") or ""), bool(it.get("favorable"))))
    if not chips:
        return ""
    label = c.get("compare_label") or "ayer"
    return (f'<p class="yday"><span class="yday-l">Frente a {esc(label)}:</span>'
            + "".join(f'<span class="yc {"ok" if ok else "bad"}">{esc(n)} {esc(v)}</span>' for n, v, ok in chips) + "</p>")


def board_html(dec: dict, gd: dict) -> str:
    """V9.69: qué hacer con cada parte de la clase, plegado dentro de la decisión y abierto si el día no es verde."""
    from .decision import split_part
    lines = [split_part(x) for x in dec.get("crossfit") or []]
    if not lines:
        return ""
    rows = "".join(f"<li><b>{esc(part)}:</b> {esc(text)}</li>" if part else f"<li>{esc(text)}</li>" for part, text in lines)
    return (f'<details{"" if dec.get("zone") == "green" else " open"}><summary>Cómo adaptar la pizarra'
            + (f' · RPE ≤ {num(gd.get("rpe_max"))}' if _fnum(gd.get("rpe_max")) is not None else "") + f'</summary><ul class="adp">{rows}</ul></details>')


def pain_html(pains: list[dict]) -> str:
    """V9.69: una tarjeta por zona dolorida: qué adaptar, cuándo parar y hasta cuándo se recuerda."""
    out = ""
    for p in pains or []:
        when = f'{"dolor" if p.get("trained") else "molestia"} {dsc._agree(p)} el {ddmm(p["date"])}' + (f', con {p["move"]}' if p.get("move") else "")
        rows = "".join(f"<li><b>{esc(a)}:</b> {esc(b)}.</li>" for a, b in p["adapt"])
        out += card(f'{p["zone"]}: qué adaptar', takeaway(esc(p["intro"]), "bad" if p["level"] >= 3 else "warn" if p["level"] == 2 else "")
                    + f'<ul class="adp">{rows}</ul><p class="adp-s">{esc(p["stop"])}</p>' + (f'<p class="adp-s">{esc(p["ask"])}</p>' if p.get("ask") else "")
                    + f'<p class="muted">Se quita cuando entrenes la zona sin dolor o, como tarde, después del {ddmm(p["until"])}. Orientativo.</p>', esc(when), "pain")
    return out


def week_plan_html(plan: list | None) -> str:
    """V9.40: los próximos 7 días en una tira compacta. V9.69: cuánto apretar, no qué sesión hacer."""
    from .week_plan import KIND_ES
    cls_of = {"hard": "ok", "moderate": "warn", "light": "s1", "rest": "na"}
    kind = {k: (KIND_ES[k], c) for k, c in cls_of.items()}
    sh = {"free": "libre", "post-TN": "tras TN", "unknown": "—", "MT": "MT", "TN": "TN", "M": "M"}
    rows = ""
    for r in plan or []:
        if not isinstance(r, dict) or r.get("kind") not in kind:
            continue
        k, cls = kind[r["kind"]]
        rows += (f'<li><span class="pl-d">{esc(r.get("dow"))}<b>{esc(str(r.get("date", ""))[8:10])}</b></span>'
                 f'<span class="pl-k {cls}">{k}</span><span class="pl-s">{esc(sh.get(r.get("shift"), r.get("shift") or ""))}</span>'
                 f'<span class="pl-w">{esc(r.get("why") or "")}</span>{forecast_bar(r.get("forecast"))}</li>')
    legend = ('<p class="muted fc-l">La barra es tu recuperación prevista (0–100): el punto, lo más probable; la zona clara, el rango habitual.</p>'
              if "pl-f" in rows else "")
    return f'{legend}<ul class="plan7">{rows}</ul>' if rows else ""


def forecast_bar(f: dict | None) -> str:
    """V9.61: recuperación prevista de un día: rango probable, valor central y aviso si puede ser flojo."""
    if not isinstance(f, dict) or _fnum(f.get("score")) is None:
        return ""
    cls = {"flojo": "bad", "irregular": "warn"}.get(f.get("label"), "ok")
    word = {"flojo": "flojo probable", "irregular": "irregular"}.get(f.get("label"), "normal")
    lo, hi, v = (max(0, min(100, f[k])) for k in ("low", "high", "score"))
    return (f'<span class="pl-f {cls}" role="img" aria-label="Recuperación prevista {v} de 100, entre {lo} y {hi}: {word}">'
            f'<span class="fc-t"><i style="left:{lo}%;width:{max(2, hi - lo)}%"></i><b style="left:{v}%"></b></span>'
            f'<span class="fc-n">≈{v}</span><span class="fc-w">{word}</span></span>')


def forecast_details(fc: dict | None) -> str:
    """V9.61: qué es la previsión y cuánto acierta, plegado bajo el plan."""
    if not isinstance(fc, dict) or not fc.get("text"):
        return ""
    c = fc.get("check") or {}
    if not fc.get("show"):
        return f'<p class="muted">{esc(fc["text"])}</p>'
    m, t = c["mae"], c.get("today")
    rows = "".join(f'<tr><th>{x["h"]} {"día" if x["h"] == 1 else "días"} antes</th><td>{num(x["model"], 1)}</td><td>{num(x["mean"], 1)}</td>'
                   f'<td>{num(x["today"], 1)}</td></tr>' for x in c.get("by_horizon") or [] if x["h"] in (1, 3, 5, 7))
    low = c.get("low_days") or {}
    return ('<details class="det"><summary>¿Acierta la previsión?</summary>'
            + takeaway(f'Falla <b>{num(m["model"], 1)}</b> puntos de media; tu media fallaría {num(m["mean"], 1)}.', "ok")
            + (f'<p>Para hoy, ayer salía <b>{t["score"]}</b> ({t["low"]}–{t["high"]}) y has amanecido con <b>{t["real"]}</b>.</p>' if t else "")
            + f'<table class="tbl"><tr><th>Error en puntos</th><th>Previsión</th><th>Tu media</th><th>«Como hoy»</th></tr>{rows}</table>'
            f'<p class="muted">{c["n_days"]} días comprobados, cada uno solo con lo que se sabía entonces. El rango acertó el {num(c.get("inside_pct"))} % '
            f'de las veces. La víspera avisó de {low.get("warned", 0)} días flojos (menos de 60), acertó {low.get("hit", 0)} y se le escaparon {low.get("missed", 0)}. '
            'Sale de tus turnos y de cómo has recuperado antes en ese punto del ciclo; no cambia la decisión de cada día. '
            'Si deja de ganar a tu media, se oculta sola.</p></details>')


def signals_details(ex: dict) -> str:
    """V9.40: las señales a favor y en contra, plegadas dentro de «¿Qué dicen los modelos?» (sin repetir las puntuaciones)."""
    sg = ex.get("signals")
    if not isinstance(sg, dict) or not sg.get("show") or not (sg.get("favorable") or sg.get("restrictive")):
        return ""
    col = lambda title, items, cls: (f'<div class="sg-col {cls}"><h3>{title}</h3><ul class="obs">'  # noqa: E731
                                     + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul></div>") if items else ""
    return ('<details class="det"><summary>Por qué no coinciden</summary><div class="sgx">'
            + col("A favor", sg.get("favorable") or [], "fav") + col("En contra", sg.get("restrictive") or [], "res") + "</div>"
            + (f'<p class="tk">{esc(sg["advice"])}</p>' if sg.get("advice") else "")
            + (f'<p class="muted">{esc(sg["why"])}</p>' if sg.get("why") else "") + "</details>")


def tonight_html(t: dict | None) -> str:
    """V9.40: «Esta noche» dentro de la tarjeta de sueño (antes, tarjeta aparte en Hoy)."""
    n = (t or {}).get("need") if isinstance(t, dict) else None
    if not isinstance(n, dict) or _fnum(n.get("need_tonight_h")) is None:
        return ""
    f = lambda v: num(v, 1)  # noqa: E731
    return ('<h3>Esta noche</h3>'
            f'<p class="tonight">Necesitas unas <b>{f(n["need_tonight_h"])} h</b> · deuda de 3 noches {f(n.get("debt_3n_h"))} h, de 7 noches {f(n.get("debt_7n_h"))} h.</p>'
            + (f'<p class="muted">{esc(t["tip"])}</p>' if t.get("tip") else "")
            + '<p class="muted">Estimación heurística sin validar (base 7,5 h + carga de ayer + deuda reciente − siestas).</p>')


def _validation_html(mv: dict) -> str:
    """V9.50: ¿funcionan los modelos? Esfuerzo, encuesta, mañana y respuesta fisiológica a 24–48 h."""
    ph = mv.get("physiology") or {}
    rv = mv.get("rival") or {}
    items = [x for x in (mv.get("verdict"), mv.get("survey_verdict"), mv.get("morning_verdict"), ph.get("verdict"), rv.get("verdict")) if x]
    if not items:
        return ""
    rows = "".join(
        f'<tr><th>{esc(m["label"])}</th>' + "".join(
            f'<td>{"—" if not m.get(k) else esc(f"{m[k]["rho"]:+.2f} ({m[k]["n"]})")}</td>' for k in ("h24_parcial", "h48_parcial"))
        + "</tr>" for m in ph.get("models") or [] if m.get("h24_parcial") or m.get("h48_parcial"))
    table = (f'<table class="tbl"><tr><th>Modelo</th><th>24 h</th><th>48 h</th></tr>{rows}</table>'
             '<p class="muted">ρ parcial (días): puntuación de la mañana frente a VFC y FC en reposo de la mañana siguiente o la '
             'otra, descontando cómo amaneciste y lo que entrenaste. Positiva = el modelo acierta.</p>') if rows else ""
    return ('<details class="det"><summary>¿Funcionan los modelos?</summary><ul class="obs">'
            + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>" + rival_html(rv) + table + "</details>")


def rival_html(rv: dict) -> str:
    """V9.66: tu puntuación oficial frente al Training Readiness de Garmin, en los mismos días."""
    items = [x for x in rv.get("items") or [] if isinstance(x, dict)]
    if not any(x.get("n") for x in items):
        return ""
    need = rv.get("min_days") or 15

    def who(x):
        w = x.get("winner")
        return {"app": "Tu app", "garmin": "Garmin", "empate": "Empate"}.get(w) or f'Faltan {max(0, need - (x.get("n") or 0))} días'
    rows = "".join(f'<tr><th>{esc(x.get("label"))} ({x.get("n") or 0})</th><td>{num(x.get("app"), 2)}</td><td>{num(x.get("garmin"), 2)}</td>'
                   f'<td>{who(x)}</td></tr>' for x in items)
    s = next((x for x in items if x.get("n_after")), None)
    return ('<h3>Tu app frente a Garmin</h3>'
            f'<table class="tbl"><tr><th>Qué se compara (días)</th><th>Tu app</th><th>Garmin</th><th>Acierta más</th></tr>{rows}</table>'
            '<p class="muted">Tu puntuación oficial y el Training Readiness de la misma mañana. 0 = ninguna relación; 1 = perfecta. '
            'Empate: con estos días no hay diferencia clara. Manda la primera fila: lo que contestas al despertar, antes de entrenar.'
            + (f' En sueño y cansancio, {s["n_after"]} de {s["n"]} respuestas son de después de entrenar.' if s else "")
            + ' No cambia la decisión del día.</p>')


def _fresh_html(dq: dict) -> str:
    """V9.56: completitud y frescura por separado."""
    c, f = dq.get("completeness") or {}, dq.get("freshness") or {}
    if not c and not f:
        return ""
    cls = {"completo": "ok", "pendiente": "na", "incompleto": "warn", "al día": "ok", "con retraso": "warn",
           "antigua": "bad", "sin datos": "bad"}
    last = f.get("last_value_date") or {}
    lab = {"hrv": "VFC", "resting_hr": "FC en reposo", "sleep_hours": "sueño"}
    parts = ", ".join(f'{lab[k]} {ddmm(v)}' for k, v in last.items() if v and k in lab)
    c_txt = (f'{num(c.get("pct_28d"), 1)} % de los últimos 28 días' + (f' · faltan: {esc(", ".join(c["gaps_28d"]))}' if c.get("gaps_28d") else "")
             + (f' · hoy pendiente: {len(c["today_pending"])}' if c.get("today_pending") else ""))
    f_txt = ((f'fuente más antigua hace {num(f.get("oldest_source_hours"), 1)} h' if f.get("oldest_source_hours") is not None else "sin fecha de fuentes")
             + (f' · último dato: {parts}' if parts else "") + (f' · sin dato de hoy: {esc(", ".join(f["not_today"]))}' if f.get("not_today") else ""))
    return ('<div class="cf">'
            f'<p><span class="pill {cls.get(c.get("state"), "na")}">completitud: {esc(c.get("state") or "—")}</span> {c_txt}</p>'
            f'<p><span class="pill {cls.get(f.get("state"), "na")}">frescura: {esc(f.get("state") or "—")}</span> {f_txt}</p>'
            '<p class="muted">Completitud: si están todos los datos. Frescura: si son recientes. Puede haber una sin la otra.</p></div>')


def system_tab(root: Path, result: dict, ex: dict, ready: dict) -> str:
    """V9.39: pestaña Sistema (antes en el panel antiguo): ciclo y aviso, puntualidad, modelos y regla, calidad, histórico."""
    from .legacy_cards import _days_html, _delivery_html, _history_html, _punctuality_html
    from .optional_blocks import failed
    out = []
    for name, fn, arg in (("ciclo", _delivery_html, ex.get("delivery")), ("puntualidad", _punctuality_html, ex.get("punctuality"))):
        try:
            out.append(fn(arg))
        except Exception as exc:  # noqa: BLE001 — opcional
            failed(f"panel_v9:sistema_{name}", exc)
    dec = result.get("decision") or {}
    deciders = [str(r.get("label") or r.get("id")) for r in dec.get("registry") or [] if isinstance(r, dict) and r.get("used_in_decision")]
    models = card("Regla de decisión",
                  (f'<p class="muted">{esc(dec.get("rule") or "")}</p>' if dec.get("rule") else "")
                  + (f'<p class="kv"><span>Deciden hoy: <b>{esc(", ".join(deciders))}</b></span></p>' if deciders else "")
                  + '<p class="muted">La puntuación de cada modelo está en <a href="#recuperacion">Recuperación</a>.</p>'
                  + _validation_html(result.get("model_validation") or {}),
                  "cómo se elige la zona del día")
    dq = _load(root, "data_quality.json")
    cov = dq.get("coverage_28d") if isinstance(dq.get("coverage_28d"), dict) else {}
    cov_rows = "".join(f'<tr><th>{esc(k)}</th><td>{esc(v.get("days") if isinstance(v, dict) else v)}</td></tr>'
                       for k, v in list(cov.items())[:12])
    ch = ready.get("chain") or {}
    chain = " · ".join(f'{esc(k)} {esc((ch.get(k) or {}).get("id"))}' for k in ("sync", "heart", "advanced", "crossfit") if ch.get(k))
    quality = card("Calidad y trazabilidad",
                   f'<p class="kv"><span>Calidad de datos <b>{num(dq.get("score"))}</b>/100</span><span>{esc(dq.get("status") or "")}</span>'
                   f'<span>Ciclo <b>{esc(ready.get("cycle_id") or "—")}</b></span><span>{esc(ready.get("status") or "")}</span></p>'
                   + _fresh_html(dq)
                   + (f'<p class="muted">Ejecuciones: {chain}</p>' if chain else "")
                   + (f'<details class="det"><summary>Cobertura de 28 días</summary><table class="tbl">{cov_rows}</table></details>' if cov_rows else "")
                   + '<p class="muted">La calidad describe los datos, no el software.</p>')
    out += [models, quality]
    for name, fn, arg in (("dias", _days_html, ex.get("days")), ("historico", _history_html, ex.get("history"))):
        try:
            h = fn(arg)
            if name == "historico" and '<ul class="clean hist">' in h:  # V9.40: la lista larga, plegada
                n = h.count("<li>")
                h = h.replace('<ul class="clean hist">', f'<details class="det"><summary>Ver los {n} informes</summary><ul class="clean hist">', 1)
                h = h.replace("</ul></section>", "</ul></details></section>", 1)
            out.append(h)
        except Exception as exc:  # noqa: BLE001 — opcional
            failed(f"panel_v9:sistema_{name}", exc)
    return "".join(x.replace('<section class="card"', '<section class="card old"', 1) for x in out if x)


def balance_card(w: dict | None) -> str:
    """V9.63: tirón frente a empuje y carga de agarre (hasta el 22/12/2026 solo se veían en la página de registro)."""
    w = w if isinstance(w, dict) else {}
    eq, g = w.get("equilibrio") or {}, w.get("agarre") or {}
    tot = (eq.get("reps_28d") or {}).get("total") or {}
    if not tot and not g.get("reps_7d"):
        return ""
    from .informe_noche import patterns
    r = _fnum(eq.get("tiron_empuje_28d"))
    lead = takeaway(f'En 28 días, <b>{num(tot.get("tiron") or 0)}</b> repeticiones de tirón y <b>{num(tot.get("empuje") or 0)}</b> de empuje'
                    + (f': <b>{num(r, 2)}</b> de tirón por cada una de empuje.' if r is not None else "."),
                    "" if r is None else "ok" if 0.8 <= r <= 1.25 else "warn")
    unknown = ", ".join(esc(x.get("movimiento")) for x in eq.get("sin_clasificar") or [] if isinstance(x, dict))
    if unknown:
        lead += f'<p class="alert info">No sé cómo contar: <b>{unknown}</b>. Dímelo en el chat y lo apunto.</p>'
    obs = "".join(f"<li>{esc(x)}</li>" for x in [*(eq.get("avisos") or []), *(eq.get("observaciones") or [])])
    body = lead + (f'<ul class="obs">{obs}</ul>' if obs else "") + patterns(eq)
    prev, last = [v for v in g.get("semanas_previas") or [] if _fnum(v) is not None], _fnum(g.get("reps_7d"))
    if last is not None:
        names = ["Anterior", "Hace 2 sem.", "Hace 3 sem."]
        items = [(names[i], v, "s2") for i, v in reversed(list(enumerate(prev[:3])))] + [("Últimos 7 d", last, "warn" if g.get("aviso") else "s1")]
        mean = _fnum(g.get("media_3_semanas"))
        body += ("<h3>Carga de agarre</h3>"
                 + (takeaway(esc(g["aviso"]), "warn") if g.get("aviso") else
                    f'<p class="muted">{num(last)} repeticiones con agarre en 7 días'
                    + (f'; tu media de las 3 semanas anteriores, {num(mean)}.' if mean is not None else ".") + "</p>")
                 + bars_h(items, max([v for _, v, _ in items] + [1])))
        sore: dict[str, list[str]] = {}
        for m in g.get("molestias") or []:
            if isinstance(m, dict) and m.get("zona"):
                sore.setdefault(str(m["zona"]), []).append(ddmm(m.get("fecha")))
        if sore:
            body += ('<p class="muted">Molestias de antebrazo, codo o muñeca en 2 semanas: '
                     + "; ".join(f'{esc(z)} ({", ".join(d)})' for z, d in sore.items()) + ".</p>")
    how = " ".join(esc(x) for x in (eq.get("nota"), g.get("nota")) if x)
    return card("¿Equilibro tirón y empuje?", body + (f'<details class="det"><summary>Cómo se cuenta</summary><p class="muted">{how}</p></details>' if how else ""),
                "repeticiones de fuerza y de WOD · orientativo", ident="equilibrio")


def _patterns_css() -> str:
    from .informe_noche import PATTERNS_CSS
    return PATTERNS_CSS


def _lx_css() -> str:
    from .longitudinal import CSS as lx
    return lx


CSS = """
.top{display:flex;justify-content:space-between;align-items:flex-end;gap:10px;flex-wrap:wrap}
.tabs{position:sticky;top:0;z-index:5;display:flex;gap:4px;padding:6px;background:var(--surface);border:1px solid var(--line);border-radius:14px;overflow-x:auto}
.tabs a{flex:1;text-align:center;padding:8px 10px;border-radius:10px;color:var(--text-2);text-decoration:none;font-weight:600;font-size:14px;white-space:nowrap}
.tabs a.on{background:var(--s1);color:#fff}.tabs a:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
.pane{display:flex;flex-direction:column;gap:14px}.pane[hidden]{display:none}
.col{display:flex;flex-direction:column;gap:14px;min-width:0}
.big3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0}.big3 div{background:var(--surface-2);border-radius:12px;padding:8px 10px}
.glance{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:0 0 14px}.glance div{background:var(--surface);border:1px solid var(--border, rgba(0,0,0,.08));border-radius:12px;padding:8px 10px;min-width:0}
.glance span{display:block;font-size:12px;color:var(--text-2)}.glance b{display:block;font-size:17px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.glance small{font-size:11px;color:var(--text-2)}
@media (max-width:480px){.glance{grid-template-columns:repeat(2,1fr)}}
.big3 span{display:block;font-size:12px;color:var(--text-2)}.big3 b{font-size:22px;font-variant-numeric:tabular-nums}
.hero details{margin-top:6px;font-size:13px}.hero summary{cursor:pointer;color:var(--s1);font-weight:600}
.tk{margin:0 0 12px;font-size:14px;font-weight:600;padding:8px 12px;border-radius:10px;background:var(--surface-2)}.tk.ok{background:var(--ok-w)}.tk.bad,.tk.warn{background:var(--warn-w)}
.rr{padding:8px 0;border-top:1px solid var(--line)}.rr:first-of-type{border-top:0}
.rr-h{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:baseline}.rr-n{font-weight:600;font-size:14px}
.rr-v{font-size:20px;font-weight:700;text-align:right;font-variant-numeric:tabular-nums}.rr-v small{font-size:12px;color:var(--text-2);font-weight:500}
.rr-s{grid-column:1/-1;font-size:12px;font-weight:600}.rr-s.ok{color:var(--text-2)}.rr-s.good{color:var(--ok)}.rr-s.bad{color:var(--bad)}.rr-s.na{color:var(--text-3)}
.rr-t{position:relative;display:block;height:14px;margin:6px 0 4px;border-radius:7px;background:var(--surface-2)}.rr-t.empty{opacity:.5}
.rr-t em{position:absolute;top:0;bottom:0;background:var(--s1);opacity:.22;border-radius:7px}
.rr-m{position:absolute;top:1px;bottom:1px;width:2px;background:var(--text-3)}
.rr-d{position:absolute;top:50%;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;border:2px solid var(--surface)}
.rr-d.ok{background:var(--s1)}.rr-d.good{background:var(--ok)}.rr-d.bad{background:var(--bad)}.rr-d.na{background:var(--text-3)}
.rr-r{margin:0;font-size:11px;color:var(--text-3)}
.sw.band{background:var(--s1);opacity:.3}.sw.med{background:var(--text-3);width:3px}.sw.dot{background:var(--s1);border-radius:50%}
.ratio-t{position:relative;display:block;height:14px;border-radius:7px;background:var(--surface-2);overflow:hidden}
.ratio-t em{position:absolute;top:0;bottom:0;background:var(--ok);opacity:.18}.ratio-t b{position:absolute;top:0;bottom:0;width:2px;background:var(--text-3)}
.ratio-t i{position:absolute;inset:3px auto 3px 0;border-radius:5px}.ratio-l{display:flex;justify-content:space-between;font-size:11px;color:var(--text-3);margin-top:3px}
.chip-l{padding:3px 10px;border-radius:999px;font-size:12px;font-weight:600;background:var(--surface-2)}
.chip-l.l0{color:var(--ok)}.chip-l.l1{color:var(--s1)}.chip-l.l2{color:var(--warn)}.chip-l.l3{color:var(--bad)}
.lead{margin:0 0 10px;font-size:14px}
.tbl td.bad{color:var(--bad);font-weight:700}
.sess-l{list-style:none;margin:0 0 12px;padding:0}.sess-l li{display:grid;grid-template-columns:3.2em 1fr auto;gap:10px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.day-h{margin:14px 0 2px;text-transform:capitalize}
.wks{display:flex;flex-direction:column;gap:8px}.wk{display:grid;grid-template-columns:4.2em 1fr 3.4em;gap:4px 8px;align-items:center;font-size:13px}
.wk-t{height:12px;border-radius:6px;background:var(--surface-2);overflow:hidden}.wk-t i{display:block;height:100%;background:var(--s1);border-radius:6px}
.wk-v{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}.wk-s{grid-column:2/-1;font-size:11px;color:var(--text-3)}
.met{padding:10px 0;border-top:1px solid var(--line)}.met:first-of-type{border-top:0}.met-h{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.met-h span:not(.pill){color:var(--text-3);font-size:12px;text-transform:capitalize}.met-r{margin:4px 0;font-size:13px;color:var(--text-2)}
.cmp{margin-top:6px;padding:8px 10px;border-radius:10px;background:var(--surface-2)}.cmp-h{margin:0 0 6px;font-size:12px;font-weight:600;color:var(--text-2)}
.cmp-g{display:grid;grid-template-columns:5.5em 1fr 1fr;gap:3px 8px;font-size:12px}.cmp-g b{font-size:11px;color:var(--text-3);text-transform:capitalize}
.cmp-g span:nth-child(3n+1){color:var(--text-3)}
.mx1{display:grid;grid-template-columns:1fr 120px 5.5em;gap:10px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}.mx1:first-of-type{border-top:0}
.mx1 small{display:block;color:var(--text-3);font-size:12px}.mx1-v{text-align:right;font-weight:700;font-size:18px;font-variant-numeric:tabular-nums;white-space:nowrap}
.mx1-v span{display:block;font-size:12px}.mx1-v .up{color:var(--ok)}.mx1-v .down{color:var(--text-3)}
.spark{width:120px;height:40px}.spark .ln{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.gp{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:8px}.gp-i{background:var(--surface-2);border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:2px}
.gp-i span{font-size:12px;color:var(--text-2)}.gp-i b{font-size:18px;font-variant-numeric:tabular-nums}.gp-i small{font-size:11px;color:var(--text-3)}
.alert{margin:0;padding:10px 14px;border-radius:12px;font-size:14px;border:1px solid var(--line)}.alert.warn{background:var(--warn-w)}.alert.info{background:var(--surface-2)}
.wk-t{display:flex}.wk-t i:first-child{border-radius:6px 0 0 6px}.wk-t i.est{background:var(--s1);opacity:.35;border-radius:0 6px 6px 0}.sw.s1b{background:var(--s1)}.sw.estb{background:var(--s1);opacity:.35}
em.due{color:var(--warn);font-style:normal;font-weight:600}.card details summary{cursor:pointer;color:var(--s1);font-weight:600;font-size:13px;margin-top:8px}.sk{padding:8px 0;border-top:1px solid var(--line)}.sk:first-of-type{border-top:0}.sk small{display:block;color:var(--text-3);font-size:12px}.sk p{margin:4px 0;font-size:13px}
@media (max-width:480px){.big3 b{font-size:18px}.big3 div{padding:6px 8px}.mx1{grid-template-columns:1fr 5.5em;grid-template-areas:"n v" "s s"}
.mx1>div:first-child{grid-area:n}.mx1 .spark{grid-area:s;width:100%;height:44px}.mx1-v{grid-area:v}}
@media print{.tabs{display:none}.pane[hidden]{display:flex}}
"""


# V10: capa de diseño (solo estética). Va al final para mandar sobre el CSS heredado del informe visual;
# no cambia el HTML ni los datos. Paleta fría, tipografía más firme, tarjetas con relieve suave,
# portada con el color de la decisión y, en el móvil, barra de pestañas inferior con iconos.
CSS_THEME = """
:root{color-scheme:light;--bg:#f3f4f7;--surface:#fff;--surface-2:#f1f3f7;--line:#e4e7ee;--text:#0f1420;--text-2:#4a5263;--text-3:#7b8394;
--s1:#3b6cf6;--ok:#0f9d66;--warn:#c4850a;--bad:#df4338;--ok-w:#e4f6ed;--warn-w:#fcf2db;--bad-w:#fde7e5;
--shadow:0 1px 2px rgba(16,24,40,.04),0 6px 20px rgba(16,24,40,.05);--glass:rgba(255,255,255,.78);--r:20px;
--font:"Inter","SF Pro Text",-apple-system,system-ui,"Segoe UI",Roboto,sans-serif}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#0a0c11;--surface:#12151c;--surface-2:#1a1e27;--line:#232834;--text:#eef1f6;--text-2:#a9b1c1;--text-3:#737c8f;
--s1:#6b8cff;--ok:#34d399;--warn:#f5b544;--bad:#f87171;--ok-w:rgba(52,211,153,.12);--warn-w:rgba(245,181,68,.13);--bad-w:rgba(248,113,113,.13);
--shadow:inset 0 1px 0 rgba(255,255,255,.035),0 8px 24px rgba(0,0,0,.25);--glass:rgba(18,21,28,.72)}}
html{-webkit-text-size-adjust:100%}
body{font-family:var(--font);font-size:15px;letter-spacing:-.005em;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;
background:radial-gradient(1100px 460px at 50% -220px,color-mix(in srgb,var(--s1) 16%,transparent),transparent 72%) no-repeat,var(--bg)}
main{max-width:1040px;gap:16px;padding-top:max(20px,env(safe-area-inset-top))}
b,strong{font-weight:650}
.muted{color:var(--text-3)}
/* cabecera */
.top{align-items:center;padding:4px 2px 2px}
.top .eyebrow{display:flex;align-items:center;gap:8px;font-weight:650;letter-spacing:.08em;font-size:11px;color:var(--text-2)}
.top .eyebrow::before{content:"";width:22px;height:22px;border-radius:7px;flex:0 0 22px;
background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 12h4l2.5-6 4 12 2.5-6H21'/%3E%3C/svg%3E") center/14px no-repeat,linear-gradient(135deg,var(--s1),#8b5cf6)}
h1{font-size:30px;font-weight:720;letter-spacing:-.03em;margin:6px 0 0}
.top .chips{gap:8px}
.top .pill{display:inline-flex;align-items:center;gap:6px;padding:4px 11px;font-weight:600}
.top .pill::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
.chip{padding:4px 11px;border:1px solid var(--line);background:var(--surface);font-weight:500}
/* pestañas */
.tabs{top:10px;padding:5px;gap:2px;border-radius:16px;background:var(--glass);border:1px solid var(--line);box-shadow:var(--shadow);
-webkit-backdrop-filter:saturate(170%) blur(18px);backdrop-filter:saturate(170%) blur(18px);scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tabs a{font-size:13.5px;padding:9px 12px;border-radius:11px;transition:background .2s,color .2s}
.tabs a:hover{color:var(--text);background:var(--surface-2)}
.tabs a.on{background:var(--text);color:var(--bg);box-shadow:0 2px 8px rgba(0,0,0,.12)}
/* tarjetas */
.card{border-radius:var(--r);padding:20px;border:1px solid var(--line);box-shadow:var(--shadow)}
.card>h2,.card h2{font-size:17px;font-weight:680;letter-spacing:-.02em;margin-bottom:2px}
.card>.sub{font-size:12.5px;color:var(--text-3);margin:0 0 14px}
h3{font-size:11px;text-transform:uppercase;letter-spacing:.07em;color:var(--text-3);font-weight:650}
.grid{gap:16px}.col,.pane{gap:16px}
/* decisión de hoy */
.hero{--zc:var(--s1);position:relative;overflow:hidden;border:1px solid color-mix(in srgb,var(--zc) 35%,var(--line));
background:radial-gradient(130% 120% at 0% 0%,color-mix(in srgb,var(--zc) 17%,transparent),transparent 58%),var(--surface)}
.hero.z-ok{--zc:var(--ok)}.hero.z-warn{--zc:var(--warn)}.hero.z-bad{--zc:var(--bad)}
.hero::before{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:linear-gradient(90deg,var(--zc),color-mix(in srgb,var(--zc) 20%,transparent))}
.hero .eyebrow{font-size:11px;font-weight:650;letter-spacing:.08em;color:color-mix(in srgb,var(--zc) 75%,var(--text))}
.hero h2{font-size:28px;font-weight:740;letter-spacing:-.03em;line-height:1.15;margin-top:4px}
.hero>p{font-size:15px;line-height:1.55;color:var(--text-2);margin:14px 0 0}
.hero .pill{padding:4px 12px;font-size:12px;text-transform:uppercase;letter-spacing:.06em}
.big3{gap:10px;margin:16px 0 0}
.big3 div{background:color-mix(in srgb,var(--surface) 65%,transparent);border:1px solid var(--line);border-radius:14px;padding:11px 13px}
.big3 span,.glance span,.gp-i span,.t-l{font-size:10.5px!important;text-transform:uppercase;letter-spacing:.07em;font-weight:600;color:var(--text-3)}
.big3 b{font-size:24px;font-weight:720;letter-spacing:-.02em}
.big3 b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hero details{margin-top:12px}.hero details ul{color:var(--text-2);font-size:14px;line-height:1.5}
/* de un vistazo */
.glance{gap:10px;margin:0}
.glance div{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:12px 14px;box-shadow:var(--shadow)}
.glance b{font-size:18px;font-weight:700;letter-spacing:-.02em;margin:3px 0 1px}.glance small{color:var(--text-3)}
/* avisos y conclusiones */
.alert{border-radius:14px;padding:12px 14px 12px 16px;border:1px solid var(--line);position:relative;line-height:1.5}
.alert::before{content:"";position:absolute;left:0;top:10px;bottom:10px;width:3px;border-radius:3px;background:var(--s1)}
.alert.info{background:color-mix(in srgb,var(--s1) 7%,var(--surface))}
.alert.warn{background:var(--warn-w)}.alert.warn::before{background:var(--warn)}
.tk{font-weight:500;line-height:1.5;border-radius:12px;padding:10px 14px;border:1px solid transparent}
.tk.ok{border-color:color-mix(in srgb,var(--ok) 22%,transparent)}.tk.warn,.tk.bad{border-color:color-mix(in srgb,var(--warn) 25%,transparent)}
.hint{border-radius:12px;border:1px dashed var(--line)}
/* frente a tu normal */
.rr{padding:12px 0}
.rr-n{font-size:14px}.rr-v{font-size:22px;font-weight:720;letter-spacing:-.02em}
.rr-t{height:10px;border-radius:6px;margin:8px 0 6px}.rr-t em{opacity:.2;border-radius:6px}
.rr-d{width:16px;height:16px;margin:-8px 0 0 -8px;border:3px solid var(--surface);box-shadow:0 1px 4px rgba(0,0,0,.25)}
.rr-m{width:2px;border-radius:1px}
/* barras y pastillas */
.ratio-t,.wk-t,.hb-t{height:10px;border-radius:6px}
.pill{letter-spacing:.01em}
.chip-l{border:1px solid color-mix(in srgb,currentColor 25%,transparent);background:color-mix(in srgb,currentColor 8%,transparent);font-weight:600}
.wb-v{font-size:40px;letter-spacing:-.03em}
.gp-i,.sv,.cmp,.big3 div{min-width:0}
.gp-i{border:1px solid var(--line);border-radius:14px;padding:12px 14px}.gp-i b{font-size:19px;font-weight:700;letter-spacing:-.02em}
.tile{border-radius:16px;box-shadow:var(--shadow)}.t-v{letter-spacing:-.03em}
/* listas de sesiones */
.sess-l li{padding:12px 4px;transition:background .15s}
.sess-l li:hover{background:var(--surface-2)}
.s-t{font-size:13px;color:var(--text-3)}.s-n{font-size:14.5px;line-height:1.4}
.sess summary{padding:12px 0}
.mx1-v{letter-spacing:-.02em}
/* tablas */
.tbl{font-size:13.5px}.tbl th,.tbl td{padding:9px 6px}
.tbl thead th{font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;font-weight:600}
.tbl tbody tr:last-child td{border-bottom:0}
.tbl-x{overflow-x:auto}
.card details summary{font-size:13px}
.legend{color:var(--text-3)}
.chart .tick{fill:var(--text-3)}.chart .grid{stroke:var(--line);opacity:.8}
/* pie */
.trace{border-top:1px solid var(--line);padding-top:16px;margin-top:6px;text-align:center}
.trace a{text-decoration:none;font-weight:600}.trace a:hover{text-decoration:underline}
/* movimiento suave al cambiar de pestaña */
@keyframes v10in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.pane:not([hidden])>*{animation:v10in .35s cubic-bezier(.2,.8,.2,1) both}
.pane:not([hidden])>*:nth-child(2){animation-delay:.04s}.pane:not([hidden])>*:nth-child(3){animation-delay:.08s}.pane:not([hidden])>*:nth-child(n+4){animation-delay:.12s}
@media (prefers-reduced-motion:reduce){.pane:not([hidden])>*{animation:none}}
/* móvil: barra de pestañas abajo, con iconos */
@media (max-width:640px){
main{padding-bottom:calc(104px + env(safe-area-inset-bottom))}
h1{font-size:26px}
.card{padding:16px;border-radius:18px}
.hero h2{font-size:24px}
.big3{gap:8px}.big3 div{padding:9px 10px}.big3 b{font-size:18px;overflow-wrap:anywhere;display:block}
.tabs{position:fixed;top:auto;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:20;border-radius:22px;padding:6px;overflow:visible;
box-shadow:0 10px 32px rgba(0,0,0,.22)}
.tabs a{display:flex;flex-direction:column;align-items:center;gap:3px;padding:7px 1px 6px;font-size:10px;font-weight:600;letter-spacing:-.02em;
border-radius:16px;overflow:hidden;text-overflow:ellipsis;min-width:0}
.tabs a::before{content:"";width:22px;height:22px;background:currentColor;-webkit-mask:var(--ico) center/22px no-repeat;mask:var(--ico) center/22px no-repeat}
.tabs a.on{background:color-mix(in srgb,var(--s1) 16%,transparent);color:var(--s1);box-shadow:none}
.tabs a[data-t=hoy]{--ico:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 12h4l2.5-6 4 12 2.5-6H21'/%3E%3C/svg%3E")}
.tabs a[data-t=recuperacion]{--ico:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z'/%3E%3C/svg%3E")}
.tabs a[data-t=entrenos]{--ico:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6.5 6.5v11M17.5 6.5v11M3.5 9v6M20.5 9v6M6.5 12h11'/%3E%3C/svg%3E")}
.tabs a[data-t=progreso]{--ico:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 17l6-6 4 4 8-8'/%3E%3Cpath d='M15 7h6v6'/%3E%3C/svg%3E")}
.tabs a[data-t=rendimiento]{--ico:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 20V10M10 20V4M16 20v-7M22 20H2'/%3E%3C/svg%3E")}
.tabs a[data-t=recuperacion]{flex:1.35}.tabs a[data-t=sistema]{--ico:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 7h10M18 7h2M4 17h2M10 17h10'/%3E%3Ccircle cx='16' cy='7' r='2'/%3E%3Ccircle cx='8' cy='17' r='2'/%3E%3C/svg%3E")}
}
@media print{.tabs{display:none}.card{box-shadow:none}}
/* V9.70: enlace a la calculadora */
.calc{color:var(--s1);font-weight:600}.hero .calc-p{margin:4px 0 -8px;font-size:13px}.hero .calc{display:inline-block;padding:8px 0;text-decoration:none}
/* V9.69: adaptar la pizarra y zonas con dolor */
.adp{list-style:none;margin:0;padding:0}.adp li{padding:8px 0;border-top:1px solid var(--line);font-size:14px;line-height:1.45;color:var(--text-2)}.adp li:first-child{border-top:0}
.adp b{color:var(--text)}.hero .adp{margin-top:4px;padding:0}.adp-s{margin:8px 0 0;font-size:14px;line-height:1.45}
.pain{border-color:color-mix(in srgb,var(--warn) 40%,var(--line))}
/* V9.18: Hoy compacta */
.hero-r{display:flex;align-items:center;gap:16px}.hero-m{min-width:0;display:flex;flex-direction:column;gap:4px}.hero-m .pill{align-self:flex-start}
.hero-m h2{margin:0}.hero-l{margin:0!important;font-size:13.5px!important;color:var(--text-2)}
.ring{width:104px;height:104px;flex:none}.ring-v{font-size:30px;font-weight:800;fill:var(--text)}.ring-l{font-size:10px;fill:var(--text-3)}
.wkx{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:2px}.wkx-d{display:flex;flex-direction:column;align-items:center;gap:5px;padding:6px 0;border-radius:12px}
.wkx-d.today{background:var(--surface-2)}.wkx-l{font-size:11px;font-weight:600;color:var(--text-3)}.wkx-b{height:54px;display:flex;align-items:flex-end}
.wkx-b i{display:block;width:16px;border-radius:5px;background:var(--s1)}.wkx-b i.z{background:var(--line)}.wkx-n{font-size:11px;color:var(--text-2)}
.wkx-s{font-size:10px;font-weight:700;padding:2px 5px;border-radius:6px;background:var(--surface-2);color:var(--text-3)}
.wkx-s.s-TN{background:#e0e7ff;color:#3730a3}.wkx-s.s-MT,.wkx-s.s-M{background:var(--warn-w);color:#92400e}
.wkx-z{width:8px;height:8px;border-radius:50%;background:var(--line)}.wkx-z.ok{background:var(--ok)}.wkx-z.warn{background:var(--warn)}.wkx-z.bad{background:var(--bad)}
.tx{display:grid;grid-template-columns:minmax(0,1fr) 110px 4.6em;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)}
.tx:last-of-type{border-bottom:0}.tx-n{display:flex;flex-direction:column;gap:2px;min-width:0}.tx-n b{font-size:14px}
.tx-v{text-align:right;font-size:20px;font-weight:720;font-variant-numeric:tabular-nums}.tx-v small{font-size:12px;font-weight:400;color:var(--text-3)}
.spk-b{fill:var(--s1);opacity:.14}.spk-l{fill:none;stroke:var(--s1);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.spk-d{fill:var(--s1);stroke:var(--surface);stroke-width:1.5}.spk.empty{display:block;width:110px;height:34px}
.hrc{margin:4px 0 2px}.hzb{opacity:.13}.hzb1{fill:var(--s1)}.hzb2{fill:var(--ok)}.hzb3{fill:var(--warn)}.hzb4{fill:var(--s4)}.hzb5{fill:var(--bad)}.old .chg-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.old .chg-card{background:var(--surface-2);border-radius:12px;padding:10px 12px;min-width:0}.old .chg-top{display:flex;justify-content:space-between;font-size:12px;color:var(--text-2)}.old .chg-ar{font-style:normal;font-weight:800}.old .chg-card.pos .chg-ar,.old .chg-card.pos .chg-chip{color:var(--ok)}.old .chg-card.neg .chg-ar,.old .chg-card.neg .chg-chip{color:var(--bad)}.old .chg-val b{font-size:22px;font-weight:750}.old .chg-val small{font-size:12px;color:var(--text-3);margin-left:3px}.old .chg-bot{display:flex;justify-content:space-between;align-items:center;gap:6px;font-size:12px;font-weight:700}.old .chg-sp{width:64px;height:22px;flex:none}.old .chg-card.pos .chg-sp{stroke:var(--ok);fill:var(--ok)}.old .chg-card.neg .chg-sp{stroke:var(--bad);fill:var(--bad)}.old .chg-sp path{fill:none}.old .chg-note{font-size:12px;color:var(--text-2)}.old .sg-models{display:flex;gap:8px;margin:6px 0 10px}.old .sg-m{flex:1;background:var(--surface-2);border-radius:12px;padding:8px 10px}.old .sg-m b{display:block;font-size:22px}.old .sg-m span{font-size:12px;color:var(--text-2)}.old .sg-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px}.old .sg-col.fav h3{color:var(--ok)}.old .sg-col.res h3{color:var(--bad)}.old .sg-adv{font-size:14px;margin:10px 0 4px}.old .big{font-size:34px;font-weight:800;margin:4px 0}.old .big small{font-size:14px;color:var(--text-2)}.old ul.parts li{display:flex;justify-content:space-between}.old .tip-line{font-size:13px;background:var(--surface-2);border-radius:10px;padding:8px 10px}.old ol.plan{list-style:none;margin:0;padding:0}.old ol.plan li{display:grid;grid-template-columns:3em 1fr;gap:10px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}.old .pd{text-align:center;color:var(--text-3);font-size:11px;line-height:1.2}.old .pd b{font-size:17px;color:var(--text)}.old .why{color:var(--text-3);font-size:12px}.old .k-hard b:first-child{color:var(--bad)}.old .k-mod b:first-child{color:var(--warn)}.old .k-light b:first-child{color:var(--s1)}.old .k-rest b:first-child{color:var(--ok)}.yday{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 10px;font-size:12px}.yday-l{color:var(--text-3)}.yc{padding:3px 9px;border-radius:999px;font-weight:650;background:var(--surface-2)}.yc.ok{color:var(--ok);background:var(--ok-w)}.yc.bad{color:var(--bad);background:var(--bad-w)}.plan7{list-style:none;margin:0;padding:0}.plan7 li{display:grid;grid-template-columns:2.6em 9em 3.8em 1fr;gap:8px;align-items:center;padding:8px 0;border-top:1px solid var(--line);font-size:13px}.plan7 li:first-child{border-top:0}.pl-d{display:flex;flex-direction:column;align-items:center;font-size:11px;color:var(--text-3);line-height:1.1;text-transform:capitalize}.pl-d b{font-size:16px;color:var(--text)}.pl-k{font-weight:700;font-size:12px;padding:3px 8px;border-radius:999px;text-align:center;white-space:nowrap}.pl-k.ok{background:var(--ok-w);color:var(--ok)}.pl-k.warn{background:var(--warn-w);color:var(--warn)}.pl-k.bad{background:var(--bad-w);color:var(--bad)}.pl-k.s1{background:color-mix(in srgb,var(--s1) 14%,transparent);color:var(--s1)}.pl-k.na{background:var(--surface-2);color:var(--text-2)}.pl-s{font-size:12px;font-weight:650;color:var(--text-2)}.pl-w{font-size:12px;color:var(--text-3)}.fc-l{margin:12px 0 2px}.pl-f{grid-column:2/-1;display:grid;grid-template-columns:minmax(0,1fr) 2.6em 7.4em;gap:8px;align-items:center;font-size:12px}.fc-t{position:relative;height:8px;border-radius:999px;background:var(--surface-2)}.fc-t i{position:absolute;top:0;bottom:0;border-radius:999px;background:currentColor;opacity:.28}.fc-t b{position:absolute;top:50%;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;background:currentColor;box-shadow:0 0 0 2px var(--surface)}.pl-f.ok{color:var(--ok)}.pl-f.warn{color:var(--warn)}.pl-f.bad{color:var(--bad)}.fc-n{font-weight:750;font-variant-numeric:tabular-nums;text-align:right}.fc-w{font-weight:650}.sgx{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:10px;margin-top:8px}.sg-col.fav h3{color:var(--ok)}.sg-col.res h3{color:var(--bad)}.tonight{font-size:14px;margin:4px 0}@media (max-width:480px){.plan7 li{grid-template-columns:2.4em 9em 1fr}.pl-w{grid-column:2/-1}}.old .rs-svg{width:100%;height:auto;display:block;margin:8px 0}.old .rs-band{fill:var(--s1);opacity:.14}.old .rs-med{stroke:var(--text-3);stroke-dasharray:4 4;stroke-width:1}.old .rs-line,.old .pg-line{fill:none;stroke:var(--s1);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.old .rs-dot{fill:var(--s1)}.old .rs-hot{fill:var(--s4)}.old .rs-last{stroke:var(--surface);stroke-width:2}.old .rs-top{display:flex;gap:8px;align-items:center;flex-wrap:wrap}th small.role{display:block;font-size:11px;color:var(--text-3);font-weight:400}.old .h2sub{margin:0 0 10px;color:var(--text-2);font-size:13px}.old .scroll{overflow-x:auto}.old table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}.old th,.old td{padding:6px 4px;border-bottom:1px solid var(--line);text-align:left}.old .num{text-align:right}.old .tile{background:var(--surface-2);border-radius:12px;padding:10px 12px;margin:6px 0}.old .tile .value{font-size:26px;font-weight:800}.old .tile .value small{font-size:13px;font-weight:500;color:var(--text-2);margin-left:4px}.old .delta{font-size:12px;color:var(--text-2)}.old ul.clean{list-style:none;margin:0;padding:0}.old ul.clean li{padding:6px 0;border-bottom:1px solid var(--line);font-size:13px}.old a{color:var(--s1)}.old .rs-chip{display:inline-block;padding:2px 8px;border-radius:999px;background:var(--surface-2);font-size:12px;margin:2px 4px 2px 0}.old .rs-alert{color:var(--warn);font-size:13px}.old .steps{display:flex;flex-wrap:wrap;gap:6px;list-style:none;padding:0}.old .steps li{background:var(--surface-2);border-radius:8px;padding:4px 8px;font-size:12px}.old .rn-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:10px}.old .lf{background:var(--surface-2);border-radius:12px;padding:10px 12px}.old .lf-title{font-weight:700}.old .pg-note{font-size:12px;color:var(--text-3)}
.feel{display:flex;align-items:center;justify-content:space-between;gap:12px}summary.feel{cursor:pointer;list-style:none}summary.feel::-webkit-details-marker{display:none}.feel-x[open] summary.feel{margin-bottom:8px}.feel h2{margin:0 0 4px}.feel .muted{margin:0}
.feel .wb-v{font-size:28px;font-weight:800}.det{margin-top:10px}.det summary,.more>summary{cursor:pointer;color:var(--s1);font-weight:600}
.more{margin:4px 0 0}.more>summary{display:block;text-align:center;padding:12px;border-radius:14px;background:var(--surface);border:1px solid var(--line);margin-bottom:14px}
"""

CSS += ".old-data{margin:8px 0;padding:10px 12px;border-radius:12px;border:2px solid #d98c00;font-weight:650}\n"

PAGE = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0a0c11" media="(prefers-color-scheme: dark)"><meta name="theme-color" content="#f3f4f7" media="(prefers-color-scheme: light)"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png">
<title>{{TITLE}}</title><style>{{CSS}}</style></head><body><main>{{BODY}}</main>
<script>
(function(){var tabs=[].slice.call(document.querySelectorAll('.tabs a')),panes=[].slice.call(document.querySelectorAll('.pane'));
function show(k){var ok=panes.some(function(p){return p.dataset.p===k});if(!ok)k='hoy';
panes.forEach(function(p){p.hidden=p.dataset.p!==k});tabs.forEach(function(a){var on=a.dataset.t===k;a.classList.toggle('on',on);a.setAttribute('aria-selected',on)});}
window.addEventListener('hashchange',function(){show(location.hash.slice(1));});show(location.hash.slice(1));
var old=document.querySelector('.old-data');
function age(){if(old)old.hidden=old.dataset.day===new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Madrid'}).format(new Date());}
age();document.addEventListener('visibilitychange',age);
if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js').catch(function(){});}})();
</script></body></html>"""
