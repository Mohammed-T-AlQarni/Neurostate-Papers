"""Paper 3 Q3 (PLAN.md, amendments 1-2): clean visit 1 and visit 2 from EDF, then MICROSTATELAB on both.

People: TUEP (epilepsy and no epilepsy), TUAB normals and TUSZ Y with 2+ sessions in recordings.csv
(TUEG Y left out: no seizure timing, Study 1 needed its AI detector; amendment 2).
Visit 1 = recordings of the first session, visit 2 = recordings of the second session (session order, then token).
Cleaning: experiments.epilepsy.preprocess.process_patient with the Study 1 package settings (14 clean minutes,
interpolate missing, clip 800 uV, skip 60 s, flat 0.5 uV, photic removal, seizures +/- 60 s from the
annotation files), imported read-only. EDF files are only read.
Outputs (local): C:/NeuroState_Fast/work/visits/v1|v2/<key>.npz (x_ms, x10_ms, start_s, alpha_theta),
new_papers/paper3/work/visits/keys.csv (key -> pid, local only), visits_clean.csv (windows per visit),
and the MICROSTATELAB tables v1_k19 / v2_k19 / v1_k10 / v2_k10 (.csv.gz).
Usage: python p3_visits.py clean | msl
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import welch

V2 = r"G:\NeuroState\Claude_Workspace\code\NeuroState_V2"
sys.path.insert(0, V2)
sys.path.insert(0, str(Path(__file__).parent))

OUT = Path(r"C:\NeuroState_Fast\work\visits")
WORK = Path(r"G:\NeuroState\Claude_Workspace\new_papers\paper3\work\visits")
RECS = r"G:\NeuroState\Claude_Workspace\epilepsy\work\recordings.csv"
GROUPS = ["tuep_epi", "tuep_ctrl", "tuab_train", "tuab_eval", "tusz_y"]
POST = [13, 15, 17, 18]  # P3, P4, O1, O2 in CH19


def people():
    import ms_core as M
    meta = pd.read_csv(M.DATA / "meta.csv", dtype={"pid": str})
    r = pd.read_csv(RECS, dtype=str)
    r = r[(r.role == "diag") & r.group.isin(GROUPS) & r.pid.isin(meta.pid)]
    rows = []
    for pid, g in r.groupby("pid"):
        ses = sorted(g.ses.unique())
        if len(ses) < 2:
            continue
        v1 = g[g.ses == ses[0]].sort_values("tok")
        v2 = g[g.ses == ses[1]].sort_values("tok")
        y1, y2 = pd.to_numeric(v1.year, errors="coerce").min(), pd.to_numeric(v2.year, errors="coerce").min()
        rows.append(dict(pid=pid, group=g.group.iloc[0], v1=list(v1.path), v2=list(v2.path),
                         years_apart=y2 - y1 if np.isfinite(y1) and np.isfinite(y2) else np.nan))
    p = pd.DataFrame(rows).sort_values(["group", "pid"]).reset_index(drop=True)
    p["key"] = [f"v{i:04d}" for i in range(len(p))]
    return p


def clean_one(args):
    key, visit, paths = args
    from experiments.epilepsy import preprocess as P
    from experiments.epilepsy import seizure_cut as SC
    f = OUT / visit / f"{key}.npz"
    if f.is_file():
        return key, visit, int(len(np.load(f)["start_s"])), "exists"
    recs = [dict(path=p, seizures=SC.merge(SC.intervals_for_edf(p))) for p in paths]
    st = P.Settings(minutes=14.0)
    try:
        res = P.process_patient(recs, st, kind="edf")
    except Exception as e:  # noqa: BLE001
        return key, visit, 0, f"error: {type(e).__name__}"
    if res.n_windows == 0:
        return key, visit, 0, "no clean windows"
    fr, pw = welch(np.asarray(res.x[:, POST, :], dtype=np.float64), fs=128, nperseg=256, axis=-1)
    pw = pw.mean(axis=(0, 1))
    at = pw[(fr >= 8) & (fr < 12)].sum() / pw[(fr >= 4) & (fr < 8)].sum()
    f.parent.mkdir(parents=True, exist_ok=True)
    np.savez(f, x_ms=res.x_ms, x10_ms=res.x10_ms, start_s=res.start_s, alpha_theta=np.float64(at))
    return key, visit, int(res.n_windows), "ok"


def clean():
    WORK.mkdir(parents=True, exist_ok=True)
    p = people()
    p[["key", "group", "pid", "years_apart"]].to_csv(WORK / "keys.csv", index=False)
    print("people with 2+ sessions:", p.group.value_counts().to_dict(), flush=True)
    jobs = [(r.key, v, getattr(r, v)) for r in p.itertuples() for v in ("v1", "v2")]
    out = []
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) - 2)) as ex:
        for i, res in enumerate(ex.map(clean_one, jobs, chunksize=2)):
            out.append(res)
            if (i + 1) % 50 == 0:
                print(f"cleaned {i + 1}/{len(jobs)}", flush=True)
    pd.DataFrame(out, columns=["key", "visit", "n_windows", "status"]).to_csv(WORK / "visits_clean.csv",
                                                                              index=False)
    print("done", flush=True)


def msl():
    import msl_run as R
    c = pd.read_csv(WORK / "visits_clean.csv")
    ok = c[c.n_windows >= 45].pivot(index="key", columns="visit", values="n_windows").dropna().index
    print("people with >= 3 clean minutes at both visits:", len(ok), flush=True)
    for v in ("v1", "v2"):
        items = [dict(key=k, group="visit", pid=k, path=str(OUT / v / f"{k}.npz")) for k in ok]
        for n_ch in (19, 10):
            f = WORK / f"{v}_k{n_ch}.csv.gz"
            if not f.is_file():
                R.run(items, f"{v}_k{n_ch}", n_ch=n_ch, workers=max(1, (os.cpu_count() or 4) - 2)).to_csv(
                    f, index=False)
    at = [dict(key=k, visit=v, alpha_theta=float(np.load(OUT / v / f"{k}.npz")["alpha_theta"]))
          for k in ok for v in ("v1", "v2")]
    pd.DataFrame(at).to_csv(WORK / "alpha_theta.csv", index=False)


if __name__ == "__main__":
    {"clean": clean, "msl": msl}[sys.argv[1]]()
