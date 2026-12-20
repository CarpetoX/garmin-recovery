"""Tarjetas heredadas del panel anterior que sigue usando la portada (V9.45).

Respiración nocturna, carreras y la pestaña Sistema (ciclo y aviso, puntualidad, días e informes anteriores).
El panel anterior (``dashboard.py``, su plantilla, CSS y JS) se retiró en V9.45; estas funciones se copiaron sin cambios.
"""
from __future__ import annotations

import html


def _kg(v) -> str:
    return f"{v:g}".replace(".", ",")


def _ddmm(date_s: str) -> str:
    return f"{date_s[8:10]}/{date_s[5:7]}"


def _esc(value) -> str:
    return html.escape("" if value is None else str(value))


def _rpe_pill(rpe) -> str:
    if not isinstance(rpe, (int, float)):
        return '<span class="rpe-pill none">RPE —</span>'
    tone = "hi" if rpe >= 9 else "mid" if rpe >= 7 else "lo"
    return f'<span class="rpe-pill {tone}">RPE {_kg(rpe)}</span>'


def _day_name(date_s: str) -> str:
    from datetime import date as _d
    d = _d.fromisoformat(date_s)
    return ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")[d.weekday()] + " " + _ddmm(date_s)


def _hr_slot(activity_id) -> str:
    """Hueco para la FC de la sesión (V7.20): el script lo rellena con la curva de Intervals si existe."""
    return f'<div class="hrmini" data-id="{_esc(activity_id)}" hidden></div>' if activity_id else ""


def _resp_svg(series: list[dict], med) -> str:
    vals = [x["value"] for x in series]
    w, h, px, py = 300, 64, 6, 8
    lo, hi = min(vals + ([med] if med else [])) - 1, max(vals + ([med] if med else [])) + 1
    def X(i):
        return px + i * (w - 2 * px) / max(len(vals) - 1, 1)
    def Y(v):
        return h - py - (v - lo) / (hi - lo) * (h - 2 * py)
    out = ""
    if med is not None:
        out += (f'<rect x="0" y="{Y(med + 1):.1f}" width="{w}" height="{Y(med - 1) - Y(med + 1):.1f}" class="rs-band"/>'
                f'<line x1="0" x2="{w}" y1="{Y(med):.1f}" y2="{Y(med):.1f}" class="rs-med"/>')
    out += f'<polyline points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))}" class="pg-line rs-line"/>'
    for i, x in enumerate(series):
        hot = med is not None and x["value"] - med >= 2
        out += (f'<circle cx="{X(i):.1f}" cy="{Y(x["value"]):.1f}" r="{3.6 if i == len(vals) - 1 else 2.4}" '
                f'class="{"rs-hot" if hot else "rs-dot"}{" rs-last" if i == len(vals) - 1 else ""}"><title>{_ddmm(x["date"])}: {_kg(x["value"])} resp/min</title></circle>')
    label = "Respiración nocturna: " + ", ".join(f'{_ddmm(x["date"])} {_kg(x["value"])}' for x in series[-7:])
    return f'<svg class="rs-svg" viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img" aria-label="{_esc(label)}">{out}</svg>'


def _respiration_html(r: dict | None) -> str:
    """V8.1: respiración nocturna frente a tu normal (informativa: no cambia la puntuación)."""
    if not isinstance(r, dict) or not r.get("available"):
        return ""
    med, d = r.get("median"), r.get("delta")
    tone = {"alta_y_hrv_baja": "critical", "alta": "warning"}.get(r["state"], "good" if med is not None else "muted")
    chip = {"alta_y_hrv_baja": "alta y con HRV baja", "alta": "más alta que tu normal", "normal": "en tu normal",
            "sin_referencia": "sin referencia aún"}[r["state"]]
    sub = (f'normal {_kg(med)} · {"+" if d > 0 else "−" if d < 0 else "±"}{_kg(abs(d))}' if med is not None else f'{r["n_base"]} noches de referencia')
    when = "anoche" if r.get("is_today") else _ddmm(r["date"])
    alert = ('<p class="rs-alert">Respiración alta y HRV baja a la vez: es la combinación que más se asocia a fatiga o a un '
             'resfriado incipiente. Prioriza dormir y baja la intensidad.</p>') if r["state"] == "alta_y_hrv_baja" else ""
    rng = (f'<p class="h2sub">mínima {_kg(r["lowest"])} · máxima {_kg(r["highest"])} resp/min durante la noche · banda = tu normal ±1 · '
           f'punto naranja = +2 o más</p>') if r.get("lowest") is not None else ""
    return (f'<section class="card tone-{tone}" id="respiracion"><h2>Respiración nocturna</h2>'
            f'<div class="rs-top"><div class="tile"><div class="value">{_kg(r["value"])}<small>resp/min</small></div>'
            f'<div class="delta">{when} · {sub}</div></div><span class="rs-chip">{chip}</span></div>'
            f'{_resp_svg(r["series"], med)}{alert}{rng}</section>')


def _runs_html(run: dict | None) -> str:
    """V8.8: carreras con todos los datos de Garmin e Intervals, tabla para compararlas y parciales por km."""
    from .running import pace_text, duration_text
    runs = (run or {}).get("runs") or []
    if not runs:
        return ('<section class="card"><h2>Carrera</h2><p class="h2sub">Aún no hay carreras registradas. Aparecerán con '
                'todos los datos de Garmin (ritmo, cadencia, zancada, desnivel, parciales por km).</p></section>')

    def num(v, d=0, unit=""):
        if v is None:
            return "—"
        return (f"{v:.{d}f}".replace(".", ",") if d else f"{round(v):d}") + unit
    summ = run.get("summary") or {}
    rows = "".join(
        f'<tr><td>{_ddmm(r["date"])}</td><td class="num">{num(r.get("distance_km"), 2)}</td>'
        f'<td class="num">{pace_text(r.get("pace_s_km"))}</td><td class="num">{num(r.get("avg_hr"))}</td>'
        f'<td class="num">{num(r.get("m_per_beat"), 2)}</td>'
        f'<td class="num">{_kg(r["rpe"]) if isinstance(r.get("rpe"), (int, float)) else "—"}</td></tr>' for r in runs)
    head = (f'<section class="card"><h2>Carrera</h2><p class="h2sub">{summ.get("count", 0)} carreras · {num(summ.get("km"), 1)} km '
            f'desde el {_ddmm(summ["since"])} · datos de Garmin e Intervals</p>' if summ.get("since") else '<section class="card"><h2>Carrera</h2>')
    head += ('<div class="scroll"><table class="rn-tab"><thead><tr><th>Fecha</th><th class="num">km</th>'
             '<th class="num">Ritmo</th><th class="num">FC</th><th class="num">m/latido</th>'
             f'<th class="num">RPE</th></tr></thead><tbody>{rows}</tbody></table></div>'
             '<p class="pg-note">Ritmo en min/km sobre el tiempo en movimiento. Metros por latido = velocidad (m/min) ÷ FC media: '
             'a más metros por latido, mismo ritmo con menos pulsaciones. Desacople aeróbico: cuánto cae la relación ritmo/FC '
             'de la primera mitad a la segunda; en una carrera progresiva sube de forma natural. Compara carreras parecidas; '
             'el calor, el desnivel, el cansancio previo o el sensor también influyen.</p></section>')
    cards = ""
    for r in runs:
        stats = [("Distancia", num(r.get("distance_km"), 2, " km")), ("Tiempo", duration_text(r.get("moving_s"))),
                 ("Ritmo medio", pace_text(r.get("pace_s_km")) + " /km"),
                 ("Ritmo ajustado a pendiente", pace_text(r.get("gap_pace_s_km")) + " /km" if r.get("gap_pace_s_km") else None),
                 ("FC media · máx.", f'{num(r.get("avg_hr"))} · {num(r.get("max_hr"))} lpm' if r.get("avg_hr") else None),
                 ("Metros por latido", num(r.get("m_per_beat"), 2) if r.get("m_per_beat") else None),
                 ("Desacople aeróbico", num(r.get("decoupling_pct"), 1, " %") if r.get("decoupling_pct") is not None else None),
                 ("Cadencia", num(r.get("cadence_spm"), 0, " ppm") if r.get("cadence_spm") else None),
                 ("Zancada", num(r.get("stride_m"), 2, " m") if r.get("stride_m") else None),
                 ("Oscilación vertical", num(r.get("vertical_oscillation_cm"), 1, " cm") if r.get("vertical_oscillation_cm") else None),
                 ("Ratio vertical", num(r.get("vertical_ratio_pct"), 1, " %") if r.get("vertical_ratio_pct") else None),
                 ("Contacto con el suelo", num(r.get("ground_contact_ms"), 0, " ms") if r.get("ground_contact_ms") else None),
                 ("Desnivel", f'+{num(r.get("elev_gain_m"))} / −{num(r.get("elev_loss_m"))} m' if r.get("elev_gain_m") is not None else None),
                 ("Potencia media", num(r.get("avg_power_w"), 0, " W") if r.get("avg_power_w") else None),
                 ("Km más rápido", pace_text(r.get("fastest_1k_s")) if r.get("fastest_1k_s") else None),
                 ("Calorías", num(r.get("calories"), 0, " kcal") if r.get("calories") else None),
                 ("Carga", " · ".join(x for x in (f'Garmin {num(r["garmin_load"])}' if r.get("garmin_load") else None,
                                                  f'Intervals {num(r["intervals_load"])}' if r.get("intervals_load") else None,
                                                  f'TRIMP {num(r["trimp"])}' if r.get("trimp") else None) if x) or None),
                 ("VO2max (Garmin)", num(r.get("vo2max"), 0) if r.get("vo2max") else None)]
        if not r.get("intervals_id") and (r.get("aerobic_te") is not None):  # sin FC de Intervals: el efecto va aquí
            stats.append(("Efecto aeróbico · anaeróbico", f'{num(r.get("aerobic_te"), 1)} · {num(r.get("anaerobic_te"), 1)}'
                          + (f' ({r["te_label"]})' if r.get("te_label") else "")))
        grid = "".join(f'<div><dt>{_esc(k)}</dt><dd>{_esc(v)}</dd></div>' for k, v in stats if v and v not in ("—", "— /km"))
        cmp_ = f'<p class="rn-cmp">{_esc(r["comparison"]["text"])}</p>' if r.get("comparison") else ""
        splits = ""
        if r.get("splits"):
            srows = "".join(f'<tr><td>{i + 1}</td><td class="num">{num(x["distance_m"] / 1000, 2)}</td><td class="num">{pace_text(x["pace_s_km"])}</td>'
                            f'<td class="num">{num(x.get("avg_hr"))}</td><td class="num">{num(x.get("cadence_spm"))}</td>'
                            f'<td class="num">{num(x.get("elev_gain_m"))}</td></tr>' for i, x in enumerate(r["splits"]))
            splits = (f'<details class="lf-ex"><summary>Parciales ({len(r["splits"])})</summary><div class="scroll"><table class="rn-tab">'
                      '<thead><tr><th>#</th><th class="num">km</th><th class="num">Ritmo</th><th class="num">FC</th>'
                      f'<th class="num">Cadencia</th><th class="num">+m</th></tr></thead><tbody>{srows}</tbody></table></div></details>')
        src = " + ".join(r.get("sources") or [])
        cards += (f'<article class="lf rn"><header><b>{_day_name(r["date"])}</b>{_rpe_pill(r.get("rpe"))}</header>'
                  f'<p class="lf-title">{_esc(r.get("title"))}{" · " + _esc(r["start_local"][11:16]) if r.get("start_local") else ""}'
                  f'{" · " + _esc(src) if src else ""}</p><dl class="rn-grid">{grid}</dl>{cmp_}{splits}{_hr_slot(r.get("intervals_id"))}</article>')
    return head + f'<section class="card"><h2>Carreras</h2>{cards}</section>'


def _punctuality_html(pun: dict | None) -> str:
    if not pun or not pun.get("total"):
        return ""
    has_origin = any("origin" in x for x in pun["slots"])
    rows = "".join(
        f"<tr><td>{_esc(x['date'][8:10] + '/' + x['date'][5:7])}</td><td>{_esc(x['slot'])}</td>"
        + (f"<td>{_esc(x.get('origin') or '—')}</td>" if has_origin else "")
        + f"<td class='num'>{_esc(x['sync'] or '—')}</td><td class='num'>{_esc(x['ready'] or 'sin informe')}</td>"
        f"<td class='num'>{'—' if x['minutes_margin'] is None else _esc(str(x['minutes_margin']) + ' min')} "
        f"{'<span class=pos>✓</span>' if x['on_time'] else '<span class=neg>!</span>'}</td></tr>" for x in pun["slots"])
    extra = f' · {pun.get("recovered", 0)} recuperadas · {pun.get("missed", 0)} perdidas' if has_origin else ""
    return (f'<section class="card"><h2>Puntualidad · {pun["on_time"]} de {pun["total"]} a tiempo{extra}</h2>'
            '<p class="h2sub">informe listo antes de que Claude lo lea (09:05, 17:10, 23:10) · últimos 7 días'
            + (' · «cron»: lo lanzó GitHub; «Apps Script»: lo lanzó la hoja porque el cron no llegó; «sin firma»: no se puede '
               'saber quién lo lanzó; «—»: el monitor solo guarda el último día' if has_origin else '') + '</p>'
            '<div class="scroll"><table><thead><tr><th>Fecha</th><th>Franja</th>' + ('<th>Lanzó</th>' if has_origin else '')
            + '<th class="num">Sync</th><th class="num">Informe</th><th class="num">Margen</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div></section>')


def _history_html(items: list | None) -> str:
    if not items:
        return ""
    zone_es = {"green": "verde", "yellow": "ámbar", "red": "rojo", "unavailable": "pendiente"}
    lis = "".join(
        f"<li><a href='{_esc(x['url'])}' rel='noopener'><span class='hz z-{_esc(x.get('zone') or 'unavailable')}'></span>"
        f"{_esc(x['label'])}</a> <span class='weight'>{_esc(zone_es.get(x.get('zone'), '—'))}"
        f"{' · ' + _esc(x['report_id']) if x.get('report_id') else ''}</span></li>" for x in items)
    return ('<section class="card" id="informes"><h2>Informes anteriores</h2><p class="h2sub">cada enlace abre el informe tal como se '
            f'publicó, con sus gráficas, en GitHub</p><ul class="clean hist">{lis}</ul></section>')


def _delivery_html(d: dict | None) -> str:
    """Estado final del ciclo: una línea de semáforos (✓ / … / ✗) con la hora cuando consta, y el alcance de «notificación enviada»."""
    if not d or not d.get("stages"):
        return ""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    icon = {"ok": "✓", "pending": "…", "failed": "✗", "skipped": "–", "unknown": "?"}
    cls = {"ok": "ok", "pending": "wait", "failed": "bad", "skipped": "", "unknown": ""}
    names = {"sync": "Sync", "heart": "FC", "advanced": "Analítica", "crossfit": "CrossFit", "web": "Web", "notification": "Aviso"}
    title = {"complete": "Ciclo completo", "complete_without_notification": "Ciclo completo (sin aviso)",
             "pending": "Ciclo en curso", "failed": "Ciclo con fallos", "unconfirmed": "Ciclo sin confirmar del todo"}.get(d.get("state"), "Estado del ciclo")

    def hour(v):
        try:
            return datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Madrid")).strftime("%H:%M")
        except (ValueError, TypeError):
            return ""
    steps = "".join(
        f"<li class='{cls.get(v.get('state'), '')}' title='{_esc(v.get('note') or '')}'><span class='sd' aria-hidden='true'>{icon.get(v.get('state'), '?')}</span>"
        f"{names.get(k, k)}<small>{hour(v.get('at')) or '&nbsp;'}</small></li>" for k, v in d["stages"].items())
    cy = d.get("ciclo") if isinstance(d.get("ciclo"), dict) else {}  # V9.47: estado único del ciclo
    if cy.get("estado"):
        title = {"correcto": "Ciclo correcto", "con avisos": "Ciclo con avisos", "fallido": "Ciclo con fallos",
                 "en curso": "Ciclo en curso"}.get(cy["estado"], title)
    why = "".join(f"<li>{_esc(m)}</li>" for m in cy.get("motivos") or [])
    return ('<section class="card" id="ciclo" aria-label="Estado final del ciclo"><h2>' + _esc(title) + '</h2>'
            f'<p class="h2sub">ciclo {_esc(d.get("cycle_id") or "—")} · {_esc(d.get("scope") or "")}</p>'
            f'<ol class="steps">{steps}</ol>' + (f'<ul class="clean">{why}</ul>' if why else "") + '</section>')


def _days_html(days: list | None) -> str:
    if not days:
        return ""
    zone_es = {"green": "verde", "yellow": "ámbar", "red": "rojo", "unavailable": "pendiente"}
    lis = "".join(
        f"<li><a href='dia/{_esc(x['date'])}.html'><span class='hz z-{_esc(x.get('zone') or 'unavailable')}'></span>"
        f"{_esc(x['date'][8:10] + '/' + x['date'][5:7])}</a> <span class='weight'>{_esc(zone_es.get(x.get('zone'), '—'))}"
        f"{' · ' + str(round(x['score'])) if isinstance(x.get('score'), (int, float)) else ''}</span></li>" for x in days)
    return ('<section class="card" id="dias"><h2>Panel de días anteriores</h2><p class="h2sub">abre el panel tal como quedó el último '
            f'informe de cada día (últimos {len(days)} días)</p><ul class="clean hist">{lis}</ul></section>')
