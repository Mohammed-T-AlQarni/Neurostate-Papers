"""Section 5 of PLAN.md: clean one awakening, identically for every set, without any report.

clean(path, set_id) -> dict with
  x        float32 [19, n] at 128 Hz, average reference, clean seconds only (runs of >= 2 s joined)
  bounds   sample positions where two clean runs meet (no microstate segment may cross them)
  qc       numbers and flags for the quality report
or a dict with 'drop' = reason. Uses mne 1.13 (G:/NeuroState/Claude_Workspace/venvs/eeg_report).
"""
import re

import mne
import numpy as np

import sp_config as C

mne.set_log_level("ERROR")
_POS = None


def std_positions():
    global _POS
    if _POS is None:
        m = mne.channels.make_standard_montage("standard_1020")
        p = m.get_positions()["ch_pos"]
        up = {k.upper(): v for k, v in p.items()}
        _POS = {c: up[c] for c in C.CH19}
    return _POS


def norm_name(n):
    n = n.upper().strip()
    n = re.sub(r"^(EEG|EOG|EMG)[\s_-]*", "", n)
    n = re.split(r"[-:/ ]", n)[0]  # drop reference suffixes such as -REF, -M1, -A1
    n = {"01": "O1", "02": "O2"}.get(n, n)  # set 9 labels O1 with a zero ("01")
    return C.RENAME.get(n, n)


def nearest_sensors(montage):
    """Set 13 (257-channel net): for each of our 19 positions, the sensor at the smallest angle, after both
    layouts are put on a unit sphere centred on their own best-fitting sphere."""
    def unit(P):
        P = np.asarray(P, float)
        c = fit_sphere(P)
        Q = P - c
        return Q / np.linalg.norm(Q, axis=1, keepdims=True)
    names = list(montage)
    A = unit([montage[n] for n in names])
    S = std_positions()
    B = unit([S[c] for c in C.CH19])
    ang = np.arccos(np.clip(B @ A.T, -1, 1))
    return {c: names[int(ang[i].argmin())] for i, c in enumerate(C.CH19)}, np.degrees(ang.min(1))


def fit_sphere(P):
    A = np.c_[2 * P, np.ones(len(P))]
    b = (P ** 2).sum(1)
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    return sol[:3]


def channel_map(names, set_id, egi_map=None):
    """our channel -> file channel; missing ones absent."""
    if set_id == C.MAP_SET and egi_map is not None:
        return {c: n for c, n in egi_map.items() if n in names}
    out = {}
    for n in names:
        k = norm_name(n)
        if k in C.CH19 and k not in out:
            out[k] = n
    return out


def trailing_flat(x):
    """Number of samples at the end in which no channel changes (padding)."""
    d = np.abs(np.diff(x, axis=1)).max(0)
    nz = np.flatnonzero(d > 0)
    return x.shape[1] - 1 - (nz[-1] + 1) if nz.size else x.shape[1]


def interpolate(x, bad):
    """Spherical-spline interpolation of the channels in `bad` (indices into CH19), standard 10-20 positions."""
    if not bad:
        return x
    info = mne.create_info(C.CH19, C.SFREQ, "eeg")
    raw = mne.io.RawArray(x * 1e-6, info)
    mont = mne.channels.make_dig_montage(ch_pos=std_positions(), coord_frame="head")
    raw.set_montage(mont)
    raw.info["bads"] = [C.CH19[i] for i in bad]
    raw.interpolate_bads(reset_bads=True, origin=(0.0, 0.0, 0.0))
    return raw.get_data() * 1e6


def clean(path, set_id, egi_map=None):
    raw = mne.io.read_raw_edf(path, preload=False, verbose="ERROR")
    cmap = channel_map(raw.ch_names, set_id, egi_map)
    missing = [c for c in C.CH19 if c not in cmap]
    if len(missing) > C.MAX_MISSING_CH:
        return dict(drop="missing channels", missing=missing)
    sf = float(raw.info["sfreq"])
    present = [c for c in C.CH19 if c in cmap]
    raw.pick([cmap[c] for c in present])
    raw.load_data()
    x = raw.get_data() * 1e6  # volts -> microvolts (mne applies the EDF physical units)
    # Amendment 1: Cz is the recording reference in sets 1 and 13; where it never changes its true value
    # under that reference is zero, so it is set to zero, never called bad, and becomes a normal channel after
    # the average reference.
    ref = [c for i, c in enumerate(present) if c == C.REF_CHANNEL.get(set_id) and np.ptp(x[i]) == 0]
    for c in ref:
        x[present.index(c)] = 0.0
    pad = trailing_flat(x)
    if set_id in ("17", "18") and pad > 0:
        x = x[:, : x.shape[1] - pad]
    n = x.shape[1]
    a = max(0, int(round(n - C.WIN_FROM_END * sf)))
    b = int(round(n - C.WIN_TO_END * sf))
    if b - a < C.MIN_CLEAN_S * sf:
        return dict(drop="recording too short", length_s=n / sf)
    x = x[:, a:b].astype(np.float64)
    x = mne.filter.filter_data(x, sf, C.L_FREQ, C.H_FREQ, method="fir", phase="zero", pad="reflect_limited",
                               verbose="ERROR")
    if abs(sf - C.SFREQ) > 1e-6:
        x = mne.filter.resample(x, up=C.SFREQ, down=sf, npad="auto", pad="reflect_limited", verbose="ERROR")
    full = np.zeros((19, x.shape[1]))
    for i, c in enumerate(present):
        full[C.CH19.index(c)] = x[i]
    sd = full.std(1)
    live = [C.CH19.index(c) for c in present if c not in ref]
    med = np.median(sd[live])
    bad = [i for i in live if sd[i] < C.FLAT_SD_UV or sd[i] > C.HIGH_SD_FACTOR * med]
    if len(bad) > C.MAX_BAD_CH:
        return dict(drop="too many bad channels", n_bad=len(bad))
    full = interpolate(full, bad + [C.CH19.index(c) for c in missing])
    full = full - full.mean(0, keepdims=True)
    # bad seconds
    ns = full.shape[1] // C.SFREQ
    full = full[:, : ns * C.SFREQ]
    ep = full.reshape(19, ns, C.SFREQ)
    amp_bad = (np.abs(ep) > C.AMP_UV).any(axis=(0, 2))
    hf = mne.filter.filter_data(full, C.SFREQ, C.HF_BAND[0], C.HF_BAND[1], method="fir", phase="zero",
                                pad="reflect_limited", verbose="ERROR").reshape(19, ns, C.SFREQ)
    lp = np.log10((hf ** 2).mean(axis=(0, 2)) + 1e-12)
    rsd = 1.4826 * np.median(np.abs(lp - np.median(lp)))
    hf_bad = lp > np.median(lp) + C.HF_ROBUST_SD * rsd if rsd > 0 else np.zeros(ns, bool)
    good = ~(amp_bad | hf_bad)
    runs, i = [], 0
    while i < ns:
        if good[i]:
            j = i
            while j < ns and good[j]:
                j += 1
            if j - i >= C.MIN_RUN_S:
                runs.append((i, j))
            i = j
        else:
            i += 1
    clean_s = sum(j - i for i, j in runs)
    qc = dict(sfreq_in=sf, reference=";".join(ref), n_missing=len(missing), missing=";".join(missing), n_bad=len(bad),
              bad=";".join(C.CH19[i] for i in bad), pad_s=pad / sf, window_s=ns, amp_bad_s=int(amp_bad.sum()),
              hf_bad_s=int(hf_bad.sum()), clean_s=clean_s, n_runs=len(runs),
              median_sd_uv=float(np.median(full.std(1))))
    qc["units_flag"] = not (C.SD_RANGE_UV[0] <= qc["median_sd_uv"] <= C.SD_RANGE_UV[1])
    if clean_s < C.MIN_CLEAN_S:
        return dict(drop="under 30 clean seconds", **qc)
    xs = [full[:, i * C.SFREQ: j * C.SFREQ] for i, j in runs]
    bounds = np.cumsum([r.shape[1] for r in xs])[:-1]
    return dict(x=np.concatenate(xs, axis=1).astype(np.float32), bounds=bounds.astype(np.int64), qc=qc)
