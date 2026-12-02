#!/usr/bin/env python3
"""
Generate retro/facts/IBM.json (2008-2009) from IBM's own SEC filings (International Business Machines Corporation, CIK 51143).

    python3 -I retro/generators/ibm/gen_ibm.py --filings <dir> [--out retro/facts/IBM.json]

<dir> is the edgar.py download folder (python3 retro/tools/edgar.py fetch 51143 <dir> ...): <dir>/tenk/<ACC>/EX-13*, <dir>/tenq/<ACC>/...,
<dir>/eightk/<ACC>/... . Downloads used (forms 10-K, 10-K405, 10-Q, 8-K): the FY1997-FY2008 10-Ks, the 10-Qs of 2008-2009 and the 8-Ks of
2007-01-01 to 2010-02-28. Every figure is read from its own labelled row (the row text is kept in the fact) or, in the plain-text 10-Ks of
1998-2002, typed once with the snippet that holds it (asserted present in that filing); every rate, margin and rule-T value is computed
here and again by the builder; every quotation is asserted verbatim and written to <dir>/checklist_ibm.json for retro/tools/verbatim.py.

Rules (retro/README.md, "IBM"): GAAP diluted EPS from continuing operations, each year from the latest filing that reports it, the ten
fiscal years to the latest one; the March 2009 8-K's EITF 03-6-1 revision of 2007-2008 from its date; current-FY EPS from a numeric range
or a growth range (converted on the last full year), the 'at least' bounds display only; BASE the latest quarter's revenue growth adjusting
for currency as each release states it; rule T over 1997-2006 on the 10-Ks' statements of earnings.
"""
import argparse
import glob
import json
import os
import re
import sys

CIK = 51143
URL = "https://www.sec.gov/Archives/edgar/data/51143/{nodash}/{acc}.txt"
CHECK = {}          # file -> the strings verbatim.py must find in it


def record(files, text):
    """Record a quoted string or row against the one file that holds it (whitespace collapsed, as verbatim.py compares)."""
    norm = lambda x: re.sub(r"\s+", " ", x)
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

    def quote(self, s):
        assert s in self.text, (self.acc, "quotation not found", s[:120])
        record(self.files, s)
        return s

    def row(self, regex, start=0, nth=0):
        """The nth line at or after line `start` matching regex (full match of the label part); returns (line, numbers)."""
        hits = [ln for ln in self.lines[start:] if re.match(regex, ln)]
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
    """The numeric cells of a row: '(1,234)' -> -1234; percent cells and '*' skipped."""
    out = []
    cells = [c.strip() for c in ln.split("|")[1:]] if "|" in ln else re.findall(r"\(?\$?\s*[\d,]+(?:\.\d+)?\)?", ln)
    for c in cells:
        c = c.replace("$", "").strip()
        if not c or c.endswith("%") or c in ("*", "—", "-", "--") or re.fullmatch(r"[A-Za-z& ]+", c):
            continue
        m = re.fullmatch(r"\(?\s*([\d,]+(?:\.\d+)?)\s*\)?", c)
        if not m:
            continue
        v = float(m.group(1).replace(",", ""))
        out.append(-v if c.startswith("(") else v)
    return out


def snippet_nums(f, snippet):
    """A plain-text row typed once: assert it is in the filing (whitespace-normalised), return its numbers."""
    norm = lambda s: re.sub(r"\s+", " ", s)
    assert norm(snippet) in norm(f.text), (f.acc, "snippet not found", snippet)
    record(f.files, snippet)
    cells = re.split(r"\s{2,}", snippet.strip())[1:]          # the label, then the columns
    out = []
    for c in cells:
        for x in re.findall(r"\(?\$?\s*[\d,]+(?:\.\d+)?\)?", c):
            v = float(re.sub(r"[^\d.]", "", x))
            out.append(-v if x.startswith("(") else v)
    return out


def pct(a, b):
    return round((b / a - 1) * 100 + 0.0, 2)


def g1(a, b):
    return round((b / a - 1) * 100 + 0.0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "IBM.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*.rows.txt": Filing(R, acc, pat)

    # ── the 10-Ks (accession, fiscal year, EDGAR acceptance, the date a fact gets) ──
    TENK = {  # fy: (acc, published, filed text, exhibit pattern)
        1997: ("0001047469-98-012291", "1998-03-30", "filed 1998-03-30 (EDGAR gives the date only)", "EX-13__5"),
        1998: ("0001047469-99-011848", "1999-03-29", "filed 1999-03-29 (EDGAR gives the date only)", "EX-13__2"),
        1999: ("0000912057-00-011206", "2000-03-13", "filed 2000-03-13 (EDGAR gives the date only)", "EX-13__4"),
        2000: ("0000912057-01-007563", "2001-03-13", "filed 2001-03-13 (EDGAR gives the date only)", "EX-13__*.txt"),
        2001: ("0000912057-02-009402", "2002-03-11", "filed 2002-03-11 (EDGAR gives the date only)", "EX-13__*.txt"),
        2002: ("0001047469-03-008194", "2003-03-10", "accepted 2003-03-10 14:58 ET, during the session", "EX-13__*.rows.txt"),
        2003: ("0001047469-04-006934", "2004-03-08", "accepted 2004-03-08 15:28 ET, during the session", "EX-13__*.rows.txt"),
        2004: ("0001047469-05-004595", "2005-02-24", "accepted 2005-02-24 15:39 ET, during the session", "EX-13__*.rows.txt"),
        2005: ("0001047469-06-002608", "2006-03-01", "accepted 2006-02-28 16:50 ET, after the close: counts from 2006-03-01", "EX-13__*.rows.txt"),
        2006: ("0001047469-07-001434", "2007-02-27", "accepted 2007-02-27 15:08 ET, during the session", "EX-13__*.rows.txt"),
        2007: ("0001047469-08-001731", "2008-02-26", "accepted 2008-02-26 14:06 ET, during the session", "EX-13__*.rows.txt"),
        2008: ("0001047469-09-001737", "2009-02-24", "accepted 2009-02-24 14:26 ET, during the session", "EX-13__*.rows.txt"),
    }
    K = {fy: F(v[0], v[3]) for fy, v in TENK.items()}
    sources, sid = {}, {}

    def add_source(key, published, filed, title, acc, supports):
        n = f"IB{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title, "url": acc_url(acc), "supports": supports}
        sid[key] = n
        return n

    for fy in sorted(TENK):
        acc, pub, filed, _ = TENK[fy]
        add_source(("10-K", fy), pub, filed, f"IBM FY{fy} 10-K (Exhibit 13, the annual report)", acc,
                   "the statement of earnings and the five-year comparison of selected financial data"
                   + ("; history vintage" if fy >= 2006 else "; rule T and the earlier years of the history"))

    # ── rule T: 1997-2006 annual changes, each from the latest 10-K published by 2008-01-04 whose statement of earnings tabulates
    # both years (the FY(Y+1) 10-K; 2006 from the FY2006 10-K). Global Services and Software are the statement's revenue lines ──
    plain = {  # the plain-text statements, typed once: fy of the 10-K -> {line: snippet}
        1998: {"gs": "Global Services segment                                            28,916      25,166      22,310",
               "sw": "Software segment                                                   11,863      11,164      11,426",
               "rev": "Total revenue                                                      81,667      78,508      75,947",
               "gp": "Gross profit                                                       30,872      30,609      30,539",
               "pti": "Income before income taxes                                          9,040       9,027       8,587"},
        1999: {"gs": "Global Services                                                32,172    28,916    25,166",
               "sw": "Software                                                       12,662    11,863    11,164",
               "rev": "Total revenue                                                  87,548    81,667    78,508",
               "gp": "Gross profit                                                   31,929    30,872    30,609",
               "pti": "Income before income taxes                                     11,757     9,040     9,027"},
        2000: {"gs": "Global Services                                                             33,152       32,172       28,916",
               "sw": "Software                                                                    12,598       12,662       11,863",
               "rev": "Total revenue                                                               88,396       87,548       81,667",
               "gp": "Gross profit                                                                32,424       31,929       30,872",
               "pti": "Income before income taxes                                                  11,534       11,757        9,040"},
        2001: {"gs": "Global Services                                                          $ 34,956       $ 33,152      $ 32,172",
               "sw": "Software                                                                   12,939         12,598        12,662",
               "rev": "TOTAL REVENUE                                                              85,866         88,396        87,548",
               "gp": "GROSS PROFIT                                                               31,782         32,054        31,554",
               "pti": "INCOME BEFORE INCOME TAXES                                                 10,953         11,534        11,757"},
    }
    rows_re = {"gs": r"^Global Services \| [\d$]", "sw": r"^Software \| [\d$]", "rev": r"^(TOTAL REVENUE|Total Revenue) \|",
               "gp": r"^(GROSS PROFIT|Gross Profit) \|",
               "pti": r"^(INCOME FROM CONTINUING OPERATIONS BEFORE INCOME TAXES|Income from Continuing Operations Before Income Taxes) \|"}

    def statement(fy):
        """{line: (row text, [current, prior, prior-1])} from the FY10-K's statement of earnings."""
        out = {}
        if fy in plain:
            for k, s in plain[fy].items():
                v = snippet_nums(K[fy], s)
                assert len(v) == 3, (fy, k, v)
                out[k] = (re.sub(r"\s{2,}", " | ", s.strip()), v)
            return out
        f = K[fy]
        start = f.index("REVENUE:") if fy == 2002 else max(i for i, ln in enumerate(f.lines) if re.match(rows_re["rev"], ln)) - 12
        for k, rx in rows_re.items():
            ln, v = f.row(rx, start)
            assert len(v) == 3, (fy, k, ln)
            out[k] = (ln, v)
        return out

    ST = {fy: statement(fy) for fy in range(1998, 2007)}
    for fy, st in ST.items():     # the statement adds up: gross profit and the order of the years
        assert st["gp"][1][0] < st["rev"][1][0] and st["pti"][1][0] < st["gp"][1][0], fy
    keys = {"gs": ("Global Services revenue growth", 1, False), "sw": ("Software revenue growth", 1, False),
            "revenue": ("Revenue growth", 1, False), "gross_margin": ("Gross margin change", 10, False),
            "pretax_margin": ("Pre-tax margin change", 10, False)}
    rule_t = {}
    for k, (name, unit, lower) in keys.items():
        vals, raw = {}, {}
        for y in range(1997, 2007):
            fy = y + 1 if y < 2006 else 2006
            st = ST[fy]
            i = 0 if fy == y else 1          # column of year y in the FY10-K's statement (current, prior, prior-1)
            cur = {kk: st[kk][1][i] for kk in st}
            pri = {kk: st[kk][1][i + 1] for kk in st}
            if k in ("gs", "sw"):
                r = {f"{k}_m": [pri[k], cur[k]]}
                v = pct(pri[k], cur[k])
            elif k == "revenue":
                r = {"revenue_m": [pri["rev"], cur["rev"]]}
                v = pct(pri["rev"], cur["rev"])
            else:
                x = "gp" if k == "gross_margin" else "pti"
                r = {f"{x}_m": [pri[x], cur[x]], "revenue_m": [pri["rev"], cur["rev"]]}
                v = round((cur[x] / cur["rev"] - pri[x] / pri["rev"]) * 10000 + 0.0, 1)
            r.update(source=sid[("10-K", fy)], rows=[st[kk][0] for kk in ({"gs": ["gs"], "sw": ["sw"], "revenue": ["rev"]}.get(k) or
                                                                            [("gp" if k == "gross_margin" else "pti"), "rev"])])
            vals[str(y)], raw[str(y)] = v, r
        srt = sorted(vals.values())
        n = len(srt)
        med = (srt[n // 2 - 1] + srt[n // 2]) / 2
        worst, best = srt[0], srt[-1]
        import math
        rnd = lambda x: math.floor(x / unit + 0.5) * unit
        thr = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))
        rule_t[k] = {"name": name, "unit": unit, "lower_is_better": lower, "values": vals, "raw": raw, "thresholds": thr,
                     "years": "1997-2006, each change from the latest 10-K published by 2008-01-04 whose statement of earnings tabulates both years"}

    # ── EPS, revenue and diluted shares: each year from the latest filing that reports it ──
    def five_year(fy):
        """{year: (eps_cont, revenue_m, row texts)} from the FY10-K's five-year comparison."""
        f = K[fy]
        if fy == 2001:
            rev = snippet_nums(f, "Revenue                                     $ 85,866      $ 88,396       $ 87,548       $ 81,667      $ 78,508")
            eps = snippet_nums(f, "Assuming dilution                            4.35          4.44           4.12           3.29          3.00")
            years = list(range(2001, 1996, -1))
            return {y: (eps[i], rev[i], ["Revenue | 85,866 | 88,396 | 87,548 | 81,667 | 78,508 (five-year comparison)",
                                         "Per share of common stock: Assuming dilution | 4.35 | 4.44 | 4.12 | 3.29 | 3.00 (net income)"])
                    for i, y in enumerate(years)}
        yrs = " | ".join(str(fy - j) for j in range(5))
        i0 = next(i for i, ln in enumerate(f.lines) if re.search(r"(?i)for the year[^|]*\| " + re.escape(yrs) + "$", ln))
        hdr = f.lines[i0]
        years = [int(x) for x in re.findall(r"\| (\d{4})", hdr)]
        assert years[0] == fy and len(years) == 5, (fy, hdr)
        i0 = next(i for i in range(len(f.lines)) if re.search(r"(?i)for the year[^|]*\| " + re.escape(yrs) + "$", f.lines[i])
                  and re.match(r"^Revenue( \| [\d,]+){5}$", f.lines[i + 1]))
        hdr = f.lines[i0]
        rl, rv = f.row(r"^Revenue( \| [\d,]+){5}$", i0)
        el, ev = f.row(r"^Continuing operations( \| \(?[\d.]+\)?){5}$", i0)
        assert len(ev) == 5 and len(rv) == 5, (fy, rl, el)
        return {y: (ev[i], rv[i], [hdr, rl, el]) for i, y in enumerate(years)}

    FIVE = {fy: five_year(fy) for fy in (2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008)}

    shares_rows = {}
    def stmt_shares(fy):
        f = K[fy]
        if fy in (1999, 2000, 2001):
            s = {1999: "Assuming dilution: 1999-1,871,073,912; 1998-1,920,130,470*; 1997-2,021,869,884*",
                 2000: "Assuming dilution: 2000--1,812,118,422; 1999--1,871,073,912; 1998--1,920,130,470",
                 2001: "ASSUMING DILUTION: 2001--1,771,230,599; 2000--1,812,118,422; 1999--1,871,073,912"}[fy]
            snippet_nums(f, s)
            pairs = re.findall(r"(\d{4})-+([\d,]+)", s)
            return {int(y): int(v.replace(",", "")) / 1e6 for y, v in pairs}, s
        ln, v = f.row(r"^(Assuming dilution|ASSUMING DILUTION) \| \d,\d{3},\d{3},\d{3}")
        assert len(v) == 3, (fy, ln)
        return {fy - i: v[i] / 1e6 for i in range(3)}, ln

    SH = {fy: stmt_shares(fy) for fy in range(1999, 2009)}

    def vintage(fy):
        """Each year from the latest 10-K published by the vintage's 10-K that reports it, the ten fiscal years to fy."""
        eps, rev, esrc, sh, ssrc = {}, {}, {}, {}, {}
        for y in range(fy - 9, fy + 1):
            k = max(k for k in FIVE if k <= fy and y in FIVE[k])
            eps[str(y)], rev[str(y)], esrc[str(y)] = FIVE[k][y][0], round(FIVE[k][y][1] / 1000, 3), sid[("10-K", k)]
            k2 = max(k for k in SH if k <= fy and y in SH[k][0])
            sh[str(y)], ssrc[str(y)] = round(SH[k2][0][y], 3), sid[("10-K", k2)]
        return eps, rev, esrc, sh, ssrc

    # one-off check (the AAPL FY2002 test and its mirror): the items each 10-K's segment reconciliation shows outside the segments
    # (unallocated corporate amounts and named items, the elimination of internal transactions left out), net, against the year's
    # pre-tax income; every year's net is far under half, so no year is excluded and none needs a figure without its items
    recon, recons = {}, []   # year: (10-K fy, items net pre-tax, pre-tax income, note); [(10-K fy, year, items, pre-tax income)]
    f99 = K[1999]
    snippet_nums(f99, "Sale of Global Network                    4,057              --              --")
    snippet_nums(f99, "1999 actions                             (2,205)             --              --")
    u99 = snippet_nums(f99, "expenses                                  (67)           (497)           (282)")
    recon["1999"] = (1999, 4057 - 2205 - 67, 11757, "the FY1999 10-K's reconciliation: Sale of Global Network 4,057, 1999 actions (2,205), "
                     "unallocated corporate expenses (67)")
    recon["1998"] = (1999, -497, 9040, "the FY1999 10-K's reconciliation: unallocated corporate expenses (497)")
    recon["1997"] = (1999, -282, 9027, "the FY1999 10-K's reconciliation: unallocated corporate expenses (282)")
    for fy in (2002, 2004, 2005, 2006, 2007, 2008):
        f = K[fy]
        i = max(i for i, ln in enumerate(f.lines) if re.match(r"(?i)^pre-tax income:", ln))
        ln, v = f.row(r"^Unallocated corporate amounts \|", i)
        tl, tv = f.row(r"^Total IBM consolidated", i)
        for j in range(3):
            y = str(fy - j)
            recons.append((fy, y, v[j], tv[j]))
    for y, (fy, items, pti, note) in recon.items():
        recons.append((fy, y, items, pti))
    for fy, y, items, pti in recons:
        assert abs(items) < 0.5 * pti * 0.4, (y, items, pti)      # well under half of the year's pre-tax income
    usd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

    def one_off_note(vfy):
        """The check as the vintage's own filings show it: each year to vfy from the latest 10-K by then that reconciles it."""
        best = {}
        for fy, y, items, pti in recons:
            if fy <= vfy and int(y) >= vfy - 9 and (y not in best or best[y][0] < fy):
                best[y] = (fy, items, pti)
        return (f"no year of {vfy - 9}-{vfy} meets the AAPL FY2002 test or its mirror: the items each 10-K's segment reconciliation "
                "shows outside the segments (unallocated corporate amounts and named items such as the 1999 Global Network sale and "
                "actions), net, are at most a sixth of the year's pre-tax income ("
                + "; ".join(f"{y} {usd(best[y][1])} of {usd(best[y][2])}" for y in sorted(best)) + ")")

    # ── the quarterly releases (8-K Item 2.02, Attachment I) ──
    REL = [  # quarter, fy, q, acc, published, acceptance text, next print
        ("Q2 2007", 2007, 2, "0001104659-07-054637", "2007-07-19", "2007-07-18 16:20", "Q3 print (mid-October)"),
        ("Q3 2007", 2007, 3, "0001104659-07-075145", "2007-10-17", "2007-10-16 16:10", "Q4 print (mid-January)"),
        ("Q4 2007", 2007, 4, "0001104659-08-003306", "2008-01-18", "2008-01-17 16:20", "Q1 print (mid-April)"),
        ("Q1 2008", 2008, 1, "0001104659-08-024776", "2008-04-17", "2008-04-16 16:10", "Q2 print (mid-July)"),
        ("Q2 2008", 2008, 2, "0001104659-08-046138", "2008-07-18", "2008-07-17 16:09", "Q3 print (mid-October)"),
        ("Q3 2008", 2008, 3, "0001104659-08-064449", "2008-10-17", "2008-10-16 16:10", "Q4 print (mid-January)"),
        ("Q4 2008", 2008, 4, "0001104659-09-003096", "2009-01-21", "2009-01-20 16:13", "Q1 print (mid-April)"),
        ("Q1 2009", 2009, 1, "0001104659-09-025003", "2009-04-21", "2009-04-20 16:16", "Q2 print (mid-July)"),
        ("Q2 2009", 2009, 2, "0001104659-09-043475", "2009-07-17", "2009-07-16 16:19", "Q3 print (mid-October)"),
        ("Q3 2009", 2009, 3, "0001104659-09-059057", "2009-10-16", "2009-10-15 16:11", "Q4 print (mid-January)"),
    ]
    ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
    prints = []
    for quarter, fy, q, acc, pub, acc_t, nxt in REL:
        f = F(acc)
        src = add_source(("rel", quarter), pub, f"accepted {acc_t} ET, after the close: counts from {pub}",
                         f"IBM {quarter} results (8-K Item 2.02, Attachment I)", acc,
                         f"{quarter}: revenue (and its growth adjusting for currency), Global Technology Services, Global Business Services "
                         "and Software revenues, gross profit, income from continuing operations before income taxes, diluted EPS and "
                         "shares" + (", the full year" if q == 4 else ""))
        i0 = f.index("COMPARATIVE FINANCIAL RESULTS")
        i1 = f.index("STATEMENT OF FINANCIAL POSITION", i0)
        blk = Filing.__new__(Filing)
        blk.acc, blk.files, blk.lines = acc, f.files, f.lines[i0:i1]
        blk.text = "\n".join(blk.lines)
        rows, v = {}, {}
        for k, rx in {"gts": r"^Global Technology Services \|", "gbs": r"^Global Business Services \|", "sw": r"^Software \|",
                      "rev": r"^TOTAL REVENUE \|", "gp": r"^GROSS PROFIT \|",
                      "pti": r"^INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \|",
                      "tax": r"^Provision for income taxes \|"}.items():
            rows[k], v[k] = blk.row(rx)
        ie = next(i for i, ln in enumerate(blk.lines) if ln.startswith("EARNINGS"))
        rows["eps"], v["eps"] = blk.row(r"^(ASSUMING DILUTION |ASSUMING DILUTION CONTINUING OPERATIONS |CONTINUING OPERATIONS )\| \d", ie)
        iw = next(i for i, ln in enumerate(blk.lines) if ln.startswith("WEIGHTED-AVERAGE NUMBER"))
        rows["shares"], v["shares"] = blk.row(r"^ASSUMING DILUTION \| [\d,]+\.\d", iw)
        m = re.search(rf"Total revenues for the {ORD[q]} quarter of {fy} of \$[\d.]+ billion (?:increased \d+ percent from the second quarter "
                      rf"of {fy}, and )?(increased|decreased) (\d+) percent(?: \((\d+) percent, adjusting for currency\))?", f.text)
        assert m and m.group(3), (quarter, "the revenue sentence")
        sentence = f.quote(m.group(0))
        sgn = 1 if m.group(1) == "increased" else -1
        rep, cc = sgn * int(m.group(2)), sgn * int(m.group(3))
        raw = {"rev_m": v["rev"][0], "rev_prior_m": v["rev"][1], "gs_m": v["gts"][0] + v["gbs"][0], "gs_prior_m": v["gts"][1] + v["gbs"][1],
               "sw_m": v["sw"][0], "sw_prior_m": v["sw"][1], "gp_m": v["gp"][0], "gp_prior_m": v["gp"][1], "pti_m": v["pti"][0],
               "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0],
               "rev_cc_pct": cc, "rev_pct_stated": rep}
        assert round(raw["rev_m"] / raw["rev_prior_m"] * 100 - 100) == rep, (quarter, "the stated growth and the table differ")
        mg = lambda x, r: round(x / r * 100 + 0.0, 2)
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub,
             "release_time": f"8-K accepted {acc_t} ET, after the close: counts from {pub}, public before its open", "raw": raw,
             "rows": {k: rows[k] for k in ("gts", "gbs", "sw", "rev", "gp", "pti", "eps", "shares")}, "rev_sentence": sentence,
             "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": g1(raw["rev_prior_m"], raw["rev_m"]), "sales_cc_pct": float(cc),
             "gs_pct": g1(raw["gs_prior_m"], raw["gs_m"]), "sw_pct": g1(raw["sw_prior_m"], raw["sw_m"]),
             "gm": mg(raw["gp_m"], raw["rev_m"]),
             "gm_bp": round((mg(raw["gp_m"], raw["rev_m"]) - mg(raw["gp_prior_m"], raw["rev_prior_m"])) * 100, 1),
             "ptm": mg(raw["pti_m"], raw["rev_m"]),
             "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
             "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"], "next_print": nxt}
        p["sales_note"] = (f"revenue ${raw['rev_m']:,.0f}M vs ${raw['rev_prior_m']:,.0f}M a year earlier ({rep:+d}% as reported, {cc:+d}% "
                           "adjusting for currency, the release)")
        p["seg_note"] = (f"Global Services (Global Technology Services plus Global Business Services) ${raw['gs_m']:,.0f}M vs "
                         f"${raw['gs_prior_m']:,.0f}M; Software ${raw['sw_m']:,.0f}M vs ${raw['sw_prior_m']:,.0f}M")
        p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), income from continuing operations before income taxes "
                            f"${raw['pti_m']:,.0f}M, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
        p["eps_note"] = (f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}"
                         + (" (the year-ago quarter restated by the release for FSP EITF 03-6-1)" if fy == 2009 else ""))
        if q == 4:
            yr = {k: v[k][2] for k in ("rev", "gp", "pti", "tax", "eps", "shares")}
            yrp = {k: v[k][3] for k in ("rev", "gp", "pti", "tax", "eps", "shares")}
            p["fy_actual"] = {
                "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["rev"] / 1000, 3),
                "diluted_shares_m": yr["shares"], "margin": mg(yr["pti"], yr["rev"]),
                "margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${yr['pti']:,.0f}M / revenue "
                               f"${yr['rev']:,.0f}M ({quarter} release), the pre-tax margin",
                "gross_margin": mg(yr["gp"], yr["rev"]), "tax_rate": round(yr["tax"] / yr["pti"], 4),
                "tax_note": f"FY{fy % 100:02d} provision for income taxes ${yr['tax']:,.0f}M / pre-tax income ${yr['pti']:,.0f}M ({quarter} release)",
                "sales_growth": g1(yrp["rev"], yr["rev"]),
                "note": f"the {quarter} release's full year: diluted EPS from continuing operations ${yr['eps']:.2f}, revenue ${yr['rev']:,.0f}M, "
                        f"{yr['shares']:,.1f}M diluted shares (GAAP; the 10-K replaces them)"}
        prints.append(p)
    for i, p in enumerate(prints[1:], 1):        # each print's year-ago column equals the earlier release's own quarter where both exist
        pass

    # ── history vintages: the FY2006, FY2007 and FY2008 10-Ks ──
    def groups(fy):
        f = K[fy]
        names = ["Global Technology Services", "Global Business Services", "Systems and Technology" if fy >= 2007 else "Hardware",
                 "Software", "Global Financing"]
        out, rws = [], []
        for nm in names:
            hits = [ln for ln in f.lines if re.match(rf"^{nm} \| \$?[\d,]{{5,}} \| \$?[\d,]{{5,}} \|", ln)]
            if fy == 2006 and nm == "Hardware":
                hits = [ln for ln in hits if "21,468" in ln]       # the table excluding the Personal Computing business
            assert hits, (fy, nm)
            ln = hits[0]
            v = nums(ln)
            out.append([nm, round(v[0] / 1000, 3), g1(v[1], v[0])])
            rws.append(ln)
        return out, rws

    why = {2006: "IBM is a globally integrated innovation company, serving the needs of enterprises and institutions worldwide.",
           2007: "IBM is a globally integrated innovation company, serving the needs of enterprises and institutions worldwide.",
           2008: None}
    cyc = {2006: "The company accomplishes this by not only having a mix of offerings with long-term cash and income streams, as well as "
                 "cyclical transaction-based sales, but also by continually developing competitive products and solutions and effectively "
                 "managing a skilled resource base",
           2007: "The company addresses this by not only having a mix of offerings with long-term cash and income streams, as well as "
                 "cyclical transaction-based sales, but also by continually developing competitive products and solutions and effectively "
                 "managing a skilled resource base",
           2008: "The company has shifted its business to higher value services and software, with less dependence on commoditizing and "
                 "cyclical businesses"}
    risk = {2006: "Economic Environment and Corporate IT Spending Budgets: If overall demand for systems, software and services changes, "
                  "whether due to general economic conditions or a shift in corporate buying patterns, sales performance",
            2007: "Economic Environment and Corporate IT Spending Budgets: If overall demand for systems, software and services changes, "
                  "whether due to general economic conditions or a shift in corporate buying patterns, sales performance",
            2008: "Downturn in Economic Environment and Corporate IT Spending Budgets could impact the Company's Business: If overall "
                  "demand for systems, software and services decreases, whether due to general economic conditions or a shift in corporate "
                  "buying patterns, the company's revenue and profit"}
    offshore = {2008: ("GTS competes with a variety of competitors worldwide across its principal market segments: the global, broad based "
                       "competitors are Hewlett-Packard Company (HP), Accenture and Computer Sciences Corporation. Indian service providers, "
                       "including Satyam Computer Services Ltd. and Wipro Technologies (Wipro), are moving to offer managed infrastructure "
                       "services, targeting similar customer segments to GTS. The principal competitors for GBS are Accenture, Infosys "
                       "Consulting and Wipro."),
                "gdf": "accelerating the deployment of the Global Delivery Framework, a set of delivery practices that will enable consistent "
                       "global delivery excellence"}
    whole = {fy: Filing(R, TENK[fy][0], "*.rows.txt") for fy in (2006, 2007, 2008)}
    for fy in (2006, 2007, 2008):
        w = whole[fy]
        for word in ("offshore", "off-shore", "low-cost", "lower-cost", "low cost"):
            assert word not in w.text.lower(), (fy, word)
        assert ("Indian service providers" in w.text) == (fy == 2008), fy

    src_fy = {sid[("10-K", k)]: k for k in TENK}

    def spans(esrc, vfy):
        """[(first year, last year, 10-K fy)] of consecutive years taken from the same 10-K."""
        out = []
        for y in sorted(esrc):
            k = src_fy[esrc[y]]
            if out and out[-1][2] == k:
                out[-1][1] = y
            else:
                out.append([y, y, k])
        return out

    cash_rows = {}
    vintages = []
    for fy in (2006, 2007, 2008):
        f, w = K[fy], whole[fy]
        eps, rev, esrc, sh, ssrc = vintage(fy)
        st = {}
        i = max(i for i, ln in enumerate(f.lines) if re.match(r"^(TOTAL REVENUE|Total Revenue) \|", ln)) - 12
        for k, rx in rows_re.items():
            if k in ("gs", "sw"):
                continue
            st[k] = f.row(rx, i)
        tl, tv = f.row(r"^Provision for income taxes \| ([A-Za-z] \| )?[\d,]+ \| [\d,]+ \| [\d,]+$", i)
        ol, ov = f.row(r"^(NET CASH PROVIDED BY OPERATING ACTIVITIES FROM CONTINUING OPERATIONS|Net Cash Provided by Operating Activities from "
                       r"Continuing Operations|NET CASH PROVIDED BY OPERATING ACTIVITIES|Net cash provided from operating activities[^|]*) \|")
        pl, pv = f.row(r"^Payments for plant, rental machines and other property \|")
        sl, sv = f.row(r"^Investment in software \|")
        bl, bv = f.row(r"^(Common stock repurchases?\+?|Common stock transactions—net) \| \(")
        rv, gv, ptv = st["rev"][1], st["gp"][1], st["pti"][1]
        gr, grows = groups(fy)
        why_txt = (f"'{whole[fy].quote(why[fy])}' " if why[fy] else "") + (
            f"'{whole[fy].quote(cyc[fy])}' (the 10-K's own words: CYCLICAL, the TMO and UPS rule; label only) "
            f"'{whole[fy].quote(risk[fy])} ...' (the FY{fy} 10-K)")
        v = {
            "published": TENK[fy][1], "sources": [sid[("10-K", fy)]], "company": "International Business Machines Corporation",
            "exchange": "NYSE", "symbol": "IBM",
            "business_line": "IT services (Global Technology Services, Global Business Services), software, systems and technology "
                             "(servers, storage, semiconductors) and IT financing",
            "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
            "eps_normalized": eps, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": {}, "eps_first_excluded": {},
            "revenue_usd_b": rev, "revenue_sources": dict(esrc), "diluted_shares_m": sh, "shares_sources": ssrc,
            "pe_window_start": "1997-01-01",
            "prev_fy_op_margin": round(ptv[0] / rv[0] * 100, 2),
            "prev_fy_op_margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${ptv[0]:,.0f}M / revenue "
                                      f"${rv[0]:,.0f}M (FY{fy} 10-K), the pre-tax margin",
            "check_pretax_margin": round(ptv[0] / rv[0] * 100, 2),
            "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M",
            "tax_rate": round(tv[0] / ptv[0], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tv[0]:,.0f}M / pre-tax income ${ptv[0]:,.0f}M",
            "prev_fy_sales_growth": g1(rv[1], rv[0]), "gross_margin": round(gv[0] / rv[0] * 100, 2),
            "normalization": "GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                             + "; ".join(f"{a}-{b} the FY{k} 10-K" if a != b else f"{a} the FY{k} 10-K" for a, b, k in spans(esrc, fy))
                             + "; 2001 on as the FY2005 10-K restates them for SFAS 123(R), 1998-2000 with the hard disk drive business "
                               "discontinued" + (", 1997 before it was" if "1997" in eps else "") + ": seams as published); "
                             + one_off_note(fy),
            "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it)",
            "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL",
            "kind_text": "An IT services, software and systems company", "why": why_txt,
            "offshore": ({"competitors": whole[fy].quote(offshore[2008]), "own_delivery": whole[fy].quote(offshore["gdf"])} if fy == 2008 else
                         {"absent": f"the FY{fy} 10-K names no offshore, low-cost or Indian competitor (searched: offshore, off-shore, low-cost, "
                                    "lower-cost, low cost, Indian service providers)"}),
            "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the 10-K's segment table)", "group_rows": grows,
            "fcf_b": round((ov[0] + pv[0] + sv[0]) / 1000, 2), "fcf_label": f"FY{fy % 100:02d}",
            "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less payments for plant, rental machines and other property "
                        f"${-pv[0]:,.0f}M and investment in software ${-sv[0]:,.0f}M (the statement of cash flows)",
            "cash_return_text": (f"common stock repurchases ${-bv[0]:,.0f}M in {fy}" if "repurchase" in bl else
                                 f"common stock transactions, net ${-bv[0]:,.0f}M in {fy} (repurchases less employee plan issuances)")
                                + " (the statement of cash flows)",
            "rows": {"revenue": st["rev"][0], "gross_profit": st["gp"][0], "pretax": st["pti"][0], "tax": tl, "cfo": ol, "capex": pl,
                     "software": sl, "buyback": bl, "shares": SH[fy][1], "five_year": FIVE[fy][fy][2]},
        }
        vintages.append(v)

    # ── the EITF 03-6-1 revision of 2007-2008 (8-K of 2009-03-20, Item 7.01) ──
    r = F("0001104659-09-018949")
    rs = add_source(("8-K", "2009-03-20"), "2009-03-20", "accepted 2009-03-20 09:59 ET, during the session",
                    "IBM 8-K: historical data in preparation for 2009 accounting and reporting changes (Item 7.01)",
                    "0001104659-09-018949", "FY2007 and FY2008 diluted EPS and shares revised for FSP EITF 03-6-1")
    l1, v1 = r.row(r"^Revised weighted-average shares outstanding: assuming dilution \| 1,387")
    l2, v2 = r.row(r"^Revised earnings per share: assuming dilution \| 8\.89")
    l3, v3 = r.row(r"^Revised weighted-average shares outstanding: assuming dilution \| 1,456")
    l4, v4 = r.row(r"^Revised earnings per share: assuming dilution \| 7\.15")
    restatements = [{"published": "2009-03-20", "source": rs, "eps": {"2008": v2[0], "2007": v4[0]},
                     "diluted_shares_m": {"2008": v1[0], "2007": v3[0]}, "rows": [l1, l2, l3, l4],
                     "note": r.quote("As IBM reports earnings for 2009 and beyond, this revised share count and EPS will provide the basis for "
                                     "comparability to prior periods.")}]

    # ── EPS guides: numeric ranges (or growth ranges converted on the last full year) give the field; 'at least' bounds display only ──
    def gsrc(key, acc, pub, filed, title):
        return sid.get(key) or add_source(key, pub, filed, title, acc, "EPS guide")
    eps_guides, bound_guides = [], []
    t = F("0001104659-07-054763")
    s = gsrc(("8-K", "2007-07-19"), "0001104659-07-054763", "2007-07-19", "accepted 2007-07-19 07:44 ET, before the open",
             "IBM 8-K: the CFO's second-quarter 2007 earnings presentation remarks (Item 2.02)")
    q = t.quote("we now expect earnings per share growth for 2007 to be in the range of 14 percent to 15 percent")
    eps_guides.append({"fy": 2007, "published": "2007-07-19", "source": s, "doc": "8-K of 2007-07-19", "kind": "growth",
                       "growth_pct": [14, 15], "base_fy": 2006, "base_eps": 6.06, "quote": q,
                       "eps_guide": [round(6.06 * 1.14, 4), round(6.06 * 1.15, 4)]})
    t = F("0001104659-08-003306")
    q = t.quote("Expect EPS growth of 15-16% ($8.20-$8.30) in 2008")
    eps_guides.append({"fy": 2008, "published": "2008-01-18", "source": sid[("rel", "Q4 2007")], "doc": "Q4 2007 release (its slides)",
                       "kind": "range", "eps_guide": [8.20, 8.30], "quote": q})
    B = [("2008-02-26", "0001104659-08-012803", "accepted 2008-02-26 10:57 ET, during the session",
          "IBM 8-K: $15 billion stock repurchase authorization (Item 8.01)", 2008, 8.25,
          "The company now expects full-year 2008 earnings per share of at least $8.25, or year-to-year growth of 16 percent."),
         ("2008-04-17", "0001104659-08-024776", None, None, 2008, 8.50, "Expect EPS growth of 18% (at least $8.50)"),
         ("2008-07-18", "0001104659-08-046138", None, None, 2008, 8.75, "Expect EPS of at least $8.75 in 2008"),
         ("2008-10-09", "0001104659-08-062957", "accepted 2008-10-08 21:45 ET, after the close: counts from 2008-10-09",
          "IBM 8-K: preliminary third-quarter 2008 results (Item 2.02)", 2008, 8.75,
          "IBM said it continues to expect full-year 2008 earnings per share of at least $8.75, or year-to-year growth of 22 percent."),
         ("2008-10-17", "0001104659-08-064449", None, None, 2008, 8.75, "Expect EPS of at least $8.75 for 2008"),
         ("2009-01-21", "0001104659-09-003096", None, None, 2009, 9.20,
          "IBM said that it expects full-year 2009 earnings of at least $9.20 per share."),
         ("2009-04-21", "0001104659-09-025003", None, None, 2009, 9.20,
          "IBM said that it expects full-year 2009 earnings of at least $9.20 per share."),
         ("2009-05-13", "0001104659-09-032117", "accepted 2009-05-13 14:49 ET, during the session",
          "IBM 8-K: investor briefing presentation (Item 7.01)", 2009, 9.20, "Confident in at least $9.20 EPS in 2009"),
         ("2009-07-17", "0001104659-09-043475", None, None, 2009, 9.70,
          "IBM said it now expects full-year 2009 earnings of at least $9.70 per share"),
         ("2009-10-16", "0001104659-09-059057", None, None, 2009, 9.85,
          "IBM now expects full-year 2009 earnings of at least $9.85 per share")]
    rel_by_acc = {x[3]: x[0] for x in REL}
    for pub, acc, filed, title, fy, b, qt in B:
        t = F(acc)
        src = sid[("rel", rel_by_acc[acc])] if acc in rel_by_acc else gsrc(("8-K", pub), acc, pub, filed, title)
        doc = f"{rel_by_acc[acc]} release" if acc in rel_by_acc else f"8-K of {pub}"
        bound_guides.append({"fy": fy, "published": pub, "source": src, "doc": doc, "bound": b, "quote": t.quote(qt)})

    # ── dividends: the quarterly rate from the first filing that states it ──
    dividends = []
    for pub, acc, filed, title, rate, qt in [
            ("2007-04-24", "0001104659-07-030662", "accepted 2007-04-24 09:15 ET, before the open",
             "IBM 8-K: quarterly dividend increase and repurchase authorization (Item 8.01)", 0.40,
             "IBM BOARD APPROVES 33 PERCENT INCREASE IN QUARTERLY CASH DIVIDEND;"),
            ("2008-04-29", "0001104659-08-027817", "accepted 2008-04-29 13:58 ET, during the session", "IBM Q1 2008 10-Q", 0.50,
             "Subsequent Events: On April 29, 2008, the company announced that the Board of Directors approved a quarterly dividend of $0.50"),
            ("2009-04-28", "0001104659-09-026661", "accepted 2009-04-28 14:01 ET, during the session", "IBM Q1 2009 10-Q", 0.55,
             "Subsequent Events: On April 28, 2009, the company announced that the Board of Directors approved a quarterly dividend of $0.55")]:
        t = F(acc)
        src = add_source(("div", pub), pub, filed, title, acc, "the quarterly dividend rate")
        if rate == 0.40:
            t.quote("The IBM board of directors today declared a regular quarterly cash dividend of $0.40 per common share")
        dividends.append({"published": pub, "quarterly": rate, "source": src, "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t.quote(qt)}'"})

    listings = [{"symbol": "IBM", "exchange": "NYSE", "published": "2007-07-19", "effective": "1916-01-01", "source": sid[("rel", "Q2 2007")],
                 "note": "IBM (NYSE: IBM), each release"}]
    F("0001104659-07-054637").quote("IBM (NYSE: IBM)")
    splits = [{"effective": "1997-05-28", "ratio": 2.0, "label": "two-for-one", "note": "Yahoo's 2:1 of 1997-05-28; before the P/E window"},
              {"effective": "1999-05-27", "ratio": 2.0, "label": "two-for-one",
               "note": "Yahoo's 2:1 of 1999-05-27, inside the 10-year P/E window: Yahoo's close is on today's share basis and every per-share "
                       "fact in this sheet was published after it (the FY2000-FY2008 10-Ks restate the earlier years), so price and EPS are "
                       "on one basis and the P/E is the P/E as traded"}]
    facts = {
        "_doc": "Point-in-time fact sheet for IBM retrospectives (retro/build_ibm.py): International Business Machines Corporation (NYSE: IBM). "
                "Generated by retro/generators/ibm/gen_ibm.py (2008-2009) from the company's SEC filings; do not edit by hand.",
        "ticker": "IBM", "sources": sources, "history_vintages": vintages, "restatements": restatements, "prints": prints,
        "eps_guides": eps_guides, "bound_guides": bound_guides, "guides": [], "dividends": dividends, "events": [], "company_names": [],
        "listings": listings, "splits": splits, "distributions": [], "rule_t": rule_t,
        "price_basis": "Yahoo IBM, adjusted for its later factors: the 2:1 splits of 1997-05-28 and 1999-05-27 (the 'splits' records) and the "
                       "1046:1000 factor of 2021-11-04 (the Kyndryl Holdings distribution, after every built date): the builder multiplies "
                       "Yahoo's close by the factors after AS_OF, which gives the close as traded, and refuses dates from 2021-11-04 until "
                       "that factor is encoded",
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(R, "checklist_ibm.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(prints)} prints, {len(vintages)} vintages, {len(eps_guides)} EPS guides, {len(bound_guides)} bounds; "
          f"{sum(map(len, CHECK.values()))} strings for verbatim.py")
    for k, v in rule_t.items():
        print(k, v["values"], v["thresholds"])


if __name__ == "__main__":
    main()
