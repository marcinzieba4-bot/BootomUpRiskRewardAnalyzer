#!/usr/bin/env python3
"""
Convert downloaded PDF reports to text for the generators and verbatim.py (added 2026-12-03 for BMW, the first ticker that does
not file with the SEC; no other tool changes). Each <file>.pdf becomes <file>.txt beside it, with `pdftotext -layout` (poppler),
so tables keep their rows: a label and its figures stay on one line.

    python3 -I retro/tools/pdf2text.py <dir-or-file.pdf> [...]

verbatim.py then checks quoted strings against the .txt files exactly as against SEC .rows.txt files (whitespace collapsed).
"""
import glob
import os
import subprocess
import sys

paths = []
for a in sys.argv[1:]:
    paths += sorted(glob.glob(os.path.join(a, "*.pdf"))) if os.path.isdir(a) else [a]
if not paths:
    sys.exit("no PDF given")
for p in paths:
    out = p[:-4] + ".txt"
    subprocess.run(["pdftotext", "-layout", p, out], check=True)
    print(f"{out}: {os.path.getsize(out):,} bytes")
