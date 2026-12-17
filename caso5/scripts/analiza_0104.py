#!/usr/bin/env python3
"""Análisis EcoWitt 01/12/2026 00 UTC a 04/12/2026 00 UTC.

Genera, sin ejecutar WRF:
- Series horarias por estación (temp, humedad, viento medio, ráfaga, dirección,
  lluvia diaria, presión, n de observaciones).
- Tabla resumen por estación y detección del pasaje del frente.
- Cobertura por estación/variable para t0 = 01/12, 02/12 y 03/12 (12 h asim + 24 h pron).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw")
OUT = Path("caso5/resultados/datos")
SERIES = OUT / "series_horarias"
SERIES.mkdir(parents=True, exist_ok=True)

FILES = [RAW / f"ecowitt_historico_{d}.csv" for d in ("20261130", "20261201", "20261202", "20261203")]
INICIO = pd.Timestamp("2026-12-01 00:00", tz="UTC")
FIN = pd.Timestamp("2026-12-04 00:00", tz="UTC")
VARS = {
    "temp": "temp_c",
    "humedad": "humedad_pct",
    "viento": "viento_kmh",
    "rafaga": "viento_rafaga_kmh",
    "direccion": "direcc_grados",
    "presion": "presion_relativa_hpa",
    "lluvia": "lluvia_diaria_mm",
}


def circmean(s: pd.Series) -> float:
    a = np.radians(s.dropna().values)
    if len(a) == 0:
        return np.nan
    return (np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean())) + 360.0) % 360.0


def cargar() -> pd.DataFrame:
    d = pd.concat([pd.read_csv(f) for f in FILES], ignore_index=True)
    d["utc"] = pd.to_datetime(d["hora_unix"], unit="s", utc=True)
    d = d.drop_duplicates(["estacion", "hora_unix"]).sort_values(["estacion", "utc"])
    d["hora"] = d.utc.dt.floor("h")
    return d


def horarias(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby(["estacion", "hora"])
    h = g.agg(
        temp_c=("temp_c", "mean"),
        humedad_pct=("humedad_pct", "mean"),
        viento_kmh=("viento_kmh", "mean"),
        viento_rafaga_kmh=("viento_rafaga_kmh", "max"),
        direccion_grados=("direcc_grados", circmean),
        lluvia_diaria_mm=("lluvia_diaria_mm", "max"),
        presion_relativa_hpa=("presion_relativa_hpa", "mean"),
        n_obs=("temp_c", "count"),
    ).reset_index()
    h = h.sort_values(["estacion", "hora"])
    return h


def cobertura(d: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for t0s in ("2026-12-01 00:00", "2026-12-02 00:00", "2026-12-03 00:00"):
        t0 = pd.Timestamp(t0s, tz="UTC")
        ventanas = {
            "asimilacion_12h": (t0 - pd.Timedelta(hours=12), t0, 145),
            "pronostico_24h": (t0, t0 + pd.Timedelta(hours=24), 288),
        }
        for est in sorted(d.estacion.unique()):
            x = d[d.estacion == est]
            for nombre, (a, b, esperado) in ventanas.items():
                sub = x[(x.utc >= a) & (x.utc < b)]
                for var, col in VARS.items():
                    n = int(sub[col].notna().sum())
                    filas.append({
                        "t0": t0s,
                        "ventana": nombre,
                        "inicio_utc": a.isoformat(),
                        "fin_utc": b.isoformat(),
                        "estacion": est,
                        "variable": var,
                        "n": n,
                        "esperado": esperado,
                        "porcentaje": round(100.0 * n / esperado, 1),
                    })
    return pd.DataFrame(filas)


def resumen(h: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for est, x in h.groupby("estacion"):
        x = x.sort_values("hora")
        # frente: 01/12 20 UTC a 02/12 02 UTC
        f = x[(x.hora >= pd.Timestamp("2026-12-01 20:00", tz="UTC")) &
              (x.hora <= pd.Timestamp("2026-12-02 02:00", tz="UTC"))].copy()
        f = f.dropna(subset=["viento_rafaga_kmh"])
        if len(f):
            pico = f.loc[f.viento_rafaga_kmh.idxmax()]
            hora_pico = pico["hora"]
            hora_pico_str = hora_pico.strftime("%Y-%m-%d %H:%M")
            rafaga_pico = pico["viento_rafaga_kmh"]
            viento_pico = pico["viento_kmh"]
        else:
            hora_pico_str, rafaga_pico, viento_pico = "", np.nan, np.nan
        # caída máxima de temp en 1 h dentro de la ventana del frente
        f2 = f.dropna(subset=["temp_c"]).sort_values("hora").copy()
        f2["dt"] = f2.temp_c.diff()
        if len(f2) and f2.dt.notna().any():
            r = f2.loc[f2.dt.idxmin()]
            caida = r["dt"]
            hora_caida = r["hora"].strftime("%Y-%m-%d %H:%M")
            temp_antes = f2[f2.hora == r["hora"] - pd.Timedelta(hours=1)].temp_c
            temp_antes = float(temp_antes.iloc[0]) if len(temp_antes) else np.nan
            temp_despues = r["temp_c"]
        else:
            caida, hora_caida, temp_antes, temp_despues = np.nan, "", np.nan, np.nan
        filas.append({
            "estacion": est,
            "temp_min": round(float(x.temp_c.min()), 1),
            "temp_max": round(float(x.temp_c.max()), 1),
            "viento_medio_max": round(float(x.viento_kmh.max()), 1),
            "rafaga_max": round(float(x.viento_rafaga_kmh.max()), 1),
            "lluvia_diaria_max": round(float(x.lluvia_diaria_mm.max()), 1),
            "hora_rafaga_frente": hora_pico_str,
            "rafaga_frente": rafaga_pico,
            "viento_frente": viento_pico,
            "caida_temp_1h": round(float(caida), 1) if pd.notna(caida) else np.nan,
            "hora_caida": hora_caida,
            "temp_antes": round(temp_antes, 1) if pd.notna(temp_antes) else np.nan,
            "temp_despues": round(temp_despues, 1) if pd.notna(temp_despues) else np.nan,
        })
    return pd.DataFrame(filas)


def main() -> None:
    d = cargar()
    w = d[(d.utc >= INICIO) & (d.utc < FIN)].copy()
    h = horarias(w)

    # Series completas
    h.round(2).to_csv(OUT / "series_horarias_20261201_20261204.csv", index=False)
    for est, x in h.groupby("estacion"):
        x.round(2).to_csv(SERIES / f"{est}.csv", index=False)

    # Serie cada 3 h, todas las estaciones
    h3 = h[h.hora.dt.hour % 3 == 0].copy()
    h3.round(2).to_csv(OUT / "series_3h_todas_20261201_20261204.csv", index=False)

    # Cobertura
    c = cobertura(d)
    c.to_csv(OUT / "cobertura_t0_0102_03.csv", index=False)

    # Resumen
    r = resumen(h)
    r.to_csv(OUT / "resumen_estaciones_0104.csv", index=False)

    print("Series horarias:", OUT / "series_horarias_20261201_20261204.csv", len(h), "filas")
    print("Cobertura:", OUT / "cobertura_t0_0102_03.csv", len(c), "filas")
    print("\n=== RESUMEN POR ESTACIÓN ===")
    print(r.to_string(index=False))
    print("\n=== COBERTURA (temp) ===")
    print(c[c.variable == "temp"].pivot_table(
        index=["t0", "ventana"], columns="estacion", values="porcentaje", aggfunc="first"
    ).to_string())


if __name__ == "__main__":
    main()
