# Diseño del experimento

## Objetivo

Medir cómo cambia el pronóstico en el Valle del Tulum (31°39′34″S 68°25′23″O) cuando se
asimilan solo estaciones del valle, sin las de mayor altura.

## Fecha y evento

01/12/2026: calor (máxima pronosticada de 32 °C), tormentas y viento sur. Se informó lluvia
intensa y granizo en Carpintería (Pocito):
https://www.diariodecuyo.com.ar/san-juan/fuerte-tormenta-lluvia-rafagas-viento-y-granizo-azoto-pocito-y-sarmiento-los-videos-del-temporal-n6590126

Se descartó el 19/11/2026 porque INTA_POCITO no tiene datos en la ventana de asimilación.

## Corridas

| Corrida | Asimila | Directorio |
|---|---|---|
| C (control) | Nada | `outputs/runs/2026-12-01_0000z/caso5_tormenta__prod4km/control` |
| A | Todas las estaciones con datos (7): CARACOLES, CUESTA_Viento, ECOHUMUS, INTA_SANMARTIN, PUNTA_NEGRA, ULLUM_EMBALSE, VALLE_FERTIL | `outputs/runs/2026-12-01_0000z/caso5_tormenta__prod4km/nudged` |
| B | ECOHUMUS e INTA_SANMARTIN | `outputs/runs/2026-12-01_0000z/caso5_tormenta__prod4km_tulum/nudged` |

A y B comparten el mismo control C. No hay hold-out.

### Diseño de respaldo por INTA_POCITO

INTA_POCITO no tiene datos en la ventana de asimilación (0 %) y solo 19,8 % en pronóstico.
Se reintentó la descarga y no se recuperó. Por eso:

- **A** usa todas las estaciones que sí tienen datos: las 7 de la tabla, sin POCITO.
- **B** usa solo ECOHUMUS e INTA_SANMARTIN, el subconjunto del valle con datos.
- **POCITO no se asimila en ninguna corrida** y se reporta aparte, informando su `n`.
- La comparación C/A/B se hace **solo en horas y estaciones con observación en las tres
  corridas**. Para POCITO se informa su cobertura (57 registros en pronóstico) sin compararla
  como si hubiera sido asimilada.

## Configuración común (4 km, prod4km)

- Dominio único de 4 km: `e_we = 141`, `e_sn = 200`, `dx = dy = 4000 m`, `e_vert = 35`.
- GFS 0.25°, `num_metgrid_levels = 34`.
- Física operativa idéntica a los casos 2, 3 y 4 de `prod4km`; no se cambian namelists ni
  coeficientes.
- Arranque: 2026-11-30 12:00 UTC.
- t0 (fin de asimilación): 2026-12-01 00:00 UTC.
- Fin: 2026-12-02 00:00 UTC; `run_hours = 36`.
- Asimilación: 30/11 12 UTC a 01/12 00 UTC (12 h); `fdda_end = 720 min`.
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

Se evalúan principalmente temperatura y humedad. La comparación se hace solo en las tres
estaciones del Tulum (ECOHUMUS, INTA_POCITO e INTA_SANMARTIN), pero POCITO se informa aparte:
no se asimila en A ni en B y solo tiene 57 registros en pronóstico, así que no entra en la
comparación principal. La comparación C/A/B se restringe a horas y estaciones con observación
en las tres corridas (ECOHUMUS e INTA_SANMARTIN).

## Limitaciones

- Un solo evento y muy pocas estaciones: resultado descriptivo.
- Las estaciones que validan también se asimilan: la independencia es temporal, no espacial.
- A 4 km la topografía mejora respecto de 15 km, pero las tormentas locales y las ráfagas
  siguen representándose mal: no usar lluvia ni ráfagas como criterio.
