"""Informe visual (V9.38, unificado en V9.39): gráficas en color del ciclo y, por la noche, el análisis completo de Claude.

V9.39: reúne en una sola página el antiguo informe visual del ciclo (modelos, sueño con fases, HRV y FC, estrés y
Body Battery, carga, sesiones de hoy, sensaciones y turnos) y el informe de la noche. Se publica como
`informe_visual.html`; `informe_noche.html` redirige aquí.

Claude escribe a las 23:10 `app/informe_noche.md` (primera línea `<!-- cycle_id: … -->`) y marca dónde van las
gráficas con líneas `<!-- grafica:CLAVE -->`. Esta página pinta el texto y sustituye cada marca por la gráfica,
hecha aquí en SVG con los datos del ciclo (sin librerías ni red, en claro y oscuro). Si el texto de esta noche
aún no está, la página muestra igualmente todas las gráficas.

Solo usa cifras que ya están en los archivos: readiness_v3 (decisión y tendencia de 28 días), panel_claude
(progreso y equilibrio de patrones) e history/sessions.csv (sRPE semanal). No calcula modelos nuevos.
"""
from __future__ import annotations

import csv
import re
from datetime import date as _date, timedelta
from pathlib import Path

from . import visual_report as vr
from .mdhtml import render as md_render

MD_FILE = "app/informe_noche.md"
CYCLE = re.compile(r"<!--\s*cycle_id:\s*([0-9]{4}-[0-9]{2}-[0-9]{2}[^\s>]*)\s*-->")
MARK = re.compile(r"^\s*<!--\s*grafica:\s*([a-z_]+)\s*-->\s*$")
ORDER = ("modelos", "recuperacion", "vfc", "sueno", "fc", "energia", "carga", "calendario", "semanas", "hoy", "sensaciones",
         "progreso", "patrones", "turnos")
FROM_VR = ("modelos", "sueno", "fc", "energia", "carga", "hoy", "sensaciones", "turnos")
# V9.46: índice de saltos del informe (etiqueta corta de cada tarjeta)
NAV = {"modelos": "Modelos", "recuperacion": "Recuperación", "vfc": "VFC", "sueno": "Sueño", "fc": "Corazón",
       "energia": "Energía", "carga": "Carga", "calendario": "Calendario", "semanas": "Semanas", "hoy": "Hoy",
       "sensaciones": "Sensaciones", "progreso": "Levantamientos", "patrones": "Patrones", "turnos": "Turnos"}
GROUPS = (("tiron", "Tirón"), ("empuje", "Empuje"), ("rodilla", "Rodilla"), ("bisagra", "Bisagra"),
          ("olimpico", "Olímpico"), ("core", "Core"))

esc, num = vr.esc, vr.num


def _f(v):
    return vr._fnum(v)


def _card(title: str, sub: str, body: str, key: str) -> str:
    return (f'<section class="card nc" id="g-{key}"><h2>{esc(title)}</h2>'
            + (f'<p class="sub">{esc(sub)}</p>' if sub else "") + body + "</section>")


# ---------------------------------------------------------------- piezas visuales nuevas

def ring(score, zone: str, label: str = "") -> str:
    """Anillo de puntuación 0–100 coloreado por zona."""
    cls = vr.ZONE.get(zone, ("", "na"))[1]
    s = _f(score)
    frac = 0 if s is None else max(0.0, min(1.0, s / 100))
    r, c = 52, 2 * 3.14159 * 52
    return (f'<svg class="ring" viewBox="0 0 128 128" role="img" aria-label="{esc(label)} {num(s)} de 100">'
            f'<circle class="rg-bg" cx="64" cy="64" r="{r}"/>'
            f'<circle class="rg {cls}" cx="64" cy="64" r="{r}" stroke-dasharray="{c * frac:.1f} {c:.1f}" transform="rotate(-90 64 64)"/>'
            f'<text class="rg-v" x="64" y="70" text-anchor="middle">{num(s)}</text>'
            f'<text class="rg-l" x="64" y="90" text-anchor="middle">{esc(label)}</text></svg>')


def delta_tile(name: str, value, unit: str, ref, ref_label: str, better: str, dec: int = 0) -> str:
    """Valor de hoy con su diferencia frente a la referencia; color según si es favorable."""
    v, r = _f(value), _f(ref)
    arrow, cls = "", "na"
    if v is not None and r is not None:
        d = v - r
        if abs(d) >= (0.05 * abs(r) if r else 0.5):
            good = (d > 0) == (better == "up")
            arrow, cls = ("▲" if d > 0 else "▼"), ("ok" if good else "bad")
        else:
            arrow, cls = "=", "na"
    return (f'<div class="tile dt"><span class="t-l">{esc(name)}</span>'
            f'<span class="t-v">{num(v, dec)}<small> {esc(unit)}</small></span>'
            f'<span class="t-s"><b class="dl {cls}">{arrow}</b> {esc(ref_label)} {num(r, dec)}</span></div>')


def vfc_bars(rows: list[dict], w: int = 640, h: int = 170) -> str:
    """VFC por noche frente a tu rango: verde dentro, ámbar por debajo, azul por encima."""
    rows = [r for r in rows if vr._iso(r.get("date"))]
    vals = [r["hrv_ms"] for r in rows if _f(r.get("hrv_ms"))]
    if not vals:
        return '<p class="muted">Sin datos de VFC.</p>'
    lows = [r["hrv_low_ms"] for r in rows if _f(r.get("hrv_low_ms"))]
    highs = [r["hrv_high_ms"] for r in rows if _f(r.get("hrv_high_ms"))]
    top = max(vals + highs) * 1.1
    L, R, T, B = 8, 46, 16, 34
    n = len(rows)
    bw = (w - L - R) / n
    Y = lambda v: T + (h - T - B) * (1 - v / top)  # noqa: E731
    g = ""
    if lows and highs:
        lo, hi = lows[-1], highs[-1]
        g += (f'<rect class="hrv-band" x="{L}" y="{Y(hi):.1f}" width="{w - L - R}" height="{Y(lo) - Y(hi):.1f}"/>'
              f'<text class="tick" x="{w - R + 4}" y="{Y(hi) + 4:.1f}">{num(hi)}</text>'
              f'<text class="tick" x="{w - R + 4}" y="{Y(lo) + 4:.1f}">{num(lo)}</text>')
    for i, r in enumerate(rows):
        x = L + i * bw
        dd = _date.fromisoformat(vr._iso(r["date"]))
        v = _f(r.get("hrv_ms"))
        if v:
            lo, hi = _f(r.get("hrv_low_ms")), _f(r.get("hrv_high_ms"))
            c = "warn" if lo is not None and v < lo else "s1" if hi is not None and v > hi else "ok"
            g += (f'<rect class="bar {c}" x="{x + bw * .16:.1f}" y="{Y(v):.1f}" width="{bw * .68:.1f}" height="{h - B - Y(v):.1f}" rx="4"/>'
                  f'<text class="val" x="{x + bw / 2:.1f}" y="{Y(v) - 4:.1f}" text-anchor="middle">{num(v)}</text>')
        else:
            g += f'<text class="empty" x="{x + bw / 2:.1f}" y="{h - B - 4}" text-anchor="middle">—</text>'
        g += (f'<text class="tick" x="{x + bw / 2:.1f}" y="{h - 18}" text-anchor="middle">{vr.DIA[dd.weekday()]}</text>'
              f'<text class="tick" x="{x + bw / 2:.1f}" y="{h - 5}" text-anchor="middle">{dd.day}</text>')
    leg = ('<div class="legend"><span><i class="sw ok"></i>dentro de tu rango</span><span><i class="sw warn"></i>por debajo</span>'
           '<span><i class="sw s1"></i>por encima</span><span><i class="sw band"></i>rango normal</span></div>')
    return f'<svg class="chart" viewBox="0 0 {w} {h}" role="img">{g}</svg>{leg}'


def calendar(rows: list[dict], today: str) -> str:
    """Mapa de calor de 28 días: color por sRPE, D = descanso confirmado, letra pequeña = turno."""
    by = {vr._iso(r.get("date")): r for r in rows if vr._iso(r.get("date"))}
    if not by:
        return '<p class="muted">Sin datos.</p>'
    end = _date.fromisoformat(today)
    start = end - timedelta(days=27)
    start -= timedelta(days=start.weekday())
    loads = sorted(v for v in (_f(r.get("srpe")) for r in by.values()) if v)
    q = [loads[int(len(loads) * f)] for f in (.25, .5, .75)] if len(loads) >= 4 else [200, 400, 600]
    head = "".join(f'<span class="cl-h">{d}</span>' for d in ("L", "M", "X", "J", "V", "S", "D"))
    cells, d = "", start
    while d <= end:
        r = by.get(d.isoformat(), {})
        s = _f(r.get("srpe"))
        lvl = 0 if not s else 1 + sum(s > x for x in q)
        rest = r.get("rest_confirmed")
        shift = (r.get("shift") or "")[:2]
        cls = f"cl c{lvl}" + (" rest" if rest else "") + (" today" if d == end else "") + ("" if r else " na")
        tip = f"{d.day}/{d.month}: " + (f"sRPE {num(s)}" if s else "descanso confirmado" if rest else "sin registro")
        cells += (f'<span class="{cls}" title="{esc(tip)}"><b>{d.day}</b>'
                  f'<small>{"D" if rest and not s else esc(shift)}</small></span>')
        d += timedelta(days=1)
    leg = ('<div class="legend"><span><i class="sw c1"></i>suave</span><span><i class="sw c2"></i>media</span>'
           '<span><i class="sw c3"></i>alta</span><span><i class="sw c4"></i>muy alta</span>'
           '<span><i class="sw rest"></i>descanso (D)</span><span>MT/TN/M = turno</span></div>')
    return f'<div class="cal">{head}{cells}</div>{leg}'


def weekly_srpe(root: Path, today: str, weeks: int = 6) -> list[tuple[str, float, bool]]:
    """sRPE por semana (lunes a domingo) desde history/sessions.csv; la semana en curso va marcada."""
    path = root / "history" / "sessions.csv"
    end = _date.fromisoformat(today)
    monday = end - timedelta(days=end.weekday())
    starts = [monday - timedelta(weeks=k) for k in range(weeks - 1, -1, -1)]
    tot = {s: 0.0 for s in starts}
    try:
        with path.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if str(row.get("removed") or "0") not in ("0", ""):
                    continue
                try:
                    d = _date.fromisoformat(str(row.get("date"))[:10])
                    v = float(row.get("srpe") or 0)
                except ValueError:
                    continue
                wk = d - timedelta(days=d.weekday())
                if wk in tot and d <= end:
                    tot[wk] += v
    except OSError:
        return []
    return [(f"{s.day}/{s.month}", round(tot[s]), s == monday) for s in starts]


def week_bars(items: list[tuple[str, float, bool]], w: int = 640, h: int = 160) -> str:
    if not items or not any(v for _, v, _ in items):
        return '<p class="muted">Sin sesiones en el historial.</p>'
    L, R, T, B = 8, 8, 18, 30
    top = max(v for _, v, _ in items) * 1.12
    n = len(items)
    bw = (w - L - R) / n
    g = ""
    for i, (lab, v, cur) in enumerate(items):
        x = L + i * bw
        bh = (h - T - B) * v / top if top else 0
        g += (f'<rect class="bar {"cur" if cur else "s2"}" x="{x + bw * .18:.1f}" y="{h - B - bh:.1f}" width="{bw * .64:.1f}" height="{bh:.1f}" rx="5"/>'
              f'<text class="val" x="{x + bw / 2:.1f}" y="{h - B - bh - 5:.1f}" text-anchor="middle">{num(v)}</text>'
              f'<text class="tick" x="{x + bw / 2:.1f}" y="{h - 10}" text-anchor="middle">{esc(lab)}{" (en curso)" if cur else ""}</text>')
    return f'<svg class="chart" viewBox="0 0 {w} {h}" role="img">{g}</svg>'


def progress_multiples(prog: dict, limit: int = 4) -> str:
    """Una mini gráfica por levantamiento con barra: 1RM estimado mínimo por fecha; estrella en el mejor."""
    ex = [e for e in (prog or {}).get("ejercicios") or [] if e.get("unidad") == "barra"
          and len([p for p in e.get("puntos") or [] if _f(p.get("e1rm_min"))]) >= 3]
    ex = sorted(ex, key=lambda e: max(str(p.get("fecha")) for p in e["puntos"]), reverse=True)[:limit]
    if not ex:
        return '<p class="muted">Aún no hay levantamientos con 3 o más sesiones comparables.</p>'
    out = ""
    for e in ex:
        pts = [p for p in e["puntos"] if _f(p.get("e1rm_min"))][-6:]
        vals = [p["e1rm_min"] for p in pts]
        lo, hi = min(vals), max(vals)
        pad = (hi - lo) * .2 or 5
        lo, hi = lo - pad, hi + pad
        W, H, L, R, T, B = 300, 120, 6, 6, 18, 22
        n = max(1, len(pts) - 1)

        def X(i, L=L, W=W, R=R, n=n):
            return L + (W - L - R) * i / n

        def Y(v, T=T, H=H, B=B, lo=lo, hi=hi):
            return T + (H - T - B) * (1 - (v - lo) / (hi - lo))
        line = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
        area = f"{X(0):.1f},{H - B} {line} {X(len(vals) - 1):.1f},{H - B}"
        best = vals.index(max(vals))
        g = f'<polygon class="area s3" points="{area}"/><polyline class="ln s3" points="{line}"/>'
        for i, p in enumerate(pts):
            star = i == best
            g += f'<circle class="dot {"best" if star else "s3"}" cx="{X(i):.1f}" cy="{Y(vals[i]):.1f}" r="{5 if star else 3.5}"/>'
            if i in (0, len(pts) - 1) or star:
                g += f'<text class="val" x="{X(i):.1f}" y="{Y(vals[i]) - 8:.1f}" text-anchor="middle">{num(vals[i])}</text>'
            dd = _date.fromisoformat(p["fecha"][:10])
            g += f'<text class="tick" x="{X(i):.1f}" y="{H - 6}" text-anchor="middle">{dd.day}/{dd.month}</text>'
        last, prev_best = vals[-1], max(vals[:-1])
        if last > prev_best:
            badge = '<span class="pill ok">récord estimado</span>'
        else:
            bd = _date.fromisoformat(pts[best]["fecha"][:10])
            badge = f'<span class="pill na">mejor {num(max(vals))} · {bd.day}/{bd.month}</span>'
        lp = pts[-1]
        name = str(e["nombre"])
        out += (f'<div class="pm"><div class="pm-h"><b>{esc(name[:1].upper() + name[1:])}</b>{badge}</div>'
                f'<p class="pm-s">Última: {num(lp.get("carga"), 1)} kg × {num(lp.get("reps"))} · 1RM estimado {num(last)} kg</p>'
                f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">{g}</svg></div>')
    return (f'<div class="pms">{out}</div><p class="muted">1RM estimado mínimo (Epley, series de 10 repeticiones o menos). '
            '«Récord estimado» solo si supera todos los puntos anteriores del mismo ejercicio; son series de entrenamiento, no tests.</p>')


def patterns(eq: dict) -> str:
    """Repeticiones por patrón (fuerza + WOD) en 7 y 28 días, con la relación tirón/empuje."""
    if not eq:
        return '<p class="muted">Sin datos de equilibrio.</p>'
    out = ""
    for key, title in (("reps_7d", "Últimos 7 días"), ("reps_28d", "Últimos 28 días")):
        blk = eq.get(key) or {}
        fu, wo = blk.get("fuerza") or {}, blk.get("wod") or {}
        top = max([(fu.get(g) or 0) + (wo.get(g) or 0) for g, _ in GROUPS] + [1])
        rows = ""
        for g, name in GROUPS:
            a, b = fu.get(g) or 0, wo.get(g) or 0
            if not a and not b:
                continue
            rows += (f'<div class="pt"><span class="pt-n">{name}</span><span class="pt-t">'
                     f'<i class="s1" style="width:{a / top * 100:.1f}%"></i><i class="s4" style="width:{b / top * 100:.1f}%"></i>'
                     f'</span><b>{num(a + b)}</b></div>')
        t, e = (fu.get("tiron") or 0) + (wo.get("tiron") or 0), (fu.get("empuje") or 0) + (wo.get("empuje") or 0)
        ratio = t / e if e else None
        pos = 0 if ratio is None else min(1.0, ratio / 2) * 100
        cls = "ok" if ratio is not None and 0.8 <= ratio <= 1.25 else "warn"
        meter = (f'<div class="te"><span>Tirón / empuje <b class="{cls}">{num(ratio, 2)}</b></span>'
                 f'<span class="te-t"><em></em><i class="{cls}" style="left:{pos:.1f}%"></i></span>'
                 f'<span class="te-l"><small>0</small><small>1 = equilibrio</small><small>2</small></span></div>') if ratio is not None else ""
        out += f'<div class="ptb"><h3>{title}</h3>{rows}{meter}</div>'
    return (f'<div class="grid2">{out}</div><div class="legend"><span><i class="sw s1"></i>series de fuerza</span>'
            '<span><i class="sw s4"></i>WOD</span></div>')


# ---------------------------------------------------------------- montaje

def _tag(card: str, key: str) -> str:
    """Pone a una tarjeta del informe del ciclo el identificador que usan las marcas."""
    return card.replace('<section class="card"', f'<section class="card nc" id="g-{key}"', 1)


def charts(root: Path, rv3: dict, panel: dict, vparts: dict | None = None) -> dict[str, str]:
    today = str(rv3.get("date"))[:10]
    trend = [r for r in rv3.get("trend_28d") or [] if isinstance(r, dict)]
    t14 = trend[-14:]
    eq = ((panel.get("semana") or {}).get("equilibrio")) or {}
    out = {
        "recuperacion": _card("Recuperación, 28 días", "oficial y híbrido · la línea discontinua marca 70",
                              vr.line_chart(trend, [("v2_score", "Oficial", "s1"), ("hybrid_score", "Híbrido", "s4")],
                                            ref=70, ref_label="70"), "recuperacion"),
        "vfc": _card("VFC por noche, 14 días", "cada barra frente a tu rango normal", vfc_bars(t14), "vfc"),
        "fc": _card("FC en reposo y nocturna, 28 días", "", vr.line_chart(
            trend, [("resting_hr", "FC en reposo", "s2"), ("night_hr", "FC nocturna", "s4")]), "fc"),
        "sueno": _card("Sueño, 14 noches", "horas · en ámbar, puntuación por debajo de 60", vr.day_bars(
            t14, "sleep_hours", cls_fn=lambda r: "warn" if (_f(r.get("sleep_score")) or 100) < 60 else "s3"), "sueno"),
        "carga": _card("Carga diaria (sRPE), 14 días", "RPE × minutos · D = descanso confirmado", vr.day_bars(
            t14, "srpe", label=lambda r: "D" if r.get("rest_confirmed") else "—"), "carga"),
        "calendario": _card("Calendario de 28 días", "intensidad de la carga, descansos y turnos", calendar(trend, today), "calendario"),
        "semanas": _card("Carga semanal (sRPE), 6 semanas", "de lunes a domingo", week_bars(weekly_srpe(root, today)), "semanas"),
        "progreso": _card("Evolución de tus levantamientos", "", progress_multiples(panel.get("progreso") or {}), "progreso"),
        "patrones": _card("Equilibrio de patrones", "repeticiones de fuerza y de WOD", patterns(eq), "patrones"),
    }
    for k in FROM_VR:  # las tarjetas del informe del ciclo sustituyen a las sencillas cuando están
        if vparts and vparts.get(k):
            out[k] = _tag(vparts[k], k)
    return {k: out[k] for k in ORDER if k in out}


def _narrative(root: Path, today: str) -> tuple[str | None, str | None]:
    """Texto de Claude de esta noche (sin la línea del ciclo) y su cycle_id; None si falta o es de otro día."""
    try:
        md = (root / MD_FILE).read_text(encoding="utf-8")
    except OSError:
        return None, None
    m = CYCLE.search(md.split("\n", 1)[0])
    if not m:
        return None, None
    cid = m.group(1)
    if cid[:10] != today:
        return None, cid
    return md.split("\n", 1)[1] if "\n" in md else "", cid


def compose(md: str, blocks: dict[str, str]) -> str:
    """Texto en Markdown con las marcas sustituidas por gráficas. El texto que sigue a una gráfica (su lectura)
    va dentro de su tarjeta; las gráficas que no se citan van al final."""
    parts, buf, used, pending = [], [], [], None

    def flush():
        nonlocal buf, pending
        text = chr(10).join(buf)
        if pending is not None:
            card = blocks[pending]
            if text.strip():
                card = card[:-len("</section>")] + f'<div class="lect">{md_render(text)}</div></section>'
            parts.append(card)
        elif text.strip():
            parts.append(f'<section class="card prose">{md_render(text)}</section>')
        buf, pending = [], None

    for line in md.splitlines():
        m = MARK.match(line)
        if m and m.group(1) in blocks and m.group(1) not in used:
            flush()
            pending = m.group(1)
            used.append(pending)
        elif m:
            continue  # marca desconocida o repetida: se ignora
        elif pending is not None and line.startswith("#"):
            flush()
            buf.append(line)
        else:
            buf.append(line)
    flush()
    rest = [blocks[k] for k in ORDER if k not in used]
    if rest:
        parts.append('<h2 class="more">Más gráficas</h2>' + "".join(rest))
    return "".join(parts)


def build(root: str | Path = ".", rv3: dict | None = None) -> str:
    """Informe visual del ciclo; con ``rv3`` (instantánea de un día anterior), la página de ese día (V9.45)."""
    root = Path(root)
    snapshot = rv3 is not None
    rv3 = rv3 if snapshot else vr._load(root, "app/readiness_v3.json")
    today = str(rv3.get("date") or "")[:10]
    if not today:
        raise ValueError("readiness_v3.json sin fecha")
    panel = vr._load(root, "app/panel_claude.json")
    try:
        vparts = vr.build(root, parts=True, rv3=rv3 if snapshot else None)
    except Exception as exc:  # noqa: BLE001 — sin las tarjetas del ciclo, quedan las gráficas propias
        from .optional_blocks import failed
        failed("web:informe_visual_partes", exc)
        vparts = {}
    from .discomfort import pain_line
    from .panel_v9 import board_html
    dec = rv3.get("decision") or {}
    zone = dec.get("zone") or ""
    gd = dec.get("guidance") or {}
    reg = {r.get("id"): r for r in dec.get("registry") or [] if isinstance(r, dict)}
    trend = [r for r in rv3.get("trend_28d") or [] if isinstance(r, dict)]
    last = trend[-1] if trend else {}
    base = vr._load(root, "recovery_assessment.json").get("baseline_28d") or {}
    med = lambda k: (base.get(k) or {}).get("median")  # noqa: E731
    load = rv3.get("load") or {}
    dd = _date.fromisoformat(today)
    slot = vparts.get("slot") or "Informe"
    zname, zcls = vr.ZONE.get(zone, ("pendiente", "na"))
    head = vparts.get("head") or (f'<header><p class="eyebrow">Garmin Recovery · {esc(slot)}</p>'
                                  f'<h1>{vr.DIA[dd.weekday()]} {dd.day} {vr.MES[dd.month - 1]}</h1></header>')
    hero = (f'<section class="card hero z-{zcls} nh"><div class="nh-g">{ring((reg.get("recovery_assessment_v2") or {}).get("score"), zone, "oficial")}'
            f'<div><p class="eyebrow">Decisión del día</p><h2>{esc(gd.get("label") or "—")}</h2>'
            f'<p class="kv"><span>{vr.zone_pill(zone)}</span><span>RPE máx. <b>{num(gd.get("rpe_max"))}</b></span>'
            f'<span>Volumen <b>{esc(gd.get("volume") or "—")}</b></span></p>'
            f'<p class="sub">{esc(gd.get("text") or "")}</p></div></div>'
            + board_html(dec, gd)
            + "".join(f'<p>📍 {esc(pain_line(p))}. {esc(p["intro"])}'
                      + ("" if snapshot else ' Qué hacer con cada parte, en <a href="./">Hoy</a>.') + "</p>" for p in rv3.get("pain") or [])  # V9.69
            + "".join(f'<p class="muted">{esc(x)}</p>' for x in dec.get("divergence") or []) + "</section>")
    tiles = ('<div class="tiles">'
             + delta_tile("VFC", last.get("hrv_ms"), "ms", med("hrv_ms"), "mediana", "up")
             + delta_tile("FC en reposo", last.get("resting_hr"), "lpm", med("resting_hr"), "mediana", "down", 0)
             + delta_tile("Sueño", last.get("sleep_hours"), "h", med("sleep_hours"), "mediana", "up", 1)
             + delta_tile("Carga 7 días", load.get("week_load"), "", load.get("prev_week_load"), "semana anterior", "flat")
             + "</div>")
    blocks = charts(root, rv3, panel, vparts)
    md, cid = (None, None) if snapshot else _narrative(root, today)
    if md is not None:
        body = compose(md, blocks).replace('<section class="card prose">', '<section class="card prose" id="analisis">', 1)
    else:
        msg = ("Página del día tal como quedó su último informe: decisión, modelos y gráficas con los datos de entonces." if snapshot else
               "<b>El análisis de Claude de esta noche aún no está.</b> Llega con el cierre de las 23:10; mientras, aquí tienes las gráficas del día."
               if slot == "Cierre nocturno" else
               "El análisis completo de Claude se añade aquí con el cierre nocturno (23:10). Ahora, las gráficas del ciclo.")
        body = f'<section class="card prose"><p>{msg}</p></section>' + "".join(blocks.values())
    links = ('<p><a href="./">Panel</a> · <a href="informe_completo.html">Informe completo en texto</a></p>'
             '<p>Solo cifras de los archivos; las comparaciones no prueban causas. No es un diagnóstico médico.</p>')
    trace = vparts.get("trace") or f'<footer class="trace"><p>Fecha de datos {esc(today)}</p></footer>'
    extra = f'<p>Análisis de Claude: {esc(cid)}</p>' if cid and md is not None else ""
    trace = re.sub(r"<p><a href=\"\./\">.*?</footer>", lambda _m: extra + links + "</footer>", trace, count=1, flags=re.S)
    if "Solo cifras de los archivos;" not in trace:
        trace = trace.replace("</footer>", extra + links + "</footer>", 1)
    page = vr.PAGE.replace("</style>", CSS + "</style>")
    top = summary_and_nav(root, body, md is not None and not snapshot, snapshot)
    return page.replace("{{TITLE}}", esc(f"{slot} · {vr.ddmm(today)}")).replace("{{BODY}}", head + hero + top + tiles + body + trace)


def summary_and_nav(root: Path, body: str, with_text: bool, snapshot: bool) -> str:
    """V9.46: resumen de 3 líneas (el «En breve» de Claude del ciclo vigente) y botones para saltar a cada tarjeta."""
    lines = []
    if not snapshot:
        try:
            from .ai_analysis import lead
            lines = [x for x in (lead(root) or []) if x.strip()][:4]
        except Exception as exc:  # noqa: BLE001 — opcional
            from .optional_blocks import failed
            failed("web:informe_visual_resumen", exc)
    lines = [x for x in lines if not x.strip().lower().startswith("**en breve")][:3]
    summ = ('<section class="card summ"><p class="eyebrow">En breve</p><ul>' + "".join(f"<li>{md_inline(x)}</li>" for x in lines)
            + "</ul></section>") if lines else ""
    chips = [f'<a href="#g-{k}">{esc(v)}</a>' for k, v in NAV.items() if f'id="g-{k}"' in body]
    if with_text:
        chips.insert(0, '<a href="#analisis">Análisis</a>')
    nav = f'<nav class="jump" aria-label="Ir a">{"".join(chips)}</nav>' if chips else ""
    return summ + nav


def md_inline(text: str) -> str:
    from .mdhtml import inline
    t = text.lstrip("-• ").strip()
    return inline(t[:1].upper() + t[1:])


REDIRECT = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=informe_visual.html">'
            '<link rel="canonical" href="informe_visual.html"><title>Informe visual</title></head>'
            '<body><p><a href="informe_visual.html">Informe visual</a></p></body></html>')


PATTERNS_CSS = """.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:16px}.ptb h3{margin-top:4px}
.pt{display:grid;grid-template-columns:5.5em 1fr 3em;gap:8px;align-items:center;font-size:13px;margin:6px 0}.pt b{text-align:right;font-variant-numeric:tabular-nums}
.pt-t{display:flex;height:14px;border-radius:7px;background:var(--surface-2);overflow:hidden}.pt-t i{display:block;height:100%}
.te{margin-top:12px;font-size:13px}.te b.ok{color:var(--ok)}.te b.warn{color:var(--warn)}
.te-t{position:relative;display:block;height:10px;border-radius:5px;margin:8px 0 2px;background:linear-gradient(90deg,var(--warn) 0 40%,var(--ok) 40% 62.5%,var(--warn) 62.5%);opacity:.9}
.te-t em{position:absolute;left:50%;top:-3px;bottom:-3px;width:2px;background:var(--text)}
.te-t i{position:absolute;top:-5px;width:6px;height:20px;margin-left:-3px;border-radius:3px;background:var(--text);border:2px solid var(--surface)}
.te-l{display:flex;justify-content:space-between;color:var(--text-3)}
"""

CSS = PATTERNS_CSS + """
.card .adp{list-style:none;margin:4px 0 0;padding:0}.adp li{padding:7px 0;border-top:1px solid var(--line);font-size:14px;line-height:1.45}.adp li:first-child{border-top:0}
.nh details summary{cursor:pointer;color:var(--s1);font-weight:600;font-size:13px;margin-top:8px}
.nh-g{display:grid;grid-template-columns:120px 1fr;gap:14px;align-items:center}
.ring{width:120px;height:120px}.rg-bg{fill:none;stroke:var(--surface-2);stroke-width:12}
.rg{fill:none;stroke-width:12;stroke-linecap:round}.rg.ok{stroke:var(--ok)}.rg.warn{stroke:var(--warn)}.rg.bad{stroke:var(--bad)}.rg.na{stroke:var(--text-3)}
.rg-v{fill:var(--text);font-size:34px;font-weight:800}.rg-l{fill:var(--text-3);font-size:12px}
.dt .dl{font-weight:800}.dl.ok{color:var(--ok)}.dl.bad{color:var(--bad)}.dl.na{color:var(--text-3)}
.prose{font-size:15px;line-height:1.6}.prose h1,.prose h2{font-size:19px;margin:14px 0 6px}.prose h3{font-size:15px;color:var(--text)}
.prose table{width:100%;border-collapse:collapse;font-size:13px;margin:8px 0}.prose th,.prose td{border-bottom:1px solid var(--line);padding:5px 4px;text-align:left}
.prose pre{background:var(--surface-2);padding:10px;border-radius:10px;overflow-x:auto;font-size:12px}.prose li{margin:3px 0}
.prose .scroll{overflow-x:auto}.lect{margin-top:12px;padding-top:10px;border-top:1px solid var(--line);font-size:14px;line-height:1.55}.lect p{margin:4px 0}.lect ul,.lect ol{margin:4px 0;padding-left:20px}.more{font-size:16px;margin:8px 2px 0;color:var(--text-2)}
.chart .hrv-band{fill:var(--ok);opacity:.13}.bar.ok{fill:var(--ok)}.bar.s3{fill:var(--s3)}.bar.s2{fill:var(--s2)}.bar.cur{fill:var(--s4)}
.sw.ok{background:var(--ok)}.sw.warn{background:var(--warn)}.sw.s1{background:var(--s1)}.sw.s4{background:var(--s4)}.sw.band{background:var(--ok);opacity:.3}
.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}.cl-h{text-align:center;font-size:11px;color:var(--text-3)}
.cl{aspect-ratio:1;border-radius:9px;display:flex;flex-direction:column;align-items:center;justify-content:center;background:var(--surface-2);font-size:12px;line-height:1.1}
.cl b{font-weight:700}.cl small{font-size:10px;color:var(--text-2);min-height:11px}
.c1,.sw.c1{background:color-mix(in srgb,var(--s1) 28%,var(--surface-2))}.c2,.sw.c2{background:color-mix(in srgb,var(--s1) 52%,var(--surface-2))}
.c3,.sw.c3{background:color-mix(in srgb,var(--s4) 60%,var(--surface-2))}.c4,.sw.c4{background:var(--bad);color:#fff}.c4 small{color:#fff}
.cl.rest,.sw.rest{box-shadow:inset 0 0 0 2px var(--ok)}.cl.today{outline:2px solid var(--text);outline-offset:1px}.cl.na{opacity:.45}
.pms{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:12px}.pm{background:var(--surface-2);border-radius:12px;padding:10px 12px}
.pm-h{display:flex;justify-content:space-between;gap:8px;align-items:center}.pm-s{margin:2px 0 4px;font-size:12px;color:var(--text-2)}
.chart .area.s3{fill:var(--s3);opacity:.16}.dot.best{fill:var(--warn);stroke:var(--surface);stroke-width:2}
.summ ul{margin:6px 0 0;padding-left:0;list-style:none;display:flex;flex-direction:column;gap:6px;font-size:14px;line-height:1.45}
.jump{position:sticky;top:0;z-index:5;display:flex;gap:6px;overflow-x:auto;padding:8px 2px;background:var(--bg);scrollbar-width:none}
.jump::-webkit-scrollbar{display:none}.jump a{flex:none;padding:6px 12px;border-radius:999px;background:var(--surface);border:1px solid var(--line);
color:var(--text-2);font-size:13px;font-weight:600;text-decoration:none}.jump a:active{background:var(--surface-2)}
.card[id^="g-"],#analisis{scroll-margin-top:56px}
@media (max-width:480px){.nh-g{grid-template-columns:96px 1fr}.ring{width:96px;height:96px}}
"""
