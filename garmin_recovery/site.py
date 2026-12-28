"""Web publicada en GitHub Pages: el panel instalable como app (PWA).

``python -m garmin_recovery site --out _site`` genera, a partir de lo ya publicado en el
repositorio (``app/readiness_v3.json``, ``history/reports.csv``, ``crossfit_insights.json``
y el historial de Git de ``app/informe.md``):

* ``index.html``: el panel con calendario, RPE, semana, fuerza, puntualidad e histórico;
* ``manifest.webmanifest``, ``sw.js`` e iconos PNG: instalable en el móvil y usable sin red
  (muestra el último panel descargado);
* ``informe_semanal.md`` y ``charts/`` copiados tal cual, para enlazarlos.

Solo biblioteca estándar. No toca ``app/`` ni ``history/``.
"""
from __future__ import annotations

import csv
import json
import shutil
import struct
import subprocess
import zlib
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import optional_blocks

TZ = ZoneInfo("Europe/Madrid")
REPO_URL = "https://github.com/CarpetoX/garmin-recovery"


# ------------------------------------------------------------------ icono PNG (sin dependencias)
def icon_png(size: int) -> bytes:
    """Icono: fondo azul redondeado con un pulso blanco (línea de ECG)."""
    bg, fg = (42, 120, 214), (255, 255, 255)
    r = size * 0.22
    pts = [(0.14, 0.56), (0.36, 0.56), (0.45, 0.34), (0.55, 0.76), (0.63, 0.48), (0.70, 0.56), (0.86, 0.56)]
    pts = [(x * size, y * size) for x, y in pts]
    width = size * 0.065

    def near_line(px, py):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:], strict=False):
            dx, dy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
            if (px - x1 - t * dx) ** 2 + (py - y1 - t * dy) ** 2 <= (width / 2) ** 2:
                return True
        return False

    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            cx = min(max(x + 0.5, r), size - r)
            cy = min(max(y + 0.5, r), size - r)
            inside = (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r
            if not inside:
                row += bytes((0, 0, 0, 0))
            else:
                row += bytes((*(fg if near_line(x + 0.5, y + 0.5) else bg), 255))
        rows.append(bytes(row))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
            + chunk(b"IEND", b""))


MANIFEST = {
    "name": "Garmin Recovery · Rendimiento y recuperación", "short_name": "Recuperación",
    "lang": "es", "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#07090c", "theme_color": "#07090c",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
}

SERVICE_WORKER = """// Red primero (siempre el último informe, sin usar la caché HTTP de 10 min de GitHub Pages); sin red, la última copia guardada.
const CACHE = 'garmin-recovery-v5';
const CORE = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-512-maskable.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('garmin-recovery-') && k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  const path = new URL(e.request.url).pathname, home = path.endsWith('/') || path.endsWith('/index.html');
  const saved = () => caches.match(e.request).then(r => r || (home ? caches.match('index.html') : undefined));
  e.respondWith(fetch(e.request, {cache: 'no-cache'}).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); return r; }
    return r.status >= 500 ? saved().then(c => c || r) : r;  // un error del servidor nunca pisa la copia buena
  }).catch(() => saved().then(r => r || Response.error())));
});
"""


# ------------------------------------------------------------------ histórico desde Git
def report_history(root: Path, days: int = 30, limit: int = 60, run=subprocess.run) -> list[dict]:
    """Versiones publicadas de ``app/informe.md`` (una por ciclo) con su enlace en GitHub."""
    since = (datetime.now(TZ) - timedelta(days=days)).strftime("%Y-%m-%d")
    try:
        out = run(["git", "-C", str(root), "log", f"--since={since}", "--format=%H %cI", "--", "app/informe.md"],
                  capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    items = []
    for line in out.splitlines()[:limit]:
        try:
            sha, when = line.split(" ", 1)
            ts = datetime.fromisoformat(when).astimezone(TZ)
        except ValueError:
            continue
        zone, rid = None, None
        try:
            js = run(["git", "-C", str(root), "show", f"{sha}:app/readiness_v3.json"],
                     capture_output=True, text=True, timeout=30).stdout
            obj = json.loads(js) if js else {}
            zone = (obj.get("decision") or {}).get("zone")
            md = run(["git", "-C", str(root), "show", f"{sha}:app/informe.md"], capture_output=True, text=True, timeout=30).stdout
            rid = next((w.strip("`") for w in md.split() if w.startswith("`GR-")), None)
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        items.append({"label": ts.strftime("%d/%m %H:%M"), "zone": zone, "report_id": rid,
                      "url": f"{REPO_URL}/blob/{sha}/app/informe.md"})
    return items


def day_snapshots(root: Path, today: str, days: int = 14, run=subprocess.run) -> list[dict]:
    """Último ``readiness_v3.json`` publicado de cada uno de los ``days`` días anteriores (desde Git)."""
    since = (datetime.now(TZ) - timedelta(days=days + 2)).strftime("%Y-%m-%d")
    try:
        out = run(["git", "-C", str(root), "log", f"--since={since}", "--format=%H", "--", "app/readiness_v3.json"],
                  capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    seen: dict[str, dict] = {}
    for sha in out.split()[:200]:
        try:
            raw = run(["git", "-C", str(root), "show", f"{sha}:app/readiness_v3.json"],
                      capture_output=True, text=True, timeout=30).stdout
            obj = json.loads(raw)
            d = str(obj["date"])
            date.fromisoformat(d)
            obj["decision"]["zone"], obj["readiness"]  # noqa: B018 — estructura mínima
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            continue
        if d < today and d not in seen:  # el log va del más reciente al más antiguo
            seen[d] = obj
    return [seen[d] for d in sorted(seen, reverse=True)[:days]]


def _live_extras(root: Path, result: dict) -> dict:
    """Tarjetas «Qué ha cambiado», «Esta noche» y «Próximos 7 días»; cada una es opcional."""
    from . import improvement, sleep_need, why_changed
    from .config import DEFAULTS
    out: dict = {}
    today = result.get("date")
    trend = [t for t in result.get("trend_28d") or [] if isinstance(t, dict)]
    try:
        d = json.loads((root / "delivery_status.json").read_text(encoding="utf-8"))
        out["delivery"] = d if isinstance(d, dict) else None
    except (OSError, ValueError):
        pass  # aún no hay estado de entrega: es normal antes del primer ciclo con esta función
    try:
        out["changes"] = why_changed.compute(trend, today)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:why_changed", exc)
    try:
        ext = improvement._ext_days(root)
        need = sleep_need.compute(trend, ext, today, DEFAULTS["sleep_need_hours"])
        tip = None
        try:
            from .notify import night_shift_tip
            tip = night_shift_tip(root, result, datetime.fromisoformat(result["generated_at"]))
        except Exception as exc:  # noqa: BLE001
            optional_blocks.failed("web:night_shift_tip", exc)
        out["tonight"] = {"need": need if need.get("available") else None, "tip": tip}
    except Exception as exc:  # noqa: BLE001
        optional_blocks.failed("web:sleep_need", exc)
    try:
        from . import progression
        hist = json.loads((root / "exercise_history.json").read_text(encoding="utf-8")) if (root / "exercise_history.json").exists() else None
        cf = json.loads((root / "crossfit_insights.json").read_text(encoding="utf-8")) if (root / "crossfit_insights.json").exists() else None
        built = progression.build(hist, cf)
        from . import training_blocks
        curves_path = root / "activity_hr_curves.json"  # V8.10: FC de cada tramo
        curves = (json.loads(curves_path.read_text(encoding="utf-8")) or {}).get("activities") if curves_path.exists() else None
        tl_path = root / "garmin_hr_timeline.json"  # V9.11: FC de todo el día para un WOD que no se grabó
        timeline = (json.loads(tl_path.read_text(encoding="utf-8")) or {}).get("days") if tl_path.exists() else None
        out["training_blocks"] = training_blocks.build(cf, built["entries"], today, curves if isinstance(curves, dict) else None,
                                                       timeline if isinstance(timeline, dict) else None)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:progression", exc)
    try:  # V8.8: carreras con todos los datos de Garmin e Intervals y su comparación
        from . import running
        out["running"] = running.load(root, result)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:running", exc)
    try:
        from . import weight
        reg = json.loads((root / "peso_registro.json").read_text(encoding="utf-8")) if (root / "peso_registro.json").exists() else None
        wl_path = root / "wellness.json"
        wl = json.loads(wl_path.read_text(encoding="utf-8")) if wl_path.exists() else []
        out["weight"] = weight.build(weight.merge(reg, wl if isinstance(wl, list) else [], today), today)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:weight", exc)
    try:  # V8.13: benchmarks, máximos estimados, gimnasia e historial de carga
        from . import athlete_progress
        out["athlete_progress"] = athlete_progress.build(root, today)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:athlete_progress", exc)
    try:  # V9.14: pestaña Rendimiento (antes y ahora, semana a semana, halterofilia frente a lo previsto)
        from . import rendimiento
        out["rendimiento"] = rendimiento.build(root, today, (out.get("athlete_progress") or {}).get("olympic"))
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:rendimiento", exc)
    try:  # V8.13: intensidad semanal, recuperación según el turno y contexto de hoy
        from . import recovery_context
        out["recovery_context"] = recovery_context.build(root, result)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:recovery_context", exc)
    try:  # V8.13: actividades que parecen tener dos partes
        from . import athlete_progress, split_detect
        curves_path = root / "activity_hr_curves.json"
        curves = (json.loads(curves_path.read_text(encoding="utf-8")) or {}).get("activities") if curves_path.exists() else None
        out["splits"] = split_detect.propose(curves, athlete_progress.sheet_rows(root), today)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:splits", exc)
    try:
        sessions = [x for x in result.get("sessions_28d") or result.get("recent_sessions") or [] if isinstance(x, dict)]
        out["plan"] = improvement._plan(root, result, today, sessions)
    except Exception as exc:  # noqa: BLE001
        optional_blocks.failed("web:week_plan", exc)
    try:  # V9.61: previsión de recuperación a 7 días y cuánto acierta
        from . import recovery_forecast
        out["forecast"] = recovery_forecast.build(root, today)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:prevision", exc)
    try:  # V9.63: equilibrio tirón/empuje y carga de agarre (antes en la página de registro)
        from . import weekly_checks
        out["weekly_checks"] = weekly_checks.analyze(root, result)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:vigilancia_semanal", exc)
    try:  # V9.66: cada WOD frente a lo que se habría estimado con los anteriores
        from . import wod_estimate
        out["wod_estimate"] = wod_estimate.scoreboard(root)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:estimacion_wod", exc)
    try:  # V9.67: cada bloque de halterofilia frente a lo que se habría estimado con las sesiones anteriores
        from . import lift_estimate
        out["lift_estimate"] = lift_estimate.scoreboard(root)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:estimacion_halterofilia", exc)
    return out


def _with_origin(pun: dict, root: Path) -> dict:
    """V9.56: la puntualidad con quién lanzó cada franja (cron, Apps Script o sin firma)."""
    try:
        from .weekly import annotate_origin
        health = json.loads((root / "workflow_health.json").read_text(encoding="utf-8"))
        return annotate_origin(pun, health)
    except (OSError, ValueError, TypeError) as exc:
        optional_blocks.failed("web:origen_franjas", exc)
        return pun


PANEL_REDIRECT = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=./#sistema">'
                  '<title>Panel</title></head><body><p><a href="./#sistema">Panel</a></p></body></html>')


def build_site(root: str | Path = ".", out: str | Path = "_site", history: bool = True) -> dict:
    from .informe_noche import build as build_day
    from .weekly import punctuality
    root, out = Path(root), Path(out)
    optional_blocks.reset()
    result = json.loads((root / "app" / "readiness_v3.json").read_text(encoding="utf-8"))
    try:
        with (root / "history" / "reports.csv").open(encoding="utf-8", newline="") as fh:
            reports = list(csv.DictReader(fh))
    except OSError:
        reports = []
    gen = datetime.fromisoformat(result["generated_at"]) if result.get("generated_at") else None
    extras = _live_extras(root, result)
    try:
        from .ai_analysis import lead
        extras["ai_lead"] = lead(root)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:ai_lead", exc)
    try:
        from . import garmin_insights
        ext = json.loads((root / "garmin_extended.json").read_text(encoding="utf-8")) if (root / "garmin_extended.json").exists() else None
        acts = json.loads((root / "activities.json").read_text(encoding="utf-8")) if (root / "activities.json").exists() else []
        extras["garmin_insights"] = garmin_insights.build(ext, acts if isinstance(acts, list) else [], result.get("date"), result.get("trend_28d"))
        from . import signals
        extras["signals"] = signals.compute(result, ((ext or {}).get("days") or {}).get(result.get("date")))
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:garmin_insights", exc)
    extras |= {"punctuality": _with_origin(punctuality(reports, date.fromisoformat(result["date"]), gen), root),
              "history": report_history(root) if history else []}
    snaps = day_snapshots(root, result["date"]) if history else []
    extras["days"] = [{"date": o["date"], "zone": (o.get("decision") or {}).get("zone"),
                       "score": (o.get("readiness") or {}).get("score")} for o in snaps]
    out.mkdir(parents=True, exist_ok=True)
    if snaps:
        (out / "dia").mkdir(exist_ok=True)
    for o in snaps:
        try:
            # V9.45: el día anterior con el informe visual de ese día (el panel antiguo se retiró)
            page = build_day(root, rv3=o).replace("<head>", '<head><base href="../">', 1)
            (out / "dia" / f"{o['date']}.html").write_text(page, encoding="utf-8")
        except Exception as exc:  # noqa: BLE001 — un día con datos raros no debe romper la web
            optional_blocks.failed(f"web:dia {o['date']}", exc)
            extras["days"] = [x for x in extras["days"] if x["date"] != o["date"]]
    visual_html = None
    try:  # V9.39: informe visual unificado (gráficas del ciclo + análisis de Claude de la noche)
        from .informe_noche import build as build_visual
        visual_html = build_visual(root)
    except Exception as exc:  # noqa: BLE001 — si falla, el informe visual sencillo del ciclo
        optional_blocks.failed("web:informe_visual", exc)
        try:
            from .visual_report import build as build_simple
            visual_html = build_simple(root)
        except Exception as exc2:  # noqa: BLE001 — opcional
            optional_blocks.failed("web:informe_visual_sencillo", exc2)
    extras["web_failures"] = optional_blocks.failures()  # se muestran al pie de la web (V7.24)
    index_html = None
    try:  # V9: portada rediseñada; si fallara, la portada es el panel completo
        from .panel_v9 import render as render_v9
        index_html = render_v9(root, result, extras)
    except Exception as exc:  # noqa: BLE001 — opcional
        optional_blocks.failed("web:panel_v9", exc)
    extras["web_failures"] = optional_blocks.failures()  # incluye un posible fallo de la portada nueva
    (out / "panel_completo.html").write_text(PANEL_REDIRECT, encoding="utf-8")  # V9.39: lo único del panel anterior está en la portada
    if not index_html:  # V9.45: si la portada fallara, se publica el informe visual (el panel antiguo se retiró)
        index_html = visual_html or ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Garmin Recovery</title></head>'
                                     '<body><p>La portada no se pudo generar en este ciclo. <a href="informe_completo.html">Informe completo</a></p></body></html>')
    (out / "index.html").write_text(index_html, encoding="utf-8")
    (out / "estado_web.json").write_text(json.dumps({"optional_failures": optional_blocks.failures()}, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
    (out / "manifest.webmanifest").write_text(json.dumps(MANIFEST, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "sw.js").write_text(SERVICE_WORKER, encoding="utf-8")
    assets = Path(__file__).parent / "assets"  # V9.17: icono del rig; si falta, el pulso generado sin dependencias
    for name, size in (("icon-180.png", 180), ("icon-192.png", 192), ("icon-512.png", 512), ("icon-512-maskable.png", 512)):
        src = assets / name
        (out / name).write_bytes(src.read_bytes() if src.exists() else icon_png(size))
    (out / ".nojekyll").write_text("", encoding="utf-8")
    if (root / "app" / "charts").is_dir():
        shutil.copytree(root / "app" / "charts", out / "charts", dirs_exist_ok=True)
    full = root / "app" / "informe_completo.md"
    if full.exists():
        from .mdhtml import page
        from .ai_analysis import section
        full_md = full.read_text(encoding="utf-8") + section(root)
        try:
            from .webreport import build as build_interactive
            html_full = build_interactive(full_md, result)
        except Exception as exc:  # noqa: BLE001 — si falla la versión interactiva se publica la sencilla
            optional_blocks.failed("web:informe_interactivo", exc)
            html_full = page(full_md)
        (out / "informe_completo.html").write_text(html_full, encoding="utf-8")
    if visual_html:
        (out / "informe_visual.html").write_text(visual_html, encoding="utf-8")
    from .informe_noche import REDIRECT
    (out / "informe_noche.html").write_text(REDIRECT, encoding="utf-8")  # V9.39: el informe de la noche es el informe visual
    return {"out": str(out), "history": len(extras["history"]), "date": result["date"],
            "generated_at": result.get("generated_at")}
