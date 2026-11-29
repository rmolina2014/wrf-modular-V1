# REPETICIÓN BINARIO — caso3_frentefrio__prod4km_rebin

- Rama: `prod4km` (sin tocar `main`).
- Referencia: `/home/pgich/wrf-modular-V1/outputs/runs/2026-05-16_0000z/caso3_frentefrio__prod4km`.
- Repetición: `/home/pgich/wrf-modular-V1/outputs/runs/2026-05-16_0000z/caso3_frentefrio__prod4km_rebin`.
- Objetivo: equivalencia original → nuevo binario (REF corrido con el binario original, rebin con PHASE4_ETAPA3).
- Configuración congelada: mismos namelists salvo `history_outname`, mismos `met_em` y `OBS_DOMAIN101`, sin regenerar datos de asimilación.

## Binarios y hashes

| elemento | valor |
|---|---|
| wrf.exe | `91283460023d25d751ad7c6fc479624e126be0cc3308b23a284b2298084643b3` (esperado y obtenido: coinciden) |
| real.exe | `c7176b8843c052438a8fe1a0db64b5bfb43099320c716576bf4ed6f303511f7b` (esperado y obtenido: coinciden) |
| origen | `/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/main/` |
| tablas | `/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/test/em_real/` (enlaces, no copias modificadas) |
| OBS_DOMAIN101 | `3166ac181e09bcfe751f04c2fc748d3b030f7ca99d961a5684238c1774740c26` (Igual a REF) |
| namelist control (rebin) | `555dc533f670596a0e94904227f09e732831c6ab8fde61f20317effaa9b3a7af` |
| namelist nudged (rebin) | `be403a44e73147452a884619f2f65e57ac12ca331fa32afb9e1a6f25284f10ce` |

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
| real.exe | 6.01 | 5.28 | 0.31 | 902296 | n/d | n/d | n/d |
| WRF control | 11859.36 | 11532.38 | 325.48 | 1381964 | 1.3492 | 8640 | 12911.43 |
| WRF nudged | 12068.91 | 11746.86 | 320.67 | 1424956 | 1.3735 | 8640 | 12962.98 |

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
| control | PSFC | 1.509570e+02 | 1.553974e+00 |
| control | Q2 | 6.780344e-04 | 9.759214e-06 |
| control | QVAPOR | 9.777055e-04 | 6.513296e-06 |
| control | T | 1.836160e+01 | 1.297739e-01 |
| control | T2 | 3.007324e+00 | 3.117183e-02 |
| control | U10 | 5.321055e+00 | 7.393201e-02 |
| control | V10 | 4.741907e+00 | 6.838853e-02 |
| nudged | PSFC | 7.226953e+01 | 1.120785e+00 |
| nudged | Q2 | 6.566364e-04 | 9.420473e-06 |
| nudged | QVAPOR | 1.245826e-03 | 5.823423e-06 |
| nudged | T | 2.472903e+01 | 1.188941e-01 |
| nudged | T2 | 1.341675e+00 | 2.568280e-02 |
| nudged | U10 | 4.438919e+00 | 5.524838e-02 |
| nudged | V10 | 3.569479e+00 | 5.044825e-02 |

## Métricas de estaciones (REF vs rebin)

Valores completos en `informes/comparacion_metricas_estaciones.csv` (sesgo, RMSE e intervalos de control y nudged, más persistencia).
Resumen del máximo cambio absoluto entre columnas comunes:

| variable | tramo | n REF | n rebin | max \|delta\| métricas |
|---|---|---:|---:|---:|
| psfc | +1-6h | 36 | 36 | 0.004214 |
| psfc | +13-18h | 36 | 36 | 0.002295 |
| psfc | +19-24h | 36 | 36 | 0.002949 |
| psfc | +7-12h | 36 | 36 | 0.006646 |
| rh | +1-6h | 36 | 36 | 0.053096 |
| rh | +13-18h | 36 | 36 | 0.052696 |
| rh | +19-24h | 36 | 36 | 0.056974 |
| rh | +7-12h | 36 | 36 | 0.163825 |
| t2 | +1-6h | 36 | 36 | 0.013993 |
| t2 | +13-18h | 36 | 36 | 0.009386 |
| t2 | +19-24h | 36 | 36 | 0.016156 |
| t2 | +7-12h | 36 | 36 | 0.011948 |
| wspd | +1-6h | 36 | 36 | 0.016850 |
| wspd | +13-18h | 36 | 36 | 0.021973 |
| wspd | +19-24h | 36 | 36 | 0.019203 |
| wspd | +7-12h | 36 | 36 | 0.065567 |

No se extraen conclusiones físicas sobre el nudging: solo se documenta la comparación entre ejecuciones.

## Desviaciones y logs

1. `history_outname` apunta al directorio `_rebin` (única línea del namelist que difiere de REF; autorizada para no sobrescribir los wrfout originales).
2. El binario nuevo no enlaza MPI: se lanza `./wrf.exe` con 1 tarea y OMP=1, igual número de tareas y layout 1×1 que REF, pero el REF usaba un WRF compilado con MPI. Autorizado por el usuario; documentado como diferencia de arquitectura.
3. Adaptadores en `/tmp/opencode/` (`rebin_case.sh`, `rebin_arm.py`, `rebin_compare.py`, `rebin_finalize.py`); ningún script del repositorio fue modificado.
4. Verificador de protocolo temporal adaptado en `/tmp/opencode/verifica_protocolo_temporal_adaptado.py`: el original falla en T4 porque asume que control y nudged difieren solo en `obs_nudge_opt`; aquí también cambia `history_outname` y el bloque `&fdda` está ausente en control.
5. El Caso 3 se ejecutó después de completar el Caso 1, según el orden solicitado; el directorio `_rebin` del Caso 2 creado por un intento previo no fue tocado.
6. Los binarios se copiaron a `outputs/binarios_prod4km/` y se verificaron por hash; se versionan `SHA256SUMS.txt` y `build_info.txt`, no los ejecutables de 45/37 MB.

- Log de ejecución: `logs/rebin_caso3_frentefrio__prod4km_rebin_ejecucion.log`.
- Log de diferencia de namelists: `informes/diff_namelists_vs_REF.txt`.
- Sin ejecución de Caso 2 ni Caso 4; sin wrfouts ni wrfinput incorporados al commit.
