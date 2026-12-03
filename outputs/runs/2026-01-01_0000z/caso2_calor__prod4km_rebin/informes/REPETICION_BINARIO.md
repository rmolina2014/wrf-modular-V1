# REPETICIÓN BINARIO — caso2_calor__prod4km_rebin

- Rama: `prod4km` (sin tocar `main`).
- Referencia: `/home/pgich/wrf-modular-V1/outputs/runs/2026-01-01_0000z/caso2_calor__prod4km`.
- Repetición: `/home/pgich/wrf-modular-V1/outputs/runs/2026-01-01_0000z/caso2_calor__prod4km_rebin`.
- Objetivo: repetibilidad del binario nuevo (REF del Caso 2 tambien corrido con PHASE4_ETAPA3).
- Configuración congelada: mismos namelists salvo `history_outname`, mismos `met_em` y `OBS_DOMAIN101`, sin regenerar datos de asimilación.

## Binarios y hashes

| elemento | valor |
|---|---|
| wrf.exe | `91283460023d25d751ad7c6fc479624e126be0cc3308b23a284b2298084643b3` (esperado y obtenido: coinciden) |
| real.exe | `c7176b8843c052438a8fe1a0db64b5bfb43099320c716576bf4ed6f303511f7b` (esperado y obtenido: coinciden) |
| origen | `/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/main/` |
| tablas | `/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/test/em_real/` (enlaces, no copias modificadas) |
| OBS_DOMAIN101 | `8ff3752a5efadbd97414089ab82ce1bd64253a1295c68b54178b91f1f5b80986` (Igual a REF) |
| namelist control (rebin) | `7eaa2df07dd98db6aab40f781e8619cb1c6922148a72497a59d75045f9d35f00` |
| namelist nudged (rebin) | `c9bae63159139bc2ceef57d17cc8cfdec5a837332ff892ad9393f8f9f33bdbf1` |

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
| real.exe | 6.0 | 5.09 | 0.35 | 906252 | n/d | n/d | n/d |
| WRF control | 10416.43 | 10116.21 | 299.0 | 1397852 | 1.1827 | 8640 | 10620.65 |
| WRF nudged | 10542.43 | 10238.99 | 302.19 | 1436480 | 1.1974 | 8640 | 10803.75 |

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
wrfinput_d01:
  cmp=IGUAL
4bc41aba621c174a06404b94d06886ebf9740d378c7534d74cfb84b34068bf0b  /home/pgich/wrf-modular-V1/outputs/runs/2026-01-01_0000z/caso2_calor__prod4km/real/wrfinput_d01
4bc41aba621c174a06404b94d06886ebf9740d378c7534d74cfb84b34068bf0b  /home/pgich/wrf-modular-V1/outputs/runs/2026-01-01_0000z/caso2_calor__prod4km_rebin/real/wrfinput_d01
wrfbdy_d01:
  cmp=IGUAL
04a84de065705a94c9c062c5ec9c7cf100b3d4d7332538d16e894a3b29c6bc86  /home/pgich/wrf-modular-V1/outputs/runs/2026-01-01_0000z/caso2_calor__prod4km/real/wrfbdy_d01
04a84de065705a94c9c062c5ec9c7cf100b3d4d7332538d16e894a3b29c6bc86  /home/pgich/wrf-modular-V1/outputs/runs/2026-01-01_0000z/caso2_calor__prod4km_rebin/real/wrfbdy_d01
```

(Si difieren, se anota; no es motivo de parada ni se corrigió configuración.)

## Diferencias numéricas de wrfout contra REF

Tabla completa por variable y brazo: `informes/comparacion_vs_REF.txt` y `informes/comparacion_vs_REF_resumen.csv`.
Resumen global (todos los archivos legibles):

| brazo | variable | max abs diff | RMSE |
|---|---|---:|---:|
| control | PSFC | 0.000000e+00 | 0.000000e+00 |
| control | Q2 | 0.000000e+00 | 0.000000e+00 |
| control | QVAPOR | 0.000000e+00 | 0.000000e+00 |
| control | T | 0.000000e+00 | 0.000000e+00 |
| control | T2 | 0.000000e+00 | 0.000000e+00 |
| control | U10 | 0.000000e+00 | 0.000000e+00 |
| control | V10 | 0.000000e+00 | 0.000000e+00 |
| nudged | PSFC | 0.000000e+00 | 0.000000e+00 |
| nudged | Q2 | 0.000000e+00 | 0.000000e+00 |
| nudged | QVAPOR | 0.000000e+00 | 0.000000e+00 |
| nudged | T | 0.000000e+00 | 0.000000e+00 |
| nudged | T2 | 0.000000e+00 | 0.000000e+00 |
| nudged | U10 | 0.000000e+00 | 0.000000e+00 |
| nudged | V10 | 0.000000e+00 | 0.000000e+00 |

## Reproducibilidad byte a byte

- SHA-256 de los 74 `wrfout` comparados: **74 idénticos** y **0 distintos**.
- Todos los archivos de ambos brazos son byte a byte iguales a REF.
- Comparación completa en `informes/sha256_wrfouts_vs_REF.txt`.

## Métricas de estaciones (REF vs rebin)

Valores completos en `informes/comparacion_metricas_estaciones.csv` (sesgo, RMSE e intervalos de control y nudged, más persistencia).
Resumen del máximo cambio absoluto entre columnas comunes:

| variable | tramo | n REF | n rebin | max \|delta\| métricas |
|---|---|---:|---:|---:|
| psfc | +1-6h | 40 | 40 | 0.000000 |
| psfc | +13-18h | 36 | 36 | 0.000000 |
| psfc | +19-24h | 36 | 36 | 0.000000 |
| psfc | +7-12h | 36 | 36 | 0.000000 |
| rh | +1-6h | 40 | 40 | 0.000000 |
| rh | +13-18h | 36 | 36 | 0.000000 |
| rh | +19-24h | 36 | 36 | 0.000000 |
| rh | +7-12h | 36 | 36 | 0.000000 |
| t2 | +1-6h | 40 | 40 | 0.000000 |
| t2 | +13-18h | 36 | 36 | 0.000000 |
| t2 | +19-24h | 36 | 36 | 0.000000 |
| t2 | +7-12h | 36 | 36 | 0.000000 |
| wspd | +1-6h | 40 | 40 | 0.000000 |
| wspd | +13-18h | 36 | 36 | 0.000000 |
| wspd | +19-24h | 36 | 36 | 0.000000 |
| wspd | +7-12h | 36 | 36 | 0.000000 |

No se extraen conclusiones físicas sobre el nudging: solo se documenta la comparación entre ejecuciones.

## Desviaciones y logs

1. `history_outname` apunta al directorio `_rebin` (única línea del namelist que difiere de REF; autorizada para no sobrescribir los wrfout originales).
2. El binario nuevo no enlaza MPI: se lanza `./wrf.exe` con 1 tarea y OMP=1, igual número de tareas y layout 1×1 que REF.
3. Adaptadores en `/tmp/opencode/` (`rebin_prepare.py`, `rebin_arm.py`, `rebin_compare.py`, `rebin_metrics.py`, `rebin_reports.py`); ningún script del repositorio fue modificado.
4. Verificador de protocolo temporal adaptado en `/tmp/opencode/verifica_protocolo_temporal_adaptado.py`: el original falla en T4 porque asume que control y nudged difieren solo en `obs_nudge_opt`; aquí también cambian `history_outname`, `auxinput11_*` y el bloque `&fdda`.
5. Todos los wrfouts de ambos brazos se pudieron abrir con netCDF4/HDF5 y son byte a byte idénticos a REF.

- Log de ejecución: `logs/rebin_caso2_calor__prod4km_rebin_ejecucion.log`.
- Log de diferencia de namelists: `informes/diff_namelists_vs_REF.txt`.
- Sin ejecución de Caso 3 ni Caso 4; sin wrfouts ni wrfinput incorporados al commit.

