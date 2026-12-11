"""Side project pipeline steps (PLAN.md section 13), none of which reads a report.

  python sp_run.py clean          section 5: every awakening -> WORK/clean/<key>.npz, WORK/qc.csv
  python sp_run.py maps           section 6: set 13 maps (per person, then averaged), map 3 by Koenig C,
                                  pictures of the five maps for the two raters -> WORK/maps/
  python sp_run.py fit            fit the frozen maps to every clean awakening (19 and 15 channels)
                                  -> WORK/measures_19.csv, WORK/measures_15.csv, plus delta power
"""
import csv
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio
from scipy.signal import welch

import sp_config as C

ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")


def blind_table():
    return pd.read_csv(C.WORK / "awakenings_blind.csv", dtype=str, keep_default_na=False)


# ---------------------------------------------------------------- section 5
def egi_map():
    import mne
    import sp_pre as P
    sfp = C.EXT / "set13" / "electrodes.sfp"
    m = mne.channels.read_custom_montage(sfp)
    pos = {k: v for k, v in m.get_positions()["ch_pos"].items() if not k.lower().startswith("fid")}
    mp, ang = P.nearest_sensors(pos)
    return mp, ang


def _clean_one(args):
    key, s, emap = args
    import sp_pre as P
    out = C.CLEAN / f"{key}.npz"
    path = C.EXT / f"set{int(s):02d}" / f"{key}.edf"
    if not path.exists():
        return dict(key=key, set=s, drop="file missing")
    try:
        r = P.clean(str(path), s, emap)
    except Exception as e:  # unreadable file: dropped and listed, never replaced
        return dict(key=key, set=s, drop=f"unreadable: {type(e).__name__}")
    if "drop" in r:
        return dict(key=key, set=s, **{k: v for k, v in r.items() if not isinstance(v, (list, np.ndarray))})
    np.savez(out, x=r["x"], bounds=r["bounds"])
    return dict(key=key, set=s, drop="", **r["qc"])


def clean_all(keys=None, workers=8):
    C.CLEAN.mkdir(parents=True, exist_ok=True)
    b = blind_table()
    if keys is not None:
        b = b[b.key.isin(keys)]
    emap, ang = egi_map()
    (C.WORK / "set13_channels.json").write_text(json.dumps(
        {"map": emap, "angle_deg": dict(zip(C.CH19, np.round(ang, 1).tolist()))}, indent=1))
    jobs = [(k, s, emap if s == C.MAP_SET else None) for k, s in zip(b.key, b.set)]
    rows = []
    with ProcessPoolExecutor(workers) as ex:
        for i, r in enumerate(ex.map(_clean_one, jobs, chunksize=4)):
            rows.append(r)
            if (i + 1) % 100 == 0:
                print(f"clean {i + 1}/{len(jobs)}", flush=True)
    q = pd.DataFrame(rows)
    q.to_csv(C.WORK / "qc.csv", index=False)
    return q


def load_clean(key):
    z = np.load(C.CLEAN / f"{key}.npz")
    return z["x"].astype(np.float64), z["bounds"]


# ---------------------------------------------------------------- section 6
def octave(*args):
    a = ", ".join(f"'{x}'" if isinstance(x, str) else str(x) for x in args)
    cmd = [C.OCTAVE, "--no-gui", "--quiet", "--eval", f"addpath('{C.CODE.as_posix()}'); sp_ms({a})"]
    r = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-3000:] + r.stdout[-1000:])
    return r.stdout


def koenig():
    d = json.loads(C.KOENIG.read_text())
    assert d["channel_order"] == C.CH19
    return np.asarray(d["maps"], float), list(d["labels"])


def spatial_r(a, b):
    a = a - a.mean(-1, keepdims=True)
    b = b - b.mean(-1, keepdims=True)
    return (a @ b.T) / np.outer(np.linalg.norm(a, axis=-1), np.linalg.norm(b, axis=-1))


def learn_maps(keys_by_person, tag, workers=8, seed=C.SEED):
    """keys_by_person: {person: [awakening keys]}. Per-person maps under Octave, then the permuted mean."""
    root = C.WORK / "maps" / tag
    shutil.rmtree(root, ignore_errors=True)
    persons = sorted(keys_by_person)
    chunks = [persons[i::workers] for i in range(workers)]
    for ci, ch in enumerate(chunks):
        d = root / f"c{ci}" / "in"
        d.mkdir(parents=True)
        (root / f"c{ci}" / "out").mkdir()
        for p in ch:
            xs = [load_clean(k) for k in keys_by_person[p]]
            seglen = []
            for x, bnd in xs:
                e = np.r_[bnd, x.shape[1]]
                seglen += np.diff(np.r_[0, e]).tolist()
            data = np.concatenate([x for x, _ in xs], axis=1)
            sio.savemat(d / f"in_{p}.mat", {"data": data, "seglen": np.array(seglen, float)})

    def run(ci):
        return octave("cluster", (root / f"c{ci}" / "in").as_posix(), (root / f"c{ci}" / "out").as_posix(),
                      Path(C.MSDIR).as_posix(), C.K, C.KMEANS_RESTARTS, seed + ci)
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(run, [i for i, ch in enumerate(chunks) if ch]))
    allm, info = [], []
    for p in persons:
        f = next(root.glob(f"c*/out/maps_{p}.mat"))
        m = sio.loadmat(f, squeeze_me=True)
        allm.append(np.asarray(m["maps"], float))
        info.append(dict(person=p, ev=float(np.sum(m["ev"])), npeaks=int(m["npeaks"])))
    allm = np.stack(allm)  # persons x K x 19
    sio.savemat(root / "all.mat", {"all": allm})
    octave("combine", (root / "all.mat").as_posix(), (root / "mean.mat").as_posix(), Path(C.MSDIR).as_posix(), seed)
    mm = sio.loadmat(root / "mean.mat", squeeze_me=True)
    mean = np.asarray(mm["MeanMap"], float)
    mean = mean - mean.mean(1, keepdims=True)
    mean = mean / np.linalg.norm(mean, axis=1, keepdims=True)
    return mean, pd.DataFrame(info), float(np.ravel(mm["SharedVar"]).mean()) if "SharedVar" in mm else np.nan


def order_maps(mean):
    """Map 3 = the map with the largest |r| with Koenig C; the others keep the order given."""
    km, kl = koenig()
    r = np.abs(spatial_r(mean, km))
    c = r[:, kl.index("C")]
    m3 = int(c.argmax())
    return m3, float(c[m3]), r


def plot_maps(maps, path, title, mark=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import mne
    info = mne.create_info(C.CH19, C.SFREQ, "eeg")
    info.set_montage(mne.channels.make_standard_montage("standard_1020"), match_case=False)
    fig, ax = plt.subplots(1, len(maps), figsize=(2.2 * len(maps), 2.6))
    for i, m in enumerate(maps):
        mne.viz.plot_topomap(m, info, axes=ax[i], show=False, contours=0, sensors=True)
        ax[i].set_title(f"map {i + 1}" + (" (= map 3, front-back)" if mark == i else ""), fontsize=9)
    fig.suptitle(title, fontsize=10)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- fitting
def fit_all(maps, tag, keys, channels=C.CH19, workers=8):
    root = C.WORK / "fit" / tag
    shutil.rmtree(root, ignore_errors=True)
    idx = [C.CH19.index(c) for c in channels]
    mp = maps[:, idx]
    mp = mp - mp.mean(1, keepdims=True)
    mp = mp / np.linalg.norm(mp, axis=1, keepdims=True)
    chunks = [keys[i::workers] for i in range(workers)]
    for ci, ch in enumerate(chunks):
        d = root / f"c{ci}" / "in"
        d.mkdir(parents=True)
        (root / f"c{ci}" / "out").mkdir()
        for k in ch:
            x, bnd = load_clean(k)
            x = x[idx]
            x = x - x.mean(0, keepdims=True)
            sio.savemat(d / f"in_{k}.mat", {"data": x, "boundaries": bnd.astype(float) + 0.5, "srate": float(C.SFREQ)})
    sio.savemat(root / "maps.mat", {"maps": mp})

    def run(ci):
        return octave("fit", (root / f"c{ci}" / "in").as_posix(), (root / f"c{ci}" / "out").as_posix(),
                      Path(C.MSDIR).as_posix(), (root / "maps.mat").as_posix())
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(run, [i for i, ch in enumerate(chunks) if ch]))
    rows = []
    for k in keys:
        f = next(root.glob(f"c*/out/out_{k}.mat"), None)
        row = dict(key=k)
        if f is not None:
            R = sio.loadmat(f, squeeze_me=True, struct_as_record=False)["R"]
            row["fit_ok"] = int(R.ok)
            if int(R.ok):
                for m in range(len(maps)):
                    row[f"gev_{m + 1}"] = float(np.ravel(R.gev)[m])
                    dur = float(np.ravel(R.duration)[m])
                    row[f"dur_{m + 1}"] = dur * 1000 if np.isfinite(dur) else np.nan  # never occurs: missing
                    row[f"occ_{m + 1}"] = float(np.ravel(R.occurrence)[m])
                    row[f"cov_{m + 1}"] = float(np.ravel(R.coverage)[m])
                row["assigned"] = float(R.assigned)
        rows.append(row)
    shutil.rmtree(root, ignore_errors=True)
    return pd.DataFrame(rows)


def delta_power(keys):
    """log 1-4 Hz power: posterior (O1, O2, P3, P4, T5, T6; 8.2) and all 19 channels (10.1), Welch 2-s
    windows inside clean runs."""
    pi = [C.CH19.index(c) for c in C.POSTERIOR]
    rows = []
    for k in keys:
        x, bnd = load_clean(k)
        e = np.r_[0, bnd, x.shape[1]]
        P, w = 0, 0
        for a, b in zip(e[:-1], e[1:]):
            f, p = welch(x[:, a:b], C.SFREQ, nperseg=2 * C.SFREQ)
            P = P + p * (b - a)
            w += b - a
        P = P / w
        band = (f >= 1) & (f <= 4)
        dp = P[:, band].mean(1)
        rows.append(dict(key=k, delta_post=float(np.log10(dp[pi].mean())), delta_all=float(np.log10(dp.mean()))))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "clean":
        q = clean_all()
        print(q["drop"].value_counts(dropna=False).to_string())
    elif step == "maps":  # set 13 only, all clean awakenings, no reports
        b = blind_table()
        q = pd.read_csv(C.WORK / "qc.csv", dtype=str, keep_default_na=False)
        ok = set(q.key[q["drop"] == ""])
        b = b[(b.set == C.MAP_SET) & b.key.isin(ok)]
        byp = {p: list(g.key) for p, g in b.groupby("person")}
        mean, info, sv = learn_maps(byp, "set13")
        m3, r3, rk = order_maps(mean)
        km, kl = koenig()
        frozen = dict(maps=mean.tolist(), channels=C.CH19, map3=m3 + 1, r_map3_koenigC=r3,
                      abs_r_koenig={f"map {i + 1}": dict(zip(kl, np.round(rk[i], 3).tolist())) for i in range(len(mean))},
                      persons=len(byp), awakenings=int(sum(len(v) for v in byp.values())),
                      person_ev_median=float(info.ev.median()), shared_variance=sv)
        (C.WORK / "maps" / "frozen.json").write_text(json.dumps(frozen, indent=1))
        plot_maps(mean, C.WORK / "maps" / "set13_maps.png", "Five maps learned from set 13 (polarity is arbitrary)", mark=m3)
        print({k: v for k, v in frozen.items() if k != "maps"})
    elif step == "fit":
        fz = json.loads((C.WORK / "maps" / "frozen.json").read_text())
        maps = np.asarray(fz["maps"], float)
        q = pd.read_csv(C.WORK / "qc.csv", dtype=str, keep_default_na=False)
        keys = list(q.key[q["drop"] == ""])
        fit_all(maps, "19", keys).to_csv(C.WORK / "measures_19.csv", index=False)
        fit_all(maps, "15", keys, [c for c in C.CH19 if c not in C.FRONTAL_EYE]).to_csv(C.WORK / "measures_15.csv", index=False)
        delta_power(keys).to_csv(C.WORK / "delta.csv", index=False)
        print("fitted", len(keys))
