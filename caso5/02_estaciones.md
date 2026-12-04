# Estaciones

Distancia en línea recta al centro del Valle del Tulum (31°39′34″S 68°25′23″O).

| Estación | Latitud | Longitud | Altitud (m) | Distancia (km) | Datos en asimilación | En A | En B |
|---|---|---|---|---|---|---|---|
| ECOHUMUS | -31.65 | -68.3 | 600 | 11.7 | Sí (144/145) | Sí | Sí |
| INTA_POCITO | -31.65 | -68.5833 | 615 | 15.2 | **No (0/145)** | No | No |
| INTA_SANMARTIN | -31.5 | -68.25 | 600 | 24.1 | Sí (120/145) | Sí | Sí |
| ULLUM_EMBALSE | -31.4667 | -68.6667 | 768 | 31.5 | Sí (144/145) | Sí | No |
| PUNTA_NEGRA | -31.5192 | -68.8178 | 800 | 40.5 | Sí (141/145) | Sí | No |
| CARACOLES | -31.5194 | -68.9851 | 942 | 55.5 | Sí (144/145) | Sí | No |
| VALLE_FERTIL | -30.6335 | -67.4682 | 900 | 145.8 | Sí (144/145) | Sí | No |
| CUESTA_Viento | -30.1833 | -69.0667 | 1530 | 175.2 | Sí (144/145) | Sí | No |

Fuente: `config/estaciones.json` del repositorio y `caso5/resultados/datos/cobertura_estaciones.csv`.
Varias coordenadas y altitudes parecen redondeadas: verificarlas antes de publicarlas.

## Selección para el Caso 5 (diseño de respaldo)

INTA_POCITO no se recuperó: la descarga se reintentó y sigue sin datos en la ventana de
asimilación (30/11 12 UTC a 01/12 00 UTC). Tampoco se asimila en ninguna corrida.

- **A (todas con datos):** CARACOLES, CUESTA_Viento, ECOHUMUS, INTA_SANMARTIN,
  PUNTA_NEGRA, ULLUM_EMBALSE y VALLE_FERTIL.
- **B (valle):** ECOHUMUS e INTA_SANMARTIN. Es el subconjunto del valle que sí tiene datos
  en la ventana de asimilación.
- **POCITO:** no entra en A ni en B. Se reporta aparte como validación parcial, indicando su
  `n` (57 registros en pronóstico, 0 en asimilación).

A y B comparten el mismo control C (sin asimilación) y no hay hold-out.

## Cobertura de INTA_POCITO

La descarga se reintentó el 04/12/2026 sin cambios: solo hay 1 registro el 30/11 (06:00 UTC,
fuera de la ventana) y el bloque siguiente empieza el 01/12 a las 14:40 UTC. En los últimos
30 días hay 11 días sin ningún dato y solo 2 días superan el 70 % de cobertura (02 y 03/12).
La mediana diaria es 1,4 % y la media 17,0 %. No es un problema de huso horario: `hora_unix`
y `fecha_hora` están en UTC y el API consulta por día local ART (03:00 UTC a 02:55 UTC del
día siguiente).

Detalle en `caso5/resultados/datos/pocito_cobertura_30d.csv` y
`caso5/resultados/datos/pocito_verificacion_resumen.json`.
