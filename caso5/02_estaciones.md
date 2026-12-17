# Estaciones

Distancia en línea recta al centro del Valle del Tulum (31°39′34″S 68°25′23″O).
Cobertura calculada para **t0 = 2026-12-02 00 UTC** (ver
`resultados/datos/cobertura_t0_0102_03.csv` y `resultados/datos/obs_domain101_caso5.csv`).

| Estación | Latitud | Longitud | Altitud (m) | Distancia (km) | Asim. temp/hum/viento | Asim. presión | Pron. temp | En A | En B |
|---|---|---|---:|---:|---|---:|---:|:---:|:---:|
| ECOHUMUS | -31.65 | -68.3 | 600 | 11.7 | 144/145 (99,3 %) | 144/145 (99,3 %) | 288/288 (100 %) | Sí | Sí |
| INTA_POCITO | -31.65 | -68.5833 | 615 | 15.2 | 57/145 (39,3 %) | 57/145 (39,3 %) | 178/288 (61,8 %) | Sí | Sí |
| INTA_SANMARTIN | -31.5 | -68.25 | 600 | 24.1 | 69/145 (47,6 %) | 115/145 (79,3 %) | 95/288 (33,0 %) | Sí | Sí |
| ULLUM_EMBALSE | -31.4667 | -68.6667 | 768 | 31.5 | 144/145 (99,3 %) | 144/145 (99,3 %) | 288/288 (100 %) | Sí | No |
| PUNTA_NEGRA | -31.5192 | -68.8178 | 800 | 40.5 | 139/145 (95,9 %) | 139/145 (95,9 %) | 261/288 (90,6 %) | Sí | No |
| CARACOLES | -31.5194 | -68.9851 | 942 | 55.5 | 144/145 (99,3 %) | 144/145 (99,3 %) | 288/288 (100 %) | Sí | No |
| VALLE_FERTIL | -30.6335 | -67.4682 | 900 | 145.8 | 144/145 (99,3 %) | 144/145 (99,3 %) | 288/288 (100 %) | Sí | No |
| CUESTA_Viento | -30.1833 | -69.0667 | 1530 | 175.2 | 144/145 (99,3 %) | 144/145 (99,3 %) | 288/288 (100 %) | Sí | No |

Fuente: `config/estaciones.json` y `caso5/resultados/datos/cobertura_t0_0102_03.csv`.
Varias coordenadas y altitudes parecen redondeadas: verificarlas antes de publicarlas.

## Selección para el Caso 5

- **A (todas con datos):** las 8 estaciones de la tabla, incluida INTA_POCITO. Cubre
  1.031 bloques en la ventana de asimilación (01/12 12:00 a 02/12 00:00 UTC).
- **B (valle):** ECOHUMUS, INTA_POCITO e INTA_SANMARTIN. Cubre 316 bloques y es un
  subconjunto exacto de A.
- **C:** control sin asimilación.

A y B comparten el mismo control C y no hay hold-out. El archivo `OBS_DOMAIN101` de B se
generó filtrando las tres estaciones desde la misma fuente que A
(`caso5/scripts/genera_obs_caso5.py`), no recortando el archivo de A, y luego se verificó
bloque por bloque que `B ⊂ A`.

## Cobertura parcial (autorizada por el usuario)

El usuario autorizó asimilar POCITO (39,3 %) e INTA_SANMARTIN (47,6 %) por debajo del umbral
del 70 %. Es importante porque:

- **INTA_POCITO** empieza a las 14:40 UTC (faltan 12:00–14:35) y tiene un hueco de 19:20 a
  21:30 UTC; su último dato es 21:50 UTC. En pronóstico su hueco va de 21:50 UTC del 01/12 a
  08:55 UTC del 02/12.
- **INTA_SANMARTIN** tiene temperatura/humedad/viento hasta 21:40 UTC (69 registros) y presión
  hasta 23:55 UTC (115 registros). En pronóstico sufre un hueco de 18:30 UTC del 01/12 a
  11:45 UTC del 02/12 y otro de 13:10 a 15:30 UTC del 02/12.
- **Después de las 21:50 UTC, B depende solo de ECOHUMUS.** Justo en el pasaje del frente
  (21:35–22:15 UTC) POCITO y SANMARTIN ya no aportan datos; B no puede corregir el frente con
  las tres estaciones del valle.

Detalle de POCITO en `resultados/datos/pocito_cobertura_30d.csv` y
`resultados/datos/pocito_verificacion_resumen.json`. Detalle de los bloques generados en
`resultados/datos/obs_domain101_caso5.csv` y `.json`.
