#!/usr/bin/env python3
"""Diagnóstico de solo lectura de wrfout C/A/B, 18–21 UTC del 01/12/2026.

No lanza WRF. Lee los wrfout existentes y escribe:
  caso5/resultados/comparacion/diagnostico_7f_18a21.csv

Se reporta, en el punto de grilla de mayor |A−C| en T2 a las 19 UTC:
T2, viento a 10 m (m/s y dirección), RAINNC en el punto y máximo del dominio,
|w| máximo en la columna del punto y en el dominio, y QCLOUD máximo en la columna
del punto y en el dominio.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[2]
ARMS = {
    "C": ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/control",
    "A": ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/nudged",
    "B": ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum/nudged",
}
HORAS = pd.date_range("2026-12-01 18:00", "2026-12-01 21:00", freq="h")
TS19 = pd.Timestamp("2026-12-01 19:00")
SALIDA = ROOT / "caso5/resultados/comparacion/diagnostico_7f_18a21.csv"


def wrfout(arma: str, ts: pd.Timestamp) -> Path:
    return ARMS[arma] / f"wrfout_d01_{ts:%Y-%m-%d_%H:%M:%S}"


def main() -> None:
    with xr.open_dataset(wrfout("C", TS19)) as dc, xr.open_dataset(wrfout("A", TS19)) as da:
        lat = dc.XLAT.values[0]
        lon = dc.XLONG.values[0]
        dt2 = da.T2.values[0] - dc.T2.values[0]
        j, i = np.unravel_index(np.argmax(np.abs(dt2)), dt2.shape)

    filas = []
    for ts in HORAS:
        ds = {arm: xr.open_dataset(wrfout(arm, ts)) for arm in ("C", "A", "B")}
        try:
            for arm in ("C", "A", "B"):
                d = ds[arm]
                u10 = float(d.U10.values[0, j, i])
                v10 = float(d.V10.values[0, j, i])
                filas.append({
                    "hora": str(ts),
                    "brazo": arm,
                    "j": int(j),
                    "i": int(i),
                    "lat": float(lat[j, i]),
                    "lon": float(lon[j, i]),
                    "t2_pt_C": float(d.T2.values[0, j, i] - 273.15),
                    "u10_pt_ms": u10,
                    "v10_pt_ms": v10,
                    "wspd10_pt_ms": float(np.hypot(u10, v10)),
                    "wdir10_pt_deg": float((270 - np.degrees(np.arctan2(v10, u10))) % 360),
                    "rainnc_pt_mm": float(d.RAINNC.values[0, j, i]),
                    "rainnc_max_dom_mm": float(d.RAINNC.values[0].max()),
                    "wmax_abs_col_pt_ms": float(np.abs(d.W.values[0, :, j, i]).max()),
                    "wmax_abs_dom_ms": float(np.abs(d.W.values[0]).max()),
                    "qcloud_max_col_pt_gkg": float(d.QCLOUD.values[0, :, j, i].max() * 1000),
                    "qcloud_max_dom_gkg": float(d.QCLOUD.values[0].max() * 1000),
                })
        finally:
            for d in ds.values():
                d.close()

    out = pd.DataFrame(filas)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(SALIDA, index=False)
    print(f"Punto j={j}, i={i}, lat={float(lat[j, i]):.4f}, lon={float(lon[j, i]):.4f}")
    print(f"Guardado: {SALIDA}")


if __name__ == "__main__":
    main()
