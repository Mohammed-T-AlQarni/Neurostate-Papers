"""Runs sections 7-10 of PLAN.md on the fitted measures.

  python sp_analysis.py dry      plan step 6: reports shuffled within blocks; writes WORK/results_dry.json
  python sp_analysis.py unlock   plan step 7: real reports, once, after WORK/UNLOCK.json holds the code hash

Needs WORK/measures_19.csv, WORK/measures_15.csv, WORK/delta.csv, WORK/maps/frozen.json (map order, gate)
and WORK/map4_choice.json ({"author": k, "ai_rater": k}, maps numbered 1-5).
"""
import json
import sys

import numpy as np
import pandas as pd

import sp_config as C
import sp_stats as S


def load(mode):
    b = pd.read_csv(C.WORK / "awakenings_blind.csv", dtype=str, keep_default_na=False)
    df = S.reports(mode, b)
    q = pd.read_csv(C.WORK / "qc.csv", dtype={"key": str})
    flag = q.set_index("key")["units_flag"].fillna(False).astype(bool)
    m19 = pd.read_csv(C.WORK / "measures_19.csv")
    m15 = pd.read_csv(C.WORK / "measures_15.csv")
    dl = pd.read_csv(C.WORK / "delta.csv")
    df = df.merge(m19, on="key").merge(m15.add_suffix("_15").rename(columns={"key_15": "key"}), on="key").merge(dl, on="key")
    cov = df[[f"cov_{k}" for k in range(1, 6)]].max(axis=1)
    df["flagged"] = df.key.map(flag).fillna(False) | (cov > 90) | (df["assigned"] < 0.5)  # section 5.8
    return df


def run(mode):
    fz = json.loads((C.WORK / "maps" / "frozen.json").read_text())
    ch = json.loads((C.WORK / "map4_choice.json").read_text())
    m3 = fz["map3"]
    gate = fz["r_map3_koenigC"] >= C.GATE_R and ch["author"] == ch["ai_rater"] and ch["author"] != m3
    m4 = ch["author"]
    df = load(mode)
    df = df[df.set.isin(C.TEST_SETS)].copy()
    df["contrast"] = df[f"gev_{m3}"] - df[f"gev_{m4}"]
    df["contrast_15"] = df[f"gev_{m3}_15"] - df[f"gev_{m4}_15"]
    nrem = df[df.stage.isin(C.STAGES_NREM)].copy()
    meas = [f"{a}_{k}" for k in range(1, 6) for a in ("gev", "dur", "occ")]
    for col in ["contrast", "contrast_15", "delta_post"] + meas:
        nrem[col + "_z"] = S.standardise(nrem, col, nrem)
    main = nrem[nrem.report.isin(C.REPORTS)].copy()
    main["y"] = (main.report == "Experience").astype(int)
    inf = S.informative(main, "y")
    out = dict(mode=mode, code_sha256=S.code_hash(), map3=m3, map4=m4, gate=bool(gate),
               r_map3_koenigC=fz["r_map3_koenigC"], n_people=int(inf.person.nunique()), n_aw=len(inf),
               n_blocks=int(inf.block.nunique()))
    if out["n_people"] < C.MIN_PEOPLE:
        out["note"] = "fewer than 30 people: descriptive only"
    D = S.Design(inf, "y")
    strip = lambda r: {k: v for k, v in r.items() if k != "Tperm"}
    out["main"] = strip(D.test(inf["contrast_z"].to_numpy()))
    for s in ("9", "16"):  # always reported beside the main result
        sub = S.informative(main[main.set != s], "y")
        out[f"without_set{s}"] = strip(S.Design(sub, "y").test(sub["contrast_z"].to_numpy()))
    sub = S.informative(main[~main.flagged], "y")
    out["without_flagged"] = strip(S.Design(sub, "y").test(sub["contrast_z"].to_numpy()))
    # 8.1 yardstick: N2 vs REM, both with experience, same person; SDs from section 7
    sd = {}
    for col in ["contrast", "contrast_15"] + meas:
        z = nrem[col + "_z"] / nrem[col].replace(0, np.nan)
        sd[col] = z.groupby(nrem.set).median()  # 1/SD per set
    ys = df[df.stage.isin(["N2", "REM"]) & (df.report == "Experience")].copy()
    ys["y"] = (ys.stage == "N2").astype(int)
    ys["block"] = ys.person
    for col in ["contrast", "contrast_15"] + meas:
        ys[col + "_z"] = ys[col] * ys.set.map(sd[col])
    yi = S.informative(ys, "y")
    DY = S.Design(yi, "y", seed=C.SEED + 2)
    y19, y15 = DY.test(yi["contrast_z"].to_numpy()), DY.test(yi["contrast_15_z"].to_numpy())
    ya = S.max_t(DY, [yi[m + "_z"].to_numpy() for m in meas])
    out["yardstick"] = dict(n_people=int(yi.person.nunique()), n_aw=len(yi), p19=y19["p"], d19=y19["d"],
                            p15=y15["p"], d15=y15["d"], passes=bool(y19["p"] < 0.01 and y15["p"] < 0.01),
                            all_measures_p=ya[1], all_passes=bool(ya[1] < 0.01))
    # 8.2 report benchmark
    out["delta_benchmark"] = strip(D.test(inf["delta_post_z"].to_numpy()))
    # 10.1 beyond sleep depth (only if the main test is significant)
    out["beyond_p"] = None
    if out["main"]["p"] < C.ALPHA:
        clock = inf.clock.map(S.clock_hours)
        for s in inf.set.unique():
            if clock[inf.set == s].isna().any():
                clock[inf.set == s] = 0.0  # a set with any missing time uses power only
        covs = np.column_stack([inf.delta_all.to_numpy(), clock.to_numpy()])
        out["beyond_T"], out["beyond_p"] = S.freedman_lane(D, inf["contrast_z"].to_numpy(), covs, inf.set.to_numpy())
    # 10.2 anything at all
    T, p, each = S.max_t(D, [inf[m + "_z"].to_numpy() for m in meas])
    out["omnibus"] = dict(maxT=T, p=p, each=dict(zip(meas, np.round(each, 3).tolist())))
    out["conclusion"] = S.conclude(out["main"], out["yardstick"]["passes"], out["yardstick"]["all_passes"],
                                   out["beyond_p"], gate)
    if not gate:
        out["conclusion"] = ("some microstate feature differs; which one needs replication" if p < C.ALPHA
                             else "no evidence in any of 15 measures")
    f = C.WORK / f"results_{mode}.json"
    f.write_text(json.dumps(out, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    return out


if __name__ == "__main__":
    r = run(sys.argv[1])
    print(json.dumps({k: r[k] for k in ("mode", "gate", "n_people", "n_aw", "main", "conclusion")}, indent=1, default=str))
