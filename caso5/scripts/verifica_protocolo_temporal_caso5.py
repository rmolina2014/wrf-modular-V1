#!/usr/bin/env python3
"""Protocolo temporal del Caso 5 (adaptado de scripts/verifica_protocolo_temporal.py).

Diferencias con el original (solo T4):
  - control y nudged difieren, ademas de `obs_nudge_opt`, en `history_outname`,
    `auxinput11_*` y el bloque `&fdda`.
  - T4 exige que el control no tenga nudging activo y que el resto del namelist
    sea identico tras ignorar `history_outname`, `auxinput11_*`, `obs_nudge_opt`
    y el bloque `&fdda`.
El resto de T1..T9 es identico.

Pensado para las tres corridas del Caso 5:
  C y A en caso5_frente__prod4km (control y nudged).
  B en caso5_frente__prod4km_tulum (nudged), con el mismo control C. Para B se
  pasa `--control-namelist` y `--wrfout-control` apuntando a la corrida A.

Uso:
    python caso5/scripts/verifica_protocolo_temporal_caso5.py \
        --case-dir outputs/runs/2026-12-02_0000z/caso5_frente__prod4km \
        --t0 2026-12-02_00:00:00 \
        --wrfout-nudged .../nudged --wrfout-control .../control

    python caso5/scripts/verifica_protocolo_temporal_caso5.py \
        --case-dir outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum \
        --control-namelist .../caso5_frente__prod4km/namelist_control.input \
        --t0 2026-12-02_00:00:00 \
        --wrfout-nudged .../caso5_frente__prod4km_tulum/nudged \
        --wrfout-control .../caso5_frente__prod4km/control
"""
import argparse
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

IGNORAR_PREFIJOS = ("history_outname", "auxinput11_", "obs_nudge_opt")


def leer_namelist(p):
    return Path(p).read_text(encoding="utf-8")


def val(txt, clave):
    m = re.search(rf"^\s*{re.escape(clave)}\s*=\s*([^,\n!]+)", txt, flags=re.M)
    return m.group(1).strip() if m else None


def norm_sin_nudge(txt):
    out = []
    en_fdda = False
    for l in txt.splitlines():
        s = re.sub(r"\s+", " ", l.strip())
        if not s or s.startswith("!"):
            continue
        if s.startswith("&fdda"):
            en_fdda = True
            continue
        if en_fdda:
            if s == "/":
                en_fdda = False
            continue
        if any(s.startswith(p) for p in IGNORAR_PREFIJOS):
            continue
        out.append(s)
    return out


def parametros_activos(txt):
    activos = []
    for clave in ("obs_nudge_opt", "grid_fdda"):
        v = val(txt, clave)
        if v not in (None, "0"):
            activos.append(f"{clave}={v}")
    return activos


def parsear_obs(path):
    return [l.rstrip("\n") for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case-dir", required=True)
    ap.add_argument("--control-namelist", default=None,
                    help="namelist del control C (por defecto <case-dir>/namelist_control.input)")
    ap.add_argument("--obs-domain", default=None,
                    help="OBS_DOMAIN101 a revisar (por defecto <case-dir>/input/OBS_DOMAIN101)")
    ap.add_argument("--t0", required=True, help="YYYY-MM-DD_HH:MM:SS (UTC)")
    ap.add_argument("--asim-hours", type=int, default=12)
    ap.add_argument("--horizon", type=int, default=24)
    ap.add_argument("--coef", type=float, default=0.0001)
    ap.add_argument("--wrfout-nudged", default=None)
    ap.add_argument("--wrfout-control", default=None)
    a = ap.parse_args()

    cd = Path(a.case_dir)
    t0 = datetime.strptime(a.t0, "%Y-%m-%d_%H:%M:%S")
    ini = t0 - timedelta(hours=a.asim_hours)
    res = []

    def r(id_, desc, ok, det=""):
        res.append((id_, desc, bool(ok), det))

    nn = leer_namelist(cd / "namelist_nudged.input")
    control_nml = Path(a.control_namelist) if a.control_namelist else cd / "namelist_control.input"
    nc = leer_namelist(control_nml)

    try:
        s = datetime(int(val(nn, "start_year")), int(val(nn, "start_month")), int(val(nn, "start_day")), int(val(nn, "start_hour")))
        r("T1", "inicio = t0 - ventana", s == ini, f"start={s} esperado={ini}")
    except Exception as e:
        r("T1", "inicio = t0 - ventana", False, str(e))
    rh = val(nn, "run_hours")
    r("T2", "run_hours = ventana + horizonte", rh is not None and int(float(rh)) == a.asim_hours + a.horizon,
      f"run_hours={rh} esperado={a.asim_hours + a.horizon}")
    fe = val(nn, "fdda_end")
    on = val(nn, "obs_nudge_opt")
    r("T3", "fdda_end = ventana*60 y obs_nudge_opt=1", fe is not None and int(float(fe)) == a.asim_hours * 60 and on == "1",
      f"fdda_end={fe} esperado={a.asim_hours*60}; obs_nudge_opt={on}")

    activos = parametros_activos(nc)
    r("T4", "control sin nudging activo; resto identico salvo &fdda/history_outname",
      not activos and norm_sin_nudge(nn) == norm_sin_nudge(nc),
      f"obs_nudge_opt control={val(nc,'obs_nudge_opt')}; parametros activos={activos}")

    cs = [val(nn, k) for k in ("obs_coef_wind", "obs_coef_temp", "obs_coef_mois")]
    r("T5", f"coeficientes = {a.coef}", all(c is not None and abs(float(c) - a.coef) < 1e-12 for c in cs), f"{cs}")

    obs_path = Path(a.obs_domain) if a.obs_domain else cd / "input" / "OBS_DOMAIN101"
    obs = parsear_obs(obs_path)
    est = len(obs) % 5 == 0
    ts = [obs[i].strip()[:14] for i in range(0, len(obs), 5)] if est else []
    r("T6", "OBS_DOMAIN101: 5 lineas/registro y orden cronologico", est and ts == sorted(ts), f"registros={len(ts)}")
    if ts:
        tmax = datetime.strptime(max(ts), "%Y%m%d%H%M%S")
        tmin = datetime.strptime(min(ts), "%Y%m%d%H%M%S")
        r("T7", "ninguna obs posterior a t0", tmax <= t0, f"ultima={tmax} t0={t0}")
        r("T8", "ninguna obs anterior al inicio", tmin >= ini, f"primera={tmin} inicio={ini}")
    else:
        r("T7", "ninguna obs posterior a t0", False, "sin registros")
        r("T8", "ninguna obs anterior al inicio", False, "sin registros")

    esperado = a.asim_hours + a.horizon + 1
    for etq, d in (("nudged", a.wrfout_nudged), ("control", a.wrfout_control)):
        if d:
            n = len(list(Path(d).glob("wrfout_d01*")))
            r("T9", f"wrfout {etq} = {esperado}", n == esperado, f"encontrados={n}")

    ok_all = True
    for id_, desc, ok, det in res:
        print(f"[{'OK ' if ok else 'FALLA'}] {id_} {desc} | {det}")
        ok_all &= ok
    print("RESULTADO:", "PROTOCOLO CUMPLIDO" if ok_all else "NO CUMPLE")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
