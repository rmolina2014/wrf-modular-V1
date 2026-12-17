# Corrida B — estaciones del Tulum (3)

**Estado: completada** (17/12/2026). Sin incidencias.

- Nudged B: 16/12/2026 21:36:01 → 17/12/2026 00:51:02 (hora local `-03:00`), duración
  3 h 15 m 01 s (11700,56 s), 37 `wrfout`, `exit_status=0`, `SUCCESS COMPLETE WRF`.
- Comparte el control C de A: `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km/control/`.
- Lectura de observaciones: 316 bloques (`OBS_DOMAIN101`, subconjunto exacto de A); último
  `CALL IN4DOB` en `XTIME=720 min` (2.881 llamadas).
- Validación +1 a +24 h y protocolo temporal T1–T9: OK.

Ruta de los `wrfout` de B (no se copian):

- `outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum/nudged/`

Evidencia incluida en este directorio: `errores_largo.csv`, `tabla_evolutiva.json`,
`namelist_control.input`, `namelist_nudged.input`, `preflight_*.json`,
`preflight_orquestacion.log`, `estado_caso5.json` y los manifiestos detallados de C y B.
