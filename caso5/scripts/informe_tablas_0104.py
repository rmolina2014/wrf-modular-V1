#!/usr/bin/env python3
"""Genera el informe de tablas 01-04/12/2026 a partir de los CSV del análisis."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

OUT = Path("caso5/resultados")
DATOS = OUT / "datos"
SERIES = DATOS / "series_horarias"


def md(df: pd.DataFrame, floatfmt: str = ".1f") -> str:
    df = df.fillna("—")
    try:
        return df.to_markdown(index=False, floatfmt=floatfmt)
    except Exception:
        return df.to_string(index=False)


def main() -> None:
    h = pd.read_csv(DATOS / "series_horarias_20261201_20261204.csv")
    h["hora"] = pd.to_datetime(h["hora"], utc=True)
    h3 = h[h.hora.dt.hour % 3 == 0].copy()
    res = pd.read_csv(DATOS / "resumen_estaciones_0104.csv")
    cob = pd.read_csv(DATOS / "cobertura_t0_0102_03.csv")
    gfs = pd.read_csv(DATOS / "gfs_disponibilidad.csv")

    estaciones = sorted(h.estacion.unique())

    def pivot(var: str) -> pd.DataFrame:
        p = h3.pivot_table(index="hora", columns="estacion", values=var, aggfunc="first")
        p = p.reindex(columns=estaciones)
        p.index = p.index.strftime("%d/%m %HZ")
        return p.reset_index().rename(columns={"index": "hora_utc"})

    p_temp = pivot("temp_c")
    p_viento = pivot("viento_kmh")
    p_rafaga = pivot("viento_rafaga_kmh")

    # Tabla de resumen legible
    res_tab = res[[
        "estacion", "temp_min", "temp_max", "viento_medio_max", "rafaga_max",
        "lluvia_diaria_max", "hora_rafaga_frente", "rafaga_frente",
        "caida_temp_1h", "hora_caida", "temp_antes", "temp_despues",
    ]].copy()
    res_tab.columns = [
        "Estación", "Tmin °C", "Tmax °C", "Viento medio máx km/h", "Ráfaga máx km/h",
        "Lluvia diaria máx mm", "Hora ráfaga frente", "Ráfaga frente km/h",
        "Caída T 1 h °C", "Hora caída", "T antes °C", "T después °C",
    ]

    # Cobertura: tabla por t0 y variable (temp) y un resumen por variable
    cob_temp = cob[cob.variable == "temp"].pivot_table(
        index=["t0", "ventana"], columns="estacion", values="porcentaje", aggfunc="first"
    ).reindex(columns=estaciones).reset_index()
    cob_temp.columns = ["t0", "ventana"] + estaciones

    # Cobertura de todas las variables, formato largo compacto
    cob_var = cob.pivot_table(
        index=["t0", "ventana", "estacion"], columns="variable", values="porcentaje", aggfunc="first"
    ).reset_index()
    cob_var.columns.name = None
    cob_var = cob_var[["t0", "ventana", "estacion", "temp", "humedad", "viento", "presion", "lluvia"]]
    cob_var.columns = ["t0", "ventana", "estación", "temp %", "humedad %", "viento %", "presión %", "lluvia %"]

    # GFS resumen
    gfs_res = gfs.groupby(["caso", "ciclo_fecha", "ciclo_hora"]).agg(
        archivos=("disponible", "sum"),
        total=("disponible", "count"),
        bytes=("bytes", "sum"),
    ).reset_index()
    gfs_res["GB"] = (gfs_res["bytes"] / 1e9).round(2)
    gfs_res["estado"] = gfs_res.apply(
        lambda r: "OK" if r["archivos"] == r["total"] else f"faltan {r['total'] - r['archivos']}", axis=1
    )
    gfs_res = gfs_res[["caso", "ciclo_fecha", "ciclo_hora", "archivos", "total", "GB", "estado"]]
    gfs_res.columns = ["Caso", "Fecha ciclo", "Ciclo", "Archivos OK", "Total", "GB", "Estado"]

    # Series completas de las dos estaciones solicitadas
    def serie_estacion(est: str) -> pd.DataFrame:
        x = h[h.estacion == est].sort_values("hora").copy()
        x["hora"] = x.hora.dt.strftime("%d/%m %HZ")
        x = x[["hora", "temp_c", "humedad_pct", "viento_kmh", "viento_rafaga_kmh",
               "direccion_grados", "lluvia_diaria_mm", "n_obs"]]
        x.columns = ["Hora UTC", "T °C", "HR %", "Viento km/h", "Ráfaga km/h",
                     "Dir °", "Lluvia mm", "n temp"]
        return x

    eco = serie_estacion("ECOHUMUS")
    san = serie_estacion("INTA_SANMARTIN")

    texto = f"""# Análisis EcoWitt 01/12/2026 00 UTC – 04/12/2026 00 UTC

**Generado:** 04/12/2026. **Sin WRF.** Fuente: `data/raw/ecowitt_historico_20261130.csv`,
`20261201.csv`, `20261202.csv` y `20261203.csv`.
Horas en **UTC**; hora local ART = UTC − 3.

## Cómo leer

- **Serie horaria:** promedio de las observaciones de 5 min dentro de cada hora. Ráfaga = máximo de la hora. `n temp` = observaciones válidas de temperatura en esa hora (0–12).
- **Lluvia:** `lluvia_diaria_mm` es acumulado diario de la estación y resetea a las 00 local ART (03 UTC).
- **Frente:** ventana 01/12 20 UTC a 02/12 02 UTC. Se informa la hora de la ráfaga máxima y la mayor caída de temperatura en 1 h.
- **Cobertura:** asimilación = 12 h previas a t0 (145 puntos esperados a 5 min); pronóstico = 24 h posteriores (288).
- Los CSV completos por estación están en `datos/series_horarias/<ESTACIÓN>.csv`.

## 1. Serie horaria (cada 3 h)

### Temperatura (°C)

{md(p_temp)}

### Viento medio (km/h)

{md(p_viento)}

### Ráfaga (km/h)

{md(p_rafaga)}

## 2. Resumen y pasaje del frente

{md(res_tab)}

Lectura del frente (01/12 21–22 UTC, 18–19 local):

- **ECOHUMUS:** la ráfaga salta a 40,3 km/h a las 22 UTC (16,0 km/h de viento medio) y la temperatura cae de 33,6 a 27,4 °C en una hora (−6,2 °C). El cambio de viento se ve desde 21:35 UTC y se acentúa 22:10–22:15 UTC.
- **INTA_SANMARTIN:** **no se puede medir el pasaje** porque la estación pierde datos a las 18:30 UTC del 01/12 y vuelve recién a las 11:45 UTC del 02/12; además tiene otro hueco de 13:10 a 15:30 UTC del 02/12. El último dato previo es 34,4 °C (18:30 UTC) y el primero posterior 14,6 °C (02/12 11:45 UTC): la caída de ~19,8 °C es real pero no atribuible a una hora exacta.
- El frente es coherente en la red: ULLUM_EMBALSE 62,3 km/h de ráfaga a las 22 UTC; CARACOLES, PUNTA_NEGRA y VALLE_FERTIL muestran caídas de 3,3–4,7 °C entre 23 UTC y 01 UTC.
- Después del frente hay una segunda irrupción fría con viento sur sostenido entre 02/12 05 y 12 UTC (ECOHUMUS baja a 14,3 °C y sostiene 15–16 km/h con ráfagas de 33–38 km/h).

### INTA_POCITO y el frente

POCITO tiene un hueco de 21:50 a 08:55 UTC, justo sobre el pasaje. Su ráfaga máxima de la ventana (43,9 km/h) es del 02/12 a las 09 UTC, ya en la irrupción fría posterior, no del frente del 01/12.

## 3. Series completas de las estaciones del valle

### ECOHUMUS (horaria)

{md(eco)}

### INTA_SANMARTIN (horaria)

{md(san)}

## 4. Cobertura por t0

### Temperatura (%)

{md(cob_temp)}

### Todas las variables (%)

{md(cob_var)}

Observaciones:

- **t0 = 01/12 00 UTC:** POCITO 0 % en asimilación y 19,8 % en pronóstico; SANMARTIN 82,8 % / 63,2 %.
- **t0 = 02/12 00 UTC:** POCITO mejora a 57/145 (39,3 %) en asimilación y 61,8 % en pronóstico; SANMARTIN cae a 47,6 % / 33,0 %.
- **t0 = 03/12 00 UTC:** POCITO 99,3 % en asimilación y 99,3 % en pronóstico; SANMARTIN 63,4 % / 80,6 %. Es el t0 con mejor cobertura de POCITO.
- El grupo `outdoor` de ULLUM_EMBALSE del 02/12 había fallado con un 500 transitorio en la primera descarga; se reintentó y quedó completo (288/288). El respaldo parcial está en `datos/crudos/`.

## 5. Disponibilidad GFS

{gfs_res.to_markdown(index=False) if hasattr(gfs_res, 'to_markdown') else gfs_res.to_string(index=False)}

Los tres ciclos necesarios están completos en AWS. Cada caso requiere ~6,9 GB (13 archivos, f000–f036 cada 3 h).
"""

    destino = OUT / "analisis_0104.md"
    destino.write_text(texto, encoding="utf-8")
    print("guardado:", destino)


if __name__ == "__main__":
    main()
