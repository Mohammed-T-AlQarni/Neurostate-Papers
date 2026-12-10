"""PLAN.md amendment 4: Q8 state vs trait (vigilance-adjusted agreement), Q9 smallest real change and sample sizes.
Appends to new_papers/paper3/results/paper3_results.md (aggregate only)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import p3_analyze as A  # noqa: E402
import p3_stats as S  # noqa: E402

RNG_SEED = 2026
COLS = A.COLS


def slope(dx, dv):
    """OLS slope and R^2 of dx on dv with intercept."""
    m = np.isfinite(dx) & np.isfinite(dv)
    X = np.c_[np.ones(m.sum()), dv[m]]
    coef, *_ = np.linalg.lstsq(X, dx[m], rcond=None)
    pred = X @ coef
    ss = ((dx[m] - dx[m].mean()) ** 2).sum()
    return coef[1], 1 - ((dx[m] - pred) ** 2).sum() / ss if ss > 0 else np.nan


def adjusted_icc(x1, x2, v1, v2, rng):
    """10-fold cross-fitted within-person vigilance correction, then ICC(2,1)."""
    n = len(x1)
    folds = rng.permutation(n) % 10
    vbar = np.nanmean(np.r_[v1, v2])
    a1, a2 = x1.copy(), x2.copy()
    for k in range(10):
        tr, te = folds != k, folds == k
        b, _ = slope(x2[tr] - x1[tr], v2[tr] - v1[tr])
        a1[te] = x1[te] - b * (v1[te] - vbar)
        a2[te] = x2[te] - b * (v2[te] - vbar)
    return S.icc21(pd.Series(a1), pd.Series(a2))[0], a1, a2


def main():
    v1w, v2w = A.wide(A.load("v1_k19", "visits")), A.wide(A.load("v2_k19", "visits"))
    v1w, v2w = v1w.align(v2w, join="inner", axis=0)
    at = pd.read_csv(A.W / "visits" / "alpha_theta.csv").pivot(index="key", columns="visit", values="alpha_theta")
    at = np.log(at.reindex(v1w.index))
    vv1, vv2 = at.v1.to_numpy(), at.v2.to_numpy()
    iaf = pd.DataFrame([dict(key=k, v1=A.alpha_peak(A.VISITS / "v1" / f"{k}.npz"),
                             v2=A.alpha_peak(A.VISITS / "v2" / f"{k}.npz")) for k in v1w.index]).set_index("key")
    series = [(c, v1w[c].to_numpy(float), v2w[c].to_numpy(float)) for c in COLS]
    series.append(("alpha_peak_Hz", iaf.v1.to_numpy(float), iaf.v2.to_numpy(float)))
    n = len(v1w)
    rows, adj_store = [], {}
    for name, x1, x2 in series:
        b, r2 = slope(x2 - x1, vv2 - vv1)
        raw = S.icc21(pd.Series(x1), pd.Series(x2))[0]
        rng = np.random.default_rng(RNG_SEED)
        adj, a1, a2 = adjusted_icc(x1, x2, vv1, vv2, rng)
        adj_store[name] = (a1, a2)
        bs_raw, bs_adj = [], []
        brng = np.random.default_rng(RNG_SEED)
        for _ in range(1000):
            ix = brng.integers(0, n, n)
            bs_raw.append(S.icc21(pd.Series(x1[ix]), pd.Series(x2[ix]))[0])
            bs_adj.append(adjusted_icc(x1[ix], x2[ix], vv1[ix], vv2[ix], brng)[0])
        d = np.array(bs_adj) - np.array(bs_raw)
        rows.append(dict(measure=name, slope_per_log_unit=b, R2_change=r2, ICC=raw,
                         ICC_adjusted=adj, adj_lo95=np.nanpercentile(bs_adj, 2.5),
                         adj_hi95=np.nanpercentile(bs_adj, 97.5), gain=adj - raw,
                         gain_lo95=np.nanpercentile(d, 2.5), gain_hi95=np.nanpercentile(d, 97.5)))
    q8 = pd.DataFrame(rows)

    h7a, h7b = A.wide(A.load("k19_h7a")), A.wide(A.load("k19_h7b"))
    h7a, h7b = h7a.align(h7b, join="inner", axis=0)
    rows = []
    for name, x1, x2 in series[:-1]:
        med = np.nanmedian(x1)
        sd_diff = np.nanstd(x2 - x1, ddof=1)
        sem = sd_diff / np.sqrt(2)
        mdc = 1.96 * np.sqrt(2) * sem
        a1, a2 = adj_store[name]
        sd_diff_adj = np.nanstd(a2 - a1, ddof=1)
        hd = (h7b[name] - h7a[name]).to_numpy(float)
        sem_h = np.nanstd(hd, ddof=1) / np.sqrt(2)
        delta = 0.10 * med
        rows.append(dict(measure=name, median_v1=med, SEM=sem, MDC95=mdc, MDC95_pct=100 * mdc / med,
                         MDC95_same_recording=1.96 * np.sqrt(2) * sem_h,
                         MDC95_same_recording_pct=100 * 1.96 * np.sqrt(2) * sem_h / med,
                         n_paired_10pct=int(np.ceil(((1.96 + 0.84) * sd_diff / delta) ** 2)),
                         n_paired_10pct_adjusted=int(np.ceil(((1.96 + 0.84) * sd_diff_adj / delta) ** 2)),
                         n_per_group_10pct=int(np.ceil(2 * ((1.96 + 0.84) * np.nanstd(x1, ddof=1) / delta) ** 2))))
    q9 = pd.DataFrame(rows)
    out = ["", "## Amendment 4 (computed after the amendment was pushed, commit 774f7f4)", "",
           "### Q8. State vs trait: vigilance-adjusted agreement between visits (n = %d)" % n, "",
           "Slope and R2: change in the measure regressed on change in log alpha/theta. Adjusted ICC: within-person "
           "vigilance correction, 10-fold cross-fitted; 95% intervals from 1,000 person resamples.", "",
           S.md(q8, floatfmt=".3f"), "",
           "### Q9. Smallest real change and sample sizes", "",
           "SEM = SD of visit differences / sqrt 2; MDC95 = 1.96 * sqrt 2 * SEM. Sample sizes for a change of 10% of "
           "the visit-1 median, alpha 0.05 two-sided, power 0.80.", "",
           S.md(q9, floatfmt=".2f"), ""]
    f = A.RES / "paper3_results.md"
    txt = f.read_text(encoding="utf-8")
    if "## Amendment 4" not in txt:
        f.write_text(txt + "\n".join(out), encoding="utf-8")
    print("\n".join(out))
    q8.to_csv(A.RES / "q8_state_trait.csv", index=False)
    q9.to_csv(A.RES / "q9_mdc_samplesize.csv", index=False)


if __name__ == "__main__":
    main()
