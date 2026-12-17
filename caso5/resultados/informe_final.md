# Informe final — Caso 5 (Valle del Tulum, t0 = 02/12/2026 00 UTC)

**Fecha del informe:** 17/12/2026
**Estado:** **completado**. Se ejecutaron WPS, `real.exe`, control C, nudged A y nudged B;
pasaron la validación +1 a +24 h, el protocolo temporal y `compara_tulum.py`.

## 1. Rama, commit y corridas

- Rama: `prod4km`.
- Commit de partida: `5f6490f20303aa90aca01a6d026c5da5afad7fd0`.
- Commit con los resultados: `4d96d5249d6e316af8d07df5114b66e91e921723` (commit de la
  ejecución; esta revisión queda registrada en el historial de Git).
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

| Variable | Tramo | n | Estaciones | RMSE C | RMSE A | Mejora A | RMSE B | Mejora B |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T2 (°C) | +1–24 h | 51 | 3 | 3,630 | 3,020 | +16,8 % | 3,096 | +14,7 % |
| T2 | +1–6 h | 6 | 1 | 2,069 | 1,841 | +11,0 % | 2,023 | +2,2 % |
| T2 | +7–12 h | 11 | 3 | 1,939 | 1,381 | +28,7 % | 1,663 | +14,2 % |
| T2 | +13–24 h | 34 | 3 | 4,218 | 3,531 | +16,3 % | 3,572 | +15,3 % |
| RH (%) | +1–24 h | 51 | 3 | 14,397 | 13,793 | +4,2 % | 13,901 | +3,4 % |
| RH | +1–6 h | 6 | 1 | 13,513 | 21,026 | −55,6 % | 20,669 | −53,0 % |
| RH | +7–12 h | 11 | 3 | 11,486 | 9,534 | +17,0 % | 9,665 | +15,9 % |
| RH | +13–24 h | 34 | 3 | 15,363 | 13,340 | +13,2 % | 13,573 | +11,6 % |
| Viento (m/s) | +1–24 h | 51 | 3 | 4,015 | 3,558 | +11,4 % | 3,712 | +7,6 % |
| Viento | +1–6 h | 6 | 1 | 5,422 | 3,961 | +26,9 % | 3,956 | +27,1 % |
| Viento | +7–12 h | 11 | 3 | 5,298 | 4,655 | +12,1 % | 5,068 | +4,3 % |
| Viento | +13–24 h | 34 | 3 | 3,148 | 3,036 | +3,6 % | 3,098 | +1,6 % |
| Presión (hPa) | +1–24 h | 53 | 3 | 11,312 | 11,195 | +1,0 % | 11,211 | +0,9 % |

**Nota:** el tramo +1–6 h tiene una sola estación (n=6); **no permite conclusiones**.

Hora de caída de 5 °C en ECOHUMUS (dentro de la asimilación; detalle en la sección 7):
serie horaria observada 01/12 21:00→22:00 UTC (−6,20 °C); serie de 5 min, primera ventana
móvil de 1 h con caída ≤ −5 °C: 20:55→21:55 UTC (−5,00 °C; ningún paso aislado de 5 min
llega a −5 °C); control C 22:00→23:00 (−5,70 °C); A 19:00→20:00 (−11,48 °C);
B 19:00→20:00 (−9,16 °C). A y B anticipan 2 h; el control se atrasa 1 h. Este resultado
está **en revisión (sección 7) y no se usa como argumento a favor de la asimilación**.

## 5. Lectura

- A y B mejoran al control en temperatura (+14,7 % a +16,8 %), viento y humedad en
  +1 a +24 h, con efecto parecido.
- La diferencia entre A y B (0,08 °C en T2, 0,11 puntos en HR) es menor que lo que
  distinguiría el ruido con 51 comparaciones seriadas de 3 estaciones: **no se puede
  afirmar que A sea mejor que B**.
- En la hora de caída de 5 °C, el control queda más cerca de la observada (1 h tarde,
  −5,7 °C frente a −6,2 °C) que A y B (2 h temprano, −11,4 y −9,1 °C). Los brazos con
  asimilación adelantan y exageran la caída: **está en revisión (sección 7) y no se usa
  como argumento a favor de la asimilación**.
- La humedad empeora en +1 a +6 h en A y B, con n=6 y una sola estación.

## 6. Limitaciones

- Un solo evento y pocas estaciones: resultado descriptivo, no generalizable.
- Las estaciones que validan también se asimilan: independencia temporal, no espacial.
- El frente ocurre antes de t0: el RMSE +1 a +24 h evalúa la condición post-frontal; la hora
  de caída de 5 °C se mide dentro de la asimilación.
- POCITO (39,6 %) y SANMARTIN (47,9 %) estaban **por debajo del umbral de 70 %** en la
  ventana de asimilación (cobertura autorizada). B depende solo de ECOHUMUS después de
  las 21:50 UTC (POCITO termina 21:50; SANMARTIN 21:40).
- Las tormentas locales y las ráfagas se representan mal: no usar lluvia ni ráfagas como
  criterio de éxito.

## 7. Revisión de la caída de 5 °C en ECOHUMUS (solo lectura de wrfout)

Generado por `caso5/scripts/analiza_caida_5c_caso5.py`. **No se lanzó WRF**. Punto de grilla
más cercano: `(j=84, i=96)`, latitud −31,6558, longitud −68,3130 (ECOHUMUS: −31,65, −68,30).
Serie completa: `caso5/resultados/comparacion/serie_t2_ecohumus_caso5.csv`.

### 7a. Serie hora a hora, T2 en °C

| Hora UTC (01/12) | C | A | B | Obs. horaria | A − C | B − C |
|---|---:|---:|---:|---:|---:|---:|
| 12:00 | 23,764 | 23,764 | 23,764 | 25,558 | 0,000 | 0,000 |
| 13:00 | 27,119 | 27,235 | 27,227 | 27,475 | 0,116 | 0,107 |
| 14:00 | 29,222 | 29,435 | 29,413 | 28,983 | 0,213 | 0,191 |
| 15:00 | 31,134 | 31,542 | 31,571 | 30,633 | 0,408 | 0,437 |
| 16:00 | 32,555 | 33,000 | 32,975 | 30,292 | 0,445 | 0,420 |
| 17:00 | 33,803 | 33,999 | 33,946 | 32,917 | 0,196 | 0,143 |
| 18:00 | 34,695 | 35,034 | 34,995 | 34,375 | 0,340 | 0,300 |
| 19:00 | 35,081 | 34,959 | 32,550 | 35,517 | −0,121 | −2,531 |
| 20:00 | 34,842 | 23,484 | 23,387 | 35,658 | −11,357 | −11,455 |
| 21:00 | 34,862 | 25,201 | 26,121 | 33,608 | −9,661 | −8,741 |
| 22:00 | 34,027 | 28,051 | 27,645 | 27,408 | −5,976 | −6,383 |
| 23:00 | 28,312 | 22,428 | 25,742 | 24,633 | −5,884 | −2,571 |
| 00:00 (02/12) | 26,430 | 23,270 | 23,673 | 22,617 | −3,160 | −2,757 |

### 7b. Hora de caída de 5 °C

- **Serie observada de 5 min:** ningún paso aislado de 5 min llega a −5 °C. La primera
  ventana móvil de 1 h (12 registros) con caída ≤ −5 °C es **20:55 → 21:55 UTC**, −5,00 °C.
- **Serie observada horaria** (promedio EcoWitt): **21:00 → 22:00 UTC**, −6,20 °C
  (33,608 → 27,408 °C).
- **Modelo horario:** C **22:00 → 23:00**, −5,715 °C; A **19:00 → 20:00**, −11,475 °C;
  B **19:00 → 20:00**, −9,163 °C.
- Respecto de la serie horaria observada: C llega 1 h tarde; A y B llegan 2 h temprano y
  exageran la amplitud de la caída.

Detalle en `caso5/resultados/comparacion/caida_5c_ecohumus_caso5.json`.

### 7c. Mapas guardados

En `caso5/resultados/comparacion/`: `mapa_diff_20261201_19Z.png`, `_20Z.png`, `_21Z.png`,
`_22Z.png` y `_23Z.png`. Cada uno tiene cuatro paneles: A−C de T2, B−C de T2, A−C de viento
a 10 m y B−C de viento a 10 m; círculos = estaciones asimiladas (8 en A, 3 en B), estrella
amarilla = ECOHUMUS. Se verificó que los PNG son válidos y no están vacíos (1500×2250 px,
desvío de color 34–37); en esta sesión no se pudo hacer inspección visual adicional.

### 7d. Observaciones leídas por WRF entre 18 y 23 UTC

`IN4DOB` se llama cada 15 s: 240 llamadas por hora. `NSTA` cuenta registros presentes en el
arreglo en cada llamada; los bloques de 5 min son registros únicos ingestados en la hora
(no son la suma de las 240 llamadas).

| Hora UTC (01/12) | A: NSTA moda (rango) | B: NSTA moda (rango) | Bloques 5 min A | Bloques 5 min B |
|---|---:|---:|---:|---:|
| 18 | 186 (180–194) | 66 (60–69) | 93 | 33 |
| 19 | 171 (171–187) | 51 (51–62) | 87 | 27 |
| 20 | 171 (168–178) | 51 (48–53) | 84 | 24 |
| 21 | 165 (158–176) | 40 (38–51) | 86 | 26 |
| 22 | 143 (143–164) | 24 (24–39) | 72 | 12 |
| 23 | 77 (71–143) | 13 (12–24) | 71 | 12 |

Últimos registros asimilados: **POCITO 21:50 UTC** y **SANMARTIN 21:40 UTC** (en A y en B);
ECOHUMUS y las otras cinco estaciones llegan hasta 23:55. En B, después de las 21:50 solo
queda ECOHUMUS. Fuentes: `in4dob_por_hora_caso5.csv` y
`obs_por_estacion_hora_caso5.csv`.

### 7e. ¿Explican estos datos el adelanto de 2 h?

- **No entra ninguna estación nueva entre 19 y 20 UTC**: ECOHUMUS aporta 12 bloques por hora
  desde las 12 UTC. Las bajas ocurren después (POCITO: 3 bloques a las 19, 0 a las 20, 5 a
  las 21; SANMARTIN: 12 hasta las 20, 9 a las 21, 0 a las 22). El enfriamiento empieza a las
  19 UTC, antes de esas salidas: la entrada/salida de estaciones **no explica por sí sola**
  el adelanto.
- A las 19 UTC, B muestra un enfriamiento local fuerte cerca de ECOHUMUS: ΔT2(B−C) en el
  punto es −2,531 °C y el mayor |ΔT2| del vecindario 3×3 es 14,475 °C en
  `(j=85, i=95; −31,6202, −68,3556)`. En A ese mismo vecindario es ≤ 0,520 °C. A las 20 UTC
  ambos brazos alcanzan ≈ −11 °C en el punto.
- Los valores asimilados para ECOHUMUS a las 19 y 20 UTC son 308,25 K (35,1 °C) y 308,75 K
  (35,6 °C), coherentes con `obs_flat`: es decir, **no son fríos**. El enfriamiento no es una
  copia directa de la temperatura observada en esa estación.

Conclusión: existe una correlación temporal entre el enfriamiento local de B y el inicio del
adelanto, pero **no hay evidencia suficiente para afirmar una causa**. Para atribuirlo haría
falta un experimento de sensibilidad (por ejemplo, asimilar solo ECOHUMUS o desactivar una
variable). El punto queda en revisión y **el adelanto no se usa como argumento a favor de la
asimilación**: la evaluación de A y B se apoya en el RMSE +1 a +24 h.
