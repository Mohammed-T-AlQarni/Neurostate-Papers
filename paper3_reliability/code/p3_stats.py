"""Agreement statistics for Paper 3 (PLAN.md): ICC(2,1) absolute agreement, Bland-Altman, bootstrap CIs."""
import numpy as np


def icc21(a, b):
    """ICC(2,1): two-way random effects, absolute agreement, single measurement (McGraw & Wong 1996, A-1),
    for two measurements per person. NaN pairs are dropped. Returns (icc, n)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    a, b = a[m], b[m]
    n = a.size
    if n < 3:
        return np.nan, n
    Y = np.column_stack([a, b])
    k = 2
    gm = Y.mean()
    ssr = k * ((Y.mean(1) - gm) ** 2).sum()          # rows (people)
    ssc = n * ((Y.mean(0) - gm) ** 2).sum()          # columns (measurement occasions / methods)
    sse = ((Y - gm) ** 2).sum() - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    den = msr + (k - 1) * mse + k * (msc - mse) / n
    return (msr - mse) / den if den > 0 else np.nan, n


def icc_ci(a, b, n_boot=2000, seed=2026):
    """ICC(2,1) with a 95% percentile interval from a patient bootstrap."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    a, b = a[m], b[m]
    est, n = icc21(a, b)
    if n < 3:
        return est, np.nan, np.nan, n
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        i = rng.integers(0, n, n)
        bs.append(icc21(a[i], b[i])[0])
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    return est, lo, hi, n


def bland_altman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    d = b[m] - a[m]
    md, sd = d.mean(), d.std(ddof=1)
    return md, md - 1.96 * sd, md + 1.96 * sd


def label(icc):
    """Koo & Li 2016."""
    if not np.isfinite(icc):
        return "n/a"
    return "poor" if icc < 0.5 else "moderate" if icc < 0.75 else "good" if icc < 0.9 else "excellent"


def md(df, floatfmt=".3f", index=False):
    """Markdown table without the tabulate package."""
    d = df.reset_index() if index else df
    def f(v):
        if isinstance(v, (float, np.floating)):
            return "" if not np.isfinite(v) else format(v, floatfmt)
        return str(v)
    head = "| " + " | ".join(map(str, d.columns)) + " |"
    sep = "|" + "|".join("---" for _ in d.columns) + "|"
    rows = ["| " + " | ".join(f(v) for v in r) + " |" for r in d.itertuples(index=False)]
    return "\n".join([head, sep] + rows)
