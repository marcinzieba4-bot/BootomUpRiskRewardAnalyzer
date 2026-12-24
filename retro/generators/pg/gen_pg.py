#!/usr/bin/env python3
"""
Generate retro/facts/PG.json (2008-2009) from P&G's own SEC filings (The Procter & Gamble Company, CIK 80424).

    python3 -I retro/generators/pg/gen_pg.py --filings <dir> [--out retro/facts/PG.json]

<dir> is the edgar.py download folder (python3 retro/tools/edgar.py fetch 80424 <dir> ...): <dir>/tenk/<ACC>/EX-13*, <dir>/eightk/<ACC>/...
Downloads used (forms 10-K, 10-K405, 10-K/A, 10-Q, 8-K, 8-K/A): the FY1997-FY2009 10-Ks (the FY2008 10-K/A too) and the 8-Ks and 10-Qs of
2007-01-01 to 2010-01-31. Every figure is read from its own labelled row (the row text is kept in the fact) or, in the plain-text 10-Ks of
FY2004-FY2005, from a sentence asserted present in that filing; every rate, margin and rule-T value is computed here and again by the builder;
every quotation is asserted verbatim and written to <dir>/checklist_pg.json for retro/tools/verbatim.py.

Rules (retro/README.md, "PG"): the fiscal year ends on June 30 (FY2008 is July 2007 to June 2008); diluted EPS (from continuing operations
once a business is discontinued), each year from the latest filing that reports it, at the company's core EPS where a filing on the same
basis prints it (FY2008 and FY2009, excluding the tax reserve adjustments, the Folgers results and gain and the incremental Folgers
restructuring); current-FY EPS the latest numeric range for the year, the figure excluding announced one-offs where a filing gives both
(the ACN rule), else as published; BASE the next quarter's organic sales growth range, else the fiscal year's; the fiscal-year operating
margin change the guided step; rule T over FY1998-FY2007 (the FY2007 10-K's eleven-year summary) and, for the organic measures, the
years the 10-Ks published by 2008-01-04 state (FY2004-FY2007).
"""
import argparse
import glob
import json
import math
import os
import re

CIK = 80424
URL = "https://www.sec.gov/Archives/edgar/data/80424/{nodash}/{acc}.txt"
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


def acc_url(acc):
    return URL.format(nodash=acc.replace("-", ""), acc=acc)


class Filing:
    def __init__(self, root, acc, pattern):
        fs = []
        for sub in ("tenk", "tenq", "eightk", "other"):
            fs += sorted(glob.glob(os.path.join(root, sub, acc, pattern)))
        assert fs, (acc, pattern, "no file")
        self.files = fs
        self.acc = acc
        self.text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in fs)
        self.lines = self.text.split("\n")
        self.ntext = norm(self.text)

    def quote(self, s):
        assert norm(s) in self.ntext, (self.acc, "quotation not found", s[:120])
        record(self.files, s)
        return s

    def row(self, regex, start=0, nth=0, end=None):
        """The nth line in [start, end) matching regex; returns (line, numbers)."""
        hits = [ln for ln in self.lines[start:end] if re.match(regex, ln)]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        ln = hits[nth]
        record(self.files, ln)
        return ln, nums(ln)

    def index(self, s, start=0):
        for i, ln in enumerate(self.lines[start:], start):
            if s in ln:
                return i
        raise AssertionError((self.acc, "marker not found", s))


def nums(ln):
    """The numeric cells of a row (the label skipped): '(1,234)' -> -1234; percent cells, '$' and '—' skipped."""
    out = []
    ln = re.sub(r"\((\d+) \| \)%", r"-\1%", ln)       # '(3 | )%': a negative percent split over two cells
    for c in [c.strip() for c in ln.split("|")[1:]]:
        c = c.replace("$", "").strip()
        if not c or c.endswith("%") or c in ("*", "—", "-", "--") or re.fullmatch(r"[A-Za-z& ]+", c):
            continue
        m = re.fullmatch(r"\(?\s*([\d,]+(?:\.\d+)?)\s*\)?", c)
        if not m:
            continue
        v = float(m.group(1).replace(",", ""))
        out.append(-v if c.startswith("(") else v)
    return out


def pcts(ln):
    """The percent cells of a row: '5%' -> 5, '-3%' -> -3, '+1%' -> 1."""
    return [int(x) for x in re.findall(r"\|\s*([+-]?\d+)\s*%", ln)]


def pct(a, b):
    return round((b / a - 1) * 100 + 0.0, 2)


def g1(a, b):
    return round((b / a - 1) * 100 + 0.0, 1)


def mg(x, r):
    return round(x / r * 100 + 0.0, 2)


WORDS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
NUMW = {v: k for k, v in WORDS.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "PG.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*.rows.txt": Filing(R, acc, pat)
    sources, sid = {}, {}

    def add_source(key, published, filed, title, acc, supports):
        n = f"PG{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title, "url": acc_url(acc), "supports": supports}
        sid[key] = n
        return n

    # ── the 10-Ks: fiscal year -> (accession, the date a fact gets, EDGAR acceptance, exhibit pattern) ──
    TENK = {
        2000: ("0000080424-00-000040", "2000-09-13", "filed 2000-09-13 (EDGAR gives the date only)", "EX-13__*.txt"),
        2001: ("0000950152-01-504449", "2001-09-12", "filed 2001-09-12 (EDGAR gives the date only)", "EX-13__*.txt"),
        2002: ("0000950152-02-006968", "2002-09-13", "accepted 2002-09-12 17:14 ET, after the close: counts from 2002-09-13", "EX-13__*.txt"),
        2003: ("0000950152-03-008195", "2003-09-11", "accepted 2003-09-11 14:50 ET, during the session", "EX-13__*aexv13.txt"),
        2004: ("0000950152-04-006777", "2004-09-09", "accepted 2004-09-09 14:52 ET, during the session", "EX-13__*aexv13.txt"),
        2005: ("0000950152-05-007351", "2005-08-29", "accepted 2005-08-29 15:27 ET, during the session", "EX-13__*aexv13.txt"),
        2006: ("0000950152-06-007291", "2006-08-29", "accepted 2006-08-29 15:05 ET, during the session", "EX-13__*.rows.txt"),
        2007: ("0000950152-07-007152", "2007-08-29", "accepted 2007-08-28 16:38 ET, after the close: counts from 2007-08-29", "EX-13__*.rows.txt"),
        2008: ("0000950152-08-006832", "2008-08-29", "accepted 2008-08-28 16:05 ET, after the close: counts from 2008-08-29", "EX-13__*.rows.txt"),
        2009: ("0001193125-09-175986", "2009-08-17", "accepted 2009-08-14 16:18 ET, after the close: counts from 2009-08-17 (a Monday)",
               "EX-13__*.rows.txt"),
    }
    K = {fy: F(v[0], v[3]) for fy, v in TENK.items()}
    BODY = {fy: F(TENK[fy][0], "*.rows.txt") for fy in (2007, 2008, 2009)}
    for fy in sorted(TENK):
        acc, pub, filed, _ = TENK[fy]
        add_source(("10-K", fy), pub, filed, f"P&G FY{fy} 10-K (Exhibit 13, the annual report)", acc,
                   "the eleven-year financial summary, the statements of earnings and cash flows and the EPS note"
                   + ("; history vintage" if fy >= 2007 else "; diluted shares of earlier years" + ("; rule T (organic measures)"
                                                                                                   if fy in (2005, 2006) else "")))

    # ── the eleven-year financial summaries (FY2007, FY2008, FY2009 10-Ks) ──
    def summary(fy):
        f = K[fy]
        i0 = max(i for i, ln in enumerate(f.lines) if re.search(r"\| %d \| %d \| %d" % (fy, fy - 1, fy - 2), ln) and "1999" in ln)
        hdr = f.lines[i0]
        record(f.files, hdr)
        years = [int(x) for x in re.findall(r"\| (\d{4})", hdr)]
        assert years[0] == fy and len(years) == 11, (fy, hdr)
        rows = {}
        rows["sales"] = f.row(r"(?i)^Net sales \|", i0, end=i0 + 3)
        rows["gm"] = f.row(r"(?i)^Gross margin \|", i0, end=i0 + 4)
        rows["oi"] = f.row(r"(?i)^Operating income \|", i0, end=i0 + 5)
        if fy == 2009:
            j = f.index("Diluted Net Earnings per Common Share:", i0)
            rows["eps"] = f.row(r"^Earnings from continuing operations \|", j, end=j + 2)
        else:
            rows["eps"] = f.row(r"(?i)^Diluted net earnings per common share \|", i0, end=i0 + 12)
        rows["restr"] = f.row(r"(?i)^Restructuring program charges", i0, end=i0 + 20)
        out = {}
        for k, (ln, v) in rows.items():
            if k == "restr":     # the '—' years carry no charge
                v = [0.0 if c.strip() == "—" else nums("x | " + c)[0] for c in ln.split("|")[1:]]
            assert len(v) == 11, (fy, k, ln)
            out[k] = (ln, dict(zip(years, v)))
        foot = f.quote({2007: "Restructuring program charges, on an after-tax basis, totaled $538, $706, $1,475, $688 and $285 for 2003, 2002, "
                              "2001, 2000 and 1999, respectively.",
                        2008: "Restructuring program charges, on an after-tax basis, totaled $538, $706, $1,475, $688 and $285 for 2003, 2002, "
                              "2001, 2000 and 1999, respectively",
                        2009: "Restructuring program charges, on an after-tax basis, totaled $538, $706, $1,475, $688 and $285 for 2003, 2002, "
                              "2001, 2000 and 1999, respectively"}[fy])
        out["restr_at"] = (foot, {2003: 538, 2002: 706, 2001: 1475, 2000: 688, 1999: 285})
        ni_rx = r"(?i)^Net earnings from continuing operations \|" if fy == 2009 else r"(?i)^Net earnings \|"
        out["ni"] = (lambda r: (r[0], dict(zip(years, r[1]))))(f.row(ni_rx, i0, end=i0 + 6))
        out["hdr"] = hdr
        return out

    SUM = {fy: summary(fy) for fy in (2007, 2008, 2009)}

    # ── rule T: FY1998-FY2007 changes from the FY2007 10-K's eleven-year summary (the latest 10-K published by 2008-01-04 reporting both
    # years of each change); the organic measures from the years the 10-Ks published by then state (FY2004-FY2007) ──
    S7 = SUM[2007]
    keys = {"org": ("Organic sales growth", 1, False), "vol": ("Organic volume growth", 1, False),
            "sales": ("Net sales growth", 1, False), "gross_margin": ("Gross margin change", 10, False),
            "op_margin": ("Operating margin change", 10, False)}
    k05 = F(TENK[2005][0], TENK[2005][3])
    k06 = F(TENK[2006][0], TENK[2006][3])
    k07 = K[2007]
    organic = {   # year: (the 10-K's fiscal year, the sentence or row, the value)
        "org": {"2004": (2005, k05.quote("Organic sales increased 8%, well above the Company's target."), 8),
                "2005": (2005, k05.quote("Net sales increased 8% excluding the impact of foreign exchange - above our target of 4% to 6%. "
                                         "Organic sales, which excludes the impacts of acquisition, divestitures and foreign exchange, also "
                                         "increased 8%."), 8),
                "2006": (2007, k07.row(r"^ORGANIC SALES GROWTH \| 7% \| 9%$")[0], 7),
                "2007": (2007, k07.row(r"^ORGANIC SALES GROWTH \| 5% \| 5% \| 6% \| 8% \| 4% \| 8%$")[0], 5)},
        "vol": {"2004": (2005, k05.quote("Excluding the impact of acquisitions and divestitures, primarily Wella, unit volume for the "
                                         "Company increased 10%."), 10),
                "2005": (2006, k06.quote("In 2005, total and organic unit volume both increased 8%."), 8),
                "2006": (2007, k07.quote("Unit volume increased 19%, while organic volume increased 6%."), 6),
                "2007": (2007, k07.quote("Organic volume, which excludes the impact of acquisitions and divestitures, increased 5%."), 5)}}
    for k, d in organic.items():      # each value is the sentence's or row's own figure
        for y, (fy, s, v) in d.items():
            assert (f"{v}%" in s) and (s.count("%") >= 1), (k, y, s)
    rule_t = {}
    for k, (name, unit, lower) in keys.items():
        vals, raw = {}, {}
        if k in organic:
            for y, (fy, s, v) in organic[k].items():
                vals[y] = float(v)
                raw[y] = {"pct": v, "source": sid[("10-K", fy)], "text": s}
            years = "FY2004-FY2007, the years the 10-Ks published by 2008-01-04 state for the company (each from the latest one that does)"
        else:
            for y in range(1998, 2008):
                s0, s1 = S7["sales"][1][y - 1], S7["sales"][1][y]
                if k == "sales":
                    r = {"sales_m": [s0, s1]}
                    v = pct(s0, s1)
                else:
                    x = "gm" if k == "gross_margin" else "oi"
                    r = {f"{x}_m": [S7[x][1][y - 1], S7[x][1][y]], "sales_m": [s0, s1]}
                    v = round((S7[x][1][y] / s1 - S7[x][1][y - 1] / s0) * 10000 + 0.0, 1)
                r.update(source=sid[("10-K", 2007)])
                vals[str(y)], raw[str(y)] = v, r
            raw["rows"] = [S7["hdr"]] + [S7[x][0] for x in ({"sales": ["sales"], "gross_margin": ["gm", "sales"], "op_margin": ["oi", "sales"]}[k])]
            years = "FY1998-FY2007, each change from the FY2007 10-K's eleven-year financial summary (the latest 10-K published by 2008-01-04)"
        srt = sorted(vals.values())
        n = len(srt)
        med = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
        worst, best = srt[0], srt[-1]
        rnd = lambda x: math.floor(x / unit + 0.5) * unit
        thr = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))
        rule_t[k] = {"name": name, "unit": unit, "lower_is_better": lower, "values": vals, "raw": raw, "thresholds": thr, "years": years}

    # ── diluted shares: each year from the latest EPS note that reports it (the 2004 two-for-one split: the builder doubles the counts of
    # the filings published before 2004-06-21, the 'splits' record) ──
    sh_rows = {}

    def eps_note_shares(fy):
        f = K[fy]
        if fy in (2000, 2001, 2002, 2003, 2004, 2005):
            snip = {2000: "common shares outstanding        1,427.2  1,446.8  1,465.5",
                    2001: "shares outstanding               1,405.6     1,427.2     1,446.8",
                    2002: "shares outstanding                   1,404.9   1,405.6   1,427.2",
                    2003: "COMMON SHARES OUTSTANDING                1,401.3      1,404.9      1,405.6",
                    2004: "DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING   2,790.1    2,802.6    2,809.9",
                    2005: "SHARES OUTSTANDING                           2,726.2    2,790.1    2,802.6"}[fy]
            assert snip in f.text, (fy, snip)
            record(f.files, snip)
            v = [float(x.replace(",", "")) for x in re.findall(r"\d,\d{3}\.\d", snip)]
            sh_rows[fy] = "Diluted weighted average common shares outstanding: " + snip.strip()
        else:
            ln, v = f.row(r"^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|")
            sh_rows[fy] = ln
        assert len(v) == 3, (fy, v)
        return {fy - i: v[i] for i in range(3)}

    SH = {fy: eps_note_shares(fy) for fy in TENK}

    # one-off check (the AAPL FY2002 test and its mirror): the restructuring program charges the summaries list (after tax) against each
    # year's net earnings; no year comes near half, so none is excluded, and no filing on the vintage's basis prints a year without them
    def one_off_note(vfy):
        s = SUM[vfy]
        ni = s["ni"][1]
        at = s["restr_at"][1]
        parts, top = [], 0
        for y in sorted(at):
            if vfy - 9 <= y <= vfy:
                assert at[y] < ni[y], (y, at[y], ni[y])          # the AAPL FY2002 test: charges larger than the year's net earnings
                parts.append(f"{y} ${at[y]:,}M of ${ni[y]:,.0f}M")
                top = max(top, at[y] / ni[y])
        return ("no year meets the AAPL FY2002 test or its mirror: the restructuring program charges the summary lists (after tax: "
                + "; ".join(parts) + f") are at most {top * 100:.0f}% of a year's net earnings" + (" from continuing operations" if vfy == 2009 else "")
                + " (FY2001, under the test's 100%), and the figures excluding them were published before the stock option expensing "
                  "restatement, on an earlier basis (the UNP and PEP rule): GAAP stands for every year to FY2007")

    # ── the quarterly releases (8-K Item 2.02, Exhibit 99) ──
    REL = [  # quarter, fy, q, acc, published, acceptance text, period, next print
        ("Q4 FY07", 2007, 4, "0000080424-07-000131", "2007-08-03", "accepted 2007-08-03 08:41 ET, before the open", "April - June 2007",
         "Q1 FY08 print (late October)"),
        ("Q1 FY08", 2008, 1, "0000080424-07-000235", "2007-10-31", "accepted 2007-10-30 16:40 ET, after the close: counts from 2007-10-31",
         "July - September 2007", "Q2 FY08 print (late January)"),
        ("Q2 FY08", 2008, 2, "0000080424-08-000033", "2008-02-01", "accepted 2008-01-31 19:44 ET, after the close: counts from 2008-02-01",
         "October - December 2007", "Q3 FY08 print (late April)"),
        ("Q3 FY08", 2008, 3, "0000080424-08-000049", "2008-04-30", "accepted 2008-04-30 07:58 ET, before the open", "January - March 2008",
         "Q4 FY08 print (early August)"),
        ("Q4 FY08", 2008, 4, "0000080424-08-000072", "2008-08-05", "accepted 2008-08-05 08:22 ET, before the open", "April - June 2008",
         "Q1 FY09 print (late October)"),
        ("Q1 FY09", 2009, 1, "0000080424-08-000106", "2008-10-29", "accepted 2008-10-29 08:12 ET, before the open", "July - September 2008",
         "Q2 FY09 print (late January)"),
        ("Q2 FY09", 2009, 2, "0000080424-09-000008", "2009-01-30", "accepted 2009-01-30 08:29 ET, before the open", "October - December 2008",
         "Q3 FY09 print (late April)"),
        ("Q3 FY09", 2009, 3, "0000080424-09-000022", "2009-04-30", "accepted 2009-04-30 08:10 ET, before the open", "January - March 2009",
         "Q4 FY09 print (early August)"),
        ("Q4 FY09", 2009, 4, "0000080424-09-000038", "2009-08-05", "accepted 2009-08-05 08:21 ET, before the open", "April - June 2009",
         "Q1 FY10 print (late October)"),
        ("Q1 FY10", 2010, 1, "0000080424-09-000080", "2009-10-29", "accepted 2009-10-29 08:03 ET, before the open", "July - September 2009",
         "Q2 FY10 print (late January)"),
    ]
    # the organic sales growth of the quarter: (row regex, column of the quarter's total) in the release's reconciliation
    ORG = {"Q4 FY07": (r"^Organic Sales Growth \| 5%$", 0), "Q1 FY08": (r"^Organic Sales Growth \| 5%$", 0),
           "Q2 FY08": (r"^Organic Sales Growth \| 5% \| 5% \| 8%$", 0), "Q3 FY08": (r"^Organic Sales Growth \| 5% \| 8%$", 0),
           "Q4 FY08": (r"^Organic Sales Growth \| 5% \| 5% \| 10% \| 8%$", 0), "Q1 FY09": (r"^Total P&G \| 9% \| -5% \| 1% \| 5%$", 3),
           "Q2 FY09": (r"^Total P&G \| -3% \| -5% \| 0% \| 2%$", 3), "Q3 FY09": (r"^Total P&G \| -8% \| -9% \| 0% \| 1%$", 3),
           "Q4 FY09": (r"^Total P&G \(Apr - Jun ’09\) \| -11% \| 9% \| 1% \| -1%$", 3), "Q1 FY10": (r"^Total P&G \| -6% \| 7% \| 1% \| 2%$", 3)}
    # the quarter's header line before the organic row (the reconciliation names its quarter): asserted
    ORG_HDR = {"Q4 FY07": "The reconciliation of reported sales growth to organic sales in the April - June 2007 quarter:",
               "Q1 FY08": "The reconciliation of reported sales growth to organic sales in the July - September 2007 quarter:",
               "Q2 FY08": "The reconciliation of reported sales growth to organic sales in the October-December 2007 quarter:",
               "Q3 FY08": "The reconciliation of reported net sales growth to organic sales in the January - March 2008 quarter:",
               "Q4 FY08": "Apr - Jun | FY 2008 | Apr - Jun | FY 2008",
               "Q1 FY09": "Jul - Sep | Total Sales Growth | Foreign Exchange Impact | Acquisition/ Divestiture Impact | Organic Sales Growth",
               "Q2 FY09": "The reconciliation of reported sales growth to organic sales in the October – December quarter is as follows:",
               "Q3 FY09": None, "Q4 FY09": None,
               "Q1 FY10": "The reconciliation of reported sales growth to organic sales for the July - September quarter is as follows:"}
    prints = []
    for quarter, fy, q, acc, pub, acc_t, period, nxt in REL:
        f = F(acc, "EX-99*.rows.txt")
        src = add_source(("rel", quarter), pub, acc_t, f"P&G {quarter} results ({period}; 8-K Item 2.02, Exhibit 99)", acc,
                         f"{quarter}: net sales, organic sales growth and organic volume, gross margin, operating income, diluted EPS and "
                         "shares" + (", the fiscal year" if q == 4 else "") + "; the guidance paragraphs")
        i0 = max(i for i, ln in enumerate(f.lines) if re.match(r"^NET SALES \|", ln))
        rows, v = {}, {}
        for k, rx in {"sales": r"^NET SALES \|", "gm": r"^GROSS MARGIN \| \$?\s?[\d,]{5,}", "oi": r"^OPERATING INCOME \|",
                      "ebt": r"^EARNINGS (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \| \$?\s?[\d,]{5,}",
                      "tax": r"^INCOME TAXES \|", "shares": r"^AVERAGE DILUTED SHARES OUTSTANDING \|"}.items():
            rows[k], v[k] = f.row(rx, i0 - 3)
        cont = fy >= 2010 or (fy, q) >= (2009, 2)       # from the Q2 FY09 release the statements show continuing operations
        rows["eps"], v["eps"] = f.row(r"^DILUTED NET EARNINGS - CONTINUING OPERATIONS \|" if cont else r"^DILUTED NET EARNINGS \|", i0)
        if cont:
            rows["eps_total"], v["eps_total"] = f.row(r"^DILUTED NET EARNINGS \|", i0)
        assert (q == 1 and len(v["sales"]) == 2) or len(v["sales"]) == 4, (quarter, rows["sales"])
        # organic sales growth: the reconciliation's own row and column for the quarter's total
        rx, col = ORG[quarter]
        if ORG_HDR[quarter]:
            f.quote(ORG_HDR[quarter])
        org_row, _ = f.row(rx)
        org = pcts(org_row)[col]
        # organic volume: the first sales information table's 'Total Company' row (the quarter), its second column (volume without
        # acquisitions and divestitures); the net sales growth column asserted against the statements
        ivol = max(i for i, ln in enumerate(f.lines) if re.search(r"(?i)^(OCTOBER|JANUARY|APRIL|JULY|OND|JFM|AMJ|JAS).*NET SALES INFORMATION|"
                                                                    r"^(Volume|Volume With) ", ln) and i < i0 + 200) if False else None
        vrows = [ln for ln in f.lines if re.match(r"^(TOTAL COMPANY|Total Company)( \| [+-]?\d+%){6}$", ln)]
        assert vrows, (quarter, "the sales information table")
        vol_row = vrows[0]
        record(f.files, vol_row)
        vp = pcts(vol_row)
        vol = vp[1]
        rep = vp[5]
        assert round(v["sales"][0] / v["sales"][1] * 100 - 100) == rep, (quarter, "the table's net sales growth and the statements differ")
        hdr = f.lines[f.lines.index(vol_row) - 14: f.lines.index(vol_row)]
        assert any("Divestitures" in h or "Divestitures |" in h for h in hdr), (quarter, "the volume columns")
        raw = {"sales_m": v["sales"][0], "sales_prior_m": v["sales"][1], "gm_m": v["gm"][0], "gm_prior_m": v["gm"][1],
               "oi_m": v["oi"][0], "oi_prior_m": v["oi"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
               "dil_sh_m": v["shares"][0], "org_pct": org, "vol_pct": vol, "sales_pct_stated": rep}
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "period": period,
             "release_time": (f"8-K {acc_t}" if "after the close" in acc_t else f"8-K {acc_t}: public before that day's open"),
             "raw": raw, "rows": {**rows, "organic": org_row, "volume": vol_row},
             "sales_b": round(raw["sales_m"] / 1000, 3), "sales_pct": g1(raw["sales_prior_m"], raw["sales_m"]),
             "org_pct": float(org), "vol_pct": float(vol),
             "gm": mg(raw["gm_m"], raw["sales_m"]),
             "gm_bp": round((mg(raw["gm_m"], raw["sales_m"]) - mg(raw["gm_prior_m"], raw["sales_prior_m"])) * 100, 1),
             "opm": mg(raw["oi_m"], raw["sales_m"]),
             "opm_bp": round((mg(raw["oi_m"], raw["sales_m"]) - mg(raw["oi_prior_m"], raw["sales_prior_m"])) * 100, 1),
             "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"], "next_print": nxt}
        p["sales_note"] = (f"net sales ${raw['sales_m']:,.0f}M vs ${raw['sales_prior_m']:,.0f}M a year earlier ({rep:+d}% as reported, the "
                           f"release's table)" + ("; continuing operations, the year-ago quarter as the release restates it" if cont else ""))
        p["org_note"] = f"organic sales {org:+d}% and organic volume {vol:+d}% (the release's reconciliation and sales information table)"
        p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), operating income ${raw['oi_m']:,.0f}M, a {p['opm']:.2f}% "
                            f"operating margin ({p['opm_bp']:+.0f}bp)")
        p["eps_note"] = (f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}" + (
            f" from continuing operations (diluted net ${v['eps_total'][0]:.2f} vs ${v['eps_total'][1]:.2f} with discontinued operations)"
            if cont else ""))
        if q == 4:
            yr = {k: v[k][2] for k in ("sales", "gm", "oi", "ebt", "tax", "eps", "shares")}
            yrp = {k: v[k][3] for k in ("sales", "gm", "oi", "ebt", "tax", "eps", "shares")}
            p["fy_actual"] = {
                "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "eps_gaap": yr["eps"],
                "revenue_usd_b": round(yr["sales"] / 1000, 3), "diluted_shares_m": yr["shares"], "margin": mg(yr["oi"], yr["sales"]),
                "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
                "pretax_margin": mg(yr["ebt"], yr["sales"]),
                "pretax_note": f"FY{fy % 100:02d} earnings before income taxes ${yr['ebt']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
                "gross_margin": mg(yr["gm"], yr["sales"]), "tax_rate": round(yr["tax"] / yr["ebt"], 4),
                "tax_note": f"FY{fy % 100:02d} income taxes ${yr['tax']:,.0f}M / earnings before income taxes ${yr['ebt']:,.0f}M ({quarter} release)",
                "sales_growth": g1(yrp["sales"], yr["sales"]),
                "note": (f"the {quarter} release's fiscal year: diluted EPS ${yr['eps']:.2f}, net sales ${yr['sales']:,.0f}M, "
                         f"{yr['shares']:,.1f}M diluted shares (GAAP; the 10-K replaces them)")}
        prints.append(p)

    # the Q4 FY09 release's core EPS: FY2009 $3.67 (the history's figure, the ACN rule) and FY2008 $3.41 (from its date: a restatement)
    f = F("0000080424-09-000038", "EX-99*.rows.txt")
    hdr = f.quote("AMJ 08 | AMJ 09 | FY 2008 | FY 2009")
    lns = {k: f.row(rx)[0] for k, rx in {"dil": r"^Diluted Net Earnings \| 0\.92 \| 0\.80 \| 3\.64 \| 4\.26$",
                                          "fol": r"^Folgers Results and Gain on the Folgers Transaction \|",
                                          "cont": r"^Diluted Net Earnings - Continuing Operations Per Share \|",
                                          "tax": r"^Significant Adjustments to Tax Reserves \|",
                                          "res": r"^Incremental Folgers-related Restructuring Charges \|",
                                          "rnd": r"^Rounding Impacts \|", "core": r"^Core EPS \| 0\.78"}.items()}
    core = nums(lns["core"])
    assert core == [0.78, 0.83, 3.41, 3.67], core
    core_def = f.quote("Core EPS: This is a measure of the Company’s earnings per share excluding the net tax benefits from a number of "
                       "significant adjustments to tax reserves during fiscal year 2008 and the net impact from the sale of the Folgers business.")
    q4 = prints[[p["quarter"] for p in prints].index("Q4 FY09")]
    q4["fy_actual"].update(eps=3.67, eps_gaap=3.58, note=(
        "the Q4 FY09 release's fiscal year: core EPS $3.67 (the company's figure excluding the Folgers gain and results and the incremental "
        "Folgers-related restructuring, the ACN rule; diluted EPS from continuing operations $3.58, diluted net $4.26), net sales $79,029M, "
        "3,154.1M diluted shares (the 10-K replaces them)"), core_rows=[hdr] + list(lns.values()))
    restatements = [{"published": "2009-08-05", "source": q4["source"], "eps": {"2008": 3.41}, "revenue_usd_b": {"2008": 81.748},
                     "rows": [hdr] + list(lns.values()) + [q4["rows"]["sales"]],
                     "why": ("FY08 core EPS $3.41 (excluding $0.14 of significant tax reserve adjustments and the Folgers results; diluted EPS "
                             "from continuing operations $3.56) and its net sales from continuing operations $81,748M, as the Q4 FY09 "
                             "release first prints them, until the FY2009 10-K"), "note": core_def}]
    # the 8-K of 2009-09-10 first prints FY2009 core EPS without the pharmaceuticals business (to be discontinued): $3.47
    f9 = F("0000080424-09-000049", "EX-99*.rows.txt")
    s9 = add_source(("8-K", "2009-09-10"), "2009-09-10", "accepted 2009-09-10 09:09 ET, before the open",
                    "P&G 8-K: fiscal 2010 and July - September quarter outlook, an investor conference (Item 7.01)", "0000080424-09-000049",
                    "FY2010 EPS (diluted and core) and organic sales guidance; FY2009 core EPS without the pharmaceuticals business")
    l9 = f9.row(r"^Core Earnings Per Share \| \$3\.47 \| \$3\.44 to \$3\.59$")[0]
    restatements.append({"published": "2009-09-10", "source": s9, "eps": {"2009": 3.47}, "rows": [l9],
                         "why": ("FY09 core EPS $3.47 without the pharmaceuticals business (to be reported as a discontinued operation), as "
                                 "the 8-K of 2009-09-10 first prints it; earlier years keep the business (a seam); net sales unchanged, no "
                                 "filing restating the year's sales by that date"),
                         "note": f9.quote("P&G stated it plans to report financial results for the Pharmaceutical business as a Discontinued "
                                          "Operation beginning with the July – September quarter, which will include a restatement of prior "
                                          "year results.")})

    # ── history vintages: the FY2007, FY2008 and FY2009 10-Ks ──
    def groups(fy):
        f = K[fy]
        i = f.index("Global Segment Results")
        out, rws = [], []
        for ln in f.lines[i:i + 40]:
            m = re.match(r"^([A-Z][A-Z ,]+?)\s?(\(1\))? \| %d \| ([\d,]+) \|" % fy, ln)
            if m and not m.group(1).startswith(("CORPORATE", "TOTAL")):
                nxt = f.lines[f.lines.index(ln) + 1]
                assert nxt.startswith(f"{fy - 1} | "), (fy, nxt)
                cur = nums(ln)[1]
                pc = nxt.split("|")[1].strip()
                pri = None if pc == "—" else nums(nxt)[0]       # the year-ago line: its first cell is the segment's net sales
                record(f.files, ln)
                record(f.files, nxt)
                out.append([m.group(1).title().replace(" And ", " and "), round(cur / 1000, 3), (g1(pri, cur) if pri else None)])
                rws += [ln, nxt]
        return out, rws

    vintages = []
    business = {2007: "consumer products: Beauty, Health Care, Fabric Care and Home Care, Baby Care and Family Care, Snacks, Coffee and Pet "
                      "Care, Blades and Razors, Duracell and Braun",
                2008: "consumer products: Beauty, Grooming, Health Care, Snacks, Coffee and Pet Care, Fabric Care and Home Care, Baby Care "
                      "and Family Care",
                2009: "consumer products: Beauty, Grooming, Health Care, Snacks and Pet Care, Fabric Care and Home Care, Baby Care and Family "
                      "Care (the coffee business separated in November 2008)"}
    for fy in (2007, 2008, 2009):
        f, b = K[fy], BODY[fy]
        s = SUM[fy]
        yrs = list(range(fy - 9, fy + 1))
        eps = {str(y): s["eps"][1][y] for y in yrs}
        eps_gaap = dict(eps)
        esrc = {str(y): sid[("10-K", fy)] for y in yrs}
        norm_note = ""
        if fy == 2009:      # the Q4 FY09 release's core figures for FY2008 and FY2009, on the 10-K's continuing basis (the ACN rule)
            eps.update({"2008": 3.41, "2009": 3.67})
            esrc.update({"2008": q4["source"], "2009": q4["source"]})
            norm_note = ("; FY08 $3.41 and FY09 $3.67 are the company's core EPS (the Q4 FY09 release: continuing $3.56 and $3.58 less "
                         "$0.14 of significant tax reserve adjustments in FY2008, plus $0.09 of incremental Folgers-related restructuring "
                         "in FY2009)")
        rev = {str(y): round(s["sales"][1][y] / 1000, 3) for y in yrs}
        sh, ssrc = {}, {}
        for y in yrs:
            k = max(k for k in SH if k <= fy and y in SH[k])
            sh[str(y)], ssrc[str(y)] = SH[k][y], sid[("10-K", k)]
        st = {}
        i = max(i for i, ln in enumerate(f.lines) if re.match(r"^NET SALES \| [\d,]+ \| [\d,]+ \| [\d,]+$", ln))
        for k, rx in {"sales": r"^NET SALES \|", "oi": r"^OPERATING INCOME \|", "cogs": r"^Cost of products sold \|",
                      "ebt": r"^EARNINGS (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \|",
                      "tax": r"^Income taxes( on continuing operations)? \|"}.items():
            st[k] = f.row(rx, i, end=i + 12)
        ol, ov = f.row(r"^TOTAL OPERATING ACTIVITIES \|")
        ic = f.index(ol)
        cl, cv = f.row(r"^Capital expenditures \|", ic, end=ic + 4)
        tl, tv = f.row(r"^Treasury (stock )?purchases \| \([\d,]+\) \| \([\d,]+\) \| \([\d,]+\)$", ic, end=ic + 20)
        sv, ov_, ev, xv, cg = st["sales"][1], st["oi"][1], st["ebt"][1], st["tax"][1], st["cogs"][1]
        gr, grows = groups(fy)
        why1 = b.quote("We are a consumer products company and rely on continued global demand for our brands and products.")
        why2 = b.quote("Our market environment is highly competitive, with global, regional and local competitors.")
        for word in ("cyclical", "cyclicality"):
            assert word not in (b.text + f.text).lower(), (fy, word)
        v = {
            "published": TENK[fy][1], "sources": [sid[("10-K", fy)]], "company": "The Procter & Gamble Company",
            "exchange": "NYSE", "symbol": "PG", "business_line": business[fy],
            "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-06-30" for y in yrs},
            "eps_normalized": eps, "eps_gaap": eps_gaap, "eps_sources": esrc, "eps_excluded": {},
            "revenue_usd_b": rev, "revenue_sources": {str(y): sid[("10-K", fy)] for y in yrs},
            "diluted_shares_m": sh, "shares_sources": ssrc,
            "pe_window_start": "1997-07-01",
            "op_margins": {str(y): mg(s["oi"][1][y], s["sales"][1][y]) for y in yrs},
            "prev_fy_op_margin": mg(ov_[0], sv[0]),
            "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${ov_[0]:,.0f}M / net sales ${sv[0]:,.0f}M (FY{fy} 10-K)",
            "check_pretax_margin": mg(ev[0], sv[0]),
            "check_pretax_note": f"FY{fy % 100:02d} earnings before income taxes ${ev[0]:,.0f}M / net sales ${sv[0]:,.0f}M (FY{fy} 10-K)",
            "tax_rate": round(xv[0] / ev[0], 4),
            "tax_note": f"FY{fy % 100:02d} income taxes ${xv[0]:,.0f}M / earnings before income taxes ${ev[0]:,.0f}M (FY{fy} 10-K)",
            "prev_fy_sales_growth": g1(sv[1], sv[0]), "gross_margin": mg(sv[0] - cg[0], sv[0]),
            "normalization": (("diluted EPS from continuing operations (the coffee business discontinued in every year of the FY2009 10-K's "
                               "summary)" if fy == 2009 else "diluted net EPS (no discontinued operation)")
                              + f", FY{fy - 9}-FY{fy} from the FY{fy} 10-K's eleven-year financial summary (after the 2004 two-for-one split; "
                                "stock option expense restated into every year by the FY2005 10-K)" + norm_note + "; " + one_off_note(fy)),
            "shares_note": ("diluted weighted average common shares, millions (each year from the latest EPS note that reports it; the counts "
                            "of filings before the 2004 two-for-one split doubled)"),
            "margin_signal_name": "Operating margin change", "kind": "DURABLE",
            "kind_text": "A branded consumer products company",
            "why": (f"'{why1}' '{why2}' (the FY{fy} 10-K; no 10-K of FY2007{'' if fy == 2007 else f'-FY{fy}'} calls the business cyclical, so DURABLE, label only)"),
            "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment net sales (the 10-K's segment results)", "group_rows": grows,
            "fcf_b": round((ov[0] + cv[0]) / 1000, 2), "fcf_label": f"FY{fy % 100:02d}",
            "fcf_note": f"total operating activities ${ov[0]:,.0f}M less capital expenditures ${-cv[0]:,.0f}M (the statement of cash flows)",
            "cash_return_text": f"treasury purchases ${-tv[0]:,.0f}M in FY{fy % 100:02d} (the statement of cash flows)",
            "rows": {"summary": [s["hdr"], s["sales"][0], s["gm"][0], s["oi"][0], s["eps"][0], s["restr"][0], s["ni"][0]],
                     "sales": st["sales"][0], "oi": st["oi"][0], "ebt": st["ebt"][0], "tax": st["tax"][0], "cogs": st["cogs"][0],
                     "cfo": ol, "capex": cl, "buyback": tl, "shares": {str(k): sh_rows[k] for k in sorted(set(ssrc.values()) and SH) if k <= fy}},
        }
        vintages.append(v)

    # ── guides (each release's guidance paragraphs and the guidance 8-Ks) ──
    guides = []
    rel = {p["quarter"]: p for p in prints}
    relf = {p["quarter"]: F(dict((x[0], x[3]) for x in REL)[p["quarter"]], "EX-99*.rows.txt") for p in prints}

    def G(kind, src_q, fy, quote, **kw):
        if src_q in rel:
            pub, src, doc, f = rel[src_q]["published"], rel[src_q]["source"], f"{src_q} release", relf[src_q]
        else:
            pub, src, doc, f = src_q
        g = {"kind": kind, "fy": fy, "published": pub, "source": src, "doc": doc, "quote": f.quote(quote), **kw}
        guides.append(g)
        return g

    E8 = {}
    for key, acc, pub, filed, title in [
            ("2008-11-11", "0001193125-08-232224", "2008-11-11", "accepted 2008-11-10 21:34 ET, after the close: counts from 2008-11-11",
             "P&G 8-K: the Folgers gain estimate and fiscal 2009 EPS guidance (Item 7.01)"),
            ("2008-12-11", "0000080424-08-000120", "2008-12-11", "accepted 2008-12-11 08:27 ET, before the open",
             "P&G 8-K: 2008 analyst meeting, guidance confirmed (Item 7.01)"),
            ("2009-05-28", "0000080424-09-000026", "2009-05-28", "accepted 2009-05-28 08:51 ET, before the open",
             "P&G 8-K: fiscal 2010 outlook, an investor conference (Item 7.01)")]:
        s_ = add_source(("8-K", key), pub, filed, title, acc, "EPS and organic sales guidance")
        E8[key] = (pub, s_, f"8-K of {key}", F(acc))
    E8["2009-09-10"] = ("2009-09-10", s9, "8-K of 2009-09-10", F("0000080424-09-000049"))

    # fiscal 2008 (from the Q4 FY07 release)
    G("eps", "Q4 FY07", 2008, "P&G said it expects earnings per share of $3.44 to $3.47 for the fiscal year, an increase of 13% to 14% versus the "
      "prior year.", eps_guide=[3.44, 3.47], basis="GAAP")
    G("fy_org", "Q4 FY07", 2008, "For fiscal year 2008, the company expects organic sales to grow four to six percent, in-line with its long-term "
      "target range.", org_pct=[4, 6])
    G("fy_sales", "Q4 FY07", 2008, "Total sales are expected to increase five to seven percent.", sales_pct=[5, 7])
    G("margin", "Q4 FY07", 2008, "Operating margins are expected to increase by 70 to 100 basis points, and the company estimates its effective "
      "tax rate will be at or slightly above 29% for the fiscal year.", step_bp=[70, 100])
    G("q_org", "Q4 FY07", 2008, "For the July - September quarter, the company expects organic sales to grow four to six percent.",
      quarter="Q1 FY08", org_pct=[4, 6])
    G("eps", "Q1 FY08", 2008, "The company now expects earnings per share to be in the range of $3.46 to $3.49, up 14 to 15 percent versus "
      "the prior year.", eps_guide=[3.46, 3.49], basis="GAAP",
      note=relf["Q1 FY08"].quote("The company also raised its earnings per share outlook by $0.02 for the fiscal year to reflect a one-time tax "
                                 "benefit."))
    G("fy_org", "Q1 FY08", 2008, "For the 2008 fiscal year, the company expects organic sales to grow by four to six percent, in line with its "
      "long term target range.", org_pct=[4, 6])
    G("fy_sales", "Q1 FY08", 2008, "Total sales are expected to increase six to eight percent. This is an increase of one percent versus the "
      "company’s previous guidance range due to the increased foreign exchange outlook.", sales_pct=[6, 8])
    G("margin", "Q1 FY08", 2008, "Operating margins are expected to improve by 50 to 100-basis points driven by lower overhead costs as a percent "
      "of sales and modest gross margin improvement.", step_bp=[50, 100])
    G("q_org", "Q1 FY08", 2008, "For the October - December quarter, organic sales are expected to grow four to six percent.",
      quarter="Q2 FY08", org_pct=[4, 6])
    G("eps", "Q2 FY08", 2008, "The company now expects earnings per share to be in the range of $3.46 to $3.50, up 14 to 15 percent versus the "
      "prior year.", eps_guide=[3.46, 3.50], basis="GAAP")
    G("fy_org", "Q2 FY08", 2008, "For the 2008 fiscal year, the company expects organic sales to grow four to six percent, in-line with its "
      "long-term target range.", org_pct=[4, 6])
    G("fy_sales", "Q2 FY08", 2008, "Total sales are expected to increase seven to nine percent.", sales_pct=[7, 9])
    G("margin", "Q2 FY08", 2008, "Operating margins are expected to improve by 20 to 50-basis points driven by lower overhead costs as a percent "
      "of sales.", step_bp=[20, 50])
    G("q_org", "Q2 FY08", 2008, "For the January–March quarter, organic sales are expected to grow four to six percent.",
      quarter="Q3 FY08", org_pct=[4, 6])
    G("eps", "Q3 FY08", 2008, "P&G now expects earnings per share to be in the range of $3.48 to $3.50 for fiscal year 2008.",
      eps_guide=[3.48, 3.50], basis="GAAP")
    G("fy_org", "Q3 FY08", 2008, "For the 2008 fiscal year, the company expects organic volume and organic sales to both grow approximately five "
      "percent.", org_pct=[5, 5])
    G("fy_sales", "Q3 FY08", 2008, "In total, the company expects all-in net sales to grow approximately nine percent versus the prior fiscal "
      "year.", sales_pct=[9, 9])
    G("margin_words", "Q3 FY08", 2008, "The company now estimates operating margins to improve by 20 or more basis points for the year, as "
      "overhead productivity improvements, pricing and cost savings programs should more than offset the impact of higher materials and energy "
      "costs.", why="a one-sided bound ('20 or more'): the last numeric range stands (the ACN words rule)")
    G("q_org", "Q3 FY08", 2008, "For the April - June quarter, P&G expects organic sales growth of four to six percent.",
      quarter="Q4 FY08", org_pct=[4, 6])
    # fiscal 2009 (from the Q4 FY08 release)
    f8 = relf["Q4 FY08"]
    G("eps", "Q4 FY08", 2009, "Excluding these items, P&G expects Fiscal 2009 adjusted EPS of $3.80 to $3.87 per share, which includes $0.04 of "
      "Folgers dilution.", eps_guide=[3.80, 3.87], basis="adjusted", gaap_guide=[4.18, 4.25],
      gaap_quote=f8.quote("P&G said it expects fiscal year 2009 GAAP EPS of $4.18 to $4.25. This range includes the estimated $0.50 gain from "
                          "the Folgers sale and the $0.12 investment in incremental restructuring, described above."))
    G("fy_org", "Q4 FY08", 2009, "Fiscal year 2009 organic sales are expected to increase four to six percent.", org_pct=[4, 6])
    G("fy_sales", "Q4 FY08", 2009, "Total sales are expected to increase five to seven percent.", sales_pct=[5, 7])
    G("margin", "Q4 FY08", 2009, "The company expects operating margins to be flat versus the previous year.", step_bp=[0, 0],
      note=f8.quote("The incremental restructuring costs will be incurred throughout the fiscal year and are expected to reduce fiscal year "
                    "2009 operating margins by approximately 50-basis points."))
    G("q_org", "Q4 FY08", 2009, "For the July - September quarter, the company expects organic sales to increase four to six percent.",
      quarter="Q1 FY09", org_pct=[4, 6])
    G("eps", "Q1 FY09", 2009, "The Company also widened its earnings per share outlook range to $4.15 to $4.25.", eps_guide=[4.15, 4.25],
      basis="GAAP", note=relf["Q1 FY09"].quote("The company’s outlook includes an estimated $0.50 per share of gain from the Folgers transaction "
                                               "and about $0.12 per share of incremental restructuring charges."))
    G("fy_org", "Q1 FY09", 2009, "For the 2009 fiscal year, the company expects organic sales to grow by four to six percent, in line with its "
      "long term target range and unchanged versus prior guidance.", org_pct=[4, 6])
    G("fy_sales", "Q1 FY09", 2009, "Total sales are expected to increase one to three percent.", sales_pct=[1, 3])
    G("margin_words", "Q1 FY09", 2009, "Operating margin and tax rate guidance was unchanged.",
      why="words: the last numeric figure stands (flat)")
    G("q_org", "Q1 FY09", 2009, "For the October - December quarter, organic sales are expected to grow four to six percent.",
      quarter="Q2 FY09", org_pct=[4, 6])
    G("eps", E8["2008-11-11"], 2009, "Based on the new estimate, the company now expects earnings per share of $1.58 to $1.63 for the October – "
      "December quarter and $4.28 to $4.38 for the 2009 fiscal year.", eps_guide=[4.28, 4.38], basis="GAAP",
      note=E8["2008-11-11"][3].quote("P&G now expects the gain from the Folgers transaction to be approximately $0.63 per share, an increase of "
                                     "$0.13 per share from the previous estimate of $0.50 per share."))
    G("eps", E8["2008-12-11"], 2009, "P&G continues to expect earnings per share of $1.58 to $1.63 for the October-December quarter and $4.28 to "
      "$4.38 for the fiscal year.", eps_guide=[4.28, 4.38], basis="GAAP")
    G("fy_org", E8["2008-12-11"], 2009, "For the fiscal year, the Company expects to deliver organic sales growth in the range of four to six "
      "percent, consistent with previous guidance.", org_pct=[4, 6])
    G("q_words", E8["2008-12-11"], 2009, "P&G expects to grow organic sales for the October – December quarter, but below the four to six percent "
      "growth range estimated previously.", quarter="Q2 FY09", why="words: the last numeric range stands (the ACN words rule)")
    f2 = relf["Q2 FY09"]
    G("eps", "Q2 FY09", 2009, "This approximates the mid-point of the Company’s revised Fiscal 2009 guidance range of $4.20 to $4.35 per share.",
      eps_guide=[4.20, 4.35], basis="GAAP",
      note=f2.quote("The Company also stated that it is comfortable with analysts’ current consensus earnings per share estimate of $4.29."))
    G("fy_org", "Q2 FY09", 2009, "For the 2009 fiscal year, the Company expects organic sales to grow by two to five percent.", org_pct=[2, 5])
    G("fy_sales", "Q2 FY09", 2009, "Total sales growth is expected to be flat to negative four percent.", sales_pct=[-4, 0])
    G("margin", "Q2 FY09", 2009, "Operating margin, which includes the impact of incremental Folgers-related restructuring charges, is expected "
      "to be consistent with the prior fiscal year.", step_bp=[0, 0])
    G("q_org", "Q2 FY09", 2009, "For the January - March quarter, organic sales are expected to grow two to five percent.",
      quarter="Q3 FY09", org_pct=[2, 5])
    G("eps", "Q3 FY09", 2009, "The Company also stated that it is comfortable with analysts’ current consensus earnings per share estimate of "
      "$4.22 with a range of $4.20 to $4.25.", eps_guide=[4.20, 4.25], basis="GAAP")
    G("fy_org", "Q3 FY09", 2009, "For the 2009 fiscal year, the Company expects organic sales to grow by two to three percent.", org_pct=[2, 3])
    G("fy_sales", "Q3 FY09", 2009, "Net sales are expected to be down two to four percent driven primarily by unfavorable foreign exchange of "
      "about five percent.", sales_pct=[-4, -2])
    G("margin", "Q3 FY09", 2009, "Operating margin, which includes about 50 basis points of incremental Folgers-related restructuring charges, "
      "is expected to be consistent with the prior fiscal year.", step_bp=[0, 0])
    f5 = E8["2009-05-28"][3]
    G("eps", E8["2009-05-28"], 2009, "Core EPS Estimates | 3.62 to $3.67 | 3.65 to $3.80", eps_guide=[3.62, 3.67], basis="core",
      gaap_guide=[4.20, 4.25], gaap_quote=f5.quote("Diluted Net Earnings Per Share Estimates | 4.20 to $4.25 | 3.65 to $3.80"))
    # fiscal 2010
    G("eps", E8["2009-05-28"], 2010, "The Company said it expects earnings per share of $3.65 to $3.80 for fiscal 2010.", eps_guide=[3.65, 3.80],
      basis="core", note=f5.quote("This range represents EPS growth of zero to four percent compared to the mid-point of the Company’s fiscal "
                                  "year 2009 Core EPS guidance range of approximately $3.65."))
    G("fy_org", E8["2009-05-28"], 2010, "P&G stated it expects fiscal 2010 organic sales growth of one to three percent driven primarily by market "
      "share growth.", org_pct=[1, 3])
    G("fy_sales", E8["2009-05-28"], 2010, "The Company expects net sales in the range of up one percent to down two percent versus fiscal 2009, "
      "which includes a negative foreign exchange impact of two to three percent.", sales_pct=[-2, 1])
    G("eps", "Q4 FY09", 2010, "P&G reiterated its earnings per share guidance of $3.65 to $3.80 from continuing operations and plans to "
      "re-invest the benefit of improved foreign exchange into long-term growth.", eps_guide=[3.65, 3.80], basis="continuing")
    G("fy_org", "Q4 FY09", 2010, "For fiscal year 2010, P&G confirmed previous guidance for organic sales growth of one to three percent.",
      org_pct=[1, 3])
    G("q_org", "Q4 FY09", 2010, "For the July - September quarter, P&G expects organic sales growth of zero to negative three percent.",
      quarter="Q1 FY10", org_pct=[-3, 0])
    f9q = E8["2009-09-10"][3]
    G("eps", E8["2009-09-10"], 2010, "Core Earnings Per Share | $3.47 | $3.44 to $3.59", eps_guide=[3.44, 3.59], basis="core",
      gaap_guide=[3.99, 4.12],
      gaap_quote=f9q.quote("P&G now expects fiscal 2010 earnings per share in the range of $3.99 to $4.12 per share. This includes a one-time net "
                           "increase in earnings of $0.44 per share from the sale of the Pharmaceutical business, which will be partially offset "
                           "by $0.10 to $0.12 per share of earnings dilution related to the transaction."))
    G("fy_org", E8["2009-09-10"], 2010, "For fiscal year 2010, P&G confirmed previous guidance for organic sales growth of one to three percent.",
      org_pct=[1, 3])
    G("fy_sales", E8["2009-09-10"], 2010, "The Company said it expects net sales in the range of flat to up three percent versus prior year "
      "levels, which includes a foreign exchange impact of zero to minus one percent.", sales_pct=[0, 3])
    G("q_org", E8["2009-09-10"], 2010, "For the July – September quarter, P&G confirmed expectations for organic sales growth of zero to negative "
      "three percent.", quarter="Q1 FY10", org_pct=[-3, 0])
    G("q_org", E8["2009-09-10"], 2010, "For the October – December quarter, P&G said it expects organic sales growth of one to four percent.",
      quarter="Q2 FY10", org_pct=[1, 4])
    f10 = relf["Q1 FY10"]
    G("eps", "Q1 FY10", 2010, "The Company updated its diluted earnings per share guidance to $4.02 to $4.12 and core EPS of $3.47 to $3.59 by "
      "increasing the low end of the previous guidance ranges by $0.03/share.", eps_guide=[3.47, 3.59], basis="core", gaap_guide=[4.02, 4.12])
    G("fy_org", "Q1 FY10", 2010, "For fiscal year 2010, the Company increased the range of expected organic sales growth by one percent to plus "
      "two to four percent.", org_pct=[2, 4])
    G("fy_sales", "Q1 FY10", 2010, "Net sales are expected to be up three to six percent.", sales_pct=[3, 6])
    G("q_org", "Q1 FY10", 2010, "For the October - December quarter, the Company expects organic sales growth of two to five percent.",
      quarter="Q2 FY10", org_pct=[2, 5])
    for g in guides:     # each range's figures are in its own words ('four to six percent', '$3.46 to $3.50', a table row)
        if "org_pct" in g or "sales_pct" in g:
            lo, hi = g.get("org_pct") or g.get("sales_pct")
            t = g["quote"].lower()
            ok = (f"{NUMW.get(abs(lo), lo)}" in t or str(abs(lo)) in t) and (f"{NUMW.get(abs(hi), hi)}" in t or str(abs(hi)) in t
                                                                              or (hi == 0 and ("flat" in t or "zero" in t)))
            assert ok or "approximately" in t, (g["doc"], g["quote"])
        if g["kind"] == "eps":
            assert f"{g['eps_guide'][0]:.2f}" in g["quote"] and f"{g['eps_guide'][1]:.2f}" in g["quote"], (g["doc"], g["quote"])
        if g["kind"] == "margin" and g["step_bp"] != [0, 0]:
            assert str(g["step_bp"][0]) in g["quote"] and str(g["step_bp"][1]) in g["quote"], (g["doc"], g["quote"])

    # ── dividends: the quarterly rate from the first filing that states it ──
    dividends = []
    for pub, acc, filed, rate, qt in [
            ("2007-07-10", "0000080424-07-000114", "accepted 2007-07-10 15:39 ET, during the session", 0.35,
             "declared a quarterly dividend of thirty-five cents ($0.35)"),
            ("2008-04-09", "0000080424-08-000043", "accepted 2008-04-08 16:44 ET, after the close: counts from 2008-04-09", 0.40,
             "declared an increase in the quarterly dividend from thirty-five cents ($0.35) to forty cents ($0.40) per share"),
            ("2009-04-15", "0000080424-09-000020", "accepted 2009-04-14 17:30 ET, after the close: counts from 2009-04-15", 0.44,
             "declared an increase in the quarterly dividend from forty cents ($0.40) to forty-four cents ($0.44) per share")]:
        t = F(acc)
        src = add_source(("div", pub), pub, filed, "P&G 8-K: quarterly dividend declaration (Item 7.01)", acc, "the quarterly dividend rate")
        dividends.append({"published": pub, "quarterly": rate, "source": src, "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t.quote(qt)}'"})

    listings = [{"symbol": "PG", "exchange": "NYSE", "published": "2007-08-03", "effective": "1891-01-01", "source": rel["Q4 FY07"]["source"],
                 "note": "The Procter & Gamble Company (NYSE:PG), each release"}]
    relf["Q4 FY07"].quote("The Procter & Gamble Company (NYSE:PG)")
    splits = [{"effective": "1992-06-15", "ratio": 2.0, "label": "two-for-one", "note": "Yahoo's 2:1 of 1992-06-15; before every fact and the P/E window"},
              {"effective": "1997-09-22", "ratio": 2.0, "label": "two-for-one",
               "note": "Yahoo's 2:1 of 1997-09-22; before every filing the sheet reads and the P/E window's first day"},
              {"effective": "2004-06-21", "ratio": 2.0, "label": "two-for-one",
               "note": "Yahoo's 2:1 of 2004-06-21, inside the 10-year P/E window: Yahoo's close is on today's share basis and every per-share "
                       "figure in this sheet was published after it (the FY2007-FY2009 10-Ks' summaries restate the earlier years), so price "
                       "and EPS are on one basis; the diluted share counts of the FY2000-FY2003 10-Ks, published before it, are doubled by "
                       "the builder"}]
    facts = {
        "_doc": "Point-in-time fact sheet for PG retrospectives (retro/build_pg.py): The Procter & Gamble Company (NYSE: PG). Generated by "
                "retro/generators/pg/gen_pg.py (2008-2009) from the company's SEC filings; do not edit by hand.",
        "ticker": "PG", "fiscal_year_end": "June 30", "sources": sources, "history_vintages": vintages, "restatements": restatements,
        "prints": prints, "guides": guides, "dividends": dividends, "events": [], "company_names": [], "listings": listings,
        "splits": splits, "distributions": [], "rule_t": rule_t,
        "price_basis": "Yahoo PG, split-adjusted: its 2:1 splits of 1992-06-15, 1997-09-22 and 2004-06-21 (the 'splits' records) and no later "
                       "factor, so its close is the close as traded on every date from 2004-06-21; the builder refuses dates after any new "
                       "factor until it is encoded",
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(R, "checklist_pg.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(prints)} prints, {len(vintages)} vintages, {len(guides)} guides; {sum(map(len, CHECK.values()))} strings for verbatim.py")
    for k, v in rule_t.items():
        print(k, v["values"], v["thresholds"])
    for p in prints:
        print(p["quarter"], p["published"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm_bp"], p["opm_bp"], p["eps_q"], p["eps_q_prior"])
    for v in vintages:
        print(v["fy_label"], v["eps_normalized"], v["diluted_shares_m"])


if __name__ == "__main__":
    main()
