# Instrucciones: Caso 5 a 4 km (Valle del Tulum, 01/12/2026)

> **Actualización 04/12/2026 (prevalece sobre lo siguiente):** por cobertura de
> INTA_POCITO, el caso pasa a **t0 = 2026-12-02 00:00 UTC** (arranque 2026-12-01 12:00,
> fin 2026-12-03 00:00), evento `frente_viento_sur` (frente del 01/12 21:35–22:15 UTC).
> **A** asimila las 8 estaciones con datos, incluida INTA_POCITO; **B** asimila ECOHUMUS,
> INTA_POCITO e INTA_SANMARTIN. El usuario autorizó asimilar POCITO (39,3 %) e
> INTA_SANMARTIN (47,6 %) por debajo del 70 %, documentando que después de las 21:50 UTC
> B depende solo de ECOHUMUS. Los directorios son
> `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/` y
> `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum/`. Ver `01_diseno.md`.

Sos un agente en la PC Linux con WRF. Ejecutá el Caso 5 en la rama `prod4km` del repositorio
wrf-modular-V1. Todo lo que documentes va en `caso5/` (raíz del repo). Guardá este texto como
`caso5/03_instrucciones_agente.md`, reemplazando la versión anterior.

## Objetivo
Medir si el pronóstico en el Valle del Tulum cambia al asimilar solo estaciones del valle.

| Corrida | Asimila |
|---|---|
| C (control) | Nada |
| A | Todas las estaciones con datos |
| B | INTA_POCITO, ECOHUMUS, INTA_SANMARTIN |

- Misma configuración que los casos 2, 3 y 4 de prod4km: 4 km, 141x200, GFS 0.25°, física operativa. No cambies namelists ni coeficientes.
- Arranque 2026-11-30_12:00:00; t0 = 2026-12-01 00:00 UTC; fin 2026-12-02_00:00:00; run_hours 36; evaluación +1 a +24 h.
- Sin hold-out. C es único: A y B comparten el mismo control.

## Reglas
- Quedate en `prod4km`. No uses `git add -A`, `git clean`, `git stash` ni `git checkout .`: hay cambios locales y miles de archivos sin seguimiento que no son de este caso.
- No modifiques ni borres resultados ni scripts de los casos 1 a 4. Si necesitás adaptar un script de `scripts/prod4km/` (hoy fijados al Caso 1), copialo con nombre nuevo.
- No imprimas ni copies `.env`.
- Una sola corrida de WRF a la vez. Antes de cada lanzamiento verificá que no haya otro `wrf.exe` activo (por ejemplo, la ejecución diaria).
- Si algún control falla, detenete y reportá. No lo esquives con `--skip-preflight`.
- No hagas commit ni push sin permiso del usuario. Cuando lo dé, incluí solo `caso5/`, `config/casos_oficiales.json`, `scripts/analisis/compara_tulum.py` y lo que hayas creado para el Caso 5.

## 1. Preparación
1. `git apply --check caso5/caso5_tulum.patch`. Si pasa, `git apply caso5/caso5_tulum.patch` (sin commit).
2. Si falla, aplicá solo lo necesario a mano: la definición del caso en `config/casos_oficiales.json` (id `caso5_tormenta`, fecha 2026-12-01, t0 2026-12-01T00:00:00Z, evento `calor_tormenta`) y `scripts/analisis/compara_tulum.py`. Reportá qué falló.
3. El cambio de `--estaciones` en `pipeline_wrf.py` es del flujo a 15 km: no se usa acá. Si choca con la rama, omitilo.
4. Verificá espacio libre (mínimo 50 GB), WPS_GEOG y las rutas de WRF/WPS.

## 2. Observaciones (primero)
1. `python -m src.casos.run_casos --solo 5 --dry-run`. Debe descargar los CSV de EcoWitt del 30/11 y 01/12 y confirmar GFS. Guardá una copia.
2. Mostrá la cobertura de INTA_POCITO, ECOHUMUS e INTA_SANMARTIN (temp, humedad, viento, presión) en asimilación (30/11 12 UTC a 01/12 00 UTC; unos 145 registros por variable) y en pronóstico (01/12 00 UTC a 02/12 00 UTC; unos 288).
3. Detenete y consultá si POCITO o ECOHUMUS tienen menos del 70 % en alguna ventana. Si INTA_SANMARTIN no tiene temp/humedad/viento, seguí y anotalo.
4. Generá `data/raw/obs_flat_20261201.json` con el mismo método de los casos anteriores.

## 3. Reproducir el procedimiento de prod4km
1. Leé las bitácoras y `informes/estado_prod4km.json` de los casos 2, 3 y 4 en prod4km, el `git log` de esos commits y `scripts/prod4km/`.
2. Armá, con nombres nuevos, la secuencia equivalente para el Caso 5: renderizar namelists, WPS, real, control, nudged, validación. Reportá al usuario los pasos y los scripts antes de lanzar WRF.
3. Directorios: `outputs/runs/2026-12-01_0000z/caso5_tormenta__prod4km/` (control y nudged A) y `outputs/runs/2026-12-01_0000z/caso5_tormenta__prod4km_tulum/` (nudged B).
4. Verificá con `scripts/prod4km/check_namelists.py` y el preflight. En los namelists con nudging debe figurar `auxinput11_end_h = 12`, que cubre `fdda_end = 720`.

## 4. Corridas (secuenciales)
1. Control (C), con `nohup` y `scripts/prod4km/monitor_timing.py`.
2. Nudged A con el `OBS_DOMAIN101` de todas las estaciones.
3. Nudged B: generá su `OBS_DOMAIN101` filtrando el de A, conservando solo los bloques cuya estación sea una de las tres. Verificá que no haya otras estaciones y que sea un subconjunto exacto del de A. El resto de B es idéntico a A, con el mismo control.
4. Control de calidad de A y B: en `rsl.out.*` confirmá que WRF leyó observaciones durante toda la ventana de 12 h (diagnósticos IN4DOB/NUDOB). Si dejan de leerse a las 6 h, detenete y reportá.

## 5. Validación y comparación
1. Validá A y B con el mismo procedimiento de los casos anteriores (`src/validacion/valida_wrf_cli.py`, +1 a +24 h).
2. `scripts/analisis/compara_tulum.py` espera nombres de carpeta del flujo de 15 km. Agregale opciones `--dir-a` y `--dir-b` (cambio mínimo) o adaptalo, y confirmá que `errores_largo.csv` tenga las columnas `horizonte_h, estacion, variable, obs, nudged, control`. Como el control es el mismo, el chequeo de diferencia entre controles no aplica.
3. Compará solo en las tres estaciones del Tulum; principal: temperatura y humedad, +1 a +6 h y +1 a +24 h.

## 6. Documentación en `caso5/`
Hacelo aunque una etapa falle, anotando hasta dónde llegaste.
- Actualizá `README.md` (estado e historial) y `01_diseno.md` (4 km: dominio 141x200, dx 4000).
- `resultados/`: `datos/` (CSV de observaciones), `A/` y `B/` (errores_largo.csv, tabla_evolutiva.json, namelists, preflight, `input/OBS_DOMAIN101`), `logs/` (revisá que no contengan claves), `comparacion/`, y la ruta de los `wrfout` (no se copian).
- `resultados/informe_final.md` con el punto 7.

## 7. Reporte al usuario
1. Commit y rama usados, y fecha y duración de cada corrida.
2. Cobertura de datos por estación.
3. Resultado del control de lectura de observaciones.
4. Tabla de RMSE de C, A y B, y mejora de A y B, en las tres estaciones.
5. Lectura breve, centrada en temperatura y humedad. B mejor que A: las otras estaciones perjudicaban al valle. B similar a A: la mejora en el valle viene de las estaciones locales. B peor que A: las otras estaciones aportaban información útil.
6. Aclarar que es un solo evento y pocas estaciones (descriptivo), y que las tormentas locales se representan mal: no usar lluvia ni ráfagas como criterio.
