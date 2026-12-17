# Caso 5: Valle del Tulum, t0 = 02/12/2026 00 UTC

**Estado (17/12/2026): COMPLETADO.** Se descargó el GFS 2026-12-01 12Z, se corrió WPS y se
ejecutaron `real.exe`, control C, nudged A (8 estaciones) y nudged B (3 del Tulum) de forma
secuencial. Pasaron la validación +1 a +24 h, el protocolo temporal T1–T9 y
`compara_tulum.py`. El t0 es **2026-12-02 00 UTC**; POCITO e INTA_SANMARTIN se asimilaron con
cobertura parcial autorizada. Informe final en `resultados/informe_final.md`.

| Archivo | Contenido |
|---|---|
| 01_diseno.md | Objetivo, evento de frente, corridas C/A/B, configuración 4 km, criterios y limitaciones |
| 02_estaciones.md | Altitud, distancia, cobertura y selección de estaciones |
| 03_instrucciones_agente.md | Instrucciones originales + actualización al t0 = 02/12 |
| 04_referencia_caso1.md | Resultados previos del Caso 1 en el Tulum |
| 05_verificaciones.md | Qué se probó, qué falló y qué falta |
| caso5_tulum.patch | Cambios de código del Caso 5 (aplicados, sin commit) |
| dry_run_caso5.log | Log del dry-run del 04/12/2026 (t0 = 01/12) |
| scripts/ | Generación de `OBS_DOMAIN101`, render/chequeo de namelists, WPS, orquestación, manifiestos y protocolo temporal (compilados; sin ejecutar WRF) |
| resultados/ | Datos, cobertura, `OBS_DOMAIN101`, análisis y estado parcial |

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
  confirmados en UTC y cobertura de 30 días (11 días sin datos, mediana 1,4 %).
- 2026-12-04: se analiza 01–04/12 y se confirma el frente del 01/12 21:35–22:15 UTC. Se elige
  **t0 = 02/12 00 UTC**; POCITO (39,3 %) y SANMARTIN (47,6 %) se asimilan con autorización
  explícita del usuario.
- 2026-12-04: se actualiza `config/casos_oficiales.json` a `caso5_frente`, fecha 2026-12-02,
  evento `frente_viento_sur`. Se genera `data/raw/obs_flat_20261202.json` (4.027 registros,
  8 estaciones) y los `OBS_DOMAIN101` de A (1.031 bloques) y B (316 bloques).
- 2026-12-04: `compara_tulum.py` acepta `--dir-a`/`--dir-b` y agrega la hora de caída de 5 °C
  en ECOHUMUS para Control, A y B frente a la observada. Se preparan los scripts de la
  secuencia con nombres nuevos. Sigue sin lanzarse WRF.
- 2026-12-07: se crean y compilan los scripts que faltaban: `render_namelists_caso5.py`,
  `check_namelists_caso5.py`, `run_wps_caso5.sh`, `orchestrate_caso5.py`,
  `manifest_caso5.py` y `verifica_protocolo_temporal_caso5.py`. Se renderizan los namelists
  de A y B en sus directorios reales y `check_namelists_caso5.py` da **OK**. El protocolo
  temporal T1–T8 da OK con los insumos reales; T9 queda pendiente de los `wrfout`. El
  preflight de `orchestrate_caso5.py` se detiene en el disco (36,8 GB; 37 GB con `df -h`; mínimo 50 GB) y
  `run_wps_caso5.sh` en la falta del GFS 2026-12-01 12Z. No se lanzó WRF.
- 2026-12-16: con 492,8 GB libres se descarga el GFS 2026-12-01 12Z (13 archivos). WPS
  completa con éxito tras crear los symlinks de `GEOGRID.TBL`/`METGRID.TBL` dentro del
  directorio WPS del caso. Se lanza `orchestrate_caso5.py --paso todo`.
- 2026-12-17: la orquestación termina **completada**: C, A y B con 37 `wrfout` cada uno,
  lectura de observaciones hasta `XTIME=720`, validación +1..+24 h, protocolo T1–T9 y
  comparación OK. Se completa `resultados/informe_final.md`.
