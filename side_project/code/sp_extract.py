"""Copy each EDF out of the read-only zips into EXT/setNN/<key>.edf (renamed: set 9 names hold initials).
The zips are only read. Set 13's electrode file (.sfp) is copied too. Files missing from a zip are listed."""
import csv
import glob
import os
import shutil
import zipfile

import sp_config as C


def run():
    keys = list(csv.DictReader(open(C.PRIVATE / "keys.csv", encoding="utf-8")))
    missing = []
    for s in C.SETS:
        z = zipfile.ZipFile(glob.glob(str(C.RAW / f"set{int(s):02d}" / "*.zip"))[0])
        names = {os.path.basename(n): n for n in z.namelist() if not n.endswith("/")}
        out = C.EXT / f"set{int(s):02d}"
        out.mkdir(parents=True, exist_ok=True)
        done = 0
        for k in (k for k in keys if k["set"] == s):
            f = k["file"] if k["file"].lower().endswith(".edf") else k["file"] + ".edf"
            dst = out / f"{k['key']}.edf"
            if f not in names:
                missing.append(k["key"])
                continue
            if dst.exists() and dst.stat().st_size == z.getinfo(names[f]).file_size:
                done += 1
                continue
            with z.open(names[f]) as a, open(dst, "wb") as b:
                shutil.copyfileobj(a, b, 1 << 20)
            done += 1
        for n, full in names.items():
            if n.lower().endswith(".sfp"):
                with z.open(full) as a, open(out / "electrodes.sfp", "wb") as b:
                    shutil.copyfileobj(a, b)
        print(f"set {s}: {done} EDF files", flush=True)
    print("missing from zips:", missing)


if __name__ == "__main__":
    run()
