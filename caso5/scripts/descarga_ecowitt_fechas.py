#!/usr/bin/env python3
"""Descarga EcoWitt de los días que falten para el análisis 01-04/12/2026.

No sobrescribe CSV/JSON existentes. No imprime credenciales.
"""
from pathlib import Path

from src.ingesta.ecowitt_client import EcowittIngestor

FECHAS = ["2026-12-02", "2026-12-03"]
RAW = Path("data/raw")

ing = EcowittIngestor()
for fecha in FECHAS:
    tag = fecha.replace("-", "")
    csv_path = RAW / f"ecowitt_historico_{tag}.csv"
    json_path = RAW / f"ecowitt_historico_{tag}.json"
    if csv_path.exists() and json_path.exists():
        print(f"{fecha}: ya existe, se omite")
        continue
    print(f"{fecha}: descargando...")
    resp = ing.descargar_historico(fecha, output_dir=str(RAW))
    n = sum(1 for v in resp.values() if v)
    print(f"{fecha}: {n} estaciones con respuesta")
