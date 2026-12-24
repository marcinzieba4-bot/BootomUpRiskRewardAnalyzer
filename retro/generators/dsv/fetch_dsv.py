#!/usr/bin/env python3
"""
Download the DSV reports the fact sheet reads and turn them into text, one file per page and one per report.

    python3 -I retro/generators/dsv/fetch_dsv.py DIR [WORKERS]

The reports are DSV's own filings with the Danish Business Authority (Erhvervs- og Selskabsstyrelsen, today Erhvervsstyrelsen), company
number 58233528: scanned pages, gzip-packed TIFF. AR_<year end> is an annual report, IR_<period end> an interim report. The document server
regnskaber.virk.dk has no robots.txt and needs no login; the list of documents came from one query to the authority's search interface, whose
host asks robots to stay away, so nothing here queries it (retro/README.md, "DSV", Sources). Needs tesseract with Danish ('dan') and Pillow.
"""
import concurrent.futures as cf
import gzip
import io
import os
import subprocess
import sys
import time
import urllib.request

from PIL import Image

UA = "BottomUpRetro research-bot"
BASE = "http://regnskaber.virk.dk/82533285/"
FILES = {
    "AR_2001-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDAwMDgwMTsyMDAxMTIzMTtSO1I.tif",
    "AR_2002-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDAyMDEwMTsyMDAyMTIzMTtSO1I.tif",
    "AR_2003-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDAzMDEwMTsyMDAzMTIzMTtSO1I.tif",
    "AR_2004-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA0MDEwMTsyMDA0MTIzMTtSO1I.tif",
    "AR_2005-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA1MDEwMTsyMDA1MTIzMTtSO1I.tif",
    "AR_2006-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA2MDEwMTsyMDA2MTIzMTtSO1I.tif",
    "AR_2007-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA3MDEwMTsyMDA3MTIzMTtSO1I.tif",
    "AR_2008-12-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA4MDEwMTsyMDA4MTIzMTtSO1I.tif",
    "IR_2007-03-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA3MDEwMTsyMDA3MDMzMTtEO0Q.tif",
    "IR_2007-06-30": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA3MDEwMTsyMDA3MDYzMDtIO0g.tif",
    "IR_2007-09-30": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA3MDcwMTsyMDA3MDkzMDtEO0Q.tif",
    "IR_2008-03-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA4MDEwMTsyMDA4MDMzMTtEO0Q.tif",
    "IR_2008-06-30": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA4MDEwMTsyMDA4MDYzMDtIO0g.tif",
    "IR_2008-09-30": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA4MDcwMTsyMDA4MDkzMDtEO0Q.tif",
    "IR_2009-03-31": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA5MDEwMTsyMDA5MDMzMTtEO0Q.tif",
    "IR_2009-06-30": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA5MDEwMTsyMDA5MDYzMDtIO0g.tif",
    "IR_2009-09-30": "Y3ZyLmRrOi8vcGRmcy81ODIzMzUyODtBL1M2MTQyMzsyMDA5MDcwMTsyMDA5MDkzMDtEO0Q.tif",
}
URLS = {k: BASE + v for k, v in FILES.items()}


def fetch(name, d):
    raw = os.path.join(d, name + ".tif")
    if not os.path.exists(raw):
        with urllib.request.urlopen(urllib.request.Request(URLS[name], headers={"User-Agent": UA}), timeout=60) as r:
            body = r.read()
        with open(raw, "wb") as fh:
            fh.write(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body)
        time.sleep(1)
    im = Image.open(raw)
    for p in range(im.n_frames):
        png = os.path.join(d, f"{name}_p{p + 1:03d}.png")
        if not os.path.exists(png):
            im.seek(p)
            im.convert("L").save(png)
    return im.n_frames


def ocr(png):
    out = png[:-4]
    if not (os.path.exists(out + ".txt") and os.path.getsize(out + ".txt")):
        subprocess.run(["tesseract", png, out, "-l", "dan", "--psm", "6", "-c", "preserve_interword_spaces=1"], check=False, timeout=120,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, "OMP_THREAD_LIMIT": "1"})
        time.sleep(0)


if __name__ == "__main__":
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    pages = {n: fetch(n, d) for n in URLS}                    # one download at a time
    with cf.ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex:
        list(ex.map(ocr, [os.path.join(d, f"{n}_p{p:03d}.png") for n, k in pages.items() for p in range(1, k + 1)]))
    for n, k in pages.items():
        with open(os.path.join(d, n + ".txt"), "w", encoding="utf-8") as fh:
            for p in range(1, k + 1):
                t = os.path.join(d, f"{n}_p{p:03d}.txt")
                fh.write(f"\n[page {p}]\n" + (open(t, encoding="utf-8", errors="replace").read() if os.path.exists(t) else ""))
    print("\n".join(f"{n}: {k} pages" for n, k in pages.items()))
