"""Sections 7-10 of PLAN.md: the one test, the two checks, the decision table and the two headline secondaries.

Reports are read only through reports(mode):
  mode 'dry'      the real report column shuffled within blocks (seed 99, not the test seed): plan step 6
  mode 'unlock'   the real reports; refuses unless WORK/UNLOCK.json exists with the code's SHA-256 (step 7)
"""
import hashlib
import json

import numpy as np
import pandas as pd
from scipy import stats as st

import sp_config as C

CODE_FILES = ["sp_config.py", "sp_index.py", "sp_extract.py", "sp_pre.py", "sp_ms.m", "sp_run.py", "sp_stats.py"]


def code_hash():
    h = hashlib.sha256()
    for f in CODE_FILES:
        h.update((C.CODE / f).read_bytes())
    return h.hexdigest()


def reports(mode, blind):
    rep = pd.read_csv(C.PRIVATE / "reports_locked.csv", dtype=str, keep_default_na=False)
    df = blind.merge(rep, on="key", how="left")
    if mode == "unlock":
        u = json.loads((C.WORK / "UNLOCK.json").read_text())
        if u.get("code_sha256") != code_hash():
            raise SystemExit("code changed since UNLOCK.json was written")
        return df
    if mode != "dry":
        raise ValueError(mode)
    rng = np.random.default_rng(99)
    df = df.copy()
    for _, i in df.groupby("block").groups.items():
        i = np.asarray(i)
        df.loc[i, "report"] = df.loc[rng.permutation(i), "report"].to_numpy()
    return df


# ------------------------------------------------------------------ core statistic
class Design:
    """Awakenings in informative blocks: y (0/1), block and person indices, permutations within blocks."""

    def __init__(self, df, ycol, n_perm=C.N_PERM, seed=C.SEED):
        self.df = df.reset_index(drop=True)
        self.y = self.df[ycol].to_numpy(float)
        self.blk = pd.factorize(self.df["block"])[0]
        self.per = pd.factorize(self.df["person"])[0]
        self.nb, self.np_ = self.blk.max() + 1, self.per.max() + 1
        rng = np.random.default_rng(seed)
        idx = np.arange(len(self.y))
        P = np.empty((n_perm + 1, len(self.y)), dtype=np.int64)
        P[0] = idx
        groups = [np.flatnonzero(self.blk == b) for b in range(self.nb)]
        for r in range(1, n_perm + 1):
            q = idx.copy()
            for g in groups:
                q[g] = g[rng.permutation(len(g))]
            P[r] = q
        self.Y = self.y[P]  # (n_perm+1) x N; row 0 = observed

    def _centre(self, M, mask):
        """centre rows of M (R x N) within block, using only columns in mask."""
        B = np.zeros((len(self.y), self.nb))
        B[np.arange(len(self.y))[mask], self.blk[mask]] = 1
        cnt = B.sum(0)
        cnt[cnt == 0] = 1
        return (M * mask) - ((M * mask) @ B / cnt) @ B.T * mask

    def scores(self, z, Y=None):
        """person scores for every permutation row: (R x persons), plus centred y of the observed row."""
        z = np.asarray(z, float)
        mask = np.isfinite(z)
        z0 = np.where(mask, z, 0.0)
        Y = self.Y if Y is None else Y
        yc = self._centre(Y, mask)
        zc = self._centre(z0[None, :], mask)[0]
        G = np.zeros((len(self.y), self.np_))
        G[np.arange(len(self.y)), self.per] = 1
        return (yc * zc) @ G, yc[0], G

    def test(self, z):
        S, yc, G = self.scores(z)
        T = S.sum(1) / np.sqrt((S ** 2).sum(1))
        p = (1 + (np.abs(T[1:]) >= np.abs(T[0]) - 1e-12).sum()) / len(T)
        Yp = (yc ** 2) @ G
        tot = Yp.sum()
        d = S[0].sum() / tot
        jack = (S[0] - d * Yp) / (1 - Yp / tot)
        se = np.sqrt((jack ** 2).sum()) / tot
        q90, q95 = st.t.ppf(0.95, C.DF_T), st.t.ppf(0.975, C.DF_T)
        return dict(T=float(T[0]), p=float(p), d=float(d), se=float(se), ci90=(d - q90 * se, d + q90 * se),
                    ci95=(d - q95 * se, d + q95 * se), n_aw=int(np.isfinite(z).sum()),
                    n_people=int((Yp > 0).sum()), n_blocks=int(len(np.unique(self.blk[np.isfinite(z)]))), Tperm=T)


def standardise(df, col, scale_df):
    """divide by the pooled within-block SD of that set, from scale_df (all N2+N3 awakenings of the set)."""
    out = df[col].astype(float).copy()
    for s, g in scale_df.groupby("set"):
        v = g[col].astype(float)
        dev = v - v.groupby(g["block"]).transform("mean")
        ok = np.isfinite(dev)
        k = g.loc[ok, "block"].nunique()
        sd = np.sqrt((dev[ok] ** 2).sum() / max(ok.sum() - k, 1))
        out[df["set"] == s] = df.loc[df["set"] == s, col].astype(float) / sd
    return out


def informative(df, ycol):
    g = df.groupby("block")[ycol].agg(["min", "max"])
    keep = g.index[(g["min"] == 0) & (g["max"] == 1)]
    return df[df.block.isin(keep)].reset_index(drop=True)


def contrast(df, m3, m4):
    return df[f"gev_{m3}"] - df[f"gev_{m4}"]


def max_t(design, Z):
    """10.2: largest |studentised statistic| over measures, permutation p from the same shuffles."""
    Ts = []
    for z in Z:
        S, _, _ = design.scores(z)
        Ts.append(S.sum(1) / np.sqrt((S ** 2).sum(1)))
    Ts = np.abs(np.array(Ts))  # measures x R
    mx = np.nanmax(Ts, axis=0)
    return float(mx[0]), float((1 + (mx[1:] >= mx[0] - 1e-12).sum()) / len(mx)), Ts[:, 0]


def freedman_lane(design, z, covs, sets):
    """10.1: per set, centred contrast and report each regressed on centred covariates; studentised statistic
    of the residuals; contrast residuals shuffled within blocks."""
    mask = np.isfinite(z) & np.all(np.isfinite(covs), axis=1)
    y0 = design.y
    yc = design._centre(y0[None, :], mask)[0]
    zc = design._centre(np.where(mask, z, 0)[None, :], mask)[0]
    Xc = np.column_stack([design._centre(np.where(mask, c, 0)[None, :], mask)[0] for c in covs.T])
    ey, ez = np.zeros_like(yc), np.zeros_like(zc)
    for s in np.unique(sets):
        i = (sets == s) & mask
        X = Xc[i][:, np.abs(Xc[i]).sum(0) > 0]
        if X.shape[1]:
            ey[i] = yc[i] - X @ np.linalg.lstsq(X, yc[i], rcond=None)[0]
            ez[i] = zc[i] - X @ np.linalg.lstsq(X, zc[i], rcond=None)[0]
        else:
            ey[i], ez[i] = yc[i], zc[i]
    G = np.zeros((len(y0), design.np_))
    G[np.arange(len(y0)), design.per] = 1
    P = design.Y  # only used for its permutation structure: rebuild index permutations of ez
    # recover the index permutations from the stored report permutations is not possible; draw our own
    rng = np.random.default_rng(C.SEED + 1)
    groups = [np.flatnonzero(design.blk == b) for b in range(design.nb)]
    E = np.empty((P.shape[0], len(y0)))
    E[0] = ez
    for r in range(1, P.shape[0]):
        q = np.arange(len(y0))
        for g in groups:
            q[g] = g[rng.permutation(len(g))]
        E[r] = ez[q]
    S = (ey[None, :] * E * mask) @ G
    T = S.sum(1) / np.sqrt((S ** 2).sum(1))
    return float(T[0]), float((1 + (np.abs(T[1:]) >= np.abs(T[0]) - 1e-12).sum()) / len(T))


def clock_hours(s):
    """'HH:MM:SS' -> hours after 18:00 (so a night runs 0-16); missing -> NaN."""
    try:
        h, m, *rest = [int(v) for v in str(s).split(":")]
        return ((h - 18) % 24) + m / 60
    except Exception:
        return np.nan


# ------------------------------------------------------------------ section 9
def conclude(main, ystick, ystick_all, beyond, gate_ok):
    if not gate_ok:
        return "gate failed: only 10.2 conclusions apply"
    sig = main["p"] < C.ALPHA
    inside = (main["ci90"][0] > -C.MARGIN) and (main["ci90"][1] < C.MARGIN)
    if sig and main["d"] > 0:
        txt = "Microstates track reported dreaming"
        txt += " beyond sleep depth" if (beyond is not None and beyond < C.ALPHA) else " (not separable from sleep depth)" if beyond is not None else ""
        return txt + ("; real but small (inside +/-0.4)" if inside else "")
    if sig:
        return "Contradicts Brechet"
    if not inside:
        return "Inconclusive"
    if ystick:
        return "The contrast tracks sleep state; any difference with reported dreaming is below 0.4 SD"
    if ystick_all:
        return "Difference below 0.4 SD, but this contrast is also insensitive to state"
    return "Method not sensitive enough to conclude"
