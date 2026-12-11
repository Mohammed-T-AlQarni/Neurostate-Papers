"""Plan step 3 (statistics): check the section 7 test on the real block structure with simulated EEG values.
Reports are the dry-run (shuffled) column, so no real link between reports and EEG exists here."""
import numpy as np
import pandas as pd

import sp_config as C
import sp_stats as S

b = pd.read_csv(C.WORK / "awakenings_blind.csv", dtype=str, keep_default_na=False)
df = S.reports("dry", b)
df = df[df.set.isin(C.TEST_SETS) & df.stage.isin(C.STAGES_NREM) & df.report.isin(C.REPORTS)].copy()
df["y"] = (df.report == "Experience").astype(int)
inf = S.informative(df, "y")
print("informative: blocks", inf.block.nunique(), "people", inf.person.nunique(), "awakenings", len(inf),
      "| share by set", (inf.groupby("set").size() / len(inf)).round(2).to_dict())
rng = np.random.default_rng(7)
D = S.Design(inf, "y", n_perm=999, seed=1)
per = D.per
res = {}
for d in (0.0, 0.4):
    sig = inside = cover = 0
    nsim = 400
    for _ in range(nsim):
        bp = d + 0.3 * rng.standard_normal(D.np_)
        z = rng.standard_normal(len(D.y)) + rng.standard_normal(D.np_)[per] + bp[per] * D.y
        r = D.test(z)
        sig += r["p"] < 0.05
        inside += (r["ci90"][0] > -0.4) and (r["ci90"][1] < 0.4)
        cover += r["ci90"][0] <= d <= r["ci90"][1]
    res[d] = dict(significant=sig / nsim, inside_margin=inside / nsim, ci90_covers=cover / nsim)
print(pd.DataFrame(res).round(3).to_string())
# max-T and Freedman-Lane run without error and give uniform-ish p under the null
z15 = [rng.standard_normal(len(D.y)) for _ in range(15)]
print("max-T (null data):", S.max_t(D, z15)[:2])
cov = np.column_stack([rng.standard_normal(len(D.y)), rng.standard_normal(len(D.y))])
print("Freedman-Lane (null data):", S.freedman_lane(D, rng.standard_normal(len(D.y)), cov, inf.set.to_numpy()))
print("decision examples:", S.conclude(dict(p=0.3, d=0.05, ci90=(-0.2, 0.3)), True, True, None, True), "|",
      S.conclude(dict(p=0.01, d=0.5, ci90=(0.2, 0.8)), True, True, 0.02, True))
