"""Compara, para un caso, Control, A (asimila todas) y B (asimila solo Valle del Tulum),
validando unicamente en las estaciones del Tulum.

Incluye la hora en que el modelo (Control, A y B) baja 5 C en ECOHUMUS frente a la
observada. Esa caida ocurre, para el Caso 5, dentro de la ventana de asimilacion
(antes de t0), por lo que se lee de los `wrfout` y no de `errores_largo.csv`.

Uso (desde la raiz del repo):
    python scripts/analisis/compara_tulum.py --caso 5
    python scripts/analisis/compara_tulum.py --caso 5 --dir-a RUTA_A --dir-b RUTA_B
    python scripts/analisis/compara_tulum.py --caso 5 --sin-caida
"""
from pathlib import Path
import argparse
import json
import sys

import numpy as np
import pandas as pd

try:
    import xarray as xr
except ImportError:  # la caida de 5 C es opcional
    xr = None

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--caso", type=int, default=5)
ap.add_argument("--dir-a", type=Path, default=None,
                help="Directorio de la corrida A (por defecto, resultados_dir del caso)")
ap.add_argument("--dir-b", type=Path, default=None,
                help="Directorio de la corrida B (por defecto, <dir-a>__tulum)")
ap.add_argument("--obs", type=Path, default=None,
                help="obs_flat para la serie observada (por defecto, data/raw/obs_flat_<fecha>.json)")
ap.add_argument("--estacion-caida", default="ECOHUMUS")
ap.add_argument("--umbral-caida", type=float, default=5.0, help="Umbral de caida en C")
ap.add_argument("--sin-caida", action="store_true", help="No calcular la hora de caida de 5 C")
ARGS = ap.parse_args()
NUM = ARGS.caso
CASOS = json.loads((ROOT / "config" / "casos_oficiales.json").read_text(encoding="utf-8"))["casos"]
CASO = next(c for c in CASOS if c["num"] == NUM)
DIR_A = (ARGS.dir_a or ROOT / CASO["resultados_dir"]).resolve()
DIR_B = (ARGS.dir_b or DIR_A.parent / f"{DIR_A.name}__tulum").resolve()
TULUM = ["INTA_POCITO", "ECOHUMUS", "INTA_SANMARTIN"]
CLAVE = ["horizonte_h", "estacion", "variable"]
TRAMOS = [("+1-24h", 1, 24), ("+1-6h", 1, 6), ("+7-12h", 7, 12), ("+13-24h", 13, 24)]


def leer(directorio):
    ruta = directorio / "errores_largo.csv"
    if not ruta.exists():
        return None
    d = pd.read_csv(ruta).dropna(subset=["obs", "nudged", "control"])
    return d[d.estacion.isin(TULUM)]


def rmse(x, col):
    return np.sqrt(((x[col] - x.obs) ** 2).mean())


# ---------------------------------------------------------------------------
# Hora de caida de 5 C en ECOHUMUS
# ---------------------------------------------------------------------------
def _bilinear(ds, var, lat, lon):
    """Interpolacion bilineal identica a la del validador (valida_wrf_cli)."""
    lats = ds.XLAT.values[0]
    lons = ds.XLONG.values[0]
    data = ds[var].values[0]
    j = max(0, min(np.searchsorted(lats[:, 0], lat) - 1, lats.shape[0] - 2))
    i = max(0, min(np.searchsorted(lons[0, :], lon) - 1, lats.shape[1] - 2))
    lat_sw, lat_se = lats[j, i], lats[j, i + 1]
    lat_nw, lat_ne = lats[j + 1, i], lats[j + 1, i + 1]
    lon_sw, lon_se = lons[j, i], lons[j, i + 1]
    lon_nw, lon_ne = lons[j + 1, i], lons[j + 1, i + 1]
    lat_ref = (lat_sw + lat_se + lat_nw + lat_ne) / 4
    lon_ref = (lon_sw + lon_se + lon_nw + lon_ne) / 4
    dlon = np.cos(np.radians(lat_ref))
    x_sw = (lon_sw - lon_ref) * dlon
    x_se = (lon_se - lon_ref) * dlon
    x_nw = (lon_nw - lon_ref) * dlon
    x_ne = (lon_ne - lon_ref) * dlon
    y_sw, y_se = lat_sw - lat_ref, lat_se - lat_ref
    y_nw, y_ne = lat_nw - lat_ref, lat_ne - lat_ref
    xp = (lon - lon_ref) * dlon
    yp = lat - lat_ref
    c = np.array([x_sw, x_se, x_nw, x_ne])
    r = np.array([y_sw, y_se, y_nw, y_ne])
    v = np.array([data[j, i], data[j, i + 1], data[j + 1, i], data[j + 1, i + 1]])
    dist2 = np.maximum((c - xp) ** 2 + (r - yp) ** 2, 1e-12)
    w = 1.0 / dist2
    return float(np.sum(w * v) / np.sum(w))


def serie_modelo(subdir, estacion, lat, lon):
    """Serie horaria de T2 (C) leida de los wrfout de un brazo."""
    if xr is None:
        return pd.Series(dtype=float)
    archivos = sorted(Path(subdir).glob("wrfout_d01_*"))
    if not archivos:
        return pd.Series(dtype=float)
    valores = {}
    for f in archivos:
        try:
            ts = pd.Timestamp(f.name.split("wrfout_d01_")[1].replace("_", " "))
        except Exception:
            continue
        ds = xr.open_dataset(str(f))
        try:
            valores[ts] = _bilinear(ds, "T2", lat, lon) - 273.15
        finally:
            ds.close()
    return pd.Series(valores).sort_index()


def serie_observada(ruta, estacion):
    """Serie horaria observada (media de cada hora UTC, etiqueta al inicio de la hora).

    Es la misma convencion usada en caso5/resultados/analisis_0104.md, donde el
    frente se documento como 33,6 -> 27,4 C entre las 21:00 y 22:00 UTC.
    """
    df = pd.DataFrame(json.loads(Path(ruta).read_text(encoding="utf-8")))
    df["ts"] = pd.to_datetime(df["fecha"] + " " + df["hora"])
    x = df[(df.estacion == estacion)][["ts", "temp"]].dropna().sort_values("ts")
    if x.empty:
        return pd.Series(dtype=float)
    return x.set_index("ts")["temp"].resample("1h").mean().dropna()


def primera_caida(serie, umbral):
    """Primera caida >= umbral entre dos horas consecutivas.

    Devuelve (hora_inicio, hora_caida, delta_C) o None.
    """
    s = serie.dropna().sort_index()
    if len(s) < 2:
        return None
    dif = s.diff()
    idx = dif[dif <= -abs(umbral)].index
    if len(idx) == 0:
        return None
    t1 = idx[0]
    pos = s.index.get_loc(t1)
    t0 = s.index[pos - 1]
    return t0, t1, float(s.loc[t1] - s.loc[t0])


def tabla_caida(dir_a, dir_b, obs_path, estacion, umbral):
    estaciones = json.loads((ROOT / "config/estaciones.json").read_text(encoding="utf-8"))
    meta = estaciones.get(estacion, {})
    t0 = pd.Timestamp(CASO["t0"]).tz_localize(None)
    filas = []

    obs = serie_observada(obs_path, estacion) if obs_path and Path(obs_path).exists() else pd.Series(dtype=float)
    if not obs.empty:
        obs = obs[(obs.index >= t0 - pd.Timedelta(hours=12)) & (obs.index <= t0 + pd.Timedelta(hours=24))]
    filas.append(("Observado", obs))

    if meta:
        filas.append(("Control C", serie_modelo(dir_a / "control", estacion, meta["lat"], meta["lon"])))
        filas.append(("A (todas)", serie_modelo(dir_a / "nudged", estacion, meta["lat"], meta["lon"])))
        filas.append(("B (Tulum)", serie_modelo(dir_b / "nudged", estacion, meta["lat"], meta["lon"])))

    salida = []
    for nombre, serie in filas:
        if serie.empty:
            salida.append({"fuente": nombre, "hora_inicio": None, "hora_caida": None,
                           "caida_C": None, "periodo": None})
            continue
        serie = serie[(serie.index >= t0 - pd.Timedelta(hours=12)) & (serie.index <= t0 + pd.Timedelta(hours=24))]
        r = primera_caida(serie, umbral)
        if r is None:
            salida.append({"fuente": nombre, "hora_inicio": None, "hora_caida": None,
                           "caida_C": None, "periodo": None})
            continue
        hi, hc, delta = r
        salida.append({
            "fuente": nombre,
            "hora_inicio": hi.strftime("%Y-%m-%d %H:%M"),
            "hora_caida": hc.strftime("%Y-%m-%d %H:%M"),
            "caida_C": round(delta, 2),
            "periodo": "asimilacion" if hc < t0 else "pronostico",
        })
    return pd.DataFrame(salida)


# ---------------------------------------------------------------------------
# Comparacion de RMSE
# ---------------------------------------------------------------------------
a = leer(DIR_A)
b = leer(DIR_B)
if a is None:
    sys.exit(f"Falta la corrida con todas las estaciones ({DIR_A}).")
if b is None:
    print(f"AVISO: falta {DIR_B}; se muestra solo la linea base (Control y A).\n")
    d = a.rename(columns={"nudged": "A"})
else:
    d = a.rename(columns={"nudged": "A"}).merge(
        b[CLAVE + ["nudged", "control"]].rename(columns={"nudged": "B", "control": "control_b"}), on=CLAVE)
    dif = (d.control - d.control_b).abs().groupby(d.variable).max()
    print("Diferencia maxima entre los dos controles (A y B comparten C; deberia ser ~0):")
    print(dif.to_string(), "\n")

filas = []
for v in ["t2", "rh", "wspd", "psfc"]:
    for tramo, ini, fin in TRAMOS:
        x = d[(d.variable == v) & d.horizonte_h.between(ini, fin)]
        if x.empty:
            continue
        f = dict(variable=v, tramo=tramo, n=len(x), estaciones=x.estacion.nunique(),
                 RMSE_C=rmse(x, "control"), RMSE_A=rmse(x, "A"))
        f["mejora_A_pct"] = 100 * (1 - f["RMSE_A"] / f["RMSE_C"])
        if b is not None:
            f["RMSE_B"] = rmse(x, "B")
            f["mejora_B_pct"] = 100 * (1 - f["RMSE_B"] / f["RMSE_C"])
        filas.append(f)
res = pd.DataFrame(filas)
print(res.round(3).to_string(index=False))
salida = ROOT / "outputs" / "analisis" / f"caso{NUM}_tulum.csv"
salida.parent.mkdir(parents=True, exist_ok=True)
res.to_csv(salida, index=False)
print("\nGuardado:", salida)

# ---------------------------------------------------------------------------
# Hora de caida de 5 C en ECOHUMUS
# ---------------------------------------------------------------------------
if not ARGS.sin_caida:
    obs_path = ARGS.obs or (ROOT / "data" / "raw" / f"obs_flat_{CASO['fecha'].replace('-', '')}.json")
    print(f"\nHora de caida de {ARGS.umbral_caida:g} C en {ARGS.estacion_caida} (T2, UTC)")
    print(f"  obs: {obs_path}")
    caida = tabla_caida(DIR_A, DIR_B, obs_path, ARGS.estacion_caida, ARGS.umbral_caida)
    print(caida.to_string(index=False))
    salida_caida = ROOT / "outputs" / "analisis" / f"caso{NUM}_tulum_caida_{ARGS.umbral_caida:g}c.csv"
    caida.to_csv(salida_caida, index=False)
    print("Guardado:", salida_caida)
