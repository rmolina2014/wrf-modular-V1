#!/usr/bin/env python3
"""Genera los OBS_DOMAIN101 de A y B para el Caso 5 (t0 = 2026-12-02 00 UTC).

- Fuente: data/raw/obs_flat_20261202.json (obs_flat del pipeline).
- Ventana de asimilacion: 2026-12-01 12:00 UTC a 2026-12-02 00:00 UTC.
- A: todas las estaciones con datos (incluye INTA_POCITO).
- B: ECOHUMUS, INTA_POCITO e INTA_SANMARTIN.
- Verifica que B sea un subconjunto exacto (bloque por bloque) de A.

Uso (desde la raiz del repo):
    python caso5/scripts/genera_obs_caso5.py
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.asimilacion.obsnud_writer import ObsNudWriter

ROOT = Path(__file__).resolve().parents[2]
ESTACIONES_A = [
    "CARACOLES",
    "CUESTA_Viento",
    "ECOHUMUS",
    "INTA_POCITO",
    "INTA_SANMARTIN",
    "PUNTA_NEGRA",
    "ULLUM_EMBALSE",
    "VALLE_FERTIL",
]
ESTACIONES_B = ["ECOHUMUS", "INTA_POCITO", "INTA_SANMARTIN"]
INICIO = pd.Timestamp("2026-12-01 12:00:00")
FIN = pd.Timestamp("2026-12-02 00:00:00")
T0 = datetime(2026, 12, 2, 0, 0, 0)


def cargar_obs(ruta: Path) -> pd.DataFrame:
    df = pd.DataFrame(json.loads(ruta.read_text(encoding="utf-8")))
    df["timestamp"] = pd.to_datetime(df["fecha"] + " " + df["hora"])
    return df[(df["timestamp"] >= INICIO) & (df["timestamp"] < FIN)].copy()


def escribir(df: pd.DataFrame, destino: Path) -> int:
    destino.parent.mkdir(parents=True, exist_ok=True)
    writer = ObsNudWriter(config_estaciones_path=str(ROOT / "config/estaciones.json"))
    writer.generar_desde_dataframe(
        df,
        output_path=str(destino),
        usar_roles=False,
        t_max=T0,
    )
    return sum(1 for line in destino.read_text().splitlines() if line.startswith("  FM-12 SYNOP"))


def bloques(ruta: Path) -> list[tuple[str, str]]:
    """Devuelve (timestamp, estacion) de cada bloque de 5 lineas del OBS_DOMAIN101."""
    lineas = ruta.read_text().splitlines()
    salida = []
    for i in range(0, len(lineas), 5):
        ts = lineas[i].strip()
        est = lineas[i + 2].split()[0]
        salida.append((ts, est))
    return salida


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--obs", type=Path, default=ROOT / "data/raw/obs_flat_20261202.json")
    ap.add_argument("--salida", type=Path, default=ROOT / "caso5/resultados")
    args = ap.parse_args()

    df = cargar_obs(args.obs)
    faltan = sorted(set(ESTACIONES_A) - set(df["estacion"]))
    if faltan:
        raise SystemExit(f"Faltan estaciones en la ventana: {faltan}")

    df_a = df[df["estacion"].isin(ESTACIONES_A)]
    df_b = df[df["estacion"].isin(ESTACIONES_B)]

    ruta_a = args.salida / "A" / "input" / "OBS_DOMAIN101"
    ruta_b = args.salida / "B" / "input" / "OBS_DOMAIN101"
    n_a = escribir(df_a, ruta_a)
    n_b = escribir(df_b, ruta_b)

    bl_a = bloques(ruta_a)
    bl_b = bloques(ruta_b)
    set_a = set(bl_a)
    set_b = set(bl_b)
    if not set_b.issubset(set_a):
        sobran = sorted(set_b - set_a)
        raise SystemExit(f"B no es subconjunto exacto de A: {sobran[:5]}")
    if len(set_a) != len(bl_a) or len(set_b) != len(bl_b):
        raise SystemExit("Hay bloques duplicados en los OBS_DOMAIN101 generados.")

    resumen = []
    for est in ESTACIONES_A:
        x = df_a[df_a["estacion"] == est]
        resumen.append(
            {
                "estacion": est,
                "en_A": est in ESTACIONES_A,
                "en_B": est in ESTACIONES_B,
                "registros": len(x),
                "temp": int(x["temp"].notna().sum()),
                "humedad": int(x["humedad"].notna().sum()),
                "viento": int(x["viento"].notna().sum()),
                "presion": int(
                    (
                        x.get("presion_absoluta", pd.Series(index=x.index, dtype=float))
                        .fillna(x.get("presion_relativa", pd.Series(index=x.index, dtype=float)))
                        .notna()
                    ).sum()
                ),
                "primer_ts": str(x["timestamp"].min()),
                "ultimo_ts": str(x["timestamp"].max()),
            }
        )

    destino_resumen = args.salida / "datos" / "obs_domain101_caso5.csv"
    destino_resumen.parent.mkdir(parents=True, exist_ok=True)
    with destino_resumen.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(resumen[0]))
        w.writeheader()
        w.writerows(resumen)

    meta = {
        "fuente": str(args.obs.relative_to(ROOT)),
        "ventana": [str(INICIO), str(FIN)],
        "t_max": str(T0),
        "A": {
            "estaciones": ESTACIONES_A,
            "bloques": n_a,
            "archivo": str(ruta_a),
        },
        "B": {
            "estaciones": ESTACIONES_B,
            "bloques": n_b,
            "archivo": str(ruta_b),
        },
        "B_subconjunto_exacto_de_A": True,
    }
    (args.salida / "datos" / "obs_domain101_caso5.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"A: {n_a} bloques -> {ruta_a}")
    print(f"B: {n_b} bloques -> {ruta_b}")
    print("B es subconjunto exacto de A.")
    print(pd.DataFrame(resumen).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
