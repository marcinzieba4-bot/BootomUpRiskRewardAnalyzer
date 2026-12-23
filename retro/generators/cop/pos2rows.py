#!/usr/bin/env python3
"""Rows of a filing whose HTML places every line by absolute position (ConocoPhillips' FY2019 and FY2020 10-Ks and its 10-Qs from 2020),
which retro/tools/html2rows.py splits into one cell a line. The lines of a page are ordered by their distance from its top; the pieces on
one line are joined by " | " when one of them is a figure (a table row), else by a space.

    python3 -I retro/generators/cop/pos2rows.py <file.htm> [...]      # writes <file>.pos.rows.txt next to each input
"""
import re
import sys
from html.parser import HTMLParser

FIG = re.compile(r"\$?\s*\(?\$?[\d,]*\.?\d+\)?%?|[—–-]+")
VOID = {"br", "img", "hr", "input", "meta", "link", "col"}


class Pos(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.page, self.lines, self.items = [], [], [], []      # items: the open positioned blocks, one inside another

    def end_page(self):
        rows, cur, top = [], [], None
        for t, l, s in sorted(((round(t, 1), l, s) for t, l, s in self.page), key=lambda x: x[0]):
            if top is None or t - top > 2.5:
                cur = []
                rows.append(cur)
                top = t
            cur.append((l, s))
        for r in rows:
            cells = []
            for _, s in sorted(r, key=lambda x: x[0]):
                if s in ("$", ""):
                    continue
                if s in (")", "%") and cells:
                    cells[-1] += s
                else:
                    cells.append(s)
            if cells:
                table = any(FIG.fullmatch(c) and re.search(r"\d", c) for c in cells[1:]) or (len(cells) > 1 and all(FIG.fullmatch(c) for c in cells[1:]))
                self.lines.append((" | " if table else " ").join(cells))
        self.page = []

    def flush(self):
        if self.items:
            s = re.sub(r"\s+", " ", self.items[-1][2]).strip()
            if s:
                self.page.append((self.items[-1][0], self.items[-1][1], s))
            self.items[-1][2] = ""

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        st = re.sub(r"\s", "", dict(attrs).get("style") or "")
        kind = None
        if tag == "div" and "position:relative" in st:
            self.end_page()
        if "position:absolute" in st:
            t, l = re.search(r"(?<![-\w])top:(-?[\d.]+)px", st), re.search(r"(?<![-\w])left:(-?[\d.]+)px", st)
            if t and l:
                x = self.items[-1] if self.items else [0.0, 0.0, ""]
                self.flush()                            # the text before an inner block stands at the outer block's place
                self.items.append([x[0] + float(t[1]), x[1] + float(l[1]), ""])
                kind = "item"
        self.stack.append((tag, kind))

    def handle_endtag(self, tag):
        while self.stack:
            t, kind = self.stack.pop()
            if kind == "item":
                self.flush()
                self.items.pop()
            if t == tag:
                break

    def handle_data(self, data):
        if self.items:
            self.items[-1][2] += data


for path in sys.argv[1:]:
    p = Pos()
    with open(path, encoding="utf-8", errors="replace") as fh:
        p.feed(fh.read())
    p.end_page()
    out = path.rsplit(".", 1)[0] + ".pos.rows.txt"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(p.lines))
    print(out, len(p.lines))
