"""Section 12 of PLAN.md (secondary analyses and robustness), run after the unlocked main test.
Does not change any file in the code hash (sp_stats.CODE_FILES); variant cleaning sets sp_config values
inside its own worker processes. Output: WORK/checks.json (aggregate numbers only).

  python sp_checks.py data       robustness on the existing cleaned data, template fits, secondaries
  python sp_checks.py variants   re-clean the test sets with other windows / filter, refit, retest
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import scipy.io as sio
from scipy import stats as st
from scipy.optimize import minimize_scalar

import sp_config as C
import sp_run as R
import sp_stats as S

OUT = C.WORK / "checks.json"
MEAS = [f"{a}_{k}" for k in range(1, 6) for a in ("gev", "dur", "occ")]


def save(key, val):
    d = json.loads(OUT.read_text()) if OUT.exists() else {}
    d[key] = val
    OUT.write_text(json.dumps(d, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))


def strip(r):
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k not in ("Tperm",)}


def base(measures=None):
    """All test-set awakenings with real reports and measures (merge as in sp_analysis.load)."""
    b = pd.read_csv(C.WORK / "awakenings_blind.csv", dtype=str, keep_default_na=False)
    df = S.reports("unlock", b)
    m = pd.read_csv(C.WORK / "measures_19.csv") if measures is None else measures
    df = df.merge(m, on="key").merge(pd.read_csv(C.WORK / "delta.csv"), on="key")
    return df[df.set.isin(C.TEST_SETS)].copy()


def test_col(df, col, ycodes=("Experience",), ncodes=("No experience",), stages=C.STAGES_NREM, block=None, seed=C.SEED):
    """Section 7 test of one column: SD from all N2/N3 awakenings of each set, then informative blocks."""
    nrem = df[df.stage.isin(stages)].copy()
    if block is not None:
        nrem["block"] = block(nrem)
    nrem["z"] = S.standardise(nrem, col, nrem)
    t = nrem[nrem.report.isin(ycodes + ncodes)].copy()
    t["y"] = t.report.isin(ycodes).astype(int)
    inf = S.informative(t, "y")
    if inf.person.nunique() < 2:
        return dict(n_people=int(inf.person.nunique()), note="too few people")
    return strip(S.Design(inf, "y", seed=seed).test(inf["z"].to_numpy()))


def contrast_cols(df, m3, m4, suffix=""):
    df["contrast"] = df[f"gev_{m3}{suffix}"] - df[f"gev_{m4}{suffix}"]
    return df


def frozen():
    fz = json.loads((C.WORK / "maps" / "frozen.json").read_text())
    ch = json.loads((C.WORK / "map4_choice.json").read_text())
    return fz, fz["map3"], ch["author"]


# ------------------------------------------------------------------ conditional logistic (in place of the mixed model)
def esp(w, k):
    """elementary symmetric polynomial of degree k of the values w (dynamic programming)."""
    e = np.zeros(k + 1)
    e[0] = 1.0
    for x in w:
        e[1:] = e[1:] + x * e[:-1]
    return e[k]


def clogit(df):
    """report ~ standardised contrast, conditional on each block (exact conditional likelihood); returns
    log-odds per SD, 95% CI from the observed information and a likelihood-ratio p."""
    # exact form: sum over blocks of b*sum(z of events) - log e_k(exp(b z))
    ev = [(g["z"].to_numpy() - g["z"].mean(), g["y"].to_numpy()) for _, g in df.groupby("block")]

    def nll(b):
        ll = 0.0
        for z, y in ev:
            ll += b * z[y == 1].sum() - np.log(esp(np.exp(b * z), int(y.sum())))
        return -ll
    r = minimize_scalar(nll, bounds=(-2, 2), method="bounded")
    b = r.x
    h = 1e-3
    info = (nll(b + h) - 2 * nll(b) + nll(b - h)) / h ** 2
    se = 1 / np.sqrt(info) if info > 0 else np.nan
    p = st.chi2.sf(2 * (nll(0.0) - nll(b)), 1)
    return dict(log_odds_per_sd=round(b, 4), ci95=[round(b - 1.96 * se, 4), round(b + 1.96 * se, 4)], p=round(p, 4))


def re_meta(df):
    """set-level random-effects (DerSimonian-Laird) estimate of d from per-set tests."""
    ds, ses, names = [], [], []
    for s in C.TEST_SETS:
        r = test_col(df[df.set == s], "contrast")
        if "se" in r and np.isfinite(r["se"]) and r["se"] > 0:
            ds.append(r["d"]); ses.append(r["se"]); names.append(s)
    d, v = np.array(ds), np.array(ses) ** 2
    w = 1 / v
    fe = (w * d).sum() / w.sum()
    Q = (w * (d - fe) ** 2).sum()
    tau2 = max(0.0, (Q - (len(d) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    wr = 1 / (v + tau2)
    est = (wr * d).sum() / wr.sum()
    se = 1 / np.sqrt(wr.sum())
    return dict(per_set=dict(zip(names, [dict(d=round(a, 3), se=round(b, 3)) for a, b in zip(ds, ses)])),
                d=round(est, 4), ci95=[round(est - 1.96 * se, 4), round(est + 1.96 * se, 4)], tau2=round(tau2, 4),
                p=round(2 * st.norm.sf(abs(est / se)), 4))


# ------------------------------------------------------------------ templates
def template_maps(kind, k=None):
    if kind == "koenig":
        km, kl = R.koenig()
        return km, kl
    d = sio.loadmat(r"C:\NeuroState_Fast\tools\microstates\Templates\MetaMaps_2023_06.set", squeeze_me=True,
                    struct_as_record=False)
    lab = [str(c.labels).upper().split("/")[-1] for c in d["chanlocs"]]
    idx = [lab.index(c) for c in C.CH19]
    m = np.asarray(d["msinfo"].MSMaps[k - 1].Maps, float)[:, idx]
    m = m - m.mean(1, keepdims=True)
    return m / np.linalg.norm(m, axis=1, keepdims=True), list(d["msinfo"].MSMaps[k - 1].Labels)


def pick_34(maps, fz_maps, m4_frozen):
    """map 3 = closest to Koenig C; map 4 = closest to the frozen map 4 among the rest (objective rule)."""
    km, kl = R.koenig()
    c = np.abs(R.spatial_r(maps, km))[:, kl.index("C")]
    m3 = int(c.argmax())
    r4 = np.abs(R.spatial_r(maps, fz_maps[m4_frozen - 1][None, :]))[:, 0]
    r4[m3] = -1
    return m3 + 1, int(r4.argmax()) + 1, float(c[m3]), float(r4.max())


def run_data():
    fz, m3, m4 = frozen()
    df = contrast_cols(base(), m3, m4)
    rob = {}
    for s in C.TEST_SETS:
        rob[f"leave_out_set{s}"] = test_col(df[df.set != s], "contrast")
    for k in range(1, 6):
        if k not in (m3, m4):
            d2 = contrast_cols(df.copy(), m3, k)
            rob[f"map4_is_map{k}"] = test_col(d2, "contrast")
    rob["random_effects"] = re_meta(df)
    rob["n2_only"] = test_col(df, "contrast", stages=("N2",))
    night = lambda d: d.block + "|" + d.night
    rob["blocks_by_night"] = test_col(df, "contrast", block=night)
    # conditional logistic
    nrem = df[df.stage.isin(C.STAGES_NREM)].copy()
    nrem["z"] = S.standardise(nrem, "contrast", nrem)
    t = nrem[nrem.report.isin(C.REPORTS)].copy()
    t["y"] = (t.report == "Experience").astype(int)
    rob["conditional_logistic"] = clogit(S.informative(t, "y"))
    save("robust_data", rob)
    print(json.dumps(rob, indent=1))
    # templates
    fz_maps = np.asarray(fz["maps"], float)
    keys = list(df.key)
    tmpl = {}
    for kind, k in [("koenig", None)] + [("meta", k) for k in (4, 5, 6, 7)]:
        maps, labels = template_maps(kind, k)
        a3, a4, r3, r4 = pick_34(maps, fz_maps, m4)
        mt = R.fit_all(maps, f"tmpl_{kind}{k or ''}", keys)
        d2 = contrast_cols(base(mt), a3, a4)
        name = "koenig2002" if kind == "koenig" else f"metamaps_{k}"
        tmpl[name] = dict(map3=labels[a3 - 1], map4=labels[a4 - 1], r_map3_C=round(r3, 3), r_map4_frozen=round(r4, 3),
                          **test_col(d2, "contrast"))
        print(name, tmpl[name], flush=True)
    save("robust_templates", tmpl)
    # secondary analyses (Benjamini-Hochberg over this family)
    sec = {}
    sec["gev_map3"] = test_col(df, f"gev_{m3}")
    sec["gev_map4"] = test_col(df, f"gev_{m4}")
    no9 = df[df.set != "9"]
    sec["any_experience_vs_none_no_set9"] = test_col(no9, "contrast", ycodes=("Experience", "Without recall"))
    sec["without_recall_vs_experience"] = test_col(no9, "contrast", ycodes=("Without recall",), ncodes=("Experience",))
    sec["without_recall_vs_none"] = test_col(no9, "contrast", ycodes=("Without recall",), ncodes=("No experience",))
    sec["share_of_state_effect"] = "not run: the yardstick did not pass (section 12 runs it only if it passes)"
    ps = {k: v["p"] for k, v in sec.items() if isinstance(v, dict) and "p" in v}
    order = sorted(ps, key=ps.get)
    m = len(order)
    q, prev = {}, 1.0
    for i, k in reversed(list(enumerate(order, 1))):
        prev = min(prev, ps[k] * m / i)
        q[k] = round(prev, 4)
    for k in q:
        sec[k]["q_fdr"] = q[k]
    save("secondary", sec)
    print(json.dumps(sec, indent=1))


# ------------------------------------------------------------------ variants needing re-cleaning
VARIANTS = {"last_30s": dict(WIN_FROM_END=35.0, WIN_TO_END=5.0, MIN_CLEAN_S=20.0),
            "window_120s": dict(WIN_FROM_END=120.0, WIN_TO_END=5.0),
            "drop_last_15s": dict(WIN_FROM_END=60.0, WIN_TO_END=15.0),
            "band_2_20hz": dict(L_FREQ=2.0, H_FREQ=20.0)}


def _clean_variant(args):
    key, s, name = args
    import numpy as np
    import sp_config as Cw
    for k, v in VARIANTS[name].items():
        setattr(Cw, k, v)
    import sp_pre as P
    out = Cw.WORK / "variants" / name / "clean" / f"{key}.npz"
    try:
        r = P.clean(str(Cw.EXT / f"set{int(s):02d}" / f"{key}.edf"), s, None)
    except Exception as e:
        return dict(key=key, drop=f"unreadable: {type(e).__name__}")
    if "drop" in r:
        return dict(key=key, drop=r["drop"])
    np.savez(out, x=r["x"], bounds=r["bounds"])
    return dict(key=key, drop="", clean_s=r["qc"]["clean_s"], window_s=r["qc"]["window_s"])


def run_variants(workers=8):
    fz, m3, m4 = frozen()
    maps = np.asarray(fz["maps"], float)
    b = R.blind_table()
    b = b[b.set.isin(C.TEST_SETS) & b.stage.isin(C.STAGES_NREM)]
    res = {}
    for name in VARIANTS:
        d = C.WORK / "variants" / name / "clean"
        d.mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(workers) as ex:
            q = pd.DataFrame(list(ex.map(_clean_variant, [(k, s, name) for k, s in zip(b.key, b.set)], chunksize=4)))
        keys = list(q.key[q["drop"] == ""])
        R.C.CLEAN = d
        mt = R.fit_all(maps, f"var_{name}", keys)
        R.C.CLEAN = C.WORK / "clean"
        df = contrast_cols(base(mt), m3, m4)
        res[name] = dict(kept=len(keys), of=len(q), median_window_s=float(q.window_s.median()), **test_col(df, "contrast"))
        print(name, res[name], flush=True)
    save("robust_variants", res)


if __name__ == "__main__":
    {"data": run_data, "variants": run_variants}[sys.argv[1]]()
