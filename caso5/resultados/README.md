# Resultados

**Estado: COMPLETADO, CON HALLAZGO ABIERTO (actualizado 18/12/2026).** Se ejecutaron WPS,
`real.exe`, control C, nudged A y nudged B; pasaron validación +1 a +24 h, protocolo temporal
y `compara_tulum.py`. `t0 = 2026-12-02 00 UTC`. Informe completo: `informe_final.md`
(sección 9: experimento de sensibilidad, respaldo de wrfout y contraste con imágenes).

## Contenido

| Ruta | Contenido |
|---|---|
| `datos/ecowitt_historico_20261130.csv` | Crudo EcoWitt del 30/11/2026 |
| `datos/ecowitt_historico_20261201.csv` | Crudo EcoWitt del 01/12/2026 |
| `datos/ecowitt_historico_20261201_ventana.csv` | Fusión 30/11 + 01/12 (t0 = 01/12, descartado) |
| `datos/obs_flat_20261201.json` | obs_flat de t0 = 01/12 (3.899 registros, descartado) |
| `datos/ecowitt_historico_20261202_ventana.csv` | Fusión 01/12 + 02/12 en UTC (fuente del caso) |
| `datos/obs_flat_20261202.json` | obs_flat de t0 = 02/12 (4.027 registros, 8 estaciones) |
| `datos/obs_domain101_caso5.csv` | Bloques y cobertura de A y B en la asimilación |
| `datos/obs_domain101_caso5.json` | Metadatos de los `OBS_DOMAIN101` generados |
| `datos/cobertura_estaciones.csv` | Cobertura por estación, variable y ventana |
| `datos/cobertura_t0_0102_03.csv` | Cobertura para t0 = 01/12, 02/12 y 03/12 |
| `datos/gfs_disponibilidad.csv` | Disponibilidad y tamaño de los ciclos GFS |
| `datos/pocito_cobertura_30d.csv` | Cobertura diaria de INTA_POCITO en 30 días |
| `datos/pocito_verificacion_resumen.json` | Reintento de descarga y resumen de POCITO |
| `datos/pocito_reintento_20261130.json` | Crudo del reintento del 30/11 |
| `datos/pocito_reintento_20261201.json` | Crudo del reintento del 01/12 |
| `datos/ecowitt_historico_20261203.csv` | Crudo EcoWitt del 03/12/2026 |
| `datos/series_horarias_20261201_20261204.csv` | Serie horaria 01–04/12 (todas las estaciones) |
| `datos/series_horarias/<EST>.csv` | Serie horaria completa por estación |
| `datos/series_3h_todas_20261201_20261204.csv` | Serie cada 3 h para lectura rápida |
| `datos/resumen_estaciones_0104.csv` | Resumen y métricas del frente por estación |
| `A/input/OBS_DOMAIN101` | Observaciones asimiladas por A (1.031 bloques, 8 estaciones) |
| `B/input/OBS_DOMAIN101` | Observaciones asimiladas por B (316 bloques, 3 estaciones; B ⊂ A) |
| `A/`, `B/` | Evidencia de cada corrida: errores, namelists, preflight y manifiestos detallados |
| `manifiesto.json` | Ruta, tamaño y sha256 de los 111 `wrfout`, CSV EcoWitt, `obs_flat` y `OBS_DOMAIN101` |
| `analisis_0104.md` | Informe de series, frente, cobertura y GFS |
| `logs/` | Logs del dry-run y de la verificación de POCITO (claves de EcoWitt enmascaradas) |
| `comparacion/comparacion_caso5.txt` | RMSE C/A/B, mejoras y hora de caída de 5 °C |
| `comparacion/serie_t2_ecohumus_caso5.csv` | Serie hora a hora de T2 en ECOHUMUS (punto de grilla más cercano) |
| `comparacion/caida_5c_ecohumus_caso5.json` | Caída de 5 °C (5 min y horaria), IN4DOB y estaciones por hora |
| `comparacion/in4dob_por_hora_caso5.csv` | Llamadas `IN4DOB` y `NSTA` por hora en A y B |
| `comparacion/obs_por_estacion_hora_caso5.csv` | Bloques de 5 min por estación y hora en A y B |
| `comparacion/mapa_diff_20261201_{19,20,21,22,23}Z.png` | Mapas A−C y B−C de T2 y viento a 10 m |
| `comparacion/bootstrap_t2_tulum_caso5.json` | Bootstrap por bloques de 6 h y estación sobre T2 +1–24 h (A vs B) |
| `comparacion/diagnostico_7f_18a21.csv` | Diagnóstico de solo lectura de wrfout C/A/B, 18–21 UTC del 01/12 |
| `informe_final.md` | Informe final del caso ejecutado, con la revisión de la caída de 5 °C, secciones 7f y 8 |

Los `wrfout` no se copian; quedan en:

- `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/control/`
- `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/nudged/`
- `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum/nudged/`

Manifiestos, logs de validación y protocolo temporal quedan en `informes/` dentro de esos
directorios de corrida.
