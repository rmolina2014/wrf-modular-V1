# Diseño del experimento

## Objetivo

Medir cómo cambia el pronóstico en el Valle del Tulum (31°39′34″S 68°25′23″O) cuando se
asimilan solo estaciones del valle, sin las de mayor altura y sin las de fuera del valle.

## Fecha y evento

**t0 = 2026-12-02 00:00 UTC.** El evento es el pasaje de un frente de viento sur el
**01/12/2026 entre 21:35 y 22:15 UTC** (18:35–19:15 local), documentado en
`resultados/analisis_0104.md`:

- ECOHUMUS: caída de 33,6 a 27,4 °C en 1 h (−6,2 °C), viento medio 16,0 km/h y ráfaga de
  40,3 km/h.
- ULLUM_EMBALSE: ráfaga de 62,3 km/h.
- Sin lluvia en las estaciones del valle. La lluvia del 02/12 se concentró en VALLE_FERTIL
  (23,9 mm), fuera del valle.

Se descartó t0 = 01/12 00 UTC porque INTA_POCITO no tenía datos en esa ventana de asimilación
(0 %). Con t0 = 02/12 00 UTC el frente queda **dentro de la asimilación** (01/12 12 UTC a
02/12 00 UTC) y el pronóstico libre es post-frontal. Por eso la hora de caída de 5 °C en
ECOHUMUS se evalúa en la ventana de asimilación leyendo los `wrfout`, no en `errores_largo.csv`.

## Corridas

| Corrida | Asimila | Directorio |
|---|---|---|
| C (control) | Nada | `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/control` |
| A | Todas las estaciones con datos (8): CARACOLES, CUESTA_Viento, ECOHUMUS, INTA_POCITO, INTA_SANMARTIN, PUNTA_NEGRA, ULLUM_EMBALSE, VALLE_FERTIL | `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/nudged` |
| B | ECOHUMUS, INTA_POCITO e INTA_SANMARTIN | `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum/nudged` |

A y B comparten el mismo control C. No hay hold-out. Los archivos `OBS_DOMAIN101` de A y B ya
están generados en `resultados/A/input/` y `resultados/B/input/`; B es un subconjunto exacto
de A (verificado bloque por bloque).

B usa el mismo dominio, los mismos `met_em` y el mismo `wrfinput_d01`/`wrfbdy_d01` que A
(se generan una sola vez en `caso5_frente__prod4km`); solo cambia el `OBS_DOMAIN101`. Por eso
`orchestrate_caso5.py` corre WPS y `real.exe` una vez y luego lanza C → A → B en secuencia.

### Cobertura limitada de INTA_POCITO e INTA_SANMARTIN

El usuario autorizó asimilar POCITO (39,3 % en asimilación) e INTA_SANMARTIN (47,6 % en
temperatura/humedad/viento) por debajo del umbral del 70 %, para que B contenga las tres
estaciones del Tulum. Consecuencias que deben quedar explícitas en la lectura:

- INTA_POCITO aporta 57/145 registros en asimilación (14:40 a 21:50 UTC) y 178/288 en
  pronóstico (61,8 %).
- INTA_SANMARTIN aporta 69/145 en temperatura/humedad/viento (47,6 %) y 115/145 en presión
  (79,3 %) en asimilación; en pronóstico 95/288 (33,0 %) y 117/288 (40,6 %).
- **Después de las 21:50 UTC, B depende solo de ECOHUMUS:** POCITO termina a las 21:50 y
  SANMARTIN a las 21:40. Justo en el horario del frente, B no tiene información de las otras
  dos estaciones.

## Configuración común (4 km, prod4km)

- Dominio único de 4 km: `e_we = 141`, `e_sn = 200`, `dx = dy = 4000 m`, `e_vert = 35`.
- GFS 0.25°, `num_metgrid_levels = 34`.
- Física operativa idéntica a los casos 2, 3 y 4 de `prod4km`; no se cambian namelists ni
  coeficientes.
- Arranque: 2026-12-01 12:00 UTC.
- t0 (fin de asimilación): 2026-12-02 00:00 UTC.
- Fin: 2026-12-03 00:00 UTC; `run_hours = 36`.
- Asimilación: 01/12 12 UTC a 02/12 00 UTC (12 h); `fdda_end = 720 min`.
- Los namelists con nudging deben declarar `auxinput11_end_h = 12`.
- Pronóstico libre y evaluación: +1 a +24 h (principal +1 a +6 h y +1 a +24 h).
- Coeficientes de nudging (viento, temperatura, humedad): 0,0001.
- Entre A y B solo cambian las estaciones asimiladas (se filtra `OBS_DOMAIN101`).

## Criterio de lectura (fijado antes de ver resultados)

| Resultado | Lectura |
|---|---|
| B mejor que A | Las otras estaciones perjudicaban al valle |
| B similar a A | La mejora en el valle viene de las estaciones locales |
| B peor que A | Las otras estaciones aportaban información útil |

Se evalúan principalmente temperatura y humedad. La comparación se hace en las tres estaciones
del Tulum (ECOHUMUS, INTA_POCITO e INTA_SANMARTIN), restringida a horas y estaciones con
observación en las tres corridas. La cobertura desigual de POCITO y SANMARTIN se informa junto
con cada tabla (`n` por estación y tramo).

Además del RMSE, `scripts/analisis/compara_tulum.py` calcula la **hora en que Control, A y B
bajan 5 °C en ECOHUMUS** y la compara con la observada (21:00 → 22:00 UTC, −6,2 °C).

## Limitaciones

- Un solo evento y muy pocas estaciones: resultado descriptivo.
- Las estaciones que validan también se asimilan: la independencia es temporal, no espacial.
- POCITO y SANMARTIN tienen cobertura parcial y B queda sostenida solo por ECOHUMUS después de
  las 21:50 UTC; no se puede atribuir a las tres estaciones por igual.
- El frente ocurre antes de t0: el pronóstico libre (+1 a +24 h) evalúa la condición
  post-frontal, no el pasaje del frente. La hora de caída de 5 °C se mide en la asimilación.
- A 4 km la topografía mejora respecto de 15 km, pero las tormentas locales y las ráfagas
  siguen representándose mal: no usar lluvia ni ráfagas como criterio.
