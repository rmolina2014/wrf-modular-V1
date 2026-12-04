#!/usr/bin/env python3
"""Verifica disponibilidad y tamaño de los ciclos GFS necesarios (sin descargar)."""
from __future__ import annotations

import csv
from pathlib import Path

import requests

URL = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{fecha}/{ciclo}/atmos/gfs.t{ciclo}z.pgrb2.0p25.f{fhour:03d}"
OUT = Path("caso5/resultados/datos/gfs_disponibilidad.csv")

CASOS = [
    ("t0_20261201", "2026-11-30", "12"),
    ("t0_20261202", "2026-12-01", "12"),
    ("t0_20261203", "2026-12-02", "12"),
]
FHOURS = list(range(0, 37, 3))


def main() -> None:
    filas = []
    for etiqueta, fecha, ciclo in CASOS:
        total = 0
        faltan = []
        for fh in FHOURS:
            url = URL.format(fecha=fecha.replace("-", ""), ciclo=ciclo, fhour=fh)
            try:
                r = requests.head(url, timeout=30, allow_redirects=True)
                ok = r.status_code == 200
                size = int(r.headers.get("Content-Length") or 0) if ok else 0
            except Exception:
                ok, size = False, 0
            if ok:
                total += size
            else:
                faltan.append(fh)
            filas.append({
                "caso": etiqueta,
                "ciclo_fecha": fecha,
                "ciclo_hora": ciclo,
                "fhour": fh,
                "disponible": ok,
                "bytes": size,
            })
        estado = "OK" if not faltan else f"FALTAN {faltan}"
        print(f"{etiqueta}: GFS {fecha} {ciclo}Z | {estado} | total {total/1e9:.2f} GB")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print("guardado:", OUT)


if __name__ == "__main__":
    main()
