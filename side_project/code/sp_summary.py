"""Aggregate numbers for the manuscript (unlocked reports; no keys or person codes printed)."""
import json
import numpy as np
import pandas as pd
import sp_config as C
import sp_stats as S
import sp_checks as K

fz, m3, m4 = K.frozen()
df = K.contrast_cols(K.base(), m3, m4)
q = pd.read_csv(C.WORK / "qc.csv", dtype={"key": str, "set": str}, keep_default_na=False)
b = pd.read_csv(C.WORK / "awakenings_blind.csv", dtype=str, keep_default_na=False)
allr = S.reports("unlock", b)
t = allr[allr.set.isin(C.TEST_SETS) & allr.stage.isin(C.STAGES_NREM) & allr.report.isin(C.REPORTS)]
print("eligible test awakenings", len(t), t.report.value_counts().to_dict())
tq = t.merge(q[["key", "drop"]], on="key")
print("dropped among eligible", (tq["drop"] != "").sum(), tq[tq["drop"] != ""]["drop"].value_counts().to_dict())
nrem = df[df.stage.isin(C.STAGES_NREM) & df.report.isin(C.REPORTS)].copy()
nrem["y"] = (nrem.report == "Experience").astype(int)
inf = S.informative(nrem, "y")
g = inf.groupby("set").agg(people=("person", "nunique"), aw=("key", "size"), exp=("y", "sum"), blocks=("block", "nunique"))
print(g.to_string()); print("total", inf.person.nunique(), len(inf), int(inf.y.sum()), inf.block.nunique())
print("stage in informative", inf.stage.value_counts().to_dict())
qq = q[q["drop"] == ""].copy(); qq["clean_s"] = pd.to_numeric(qq.clean_s); qq["n_bad"] = pd.to_numeric(qq.n_bad, errors="coerce")
print("clean seconds median/IQR", qq.clean_s.median(), qq.clean_s.quantile([.25, .75]).tolist())
print("bad channels interpolated: awakenings with >=1", int((qq.n_bad > 0).sum()), "of", len(qq))
m = pd.read_csv(C.WORK / "measures_19.csv")
mm = m[m.key.isin(inf.key)]
g5 = mm[[f"gev_{k}" for k in range(1, 6)]]
print("GEV total median IQR", g5.sum(1).median().round(3), g5.sum(1).quantile([.25, .75]).round(3).tolist())
for k in range(1, 6):
    print(f" map{k}: GEV med {mm[f'gev_{k}'].median():.3f} dur {mm[f'dur_{k}'].median():.0f} ms occ {mm[f'occ_{k}'].median():.2f}/s cov {mm[f'cov_{k}'].median():.1f}%")
r = json.loads((C.WORK / "results_unlock.json").read_text())
print("flagged excluded n_aw", r["without_flagged"]["n_aw"])
# N2 vs REM descriptive: raw contrast means
ys = df[df.stage.isin(["N2", "REM"]) & (df.report == "Experience")]
print("yardstick raw contrast mean by stage", ys.groupby("stage").contrast.mean().round(4).to_dict())
print("frozen: persons", fz["persons"], "awakenings", fz["awakenings"], "person EV median", round(fz["person_ev_median"], 3), "shared var", round(fz["shared_variance"], 3))
print("abs r koenig", fz["abs_r_koenig"])
