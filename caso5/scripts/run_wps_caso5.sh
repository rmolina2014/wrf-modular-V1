#!/usr/bin/env bash
# WPS del Caso 5 (Valle del Tulum, t0 = 2026-12-02 00 UTC).
#
# Corre geogrid + ungrib + metgrid en el directorio WPS del caso:
#   outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/wps
# usando el namelist.wps ya renderizado por `render_namelists_caso5.py`.
#
# Requisitos:
#   - GFS 2026-12-01 12Z (f000..f036, cada 3 h) en $GFS_DIR.
#     Por defecto: wps_sanjuan/gfs_data/2026-12-01_12
#   - namelist.wps en el directorio WPS del caso.
#   - WPS compilado en $WPS_DIR (por defecto /home/pgich/Build_WRF/WPS).
#
# Uso:
#   ./caso5/scripts/run_wps_caso5.sh
#   GFS_DIR=/ruta/gfs WPS_DIR=/ruta/WPS ./caso5/scripts/run_wps_caso5.sh
#
# Seguridad: si ya hay met_em.d01.*.nc, aborta para no pisar una corrida WPS
# existente. Para forzar, exportar FORCE=1.
set -euo pipefail

REPO=${REPO:-/home/pgich/wrf-modular-V1}
CASE_DIR=${CASE_DIR:-$REPO/outputs/runs/2026-12-02_0000z/caso5_frente__prod4km}
WPS_CASE=${WPS_CASE:-$CASE_DIR/wps}
WPS_DIR=${WPS_DIR:-/home/pgich/Build_WRF/WPS}
GFS_DIR=${GFS_DIR:-$REPO/wps_sanjuan/gfs_data/2026-12-01_12}
FORCE=${FORCE:-0}

START_DATE="2026-12-01_12:00:00"
END_DATE="2026-12-03_00:00:00"
N_MET_EM=13

paso() { echo; echo "=== $1 $(date -Is) ==="; }
fallo() { echo "FALLO: $1" >&2; exit 2; }

[ -d "$WPS_CASE" ] || fallo "no existe $WPS_CASE (correr render_namelists_caso5.py)"
[ -f "$WPS_CASE/namelist.wps" ] || fallo "falta $WPS_CASE/namelist.wps"
[ -d "$WPS_DIR" ] || fallo "no existe WPS_DIR=$WPS_DIR"
[ -d "$GFS_DIR" ] || fallo "no existe GFS_DIR=$GFS_DIR (falta descargar GFS 2026-12-01 12Z)"

n_gfs=$(find "$GFS_DIR" -maxdepth 1 -name 'gfs.*' | wc -l)
[ "$n_gfs" -eq "$N_MET_EM" ] || fallo "GFS_DIR tiene $n_gfs archivos gfs.* (esperados $N_MET_EM)"

if [ "$FORCE" != "1" ] && compgen -G "$WPS_CASE/met_em.d01.*.nc" >/dev/null; then
    fallo "ya hay met_em en $WPS_CASE; usar FORCE=1 para repetir"
fi

for bin in geogrid.exe ungrib.exe metgrid.exe link_grib.csh; do
    [ -e "$WPS_CASE/$bin" ] || ln -sf "$WPS_DIR/$bin" "$WPS_CASE/$bin"
done
[ -e "$WPS_CASE/GEOGRID.TBL" ] || ln -sf "$WPS_DIR/geogrid/GEOGRID.TBL" "$WPS_CASE/GEOGRID.TBL"
[ -e "$WPS_CASE/METGRID.TBL" ] || ln -sf "$WPS_DIR/metgrid/METGRID.TBL" "$WPS_CASE/METGRID.TBL"
[ -e "$WPS_CASE/Vtable" ] || ln -sf "$WPS_DIR/ungrib/Variable_Tables/Vtable.GFS" "$WPS_CASE/Vtable"

cd "$WPS_CASE"
echo "start_date=$START_DATE end_date=$END_DATE"
echo "GFS_DIR=$GFS_DIR"
echo "WPS_DIR=$WPS_DIR"

paso "geogrid.exe"
./geogrid.exe > geogrid.log 2>&1 || { tail -30 geogrid.log >&2; fallo "geogrid.exe"; }
grep -q "Successful completion of program geogrid.exe" geogrid.log \
    || fallo "geogrid sin marcador de exito (ver geogrid.log)"

paso "ungrib.exe"
./link_grib.csh "$GFS_DIR"/gfs.* > link_grib.log 2>&1 || { cat link_grib.log >&2; fallo "link_grib.csh"; }
./ungrib.exe > ungrib.log 2>&1 || { tail -30 ungrib.log >&2; fallo "ungrib.exe"; }
grep -q "Successful completion of program ungrib.exe" ungrib.log \
    || fallo "ungrib sin marcador de exito (ver ungrib.log)"

paso "metgrid.exe"
./metgrid.exe > metgrid.log 2>&1 || { tail -30 metgrid.log >&2; fallo "metgrid.exe"; }
grep -q "Successful completion of program metgrid.exe" metgrid.log \
    || fallo "metgrid sin marcador de exito (ver metgrid.log)"

n_met=$(find . -maxdepth 1 -type f -name 'met_em.d01.*.nc' | wc -l)
[ "$n_met" -eq "$N_MET_EM" ] || fallo "metgrid genero $n_met met_em (esperados $N_MET_EM)"
[ -f geo_em.d01.nc ] || fallo "falta geo_em.d01.nc"

python3 - "$WPS_CASE" "$GFS_DIR" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

wps, gfs = Path(sys.argv[1]), Path(sys.argv[2])


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


met_em = sorted(wps.glob("met_em.d01.*.nc"))
data = {
    "caso": "caso5_frente__prod4km",
    "stage": "WPS",
    "status": "OK",
    "start": "2026-12-01_12:00:00",
    "end": "2026-12-03_00:00:00",
    "gfs_dir": str(gfs),
    "gfs_files": sorted(p.name for p in gfs.glob("gfs.*")),
    "commands": [
        "./link_grib.csh <GFS_DIR>/gfs.*",
        "./geogrid.exe > geogrid.log 2>&1",
        "./ungrib.exe > ungrib.log 2>&1",
        "./metgrid.exe > metgrid.log 2>&1",
    ],
    "success_markers_present": {
        "geogrid": "Successful completion of program geogrid.exe" in (wps / "geogrid.log").read_text(errors="replace"),
        "ungrib": "Successful completion of program ungrib.exe" in (wps / "ungrib.log").read_text(errors="replace"),
        "metgrid": "Successful completion of program metgrid.exe" in (wps / "metgrid.log").read_text(errors="replace"),
    },
    "geo_em": {"file": "wps/geo_em.d01.nc", "sha256": sha(wps / "geo_em.d01.nc")},
    "met_em": [
        {"file": f"wps/{p.name}", "bytes": p.stat().st_size, "sha256": sha(p)} for p in met_em
    ],
}
(wps / "wps_manifest_caso5.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print(f"OK -> {wps / 'wps_manifest_caso5.json'}")
PY

paso "WPS COMPLETADO"
ls -la met_em.d01.*.nc
