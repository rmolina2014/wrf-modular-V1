# Informe final — Caso 5 (parcial)

**Fecha del informe:** 04/12/2026
**Estado:** detenido antes de lanzar WRF. No hay resultados de C, A ni B.

## 1. Rama, commit y corridas

- Rama: `prod4km`.
- Commit: `459db8e` (`prod4km: repetición caso 2 con binario PHASE4_ETAPA3 (rebin)`).
- Parche `caso5_tulum.patch`: aplicado en el working tree, sin commit.
- Corridas WRF: **ninguna**. No se ejecutó `wrf.exe` ni `real.exe`.
- Fecha y duración de corridas: no aplica.

## 2. Cobertura de observaciones

Ventana de asimilación: 30/11/2026 12 UTC a 01/12/2026 00 UTC (145 registros esperados por
variable a 5 min). Ventana de pronóstico: 01/12/2026 00 UTC a 02/12/2026 00 UTC (288 esperados).

| Ventana | Estación | temp | humedad | viento | presión |
|---|---|---:|---:|---:|---:|
| Asimilación | INTA_POCITO | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| Asimilación | ECOHUMUS | 144 (99,3 %) | 144 (99,3 %) | 144 (99,3 %) | 144 (99,3 %) |
| Asimilación | INTA_SANMARTIN | 120 (82,8 %) | 120 (82,8 %) | 120 (82,8 %) | 144 (99,3 %) |
| Asimilación | Resto (CARACOLES, CUESTA_Viento, PUNTA_NEGRA, ULLUM_EMBALSE, VALLE_FERTIL) | 141–144 | 141–144 | 141–144 | 141–144 |
| Pronóstico | INTA_POCITO | 57 (19,8 %) | 57 (19,8 %) | 57 (19,8 %) | 57 (19,8 %) |
| Pronóstico | ECOHUMUS | 288 (100 %) | 288 (100 %) | 288 (100 %) | 288 (100 %) |
| Pronóstico | INTA_SANMARTIN | 181 (62,8 %) | 181 (62,8 %) | 181 (62,8 %) | 228 (79,2 %) |

El dry-run global pasó porque la ventana tiene 988 registros y 7 estaciones, por encima de los
mínimos `obs_min_registros = 60` y `obs_min_estaciones = 3`. El problema es específico de
INTA_POCITO.

### Detalle de INTA_POCITO

En el crudo hay un único registro el 30/11 a las 06:00 (fuera de la ventana de asimilación) y
el siguiente bloque empieza el 01/12 a las 14:40. Todo el intervalo 30/11 12 UTC a 01/12 00 UTC
queda vacío. La descarga se reintentó sin cambios. En los últimos 30 días hay 11 días sin datos
y solo 2 días ≥ 70 % (02 y 03/12); mediana 1,4 %, media 17,0 %. No es un problema de huso
horario (`hora_unix` y `fecha_hora` están en UTC). Detalle en
`resultados/datos/pocito_cobertura_30d.csv`.

### Diseño adoptado

- **C:** sin asimilación.
- **A:** las 7 estaciones con datos en asimilación (todas menos INTA_POCITO).
- **B:** ECOHUMUS e INTA_SANMARTIN.
- **INTA_POCITO:** no se asimila en ninguna corrida; se reporta aparte con su `n` (57 registros
  en pronóstico). La comparación C/A/B se restringe a horas y estaciones con observación en las
  tres corridas (ECOHUMUS e INTA_SANMARTIN).

## 3. Control de lectura de observaciones

No ejecutado: no hubo corridas. Cuando se ejecuten A y B hay que verificar en `rsl.out.*` que
las lecturas IN4DOB/NUDOB lleguen hasta `xtime = 720 min`; los casos 2, 3 y 4 de `prod4km`
muestran ese patrón (`sin_lecturas_obs_despues = true`, `ok = true`).

## 4. RMSE de C, A y B

No disponible. No se ejecutó WRF.

## 5. Lectura

No hay lectura de resultados. El criterio ya está fijado en `01_diseno.md`:
B mejor que A → las otras estaciones perjudicaban al valle; B similar a A → la mejora viene de
las estaciones locales; B peor que A → las otras estaciones aportaban información útil.

## 6. Bloqueos y decisión pendiente

1. **INTA_POCITO con 0 % en asimilación.** Se reintentó la descarga y no se recuperó
   (11 de los últimos 30 días sin datos; solo 2 días ≥ 70 %). Se adopta el diseño de respaldo:
   A con las 7 estaciones con datos, B con ECOHUMUS e INTA_SANMARTIN, y POCITO fuera de A/B,
   reportado aparte con su `n`.
2. **Espacio libre insuficiente:** 37 GB disponibles frente al mínimo pedido de 50 GB. La
   estimación de C+A+B más GFS con 30 % de margen es ~21 GB, así que el faltante es contra el
   mínimo de seguridad. Hay que liberar al menos 13 GB antes de lanzar, midiendo y pidiendo
   permiso antes de mover nada.
3. **INTA_SANMARTIN con 62,8 % de temp/humedad/viento en pronóstico**, aunque sí tiene datos.
   Se debe anotar en la interpretación.

## 7. Limitaciones

- Un solo evento y pocas estaciones: resultado descriptivo.
- Las estaciones que validan también se asimilan: independencia temporal, no espacial.
- Las tormentas locales y las ráfagas se representan mal: no usar lluvia ni ráfagas como
  criterio de éxito.
