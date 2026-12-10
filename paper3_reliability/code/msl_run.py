"""Run MICROSTATELAB (via msl_batch.m under Octave) on many people and collect one table (PLAN.md amendment 1).

run(items, name, n_ch=19, maps="koenig"):
  items: list of dicts {key, group, pid, [win_from], [win_to]} -> windows win_from:win_to of the person's cleaned
         windows (default all) from windows19 / windows10; continuous runs are joined with boundary events.
  Writes the person inputs to C:/NeuroState_Fast/work/msl/<name>/ (deleted after use) and returns a long table:
  key, setting (peak / smooth), map (A-D), duration_ms, occurrence, coverage, gev_map, plus per-setting
  gev_total, assigned_share, total_time_s, and transitions trans_X_Y (% of transitions, MICROSTATELAB OrgTM).
The table holds `key` only (no patient codes); callers keep their own key -> pid list, locally.
"""
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

sys.path.insert(0, str(Path(__file__).parent))
import ms_core as M  # noqa: E402

OCTAVE = r"C:\NeuroState_Fast\tools\octave-11.3.0-w64\mingw64\bin\octave-cli.exe"
MSDIR = r"C:\NeuroState_Fast\tools\microstates"
CODE = str(Path(__file__).parent)
TMP = Path(r"C:\NeuroState_Fast\work\msl")
LAB = "ABCD"


def write_input(path, x, start_s, maps):
    runs = M.runs_from_windows(x, start_s)
    data = np.concatenate(runs, axis=1).astype(np.float32)
    lens = np.array([r.shape[1] for r in runs])
    bounds = (np.cumsum(lens)[:-1] + 0.5).astype(np.float64)  # EEGLAB boundary latency between two samples
    sio.savemat(path, {"data": data, "boundaries": bounds, "maps": maps, "srate": float(M.SFREQ)},
                do_compression=False)


def _octave(indir, outdir):
    cmd = [OCTAVE, "--no-gui", "--quiet", "--eval",
           f"addpath('{CODE}'); msl_batch('{indir.as_posix()}', '{outdir.as_posix()}', '{Path(MSDIR).as_posix()}')"]
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])


def read_output(path, key):
    R = sio.loadmat(path, squeeze_me=True, struct_as_record=False)["R"]
    rows = []
    for setting in ("peak", "smooth"):
        q = getattr(R, setting, None)
        if q is None or not int(q.ok):
            continue
        tm = np.asarray(q.OrgTM, dtype=float)
        base = dict(key=key, setting=setting, gev_total=float(q.TotalExpVar), assigned_share=float(q.Assigned),
                    total_time_s=float(q.TotalTime))
        base.update({f"trans_{LAB[i]}_{LAB[j]}": tm[i, j] for i in range(4) for j in range(4) if i != j})
        for k in range(4):
            rows.append(dict(base, map=LAB[k], duration_ms=float(np.ravel(q.MeanDuration)[k]) * 1000,
                             occurrence=float(np.ravel(q.MeanOccurrence)[k]),
                             coverage=float(np.ravel(q.Coverage)[k]), gev_map=float(np.ravel(q.IndExpVar)[k])))
    return rows


def run(items, name, n_ch=19, maps="koenig", chunk=20, workers=6, keep=False):
    mp = M.load_maps(maps, n_ch)[0]
    root = TMP / name
    chunks = [items[i:i + chunk] for i in range(0, len(items), chunk)]

    def do(ci):
        indir, outdir = root / f"c{ci:04d}" / "in", root / f"c{ci:04d}" / "out"
        indir.mkdir(parents=True, exist_ok=True)
        outdir.mkdir(parents=True, exist_ok=True)
        for it in chunks[ci]:
            if "path" in it:  # windows cleaned outside the package (repeat visits): keys x_ms / x10_ms, start_s
                z = np.load(it["path"])
                x = np.asarray(z["x_ms" if n_ch == 19 else "x10_ms"], dtype=np.float64)
                s = np.asarray(z["start_s"], dtype=np.float64)
            else:
                x, s = M.load_windows(it["group"], it["pid"], n_ch)
            a, b = it.get("win_from", 0), it.get("win_to", len(x))
            write_input(indir / f"in_{it['key']}.mat", x[a:b], s[a:b], mp)
        _octave(indir, outdir)
        rows = []
        for it in chunks[ci]:
            f = outdir / f"out_{it['key']}.mat"
            if f.is_file():
                rows += read_output(f, it["key"])
        if not keep:
            shutil.rmtree(root / f"c{ci:04d}", ignore_errors=True)
        return rows

    out = []
    with ThreadPoolExecutor(workers) as ex:
        for i, rows in enumerate(ex.map(do, range(len(chunks)))):
            out += rows
            print(f"{name}: chunk {i + 1}/{len(chunks)}", flush=True)
    return pd.DataFrame(out)
