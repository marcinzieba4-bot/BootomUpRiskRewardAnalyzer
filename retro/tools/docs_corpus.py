#!/usr/bin/env python3
"""
Lay out a non-SEC ticker's converted reports the way selftext.py reads SEC filings (added 2026-12-03 for BMW; no other tool
changes): one folder per source, named like an accession number (0000000000-YY-NNNNNN, a placeholder: these reports have none),
with the report's text inside, and an allrows.json that dates each folder by its source's 'published' date in the fact sheet.

    python3 -I retro/tools/docs_corpus.py BMW <dir-with-converted-txt> <out-dir>
    python3 -I retro/tools/selftext.py BMW --filings <out-dir>

A source is matched to <basename of its url, .pdf replaced by .txt> in the input folder, or to its own 'file' where the fact sheet
gives one (IBE: the CNMV's document links carry no file name); a source with no such file is reported.
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factwalk import load_sheet  # noqa: E402

ticker, src, out = sys.argv[1:4]
sheet = load_sheet(ticker)
os.makedirs(out, exist_ok=True)
rows, missing = [], []
for n, (sid, s) in enumerate(sorted(sheet["sources"].items(), key=lambda x: x[1]["published"]), start=1):
    name = s.get("file") or os.path.basename(s["url"])[:-4] + ".txt"
    p = os.path.join(src, name)
    if not os.path.exists(p):
        missing.append((sid, name))
        continue
    acc = f"0000000000-{s['published'][2:4]}-{n:06d}"
    os.makedirs(os.path.join(out, acc), exist_ok=True)
    shutil.copy(p, os.path.join(out, acc, name.replace(".txt", ".rows.txt")))
    rows.append([s["published"], sid, s.get("title", ""), acc])
with open(os.path.join(out, "allrows.json"), "w", encoding="utf-8") as fh:
    json.dump(rows, fh, indent=1)
print(f"{len(rows)} sources laid out in {out}; missing: {missing or 'none'}")
