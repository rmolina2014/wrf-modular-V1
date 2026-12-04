# Resultados

**Estado:** parcial. El Caso 5 se detuvo antes de WRF por cobertura insuficiente de
INTA_POCITO y por espacio libre menor a 50 GB.

## Contenido

| Ruta | Contenido |
|---|---|
| `datos/ecowitt_historico_20261130.csv` | Crudo EcoWitt del 30/11/2026 |
| `datos/ecowitt_historico_20261201.csv` | Crudo EcoWitt del 01/12/2026 |
| `datos/ecowitt_historico_20261201_ventana.csv` | Fusión 30/11 + 01/12 en UTC (fuente del caso) |
| `datos/obs_flat_20261201.json` | Observaciones planas usadas por el pipeline (3.899 registros) |
| `datos/cobertura_estaciones.csv` | Cobertura por estación, variable y ventana |
| `datos/pocito_cobertura_30d.csv` | Cobertura diaria de INTA_POCITO en los últimos 30 días |
| `datos/pocito_verificacion_resumen.json` | Reintento de descarga y resumen de POCITO |
| `datos/pocito_reintento_20261130.json` | Crudo del reintento del 30/11 |
| `datos/pocito_reintento_20261201.json` | Crudo del reintento del 01/12 |
| `datos/ecowitt_historico_20261202.csv` | Crudo EcoWitt del 02/12/2026 |
| `datos/ecowitt_historico_20261203.csv` | Crudo EcoWitt del 03/12/2026 |
| `datos/series_horarias_20261201_20261204.csv` | Serie horaria 01–04/12 (todas las estaciones) |
| `datos/series_horarias/<EST>.csv` | Serie horaria completa por estación |
| `datos/series_3h_todas_20261201_20261204.csv` | Serie cada 3 h para lectura rápida |
| `datos/resumen_estaciones_0104.csv` | Resumen y métricas del frente por estación |
| `datos/cobertura_t0_0102_03.csv` | Cobertura para t0 = 01/12, 02/12 y 03/12 |
| `datos/gfs_disponibilidad.csv` | Disponibilidad y tamaño de los ciclos GFS |
| `analisis_0104.md` | Informe de series, frente, cobertura y GFS |
| `logs/dry_run_caso5.log` | Log del dry-run |
| `logs/verifica_pocito.log` | Log de la verificación de POCITO |
| `informe_final.md` | Informe parcial y bloqueos |
| `A/`, `B/`, `comparacion/` | Pendientes: no hay corridas |

Los `wrfout` no se copian; cuando existan quedarán en
`outputs/runs/2026-12-01_0000z/caso5_tormenta__prod4km/{control,nudged}` y
`outputs/runs/2026-12-01_0000z/caso5_tormenta__prod4km_tulum/nudged`.
