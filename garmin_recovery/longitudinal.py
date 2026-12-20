"""V9.49: índice longitudinal de rendimiento CrossFit por dominio.

Cada test de la batería (``coaching.BATTERY``) se compara con su propia línea base (la primera vez que se hizo en la
misma versión) y con la ronda anterior. Un cambio solo cuenta como real si supera el cambio mínimo detectable (CMD) del
test, calculado con su error típico: CMD = 1,28 · √2 · ET (80 % de confianza de que no es ruido del día).

Veredicto por dominio (fuerza, halterofilia, gimnasia, motor aeróbico, metcon):
- «mejora»: algún test mejora más que su CMD y ninguno empeora más que el suyo;
- «retrocede»: algún test empeora más que su CMD y ninguno mejora;
- «mixto»: unos mejoran y otros empeoran de verdad;
- «se mantiene»: ningún cambio supera el CMD;
- «sin datos» / «solo línea base»: falta hacer el test o falta repetirlo.

Un test hecho en malas condiciones (tras un TN o con la app en rojo ese día) se muestra, pero no entra en el veredicto.
Señal de apoyo (orientativa, no entra en el veredicto): mejor marca de los entrenos en las últimas 4 semanas frente a las
4 anteriores (e1RM para fuerza, singles para halterofilia).
"""
from __future__ import annotations

import csv
import math
from datetime import date as _date, timedelta
from pathlib import Path

from . import coaching as co

# Error típico (coeficiente de variación, %) de cada test repetido en condiciones estandarizadas por atletas entrenados.
# Valores prudentes de la literatura de fiabilidad test-retest; se sustituyen por los propios cuando haya ≥ 3 repeticiones
# en pocos días (no ocurre en una batería cada 6–8 semanas, así que en la práctica rigen estos).
TYPICAL_ERROR_PCT = {
    "sentadilla_3rm": 2.0, "peso_muerto_3rm": 2.0, "banca_3rm": 2.0,
    "squat_snatch_1rm": 2.5, "squat_clean_1rm": 2.5,
    "dominadas_max": 6.0, "hspu_max": 8.0,
    "remo_2000": 1.2, "remo_500": 1.8,
    "fran": 4.0, "grace": 4.0, "helen": 3.5, "cindy": 4.0, "jackie": 3.5, "karen": 4.0,
}
Z = 1.28  # 80 % de confianza: con una batería cada 6–8 semanas, el 90 % no vería casi ningún cambio real
VERDICT_ORDER = ("mejora", "mixto", "se mantiene", "retrocede", "solo línea base", "sin datos")
SUPPORT = {  # test → (fuente en athlete_progress, nombre del ejercicio)
    "sentadilla_3rm": ("maxes", "sentadilla trasera"),
    "peso_muerto_3rm": ("maxes", "peso muerto"),
    "squat_snatch_1rm": ("olympic", "squat snatch"),
    "squat_clean_1rm": ("olympic", "squat clean"),
}


def mdc_pct(test: str) -> float:
    """Cambio mínimo detectable, en % del valor."""
    return round(Z * math.sqrt(2) * TYPICAL_ERROR_PCT.get(test, 5.0), 1)


def _gain_pct(test: str, new: float, old: float) -> float | None:
    """Cambio en % con signo de mejora (positivo = mejor), sea el test por carga, repeticiones o tiempo."""
    if not old:
        return None
    pct = (new - old) / abs(old) * 100
    return round(-pct if co.TESTS[test][2] == "low" else pct, 1)


def _call(gain: float | None, mdc: float) -> str | None:
    if gain is None:
        return None
    return "mejora" if gain >= mdc else ("empeora" if gain <= -mdc else "igual")


def bad_conditions(root: str | Path) -> tuple[dict[str, str], object]:
    """Días en rojo (del historial de informes) y calendario de turnos, para saber si un test no es comparable."""
    red: dict[str, str] = {}
    try:
        with (Path(root) / "history" / "reports.csv").open(encoding="utf-8", newline="") as fh:
            first: dict[str, tuple[str, str]] = {}  # la decisión de la mañana (primer informe del día) es la que vale
            for r in csv.DictReader(fh):
                d, g = r.get("date"), r.get("generated_at") or ""
                if d and (d not in first or g < first[d][0]):
                    first[d] = (g, (r.get("decision_zone") or "").lower())
            red = {d: "app en rojo" for d, (_, z) in first.items() if z in ("red", "rojo")}
    except OSError:
        pass
    try:
        from . import shift_calendar as sc
        cal = sc.load_calendar(str(Path(root) / "shift_calendar.json"))
    except Exception as exc:  # noqa: BLE001 — sin calendario no se marca nada por turnos
        from .optional_blocks import failed
        failed("indice:turnos", exc)
        cal = None
    return red, cal


def _condition(day: str, bad: tuple[dict[str, str], object]) -> str | None:
    red, cal = bad
    if red.get(day):
        return red[day]
    if cal is not None:
        try:
            from . import shift_calendar as sc
            if sc.resolve_day(sc.parse_day(day), cal).get("post_tn"):
                return "tras un TN"
        except (ValueError, KeyError, TypeError, AttributeError):
            return None
    return None


def support_signal(progress: dict | None, test: str, today: str) -> dict | None:
    src = SUPPORT.get(test)
    if not src or not isinstance(progress, dict):
        return None
    kind, name = src
    item = next((x for x in progress.get(kind) or [] if isinstance(x, dict) and x.get("name") == name), None)
    if not item:
        return None
    t = _date.fromisoformat(today)
    a, b = (t - timedelta(days=28)).isoformat(), (t - timedelta(days=56)).isoformat()
    if kind == "maxes":
        pts = [(x["date"], x["e1rm"]) for x in item.get("series") or [] if x.get("date") and x.get("e1rm")]
        label = "e1RM de los entrenos"
    else:
        pts = [(x["date"], x["load"]) for x in item.get("series") or [] if x.get("date") and x.get("load") and x.get("reps") == 1]
        label = "singles de los entrenos"
    now = [v for d, v in pts if d > a]
    before = [v for d, v in pts if b < d <= a]
    if not now or not before:
        return {"label": label, "now": max(now) if now else None, "before": max(before) if before else None, "pct": None}
    pct = round((max(now) - max(before)) / max(before) * 100, 1)
    return {"label": label, "now": max(now), "before": max(before), "pct": pct}


def build(root: str | Path, today: str, entries: list[dict] | None = None, progress: dict | None = None) -> dict:
    entries = co.load_tests(root) if entries is None else entries
    bad = bad_conditions(root)
    if progress is None:
        try:
            from . import athlete_progress
            progress = athlete_progress.build(Path(root), today)
        except Exception as exc:  # noqa: BLE001 — sin señal de apoyo
            from .optional_blocks import failed
            failed("indice:senal_entrenos", exc)
            progress = None
    domains = []
    for domain, keys in co.BATTERY:
        tests = []
        for k in keys:
            es = sorted((e for e in entries if e.get("test") == k), key=lambda e: str(e["date"]))
            version = (es[-1].get("scaled") or "") if es else ""
            es = [e for e in es if (e.get("scaled") or "") == version]  # solo se compara con la misma versión
            rows = [{"date": e["date"], "value": float(e["value"]), "condition": _condition(str(e["date"]), bad)} for e in es]
            valid = [r for r in rows if not r["condition"]]
            mdc = mdc_pct(k)
            base, last = (valid[0] if valid else None), (valid[-1] if valid else None)
            prev = valid[-2] if len(valid) >= 2 else None
            vs_base = _gain_pct(k, last["value"], base["value"]) if base and last is not base else None
            vs_prev = _gain_pct(k, last["value"], prev["value"]) if prev else None
            tests.append({"test": k, "name": co.TESTS[k][0], "unit": co.TESTS[k][1], "scaled": version, "mdc_pct": mdc,
                          "series": rows, "rounds": len(valid), "baseline": base, "last": last,
                          "vs_baseline_pct": vs_base, "vs_previous_pct": vs_prev,
                          "call": _call(vs_base, mdc), "call_previous": _call(vs_prev, mdc),
                          "excluded": [r for r in rows if r["condition"]],
                          "support": support_signal(progress, k, today)})
        calls = [t["call"] for t in tests if t["call"]]
        if not any(t["rounds"] for t in tests):
            verdict = "sin datos"
        elif not calls:
            verdict = "solo línea base"
        elif "mejora" in calls and "empeora" in calls:
            verdict = "mixto"
        elif "mejora" in calls:
            verdict = "mejora"
        elif "empeora" in calls:
            verdict = "retrocede"
        else:
            verdict = "se mantiene"
        domains.append({"domain": domain, "verdict": verdict, "tests": tests, "why": why(verdict, tests)})
    done = sum(1 for d in domains for t in d["tests"] if t["rounds"])
    total = sum(len(d["tests"]) for d in domains)
    return {"version": "9.49", "date": today, "domains": domains, "tests_done": done, "tests_total": total,
            "method": "Cambio frente a tu primera marca válida; real si supera el cambio mínimo detectable "
                      "(1,28·√2·error típico, 80 % de confianza). No cuentan los tests hechos tras un TN o con la app en rojo.",
            "summary": summary(domains, done, total)}


def _fmt_gain(g: float | None) -> str:
    return "—" if g is None else f"{g:+.1f} %".replace(".", ",")


def why(verdict: str, tests: list[dict]) -> str:
    parts = []
    for t in tests:
        if not t["rounds"]:
            parts.append(f"{t['name']}: sin hacer")
        elif t["call"] is None:
            parts.append(f"{t['name']}: línea base {co.fmt_value(t['baseline']['value'], t['unit'])} ({t['baseline']['date']})")
        else:
            parts.append(f"{t['name']}: {_fmt_gain(t['vs_baseline_pct'])} frente a la línea base (CMD ±{str(t['mdc_pct']).replace('.', ',')} %)")
    return "; ".join(parts)


def summary(domains: list[dict], done: int, total: int) -> str:
    if not done:
        return f"Batería sin empezar (0 de {total} tests). El índice arranca con la primera batería tras la descarga de enero."
    by = {v: [d["domain"] for d in domains if d["verdict"] == v] for v in VERDICT_ORDER}
    def join(ds):
        return ds[0] if len(ds) == 1 else ", ".join(ds[:-1]) + " y " + ds[-1]
    bits = [f"{v[0].upper() + v[1:]}: {join(ds)}." for v, ds in by.items() if ds]
    return f"{done} de {total} tests con marca. " + " ".join(bits)


# ------------------------------------------------------------ panel (V9.49: evolución por dominio)

PILL = {"mejora": "ok", "mixto": "warn", "se mantiene": "na", "retrocede": "bad", "solo línea base": "na", "sin datos": "na"}


def spark(t: dict, w: int = 150, h: int = 38) -> str:
    """Marcas del test en el tiempo, con la banda de ruido (± CMD) alrededor de la línea base."""
    rows = t["series"]
    if not rows:
        return ""
    vals = [r["value"] for r in rows]
    base = (t["baseline"] or rows[0])["value"]
    band = abs(base) * t["mdc_pct"] / 100
    lo, hi = min(vals + [base - band]), max(vals + [base + band])
    span = (hi - lo) or 1
    flip = co.TESTS[t["test"]][2] == "low"  # en los tiempos, más arriba = mejor (más rápido)

    def y(v):
        f = (v - lo) / span
        return round((f if flip else 1 - f) * (h - 8) + 4, 1)

    def x(i):
        return round(6 + (w - 12) * (i / (len(rows) - 1) if len(rows) > 1 else 0.5), 1)
    y1, y2 = sorted((y(base + band), y(base - band)))
    pts = " ".join(f"{x(i)},{y(r['value'])}" for i, r in enumerate(rows))
    dots = "".join(f'<circle cx="{x(i)}" cy="{y(r["value"])}" r="3" class="{"lx-off" if r["condition"] else "lx-pt"}"/>'
                   for i, r in enumerate(rows))
    return (f'<svg class="lx-sp" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Evolución de {_e(t["name"])}">'
            f'<rect x="0" y="{y1}" width="{w}" height="{max(y2 - y1, 1)}" class="lx-band"/>'
            + (f'<polyline points="{pts}" class="lx-line"/>' if len(rows) > 1 else "") + dots + "</svg>")


def _e(s) -> str:
    from html import escape
    return escape(str(s), quote=True)


def card_html(idx: dict) -> str:
    out = [f'<p class="lx-sum">{_e(idx["summary"])}</p>']
    for d in idx["domains"]:
        out.append(f'<div class="lx-dom"><div class="lx-h"><b>{_e(d["domain"])}</b>'
                   f'<span class="pill {PILL[d["verdict"]]}">{_e(d["verdict"])}</span></div>')
        for t in d["tests"]:
            if t["rounds"]:
                last = co.fmt_value(t["last"]["value"], t["unit"])
                sub = (f'{_fmt_gain(t["vs_baseline_pct"])} desde la línea base · ±{str(t["mdc_pct"]).replace(".", ",")} % es ruido'
                       if t["vs_baseline_pct"] is not None else f'línea base del {t["baseline"]["date"][8:10]}/{t["baseline"]["date"][5:7]}')
            else:
                last, sub = "—", "sin hacer"
            if t["excluded"]:
                sub += f' · {len(t["excluded"])} fuera (tras TN o en rojo)'
            sup = t.get("support") or {}
            if sup.get("pct") is not None:
                sub += f' · {sup["label"]}: {_fmt_gain(sup["pct"])} en 4 semanas'
            out.append(f'<div class="lx-t"><div><span>{_e(t["name"])}{" · " + _e(t["scaled"]) if t["scaled"] else ""}</span>'
                       f'<small>{_e(sub)}</small></div>{spark(t)}<b>{_e(last)}</b></div>')
        out.append("</div>")
    out.append(f'<details><summary>Cómo se calcula</summary><p class="muted">{_e(idx["method"])} '
               'La señal de los entrenos es orientativa y no entra en el veredicto.</p></details>')
    return "".join(out)


CSS = (".lx-sum{margin:0 0 10px}.lx-dom{border-top:1px solid var(--border,rgba(0,0,0,.08));padding:8px 0}"
       ".lx-h{display:flex;justify-content:space-between;align-items:center;margin-bottom:4px}"
       ".lx-t{display:grid;grid-template-columns:1fr auto auto;gap:10px;align-items:center;padding:4px 0}"
       ".lx-t small{display:block;color:var(--muted,#777);font-size:.78em}.lx-t b{min-width:56px;text-align:right}"
       ".lx-band{fill:currentColor;opacity:.1}.lx-line{fill:none;stroke:currentColor;stroke-width:1.6;opacity:.7}"
       ".lx-pt{fill:currentColor}.lx-off{fill:none;stroke:currentColor;stroke-dasharray:2 2}.lx-sp{color:var(--accent,#2b6cb0)}"
       "@media(max-width:480px){.lx-sp{width:96px}}")
