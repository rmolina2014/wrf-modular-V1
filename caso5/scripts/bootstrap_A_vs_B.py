#!/usr/bin/env python3
"""Bootstrap por bloques (estación × tramo de 6 h) sobre T2 +1-24 h, A vs B.

Usa errores_largo.csv de A y B (caso5/resultados/{A,B}/errores_largo.csv).
Remuestrea bloques con reemplazo (5000 réplicas, semilla fija) y reporta la
diferencia de ECM (A-B) y su IC95%.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TULUM = ["ECOHUMUS", "INTA_POCITO", "INTA_SANMARTIN"]


def cargar(path: Path, estaciones: list[str]) -> pd.DataFrame:
    df = pd.read_csv(path)
    m = (df["variable"] == "t2") & (df["horizonte_h"].between(1, 24)) & (df["estacion"].isin(estaciones))
    out = df.loc[m, ["hora", "horizonte_h", "tramo", "estacion", "obs", "nudged", "control"]].copy()
    return out


def bootstrap(diff_blocks: list[np.ndarray], b: int, seed: int) -> np.ndarray:
    """diff_blocks: lista de arrays (err_a^2 - err_b^2) por bloque."""
    rng = np.random.default_rng(seed)
    n = len(diff_blocks)
    out = np.empty(b, dtype=float)
    for i in range(b):
        idx = rng.integers(0, n, size=n)
        sample = np.concatenate([diff_blocks[j] for j in idx])
        out[i] = sample.mean()
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=Path, default=ROOT / "caso5/resultados/A/errores_largo.csv")
    ap.add_argument("--b", type=Path, default=ROOT / "caso5/resultados/B/errores_largo.csv")
    ap.add_argument("--estaciones", nargs="+", default=TULUM)
    ap.add_argument("--n-bootstrap", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=55)
    ap.add_argument("--salida", type=Path, default=ROOT / "caso5/resultados/comparacion/bootstrap_t2_tulum_caso5.json")
    args = ap.parse_args()

    ta = cargar(args.a, args.estaciones)
    tb = cargar(args.b, args.estaciones)
    key = ["hora", "horizonte_h", "tramo", "estacion", "obs", "control"]
    m = ta.merge(tb, on=key, suffixes=("_a", "_b"), validate="one_to_one")
    m["block"] = m["estacion"] + "|" + m["tramo"]
    m["diff_sq"] = (m["nudged_a"] - m["obs"]) ** 2 - (m["nudged_b"] - m["obs"]) ** 2

    n_nan = int(m["diff_sq"].isna().sum())
    m_valid = m.dropna(subset=["diff_sq"]).copy()
    block_ids = list(m_valid["block"].unique())
    diff_blocks = [m_valid.loc[m_valid["block"] == bid, "diff_sq"].to_numpy() for bid in block_ids]
    obs = float(m_valid["diff_sq"].mean())
    dist = bootstrap(diff_blocks, args.n_bootstrap, args.seed)
    ci = [float(np.quantile(dist, 0.025)), float(np.quantile(dist, 0.975))]

    res = {
        "variable": "t2",
        "horizonte_h": [1, 24],
        "estaciones": list(args.estaciones),
        "n_obs": int(len(m_valid)),
        "n_obs_excluidas_nan": n_nan,
        "n_bloques": int(len(block_ids)),
        "bloque": "estacion x tramo_6h",
        "bloques": {bid: int((m_valid["block"] == bid).sum()) for bid in block_ids},
        "n_bootstrap": args.n_bootstrap,
        "seed": args.seed,
        "ecm_a_C2": float(((m_valid["nudged_a"] - m_valid["obs"]) ** 2).mean()),
        "ecm_b_C2": float(((m_valid["nudged_b"] - m_valid["obs"]) ** 2).mean()),
        "diferencia_ecm_a_menos_b_C2": obs,
        "ic95_C2": ci,
        "nota": "IC95 por bootstrap de bloques (remuestreo con reemplazo de bloques estacion x tramo de 6 h; se excluyen pares con NaN).",
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
