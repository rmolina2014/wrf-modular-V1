"""Compara, para un caso,  Control, A (asimila todas) y B (asimila solo Valle del Tulum),
validando unicamente en las estaciones del Tulum.
Uso (desde la raiz del repo): python scripts/analisis/compara_tulum.py --caso 5"""
from pathlib import Path
import argparse
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--caso", type=int, default=5)
NUM = ap.parse_args().caso
CASOS = json.loads((ROOT / "config" / "casos_oficiales.json").read_text(encoding="utf-8"))["casos"]
CASO = next(c for c in CASOS if c["num"] == NUM)
DIR = ROOT / CASO["resultados_dir"]
TULUM = ["INTA_POCITO", "ECOHUMUS", "INTA_SANMARTIN"]
CLAVE = ["horizonte_h", "estacion", "variable"]
TRAMOS = [("+1-24h", 1, 24), ("+1-6h", 1, 6), ("+7-12h", 7, 12), ("+13-24h", 13, 24)]


def leer(nombre):
    ruta = DIR.parent / nombre / "errores_largo.csv"
    if not ruta.exists():
        return None
    d = pd.read_csv(ruta).dropna(subset=["obs", "nudged", "control"])
    return d[d.estacion.isin(TULUM)]


def rmse(x, col):
    return np.sqrt(((x[col] - x.obs) ** 2).mean())


a = leer(DIR.name)
b = leer(f"{DIR.name}__tulum")
if a is None:
    sys.exit(f"Falta la corrida con todas las estaciones ({DIR.name}).")
if b is None:
    print(f"AVISO: falta {DIR.name}__tulum; se muestra solo la linea base (Control y A).\n")
    d = a.rename(columns={"nudged": "A"})
else:
    d = a.rename(columns={"nudged": "A"}).merge(
        b[CLAVE + ["nudged", "control"]].rename(columns={"nudged": "B", "control": "control_b"}), on=CLAVE)
    dif = (d.control - d.control_b).abs().groupby(d.variable).max()
    print("Diferencia maxima entre los dos controles (deberia ser ~0):")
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
