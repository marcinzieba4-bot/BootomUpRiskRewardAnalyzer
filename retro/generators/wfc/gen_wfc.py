#!/usr/bin/env python3
"""Generate retro/facts/WFC.json (2008-2009) from Wells Fargo & Company's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is
asserted present in its own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted
on or before 2009-12-31 are read. Run (the downloads, CIK 72971):

    edgar.py index 72971 <dir>
    edgar.py fetch 72971 <dir> --from 1999-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    edgar.py fetch 72971 <dir> --from 2006-10-01 --to 2009-12-31 --forms 10-Q
    edgar.py fetch 72971 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K --acc <every 8-K with an item besides 9.01>

    python3 -I retro/generators/wfc/gen_wfc.py --filings <dir> [--out retro/facts/WFC.json] [--checklist <dir>/checklist_wfc.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wfc.json

The FY1998-FY2001 annual reports (exhibit 13) are text documents: their tables are read line by line (label, then the
numbers in the printed order); the later ones are HTML, read from html2rows.py's rows ("label | cell | cell").
Later ranges extend this script (or a sibling gen_wfc_1013.py appending to the sheet, the SCHW and TRGP pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/wfc -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/WFC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_wfc.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 72971
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WFC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, name):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            p = os.path.join(d, name)
            assert os.path.exists(p), p
            return p
    raise AssertionError(acc)


def doc_like(acc, prefix, suffix=".rows.txt"):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(suffix)]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


TEXT = {}


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8", errors="replace") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def quote(path, s):
    """Assert a sentence or fragment is in its filing, word for word; add it to the checklist."""
    full = norm(" ".join(lines(path)))
    assert norm(s) in full, (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").strip()
    if t in ("—", "-", "–", "--", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    t = t.strip("()%")
    v = float(t)
    return -v if neg else v


def cells(r):
    out = []
    for t in r.split("|")[1:]:
        try:
            out.append(num(t))
        except ValueError:
            out.append(None)
    return out


def rrow(path, label, start=0, stop=None, k=None, ncells=None, regex=False, allow_none=False):
    """The unique rows-format line in [start, stop) that starts with `label` (a regex if `regex`), with exactly `ncells` cells
    if given; returns (row, the first k values)."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    m = (lambda x: re.match(label, x, re.I)) if regex else (lambda x: x.startswith(label))
    idx = [i for i in range(start, stop) if m(L[i]) and (ncells is None or len(L[i].split("|")) - 1 == ncells)]
    assert len(idx) == 1, (path, label, len(idx), [L[i][:120] for i in idx[:3]])
    r = L[idx[0]]
    v = cells(r)
    v = v[:k] if k else v
    assert allow_none or None not in v, (path, label, r)
    CHECK.setdefault(path, []).append(r)
    return r, v


NUMTOK = re.compile(r"\(?\$?[\d,]*\.?\d+\)?%?|--")


def tnums(rest):
    toks = rest.replace("$", " ").split()
    out = []
    for t in toks:
        if NUMTOK.fullmatch(t):
            out.append(num(t))
        else:
            break
    return out


def trow(path, label, start=0, stop=None, k=None, cont=None):
    """A text-format table line in [start, stop) that starts with `label` and then numbers (or, with `cont`, the line `label`
    alone followed by a line starting with `cont` and then numbers); returns (the line(s) as printed, the first k numbers)."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    hits = []
    for i in range(start, stop):
        if cont is None:
            if L[i].startswith(label + " ") and tnums(L[i][len(label):]):
                hits.append((L[i], tnums(L[i][len(label):])))
        elif L[i] == label and i + 1 < len(L) and L[i + 1].startswith(cont + " ") and tnums(L[i + 1][len(cont):]):
            hits.append((L[i] + " " + L[i + 1], tnums(L[i + 1][len(cont):])))
    assert len(hits) == 1, (path, label, cont, len(hits), [h[0][:100] for h in hits[:3]])
    r, v = hits[0]
    v = v[:k] if k else v
    if cont is None:
        CHECK.setdefault(path, []).append(r)
    else:
        CHECK.setdefault(path, []).append(label)
        CHECK.setdefault(path, []).append(r[len(label) + 1:])
    return r, v


def first(path, pattern, start=0):
    rx = re.compile(pattern, re.I)
    for i, x in enumerate(lines(path)):
        if i >= start and rx.search(x):
            return i
    raise AssertionError((path, pattern))


def next_tday(d):
    return min(x for x in TDAYS if x > d)


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert d <= CUT, acc
    if r[1].endswith("T05:00:00.000Z") or r[1].endswith("T04:00:00.000Z"):     # EDGAR gives the date only
        return d, f"accepted {d} (EDGAR gives the date only; treated as before the open)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next_tday(d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return d, f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


URL = lambda acc, fn: f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}"
SRC = {}


def source(i, acc, title, fn, supports):
    p, filed = published(acc)
    SRC[f"WFC{i}"] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    return f"WFC{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100

# ── filings ─────────────────────────────────────────────────────────────────────
K = {"K98": "0001047469-99-010171", "K99": "0000912057-00-012168", "K00": "0000912057-01-504042", "K01": "0000912057-02-010174",
     "K02": "0001047469-03-008749", "K02A": "0000950149-04-000152", "K03": "0000950134-04-003387", "K04": "0000950134-05-004623",
     "K05": "0000950149-06-000083", "K06": "0000950134-07-004518", "K07": "0000950134-08-003822", "K08": "0000950134-09-003967",
     "K08R": "0000950134-09-010239"}
KF = {"K98": ("EX-13__16", "EX-13__16"), "K99": ("EX-13__12", "EX-13__12"),
      "K00": ("EX-13__a2040410zex-13.txt", "a2040410zex-13.txt"), "K01": ("EX-13__a2072635zex-13.txt", "a2072635zex-13.txt"),
      "K02": ("EX-13__a2104743zex-13.rows.txt", "a2104743zex-13.htm"), "K02A": ("10-K_A__f95455e10vkza.rows.txt", "f95455e10vkza.htm"),
      "K03": ("EX-13__f97006exv13.rows.txt", "f97006exv13.htm"), "K04": ("EX-13__f06409exv13.rows.txt", "f06409exv13.htm"),
      "K05": ("EX-13__f17867exv13.rows.txt", "f17867exv13.htm"), "K06": ("EX-13__f27602exv13.rows.txt", "f27602exv13.htm"),
      "K07": ("EX-13__f38267exv13.rows.txt", "f38267exv13.htm"), "K08": ("EX-13__f51597exv13.rows.txt", "f51597exv13.htm"),
      "K08R": ("EX-99.1__f52336exv99w1.rows.txt", "f52336exv99w1.htm")}
F = {k: doc(K[k], KF[k][0]) for k in K}
TEXTFMT = {"K98", "K99", "K00", "K01"}
F10K = {k: doc_like(K[k], "10-K__") for k in ("K06", "K07", "K08")}            # the 10-K documents (Items 1, 1A, 5)
FY = {"K98": 1998, "K99": 1999, "K00": 2000, "K01": 2001, "K02": 2002, "K02A": 2002, "K03": 2003, "K04": 2004, "K05": 2005,
      "K06": 2006, "K07": 2007, "K08": 2008, "K08R": 2008}
REL = {"Q4 2006": "0000950134-07-000605", "Q1 2007": "0000950134-07-008308", "Q2 2007": "0000950134-07-015257",
       "Q3 2007": "0000950134-07-021345", "Q4 2007": "0000950134-08-000645", "Q1 2008": "0000950134-08-006703",
       "Q2 2008": "0000950134-08-012790", "Q3 2008": "0000950134-08-017998", "Q4 2008": "0000950134-09-001225",
       "Q1 2009": "0000950134-09-008070", "Q2 2009": "0000950123-09-024143", "Q3 2009": "0000950123-09-051763"}
TENQ = {"Q1 2007": "0000950134-07-010415", "Q2 2007": "0000950134-07-016974", "Q3 2007": "0000950134-07-022973",
        "Q1 2008": "0000950134-08-009056", "Q2 2008": "0000950134-08-014705", "Q3 2008": "0000950134-08-018788",
        "Q1 2009": "0000950134-09-010238", "Q2 2009": "0000950123-09-032191", "Q3 2009": "0000950123-09-059235"}
FREL = {q: doc_like(a, "EX-99.1__" if q in ("Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009") else "EX-99__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
VISA8K, RESTATE8K, DIV8K, PRELIM8K = ("0000950134-07-024540", "0001193125-09-027231", "0001193125-09-046787",
                                      "0000950134-09-007222")
FVISA = doc_like(VISA8K, "8-K__")
FRESTATE = doc_like(RESTATE8K, "8-K__")
FDIV = doc_like(DIV8K, "EX-99__")
FPRELIM = doc_like(PRELIM8K, "EX-99.1__")

S = {}
YRS = lambda a, b: f"{a}-{b}"
S["K98"] = source(1, K["K98"], "Wells Fargo & Company FY1998 10-K (annual report, exhibit 13)", KF["K98"][1],
                  "the 1996-1998 consolidated statement of income: the 1996-1997 pre-tax margin change for rule T")
S["K99"] = source(2, K["K99"], "Wells Fargo & Company FY1999 10-K (annual report, exhibit 13)", KF["K99"][1],
                  "the 1997-1999 consolidated statement of income: the 1997-1998 pre-tax margin change and the 1997 diluted shares")
S["K00"] = source(3, K["K00"], "Wells Fargo & Company FY2000 10-K (annual report, exhibit 13)", KF["K00"][1],
                  "the six-year summary (1995-2000), the five-year nonaccrual and restructured loans and other assets (1996-2000) and "
                  "the 1998-2000 consolidated statement of income: the 1996-1997 nonperforming-asset change, the 1998-1999 pre-tax "
                  "margin change and the 1998 diluted shares")
S["K01"] = source(4, K["K01"], "Wells Fargo & Company FY2001 10-K (annual report, exhibit 13)", KF["K01"][1],
                  "the six-year summary (1996-2001), the five-year nonaccrual and restructured loans and other assets (1997-2001) and "
                  "the 1999-2001 consolidated statement of income: the 1996-1997 revenue, provision and expense changes, the "
                  "1997-1998 nonperforming-asset change, the 1999-2000 pre-tax margin change and the 1999 diluted shares; the 2001 "
                  "impairment and other special charges")
S["K02"] = source(5, K["K02"], "Wells Fargo & Company FY2002 10-K (annual report, exhibit 13)", KF["K02"][1],
                  "the six-year summary (1997-2002): the 1997-1998 revenue, provision and expense changes and the 1997 EPS and revenue")
S["K02A"] = source(6, K["K02A"], "Wells Fargo & Company FY2002 10-K/A (Amendment No. 1: automobile leases as operating leases)",
                   KF["K02A"][1],
                   "the five-year summary (1998-2002), the five-year nonaccrual loans and other assets and the 2000-2002 consolidated "
                   "statement of income as amended: the 1998-1999 nonperforming-asset change, the 2000-2001 pre-tax margin change and "
                   "the 2000 diluted shares")
for i, k in enumerate(("K03", "K04", "K05"), start=7):
    y = FY[k]
    S[k] = source(i, K[k], f"Wells Fargo & Company FY{y} 10-K (annual report, exhibit 13)", KF[k][1],
                  f"the six-year summary ({y - 5}-{y}), the five-year nonaccrual loans and other assets ({y - 4}-{y}) and the "
                  f"{y - 2}-{y} consolidated statement of income: the {y - 5}-{y - 4} revenue, provision and expense changes, the "
                  f"{y - 4}-{y - 3} nonperforming-asset change, the {y - 2}-{y - 1} pre-tax margin change, the {y - 5} EPS and "
                  f"revenue and the {y - 2} diluted shares")
S["K06"] = source(10, K["K06"], "Wells Fargo & Company FY2006 10-K (annual report, exhibit 13, and Items 1, 1A and 5)",
                  KF["K06"][1],
                  "the six-year summary (2001-2006), the five-year nonaccrual loans and other assets (2002-2006) and the 2004-2006 "
                  "consolidated statement of income: the FY06 history vintage; the 2001-2006 rule-T changes it reports; Items 1, 1A "
                  "and 5")
RELF = lambda q: os.path.basename(FREL[q]).split("__", 1)[1].replace(".rows.txt", ".htm")
QS = lambda q: (f"Wells Fargo {q} earnings release (8-K exhibit 99)",
                f"{q} five-quarter statement of income, loans, nonaccrual loans and other assets, capital ratios and diluted EPS")
S["Q4 2006"] = source(11, REL["Q4 2006"], *QS("Q4 2006")[:1], RELF("Q4 2006"), QS("Q4 2006")[1] + "; FY2006 actuals")
S["Q1 2007"] = source(12, REL["Q1 2007"], *QS("Q1 2007")[:1], RELF("Q1 2007"), QS("Q1 2007")[1])
S["Q2 2007"] = source(13, REL["Q2 2007"], *QS("Q2 2007")[:1], RELF("Q2 2007"), QS("Q2 2007")[1])
S["Q207Q"] = source(14, TENQ["Q2 2007"], "Wells Fargo & Company Q2 2007 10-Q", os.path.basename(FTENQ["Q2 2007"]).split("__", 1)[1].replace(".rows.txt", ".htm"),
                    "the quarterly dividend raised to 31 cents a share (July 2007)")
S["Q3 2007"] = source(15, REL["Q3 2007"], *QS("Q3 2007")[:1], RELF("Q3 2007"), QS("Q3 2007")[1])
S["VISA"] = source(16, VISA8K, "Wells Fargo & Company 8-K (Item 8.01): special home equity provision and Visa litigation expenses",
                   "f35965e8vk.htm", "the Visa indemnification expenses of $95 million (Q2 2006) and $170 million (Q3 2007) and their "
                                     "per-share effects, to be reflected in future reports")
S["Q4 2007"] = source(17, REL["Q4 2007"], *QS("Q4 2007")[:1], RELF("Q4 2007"),
                      QS("Q4 2007")[1] + "; FY2007 actuals; FY2006 and Q3 2007 as revised for the Visa expenses")
S["K07"] = source(18, K["K07"], "Wells Fargo & Company FY2007 10-K (annual report, exhibit 13, and Items 1, 1A and 5)", KF["K07"][1],
                  "the six-year summary (2002-2007) and the 2005-2007 consolidated statement of income: the FY07 history vintage; "
                  "Items 1, 1A and 5")
S["Q1 2008"] = source(19, REL["Q1 2008"], *QS("Q1 2008")[:1], RELF("Q1 2008"), QS("Q1 2008")[1])
S["Q2 2008"] = source(20, REL["Q2 2008"], *QS("Q2 2008")[:1], RELF("Q2 2008"), QS("Q2 2008")[1] + "; the dividend raised to $0.34")
S["Q3 2008"] = source(21, REL["Q3 2008"], *QS("Q3 2008")[:1], RELF("Q3 2008"), QS("Q3 2008")[1])
S["Q4 2008"] = source(22, REL["Q4 2008"], "Wells Fargo Q4 2008 earnings release (8-K exhibit 99.1)", RELF("Q4 2008"),
                      QS("Q4 2008")[1] + "; FY2008 actuals; the Wachovia acquisition (completed December 31, 2008)")
S["RESTATE"] = source(23, RESTATE8K, "Wells Fargo & Company 8-K (Item 2.02): other-than-temporary impairment recorded in Q4 2008",
                      "d8k.htm", "Q4 2008 and FY2008 net income and EPS reduced by a $328.4 million pre-tax charge")
S["K08"] = source(24, K["K08"], "Wells Fargo & Company FY2008 10-K (annual report, exhibit 13, and Items 1, 1A and 5)", KF["K08"][1],
                  "the six-year summary (2003-2008), the 2006-2008 consolidated statement of income and the quarterly financial "
                  "data: the FY08 history vintage; Q4 2008 as filed; Items 1, 1A and 5")
S["DIV09"] = source(25, DIV8K, "Wells Fargo & Company 8-K (Item 8.01): quarterly dividend to be reduced to $.05", "dex99.htm",
                    "the quarterly common stock dividend reduced from $.34 to $.05 a share")
S["Q1 2009"] = source(26, REL["Q1 2009"], "Wells Fargo Q1 2009 earnings release (8-K exhibit 99.1)", RELF("Q1 2009"), QS("Q1 2009")[1])
S["Q2 2009"] = source(27, REL["Q2 2009"], "Wells Fargo Q2 2009 earnings release (8-K exhibit 99.1)", RELF("Q2 2009"), QS("Q2 2009")[1])
S["Q3 2009"] = source(28, REL["Q3 2009"], "Wells Fargo Q3 2009 earnings release (8-K exhibit 99.1)", RELF("Q3 2009"), QS("Q3 2009")[1])
# the 8-K of 2009-05-11 revises Items 7 and 8 of the FY2008 10-K for the segment realignment and the adoption of FAS 160
# (noncontrolling interests): a vintage of its own, as it changes figures the models read (revenue and pre-tax income; the MSFT
# recast rule)
S["K08R"] = source(29, K["K08R"], "Wells Fargo & Company 8-K (Item 8.01) of 2009-05-11: Items 7 and 8 of the FY2008 10-K revised for "
                   "FAS 160 and the segment realignment", KF["K08R"][1],
                   "the revised five-year summary (2004-2008), the 2006-2008 consolidated statement of income and the quarterly "
                   "financial data: the FY08 history vintage as revised; Q4 2008 as revised")

# ── annual tables: the six- or five-year summary, the statement of income, the nonperforming assets ───────────────────────────
SUMMARY_YEARS = {"K01": list(range(2001, 1995, -1)), "K02": list(range(2002, 1996, -1)), "K02A": list(range(2002, 1997, -1)),
                 "K00": list(range(2000, 1994, -1))}
for k in ("K03", "K04", "K05", "K06", "K07", "K08"):
    SUMMARY_YEARS[k] = list(range(FY[k], FY[k] - 6, -1))
SUMMARY_YEARS["K08R"] = list(range(2008, 2003, -1))         # five years, though titled six-year


def summary(k):
    """A 10-K's summary of selected financial data: measure -> (row, {year: value})."""
    f, ys, n = F[k], SUMMARY_YEARS[k], len(SUMMARY_YEARS[k])
    i0 = first(f, r"(SIX|FIVE)-YEAR SUMMARY OF SELECTED FINANCIAL DATA")
    i1 = i0 + 45
    out = {}
    if k in TEXTFMT:
        spec = {"nii": ("Net interest income", None), "provision": ("Provision for loan losses", None),
                "nonint": ("Noninterest income", None), "expense": ("Noninterest expense", None),
                "eps": ("Diluted earnings", "per common share"), "loans": ("Loans", None)}
        for m, (lab, cont) in spec.items():
            r, v = trow(f, lab, i0, i1, n, cont)
            out[m] = (r, dict(zip(ys, v)))
        return out
    prov = "Provision for loan losses |" if k in ("K02", "K02A", "K03") else "Provision for credit losses |"
    spec = {"nii": "Net interest income |", "provision": prov, "nonint": "Noninterest income |", "expense": "Noninterest expense |",
            "loans": "Loans |"}
    for m, lab in spec.items():
        r, v = rrow(f, lab, i0, i1, n)
        out[m] = (r, dict(zip(ys, v)))
    # diluted EPS before the effect of the 2002 change in accounting principle: the first diluted row of the summary (split
    # over two lines in the FY2007 and FY2008 annual reports)
    L = lines(f)
    idx = [i for i in range(i0, i1) if L[i].startswith("Diluted earnings per common share |") or
           (L[i] == "Diluted earnings" and L[i + 1].startswith("per common share |"))]
    i = idx[0]
    r = L[i + 1] if L[i] == "Diluted earnings" else L[i]
    CHECK.setdefault(f, []).append(r)
    out["eps"] = (("Diluted earnings " if r.startswith("per") else "") + r, dict(zip(ys, cells(r)[:n])))
    return out


def statement(k):
    """A 10-K's consolidated statement of income (three years): measure -> (row, {year: value})."""
    f, y = F[k], FY[k]
    ys = [y, y - 1, y - 2]
    out = {}
    if k in TEXTFMT:
        L = lines(f)
        i = [j for j, x in enumerate(L) if x.startswith("NET INTEREST INCOME ") and len(tnums(x[len("NET INTEREST INCOME"):])) == 3][0]
        spec = {"nii": "NET INTEREST INCOME", "nonint": "Total noninterest income", "pretax": "INCOME BEFORE INCOME TAX EXPENSE",
                "tax": "Income tax expense", "shares": "Diluted average common shares outstanding"}
        for m, lab in spec.items():
            r, v = trow(f, lab, i, i + 60, 3)
            out[m] = (r, dict(zip(ys, v)))
        return out
    L = lines(f)
    i = [j for j, x in enumerate(L) if x.startswith("NET INTEREST INCOME |") and len(x.split("|")) == 4][0]
    spec = {"nii": ("NET INTEREST INCOME |", False), "nonint": ("Total noninterest income |", False),
            "provision": ("Provision for (loan|credit) losses \\|", True),
            "expense": ("Total noninterest expense |", False),
            "pretax": ("INCOME BEFORE INCOME TAX EXPENSE", False), "tax": ("Income tax expense |", False),
            "shares": ("Diluted average common shares outstanding |", False)}
    for m, (lab, rx) in spec.items():
        r, v = rrow(f, lab, i - 2, i + 60, 3, ncells=3, regex=rx)
        out[m] = (r, dict(zip(ys, v)))
    return out


def npa(k):
    """A 10-K's five-year table of nonaccrual (and restructured) loans and other assets: (row, {year: total})."""
    f, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    if k in TEXTFMT:
        L = lines(f)
        i0 = [j for j, x in enumerate(L) if x == "Total nonaccrual and restructured" and L[j + 1].startswith("loans and other assets ")][0]
        r, v = trow(f, "Total nonaccrual and restructured", i0, i0 + 1, 5, cont="loans and other assets")
        return r, dict(zip(ys, v))
    lab = "Total nonperforming assets |" if k in ("K06", "K07", "K08") and any(
        x.startswith("Total nonperforming assets |") and len(x.split("|")) == 6 for x in lines(f)) else "Total nonaccrual loans and other assets |"
    r, v = rrow(f, lab, ncells=5)
    return r, dict(zip(ys, v))


ANN = {k: {} for k in K}
for k in K:
    if k not in ("K98", "K99"):
        ANN[k]["summary"] = summary(k)
    ANN[k]["statement"] = statement(k)
    if k not in ("K98", "K99", "K02"):
        ANN[k]["npa"] = npa(k)
PUB = {k: SRC[S[k]]["published"] if k in S else published(K[k])[0] for k in K}
ORDER = sorted(K, key=lambda k: (PUB[k], k))


def latest(kind, years, by):
    """The latest 10-K published by `by` whose `kind` table reports every one of `years`."""
    for k in reversed([k for k in ORDER if PUB[k] <= by]):
        t = ANN[k].get(kind)
        if t is None:
            continue
        rep = t[1] if kind == "npa" else next(iter(t.values()))[1]
        if all(y in rep for y in years):
            return k
    raise AssertionError((kind, years, by))


# ── rule T over the decade of the FY2006 10-K (1997-2006), each change from the latest 10-K published by 2008-01-04 that
#    reports both years ─────────────────────────────────────────────────────────────────────────────────
RT_BY = "2008-01-04"
RULE_T_KEYS = {"revenue": (1, False), "credit_cost": (10, True), "expense_gap": (1, True), "npa_gap": (1, True),
               "pretax_margin": (10, False)}
MEAS = {"revenue": "revenue growth, % (net interest income plus noninterest income, the six-year summary)",
        "credit_cost": "change in the provision for credit (loan) losses as a share of revenue, bp",
        "expense_gap": "growth of noninterest expense less revenue growth, pp",
        "npa_gap": "growth of nonaccrual (and restructured) loans and other assets less growth of year-end loans, pp",
        "pretax_margin": "change in the pre-tax margin (income before income tax expense over net interest income plus noninterest "
                         "income, the consolidated statement of income), bp"}
for k in K:
    if k in S:
        continue
rule_t = {}
for key, (unit, lower) in RULE_T_KEYS.items():
    vals, raw = {}, {}
    for y in range(1997, 2007):
        if key == "pretax_margin":
            k = latest("statement", [y - 1, y], RT_BY)
            st = ANN[k]["statement"]
            rev = [st["nii"][1][z] + st["nonint"][1][z] for z in (y - 1, y)]
            pre = [st["pretax"][1][z] for z in (y - 1, y)]
            raw[str(y)] = dict(source=S[k], pretax_m=pre, revenue_m=rev, rows=[st["nii"][0], st["nonint"][0], st["pretax"][0]])
            vals[str(y)] = round((pre[1] / rev[1] - pre[0] / rev[0]) * 10000 + 0.0, 1)
        elif key == "npa_gap":
            k = latest("npa", [y - 1, y], RT_BY)
            sm = ANN[k]["summary"]
            nr = ANN[k]["npa"]
            na = [nr[1][z] for z in (y - 1, y)]
            lo = [sm["loans"][1][z] for z in (y - 1, y)]
            raw[str(y)] = dict(source=S[k], npa_m=na, loans_m=lo, rows=[nr[0], sm["loans"][0]])
            vals[str(y)] = round(pct(*na) - pct(*lo) + 0.0, 2)
        else:
            k = latest("summary", [y - 1, y], RT_BY)
            sm = ANN[k]["summary"]
            rev = [sm["nii"][1][z] + sm["nonint"][1][z] for z in (y - 1, y)]
            rows = [sm["nii"][0], sm["nonint"][0]]
            if key == "revenue":
                raw[str(y)] = dict(source=S[k], revenue_m=rev, rows=rows)
                vals[str(y)] = round(pct(*rev) + 0.0, 2)
            elif key == "credit_cost":
                pv = [sm["provision"][1][z] for z in (y - 1, y)]
                raw[str(y)] = dict(source=S[k], provision_m=pv, revenue_m=rev, rows=rows + [sm["provision"][0]])
                vals[str(y)] = round((pv[1] / rev[1] - pv[0] / rev[0]) * 10000 + 0.0, 1)
            else:
                ex = [sm["expense"][1][z] for z in (y - 1, y)]
                raw[str(y)] = dict(source=S[k], expense_m=ex, revenue_m=rev, rows=rows + [sm["expense"][0]])
                vals[str(y)] = round(pct(*ex) - pct(*rev) + 0.0, 2)
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    th = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))
    rule_t[key] = dict(measure=MEAS[key] + " (each pair of years from the latest 10-K published by 2008-01-04 that reports both)",
                       unit=unit, lower_is_better=lower, values=vals, thresholds=th, raw=raw)

# ── the 2001 special charges and the 1998 merger charges: no year meets the AAPL FY2002 test ────────────────────────────────
Q01 = quote(F["K01"], "The decreases in net income and earnings per share were due to second quarter 2001 non-cash impairment of "
                      "public and private equity securities and other special charges of $1.16 billion (after tax), or $.67 per share.")
Q98 = quote(F["K98"], "In connection with the Merger, approximately $1 billion of Merger-related expenses were recognized in the "
                      "fourth quarter of 1998")
SPLIT06 = quote(F["K06"], "All common share and per share disclosures in this Report reflect the two-for-one stock split in the form "
                          "of a 100% stock dividend distributed August 11, 2006.")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
DIVERS = "We are a diversified financial services company."
COMP = "The financial services industry is highly competitive."
ECON = {"K06": "AN ECONOMIC SLOWDOWN COULD REDUCE DEMAND FOR OUR PRODUCTS AND SERVICES AND LEAD TO LOWER REVENUE AND LOWER EARNINGS.",
        "K07": "AN ECONOMIC RECESSION OR EVEN A MODEST SLOWDOWN COULD REDUCE DEMAND FOR OUR PRODUCTS AND SERVICES AND LEAD TO LOWER "
               "REVENUE AND LOWER EARNINGS.",
        "K08": "The economic recession could reduce demand for our products and services and lead to lower revenue and lower earnings."}
LIST = {"K06": "The Company’s common stock is listed on the New York Stock Exchange.",
        "K07": "Common Stock, par value $1-2/3 | New York Stock Exchange",
        "K08": "Common Stock, par value $1-2/3 | New York Stock Exchange (“NYSE”)"}
for k in ("K06", "K07", "K08"):
    quote(F10K[k], DIVERS)
    quote(F10K[k], COMP)
    quote(F[k], ECON[k])
    quote(F10K[k], LIST[k])
    # no 10-K calls the business cyclical: the word is used of the economy, of bond yields and of a loan category only
    txt = " ".join(lines(F10K[k]) + lines(F[k]))
    uses = re.findall(r"\S+ cyclical \S+ \S+ \S+ \S+|Cyclical retailers", txt, re.I)
    allowed = ("normal cyclical nature of the economy", "the cyclical low in yields", "Cyclical retailers")
    assert uses and all(any(a in u for a in allowed) for u in uses), (k, uses)
CYC = {k: quote(F[k], "the normal cyclical nature of the economy") for k in ("K06", "K07")}
CYC["K08"] = quote(F["K08"], "Cyclical retailers")
# each 10-K's own uses of the word, so a vintage quotes only its own filing (the first draft quoted all three in every vintage, a later
# 10-K's words in an earlier vintage; found by reading the 2008 models before any validation output was kept)
CYC_USE = {"K06": "the word is used of the economy ('the normal cyclical nature of the economy') and of bond yields",
           "K07": "the word is used of the economy ('the normal cyclical nature of the economy')",
           "K08": "the word is used of a loan category ('Cyclical retailers', a line of its loan tables)"}
DUR = ("DURABLE, risk 2: the 10-K ties revenue and earnings to the economy and names competition, a cycle and a competitive field, "
       "and does not call its own business cyclical: {cyc} (the JPM, SCHW, LOW and SHW reading); no theme in taxonomy_eras.json is live "
       "for a bank holding company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words "
       "stay here (the PEP obesity rule)")
NORM = ("diluted EPS before the effect of the 2002 change in accounting principle (the FAS 142 goodwill transition charge), each "
        "year from the latest filing that reports it, GAAP: no filing publishes a figure excluding one-offs, and no year meets the "
        "AAPL FY2002 test (the largest listed items, 2001's impairment and other special charges of $1.16 billion after tax and "
        "1998's approximately $1 billion of merger-related expenses before tax, against $3.4 billion and $2.2 billion of net "
        "income); the provision for credit losses, reserve builds included, is a bank's recurring credit cost, not a one-off item")


def vintage(k, why_k=None):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it."""
    y = FY[k]
    by = PUB[k]
    years = list(range(y - 9, y + 1))
    eps, rev, sh, eps_src, sh_src, eps_pub, sh_pub, rows = {}, {}, {}, {}, {}, {}, {}, []
    for z in years:
        ks = latest("summary", [z], by)
        sm = ANN[ks]["summary"]
        eps[str(z)] = sm["eps"][1][z]
        rev[str(z)] = round((sm["nii"][1][z] + sm["nonint"][1][z]) / 1000, 3)
        eps_src[str(z)], eps_pub[str(z)] = S[ks], PUB[ks]
        kt = latest("statement", [z], by)
        sh[str(z)] = ANN[kt]["statement"]["shares"][1][z]
        sh_src[str(z)], sh_pub[str(z)] = S[kt], PUB[kt]
    used = sorted({x for x in list(eps_src.values()) + list(sh_src.values())}, key=lambda s: int(s[3:]))
    st, sm = ANN[k]["statement"], ANN[k]["summary"]
    for m in ("nii", "nonint", "provision", "expense", "eps", "loans"):
        rows.append(sm[m][0])
    for m in ("nii", "nonint", "pretax", "tax", "shares"):
        rows.append(st[m][0])
    revy = st["nii"][1][y] + st["nonint"][1][y]
    assert abs(revy / 1000 - rev[str(y)]) < 0.0006, (k, revy, rev[str(y)])
    pre, tax, prov = st["pretax"][1][y], st["tax"][1][y], sm["provision"][1][y]
    margin = r2(pre / revy * 100)
    nii, nonint = sm["nii"][1], sm["nonint"][1]
    groups = [["Net interest income", round(nii[y] / 1000, 3), r1(pct(nii[y - 1], nii[y]))],
              ["Noninterest income", round(nonint[y] / 1000, 3), r1(pct(nonint[y - 1], nonint[y]))]]
    groups.sort(key=lambda g: -g[1])
    lab = f"FY{y % 100:02d}"
    wk = why_k or k
    why = (f"'{DIVERS}' '{COMP}' (FY{y} 10-K, Item 1) '{ECON[wk]}' (FY{y} annual report, risk factors); "
           f"{DUR.format(cyc=CYC_USE[wk])}")
    return dict(
        published=by, sources=[S[k]] + ([S[wk]] if wk != k else []) + [s for s in used if s not in (S[k], S[wk])], fy_label=lab,
        kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded={}, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=eps_src, diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin,
        prev_fy_op_margin_note=f"{lab} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_credit_cost=r2(prov / revy * 100),
        prev_fy_sales_growth=r1(pct(nii[y - 1] + nonint[y - 1], revy)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab} income tax expense ${tax:,.0f}M on pre-tax ${pre:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line="bank holding company: community banking, wholesale banking, Wells Fargo Financial (consumer finance)",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company="Wells Fargo & Company", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=NORM)


V = [vintage("K06"), vintage("K07"), vintage("K08"), vintage("K08R", why_k="K08")]
# the revision changes revenue and pre-tax income (FAS 160), not EPS or diluted shares (asserted)
assert V[3]["eps_normalized"] == V[2]["eps_normalized"] and V[3]["diluted_shares_m"] == V[2]["diluted_shares_m"]
assert V[3]["revenue_usd_b"] != V[2]["revenue_usd_b"]
QFAS = quote(doc_like(K["K08R"], "8-K__"), "The adoption of FAS 160 required that noncontrolling interests (previously referred to as minority interests) be "
                        "reported as a component of total equity in the Company’s consolidated balance sheet.")
V[3]["normalization"] += ("; the 8-K of 2009-05-11 revises the FY2008 10-K's Items 7 and 8 for FAS 160 (noncontrolling interests in "
                          "noninterest income and expense, so revenue and pre-tax income change, EPS and diluted shares do not) and the "
                          "segment realignment: 2004-2008 from it, earlier years from the FY2008 10-K")

# ── prints: each release's five-quarter tables (the quarter, the quarter before, the year-ago quarter as that release prints it) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"nii": r"NET INTEREST INCOME \|", "provision": r"Provision for credit losses \|", "nonint": r"Total noninterest income \|",
        "expense": r"Total noninterest expense \|", "pretax": r"INCOME (\(LOSS\) )?BEFORE INCOME TAX EXPENSE",
        "tax": r"Income tax expense( \(benefit\))? \|",
        "eps": r"DILUTED EARNINGS (\(LOSS\) )?PER COMMON SHARE \|", "shares": r"Diluted average common shares outstanding \|"}


def five_q(f, ncol=5):
    """The release's five-quarter statement of income (ncol 5) or its quarter-and-year statement (ncol 6)."""
    L = lines(f)
    i = [j for j, x in enumerate(L) if x.upper().startswith("NET INTEREST INCOME |") and len(x.split("|")) == ncol + 1][0]
    return {m: rrow(f, lab, i - 2, i + 45, None, ncells=ncol, regex=True, allow_none=ncol == 6) for m, lab in STMT.items()}


def tenq_cols(fq):
    """The 10-Q's statement of income (the quarter and the year-ago quarter) and every total of nonaccrual loans and other
    (nonperforming) assets and of loans it prints (the quarter end is among their cells)."""
    L = lines(fq)
    i = [j for j, x in enumerate(L) if x.upper().startswith("NET INTEREST INCOME |") and len(x.split("|")) in (3, 5)][0]
    out = {m: cells([x for x in L[i - 2:i + 45] if re.match(lab, x, re.I)][0])[:2] for m, lab in STMT.items() if m not in ("eps", "shares", "tax")}
    out["npa"] = [c for x in L if re.match(r"Total nonaccrual loans and other (nonperforming )?assets \|", x, re.I) for c in cells(x)]
    out["loans"] = [c for x in L if x.startswith("Total loans |") for c in cells(x)]
    return out


prints = []
for q, f in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st = five_q(f)
    rl, vl = rrow(f, r"Total loans \(net of unearned income\)( \(1\))? \|", ncells=5, regex=True)
    rn, vn = rrow(f, r"Total nonaccrual loans and other (nonperforming )?assets \|", ncells=5, regex=True)
    v = {m: st[m][1] for m in st}
    # Tier 1: the five-quarter summary's row (the first five-quarter 'Tier 1 capital' row after the summary's diluted EPS row)
    L = lines(f)
    i5 = [j for j, x in enumerate(L) if re.match(r"Diluted earnings( \(loss\))? per common share \|", x, re.I) and len(x.split("|")) == 6
          and cells(x) == v["eps"]][0]
    i6 = [j for j, x in enumerate(L) if j > i5 and x.startswith("Tier 1 capital |") and len(x.split("|")) == 6][0]
    rt, vt = rrow(f, "Tier 1 capital |", i6, i6 + 1, ncells=5)
    rev = [v["nii"][j] + v["nonint"][j] for j in range(5)]
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], provision_m=v["provision"][0],
               provision_prior_m=v["provision"][4], expense_m=v["expense"][0], expense_prior_m=v["expense"][4],
               pretax_m=v["pretax"][0], pretax_prior_m=v["pretax"][4], npa_m=vn[0], npa_prior_m=vn[4], loans_m=vl[0],
               loans_prior_m=vl[4])
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    d = dict(sales_pct=r1(pct(rev[4], rev[0])), seq_pct=r1(pct(rev[1], rev[0])), credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100),
             pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100), expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
             expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(rev[4], rev[0])),
             npa_pct=r1(pct(vn[4], vn[0])), loans_pct=r1(pct(vl[4], vl[0])), npa_gap_pp=r1(pct(vn[4], vn[0]) - pct(vl[4], vl[0])))
    # the 10-Q of the same quarter (Q1-Q3): every signal row must match the release, or the 10-Q restates it
    diffs = {}
    if q in FTENQ:
        tq = tenq_cols(FTENQ[q])
        for m in ("nii", "provision", "nonint", "expense", "pretax"):
            if tq[m] != [v[m][0], v[m][4]]:
                diffs[m] = (tq[m], [v[m][0], v[m][4]])
        if vn[0] not in tq["npa"]:
            diffs["npa"] = vn[0]
        if vl[0] not in tq["loans"]:
            diffs["loans"] = vl[0]
        assert not diffs, (q, diffs)            # every signal row of every 10-Q matches its release (checked)
    pub = SRC[S[q]]["published"]
    filed = SRC[S[q]]["filed"]
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **d, eps_q=v["eps"][0], eps_q_prior=v["eps"][4],
             diluted_shares_m=v["shares"][0], tier1=vt[0], npa_b=round(vn[0] / 1000, 3), sales_b=round(rev[0] / 1000, 3),
             rows=dict(nii=st["nii"][0], nonint=st["nonint"][0], provision=st["provision"][0], expense=st["expense"][0],
                       pretax=st["pretax"][0], eps=st["eps"][0], shares=st["shares"][0], loans=rl, npa=rn, tier1=rt),
             _diffs=diffs, _filed=filed)
    if qn == 4:
        s6 = five_q(f, 6)
        w = {m: s6[m][1] for m in s6}
        revy, revy0 = w["nii"][3] + w["nonint"][3], w["nii"][4] + w["nonint"][4]
        p["_fy"] = dict(rev=revy, rev0=revy0, provision=w["provision"][3], pretax=w["pretax"][3], tax=w["tax"][3], eps=w["eps"][3],
                        eps0=w["eps"][4], shares=w["shares"][3], rows=[s6[m][0] for m in ("nii", "nonint", "provision", "pretax", "tax", "eps", "shares")],
                        nii=w["nii"][3], nii0=w["nii"][4], nonint=w["nonint"][3], nonint0=w["nonint"][4])
    prints.append(p)

# ── the print notes: the release's own words on its one-offs and acquisitions, quoted ─────────────────────────────────────
NOTES = {
    "Q4 2007": ("the quarter's provision includes the special home equity provision announced in the 8-K of 2007-11-27; the release "
                "gives its per-share effect, never an EPS without it, so EPS stays GAAP (and the provision is the credit cost the "
                "signals score); the release prints Q3 2007 and FY2006 as revised for the Visa litigation expenses ($0.64, $2.47)",
                ["Fourth quarter results included the impact of the $1.4 billion (pre tax) credit reserve build ($0.27 per share)."]),
    "Q2 2008": ("the provision includes a credit reserve build, with its per-share effect only; the quarterly dividend is raised to "
                "$0.34", ["Earnings per share were 14 cents below that of last year due to $2.3 billion of higher provision expense"]),
    "Q3 2008": ("the merger agreement with Wachovia Corporation (8-K of 2008-10-03) is pending; the figures are Wells Fargo's alone",
                ["WACHOVIA MERGER ON TRACK FOR Q4 CLOSE"]),
    "Q4 2008": ("Wachovia is acquired on December 31, 2008: the year-end loans and nonperforming assets include it (its credit-impaired "
                "loans, accounted for under SOP 03-3, are not reported as nonaccrual), the quarter's revenue and expenses do not; the "
                "EPS is after the preferred dividends on the Capital Purchase Program stock; the credit reserve build and the "
                "impairment are given as per-share effects, never an EPS without them, so EPS stays GAAP",
                ["Successfully closed Wachovia acquisition on December 31, 2008",
                 "Diluted earnings per share of $0.75, including credit reserve build ($1.51 per share) and other-than-temporary "
                 "impairment ($0.31 per share)"]),
    "Q1 2009": ("the first quarter with Wachovia in revenue and expenses (the year-ago quarter is Wells Fargo's alone, so growth is as "
                "published); the release gives the merger and reserve-build effects per share, never an EPS without them",
                ["Earnings per common share of $0.56, after merger-related and restructuring expense of $206 million ($0.03 per "
                 "common share) and $1.3 billion credit reserve build ($0.19 per common share)"]),
    "Q2 2009": ("Wachovia in the quarter, not in the year-ago quarter; the effects are given per share, never an EPS without them",
                ["Diluted earnings per common share of $0.57, up 8 percent from last year, after $700 million credit reserve build "
                 "($0.10 per common share), FDIC special assessment of $565 million ($0.08 per common share) and merger-related and "
                 "restructuring expenses of $244 million ($0.03 per common share)"]),
    "Q3 2009": ("Wachovia in the quarter, not in the year-ago quarter",
                ["Diluted earnings per common share of $0.56, up 14 percent from last year; $1.69 per share year to date"]),
}
FY_ACT = {}
for p in prints:
    q, f = p["quarter"], FREL[p["quarter"]]
    qn, fy = p["q"], p["fy"]
    raw, d = p["raw"], p
    rel_date = dt.date.fromisoformat(p["published"])
    p["release"] = f"{rel_date:%b} {rel_date.day}"
    p["release_time"] = f"before the open on {p['release']}: 8-K {p.pop('_filed')}"
    p["period_end"] = f"{fy}-{PE[qn]}"
    p.pop("_diffs")
    p["sales_note"] = (f"revenue (net interest income plus noninterest income) ${raw['revenue_m']:,.0f}M vs ${raw['revenue_prior_m']:,.0f}M "
                       f"a year earlier, ${raw['revenue_prev_q_m']:,.0f}M the quarter before")
    p["credit_note"] = (f"provision for credit losses ${raw['provision_m']:,.0f}M vs ${raw['provision_prior_m']:,.0f}M; nonaccrual loans "
                        f"and other assets ${raw['npa_m']:,.0f}M vs ${raw['npa_prior_m']:,.0f}M a year earlier; loans "
                        f"${raw['loans_m']:,.0f}M vs ${raw['loans_prior_m']:,.0f}M")
    e = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    p["eps_note"] = f"diluted EPS {e(p['eps_q'])} vs {e(p['eps_q_prior'])}, GAAP"
    p["shares_note"] = (f"diluted shares {p['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p['tier1']:.2f}%; noninterest expense "
                        f"${raw['expense_m']:,.0f}M vs ${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(f, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        a = p.pop("_fy")
        lab = f"FY{fy % 100:02d}"
        m = r2(a["pretax"] / a["rev"] * 100)
        fa = dict(fy=fy, fy_label=lab, eps_normalized=a["eps"], revenue_usd_b=round(a["rev"] / 1000, 3), diluted_shares_m=a["shares"],
                  normalization_note=f"{lab} ${a['eps']:.2f}, diluted EPS, GAAP ({q} release)",
                  op_margin=m, op_margin_note=f"{lab} income before income tax expense ${a['pretax']:,.0f}M / revenue ${a['rev']:,.0f}M ({q} release)",
                  pretax_margin=m, pretax_margin_note=f"{lab} income before income tax expense ${a['pretax']:,.0f}M / revenue ${a['rev']:,.0f}M ({q} release)",
                  credit_cost=r2(a["provision"] / a["rev"] * 100), sales_growth=r1(pct(a["rev0"], a["rev"])),
                  tax_rate=round(a["tax"] / a["pretax"], 4), tax_note=f"{lab} income tax expense ${a['tax']:,.0f}M on pre-tax ${a['pretax']:,.0f}M",
                  rows=a["rows"])
        # a Q4 release that prints the year before on a revised basis restates it from its own date (the JPM encoding): the Q4
        # 2007 release prints FY2006 at $2.47, revised for the Visa litigation expense of Q2 2006 (the 8-K of 2007-11-27)
        prior_vintage = {2006: None, 2007: V[0], 2008: V[1]}[fy]
        if prior_vintage and abs(prior_vintage["eps_normalized"][str(fy - 1)] - a["eps0"]) > 1e-9:
            fa["restates"] = {str(fy - 1): a["eps0"]}
            fa["restates_note"] = (f"FY{(fy - 1) % 100:02d} ${a['eps0']:.2f} as the {q} release prints it (the FY{fy - 1} 10-K's "
                                   f"${prior_vintage['eps_normalized'][str(fy - 1)]:.2f}, revised for the Visa litigation expense of "
                                   f"$95 million recorded in Q2 {fy - 1}, 8-K of 2007-11-27)")
        p["fy_actual"] = fa
        FY_ACT[fy] = a

# the Q4 2008 print is restated twice: its EPS and the year's by the 8-K of 2009-02-12 (after the close: 2009-02-13), which records
# a further $328.4 million other-than-temporary impairment in the quarter; its lines by the FY2008 10-K's quarterly financial data
# (2009-02-27), which first prints the quarter with the charge. Loans and nonaccrual assets are not in the 10-K's quarterly table,
# so they stay as released ('restated', the JPM encoding: a quarter from the latest filing that reports it)
R8K = [doc_like(RESTATE8K, "8-K__")]
QR = quote(FRESTATE, "The Company expects this charge will reduce full-year 2008 net income to $2,655 million, or $0.70 per common "
                     "share, from $2,842 million, or $0.75 per share, as previously reported. For fourth quarter 2008, the Company expects "
                     "the charge to increase its previously reported net loss to $(2,734) million, or $(0.84) per share, from $(2,547) "
                     "million, or $(0.79) per share.")
p08 = [p for p in prints if p["quarter"] == "Q4 2008"][0]
fa8 = dict(p08["fy_actual"], eps_normalized=0.70,
           normalization_note="FY08 $0.70, diluted EPS, GAAP (the 8-K of 2009-02-12 revising the Q4 2008 release's $0.75 for a "
                              "$328.4 million other-than-temporary impairment)")
fa8.pop("rows")
der = {k: p08[k] for k in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp", "expense_pct",
                           "expense_gap_pp", "npa_pct", "loans_pct", "npa_gap_pp")}
rs1 = dict(published=SRC[S["RESTATE"]]["published"], source=S["RESTATE"], raw=dict(p08["raw"]), **der, eps_q=-0.84,
           fy_actual=fa8, rows=[QR],
           eps_note="diluted EPS $(0.84) vs $0.41, GAAP (the 8-K of 2009-02-12 revising the release's $(0.79))")
# the FY2008 10-K's quarterly table
F8 = F["K08"]
iq = first(F8, r"^Condensed Consolidated Statement of Income — Quarterly")
qt = {m: rrow(F8, lab, iq, iq + 45, None, ncells=8, regex=True) for m, lab in STMT.items() if m != "tax"}
qv = {m: x[1] for m, x in qt.items()}
qrev = [qv["nii"][j] + qv["nonint"][j] for j in range(8)]
raw10 = dict(p08["raw"], revenue_m=qrev[0], revenue_prior_m=qrev[4], revenue_prev_q_m=qrev[1], provision_m=qv["provision"][0],
             provision_prior_m=qv["provision"][4], expense_m=qv["expense"][0], expense_prior_m=qv["expense"][4],
             pretax_m=qv["pretax"][0], pretax_prior_m=qv["pretax"][4])
assert qv["eps"][0] == -0.84 and qv["shares"][0] == p08["diluted_shares_m"]
for m in ("provision", "expense"):
    assert raw10[f"{m}_m"] == p08["raw"][f"{m}_m"], m
cc, cc0 = raw10["provision_m"] / raw10["revenue_m"] * 100, raw10["provision_prior_m"] / raw10["revenue_prior_m"] * 100
pm, pm0 = raw10["pretax_m"] / raw10["revenue_m"] * 100, raw10["pretax_prior_m"] / raw10["revenue_prior_m"] * 100
der10 = dict(sales_pct=r1(pct(qrev[4], qrev[0])), seq_pct=r1(pct(qrev[1], qrev[0])), credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100),
             pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
             expense_pct=r1(pct(raw10["expense_prior_m"], raw10["expense_m"])),
             expense_gap_pp=r1(pct(raw10["expense_prior_m"], raw10["expense_m"]) - pct(qrev[4], qrev[0])),
             npa_pct=p08["npa_pct"], loans_pct=p08["loans_pct"], npa_gap_pp=p08["npa_gap_pp"])
rs2 = dict(published=SRC[S["K08"]]["published"], source=S["K08"], raw=raw10, **der10, eps_q=-0.84, sales_b=round(qrev[0] / 1000, 3),
           rows=[x[0] for x in qt.values()],
           sales_note=(f"revenue (net interest income plus noninterest income) ${qrev[0]:,.0f}M vs ${qrev[4]:,.0f}M a year earlier, "
                       f"${qrev[1]:,.0f}M the quarter before (the FY2008 10-K's quarterly financial data, with the impairment)"),
           eps_note="diluted EPS $(0.84) vs $0.41, GAAP (the FY2008 10-K)")
# the 8-K of 2009-05-11 prints the quarter again, revised for FAS 160 (a quarter from the latest filing that reports it)
F8R = F["K08R"]
iqr = first(F8R, r"^Condensed Consolidated Statement of Income — Quarterly")
qtr = {m: rrow(F8R, lab, iqr, iqr + 45, None, ncells=8, regex=True) for m, lab in STMT.items() if m != "tax"}
qvr = {m: x[1] for m, x in qtr.items()}
qrevr = [qvr["nii"][j] + qvr["nonint"][j] for j in range(8)]
raw10r = dict(p08["raw"], revenue_m=qrevr[0], revenue_prior_m=qrevr[4], revenue_prev_q_m=qrevr[1], provision_m=qvr["provision"][0],
              provision_prior_m=qvr["provision"][4], expense_m=qvr["expense"][0], expense_prior_m=qvr["expense"][4],
              pretax_m=qvr["pretax"][0], pretax_prior_m=qvr["pretax"][4])
assert qvr["eps"][0] == -0.84 and qvr["shares"][0] == p08["diluted_shares_m"]
cc, cc0 = raw10r["provision_m"] / raw10r["revenue_m"] * 100, raw10r["provision_prior_m"] / raw10r["revenue_prior_m"] * 100
pm, pm0 = raw10r["pretax_m"] / raw10r["revenue_m"] * 100, raw10r["pretax_prior_m"] / raw10r["revenue_prior_m"] * 100
der10r = dict(sales_pct=r1(pct(qrevr[4], qrevr[0])), seq_pct=r1(pct(qrevr[1], qrevr[0])), credit_cost=r2(cc),
              credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
              expense_pct=r1(pct(raw10r["expense_prior_m"], raw10r["expense_m"])),
              expense_gap_pp=r1(pct(raw10r["expense_prior_m"], raw10r["expense_m"]) - pct(qrevr[4], qrevr[0])),
              npa_pct=p08["npa_pct"], loans_pct=p08["loans_pct"], npa_gap_pp=p08["npa_gap_pp"])
rs3 = dict(published=SRC[S["K08R"]]["published"], source=S["K08R"], raw=raw10r, **der10r, eps_q=-0.84,
           sales_b=round(qrevr[0] / 1000, 3), rows=[x[0] for x in qtr.values()],
           sales_note=(f"revenue (net interest income plus noninterest income) ${qrevr[0]:,.0f}M vs ${qrevr[4]:,.0f}M a year earlier, "
                       f"${qrevr[1]:,.0f}M the quarter before (the 8-K of 2009-05-11, revised for FAS 160)"),
           eps_note="diluted EPS $(0.84) vs $0.41, GAAP (the 8-K of 2009-05-11)")
p08["restated"] = [rs1, rs2, rs3]
# the FY2007 10-K's quarterly table prints Q4 2007 as released (checked)
F7 = F["K07"]
iq7 = [i for i, x in enumerate(lines(F7)) if x == "Quarterly Financial Data"][-1]
p07 = [p for p in prints if p["quarter"] == "Q4 2007"][0]
for m, key in (("nii", None), ("provision", "provision_m"), ("expense", "expense_m"), ("pretax", "pretax_m")):
    r_, v_ = rrow(F7, STMT[m], iq7, min(iq7 + 60, len(lines(F7))), None, ncells=8, regex=True)
    if key:
        assert v_[0] == p07["raw"][key] and v_[4] == p07["raw"][key.replace("_m", "_prior_m")], (m, v_)

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
D1 = quote(FTENQ["Q2 2007"], "In July 2007, the Board authorized a quarterly common stock dividend of 31 cents per share, an increase of 3 "
                             "cents per share, or 11%, from the prior quarter.")
D2 = quote(FREL["Q2 2008"], "As a result of the Company’s performance and confidence in long-term growth, the Board of Directors increased "
                            "the Company’s third quarter common stock dividend to $0.34 per share, an increase of 10 percent from the "
                            "second quarter dividend of $0.31 per share.")
D3 = quote(FDIV, "announced today that its Board of Directors will reduce the quarterly common stock dividend from $.34 to $.05 per "
                 "share. The next dividend is expected to be declared in April 2009.")
dividends = [dict(published=SRC[S["Q207Q"]]["published"], quarterly=0.31, source=S["Q207Q"], note=f"$0.31 a quarter: '{D1}' (Q2 2007 10-Q)"),
             dict(published=SRC[S["Q2 2008"]]["published"], quarterly=0.34, source=S["Q2 2008"], note=f"$0.34 a quarter: '{D2}' (Q2 2008 release)"),
             dict(published=SRC[S["DIV09"]]["published"], quarterly=0.05, source=S["DIV09"],
                  note=f"$0.05 a quarter: 'Wells Fargo & Company ... {D3}' (8-K of 2009-03-06)")]

# ── the 2006 split: every figure published before it is on the earlier share basis (the shared on_basis helper restates it) ──
splits = [dict(effective="2006-08-14", ratio=2, source=S["K06"], published=SRC[S["K06"]]["published"],
               note=f"'{SPLIT06}' (FY2006 annual report); Yahoo's split date 2006-08-14 (the first trading day on the new basis)")]

# ── the preliminary Q1 2009 8-K: no print (the WM rule), quoted for the record ───────────────────────────────────────────────
PRE = quote(FPRELIM, "said today it expects to report record net income of approximately $3 billion for first quarter 2009, or "
                     "approximately $0.55 per common share after preferred dividends")

facts = dict(
    _doc=("Point-in-time fact sheet for WFC retrospectives (retro/build_wfc.py), generated by retro/generators/wfc/gen_wfc.py from "
          "Wells Fargo & Company's own filings: every raw figure is read from the row it appears in (kept in 'rows'), checked "
          "against its filing, and every growth rate, margin, gap and rule-T value is computed from those figures. Every value "
          "carries a source with its publication date (EDGAR acceptance time, ET; a filing accepted after the 16:00 ET close is "
          "dated the next trading day). Per-share figures are as published; the builder restates those published before the "
          "2006-08-14 split ('splits', the shared on_basis helper). Decisions: retro/README.md, 'WFC'."),
    ticker="WFC", sources=SRC, history_vintages=V, prints=prints, guides=[], dividends=dividends, events=[], company_names=[],
    splits=splits, listings=[], distributions=[], rule_t=rule_t,
    no_print=[dict(published=published(PRELIM8K)[0], filed=published(PRELIM8K)[1], url=URL(PRELIM8K, "f52091exv99w1.htm"),
                   title="Wells Fargo 8-K (Item 2.02) of 2009-04-09: expected first quarter 2009 results",
                   note=f"'{PRE}': an estimate of the quarter just ended ahead of its earnings release, not a print and not a fiscal-year "
                        "guide; the builder does not read it (the WM rule: a preliminary results 8-K is no print)")],
    fiscal_calendar=dict(rule="the calendar year", quote=quote(F["K06"], "Table 2: Six-Year Summary of Selected Financial Data"),
                         source=S["K06"]),
    price_basis=("Yahoo's WFC series is the common stock of the registrant (CIK 72971): Norwest Corporation until its merger with "
                 "Wells Fargo & Company on 1998-11-02, Wells Fargo & Company (NYSE: WFC) since. Its 1993 and 1997 splits precede the P/E "
                 "window (1998 on); its 2006-08-14 two-for-one split is inside it, so the series is on the post-split basis throughout "
                 "and every close from 2006-08-14 on is the price as traded; per-share facts published before the split are halved "
                 "(and share counts doubled) by the builder's split helper, so each P/E pairs a price and an EPS on the same basis."))
out = A.out or os.path.join(REPO, "retro", "facts", "WFC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_wfc.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"], {y: r["source"] for y, r in v["raw"].items()})
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"), [r["published"] for r in p.get("restated", [])])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
