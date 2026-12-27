#!/usr/bin/env python3
"""
Append new weeks of the Fed's H.4.1 and new days of H.15's effective federal funds rate to LiquidityBulls' data files,
from the Fed's Data Download Program packages (https://www.federalreserve.gov/datadownload/).

    python3 -I staging/retrospective/fed_data_update.py DOWNLOAD_DIR      # DOWNLOAD_DIR: a new, empty directory

The packages are untrusted downloads: they go into DOWNLOAD_DIR and are read here as text with regular expressions,
nothing in them is executed. Each file keeps its original header; one rolling note line records the last update.
Existing rows are compared with the package (the current vintage): a revised value replaces the old one and is
counted in the printed summary. A failed download changes nothing and exits non-zero.
"""
import os
import re
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
UA = {"User-Agent": "research-script/1.0"}
PACKAGES = {
    "H41": {"RESPPMA_N.WW": "fed_total_assets_h41.csv", "RESPPLLDT_N.WW": "fed_tga_h41.csv",
            "RESPPLLRD_N.WW": "fed_rrp_others_h41.csv"},
    "H15": {"RIFSPFF_N.B": "fed_funds_effective_h15.csv"},
}
NOTE = "# Rolling update by fed_data_update.py from the same package:"


def download(rel, folder):
    path = os.path.join(folder, f"{rel}.zip")
    url = f"https://www.federalreserve.gov/datadownload/Output.aspx?rel={rel}&filetype=zip"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r, open(path, "wb") as fh:
        fh.write(r.read())
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith("_data.xml") and "/" not in n and ".." not in n)
        z.extract(name, folder)
    return os.path.join(folder, name)


def series(xml, wanted):
    """{series name: {date: value}} for the wanted series, from the package's SDMX XML, read line by line."""
    out, cur = {w: {} for w in wanted}, None
    with open(xml, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if "<kf:Series" in line:
                m = re.search(r'SERIES_NAME="([^"]+)"', line)
                cur = m.group(1) if m and m.group(1) in wanted else None
                continue
            if cur and "<frb:Obs" in line:
                t = re.search(r'TIME_PERIOD="(\d{4}-\d{2}-\d{2})"', line)
                v = re.search(r'OBS_VALUE="(-?\d+(?:\.\d+)?)"', line)
                if t and v and float(v.group(1)) > -9000:          # -9999: no data (holidays)
                    out[cur][t.group(1)] = v.group(1)
    return out


def update(fname, new):
    path = os.path.join(DATA, fname)
    with open(path) as fh:
        lines = fh.read().splitlines()
    head = [l for l in lines if l.startswith("#") and not l.startswith(NOTE)]
    body = [l for l in lines if l and not l.startswith("#")]
    cols, rows = body[0], dict(l.split(",", 1) for l in body[1:])
    first_new = min((d for d in new if d > max(rows)), default=None)
    revised = sum(1 for d, v in new.items() if d in rows and float(rows[d]) != float(v))
    added = sum(1 for d in new if d not in rows and d > min(rows))
    for d, v in new.items():
        if d >= min(rows):
            rows[d] = v
    stamp = __import__("datetime").date.today().isoformat()
    note = (f"{NOTE} last run {stamp}, data to {max(rows)}" + (f", {added} rows added" if added else "")
            + (f", {revised} revised to the current vintage" if revised else "") + ".")
    with open(path, "w") as fh:
        fh.write("\n".join(head + [note, cols] + [f"{d},{rows[d]}" for d in sorted(rows)]) + "\n")
    return max(rows), added, revised, first_new


def main():
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    msgs = []
    for rel, files in PACKAGES.items():
        xml = download(rel, folder)
        got = series(xml, set(files))
        for s, fname in files.items():
            if len(got[s]) < 100:
                raise SystemExit(f"FAILED: {rel} {s}: only {len(got[s])} observations in the package")
            last, added, revised, _ = update(fname, got[s])
            msgs.append(f"{fname.replace('.csv', '')} to {last} (+{added}{', ' + str(revised) + ' revised' if revised else ''})")
    print("fed: " + "; ".join(msgs))


if __name__ == "__main__":
    main()
