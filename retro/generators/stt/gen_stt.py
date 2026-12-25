#!/usr/bin/env python3
"""Generate retro/facts/STT.json (2008-2009) from State Street Corporation's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is asserted present
in its own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before 2009-12-31 are
read. Run:

    edgar.py index 93751 <dir>/stt
    edgar.py fetch 93751 <dir>/stt --from 1999-01-01 --to 2009-12-31 --forms 10-K 10-K405
    edgar.py fetch 93751 <dir>/stt --from 2007-06-15 --to 2009-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A

    python3 -I retro/generators/stt/gen_stt.py --filings <dir> [--out retro/facts/STT.json] [--checklist <dir>/checklist_stt.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_stt.json

The annual reports of FY1998-FY2000 are text documents (label, then the numbers in the printed order), and so are the releases of Q2 and
Q3 2007; the other filings are HTML, read from html2rows.py's rows ("label | cell | cell"). Later ranges extend this script or a sibling
(gen_stt_2010.py) appending to the sheet.
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/stt -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder holding stt/ as edgar.py wrote it; keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/STT.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_stt.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = {"stt": 93751}
FILINGS = {r[3]: (reg, r) for reg in CIK for r in json.load(open(os.path.join(SP, reg, "allrows.json")))}
chart = retro_tool.chart("STT")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK = {}          # verbatim checklist: file -> strings
TEXT = {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, prefix, suffix=".rows.txt"):
    reg = FILINGS[acc][0]
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, reg, sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(suffix)]
            hits = [x for x in hits if suffix or not x.endswith(".rows.txt")]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8", errors="replace") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def quote(path, s):
    """Assert a sentence or fragment is in its filing, word for word; add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(path))), (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


NUM = r"\(?-?\$? ?\(?(?:\d[\d,]*\.?\d*|\.\d+)\)?"


def numbers(rest):
    """The numbers of a row after its label: pipe cells or text columns; dashes are zero, footnote marks and percent signs are dropped."""
    out = []
    toks = rest.split("|") if "|" in rest else re.split(r"\s+", re.sub(r"\$\s+", "$", rest))
    for t in toks:
        t = t.strip().replace("$", "").replace("*", "").replace(" ", "").rstrip("%")
        if t in ("—", "-", "–", "--"):
            out.append(0.0)
        elif re.fullmatch(r"\(?(\d[\d,]*\.?\d*|\.\d+)\)?", t):
            v = float(t.strip("()").replace(",", ""))
            out.append(-v if t.startswith("(") else v)
    return out


def row(path, label, n, start=0, stop=None, exact=True, occ=0):
    """The first line in [start, stop) that starts with `label` (a regex) followed by exactly `n` numbers (at least, if not exact):
    (row, first n values). `occ` picks a later one."""
    L = lines(path)
    rx = re.compile(r"(?:%s)(?=\s|\||\$|$|\*|\.\.)" % label, re.I)
    seen = 0
    for i in range(start, len(L) if stop is None else stop):
        m = rx.match(L[i])
        if not m:
            continue
        v = numbers(L[i][m.end():])
        if (len(v) == n) if exact else (len(v) >= n):
            if seen == occ:
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v[:n]
            seen += 1
    raise AssertionError((path, label, n, start, stop))


def first(path, pattern, start=0):
    rx = re.compile(pattern, re.I)
    for i, x in enumerate(lines(path)):
        if i >= start and rx.search(x):
            return i
    raise AssertionError((path, pattern))


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    r = FILINGS[acc][1]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert d <= CUT, acc
    if t.strftime("%H:%M:%S") == "00:00:00":                            # EDGAR gives the date only
        return d, f"accepted {d} (EDGAR gives the date only; treated as before the open)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return min(x for x in TDAYS if x >= d), f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


SRC = {}


def source(i, acc, path, title, supports):
    p, filed = published(acc)
    fn = re.sub(r"\.rows\.txt$", ".htm", os.path.basename(path).split("__", 1)[1])
    base = f"https://www.sec.gov/Archives/edgar/data/{CIK[FILINGS[acc][0]]}/{acc.replace('-', '')}/"
    url = base + fn if "." in fn else base + acc + ".txt"               # an unnamed document: the full submission
    SRC[f"STT{i}"] = dict(published=p, filed=filed, title=title, url=url, supports=supports)
    return f"STT{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100

# ── filings ─────────────────────────────────────────────────────────────────────
K = {1998: ("0000950146-99-000551", "EX-13.4__"), 1999: ("0000950146-00-000336", "EX-13.4__"), 2000: ("0000912057-01-006183", "10-K405__"),
     2001: ("0001145443-02-000006", "10-K__"), 2002: ("0001145443-03-000208", "10-K__"), 2003: ("0001145443-04-000171", "10-K__"),
     2004: ("0001145443-05-000253", "10-K__"), 2005: ("0001145443-06-000351", "10-K__"), 2006: ("0001104659-07-012016", "10-K__"),
     2007: ("0001047469-08-001447", "10-K__"), 2008: ("0001193125-09-041171", "10-K__")}


def plain(acc, prefix):
    """A text document (or an HTML page holding preformatted text): the file itself, not its converted rows."""
    for sub in ("tenk", "eightk"):
        d = os.path.join(SP, "stt", sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and not x.endswith(".rows.txt")]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


F = {y: plain(*K[y]) if y <= 2000 else doc(*K[y]) for y in K}
REL = {"Q2 2007": "0001157523-07-006908", "Q3 2007": "0001157523-07-009847", "Q4 2007": "0001157523-08-000303", "Q1 2008": "0001157523-08-002897",
       "Q2 2008": "0001157523-08-005505", "Q3 2008": "0001047469-08-010954", "Q4 2008": "0001157523-09-000311", "Q1 2009": "0001157523-09-002772",
       "Q2 2009": "0001157523-09-004949", "Q3 2009": "0001157523-09-007000"}
FREL = {q: plain(a, "EX-99.1__") if q in ("Q2 2007", "Q3 2007") else doc(a, "EX-99.1__") for q, a in REL.items()}
TENQ = {"Q2 2007": "0001104659-07-058733", "Q3 2007": "0001047469-07-008344", "Q1 2008": "0001047469-08-006301", "Q2 2008": "0001193125-08-163712",
        "Q3 2008": "0001193125-08-224608", "Q1 2009": "0001193125-09-096479", "Q2 2009": "0001193125-09-169449", "Q3 2009": "0001193125-09-227212"}
OTH = {"charge": ("0001104659-08-000268", "EX-99.1__"), "forum08": ("0001104659-08-007159", "EX-99.1__"), "june": ("0001104659-08-037433", "8-K__"),
       "offer08": ("0001104659-08-037863", "8-K__"), "tarp": ("0001193125-08-212289", "8-K__"), "issue": ("0001193125-08-221638", "8-K__"),
       "rif": ("0001193125-08-247278", "8-K__"), "tce": ("0001157523-09-000883", "EX-99.1__"), "conduits": ("0001193125-09-113514", "8-K__"),
       "offer09": ("0001193125-09-116176", "8-K__"), "wells": ("0001193125-09-139883", "8-K__"), "isp": ("0001193125-09-257524", "8-K__")}
FO = {k: doc(a, p) for k, (a, p) in OTH.items()}
FQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}

S = {}
SSC = "State Street Corporation"
KS = {1998: "the statement of income (1996-1998)", 1999: "the statement of income (1997-1999): revenue and diluted shares of 1997 and 1998",
      2000: "servicing fees and assets under custody (1996-2000)",
      2001: "the selected financial data: diluted EPS on the operating and the reported basis after the 2-for-1 split of 2001 (1997-2001), servicing fees, assets "
            "under custody, diluted shares",
      2002: "the selected financial data (1998-2002) on the reported and the operating basis, assets under custody, diluted shares",
      2003: "the selected financial data (1999-2003), the operating results of 2003, assets under custody, diluted shares",
      2004: "the selected financial data (2000-2004), the operating results of 2004, assets under custody, diluted shares",
      2005: "the selected financial data (2001-2005), the statement of income"}
for i, y in enumerate(range(1998, 2006), start=1):
    S[y] = source(i, K[y][0], F[y], f"{SSC} FY{y} 10-K (annual report)", KS[y] + ": rule T and the history's older years")
S[2006] = source(9, K[2006][0], F[2006], f"{SSC} FY2006 10-K (annual report)",
                 "the selected financial data (2002-2006), the statement of income: the FY06 history vintage; the 2006 operating-basis EPS; rule T; the risk "
                 "factors, the listing")
QS = "statement of income, assets under custody, diluted EPS"
S["Q2 2007"] = source(10, REL["Q2 2007"], FREL["Q2 2007"], f"{SSC} Q2 2007 earnings release (8-K exhibit 99.1)", f"Q2 2007 {QS}; the 2007 goals; the dividend of $.22")
S["Q3 2007"] = source(11, REL["Q3 2007"], FREL["Q3 2007"], f"{SSC} Q3 2007 earnings release (8-K exhibit 99.1)", f"Q3 2007 {QS}")
S["10-Q Q3 2007"] = source(12, TENQ["Q3 2007"], FQ["Q3 2007"], f"{SSC} Q3 2007 10-Q", "the tier 1 risk-based capital ratio at September 30, 2007")
S["charge"] = source(13, OTH["charge"][0], FO["charge"], f"{SSC} 8-K of 2008-01-03 (exhibit 99.1): a charge and the 2007 outlook",
                     "the range for 2007 EPS on the operating basis; the $279 million charge")
S["Q4 2007"] = source(14, REL["Q4 2007"], FREL["Q4 2007"], f"{SSC} Q4 2007 earnings release (8-K exhibit 99.1)",
                      f"Q4 2007 {QS}; FY2007 actuals and EPS on the operating basis; the 2008 goals; the dividend of $.23")
S["forum08"] = source(15, OTH["forum08"][0], FO["forum08"], f"{SSC} 8-K of 2008-02-05 (exhibit 99.1): investor forum slides", "the 2008 goals, restated in words")
S[2007] = source(16, K[2007][0], F[2007], f"{SSC} FY2007 10-K (annual report)",
                 "the selected financial data (2003-2007), the statement of income: the FY07 history vintage; the price table; the risk factors, the listing")
S["Q1 2008"] = source(17, REL["Q1 2008"], FREL["Q1 2008"], f"{SSC} Q1 2008 earnings release (8-K exhibit 99.1)", f"Q1 2008 {QS}; the 2008 goals in words")
S["10-Q Q1 2008"] = source(18, TENQ["Q1 2008"], FQ["Q1 2008"], f"{SSC} Q1 2008 10-Q", "the tier 1 risk-based capital ratio at March 31, 2008")
S["june"] = source(19, OTH["june"][0], FO["june"], f"{SSC} 8-K (Item 7.01): the 2008 outlook updated", "the 2008 goals, restated in words")
S["offer08"] = source(20, OTH["offer08"][0], FO["offer08"], f"{SSC} 8-K (Item 8.01): a common stock offering", "35,715,000 shares at $70")
S["Q2 2008"] = source(21, REL["Q2 2008"], FREL["Q2 2008"], f"{SSC} Q2 2008 earnings release (8-K exhibit 99.1)", f"Q2 2008 {QS}; the 2008 goals in words; the dividend of $.24")
S["10-Q Q2 2008"] = source(22, TENQ["Q2 2008"], FQ["Q2 2008"], f"{SSC} Q2 2008 10-Q", "the tier 1 risk-based capital ratio at June 30, 2008")
S["Q3 2008"] = source(23, REL["Q3 2008"], FREL["Q3 2008"], f"{SSC} Q3 2008 earnings release (8-K exhibit 99.1)", f"Q3 2008 {QS}; the 2008 goals in words")
S["tarp"] = source(24, OTH["tarp"][0], FO["tarp"], f"{SSC} 8-K (Item 1.01): participation in the Treasury's capital program", "the agreement to issue $2 billion of preferred stock and warrants")
S["issue"] = source(25, OTH["issue"][0], FO["issue"], f"{SSC} 8-K (Item 3.02): preferred stock and warrant sold to the U.S. Treasury",
                    "20,000 preferred shares and a warrant for 5,576,208 common shares at $53.80")
S["10-Q Q3 2008"] = source(26, TENQ["Q3 2008"], FQ["Q3 2008"], f"{SSC} Q3 2008 10-Q", "the tier 1 risk-based capital ratio at September 30, 2008")
S["rif"] = source(27, OTH["rif"][0], FO["rif"], f"{SSC} 8-K (Item 2.05): a reduction in force", "the plan and its expected charges")
S["Q4 2008"] = source(28, REL["Q4 2008"], FREL["Q4 2008"], f"{SSC} Q4 2008 earnings release (8-K exhibit 99.1)", f"Q4 2008 {QS}; FY2008 actuals; the 2009 goals")
S["tce"] = source(29, OTH["tce"][0], FO["tce"], f"{SSC} 8-K of 2009-02-05 (exhibit 99.1): 2008 results updated, a capital plan",
                  "Q4 2008 and FY2008 after a cut in incentive compensation; the 2009 goals; the dividend reduced to $.01")
S[2008] = source(30, K[2008][0], F[2008], f"{SSC} FY2008 10-K (annual report)",
                 "the selected financial data (2004-2008), the statement of income: the FY08 history vintage; the price table; the risk factors, the listing")
S["Q1 2009"] = source(31, REL["Q1 2009"], FREL["Q1 2009"], f"{SSC} Q1 2009 earnings release (8-K exhibit 99.1)", f"Q1 2009 {QS}; the 2009 goals")
S["conduits"] = source(32, OTH["conduits"][0], FO["conduits"], f"{SSC} 8-K (Item 8.01): the commercial paper conduits consolidated", "the extraordinary loss of about $3.7 billion after tax")
S["offer09"] = source(33, OTH["offer09"][0], FO["offer09"], f"{SSC} 8-K (Item 8.01): a common stock offering", "51,282,051 shares and an option on 7,692,307 more, net proceeds of about $2.23 billion")
S["wells"] = source(34, OTH["wells"][0], FO["wells"], f"{SSC} 8-K (Item 8.01): a notice from the SEC staff", "the notice on active fixed-income strategies")
S["Q2 2009"] = source(35, REL["Q2 2009"], FREL["Q2 2009"], f"{SSC} Q2 2009 earnings release (8-K exhibit 99.1)", f"Q2 2009 {QS}; the Treasury's investment repaid")
S["Q3 2009"] = source(36, REL["Q3 2009"], FREL["Q3 2009"], f"{SSC} Q3 2009 earnings release (8-K exhibit 99.1)", f"Q3 2009 {QS}; the 2009 outlook")
S["10-Q Q3 2009"] = source(37, TENQ["Q3 2009"], FQ["Q3 2009"], f"{SSC} Q3 2009 10-Q", "Q3 2009 with a provision for legal exposure of $250 million added after the release")
S["isp"] = source(38, OTH["isp"][0], FO["isp"], f"{SSC} 8-K (Item 7.01): an agreement to buy a securities services business", "the price and the expected capital")
SN = lambda s: int(s[3:])
PUB = {y: SRC[S[y]]["published"] for y in K}
assert [SRC[f"STT{i}"]["published"] for i in range(1, 39)] == sorted(SRC[f"STT{i}"]["published"] for i in range(1, 39))

# ── annual tables: TAB[measure][10-K][year] ─────────────────────────────────────────
SPLIT = quote(F[2001], "Per share amounts have been restated to reflect the 2-for-1 stock split in the form of a 100% stock dividend distributed on May 30, 2001")
SHOUT = r"Average(common)?SharesOutstanding"                      # headings of some 10-Ks are letter-spaced: compared without blanks
TAB = {m: {} for m in ("revenue", "expense", "pretax", "fees", "custody", "eps", "shares", "tax", "mgmt", "trading", "finance", "nii")}
ROWS = {m: {} for m in TAB}


def take(m, y, f, label, n, years, a, b, exact=True, occ=0, scale=1.0):
    r, v = row(f, label, n, a, b, exact, occ)
    TAB[m].setdefault(y, {}).update({z: x * scale for z, x in zip(years, v) if z not in TAB[m].get(y, {})})
    ROWS[m].setdefault(y, []).append(r)


for y in (1998, 1999):                                         # text statements of income; EPS and shares before the 2001 split
    f, ys = F[y], [y, y - 1, y - 2]
    a = first(f, r"^CONSOLIDATED STATEMENT OF INCOME$")
    for m, lab in {"revenue": "Total Revenue", "expense": "Total operating expenses", "pretax": "Income before income taxes"}.items():
        take(m, y, f, lab, 3, ys, a, a + 60)
    take("shares", y, f, "Diluted", 3, ys, first(f, r"^Average Shares Outstanding", a), a + 70, scale=2 / 1000)
f = F[2000]                                                    # servicing fees 1996-2000 (1999 twice: operating and reported columns), assets under custody
r_, v_ = row(f, "Servicing fees", 6)
TAB["fees"][2000], ROWS["fees"][2000] = dict(zip((2000, 1999, 1998, 1997, 1996), [v_[0]] + v_[2:])), [r_]
assert v_[1] == v_[2]
a = first(f, r"^ASSETS UNDER CUSTODY AS OF DECEMBER 31")
take("custody", 2000, f, "TOTAL", 5, range(2000, 1995, -1), a, a + 20, exact=False)
for y in range(2001, 2009):
    f, ys5, ys3 = F[y], list(range(y, y - 5, -1)), [y, y - 1, y - 2]
    if y == 2001:                                              # the selected data are taxable-equivalent: only fees and per-share figures are read there
        a = first(f, r"^Operating Results:$")
        take("fees", y, f, "Servicing fees", 5, ys5, a, a + 8)
        OP01 = row(f, "Diluted", 5, a, a + 40, exact=False)
        take("eps", y, f, "Diluted", 5, ys5, first(f, r"^Reported Results:$", a), a + 60, exact=False)
    else:
        a = first(f, r"^Total revenue \|(.*\d.*\|){4}")
        g = max(0, a - 32)
        for m, lab in {"revenue": "Total revenue", "expense": r"(Total )?operating expenses|Total expenses",
                       "pretax": r"Income (from continuing operations )?before income tax(es| expense)"}.items():
            take(m, y, f, lab, 5, ys5, a, a + 22)
        if y <= 2004:
            take("fees", y, f, "Servicing fees", 5, ys5, g, a)
            take("eps", y, f, "Diluted", 5, ys5, a, a + 30)
        else:
            j = first(f, r"^Diluted earnings:$", a)
            take("eps", y, f, "Continuing operations", 5, ys5, j, j + 2)
            take("custody", y, f, r"Assets under custody \(in billions\)", 5, ys5, j, j + 20)
    if y <= 2004:
        a = [i for i, x in enumerate(lines(f)) if re.match(r"Total \|( \$?[\d,]+ \|){5}", x) and re.search(r"custody", " ".join(lines(f)[i - 14:i]).replace(" ", ""), re.I)][0]
        take("custody", y, f, "Total", 5, ys5, a, a + 1, exact=False)
    b = [i for i, x in enumerate(lines(f)) if re.search(r"(^|> \| )Consolidated Statement of Income$", x, re.I)
         and any(re.match(SHOUT, z.replace(" ", ""), re.I) for z in lines(f)[i:i + 70])][0]
    for m, lab in {"revenue": "Total revenue", "expense": r"Total (operating )?expenses", "fees": "Servicing fees", "mgmt": "Management fees",
                   "pretax": r"Income (from continuing operations )?before income tax(es| expense)",
                   "tax": r"Income tax(es| expense)( from continuing operations| — Note Q)?", "nii": r"Net interest revenue( — Note M)?"}.items():
        r_, v_ = row(f, lab, 3, b, b + 60)
        for z, x in zip(ys3, v_):
            assert TAB[m].get(y, {}).get(z, x) == x, (y, m, z, x)      # the statement and the selected data agree
        take(m, y, f, lab, 3, ys3, b, b + 60)
    if y >= 2005:
        for m, lab in {"trading": "Trading services", "finance": "Securities finance"}.items():
            take(m, y, f, lab, 3, ys3, b, b + 20)
    j = [i for i in range(b, b + 70) if re.match(SHOUT, lines(f)[i].replace(" ", ""), re.I)][0]
    take("shares", y, f, "Diluted", 3, ys3, j, j + 4, scale=1 / 1000)
for y in TAB["pretax"]:
    for z, p_ in TAB["pretax"][y].items():
        assert abs(TAB["revenue"][y][z] - TAB["expense"][y][z] - p_) <= 1, (y, z)


def latest(m, years, by):
    """The latest 10-K published by `by` whose table of `m` reports every one of `years`."""
    for y in sorted(TAB[m], reverse=True):
        if PUB[y] <= by and all(z in TAB[m][y] for z in years):
            return y
    raise AssertionError((m, years, by))


# ── rule T over the decade of the FY2006 10-K (1997-2006), each change from the latest 10-K published by 2008-01-04 reporting both years ──
RT_BY = "2008-01-04"
RULE_T_KEYS = {"revenue": (1, False), "custody": (1, False), "expense_gap": (1, True), "fee": (1, False), "pretax_margin": (10, False)}
MEAS = {"revenue": "revenue growth, % (total revenue, GAAP)", "custody": "growth of year-end assets under custody, %",
        "expense_gap": "growth of total operating expenses less revenue growth, pp", "fee": "growth of servicing fees, %",
        "pretax_margin": "change in the pre-tax margin (income before income taxes over total revenue), bp"}
rule_t = {}
for key, (unit, lower) in RULE_T_KEYS.items():
    vals, raw = {}, {}
    for y in range(1997, 2007):
        two = lambda m, k: [TAB[m][k][z] for z in (y - 1, y)]
        if key in ("revenue", "custody", "fee"):
            m, fld = {"revenue": ("revenue", "revenue_m"), "custody": ("custody", "custody_b"), "fee": ("fees", "fees_m")}[key]
            k = latest(m, [y - 1, y], RT_BY)
            raw[str(y)] = {"source": S[k], fld: two(m, k), "rows": ROWS[m][k]}
            v = round(pct(*two(m, k)) + 0.0, 2)
        else:
            m, fld = {"expense_gap": ("expense", "expense_m"), "pretax_margin": ("pretax", "pretax_m")}[key]
            k = latest(m, [y - 1, y], RT_BY)
            rev, o_ = two("revenue", k), two(m, k)
            raw[str(y)] = {"source": S[k], fld: o_, "revenue_m": rev, "rows": ROWS["revenue"][k] + ROWS[m][k]}
            v = round(pct(*o_) - pct(*rev) + 0.0, 2) if key == "expense_gap" else round((o_[1] / rev[1] - o_[0] / rev[0]) * 10000 + 0.0, 1)
        vals[str(y)] = v
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    th = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))
    rule_t[key] = dict(measure=MEAS[key] + " (each pair of years from the latest 10-K published by 2008-01-04 that reports both)",
                       unit=unit, lower_is_better=lower, values=vals, thresholds=th, raw=raw)

# ── EPS: the company's figure where it removes one-off items alone (the ACN rule), else GAAP from continuing operations ────────
O99, O01 = OP01[1][2], OP01[1][0]
assert (O99, O01) == (1.49, 2.00)
a = first(F[2002], r"^Supplemental Financial Operating Results$")
R02, v02 = row(F[2002], "Diluted", 5, a, a + 50)
R03, v03 = row(F[2003], "Diluted earnings per share", 6, exact=False)
R04, v04 = row(F[2004], "Diluted earnings per share", 3)
R04b, v04b = row(F[2004], "Diluted earnings per share", 4)
assert v02[0] == 2.20 and v03[3] == 2.33 and v04 == [2.35, .12, 2.47] and v04b == [2.15, -.04, .18, 2.29]
Q06 = quote(F[2006], "We increased our operating-basis earnings per share from continuing operations by 23%, from $2.82 to $3.46")
quote(F[2006], "exclude aggregate tax-related adjustments of $65 million, or $.20 per share")
quote(F[2001], "operating results exclude the write-off of State Street's total investment in Bridge Information Systems, Inc. of $50 million")
quote(F[2002], "Operating Results for 2002 exclude the gain on the sale of the corporate trust business.")
Q07 = quote(FREL["Q4 2007"], "Earnings for the full-year 2007 is $4.57 per share on net income of $1.669 billion")
Q08a = quote(FREL["Q4 2008"], "Operating-basis earnings for the full-year 2008 are $5.21 per share, up 14% from $4.57 per share in 2007.")
Q08b = quote(FO["tce"], "For 2008, updated operating-basis earnings per share of $5.61 are up from the previously announced $5.21 per share.")
for y in (2007, 2008):                                         # these two 10-Ks print EPS at GAAP only
    assert not re.search(r"\$?(4\.57|5\.61|5\.21) per (diluted )?share|per share of \$(4\.57|5\.61|5\.21)", " ".join(lines(F[y]))), y
# year -> (figure, source key, what it leaves out)
COMPANY = {1999: (O99, 2001, "the gain on the sale of the commercial banking business and a loss on repositioning the portfolio"),
           2001: (O01, 2001, "the write-off of an investment in Bridge Information Systems"),
           2002: (2.20, 2002, "the gain on the sale of the corporate trust business"),
           2003: (2.33, 2003, "gains on two businesses sold, restructuring, merger and integration costs and a tax settlement"),
           2004: (2.47, 2004, "merger and integration costs"), 2006: (3.46, 2006, "tax-related adjustments"),
           2007: (4.57, "Q4 2007", "the charge on active fixed-income strategies and merger and integration costs"),
           2008: (5.61, "tce", "the CitiStreet gain, the investment account infusion, restructuring, the indemnification provision, merger costs, the tax reserve on "
                               "leases and the revenue of the Federal Reserve's money market fund facility")}

LEAD = {y: x for y, x in ((2006, "With $11.85 trillion of assets under custody and $1.75 trillion of assets under management at year-end 2006, we are a leading "
                                 "specialist in meeting the needs of institutional investors worldwide."),
                          (2007, "With $15.30 trillion of assets under custody and $1.98 trillion of assets under management at year-end 2007, we are a leading "
                                 "specialist in meeting the needs of institutional investors worldwide."),
                          (2008, "With $12.04 trillion of assets under custody and $1.44 trillion of assets under management at year-end 2008, we are a leading "
                                 "specialist in meeting the needs of institutional investors worldwide."))}
FEE = {y: "a 10% increase or decrease in worldwide equity values would result in a corresponding change in our total revenue of approximately 2%." for y in (2006, 2007)}
FEE[2008] = "a 10% increase or decrease in worldwide equity values would result in a corresponding change in our total revenue of"
CMP = "We operate in a highly competitive environment in all areas of our business worldwide."
LST = {2006: "Our Common Stock is listed on the New York and Boston Stock Exchanges under the ticker symbol STT.",
       2007: "Our common stock is listed on the New York Stock Exchange under the ticker symbol STT.",
       2008: "Our common stock is listed on the New York Stock Exchange under the ticker symbol STT."}
for y in (2006, 2007, 2008):
    for x in (LEAD[y], FEE[y], CMP, LST[y]):
        quote(F[y], x)
    assert not re.search("cyclical", " ".join(lines(F[y])), re.I), y
WHY = ("'{lead}' '{fee}'{two} '{cmp}' (FY{y} 10-K, business description and MD&A): DURABLE, risk 2: the 10-K ties results to markets and names a competitive "
       "field, and nowhere uses the word cyclical of its business (the JPM, SCHW and USB reading); no theme in taxonomy_eras.json is live for a custody bank and "
       "asset manager on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP obesity rule)")


def eps_of(z, by):
    """(EPS on today's share, source id, a note if it is the company's figure)."""
    g = TAB["eps"][latest("eps", [z], by)][z]
    if z in COMPANY:
        e, k, what = COMPANY[z]
        assert SRC[S[k]]["published"] <= by, (z, by)
        return e, S[k], f"${e:.2f} on the company's operating basis, without {what} (GAAP ${g:.2f})"
    return g, S[latest("eps", [z], by)], None


def norm_text(y):
    t = ("diluted EPS from continuing operations, each year from the latest 10-K that reports it, at the company's operating-basis figure where it leaves out one-off "
         "items alone: " + ", ".join(f"FY{z % 100:02d} ${COMPANY[z][0]:.2f} (GAAP ${TAB['eps'][latest('eps', [z], PUB[y])][z]:.2f})" for z in COMPANY if y - 9 <= z <= y))
    t += ("; FY02 and FY03 keep the figures of their own 10-Ks, because the next one also takes out the results of a business sold, which are no one-off; the "
          "FY2002 10-K's figures for 1998-2001 also add back goodwill amortization and are not used")
    if y >= 2007:
        t += (f"; the FY{y} 10-K prints EPS at GAAP only, so " + ("FY07 keeps the Q4 2007 release's figure" if y == 2007 else
              "FY07 keeps the Q4 2007 release's figure and FY08 the 8-K's of 2009-02-05"))
    return t


def vintage(y):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest 10-K that reports it."""
    by = PUB[y]
    eps, rev, sh, src, ssrc, rsrc, exc = {}, {}, {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        eps[str(z)], src[str(z)], note = eps_of(z, by)
        if note:
            exc[str(z)] = note
        k = latest("revenue", [z], by)
        rev[str(z)], rsrc[str(z)] = round(TAB["revenue"][k][z] / 1000, 4), S[k]
        k = latest("shares", [z], by)
        sh[str(z)], ssrc[str(z)] = round(TAB["shares"][k][z], 3), S[k]
    T = {m: TAB[m][y] for m in TAB if y in TAB[m]}
    revy, rev0, pt = T["revenue"][y], T["revenue"][y - 1], T["pretax"][y]
    margin, lab = r2(pt / revy * 100), f"FY{y % 100:02d}"
    comp = {"Servicing fees": T["fees"], "Management fees": T["mgmt"], "Trading services": T["trading"], "Securities finance": T["finance"], "Net interest revenue": T["nii"]}
    comp["Processing fees, gains and other"] = {z: T["revenue"][z] - sum(c[z] for c in comp.values()) for z in (y, y - 1)}
    groups = sorted([[n, round(c[y] / 1000, 3), r1(pct(c[y - 1], c[y]))] for n, c in comp.items()], key=lambda x: -x[1])
    mnote = f"{lab} income from continuing operations before income taxes ${pt:,.0f}M / revenue ${revy:,.0f}M"
    used = sorted(set(src.values()) | set(ssrc.values()) | set(rsrc.values()), key=SN)
    return dict(
        published=by, sources=[S[y]] + [s for s in used if s != S[y]], fy_label=lab, kind="DURABLE",
        why=WHY.format(lead=LEAD[y], fee=FEE[y], two=" approximately 2%." if y == 2008 else "", cmp=CMP, y=y),
        eps_normalized=eps, eps_sources=src, eps_excluded={}, eps_first_excluded={}, eps_company=exc, revenue_usd_b=rev, revenue_sources=rsrc,
        diluted_shares_m=sh, shares_sources=ssrc, margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin,
        prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(T["tax"][y] / pt, 4), tax_note=f"{lab} income taxes ${T['tax'][y]:,.0f}M on pre-tax ${pt:,.0f}M",
        business_line="custody bank and asset manager: investment servicing and investment management for institutional investors",
        groups=groups, groups_basis=f"{lab} revenue by component ({lab} growth)", company=SSC, exchange="NYSE", symbol="STT",
        pe_window_start=None, fiscal_year="the calendar year",
        rows=[x for m in ("revenue", "expense", "pretax", "tax", "fees", "mgmt", "trading", "finance", "nii", "eps", "shares") for x in ROWS[m][y]],
        normalization=norm_text(y))


V = [vintage(2006), vintage(2007), vintage(2008)]

# ── prints: each release's own tables (the quarter, the quarter before, the year-ago quarter) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def derived(r):
    """Growth rates, margins and gaps from the raw figures (a ratio needs a positive base: none is missing in this range)."""
    g = lambda m: pct(r[f"{m}_prior"], r[m])
    assert min(r["revenue_m"], r["revenue_m_prior"], r["revenue_prev_q_m"]) > 0
    m1, m0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_m_prior"] / r["revenue_m_prior"] * 100
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(g("revenue_m")), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])),
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=r1(g("expense_m") - g("revenue_m")),
                fee_pct=r1(g("fees_m")), pretax_margin=r2(m1), pretax_margin_bp=r1((m1 - m0) * 100))


def statement(f, q):
    """The quarter's figures: the headline table (cur, prior quarter, year-ago) and the statement of income (cur, year-ago)."""
    c = first(f, r"^Cash Dividends Declared Per")              # the headline table holds this row
    h = [i for i in range(c - 28, c) if re.match(r"Total Revenue", lines(f)[i]) and len(re.findall(r"\d,\d{3}", lines(f)[i])) >= 3][-1]
    head = [float(x.replace(",", "")) for x in re.findall(r"\d,\d{3}", lines(f)[h])[:3]]
    a = [i for i in range(h, len(lines(f))) if re.match(r"Servicing fees\b", lines(f)[i]) and len(numbers(lines(f)[i][14:])) >= 2][0]
    d, rows = {}, {"headline": lines(f)[h]}

    def pick(rx, floor=100):                                   # the first row of the statement whose label matches, with two figures
        for i in range(a, a + 125):
            m = re.match(rx, lines(f)[i], re.I)
            v = numbers(lines(f)[i][m.end():]) if m else []
            if len(v) >= 2 and v[0] > floor:
                return lines(f)[i], v[:2]
        raise AssertionError((q, rx))

    for m, lab in {"fees": "Servicing fees", "mgmt": "Management fees", "revenue": r"Total\s+revenue", "expense": r"(Total )?(operating )?expenses(?! [a-z])"}.items():
        rows[m], d[m] = pick(lab)
    assert [head[0], head[2]] == d["revenue"], (q, head, d["revenue"])
    prov = [0.0, 0.0]
    if q.endswith("2009"):
        i = [i for i in range(a, a + 40) if re.match(r"Provision for loan losses", lines(f)[i])][0]
        rows["provision"], prov = lines(f)[i], numbers(lines(f)[i][25:])[:2]
    d["provision"] = prov
    d["pretax"] = [d["revenue"][k] - d["expense"][k] - prov[k] for k in (0, 1)]
    hit = [x for x in lines(f)[a:a + 75] if re.match(r"Income (from continuing operations )?before income tax expense", x) and len(numbers(x[25:])) >= 2]
    if hit:
        rows["pretax"] = hit[0]
        assert numbers(re.sub(r"^\D+", "", hit[0]))[:2] == d["pretax"], (q, hit[0], d["pretax"])
    else:
        assert q in ("Q2 2007", "Q3 2007", "Q4 2007"), q
    rows["shares"], d["shares"] = pick("Diluted", 300000)
    for x in rows.values():
        CHECK.setdefault(f, []).append(x)
    return d, head, rows


CUSTODY = {"Q2 2009": "Includes assets uncer custody of $12.34 trillion, $11.34 trillion, and $15.26 trillion, respectively.",
           "Q3 2009": "Includes assets under custody of $13,260 billion, $12,337 billion and $14,045 billion, respectively."}
NOTES = {   # quotations from the quarter's own release
    "Q2 2007": ("State Street alone, before the acquisition of Investors Financial Services Corp.", []),
    "Q3 2007": ("the first quarter with Investors Financial Services Corp., acquired on July 2, 2007 for shares: growth rates carry it, as published", []),
    "Q4 2007": ("total expenses include a net charge of $467 million and merger and integration costs of $57 million, as published; growth rates carry the acquisition",
                ["Earnings per share in the fourth quarter are $1.38 per share on net income of $540 million"]),
    "Q1 2008": ("growth rates carry the acquisition of July 2, 2007", []),
    "Q2 2008": ("growth rates carry the acquisition of July 2, 2007", []),
    "Q3 2008": ("the first quarter against a year-ago quarter that holds the acquisition; revenue includes a gain of $350 million on the sale of an interest in "
                "CitiStreet, and expenses a $200 million provision for indemnification exposure, as published", []),
    "Q4 2008": ("total expenses include $450 million for an investment account infusion and $306 million of restructuring charges, as published",
                ["Operating-basis earnings per share in the fourth quarter are $1.18 per share down 14 % from $1.38 per share in the fourth quarter of 2007."]),
    "Q1 2009": ("a provision for loan losses of $84 million stands outside revenue and expenses", ["Operating-basis earnings per common share in the first quarter of 2009 are $1.04"]),
    "Q2 2009": ("EPS is before the extraordinary loss on the conduits consolidated on May 15, 2009 (net result $(7.12) a share)",
                ["Extraordinary loss from conduit consolidation, net of tax | (3,684) | (7.91)", "Operating-basis earnings per common share in the second quarter of 2009 are $1.04"]),
    "Q3 2009": ("net interest revenue includes the discount accretion on the consolidated conduit assets, as published; the year-ago quarter held the CitiStreet gain",
                ["excluding the impact of $279 million of discount accretion", "Operating-basis earnings per common share in the third quarter of 2009 are $1.05"]),
}


def notes(p):
    w = p["raw"]
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    return dict(
        sales_note=f"total revenue ${w['revenue_m']:,.0f}M vs ${w['revenue_m_prior']:,.0f}M a year earlier, ${w['revenue_prev_q_m']:,.0f}M the quarter before",
        custody_note=(f"assets under custody ${w['custody_t']:.2f} trillion vs ${w['custody_t_prior']:.2f} trillion a year earlier; assets under management "
                      f"${w['aum_t']:.2f} trillion; servicing fees ${w['fees_m']:,.0f}M vs ${w['fees_m_prior']:,.0f}M, management fees ${w['mgmt_m']:,.0f}M vs ${w['mgmt_m_prior']:,.0f}M"),
        eps_note=f"diluted EPS from continuing operations {usd(p['eps_q'])} vs {usd(p['eps_q_prior'])}, GAAP",
        shares_note=f"diluted shares {p['diluted_shares_m']:,.0f}M; total expenses ${w['expense_m']:,.0f}M vs ${w['expense_m_prior']:,.0f}M")


def full_year(fy, f, eps, eps_gaap, shares, what, q, src):
    """The year's actuals from the statement's year columns in the release `f`."""
    lab = f"FY{fy % 100:02d}"
    get = lambda label: [numbers(re.sub(r"^\D+", "", x)) for x in lines(f) if re.match(label + r" \|", x) and "|" in x]
    pick = lambda label, cur: [v for v in get(label) if v[:2] == cur][0]
    d, _, _ = statement(f, q)
    rr_ = [x for x in lines(f) if re.match(r"Total revenue \| " + f"{d['revenue'][0]:,.0f}", x)][0]
    re_ = [x for x in lines(f) if re.match(r"Total (operating )?expenses \| " + f"{d['expense'][0]:,.0f}", x)][0]
    rt_ = [x for x in lines(f) if re.match(r"Income tax expense( \(benefit\)| from continuing operations)? \|", x)]
    big = lambda x: [v for v in numbers(re.sub(r"^\D+", "", x)) if v > 3000]
    (rev1, rev0), (ex1, ex0) = big(rr_)[-2:], big(re_)[-2:]
    pt = rev1 - ex1
    tax, rt = {2007: (642.0, None), 2008: (None, None)}[fy]
    for x in rt_:
        v = numbers(x[x.index("|"):])
        if len(v) >= 4 and v[-2] > 500 and v[-1] > 500 or (len(v) == 3 and v[0] > 500):
            tax, rt = (v[-2] if len(v) >= 4 else v[0]), x
            break
    assert rt, (fy, rt_)
    for x in (rr_, re_, rt):
        CHECK.setdefault(f, []).append(x)
    m = r2(pt / rev1 * 100)
    mnote = f"{lab} income before income taxes ${pt:,.0f}M / revenue ${rev1:,.0f}M ({src})"
    return dict(fy=fy, fy_label=lab, eps_normalized=eps, eps_gaap=eps_gaap, revenue_usd_b=round(rev1 / 1000, 3), diluted_shares_m=round(shares / 1000, 3),
                normalization_note=f"{lab} ${eps:.2f}, the company's operating-basis figure in the {src}, without {what} (GAAP ${eps_gaap:.2f})",
                op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, sales_growth=r1(pct(rev0, rev1)),
                tax_rate=round(tax / pt, 4), tax_note=f"{lab} income taxes ${tax:,.0f}M on pre-tax ${pt:,.0f}M", rows=[rr_, re_, rt])


def cells(f, label, n, start=0):
    """First row from `start` matching the label (a regex, footnote marks allowed) with at least n numbers after it."""
    for i in range(start, len(lines(f))):
        m = re.match(label, lines(f)[i], re.I)
        if m:
            v = numbers(re.sub(r"\.\.", ".", re.sub(r"\(\d\)", "", lines(f)[i][m.end():])).replace("$", " $"))
            if len(v) >= n:
                CHECK.setdefault(f, []).append(lines(f)[i])
                return lines(f)[i], v[:n]
    raise AssertionError((f, label))


prints = []
EPSLAB = r"Diluted Earnings Per (Common )?Share( Before Extraordinary Loss)?"
for q, f in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    d, head, rows = statement(f, q)
    h = lines(f).index(rows["headline"])
    if q == "Q3 2007":
        rows["eps"], ve = cells(f, r"\(3\)(?= )", 3, h)
    else:
        rows["eps"], ve = cells(f, EPSLAB, 3, h)
    if q in CUSTODY:
        rows["custody"] = quote(f, CUSTODY[q])
        va = [float(x.replace(",", "")) for x in re.findall(r"\$([\d.,]+\d) (?:trillion|billion)", CUSTODY[q])]
        va = [x / 1000 if x > 1000 else x for x in va]
    else:
        rows["custody"], va = cells(f, {"Q2 2007": r"trillions\)", "Q3 2007": r"\(AUC\) \(in trillions\)"}.get(q, r"Assets Under Custody \(AUC\) \(in trillions\)"), 3)
    if q == "Q2 2007":
        rows["aum"], vm = cells(f, r"trillions\)", 3, lines(f).index(rows["custody"]) + 1)
    else:
        rows["aum"], vm = cells(f, {"Q3 2007": r"\(AUM\) \(in trillions\)"}.get(q, r"Assets Under Management \(AUM\) \(in trillions\)"), 3)
    raw = dict(revenue_m=head[0], revenue_m_prior=head[2], revenue_prev_q_m=head[1], custody_t=va[0], custody_t_prior=va[2], aum_t=vm[0])
    for m, k in (("expense", "expense_m"), ("fees", "fees_m"), ("mgmt", "mgmt_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
        raw[k], raw[k + "_prior"] = d[m]
    if q in FQ:                                                # the 10-Q's own rows match the release
        for lab, m in (("Servicing fees", "fees"), (r"Total revenue", "revenue"), (r"Total (operating )?expenses", "expense")):
            same = any(re.match(lab, x, re.I) and numbers(re.sub(r"^\D+", "", x))[:2] == d[m] for x in lines(FQ[q]))
            assert same or (q, m) == ("Q3 2009", "expense"), (q, m, d[m])      # that 10-Q adds a provision: restated below
    pub = SRC[S[q]]["published"]
    months = {1: "April", 2: "July", 3: "October", 4: "January"}
    dn, yy = int(pub[8:]), pub[:4]                                 # every release is dated the day its 8-K was accepted, before the open
    dl = quote(f, f"{'Oct.' if q == 'Q3 2007' else months[qn]} {dn}, {yy}")
    issued = f"{months[qn][:3]} {dn}"
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **derived(raw), eps_q=ve[0], eps_q_prior=ve[2],
             diluted_shares_m=round(d["shares"][0] / 1000, 3), rows=rows, release=issued, period_end=f"{fy}-{PE[qn]}",
             release_time=f"dated {issued}, {fy + (1 if qn == 4 else 0)}; filed with the 8-K {SRC[S[q]]['filed']}")
    p.update(notes(p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(f, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if fy == 2007 and qn == 4:
        g_, vs = cells(f, "Diluted", 4, first(f, r"^Average Shares Outstanding"))
        p["fy_actual"] = full_year(2007, f, 4.57, 3.45, vs[2], COMPANY[2007][2], q, "Q4 2007 release")
        quote(f, "earnings of $3.45 per share on net income of $1.261 billion")
    if fy == 2008 and qn == 4:
        quote(f, "full-year 2008 earnings of $3.89 per share")
        rs, vs = cells(f, r"Average Diluted Common Shares Outstanding \(in thousands\):", 2, first(f, r"^Years Ended"))
        p["fy_actual"] = full_year(2008, f, 5.21, 3.89, vs[0], COMPANY[2008][2], q, "Q4 2008 release")
        # the 8-K of 2009-02-05 cuts 2008's incentive compensation and prints the quarter and the year again (the JPM encoding, 'restated')
        g = FO["tce"]
        d2, h2, rows2 = statement(g, q)
        rows2["eps"], ve2 = cells(g, EPSLAB, 3, lines(g).index(rows2["headline"]))
        assert h2 == head and ve2[2] == ve[2] and d2["fees"] == d["fees"]
        raw2 = {**raw, "expense_m": d2["expense"][0], "pretax_m": d2["pretax"][0]}
        rs = dict(published=SRC[S["tce"]]["published"], source=S["tce"], raw=raw2, **derived(raw2), eps_q=ve2[0], eps_q_prior=ve2[2], rows=rows2)
        rs.update(notes({**p, **rs}))
        t1 = quote(g, "The 2008 results have been updated to reflect a $278 million pre-tax reduction in 2008 incentive compensation")
        t2 = quote(g, "In the fourth quarter of 2008, operating-basis earnings are $1.58 per share, up from the previously announced $1.18 per share.")
        rs["note"] = f"{note}; as the 8-K of 2009-02-05 prints the quarter ('{t1}' '{t2}')"
        rs["fy_actual"] = full_year(2008, g, 5.61, 4.30, vs[0], COMPANY[2008][2], q, "8-K of 2009-02-05")
        quote(g, "GAAP earnings per share of $4.30 are up from the previously announced $3.89 per share")
        p["restated"] = [rs]
    if q == "Q3 2009":
        # the 10-Q adds a provision for legal exposure to the quarter the release printed: the quarter from the latest filing that reports it
        g = FQ[q]
        b = [i for i, x in enumerate(lines(g)) if x == "Net gains from sales of available-for-sale securities | 141 | 26 | 260 | 41"][-1]
        got = {}
        for m, lab, n in (("revenue", "Total revenue", 4), ("legal", "Provision for legal exposure", 4), ("expense", "Total expenses", 4),
                          ("pretax", "Income before income tax expense and extraordinary loss", 4)):
            got[m] = row(g, lab, n, b, b + 40)
        got["eps"] = row(g, "Diluted", 4, first(g, r"^Earnings per common share before extraordinary loss:$", b), b + 40)
        assert got["revenue"][1][:2] == d["revenue"] and got["expense"][1][0] == d["expense"][0] + got["legal"][1][0] == 1733 and got["eps"][1][1] == ve[2]
        raw2 = {**raw, "expense_m": got["expense"][1][0], "pretax_m": got["pretax"][1][0]}
        rs = dict(published=SRC[S["10-Q Q3 2009"]]["published"], source=S["10-Q Q3 2009"], raw=raw2, **derived(raw2), eps_q=got["eps"][1][0], eps_q_prior=ve[2],
                  rows={m: x[0] for m, x in got.items()})
        rs.update(notes({**p, **rs}))
        t1 = quote(g, "we have adjusted our reported financial results for the third quarter of 2009, to reflect a provision for legal exposure of $250 million, or $0.38 per share, "
                      "from net income of $516 million, or $1.04 per share, to net income of $327 million, or $0.66 per share.")
        rs["note"] = f"{note}; as the Q3 2009 10-Q prints the quarter ('{t1}')"
        p["restated"] = [rs]
    prints.append(p)
assert abs(prints[6]["restated"][0]["fy_actual"]["pretax_margin"] - V[2]["prev_fy_pretax_margin"]) < 1e-9

# ── the company's yearly goals: numeric ranges of operating revenue growth and operating EPS (guides), and words on them ──────────
G = []


def guide(key, fy, text, quotes, rev=None, eps=None, eps_growth=None, base=None):
    for x in quotes:
        quote(FREL.get(key) or FO[key], x)
    g = dict(published=SRC[S[key]]["published"], source=S[key], fy=fy, text=text, quotes=quotes)
    if rev:
        g["rev_growth"] = rev
    if eps_growth:
        g.update(eps_growth=eps_growth, eps_base=base, eps=[round(base * (1 + x / 100), 4) for x in eps_growth])
    if eps:
        g["eps"] = eps
    for k in ("rev", "eps"):                                    # the midpoint of each range is what the model uses
        r_ = g.get({"rev": "rev_growth", "eps": "eps"}[k])
        if r_:
            g[k + "_mid"] = round(sum(r_) / 2, 4)
    G.append(g)


guide("Q2 2007", 2007, "revenue growth of 20-22% and operating EPS growth of 10-15% on 2006's $3.46 (Q2 2007 release)",
      ["We now expect that revenue growth will be between 20 percent and 22 percent", "growth in operating earnings per share will be between 10 percent and 15 percent"],
      rev=[20.0, 22.0], eps_growth=[10.0, 15.0], base=3.46)
guide("charge", 2007, "operating EPS of $4.54-4.57 for 2007 and revenue growth 'expected to be in excess of 30 percent' (8-K of 2008-01-03: a bound, so the 20-22% stands)",
      ["2007 earnings per share is expected to be between $4.54 and $4.57 per share",
       "The company continues to expect to exceed the year-over-year revenue growth range of 20% to 22%", "with revenue growth expected to be in excess of 30 percent in 2007"],
      eps=[4.54, 4.57])
guide("Q4 2007", 2008, "revenue growth of 14-17% and operating EPS growth of 10-15% on 2007's $4.57, 'near the lower end of these ranges' (Q4 2007 release)",
      ["our goal for growth in revenue is 14% to 17%", "We expect earnings per share growth of 10% to 15%", "Our 2008 target is to achieve near the lower end of these ranges."],
      rev=[14.0, 17.0], eps_growth=[10.0, 15.0], base=4.57)
guide("forum08", 2008, "the same ranges, 'in the middle of the ranges' (forum slides of 2008-02-05)", ["Expect to achieve in the middle of the ranges"])
guide("Q1 2008", 2008, "the same ranges, 'in the middle' (Q1 2008 release)", ["for now we continue to expect to achieve in the middle of the ranges we established for this year"])
guide("june", 2008, "the same ranges, revenue at the 'Higher End of Range', operating EPS in the 'Middle of Range' (8-K of 2008-06-03)",
      ["Revenue growth of 14-17% | Middle of Range | Higher End of Range", "Operating earnings per share growth of 10-15% | Middle of Range | Middle of Range"])
guide("Q2 2008", 2008, "the same ranges, operating EPS growth 'to approach the high end' and revenue growth 'expecting to exceed the high end' (Q2 2008 release)",
      ["we now expect both growth in operating earnings per share to approach the high end of the 10 to 15 percent range",
       "expecting to exceed the high end of the 14 percent to 17 percent range in 2008"])
guide("Q3 2008", 2008, "the same ranges, operating EPS growth 'approaching the high end' and operating revenue growth 'above the high end' (Q3 2008 release)",
      ["We continue to expect our growth in operating earnings per share to be approaching the high end of the 10 to 15 percent range"])
guide("Q4 2008", 2009, "operating revenue and operating EPS 'approximately flat' with 2008, read as 0% (Q4 2008 release)",
      ["We expect our revenue in 2009 to be approximately flat with our record revenue in 2008", "We expect our operating earnings per share to also be approximately flat with 2008"],
      rev=[0.0, 0.0], eps_growth=[0.0, 0.0], base=5.21)
guide("tce", 2009, "operating revenue down 8-12% and operating EPS down 12-16% from 2008's updated $5.61 (8-K of 2009-02-05)",
      ["we now expect our operating revenue to decline 8% to 12% from record levels in 2008",
       "our operating earnings per share to decline 12% to 16% from the updated record level of $5.61 per share in 2008"],
      rev=[-12.0, -8.0], eps_growth=[-16.0, -12.0], base=5.61)
guide("Q1 2009", 2009, "operating revenue down 8-12% and operating EPS down 12-16%, 'nearer the weaker end of the ranges' (Q1 2009 release)",
      ["we now believe that in 2009 we will achieve nearer the weaker end of the ranges we established at our Investor and Analyst Forum in February: operating revenue "
       "to decline between 8% and 12%; operating earnings per share to decline between 12% and 16%"],
      rev=[-12.0, -8.0], eps_growth=[-16.0, -12.0], base=5.61)
guide("Q3 2009", 2009, "operating revenue down 'about 16 percent' and operating EPS of $4.13-4.17 (Q3 2009 release)",
      ["we now expect operating revenue to decline about 16 percent from the record level of 2008 and operating earnings per share to be between $4.13 and $4.17"],
      rev=[-16.0, -16.0], eps=[4.13, 4.17])

# ── dividends, tier 1 ratios, capital actions, notices (text) ─────────────────────────────────────
dividends = []
for q, amt in (("Q2 2007", .22), ("Q4 2007", .23), ("Q2 2008", .24)):
    f = FREL[q]
    if q == "Q2 2007":
        r_, v_ = cells(f, "Cash Dividends Declared Per Share", 3)
    else:
        r_, v_ = cells(f, r"Cash Dividends Declared Per (Common )?Share", 3)
    assert v_[0] == amt and v_[1] != amt, (q, v_)
    dividends.append(dict(published=SRC[S[q]]["published"], quarterly=amt, source=S[q], note=f"${amt:.2f} a quarter ({q} release: cash dividends declared per share)", row=r_))
D4 = quote(FO["tce"], "In 2009, the plan to improve TCE includes reducing the Company’s quarterly dividend on its common stock to $0.01 per share")
dividends.append(dict(published=SRC[S["tce"]]["published"], quarterly=0.01, source=S["tce"], note=f"$0.01 a quarter: '{D4}' (8-K of 2009-02-05)"))
for q in ("Q3 2007", "Q1 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"):       # no other rate in any release
    v_ = cells(FREL[q], r"(Cash Dividends Declared Per (Common )?)?Share(?= )", 3)[1] if q == "Q3 2007" else cells(FREL[q], r"Cash Dividends Declared Per (Common )?Share", 3)[1]
    assert v_[0] == {"Q3 2007": .22, "Q1 2008": .23, "Q3 2008": .24, "Q4 2008": .24}.get(q, .01), (q, v_)

tier1 = []
for key, f, lab, j, end in (("10-Q Q3 2007", FQ["Q3 2007"], r"Tier 1 risk-based capital ratio", 2, "September 30, 2007"), (2007, F[2007], "Tier 1 risk-based capital", 0, "December 31, 2007"),
                            ("10-Q Q1 2008", FQ["Q1 2008"], r"Tier 1 risk-based capital ratio", 2, "March 31, 2008"),
                            ("10-Q Q2 2008", FQ["Q2 2008"], r"Tier 1 risk-based capital ratio", 2, "June 30, 2008"),
                            ("10-Q Q3 2008", FQ["Q3 2008"], r"Tier 1 risk-based capital ratio", 2, "September 30, 2008"),
                            ("Q1 2009", FREL["Q1 2009"], "Tier 1 risk-based capital", 0, "March 31, 2009"), ("Q2 2009", FREL["Q2 2009"], "Tier 1 risk-based capital", 0, "June 30, 2009"),
                            ("Q3 2009", FREL["Q3 2009"], "Tier 1 risk-based capital", 0, "September 30, 2009")):
    r_, v_ = cells(f, lab + r"(?= \|)", 3)
    tier1.append(dict(published=SRC[S[key]]["published"], source=S[key], ratio=v_[j], as_of=end, row=r_))
for key, f, txt, x in (("Q4 2008", FREL["Q4 2008"], "The tier-1 capital ratio stood at 20.49%", 20.49),
                       ("tce", FO["tce"], "Tier-1 capital ratio to 20.74% at December 31, 2008", 20.74)):
    tier1.append(dict(published=SRC[S[key]]["published"], source=S[key], ratio=x, as_of="December 31, 2008", row=quote(f, txt)))
r_, v_ = cells(F[2008], r"Tier 1 risk-based capital(?= \|)", 3)
tier1.append(dict(published=PUB[2008], source=S[2008], ratio=v_[0], as_of="December 31, 2008", row=r_))
tier1.sort(key=lambda x: x["published"])

CQ = {"offer08": ["to issue and sell 35,715,000 shares of State Street’s common stock, $1.00 par value per share, in a public offering", "The offering was priced at $70 per share."],
      "tarp": ["Issue senior preferred shares in the amount of $2 billion to the United States Department of the Treasury"],
      "issue": ["Treasury received (1) 20,000 shares of State Street’s Series B fixed rate cumulative perpetual preferred stock, $100,000 liquidation preference per share, "
                "and (2) a warrant to purchase 5,576,208 shares of State Street’s common stock at an exercise price of $53.80 per share."],
      "offer09": ["to issue and sell 51,282,051 shares of State Street’s common stock in a public offering", "up to an additional 7,692,307 shares of State Street’s common stock, which option the underwriters exercised in full on May 19, 2009"],
      "Q2 2009": ["re-paid the TARP CPP preferred stock investment in June. We also repurchased the TARP common stock warrant in early July."]}
capital = []
for k, qs in CQ.items():
    for x in qs:
        quote(FO.get(k) or FREL[k], x)
    d_ = SRC[S[k]]["published"]
    capital.append(dict(published=d_, source=S[k], text=" ".join(f"'{x}'" for x in qs) + (f" (8-K, {d_})" if k in FO else f" ({k} release)")))
NQ = {"charge": ["it will record a net charge, after taxes, in the fourth quarter of 2007 of $279 million, or $0.71 per share."],
      "rif": ["State Street is initiating a reduction in force of approximately 6 percent of the company’s global workforce."],
      "conduits": ["Effective May 15, 2009, we elected to take action that resulted in the consolidation onto our consolidated balance sheet of all of the assets and liabilities of the conduits.",
                   "the after-tax extraordinary loss of approximately $3.7 billion that we recorded upon consolidation"],
      "wells": ["The Wells notice informs State Street that the SEC staff intends to ask the SEC Commissioners for permission to bring a civil enforcement action for possible "
                "violations of the securities laws."],
      "isp": ["it has signed an acquisition agreement with Intesa Sanpaolo", "State Street will pay ISP an amount equal to the sum of €1.28 billion, subject to certain adjustments."]}
notices = []
for k, qs in NQ.items():
    for x in qs:
        quote(FO[k], x)
    d_ = SRC[S[k]]["published"]
    notices.append(dict(published=d_, source=S[k], text=" ".join(f"'{x}'" for x in qs) + f" (8-K, {d_})"))

# ── the priced share: Yahoo's series against the prices the annual reports and releases print (asserted) ─────────
QD = lambda y, n: [d for d in TDAYS if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == n - 1]
n_ok, odd = {"before": 0, "after": 0, "closes": 0}, []


def match(where, yy, n, kind, want, div=1.0):
    ds = QD(yy, n)
    got = {"high": max(PX[d][0] for d in ds), "low": min(PX[d][1] for d in ds), "close": PX[ds[-1]][2]}[kind]
    if abs(got - want / div) <= 0.02:
        n_ok["before" if div != 1 else "after"] += 1
    elif kind != "close" and abs({"high": max, "low": min}[kind](PX[d][2] for d in ds) - want / div) <= 0.02:
        n_ok["closes"] += 1                                     # the FY2006 10-K prints the range of the closes
    else:
        odd.append((where, yy, n, kind, round(got, 2), round(want / div, 2)))


for y in range(2000, 2005):                                     # low, high, end of quarter; the FY2000 table is before the 2-for-1 split
    f = F[y]
    a = [i for i, x in enumerate(lines(f)) if re.search(r"MARKET PRICE", x, re.I) and any(re.match(r"First( Quarter)?[ .|]", z) for z in lines(f)[i:i + 14])][-1]
    yy = None
    for x in lines(f)[a:a + 22]:
        m = re.match(r"(\d{4}):$", x)
        if m:
            yy = int(m.group(1))
        m = re.match(r"(First|Second|Third|Fourth)( Quarter)?[ .|]", x)
        if m and yy:
            lo, hi, cl = numbers(re.sub(r"\.{2,}", " ", x[m.end():]))[1:4]
            CHECK.setdefault(f, []).append(x)
            for kind, w in (("low", lo), ("high", hi), ("close", cl)):
                match(f"FY{y} 10-K", yy, ["First", "Second", "Third", "Fourth"].index(m.group(1)) + 1, kind, w, 2.0 if y == 2000 else 1.0)
for y in range(2005, 2009):                                     # rows of eight quarters
    j = [i for i, x in enumerate(lines(F[y])) if re.match(r"High \|", x)][-1]
    for kind in ("High", "Low", "Close"):
        r_, v_ = row(F[y], kind, 8, j, j + 3)
        for i, w in enumerate(v_):
            match(f"FY{y} 10-K", y - i // 4, 4 - i % 4, kind.lower(), w)
r_, v_ = row(F[2001], "Closing price per share of common stock", 5)
for i, w in enumerate(v_):
    match("FY2001 10-K", 2001 - i, 4, "close", w)
for q in ("Q1 2009", "Q2 2009", "Q3 2009"):
    match(f"{q} release", 2009, int(q[1]), "close", cells(FREL[q], r"Closing Price Per Share of Common Stock \(at quarter end\)", 3)[1][0])

facts = dict(
    _doc=("Point-in-time fact sheet for STT retrospectives (retro/build_stt.py), generated by retro/generators/stt/gen_stt.py from State Street Corporation's "
          "filings: every raw figure is read from the row it appears in (kept in 'rows'), checked against its filing, and every growth rate, margin, gap and "
          "rule-T value is computed from those figures. Every value carries a source with its publication date (EDGAR acceptance time, ET; a filing accepted "
          "after the 16:00 ET close is dated the next trading day). Decisions: retro/README.md, 'STT'."),
    ticker="STT", sources=SRC, history_vintages=V, prints=prints, guides=G, dividends=dividends, tier1=tier1, capital=capital, notices=notices, events=[],
    company_names=[], splits=[], listings=[], distributions=[], rule_t=rule_t,
    share_basis=dict(text="figures printed before the 2-for-1 split of May 30, 2001 are on the split share (shares of 1997 and 1998 times two)", source=S[2001], quote=SPLIT),
    fiscal_calendar=dict(rule="the calendar year", quote=quote(F[2006], "FOR THE YEAR ENDED DECEMBER 31:"), source=S[2006]),
    price_basis=(f"Yahoo's STT series is State Street Corporation's common stock (NYSE: STT), adjusted for the 2-for-1 split of 2001: {n_ok['before']} printed prices of "
                 f"1999-2000 match it after halving and {n_ok['after'] + n_ok['closes']} of 1997-2009 match it as printed, within two cents, {n_ok['closes']} of them as the range of the "
                 f"closes; {len(odd)} highs or lows do not (the largest gap is {max(abs(x[4] - x[5]) for x in odd):.2f} dollars), and every close does."))
assert all(x[3] != "close" for x in odd)
out = A.out or os.path.join(REPO, "retro", "facts", "STT.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_stt.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings; printed prices matched", n_ok, "not matched", odd)
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"], {y: r["source"] for y, r in v["raw"].items()})
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["eps_sources"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    for x in [p] + p.get("restated", []):
        print(p["quarter"], x["published"], *(x[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp",
              "eps_q", "eps_q_prior")), p["diluted_shares_m"], p["release"], x.get("fy_actual"), x["raw"])
for g in G:
    print(g["published"], g["fy"], g.get("rev_growth"), g.get("eps"))
for t in tier1:
    print(t["published"], t["ratio"], t["as_of"], t["source"])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
