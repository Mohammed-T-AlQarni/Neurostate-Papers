"""Paper 3, Q1 (PLAN.md): does our code give the same answer as Pycrostates and MICROSTATELAB?

Step 1 (this script, `prep`): 10 TUAB normals (seed 2026), all their windows, Koenig 2002 maps.
  - ours: ms_core (no smoothing; min segment 3), labels per continuous run;
  - Pycrostates 0.6.1: ModKMeans.predict with the same fixed maps (NeuroState-Microstates' template_cluster),
    reject_edges=True: factor 0 / min_segment_length 0 and 3; Pascual-Marqui smoothing factor 5, half window 4;
  - writes one .mat per person for MICROSTATELAB (run under GNU Octave by p3_q1_microstatelab.m).
Step 2 (`compare`): reads MICROSTATELAB's labels and writes the aggregate comparison (no patient codes).
Outputs: new_papers/paper3/work/q1/ (per-person files, local only) and new_papers/paper3/results/q1_crosscheck.md.
"""
import json
import os
import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
import scipy.io as sio

sys.path.insert(0, str(Path(__file__).parent))
import ms_core as M  # noqa: E402
import p3_stats as S  # noqa: E402

sys.path.insert(0, os.environ.get("NS_MICROSTATES_DIR", str(Path.home() / "NeuroState" / "NeuroState-Microstates")))
from neurostate.microstates import template_cluster  # noqa: E402

ROOT = Path(r"G:\NeuroState\Claude_Workspace\new_papers\paper3")
WORK = ROOT / "work" / "q1"
RES = ROOT / "results"
SEED, N = 2026, 10
mne.set_log_level("ERROR")


def pick_people():
    meta = pd.read_csv(M.DATA / "meta.csv", dtype={"pid": str})
    tu = meta[meta.group.isin(["tuab_train", "tuab_eval"])].sort_values("pid")
    tu = tu[[(M.DATA / "windows19" / g / f"{p}.npz").is_file() for g, p in zip(tu.group, tu.pid)]]
    rng = np.random.default_rng(SEED)
    return tu.iloc[np.sort(rng.choice(len(tu), N, replace=False))][["pid", "group"]].values.tolist()


def pyc_labels(modk, run, **kw):
    info = mne.create_info(M.CH19, M.SFREQ, "eeg")
    raw = mne.io.RawArray(run * 1e-6, info, verbose="ERROR")
    seg = modk.predict(raw, reject_edges=True, reject_by_annotation=False, verbose="ERROR", **kw)
    return np.asarray(seg.labels, dtype=np.int64), seg


def prep():
    WORK.mkdir(parents=True, exist_ok=True)
    maps, names = M.load_maps("koenig")
    info = mne.create_info(M.CH19, M.SFREQ, "eeg")
    info.set_montage("standard_1020", on_missing="ignore")
    modk, proof = template_cluster(maps, info, names)
    people = pick_people()
    for i, (pid, grp) in enumerate(people):
        x, s = M.load_windows(grp, pid)
        runs = M.runs_from_windows(x, s)
        out = {"runs": np.empty(len(runs), dtype=object), "maps": maps}
        for j, r in enumerate(runs):
            out["runs"][j] = r
        res = {}
        for tag, ms in (("ours_raw", 0), ("ours_s3", 3)):
            res[tag] = [M.label_run(r, maps, ms) for r in runs]
        for tag, kw in (("pyc_raw", dict(factor=0, min_segment_length=0)),
                        ("pyc_s3", dict(factor=0, min_segment_length=3)),
                        ("pyc_pm", dict(factor=5, half_window_size=4, min_segment_length=0))):
            res[tag] = [pyc_labels(modk, r, **kw)[0] for r in runs]
        # Pycrostates' own measures on the longest run (definition check)
        L = int(np.argmax([r.shape[1] for r in runs]))
        _, seg = pyc_labels(modk, runs[L], factor=0, min_segment_length=0)
        pp = seg.compute_parameters()
        np.savez_compressed(WORK / f"p{i:02d}_labels.npz", **{k: np.concatenate(v) for k, v in res.items()},
                            run_len=np.array([r.shape[1] for r in runs]), longest=L,
                            **{f"pycpar_{k}": v for k, v in pp.items() if np.isscalar(v)})
        sio.savemat(WORK / f"p{i:02d}_in.mat", out, do_compression=True)
        print(f"person {i + 1}/{N}: {len(runs)} runs, {sum(r.shape[1] for r in runs) / M.SFREQ / 60:.1f} min")
    (WORK / "proof.json").write_text(json.dumps(proof, indent=1))


def split(v, lens):
    return np.split(np.asarray(v), np.cumsum(lens)[:-1])


def compare():
    rows, defs = [], []
    for i in range(N):
        z = np.load(WORK / f"p{i:02d}_labels.npz")
        lens = z["run_len"]
        mat = sio.loadmat(WORK / f"p{i:02d}_out.mat")
        # MICROSTATELAB: classes 1..4, 0 = unassigned (edges) -> 0..3, -1
        msl = {k: np.concatenate([np.asarray(c).ravel() for c in mat[k].ravel()]).astype(np.int64) - 1
               for k in ("msl_raw", "msl_pm", "msl_peak")}
        x = sio.loadmat(WORK / f"p{i:02d}_in.mat")["runs"].ravel()
        runs = [np.asarray(r, dtype=np.float64) for r in x]
        maps = M.load_maps("koenig")[0]

        def agree(a, b):
            m = (a >= 0) | (b >= 0)
            return float(np.mean(a[m] == b[m]))

        def meas(lab):
            return M.measures(split(lab, lens), runs, maps)

        pairs = {"ours vs Pycrostates, no smoothing": ("ours_raw", "pyc_raw"),
                 "ours vs MICROSTATELAB, no smoothing": ("ours_raw", "msl_raw"),
                 "ours vs Pycrostates, min segment 3": ("ours_s3", "pyc_s3"),
                 "Pycrostates vs MICROSTATELAB, Pascual-Marqui smoothing": ("pyc_pm", "msl_pm"),
                 "ours (min seg 3) vs MICROSTATELAB GFP-peak fitting": ("ours_s3", "msl_peak")}
        get = lambda k: msl[k] if k.startswith("msl") else z[k]  # noqa: E731
        for name, (a, b) in pairs.items():
            A, B = get(a), get(b)
            ma, mb = meas(A), meas(B)
            d = {f"max_abs_diff_{m}": max(abs(ma[f"{m}_{k}"] - mb[f"{m}_{k}"]) for k in range(4))
                 for m in M.MEASURES}
            rows.append(dict(person=i, comparison=name, same_label=agree(A, B), **d))
        # definition check: our measures vs Pycrostates' compute_parameters vs MICROSTATELAB QuantifyMSDynamics
        L = int(z["longest"])
        lab = split(z["pyc_raw"], lens)[L]
        ours = M.measures([lab], [runs[L]], maps)
        q = mat["quant"]
        for k, nm in enumerate("ABCD"):
            defs.append(dict(person=i, map=nm,
                             dur_ours=ours[f"duration_ms_{k}"], dur_pyc=float(z[f"pycpar_{nm}_meandurs"]) * 1000,
                             dur_msl=float(q["MeanDuration"][0, 0].ravel()[k]) * 1000,
                             occ_ours=ours[f"occurrence_{k}"], occ_pyc=float(z[f"pycpar_{nm}_occurrences"]),
                             occ_msl=float(q["MeanOccurrence"][0, 0].ravel()[k]),
                             cov_ours=ours[f"coverage_{k}"], cov_pyc=float(z[f"pycpar_{nm}_timecov"]) * 100,
                             cov_msl=float(q["Coverage"][0, 0].ravel()[k])))
    df, dd = pd.DataFrame(rows), pd.DataFrame(defs)
    RES.mkdir(parents=True, exist_ok=True)
    g = df.groupby("comparison", sort=False).agg(
        same_label_min=("same_label", "min"), same_label_median=("same_label", "median"),
        dur_ms_max=("max_abs_diff_duration_ms", "max"), occ_max=("max_abs_diff_occurrence", "max"),
        cov_pct_max=("max_abs_diff_coverage", "max"))
    dmax = {f"{m} ours-vs-{t}": float((dd[f"{m}_ours"] - dd[f"{m}_{t}"]).abs().max())
            for m in ("dur", "occ", "cov") for t in ("pyc", "msl")}
    txt = ["# Paper 3 Q1: cross-tool check (aggregate, 10 TUAB normals, Koenig 2002 maps)", "",
           "Labels: share of samples with the same map (over samples labeled by either tool); differences are the",
           "largest absolute difference over the 10 people and 4 maps.", "",
           S.md(g, index=True, floatfmt=".4f"), "",
           "## Measure definitions on identical labels (longest run per person)", "",
           *[f"- {k}: largest |difference| {v:.6g}" for k, v in dmax.items()], ""]
    (RES / "q1_crosscheck.md").write_text("\n".join(txt), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    {"prep": prep, "compare": compare}[sys.argv[1]]()
