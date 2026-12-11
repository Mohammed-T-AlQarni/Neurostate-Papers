"""Figures for the manuscript (aggregate results only). Run with the eeg_report venv."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mne
import sp_config as C

OUT = Path(__file__).resolve().parents[1] / "manuscript" / "figures"
RES = Path(__file__).resolve().parents[1] / "results"
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6})
MM = 1 / 25.4
INK, ACC, GREY = "#222222", "#1f5fa6", "#9a9a9a"


def save(fig, name):
    for ext, dpi in (("pdf", None), ("png", 600)):
        fig.savefig(OUT / f"{name}.{ext}", dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def fig1():
    fz = json.loads((C.WORK / "maps" / "frozen.json").read_text())
    M = np.array(fz["maps"])
    info = mne.create_info(C.CH19, 128.0, "eeg")
    info.set_montage(mne.channels.make_standard_montage("standard_1020"), match_case=False)
    # array index (1-based) -> label; map 3 = array 2, map 4 = array 5 (author and AI rater)
    order = [(2, "Map 3\n(C-like, r = 0.94)"), (5, "Map 4\n(chosen by both raters)"),
             (4, "A-like map\n(r = 0.90 with A)"), (1, "B-like map\n(r = 0.86 with B)"),
             (3, "D-like map\n(r = 0.90 with D)")]
    fig, ax = plt.subplots(1, 5, figsize=(174 * MM, 42 * MM))
    for a, (i, lab) in zip(ax, order):
        m = M[i - 1] - M[i - 1].mean()
        mne.viz.plot_topomap(m, info, axes=a, show=False, contours=0, sensors=True, cmap="RdBu_r")
        a.set_title(lab, fontsize=8)
    save(fig, "Fig1_maps")


def fig2():
    r = json.loads((RES / "results_unlock.json").read_text())
    c = json.loads((RES / "checks.json").read_text())
    d, t, v = c["robust_data"], c["robust_templates"], c["robust_variants"]
    rows = [("Main test (pre-registered)", r["main"], "main"), None,
            ("Without Rome", d["leave_out_set9"], ""), ("Without Turku", d["leave_out_set16"], ""),
            ("Without USA", d["leave_out_set1"], ""), ("Without Oslo evening", d["leave_out_set17"], ""),
            ("Without Oslo morning", d["leave_out_set18"], ""), ("Without flagged awakenings", r["without_flagged"], ""),
            ("N2 only", d["n2_only"], ""), ("Blocks split by night", d["blocks_by_night"], ""),
            ("Last 30 s", v["last_30s"], ""), ("120-s window", v["window_120s"], ""),
            ("Last 15 s dropped", v["drop_last_15s"], ""), ("2-20 Hz band", v["band_2_20hz"], ""),
            ("Koenig 2002 maps C - D", t["koenig2002"], ""), ("MetaMaps 4 maps", t["metamaps_4"], ""),
            ("MetaMaps 5 maps", t["metamaps_5"], ""), ("MetaMaps 6 maps", t["metamaps_6"], ""),
            ("MetaMaps 7 maps", t["metamaps_7"], ""),
            ("Random effects by dataset (95%)", {"d": d["random_effects"]["d"], "ci90": d["random_effects"]["ci95"]}, ""),
            None,
            ("Map 4 replaced by A-like map", d["map4_is_map4"], "alt"), ("Map 4 replaced by B-like map", d["map4_is_map1"], "alt"),
            ("Map 4 replaced by D-like map", d["map4_is_map3"], "alt"), None,
            ("Posterior 1-4 Hz power (benchmark)", r["delta_benchmark"], "bench")]
    fig, ax = plt.subplots(figsize=(150 * MM, 125 * MM))
    y, ticks, labs = 0, [], []
    for row in rows:
        y -= 1
        if row is None:
            continue
        lab, e, kind = row
        lo, hi = e["ci90"]
        col = ACC if kind == "main" else INK
        ax.plot([lo, hi], [y, y], color=col, lw=1.4 if kind == "main" else 0.9, solid_capstyle="butt")
        ax.plot(e["d"], y, "D" if kind == "main" else "o", color=col, ms=5 if kind == "main" else 3.5,
                mfc=col if kind != "bench" else "white", mew=0.9)
        ticks.append(y); labs.append(lab)
    ax.axvspan(-0.4, 0.4, color="#e9eef5", zorder=0)
    for xv in (-0.4, 0.4):
        ax.axvline(xv, color=GREY, lw=0.6, ls="--", zorder=0)
    ax.axvline(0, color=GREY, lw=0.6, zorder=0)
    ax.set_yticks(ticks); ax.set_yticklabels(labs)
    ax.set_ylim(y - 0.7, 0.3)
    ax.set_xlim(-0.6, 0.6)
    ax.set_xlabel("Effect of reported experience, d (within-block SD); 90% interval")
    ax.text(0, 0.15, "margin ±0.4", ha="center", va="bottom", color="#555555", fontsize=7)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "Fig2_forest")


def fig3():
    a = json.loads((RES / "audit.json").read_text())
    tcrit = 2.712  # two-sided .05/5 with 38 df
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(150 * MM, 58 * MM), gridspec_kw={"width_ratios": [1.15, 1]})
    for x, meth, lab in ((0, "a", "Maps learned\nper condition"), (1, "b", "Maps learned\nfrom both")):
        tv = np.array(a["real"][meth]["t"])
        a1.scatter(np.full(5, x) + np.linspace(-0.12, 0.12, 5), tv, s=16, color=INK, zorder=3)
    a1.axhspan(-tcrit, tcrit, color="#e9eef5", zorder=0)
    a1.axhline(0, color=GREY, lw=0.6)
    a1.set_xticks([0, 1]); a1.set_xticklabels(["Maps learned\nper condition", "Maps learned\nfrom both"])
    a1.set_xlim(-0.5, 1.5)
    a1.set_ylabel("Paired t, experience vs none\n(one point per map)")
    a1.text(1.45, tcrit + 0.2, "Bonferroni threshold", ha="right", fontsize=7, color="#555555")
    a1.set_title("a  Real reports", loc="left", fontsize=8, fontweight="bold")
    rates = [(a["a"]["false_positive_rate"], a["a"]["ci95"]), (a["b"]["false_positive_rate"], a["b"]["ci95"])]
    for x, (rt, (lo, hi)) in enumerate(rates):
        a2.bar(x, rt * 100, width=0.5, color=INK if x == 0 else GREY)
        a2.plot([x, x], [lo * 100, hi * 100], color="black", lw=0.9)
        a2.text(x, hi * 100 + 3, f"{rt * 100:.0f}%", ha="center", fontsize=8)
    a2.axhline(5, color=ACC, lw=0.9, ls="--")
    a2.text(0.5, 7, "expected 5%", ha="center", fontsize=7, color=ACC)
    a2.set_xticks([0, 1]); a2.set_xticklabels(["Maps learned\nper condition", "Maps learned\nfrom both"])
    a2.set_xlim(-0.5, 1.5); a2.set_ylim(0, 105)
    a2.set_ylabel("Shuffled data sets with a\nsignificant map (%), 95% CI")
    a2.set_title("b  Reports shuffled 200 times", loc="left", fontsize=8, fontweight="bold")
    for ax in (a1, a2):
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    save(fig, "Fig3_audit")


if __name__ == "__main__":
    fig1(); fig2(); fig3()
    print("ok")
