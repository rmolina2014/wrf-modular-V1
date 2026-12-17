# Informe final — Caso 5 (Valle del Tulum, t0 = 02/12/2026 00 UTC)

**Fecha del informe:** 17/12/2026
**Estado:** **completado**. Se ejecutaron WPS, `real.exe`, control C, nudged A y nudged B;
pasaron la validación +1 a +24 h, el protocolo temporal y `compara_tulum.py`.

## 1. Rama, commit y corridas

- Rama: `prod4km`.
- Commit de partida / HEAD: `5f6490f20303aa90aca01a6d026c5da5afad7fd0`.
- Caso oficial: `caso5_frente`, fecha 2026-12-02, t0 2026-12-02 00 UTC, evento
  `frente_viento_sur`.
- Insumos previos:
  - GFS 2026-12-01 12Z (f000–f036, 13 archivos) descargado en
    `wps_sanjuan/gfs_data/2026-12-01_12`.
  - WPS completado el 16/12: geogrid + ungrib + metgrid, con `geo_em.d01.nc` y 13 `met_em`.
    Manifiesto: `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/wps/wps_manifest_caso5.json`.
- Binario: `/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/main/{wrf,real}.exe`
  (hashes verificados en el preflight).
- Orquestación: `python3 caso5/scripts/orchestrate_caso5.py --paso todo`, iniciada el
  16/12 15:02:17 y finalizada el 17/12 00:52:55 (hora local `-03:00`). Resultado: `completado`.

| Etapa | Inicio local | Fin local | Duración | Resultado |
|---|---|---|---:|---|
| `real.exe` | 16/12 15:02:17 | 16/12 15:02:24 | 6,0 s | OK; `wrfinput_d01`/`wrfbdy_d01` copiados a C/A/B |
| Control C | 16/12 15:02:25 | 16/12 18:19:00 | 3 h 16 m 56 s | OK; 37 `wrfout` |
| Nudged A (8 estaciones) | 16/12 18:19:28 | 16/12 21:35:43 | 3 h 16 m 15 s | OK; 37 `wrfout` |
| Nudged B (3 del Tulum) | 16/12 21:36:01 | 17/12 00:51:02 | 3 h 15 m 01 s | OK; 37 `wrfout` |

Cada brazo corrió con 1 proceso MPI y `OMP_NUM_THREADS=1` (1x1 tiles). No hubo dos WRF
activos al mismo tiempo. Estado y logs:
`outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/informes/estado_caso5.json` y
`.../orchestrate_stdout.log`.

## 2. Cobertura de observaciones

Ventana de asimilación: 01/12/2026 12 UTC a 02/12/2026 00 UTC (144 registros posibles por
variable a 5 min). Ventana de pronóstico: 02/12 00 UTC a 03/12 00 UTC (288 posibles).
El `obs_flat` usado tiene 4.027 registros y 8 estaciones. A asimiló **1.031 bloques** y B
**316 bloques**; B es subconjunto exacto de A (verificado bloque por bloque, sin duplicados).

| Ventana | Estación | temp | humedad | viento | presión |
|---|---|---:|---:|---:|---:|
| Asimilación | ECOHUMUS | 144 (100 %) | 144 (100 %) | 144 (100 %) | 144 (100 %) |
| Asimilación | INTA_POCITO | 57 (39,6 %) | 57 (39,6 %) | 57 (39,6 %) | 57 (39,6 %) |
| Asimilación | INTA_SANMARTIN | 69 (47,9 %) | 69 (47,9 %) | 69 (47,9 %) | 115 (79,9 %) |
| Asimilación | PUNTA_NEGRA | 139 (96,5 %) | 139 (96,5 %) | 139 (96,5 %) | 139 (96,5 %) |
| Asimilación | ULLUM_EMBALSE / CARACOLES / VALLE_FERTIL / CUESTA_Viento | 144 (100 %) | 144 (100 %) | 144 (100 %) | 144 (100 %) |
| Pronóstico | ECOHUMUS | 288 (100 %) | 288 (100 %) | 288 (100 %) | 288 (100 %) |
| Pronóstico | INTA_POCITO | 178 (61,8 %) | 178 (61,8 %) | 178 (61,8 %) | 178 (61,8 %) |
| Pronóstico | INTA_SANMARTIN | 95 (33,0 %) | 95 (33,0 %) | 95 (33,0 %) | 117 (40,6 %) |

Diseño: **C** sin asimilación; **A** con las 8 estaciones; **B** con ECOHUMUS, INTA_POCITO e
INTA_SANMARTIN. El usuario autorizó asimilar POCITO y SANMARTIN por debajo del 70 %. B queda
sostenida solo por ECOHUMUS después de las 21:50 UTC (POCITO termina 21:50; SANMARTIN 21:40).

## 3. Control de lectura de observaciones

Los tres brazos terminaron con `exit_status=0`, `SUCCESS COMPLETE WRF` y 37 `wrfout`.
En A y B el último `CALL IN4DOB` ocurrió en `KTAU=2880`, `XTIME=720.00` min, con 2.881 llamadas:

- A: `NSTA=71` en la última lectura.
- B: `NSTA=12` en la última lectura.

Es decir, WRF siguió leyendo `OBS_DOMAIN101` durante toda la ventana de asimilación de 12 h.
Los manifiestos detallados están en
`outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/{control,nudged}_manifest_detalle_caso5.json`
y `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum/nudged_manifest_detalle_caso5.json`.
El protocolo temporal T1–T9 pasó para A y B (`RESULTADO: PROTOCOLO CUMPLIDO`).

## 4. RMSE de C, A y B en las tres estaciones del Tulum

De `caso5/resultados/comparacion/comparacion_caso5.txt` (51–53 comparaciones por tramo; el
control es el mismo C para A y B). `mejora` = reducción porcentual de RMSE respecto de C.

| Variable | Tramo | n | RMSE C | RMSE A | Mejora A | RMSE B | Mejora B |
|---|---|---:|---:|---:|---:|---:|---:|
| T2 (°C) | +1–24 h | 51 | 3,630 | 3,020 | +16,8 % | 3,096 | +14,7 % |
| T2 | +1–6 h | 6 | 2,069 | 1,841 | +11,0 % | 2,023 | +2,2 % |
| T2 | +7–12 h | 11 | 1,939 | 1,381 | +28,7 % | 1,663 | +14,2 % |
| T2 | +13–24 h | 34 | 4,218 | 3,531 | +16,3 % | 3,572 | +15,3 % |
| RH (%) | +1–24 h | 51 | 14,397 | 13,793 | +4,2 % | 13,901 | +3,4 % |
| RH | +1–6 h | 6 | 13,513 | 21,026 | −55,6 % | 20,669 | −53,0 % |
| RH | +7–12 h | 11 | 11,486 | 9,534 | +17,0 % | 9,665 | +15,9 % |
| RH | +13–24 h | 34 | 15,363 | 13,340 | +13,2 % | 13,573 | +11,6 % |
| Viento (m/s) | +1–24 h | 51 | 4,015 | 3,558 | +11,4 % | 3,712 | +7,6 % |
| Viento | +1–6 h | 6 | 5,422 | 3,961 | +26,9 % | 3,956 | +27,1 % |
| Viento | +7–12 h | 11 | 5,298 | 4,655 | +12,1 % | 5,068 | +4,3 % |
| Viento | +13–24 h | 34 | 3,148 | 3,036 | +3,6 % | 3,098 | +1,6 % |
| Presión (hPa) | +1–24 h | 53 | 11,312 | 11,195 | +1,0 % | 11,211 | +0,9 % |

Hora de caída de 5 °C en ECOHUMUS (dentro de la asimilación): observada 01/12 21:00→22:00
UTC (−6,20 °C); control C 22:00→23:00 (−5,70 °C); A 19:00→20:00 (−11,44 °C);
B 19:00→20:00 (−9,14 °C). A y B anticipan la caída; el control la atrasa 1 h.

## 5. Lectura

En el valle, **A es levemente mejor que B** en temperatura (+1–24 h: 3,02 vs 3,10 °C de
RMSE) y humedad (13,79 vs 13,90 %), con diferencias pequeñas. Viento y presión también
favorecen a A en el promedio +1–24 h, aunque en +1–6 h A y B son casi equivalentes para
viento. La mayor mejora de ambos frente al control aparece entre +7 y +12 h; en +1–6 h la
humedad empeora en los dos brazos asimilados. La caída del frente se anticipa en A y B y se
atrasa en el control, sin que ninguno acierte la hora observada.

La lectura es intermedia entre las hipótesis previas: asimilar solo las estaciones del valle
(B) captura parte de la mejora, pero **las estaciones externas no perjudican**: aportan un
pequeño beneficio adicional en T2/RH (+1–24 h). No es una mejora "local-only" ni una
diferencia grande; es una ventaja marginal de A sobre B, consistente con que POCITO y
SANMARTIN dejan de aportar después de las 21:50/21:40 UTC.

## 6. Limitaciones

- Un solo evento y pocas estaciones: resultado descriptivo, no generalizable.
- Las estaciones que validan también se asimilan: independencia temporal, no espacial.
- El frente ocurre antes de t0: el RMSE +1 a +24 h evalúa la condición post-frontal; la hora
  de caída de 5 °C se mide dentro de la asimilación.
- Las tormentas locales y las ráfagas se representan mal: no usar lluvia ni ráfagas como
  criterio de éxito.
