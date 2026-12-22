#!/usr/bin/env python3
"""
Generate retro/facts/FISV.json (2008-2009) from Fiserv, Inc.'s own SEC filings.

    python3 -I retro/generators/fisv/gen_fisv.py --filings <dir> [--out retro/facts/FISV.json]

Fiserv, Inc. (Nasdaq: FISV, CIK 798354). Download with retro/tools/edgar.py into <dir> (kept in the session's scratchpad, never in the
repository):

    python3 retro/tools/edgar.py index 798354 <dir>
    python3 retro/tools/edgar.py fetch 798354 <dir> --from 1996-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 798354 <dir> --from 2007-01-01 --to 2010-03-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

Every figure is read from its own labelled row (the row text is kept in the fact) or, in the plain-text annual reports of 1999-2002,
typed once with the snippet that holds it (asserted present in that filing, whitespace collapsed); every rate, margin and rule-T value is
computed here and again by the builder; every quotation is asserted verbatim and written to <dir>/checklist_fisv.json for
retro/tools/verbatim.py.

Rules (retro/README.md, "FISV"): GAAP diluted EPS from continuing operations, each year from the latest filing that reports it, the ten
fiscal years to the latest one (the company's adjusted EPS from the Q4 2007 release on also removes the recurring amortization of
acquisition-related intangible assets: the AVGO, PFE, V and TMO rule); current-FY EPS the midpoint of the latest EPS range that excludes
only one-offs (FY2007's), the adjusted-only ranges of 2008-2009 giving no field; forward revenue growth the next-quarter, else the
fiscal-year, adjusted internal revenue growth guide (the MMM and SYK organic rule), else the latest quarter's as stated; rule T over
1997-2006 on the 10-Ks.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{nodash}/{acc}.txt"
CIK = 798354
CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)


def record(files, text):
    """Record a quoted string or row against the one file that holds it (whitespace collapsed, as verbatim.py compares)."""
    for f in files:
        if norm(text) in norm(open(f, encoding="utf-8", errors="replace").read()):
            CHECK.setdefault(f, [])
            if text not in CHECK[f]:
                CHECK[f].append(text)
            return
    raise AssertionError(("not in any file", text[:120]))


class Filing:
    def __init__(self, root, acc, pattern):
        fs = []
        for sub in ("tenk", "tenq", "eightk", "other"):
            fs += sorted(f for f in glob.glob(os.path.join(root, sub, acc, pattern)) if not re.search(r"\.(htm|gif|jpg|pdf|xml|xls)$", f))
        fs = [f for f in fs if f.endswith(".rows.txt") or not os.path.exists(f + ".rows.txt")]
        assert fs, (acc, pattern, "no file")
        self.files, self.acc = fs, acc
        self.text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in fs)
        self.lines = self.text.split("\n")
        self.flat = norm(self.text)

    def quote(self, s):
        assert norm(s) in self.flat, (self.acc, "quotation not found", s[:120])
        record(self.files, s)
        return s

    def find(self, regex):
        """The first match of a regex on the whitespace-collapsed text, quoted."""
        m = re.search(regex, self.flat)
        assert m, (self.acc, "not found", regex)
        return self.quote(m.group(0))

    def row(self, regex, start=0, nth=0):
        hits = [ln for ln in self.lines[start:] if re.match(regex, ln)]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        ln = hits[nth]
        record(self.files, ln)
        return ln, nums(ln)

    def exact(self, ln):
        """A row typed in full: it must be a whole line of the converted filing."""
        assert ln in self.lines, (self.acc, "row not a line of the filing", ln)
        record(self.files, ln)
        return ln

    def index(self, s, start=0):
        for i, ln in enumerate(self.lines[start:], start):
            if s in ln:
                return i
        raise AssertionError((self.acc, "marker not found", s))


def nums(ln):
    """The numeric cells of a row: '(1,234)' -> -1234; percent cells skipped."""
    out = []
    for c in [c.strip() for c in ln.split("|")[1:]]:
        c = c.replace("$", "").strip()
        if not c or c.endswith("%") or c in ("*", "—", "-", "--"):
            continue
        m = re.fullmatch(r"\(?\s*([\d,]+(?:\.\d+)?)\s*\)?", c)
        if not m:
            continue
        v = float(m.group(1).replace(",", ""))
        out.append(-v if c.startswith("(") else v)
    return out


def snip(f, snippet, n):
    """A plain-text row typed once (whitespace collapsed): assert it is in the filing, return its last n numbers."""
    s = norm(snippet)
    f.quote(s)
    vals = []
    for x in re.findall(r"\(?\$?\s?[\d,]+\.?\d*\)?", s):
        if not re.search(r"\d", x):
            continue
        v = float(re.sub(r"[^\d.]", "", x).rstrip("."))
        vals.append(-v if x.startswith("(") else v)
    vals = vals[-n:]
    assert len(vals) == n, (f.acc, snippet, vals)
    return vals


def pct(a, b):
    return round((b / a - 1) * 100 + 0.0, 2)


def g1(a, b):
    return round((b / a - 1) * 100 + 0.0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "FISV.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*": Filing(R, acc, pat)
    sources, sid = {}, {}

    def add_source(key, published, filed, title, acc, supports):
        n = f"FV{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title,
                      "url": URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}
        sid[key] = n
        return n

    # ── the 10-Ks (fiscal year: accession, the date a fact gets, EDGAR's acceptance) ──
    TENK = {
        1998: ("0000950131-99-001067", "1999-02-23", "filed 1999-02-23 (EDGAR gives the date only)"),
        1999: ("0000950131-00-001477", "2000-02-28", "the 10-K405 filed 2000-02-28 (EDGAR gives the date only)"),
        2000: ("0000950131-01-001283", "2001-02-27", "filed 2001-02-27 (EDGAR gives the date only)"),
        2001: ("0000950131-02-000697", "2002-02-27", "the 10-K405 filed 2002-02-27 (EDGAR gives the date only)"),
        2002: ("0000950131-03-001033", "2003-03-03", "accepted 2003-02-28 17:23 ET, after the close: counts from 2003-03-03"),
        2003: ("0001193125-04-031049", "2004-02-27", "accepted 2004-02-27 13:37 ET, during the session"),
        2004: ("0001193125-05-037404", "2005-02-28", "accepted 2005-02-25 16:54 ET, after the close: counts from 2005-02-28"),
        2005: ("0001193125-06-055120", "2006-03-16", "accepted 2006-03-15 16:56 ET, after the close: counts from 2006-03-16"),
        2006: ("0001193125-07-042737", "2007-03-01", "accepted 2007-02-28 16:53 ET, after the close: counts from 2007-03-01"),
        2007: ("0001193125-08-041891", "2008-02-29", "accepted 2008-02-28 16:46 ET, after the close: counts from 2008-02-29"),
        2008: ("0001193125-09-041067", "2009-03-02", "accepted 2009-02-27 16:40 ET, after the close: counts from 2009-03-02"),
    }
    K = {fy: F(v[0]) for fy, v in TENK.items()}
    # the annual report (Exhibit 13) where the 10-K incorporates it (FY1998-FY2005), else the 10-K itself
    K13 = {fy: (F(v[0], "EX-13*") if glob.glob(os.path.join(R, "tenk", v[0], "EX-13*")) else K[fy]) for fy, v in TENK.items()}
    for fy in sorted(TENK):
        acc, pub, filed = TENK[fy]
        add_source(("10-K", fy), pub, filed, f"Fiserv FY{fy} 10-K{'405' if fy in (1999, 2001) else ''} (CIK 798354)", acc,
                   "the statement of income and the selected financial data" + ("; history vintage" if fy >= 2006 else
                                                                                "; rule T and the earlier years of the history"))

    # ── Item 6, the five-year selected financial data: {year: (diluted EPS, revenue $K, revenue label)} per 10-K ──
    # diluted EPS from continuing operations where the table reports it (from the FY2004 10-K), net income per diluted share before;
    # revenue as each table labels it: 'Revenues' (FY2000-FY2001), 'Processing and services revenues' (FY2002-FY2004, without customer
    # reimbursements under EITF 01-14), 'Total revenues' (FY2005 on)
    FIVE = {}
    plain = {2000: ("Revenues $1,653,606 $1,407,545 $1,233,670 $ 974,432 $ 879,449",
                    "Diluted $ 1.40 $ 1.09 $ 0.90 $ 0.75 $ 0.68", [2000, 1999, 1998, 1997, 1996], "Revenues"),
             2001: ("Revenues $1,890,467 $1,653,606 $1,407,545 $1,233,670 $974,432",
                    "Diluted $1.09 $0.93 $0.73 $0.60 $0.50", [2001, 2000, 1999, 1998, 1997], "Revenues")}
    for fy, (rs, es, yrs, lab) in plain.items():
        rv = snip(K13[fy], rs, 5)
        es_ = norm(es)
        K13[fy].quote(es_)
        ev = [float(x) for x in re.findall(r"\d+\.\d\d", es_)][:5]
        FIVE[fy] = ({y: (ev[i], rv[i], lab) for i, y in enumerate(yrs)}, [rs, es])
    rows5 = {2002: (r"^Processing and services revenues \| 2,277,642", r"^Diluted \| 1\.37 \| 1\.09", "Processing and services revenues"),
             2003: (r"^Processing and services revenues \| 2,699,609", r"^Diluted \| 1\.61 \| 1\.37", "Processing and services revenues"),
             2004: (r"^Processing and services revenues \| 3,350,595 \| 2,592,115 \| 2,099,038 \| 1,761,625",
                    r"^Continuing operations \| 2\.00 \| 1\.58 \| 1\.33 \| 1\.04 \| 0\.69", "Processing and services revenues"),
             2005: (r"^Total revenues \| 4,059,478 \| 3,729,746 \| 2,925,367 \| 2,389,392 \| 2,023,776",
                    r"^Continuing operations \| 2\.68 \| 2\.00 \| 1\.58 \| 1\.33 \| 1\.04", "Total revenues"),
             2006: (r"^Total revenues \| 4,544,151 \| 4,059,478 \| 3,729,746 \| 2,925,367 \| 2,389,392",
                    r"^Continuing operations \| 2\.50 \| 2\.68 \| 2\.00 \| 1\.58 \| 1\.33", "Total revenues"),
             2007: (r"^Total revenues \| 3,922 \| 3,566 \| 3,241 \| 3,003 \| 2,403",
                    r"^Continuing operations \| 2\.42 \| 2\.19 \| 2\.38 \| 1\.74 \| 1\.34", "Total revenues"),
             2008: (r"^Total revenues \| 4,739 \| 3,897 \| 3,544 \| 3,229 \| 2,989",
                    r"^Continuing operations \| 2\.12 \| 2\.45 \| 2\.20 \| 2\.38 \| 1\.74", "Total revenues")}
    for fy, (rr, er, lab) in rows5.items():
        f = K13[fy]
        i = next(i for i, ln in enumerate(f.lines) if "selected financial data" in ln.lower())
        rl, rv = f.row(rr, i)
        el, ev = f.row(er, i)
        assert len(rv) == 5 and len(ev) == 5, (fy, rl, el)
        scale = 1000 if fy >= 2007 else 1          # FY2007 on: millions
        FIVE[fy] = ({fy - k: (ev[k], rv[k] * scale, lab) for k in range(5)}, [rl, el])

    # ── the statements of income: each 10-K's three years (total revenues, processing and services where printed, operating income,
    # pre-tax income from continuing operations, diluted shares) ──
    STMT = {}
    plain_st = {1998: ("Revenues $ 1,233,670 $ 974,432 $ 879,449", "Operating Income 209,639 165,777 153,550",
                       "Income Before Income Taxes 193,684 153,899 134,462", "Diluted 84,769 80,292 78,069"),
                1999: ("REVENUES $1,407,545 $1,233,670 $974,432", "OPERATING INCOME 253,085 209,639 165,777",
                       "INCOME BEFORE INCOME TAXES 233,675 193,684 153,899", "Diluted 126,679 127,154 120,438"),
                2000: ("REVENUES $1,653,606 $1,407,545 $1,233,670", "OPERATING INCOME 314,306 253,085 209,639",
                       "INCOME BEFORE INCOME TAXES 300,035 233,675 193,684", "Diluted 126,536 126,679 127,154"),
                2001: ("REVENUES $1,890,467 $1,653,606 $1,407,545", "OPERATING INCOME 353,697 314,306 253,085",
                       "INCOME BEFORE INCOME TAXES 347,028 300,035 233,675", "Diluted 191,584 189,804 190,018")}
    for fy, (r_, o_, p_, s_) in plain_st.items():
        f = K13[fy]
        STMT[fy] = {"rev": snip(f, r_, 3), "ps": None, "oi": snip(f, o_, 3), "pti": snip(f, p_, 3), "sh": snip(f, s_, 3),
                    "rows": [r_, o_, p_, s_]}
    rx_st = {2002: (r"^TOTAL REVENUES \| 2,568,887", r"^Processing and services \| 2,277,642", r"^OPERATING INCOME \| 443,039",
                    r"^INCOME BEFORE INCOME TAXES \| 436,290", r"^Diluted \| 194,951"),
             2003: (r"^TOTAL REVENUES \| 3,033,670", r"^Processing and services \| 2,699,609", r"^OPERATING INCOME \| 531,968",
                    r"^INCOME BEFORE INCOME TAXES \| 516,413", r"^Diluted \| 195,937"),
             2004: (r"^TOTAL REVENUES \| 3,729,746", r"^Processing and services \| 3,350,595 \| 2,592,115 \| 2,099,038$",
                    r"^OPERATING INCOME \| 659,560", r"^INCOME FROM CONTINUING OPERATIONS BEFORE INCOME TAXES \| 641,366",
                    r"^Diluted \| 197,287"),
             2005: (r"^TOTAL REVENUES \| 4,059,478", r"^Processing and services \| 2,891,552", r"^OPERATING INCOME \| 745,396",
                    r"^INCOME FROM CONTINUING OPERATIONS BEFORE INCOME TAXES \| 817,951", r"^Diluted \| 190,967"),
             2006: (r"^Total revenues \| 4,544,151 \| 4,059,478 \| 3,729,746$", r"^Processing and services \| 3,026,460",
                    r"^Operating income \| 744,281", r"^Income from continuing operations before income taxes \| 710,285",
                    r"^Diluted \| 177,529"),
             2007: (r"^Total revenues \| 3,922 \| 3,566 \| 3,241$", r"^Processing and services \| 2,693",
                    r"^Operating income \| 730", r"^Income from continuing operations before income taxes \| 661",
                    r"^Diluted \| 168\.8"),
             2008: (r"^Total revenues \| 4,739 \| 3,897 \| 3,544$", r"^Processing and services \| 3,616",
                    r"^Operating income \| 890", r"^Income from continuing operations before income taxes and income from investment in "
                                                  r"unconsolidated affiliate \| 619", r"^Diluted \| 163\.1")}
    for fy, rxs in rx_st.items():
        f = K13[fy]
        got = [f.row(r_ if r_.endswith("$") else r_ + r"( \| \(?[\d,.]+\)?){2}$") for r_ in rxs]   # the statement's own three-column row
        scale = 1000.0 if fy >= 2007 else 1.0          # FY2007 on: millions; kept here in thousands
        vals = [[x * scale for x in g[1]] for g in got]
        for v in vals:
            assert len(v) == 3, (fy, got)
        STMT[fy] = {"rev": vals[0], "ps": vals[1], "oi": vals[2], "pti": vals[3], "sh": vals[4], "rows": [g[0] for g in got]}
    # each statement's years
    STY = {fy: [fy, fy - 1, fy - 2] for fy in STMT}

    # ── rule T, 1997-2006: each annual change from the latest 10-K published by 2008-01-04 that tabulates both years ──
    def latest(kind, y):
        """The latest 10-K (to FY2006) whose Item 6 ('five') or statement ('stmt') reports both y-1 and y."""
        best = None
        for fy in range(1998, 2007):
            if kind == "five" and fy in FIVE and y in FIVE[fy][0] and y - 1 in FIVE[fy][0]:
                best = fy
            if kind == "stmt" and fy in STMT and y in STY[fy] and y - 1 in STY[fy]:
                best = fy
        return best

    rule_t = {}
    # revenue growth: total revenues ('Revenues' or 'Total revenues'), from Item 6 or the statement, whichever is the later filing
    # tabulating both years (Item 6's 'Processing and services revenues' of FY2002-FY2004 is a different line, left to that signal)
    vals, raw = {}, {}
    for y in range(1997, 2007):
        cands = []
        for fy in range(1998, 2007):
            if fy in FIVE and FIVE[fy][0].get(y, (0, 0, ""))[2] in ("Revenues", "Total revenues") and y - 1 in FIVE[fy][0]:
                cands.append((fy, "five"))
            if fy in STMT and y in STY[fy] and y - 1 in STY[fy]:
                cands.append((fy, "stmt"))
        fy, kind = max(cands)
        if kind == "five":
            a_, b_ = FIVE[fy][0][y - 1][1], FIVE[fy][0][y][1]
            rows = FIVE[fy][1][:1]
        else:
            j = STY[fy].index(y)
            a_, b_ = STMT[fy]["rev"][j + 1], STMT[fy]["rev"][j]
            rows = STMT[fy]["rows"][:1]
        vals[str(y)] = pct(a_, b_)
        raw[str(y)] = {"revenue_k": [a_, b_], "source": sid[("10-K", fy)], "table": "Item 6" if kind == "five" else "statement of income",
                       "rows": rows}
    rule_t["revenue"] = {"name": "Revenue growth", "unit": 1, "lower_is_better": False, "values": vals, "raw": raw,
                         "years": "1997-2006, total revenues ('Revenues' to FY2001), each change from the latest 10-K published by 2008-01-04 "
                                  "whose Item 6 or statement of income tabulates both years"}
    # processing and services revenue growth: the line as each 10-K labels it (Item 6 'Processing and services revenues' of FY2002-FY2004
    # or the statement's 'Processing and services'); 1998 has no such line in any filing (the single 'Revenues' line to FY2001): 8 values
    vals, raw = {}, {}
    for y in range(1999, 2007):
        cands = []
        for fy in range(2002, 2007):
            if fy in FIVE and FIVE[fy][0].get(y, (0, 0, ""))[2] == "Processing and services revenues" and y - 1 in FIVE[fy][0]:
                cands.append((fy, "five"))
            if fy in STMT and STMT[fy]["ps"] and y in STY[fy] and y - 1 in STY[fy]:
                cands.append((fy, "stmt"))
        fy, kind = max(cands)
        if kind == "five":
            a_, b_ = FIVE[fy][0][y - 1][1], FIVE[fy][0][y][1]
            rows = FIVE[fy][1][:1]
        else:
            j = STY[fy].index(y)
            a_, b_ = STMT[fy]["ps"][j + 1], STMT[fy]["ps"][j]
            rows = [STMT[fy]["rows"][1]]
        vals[str(y)] = pct(a_, b_)
        raw[str(y)] = {"ps_k": [a_, b_], "source": sid[("10-K", fy)], "table": "Item 6" if kind == "five" else "statement of income",
                       "rows": rows}
    rule_t["ps_growth"] = {"name": "Processing and services revenue growth", "unit": 1, "lower_is_better": False, "values": vals,
                           "raw": raw, "years": "1999-2006 (no filing reports a processing and services line for 1997 or 1998: eight "
                                                "values, r2's 'however few'), each change from the latest 10-K published by 2008-01-04 "
                                                "whose Item 6 or statement of income reports the line for both years"}
    # EPS growth: diluted EPS (from continuing operations where the table reports it), Item 6
    vals, raw = {}, {}
    for y in range(1997, 2007):
        fy = latest("five", y)
        a_, b_ = FIVE[fy][0][y - 1][0], FIVE[fy][0][y][0]
        vals[str(y)] = pct(a_, b_)
        raw[str(y)] = {"eps": [a_, b_], "source": sid[("10-K", fy)], "table": "Item 6", "rows": FIVE[fy][1][1:]}
    rule_t["eps_growth"] = {"name": "EPS growth (GAAP, continuing)", "unit": 1, "lower_is_better": False, "values": vals, "raw": raw,
                            "years": "1997-2006, diluted EPS (from continuing operations where the table reports it: from the FY2004 "
                                     "10-K), each change from the latest 10-K published by 2008-01-04 whose Item 6 tabulates both years"}
    for k, nm, line in (("op_margin", "Operating margin change", "oi"), ("pretax_margin", "Pre-tax margin change", "pti")):
        vals, raw = {}, {}
        for y in range(1997, 2007):
            fy = latest("stmt", y)
            j = STY[fy].index(y)
            x0, x1 = STMT[fy][line][j + 1], STMT[fy][line][j]
            r0, r1 = STMT[fy]["rev"][j + 1], STMT[fy]["rev"][j]
            vals[str(y)] = round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
            raw[str(y)] = {f"{line}_k": [x0, x1], "revenue_k": [r0, r1], "source": sid[("10-K", fy)], "table": "statement of income",
                           "rows": [STMT[fy]["rows"][0], STMT[fy]["rows"][2 if line == "oi" else 3]]}
        rule_t[k] = {"name": nm, "unit": 10, "lower_is_better": False, "values": vals, "raw": raw,
                     "years": "1997-2006, on total revenues, each change from the latest 10-K published by 2008-01-04 whose statement "
                              "of income tabulates both years"}
    for k, r in rule_t.items():
        srt = sorted(r["values"].values())
        n = len(srt)
        med = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
        worst, best = srt[0], srt[-1]
        u = r["unit"]
        rnd = lambda x: math.floor(x / u + 0.5) * u
        r["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))

    # ── the 2001 three-for-two split: diluted shares published before 2001-09-04 are on the earlier basis (x1.5) ──
    SPLIT_2001 = "2001-09-04"
    t = K13[2001]
    split_quote = t.find(r"The above information has been restated to recognize three-for-two stock splits effective in August 2001, "
                         r"April 1999 and May 1998\.")

    # ── history vintages: the FY2006, FY2007 and FY2008 10-Ks ──
    def five_src(y, upto):
        return max(fy for fy in FIVE if fy <= upto and y in FIVE[fy][0])

    def sh_src(y, upto):
        return max(fy for fy in STMT if fy <= upto and y in STY[fy] and fy >= 1999)

    def totrev(y, upto):
        """The year's total revenues ('Revenues' to FY2001, 'Total revenues' after) from the latest 10-K to FY`upto` that reports
        them, in Item 6 or the statement of income ($K); Item 6's 'Processing and services revenues' of FY2002-FY2004 is another line"""
        c = [(fy, FIVE[fy][0][y][1]) for fy in FIVE if fy <= upto and y in FIVE[fy][0] and FIVE[fy][0][y][2] in ("Revenues", "Total revenues")]
        c += [(fy, STMT[fy]["rev"][STY[fy].index(y)]) for fy in STMT if fy <= upto and y in STY[fy]]
        return max(c)

    src_fy = {sid[("10-K", k)]: k for k in TENK}

    def spans(esrc):
        out = []
        for y in sorted(esrc):
            k = src_fy[esrc[y]]
            if out and out[-1][2] == k:
                out[-1][1] = y
            else:
                out.append([y, y, k])
        return out

    vintages = []
    for fy in (2006, 2007, 2008):
        f = K[fy]
        eps, rev, esrc, rsrc, sh, ssrc, shp = {}, {}, {}, {}, {}, {}, {}
        for y in range(fy - 9, fy + 1):
            k = five_src(y, fy)
            eps[str(y)], esrc[str(y)] = FIVE[k][0][y][0], sid[("10-K", k)]
            kr, rv_k = totrev(y, fy)
            rev[str(y)], rsrc[str(y)] = round(rv_k / 1e6, 6), sid[("10-K", kr)]
            k2 = sh_src(y, fy)
            n_ = STMT[k2]["sh"][STY[k2].index(y)]
            pub2 = TENK[k2][1]
            factor = 1.5 if pub2 < SPLIT_2001 else 1.0
            sh[str(y)], ssrc[str(y)] = round(n_ * factor / 1000, 3), sid[("10-K", k2)]
            if factor != 1.0:
                shp[str(y)] = round(n_ / 1000, 3)
        st = {}
        for k_, r_ in {"tax": r"^Income tax provision \| \(?[\d,]+\)?( \| \(?[\d,]+\)?){2}$",
                       "cfo": r"^Net cash provided by operating activities from continuing operations \| [\d,]+ \|",
                       "capex": r"^Capital expenditures, including capitalization of software costs", "buy": r"^Purchases of treasury stock \|"}.items():
            st[k_] = f.row(r_)
        j = 0
        rv_, oi_, pt_ = STMT[fy]["rev"], STMT[fy]["oi"], STMT[fy]["pti"]
        ps_ = STMT[fy]["ps"]
        tx = abs(st["tax"][1][0]) * (1000 if fy >= 2007 else 1)
        scale = 1000 if fy >= 2007 else 1
        cfo, capex, buy = st["cfo"][1][0] * scale, st["capex"][1][0] * scale, st["buy"][1][0] * scale
        biz = {2006: r"We provide integrated information management systems and services, including transaction processing, business "
                     r"process outsourcing, document distribution services, and software and systems solutions\.",
               2007: r"We provide integrated information management systems and services, including transaction processing, electronic "
                     r"commerce products and services, business process outsourcing, document distribution services, and software and "
                     r"systems solutions\.",
               2008: r"We provide integrated information management and electronic commerce systems and services, including transaction "
                     r"processing, electronic bill payment and presentment, business process outsourcing, document distribution services, "
                     r"and software and systems solutions\."}[fy]
        # 'cyclical' in the FY2006-FY2008 10-Ks names only the clients' markets: the insurance clients' 'cyclical market conditions'
        # (FY2006, FY2007) and the FY2007 risk factor's 'Cyclical fluctuations in economic conditions affect the profitability and revenue
        # growth of those that use our products and services' (the clients' cycle, the SPGI 'Cyclical Nature of Customers' Businesses'
        # reading); no 10-K calls Fiserv's own business cyclical, so DURABLE (label only)
        cyc = [m.group(0).strip() for m in re.finditer(r"[^.|]*\bcyclical\b[^.]*\.", f.flat, re.I)]
        assert all(("cyclical market conditions put pressure on" in c) or c.startswith("Cyclical fluctuations in economic conditions affect "
                                                                                      "the profitability and revenue growth of those that use "
                                                                                      "our products and services") for c in cyc), (fy, cyc)
        why = (f"'{f.find(biz)}' (the FY{fy} 10-K's own words); the FY{fy} 10-K does not call Fiserv's own business cyclical"
               + (" (its 'cyclical' names only its clients' markets: " + " ".join(f"'{f.quote(c)}'" for c in cyc) + ")" if cyc else "")
               + ": DURABLE (the MU, CAT and TMO rule; the clients' cycle read as in SPGI's 'Cyclical Nature of Customers' Businesses'; "
                 "label only)")
        cq = f.find(r"Our principal competitors include internal data processing departments[^.]*\.")
        ci = max(i for i, ln in enumerate(f.lines) if ln.strip() == "Competition")
        sect = " ".join(f.lines[ci:ci + 14])
        assert not re.search(r"\bIndian?\b|off-?shore", sect, re.I), (fy, "an offshore competitor named in the Competition section")
        off_words = re.findall(r"[^.|]*\boffshore\b[^.]*\.", f.flat)
        offshore = {"competitors_quote": cq,
                    "absent": (f"Fiserv's FY{fy} 10-K names no offshore or Indian provider among its competitors ('{cq}')"
                               + (f"; its one use of the word is its own captive: '{f.quote(off_words[0].strip())}'" if off_words else
                                  "; it does not use the word offshore"))}
        if fy == 2006:
            grows = [f.row(r"^Total revenues \| 2,877,430 \| 1,529,601 \| 137,120 \| 4,544,151")[0],
                     f.row(r"^Total revenues \| 2,650,030 \| 1,275,040 \| 134,408 \| 4,059,478")[0]]
            names = ["Financial", "Insurance", "Investment Support Services"]
            cur, pri = nums(grows[0]), nums(grows[1])
            groups = [[n_, round(cur[k] / 1e6, 4), g1(pri[k], cur[k])] for k, n_ in enumerate(names)]
            basis = "FY06 segment total revenues (the FY2006 10-K's segment note)"
        elif fy == 2007:
            grows = [f.row(r"^Total revenues \| 3,006 \| 829 \| 87 \| 3,922")[0], f.row(r"^Total revenues \| 2,838 \| 728 \| — \| 3,566")[0]]
            names = ["Financial", "Insurance", "CheckFree"]
            cur = [3006.0, 829.0, 87.0]
            pri = [2838.0, 728.0, None]
            assert nums(grows[0])[:3] == cur and nums(grows[1])[:2] == pri[:2]
            groups = [[n_, round(cur[k] / 1000, 4), g1(pri[k], cur[k]) if pri[k] else None] for k, n_ in enumerate(names)]
            basis = "FY07 segment total revenues (the FY2007 10-K's segment note; CheckFree from 2007-12-03)"
        else:
            grows = [f.row(r"^Total revenues \| 2,144 \| 2,131 \| 513 \| \(49\) \| 4,739")[0],
                     f.row(r"^Total revenues \| 2,050 \| 1,070 \| 804 \| \(27\) \| 3,897")[0]]
            names = ["Financial", "Payments", "Insurance"]
            cur, pri = nums(grows[0]), nums(grows[1])
            groups = [[n_, round(cur[k] / 1000, 4), g1(pri[k], cur[k])] for k, n_ in enumerate(names)]
            basis = ("FY08 segment total revenues before Corporate and Other (the FY2008 10-K's segment note; Insurance to the 2008-07-14 "
                     "sale of a 51% interest)")
        norm_txt = ("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                    + "; ".join(f"{a_}-{b_} the FY{k} 10-K" if a_ != b_ else f"{a_} the FY{k} 10-K" for a_, b_, k in spans(esrc))
                    + "; net income per diluted share where the table reports no continuing figure, to FY2003: seams as published, "
                      "the dispositions of each 10-K in its own years; per-share figures on the basis after the 2001 three-for-two split); "
                      "the company's adjusted EPS removes the recurring amortization of acquisition-related intangible assets, so GAAP "
                      f"stands; no year of {fy - 9}-{fy} meets the AAPL FY2002 test or its mirror (the largest listed items, 2005's $86.8M "
                      "realized gain from the sale of investments"
                    + (" and 2008's $0.35 loss on the sale of businesses, are" if fy >= 2008 else ", is")
                    + " under a fifth of their years' EPS)")
        vint = {
            "published": TENK[fy][1], "sources": [sid[("10-K", fy)]], "company": "Fiserv, Inc.", "exchange": "Nasdaq", "symbol": "FISV",
            "business_line": ("information management systems and services for financial institutions and insurers: account and "
                              "transaction processing, outsourcing, payments" + (", electronic bill payment and Internet banking"
                                                                                  if fy >= 2007 else "")),
            "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
            "eps_normalized": eps, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": {},
            "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
            "shares_published_m": shp,
            "pe_window_start": f"{fy - 9}-01-01",
            "prev_fy_op_margin": round(oi_[0] / rv_[0] * 100, 2),
            "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi_[0] / 1000:,.1f}M / total revenues ${rv_[0] / 1000:,.1f}M (FY{fy} 10-K)",
            "check_pretax_margin": round(pt_[0] / rv_[0] * 100, 2),
            "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes / total revenues",
            "tax_rate": round(tx / pt_[0], 4),
            "tax_note": f"FY{fy % 100:02d} income tax provision ${tx / 1000:,.1f}M / pre-tax income from continuing operations ${pt_[0] / 1000:,.1f}M",
            "prev_fy_sales_growth": g1(rv_[1], rv_[0]), "prev_fy_ps_growth": g1(ps_[1], ps_[0]),
            "normalization": norm_txt,
            "shares_note": ("diluted weighted-average shares, millions (each year from the latest statement of income that reports it; "
                            "the FY1999 and FY2000 statements' counts times 1.5 for the 2001 three-for-two split)"),
            "margin_signal_name": "Operating margin change (GAAP)", "kind": "DURABLE",
            "kind_text": "A financial-institution processor", "why": why, "offshore": offshore,
            "groups": groups, "groups_basis": basis, "group_rows": grows,
            "fcf_b": round((cfo + capex) / 1e6, 3),
            "revenue_note": ("total revenues, each year from the latest filing that reports them ('Revenues' to FY2001, without customer "
                             "reimbursements; 'Total revenues' from the FY2002 statement of income, which adds the reimbursements back to 2000 "
                             "under EITF 01-14: a seam between 1999 and 2000, as published)"), "fcf_label": f"FY{fy % 100:02d}",
            "fcf_note": f"net cash provided by operating activities from continuing operations ${cfo / 1000:,.1f}M less capital expenditures "
                        f"${-capex / 1000:,.1f}M (the statement of cash flows)",
            "cash_return_text": f"purchases of treasury stock ${-buy / 1000:,.1f}M in {fy} (the statement of cash flows); no dividend",
            "rows": {k_: v_[0] for k_, v_ in st.items()} | {"stmt": STMT[fy]["rows"], "five": FIVE[fy][1]},
            "split_note": f"'{split_quote}' (the FY2001 annual report)",
        }
        vintages.append(vint)

    # ── the quarterly releases (8-K Item 2.02, Exhibit 99.1) ──
    REL = [  # quarter, fy, q, acc, published, acceptance, next print, internal growth row (typed in full), its value, its scope
        ("Q2 2007", 2007, 2, "0001193125-07-161724", "2007-07-26", "2007-07-25 16:16", "Q3 print (late October)",
         "Total | 4% | 3% | 2 | %(3) | 5%", 4, "total company, adjusted (without customer reimbursements and prescription product costs)"),
        ("Q3 2007", 2007, 3, "0001193125-07-224754", "2007-10-25", "2007-10-24 16:21", "Q4 print (early February)",
         "Total | 1% | 5% | 2 | %(3) | 5 | %(3)", 1, "total company, adjusted (without customer reimbursements and prescription product costs)"),
        ("Q4 2007", 2007, 4, "0001193125-08-021700", "2008-02-07", "2008-02-06 16:22", "Q1 print (late April)",
         "Total (2) | 3% | 3 | %(4) | 3 | %(4) | 5 | %(4)", 3, "total company without CheckFree, adjusted"),
        ("Q1 2008", 2008, 1, "0001193125-08-097272", "2008-05-01", "2008-04-30 16:30", "Q2 print (late July)",
         "Total Financial and Payments | 4% | 7%", 4, "the Financial and Payments segments, adjusted"),
        ("Q2 2008", 2008, 2, "0001193125-08-160246", "2008-07-30", "2008-07-29 16:47", "Q3 print (late October)",
         "Total Financial and Payments | 2% | 4% | 3% | 6%", 2, "the Financial and Payments segments, adjusted"),
        ("Q3 2008", 2008, 3, "0001193125-08-217978", "2008-10-29", "2008-10-28 16:32", "Q4 print (early February)",
         "Total (2) | 0% | 3% | 2% | 4%", 0, "total company less Insurance, adjusted"),
        ("Q4 2008", 2008, 4, "0001193125-09-017591", "2009-02-04", "2009-02-03 16:25", "Q1 print (late April)",
         "Total (3) | (2 | )% | 2% | 1% | 4%", -2, "total company less Insurance, adjusted"),
        ("Q1 2009", 2009, 1, "0001193125-09-094456", "2009-05-01", "2009-04-30 16:23", "Q2 print (late July)",
         "Total Company | (4 | )%", -4, "total company, adjusted"),
        ("Q2 2009", 2009, 2, "0001193125-09-158155", "2009-07-30", "2009-07-29 16:17", "Q3 print (late October)",
         "Total Company | (4 | )% | (4 | )%", -4, "total company, adjusted"),
        ("Q3 2009", 2009, 3, "0001193125-09-214902", "2009-10-28", "2009-10-27 16:40", "Q4 print (early February)",
         "Total Company (3) | (2 | )% | (2 | )%", -2, "total company, adjusted"),
    ]
    prints = []
    for quarter, fy, q, acc, pub, acc_t, nxt, irow, ival, iscope in REL:
        f = F(acc, "EX-99.1*")
        timing = f"8-K accepted {acc_t} ET, after the close: counts from {pub}"
        src = add_source(("rel", quarter), pub, timing.replace("8-K ", ""), f"Fiserv {quarter} results (8-K Item 2.02, Exhibit 99.1)", acc,
                         f"{quarter}: processing and services and total revenues, operating income, pre-tax income from continuing "
                         "operations, diluted EPS from continuing operations and shares, adjusted internal revenue growth"
                         + (", the full year" if q == 4 else "") + ", the outlook")
        i0 = next(i for i, ln in enumerate(f.lines) if re.match(r"^(CONDENSED CONSOLIDATED STATEMENTS OF INCOME|Condensed Consolidated "
                                                                   r"Statements of Income)", ln))
        rows, v = {}, {}
        for k, r_ in {"ps": r"^Processing and services \| [\d,]+", "rev": r"^Total revenues \| [\d,]+", "oi": r"^Operating income \| [\d,]+",
                      "pti": r"^Income from continuing operations before income taxes( and income from investment in unconsolidated "
                             r"affiliate)? \| [\d,]+",
                      "eps": r"^Continuing operations[ ()\d]*\| \d+\.\d\d", "sh": r"^Diluted shares used in computing earnings( \(loss\))? per share \|"
                      }.items():
            rows[k], v[k] = f.row(r_, i0)
        if quarter in ("Q2 2007", "Q3 2007", "Q4 2007"):
            unit = 1000.0
        else:
            unit = 1.0
        rows["internal"] = f.exact(irow)
        raw = {"ps_m": v["ps"][0] / unit, "ps_prior_m": v["ps"][1] / unit, "rev_m": v["rev"][0] / unit, "rev_prior_m": v["rev"][1] / unit,
               "oi_m": v["oi"][0] / unit, "oi_prior_m": v["oi"][1] / unit, "pti_m": v["pti"][0] / unit, "pti_prior_m": v["pti"][1] / unit,
               "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["sh"][0] / unit, "internal_pct": float(ival)}
        mg = lambda x, r: round(x / r * 100 + 0.0, 2)
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "release_time": timing,
             "raw": raw, "rows": rows, "internal_scope": iscope,
             "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": g1(raw["rev_prior_m"], raw["rev_m"]),
             "ps_pct": g1(raw["ps_prior_m"], raw["ps_m"]), "internal_pct": float(ival),
             "eps_pct": round((raw["eps_q"] - raw["eps_q_prior"]) / abs(raw["eps_q_prior"]) * 100 + 0.0, 1),
             "opm": mg(raw["oi_m"], raw["rev_m"]),
             "opm_bp": round((mg(raw["oi_m"], raw["rev_m"]) - mg(raw["oi_prior_m"], raw["rev_prior_m"])) * 100, 1),
             "ptm": mg(raw["pti_m"], raw["rev_m"]),
             "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
             "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": nxt}
        u = "M"
        cf = (" (CheckFree in from 2007-12-03, as published)" if (2007, 4) <= (fy, q) <= (2008, 4) else "") + \
             (" (Fiserv Insurance deconsolidated from 2008-07-14, as published)" if (2008, 3) <= (fy, q) <= (2009, 2) else "")
        p["sales_note"] = (f"total revenues ${raw['rev_m']:,.1f}{u} vs ${raw['rev_prior_m']:,.1f}{u} a year earlier ({p['sales_pct']:+.1f}%), "
                           f"processing and services ${raw['ps_m']:,.1f}{u} vs ${raw['ps_prior_m']:,.1f}{u} ({p['ps_pct']:+.1f}%){cf}")
        p["seg_note"] = f"adjusted internal revenue growth {ival:+d}% as stated ({iscope}; the release's table: '{irow}')"
        p["margin_note"] = (f"operating margin {p['opm']:.2f}% of total revenues ({p['opm_bp']:+.0f}bp), pre-tax income from continuing "
                            f"operations ${raw['pti_m']:,.1f}{u}, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
        p["eps_note"] = f"diluted from continuing operations ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f} (GAAP)"
        if q == 4:
            tl, tv = f.row(r"^Income tax provision( \(\d\))? \| \(?[\d,]+", i0)
            yr = {k: v[k][2] / unit for k in ("ps", "rev", "oi", "pti", "sh")}
            yp = {k: v[k][3] / unit for k in ("ps", "rev", "sh")}
            tax = abs(tv[2]) / unit
            p["fy_actual"] = {
                "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": v["eps"][2], "revenue_usd_b": round(yr["rev"] / 1000, 6),
                "diluted_shares_m": round(yr["sh"], 3), "margin": mg(yr["oi"], yr["rev"]),
                "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.1f}M / total revenues ${yr['rev']:,.1f}M ({quarter} release)",
                "pretax_margin": mg(yr["pti"], yr["rev"]),
                "tax_rate": round(tax / yr["pti"], 4),
                "tax_note": f"FY{fy % 100:02d} income tax provision ${tax:,.1f}M / pre-tax income from continuing operations ${yr['pti']:,.1f}M ({quarter} release)",
                "sales_growth": g1(yp["rev"], yr["rev"]), "ps_growth": g1(yp["ps"], yr["ps"]),
                "note": f"the {quarter} release's full year: diluted EPS from continuing operations ${v['eps'][2]:.2f}, total revenues "
                        f"${yr['rev']:,.1f}M, {yr['sh']:,.3f}M diluted shares (GAAP; the 10-K replaces them)",
                "prior": {"fy": fy - 1, "eps": v["eps"][3], "revenue_usd_b": round(yp["rev"] / 1000, 6), "diluted_shares_m": round(yp["sh"], 3)}}
            p["rows"]["tax"] = tl
        prints.append(p)
    relmap = {x[0]: x for x in REL}

    # ── restatements: a filing after the vintage that republishes an earlier year on a new basis (until the next 10-K) ──
    restatements = []
    for p in prints:
        if p["q"] == 4:
            pr = p["fy_actual"]["prior"]
            why = {"Q4 2007": "Fiserv Health and certain lending businesses discontinued (the release: 'The company has reported Fiserv ISS, "
                              "certain health businesses (Fiserv Health) and certain lending businesses as discontinued operations.')",
                   "Q4 2008": "the 2008 dispositions as published (the release's year-ago column)"}[p["quarter"]]
            f = F(relmap[p["quarter"]][3], "EX-99.1*")
            if p["quarter"] == "Q4 2007":
                f.quote("The company has reported Fiserv ISS, certain health businesses (Fiserv Health) and certain lending businesses as "
                        "discontinued operations.")
            restatements.append({"published": p["published"], "source": p["source"], "doc": f"{p['quarter']} release",
                                 "eps": {str(pr["fy"]): pr["eps"]}, "revenue_usd_b": {str(pr["fy"]): pr["revenue_usd_b"]},
                                 "diluted_shares_m": {str(pr["fy"]): pr["diluted_shares_m"]}, "why": why})
    # the 8-K of 2009-10-26 recasting 2008 and the first half of 2009 for the pending sale of Loan Fulfillment Solutions
    t = F("0001193125-09-213616", "EX-99.1*")
    s = add_source(("8-K", "2009-10-26"), "2009-10-26", "accepted 2009-10-26 14:07 ET, during the session",
                   "Fiserv 8-K: recast quarterly financial information for 2009 and 2008, Loan Fulfillment Solutions as discontinued "
                   "operations (Item 7.01, Exhibit 99.1)", "0001193125-09-213616",
                   "FY2008 total revenues, diluted EPS from continuing operations and diluted shares without Fiserv LFS")
    ql = t.quote("This exhibit contains recast historical unaudited quarterly financial information of Fiserv, Inc. for 2009 and 2008 in "
                 "connection with the pending sale of its Loan Fulfillment Solutions (“LFS”) business.")
    rl, rv = t.row(r"^Total revenues \| 1,265 \| 1,244 \| 1,038 \| 1,040 \| 4,587")
    el, ev = t.row(r"^Continuing operations \| 0\.62 \| 0\.62 \| 0\.46 \| 0\.50 \| 2\.20")
    sl, sv = t.row(r"^Diluted shares used in computing earnings \(loss\) per share \| 165\.4")
    restatements.append({"published": "2009-10-26", "source": s, "doc": "8-K of 2009-10-26", "eps": {"2008": ev[4]},
                         "revenue_usd_b": {"2008": round(rv[4] / 1000, 6)}, "diluted_shares_m": {"2008": sv[4]},
                         "why": f"Loan Fulfillment Solutions discontinued: '{ql}'", "rows": [rl, el, sl]})

    # ── EPS guides ──
    # FY2007: the Q2 2007 release's range excludes only the insurance segment's one-off charge (the adjusted EPS of 2007 adds back only
    # 'unusual items'), so it is the company's figure without a one-off (the ACN rule); the Q3 2007 words keep it
    f = F(relmap["Q2 2007"][3], "EX-99.1*")
    eps_guides = [{"fy": 2007, "published": "2007-07-26", "source": sid[("rel", "Q2 2007")], "doc": "Q2 2007 release", "kind": "range",
                   "eps_guide": [2.74, 2.82], "quote": f.exact("New 2007 Adjusted EPS Guidance-Continuing Operations | 2.74 - $2.82 per share"),
                   "basis": f.find(r"This guidance excludes the charge of \$16\.9 million \(\$0\.06 per share\) in the second quarter in the "
                                   r"insurance segment")
                            + " (the release's adjusted EPS adds back only that unusual item: '"
                            + f.exact("Adjusted earnings per share – continuing operations | 0.68 | 0.59 | 1.31 | 1.20") + "')"}]
    f = F(relmap["Q3 2007"][3], "EX-99.1*")
    guide_words = [{"fy": 2007, "published": "2007-10-25", "source": sid[("rel", "Q3 2007")], "about": "eps",
                    "quote": f.find(r"the company’s full-year 2007 continuing operations adjusted earnings per share guidance is anticipated to "
                                    r"be at the low end of its previously communicated range of \$2\.74 to \$2\.82 per share")}]
    # 2008-2009: every EPS range is the adjusted EPS, which removes the recurring amortization of acquisition-related intangible assets:
    # display only, no field (the SPGI eps_guide_amort, SYK and TMO rule)
    ADJ = [("Q4 2007", 2008, [3.33, 3.47], r"Fiserv expects full-year 2008 adjusted earnings from continuing operations to be within a range "
                                            r"of \$3\.33 to \$3\.47 per share",
            r"Examples of such non-cash or unusual items may include, but are not limited to: non-cash deferred revenue adjustments "
            r"arising from acquisitions, non-cash intangible asset amortization expense associated with acquisitions, and merger and "
            r"integration expenses"),
           ("Q1 2008", 2008, [3.28, 3.40], r"Fiserv now expects full-year 2008 adjusted earnings from continuing operations to be within a "
                                            r"range of \$3\.28 to \$3\.40 per share", None),
           ("Q2 2008", 2008, [3.28, 3.40], r"Fiserv continues to expect full-year 2008 adjusted earnings from continuing operations to be "
                                            r"within a range of \$3\.28 to \$3\.40 per share", None),
           ("Q3 2008", 2008, [3.28, 3.32], r"Fiserv expects its full-year 2008 adjusted earnings per share from continuing operations to be "
                                            r"within a narrowed range of \$3\.28 to \$3\.32", None),
           ("Q4 2008", 2009, [3.61, 3.75], r"Fiserv expects 2009 adjusted earnings per share from continuing operations in a range of \$3\.61 "
                                            r"to \$3\.75",
            r"The adjusted earnings per share outlook excludes the impact of extraordinary gains or charges, merger and integration costs, "
            r"and amortization of acquisition-related intangible assets\."),
           ("Q1 2009", 2009, [3.61, 3.75], r"Fiserv continues to expect full-year 2009 adjusted earnings per share from continuing operations "
                                            r"to be within a range of \$3\.61 to \$3\.75",
            r"The adjusted earnings per share outlook excludes the impact of extraordinary gains or charges, merger and integration costs "
            r"and amortization of acquisition-related intangible assets\."),
           ("Q2 2009", 2009, [3.61, 3.75], r"Fiserv affirmed its expectations for full-year 2009 adjusted earnings per share from continuing "
                                            r"operations in a range of \$3\.61 to \$3\.75",
            r"The adjusted earnings per share outlook excludes the impact of extraordinary gains or charges, merger and integration costs "
            r"and amortization of acquisition-related intangible assets\."),
           ("Q3 2009", 2009, [3.63, 3.68], r"Fiserv expects its full-year 2009 adjusted earnings per share from continuing operations to be "
                                            r"within a narrowed range of \$3\.63 to \$3\.68", None)]
    adj_guides = []
    last_why = None
    for qtr, gfy, rng, rx, wrx in ADJ:
        f = F(relmap[qtr][3], "EX-99.1*")
        qt = f.find(rx)
        assert all(f"${x:.2f}" in qt for x in rng), (qtr, qt)
        if wrx:
            last_why = f.find(wrx)
        adj_guides.append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": f"{qtr} release",
                           "eps_adj": rng, "quote": qt, "adj_why": last_why})

    # ── revenue guides: adjusted internal revenue growth, the fiscal year's range or the next quarter's ──
    RG = [("Q4 2007", 2008, "fy", None, [5, 7], r"Fiserv expects full-year 2008 overall company adjusted internal revenue growth of 5 to 7 "
                                                 r"percent"),
          ("Q1 2008", 2008, "fy", None, [4, 6], r"full-year 2008 adjusted internal revenue growth of 4 to 6 percent"),
          ("Q3 2008", 2008, "next_q", "Q4 2008", [1, 3], r"The company expects fourth quarter 2008 adjusted internal revenue growth of 1 "
                                                          r"to 3 percent"),
          ("Q4 2008", 2009, "fy", None, [0, 4], r"The company expects 2009 adjusted internal revenue growth to be in a range of 0 to 4 "
                                                 r"percent"),
          ("Q1 2009", 2009, "fy", None, [0, 4], r"The company expects 2009 adjusted internal revenue growth to be in a range of 0 to 4 "
                                                 r"percent"),
          ("Q2 2009", 2009, "fy", None, [-2, 1], r"The company expects positive second half 2009 adjusted internal revenue growth, "
                                                  r"resulting in full-year adjusted internal revenue growth in a range of -2 to 1 percent"),
          ("Q3 2009", 2009, "next_q", "Q4 2009", [0, 2], r"The company expects adjusted internal revenue growth in the fourth quarter to be "
                                                          r"in a range of 0 to 2 percent")]
    rev_guides = []
    for qtr, gfy, kind, gq, rng, rx in RG:
        f = F(relmap[qtr][3], "EX-99.1*")
        rev_guides.append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": f"{qtr} release", "kind": kind,
                           "quarter": gq, "rev_growth": rng, "quote": f.find(rx),
                           "basis": "adjusted internal revenue growth (the company's organic measure: without acquired revenue, postage "
                                    "reimbursements and, from 2008, the insurance businesses)"})
    f = F(relmap["Q2 2008"][3], "EX-99.1*")
    guide_words.append({"fy": 2008, "published": "2008-07-30", "source": sid[("rel", "Q2 2008")], "about": "revenue",
                        "quote": f.find(r"The company expects full-year 2008 adjusted internal revenue growth to be at the low end of its 4 to "
                                        r"6 percent range, which now excludes the results from the insurance segment")})
    # FY2007's revenue outlook was words only ('mid-single digits'), in the Q4 2006 and Q1 2007 releases
    s = add_source(("rel", "Q1 2007"), "2007-04-26", "accepted 2007-04-25 16:29 ET, after the close: counts from 2007-04-26",
                   "Fiserv Q1 2007 results (8-K Item 2.02, Exhibit 99.1)", "0001193125-07-090229", "the FY2007 outlook in words")
    f = F("0001193125-07-090229", "EX-99.1*")
    guide_words.append({"fy": 2007, "published": "2007-04-26", "source": s, "about": "revenue",
                        "quote": f.find(r"Fiserv expects full-year 2007 adjusted internal revenue growth of mid-single digits for the company "
                                        r"and for its financial segment\.")})
    guide_words.sort(key=lambda w: w["published"])

    # ── no dividend; the listing; the splits ──
    t = K[2006]
    no_div = t.find(r"We have never paid dividends on our common stock and we do not anticipate paying dividends in the foreseeable future\.")
    dividends = [{"published": TENK[2006][1], "quarterly": 0.0, "source": sid[("10-K", 2006)],
                  "note": f"no dividend: '{no_div}' (the FY2006 10-K)"}]
    lq = t.find(r"Our common stock is traded on the Nasdaq Global Select Market under the symbol “FISV\.?”?")
    listings = [{"symbol": "FISV", "exchange": "Nasdaq", "published": TENK[2006][1], "effective": "1986-09-25",
                 "source": sid[("10-K", 2006)], "note": f"Fiserv, Inc. (Nasdaq: FISV): '{lq}' (the FY2006 10-K)"}]
    splits = [{"effective": "1991-07-02", "ratio": 1.5, "label": "three-for-two", "published": None},
              {"effective": "1992-06-01", "ratio": 1.5, "label": "three-for-two", "published": None},
              {"effective": "1993-05-03", "ratio": 1.5, "label": "three-for-two", "published": None},
              {"effective": "1998-06-01", "ratio": 1.5, "label": "three-for-two", "published": None},
              {"effective": "1999-05-03", "ratio": 1.5, "label": "three-for-two", "published": None},
              {"effective": SPLIT_2001, "ratio": 1.5, "label": "three-for-two", "published": TENK[2001][1],
               "note": f"Yahoo's 3:2 of 2001-09-04 ('{split_quote}', the FY2001 annual report): inside the 10-year P/E window. The "
                       "FY2001 annual report restates the earlier years' per-share figures for it; diluted share counts published before "
                       "it are multiplied by 1.5 (the builder checks each against its published count). Yahoo's close times the factors after AS_OF is the price on "
                       "AS_OF's share basis, so the P/E is the P/E as traded"}]
    facts = {
        "_doc": "Point-in-time fact sheet for FISV retrospectives (retro/build_fisv.py): Fiserv, Inc. (Nasdaq: FISV, CIK 798354). Generated by "
                "retro/generators/fisv/gen_fisv.py (2008-2009) from Fiserv's own SEC filings; do not edit by hand.",
        "ticker": "FISV", "sources": sources, "history_vintages": vintages, "restatements": restatements, "prints": prints,
        "eps_guides": eps_guides, "adj_eps_guides": adj_guides, "rev_guides": rev_guides, "withdrawals": [], "guide_words": guide_words,
        "bound_guides": [], "dividends": dividends, "events": [], "company_names": [], "listings": listings, "splits": splits,
        "distributions": [], "rule_t": rule_t,
        "price_basis": "Yahoo FISV, whose factors to 2026 are the three-for-two splits of 1991-1993, 1998-06-01, 1999-05-03 and 2001-09-04 "
                       "and the two-for-one splits of 2013-12-17 and 2018-03-20; the builder multiplies Yahoo's close by the factors after "
                       "AS_OF (the price as traded on AS_OF, every earlier day on AS_OF's share basis) and refuses a date on or after an "
                       "unencoded factor (the 2013 split, for a later range)",
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(R, "checklist_fisv.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(prints)} prints, {len(vintages)} vintages; {sum(map(len, CHECK.values()))} strings for verbatim.py")
    for k, v in rule_t.items():
        print(k, v["values"], v["thresholds"])
    for v in vintages:
        print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
    for p in prints:
        print(p["quarter"], {k: p[k] for k in ("sales_pct", "ps_pct", "internal_pct", "eps_pct", "opm", "opm_bp", "ptm", "ptm_bp", "diluted_shares_m")})


if __name__ == "__main__":
    main()
