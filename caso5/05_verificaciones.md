# Verificaciones (04/12/2026, sin ejecutar WRF)

## Probado

- Rama `prod4km`, HEAD `459db8e`, sin `add` ni commit.
- `git apply --check caso5/caso5_tulum.patch` → exit 0.
- `git apply caso5/caso5_tulum.patch` → exit 0. Toca 3 archivos:
  `config/casos_oficiales.json`, `pipeline_wrf.py` y `scripts/analisis/compara_tulum.py`.
  El cambio de `--estaciones` en `pipeline_wrf.py` corresponde al flujo de 15 km y no se usa
  en la secuencia `prod4km`; se aplicó porque no chocó con la rama.
- El Caso 5 quedó definido en `config/casos_oficiales.json`:
  `caso5_tormenta`, fecha 2026-12-01, t0 2026-12-01T00:00:00Z, evento `calor_tormenta`.
- `scripts/analisis/compara_tulum.py` compila (`py_compile`), pero todavía espera los nombres
  de carpeta del flujo de 15 km. Falta agregarle `--dir-a`/`--dir-b` antes de la comparación.
- `python -m src.casos.run_casos --solo 5 --dry-run` → exit 0.
  EcoWitt 30/11 y 01/12 descargados; GFS 30/11 12Z disponible en AWS.
  Resultado del dry-run: `obs dia=1963 ventana=988 estaciones=7`.
- `data/raw/obs_flat_20261201.json` generado con `run_casos.generar_obs_flat` desde
  `ecowitt_historico_20261201_ventana.csv`: 3.899 registros, 8 estaciones.
- Cobertura por estación calculada y guardada en `resultados/datos/cobertura_estaciones.csv`.
  En la ventana de asimilación 7 estaciones tienen datos (144/145); INTA_SANMARTIN tiene
  120/145 en temp/humedad/viento y 144/145 en presión. INTA_POCITO tiene 0/145.
- Verificación acotada de INTA_POCITO (`caso5/scripts/verifica_pocito.py`):
  - Reintento único de descarga para 30/11 y 01/12: `30/11 = 1 registro (06:00 UTC)`;
    `01/12 = 57 registros (14:40 a 21:50 UTC)`. No se recuperó el hueco de asimilación.
  - Los timestamps del crudo son UTC: `hora_unix` (epoch) y `fecha_hora` coinciden. El API
    consulta por día local ART (03:00 UTC a 02:55 UTC del día siguiente). No hay error de huso.
  - Los 30 días (05/11 a 04/12): 11 días sin datos, solo 2 días ≥ 70 % (02 y 03/12), mediana
    1,4 %, media 17,0 %. Detalle en `resultados/datos/pocito_cobertura_30d.csv`.
- Entorno: WPS_GEOG en `/home/pgich/wrf-operativo/datos/WPS_GEOG`; ejecutables en
  `/home/pgich/wrf-operativo/ejecutables/WRF_casos_24h` y `/home/pgich/Build_WRF/WPS`.
- No había procesos `wrf.exe`, `real.exe`, `geogrid.exe`, `ungrib.exe` ni `metgrid.exe`
  activos al momento de verificar.

## Tamaño de un caso `prod4km` y espacio

Medido sobre casos 1 a 4 completos (`du -sh`):

| Componente | Tamaño típico |
|---|---:|
| WPS | ~0,22 GB |
| `real` | ~0,07 GB |
| `control` | ~1,25–1,35 GB |
| `nudged` | ~1,25–1,35 GB |
| **Total por caso (control + nudged)** | **~2,6–2,8 GB** |

Estimación del Caso 5:

| Ítem | GB |
|---|---:|
| C + A en `caso5_tormenta__prod4km` | ~2,8 |
| B en `caso5_tormenta__prod4km_tulum` (WPS + real + nudged; comparte C) | ~1,6 |
| GFS 30/11 12Z + 01/12 00Z (~5,7 GB por fecha) | ~11,5 |
| **Subtotal** | **~15,9** |
| **Con 30 % de margen** | **~20,7** |

El disco tiene **37 GB libres** (491 GB totales, 429 GB usados, 93 %). Alcanza para la
estimación con margen, pero queda por debajo del mínimo operativo pedido de **50 GB**. Faltan
al menos **13 GB** para cumplir ese mínimo.

## Falló / bloquea

1. **INTA_POCITO: 0 % en la ventana de asimilación** (30/11 12 UTC a 01/12 00 UTC) y 19,8 %
   en pronóstico (57/288). Reintento de descarga sin cambios; 11 de los últimos 30 días sin
   datos. Se aplica el diseño de respaldo: A con las 7 estaciones con datos y B con ECOHUMUS
   e INTA_SANMARTIN; POCITO se reporta aparte y no se asimila.
2. **Espacio libre: 37 GB**, por debajo del mínimo pedido de 50 GB. La corrida estimada con
   margen necesita ~21 GB, así que el faltante es contra el mínimo de seguridad, no contra la
   estimación. Hay que liberar al menos 13 GB antes de lanzar.
3. **INTA_SANMARTIN:** 82,8 % de temp/humedad/viento en asimilación (120/145) y 62,8 % en
   pronóstico (181/288); presión 100 % y 79,2 %. Tiene las variables, pero con huecos; se debe
   anotar al interpretar.

## Análisis EcoWitt 01–04/12/2026 (sin WRF)

Se descargaron los días 02/12 y 03/12 y se analizó la ventana 01/12 00 UTC a 04/12 00 UTC.
Resultados en `resultados/analisis_0104.md`, series por estación en
`resultados/datos/series_horarias/` y cobertura en `resultados/datos/cobertura_t0_0102_03.csv`.

- **Frente:** pasó el 01/12 entre 21:35 y 22:15 UTC (18:35–19:15 local). ECOHUMUS: ráfaga
  40,3 km/h, viento medio 16,0 km/h y caída de 33,6 a 27,4 °C en 1 h (−6,2 °C). ULLUM_EMBALSE
  registró 62,3 km/h. La red acompaña con caídas de 3,3–4,7 °C entre 23 y 01 UTC.
- **INTA_SANMARTIN no resuelve el frente:** pierde datos a las 18:35 UTC del 01/12 y vuelve a
  las 11:05 UTC del 02/12; además tiene un hueco 13:10–15:30 UTC del 02/12. La caída total
  (~34,4 a 14,6 °C) es real, pero no hay hora exacta de pasaje.
- **POCITO:** tiene 214 registros el 02/12 y 250 el 03/12. La cobertura de asimilación sube a
  39,3 % para t0=02/12 y 99,3 % para t0=03/12. Su hueco 21:50–08:55 UTC tapa el frente del 01/12.
- **Cobertura de temperatura (asimilación / pronóstico):**
  - t0=01/12: POCITO 0,0 / 19,8 %; SANMARTIN 82,8 / 63,2 %; resto ~99–100 %.
  - t0=02/12: POCITO 39,3 / 61,8 %; SANMARTIN 47,6 / 33,0 %; resto ~96–100 %.
  - t0=03/12: POCITO 99,3 / 99,3 %; SANMARTIN 63,4 / 80,6 %; resto 86,9–100 %.
- **GFS:** los tres ciclos necesarios (30/11 12Z, 01/12 12Z y 02/12 12Z) están completos en AWS,
  ~6,9 GB cada uno (13 archivos, f000–f036 cada 3 h). Detalle en
  `resultados/datos/gfs_disponibilidad.csv`.

La elección de la fecha queda pendiente del usuario. Si se elige t0=02/12 o 03/12, POCITO sí
puede entrar en A/B; el diseño de respaldo de `01_diseno.md` aplica al caso t0=01/12.

## Falta

- Elegir la fecha (t0) con las tablas de frente y cobertura.
- Ajustar el diseño A/B a la fecha elegida (POCITO entra si hay datos en asimilación).
- Liberar al menos 13 GB para llegar al mínimo de 50 GB (medir y pedir permiso antes de mover).
- Preparar los scripts del Caso 5 con nombres nuevos a partir de `scripts/prod4km/`.
- Adaptar `compara_tulum.py` con `--dir-a`/`--dir-b` y la regla de horas/estaciones comunes.
- Renderizar namelists, WPS, real y preflight.
- Ejecutar C, A y B en forma secuencial (una sola corrida WRF a la vez).
- Verificar en `rsl.out.*` las lecturas IN4DOB/NUDOB hasta la hora 12.
- Validar y comparar; completar `resultados/informe_final.md`.
