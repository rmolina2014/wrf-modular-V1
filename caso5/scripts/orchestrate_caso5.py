#!/usr/bin/env python3
"""Orquesta el Caso 5 completo: real.exe, control C, nudged A, nudged B y validacion.

Secuencia (una sola corrida WRF a la vez):

  1. Preflight: rama, binarios, espacio, namelists, WPS, OBS A/B.
  2. real.exe en caso5_frente__prod4km/real.
  3. Copia wrfinput/wrfbdy a los tres brazos.
  4. C  -> caso5_frente__prod4km/control
  5. A  -> caso5_frente__prod4km/nudged        (OBS_DOMAIN101 de las 8 estaciones)
  6. B  -> caso5_frente__prod4km_tulum/nudged  (OBS_DOMAIN101 de las 3 del Tulum)
  7. Manifiestos, validacion +1..+24 h de A y B, protocolo temporal y compara_tulum.

No se ejecuta por si solo: hay que invocarlo despues de WPS y con el disco libre
suficiente. Si cualquiera de los controles falla, se detiene y escribe el estado.

Uso (desde la raiz del repo):
    python caso5/scripts/orchestrate_caso5.py --paso todo
    python caso5/scripts/orchestrate_caso5.py --paso real
    python caso5/scripts/orchestrate_caso5.py --paso control
    python caso5/scripts/orchestrate_caso5.py --paso nudged-a
    python caso5/scripts/orchestrate_caso5.py --paso nudged-b
    python caso5/scripts/orchestrate_caso5.py --paso validacion
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path("/home/pgich/wrf-modular-V1")
DIR_A = REPO / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km"
DIR_B = REPO / "outputs/runs/2026-12-02_0000z/caso5_frente__prod4km_tulum"

BINARY = Path("/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/main/wrf.exe")
REAL_BINARY = BINARY.parent / "real.exe"
TABLES = Path("/home/pgich/Build_WRF/WRF_DEBUG_PHASE4_ETAPA3/test/em_real")
EXPECTED_HASH = {
    "wrf.exe": "91283460023d25d751ad7c6fc479624e126be0cc3308b23a284b2298084643b3",
    "real.exe": "c7176b8843c052438a8fe1a0db64b5bfb43099320c716576bf4ed6f303511f7b",
}

PY_MEDIR = REPO / "outputs/prueba_costo_1km/medir.py"
MONITOR = REPO / "scripts/prod4km/monitor_timing.py"
PY_VALIDA = REPO / "src/validacion/valida_wrf_cli.py"
CHECK_NML = REPO / "caso5/scripts/check_namelists_caso5.py"
COMPARA = REPO / "scripts/analisis/compara_tulum.py"
PROTOCOLO = REPO / "caso5/scripts/verifica_protocolo_temporal_caso5.py"
MANIFEST = REPO / "caso5/scripts/manifest_caso5.py"
VALIDATION_PYTHON = "/home/pgich/anaconda3/bin/python3"

OBS_JSON = REPO / "data/raw/obs_flat_20261202.json"
EST_JSON = REPO / "config/estaciones.json"
OBS_A = REPO / "caso5/resultados/A/input/OBS_DOMAIN101"
OBS_B = REPO / "caso5/resultados/B/input/OBS_DOMAIN101"

CASO_A = "caso5_frente__prod4km"
CASO_B = "caso5_frente__prod4km_tulum"
START = "2026-12-01_12:00:00"
END = "2026-12-03_00:00:00"
T0 = "2026-12-02_00:00:00"
T0_ISO = "2026-12-02T00:00:00"
HORIZON = 24
RUN_HOURS = 36
ASIM_HORAS = 12
TOTAL_STEPS = 8640
MAX_WALL_ARM = 21600
MAX_WALL_WAIT = 7 * 3600
FREE_MIN_GB = 50.0
N_FRAMES = RUN_HOURS + 1
N_MET_EM = 13
FDDA_END_MIN = 720.0

TABLES_EXCLUDE = {
    "examples.namelist", "sample.txt", "windturbines.txt", "wrf.exe", "real.exe",
    "ndown.exe", "tc.exe", "convert_emiss.exe", "wrfinput_d01", "wrfbdy_d01",
}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def log(msg: str) -> None:
    out = DIR_A / "informes" / "orquestacion_caso5.log"
    out.parent.mkdir(parents=True, exist_ok=True)
    line = f"{now()} {msg}"
    print(line, flush=True)
    with out.open("a") as fh:
        fh.write(line + "\n")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


def run(cmd: list[str], *, cwd: Path | None = None, env: dict | None = None,
        stdout=None, timeout: float | None = None) -> subprocess.CompletedProcess:
    log("run: " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, cwd=cwd, env=env, stdout=stdout, stderr=subprocess.STDOUT,
                          timeout=timeout)


def fail(motivo: str, estado: dict) -> int:
    estado["resultado"] = "fallo"
    estado["motivo"] = motivo
    estado["fin"] = now()
    write_json(DIR_A / "informes" / "estado_caso5.json", estado)
    log(f"FALLO: {motivo}")
    return 1


# ---------------------------------------------------------------------------
# Preflight
# ---------------------------------------------------------------------------
def proceso_activo(nombre: str) -> bool:
    r = subprocess.run(["pgrep", "-x", nombre], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
    return r.returncode == 0


def bloques_obs(ruta: Path) -> list[tuple[str, str]]:
    lineas = ruta.read_text().splitlines()
    salida = []
    for i in range(0, len(lineas), 5):
        ts = lineas[i].strip()
        est = lineas[i + 2].split()[0]
        salida.append((ts, est))
    return salida


def preflight(estado: dict) -> None:
    log("preflight: rama y binarios")
    rama = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--abbrev-ref", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    if rama != "prod4km":
        raise RuntimeError(f"rama actual {rama!r}, se esperaba prod4km")

    for nombre, esperado in EXPECTED_HASH.items():
        p = BINARY if nombre == "wrf.exe" else REAL_BINARY
        if not p.is_file():
            raise RuntimeError(f"no existe {p}")
        got = sha256(p)
        if got != esperado:
            raise RuntimeError(f"hash {nombre} inesperado: {got}")

    if proceso_activo("wrf.exe"):
        raise RuntimeError("ya hay un wrf.exe activo; esperar a que termine")
    if proceso_activo("real.exe"):
        raise RuntimeError("ya hay un real.exe activo; esperar a que termine")

    libre_gb = shutil.disk_usage(REPO).free / (1 << 30)
    estado["disco_libre_gb"] = round(libre_gb, 1)
    log(f"preflight: disco libre {libre_gb:.1f} GB (df -h; minimo {FREE_MIN_GB:.0f})")
    if libre_gb < FREE_MIN_GB:
        raise RuntimeError(
            f"disco libre {libre_gb:.1f} GB < minimo {FREE_MIN_GB:.0f} GB; "
            "liberar espacio antes de lanzar WRF"
        )

    log("preflight: namelists")
    r = run([sys.executable, str(CHECK_NML)], stdout=subprocess.PIPE)
    salida = r.stdout.decode(errors="replace") if r.stdout else ""
    if r.returncode != 0:
        raise RuntimeError("check_namelists_caso5 fallo:\n" + salida[-3000:])

    log("preflight: WPS")
    wps = DIR_A / "wps"
    geo = wps / "geo_em.d01.nc"
    if not geo.is_file():
        raise RuntimeError(f"falta {geo}; correr caso5/scripts/run_wps_caso5.sh")
    met_em = sorted(wps.glob("met_em.d01.*.nc"))
    if len(met_em) != N_MET_EM:
        raise RuntimeError(f"hay {len(met_em)} met_em (esperados {N_MET_EM}); correr WPS")

    log("preflight: OBS A/B")
    for ruta in (OBS_A, OBS_B):
        if not ruta.is_file():
            raise RuntimeError(f"falta {ruta}; correr genera_obs_caso5.py")
    bl_a, bl_b = bloques_obs(OBS_A), bloques_obs(OBS_B)
    if len(set(bl_a)) != len(bl_a):
        raise RuntimeError("OBS_DOMAIN101 de A tiene bloques duplicados")
    if len(set(bl_b)) != len(bl_b):
        raise RuntimeError("OBS_DOMAIN101 de B tiene bloques duplicados")
    if not set(bl_b).issubset(set(bl_a)):
        raise RuntimeError("OBS_DOMAIN101 de B no es subconjunto exacto de A")
    estado["obs"] = {
        "A": {"archivo": str(OBS_A), "bloques": len(bl_a), "sha256": sha256(OBS_A)},
        "B": {"archivo": str(OBS_B), "bloques": len(bl_b), "sha256": sha256(OBS_B)},
        "B_subconjunto_exacto_de_A": True,
    }


# ---------------------------------------------------------------------------
# real.exe
# ---------------------------------------------------------------------------
def paso_real(estado: dict) -> None:
    real = DIR_A / "real"
    real.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DIR_A / "namelist_control.input", real / "namelist.input")

    met_em = sorted((DIR_A / "wps").glob("met_em.d01.*.nc"))
    for f in TABLES.iterdir():
        b = f.name
        if b.startswith(("namelist", "README")) or b in TABLES_EXCLUDE or b.endswith(".tar"):
            continue
        dest = real / b
        if dest.exists() or dest.is_symlink():
            dest.unlink()
        dest.symlink_to(f)
    for nombre, origen in (("real.exe", REAL_BINARY),):
        dest = real / nombre
        if dest.exists() or dest.is_symlink():
            dest.unlink()
        dest.symlink_to(origen)
    for src in met_em:
        dest = real / src.name
        if dest.exists() or dest.is_symlink():
            dest.unlink()
        dest.symlink_to(src)

    env = dict(os.environ, OMP_NUM_THREADS="1", GFORTRAN_UNBUFFERED_ALL="1")
    r = run([VALIDATION_PYTHON, "-I", str(PY_MEDIR), "real", "real.log",
             str(MAX_WALL_ARM), "--", "./real.exe"], cwd=real, env=env,
            timeout=MAX_WALL_ARM + 300)
    if r.returncode != 0:
        raise RuntimeError(f"real: medir devolvio {r.returncode}")
    info = read_json(real / "real.log.time")
    if (info.get("exit_status") != 0 or info.get("terminado_por_senal") is not None
            or info.get("cortado_por")):
        raise RuntimeError(f"real fallo: {info}")
    log_txt = (real / "real.log").read_text(errors="replace")
    if "SUCCESS COMPLETE REAL_EM INIT" not in log_txt:
        raise RuntimeError("real: falta SUCCESS COMPLETE REAL_EM INIT")
    wrfinput, wrfbdy = real / "wrfinput_d01", real / "wrfbdy_d01"
    if not wrfinput.is_file() or not wrfbdy.is_file():
        raise RuntimeError("real: faltan wrfinput_d01/wrfbdy_d01")

    manifest = {
        "caso": CASO_A,
        "stage": "real",
        "status": "OK",
        "t0": T0,
        "start": START,
        "end": END,
        "run_hours": RUN_HOURS,
        "command": "./real.exe",
        "success_marker": "SUCCESS COMPLETE REAL_EM INIT",
        "binario": str(REAL_BINARY),
        "binario_sha256": sha256(REAL_BINARY),
        "wrfinput_d01": {"sha256": sha256(wrfinput), "bytes": wrfinput.stat().st_size},
        "wrfbdy_d01": {"sha256": sha256(wrfbdy), "bytes": wrfbdy.stat().st_size},
        "elapsed_wall_s": info.get("elapsed_wall_s"),
        "maximum_resident_set_size_kbytes": info.get("maximum_resident_set_size_kbytes"),
        "met_em_count": len(met_em),
    }
    write_json(real / "real_manifest.json", manifest)

    for destino in (DIR_A / "control", DIR_A / "nudged", DIR_B / "nudged"):
        destino.mkdir(parents=True, exist_ok=True)
        for nombre, src in (("wrfinput_d01", wrfinput), ("wrfbdy_d01", wrfbdy)):
            dst = destino / nombre
            if dst.is_symlink():
                dst.unlink()
            if not dst.is_file() or sha256(dst) != sha256(src):
                shutil.copy2(src, dst)
                if sha256(dst) != sha256(src):
                    raise RuntimeError(f"{destino}: copia de {nombre} no coincide")

    for f in list(real.iterdir()):
        if f.is_symlink():
            f.unlink()
    (real / "namelist.output").unlink(missing_ok=True)
    estado["real"] = manifest
    log("real.exe OK; wrfinput/wrfbdy copiados a C, A y B")


# ---------------------------------------------------------------------------
# Brazos WRF
# ---------------------------------------------------------------------------
def preparar_obs() -> None:
    """Deja OBS_DOMAIN101 en <caso>/input (manifiestos y protocolo lo leen de ahi)."""
    for case_dir, origen in ((DIR_A, OBS_A), (DIR_B, OBS_B)):
        destino = case_dir / "input" / "OBS_DOMAIN101"
        destino.parent.mkdir(parents=True, exist_ok=True)
        if not destino.is_file() or sha256(destino) != sha256(origen):
            shutil.copy2(origen, destino)
        if sha256(destino) != sha256(origen):
            raise RuntimeError(f"{destino}: copia de OBS_DOMAIN101 no coincide")
    log("OBS_DOMAIN101 copiados a A/input y B/input")


def preparar_brazo(case_dir: Path, arm: str, namelist: Path, obs: Path | None) -> None:
    arm_dir = case_dir / arm
    arm_dir.mkdir(parents=True, exist_ok=True)
    for p in list(arm_dir.iterdir()):
        if p.name.startswith("wrfout_d01_") or p.name.endswith(".log.time"):
            raise RuntimeError(f"{arm_dir}: ya contiene resultados ({p.name}); no se sobrescribe")
        if p.is_symlink() and p.name != "wrf.exe":
            p.unlink()
    shutil.copy2(namelist, arm_dir / "namelist.input")
    for f in TABLES.iterdir():
        b = f.name
        if b.startswith(("namelist", "README")) or b in TABLES_EXCLUDE or b.endswith(".tar"):
            continue
        dest = arm_dir / b
        if dest.exists() or dest.is_symlink():
            dest.unlink()
        dest.symlink_to(f)
    wrf_dest = arm_dir / "wrf.exe"
    if wrf_dest.exists() or wrf_dest.is_symlink():
        wrf_dest.unlink()
    wrf_dest.symlink_to(BINARY)
    for required in ("wrfinput_d01", "wrfbdy_d01"):
        if not (arm_dir / required).is_file():
            raise RuntimeError(f"{arm_dir}: falta {required} generado por real.exe")

    if arm == "nudged":
        if obs is None:
            raise RuntimeError(f"{arm_dir}: falta el OBS_DOMAIN101 de origen")
        destino = arm_dir / "OBS_DOMAIN101"
        if not destino.is_file() or sha256(destino) != sha256(obs):
            shutil.copy2(obs, destino)
        if sha256(destino) != sha256(obs):
            raise RuntimeError(f"{arm_dir}: copia de OBS_DOMAIN101 no coincide")
        txt = (arm_dir / "namelist.input").read_text()
        if not re.search(r"^\s*obs_nudge_opt\s*=\s*1\s*,", txt, re.M):
            raise RuntimeError(f"{arm_dir}: obs_nudge_opt != 1")
        m = re.search(r"^\s*auxinput11_end_h\s*=\s*(\d+)", txt, re.M)
        if not m or int(m.group(1)) * 60 < FDDA_END_MIN:
            raise RuntimeError(f"{arm_dir}: auxinput11_end_h no cubre fdda_end=720")


def lanzar_brazo(case_dir: Path, arm: str) -> None:
    arm_dir = case_dir / arm
    for name in (f"wrf_{arm}.log", f"wrf_{arm}.log.pid", f"wrf_{arm}.log.time",
                 f"monitor_{arm}.json", f"monitor_{arm}.out", f"monitor_{arm}.trace.log",
                 f"medir_{arm}.out"):
        (arm_dir / name).unlink(missing_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1", GFORTRAN_UNBUFFERED_ALL="1")
    with (arm_dir / f"medir_{arm}.out").open("wb") as out:
        subprocess.Popen(
            [VALIDATION_PYTHON, "-I", str(PY_MEDIR), arm, f"wrf_{arm}.log",
             str(MAX_WALL_ARM), "--", "./wrf.exe"],
            cwd=arm_dir, env=env, stdout=out, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, start_new_session=True,
        )
    with (arm_dir / f"monitor_{arm}.out").open("wb") as out:
        subprocess.Popen(
            [VALIDATION_PYTHON, "-I", str(MONITOR),
             "--log", str(arm_dir / f"wrf_{arm}.log"),
             "--pidfile", str(arm_dir / f"wrf_{arm}.log.pid"),
             "--out", str(arm_dir / f"monitor_{arm}.json"),
             "--expected-steps", str(TOTAL_STEPS),
             "--warmup", "100", "--max-wall", str(MAX_WALL_ARM)],
            cwd=arm_dir, env=env, stdout=out, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, start_new_session=True,
        )
    log(f"{arm}: lanzado en {arm_dir}")


def esperar_brazo(case_dir: Path, arm: str) -> dict:
    arm_dir = case_dir / arm
    time_file = arm_dir / f"wrf_{arm}.log.time"
    pid_file = arm_dir / f"wrf_{arm}.log.pid"
    t0 = time.time()
    while time.time() - t0 < MAX_WALL_WAIT:
        if time_file.exists():
            time.sleep(3)
            return read_json(time_file)
        if not pid_file.exists() and time.time() - t0 > 180:
            raise RuntimeError(f"{arm}: sin pidfile ni .time tras 180 s; ver medir_{arm}.out")
        time.sleep(30)
    raise RuntimeError(f"{arm}: timeout de espera ({MAX_WALL_WAIT/3600:.1f} h)")


def xtime_info(case_dir: Path, arm: str) -> dict:
    txt = (case_dir / arm / f"wrf_{arm}.log").read_text(errors="replace")
    calls = [l for l in txt.splitlines() if "CALL IN4DOB" in l]
    if not calls:
        raise RuntimeError(f"{arm}: sin llamadas CALL IN4DOB")
    m = re.search(r"XTIME\s*=\s*([0-9.]+)", calls[-1])
    xt = float(m.group(1)) if m else None
    if xt != FDDA_END_MIN:
        raise RuntimeError(f"{arm}: ultima CALL IN4DOB en XTIME={xt} (esperado {FDDA_END_MIN})")
    return {"ultima_linea": calls[-1], "ultimo_xtime_call_in4dob": xt,
            "llamadas": len(calls)}


def ejecutar_brazo(case_dir: Path, arm: str, namelist: Path, obs: Path | None,
                   caso: str, estado: dict) -> dict:
    preparar_brazo(case_dir, arm, namelist, obs)
    lanzar_brazo(case_dir, arm)
    info = esperar_brazo(case_dir, arm)
    log(f"{arm}: time file: {info}")
    if info.get("exit_status") != 0:
        raise RuntimeError(f"{arm}: exit_status={info.get('exit_status')}")
    if info.get("terminado_por_senal") is not None:
        raise RuntimeError(f"{arm}: terminado_por_senal={info.get('terminado_por_senal')}")
    if info.get("cortado_por"):
        raise RuntimeError(f"{arm}: cortado_por={info.get('cortado_por')}")
    wrf_log = (case_dir / arm / f"wrf_{arm}.log").read_text(errors="replace")
    if "SUCCESS COMPLETE WRF" not in wrf_log:
        raise RuntimeError(f"{arm}: falta SUCCESS COMPLETE WRF")
    wrfouts = sorted((case_dir / arm).glob("wrfout_d01_*"))
    if len(wrfouts) != N_FRAMES:
        raise RuntimeError(f"{arm}: wrfout={len(wrfouts)} (esperados {N_FRAMES})")
    monitor = read_json(case_dir / arm / f"monitor_{arm}.json")
    if monitor.get("resultado") != "completado":
        raise RuntimeError(f"{arm}: monitor={monitor.get('resultado')}")

    detalle = {
        "caso": caso,
        "brazo": arm,
        "directorio": str(case_dir),
        "creado": now(),
        "comando_wrf": "./wrf.exe",
        "procesos_mpi": 1,
        "omp_num_threads": 1,
        "tiles": "1x1",
        "binario": str(BINARY),
        "binario_sha256": sha256(BINARY),
        "wrfout_first": wrfouts[0].name,
        "wrfout_last": wrfouts[-1].name,
        "wrfout_count": len(wrfouts),
        "elapsed_wall_s": info.get("elapsed_wall_s"),
        "user_s": info.get("user_s"),
        "system_s": info.get("system_s"),
        "maximum_resident_set_size_kbytes": info.get("maximum_resident_set_size_kbytes"),
        "exit_status": info.get("exit_status"),
        "terminado_por_senal": info.get("terminado_por_senal"),
        "cortado_por": info.get("cortado_por"),
        "monitor": monitor,
    }
    if arm == "nudged":
        detalle["xtime"] = xtime_info(case_dir, arm)
        detalle["obs_files"] = str(case_dir / arm / "OBS_DOMAIN101")
        detalle["obs_files_sha256"] = sha256(case_dir / arm / "OBS_DOMAIN101")
    write_json(case_dir / f"{arm}_manifest_detalle_caso5.json", detalle)

    for p in list((case_dir / arm).iterdir()):
        if (p.is_symlink() or p.name.startswith("rsl.") or p.name == "namelist.output"
                or p.name in ("freezeH2O.dat", "qr_acr_qg_V4.dat", "qr_acr_qsV2.dat")):
            p.unlink()
    estado.setdefault("brazos", {})[f"{caso}/{arm}"] = {
        "ok": True, "wrfout_count": len(wrfouts),
        "elapsed_wall_s": info.get("elapsed_wall_s"),
        "xtime": detalle.get("xtime"),
    }
    log(f"{arm}: OK ({len(wrfouts)} wrfout)")
    return detalle


def manifiestos() -> None:
    r = run([sys.executable, str(MANIFEST), "--case-dir", str(DIR_A),
             "--arms", "control,nudged", "--obs-file", str(DIR_A / "input" / "OBS_DOMAIN101")],
            stdout=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError("manifest A fallo")
    r = run([sys.executable, str(MANIFEST), "--case-dir", str(DIR_B),
             "--caso", CASO_B, "--arms", "nudged",
             "--obs-file", str(DIR_B / "input" / "OBS_DOMAIN101")],
            stdout=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError("manifest B fallo")


# ---------------------------------------------------------------------------
# Validacion
# ---------------------------------------------------------------------------
def validar(etiqueta: str, case_dir: Path, control_dir: Path) -> dict:
    times = [
        (datetime(2026, 12, 2) + timedelta(hours=h)).strftime("%Y-%m-%d_%H:%M:%S")
        for h in range(1, HORIZON + 1)
    ]
    out_path = case_dir / "informes" / f"validacion_{etiqueta}_stdout.log"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        VALIDATION_PYTHON, str(PY_VALIDA),
        "--nudged-dir", str(case_dir / "nudged"),
        "--control-dir", str(control_dir),
        "--output-dir", str(case_dir),
        "--valid-times", ",".join(times),
        "--obs-json", str(OBS_JSON),
        "--estaciones-json", str(EST_JSON),
        "--t0", T0_ISO,
        "--horizon-h", str(HORIZON),
        "--label", etiqueta,
    ]
    with out_path.open("w") as fh:
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, timeout=7200)
    log(f"validacion {etiqueta}: returncode={r.returncode}")
    return {"returncode": r.returncode, "stdout": str(out_path)}


def protocolo(etiqueta: str, case_dir: Path, control_dir: Path) -> dict:
    out = case_dir / "informes" / f"protocolo_temporal_{etiqueta}_caso5.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, str(PROTOCOLO),
        "--case-dir", str(case_dir),
        "--control-namelist", str(DIR_A / "namelist_control.input"),
        "--obs-domain", str(case_dir / "input" / "OBS_DOMAIN101"),
        "--t0", T0,
        "--asim-hours", str(ASIM_HORAS),
        "--horizon", str(HORIZON),
        "--wrfout-nudged", str(case_dir / "nudged"),
        "--wrfout-control", str(control_dir),
    ]
    with out.open("w") as fh:
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, timeout=600)
    log(f"protocolo {etiqueta}: returncode={r.returncode}")
    return {"returncode": r.returncode, "stdout": str(out)}


def paso_validacion(estado: dict) -> None:
    control = DIR_A / "control"
    estado["validacion"] = {}
    estado["validacion"]["A"] = validar("A", DIR_A, control)
    estado["validacion"]["B"] = validar("B", DIR_B, control)
    estado["protocolo_temporal"] = {
        "A": protocolo("A", DIR_A, control),
        "B": protocolo("B", DIR_B, control),
    }

    comp_dir = REPO / "caso5/resultados/comparacion"
    comp_dir.mkdir(parents=True, exist_ok=True)
    comp_out = comp_dir / "comparacion_caso5.txt"
    cmd = [
        VALIDATION_PYTHON, str(COMPARA), "--caso", "5",
        "--dir-a", str(DIR_A), "--dir-b", str(DIR_B),
        "--obs", str(OBS_JSON),
    ]
    with comp_out.open("w") as fh:
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, timeout=1800)
    log(f"compara_tulum: returncode={r.returncode}")
    estado["comparacion"] = {"returncode": r.returncode, "stdout": str(comp_out)}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--paso", default="todo",
                    choices=("todo", "real", "control", "nudged-a", "nudged-b", "validacion"))
    args = ap.parse_args()

    estado: dict = {"caso": CASO_A, "inicio": now(), "paso": args.paso}
    try:
        preflight(estado)
        preparar_obs()
        if args.paso in ("todo", "real"):
            paso_real(estado)
        if args.paso in ("todo", "control"):
            ejecutar_brazo(DIR_A, "control", DIR_A / "namelist_control.input", None,
                           CASO_A, estado)
        if args.paso in ("todo", "nudged-a"):
            ejecutar_brazo(DIR_A, "nudged", DIR_A / "namelist_nudged.input", OBS_A,
                           CASO_A, estado)
        if args.paso in ("todo", "nudged-b"):
            ejecutar_brazo(DIR_B, "nudged", DIR_B / "namelist_nudged.input", OBS_B,
                           CASO_B, estado)
        if args.paso in ("todo", "validacion"):
            manifiestos()
            paso_validacion(estado)
    except Exception as exc:  # noqa: BLE001 - se documenta el fallo y se corta
        return fail(str(exc), estado)

    estado["resultado"] = "completado"
    estado["fin"] = now()
    write_json(DIR_A / "informes" / "estado_caso5.json", estado)
    log("fin: completado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
