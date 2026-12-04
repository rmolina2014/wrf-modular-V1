#!/usr/bin/env python3
"""Verificación acotada de INTA_POCITO (sin WRF).

- Reintenta una vez la descarga de los días 2026-11-30 y 2026-12-01.
- Guarda el crudo del reintento en caso5/resultados/datos/.
- Consulta la cobertura diaria de los últimos 30 días (grupo outdoor).
- Escribe caso5/resultados/datos/pocito_cobertura_30d.csv y un resumen JSON.

No imprime credenciales ni el contenido de .env.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from src.ingesta.ecowitt_client import EcowittIngestor, _grupal

EST = "INTA_POCITO"
OUT = Path("caso5/resultados/datos")
OUT.mkdir(parents=True, exist_ok=True)


def utc_local(ts: str) -> tuple[str, str]:
    dt = datetime.fromtimestamp(int(ts), timezone.utc)
    local = dt.astimezone(timezone(timedelta(hours=-3)))
    return dt.strftime("%Y-%m-%d %H:%M:%S"), local.strftime("%Y-%m-%d %H:%M:%S")


def listas(data: dict) -> tuple[dict, dict]:
    d = data.get("data", {}) if isinstance(data, dict) else {}
    if isinstance(d, list):
        d = d[0] if d and isinstance(d[0], dict) else {}
    if not isinstance(d, dict):
        d = {}
    temp = d.get("outdoor", {}).get("temperature", {}).get("list", {}) or {}
    hum = d.get("outdoor", {}).get("humidity", {}).get("list", {}) or {}
    if not isinstance(temp, dict):
        temp = {}
    if not isinstance(hum, dict):
        hum = {}
    return temp, hum


def main() -> None:
    ing = EcowittIngestor()
    mac = ing._claves_para(EST)  # noqa: SLF001 (solo para validar que hay claves)
    ak, sk = mac
    if not ak or not sk:
        raise SystemExit("Sin credenciales para INTA_POCITO (no se imprime .env)")

    from src.ingesta.ecowitt_client import cargar_catalogo_estaciones

    cat = cargar_catalogo_estaciones()
    mac_addr = cat[EST]["mac"]

    # a) Reintento único de los dos días del caso.
    reintento = {}
    for fecha in ("2026-11-30", "2026-12-01"):
        data = ing.obtener_historico_estacion(mac_addr, EST, fecha)
        temp, hum = listas(data or {})
        validos_t = [k for k, v in temp.items() if v not in (None, "-", "", "N/A")]
        validos_h = [k for k, v in hum.items() if v not in (None, "-", "", "N/A")]
        detalle = {
            "fecha_consulta_local": fecha,
            "temp_total": len(temp),
            "temp_validos": len(validos_t),
            "hum_total": len(hum),
            "hum_validos": len(validos_h),
            "primer_registro": None,
            "ultimo_registro": None,
            "crudo": data,
        }
        if temp:
            kmin, kmax = min(temp, key=int), max(temp, key=int)
            detalle["primer_registro"] = {"unix": kmin, "utc": utc_local(kmin)[0], "local": utc_local(kmin)[1]}
            detalle["ultimo_registro"] = {"unix": kmax, "utc": utc_local(kmax)[0], "local": utc_local(kmax)[1]}
        reintento[fecha] = detalle
        (OUT / f"pocito_reintento_{fecha.replace('-', '')}.json").write_text(
            json.dumps(detalle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"reintento {fecha}: temp {len(validos_t)}/{len(temp)} | hum {len(validos_h)}/{len(hum)}")

    # c) Cobertura diaria de los últimos 30 días (incluye hoy).
    hoy = datetime.now(timezone.utc).date()
    dias = [hoy - timedelta(days=i) for i in range(29, -1, -1)]
    filas = []
    for dia in dias:
        fecha = dia.isoformat()
        data = _grupal(mac_addr, ak, sk, fecha, "outdoor")
        temp, hum = listas(data or {})
        vt = [k for k, v in temp.items() if v not in (None, "-", "", "N/A")]
        vh = [k for k, v in hum.items() if v not in (None, "-", "", "N/A")]
        fila = {
            "fecha_local": fecha,
            "temp_total": len(temp),
            "temp_validos": len(vt),
            "temp_pct_288": round(100 * len(vt) / 288, 1),
            "hum_validos": len(vh),
            "primer_utc": "",
            "ultimo_utc": "",
            "primer_local": "",
            "ultimo_local": "",
        }
        if temp:
            kmin, kmax = min(temp, key=int), max(temp, key=int)
            fila["primer_utc"], fila["primer_local"] = utc_local(kmin)
            fila["ultimo_utc"], fila["ultimo_local"] = utc_local(kmax)
        filas.append(fila)
        print(f"{fecha}: {len(vt):3d}/288 ({fila['temp_pct_288']:5.1f} %)")

    csv_path = OUT / "pocito_cobertura_30d.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    resumen = {
        "estacion": EST,
        "mac": mac_addr,
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "rango": {"desde": dias[0].isoformat(), "hasta": dias[-1].isoformat(), "dias": len(dias)},
        "reintento": {k: {kk: vv for kk, vv in v.items() if kk != "crudo"} for k, v in reintento.items()},
        "dias_sin_datos": [f["fecha_local"] for f in filas if f["temp_validos"] == 0],
        "dias_bajo_70pct": [f["fecha_local"] for f in filas if f["temp_pct_288"] < 70],
        "csv": str(csv_path),
    }
    (OUT / "pocito_verificacion_resumen.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("guardado:", csv_path)


if __name__ == "__main__":
    main()
