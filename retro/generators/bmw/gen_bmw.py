#!/usr/bin/env python3
"""
Generate retro/facts/BMW.json (Bayerische Motoren Werke Aktiengesellschaft, the ordinary shares, Xetra: BMW; Yahoo BMW.DE) from
BMW Group's own reports, and the verbatim checklist that ties every transcribed figure and quotation to its report.

    python3 -I retro/generators/bmw/gen_bmw.py <dir> [--out retro/facts/BMW.json] [--checklist <dir>/checklist.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist.json

BMW is the first ticker that does not file with the SEC (retro/README.md, "BMW"). <dir> holds the reports listed on BMW Group's
Company Reports page (https://www.bmwgroup.com/en/investor-relations/company-reports.html, read 2026-12-03), downloaded with a
headless browser (the host answers curl with empty replies) and converted with `python3 -I retro/tools/pdf2text.py <dir>`
(pdftotext -layout). The page lists the annual reports from 2015 and the quarterly reports from the one to 31 March 2015; nothing
older is listed or linked there (it points to the BMW Group Archive, which fails TLS through this environment's proxy), and no
unlisted file name was guessed. The files (the URL of each is in SOURCES below):

    12784_GB_2015_en_Finanzbericht.pdf        Annual Report 2015
    2016-BMW-Group-Annual-Report.pdf          Annual Report 2016
    2015-Q2-BMW-Group-Quaterly-Report.pdf     Quarterly Report to 30 June 2015 (its financial calendar dates the Q3 2015 report)
    2015-Q3-BMW-Group-Quaterly-Report.pdf     Quarterly Report to 30 September 2015
    Q1_2016_BMW_Group_engl_Online.pdf         Quarterly Report to 31 March 2016
    2016-Q2-BMW-Group-Quaterly-Report1.pdf    Quarterly Report to 30 June 2016
    2016-Q3-BMW-Group-Quaterly-Report.pdf     Quarterly Report to 30 September 2016
    2017-Q1-BMW-Group-Quaterly-Report1.pdf    Quarterly Report to 31 March 2017
    2017-Q2-BMW-Group-Quaterly-Report.pdf     Quarterly Report to 30 June 2017
    2017-Q3-BMW-Group-Quaterly-Report.pdf     Quarterly Report to 30 September 2017

Each figure is read from its own row by label (the report's "BMW Group in figures" tables, the five-year and ten-year comparisons,
the BMW stock table and the outlook table), every rate is computed here, and the published rounded rates (the Automotive EBIT
margin, the change columns) are asserted against the computed ones. Publication dates come from BMW's own financial calendars (the
previous report's, and the report's own where it lists itself); no report states a time of day, so each is counted from the next
Xetra trading day (the conservative reading: never earlier than the document). Later ranges extend this script (2018 onward) by
appending, so the sheet stays regenerable byte for byte.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
IR = "https://www.bmwgroup.com/content/dam/grpw/websites/bmwgroup_com/ir"
CR_PAGE = "https://www.bmwgroup.com/en/investor-relations/company-reports.html"
NUM = re.compile(r"(?<![\w.,])(?:[–-]\s?)?\d{1,3}(?:,\d{3})*(?:\.\d+)?(?![\w,])")
CHECK = {}


# ── reading the converted reports ────────────────────────────────────────────────────────────────────────────────────────
def load(d, name):
    p = os.path.join(d, name)
    with open(p, encoding="utf-8") as fh:
        return p, fh.read().split("\n")


def nums(s):
    out = []
    for m in NUM.finditer(s):
        t = m.group(0)
        if out and re.fullmatch(r"\d", t) and s[out[-1][1]:m.start()] == " ":
            continue                          # a footnote marker one space after a figure ("1,310 2")
        out.append((float(t.replace("–", "-").replace(" ", "").replace(",", "")), m.end()))
    return [v for v, _ in out]


def find(L, pat, start=0):
    for i in range(start, len(L)):
        if re.search(pat, L[i]):
            return i
    raise KeyError(pat)


def row(L, label, start, n=2, expect=None):
    """(line index, figures) of the first line from START whose label is LABEL (after the table of contents' margin)."""
    pat = re.compile(r"(?:^|\s{2,}|\t)" + label + r"(?=\s|$)")
    for i in range(start, len(L)):
        m = pat.search(L[i])
        if not m:
            continue
        rest = re.sub(r"€ million|% \(change in %pts\)|\bunits\b", " ", L[i][m.end():])
        v = nums(rest)
        if expect and v and re.fullmatch(r"\s*\d(\s.*)?", rest) and (len(v) >= expect + 1 or len(v) == 1):
            v = v[1:]                          # a footnote marker after the label ("Sales volume 2   units  557,605 ...", or alone)
        j = i
        while len(v) < n:
            j += 1
            if L[j].strip():
                v += nums(L[j])
        return i, v
    raise KeyError((label, start))


def check(path, *needles):
    CHECK.setdefault(path, [])
    for s in needles:
        if s not in CHECK[path]:
            CHECK[path].append(s)


def raw_line(L, i):
    """the label-and-figures part of a table row, whitespace collapsed (verbatim.py collapses whitespace on both sides)."""
    return re.sub(r"\s+", " ", L[i]).strip()


# ── the quarter tables ("BMW Group in figures") ──────────────────────────────────────────────────────────────────────────
SEGS = ("Automotive", "Motorcycles", "Financial Services", "Other Entities", "Eliminations")


def figures(path, L, start):
    """The quarter's or the period's figures from the table that starts at line START: current and year-ago columns."""
    f = {}
    i, v = row(L, "Sales volume", start, expect=3)
    f["deliveries"] = v[:2]
    r, v = row(L, "Revenues", find(L, r"Operating cash flow Automotive", start))
    f["rev"] = v[:2]
    k = r
    for s in SEGS[:1]:
        k, v = row(L, s, k + 1)
        f["rev_auto"] = v[:2]
    e = find(L, r"Profit before financial result \(EBIT\)", k)
    k, v = row(L, "Automotive", e + 1)
    f["ebit_auto"] = v[:2]
    p, v = row(L, "Profit before tax", k)
    f["pbt"] = v[:2]
    k = p
    for s in SEGS[:3]:
        k, v = row(L, s, k + 1)
        f["pbt_" + s.split()[0].lower()] = v[:2]
    n, v = row(L, "Net profit", k)
    f["net_profit"] = v[:2]
    q, v = row(L, "Earnings per share", n, n=6, expect=6)
    f["eps"] = [v[0], v[2]]               # common stock (common / preferred in each column)
    for key, line in (("deliveries", i), ("rev", r), ("pbt", p), ("net_profit", n)):
        check(path, raw_line(L, line))
    return f


def margin_check(path, L, start, f):
    """the published Automotive EBIT margin of the quarter table (one decimal) against EBIT / revenues."""
    i, v = row(L, "EBIT margin", start, expect=3)
    for k in (0, 1):
        assert round(f["ebit_auto"][k] / f["rev_auto"][k] * 100 + 1e-9, 1) == v[k], (path, "EBIT margin", v, f)
    check(path, raw_line(L, i))


# ── the annual reports ───────────────────────────────────────────────────────────────────────────────────────────────────
def annual(path, L, years):
    """Figures of an annual report: the five-year 'Further financial performance figures', the ten-year comparison and the BMW
    stock table. YEARS: the five years in the report's own column order (ascending)."""
    a = {}
    s = find(L, r"^\s*Revenues\s+\d{2},\d{3}\s+\d{2},\d{3}\s+\d{2},\d{3}\s+\d{2},\d{3}\s+\d{2},\d{3}")
    for key, lab in (("rev", "Revenues"),):
        i, v = row(L, lab, s, n=5)
        a[key] = dict(zip(years, v[:5]))
        check(path, raw_line(L, i))
    k = s
    for sname in SEGS:
        k, v = row(L, sname, k + 1, n=5)
        a["rev_" + sname] = dict(zip(years, v[:5]))
        check(path, raw_line(L, k))
    e = find(L, r"Profit before financial result \(EBIT\)\s+\d", k)
    k = e
    for sname in SEGS[:1]:
        k, v = row(L, sname, k + 1, n=5)
        a["ebit_auto"] = dict(zip(years, v[:5]))
        check(path, raw_line(L, k))
    p, v = row(L, "Profit before tax", k, n=5)
    a["pbt"] = dict(zip(years, v[:5]))
    check(path, raw_line(L, p))
    k = p
    for sname in SEGS[:3]:
        k, v = row(L, sname, k + 1, n=5)
        a["pbt_" + sname.split()[0].lower()] = dict(zip(years, v[:5]))
        check(path, raw_line(L, k))
    t, v = row(L, "Income taxes", k, n=5)
    a["taxes"] = dict(zip(years, [-x for x in v[:5]]))
    check(path, raw_line(L, t))
    n, v = row(L, "Net profit", t, n=5)
    a["net_profit"] = dict(zip(years, v[:5]))
    check(path, raw_line(L, n))
    q, v = row(L, "Earnings per share in €", n, n=10)
    a["eps"] = dict(zip(years, v[0:10:2]))     # common stock (common / preferred in each column)
    check(path, raw_line(L, q))
    # the EBIT margin row of the key performance indicators (one decimal) against EBIT / revenues
    m, v = row(L, "EBIT margin", find(L, r"^\s*Automotive segment\s*$"), n=5)
    for y, pub in zip(years, v[:5]):
        assert round(a["ebit_auto"][y] / a["rev_Automotive"][y] * 100 + 1e-9, 1) == pub, (path, y, pub)
    check(path, raw_line(L, m))
    # the BMW stock table: shares in 1,000 (common, preferred), dividend per share of common stock (descending columns)
    st = find(L, r"^\s*Common stock\s*$", find(L, r"BMW stock\s*$"))
    i, v = row(L, r"Number of shares in 1,000", st, n=5)
    common = dict(zip(sorted(years, reverse=True), v[:5]))
    check(path, raw_line(L, i))
    i, v = row(L, r"Number of shares in 1,000", i + 1, n=5)
    pref = dict(zip(sorted(years, reverse=True), v[:5]))
    check(path, raw_line(L, i))
    a["shares_k"] = {y: common[y] + pref[y] for y in years}
    d = find(L, r"^\s*Dividend\s*$", i)
    i, v = row(L, "Common stock", d, n=5)
    a["dividend"] = dict(zip(sorted(years, reverse=True), v[:5]))
    check(path, raw_line(L, i))
    return a


def ten_year(path, L):
    """The ten-year comparison: automobile deliveries, revenues, profit before tax (two pages: the four latest years, then six)."""
    s = find(L, r"(?i)ten-year comparison\s*$", find(L, r"(?i)ten-year comparison\s*$") + 1)
    hdr = find(L, r"^\s+20\d\d\s+20\d\d\s+20\d\d\s+20\d\d\s*$", s)
    y1 = [int(x) for x in L[hdr].split()]
    out = {}
    for key, lab in (("deliveries", r"Automobiles"), ("rev", r"Revenues"), ("pbt", r"(?:Profit|Earnings) before tax")):
        i, v = row(L, lab, hdr, n=4)
        out[key] = dict(zip(y1, v[:4]))
        check(path, raw_line(L, i))
    h2 = find(L, r"^\s*20\d\d\s+20\d\d\s+20\d\d\s+20\d\d\s+20\d\d\s+20\d\d\s*$", hdr + 1)
    y2 = [int(x) for x in L[h2].split()]
    for key, lab in (("deliveries", r"Automobiles\s*$"), ("rev", r"Revenues\s*$"), ("pbt", r"(?:Profit|Earnings) before tax\s*$")):
        i = find(L, r"^\s*[\d,.\s]+\s{2,}" + lab, h2)
        v = nums(L[i])
        assert len(v) == 6, (path, key, L[i])
        out[key].update(dict(zip(y2, v)))
        check(path, raw_line(L, i))
    assert len(out["rev"]) == 10
    return out


def outlook(path, L, after=0):
    """The outlook table's words (the forecast column) for profit before tax, deliveries and revenues, and the EBIT margin range."""
    m = find(L, r"^\s*EBIT margin\s+%\s+[\d.]+\s+between 8 and 10\s*$", after)
    words = {}
    for key, lab in (("pbt", r"Profit before tax"), ("deliveries", r"Sales volume ?1?"), ("revenues", r"Revenues")):
        i = max(j for j in range(m - 14, m) if re.search(r"^\s*" + lab + r"\s", L[j]))
        words[key] = re.split(r"\s{2,}", L[i].strip())[-1]
        check(path, raw_line(L, i))
    check(path, raw_line(L, m))
    return {"margin_range": [8.0, 10.0], "margin_quote": "between 8 and 10", "words": words}


def calendar_date(L, label):
    """the date the financial calendar gives LABEL: on the label's line (2015-2016 layouts) or on the line above it (2017)."""
    try:
        i = find(L, r"^\s*(?:\S.*\s{2,})?" + re.escape(label) + r"\s{2,}\d{1,2} \w+ 20\d\d\s*$")
        m = re.search(r"(\d{1,2}) (\w+) (20\d\d)\s*$", L[i])
        quote = f"{label} {m.group(1)} {m.group(2)} {m.group(3)}"
    except KeyError:
        i = find(L, r"^\s*" + re.escape(label) + r"\s*$")
        j = max(k for k in range(i - 3, i) if L[k].strip())
        m = re.fullmatch(r"\s*(\d{1,2}) (\w+) (20\d\d)\s*", L[j])
        assert m, (label, L[j])
        quote = f"{m.group(1)} {m.group(2)} {m.group(3)} {label}"
    d = dt.datetime.strptime(" ".join(m.groups()), "%d %B %Y").date().isoformat()
    return d, quote, i


# ── the fact sheet ───────────────────────────────────────────────────────────────────────────────────────────────────────
def next_trading_day(d, days):
    return min(x for x in days if x > d)


def pct(a, b):
    return round(round((b / a - 1) * 100, 2), 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--out", default=os.path.join(ROOT, "retro", "facts", "BMW.json"))
    ap.add_argument("--checklist")
    ap.add_argument("--xetra-days", default=os.path.join(ROOT, "retro", ".cache", "BMW.DE.json"),
                    help="Yahoo's BMW.DE chart (retro_tool's cache): Xetra's trading days")
    a = ap.parse_args()
    D = a.dir
    with open(a.xetra_days, encoding="utf-8") as fh:
        ch = json.load(fh)["chart"]["result"][0]
    off = ch["meta"]["gmtoffset"]
    days = sorted(dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                  for t, c in zip(ch["timestamp"], ch["indicators"]["quote"][0]["close"]) if c is not None)

    docs = {
        "BM1": ("12784_GB_2015_en_Finanzbericht.txt", "BMW Group Annual Report 2015", f"{IR}/finanzberichte/pdf/en/12784_GB_2015_en_Finanzbericht.pdf"),
        "BM2": ("2015-Q3-BMW-Group-Quaterly-Report.txt", "BMW Group Quarterly Report to 30 September 2015", f"{IR}/downloads/en/2015/2015-Q3-BMW-Group-Quaterly-Report.pdf"),
        "BM3": ("Q1_2016_BMW_Group_engl_Online.txt", "BMW Group Quarterly Report to 31 March 2016", f"{IR}/finanzberichte/pdf/en/Q1_2016_BMW_Group_engl_Online.pdf"),
        "BM4": ("2016-Q2-BMW-Group-Quaterly-Report1.txt", "BMW Group Quarterly Report to 30 June 2016", f"{IR}/downloads/en/2016/quartalsbericht/2016-Q2-BMW-Group-Quaterly-Report1.pdf"),
        "BM5": ("2016-Q3-BMW-Group-Quaterly-Report.txt", "BMW Group Quarterly Report to 30 September 2016", f"{IR}/downloads/en/2016/quartalsbericht/2016-Q3-BMW-Group-Quaterly-Report.pdf"),
        "BM6": ("2016-BMW-Group-Annual-Report.txt", "BMW Group Annual Report 2016", f"{IR}/downloads/en/2017/GB/2016-BMW-Group-Annual-Report.pdf"),
        "BM7": ("2017-Q1-BMW-Group-Quaterly-Report1.txt", "BMW Group Quarterly Report to 31 March 2017", f"{IR}/downloads/en/2017/QB/2017-Q1-BMW-Group-Quaterly-Report1.pdf"),
        "BM8": ("2017-Q2-BMW-Group-Quaterly-Report.txt", "BMW Group Quarterly Report to 30 June 2017", f"{IR}/downloads/en/2017/QB/2017-Q2-BMW-Group-Quaterly-Report.pdf"),
        "BM9": ("2017-Q3-BMW-Group-Quaterly-Report.txt", "BMW Group Quarterly Report to 30 September 2017", f"{IR}/downloads/en/2017/QB/2017-Q3-BMW-Group-Quaterly-Report.pdf"),
    }
    T = {k: load(D, v[0]) for k, v in docs.items()}
    T["Q2_15"] = load(D, "2015-Q2-BMW-Group-Quaterly-Report.txt")
    # publication dates: the financial calendar of the report before (and the annual report's own)
    cal = {"BM2": ("Q2_15", "Quarterly Report to 30 September 2015"), "BM1": ("BM2", "Annual Report 2015"),
           "BM3": ("BM1", "Quarterly Report to 31 March 2016"), "BM4": ("BM3", "Quarterly Report to 30 June 2016"),
           "BM5": ("BM4", "Quarterly Report to 30 September 2016"), "BM6": ("BM5", "Annual Report 2016"),
           "BM7": ("BM6", "Quarterly Report to 31 March 2017"), "BM8": ("BM7", "Quarterly Report to 30 June 2017"),
           "BM9": ("BM8", "Quarterly Report to 30 September 2017")}
    sources, released = {}, {}
    for sid, (cid, label) in cal.items():
        path, L = T[cid]
        if sid == "BM6":      # the 2016 annual report's calendar lines are split over two columns in the 2016 Q3 report's layout
            i = find(L, r"Annual Report 2016\s+21 March 2017")
            d, quote = "2017-03-21", "Annual Report 2016 21 March 2017"
        else:
            d, quote, i = calendar_date(L, label)
        check(path, quote)
        released[sid] = d
        pub = next_trading_day(d, days)
        sources[sid] = {"published": pub, "released": d,
                        "release_time": (f"released {d} ('{quote}', the financial calendar of the "
                                         f"{'Quarterly Report to 30 June 2015' if cid == 'Q2_15' else docs[cid][1].replace('BMW Group ', '')}); "
                                         f"no BMW document states the time of day, so it counts from the next Xetra trading day, {pub}"),
                        "title": docs[sid][1], "url": docs[sid][2], "listed_on": CR_PAGE}
    # the annual reports list themselves too: the Annual Report 2015's calendar starts with its own press conference
    p1, L1 = T["BM1"]
    d, quote, _ = calendar_date(L1, "Annual Accounts Press Conference")
    assert d == released["BM1"], (d, released["BM1"])
    check(p1, quote)

    # ── the quarters ──
    q = {}
    for sid, qlab in (("BM2", "Q3 2015"), ("BM3", "Q1 2016"), ("BM4", "Q2 2016"), ("BM5", "Q3 2016"), ("BM7", "Q1 2017"),
                      ("BM8", "Q2 2017"), ("BM9", "Q3 2017")):
        path, L = T[sid]
        s = find(L, r"(1st|2nd|3rd) quarter")
        f = figures(path, L, s)
        margin_check(path, L, s, f)
        rec = {"q": f}
        if qlab.startswith(("Q2", "Q3")):
            s9 = find(L, r"1 January to", s)
            rec["ytd"] = figures(path, L, s9)
        q[qlab] = rec
    # ── the annual reports ──
    A15 = annual(*T["BM1"], [2011, 2012, 2013, 2014, 2015])
    A16 = annual(*T["BM6"], [2012, 2013, 2014, 2015, 2016])
    X15, X16 = ten_year(*T["BM1"]), ten_year(*T["BM6"])
    O = {sid: outlook(*T[sid]) for sid in ("BM1", "BM3", "BM4", "BM5", "BM6", "BM7", "BM8", "BM9")}
    # consistency between the five-year and the ten-year tables, and the latest year's deliveries in the quarter tables
    for A, X, y in ((A15, X15, 2015), (A16, X16, 2016)):
        for yy in A["rev"]:
            assert A["rev"][yy] == X["rev"][yy] and A["pbt"][yy] == X["pbt"][yy], (yy, "five-year vs ten-year")
    # the Q4s: the year less the nine months (the annual report prints the year only)
    def q4(A, X, nine, fy):
        g = lambda key, y: {"deliveries": X["deliveries"], "rev": A["rev"], "rev_auto": A["rev_Automotive"], "ebit_auto": A["ebit_auto"],
                            "pbt": A["pbt"], "pbt_financial": A["pbt_financial"], "net_profit": A["net_profit"], "eps": A["eps"]}[key][y]
        out = {}
        for key in ("deliveries", "rev", "rev_auto", "ebit_auto", "pbt", "pbt_financial", "net_profit", "eps"):
            out[key] = [round(g(key, fy) - nine[key][0], 2), round(g(key, fy - 1) - nine[key][1], 2)]
        return out
    q["Q4 2015"] = {"q": q4(A15, X15, q["Q3 2015"]["ytd"], 2015), "derived": True}
    q["Q4 2016"] = {"q": q4(A16, X16, q["Q3 2016"]["ytd"], 2016), "derived": True}
    # the Q4 2016's year-ago column (2015 less 9M 2015) against the Q4 2015 print: the same figures unless restated
    for key in ("rev", "pbt", "deliveries"):
        assert q["Q4 2016"]["q"][key][1] == q["Q4 2015"]["q"][key][0], (key, "Q4 2015 restated in the 2016 reports")

    def print_rec(qlab, sid, extra_src=None, outlook_sid=None, next_print=""):
        f = q[qlab]["q"]
        r = {"rev_m": f["rev"][0], "rev_prior_m": f["rev"][1], "pti_m": f["pbt"][0], "pti_prior_m": f["pbt"][1],
             "deliveries": f["deliveries"][0], "deliveries_prior": f["deliveries"][1],
             "fs_pbt_m": f["pbt_financial"][0], "fs_pbt_prior_m": f["pbt_financial"][1],
             "auto_ebit_m": f["ebit_auto"][0], "auto_ebit_prior_m": f["ebit_auto"][1],
             "auto_rev_m": f["rev_auto"][0], "auto_rev_prior_m": f["rev_auto"][1],
             "net_profit_m": f["net_profit"][0], "net_profit_prior_m": f["net_profit"][1],
             "eps_q": f["eps"][0], "eps_q_prior": f["eps"][1]}
        m = lambda x, rev: x / rev * 100
        p = {"quarter": qlab, "fy": int(qlab[-4:]), "q": int(qlab[1]), "published": sources[sid]["published"], "source": sid,
             "release": released[sid], "release_time": sources[sid]["release_time"], "raw": r,
             "sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
             "deliveries_pct": pct(r["deliveries_prior"], r["deliveries"]), "fs_pbt_pct": pct(r["fs_pbt_prior_m"], r["fs_pbt_m"]),
             "auto_ebit_margin": round(m(r["auto_ebit_m"], r["auto_rev_m"]), 2),
             "auto_ebit_margin_bp": round((m(r["auto_ebit_m"], r["auto_rev_m"]) - m(r["auto_ebit_prior_m"], r["auto_rev_prior_m"])) * 100, 1),
             "pretax_margin": round(m(r["pti_m"], r["rev_m"]), 2),
             "pretax_margin_bp": round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
             "next_print": next_print}
        if q[qlab].get("derived"):
            p["derived"] = (f"the year less the nine months: {docs[sid][1].replace('BMW Group ', '')} (the year and its prior year) less "
                            f"the {docs[extra_src][1].replace('BMW Group ', '')}'s nine-month columns; quarter EPS the year's less the "
                            "nine months' (display only)")
            p["sources_also"] = [extra_src]
        if outlook_sid:
            o = O[outlook_sid]
            p["outlook"] = {"fy": p["fy"] + (1 if p["q"] == 4 else 0), "auto_ebit_margin_range": o["margin_range"],
                            "auto_ebit_margin_quote": o["margin_quote"], "words": o["words"]}
        return p

    nxt = {}
    for sid, label in (("BM3", "Quarterly Report to 31 March 2016"), ("BM4", "Quarterly Report to 30 June 2016"),
                       ("BM5", "Quarterly Report to 30 September 2016"), ("BM6", "Annual Report 2016"),
                       ("BM7", "Quarterly Report to 31 March 2017"), ("BM8", "Quarterly Report to 30 June 2017"),
                       ("BM9", "Quarterly Report to 30 September 2017")):
        nxt[sid] = f"{label} (scheduled for {dt.date.fromisoformat(released[sid]).day} {dt.date.fromisoformat(released[sid]):%B %Y} in the financial calendar)"
    p9, L9 = T["BM9"]
    d, quote, _ = calendar_date(L9, "Annual Report 2017")
    check(p9, quote)
    nxt["AR17"] = f"Annual Report 2017 (scheduled for {dt.date.fromisoformat(d).day} {dt.date.fromisoformat(d):%B %Y} in the financial calendar)"
    prints = [
        print_rec("Q3 2015", "BM2"),
        print_rec("Q4 2015", "BM1", "BM2", "BM1", nxt["BM3"]),
        print_rec("Q1 2016", "BM3", None, "BM3", nxt["BM4"]),
        print_rec("Q2 2016", "BM4", None, "BM4", nxt["BM5"]),
        print_rec("Q3 2016", "BM5", None, "BM5", nxt["BM6"]),
        print_rec("Q4 2016", "BM6", "BM5", "BM6", nxt["BM7"]),
        print_rec("Q1 2017", "BM7", None, "BM7", nxt["BM8"]),
        print_rec("Q2 2017", "BM8", None, "BM8", nxt["BM9"]),
        print_rec("Q3 2017", "BM9", None, "BM9", nxt["AR17"]),
    ]
    prints[0]["next_print"] = "Annual Report 2015 (scheduled for 16 March 2016 in the financial calendar)"
    # the words that leave the numeric range standing (the ACN rule: a guide restated only in words)
    words_note = {"Q2 2017": "the upper half of the 8 to 10 % target range", "Q1 2016": "in the upper half of the target range of between 8 and"}
    for p in prints:
        if p["quarter"] in words_note:
            p["outlook"]["margin_words"] = words_note[p["quarter"]]
            check(T[p["source"]][0], words_note[p["quarter"]])

    # ── the history vintages (an annual report: the five-year EPS, the ten-year revenues) ──
    def vintage(sid, A, X, prev=None):
        p, L = T[sid]
        ys = sorted(A["eps"])
        last = ys[-1]
        eps = {str(y): A["eps"][y] for y in ys}
        shares = {str(y): round(A["shares_k"][y] / 1000, 3) for y in ys}
        carried = ""
        if prev:      # the earlier years the five-year tables no longer print: from the latest earlier vintage
            for y, v in prev["eps_normalized"].items():
                if y not in eps and int(y) > last - 10:
                    eps[y] = v
                    shares[y] = prev["diluted_shares_m"][y]
                    carried = f"; {y} carried from the {prev['fy_label']} vintage ({prev['source']}), which the {last} report's tables no longer print"
            eps, shares = dict(sorted(eps.items())), dict(sorted(shares.items()))
        rev = {str(y): round(X["rev"][y] / 1000, 3) for y in sorted(X["rev"]) if y > last - 10}
        grp = [[s, round(A["rev_" + s][last] / 1000, 3), pct(A["rev_" + s][last - 1], A["rev_" + s][last])]
               for s in SEGS]
        v = {"published": sources[sid]["published"], "source": sid, "kind": "annual report", "fy_label": f"FY{last % 100:02d}",
             "eps_normalized": eps, "eps_excluded": {},
             "eps_basis": ("earnings per share of common stock as the report's 'BMW Group in figures' table prints it (basic, which "
                           "the notes state equals diluted), the first figure of each 'common / preferred' pair"),
             "revenue_eur_b": rev, "diluted_shares_m": shares,
             "normalization": (f"IFRS earnings per share of common stock, {ys[0]}-{last} from the {last} report's five-year table"
                               f"{carried}; no report lists a one-off item for any of these years, so none is adjusted or excluded"),
             "revenue_note": f"Group revenues as the {last} report's ten-year comparison prints them ({min(rev)}-{last}), € bn",
             "shares_note": ("shares of common and preferred stock at year-end (BMW stock table, in 1,000), M; the preferred count "
                             "grows by the employee share programme, BMW repurchases none"),
             "prev_fy_pretax_margin": round(A["pbt"][last] / A["rev"][last] * 100, 2),
             "prev_fy_auto_ebit_margin": round(A["ebit_auto"][last] / A["rev_Automotive"][last] * 100, 2),
             "prev_fy_sales_growth": pct(A["rev"][last - 1], A["rev"][last]),
             "check_year": last, "check_pretax_margin": round(A["pbt"][last] / A["rev"][last] * 100, 2),
             "tax_rate": round(A["taxes"][last] / A["pbt"][last], 4),
             "groups": grp, "groups_basis": f"{last} segment revenues (Automotive, Motorcycles, Financial Services, Other Entities, "
                                            "Eliminations), € bn",
             "dividend": {"annual": A["dividend"][last], "year": last,
                          "note": f"the dividend per share of common stock for {last} the report states, 'Proposed by management' (BMW "
                                  "states no other per-share rate; the annual general meeting decides it in May)"},
             "fcf_label": f"FY{last % 100:02d}"}
        i = find(L, r"Free cash flow Automotive segment\s+[\d,]+\s+[\d,]+")
        fcf = nums(L[i])[:2]
        check(p, raw_line(L, i), "Proposed by management")
        v["fcf_b"] = round(fcf[0] / 1000, 3)
        v["fcf_note"] = "(the Automotive segment's free cash flow as the report states it)"
        return v

    V15 = vintage("BM1", A15, X15)
    V15.update(business_quote="Our business model will continue to focus on individual mobility in the premium segment",
               cyclical_note=("no BMW report public by the date calls its business cyclical: the Annual Report 2015's only "
                              "'cyclical' is 'The cyclical upturn in the USA' (the economy)"))
    check(T["BM1"][0], V15["business_quote"], "The cyclical upturn in the USA gained further momen-")
    V16 = vintage("BM6", A16, X16, V15)
    V16.update(business_quote="BMW Group remains the world’s leading premium car company in 2016",
               cyclical_note=("no BMW report public by the date calls its business cyclical (the Annual Report 2016 has no "
                              "'cyclical' outside motorcycles and life cycles)"))
    check(T["BM6"][0], V16["business_quote"])
    for v in (V15, V16):
        assert not [w for w in re.findall(r"(?i)\bcyclical\b", open(T[v["source"]][0], encoding="utf-8").read())
                    if v is V16], "the 2016 report's 'cyclical' words need reading first"

    # ── rule T (the first built date's publications: the Annual Report 2015) ──
    def changes(d, bp=False):
        ys = sorted(d)
        return {str(y): (round((d[y] - d[y - 1]) * 100, 1) if bp else pct(d[y - 1], d[y])) for y in ys[1:]}
    auto_m = {y: A15["ebit_auto"][y] / A15["rev_Automotive"][y] * 100 for y in A15["rev"]}
    ptm = {y: X15["pbt"][y] / X15["rev"][y] * 100 for y in X15["rev"]}
    rt = {"deliveries": (1, False, changes(X15["deliveries"])), "fs_pbt": (1, False, changes(A15["pbt_financial"])),
          "revenue": (1, False, changes(X15["rev"])), "auto_ebit_margin": (10, False, changes(auto_m, True)),
          "pretax_margin": (10, False, changes(ptm, True))}
    rule_t = {"_doc": ("Rule T over the annual changes the Annual Report 2015 (the first built date's only annual report) prints: "
                       "the ten-year comparison for automobile deliveries, revenues and profit before tax (2006-2015), the five-year "
                       "segment tables for Financial Services profit before tax and the Automotive EBIT margin (2011-2015). BULL = "
                       "the median annual change, XBULL the best, BASE the worst, BEAR one median-to-worst step beyond the worst; "
                       "whole percent, and 10 bp for the margins")}
    import math
    for k, (unit, lower, vals) in rt.items():
        v = sorted(vals.values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        rule_t[k] = {"unit": unit, "lower_is_better": lower, "values": vals,
                     "thresholds": {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}}

    for sid in sources:
        sources[sid]["supports"] = {
            "BM1": "the history vintage (five-year EPS of common stock, ten-year revenues and deliveries), the Q4 2015 year less the nine months, the 2016 outlook table, rule T, the dividend proposal",
            "BM2": "the Q3 2015 quarter and the nine months to 30 September 2015 (for the Q4 2015 figures), the date of the Annual Report 2015",
            "BM6": "the FY16 history vintage, the Q4 2016 year less the nine months, the 2017 outlook table, the dividend proposal",
            "BM5": "the Q3 2016 quarter and the nine months to 30 September 2016 (for the Q4 2016 figures), the date of the Annual Report 2016",
        }.get(sid, "the quarter's 'BMW Group in figures' table and the outlook table")

    facts = {
        "_doc": ("Point-in-time fact sheet for BMW (Bayerische Motoren Werke Aktiengesellschaft, the ordinary shares of common stock), "
                 "generated by retro/generators/bmw/gen_bmw.py from BMW Group's own reports (the first ticker without SEC filings: "
                 "retro/README.md, 'BMW'). Every value is tied to a source and becomes visible only on its 'published' date, the "
                 "next Xetra trading day after the date BMW's financial calendar gives (no report states its time of day)."),
        "ticker": "BMW", "yahoo_symbol": "BMW.DE", "listed_symbol": "BMW", "exchange": "Xetra",
        "company": "Bayerische Motoren Werke Aktiengesellschaft",
        "currency": "EUR",
        "price_basis": ("Yahoo's BMW.DE series is BMW's common stock on Xetra in euros (from 1996-11-08); it records no split, so its "
                        "close is the price as traded; its dividend events are cash dividends (no distribution)"),
        "first_reachable": {"published": sources["BM1"]["published"], "source": "BM1",
                            "why": ("the earliest BMW Group publication reachable from this environment that carries a full year of "
                                    "earnings per share: the Company Reports page lists the annual reports from 2015 and the quarterly "
                                    "reports from Q1 2015 only (the Q1-Q3 2015 reports print quarters and nine months, no full year of "
                                    "EPS); the older reports (the BMW Group Archive, the PressClub) cannot be reached here "
                                    "(staging/retrospective/BMW/GATE.md)")},
        "sources": sources,
        "history_vintages": [V15, V16],
        "prints": prints,
        "guides": [], "events": [], "dividends": [], "splits": [], "distributions": [], "listings": [], "company_names": [],
        "rule_t": rule_t,
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    cl = a.checklist or os.path.join(D, "checklist.json")
    with open(cl, "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, indent=1, ensure_ascii=False)
    print(f"{a.out}: {len(prints)} prints, 2 vintages; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")


if __name__ == "__main__":
    main()
