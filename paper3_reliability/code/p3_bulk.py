"""Paper 3 bulk passes on all TUH people in windows19 (PLAN.md Q2, Q4, Q5, Q6 + Q7 index; amendment 1 method).

Passes (each = MICROSTATELAB peak + smooth settings, Koenig maps unless stated), one table each in
new_papers/paper3/work/bulk/<pass>.csv.gz (key only; keys.csv maps key -> pid locally):
  k19            19 channels, all windows (the main values)
  st19           19 channels, study template maps (Q2)
  k10            10-channel copies (Q5)
  k19_m{k}       first k minutes, k = 1, 2, 3, 5, 7, 10 (Q4)
  k19_h{k}a / b  two independent k-minute pieces: minutes 0-k and k-2k, k = 1, 2, 3, 5, 7 (Q4 split-half)
  vigilance      posterior alpha/theta power ratio from the 1-40 Hz band (Q7), Python only
Usage: python p3_bulk.py [pass ...]   (default: all, skipping passes whose table exists)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import welch

sys.path.insert(0, str(Path(__file__).parent))
import ms_core as M  # noqa: E402
import msl_run as R  # noqa: E402

OUT = Path(r"G:\NeuroState\Claude_Workspace\new_papers\paper3\work\bulk")
TUH = ["tuep_epi", "tuep_ctrl", "tueg_y", "tusz_y", "tuab_train", "tuab_eval"]
WPM = 15  # 4-s windows per minute


def people():
    meta = pd.read_csv(M.DATA / "meta.csv", dtype={"pid": str})
    p = meta[meta.group.isin(TUH)].sort_values(["group", "pid"]).reset_index(drop=True)
    p = p[[(M.DATA / "windows19" / g / f"{q}.npz").is_file() for g, q in zip(p.group, p.pid)]].reset_index(drop=True)
    p["key"] = [f"k{i:05d}" for i in range(len(p))]
    p["n_windows"] = [len(np.load(M.DATA / "windows19" / g / f"{q}.npz")["start_s"]) for g, q in zip(p.group, p.pid)]
    return p


def items(p, a=None, b=None, need=None):
    sel = p if need is None else p[p.n_windows >= need]
    out = []
    for r in sel.itertuples():
        it = dict(key=r.key, group=r.group, pid=r.pid)
        if a is not None:
            it["win_from"] = a
        if b is not None:
            it["win_to"] = b
        out.append(it)
    return out


def passes(p):
    P = {"k19": (items(p), 19, "koenig"), "st19": (items(p), 19, "study"), "k10": (items(p), 10, "koenig")}
    for k in (1, 2, 3, 5, 7, 10):
        P[f"k19_m{k}"] = (items(p, 0, k * WPM, need=14 * WPM), 19, "koenig")
    for k in (1, 2, 3, 5, 7):
        P[f"k19_h{k}a"] = (items(p, 0, k * WPM, need=2 * k * WPM), 19, "koenig")
        P[f"k19_h{k}b"] = (items(p, k * WPM, 2 * k * WPM, need=2 * k * WPM), 19, "koenig")
    return P


def vigilance(p):
    post = [M.CH19.index(c) for c in ("O1", "O2", "P3", "P4")]
    rows = []
    for r in p.itertuples():
        x, _ = M.load_windows(r.group, r.pid, 19, band="x")
        f, pw = welch(x[:, post, :], fs=M.SFREQ, nperseg=256, axis=-1)
        pw = pw.mean(axis=(0, 1))
        a = pw[(f >= 8) & (f < 12)].sum()
        t = pw[(f >= 4) & (f < 8)].sum()
        rows.append(dict(key=r.key, alpha_theta=a / t if t > 0 else np.nan))
    return pd.DataFrame(rows)


def main(want):
    OUT.mkdir(parents=True, exist_ok=True)
    kf = OUT / "keys.csv"
    if kf.is_file():
        p = pd.read_csv(kf, dtype={"pid": str})
    else:
        p = people()
        p[["key", "group", "pid", "n_windows", "age", "sex"]].to_csv(kf, index=False)
    print(f"people: {len(p)}", flush=True)
    P = passes(p)
    order = want or list(P) + ["vigilance"]
    workers = max(1, (os.cpu_count() or 4) - 2)
    for name in order:
        f = OUT / f"{name}.csv.gz"
        if f.is_file():
            print(f"{name}: exists, skipped", flush=True)
            continue
        if name == "vigilance":
            df = vigilance(p)
        else:
            it, n_ch, maps = P[name]
            df = R.run(it, name, n_ch=n_ch, maps=maps, workers=workers)
        df.to_csv(f, index=False)
        print(f"{name}: {df.key.nunique()} people written", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
