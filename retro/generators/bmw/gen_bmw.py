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


# ── 2018-2021 (appended by the BMW 2018-2021 session; the functions above and every 2015-2017 fact are unchanged) ────────────
# From the Quarterly Report to 31 March 2018 the 'BMW Group in figures' rows are 'Deliveries', 'Group revenues' and 'Group profit
# / loss before tax (EBT)'; from 2019 the first- and third-quarter reports are 'Quarterly Statements' without a financial calendar;
# from 2021 earnings per share of common and preferred stock are rows of their own. The readers below take each row by its label.
UNITS = re.compile(r"in € million|€ million|in €|€|in % \(change in %pts\)|% \(change in %pts\)|\bunits\b|g CO2 / km|in %(?=\s)|%(?=\s{2,})")
SUP = re.compile(r"[¹²³⁴⁵]")


def row2(L, label, start, n=2, stop=None):
    """(line index, figures) of the first line from START labelled LABEL (at the line's start or after a column gap): units,
    '(EBIT)' / '(EBT)' and footnote markers stripped; a wrapped row is read on (a line of footnote markers alone is skipped)."""
    pat = re.compile(r"(?:^\s*|\s{2,})" + label + r"(?=\s|$)")
    for i in range(start, stop if stop is not None else len(L)):
        m = pat.search(L[i])
        if not m:
            continue
        rest = re.sub(r"^\s?\((?:EBIT|EBT)\)", "", L[i][m.end():])
        rest = UNITS.sub("  ", SUP.sub(" ", rest))
        rest = re.sub(r"^ ?\d{1,2}(?:,\s?\d{1,2})*(?=\s{2,}|\s*$)", "", rest)
        if n > 1 and re.fullmatch(r"\s*\d{1,2}(?:,\s?\d{1,2})*\s*", rest):
            rest = ""                          # a footnote marker set off from the label ("Financial Services        2")
        v = nums(rest)
        j = i
        while len(v) < n:
            j += 1
            s = L[j].strip()
            if not s or re.fullmatch(r"\d{1,2}(?:,\s?\d{1,2})*", s):
                continue
            v += nums(UNITS.sub("  ", SUP.sub(" ", L[j])))
        return i, v
    raise KeyError((label, start))


GROUP_EBIT = r"Group profit(?: / loss)? before financial result"
GROUP_PBT = r"Group profit(?: / loss)? before tax"


def blocks(L):
    """the 'Further performance figures' headings of a 2018-2021 quarterly report: (line, 'q' for the quarter or 'ytd')."""
    out = []
    for i, l in enumerate(L):
        if re.search(r"(?i)^\s*further performance figures(?:\s*[\d¹²³]+)?\s*$", l):
            hdr = next(x for x in L[i + 1:i + 14] if re.search(r"20\d\d", x))
            out.append((i, "q" if "quarter" in hdr else "ytd"))
    return out


def figures2(path, L, start):
    """a 2018-2021 quarter or period table from START (a 'Further performance figures' heading): current and year-ago columns."""
    f = {}
    g, v = row2(L, r"Group revenues", start)
    f["rev"] = v[:2]
    t = find(L, r"^\s*Total\b", start)
    assert t < g and any(re.search(r"^\s*Deliveries\b", L[k]) for k in range(start, t)), (path, start, t, g)
    _, v = row2(L, r"Total", t, stop=t + 3)
    f["deliveries"] = v[:2]
    k, v = row2(L, r"Automotive", g + 1)
    f["rev_auto"] = v[:2]
    e, _ = row2(L, GROUP_EBIT, k, n=0)
    k, v = row2(L, r"Automotive", e + 1)
    f["ebit_auto"] = v[:2]
    p, v = row2(L, GROUP_PBT, k)
    f["pbt"] = v[:2]
    k = p
    for s in SEGS[:3]:
        k, v = row2(L, s, k + 1)
        f["pbt_" + s.split()[0].lower()] = v[:2]
    n, v = row2(L, r"Group net profit(?: / loss)?", k)
    f["net_profit"] = v[:2]
    q, _ = row2(L, r"Earnings per share", n, n=0)
    if re.search(r"Earnings per share of common stock", L[q]):     # 2021: common and preferred stock on rows of their own
        q, v = row2(L, r"Earnings per share of common stock", q, n=2)
        f["eps"] = [v[0], v[1]]
    else:
        q, v = row2(L, r"Earnings per share", q, n=4)
        f["eps"] = [v[0], v[2]]                # common stock (common / preferred in each column)
    for line in (t, g, p, n, q):
        check(path, raw_line(L, line))
    return f


def margin_check2(path, L, start, f):
    """the published Automotive EBIT margin of the key performance indicators table before START against EBIT / revenues."""
    kp = max(i for i in range(start) if re.search(r"(?i)^\s*key performance indicators", L[i]))
    a = find(L, r"(?i)^\s*automotive segment\s*$", kp)
    i, v = row2(L, r"EBIT margin", a)
    for k in (0, 1):
        assert round(f["ebit_auto"][k] / f["rev_auto"][k] * 100 + 1e-9, 1) == v[k], (path, "EBIT margin", v, f)
    check(path, raw_line(L, i))


def annual2(path, L, years):
    """an annual report's five-year 'Further financial performance figures' (the 2018-2020 layouts) and its stock table."""
    a = {}
    s = find(L, r"(?i)^\s*further financial performance figures\s*$")
    g, v = row2(L, r"Group revenues", s, n=5)
    a["rev"] = dict(zip(years, v[:5]))
    check(path, raw_line(L, g))
    k = g
    for sname in SEGS:
        k, v = row2(L, sname, k + 1, n=5)
        a["rev_" + sname] = dict(zip(years, v[:5]))
        check(path, raw_line(L, k))
    e, _ = row2(L, GROUP_EBIT, k, n=0)
    k, v = row2(L, "Automotive", e + 1, n=5)
    a["ebit_auto"] = dict(zip(years, v[:5]))
    check(path, raw_line(L, k))
    p, v = row2(L, GROUP_PBT, k, n=5)
    a["pbt"] = dict(zip(years, v[:5]))
    check(path, raw_line(L, p))
    k = p
    for sname in SEGS[:3]:
        k, v = row2(L, sname, k + 1, n=5)
        a["pbt_" + sname.split()[0].lower()] = dict(zip(years, v[:5]))
        check(path, raw_line(L, k))
    t, v = row2(L, r"Group income taxes", k, n=5)
    a["taxes"] = dict(zip(years, [-x for x in v[:5]]))
    check(path, raw_line(L, t))
    n, v = row2(L, r"Group net profit(?: / loss)?", t, n=5)
    a["net_profit"] = dict(zip(years, v[:5]))
    check(path, raw_line(L, n))
    q, v = row2(L, r"Earnings per share", n, n=10)
    a["eps"] = dict(zip(years, v[0:10:2]))     # common stock (common / preferred in each column)
    check(path, raw_line(L, q))
    i = find(L, r"^\s*Free cash flow Automotive segment\s", s)
    _, v = row2(L, r"Free cash flow Automotive segment", i, n=5)
    a["fcf"] = dict(zip(years, v[:5]))
    check(path, raw_line(L, i))
    ks = find(L, r"(?i)^\s*key financial performance indicators\s*$")
    m, v = row2(L, r"EBIT margin", find(L, r"(?i)^\s*automotive segment\s*$", ks), n=5)
    for y, pub in zip(years, v[:5]):
        assert round(a["ebit_auto"][y] / a["rev_Automotive"][y] * 100 + 1e-9, 1) == pub, (path, y, pub, v)
    check(path, raw_line(L, m))
    # the BMW stock table (descending columns): shares in 1,000 (common, preferred), the dividend per share of common stock
    st = next(i for i in range(len(L)) if re.search(r"(?i)^\s*(?:\S.*\s{2,})?common stock\s*$", L[i])
              and any("Number of shares in 1,000" in L[j] for j in range(i + 1, i + 3)))
    i, v = row2(L, r"Number of shares in 1,000", st, n=2)
    common = dict(zip(sorted(years, reverse=True), v))
    check(path, raw_line(L, i))
    i, v = row2(L, r"Number of shares in 1,000", i + 1, n=2)
    pref = dict(zip(sorted(years, reverse=True), v))
    check(path, raw_line(L, i))
    a["shares_k"] = {y: common[y] + pref[y] for y in years if y in common and y in pref}
    d = find(L, r"^\s*(?:\S.*\s{2,})?Dividend\s*$", i)
    i, v = row2(L, "Common stock", d, n=1)
    a["dividend"] = dict(zip(sorted(years, reverse=True), v))
    check(path, raw_line(L, i))
    return a


def ten_year2(path, L):
    """the ten-year comparison (one ten-column table, or a four-year page labelled at the left and a six-year page labelled at the
    right): automobile deliveries, revenues and earnings before tax."""
    s = max(i for i, l in enumerate(L) if re.search(r"^\s*(?:BMW GROUP )?TEN-YEAR(?: COMPARISON)?\s*$", l))
    out = {"deliveries": {}, "rev": {}, "pbt": {}}
    labs = (("deliveries", r"Automobiles"), ("rev", r"Revenues"), ("pbt", r"Earnings before tax"))
    hdrs = [i for i in range(s, min(s + 300, len(L))) if len(re.findall(r"\b20\d\d\b", L[i])) >= 4 and not re.search(r"[A-Za-z]", L[i])]
    for h in hdrs:
        ys = [int(x) for x in re.findall(r"\b(20\d\d)\b", L[h])]
        if len(out["rev"]) >= 10 or not any(re.search(r"Automobiles", L[j]) for j in range(h + 1, min(h + 12, len(L)))):
            continue                               # a later page of the comparison (balance sheet, cash flow, dividend)
        for key, lab in labs:
            j = next(j for j in range(h + 1, h + 60) if re.search(r"^\s*" + lab + r"\b", L[j])
                     or re.search(r"\s{2,}" + lab + r"\s*$", L[j]))
            if re.search(r"^\s*" + lab + r"\b", L[j]):
                _, v = row2(L, lab, j, n=len(ys))
            else:
                v = nums(L[j])
            assert len(v) >= len(ys), (path, key, L[j])
            out[key].update(dict(zip(ys, v[:len(ys)])))
            check(path, raw_line(L, j))
    assert len(out["rev"]) == 10 and len(out["deliveries"]) == 10, (path, out)
    return out


def calendar2(L, label):
    """the date a financial calendar gives LABEL: the date line directly above it, in the label's own column (the 2018-2020
    layouts put two columns side by side)."""
    i = next(i for i, l in enumerate(L) if re.search(r"(?:^\s*|\s{2,})" + re.escape(label) + r"(?:\s{2,}|\s*$)", l))
    c = L[i].index(label)
    j = max(k for k in range(i - 3, i) if L[k].strip())
    m = next(m for m in re.finditer(r"(\d{1,2}) (\w+) (20\d\d)", L[j]) if abs(m.start() - c) <= 6)
    d = dt.datetime.strptime(" ".join(m.groups()), "%d %B %Y").date().isoformat()
    return d, f"{m.group(0)} {label}", (m.group(0), label)       # the date and the label, checked one by one (two columns)


def column_text(L, first, last, c0, c1):
    """the text of one column (from character C0, to the next gap of three or more spaces, at most to C1) of lines FIRST..LAST,
    de-hyphenated: a quotation from a two-column page, each line's fragment added to the checklist."""
    frags = [re.split(r"\s{3,}", L[k][c0:c1].strip())[0] for k in range(first, last + 1) if L[k][c0:c1].strip()]
    out = ""
    for f in frags:
        out = (out[:-1] + f) if out.endswith(("-", "­")) else (out + " " + f).strip()
    return out.replace("­", ""), frags


def outlook2(path, L, spec):
    """an outlook table of 2018-2021: the Automotive EBIT margin row (last year's margin, the 'adjusted' column, the forecast and
    any revision as the report prints them) and the forecast words for Group profit before tax and deliveries."""
    m = find(L, spec["margin_re"])
    mm = re.search(spec["margin_re"], L[m])
    words = {}
    for key, lab in (("pbt", r"Profit before tax"), ("deliveries", r"Deliveries(?: to customers)?"), ("revenues", r"Revenues")):
        if key not in spec["words"]:
            continue
        j = max(k for k in range(m - 30, m) if re.search(r"(?:^\s*|\s{2,})" + lab + r"\b", L[k]))
        win = " ".join(re.sub(r"\s+", " ", L[k]) for k in range(j - 1, j + 3))
        for piece in spec["words"][key][1]:
            assert piece in win, (path, key, piece, win)
        words[key] = spec["words"][key][0]
        check(path, raw_line(L, j))
    check(path, raw_line(L, m))
    return m, mm, words



# ── 2022-2026 (appended by the BMW 2022-2026 session; the functions above and every 2015-2021 fact are unchanged) ────────────
# From the Quarterly Statement to 31 March 2022 the quarter and period tables change layout three times (separate quarter and
# six- or nine-month tables to 2023; from 2024 one table with the quarter and the period side by side; from 2026 'Earnings per
# ordinary share'), and the annual reports' 'BMW Group in Figures' split its five-year rows over one or two tables. The readers
# below take every figure by its label and its column: a figure belongs to the header column its right edge aligns with (the
# tables are right-aligned), so a footnote marker or a neighbouring column's text never enters a figure. Each quarter's
# published Automotive EBIT margin, each annual report's five-year margins and each period's sum of its quarters are asserted.

QH = re.compile(r"(1st|2nd|3rd|4th) quarter (20\d\d)")
YH = re.compile(r"(?:1 January to )?(\d{1,2} (?:March|June|September) (20\d\d))")
NUMP = re.compile(r"(?<![\w.,/])(?:[–-]\s?)?\d{1,3}(?:,\d{3})*(?:\.\d+)?(?![\w,/])")

def headers(L, lo=0, hi=None):
    """table header lines: (line, [(kind, year, end_col)]): a line with 'Nth quarter YYYY' headings, or with two or more
    closing dates under '1 January to'; the year-to-date columns' end is the closing date's"""
    out = []
    hi = len(L) if hi is None else hi
    for i in range(max(lo, 1), hi):
        qs = [("q", int(m.group(2)), m.end()) for m in QH.finditer(L[i])]
        jan = "January to" in L[i - 1] or "January to" in L[i]
        ys = [("ytd", int(m.group(2)), m.end()) for m in YH.finditer(L[i])] if jan else []
        if not qs and len(ys) < 2:
            continue
        cols = qs + ys + [("chg", None, m.end()) for m in re.finditer(r"Change in %", L[i])]
        out.append((i, sorted(set(cols), key=lambda c: c[2])))
    return out


def values(L, i, cols, tol=9):
    """numbers on line i mapped to the nearest column end (right-aligned), within TOL characters"""
    out = {}
    for m in NUMP.finditer(L[i]):
        e = m.end()
        best = min(cols, key=lambda c: abs(c[2] - e))
        if abs(best[2] - e) <= tol:
            v = float(m.group(0).replace("–", "-").replace(" ", "").replace(",", ""))
            out.setdefault((best[0], best[1]), v)
    return out


def tables(L):
    hs = headers(L)
    return [(h, cols, hs[k + 1][0] if k + 1 < len(hs) else len(L)) for k, (h, cols) in enumerate(hs)]


def lab(label):
    return re.compile(r"(?:^\s*|\s{2,})" + label + r"(?=[\s¹²³⁴⁵\d,]|$)")


CONT = re.compile(r"^(?:\s|and taxes|result|\(EBIT\)|\(EBT\)|€ million|units|€|%|\*|[¹²³⁴⁵]|\d{1,2}(?:,\s?\d{1,2})*(?=\s{2}))*")


def rowv(L, label, lo, hi, cols, need):
    """(line, value line, {col: value}) of the first line in LO..HI labelled LABEL whose values include every column in NEED:
    on the label's own line, or, where the label line holds nothing after the label, on one of the two lines below (a wrapped
    label) whose text before its figures is only units, '(EBIT)', '(EBT)', 'result' or a footnote marker"""
    pat = lab(label)
    for i in range(lo, hi):
        m = pat.search(L[i])
        if not m:
            continue
        v = values(L, i, cols)
        first = NUMP.search(L[i], m.end())
        if v and first and re.sub(r"\s+", "", CONT.sub("", L[i][m.end():first.start()])):
            continue                                   # another column's text after the label (a footnote beside a row)
        if all(c in v for c in need):
            return i, i, v
        if v or not re.fullmatch(r"[\s\d,¹²³⁴⁵]*", L[i][m.end():]):
            continue
        for k in (i + 1, i + 2):
            first = NUMP.search(L[k])
            if not first:
                continue
            left = L[k][:first.start()]
            text = left[m.start():] if len(left) > m.start() else ""
            if re.sub(r"\s+", "", CONT.sub("", text)):
                break
            v = values(L, k, cols)
            if all(c in v for c in need):
                return i, k, v
            break
    return None


def fig3(path, L, period, fy):
    """the quarter ('q') or period ('ytd') figures of fiscal year FY and the year before, from the first table holding each"""
    need = [(period, fy), (period, fy - 1)]
    f, used = {}, []
    T = [t for t in tables(L) if all(any(c[:2] == n for c in t[1]) for n in need)]
    def get(key, label, after=None, sub=None):
        for h, cols, nxt in T:
            lo = h + 1
            if after:
                a = rowv(L, after, lo, nxt, cols, need)
                if not a:
                    continue
                lo = a[1] + 1
            r = rowv(L, label, lo, nxt, cols, need)
            if r:
                f[key] = [r[2][need[0]], r[2][need[1]]]
                used.append(r[1])
                return r
        raise KeyError((path, period, fy, key))
    get("rev", r"Group revenues")
    get("rev_auto", r"Automotive", after=r"Group revenues")
    get("ebit_auto", r"Automotive", after=r"Group profit(?: ?/ ?loss)? before financial(?: result)?")
    get("pbt", r"Group profit(?: ?/ ?loss)? before tax")
    get("pbt_auto", r"Automotive", after=r"Group profit(?: ?/ ?loss)? before tax")
    get("pbt_financial", r"Financial Services", after=r"Group profit(?: ?/ ?loss)? before tax")
    get("net_profit", r"Group net profit(?: ?/ ?loss)?")
    get("eps", r"Earnings per (?:share of common stock|ordinary share)")
    # deliveries: the Automotive segment's deliveries (the row itself, or its 'Total' line)
    for h, cols, nxt in T:
        a = next((i for i in range(h + 1, nxt) if re.search(r"AUTOMOTIVE SEGMENT", L[i])), None)
        if a is None:
            continue
        d = next((i for i in range(a + 1, min(a + 6, nxt)) if lab(r"Deliveries").search(L[i])), None)
        if d is None:
            continue
        r = rowv(L, r"Deliveries", d, d + 1, cols, need) or rowv(L, r"Total", d + 1, min(d + 8, nxt), cols, need)
        if r:
            f["deliveries"] = [r[2][need[0]], r[2][need[1]]]
            used.append(r[1])
            m = rowv(L, r"EBIT margin", a + 1, min(a + 12, nxt), cols, need)
            if m:
                f["ebit_margin_pub"] = [m[2][need[0]], m[2][need[1]]]
                used.append(m[1])
            break
    if "ebit_margin_pub" not in f:
        for h, cols, nxt in T:
            a = next((i for i in range(h + 1, nxt) if re.search(r"AUTOMOTIVE SEGMENT", L[i])), None)
            m = a is not None and rowv(L, r"EBIT margin", a + 1, min(a + 12, nxt), cols, need)
            if m:
                f["ebit_margin_pub"] = [m[2][need[0]], m[2][need[1]]]
                used.append(m[1])
                break
    assert "deliveries" in f and "ebit_margin_pub" in f, (path, period, fy, f)
    for k in (0, 1):
        assert round(f["ebit_auto"][k] / f["rev_auto"][k] * 100 + 1e-9, 1) == f["ebit_margin_pub"][k], (path, period, f)
    return f, used


YRS = re.compile(r"(?<![0-9])(20[0-9]{2})(?![0-9])")


def year_header(L, i, k=4):
    """the nearest line above I that is a year header (K or more years, no other words but 'in € million' / 'Change in %')"""
    for j in range(i - 1, max(i - 60, 0), -1):
        m = YRS.search(L[j])
        if not m:
            continue
        ys = [int(y) for y in YRS.findall(L[j])]
        rest = re.sub(r"in € million|Change in %|Change|in %|20\d\d|[\s¹²³⁴⁵\d]", "", L[j][m.start():])
        if len(ys) >= k and not rest:
            return j, ys
    raise KeyError(("year header", i))


def trow(path, L, label, start, stop=None, pairs=False):
    """(line, {year: value}) of the first row labelled LABEL from START (the 'BMW Group in Figures' tables)"""
    i, _ = row2(L, label, start, n=0, stop=stop)
    h, ys = year_header(L, i)
    n = len(ys) * (2 if pairs else 1)
    _, v = row2(L, label, i, n=n, stop=i + 1 if stop is None else stop)
    if pairs:
        v = v[0:n:2]
    check(path, raw_line(L, i))
    return i, dict(zip(ys, v[:len(ys)]))


def annual3(path, L):
    """an annual report's 'BMW Group in Figures' (the 2021-2025 layouts: 'Further' or 'Other financial performance figures',
    one table or two) and its BMW AG stock table"""
    a = {}
    s = next(i for i, l in enumerate(L) if re.search(r"^\s*BMW GROUP IN FIGURES\s*$", l))
    g_, a["rev"] = trow(path, L, r"Group revenues", s)
    k = g_
    for sname in SEGS:
        k, a["rev_" + sname] = trow(path, L, sname, k + 1)
    e, _ = row2(L, GROUP_EBIT.replace(" / ", " ?/ ?"), k, n=0)
    k, a["ebit_auto"] = trow(path, L, "Automotive", e + 1)
    p, a["pbt"] = trow(path, L, r"Group profit ?/ ?loss before tax", k)
    k = p
    for sname in SEGS[:3]:
        k, a["pbt_" + sname.split()[0].lower()] = trow(path, L, sname, k + 1)
    t, tx = trow(path, L, r"Group income taxes", k)
    a["taxes"] = {y: -x for y, x in tx.items()}
    n, a["net_profit"] = trow(path, L, r"Group net profit ?/ ?loss", t)
    try:
        q, a["eps"] = trow(path, L, r"Earnings in € per share of common stock ?/ ?preferred stock", s, pairs=True)
    except KeyError:                                   # 2025: a row of its own for the ordinary share
        q, a["eps"] = trow(path, L, r"Earnings in € per ordinary share", s)
    i, a["fcf"] = trow(path, L, r"Free cash flow(?: Automotive segment)?", s)
    # the Automotive EBIT margin of the key performance indicators (one decimal) against EBIT / revenues
    au = next(i for i in range(s, len(L)) if re.search(r"^\s*AUTOMOTIVE SEGMENT\s*$", L[i]))
    m, pub = trow(path, L, r"EBIT margin in %", au)
    for y in a["rev"]:
        if y in pub:
            assert round(a["ebit_auto"][y] / a["rev_Automotive"][y] * 100 + 1e-9, 1) == pub[y], (path, y, pub)
    # the BMW AG stock table: issued shares and shares bought back (in 1,000), the dividend per common (ordinary) share
    st = next(i for i in range(len(L)) if re.search(r"(?:^\s*|\s{2,})(?:COMMON STOCK|ORDINARY SHARE)\s*$", L[i])
              and any(re.search(r"Number of (?:issued )?shares in 1,000", L[j]) for j in range(i + 1, i + 3)))
    h, ys = year_header(L, st, k=3)
    def srow(label, frm):
        i, v = row2(L, label, frm, n=0)
        tail = L[i][re.search(label, L[i]).end():]
        if not re.search(r"\d|[–-]", tail):          # 'in' / '1,000' wrapped (2022), a line of the next column between
            k = next(k for k in (i + 1, i + 2) if re.search(r"(?:^|\s{2,})1,000\s", L[k]))
            check(path, raw_line(L, i))
            i, tail = k, re.split(r"(?:^|\s{2,})1,000(?=\s)", L[k], maxsplit=1)[1]
        toks = re.findall(r"\d[\d,]*(?:\.\d+)?|(?<=\s)[–-](?=\s|$)", tail)
        toks = [x for x in toks if not re.fullmatch(r"\d", x)]          # footnote markers ('8.50 3')
        vals = [float(x.replace(",", "")) if x not in ("–", "-") else 0.0 for x in toks]
        check(path, raw_line(L, i))
        return i, dict(zip(ys, vals))

    shares = {}
    i, c_iss = srow(r"Number of (?:issued )?shares in 1,000", st)
    c_bb = {}
    b = next((j for j in range(i + 1, i + 4) if re.search(r"Shares bought back", L[j])), None)
    if b is not None:
        i, c_bb = srow(r"Shares bought back as of reporting date in(?: 1,000)?", b)
    pr = next(j for j in range(i, i + 30) if re.search(r"(?:^\s*|\s{2,})(?:PREFERRED STOCK|PREFERRED SHARE)\s*$", L[j]))
    i, p_iss = srow(r"Number of (?:issued )?shares in 1,000", pr)
    p_bb = {}
    b = next((j for j in range(i + 1, i + 4) if re.search(r"Shares bought back", L[j])), None)
    if b is not None:
        i, p_bb = srow(r"Shares bought back as of reporting date in(?: 1,000)?", b)
    a["shares_issued_k"] = {y: c_iss[y] + p_iss[y] for y in c_iss if y in p_iss}
    a["shares_bought_back_k"] = {y: c_bb.get(y, 0.0) + p_bb.get(y, 0.0) for y in a["shares_issued_k"]}
    a["shares_k"] = {y: a["shares_issued_k"][y] - a["shares_bought_back_k"][y] for y in a["shares_issued_k"]}
    d = next(j for j in range(i, i + 40) if re.search(r"^\s*(?:\S.*\s{2,})?Dividend\s*$", L[j]))
    i, dv = srow(r"(?:Common stock|Ordinary share)", d)
    last = max(a["rev"])
    col = re.search(r"(?:COMMON STOCK|ORDINARY SHARE)", L[st]).start()     # the proposal paragraph: the column left of the table
    frags = [L[k][:col].strip() for k in range(max(st - 25, 0), st + 25) if L[k][:col].strip()]
    txt = ""
    for f in frags:
        txt = (txt[:-1] + f) if txt.endswith("-") else (txt + " " + f).strip()
    m = re.search(r"pay a dividend of € ?(\d+\.\d\d) (?:per share of common stock|for each share of common stock entitled to "
                  r"receive a dividend|for each ordinary share entitled to receive a dividend)", txt)
    assert m, (path, "the dividend proposal sentence")
    prop = float(m.group(1))
    assert abs(dv[last] - prop) < 1e-9 or f"{dv[last]:.3f}".startswith(m.group(1)), (path, dv[last], prop)  # '6.002': 6.00 and footnote 2
    dv[last] = prop
    a["dividend"] = dv
    a["dividend_quote"] = m.group(0)
    pos, used = 0, []                                  # the column fragments the proposal sentence spans, each checked
    for f in frags:
        k = txt.find(f.rstrip("-"), pos)
        if k < 0:
            continue
        if k < m.end() and k + len(f) > m.start():
            used.append(f)
        pos = max(pos, k)
    for f in used:
        check(path, f)
    return a


def ten_year3(path, L):
    """the ten-year comparison (one ten-column table): automobile deliveries, revenues and profit before tax"""
    s, h = next((i, j) for i, l in enumerate(L) if re.sub(r"[\s­]", "", l) == "BMWGROUPTEN-YEARCOMPARISON"
                for j in range(i + 1, i + 8) if len(YRS.findall(L[j])) >= 10)
    ys = [int(y) for y in YRS.findall(L[h])][:10]
    out = {}
    for key, lab, frm in (("deliveries", r"(?:Automobiles|Automotive)", find_after(L, h, r"^\s*DELIVERIES\s*$")),
                          ("rev", r"Revenues", h), ("pbt", r"(?:Profit|Earnings) before tax", h)):
        i, v = row2(L, lab, frm, n=10)
        assert len(v) >= 10, (path, key, v)
        out[key] = dict(zip(ys, v[:10]))
        check(path, raw_line(L, i))
    return out


def find_after(L, i, pat):
    return next(j for j in range(i, len(L)) if re.search(pat, L[j]))


def segments(line):
    """(start column, text) of each run of text separated by three or more spaces"""
    return [(m.start(), m.group(0)) for m in re.finditer(r"\S(?:.*?\S)?(?=\s{3,}|\s*$)", line)]


def phrase(path, L, rx, start=0, n=2):
    """the column text holding RX: a run of segments in one column on up to N successive lines (a wrapped phrase or sentence;
    a line ending in a hyphen or a soft hyphen joined without a space); every segment the match spans is added to the checklist
    (verbatim.py checks each word for word)"""
    rx = re.compile(rx)
    for i in range(start, len(L)):
        for c, s0 in segments(L[i]):
            parts, spans, text, last = [s0], [], "", i
            def add(seg):
                nonlocal text
                clean = seg.replace("\u00ad", "")
                if not text:
                    a0 = 0
                    text = clean
                elif parts_end[0]:
                    text = text[:-1] + clean if text.endswith("-") else text + clean
                    a0 = len(text) - len(clean)
                else:
                    text = text + " " + clean
                    a0 = len(text) - len(clean)
                spans.append((a0, len(text)))
                parts_end[0] = seg.endswith(("-", "\u00ad"))
            parts_end = [False]
            add(s0)
            for _ in range(n):
                m = rx.search(text)
                if m:
                    for p, (x, y) in zip(parts, spans):
                        if x < m.end() and y > m.start():
                            check(path, re.sub(r"\s+", " ", p).strip())
                    return i, m, text
                k = next((k for k in range(last + 1, min(last + 4, len(L)))
                          if any(abs(c2 - c) <= 4 for c2, _ in segments(L[k]))), None)
                if k is None:
                    break
                s2 = next(t for c2, t in segments(L[k]) if abs(c2 - c) <= 4)
                parts.append(s2)
                add(s2)
                last = k
    raise KeyError((path, rx.pattern))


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
    # (the reports' 'upper half of the target range' sentences, Q1 2016 and Q2 2017, describe the quarter's own margin, not the
    # outlook: the outlook tables keep 'between 8 and 10' in every report, so no words note is recorded)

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

    # ── 2018-2021 (appended by the BMW 2018-2021 session; every source, print and vintage above is unchanged) ─────────────────
    D2 = f"{IR}/downloads/en"
    docs18 = {
        "BM10": ("BMW-GB17_en_Finanzbericht_ONLINE.txt", "BMW Group Annual Report 2017", f"{D2}/2018/gb/BMW-GB17_en_Finanzbericht_ONLINE.pdf"),
        "BM11": ("Q1_2018_BMW_Group_EN_Online.txt", "BMW Group Quarterly Report to 31 March 2018", f"{D2}/2018/Quartalsbericht/Q1_2018_BMW_Group_EN_Online.pdf"),
        "BM12": ("Q2_2018_BMW_Group_EN_Online.txt", "BMW Group Quarterly Report to 30 June 2018", f"{D2}/2018/Quartalsbericht/Q2_2018_BMW_Group_EN_Online.pdf"),
        "BM13": ("Q3_2018_BMW_Group_EN_Online.txt", "BMW Group Quarterly Report to 30 September 2018", f"{D2}/2018/Quartalsbericht/Q3_2018_BMW_Group_EN_Online.pdf"),
        "BM14": ("BMW-GB18_en_Finanzbericht_190315_ONLINE.txt", "BMW Group Annual Report 2018", f"{D2}/2019/gb/BMW-GB18_en_Finanzbericht_190315_ONLINE.pdf"),
        "BM15": ("Q1_2019_BMW_Group_EN_Online.txt", "BMW Group Quarterly Statement to 31 March 2019", f"{D2}/2019/q1/Q1_2019_BMW_Group_EN_Online.pdf"),
        "BM16": ("Q2_2019_BMW_Group_EN_Online.txt", "BMW Group Quarterly Report to 30 June 2019", f"{D2}/2019/q2/Q2_2019_BMW_Group_EN_Online.pdf"),
        "BM17": ("Q3_2019_BMW_Group_EN_Online.txt", "BMW Group Quarterly Statement to 30 September 2019", f"{D2}/2019/q3/Q3_2019_BMW_Group_EN_Online.pdf"),
        "BM18": ("BMW-GB19_en_Finanzbericht.txt", "BMW Group Annual Report 2019", f"{D2}/2020/gb/BMW-GB19_en_Finanzbericht.pdf"),
        "BM19": ("Q1_2020_BMW_Group_EN_Online.txt", "BMW Group Quarterly Statement to 31 March 2020", f"{D2}/2020/q1/Q1_2020_BMW_Group_EN_Online.pdf"),
        "BM20": ("Q2_2020_BMW_Group_EN_Online.txt", "BMW Group Quarterly Report to 30 June 2020", f"{D2}/2020/q2/Q2_2020_BMW_Group_EN_Online.pdf"),
        "BM21": ("Q3_2020_BMW_Group_EN_Online.txt", "BMW Group Quarterly Statement to 30 September 2020", f"{D2}/2020/q3/Q3_2020_BMW_Group_EN_Online.pdf"),
        "BM22": ("BMW-Group-Bericht-2020-EN.txt", "BMW Group Report 2020", f"{D2}/2021/bericht/BMW-Group-Bericht-2020-EN.pdf"),
        "BM23": ("BMW-Group-Q1-2021-EN.txt", "BMW Group Quarterly Statement to 31 March 2021", f"{D2}/2021/q1/BMW-Group-Q1-2021-EN.pdf"),
        "BM24": ("BMW-Group-Halbjahresbericht-2021-EN.txt", "BMW Group Half-Year Report to 30 June 2021", f"{D2}/2021/q2/BMW-Group-Halbjahresbericht-2021-EN.pdf"),
        "BM25": ("BMW_Q3-2021_EN.txt", "BMW Group Quarterly Statement to 30 September 2021", f"{D2}/2021/q3/BMW_Q3-2021_EN.pdf"),
    }
    docs.update(docs18)
    T.update({k: load(D, v[0]) for k, v in docs18.items()})
    # publication dates: the financial calendar of the report before; from 2019 the first- and third-quarter statements and the
    # half-year reports carry none, so the latest annual report's calendar dates them (each label as that calendar prints it)
    cal18 = {"BM10": ("BM9", "Annual Report 2017"), "BM11": ("BM10", "Quarterly Report to 31 March 2018"),
             "BM12": ("BM11", "Quarterly Report to 30 June 2018"), "BM13": ("BM12", "Quarterly Report to 30 September 2018"),
             "BM14": ("BM13", "Annual Report 2018"), "BM15": ("BM14", "Quarterly Report to 31 March 2019"),
             "BM16": ("BM14", "Quarterly Report to 30 June 2019"), "BM17": ("BM14", "Quarterly Report to 30 September 2019"),
             "BM18": ("BM14", "Annual Report 2019"), "BM19": ("BM18", "Quarterly Statement to 31 March 2020"),
             "BM20": ("BM18", "Quarterly Report to 30 June 2020"), "BM21": ("BM18", "Quarterly Statement to 30 September 2020"),
             "BM22": ("BM18", "Annual Report 2020"), "BM23": ("BM22", "Quarterly Statement to 31 March 2021"),
             "BM24": ("BM22", "Half-Year Report to 30 June 2021"), "BM25": ("BM22", "Quarterly Statement to 30 September 2021")}
    for sid, (cid, label) in cal18.items():
        path, L = T[cid]
        d, quote, parts = calendar2(L, label)
        if sid == "BM10":
            assert (d, quote) == (calendar_date(L, label)[:2]), (d, quote)
        check(path, *parts)
        released[sid] = d
        pub = next_trading_day(d, days)
        sources[sid] = {"published": pub, "released": d,
                        "release_time": (f"released {d} ('{quote}', the financial calendar of the {docs[cid][1].replace('BMW Group ', '')}); "
                                         f"no BMW document states the time of day, so it counts from the next Xetra trading day, {pub}"),
                        "title": docs[sid][1], "url": docs[sid][2], "listed_on": CR_PAGE}
    d, quote, parts = calendar2(T["BM22"][1], "BMW Group Report 2021")
    check(T["BM22"][0], *parts)
    nxt["AR21"] = f"BMW Group Report 2021 (scheduled for {dt.date.fromisoformat(d).day} {dt.date.fromisoformat(d):%B %Y} in the financial calendar)"

    # ── the quarters (the 'Further performance figures' tables; the Q2 and Q3 reports also print the half-year or nine months) ──
    QSID = {"Q1 2018": "BM11", "Q2 2018": "BM12", "Q3 2018": "BM13", "Q1 2019": "BM15", "Q2 2019": "BM16", "Q3 2019": "BM17",
            "Q1 2020": "BM19", "Q2 2020": "BM20", "Q3 2020": "BM21", "Q1 2021": "BM23", "Q2 2021": "BM24", "Q3 2021": "BM25"}
    for qlab, sid in QSID.items():
        path, L = T[sid]
        b = blocks(L)
        s = next(i for i, k in b if k == "q")
        f = figures2(path, L, s)
        margin_check2(path, L, s, f)
        q[qlab] = {"q": f}
        if not qlab.startswith("Q1"):
            s9 = next(i for i, k in b if k == "ytd")
            q[qlab]["ytd"] = figures2(path, L, s9)
            margin_check2(path, L, s9, q[qlab]["ytd"])
            prior = [x for x in QSID if x[-4:] == qlab[-4:] and x < qlab]
            for key in ("rev", "pbt", "net_profit"):      # the period is the sum of its quarters, as each report prints them
                tot = q[qlab]["q"][key][0] + sum(q[x]["q"][key][0] for x in prior)
                assert abs(tot - q[qlab]["ytd"][key][0]) <= 1, (qlab, key, tot, q[qlab]["ytd"][key][0])
    # ── the annual reports ──
    A17 = annual(*T["BM10"], [2013, 2014, 2015, 2016, 2017])
    A18 = annual2(*T["BM14"], [2014, 2015, 2016, 2017, 2018])
    A19 = annual2(*T["BM18"], [2015, 2016, 2017, 2018, 2019])
    A20 = annual2(*T["BM22"], [2016, 2017, 2018, 2019, 2020])
    X17 = ten_year(*T["BM10"])
    X18, X19, X20 = ten_year2(*T["BM14"]), ten_year2(*T["BM18"]), ten_year2(*T["BM22"])
    for A, X in ((A17, X17), (A18, X18), (A19, X19), (A20, X20)):
        for yy in A["rev"]:
            assert A["rev"][yy] == X["rev"][yy] and A["pbt"][yy] == X["pbt"][yy], (yy, "five-year vs ten-year")
    q["Q4 2017"] = {"q": q4(A17, X17, q["Q3 2017"]["ytd"], 2017), "derived": True}
    q["Q4 2018"] = {"q": q4(A18, X18, q["Q3 2018"]["ytd"], 2018), "derived": True}
    q["Q4 2019"] = {"q": q4(A19, X19, q["Q3 2019"]["ytd"], 2019), "derived": True}
    q["Q4 2020"] = {"q": q4(A20, X20, q["Q3 2020"]["ytd"], 2020), "derived": True}
    # the outlook tables: the Automotive EBIT margin row and the words for Group profit before tax, deliveries and (to the 2018
    # outlook) Automotive revenues, each in the column the report prints last (the forecast, or its revision in 2021)
    W = lambda text, *pieces: (text, list(pieces) or [text])
    o18 = {"pbt": W("in line with last year’s level", "in line with last", "year’s level"), "deliveries": W("slight increase"),
           "revenues": W("slight increase")}
    o18q3 = {"pbt": W("moderate decrease"), "deliveries": W("slight increase"), "revenues": W("slight decrease")}
    o19 = {"pbt": W("significant decrease"), "deliveries": W("slight increase")}
    o20 = {"pbt": W("significant decrease"), "deliveries": W("significant decrease")}
    o21 = {"pbt": W("Significant increase"), "deliveries": W("Solid increase")}
    MR = lambda prev, adj, tail: r"(?:^\s*|\s{2,})EBIT margin\s+%\s+(" + prev + r")\s+(" + adj + r")\s+" + tail + r"(?:\s{2,}|\s*$)"
    SPEC = {"BM10": (MR(r"8\.9", r"9\.2", "between 8 and 10"), (8.0, 10.0), "between 8 and 10", None, o18),
            "BM11": (MR(r"8\.9", r"9\.2", "between 8 and 10"), (8.0, 10.0), "between 8 and 10", None, o18),
            "BM12": (MR(r"8\.9", r"9\.2", "between 8 and 10"), (8.0, 10.0), "between 8 and 10", None, o18),
            "BM13": (MR(r"8\.9", r"9\.2", "at least 7"), None, "at least 7", None, o18q3),
            "BM14": (MR(r"7\.2", "–", "between 6 and 8"), (6.0, 8.0), "between 6 and 8", None, o19),
            "BM15": (MR(r"7\.2", "–", r"between 4\.5 and 6\.5"), (4.5, 6.5), "between 4.5 and 6.5", None, o19),
            "BM16": (MR(r"7\.2", "–", r"between 4\.5 and 6\.5"), (4.5, 6.5), "between 4.5 and 6.5", None, o19),
            "BM17": (MR(r"7\.2", "–", r"between 4\.5 and 6\.5"), (4.5, 6.5), "between 4.5 and 6.5", None, o19),
            "BM18": (MR(r"4\.9", "–", "between 2 and 4"), (2.0, 4.0), "between 2 and 4", None, o20),
            "BM19": (MR(r"4\.9", "–", "between 0 and 3"), (0.0, 3.0), "between 0 and 3", None, o20),
            "BM20": (MR(r"4\.9", "–", "between 0 and 3"), (0.0, 3.0), "between 0 and 3", None, o20),
            "BM21": (MR(r"4\.9", "–", "between 0 and 3"), (0.0, 3.0), "between 0 and 3", None, o20),
            "BM22": (MR(r"2\.7", "–", "between 6 and 8"), (6.0, 8.0), "between 6 and 8", None, o21),
            "BM23": (MR(r"2\.7", "–", "between 6 and 8"), (6.0, 8.0), "between 6 and 8", None, o21),
            "BM24": (MR(r"2\.7", "–", r"between 6 and 8\s+between 7 and 9"), (7.0, 9.0), "between 7 and 9", "between 6 and 8", o21),
            "BM25": (MR(r"2\.7", "–", r"between 6 and 8\s+between 9\.5 and 10\.5"), (9.5, 10.5), "between 9.5 and 10.5",
                     "between 6 and 8", o21)}
    for sid, (mre, rng, quote, was, wspec) in SPEC.items():
        path, L = T[sid]
        m, mm, words = outlook2(path, L, {"margin_re": mre, "words": wspec})
        O[sid] = {"margin_range": list(rng) if rng else None, "margin_quote": quote, "words": words,
                  "margin_prior_year": float(mm.group(1)), "margin_adjusted": None if mm.group(2) == "–" else float(mm.group(2))}
        if not rng:
            O[sid]["margin_bound"] = float(re.search(r"at least ([\d.]+)", quote).group(1))
        if was:
            O[sid]["margin_was"] = was

    def print18(qlab, sid, extra_src=None, next_print=""):
        p = print_rec(qlab, sid, extra_src, sid, next_print)
        o, ol = O[sid], p["outlook"]
        if o["margin_adjusted"] is not None:   # the outlook table states last year's margin restated (IFRS 15): the step's base
            ol["auto_ebit_margin_base"] = o["margin_adjusted"]
            ol["auto_ebit_margin_base_note"] = (f"the outlook table's '{p['fy'] - (0 if p['q'] == 4 else 1)} adjusted' column "
                                                f"({o['margin_adjusted']:g}%, against {o['margin_prior_year']:g}% reported)")
        if "margin_bound" in o:
            ol["auto_ebit_margin_bound"] = o["margin_bound"]
        if "margin_was" in o:
            ol["auto_ebit_margin_was"] = o["margin_was"]
        return p

    nxt.update({sid: f"{cal18[sid][1]} (scheduled for {dt.date.fromisoformat(released[sid]).day} "     # the calendar's own label
                     f"{dt.date.fromisoformat(released[sid]):%B %Y} in the financial calendar)" for sid in docs18})
    order = [("Q4 2017", "BM10", "BM9"), ("Q1 2018", "BM11", None), ("Q2 2018", "BM12", None), ("Q3 2018", "BM13", None),
             ("Q4 2018", "BM14", "BM13"), ("Q1 2019", "BM15", None), ("Q2 2019", "BM16", None), ("Q3 2019", "BM17", None),
             ("Q4 2019", "BM18", "BM17"), ("Q1 2020", "BM19", None), ("Q2 2020", "BM20", None), ("Q3 2020", "BM21", None),
             ("Q4 2020", "BM22", "BM21"), ("Q1 2021", "BM23", None), ("Q2 2021", "BM24", None), ("Q3 2021", "BM25", None)]
    for k, (qlab, sid, extra) in enumerate(order):
        nx = nxt[order[k + 1][1]] if k + 1 < len(order) else nxt["AR21"]
        prints.append(print18(qlab, sid, extra, nx))

    # ── the history vintages of 2018-2021 (the Annual Reports 2017-2019 and the BMW Group Report 2020) ──
    def vintage2(sid, A, X, prev):
        p, L = T[sid]
        ys = sorted(A["eps"])
        last = ys[-1]
        eps = {str(y): A["eps"][y] for y in ys}
        shares = {str(y): round(A["shares_k"][y] / 1000, 3) for y in ys}
        carried = []
        for y, v in prev["eps_normalized"].items():      # the earlier years the five-year table no longer prints
            if y not in eps and int(y) > last - 10:
                eps[y], shares[y] = v, prev["diluted_shares_m"][y]
                carried.append(y)
        eps, shares = dict(sorted(eps.items())), dict(sorted(shares.items()))
        rev = {str(y): round(X["rev"][y] / 1000, 3) for y in sorted(X["rev"]) if y > last - 10}
        restated = [y for y in ys if str(y) in prev["eps_normalized"] and prev["eps_normalized"][str(y)] != A["eps"][y]]
        grp = [[s, round(A["rev_" + s][last] / 1000, 3), pct(A["rev_" + s][last - 1], A["rev_" + s][last])] for s in SEGS]
        fcf = A["fcf"][last] if "fcf" in A else nums(L[find(L, r"Free cash flow Automotive segment\s+[\d,]+\s+[\d,]+")])[4]
        v = {"published": sources[sid]["published"], "source": sid, "kind": "annual report", "fy_label": f"FY{last % 100:02d}",
             "eps_normalized": eps, "eps_excluded": {},
             "eps_basis": ("earnings per share of common stock as the report's 'BMW Group in figures' table prints it (basic, which "
                           "the notes state equals diluted), the first figure of each 'common / preferred' pair"),
             "revenue_eur_b": rev, "diluted_shares_m": shares,
             "normalization": (f"IFRS earnings per share of common stock, {ys[0]}-{last} from the {last} report's five-year table"
                               + (f" ({', '.join(str(y) for y in restated)} as that report restates "
                                  f"{'it' if len(restated) == 1 else 'them'})" if restated else "")
                               + (f"; {', '.join(carried)} carried from the {prev['fy_label']} vintage ({prev['source']}), which the "
                                  f"{last} report's tables no longer print" if carried else "")
                               + "; no year's listed one-off items reach half of its profit (the AAPL FY2002 test and its mirror), "
                                 "so none is adjusted or excluded"),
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
             "fcf_label": f"FY{last % 100:02d}", "fcf_b": round(fcf / 1000, 3),
             "fcf_note": "(the Automotive segment's free cash flow as the report states it)"}
        return v

    def quote_from(sid, frag, sentence, before=3, after=6, width=72, pad=6):
        """a sentence from one column of a report page, its line fragments checked word for word."""
        p, L = T[sid]
        i = next(i for i, l in enumerate(L) if frag in l)
        c0 = L[i].index(frag)
        while c0 > 0 and L[i][c0 - 1] != " ":
            c0 -= 1
        lo = max(0, c0 - pad)
        text, frags = column_text(L, i - before, i + after, lo, lo + width)
        m = re.search(sentence, text)
        assert m, (sid, frag, text)
        for f in frags:
            check(p, f)
        return m.group(0)

    V17 = vintage2("BM10", A17, X17, V16)
    V18 = vintage2("BM14", A18, X18, V17)
    V19 = vintage2("BM18", A19, X19, V18)
    V20 = vintage2("BM22", A20, X20, V19)
    assert V17["fcf_b"] == 4.459 and V17["dividend"]["annual"] == 4.0, (V17["fcf_b"], V17["dividend"])
    for v in (V17, V18, V19, V20):
        txt = open(T[v["source"]][0], encoding="utf-8").read()
        assert not re.search(r"(?i)\bcyclical", txt), (v["source"], "a 'cyclical' word needs reading first")
        assert "Proposed by management" in txt or "Proposal by management" in txt
        check(T[v["source"]][0], "Proposed by management" if "Proposed by management" in txt else "Proposal by management")
        v["cyclical_note"] = f"no BMW report public by the date calls its business cyclical (the {v['fy_label'][2:]} report has no 'cyclical')"
    V17["business_quote"] = quote_from("BM10", "only manufacturer that focuses", r"It is the only manufacturer that focuses exclusively on the premium segment with all its brands\.")
    V18["business_quote"] = quote_from("BM14", "It is the only manufacturer that focuses", r"It is the only manufacturer that focuses exclusively on the premium segment with all its brands\.", before=1, after=3)
    V19["business_quote"] = quote_from("BM18", "of automobiles and motorcycles in the premium seg-", r"Based in Munich[^.]*premium segment worldwide\.", before=4, after=2)
    V20["business_quote"] = quote_from("BM22", "facturers of automobiles and motorcycles in the premium", r"The BMW Group is one of the most successful manufacturers of automobiles and motorcycles in the premium segment worldwide\.", before=1, after=2, pad=0)
    for v in (V17, V18, V19, V20):
        v["cyclical_note"] = v["cyclical_note"].replace(f"(the {v['fy_label'][2:]} report", f"(the Annual Report 20{v['fy_label'][2:]}")
    # EV (live 2020-01-01, scoped to battery-electric vehicles displacing ICE powertrains): each annual report's own risk words
    V18["ev_quote"] = quote_from("BM14", "At present, the BMW Group sees increasingly", r"At present, the BMW Group sees increasingly restrictive vehicle emissions regulations, particularly for conventional drivetrain systems[^.]*\.", before=0, after=6, width=74)
    V19["ev_quote"] = quote_from("BM18", "At present, the BMW Group can observe a continu-", r"At present, the BMW Group can observe a continuous trend towards more stringent vehicle emissions regulations, particularly in relation to conventional drivetrain systems\.", before=0, after=3, width=72)
    V18["ev_reading"] = V19["ev_reading"] = ("regulation of conventional drivetrains, which the report answers with BMW's own electrified models: it "
                                            "names no shift of demand from BMW's combustion-engine vehicles to battery-electric ones")
    ev_ack = quote_from("BM22", "A potential further intensification in terms of com-", r"A potential further intensification in terms of competition could put pressure on sales volumes, selling prices and margins\. For instance, the BMW Group could be confronted with supply and demand distortions in the transition from conventionally powered vehicles to alternative drivetrain concepts, despite complying with legal requirements\.", before=0, after=6, width=62)
    events = [{"id": "BM22-EV", "published": sources["BM22"]["published"], "source": "BM22", "theme": "EV",
               "kind": "ev_company_acknowledged", "doc": "BMW Group Report 2020",
               "heading": "Report on Outlook, Risks and Opportunities", "risk_quote": ev_ack,
               "offering": V20["business_quote"],
               "risk_short": "'supply and demand distortions in the transition from conventionally powered vehicles to alternative drivetrain concepts'"}]
    # CRYPTO (live 2020-10-21, scoped to payments networks, banks, exchanges and remittance): each annual report's own words
    for sid in ("BM18", "BM22"):
        assert not re.search(r"(?i)crypto|bitcoin|digital currenc", open(T[sid][0], encoding="utf-8").read()), (sid, "crypto words need reading first")
    assert not re.search(r"(?i)blockchain", open(T["BM18"][0], encoding="utf-8").read()), "blockchain words need reading first"
    crypto = [{"published": sources["BM18"]["published"], "source": "BM18",
               "reading": ("the Annual Report 2019 names no crypto asset, digital currency or blockchain: the theme's scope names no "
                           "carmaker or captive car financier, so it is out of scope (text only)")},
              {"published": sources["BM22"]["published"], "source": "BM22",
               "reading": ("the BMW Group Report 2020 names no crypto asset or digital currency, and blockchain technology only as "
                           "BMW's own tool ('in pilot processes, including blockchain technology'): the theme's scope names no carmaker "
                           "or captive car financier, so it is out of scope (text only)")}]
    check(T["BM22"][0], "in pilot processes, including blockchain technology.")
    vintages18 = [V17, V18, V19, V20]
    for sid in docs18:
        sources[sid]["supports"] = {
            "BM10": "the FY17 history vintage, the Q4 2017 year less the nine months, the 2018 outlook table, the dividend proposal",
            "BM14": "the FY18 history vintage, the Q4 2018 year less the nine months, the 2019 outlook table, the dividend proposal, the risk report's words on conventional drivetrains",
            "BM18": "the FY19 history vintage, the Q4 2019 year less the nine months, the 2020 outlook table, the dividend proposal, the risk report's words on conventional drivetrains",
            "BM22": "the FY20 history vintage, the Q4 2020 year less the nine months, the 2021 outlook table, the dividend proposal, the risk report's words on the transition from conventionally powered vehicles",
            "BM13": "the Q3 2018 quarter, the nine months (for the Q4 2018 figures), the 2018 outlook table, the date of the Annual Report 2018",
            "BM17": "the Q3 2019 quarter and the nine months (for the Q4 2019 figures), the outlook table",
            "BM21": "the Q3 2020 quarter and the nine months (for the Q4 2020 figures), the outlook table",
        }.get(sid, "the quarter's 'BMW Group in figures' table and the outlook table")
    # the Q4 prints' year-ago columns against the Q4 print of the year before: equal unless a later report restates the year
    restated_q4 = {}
    for qa, qb in (("Q4 2017", "Q4 2018"), ("Q4 2018", "Q4 2019"), ("Q4 2019", "Q4 2020")):
        restated_q4[qb] = {k: (q[qa]["q"][k][0], q[qb]["q"][k][1]) for k in ("rev", "pbt", "deliveries", "eps")
                           if q[qa]["q"][k][0] != q[qb]["q"][k][1]}

    # ── 2022-2026 (appended by the BMW 2022-2026 session; every source, print and vintage above is unchanged) ─────────────────
    D3 = f"{IR}/downloads/en"
    docs22 = {
        "BM26": ("BMW-Group-Report-2021-en.txt", "BMW Group Report 2021", f"{D3}/2022/bericht/BMW-Group-Report-2021-en.pdf"),
        "BM27": ("BMW-Group-Q1-2022-en.txt", "BMW Group Quarterly Statement to 31 March 2022", f"{D3}/2022/q1/BMW-Group-Q1-2022-en.pdf"),
        "BM28": ("BMW_Q2-2022_EN.txt", "BMW Group Half-Year Report to 30 June 2022", f"{D3}/2022/q2/BMW_Q2-2022_EN.pdf"),
        "BM29": ("BMW_Q3-2022_EN.txt", "BMW Group Quarterly Statement to 30 September 2022", f"{D3}/2022/q3/BMW_Q3-2022_EN.pdf"),
        "BM30": ("BMW-Group-Report-2022-en.txt", "BMW Group Report 2022", f"{D3}/2023/bericht/BMW-Group-Report-2022-en.pdf"),
        "BM31": ("BMW_Q1-2023_EN.txt", "BMW Group Quarterly Statement to 31 March 2023", f"{D3}/2023/q1/BMW_Q1-2023_EN.pdf"),
        "BM32": ("BMW_Q2-2023_EN.txt", "BMW Group Half-Year Report to 30 June 2023", f"{D3}/2023/q2/BMW_Q2-2023_EN.pdf"),
        "BM33": ("BMW_Q3-2023_EN.txt", "BMW Group Quarterly Statement to 30 September 2023", f"{D3}/2023/q3/BMW_Q3-2023_EN.pdf"),
        "BM34": ("BMW-Group-Report-2023-en.txt", "BMW Group Report 2023", f"{D3}/2024/bericht/BMW-Group-Report-2023-en.pdf"),
        "BM35": ("BMW_Q1-2024_EN.txt", "BMW Group Quarterly Statement to 31 March 2024", f"{D3}/2024/q1/BMW_Q1-2024_EN.pdf"),
        "BM36": ("BMW_Q2-2024_EN.txt", "BMW Group Half-Year Report to 30 June 2024", f"{D3}/2024/q2/BMW_Q2-2024_EN.pdf"),
        "BM37": ("BMW_Q3-2024_EN.txt", "BMW Group Quarterly Statement to 30 September 2024", f"{D3}/2024/q3/BMW_Q3-2024_EN.pdf"),
        "BM38": ("BMW-Group-Report-2024-en.txt", "BMW Group Report 2024", f"{D3}/2025/bericht/BMW-Group-Report-2024-en.pdf"),
        "BM39": ("BMW_Q1-2025_EN.txt", "BMW Group Quarterly Statement to 31 March 2025", f"{D3}/2025/q1/BMW_Q1-2025_EN.pdf"),
        "BM40": ("BMW_Q2-2025_EN.txt", "BMW Group Half-Year Report to 30 June 2025", f"{D3}/2025/q2/BMW_Q2-2025_EN.pdf"),
        "BM41": ("BMW_Q3-2025_EN.txt", "BMW Group Quarterly Statement to 30 September 2025", f"{D3}/2025/q3/BMW_Q3-2025_EN.pdf"),
        "BM42": ("BMW-Group-Report-2025-en.txt", "BMW Group Report 2025", f"{D3}/2026/bericht/BMW-Group-Report-2025-en.pdf"),
        "BM43": ("BMW_Q1-2026-EN.txt", "BMW Group Quarterly Statement to 31 March 2026", f"{D3}/2026/q1/BMW_Q1-2026-EN.pdf"),
        "BM44": ("BMW_Q2-2026-EN.txt", "BMW Group Half-Year Report to 30 June 2026", f"{D3}/2026/q2/BMW_Q2-2026-EN.pdf"),
        "BM45": ("BMW_Q3-2026-EN.txt", "BMW Group Quarterly Statement to 30 September 2026", f"{D3}/2026/q3/BMW_Q3-2026-EN.pdf"),
    }
    docs.update(docs22)
    T.update({k: load(D, v[0]) for k, v in docs22.items()})
    # publication dates: the latest annual report's financial calendar (each label as that calendar prints it); the BMW Group
    # Report 2021 by the BMW Group Report 2020's calendar (as the 2018-2021 session's 'next print' read it). No calendar published
    # before the BMW Group Report 2025 lists it (the Report 2024's covers 2025 only), so its own calendar's Annual Conference dates it
    def calendar3(L, label):
        h = max(i for i, l in enumerate(L) if re.sub(r"\s", "", l).upper() == "FINANCIALCALENDAR")
        return calendar2(L[h:], label)
    cal22 = {"BM26": ("BM22", "BMW Group Report 2021"),
             "BM27": ("BM26", "Quarterly Statement to 31 March 2022"), "BM28": ("BM26", "Half-Year Report to 30 June 2022"),
             "BM29": ("BM26", "Quarterly Statement to 30 September 2022"), "BM30": ("BM26", "BMW Group Report 2022"),
             "BM31": ("BM30", "Quarterly Statement to 31 March 2023"), "BM32": ("BM30", "Half-Year Report to 30 June 2023"),
             "BM33": ("BM30", "Quarterly Statement to 30 September 2023"), "BM34": ("BM30", "BMW Group Report 2023"),
             "BM35": ("BM34", "Quarterly Statement to 31 March 2024"), "BM36": ("BM34", "Half-Year Report to 30 June 2024"),
             "BM37": ("BM34", "Quarterly Statement to 30 September 2024"), "BM38": ("BM34", "BMW Group Report 2024"),
             "BM39": ("BM38", "Quarterly Statement to 31 March 2025"), "BM40": ("BM38", "Half-Year Report to 30 June 2025"),
             "BM41": ("BM38", "Quarterly Statement to 30 September 2025"), "BM42": ("BM42", "BMW Group Annual Conference"),
             "BM43": ("BM42", "Quarterly Statement to 31 March 2026"), "BM44": ("BM42", "Half-Year Report to 30 June 2026"),
             "BM45": ("BM42", "Quarterly Statement to 30 September 2026")}
    prev_d = released["BM25"]
    for sid, (cid, label) in cal22.items():
        path, L = T[cid]
        d, quote, parts = (calendar2 if sid == "BM26" else calendar3)(L, label)
        check(path, *parts)
        assert d > prev_d, (sid, d, prev_d)
        prev_d = released[sid] = d
        pub = next_trading_day(d, days)
        own = (" (no financial calendar published before it lists the report: the BMW Group Report 2024's covers 2025 only; the "
               "report's own calendar opens with its Annual Conference)") if sid == "BM42" else ""
        sources[sid] = {"published": pub, "released": d,
                        "release_time": (f"released {d} ('{quote}', the financial calendar of the {docs[cid][1].replace('BMW Group ', '')})"
                                         f"{own}; no BMW document states the time of day, so it counts from the next Xetra trading day, {pub}"),
                        "title": docs[sid][1], "url": docs[sid][2], "listed_on": CR_PAGE}
    assert released["BM26"] == "2022-03-16" and nxt["AR21"].startswith("BMW Group Report 2021 (scheduled for 16 March 2022")
    # the Report 2024's own calendar gives its Annual Conference an earlier day than the Report 2023's calendar gave the report:
    # the earlier-public calendar's (later) date stands, the conservative reading
    d38, q38, parts38 = calendar3(T["BM38"][1], "BMW Group Annual Conference")
    check(T["BM38"][0], *parts38)
    assert d38 == "2025-03-14" and released["BM38"] == "2025-03-20", (d38, released["BM38"])
    sources["BM38"]["release_time"] = sources["BM38"]["release_time"].replace(
        "; no BMW document", f"; the report's own calendar gives its Annual Conference as '{q38}', six days earlier: the date the calendar "
                             "published before it gives is used, the later and conservative one; no BMW document")

    # ── the quarters (from 2024 the quarter and the period stand side by side in one table) ──
    QSID22 = {"Q1 2022": "BM27", "Q2 2022": "BM28", "Q3 2022": "BM29", "Q1 2023": "BM31", "Q2 2023": "BM32", "Q3 2023": "BM33",
              "Q1 2024": "BM35", "Q2 2024": "BM36", "Q3 2024": "BM37", "Q1 2025": "BM39", "Q2 2025": "BM40", "Q3 2025": "BM41",
              "Q1 2026": "BM43", "Q2 2026": "BM44", "Q3 2026": "BM45"}
    for qlab, sid in QSID22.items():
        path, L = T[sid]
        fy = int(qlab[-4:])
        f, used = fig3(path, L, "q", fy)
        for line in used:
            check(path, raw_line(L, line))
        q[qlab] = {"q": f}
        if not qlab.startswith("Q1"):
            f9, used = fig3(path, L, "ytd", fy)
            for line in used:
                check(path, raw_line(L, line))
            q[qlab]["ytd"] = f9
            prior = [x for x in QSID22 if x[-4:] == qlab[-4:] and x < qlab]
            for key in ("rev", "pbt", "net_profit", "deliveries", "rev_auto", "ebit_auto"):   # the period is the sum of its quarters
                for k in (0, 1):
                    tot = q[qlab]["q"][key][k] + sum(q[x]["q"][key][k] for x in prior) if k == 0 or prior else None
                    if k == 0 or prior:
                        assert abs(tot - f9[key][k]) <= 1, (qlab, key, k, tot, f9[key][k])
        if qlab != "Q1 2022":                   # each year-ago column against the year-ago report's own (equal unless restated)
            ya = f"Q{qlab[1]} {fy - 1}"
            if ya in q:
                for key in ("rev", "pbt", "deliveries"):
                    assert q[ya]["q"][key][0] == f[key][1], (qlab, key, q[ya]["q"][key][0], f[key][1])
    # ── the annual reports ──
    A21, A22, A23, A24, A25 = (annual3(*T[s]) for s in ("BM26", "BM30", "BM34", "BM38", "BM42"))
    X21, X22, X23, X24, X25 = (ten_year3(*T[s]) for s in ("BM26", "BM30", "BM34", "BM38", "BM42"))
    for A, X in ((A21, X21), (A22, X22), (A23, X23), (A24, X24), (A25, X25)):
        for yy in A["rev"]:
            assert A["rev"][yy] == X["rev"][yy] and A["pbt"][yy] == X["pbt"][yy], (yy, "five-year vs ten-year")
    for fy, A, X in ((2021, A21, X21), (2022, A22, X22), (2023, A23, X23), (2024, A24, X24), (2025, A25, X25)):
        q[f"Q4 {fy}"] = {"q": q4(A, X, q[f"Q3 {fy}"]["ytd"], fy), "derived": True}
    # ── the outlook: the Automotive EBIT margin, in each report's own words (from the Report 2023 in prose only) ──
    SPEC22 = {"BM26": (r"EBIT margin of between 7 and 9 % is now", (7.0, 9.0)),
              "BM27": (r"EBIT margin of between 7 and 9 % is now", (7.0, 9.0)),
              "BM28": (r"within a range between 7 and 9 %", (7.0, 9.0)),
              "BM29": (r"within a range between 7 and 9 %", (7.0, 9.0)),
              "BM30": (r"EBIT margin of between 8 and 10 % is forecast", (8.0, 10.0)),
              "BM31": (r"EBIT margin of between 8 and 10 % is forecast", (8.0, 10.0)),
              "BM32": (r"EBIT margin of between 9\.0 and 10\.5 % is now forecast", (9.0, 10.5)),
              "BM33": (r"within a range between 9\.0 and 10\.5 %", (9.0, 10.5)),
              "BM34": (r"EBIT margin of between 8 and 10% is forecast", (8.0, 10.0)),
              "BM35": (r"EBIT margin of between 8 and 10% is forecast", (8.0, 10.0)),
              "BM36": (r"EBIT margin ranging between 8 and 10% is forecast", (8.0, 10.0)),
              "BM37": (r"EBIT margin ranging between 6 and 7% is forecast", (6.0, 7.0)),
              "BM38": (r"EBIT margin is expected to be in the range of 5% to 7%", (5.0, 7.0)),
              "BM39": (r"EBIT margin is expected to be in the range of 5% to 7%", (5.0, 7.0)),
              "BM40": (r"EBIT margin is expected to be in the range of 5% to 7%", (5.0, 7.0)),
              "BM41": (r"EBIT margin is now expected to be between 5% and 6%", (5.0, 6.0)),
              "BM42": (r"EBIT margin for the Automotive segment is expected to be in the range of 4% to 6%", (4.0, 6.0)),
              "BM43": (r"EBIT margin for the Automotive segment is expected to be in the range of 4% to 6%", (4.0, 6.0)),
              "BM44": (r"EBIT margin for the Automotive segment is expected to be in the range of 1% to 3%", (1.0, 3.0)),
              "BM45": (r"EBIT margin in the Automotive segment is now expected to be in a range of –0\.5% to 0\.5%", (-0.5, 0.5))}
    for sid, (rx, rng) in SPEC22.items():
        path, L = T[sid]
        _, m, _ = phrase(path, L, rx.replace(" ", r"\s?"))
        O[sid] = {"margin_range": list(rng), "margin_quote": m.group(0), "words": {}}
    nxt.update({sid: f"{cal22[sid][1]} (scheduled for {dt.date.fromisoformat(released[sid]).day} "
                     f"{dt.date.fromisoformat(released[sid]):%B %Y} in the financial calendar)" for sid in docs22 if sid != "BM42"})
    nxt["BM42"] = (f"BMW Group Report 2025 (its Annual Conference scheduled for {dt.date.fromisoformat(released['BM42']).day} "
                   f"{dt.date.fromisoformat(released['BM42']):%B %Y} in its own financial calendar; no earlier calendar lists it)")
    nxt["AR26"] = "BMW Group Report 2026 (not in the BMW Group Report 2025's financial calendar, which lists 2026's events to the Quarterly Statement to 30 September 2026)"
    order22 = [("Q4 2021", "BM26", "BM25")] + [(x, QSID22[x], None) for x in ("Q1 2022", "Q2 2022", "Q3 2022")] + \
              [("Q4 2022", "BM30", "BM29")] + [(x, QSID22[x], None) for x in ("Q1 2023", "Q2 2023", "Q3 2023")] + \
              [("Q4 2023", "BM34", "BM33")] + [(x, QSID22[x], None) for x in ("Q1 2024", "Q2 2024", "Q3 2024")] + \
              [("Q4 2024", "BM38", "BM37")] + [(x, QSID22[x], None) for x in ("Q1 2025", "Q2 2025", "Q3 2025")] + \
              [("Q4 2025", "BM42", "BM41")] + [(x, QSID22[x], None) for x in ("Q1 2026", "Q2 2026", "Q3 2026")]
    for k, (qlab, sid, extra) in enumerate(order22):
        nx = nxt[order22[k + 1][1]] if k + 1 < len(order22) else nxt["AR26"]
        p = print_rec(qlab, sid, extra, sid, nx)
        p["outlook"].pop("words")
        prints.append(p)

    # ── the history vintages of 2022-2026 (the BMW Group Reports 2021-2025) ──
    # FY2022: the remeasurement gain on BMW's 50% interest in BMW Brilliance held before its full consolidation, tax-neutral, in
    # the financial result; no report prints an EPS without it. The mirror of the AAPL FY2002 test (a one-off benefit above half of
    # the year's profit without it) excludes the year as distorted, as the latest year and then a gap (the NEM FY2019 reading)
    p22, L22 = T["BM30"]
    _, mg, _ = phrase(p22, L22, r"remeasurement gain of\s?€ 7,649 million was recognised", n=3)
    _, mt, _ = phrase(p22, L22, r"The tax-neutral gain recognised in conjunction with the remeas\s?urement", n=3)
    _, mc, _ = phrase(p22, L22, r"first-time consolidation of BMW Brilliance as of 11 February", n=3)
    gain, np22 = 7649.0, A22["net_profit"][2022]
    assert gain > (np22 - gain) / 2, (gain, np22)
    why22 = (f"distorted: the €{gain:,.0f} million gain on the remeasurement of BMW's 50% interest in BMW Brilliance held before its "
             "full consolidation ('remeasurement gain of € 7,649 million was recognised', 'The tax-neutral gain recognised in "
             f"conjunction with the remeasurement'; the {mc.group(0)} 2022) against €{np22 - gain:,.0f} million of the year's "
             f"€{np22:,.0f} million net profit without it: the mirror of the AAPL FY2002 test is met and no BMW report prints an EPS "
             "without it, so the year is excluded (the NEM FY2019 and CHTR FY2016 reading), as the latest year and then a gap, its "
             "days out of the P/E window")

    def vintage3(sid, A, X, prev):
        p, L = T[sid]
        ys = sorted(A["eps"])
        last = ys[-1]
        eps = {str(y): A["eps"][y] for y in ys}
        shares = {str(y): round(A["shares_k"][y] / 1000, 3) for y in ys}
        carried = []
        for y, v in list(prev["eps_normalized"].items()) + [(y, e["eps"]) for y, e in prev["eps_excluded"].items()]:
            if y not in eps and int(y) > last - 10:
                eps[y], shares[y] = v, prev["diluted_shares_m"][y]
                carried.append(y)
        excluded = {}
        if "2022" in eps:
            excluded["2022"] = {"eps": eps.pop("2022"), "why": why22}
        eps, shares = dict(sorted(eps.items())), dict(sorted(shares.items()))
        rev = {str(y): round(X["rev"][y] / 1000, 3) for y in sorted(X["rev"]) if y > last - 10}
        old = {**prev["eps_normalized"], **{y: e["eps"] for y, e in prev["eps_excluded"].items()}}
        restated = [y for y in ys if str(y) in old and old[str(y)] != A["eps"][y]]
        assert not restated, (sid, restated)
        grp = [[s, round(A["rev_" + s][last] / 1000, 3), pct(A["rev_" + s][last - 1], A["rev_" + s][last])] for s in SEGS]
        bb = A["shares_bought_back_k"]
        v = {"published": sources[sid]["published"], "source": sid, "kind": "annual report", "fy_label": f"FY{last % 100:02d}",
             "eps_normalized": eps, "eps_excluded": excluded,
             "eps_basis": ("earnings per share of common stock" + (" (the report's 'ordinary share')" if last >= 2025 else "")
                           + " as the report's 'BMW Group in Figures' prints it (basic, which the notes state equals diluted)"),
             "revenue_eur_b": rev, "diluted_shares_m": shares,
             "normalization": (f"IFRS earnings per share of common stock, {ys[0]}-{last} from the {last} report's five-year table"
                               + (f"; {', '.join(carried)} carried from the {prev['fy_label']} vintage ({prev['source']}), which the "
                                  f"{last} report's tables no longer print" if carried else "")
                               + "; no year's listed one-off items reach half of its profit (the AAPL FY2002 test and its mirror) but "
                               + ("FY2022's, which is excluded" if excluded else "none is adjusted or excluded")),
             "revenue_note": f"Group revenues as the {last} report's ten-year comparison prints them ({min(rev)}-{last}), € bn",
             "shares_note": ("shares of common and preferred stock at year-end, issued less those bought back as of the reporting date "
                             "(BMW AG stock table, in 1,000), M; from 2022 BMW repurchases its own shares (the share buyback "
                             f"programmes: {', '.join(f'{y} {bb[y] / 1000:.3f}M' for y in sorted(bb) if bb[y])} held at year-end), "
                             "so the count falls"),
             "prev_fy_pretax_margin": round(A["pbt"][last] / A["rev"][last] * 100, 2),
             "prev_fy_auto_ebit_margin": round(A["ebit_auto"][last] / A["rev_Automotive"][last] * 100, 2),
             "prev_fy_sales_growth": pct(A["rev"][last - 1], A["rev"][last]),
             "check_year": last, "check_pretax_margin": round(A["pbt"][last] / A["rev"][last] * 100, 2),
             "tax_rate": round(A["taxes"][last] / A["pbt"][last], 4),
             "groups": grp, "groups_basis": f"{last} segment revenues (Automotive, Motorcycles, Financial Services, Other Entities, "
                                            "Eliminations), € bn",
             "dividend": {"annual": A["dividend"][last], "year": last,
                          "note": (f"the dividend per share of common stock for {last} the report proposes ('{A['dividend_quote']}'; the "
                                   "annual general meeting decides it in May)")},
             "fcf_label": f"FY{last % 100:02d}", "fcf_b": round(A["fcf"][last] / 1000, 3),
             "fcf_note": "(the Automotive segment's free cash flow as the report states it)"}
        txt = open(p, encoding="utf-8").read()
        assert not re.search(r"(?i)\bcyclical", txt), (sid, "a 'cyclical' word needs reading first")
        v["cyclical_note"] = (f"no BMW report public by the date calls its business cyclical (the BMW Group Report {last} has no "
                              "'cyclical'" + ("; 'Cyclic Materials' is a company BMW invests in" if "Cyclic Materials" in txt else "") + ")")
        return v

    V21 = vintage3("BM26", A21, X21, V20)
    V22 = vintage3("BM30", A22, X22, V21)
    V23 = vintage3("BM34", A23, X23, V22)
    V24 = vintage3("BM38", A24, X24, V23)
    V25 = vintage3("BM42", A25, X25, V24)
    vintages22 = [V21, V22, V23, V24, V25]
    BQ = {"BM26": r"The BMW Group aims to be the most successful and sustainable premium provider of individual mobility\.",
          "BM30": r"The BMW Group aims to be the most successful and sustainable premium provider of individual mobility\.",
          "BM34": r"The BMW Group aims to be the most successful and sustainable premium provider of individual mobility\.",
          "BM38": r"The BMW Group occupies leading market positions in both the premium segment and the financial services sector\.",
          "BM42": r"The BMW Group develops, manufactures and sells premium automobiles and motorcycles\."}
    for v in vintages22:
        p, L = T[v["source"]]
        v["business_quote"] = phrase(p, L, BQ[v["source"]].replace(" ", r"\s?"), n=4)[1].group(0)
    # EV (live 2020-01-01): each report's risk report keeps the Report 2020's acknowledgement in its own words
    for v in vintages22:
        sid = v["source"]
        p, L = T[sid]
        _, m, _ = phrase(p, L, r"For instance, the BMW Group could[^.]*?transition from conventionally powered vehicles to "
                               r"alternative drive[^.]*\.", n=8)
        events.append({"id": f"{sid}-EV", "published": sources[sid]["published"], "source": sid, "theme": "EV",
                       "kind": "ev_company_acknowledged", "doc": docs[sid][1], "heading": "Risks and Opportunities",
                       "risk_quote": m.group(0), "offering": v["business_quote"],
                       "risk_short": "'" + m.group(0)[m.group(0).index("short-term"):].rstrip(".") + "'"})
        check(p, "Risks and Opportunities")
    # CRYPTO, GENAI and GLP1: each annual report's own words
    for v in vintages22:
        sid = v["source"]
        txt = open(T[sid][0], encoding="utf-8").read()
        assert not re.search(r"(?i)crypto|bitcoin|digital currenc|blockchain", txt), (sid, "crypto words need reading first")
        assert not re.search(r"(?i)GLP-1|obesity|weight-loss", txt), (sid, "GLP-1 words need reading first")
        crypto.append({"published": sources[sid]["published"], "source": sid,
                       "reading": (f"the {docs[sid][1]} names no crypto asset, digital currency or blockchain: the theme's scope names no "
                                   "carmaker or captive car financier, so it is out of scope (text only)")})
    genai, glp1 = [], []
    GQ = {"BM34": r"The development of generative AI is still in its infancy and industrialisation has only just begun\.",
          "BM38": r"The Company is committed to integrating and industrialising generative AI in its own business processes\.",
          "BM42": r"One key topic in relation to digitalisation is the systematic use of generative artificial intelligence \(GenAI\)\."}
    for v in vintages22:
        sid = v["source"]
        p, L = T[sid]
        txt = open(p, encoding="utf-8").read()
        if sid in GQ:
            gq = phrase(p, L, GQ[sid].replace(" ", r"\s?"), n=4)[1].group(0)
            rd = (f"the {docs[sid][1]} names generative AI only as BMW's own tool ('{gq}'): the theme's scope names no carmaker or "
                  "captive car financier, so it is out of scope (text only)")
        else:
            assert not re.search(r"(?i)generative", txt), (sid, "generative AI words need reading first")
            rd = (f"the {docs[sid][1]} names no generative AI (its words on artificial intelligence are BMW's own tools and vehicle "
                  "functions): the theme's scope names no carmaker or captive car financier, so it is out of scope (text only)")
        genai.append({"published": sources[sid]["published"], "source": sid, "reading": rd})
        glp1.append({"published": sources[sid]["published"], "source": sid,
                     "reading": (f"the {docs[sid][1]} names no GLP-1 drug, obesity or weight loss: the theme's scope names no carmaker, "
                                 "so it is out of scope (text only)")})
    for sid in docs22:
        sources[sid]["supports"] = {
            "BM26": "the FY21 history vintage, the Q4 2021 year less the nine months, the 2022 outlook, the dividend proposal, the risk report's words on the transition from conventionally powered vehicles, the dates of the 2022 reports",
            "BM30": "the FY22 history vintage (FY2022 excluded: the BMW Brilliance remeasurement gain), the Q4 2022 year less the nine months, the 2023 outlook, the dividend proposal, the risk report's words, the dates of the 2023 reports",
            "BM34": "the FY23 history vintage, the Q4 2023 year less the nine months, the 2024 outlook, the dividend proposal, the risk report's words, the dates of the 2024 reports",
            "BM38": "the FY24 history vintage, the Q4 2024 year less the nine months, the 2025 outlook, the dividend proposal, the risk report's words, the dates of the 2025 reports",
            "BM42": "the FY25 history vintage, the Q4 2025 year less the nine months, the 2026 outlook, the dividend proposal, the risk report's words, its own date and those of the 2026 reports",
            "BM25": "the Q3 2021 quarter and the nine months (for the Q4 2021 figures)",
            "BM29": "the Q3 2022 quarter and the nine months (for the Q4 2022 figures), the outlook",
            "BM33": "the Q3 2023 quarter and the nine months (for the Q4 2023 figures), the outlook",
            "BM37": "the Q3 2024 quarter and the nine months (for the Q4 2024 figures), the outlook",
            "BM41": "the Q3 2025 quarter and the nine months (for the Q4 2025 figures), the outlook",
        }.get(sid, "the quarter's 'BMW Group in Figures' tables and the outlook's Automotive EBIT margin")
    for qa, qb in (("Q4 2020", "Q4 2021"), ("Q4 2021", "Q4 2022"), ("Q4 2022", "Q4 2023"), ("Q4 2023", "Q4 2024"), ("Q4 2024", "Q4 2025")):
        restated_q4[qb] = {k: (q[qa]["q"][k][0], q[qb]["q"][k][1]) for k in ("rev", "pbt", "deliveries", "eps")
                           if q[qa]["q"][k][0] != q[qb]["q"][k][1]}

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
        "history_vintages": [V15, V16] + vintages18 + vintages22,
        "prints": prints,
        "guides": [], "events": events, "dividends": [], "splits": [], "distributions": [], "listings": [], "company_names": [],
        "rule_t": rule_t,
        "theme_readings": {"CRYPTO": crypto, "GENAI": genai, "GLP1": glp1},
        "q4_restated": restated_q4,
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    cl = a.checklist or os.path.join(D, "checklist.json")
    with open(cl, "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, indent=1, ensure_ascii=False)
    print(f"{a.out}: {len(prints)} prints, {len(facts['history_vintages'])} vintages; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")


if __name__ == "__main__":
    main()
