"""Awakening table from the DREAM index (section 3 and 4 of PLAN.md).

Writes
  PRIVATE/keys.csv            key, set, original file name (never shared)
  PRIVATE/reports_locked.csv  key, report (read only by sp_stats.py after unlocking)
  WORK/awakenings_blind.csv   key, set, person, stage, awakening type, block, clock time: no reports
Each index row keeps its latest amendment (the index lists amendments in order).
"""
import csv
import json
import re

import sp_config as C


def typ(fname):  # set 1 awakening type, from the file name
    return "SO" if "SO" in fname else "NREM" if "NREM" in fname else "REM" if "REM" in fname else "Morning"


def load_index():
    D, R = json.loads((C.PRIVATE / "dream_index.json").read_text(encoding="utf-8"))
    latest = {}
    for r in R:
        if r["Set ID"] in C.SETS:
            latest[(r["Set ID"], r["Case ID"], r["Filename"])] = r
    return list(latest.values())


def build():
    rows = sorted(load_index(), key=lambda r: (int(r["Set ID"]), r["Filename"]))
    keys, rep, blind = [], [], []
    n = {}
    for r in rows:
        s = r["Set ID"]
        n[s] = n.get(s, 0) + 1
        key = f"s{int(s):02d}_{n[s]:04d}"
        person = f"s{int(s):02d}_p{r['Subject ID']}"
        atype = typ(r["Filename"]) if s == "1" else ""
        night = ""
        if s == "16":
            m = re.search(r"_N(\d+)_", r["Filename"])
            night = m.group(1) if m else ""
        block = "|".join(x for x in (person, atype, r["Last sleep stage"]) if x)
        keys.append(dict(key=key, set=s, file=r["Filename"]))
        rep.append(dict(key=key, report=r["Experience"]))
        blind.append(dict(key=key, set=s, person=person, stage=r["Last sleep stage"], atype=atype, night=night,
                          block=block, clock=r["Time of awakening"], sfreq=r["EEG sample rate"],
                          n_ch=r["Number of EEG channels"]))
    C.WORK.mkdir(parents=True, exist_ok=True)
    for path, data in ((C.PRIVATE / "keys.csv", keys), (C.PRIVATE / "reports_locked.csv", rep),
                       (C.WORK / "awakenings_blind.csv", blind)):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    return blind


if __name__ == "__main__":
    b = build()
    print(len(b), "awakenings;", {s: sum(r["set"] == s for r in b) for s in C.SETS})
