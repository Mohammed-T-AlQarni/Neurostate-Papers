"""Plan step 3: test the pipeline on existing TUH recordings (read-only) before any dream EEG is cleaned.
Each TUH file plays one 'awakening' (its last 60 s); outputs go to WORK/test_tuh and contain no codes."""
import glob
import sys

import numpy as np
import pandas as pd

import sp_config as C
import sp_pre as P
import sp_run as R

files = sorted(glob.glob(r"G:\NeuroState\TUH\TUEP\00_epilepsy\*\*\01_tcp_ar\*.edf"))[::97][:8]
T = C.WORK / "test_tuh"
T.mkdir(parents=True, exist_ok=True)
C.CLEAN = T / "clean"
R.C.CLEAN = C.CLEAN
C.CLEAN.mkdir(exist_ok=True)
rows, keys = [], []
for i, f in enumerate(files):
    r = P.clean(f, "1")
    k = f"tuh{i:02d}"
    if "drop" in r:
        rows.append(dict(key=k, drop=r["drop"]))
        continue
    np.savez(C.CLEAN / f"{k}.npz", x=r["x"], bounds=r["bounds"])
    rows.append(dict(key=k, drop="", **r["qc"]))
    keys.append(k)
q = pd.DataFrame(rows)
print(q[["key", "drop", "sfreq_in", "n_missing", "n_bad", "clean_s", "n_runs", "median_sd_uv", "units_flag"]].to_string())
# maps: pretend pairs of files are one person
byp = {f"p{j}": keys[j::4] for j in range(4)}
mean, info, sv = R.learn_maps(byp, "test_tuh", workers=4)
print(info.to_string())
m3, r3, rk = R.order_maps(mean)
print("map 3 =", m3 + 1, "r with Koenig C =", round(r3, 3))
print("|r| with Koenig A-D:\n", np.round(rk, 2))
R.plot_maps(mean, T / "maps.png", "TEST ONLY: maps from 8 TUH recordings")
for ch, tag in ((C.CH19, "19"), ([c for c in C.CH19 if c not in C.FRONTAL_EYE], "15")):
    m = R.fit_all(mean, f"test_{tag}", keys, ch, workers=4)
    g = m[[f"gev_{i}" for i in range(1, 6)]]
    print(tag, "channels: fit_ok", int(m.fit_ok.sum()), "/", len(m), "| total GEV median", round(float(g.sum(1).median()), 3),
          "| assigned", round(float(m.assigned.median()), 3), "| mean duration ms", round(float(m[[f'dur_{i}' for i in range(1, 6)]].mean().mean()), 1))
print(R.delta_power(keys).describe().round(2).to_string())
