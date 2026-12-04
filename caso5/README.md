# Caso 5: Valle del Tulum, 01/12/2026

**Estado (04/12/2026):** detenido antes de lanzar WRF. El parche está aplicado y el dry-run
terminó. INTA_POCITO no se recuperó (0 % en asimilación, 19,8 % en pronóstico) y el disco libre
(37 GB) está por debajo del mínimo pedido (50 GB). Se adopta el diseño de respaldo: A con las 7
estaciones con datos, B con ECOHUMUS e INTA_SANMARTIN, POCITO reportado aparte.

| Archivo | Contenido |
|---|---|
| 01_diseno.md | Objetivo, fecha, corridas, configuración 4 km, criterios y limitaciones |
| 02_estaciones.md | Altitud, distancia y selección de estaciones |
| 03_instrucciones_agente.md | Pasos para ejecutar en la PC Linux |
| 04_referencia_caso1.md | Resultados previos del Caso 1 en el Tulum |
| 05_verificaciones.md | Qué se probó, qué falló y qué falta |
| caso5_tulum.patch | Cambios de código (aplicados, sin commit) |
| dry_run_caso5.log | Log del dry-run del 04/12/2026 |
| resultados/ | Datos, cobertura y estado parcial |

## Historial

- 2026-12-03: se define el experimento del Tulum, primero sobre el Caso 1 (31/07/2026).
- 2026-12-03: pasa a ser el Caso 5, con fecha 01/12/2026. Se preparan parche e instrucciones.
- 2026-12-04: se guarda la nueva versión de `03_instrucciones_agente.md` (4 km).
- 2026-12-04: `git apply --check` y `git apply` del parche sobre `prod4km` (HEAD `459db8e`),
  sin commit. Pasan los 3 archivos del parche.
- 2026-12-04: dry-run del Caso 5 con EcoWitt del 30/11 y 01/12 y GFS 30/11 12Z disponible.
  Se genera `data/raw/obs_flat_20261201.json` (3.899 registros).
- 2026-12-04: **se detiene la ejecución** por cobertura de INTA_POCITO (0 % en asimilación)
  y por espacio libre insuficiente. No se lanzó WRF.
- 2026-12-04: verificación acotada de POCITO: reintento de descarga sin recuperación, timestamps
  confirmados en UTC y cobertura de 30 días (11 días sin datos, mediana 1,4 %). Se adopta el
  diseño de respaldo A/B y la regla de comparación con POCITO aparte.
