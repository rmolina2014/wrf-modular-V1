#!/usr/bin/env python3
"""Verifica los namelists renderizados del Caso 5 (A: todas; B: solo Tulum).

Controla lo mismo que `scripts/prod4km/check_namelists.py` con las fechas del
Caso 5 (2026-12-01 12 UTC -> 2026-12-03 00 UTC) y agrega el control de la
ventana de lectura de `OBS_DOMAIN101`:

  - `auxinput11_end_h` debe estar declarado y valer 12 h (cubre `fdda_end=720`).

Uso (desde la raiz del repo):
    python caso5/scripts/check_namelists_caso5.py
    python caso5/scripts/check_namelists_caso5.py --dir-a RUTA_A --dir-b RUTA_B
    python caso5/scripts/check_namelists_caso5.py --solo-a
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR_A = ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km"
DIR_B = ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum"

EXPECTED = {
    "run_hours": 36,
    "start_year": 2026,
    "start_month": 12,
    "start_day": 1,
    "start_hour": 12,
    "start_minute": 0,
    "start_second": 0,
    "end_year": 2026,
    "end_month": 12,
    "end_day": 3,
    "end_hour": 0,
    "end_minute": 0,
    "end_second": 0,
    "interval_seconds": 10800,
    "history_interval": 60,
    "frames_per_outfile": 1,
    "time_step": 15,
    "max_dom": 1,
    "e_we": 141,
    "e_sn": 200,
    "e_vert": 35,
    "p_top_requested": 5000,
    "num_metgrid_levels": 34,
    "num_metgrid_soil_levels": 4,
    "dx": 4000,
    "dy": 4000,
    "mp_physics": 8,
    "ra_lw_physics": 1,
    "ra_sw_physics": 2,
    "radt": 4,
    "sf_sfclay_physics": 2,
    "sf_surface_physics": 2,
    "bl_pbl_physics": 2,
    "bldt": 0,
    "cu_physics": 0,
    "cudt": 5,
    "isfflx": 1,
    "ifsnow": 1,
    "icloud": 1,
    "surface_input_source": 1,
    "num_soil_layers": 4,
    "num_land_cat": 21,
    "sf_urban_physics": 0,
    "w_damping": 0,
    "diff_opt": 1,
    "km_opt": 4,
    "diff_6th_opt": 0,
    "damp_opt": 0,
    "khdif": 0,
    "kvdif": 0,
    "non_hydrostatic": True,
    "moist_adv_opt": 1,
    "scalar_adv_opt": 1,
    "spec_bdy_width": 5,
    "spec_zone": 1,
    "relax_zone": 4,
    "specified": True,
    "nested": False,
}

NUDGED = {
    "obs_nudge_opt": 1,
    "obs_nudge_wind": 1,
    "obs_nudge_temp": 1,
    "obs_nudge_mois": 1,
    "obs_coef_wind": 0.0001,
    "obs_coef_temp": 0.0001,
    "obs_coef_mois": 0.0001,
    "obs_rinxy": 50.0,
    "obs_sfcfacr": 2.0,
    "fdda_end": 720,
    "auxinput11_end_h": 12,
    "auxinput11_interval_m": 30,
    "auxinput11_inname": "OBS_DOMAIN101",
}


def parse_value(raw: str):
    raw = raw.split(",")[0].strip()
    if raw.startswith(("'", '"')):
        return raw.strip("'\"")
    low = raw.lower()
    if low in (".true.", "true"):
        return True
    if low in (".false.", "false"):
        return False
    try:
        return int(raw)
    except ValueError:
        return float(raw)


def parse_namelist(path: Path) -> dict:
    text = "\n".join(line.split("!")[0] for line in path.read_text().splitlines())
    out = {}
    for key in re.findall(r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*=", text, flags=re.M):
        m = re.search(rf"^\s*{re.escape(key)}\s*=\s*(.+)$", text, flags=re.M)
        if m:
            out[key] = parse_value(m.group(1))
    return out


def fecha_wps(path: Path) -> dict:
    """Devuelve start_date/end_date (sin comillas) del namelist.wps."""
    out = {}
    if not path.exists():
        return out
    text = path.read_text()
    for key in ("start_date", "end_date"):
        m = re.search(rf"^\s*{key}\s*=\s*'([^']+)'", text, flags=re.M)
        if m:
            out[key] = m.group(1)
    return out


def verificar(namelist: Path, arm: str, *, esperado: bool) -> dict:
    vals = parse_namelist(namelist)
    expected = dict(EXPECTED)
    if esperado:
        expected.update(NUDGED)
    mismatches = {}
    for key, exp in expected.items():
        got = vals.get(key, "<ausente>")
        if got != exp:
            mismatches[key] = {"esperado": exp, "obtenido": got}

    if not esperado and vals.get("obs_nudge_opt", 0) != 0:
        mismatches["obs_nudge_opt"] = {"esperado": 0, "obtenido": vals["obs_nudge_opt"]}

    if esperado:
        end_h = vals.get("auxinput11_end_h")
        fdda = vals.get("fdda_end")
        if isinstance(end_h, (int, float)) and isinstance(fdda, (int, float)):
            if end_h * 60 < fdda:
                mismatches["ventana_obs"] = {
                    "detalle": f"auxinput11_end_h={end_h} h no cubre fdda_end={fdda} min",
                }
    return {"arm": arm, "archivo": str(namelist), "ok": not mismatches, "mismatches": mismatches}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir-a", type=Path, default=DIR_A)
    ap.add_argument("--dir-b", type=Path, default=DIR_B)
    ap.add_argument("--solo-a", action="store_true", help="No verificar la corrida B")
    args = ap.parse_args()

    dir_a = args.dir_a.resolve()
    dir_b = args.dir_b.resolve()

    casos = [
        ("control (C)", dir_a / "namelist_control.input", False),
        ("nudged A (todas)", dir_a / "namelist_nudged.input", True),
    ]
    if not args.solo_a:
        casos.append(("nudged B (Tulum)", dir_b / "namelist_nudged.input", True))

    report: dict = {"dir_a": str(dir_a), "dir_b": None if args.solo_a else str(dir_b), "arms": {}}
    all_ok = True
    for etiqueta, ruta, esperado in casos:
        if not ruta.exists():
            report["arms"][etiqueta] = {"ok": False, "error": f"no existe {ruta}"}
            all_ok = False
            continue
        r = verificar(ruta, etiqueta, esperado=esperado)
        report["arms"][etiqueta] = r
        all_ok &= r["ok"]

    wps_a = fecha_wps(dir_a / "wps" / "namelist.wps")
    report["wps"] = {"dir_a": wps_a}
    esperado_wps = {"start_date": "2026-12-01_12:00:00", "end_date": "2026-12-03_00:00:00"}
    if wps_a != esperado_wps:
        report["wps"]["ok"] = False
        report["wps"]["esperado"] = esperado_wps
        all_ok = False
    else:
        report["wps"]["ok"] = True
    if not args.solo_a:
        wps_b = fecha_wps(dir_b / "wps" / "namelist.wps")
        report["wps"]["dir_b"] = wps_b
        if wps_b and wps_b != wps_a:
            report["wps"]["ok"] = False
            all_ok = False

    report["ok"] = all_ok
    out = dir_a / "informes" / "namelist_check_caso5.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Resultado: {'OK' if all_ok else 'FALLA'} -> {out}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
