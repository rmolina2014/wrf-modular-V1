# REPETICIÓN BINARIO — caso1_zonda__prod4km_rebin

- Rama: `prod4km` (sin tocar `main`).
- Referencia: `/home/pgich/wrf-modular-V1/outputs/runs/2026-07-31_0000z/caso1_zonda__prod4km`.
- Repetición: `/home/pgich/wrf-modular-V1/outputs/runs/2026-07-31_0000z/caso1_zonda__prod4km_rebin`.
- Objetivo: equivalencia original → nuevo binario (REF corrido con el binario original, rebin con PHASE4_ETAPA3).
- Configuración congelada: mismos namelists salvo `history_outname`, mismos `met_em` y `OBS_DOMAIN101`, sin regenerar datos de asimilación.

## Binarios y hashes

| elemento | valor |
|---|---|
| wrf.exe | `91283460023d25d751ad7c6fc479624e126be0cc3308b23a284b2298084643b3` (esperado y obtenido: coinciden) |
| real.exe | `c7176b8843c052438a8fe1a0db64b5bfb43099320c716576bf4ed6f303511f7b` (esperado y obtenido: coinciden) |
| origen | `/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/main/` |
| tablas | `/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/test/em_real/` (enlaces, no copias modificadas) |
| OBS_DOMAIN101 | `4111e3ebc7bbfc53a0849bce922002f1e37d7e7bd6e455980ee7f5e74d2f3386` (Igual a REF) |
| namelist control (rebin) | `a55057edcffcdb53272a4025bdc858bf30c26047f6f21a40e966f8a6c682c1a2` |
| namelist nudged (rebin) | `25c39d8a42dea857cbc5a97e626a01dfcd09ce21d0f28703d117826a42db8bab` |

## Invocación y MPI

| brazo | comando | MPI | tiles | OMP |
|---|---|---:|---|---:|
| real | `./real.exe` | 1 | n/a | 1 |
| control | `./wrf.exe` | 1 | 1x1 | 1 |
| nudged | `./wrf.exe` | 1 | 1x1 | 1 |

El número de tareas y el layout 1×1 son los mismos que REF (`Ntasks in X = 1, ntasks in Y = 1`, `./wrf.exe` directo, sin `mpirun`).

## Tiempos de etapas

| etapa | elapsed (s) | user (s) | system (s) | RSS máx (kB) | s/paso | pasos | REF elapsed (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| real.exe | 6.01 | 5.41 | 0.40 | 902092 | n/d | n/d | n/d |
| WRF control | 10753.13 | 10428.26 | 323.30 | 1381096 | 1.2206 | 8640 | 11965.22 |
| WRF nudged | 11876.82 | 11509.72 | 366.02 | 1421416 | 1.3508 | 8640 | 11643.34 |

Los tiempos son informativos; el criterio de aceptación es la salida numérica y los marcadores de terminación, no la duración.

## Control de ejecución

- `real.exe`: estado `OK`, marcador `real_em: SUCCESS COMPLETE REAL_EM INIT` presente.
- WRF: `SUCCESS COMPLETE WRF` en ambos brazos; `37` wrfouts en control y `37` en nudged (37 = 36 h + inicial).
- Monitores: control `completado`, nudged `completado`; 8640 pasos esperados y registrados.
- Validación +1..+24 h: returncode `0` (`validacion_stdout.log`).
- Protocolo temporal adaptado: returncode `0`; original `1` (fallo conocido en T4).
- Nudging: última `CALL IN4DOB` en XTIME `720.0`, sin lecturas de observaciones posteriores: `True`.

## Comparación `wrfinput` / `wrfbdy` contra REF

```
cmp=DIFIERE (anotado, no bloqueante)
cmp=IGUAL
```

(Si difieren, se anota; no es motivo de parada ni se corrigió configuración.)

## Diferencias numéricas de wrfout contra REF

Tabla completa por variable y brazo: `informes/comparacion_vs_REF.txt` y `informes/comparacion_vs_REF_resumen.csv`.
Resumen global (máximo y RMSE sobre los archivos legibles; ver `informes/wrfout_ilegibles.txt`):

| brazo | variable | max abs diff | RMSE |
|---|---|---:|---:|
| control | PSFC | 1.753047e+02 | 5.767894e+00 |
| control | Q2 | 3.091670e-03 | 5.029001e-05 |
| control | QVAPOR | 3.589084e-03 | 2.981850e-05 |
| control | T | 4.286639e+01 | 4.160720e-01 |
| control | T2 | 5.989197e+00 | 9.165972e-02 |
| control | U10 | 1.722724e+01 | 2.443812e-01 |
| control | V10 | 1.331888e+01 | 2.206943e-01 |
| nudged | PSFC | 2.087812e+02 | 7.064759e+00 |
| nudged | Q2 | 3.140178e-03 | 6.743151e-05 |
| nudged | QVAPOR | 5.062009e-03 | 3.969256e-05 |
| nudged | T | 4.138675e+01 | 4.790598e-01 |
| nudged | T2 | 5.157501e+00 | 1.146197e-01 |
| nudged | U10 | 1.430584e+01 | 2.951596e-01 |
| nudged | V10 | 1.133787e+01 | 2.741650e-01 |

## Métricas de estaciones (REF vs rebin)

Valores completos en `informes/comparacion_metricas_estaciones.csv` (sesgo, RMSE e intervalos de control y nudged, más persistencia).
Resumen del máximo cambio absoluto entre columnas comunes:

| variable | tramo | n REF | n rebin | max \|delta\| métricas |
|---|---|---:|---:|---:|
| psfc | +1-6h | 48 | 48 | 0.026078 |
| psfc | +13-18h | 48 | 48 | 0.037499 |
| psfc | +19-24h | 43 | 43 | 0.016928 |
| psfc | +7-12h | 48 | 48 | 0.038100 |
| rh | +1-6h | 42 | 42 | 0.197198 |
| rh | +13-18h | 42 | 42 | 0.039017 |
| rh | +19-24h | 37 | 37 | 0.087912 |
| rh | +7-12h | 42 | 42 | 0.160312 |
| t2 | +1-6h | 42 | 42 | 0.023744 |
| t2 | +13-18h | 42 | 42 | 0.006261 |
| t2 | +19-24h | 37 | 37 | 0.020833 |
| t2 | +7-12h | 42 | 42 | 0.085777 |
| wspd | +1-6h | 42 | 42 | 0.029563 |
| wspd | +13-18h | 42 | 42 | 0.053896 |
| wspd | +19-24h | 37 | 37 | 0.218038 |
| wspd | +7-12h | 42 | 42 | 0.033723 |

No se extraen conclusiones físicas sobre el nudging: solo se documenta la comparación entre ejecuciones.

## Desviaciones y logs

1. `history_outname` apunta al directorio `_rebin` (única línea del namelist que difiere de REF; autorizada para no sobrescribir los wrfout originales).
2. El binario nuevo no enlaza MPI: se lanza `./wrf.exe` con 1 tarea y OMP=1, igual número de tareas y layout 1×1 que REF, pero el REF usaba un WRF compilado con MPI. Autorizado por el usuario; documentado como diferencia de arquitectura.
3. Adaptadores en `/tmp/opencode/` (`rebin_case.sh`, `rebin_arm.py`, `rebin_compare.py`, `rebin_finalize.py`); ningún script del repositorio fue modificado.
4. Verificador de protocolo temporal adaptado en `/tmp/opencode/verifica_protocolo_temporal_adaptado.py`: el original falla en T4 porque asume que control y nudged difieren solo en `obs_nudge_opt`; aquí también cambia `history_outname` y el bloque `&fdda` está ausente en control.
5. Dos arranques del controlador abortaron por un error de sufijo (`__rebin`) antes de copiar datos o ejecutar real.exe/WRF; registrado en `logs/rebin_caso1_arranque_sufijo_20261127.log` y corregido solo en `/tmp`.
6. 5 wrfouts del brazo nudged (`2026-07-30_19:00:00` a `2026-07-30_23:00:00`, spin-up anterior a T0) no se pueden abrir con netCDF4/HDF5; la comparacion se calculo solo sobre los 32 archivos legibles. Ver `informes/wrfout_ilegibles.txt` y `logs/rebin_caso1_paso7_fallo_20261127.log`. Autorizado por el usuario; no se corrige ni se regeneran archivos.
7. Los binarios se copiaron a `outputs/binarios_prod4km/` y se verificaron por hash; se versionan `SHA256SUMS.txt` y `build_info.txt`, no los ejecutables de 45/37 MB.

- Log de ejecución: `logs/rebin_caso1_zonda__prod4km_rebin_ejecucion.log`.
- Log de diferencia de namelists: `informes/diff_namelists_vs_REF.txt` (`logs/rebin_caso1_paso1_diff_20261127.log` para Caso 1).
- Sin ejecución de Caso 2 ni Caso 4; sin wrfouts ni wrfinput incorporados al commit.
