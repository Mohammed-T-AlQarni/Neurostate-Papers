"""Paper 3 analyses (PLAN.md Q2-Q7, amendments 1-2) -> new_papers/paper3/results/paper3_results.md (aggregate only).

Main values: MICROSTATELAB 'peak' setting, Koenig maps, 19 channels. No epilepsy-vs-control comparison of the
measures is reported here (that is Paper 2's question); groups appear only as "TUAB normals" vs
"people with epilepsy" for fit and reliability, as planned.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).parent))
import ms_core as M  # noqa: E402
import p3_stats as S  # noqa: E402

W = Path(r"G:\NeuroState\Claude_Workspace\new_papers\paper3\work")
RES = Path(r"G:\NeuroState\Claude_Workspace\new_papers\paper3\results")
MEAS = ["duration_ms", "occurrence", "coverage"]
LAB = "ABCD"
EPI = ["tuep_epi", "tueg_y", "tusz_y"]
NORM = ["tuab_train", "tuab_eval"]


def wide(df, setting="peak"):
    d = df[df.setting == setting]
    w = d.pivot(index="key", columns="map", values=MEAS)
    w.columns = [f"{m}_{k}" for m, k in w.columns]
    g = d.groupby("key")[["gev_total"]].first()
    return w.join(g)


def load(name, folder="bulk"):
    f = W / folder / f"{name}.csv.gz"
    return pd.read_csv(f) if f.is_file() else None


COLS = [f"{m}_{k}" for m in MEAS for k in LAB]


def icc_table(a, b, title, ci=True):
    a, b = a.align(b, join="inner", axis=0)
    rows = []
    for c in COLS:
        if ci:
            e, lo, hi, n = S.icc_ci(a[c], b[c], n_boot=1000)
            rows.append(dict(measure=c, ICC=e, lo95=lo, hi95=hi, n=n, level=S.label(e)))
        else:
            e, n = S.icc21(a[c], b[c])
            rows.append(dict(measure=c, ICC=e, n=n, level=S.label(e)))
    t = pd.DataFrame(rows)
    return [f"### {title}", "", S.md(t, index=False, floatfmt=".3f"), ""], t


def study_to_koenig():
    k = M.load_maps("koenig")[0]
    s = M.load_maps("study")[0]
    r = np.abs(np.corrcoef(s, k)[:4, 4:])
    import itertools
    p = max(itertools.permutations(range(4)), key=lambda q: sum(r[i, q[i]] for i in range(4)))
    return {LAB[i]: LAB[p[i]] for i in range(4)}, {LAB[p[i]]: float(r[i, p[i]]) for i in range(4)}


VISITS = Path(r"C:\NeuroState_Fast\work\visits")


def alpha_peak(path):
    """Individual alpha peak frequency: posterior channels (P3 P4 O1 O2), Welch spectrum of x_ms, peak 7-13 Hz."""
    from scipy.signal import welch
    x = np.asarray(np.load(path)["x_ms"], dtype=np.float64)[:, [13, 15, 17, 18], :]
    f, pw = welch(x, fs=M.SFREQ, nperseg=512, axis=-1)
    pw = pw.mean(axis=(0, 1))
    band = (f >= 7) & (f <= 13)
    return float(f[band][np.argmax(pw[band])])


def q3_controls(v1, v2):
    """PLAN.md amendment 3: shuffle control, positive control, same-equipment check, separate visits."""
    import p3_visits as V
    out = ["## Q3 controls (amendment 3)", ""]
    a, b = v1.align(v2, join="inner", axis=0)
    rng = np.random.default_rng(2026)
    n = len(a)
    sh = {c: [] for c in COLS}
    for _ in range(1000):
        while True:
            perm = rng.permutation(n)
            if not (perm == np.arange(n)).any():
                break
        bp = b.iloc[perm].set_axis(a.index)
        for c in COLS:
            sh[c].append(S.icc21(a[c], bp[c])[0])
    rows = [dict(measure=c, shuffled_ICC_mean=np.nanmean(v), shuffled_ICC_p95=np.nanpercentile(v, 95))
            for c, v in sh.items()]
    out += ["### 1. Shuffle control (visit 1 paired with another person's visit 2; 1,000 shuffles)", "",
            S.md(pd.DataFrame(rows), floatfmt=".3f"), ""]
    iaf = pd.DataFrame([dict(key=k, v1=alpha_peak(VISITS / "v1" / f"{k}.npz"),
                             v2=alpha_peak(VISITS / "v2" / f"{k}.npz")) for k in a.index]).set_index("key")
    e, lo, hi, nn = S.icc_ci(iaf.v1, iaf.v2, n_boot=1000)
    out += ["### 2. Positive control: individual alpha peak frequency, visit 1 vs visit 2", "",
            f"ICC(2,1) {e:.3f} [{lo:.3f}, {hi:.3f}], n = {nn}; median {iaf.v1.median():.2f} Hz.", ""]
    p = V.people().set_index("key")
    recs = pd.read_csv(V.RECS, dtype=str).drop_duplicates("path").set_index("path")  # a file can be listed twice
    mont = {k: (recs.montage.get(p.loc[k, "v1"][0]), recs.montage.get(p.loc[k, "v2"][0])) for k in a.index}
    same = pd.Series({k: m[0] == m[1] for k, m in mont.items()})
    out += [f"### 3. Same-equipment check (montage of the first recording of each visit)", "",
            f"Same montage at both visits: {int(same.sum())}; different: {int((~same).sum())}.", ""]
    rows = []
    for c in COLS:
        r = dict(measure=c)
        for nm, m in (("ICC_same_montage", same), ("ICC_different_montage", ~same)):
            ix = m[m].index
            r[nm] = S.icc21(a.loc[ix, c], b.loc[ix, c])[0] if len(ix) >= 3 else np.nan
        rows.append(r)
    out += [S.md(pd.DataFrame(rows), floatfmt=".3f"), ""]
    overlap = sum(bool(set(p.loc[k, "v1"]) & set(p.loc[k, "v2"])) for k in a.index)
    out += ["### 4. Separate visits", "", f"People with a recording file in both visits: {overlap} of {n}.", ""]
    return out


def main():
    RES.mkdir(parents=True, exist_ok=True)
    keys = pd.read_csv(W / "bulk" / "keys.csv", dtype={"pid": str}).set_index("key")
    grp = keys.group
    out = ["# Paper 3 results (aggregate)", "",
           "Method: MICROSTATELAB (commit 3e142e3) under GNU Octave 11.3.0, default GFP-peak fitting, Koenig 2002",
           "maps, 19 channels, cleaned Study 1 windows (PLAN.md with amendments 1-2). ICC = ICC(2,1) absolute",
           "agreement, 95% patient-bootstrap interval; levels after Koo & Li 2016.", ""]
    k19 = load("k19")
    main_w = wide(k19)
    n = len(main_w)
    out += ["## Main values (all TUH people pooled; descriptive)", "",
            f"People: {n}. Median [IQR] per map:", ""]
    desc = []
    for m in MEAS:
        for k in LAB:
            v = main_w[f"{m}_{k}"]
            desc.append(dict(measure=f"{m}_{k}", median=v.median(), q1=v.quantile(.25), q3=v.quantile(.75)))
    out += [S.md(pd.DataFrame(desc), index=False, floatfmt=".2f"), ""]
    out += [f"GEV (total, Koenig maps): median {main_w.gev_total.median():.3f} "
            f"[{main_w.gev_total.quantile(.25):.3f}, {main_w.gev_total.quantile(.75):.3f}]", ""]

    # Q2 map choice
    st = load("st19")
    if st is not None:
        st_w = wide(st)
        perm, rr = study_to_koenig()
        ren = {f"{m}_{s}": f"{m}_{kk}" for m in MEAS for s, kk in perm.items()}
        st_w = st_w.rename(columns=ren)
        out += ["## Q2. Map choice: Koenig 2002 vs our study template", "",
                "Study map -> closest Koenig map (|r|): " + ", ".join(f"{s}->{perm[s]} ({rr[perm[s]]:.2f})"
                                                                     for s in LAB), ""]
        g = main_w.gev_total.to_frame("koenig").join(st_w.gev_total.to_frame("study"), how="inner")
        for nm, gs in (("TUAB normals", NORM), ("people with epilepsy", EPI), ("all", None)):
            gg = g if gs is None else g[grp.reindex(g.index).isin(gs)]
            out.append(f"- GEV {nm} (n={len(gg)}): Koenig median {gg.koenig.median():.3f}, study template "
                       f"{gg.study.median():.3f}; difference (study - Koenig) median "
                       f"{(gg.study - gg.koenig).median():.3f}")
        out.append("")
        lines, _ = icc_table(main_w, st_w, "Agreement of each measure, Koenig vs study template maps", ci=False)
        out += lines

    # Q4 minutes
    out += ["## Q4. How many minutes are enough?", ""]
    full = main_w
    rows = []
    for k in (1, 2, 3, 5, 7, 10):
        d = load(f"k19_m{k}")
        if d is None:
            continue
        a, b = wide(d).align(full, join="inner", axis=0)
        icc = {c: S.icc21(a[c], b[c])[0] for c in COLS}
        rows.append(dict(minutes=k, n=len(a), min_ICC=min(icc.values()), median_ICC=np.median(list(icc.values())),
                         worst=min(icc, key=icc.get)))
    if rows:
        out += ["First k minutes vs all 14 minutes:", "", S.md(pd.DataFrame(rows), index=False,
                                                                                         floatfmt=".3f"), ""]
    rows = []
    for k in (1, 2, 3, 5, 7):
        a, b = load(f"k19_h{k}a"), load(f"k19_h{k}b")
        if a is None or b is None:
            continue
        a, b = wide(a).align(wide(b), join="inner", axis=0)
        icc = {c: S.icc21(a[c], b[c])[0] for c in COLS}
        rows.append(dict(minutes=k, n=len(a), min_ICC=min(icc.values()), median_ICC=np.median(list(icc.values())),
                         worst=min(icc, key=icc.get)))
    if rows:
        t = pd.DataFrame(rows)
        ok = t[t.min_ICC >= 0.75]
        out += ["Split-half: two independent k-minute pieces of the same recording:", "",
                S.md(t, index=False, floatfmt=".3f"), "",
                f"Smallest piece with every measure at ICC >= 0.75: "
                f"{int(ok.minutes.min()) if len(ok) else 'none up to 7'} minutes.", ""]

    # Q5 channels
    k10 = load("k10")
    if k10 is not None:
        w10 = wide(k10)
        lines, t = icc_table(main_w, w10, "Q5. 19 vs 10 channels (Koenig maps restricted, not refitted)",
                             ci=False)
        ba = [dict(measure=c, **dict(zip(["mean_diff_10_minus_19", "loa_low", "loa_high"],
                                        S.bland_altman(*main_w[c].align(w10[c], join="inner"))))) for c in COLS]
        out += lines + ["Bland-Altman (10 minus 19 channels):", "",
                        S.md(pd.DataFrame(ba), index=False, floatfmt=".2f"), ""]

    # Q6 fitting method
    sm = wide(k19, "smooth")
    lines, _ = icc_table(main_w, sm, "Q6. GFP-peak fitting (main) vs all-sample fitting with smoothing", ci=False)
    out += lines

    # Q7 vigilance
    vg = load("vigilance")
    if vg is not None:
        v = vg.set_index("key").alpha_theta
        rows = [dict(measure=c, spearman_rho=spearmanr(*main_w[c].align(v, join="inner"), nan_policy="omit")[0])
                for c in COLS]
        out += ["## Q7. Drowsiness index (posterior alpha/theta ratio) vs each measure", "",
                f"Alpha/theta median {v.median():.2f} [{v.quantile(.25):.2f}, {v.quantile(.75):.2f}].", "",
                S.md(pd.DataFrame(rows), index=False, floatfmt=".3f"), ""]

    # Q3 repeat visits
    vk = W / "visits" / "keys.csv"
    if (W / "visits" / "v1_k19.csv.gz").is_file():
        vkeys = pd.read_csv(vk, dtype={"pid": str}).set_index("key")
        v1, v2 = wide(load("v1_k19", "visits")), wide(load("v2_k19", "visits"))
        out += ["## Q3. Repeat visits (visit 1 vs visit 2)", "",
                "Visits cleaned from EDF with the Study 1 code; >= 3 clean minutes at both visits.", ""]
        for nm, gs in (("All", None), ("TUAB normals", NORM), ("People with epilepsy (TUEP, TUSZ)", ["tuep_epi", "tusz_y"]),
                       ("TUEP no epilepsy", ["tuep_ctrl"])):
            ix = v1.index if gs is None else v1.index[vkeys.group.reindex(v1.index).isin(gs)]
            lines, _ = icc_table(v1.loc[ix], v2.reindex(ix), f"{nm} (19 channels)")
            out += lines
        ya = vkeys.years_apart.reindex(v1.index)
        for nm, m in (("same calendar year", ya == 0), ("1 year or more apart", ya >= 1)):
            ix = v1.index[m.fillna(False).values]
            lines, _ = icc_table(v1.loc[ix], v2.reindex(ix), f"All, {nm}", ci=False)
            out += lines
        if (W / "visits" / "v1_k10.csv.gz").is_file():
            a, b = wide(load("v1_k10", "visits")), wide(load("v2_k10", "visits"))
            lines, _ = icc_table(a, b, "All, 10 channels", ci=False)
            out += lines
        h7a, h7b = load("k19_h7a"), load("k19_h7b")
        if h7a is not None and h7b is not None:
            lines, _ = icc_table(wide(h7a), wide(h7b), "Upper bound: minutes 0-7 vs 7-14 of the same recording "
                                                       "(all TUH people)", ci=False)
            out += lines
        at = pd.read_csv(W / "visits" / "alpha_theta.csv").pivot(index="key", columns="visit", values="alpha_theta")
        dat = (at.v2 - at.v1)
        rows = [dict(measure=c, rho_change_vs_alpha_theta_change=spearmanr(*(v2[c] - v1[c]).align(dat, join="inner"),
                                                                            nan_policy="omit")[0]) for c in COLS]
        out += ["Change between visits vs change in the drowsiness index (Spearman):", "",
                S.md(pd.DataFrame(rows), index=False, floatfmt=".3f"), ""]
        out += q3_controls(v1, v2)

    (RES / "paper3_results.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
