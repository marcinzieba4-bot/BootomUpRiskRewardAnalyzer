#!/usr/bin/env python3
"""
Convert the ESEF (inline XBRL) annual accounts the IBE fact sheet reads into text (retro/README.md, "IBE 2018-2021", "IBE 2022-2026"):

    python3 -I retro/generators/ibe/esef_ibe.py DIR/<nreg>.xhtml ...      # -> DIR/<nreg>.txt beside each

From the FY2020 accounts the CNMV's register links each annual financial report as XHTML (the individual and the consolidated
report) and a ZIP; the fact sheet reads the consolidated report. The tags are stripped, with block tags (div, p, tr, li, br,
headings, tables) as line breaks and table cells as spaces; the hidden XBRL header (ix:header) and any script or style are dropped;
entities are unescaped. The generator collapses whitespace before it matches a needle, so only the order of the words matters.
(The 2018-2021 batch stripped the FY2020 report by hand with the same rule; this script reproduces every needle it reads.)
"""
import html
import re
import sys

BLOCK = r"(?:div|p|tr|li|br|h[1-6]|table|thead|tbody|section|article|ul|ol)"


def convert(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        s = fh.read()
    s = re.sub(r"<ix:header>.*?</ix:header>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(rf"</?{BLOCK}\b[^>]*>", "\n", s, flags=re.I)
    s = re.sub(r"</?t[dh]\b[^>]*>", " ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ").replace("\r", "")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    out = path.rsplit(".", 1)[0] + ".txt"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(s)
    print(f"{out}: {len(s):,} characters")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        convert(p)
