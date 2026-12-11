"""Section 11 of PLAN.md: audit of the original finding in set 13 (run after the main test; changes nothing in
section 9). Set 13 N2 awakenings with 'Experience' or 'No experience', last 30 s (35 to 5 s before the end),
19 channels. Maps from GFP peaks pooled over the condition's awakenings (polarity-invariant modified k-means,
K = 5, 20 restarts, up to 500 peaks per awakening), fitted at GFP peaks (GEV as in MICROSTATELAB).
  (a) own maps per condition, matched across conditions by spatial correlation
  (b) shared maps from both conditions
  (c) both again after shuffling the reports within person, 200 times, re-finding and re-matching maps.
Paired t-tests on person averages (Brechet's approach), Bonferroni over 5 maps. Output: WORK/audit.json."""
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations

import numpy as np
import pandas as pd
from scipy import stats as st

import sp_config as C
import sp_run as R
import sp_stats as S

K, RESTARTS, CAP, NSHUF = 5, 20, 500, 200


def _clean(args):
    key, emap = args
    import sp_config as Cw
    Cw.WIN_FROM_END, Cw.WIN_TO_END, Cw.MIN_CLEAN_S = 35.0, 5.0, 20.0
    import sp_pre as P
    r = P.clean(str(Cw.EXT / "set13" / f"{key}.edf"), "13", emap)
    if "drop" in r:
        return key, None
    x = r["x"].astype(np.float64)
    e = np.r_[0, r["bounds"], x.shape[1]]
    peaks = []
    for a, b in zip(e[:-1], e[1:]):
        g = x[:, a:b].std(0)
        pk = np.flatnonzero((g[1:-1] > g[:-2]) & (g[1:-1] > g[2:])) + 1
        peaks.append(x[:, a:b][:, pk])
    P_ = np.concatenate(peaks, axis=1).T  # peaks x 19
    return key, P_ - P_.mean(1, keepdims=True)


def kmeans(X, seed):
    rng = np.random.default_rng(seed)
    Xn = X / np.linalg.norm(X, axis=1, keepdims=True)
    best, bestfit = None, -1
    for _ in range(RESTARTS):
        M = Xn[rng.choice(len(Xn), K, replace=False)]
        for _ in range(100):
            lab = np.abs(Xn @ M.T).argmax(1)
            M2 = M.copy()
            for k in range(K):
                A = Xn[lab == k]
                if len(A) > K:
                    w, v = np.linalg.eigh(A.T @ A)
                    M2[k] = v[:, -1]
            if np.allclose(np.abs((M2 * M).sum(1)), 1, atol=1e-8):
                M = M2
                break
            M = M2
        fit = (np.abs(X @ M.T).max(1) ** 2).sum()
        if fit > bestfit:
            best, bestfit = M, fit
    return best


def gev(P_, M):
    c = P_ @ M.T
    lab = np.abs(c).argmax(1)
    tot = (P_ ** 2).sum()
    return np.array([(c[lab == k, k] ** 2).sum() / tot for k in range(K)])


def match(A, B):
    """order of B's maps that best matches A (max summed |r|); returns order and the matched |r|."""
    r = np.abs(R.spatial_r(A, B))
    best = max(permutations(range(K)), key=lambda p: sum(r[i, p[i]] for i in range(K)))
    return list(best), np.array([r[i, best[i]] for i in range(K)])


def analyse(peaks, rows, seed):
    """rows: DataFrame key, person, cond (1 = experience). Returns per method: min Bonferroni p, max |t|, t per map,
    worst matched r (method a)."""
    out = {}
    sub = lambda keys: np.concatenate([peaks[k][np.random.default_rng(seed).permutation(len(peaks[k]))[:CAP]] for k in keys])
    de, ne = rows[rows.cond == 1], rows[rows.cond == 0]
    Mde, Mne = kmeans(sub(de.key), seed), kmeans(sub(ne.key), seed + 1)
    order, rr = match(Mde, Mne)
    Mne = Mne[order]
    Msh = kmeans(sub(rows.key), seed + 2)
    for meth in ("a", "b"):
        g = []
        for k, c in zip(rows.key, rows.cond):
            M = (Mde if c == 1 else Mne) if meth == "a" else Msh
            g.append(gev(peaks[k], M))
        G = pd.DataFrame(np.array(g), columns=range(K))
        G["person"], G["cond"] = rows.person.to_numpy(), rows.cond.to_numpy()
        pm = G.groupby(["person", "cond"]).mean().unstack("cond")
        pm = pm.dropna()
        t, p = st.ttest_rel(pm.xs(1, axis=1, level="cond"), pm.xs(0, axis=1, level="cond"))
        out[meth] = dict(min_p_bonf=float(min(1.0, np.nanmin(p) * K)), max_t=float(np.nanmax(np.abs(t))),
                         t=np.round(t, 3).tolist(), n_people=int(len(pm)))
    out["a"]["worst_r"] = float(rr.min())
    return out


def _shuffle(args):
    peaks, rows, i = args
    rng = np.random.default_rng(1000 + i)
    r = rows.copy()
    for p, idx in r.groupby("person").groups.items():
        idx = np.asarray(idx)
        r.loc[idx, "cond"] = r.loc[rng.permutation(idx), "cond"].to_numpy()
    return analyse(peaks, r, 5000 + 3 * i)


def run(workers=8):
    b = pd.read_csv(C.WORK / "awakenings_blind.csv", dtype=str, keep_default_na=False)
    df = S.reports("unlock", b)
    df = df[(df.set == "13") & (df.stage == "N2") & df.report.isin(C.REPORTS)].reset_index(drop=True)
    emap, _ = R.egi_map()
    with ProcessPoolExecutor(workers) as ex:
        peaks = {k: P_ for k, P_ in ex.map(_clean, [(k, emap) for k in df.key], chunksize=4) if P_ is not None}
    rows = df[df.key.isin(peaks)][["key", "person", "report"]].copy()
    rows["cond"] = (rows.report == "Experience").astype(int)
    rows = rows.reset_index(drop=True)
    real = analyse(peaks, rows, 77)
    with ProcessPoolExecutor(workers) as ex:
        sh = list(ex.map(_shuffle, [(peaks, rows, i) for i in range(NSHUF)]))
    res = dict(n_awakenings=len(rows), n_experience=int(rows.cond.sum()), real=real)
    for meth in ("a", "b"):
        sig = np.array([s[meth]["min_p_bonf"] < 0.05 for s in sh])
        lo, hi = st.beta.ppf(0.025, sig.sum(), NSHUF - sig.sum() + 1) if sig.sum() else 0.0, st.beta.ppf(0.975, sig.sum() + 1, NSHUF - sig.sum())
        mx = np.array([s[meth]["max_t"] for s in sh])
        res[meth] = dict(false_positive_rate=float(sig.mean()), ci95=[float(lo), float(hi)], inflated=bool(lo > 0.05),
                         real_p_vs_shuffles=float((1 + (mx >= real[meth]["max_t"]).sum()) / (NSHUF + 1)))
    res["a"]["worst_r_shuffles_median"] = float(np.median([s["a"]["worst_r"] for s in sh]))
    (C.WORK / "audit.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run()
