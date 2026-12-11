"""Header-only inventory of every extracted EDF: channels found for our 19, sampling rate, length, units.
Reads no signal values. Writes WORK/headers.csv and prints a per-set summary."""
import collections
import glob
import os

import mne
import pandas as pd

import sp_config as C
import sp_pre as P
import sp_run as R

mne.set_log_level("ERROR")
emap, ang = R.egi_map()
rows = []
for s in C.SETS:
    for f in sorted(glob.glob(str(C.EXT / f"set{int(s):02d}" / "*.edf"))):
        raw = mne.io.read_raw_edf(f, preload=False)
        cm = P.channel_map(raw.ch_names, s, emap if s == C.MAP_SET else None)
        units = collections.Counter(ch.get("unit_mul", 0) for ch in raw.info["chs"])
        rows.append(dict(key=os.path.basename(f)[:-4], set=s, sfreq=raw.info["sfreq"], n_ch=len(raw.ch_names),
                         length_s=raw.n_times / raw.info["sfreq"], missing=";".join(c for c in C.CH19 if c not in cm),
                         names=";".join(sorted({P.norm_name(n) for n in raw.ch_names}))))
h = pd.DataFrame(rows)
h.drop(columns="names").to_csv(C.WORK / "headers.csv", index=False)
for s, g in h.groupby("set", sort=False):
    print(f"set {s}: files {len(g)}, sfreq {sorted(g.sfreq.unique())}, channels {sorted(g.n_ch.unique())}, "
          f"length s min/median {g.length_s.min():.0f}/{g.length_s.median():.0f}, missing: {dict(collections.Counter(g.missing))}")
    if (g.missing != "").any():
        print("   names seen:", g.names.iloc[0][:400])
print("set 13 nearest-sensor angles (deg):", dict(zip(C.CH19, ang.round(1))), emap)
