# Corrida A — todas las estaciones (8)

**Estado: completada** (17/12/2026). Sin incidencias.

- Control C: 16/12/2026 15:02:25 → 18:19:00 (hora local `-03:00`), duración
  3 h 16 m 36 s (11795,69 s), 37 `wrfout`, `exit_status=0`, monitor completado.
- Nudged A: 16/12/2026 18:19:28 → 21:35:43, duración 3 h 16 m 15 s (11774,67 s),
  37 `wrfout`, `exit_status=0`, `SUCCESS COMPLETE WRF`.
- Lectura de observaciones: 1.031 bloques (`OBS_DOMAIN101`); último `CALL IN4DOB` en
  `XTIME=720 min` (2.881 llamadas).
- Validación +1 a +24 h y protocolo temporal T1–T9: OK.

Rutas de los `wrfout` (no se copian):

- C: `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/control/`
- A: `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/nudged/`

Evidencia incluida en este directorio: `errores_largo.csv`, `tabla_evolutiva.json`,
`namelist_control.input`, `namelist_nudged.input`, `preflight_*.json`,
`preflight_orquestacion.log`, `estado_caso5.json` y los manifiestos detallados de C y A.
