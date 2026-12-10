"""Microstate measures for the new papers (Paper 3 plan, 10 Dec 2026: new_papers/paper3/PLAN.md).

Main pipeline (PLAN.md, "Method fixed for every analysis"):
  maps        Koenig 2002 normative 4 maps on our 19 channels (secondary: the study template);
  labelling   every sample of x_ms, argmax |spatial correlation| (polarity ignored);
  runs        windows whose start times are 4 s apart are joined; nothing crosses a gap;
  smoothing   segments shorter than `min_seg` samples removed with the Pycrostates rule (default 3 = 23 ms);
  measures    the first and last segment of every run are unlabeled (-1); duration, occurrence and coverage use
              labeled time only (the Pycrostates definitions); a map that never appears gives NaN.

Built on the NeuroState V2 functions used in Study 1 (imported read-only, never changed):
  experiments.microstates.corr_sequence / reject_short_segments, level0.microstate_lr.contiguous_runs,
  study_template.restrict_maps.
"""
import json
import sys
from pathlib import Path

import numpy as np

V2 = Path(r"G:\NeuroState\Claude_Workspace\code\NeuroState_V2")
if str(V2) not in sys.path:
    sys.path.insert(0, str(V2))
from experiments import microstates as msx  # noqa: E402
from experiments.epilepsy.level0.microstate_lr import contiguous_runs  # noqa: E402

TEMPLATES = Path(r"G:\NeuroState\Claude_Workspace\epilepsy\templates")
DATA = Path(r"C:\NeuroState_Fast\epilepsy\data")
SFREQ = 128
K = 4
CH19 = ["FP1", "FP2", "F7", "F3", "FZ", "F4", "F8", "T3", "C3", "CZ", "C4", "T4", "T5", "P3", "PZ", "P4", "T6",
        "O1", "O2"]
CH10 = ["F7", "F3", "F4", "F8", "T3", "T4", "T5", "T6", "O1", "O2"]
MEASURES = ["duration_ms", "occurrence", "coverage"]


def load_maps(kind="koenig", n_ch=19):
    """-> (maps [4, n_ch] float64, labels). kind: 'koenig' or 'study'. 10 channels: restricted to CH10,
    re-referenced to their average and unit-normed (not refitted), as in Study 1's T4 analysis."""
    f = {"koenig": "koenig2002_19ch.json", "study": "study_template.json"}[kind]
    d = json.loads((TEMPLATES / f).read_text())
    assert d["channel_order"] == CH19, d["channel_order"]
    maps = np.asarray(d["maps"], dtype=np.float64)
    if n_ch == 10:
        idx = [CH19.index(c) for c in CH10]
        maps = maps[:, idx]
        maps = maps - maps.mean(1, keepdims=True)
        maps = maps / np.linalg.norm(maps, axis=1, keepdims=True)
    return maps, list(d["labels"])


def load_windows(group, pid, n_ch=19, band="x_ms"):
    z = np.load(DATA / f"windows{n_ch}" / group / f"{pid}.npz")
    return np.asarray(z[band], dtype=np.float64), np.asarray(z["start_s"], dtype=np.float64)


def runs_from_windows(x, start_s, n_windows=None):
    """[(channels, samples)] continuous runs from 4-s windows (optionally only the first n_windows)."""
    n = len(x) if n_windows is None else min(n_windows, len(x))
    starts = [b for b in contiguous_runs(start_s[:n]) if b < n] + [n]
    return [np.concatenate(list(x[a:b]), axis=1) for a, b in zip(starts[:-1], starts[1:])]


def label_run(run, maps, min_seg=3):
    """Labels of one continuous run in Pycrostates' order (ModKMeans.predict with reject_edges=True):
    argmax |r|; the first and last segment set to -1 (truncated, unlabeled); then segments shorter than min_seg
    samples are removed (V2's linear-time copy of Pycrostates' _reject_short_segments)."""
    lab = edges_unlabeled(msx.corr_sequence(run, maps).argmax(0).astype(np.int64))
    if min_seg and min_seg > 1:
        lab = msx.reject_short_segments(lab, run, min_seg)
    return lab


def edges_unlabeled(lab):
    lab = np.array(lab, dtype=np.int64)
    if lab.size == 0:
        return lab
    ch = np.flatnonzero(np.diff(lab)) + 1
    first_end = ch[0] if ch.size else lab.size
    last_start = ch[-1] if ch.size else 0
    lab[:first_end] = -1
    lab[last_start:] = -1
    return lab


def segments(lab):
    """[(state, length)] of a label vector (-1 included)."""
    lab = np.asarray(lab)
    if lab.size == 0:
        return []
    ch = np.flatnonzero(np.diff(lab)) + 1
    st = np.r_[0, ch]
    return list(zip(lab[st].tolist(), np.diff(np.r_[st, lab.size]).tolist()))


def measures(label_runs, runs, maps, sfreq=SFREQ):
    """Measures pooled over runs. Returns dict: duration_ms_k, occurrence_k, coverage_k (k = 0..3), gev_k, gev,
    transitions trans_i_j (probabilities over segment-to-segment changes inside runs, -1 ignored),
    labeled_s, unlabeled_share, n_runs."""
    segs, n_lab, n_all = [], 0, 0
    gev_num = np.zeros(K)
    gfp2_all = 0.0
    T = np.zeros((K, K))
    for lab, run in zip(label_runs, runs):
        s = segments(lab)
        segs += [x for x in s if x[0] >= 0]
        n_lab += int((lab >= 0).sum())
        n_all += lab.size
        # GEV, Pycrostates definition: sum over labeled samples (GFP * corr)^2 / sum over all samples GFP^2
        gfp = run.std(axis=0)
        gfp2_all += float((gfp ** 2).sum())
        r = msx.corr_sequence(run, maps)
        for k in range(K):
            m = lab == k
            gev_num[k] += float(((gfp[m] * r[k, m]) ** 2).sum())
        st = [x[0] for x in s]
        for a, b in zip(st[:-1], st[1:]):
            if a >= 0 and b >= 0:
                T[a, b] += 1
    out = {}
    lab_s = n_lab / sfreq
    for k in range(K):
        L = np.array([n for st_, n in segs if st_ == k], dtype=np.float64)
        if L.size == 0:
            out[f"duration_ms_{k}"] = out[f"occurrence_{k}"] = out[f"coverage_{k}"] = np.nan
        else:
            out[f"duration_ms_{k}"] = L.mean() / sfreq * 1000
            out[f"occurrence_{k}"] = L.size / lab_s
            out[f"coverage_{k}"] = L.sum() / n_lab * 100
        out[f"gev_{k}"] = gev_num[k] / gfp2_all if gfp2_all else np.nan
    out["gev"] = float(np.nansum([out[f"gev_{k}"] for k in range(K)]))
    tot = T.sum()
    for i in range(K):
        for j in range(K):
            if i != j:
                out[f"trans_{i}_{j}"] = T[i, j] / tot if tot else np.nan
    out.update(labeled_s=lab_s, unlabeled_share=1 - n_lab / max(n_all, 1), n_runs=len(runs))
    return out


def person_measures(x, start_s, maps, min_seg=3, n_windows=None):
    runs = runs_from_windows(x, start_s, n_windows)
    labs = [label_run(r, maps, min_seg) for r in runs]
    return measures(labs, runs, maps)
