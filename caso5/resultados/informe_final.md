# Informe final — Caso 5 (Valle del Tulum, t0 = 02/12/2026 00 UTC)

**Fecha del informe:** 17/12/2026
**Estado:** **completado, con hallazgo abierto**. Se ejecutaron WPS, `real.exe`, control C, nudged A y nudged B;
pasaron la validación +1 a +24 h, el protocolo temporal y `compara_tulum.py`.

## 1. Rama, commit y corridas

- Rama: `prod4km`.
- Commit de partida: `5f6490f20303aa90aca01a6d026c5da5afad7fd0`.
- Commit con evidencia y revisión de la caída de 5 °C: `2c7751c` (`Completar evidencia y revision de la caida de 5 C del caso 5`).
- Commit con los resultados de ejecución: `4d96d5249d6e316af8d07df5114b66e91e921723` (esta revisión queda registrada en el historial de Git).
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
- La diferencia entre A y B (0,08 °C en T2, 0,11 puntos en HR) no es distinguible del
  ruido con este muestreo: un bootstrap por bloques (estación × tramo de 6 h, 5.000
  remuestreos, semilla 55) sobre T2 +1–24 h (errores_largo.csv de A y B, n=51 pares
  válidos) da una diferencia de ECM (A−B) de −0,46 °C², IC95 % [−2,15; +0,97], que
  incluye 0 (**no se puede afirmar que A sea mejor que B**). Script:
  `caso5/scripts/bootstrap_A_vs_B.py`; resultado:
  `caso5/resultados/comparacion/bootstrap_t2_tulum_caso5.json`.
- En la hora de caída de 5 °C, el control queda más cerca de la observada (1 h tarde,
  −5,7 °C frente a −6,2 °C) que A y B (2 h temprano, −11,5 y −9,2 °C). Los brazos con
  asimilación adelantan y exageran la caída: **está en revisión (sección 7) y no se usa
  como argumento a favor de la asimilación**.
- A y B terminan la ventana asimilada más cerca de lo observado en ECOHUMUS (00 UTC:
  A 23,3 °C, B 23,7 °C, obs. 22,6 °C; C 26,4 °C), pero en 7f se ve un desarrollo
  convectivo (RAINNC de 8,5 a 10,8 mm en una hora en el punto de mayor diferencia,
  ausente en C) cuya existencia no se pudo contrastar con observaciones. La mejora de
  +1 a +24 h no se interpreta como evidencia de que la asimilación represente mejor
  el frente.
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

### 7c. Mapas guardados (lectura visual)

En `caso5/resultados/comparacion/`: `mapa_diff_20261201_19Z.png`, `_20Z.png`, `_21Z.png`,
`_22Z.png` y `_23Z.png`. Cada uno tiene cuatro paneles: A−C de T2, B−C de T2, A−C de viento
a 10 m y B−C de viento a 10 m; círculos = estaciones asimiladas (8 en A, 3 en B), estrella
amarilla = ECOHUMUS. Se verificó que los PNG son válidos y no están vacíos (1500×2250 px,
desvío de color 34–37). La descripción siguiente es una **lectura visual** de esos mapas
(valores tomados de los campos graficados en los mismos wrfout):

- **19Z:** en A la anomalía fría de T2 ya es fuerte pero se ubica al norte/oeste del Tulum
  (mínimo ΔT2 A−C ≈ −17,8 °C cerca de 31,44°S, 68,48°O; en el punto de ECOHUMUS apenas
  −0,12 °C). En B aparece un núcleo frío local más cercano al Tulum (ΔT2 en ECOHUMUS
  −2,53 °C; mínimo ≈ −18,3 °C cerca de 31,55°S, 68,44°O) con extensión fría acotada
  (≈31,3–32,6°S). Las diferencias de viento a 10 m muestran un reforzamiento del flujo
  (Δ|V10| hasta ~+25 m/s en A y ~+19 m/s en B, con sectores de debilitamiento hasta
  −11/−7 m/s).
- **20Z:** la anomalía fría se consolida sobre el Tulum en ambos brazos (ΔT2 en ECOHUMUS
  ≈ −11,4 °C en A y B; mínimo ≈ −16,7/−17,6 °C cerca de 31,84°S, 68,27°O). La estructura
  fría se extiende hacia el sur (~33,7–33,8°S). El contraste de viento es máximo
  (Δ|V10| entre ~−16 y +28/+30 m/s), con un patrón de cambio de flujo sobre el valle.
- **21Z:** el núcleo frío se desplaza y estira hacia el sur/sureste (mínimo ≈ −15,9/−15,6 °C
  cerca de 32,27°S, 68,09–68,14°O; en ECOHUMUS −9,7/−8,7 °C). La anomalía fría abarca
  ~30,8–33,2°S. Las diferencias de viento se mantienen fuertes (Δ|V10| ~−15 a +19/+21 m/s).
- **22Z:** la anomalía se debilita y fragmenta; en A el mínimo queda más al norte/este
  (≈ −13,5 °C en 30,48°S, 66,78°O) mientras en B queda más cerca del valle
  (≈ −12,9 °C en 31,65°S, 67,60°O). En ECOHUMUS queda en −6,0/−6,4 °C. Persisten
  diferencias de viento de ambos signos (Δ|V10| ~−17 a +21 m/s).
- **23Z:** la anomalía fría remanente se ubica al sur/sureste del valle (mínimos ≈ −11,9 °C
  en 30,38°S, 67,04°O para A y ≈ −10,1 °C en 32,76°S, 67,27°O para B; en ECOHUMUS
  −5,9 °C en A y −2,6 °C en B). La estructura fría se extiende hacia el sur hasta ~33,1°S.
  El campo de viento muestra diferencias de hasta ~−20/+20 m/s.

Estas magnitudes y posiciones salen de los campos T2/U10/V10 de los wrfout (misma grilla
que los mapas); no implican por sí mismas una causa del adelanto.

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

### 7f. Diagnóstico de solo lectura de wrfout (C/A/B, 18–21 UTC)

Diagnóstico de **solo lectura** de los wrfout (sin lanzar WRF). Se inspeccionó el punto de
grilla de mayor |ΔT2(A−C)| a las 19 UTC: `(j=90, i=92)`, lat −31,441°, lon −68,484°
(al norte/oeste de ECOHUMUS). Variables: lluvia acumulada `RAINNC` (máximo del dominio y
valor en el punto), máximo de |w| en la columna del punto y en el dominio, máximo de
`QCLOUD` en la columna del punto y en el dominio, y T2/viento a 10 m en el punto.
Fuente: `caso5/resultados/comparacion/diagnostico_7f_18a21.csv`, generado por
`caso5/scripts/diagnostico_7f_caso5.py` (solo lectura de wrfout).

| Hora UTC | T2 C (°C) | T2 A (°C) | T2 B (°C) | V10 C (m/s, dir°) | V10 A (m/s, dir°) | V10 B (m/s, dir°) | RAINNC pt C/A/B (mm) | RAINNC máx dom C/A/B (mm) | |w| máx col pt C/A/B (m/s) | |w| máx dom C/A/B (m/s) | QCLOUD máx col pt C/A/B (g/kg) | QCLOUD máx dom C/A/B (g/kg) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 18:00 | 34,46 | 33,23 | 33,03 | 4,14 (138°) | 4,98 (126°) | 3,96 (105°) | 0,00 / 0,00 / 0,00 | 16,84 / 17,83 / 17,77 | 0,27 / 0,84 / 1,30 | 17,46 / 18,33 / 17,64 | 0,00 / 0,31 / 0,38 | 3,19 / 3,56 / 3,14 |
| 19:00 | 34,85 | 17,10 | 18,66 | 4,34 (146°) | 14,40 (311°) | 13,22 (157°) | 0,00 / 8,52 / 10,82 | 21,24 / 30,52 / 21,49 | 0,35 / 6,69 / 1,50 | 25,40 / 39,33 / 33,25 | 0,00 / 0,35 / 0,00 | 3,05 / 3,40 / 3,72 |
| 20:00 | 35,20 | 24,19 | 28,99 | 5,82 (160°) | 8,42 (141°) | 0,84 (32°) | 0,00 / 14,13 / 14,57 | 27,02 / 31,38 / 27,63 | 1,07 / 1,81 / 0,82 | 22,52 / 25,80 / 32,32 | 0,00 / 0,00 / 0,00 | 2,96 / 3,51 / 3,69 |
| 21:00 | 34,49 | 28,20 | 28,42 | 3,86 (148°) | 4,34 (182°) | 7,06 (168°) | 0,00 / 14,13 / 14,57 | 29,28 / 47,91 / 43,21 | 0,68 / 0,77 / 0,37 | 26,71 / 28,67 / 21,54 | 0,00 / 0,37 / 0,00 | 3,60 / 3,38 / 3,75 |

Hechos observados en este punto (sin atribución de causa):

- A las 19 UTC el punto muestra un enfriamiento muy fuerte en A y B (−17,75 °C y −16,19 °C
  respecto de C en T2) y, simultáneamente, `RAINNC` acumulada en el punto pasa de ~0 mm en C
  a 8,52 mm (A) y 10,82 mm (B), mientras C sigue en 0,00 mm en ese punto.
- A las 19 UTC el viento a 10 m en el punto cambia respecto de C (C: 4,34 m/s de 146°; A:
  14,40 m/s de 311°; B: 13,22 m/s de 157°) y el máximo de |w| en la columna del punto sube
  (C 0,35 m/s; A 6,69 m/s; B 1,50 m/s). El máximo de |w| en el dominio también es mayor en A/B
  (39,33 / 33,25 m/s) que en C (25,40 m/s) a esa hora.
- `QCLOUD` máximo en la columna del punto es 0 en C en 18–21 UTC, y toma valores pequeños
  pero no nulos en A/B en algunos pasos (p. ej. 0,31–0,38 g/kg a las 18 UTC; 0,35 g/kg en A a
  las 19 UTC; 0,37 g/kg en A a las 21 UTC). El máximo de `QCLOUD` en el dominio es del mismo
  orden en los tres brazos (~3,0–3,8 g/kg).
- A las 20–21 UTC la diferencia de T2 en el punto se reduce respecto de 19 UTC (A−C: −11,01 y
  −6,29 °C; B−C: −6,21 y −6,07 °C) y `RAINNC` en el punto queda estacionaria en ~14,13 mm (A)
  y ~14,57 mm (B).

Las estaciones ECOHUMUS, INTA_SANMARTIN y ULLUM_EMBALSE (UMEL) registraron **0 mm de
lluvia el 01/12** (`caso5/resultados/analisis_0104.md`, tabla de resumen por estación).
Ninguna estación observa exactamente el punto analizado (31,441° S, 68,484° O): las
más cercanas del entorno son ECOHUMUS (−31,65, −68,30) y PUNTA_NEGRA, y el punto queda
entre coberturas de superficie, sin un registro puntual de lluvia que permita confirmar
o descartar el desarrollo convectivo simulado en A/B.

Estos hechos son consistentes con una celda/estructura convectiva o de precipitación
resuelta en A/B cerca de este punto, ausente en C en ese lugar y hora; **no alcanzan para
atribuir causalmente** el adelanto de la caída en ECOHUMUS al nudging (se necesitaría un
experimento de sensibilidad dedicado).

## 8. Configuración del nudging

Configuración usada en los brazos con asimilación (A y B; C tiene `obs_nudge_opt=0`).
Fuente: `caso5/resultados/A/namelist_nudged.input` y `caso5/resultados/B/namelist_nudged.input`
(idénticos en la sección `&fdda`).

| Parámetro | Valor | Significado práctico |
|---|---:|---|
| `obs_nudge_opt` | 1 | Nudging por observaciones activado (dominio d01) |
| `grid_fdda` | 0 | Sin análisis nudging de grilla |
| `obs_nudge_wind` / `temp` / `mois` | 1 / 1 / 1 | Se asimilan viento, temperatura y humedad |
| `obs_coef_wind` / `temp` / `mois` | 0.0001 / 0.0001 / 0.0001 | Coeficiente de relajación (s⁻¹) |
| `obs_rinxy` | 50.0 | Radio de influencia horizontal (km) |
| `obs_twindo` | 1.0 | Semiventana temporal (h; ventana total ±1 h alrededor de la hora de la obs) |
| `obs_sfcfacr` / `obs_sfcfact` | 2.0 / 1.0 | Factor de escala de superficie (radio/tiempo) |
| `obs_no_pbl_nudge_uv/t/q` | 0 / 0 / 0 | Se permite nudging también dentro de la PBL |
| `obs_ionf` | 1 | Frecuencia de ingreso de obs (cada paso de obs) |
| `obs_npfi` | 30 | Pasos de inyección por obs |
| `obs_ipf_in4dob` | .true. | Uso de `IN4DOB` para ingestión |
| `max_obs` / `obs_prt_max` | 10000 / 100 | Límite de obs y de impresión |
| `fdda_end` | 720 | Fin del nudging (min), = 12 h de asimilación |
| `auxinput11_interval_m` | 30 | Intervalo de lectura de `OBS_DOMAIN101` (min) |
| `auxinput11_end_h` | 12 | Fin de lectura del archivo de obs (h) |
| `gfdda_end_h` | 36 | Fin de grid-FDDA (h); parámetro presente aunque `grid_fdda=0` |

**Presión:** no hay nudging de presión activado: la opción `obs_nudge_pstr` no está definida
en el namelist y queda con su valor por defecto 0; solo se asimilan viento, temperatura y
humedad. La presión de superficie entra como observación en `OBS_DOMAIN101` pero no tiene
coeficiente de nudging en esta configuración.

**Confirmación `gfdda_end_h` y `grid_fdda` en los casos 1 a 4 (namelists nudged, corridas
prod4km):**

| Caso | Namelist nudged | `grid_fdda` | `gfdda_end_h` |
|---|---|---:|---:|
| 1 | `outputs/runs/2026-07-31_0000z/caso1_zonda__prod4km/nudged/namelist.input` | 0 | 36 |
| 2 | `outputs/runs/2026-01-01_0000z/caso2_calor__prod4km/nudged/namelist.input` | 0 | 36 |
| 3 | `outputs/runs/2026-05-16_0000z/caso3_frentefrio__prod4km/nudged/namelist.input` | 0 | 36 |
| 4 | `outputs/runs/2026-09-24_0000z/sanjuan_0924__prod4km/nudged/namelist.input` | 0 | 36 |

Los cuatro tienen la misma configuración FDDA que el Caso 5. El render del Caso 5
(`caso5/scripts/render_namelists_caso5.py`) fija `gfdda_end_h = 36` (el template base
`config/namelist.input.template` tiene `gfdda_end_h = 12`, pero no es el usado por
estas corridas).

## 9. Pendientes

- **Experimento de sensibilidad:** corridas de 12 h con B sin viento y B solo viento,
  para separar la contribución de cada variable al adelanto de la caída en ECOHUMUS.
- **Respaldo de wrfout en segundo medio:** pendiente de la definición del usuario;
  no se movió ni borró ningún `wrfout`.
- **Contraste con observaciones remotas:** comparar con imágenes satelitales o de radar
  si hay disponibles para el 01/12 entre 18 y 21 UTC.
