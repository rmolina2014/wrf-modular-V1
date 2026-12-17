#!/usr/bin/env python3
"""Renderiza los namelists de WPS/WRF del Caso 5 (Valle del Tulum).

Fuente EXACTA: plantillas del WRF operativo de San Juan
  /home/pgich/wrf-operativo/datos/namelists/sanjuan/namelistTemp.wps
  /home/pgich/wrf-operativo/datos/namelists/sanjuan/namelistTemp.input

Se reproducen los namelists de los casos 2, 3 y 4 de `prod4km` (4 km, 141x200,
fisica operativa) con los unicos cambios del protocolo:
  - fechas del Caso 5: 2026-12-01_12:00:00 -> 2026-12-03_00:00:00, run_hours=36
  - num_metgrid_levels=34 (GFS 0.25)
  - frames_per_outfile=1 (un wrfout por hora)
  - brazo nudged: bloque &fdda con obs_nudge_opt=1, fdda_end=720
  - auxinput11_end_h=12 (WRF usa 6 h por defecto y dejaria de leer obs)

Corridas:
  A: todas las estaciones -> <caso>/control y <caso>/nudged
  B: solo Tulum          -> <caso>__tulum/nudged

Uso (desde la raiz del repo):
    python caso5/scripts/render_namelists_caso5.py
    python caso5/scripts/render_namelists_caso5.py --sin-b
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

WPS_TEMPLATE = Path("/home/pgich/wrf-operativo/datos/namelists/sanjuan/namelistTemp.wps")
INPUT_TEMPLATE = Path("/home/pgich/wrf-operativo/datos/namelists/sanjuan/namelistTemp.input")

# Valores de /home/pgich/wrf-operativo/ejecutables/sanjuan/env.bash
REF_LAT = "-31.121"
REF_LON = "-69.433"
TRUELAT1 = "-31.121"
TRUELAT2 = "-31.121"
STAND_LON = "-69.433"
WPS_GEOG = "/home/pgich/wrf-operativo/datos/WPS_GEOG"

ROOT = Path(__file__).resolve().parents[2]
DIR_A = ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km"
DIR_B = ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum"

# Caso 5: arranque 01/12 12 UTC, t0 02/12 00 UTC, fin 03/12 00 UTC.
DEFAULT_START = "2026-12-01_12:00:00"
DEFAULT_END = "2026-12-03_00:00:00"
DEFAULT_RUN_HOURS = 36
ASIM_HORAS = 12

FDDA_NUDGED = """ &fdda
 grid_fdda                           = 0,
 obs_nudge_opt                       = 1,
 obs_nudge_wind                      = 1,
 obs_nudge_temp                      = 1,
 obs_nudge_mois                      = 1,
 obs_no_pbl_nudge_uv                 = 0,
 obs_no_pbl_nudge_t                  = 0,
 obs_no_pbl_nudge_q                  = 0,
 obs_coef_wind                       = 0.0001,
 obs_coef_temp                       = 0.0001,
 obs_coef_mois                       = 0.0001,
 obs_rinxy                           = 50.0,
 obs_sfcfacr                         = 2.0,
 obs_twindo                          = 1.0,
 obs_sfcfact                         = 1.0,
 obs_ionf                            = 1,
 obs_npfi                            = 30,
 obs_ipf_in4dob                      = .true.,
 max_obs                             = 10000,
 obs_prt_max                         = 100,
 fdda_end                            = 720,
 gfdda_inname                        = "wrffdda_d<domain>",
 gfdda_interval_m                    = 360,
 gfdda_end_h                         = 36,
 io_form_gfdda                       = 2,
 fgdt                                = 0,
 obs_idynin                          = 0,
 obs_dtramp                          = 0,
 /
"""


def parse_date(value: str) -> tuple[str, str, str, str, str, str]:
    date, clock = value.split("_")
    year, month, day = date.split("-")
    hour, minute, second = clock.split(":")
    return year, month, day, hour, minute, second


def render_wps(template: str, *, start: str, end: str) -> str:
    c = template
    c = c.replace("START_DATE", start)
    c = c.replace("END_DATE", end)
    c = c.replace("REF_LAT", REF_LAT)
    c = c.replace("REF_LON", REF_LON)
    c = c.replace("TRUELAT1", TRUELAT1)
    c = c.replace("TRUELAT2", TRUELAT2)
    c = c.replace("STAND_LON", STAND_LON)
    c = c.replace("RUTA_GEOG_DATA", WPS_GEOG)
    if "START_DATE" in c or "REF_LAT" in c or "RUTA_GEOG_DATA" in c:
        raise RuntimeError("Quedaron marcadores sin reemplazar en namelist.wps")
    return c


def _agregar_auxinput11_end_h(texto: str, end_h: int) -> str:
    """Declara auxinput11_end_h en &time_control (cobertura de la ventana FDDA)."""
    patron = r"^([ \t]*auxinput11_end_h[ \t]*=[ \t]*)[^,;\n]+"
    if re.search(patron, texto, flags=re.MULTILINE):
        return re.sub(patron, rf"\g<1>{end_h}", texto, count=1, flags=re.MULTILINE)
    marcador = " io_form_boundary                    = 2\n"
    if marcador not in texto:
        raise RuntimeError("No se encontro io_form_boundary para insertar auxinput11_end_h")
    return texto.replace(
        marcador,
        marcador + f" auxinput11_end_h                    = {end_h},\n",
        1,
    )


def render_input(
    template: str,
    *,
    start: str,
    end: str,
    run_hours: int,
    nudged: bool,
    history_outname: str,
) -> str:
    c = template
    c = c.replace("RUN_HOURS", str(run_hours))
    for key, val in zip(
        (
            "START_YEAR",
            "START_MONTH",
            "START_DAY",
            "START_HOUR",
            "START_MINUTE",
            "START_SECOND",
        ),
        parse_date(start),
    ):
        c = c.replace(key, val)
    for key, val in zip(
        ("END_YEAR", "END_MONTH", "END_DAY", "END_HOUR", "END_MINUTE", "END_SECOND"),
        parse_date(end),
    ):
        c = c.replace(key, val)
    c = c.replace("HISTORY_OUTNAME", history_outname)

    # Unica diferencia declarada con la plantilla en los niveles de metgrid.
    c = re.sub(r"(num_metgrid_levels\s*=\s*)32", r"\g<1>34", c)
    # La evaluacion necesita un wrfout por hora.
    c = re.sub(
        r"(frames_per_outfile\s*=\s*)\d+,\s*\d+,\s*\d+",
        r"\g<1>1, 1, 1",
        c,
    )

    # Cobertura de lectura de OBS_DOMAIN101 = ventana de asimilacion (12 h).
    c = _agregar_auxinput11_end_h(c, ASIM_HORAS)

    if nudged:
        # El nudging observacional necesita leer OBS_DOMAIN101.
        c = c.replace(
            " io_form_boundary                    = 2\n",
            " io_form_boundary                    = 2\n"
            " auxinput11_interval_m               = 30,\n"
            ' auxinput11_inname                   = "OBS_DOMAIN101",\n',
            1,
        )
        c = re.sub(r" &fdda\s*\n\s*/\s*\n", FDDA_NUDGED, c, count=1)
    # control: se deja el &fdda vacio de la plantilla operativa.

    for marker in ("START_YEAR", "END_YEAR", "RUN_HOURS", "HISTORY_OUTNAME"):
        if marker in c:
            raise RuntimeError(f"Quedo el marcador {marker} en namelist.input")
    return c


def escribir(caso: Path, textos: dict[str, str]) -> None:
    (caso / "wps").mkdir(parents=True, exist_ok=True)
    for relativo, texto in textos.items():
        destino = caso / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
        print(f"OK: {destino}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir-a", type=Path, default=DIR_A,
                    help="Directorio de A (control + nudged)")
    ap.add_argument("--dir-b", type=Path, default=DIR_B,
                    help="Directorio de B (solo nudged)")
    ap.add_argument("--start", default=DEFAULT_START)
    ap.add_argument("--end", default=DEFAULT_END)
    ap.add_argument("--run-hours", default=DEFAULT_RUN_HOURS, type=int)
    ap.add_argument("--sin-b", action="store_true", help="Renderizar solo A")
    args = ap.parse_args()

    dir_a = args.dir_a.resolve()
    dir_b = args.dir_b.resolve()
    wps_text = render_wps(
        WPS_TEMPLATE.read_text(encoding="utf-8"), start=args.start, end=args.end
    )
    tpl = INPUT_TEMPLATE.read_text(encoding="utf-8")

    control = render_input(
        tpl,
        start=args.start,
        end=args.end,
        run_hours=args.run_hours,
        nudged=False,
        history_outname=str(dir_a / "control" / "wrfout_d<domain>_<date>"),
    )
    nudged_a = render_input(
        tpl,
        start=args.start,
        end=args.end,
        run_hours=args.run_hours,
        nudged=True,
        history_outname=str(dir_a / "nudged" / "wrfout_d<domain>_<date>"),
    )
    escribir(
        dir_a,
        {
            "wps/namelist.wps": wps_text,
            "namelist_control.input": control,
            "namelist_nudged.input": nudged_a,
        },
    )

    if not args.sin_b:
        nudged_b = render_input(
            tpl,
            start=args.start,
            end=args.end,
            run_hours=args.run_hours,
            nudged=True,
            history_outname=str(dir_b / "nudged" / "wrfout_d<domain>_<date>"),
        )
        escribir(
            dir_b,
            {
                "wps/namelist.wps": wps_text,
                "namelist_nudged.input": nudged_b,
            },
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
