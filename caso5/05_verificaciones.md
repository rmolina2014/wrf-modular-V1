# Verificaciones (actualizado 17/12/2026, WRF ejecutado)

## Estado del caso

- **Ejecutado y completado** el 17/12/2026. Ver `resultados/informe_final.md`.
- **t0 = 2026-12-02 00:00 UTC**, arranque 2026-12-01 12:00 UTC, fin 2026-12-03 00:00 UTC,
  `run_hours = 36`, asimilación de 12 h y evaluación +1 a +24 h.
- Evento: frente de viento sur del **01/12 21:35–22:15 UTC**, sin lluvia en las estaciones
  del valle. Queda dentro de la ventana de asimilación.
- `config/casos_oficiales.json`: `caso5_frente`, fecha 2026-12-02, evento `frente_viento_sur`,
  `resultados_dir = outputs/runs/2026-12-02_0000z/caso5_frente`.
- Rama `prod4km`, HEAD `5f6490f`, sin `git add -A`, `git clean`, `git stash` ni `git checkout .`.

## Probado

- `git apply --check` y `git apply caso5/caso5_tulum.patch` → exit 0 (04/12, HEAD `459db8e`).
- `python -m src.casos.run_casos --solo 5 --dry-run` → exit 0 con t0 = 01/12.
  EcoWitt 30/11 y 01/12 descargados; GFS 30/11 12Z disponible. Resultado:
  `obs dia=1963 ventana=988 estaciones=7`.
- EcoWitt 02/12 y 03/12 descargados y analizados (01–04/12). Informe:
  `resultados/analisis_0104.md`; series horarias en `resultados/datos/series_horarias/`;
  cobertura por t0 en `resultados/datos/cobertura_t0_0102_03.csv`.
- **Frente confirmado:** 01/12 21:35–22:15 UTC. ECOHUMUS −6,2 °C en 1 h (33,6 → 27,4 °C),
  viento medio 16,0 km/h y ráfaga 40,3 km/h; ULLUM_EMBALSE 62,3 km/h. Sin lluvia en las
  estaciones del valle; la lluvia del 02/12 se concentró en VALLE_FERTIL (23,9 mm).
- `data/raw/ecowitt_historico_20261202_ventana.csv` (fusión 01/12 + 02/12) y
  `data/raw/obs_flat_20261202.json` generados con `run_casos`:
  **4.027 registros, 8 estaciones**. Copias en `resultados/datos/`.
- **`OBS_DOMAIN101` de A y B generados** con `caso5/scripts/genera_obs_caso5.py`:
  - A: 1.031 bloques (8 estaciones), ventana 01/12 12:00 a 02/12 00:00 UTC.
  - B: 316 bloques (ECOHUMUS, INTA_POCITO, INTA_SANMARTIN).
  - Verificación bloque por bloque: **B es subconjunto exacto de A**, sin duplicados.
  - Conteos en `resultados/datos/obs_domain101_caso5.csv` y `.json`.
- `scripts/analisis/compara_tulum.py` compila y se probó contra un `errores_largo.csv`
  existente con `--dir-a`/`--dir-b`. La tabla de RMSE sale bien. La hora de caída de 5 °C
  detecta la observada (21:00 → 22:00 UTC, −6,2 °C) y deja `None` cuando no hay `wrfout`.

### Scripts del Caso 5 (creados y probados el 07/12)

Todos en `caso5/scripts/` con nombres nuevos; compilan (`py_compile`/`bash -n`):

| Script | Qué hace |
|---|---|
| `genera_obs_caso5.py` | Genera los `OBS_DOMAIN101` de A (8 estaciones) y B (3 del Tulum); verifica B ⊂ A |
| `render_namelists_caso5.py` | Renderiza `namelist.wps` y `namelist_control/nudged.input` de A y el nudged de B |
| `check_namelists_caso5.py` | Verifica fechas, física 4 km y, en nudged, `fdda_end=720` y `auxinput11_end_h=12` |
| `run_wps_caso5.sh` | geogrid + ungrib + metgrid del caso, con marcadores de éxito y manifiesto |
| `orchestrate_caso5.py` | Preflight, `real.exe`, C, A, B secuenciales, manifiestos, validación y `compara_tulum` |
| `manifest_caso5.py` | Escribe `<arm>_manifest.json` de C, A y B (`auxinput11_end_h=12` en nudged) |
| `verifica_protocolo_temporal_caso5.py` | T1–T9 adaptado para control/nudged A/B (ignora `&fdda`, `auxinput11_*` y `history_outname` en T4) |

Pruebas realizadas (sin ejecutar WRF):

- **Renderizado real** en `caso5_frente__prod4km` (A) y `caso5_frente__prod4km_tulum` (B):
  `run_hours=36`, arranque 2026-12-01 12 UTC, fin 2026-12-03 00 UTC,
  `num_metgrid_levels=34`, `frames_per_outfile=1`, `auxinput11_end_h=12` y
  `fdda_end=720` en nudged. A y B solo difieren en `history_outname`.
- **`check_namelists_caso5.py` → OK** (control, nudged A y nudged B; WPS con las fechas
  correctas). Informe: `.../caso5_frente__prod4km/informes/namelist_check_caso5.json`.
- **Protocolo temporal T1–T8 → OK** para A y B con los namelists y `OBS_DOMAIN101` reales;
  T9 falla solo porque todavía no hay `wrfout` (esperado antes de correr WRF).
- **`manifest_caso5.py`** probado sobre una estructura ficticia: control sin nudging, nudged
  con `auxinput11_end_h=12` y hash del `OBS_DOMAIN101`.
- **`run_wps_caso5.sh`** corta antes de tocar nada si falta el GFS: hoy falla con
  `no existe GFS_DIR=.../gfs_data/2026-12-01_12`.
- **`orchestrate_caso5.py --paso real`** pasa rama, binarios y procesos, y se detiene en el
  control de disco (36,8 GB; 37 GB con `df -h`; mínimo 50 GB). Estado del bloqueo:
  `.../informes/preflight_bloqueo_disco_20261207.json`.
- Entorno: WPS_GEOG en `/home/pgich/wrf-operativo/datos/WPS_GEOG`; WPS en
  `/home/pgich/Build_WRF/WPS`. `orchestrate_caso5.py` usa el mismo par binario que el Caso 4
  (`/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/main/{wrf,real}.exe`), con los hashes
  esperados `9128346…643b3` y `c7176b8…511f7b`; el preflight los exige y aborta si cambian.
- No había procesos `wrf.exe`, `real.exe`, `geogrid.exe`, `ungrib.exe` ni `metgrid.exe`
  activos al verificar.

## Cobertura para t0 = 02/12 (temperatura, asimilación / pronóstico)

| Estación | Asimilación (145) | Pronóstico (288) |
|---|---:|---:|
| ECOHUMUS | 99,3 % | 100 % |
| INTA_POCITO | 39,3 % | 61,8 % |
| INTA_SANMARTIN | 47,6 % | 33,0 % |
| PUNTA_NEGRA | 95,9 % | 90,6 % |
| ULLUM_EMBALSE | 99,3 % | 100 % |
| CARACOLES | 99,3 % | 100 % |
| VALLE_FERTIL | 99,3 % | 100 % |
| CUESTA_Viento | 99,3 % | 100 % |

POCITO y SANMARTIN quedan por debajo del 70 %; el usuario autorizó asimilarlas. B depende
solo de ECOHUMUS después de las 21:50 UTC (POCITO termina 21:50, SANMARTIN 21:40).

## Tamaño de un caso `prod4km` y espacio

Medido sobre casos 1 a 4 completos (`du -sh`):

| Componente | Tamaño típico |
|---|---:|
| WPS | ~0,22 GB |
| `real` | ~0,07 GB |
| `control` | ~1,25–1,35 GB |
| `nudged` | ~1,25–1,35 GB |
| **Total por caso (control + nudged)** | **~2,6–2,8 GB** |

Estimación del Caso 5:

| Ítem | GB |
|---|---:|
| C + A en `caso5_frente__prod4km` | ~2,8 |
| B en `caso5_frente__prod4km_tulum` (WPS + real + nudged; comparte C) | ~1,6 |
| GFS 01/12 12Z (13 archivos) | ~6,9 |
| **Subtotal** | **~11,3** |
| **Con 30 % de margen** | **~14,7** |

El disco tiene **36,8 GB libres** (37 GB con `df -h`) al 07/12 (491 GB totales, ~92 % usados). Alcanza para la
estimación con margen, pero queda por debajo del mínimo operativo pedido de **50 GB**.
Faltan al menos **13,2 GB** para cumplir ese mínimo. Ya se descargaron además los ciclos
30/11 12Z y 02/12 12Z (~13,8 GB), que no son necesarios para t0 = 02/12.

## Resolución de bloqueos y verificación final (16–17/12)

1. **Espacio libre:** al lanzar hay 492,8 GB libres (> 50 GB). Ya no bloquea.
2. **GFS 2026-12-01 12Z:** descargado (f000–f036, 13 archivos) y usado por WPS. Ya no bloquea.
3. **WPS:** `geo_em.d01.nc` + 13 `met_em` generados con marcadores de éxito; se crearon los
   symlinks de `GEOGRID.TBL`/`METGRID.TBL` dentro de `wps/`, que faltaban en el primer intento.
4. **`real.exe` / C / A / B:** completados con `exit_status=0`, `SUCCESS COMPLETE WRF` y
   37 `wrfout` por brazo. Duraciones: 6 s, 3 h 16 m 56 s, 3 h 16 m 15 s y 3 h 15 m 01 s.
5. **Lectura de observaciones:** en A y B el último `CALL IN4DOB` está en `XTIME=720`,
   con 2.881 llamadas (`NSTA=71` en A; `NSTA=12` en B). Cubre toda la ventana de 12 h.
6. **Validación y protocolo:** `validacion_A/B` y protocolo T1–T9 dan `returncode=0`;
   `compara_tulum.py` da `returncode=0`. Resultados en `resultados/informe_final.md`.

## Limitaciones vigentes

- **Cobertura parcial de POCITO y SANMARTIN (autorizada).** POCITO 39,3 % en asimilación y
  61,8 % en pronóstico; SANMARTIN 47,6 / 33,0 %. B queda sostenida solo por ECOHUMUS después
  de las 21:50 UTC.
- **El frente ocurre antes de t0.** El pronóstico +1 a +24 h es post-frontal; la hora de
  caída de 5 °C se mide en la asimilación leyendo los `wrfout`.
- Un solo evento y pocas estaciones; resultado descriptivo.
