"""V9.48: mapa de dependencias entre módulos del paquete, escrito en DEPENDENCIAS.md.

python -m garmin_recovery.deps_map  → regenera el mapa (una prueba avisa si un módulo nuevo no está).
"""
from __future__ import annotations

import ast
import re
from collections import defaultdict
from pathlib import Path

PKG = Path(__file__).resolve().parent
ROOT = PKG.parent

# cada módulo en su capa; el resto va a «Otros» y la prueba pide ubicarlo
LAYERS = {
    "Descarga de Garmin (Sync)": r"^(sync_|garmin_|token_|backup|wellness|activities)",
    "Modelos de recuperación": r"^(recovery_|readiness|advanced|hrv|sleep|stats|signals|baseline|convergence|models?_|backtest)",
    "Entrenamiento y CrossFit": r"^(crossfit|coaching|longitudinal|athlete|rpe_|session|sensations|records|segments|split_|training|exercise|progress|rendimiento|running|weight|benchmarks|movement|shift_)",
    "Certificado, cadena y monitor": r"^(cycle_|report_|publish_|delivery_|monitor|origin_|reliability|ledger|archive_|dispatch_|pipeline|workflow|json_contracts|data_quality|sync_guard|alert)",
    "Web y avisos": r"^(site|panel_|informe_|visual_report|legacy_cards|notify|charts|glance|ai_analysis|weekly|brief|fullreport|mdhtml|webreport|report$|performance_report|why_changed)",
}
LAYERS["Modelos de recuperación"] += r"|^(decision|load|quality|correlations|zone_calibration|morning_sleep_gate|muscle_recovery|history|longterm_history)$"
LAYERS["Entrenamiento y CrossFit"] += r"|^(activity_crosscheck|discomfort|heavy_streak|hr_curves|improvement|muscle_load|planned|pr_records|registros_hoja|rest_days|strength_|week_plan|wod_compare|performance_enhancements)"
LAYERS["Certificado, cadena y monitor"] += r"|^(ingest|ops_metrics|optional_blocks|source_health|sources|validate|config|deps_map)"
TOOLS = {"deps_map"}  # herramientas que se lanzan a mano


def modules() -> list[str]:
    return sorted(p.stem for p in PKG.glob("*.py") if p.stem not in {"__init__", "__main__"})


def imports(mod: str, known: set[str]) -> set[str]:
    tree = ast.parse((PKG / f"{mod}.py").read_text(encoding="utf-8"))
    out: set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            if n.level == 1:
                out |= {n.module.split(".")[0]} if n.module else {a.name for a in n.names}
            elif n.module == "garmin_recovery":
                out |= {a.name for a in n.names}
            elif n.module and n.module.startswith("garmin_recovery."):
                out.add(n.module.split(".")[1])
        elif isinstance(n, ast.Import):
            out |= {a.name.split(".")[1] for a in n.names if a.name.startswith("garmin_recovery.")}
    return {m for m in out if m in known and m != mod}


def layer(mod: str) -> str:
    return next((name for name, rx in LAYERS.items() if re.search(rx, mod)), "Otros")


def entries(known: set[str]) -> dict[str, list[str]]:
    """Qué workflow llama a cada módulo (python -m garmin_recovery.X o el subcomando de __main__)."""
    found: dict[str, list[str]] = defaultdict(list)
    for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        text = wf.read_text(encoding="utf-8")
        for m in known:
            if re.search(rf"garmin_recovery\.{m}\b", text):
                found[m].append(wf.name)
    return found


def build() -> str:
    mods = modules()
    known = set(mods)
    deps = {m: imports(m, known) for m in mods}
    used_by: dict[str, set[str]] = defaultdict(set)
    for m, ds in deps.items():
        for d in ds:
            used_by[d].add(m)
    ent = entries(known)
    reach, stack = set(), list(ent) + sorted(imports("__main__", known) if (PKG / "__main__.py").exists() else [])
    while stack:
        m = stack.pop()
        if m not in reach:
            reach.add(m)
            stack += deps.get(m, ())
    lines = ["# Mapa de dependencias del paquete", "",
             "Generado por `python -m garmin_recovery.deps_map` (V9.48). No lo edites a mano: regenéralo al añadir o quitar módulos.", "",
             f"{len(mods)} módulos · {len(ent)} lanzados directamente por los workflows · "
             f"{len(known - reach - TOOLS)} sin uso en la cadena.", "",
             "## Módulos de los que más dependen otros", "",
             "Un cambio en estos afecta a más partes: pruébalos con más cuidado.", "",
             "| Módulo | Lo usan |", "|---|---|"]
    for m in sorted(mods, key=lambda x: (-len(used_by[x]), x))[:12]:
        lines.append(f"| `{m}` | {len(used_by[m])}: {', '.join(sorted(used_by[m]))} |")
    lines += ["", "## No alcanzables desde la cadena", "",
              "Solo los usan las pruebas; candidatos a retirar con su prueba.", ""]
    lines += [f"- `{m}`" for m in sorted(known - reach - TOOLS)] or ["- ninguno"]
    by_layer: dict[str, list[str]] = defaultdict(list)
    for m in mods:
        by_layer[layer(m)].append(m)
    for name in [*LAYERS, "Otros"]:
        if not by_layer.get(name):
            continue
        lines += ["", f"## {name}", "", "| Módulo | Lanzado por | Importa |", "|---|---|---|"]
        for m in by_layer[name]:
            lines.append(f"| `{m}` | {', '.join(ent.get(m, [])) or '—'} | {', '.join(sorted(deps[m])) or '—'} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    (ROOT / "DEPENDENCIAS.md").write_text(build(), encoding="utf-8")


if __name__ == "__main__":
    main()
