#!/usr/bin/env python3
"""Analisis de la caida de 5 C en ECOHUMUS para el Caso 5 (solo lectura de wrfout).

No lanza WRF. Genera en caso5/resultados/comparacion/:
  - serie_t2_ecohumus_caso5.csv
  - caida_5c_ecohumus_caso5.json
  - in4dob_por_hora_caso5.csv
  - obs_por_estacion_hora_caso5.csv
  - mapa_diff_20261201_19Z.png ... mapa_diff_20261201_23Z.png
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[2]
DIR_A = ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km"
DIR_B = ROOT / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum"
OUT = ROOT / "caso5/resultados/comparacion"
ARMS = {
    "C": DIR_A / "control",
    "A": DIR_A / "nudged",
    "B": DIR_B / "nudged",
}
HORAS = pd.date_range("2026-12-01 12:00", "2026-12-02 00:00", freq="h")
HORAS_MAPA = pd.date_range("2026-12-01 19:00", "2026-12-01 23:00", freq="h")
OBS = ROOT / "data/raw/obs_flat_20261202.json"
EST = ROOT / "config/estaciones.json"
ESTACION = "ECOHUMUS"
UMBRAL = 5.0


def wrfout(arma: str, ts: pd.Timestamp) -> Path:
    return ARMS[arma] / f"wrfout_d01_{ts:%Y-%m-%d_%H:%M:%S}"


def primer_punto_cercano() -> tuple[int, int, float, float]:
    meta = json.loads(EST.read_text())[ESTACION]
    lat0, lon0 = float(meta["lat"]), float(meta["lon"])
    with xr.open_dataset(wrfout("C", HORAS[0])) as ds:
        lat = ds.XLAT.values[0]
        lon = ds.XLONG.values[0]
    dlon = np.cos(np.radians(lat0))
    dist = np.sqrt((lat - lat0) ** 2 + ((lon - lon0) * dlon) ** 2)
    j, i = np.unravel_index(np.argmin(dist), dist.shape)
    return int(j), int(i), float(lat[j, i]), float(lon[j, i])


def serie_modelo(j: int, i: int) -> pd.DataFrame:
    out = {}
    for arma, directorio in ARMS.items():
        vals = {}
        for ts in HORAS:
            with xr.open_dataset(wrfout(arma, ts)) as ds:
                vals[ts] = float(ds.T2.values[0, j, i]) - 273.15
        out[arma] = pd.Series(vals)
    return pd.DataFrame(out)


def serie_obs_5min() -> pd.Series:
    df = pd.DataFrame(json.loads(OBS.read_text()))
    df["ts"] = pd.to_datetime(df["fecha"] + " " + df["hora"])
    x = df[df.estacion == ESTACION][["ts", "temp"]].dropna().sort_values("ts")
    return x.groupby("ts")["temp"].mean()


def primera_caida(s: pd.Series, umbral: float = UMBRAL) -> dict | None:
    s = s.dropna().sort_index()
    if len(s) < 2:
        return None
    dif = s.diff()
    idx = dif[dif <= -abs(umbral)].index
    if len(idx) == 0:
        return None
    t1 = idx[0]
    pos = s.index.get_loc(t1)
    t0 = s.index[pos - 1]
    return {
        "inicio": str(t0),
        "caida_en": str(t1),
        "delta_C": round(float(s.loc[t1] - s.loc[t0]), 3),
        "valor_inicio_C": round(float(s.loc[t0]), 3),
        "valor_fin_C": round(float(s.loc[t1]), 3),
    }


def caida_1h_5min(s: pd.Series, umbral: float = UMBRAL) -> dict | None:
    s = s.dropna().sort_index()
    shift = s.shift(12)  # 12 registros de 5 min = 1 h
    dif = s - shift
    idx = dif[dif <= -abs(umbral)].index
    if len(idx) == 0:
        return None
    t1 = idx[0]
    t0 = shift.loc[t1].name if False else t1 - pd.Timedelta(hours=1)
    return {
        "inicio": str(t0),
        "caida_en": str(t1),
        "delta_C": round(float(dif.loc[t1]), 3),
    }


def in4dob(arma: str) -> pd.DataFrame:
    log = ARMS[arma] / f"wrf_{'control' if arma == 'C' else 'nudged'}.log"
    txt = log.read_text(errors="replace")
    patron = re.compile(
        r"CALL IN4DOB AT KTAU\s*=\s*\d+\s+AND XTIME\s*=\s*([0-9.]+):\s+NSTA\s*=\s*(\d+)"
    )
    filas = []
    for xt, nsta in patron.findall(txt):
        xtime = float(xt)
        if 360 <= xtime < 720:  # 18:00 a 23:59 UTC del 01/12
            # xtime se mide desde 01/12 12 UTC: 360 min = 18 UTC
            filas.append({"arma": arma, "xtime_min": xtime, "hora": (12 + int(xtime // 60)) % 24, "nsta": int(nsta)})
    return pd.DataFrame(filas)


def bloques_obs(ruta: Path) -> pd.DataFrame:
    lineas = ruta.read_text().splitlines()
    filas = []
    for k in range(0, len(lineas), 5):
        ts = pd.to_datetime(lineas[k].strip(), format="%Y%m%d%H%M%S")
        est = lineas[k + 2].split()[0]
        filas.append({"ts": ts, "estacion": est})
    return pd.DataFrame(filas)


def mapas(j: int, i: int) -> list[Path]:
    meta = json.loads(EST.read_text())
    coords = {e: (float(v["lon"]), float(v["lat"])) for e, v in meta.items()}
    est_a = list(coords)
    est_b = ["ECOHUMUS", "INTA_POCITO", "INTA_SANMARTIN"]
    guardados = []
    for ts in HORAS_MAPA:
        with xr.open_dataset(wrfout("C", ts)) as dc, xr.open_dataset(wrfout("A", ts)) as da, xr.open_dataset(wrfout("B", ts)) as db:
            lat = dc.XLAT.values[0]
            lon = dc.XLONG.values[0]
            t2 = {k: ds.T2.values[0] - 273.15 for k, ds in (("C", dc), ("A", da), ("B", db))}
            wspd = {k: np.hypot(ds.U10.values[0], ds.V10.values[0]) for k, ds in (("C", dc), ("A", da), ("B", db))}
            panels = [
                ("A - C  T2 (C)", t2["A"] - t2["C"], est_a, "RdBu_r"),
                ("B - C  T2 (C)", t2["B"] - t2["C"], est_b, "RdBu_r"),
                ("A - C  Viento 10 m (m/s)", wspd["A"] - wspd["C"], est_a, "RdBu_r"),
                ("B - C  Viento 10 m (m/s)", wspd["B"] - wspd["C"], est_b, "RdBu_r"),
            ]
            fig, axes = plt.subplots(2, 2, figsize=(15, 10), constrained_layout=True)
            for ax, (titulo, dato, ests, cmap) in zip(axes.ravel(), panels):
                m = float(np.nanmax(np.abs(dato)))
                m = max(m, 0.1)
                pc = ax.pcolormesh(lon, lat, dato, cmap=cmap, vmin=-m, vmax=m, shading="nearest")
                for est in ests:
                    x, y = coords[est]
                    ax.scatter(x, y, s=28, facecolor="none", edgecolor="black", linewidth=0.8, zorder=3)
                    ax.text(x, y, est.replace("INTA_", ""), fontsize=6, zorder=4)
                ax.scatter(coords[ESTACION][0], coords[ESTACION][1], s=45, c="yellow",
                           edgecolor="black", linewidth=0.8, marker="*", zorder=5)
                ax.set_title(titulo, fontsize=10)
                ax.set_xlabel("lon")
                ax.set_ylabel("lat")
                fig.colorbar(pc, ax=ax, fraction=0.046, pad=0.02)
            fig.suptitle(f"Caso 5 - diferencias respecto al control - {ts:%Y-%m-%d %H} UTC", fontsize=12)
            dest = OUT / f"mapa_diff_{ts:%Y%m%d_%H}Z.png"
            fig.savefig(dest, dpi=150)
            plt.close(fig)
            guardados.append(dest)
    return guardados


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    j, i, lat_pt, lon_pt = primer_punto_cercano()

    modelo = serie_modelo(j, i)
    obs5 = serie_obs_5min()
    obs_h = obs5.resample("1h").mean()
    tabla = pd.DataFrame({
        "hora_utc": modelo.index.strftime("%Y-%m-%d %H:%M"),
        "C_C": modelo["C"].round(3).values,
        "A_C": modelo["A"].round(3).values,
        "B_C": modelo["B"].round(3).values,
        "obs_horaria_C": [round(float(obs_h.get(t, np.nan)), 3) for t in modelo.index],
        "A_menos_C": (modelo["A"] - modelo["C"]).round(3).values,
        "B_menos_C": (modelo["B"] - modelo["C"]).round(3).values,
    })
    tabla.to_csv(OUT / "serie_t2_ecohumus_caso5.csv", index=False)

    caidas = {
        "punto_grilla": {"j": j, "i": i, "lat": round(lat_pt, 4), "lon": round(lon_pt, 4),
                         "estacion": ESTACION, "metodo": "punto de grilla mas cercano (XLAT/XLONG)"},
        "observada_5min_consecutiva": primera_caida(obs5),
        "observada_5min_ventana_1h": caida_1h_5min(obs5),
        "observada_horaria": primera_caida(obs_h),
        "modelo_horario": {a: primera_caida(modelo[a]) for a in ("C", "A", "B")},
    }

    i4 = pd.concat([in4dob(a) for a in ("C", "A", "B")], ignore_index=True)
    i4.to_csv(OUT / "in4dob_por_hora_caso5.csv", index=False)
    resumen_i4 = {}
    for arma in ("A", "B"):
        x = i4[i4.arma == arma]
        resumen_i4[arma] = {
            str(h): {
                "nsta_por_llamada": [int(v) for v in g.sort_values("xtime_min").nsta],
                "suma_4_llamadas": int(g.nsta.sum()),
            }
            for h, g in x.groupby("hora")
        }

    bloq_a = bloques_obs(ROOT / "caso5/resultados/A/input/OBS_DOMAIN101")
    bloq_b = bloques_obs(ROOT / "caso5/resultados/B/input/OBS_DOMAIN101")
    for nombre, df in (("A", bloq_a), ("B", bloq_b)):
        df["hora"] = df.ts.dt.floor("h")
    conteo = pd.concat([
        bloq_a.groupby(["hora", "estacion"]).size().rename("bloques_A"),
        bloq_b.groupby(["hora", "estacion"]).size().rename("bloques_B"),
    ], axis=1).fillna(0).astype(int).reset_index()
    conteo["hora"] = conteo["hora"].dt.strftime("%Y-%m-%d %H:%M")
    conteo.to_csv(OUT / "obs_por_estacion_hora_caso5.csv", index=False)

    ultimos = {}
    for arma, df in (("A", bloq_a), ("B", bloq_b)):
        ultimos[arma] = {
            est: str(g.ts.max()) for est, g in df.groupby("estacion")
        }

    # Incrementos cerca de ECOHUMUS y conteo de estaciones activas por hora (B)
    incrementos = []
    for ts in HORAS:
        if ts.hour < 12 or (ts.day == 1 and ts.hour > 23):
            continue
        ca = float(modelo.loc[ts, "A"] - modelo.loc[ts, "C"])
        cb = float(modelo.loc[ts, "B"] - modelo.loc[ts, "C"])
        with xr.open_dataset(wrfout("C", ts)) as dc, xr.open_dataset(wrfout("A", ts)) as da, xr.open_dataset(wrfout("B", ts)) as db:
            d3a = (da.T2.values[0] - dc.T2.values[0])[j-1:j+2, i-1:i+2]
            d3b = (db.T2.values[0] - dc.T2.values[0])[j-1:j+2, i-1:i+2]
        activas_b = sorted(set(bloq_b[bloq_b.ts.dt.floor("h") == ts].estacion))
        incrementos.append({
            "hora": ts.strftime("%Y-%m-%d %H:%M"),
            "A_menos_C_C": round(ca, 3),
            "B_menos_C_C": round(cb, 3),
            "max_abs_3x3_A": round(float(np.nanmax(np.abs(d3a))), 3),
            "max_abs_3x3_B": round(float(np.nanmax(np.abs(d3b))), 3),
            "estaciones_B_en_esa_hora": activas_b,
        })

    caidas["in4dob_18a23"] = resumen_i4
    caidas["ultimo_timestamp_por_estacion"] = ultimos
    caidas["incrementos_y_estaciones"] = incrementos
    (OUT / "caida_5c_ecohumus_caso5.json").write_text(
        json.dumps(caidas, indent=2, ensure_ascii=False) + "\n"
    )

    guardados = mapas(j, i)
    print(json.dumps({
        "punto_grilla": caidas["punto_grilla"],
        "caidas": {k: v for k, v in caidas.items() if k.startswith(("observada", "modelo"))},
        "mapas": [p.name for p in guardados],
        "csv": ["serie_t2_ecohumus_caso5.csv", "in4dob_por_hora_caso5.csv", "obs_por_estacion_hora_caso5.csv"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
