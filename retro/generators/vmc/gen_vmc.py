#!/usr/bin/env python3
"""
Generate retro/facts/VMC.json (2008-2009) from Vulcan Materials Company's own SEC filings.

    python3 -I retro/generators/vmc/gen_vmc.py --filings <dir> [--out retro/facts/VMC.json]

Two registrants file Vulcan's history (retro/README.md, "VMC"): Legacy Vulcan Corp. (CIK 103973; named Vulcan Materials Company until
2007-11-16) filed every 10-K to FY2006 and the 8-Ks and 10-Qs to the Q3 2007 release; Vulcan Materials Company (CIK 1396009, formerly
Virginia Holdco, Inc.), the holding company that became its successor issuer under Rule 12g-3 at the Florida Rock mergers of
2007-11-16, filed the 8-K12B of that day and everything after it. Download both with retro/tools/edgar.py into one folder per CIK, then
link both into <dir> (<dir>/tenk/<ACC>, <dir>/eightk/<ACC>, ...):

    python3 retro/tools/edgar.py index 103973 <d1>; python3 retro/tools/edgar.py index 1396009 <d2>
    python3 retro/tools/edgar.py fetch 103973 <d1> --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 103973 <d1> --from 2006-10-01 --to 2008-03-31 --forms 8-K 8-K/A 10-K 10-Q
    python3 retro/tools/edgar.py fetch 1396009 <d2> --from 2007-04-01 --to 2010-03-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 8-K12B
    for s in tenk tenq eightk other; do mkdir -p <dir>/$s; ln -s <d1>/$s/*/ <d2>/$s/*/ <dir>/$s/; done

Every figure is read from its own labelled row (the row text is kept in the fact) or, in the plain-text filings of 1997-2000 and of the
2007 releases, typed once with the snippet that holds it (asserted present in that filing, whitespace collapsed); every rate, margin and
rule-T value is computed here and again by the builder; every quotation is asserted verbatim and written to <dir>/checklist_vmc.json
for retro/tools/verbatim.py.

Rules (retro/README.md, "VMC"): GAAP diluted EPS from continuing operations before cumulative effects, each year from the latest filing
that reports it, the ten fiscal years to the latest one; FY2008 at the Q4 2008 release's $2.08, the year without only the cement goodwill
impairment the FY2008 10-K then books (the ACN rule); current-FY EPS the midpoint of the latest numeric range for the year, a withdrawal
voiding the year's earlier ranges; BASE the latest quarter's net sales growth as reported; rule T over 1997-2006 on the 10-Ks.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{nodash}/{acc}.txt"
OLD, NEW = 103973, 1396009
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
            fs += sorted(f for f in glob.glob(os.path.join(root, sub, acc, pattern)) if not re.search(r"\.(htm|gif|jpg|pdf)$", f))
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
    """A plain-text row typed once (whitespace collapsed): assert it is in the filing, return its n numbers after the label."""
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
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "VMC.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*": Filing(R, acc, pat)
    sources, sid = {}, {}

    def add_source(key, cik, published, filed, title, acc, supports):
        n = f"VM{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title,
                      "url": URL.format(cik=cik, nodash=acc.replace("-", ""), acc=acc), "supports": supports}
        sid[key] = n
        return n

    # ── the 10-Ks (fiscal year: accession, the date a fact gets, EDGAR's acceptance, the registrant) ──
    TENK = {
        1996: ("0000103973-97-000002", "1997-03-26", "filed 1997-03-26 (EDGAR gives the date only)", OLD),
        1997: ("0000950144-98-003404", "1998-03-27", "filed 1998-03-27 (EDGAR gives the date only)", OLD),
        1998: ("0000950144-99-002901", "1999-03-19", "filed 1999-03-19 (EDGAR gives the date only)", OLD),
        1999: ("0000950144-00-003867", "2000-03-28", "filed 2000-03-28 (EDGAR gives the date only)", OLD),
        2000: ("0000103973-01-500033", "2001-07-13", "the 10-K/A (Amendment No. 2) filed 2001-07-13 (EDGAR gives the date only); the "
                                                     "original 10-K of 2001-03-30 prints the same figures", OLD),
        2001: ("0000103973-02-000007", "2002-03-27", "filed 2002-03-27 (EDGAR gives the date only)", OLD),
        2002: ("0000103973-03-000102", "2003-03-28", "accepted 2003-03-28 10:46 ET, during the session", OLD),
        2003: ("0000103973-04-000071", "2004-03-15", "accepted 2004-03-12 18:50 ET, after the close: counts from 2004-03-15", OLD),
        2004: ("0000103973-05-000084", "2005-03-14", "accepted 2005-03-14 12:18 ET, during the session", OLD),
        2005: ("0000950144-06-001597", "2006-02-28", "accepted 2006-02-28 13:46 ET, during the session", OLD),
        2006: ("0000950144-07-001601", "2007-02-27", "accepted 2007-02-26 16:08 ET, after the close: counts from 2007-02-27", OLD),
        2007: ("0000950144-08-001522", "2008-02-29", "accepted 2008-02-29 12:50 ET, during the session", NEW),
        2008: ("0000950144-09-001772", "2009-03-02", "accepted 2009-03-02 15:25 ET, during the session", NEW),
    }
    K = {fy: F(v[0]) for fy, v in TENK.items()}
    # the annual report (Exhibit 13) where the 10-K incorporates it, else the 10-K itself: the statements are read there
    K13 = {fy: (F(v[0], "EX-13*") if glob.glob(os.path.join(R, "tenk", v[0], "EX-13*")) else K[fy]) for fy, v in TENK.items()}
    for fy in sorted(TENK):
        acc, pub, filed, cik = TENK[fy]
        reg = "Vulcan Materials Company (CIK 1396009)" if cik == NEW else "Vulcan Materials Company, now Legacy Vulcan Corp. (CIK 103973)"
        add_source(("10-K", fy), cik, pub, filed, f"Vulcan FY{fy} 10-K{'/A' if fy == 2000 else ''}, {reg}", acc,
                   "the statement of earnings, the selected financial data and the aggregates shipments and pricing"
                   + ("; history vintage" if fy >= 2006 else "; rule T and the earlier years of the history"))

    # ── rule T, 1997-2006 ──
    # aggregates shipments: each 10-K's own year, from its Item 1 sentence (tons, as published: acquisitions in, 'domestic operations'
    # to 1999); growth from consecutive 10-Ks
    TONS = {1996: r"Shipments to customers of all construction aggregates from the Company's domestic operations in 1996 totaled "
                  r"approximately 147 million tons",
            1997: r"Shipments to customers of all construction aggregates from the Company's domestic operations in 1997 totaled "
                  r"approximately 155 million tons",
            1998: r"Shipments to customers of all construction aggregates from the Company's domestic operations in 1998 totaled "
                  r"approximately 165 million tons",
            1999: r"Shipments to customers of all construction aggregates from the Company's domestic operations in 1999 totaled "
                  r"approximately 220 million tons",
            2000: r"Shipments of all construction aggregates totaled approximately 222 million tons in 2000",
            2001: r"Shipments of all construction aggregates totaled approximately 237 million tons in 2001",
            2002: r"Shipments of all construction aggregates totaled approximately 217\.3 million tons in 2002",
            2003: r"Shipments of all construction aggregates totaled approximately 232\.8 million tons in 2003",
            2004: r"Shipments of all construction aggregates totaled approximately 243\.1 million tons in 2004",
            2005: r"Shipments of all construction aggregates totaled approximately 260 million tons in 2005",
            2006: r"Shipments of all construction aggregates totaled approximately 255 million tons in 2006"}
    tons, tons_q = {}, {}
    for y, rx in TONS.items():
        q = K[y].find(rx)
        tons[y] = float(re.search(r"approximately ([\d.]+) million tons", q).group(1))
        tons_q[y] = q
    # the aggregates price change each year, as the latest 10-K published by 2008-01-04 that states it words it (1997-1998 the
    # crushed stone price, 1999 excluding the year's acquisitions; 2003 'up slightly': words, no value)
    PRICE = {1997: (1998, r"The 1997 result reflects a 6% increase in shipments and a 3% rise in the average unit selling price of crushed "
                          r"stone, the segment's principal product\.", 3.0),
             1998: (1998, r"The 1998 results reflect an 8% increase in shipments and a 4% rise in the average unit selling price of crushed "
                          r"stone, the segment's principal product\.", 4.0),
             1999: (2000, r"Excluding the 1999 acquisitions, the 1999 results reflected a 2% increase in shipments and a 3% rise in the "
                          r"average unit selling price of aggregates\.", 3.0),
             2000: (2001, r"Record aggregates shipments of 222 million tons increased 1% over the record 1999 level, while the average unit "
                          r"selling price of aggregates rose 4%\.", 4.0),
             2001: (2002, r"Record aggregates shipments of 237 million tons increased 7% over the record 2000 level, while the average unit "
                          r"selling price of aggregates rose 3%\.", 3.0),
             2002: (2003, r"Aggregates shipments of 217\.3 million tons decreased 8% from the 2001 level, while the average unit selling "
                          r"price increased approximately 2\.5%\.", 2.5),
             2003: (2004, r"Pricing for aggregates was up slightly, but offset by a product mix weighted toward lower-priced products\.", None),
             2004: (2005, r"Pricing for aggregates increased approximately 3%\.", 3.0),
             2005: (2006, r"Pricing for aggregates increased approximately 8%\.", 8.0),
             2006: (2006, r"Aggregates pricing improved approximately 15%\.", 15.0)}
    # the statements: each change from the latest 10-K published by 2008-01-04 whose statement of earnings (the FY1999 annual report's
    # eleven-year summary for 1996) tabulates both years; net sales, gross profit and earnings (from continuing operations) before
    # income taxes, as each filing presents them (Chemicals in to 2001; Performance Chemicals out from the FY2003 10-K, Chloralkali out
    # from the FY2004 10-K: seams as published)
    STMT = {}   # year pair -> (10-K fy, (ns_prev, ns_cur), (gp_prev, gp_cur), (pti_prev, pti_cur), rows)
    f99 = K[1999]
    ns = snip(f99, "Net sales $2,355.8 $1,776.4 $1,678.6 $1,568.9 $1,461.0 $1,253.4", 6)
    gp = snip(f99, "Gross profit on sales 586.5 549.6 479.1 453.5 416.3 268.2", 6)
    pt = snip(f99, "Earnings before income taxes 351.6 374.8 300.5 285.6 258.4 145.9", 6)
    STMT[1997] = (1999, (ns[3], ns[2]), (gp[3], gp[2]), (pt[3], pt[2]),
                  ["Net sales $2,355.8 $1,776.4 $1,678.6 $1,568.9 $1,461.0 $1,253.4 (the FY1999 annual report's summary, millions)",
                   "Gross profit on sales 586.5 549.6 479.1 453.5 416.3 268.2", "Earnings before income taxes 351.6 374.8 300.5 285.6 258.4 145.9"])
    ns = snip(f99, "Net sales ............................................................... $2,355,778 $1,776,434 $1,678,581", 3)
    gp = snip(f99, "Gross profit on sales ................................................... 586,451 549,670 479,128", 3)
    pt = snip(f99, "Earnings before income taxes ............................................ 351,561 374,844 300,501", 3)
    STMT[1998] = (1999, (ns[2] / 1000, ns[1] / 1000), (gp[2] / 1000, gp[1] / 1000), (pt[2] / 1000, pt[1] / 1000),
                  ["Net sales | 2,355,778 | 1,776,434 | 1,678,581", "Gross profit on sales | 586,451 | 549,670 | 479,128",
                   "Earnings before income taxes | 351,561 | 374,844 | 300,501"])
    rx = {"ns": r"^Net sales \| \$?[\d,]{7,}", "gp": r"^Gross profit( on sales)? \| [\d,]{6,}",
          "pt": r"^Earnings (from continuing operations )?before income taxes \| [\d,]{6,}"}
    for y, fy in [(1999, 2000), (2000, 2001), (2001, 2002), (2002, 2003), (2003, 2004), (2004, 2005), (2005, 2006), (2006, 2006)]:
        f = K13[fy]
        rows, v = [], {}
        for k, r in rx.items():
            ln, vv = f.row(r)
            assert len(vv) == 3, (fy, k, ln)
            rows.append(ln)
            v[k] = vv
        i = 0 if fy == y else 1
        STMT[y] = (fy, (v["ns"][i + 1] / 1000, v["ns"][i] / 1000), (v["gp"][i + 1] / 1000, v["gp"][i] / 1000),
                   (v["pt"][i + 1] / 1000, v["pt"][i] / 1000), rows)
    keys = {"agg_volume": ("Aggregates shipments growth", 1, False), "agg_price": ("Aggregates price growth", 1, False),
            "revenue": ("Net sales growth", 1, False), "gross_margin": ("Gross margin change", 10, False),
            "pretax_margin": ("Pre-tax margin change", 10, False)}
    rule_t = {}
    for k, (name, unit, lower) in keys.items():
        vals, raw = {}, {}
        for y in range(1997, 2007):
            if k == "agg_volume":
                r = {"tons_m": [tons[y - 1], tons[y]], "source": [sid[("10-K", y - 1)], sid[("10-K", y)]], "rows": [tons_q[y - 1], tons_q[y]]}
                v = pct(tons[y - 1], tons[y])
            elif k == "agg_price":
                fy, q, val = PRICE[y]
                qt = K[fy].find(q)
                if val is None:
                    raw[str(y)] = {"stated_pct": None, "source": sid[("10-K", fy)], "rows": [qt], "note": "words, no value: left out"}
                    continue
                assert re.search(rf"{val:g}%", qt), (y, qt)
                r = {"stated_pct": val, "source": sid[("10-K", fy)], "rows": [qt]}
                v = val
            else:
                fy, n_, g_, p_, rows = STMT[y]
                if k == "revenue":
                    r = {"revenue_m": [round(n_[0], 3), round(n_[1], 3)]}
                    v = pct(*n_)
                else:
                    x = g_ if k == "gross_margin" else p_
                    r = {("gp_m" if k == "gross_margin" else "pti_m"): [round(x[0], 3), round(x[1], 3)], "revenue_m": [round(n_[0], 3), round(n_[1], 3)]}
                    v = round((x[1] / n_[1] - x[0] / n_[0]) * 10000 + 0.0, 1)
                r.update(source=sid[("10-K", fy)], rows=rows)
            vals[str(y)], raw[str(y)] = v, r
        srt = sorted(v for v in vals.values())
        n = len(srt)
        med = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
        worst, best = srt[0], srt[-1]
        rnd = lambda x: math.floor(x / unit + 0.5) * unit
        thr = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))
        rule_t[k] = {"name": name, "unit": unit, "lower_is_better": lower, "values": vals, "raw": raw, "thresholds": thr,
                     "years": {"agg_volume": "1997-2006, each year's tons from its own 10-K's Item 1 sentence, the change between consecutive 10-Ks",
                               "agg_price": "1997-2006 as the latest 10-K published by 2008-01-04 states each year's change (2003 in words "
                                            "only, left out: nine values)"}.get(k, "1997-2006, each change from the latest 10-K published by "
                                            "2008-01-04 whose statement of earnings (for 1996, the FY1999 annual report's eleven-year summary) "
                                            "tabulates both years")}

    # ── EPS, net sales and diluted shares: each year from the latest filing that reports it ──
    def five(fy):
        """{year: (eps, net sales $M, row text)} from the FY10-K's Item 6 (diluted EPS from continuing operations before cumulative
        effects from the FY2003 10-K on; net earnings per diluted share before it)."""
        f = K[fy]
        i = f.index("Item 6. Selected Financial Data")
        out = {}
        if fy in (2005, 2006, 2007, 2008):
            hl, _ = f.row(r"^\d{4} \| \d{4} \| \d{4} \| \d{4} \| \d{4}$", i)
            years = [int(x) for x in hl.split(" | ")]
            nl, nv = f.row(r"^Net sales \|", i)
            j = f.index("Diluted", i)
            el, ev = f.row(r"^Earnings (\(loss\) )?from continuing operations", j)
            for k_, y in enumerate(years):
                out[y] = (ev[k_], nv[k_], [hl, nl, el])
            return out
        # FY2001-FY2004: the converted rows pack each year's cells into one '|' column
        hl, _ = f.row(r"^\d{4} \| \d{4} \| \d{4} \| \d{4} \| \d{4}$", i)
        years = [int(x) for x in hl.split(" | ")]
        nl = f.row(r"^Net sales (Total revenues )?(Net earnings )?\|", i)[0]
        dl = f.row(r"^(Net earnings per: Basic shares outstanding Diluted shares outstanding|Diluted - per share:)", i)[0]
        cells = [c.strip() for c in nl.split("|")[1:]]
        cells = [c for c in cells if re.search(r"\d", c)]
        dcells = [c.strip() for c in dl.split("|")[1:]]
        assert len(cells) == 5 and len(dcells) == 5, (fy, nl, dl)
        for k_, y in enumerate(years):
            ns_ = float(re.findall(r"[\d,]+\.\s?\d", cells[k_])[0].replace(",", "").replace(" ", ""))
            d = re.findall(r"\(?[\d.]+\)?", dcells[k_].replace("$", ""))
            e = float(d[1] if fy in (2001, 2002) else d[0].strip("()"))      # FY2001-FY2002: basic then diluted; FY2003-FY2004: continuing first
            out[y] = (e, ns_, [hl, nl, dl])
        return out

    FIVE = {fy: five(fy) for fy in (2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008)}
    # the 1997 diluted share count (the FY1999 statement, the latest that reports it) and each statement of earnings' three years
    SH = {}
    s99 = "assuming dilution .................... 102,190 102,177 102,850"
    v = snip(f99, s99, 3)
    SH[1999] = ({1999: v[0] / 1000, 1998: v[1] / 1000, 1997: v[2] / 1000}, s99)
    for fy in range(2000, 2009):
        f = K13[fy]
        ln, vv = f.row(r"^(Weighted-average common shares outstanding, assuming dilution|Average common shares outstanding, assuming "
                       r"dilution) \| [\d,]+")
        assert len(vv) == 3, (fy, ln)
        SH[fy] = ({fy - j: vv[j] / 1000 for j in range(3)}, ln)

    # one-off check (the AAPL FY2002 test and its mirror): the items each 10-K and release lists, after tax, against the year's
    # earnings; the largest of 1997-2007 is 2006's gains (the Bellwood contractual rights $0.15, the ECU earn-out $0.17 and the
    # retrospective accounting change $0.03 a share, the Q4 2007 release), 7% of the year's $4.81
    # ── history vintages: the FY2006, FY2007 and FY2008 10-Ks ──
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

    whole = {fy: K[fy] for fy in (2006, 2007, 2008)}
    cyc = (r"(Our|our) sales and earnings are sensitive to national, regional and local economic conditions and particularly to cyclical "
           r"swings in construction spending\.")
    REL4_08 = "0001157523-09-001029"
    vintages = []
    for fy in (2006, 2007, 2008):
        f = K13[fy]
        eps, rev, esrc, sh, ssrc = {}, {}, {}, {}, {}
        for y in range(fy - 9, fy + 1):
            k = max(k for k in FIVE if k <= fy and y in FIVE[k])
            eps[str(y)], rev[str(y)], esrc[str(y)] = FIVE[k][y][0], round(FIVE[k][y][1] / 1000, 4), sid[("10-K", k)]
            k2 = max(k for k in SH if k <= fy and y in SH[k][0])
            sh[str(y)], ssrc[str(y)] = round(SH[k2][0][y], 3), sid[("10-K", k2)]
        gaap = dict(eps)
        st = {}
        for k_, r_ in {"ns": r"^Net sales \| [\d,]{7,}", "gp": r"^Gross profit \| [\d,]{6,}",
                       "pt": r"^Earnings from continuing operations before income taxes \| [\d,]{6,}",
                       "tax": r"^Total provision for income taxes \| [\d,]{6,}",
                       "cfo": r"^Net cash provided by operating activities \| [\d,]{6,}",
                       "capex": r"^Purchases of property, plant (and|&) equipment \| \(", "buy": r"^Purchases of common stock \| (0|—|\()"}.items():
            st[k_] = f.row(r_)
        ns_, gp_, pt_, tx_ = st["ns"][1], st["gp"][1], st["pt"][1], st["tax"][1]
        note_08 = ""
        if fy == 2008:
            # the FY2008 10-K books an estimated $252.7M pre-tax ($227.6M after tax, $2.07 a diluted share) cement goodwill impairment
            # that the Q4 2008 release (2009-02-10) did not: its statement equals the release's but for that line, so the release's
            # $2.08 is the company's figure for the year without only that one-off (the ACN rule); the 10-K's GAAP $(0.02) in the note
            r4 = F(REL4_08, "EX-99*")
            rl, rv = r4.row(r"^Earnings from continuing operations before income taxes \| 20,831")
            il, iv = f.row(r"^Goodwill impairment \| 252,664")
            assert round(rv[2] - iv[0]) == round(pt_[0]), ("the 10-K's 2008 pre-tax equals the release's less the impairment", rv, iv, pt_)
            el, ev = r4.row(r"^Earnings from continuing operations \| \$ 0\.14", r4.index("Diluted earnings"))
            assert ev[2] == 2.08 and eps["2008"] == -0.02
            imp = f.quote("Earnings (loss) from continuing operations during 2008 includes an after tax goodwill impairment charge of $227.6 "
                          "million, or $2.07 per diluted share, related to our Cement segment in Florida.")
            eps["2008"], esrc["2008"] = 2.08, sid[("rel", "Q4 2008")] if ("rel", "Q4 2008") in sid else None
            sl, sv = r4.row(r"^Assuming dilution \| 111,233")
            sh["2008"], ssrc["2008"] = sv[2] / 1000, None
            note_08 = (f"; FY08 $2.08, the Q4 2008 release's diluted EPS from continuing operations (2009-02-10): the FY2008 10-K's GAAP "
                       f"$(0.02) books the cement goodwill impairment the release did not ('{imp}'), its pre-tax earnings equal to the "
                       f"release's ${rv[2]:,.0f}K less the ${iv[0]:,.0f}K impairment line, so the release's figure is the company's year "
                       "without only that one-off (the ACN rule; GAAP $(0.02) would be a loss, excluded as the latest year), with the "
                       "release's 110.954M diluted shares")
            pre_tax_ex = rv[2]
        else:
            pre_tax_ex = pt_[0]
        why = (f"'{K13[fy].find(r'We operate primarily in the United States and our principal product .{1,3}aggregates.{1,3} is consumed in virtually all types of publicly and privately funded construction\.')}' "
               f"'{K[fy].find(cyc)}' (the FY{fy} 10-K's own words: CYCLICAL, the CAT, TMO and UPS rule; label only)")
        if fy == 2006:
            groups_rows = [f.row(r"^Aggregates \| 2,131\.9")[0], f.row(r"^Asphalt mix \| 500\.2")[0], f.row(r"^Concrete \| 260\.7")[0],
                           f.row(r"^Other \| 148\.3")[0]]
            names = ["Aggregates", "Asphalt mix", "Concrete", "Other"]
            basis = "FY06 net sales by product (the FY2006 10-K's segment note: one reportable segment, Construction Materials)"
        else:
            j = f.index("Segment Financial Disclosure") if fy == 2007 else max(i for i, ln in enumerate(f.lines) if ln.startswith("Intersegment sales | (261.4)")) - 4
            groups_rows = [f.row(r"^Aggregates \| [\d,]+\.\d \|", j)[0], f.row(r"^Asphalt mix and Concrete \| [\d,]+\.\d \|", j)[0],
                           f.row(r"^Cement \| [\d,]+\.\d \|", j)[0]]
            names = ["Aggregates", "Asphalt mix and Concrete", "Cement"]
            basis = f"FY{fy % 100:02d} segment net sales before intersegment eliminations (the FY{fy} 10-K's segment note)"
        groups = []
        for nm, ln in zip(names, groups_rows):
            gv = nums(ln)
            groups.append([nm, round(gv[0] / 1000, 4), g1(gv[1], gv[0]) if len(gv) > 1 and gv[1] else None])
        es = esrc
        norm_txt = ("GAAP diluted EPS from continuing operations before the cumulative effects of accounting changes, each year from the "
                    "latest filing that reports it ("
                    + "; ".join(f"{a_}-{b_} the FY{k} 10-K" if a_ != b_ else f"{a_} the FY{k} 10-K" for a_, b_, k in spans({y: s for y, s in es.items() if s}))
                    + "; to 2000 net earnings per diluted share with the Chemicals business, from 2001 continuing operations without it: "
                      "seams as published; per-share figures on the basis after the 1999 three-for-one split); no year of "
                    f"{fy - 9}-{min(fy, 2007)} meets the AAPL FY2002 test or its mirror (the largest listed items, 2006's gains on the "
                    "Bellwood contractual rights and the ECU earn-out, are about 7% of the year's EPS)" + note_08)
        if fy == 2008:
            esrc["2008"] = "VMREL4_08"
            ssrc["2008"] = "VMREL4_08"
        vint = {
            "published": TENK[fy][1], "sources": [sid[("10-K", fy)]], "company": "Vulcan Materials Company",
            "exchange": "NYSE", "symbol": "VMC",
            "business_line": "construction aggregates (crushed stone, sand and gravel), asphalt mix and ready-mixed concrete"
                             + (", and cement in Florida" if fy >= 2007 else ""),
            "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
            "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc, "eps_excluded": {}, "eps_first_excluded": {},
            "revenue_usd_b": rev, "revenue_sources": {y: s for y, s in es.items()}, "diluted_shares_m": sh, "shares_sources": ssrc,
            "pe_window_start": "1997-01-01",
            "prev_fy_op_margin": round(pre_tax_ex / ns_[0] * 100, 2),
            "prev_fy_op_margin_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes ${pre_tax_ex / 1000:,.1f}M / net sales "
                                      f"${ns_[0] / 1000:,.1f}M" + (" (the Q4 2008 release's, before the impairment)" if fy == 2008 else
                                                                  f" (FY{fy} 10-K)") + ", the pre-tax margin",
            "check_pretax_margin": round(pre_tax_ex / ns_[0] * 100, 2),
            "check_pretax_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes / net sales",
            "tax_rate": round((tx_[0] if fy != 2008 else tx_[0] + 0.0) / pt_[0], 4) if fy != 2008 else round(96722 / 327722, 4),
            "tax_note": (f"FY{fy % 100:02d} total provision for income taxes ${tx_[0] / 1000:,.1f}M / pre-tax earnings ${pt_[0] / 1000:,.1f}M"
                         if fy != 2008 else "FY08 provision for income taxes $96.7M / pre-tax earnings $327.7M (the Q4 2008 release, before the "
                                            "impairment; the 10-K's 102.2% includes it)"),
            "prev_fy_sales_growth": g1(ns_[1], ns_[0]), "gross_margin": round(gp_[0] / ns_[0] * 100, 2),
            "normalization": norm_txt,
            "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it)",
            "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL",
            "kind_text": "A construction aggregates producer", "why": why,
            "groups": groups, "groups_basis": basis, "group_rows": groups_rows,
            "fcf_b": round((st["cfo"][1][0] + st["capex"][1][0]) / 1e6, 3), "fcf_label": f"FY{fy % 100:02d}",
            "fcf_note": f"net cash provided by operating activities ${st['cfo'][1][0] / 1000:,.1f}M less purchases of property, plant and "
                        f"equipment ${-st['capex'][1][0] / 1000:,.1f}M (the statement of cash flows)",
            "cash_return_text": f"purchases of common stock ${-(st['buy'][1][0] if st['buy'][1] else 0) / 1000:,.1f}M in {fy} (the statement of cash flows)",
            "rows": {k_: v_[0] for k_, v_ in st.items()} | {"shares": SH[fy][1]},
        }
        vintages.append(vint)

    # ── the quarterly releases (8-K Item 2.02, Exhibit 99.1; the Q2 2007 release is the 8-K's own document) ──
    REL = [  # quarter, fy, q, acc, cik, published, acceptance, next print
        ("Q2 2007", 2007, 2, "0000103973-07-000205", OLD, "2007-07-31", "2007-07-30 18:34", "Q3 print (late October)"),
        ("Q3 2007", 2007, 3, "0001157523-07-010363", OLD, "2007-10-30", "2007-10-29 18:52", "Q4 print (mid-February)"),
        ("Q4 2007", 2007, 4, "0001157523-08-001380", NEW, "2008-02-14", "2008-02-14 11:43", "Q1 print (early May)"),
        ("Q1 2008", 2008, 1, "0001157523-08-003765", NEW, "2008-05-06", "2008-05-06 09:54", "Q2 print (early August)"),
        ("Q2 2008", 2008, 2, "0001157523-08-006426", NEW, "2008-08-06", "2008-08-05 19:30", "Q3 print (early November)"),
        ("Q3 2008", 2008, 3, "0001157523-08-008938", NEW, "2008-11-06", "2008-11-05 18:33", "Q4 print (mid-February)"),
        ("Q4 2008", 2008, 4, "0001157523-09-001029", NEW, "2009-02-10", "2009-02-09 20:01", "Q1 print (early May)"),
        ("Q1 2009", 2009, 1, "0001157523-09-003374", NEW, "2009-05-05", "2009-05-04 19:33", "Q2 print (early August)"),
        ("Q2 2009", 2009, 2, "0001144204-09-040133", NEW, "2009-08-04", "2009-08-03 20:14", "Q3 print (early November)"),
        ("Q3 2009", 2009, 3, "0001144204-09-056094", NEW, "2009-11-03", "2009-11-03 09:53", "Q4 print (mid-February)"),
    ]
    # the plain-text Q3 2007 release, typed once (each snippet asserted in the filing)
    Q307 = {"ns": ("Net sales $844,938 $848,296 $2,282,943 $2,298,349", 4),
            "gp": ("Gross profit 277,392 272,892 729,820 694,668", 4),
            "pt": ("Earnings from continuing operations before income taxes 206,857 204,363 550,038 536,494", 4),
            "eps": ("Earnings from continuing operations $ 1.47 $ 1.44 $ 3.85 $ 3.63", 4),
            "sh": ("Assuming dilution 97,888 97,679 97,988 100,671", 4),
            "tons": ("Aggregates - tons 63,503 68,873 174,649 195,147", 4),
            "price": ("Aggregates (freight adjusted) (b) $ 9.43 $ 8.42 $ 9.34 $ 8.19", 4)}
    prints = []
    for quarter, fy, q, acc, cik, pub, acc_t, nxt in REL:
        f = F(acc, "EX-99*") if quarter != "Q2 2007" else F(acc, "8-K__*.rows.txt")
        after = acc_t[:10] < pub
        timing = (f"8-K accepted {acc_t} ET, after the close: counts from {pub}" if after else
                  f"8-K accepted {acc_t} ET, during the session: public before that day's close")
        src = add_source(("rel", quarter), cik, pub, timing.replace("8-K ", ""), f"Vulcan {quarter} results (8-K Item 2.02"
                         + (", the release itself" if quarter == "Q2 2007" else ", Exhibit 99.1") + ")", acc,
                         f"{quarter}: net sales, gross profit, earnings from continuing operations before income taxes, diluted EPS and "
                         "shares, aggregates shipments and the freight-adjusted aggregates price" + (", the full year" if q == 4 else ""))
        rows, v = {}, {}
        if quarter == "Q3 2007":
            for k, (s, n) in Q307.items():
                v[k] = snip(f, s, n)
                rows[k] = s
        else:
            for k, r_ in {"ns": r"^Net sales \| \$?\s?[\d,]{6,}", "gp": r"^Gross profit \| \$?\s?[\d,]{6,}",
                          "eps": r"^(Earnings from continuing operations|Continuing operations) \| \$?\s?\(?\d+\.\d\d",
                          "sh": r"^Assuming dilution \| [\d,]+", "tons": r"^Aggregates - tons \| [\d,]+"}.items():
                start = f.index("Diluted earnings (loss) per share") if k == "eps" else 0
                rows[k], v[k] = f.row(r_, start)
            # pre-tax earnings: one row, or a label row followed by the figures (Q1 2008) or by 'before income taxes | ...'
            i = next(i for i, ln in enumerate(f.lines) if re.match(r"^Earnings (\(loss\) )?from continuing operations( before income taxes)?"
                                                                    r"( \|.*)?$", ln) and ("before income taxes" in ln or
                                                                    "before income taxes" in f.lines[i + 1]))
            ln = f.lines[i]
            if "|" not in ln:
                ln2 = f.lines[i + 1]
                record(f.files, ln2)
                record(f.files, ln)
                rows["pt"], v["pt"] = f"{ln} {ln2}", nums("x | " + ln2.split("|", 1)[1]) if ln2.startswith("before") else nums("x | " + ln2.replace(" | ", " | "))
                if not ln2.startswith("before"):
                    v["pt"] = [float(c.replace(",", "").replace("$", "").strip().replace("(", "-").replace(")", "")) for c in ln2.split("|")]
            else:
                record(f.files, ln)
                rows["pt"], v["pt"] = ln, nums(ln)
            pr = [ln for ln in f.lines if re.match(r"^Aggregates \(freight[- ]adjusted\)", ln)]
            if pr:
                record(f.files, pr[0])
                rows["price"], v["price"] = pr[0], nums(pr[0])
            else:
                v["price"] = None
        price_stated = None
        if v["price"] is None:      # the Q2 2007 release states the price change in words only
            price_stated = 14.6
            rows["price"] = f.quote("Aggregates prices increased 14.6 percent from the prior year’s second quarter.")
        raw = {"ns_m": v["ns"][0] / 1000, "ns_prior_m": v["ns"][1] / 1000, "gp_m": v["gp"][0] / 1000, "gp_prior_m": v["gp"][1] / 1000,
               "pti_m": v["pt"][0] / 1000, "pti_prior_m": v["pt"][1] / 1000, "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
               "dil_sh_m": v["sh"][0] / 1000, "tons_k": v["tons"][0], "tons_prior_k": v["tons"][1],
               "price": v["price"][0] if v["price"] else None, "price_prior": v["price"][1] if v["price"] else None,
               "price_pct_stated": price_stated}
        mg = lambda x, r: round(x / r * 100 + 0.0, 2)
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "release_time": timing,
             "raw": raw, "rows": rows,
             "sales_b": round(raw["ns_m"] / 1000, 4), "sales_pct": g1(raw["ns_prior_m"], raw["ns_m"]),
             "vol_pct": g1(raw["tons_prior_k"], raw["tons_k"]),
             "price_pct": price_stated if price_stated is not None else g1(raw["price_prior"], raw["price"]),
             "gm": mg(raw["gp_m"], raw["ns_m"]),
             "gm_bp": round((mg(raw["gp_m"], raw["ns_m"]) - mg(raw["gp_prior_m"], raw["ns_prior_m"])) * 100, 1),
             "ptm": mg(raw["pti_m"], raw["ns_m"]),
             "ptm_bp": round((mg(raw["pti_m"], raw["ns_m"]) - mg(raw["pti_prior_m"], raw["ns_prior_m"])) * 100, 1),
             "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": nxt}
        fr = " (Florida Rock in from 2007-11-16, as published)" if (fy, q) >= (2007, 4) and (fy, q) <= (2008, 3) else ""
        p["sales_note"] = f"net sales ${raw['ns_m']:,.1f}M vs ${raw['ns_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%){fr}"
        p["seg_note"] = (f"aggregates shipments {raw['tons_k'] / 1000:,.1f}M tons vs {raw['tons_prior_k'] / 1000:,.1f}M ({p['vol_pct']:+.1f}%), "
                         + (f"freight-adjusted aggregates price ${raw['price']:.2f} vs ${raw['price_prior']:.2f} ({p['price_pct']:+.1f}%)"
                            if raw["price"] else f"aggregates price {price_stated:+.1f}% (the release's words; no price table)"))
        p["margin_note"] = (f"gross margin {p['gm']:.2f}% of net sales ({p['gm_bp']:+.0f}bp), earnings from continuing operations before "
                            f"income taxes ${raw['pti_m']:,.1f}M, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
        p["eps_note"] = f"diluted from continuing operations ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}".replace("$-", "$-")
        if q == 4:
            yr = {"ns": v["ns"][2], "gp": v["gp"][2], "pt": v["pt"][2], "eps": v["eps"][2], "sh": v["sh"][2]}
            tl, tv = f.row(r"^Provision for income taxes \| ")
            p["fy_actual"] = {
                "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["ns"] / 1e6, 4),
                "diluted_shares_m": yr["sh"] / 1000, "margin": mg(yr["pt"], yr["ns"]),
                "margin_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes ${yr['pt'] / 1000:,.1f}M / net sales "
                               f"${yr['ns'] / 1000:,.1f}M ({quarter} release), the pre-tax margin",
                "gross_margin": mg(yr["gp"], yr["ns"]), "tax_rate": round(tv[2] / yr["pt"], 4),
                "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tv[2] / 1000:,.1f}M / pre-tax earnings ${yr['pt'] / 1000:,.1f}M ({quarter} release)",
                "sales_growth": g1(v["ns"][3], yr["ns"]),
                "note": f"the {quarter} release's full year: diluted EPS from continuing operations ${yr['eps']:.2f}, net sales "
                        f"${yr['ns'] / 1000:,.1f}M, {yr['sh'] / 1000:,.3f}M diluted shares (GAAP; the 10-K replaces them)"}
            p["rows"]["tax"] = tl
        prints.append(p)
    # the FY2008 vintage's 2008 from the Q4 2008 release
    for v_ in vintages:
        for d in ("eps_sources", "shares_sources", "revenue_sources"):
            for y, s in list(v_[d].items()):
                if s == "VMREL4_08":
                    v_[d][y] = sid[("rel", "Q4 2008")]
        v_["normalization"] = v_["normalization"]

    # ── EPS guides: the fiscal-year range for diluted EPS from continuing operations; a withdrawal voids the year's earlier ranges ──
    eps_guides, withdrawals = [], []
    G = [("Q2 2007", 2007, [5.18, 5.53], "For the full year, we expect record earnings of $5.18 to $5.53 per diluted share."),
         ("Q4 2007", 2008, [4.75, 5.15], "Consolidated earnings from continuing operations should be in the range of $4.75 to $5.15 per "
                                         "diluted share."),
         ("Q1 2008", 2008, [3.85, 4.35], "Consolidated earnings from continuing operations should be in the range of $3.85 to $4.35 per "
                                         "diluted share."),
         ("Q2 2008", 2008, [2.85, 3.25], "Consolidated earnings from continuing operations should be in the range of $2.85 to $3.25 per "
                                         "diluted share."),
         ("Q3 2008", 2008, [2.25, 2.45], "For the current year, we now expect full year earnings from continuing operations of $2.25 to "
                                         "$2.45 per diluted share"),
         ("Q2 2009", 2009, [0.40, 0.65], "Full year earnings are expected to be $0.51 to $0.76 per diluted share, including $0.40 to $0.65 "
                                         "per diluted share from continuing operations.")]
    relmap = {x[0]: x for x in REL}
    for qtr, gfy, rng, qt in G:
        x = relmap[qtr]
        f = F(x[3], "EX-99*") if qtr != "Q2 2007" else F(x[3], "8-K__*.rows.txt")
        eps_guides.append({"fy": gfy, "published": x[5], "source": sid[("rel", qtr)], "doc": f"{qtr} release", "kind": "range",
                           "eps_guide": rng, "quote": f.quote(qt)})
    t = F("0001157523-09-004426", "EX-99*")
    s = add_source(("8-K", "2009-06-11"), NEW, "2009-06-11", "accepted 2009-06-10 18:13 ET, after the close: counts from 2009-06-11",
                   "Vulcan 8-K: the equity offering, the planned dividend reduction and the updated 2009 outlook (Item 7.01, Exhibit 99.1)",
                   "0001157523-09-004426", "the FY2009 EPS range (before the proposed equity issuance)")
    eps_guides.append({"fy": 2009, "published": "2009-06-11", "source": s, "doc": "8-K of 2009-06-10", "kind": "range",
                       "eps_guide": [0.70, 1.00],
                       "quote": t.quote("Full year earnings from continuing operations are expected to be in the range of $0.70 to $1.00 per "
                                        "diluted share. These estimates do not include the impact of the proposed equity issuance.")})
    eps_guides.sort(key=lambda g: g["published"])
    f = F("0001157523-07-010363", "EX-99*")
    withdrawals.append({"fy": 2007, "published": "2007-10-30", "source": sid[("rel", "Q3 2007")], "doc": "Q3 2007 release",
                        "quote": f.quote("Accordingly, we are not issuing specific earnings guidance for the remainder of the year.")})
    # words with no number: the last range stands (the ACN words rule); recorded for the guide line
    guide_words = []
    f = F("0001157523-07-010363", "EX-99*")
    guide_words.append({"fy": 2007, "published": "2007-10-30", "source": sid[("rel", "Q3 2007")],
                        "quote": f.quote("We achieved record earnings from continuing operations for the third quarter and for the "
                                         "year-to-date, and we are on track to report record earnings for the full year 2007.")})
    f = F("0001144204-09-056094", "EX-99*")
    guide_words.append({"fy": 2009, "published": "2009-11-03", "source": sid[("rel", "Q3 2009")],
                        "quote": f.quote("We expect higher selling prices for aggregates in 2009 to partially offset the earnings effects "
                                         "of lower volumes.")})
    # components the releases guide (aggregates shipments, aggregates price, EBITDA, segment earnings): display only (the XOM
    # production and MSFT segment rules); one quotation per print that carries them
    comp = {}
    for qtr, rxs in {"Q4 2007": [r"Including the Florida Rock operations for a full year should result in an increase in aggregates shipments of 9 to 12 percent\.",
                                 r"In 2008, we believe this momentum will continue resulting in price improvement of 8 to 10 percent\."],
                     "Q1 2008": [r"We now estimate full year aggregates shipments, including Florida Rock operations for the full year, to be flat to up 4 percent versus the prior year\."],
                     "Q2 2008": [r"We now estimate full year aggregates shipments, including Florida Rock operations for the full year, to be down 2 to 5 percent versus the prior year\."],
                     "Q3 2008": [r"Full year aggregates shipments are expected to decline 9 to 10 percent from the prior year\."],
                     "Q4 2008": [r"Full year aggregates shipments are expected to decline 5 to 10 percent from 2008 levels, excluding any incremental demand from the economic stimulus bill\.",
                                 r"Full year aggregates pricing is expected to increase 6 to 8 percent from the prior year\."],
                     "Q1 2009": [r"Full year aggregates pricing is expected to increase 4 to 6 percent from the prior year\."],
                     "Q2 2009": [r"As a result, we now expect 2009 full year aggregates shipments to decline 21 to 24 percent from 2008 levels\."]}.items():
        x = relmap[qtr]
        f = F(x[3], "EX-99*")
        comp[qtr] = [f.find(r_) for r_ in rxs]
    for p in prints:
        if p["quarter"] in comp:
            p["components"] = comp[p["quarter"]]

    # ── dividends: the quarterly rate from the first filing that states it ──
    dividends = []
    t = F("0000950123-07-015677", "8-K12B*")
    s = add_source(("8-K12B", "2007-11-16"), NEW, "2007-11-16", "accepted 2007-11-16 13:12 ET, during the session",
                   "Vulcan 8-K12B: completion of the Florida Rock mergers; Vulcan Materials Company (formerly Virginia Holdco, Inc.) the "
                   "successor issuer under Rule 12g-3", "0000950123-07-015677",
                   "the holding company reorganization (one share for one), the NYSE: VMC listing and the $0.46 quarterly dividend")
    dividends.append({"published": "2007-11-16", "quarterly": 0.46, "source": s,
                      "note": "$0.46 a quarter, $1.84 a year: '" + t.quote("the quarterly dividend of 46 cents per share announced by Legacy "
                                                                         "Vulcan on October 16, 2007 will be payable on December 10, 2007") + "'"})
    t = F("0001157523-08-003765", "EX-99*")
    ln = t.row(r"^\$ 0\.49 \| \$ 0\.46$")[0]
    dividends.append({"published": "2008-05-06", "quarterly": 0.49, "source": sid[("rel", "Q1 2008")],
                      "note": f"$0.49 a quarter, $1.96 a year: the Q1 2008 release's 'Cash dividends declared per share of common stock' "
                              f"row ({ln})"})
    t = F("0001144204-09-056094", "EX-99*")
    ln = t.row(r"^of common stock \. \| 0\.25 \| 0\.49")[0]
    dividends.append({"published": "2009-11-03", "quarterly": 0.25, "source": sid[("rel", "Q3 2009")],
                      "note": f"$0.25 a quarter, $1.00 a year: the Q3 2009 release's cash dividends declared in the quarter ({ln}); the 8-K "
                              "of 2009-06-10's 'plans to reduce' was an intention"})

    # ── the successor issuer, the listing and the split ──
    t = F("0000950123-07-015677", "8-K12B*")
    successor = [{"published": "2007-11-16", "source": sid[("8-K12B", "2007-11-16")],
                  "quotes": [t.quote("Pursuant to the Vulcan Merger, each share of common stock of Legacy Vulcan (the “Legacy Vulcan Common "
                                     "Stock”) was converted into one share of common stock of Vulcan (the “Vulcan Common Stock”)."),
                             t.quote("Pursuant to Rule 12g-3(c) under the Exchange Act, the Vulcan Common Stock and the associated preference "
                                     "share purchase rights are deemed to be registered under Section 12(b) of the Exchange Act."),
                             t.quote("The Vulcan Common Stock will trade on the NYSE under the ticker symbol “VMC”.")],
                  "note": "Vulcan Materials Company (CIK 1396009, formerly Virginia Holdco, Inc.) became the successor issuer of Legacy Vulcan "
                          "Corp. (CIK 103973, formerly Vulcan Materials Company), one share for one, NYSE: VMC unchanged: the series "
                          "carries on with no price factor, and the successor's 10-Ks report Legacy Vulcan's years as its own (text only)"}]
    F("0001157523-08-001380", "EX-99*").quote("Vulcan Materials Company (NYSE:VMC)")
    listings = [{"symbol": "VMC", "exchange": "NYSE", "published": "2007-07-31", "effective": "1956-01-01",
                 "source": sid[("rel", "Q2 2007")], "note": "Vulcan Materials Company (NYSE:VMC), each release; the 8-K12B of 2007-11-16 "
                 "keeps NYSE: VMC for the successor issuer"}]
    F("0000103973-07-000205", "8-K__*.rows.txt").quote("Vulcan Materials Company (NYSE:VMC)")
    t = F(TENK[1998][0])
    t.quote("All share and per share data have been restated to reflect the three-for-one split of the Company's common stock, approved by "
            "the Board of Directors on February 12, 1999 and effective March 10, 1999.")
    splits = [{"effective": "1999-03-11", "ratio": 3.0, "label": "three-for-one",
               "note": "Yahoo's 3:1 of 1999-03-11 (the FY1998 annual report, filed 1999-03-19: 'effective March 10, 1999'), inside the 10-year P/E window: "
                       "Yahoo's close is on today's share basis and every per-share fact in this sheet was published after it (the "
                       "FY1998-FY2008 10-Ks restate the earlier years), so price and EPS are on one basis and the P/E is the P/E as traded"}]
    facts = {
        "_doc": "Point-in-time fact sheet for VMC retrospectives (retro/build_vmc.py): Vulcan Materials Company (NYSE: VMC). Generated by "
                "retro/generators/vmc/gen_vmc.py (2008-2009) from the filings of Legacy Vulcan Corp. (CIK 103973) and of its successor "
                "issuer Vulcan Materials Company (CIK 1396009); do not edit by hand.",
        "ticker": "VMC", "sources": sources, "history_vintages": vintages, "restatements": [], "prints": prints,
        "eps_guides": eps_guides, "withdrawals": withdrawals, "guide_words": guide_words, "bound_guides": [], "guides": [],
        "dividends": dividends, "events": [], "company_names": [], "listings": listings, "splits": splits, "distributions": [],
        "successor_issuers": successor, "rule_t": rule_t,
        "price_basis": "Yahoo VMC, whose one factor is the 3:1 split of 1999-03-11 (the 'splits' record); no factor after it, so Yahoo's "
                       "close is the close as traded on every built date; the builder refuses any new factor until it is encoded",
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(R, "checklist_vmc.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(prints)} prints, {len(vintages)} vintages, {len(eps_guides)} EPS guides; "
          f"{sum(map(len, CHECK.values()))} strings for verbatim.py")
    for k, v in rule_t.items():
        print(k, v["values"], v["thresholds"])
    for v in vintages:
        print(v["published"], v["eps_normalized"], v["diluted_shares_m"])


if __name__ == "__main__":
    main()
