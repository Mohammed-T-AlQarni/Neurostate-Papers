"""Paper 3 figures (aggregate only) -> new_papers/paper3/manuscript/fig1..3.png (300 dpi)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import p3_analyze as A  # noqa: E402
import p3_stats as S  # noqa: E402

OUT = Path(r"G:\NeuroState\Claude_Workspace\new_papers\paper3\manuscript")
OUT.mkdir(parents=True, exist_ok=True)
C1, C2, C3 = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
NAMES = {"duration_ms": "Duration", "occurrence": "Occurrence", "coverage": "Coverage"}
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False})
COLS = A.COLS
LABELS = [f"{NAMES[c.rsplit('_', 1)[0]]} {c[-1]}" for c in COLS]


def bands(ax):
    for lo, hi, t in ((0, .5, "poor"), (.5, .75, "moderate"), (.75, .9, "good"), (.9, 1.0, "excellent")):
        ax.axvspan(lo, hi, color="#f4f4f4" if t in ("poor", "good") else "#ffffff", zorder=0)
        ax.text((lo + hi) / 2, 1.005, t, ha="center", va="bottom", color=INK2, fontsize=6.5,
                transform=ax.get_xaxis_transform())


def dotplot(ax, series, title):
    y = np.arange(len(COLS))[::-1].astype(float)
    off = np.linspace(-0.22, 0.22, len(series))
    for (name, vals, lo, hi, col, mk), o in zip(series, off):
        if lo is not None:
            ax.hlines(y + o, lo, hi, color=col, lw=1, zorder=2)
        ax.scatter(vals, y + o, s=22, color=col, marker=mk, edgecolor="white", linewidth=0.8, zorder=3,
                   label=name)
    ax.set_yticks(y, LABELS)
    for k in (3.5, 7.5):
        ax.axhline(k, color=GRID, lw=0.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(-1, len(COLS))
    ax.set_xlabel("ICC(2,1), absolute agreement")
    ax.set_title(title, loc="left", fontsize=9, color=INK, fontweight="bold", pad=14)
    bands(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=1, frameon=False, fontsize=7)


def icc_set(a, b, ci=False):
    a, b = a.align(b, join="inner", axis=0)
    if ci:
        r = [S.icc_ci(a[c], b[c], n_boot=1000)[:3] for c in COLS]
        return [x[0] for x in r], [x[1] for x in r], [x[2] for x in r]
    return [S.icc21(a[c], b[c])[0] for c in COLS], None, None


def main():
    w = A.wide
    k19 = w(A.load("k19"))
    v1, v2 = w(A.load("v1_k19", "visits")), w(A.load("v2_k19", "visits"))
    vk = pd.read_csv(A.W / "visits" / "keys.csv").set_index("key")
    ya = vk.years_apart.reindex(v1.index)
    far = v1.index[(ya >= 1).fillna(False).values]
    h = icc_set(w(A.load("k19_h7a")), w(A.load("k19_h7b")))
    allv = icc_set(v1, v2, ci=True)
    farv = icc_set(v1.loc[far], v2.reindex(far))

    fig, ax = plt.subplots(figsize=(3.4, 4.6), dpi=300)
    dotplot(ax, [("Same recording: minutes 0-7 vs 7-14 (n = 2,029)", h[0], None, None, C1, "o"),
                 ("Two visits, all (n = 325), with 95% CI", *allv, C2, "s"),
                 ("Two visits, 1 year or more apart (n = 97)", farv[0], None, None, C3, "^")],
            "Within a recording vs between visits")
    fig.savefig(OUT / "fig1.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    perm, _ = A.study_to_koenig()
    st = w(A.load("st19")).rename(columns={f"{m}_{s}": f"{m}_{kk}" for m in A.MEAS for s, kk in perm.items()})
    fig, ax = plt.subplots(figsize=(3.4, 4.6), dpi=300)
    dotplot(ax, [("10 vs 19 electrodes", icc_set(k19, w(A.load("k10")))[0], None, None, C1, "o"),
                 ("Koenig 2002 maps vs study maps", icc_set(k19, st)[0], None, None, C2, "s"),
                 ("GFP-peak vs all-sample fitting", icc_set(k19, w(A.load("k19"), "smooth"))[0], None, None,
                  C3, "^")],
            "Agreement between analysis choices (n = 2,094)")
    fig.savefig(OUT / "fig3.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    rows = []
    for k in (1, 2, 3, 5, 7, 10):
        v = icc_set(w(A.load(f"k19_m{k}")), k19)[0]
        rows.append(("first", k, np.median(v), np.percentile(v, 25), np.percentile(v, 75), min(v)))
    for k in (1, 2, 3, 5, 7):
        v = icc_set(w(A.load(f"k19_h{k}a")), w(A.load(f"k19_h{k}b")))[0]
        rows.append(("half", k, np.median(v), np.percentile(v, 25), np.percentile(v, 75), min(v)))
    d = pd.DataFrame(rows, columns=["kind", "k", "med", "q1", "q3", "mn"])
    fig, ax = plt.subplots(figsize=(3.4, 2.6), dpi=300)
    for kind, col, mk, lab in (("first", C1, "o", "First k minutes vs all 14 minutes"),
                               ("half", C2, "s", "Two separate k-minute pieces")):
        e = d[d.kind == kind]
        ax.fill_between(e.k, e.q1, e.q3, color=col, alpha=0.18, lw=0)
        ax.plot(e.k, e.med, color=col, lw=2, marker=mk, ms=4, label=lab)
    ax.axhline(0.75, color=INK2, lw=0.8, ls=(0, (3, 2)))
    ax.text(10.1, 0.752, "good", color=INK2, fontsize=7, va="bottom", ha="right")
    ax.set_ylim(0.7, 1.0)
    ax.set_xticks([1, 2, 3, 5, 7, 10])
    ax.set_xlabel("Minutes of clean EEG (k)")
    ax.set_ylabel("ICC(2,1), median of 12 measures")
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_title("Recording length (n = 2,029 to 2,089)", loc="left", fontsize=9, color=INK, fontweight="bold")
    ax.legend(frameon=False, fontsize=7, loc="lower center", bbox_to_anchor=(0.55, 0.19))
    fig.text(0.01, -0.13, "Line: median; band: middle half of the 12 measures. At 3 minutes one recording lowers "
                          "the ICC of map C duration\nto about 0 (see text).", fontsize=6.5, color=INK2)
    fig.savefig(OUT / "fig2.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    d.to_csv(OUT / "fig2_data.csv", index=False)
    print(d.round(3).to_string())


if __name__ == "__main__":
    main()
