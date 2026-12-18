#!/usr/bin/env python3
"""Generate retro/facts/C.json (2008-2009) from Citigroup Inc.'s own filings (edgar.py's converted rows and text documents).

Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is asserted
present in its own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before
2009-12-31 are read. Run (the downloads, CIK 831001, the registrant that was Travelers Group Inc. until the 1998 merger):

    edgar.py index 831001 <dir>
    edgar.py fetch 831001 <dir> --from 1999-01-01 --to 2009-12-31 --forms 10-K 10-K405
    edgar.py fetch 831001 <dir> --from 2006-10-01 --to 2009-12-31 --forms 10-Q
    edgar.py fetch 831001 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K 8-K/A --acc <every 8-K with an item besides 9.01,
                                                                                          5.02, 5.03 and the Rule 135c notices>

    python3 -I retro/generators/c/gen_c.py --filings <dir> [--out retro/facts/C.json] [--checklist <dir>/checklist_c.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_c.json

The FY1998-FY2002 10-Ks are text documents: their tables are read line by line (label, dot leaders, then the numbers in the
printed order); the later ones are HTML, read from html2rows.py's rows ("label | cell | cell"). The earnings releases are
read from their financial data supplements (exhibit 99.2: a statement of income, a balance sheet and the non-performing
assets page, each by quarter). Later ranges extend this script with a sibling (gen_c_1013.py appending to the sheet, the SCHW,
TRGP and WFC pattern): every helper here is importable once the module-level run is guarded by the --filings argument.
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/c -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/C.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_c.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 831001
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("C")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc_like(acc, prefix, suffix=".rows.txt"):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = sorted(x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(suffix))
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


def doc(acc, name):
    for sub in ("tenk", "tenq", "eightk"):
        p = os.path.join(SP, sub, acc, name)
        if os.path.exists(p):
            return p
    raise AssertionError((acc, name))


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


NUMRX = re.compile(r"^-?[\d,]*\.?\d+$")


def parse_vals(rest):
    """The numbers of a table line after its label, in the printed order: text (dot leaders, '$', '(1,234)') or rows
    ('| cell | cell', parentheses split over two cells, footnote marks after a closing parenthesis); stops at the first token
    that is not a number once a number has been read ('%', 'NM', a footnote)."""
    s = re.sub(r"^\s*(\(\d\)\s*)+", "", rest)                     # footnote marks right after the label
    s = re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", s)                  # '(70 | )%' -> '(70)%'
    s = re.sub(r"\)\s*(\(\d\))+", ")", s)                          # ')(1)(3)' -> ')'
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{2,}", " ", s)
    s = re.sub(r"\(\s*([\d,]*\.?\d+)\s*\)", r"-\1", s)
    out = []
    for t in s.split():
        t = t.strip()
        if t in ("—", "–", "--", "-"):
            out.append(0.0)
        elif NUMRX.match(t):
            out.append(float(t.replace(",", "")))
        elif out:
            break
    return out


def labelled(path, rx, start=0, stop=None, n=None, join=3, k=None):
    """The first line in [start, stop) whose text matches regex `rx` (case-insensitive, at the line start) and has at least `n`
    numbers after the label (joining up to `join` continuation lines for a label printed over several lines); returns
    (the line(s) as printed, the first k or n numbers). Every line used goes in the checklist."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    r = re.compile(rx, re.I)
    for i in range(start, stop):
        m = r.match(L[i])
        used = [L[i]]
        if not m and i + 1 < len(L) and not parse_vals(L[i]):        # a label printed over two lines
            m = r.match(L[i] + " " + L[i + 1])
            used = [L[i], L[i + 1]]
            if m and m.end() <= len(L[i]):
                m = None
        if not m:
            continue
        txt = (" ".join(used))[m.end():]
        i = i + len(used) - 1
        v = parse_vals(txt)
        j = i
        while len(v) < (n or 1) and j + 1 < len(L) and j - i < join:
            j += 1
            used.append(L[j])
            txt = txt + " " + L[j]
            v = parse_vals(re.sub(r"^[^\d$(\-—]*", "", txt) if not v else txt)
        if len(v) >= (n or 1):
            for u in used:
                CHECK.setdefault(path, []).append(u)
            return " ".join(used), v[: (k or n)] if (k or n) else v
    raise AssertionError((path, rx, start, stop))


def first(path, pattern, start=0, last=False):
    rx = re.compile(pattern, re.I)
    hits = [i for i, x in enumerate(lines(path)) if i >= start and rx.search(x)]
    assert hits, (path, pattern)
    return hits[-1] if last else hits[0]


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
NSRC = [0]


def source(acc, title, path, supports):
    NSRC[0] += 1
    i = NSRC[0]
    p, filed = published(acc)
    fn = os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm") if "__" in os.path.basename(path) else os.path.basename(path)
    SRC[f"C{i}"] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    return f"C{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
mm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"        # millions, a negative in parentheses as the filings print it
ep = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
pct = lambda a, b: (b / a - 1) * 100

# ── filings ─────────────────────────────────────────────────────────────────────
K = {"K98": "0001047469-99-008860", "K99": "0001005477-00-002089", "K00": "0000912057-01-007605", "K01": "0000912057-02-009629",
     "K02": "0001047469-03-007460", "K03": "0001047469-04-006087", "K04": "0001047469-05-004988", "K05": "0001047469-06-002377",
     "K06": "0001193125-07-038505", "K07": "0001193125-08-036445", "K08": "0001193125-09-041237"}
KDOC = {"K98": "10-K405__1", "K99": "10-K405__1", "K00": "10-K405__a2040499z10-k405.txt", "K01": "10-K405__a2072503z10-k405.txt",
        "K02": "10-K__a2104619z10-k.txt", "K03": "10-K__a2129612z10-k.rows.txt", "K04": "10-K__a2152655z10-k.rows.txt",
        "K05": "10-K__a2167745z10-k.rows.txt", "K06": "10-K__d10k.rows.txt", "K07": "10-K__d10k.rows.txt", "K08": "10-K__d10k.rows.txt"}
KFN = {"K98": "0001047469-99-008860.txt", "K99": "0001005477-00-002089.txt", "K00": "a2040499z10-k405.txt",
       "K01": "a2072503z10-k405.txt", "K02": "a2104619z10-k.txt", "K03": "a2129612z10-k.htm", "K04": "a2152655z10-k.htm",
       "K05": "a2167745z10-k.htm", "K06": "d10k.htm", "K07": "d10k.htm", "K08": "d10k.htm"}
F = {k: doc(K[k], KDOC[k]) for k in K}
FY = {k: 1900 + int(k[1:]) if int(k[1:]) > 50 else 2000 + int(k[1:]) for k in K}
# the 8-Ks that revise a 10-K's financial statements for later discontinued operations (each a vintage of its own, the MSFT recast
# rule: they change revenue, pre-tax income and EPS from continuing operations, figures the models read)
R = {"K07R1": ("0001104659-08-053117", 2007, "CitiCapital"), "K07R2": ("0001104659-09-003902", 2007, "German Retail Banking"),
     "K08R": ("0001104659-09-058749", 2008, "Nikko Cordial Securities")}
FR = {k: doc_like(a, "EX-99.02__") for k, (a, y, b) in R.items()}
REL = {"Q2 2007": "0001047469-07-005741", "Q3 2007": "0001104659-07-074791", "Q4 2007": "0001104659-08-002661",
       "Q1 2008": "0001104659-08-025166", "Q2 2008": "0001104659-08-046284", "Q3 2008": "0001104659-08-064321",
       "Q4 2008": "0001104659-09-002657", "Q1 2009": "0001104659-09-024705", "Q2 2009": "0001104659-09-043573",
       "Q3 2009": "0001104659-09-058990"}
FSUP = {q: doc_like(a, "EX-99.2__") for q, a in REL.items()}
FPR = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
DIV08, DIV0810, EXCH, GW8K, TARP2 = ("0001104659-08-002663", "0001144204-08-058675", "0000950103-09-000421", "0001144204-09-011311",
                                     "0000950123-08-016585")
F10K = {k: F[k] for k in ("K06", "K07", "K08")}

S = {}
for k in ("K98", "K99"):
    S[k] = source(K[k], f"Citigroup Inc. FY{FY[k]} 10-K405", F[k],
                  f"the {FY[k] - 2}-{FY[k]} consolidated statement of income: revenues net of interest expense and income before income "
                  f"taxes for the {FY[k] - 1} pre-tax margin change" + ("; the 1997 diluted shares (EPS note)" if k == "K99" else ""))
S["K00"] = source(K["K00"], "Citigroup Inc. FY2000 10-K405", F["K00"],
                  "the five-year summary (1996-2000), the five-year loans and cash-basis loans: the 1996-1997 revenue, credit cost, expense "
                  "and cash-basis loan changes; the 1998 diluted shares (EPS note)")
S["K01"] = source(K["K01"], "Citigroup Inc. FY2001 10-K405", F["K01"],
                  "the five-year summary (1997-2001), the five-year loans and cash-basis loans: the 1997-1998 changes, the 1997 EPS and "
                  "revenue; the 1999 diluted shares (EPS note)")
S["K02"] = source(K["K02"], "Citigroup Inc. FY2002 10-K", F["K02"],
                  "the five-year summary (1998-2002, Travelers Property Casualty in discontinued operations), the five-year loans and "
                  "cash-basis loans: the 1998-1999 changes, the 1998 EPS and revenue; the 2000 diluted shares (EPS note)")
for k in ("K03", "K04", "K05"):
    y = FY[k]
    S[k] = source(K[k], f"Citigroup Inc. FY{y} 10-K", F[k],
                  f"the five-year summary ({y - 4}-{y}), the five-year loans and cash-basis loans: the {y - 4}-{y - 3} changes, the "
                  f"{y - 4} EPS and revenue; the {y - 2} diluted shares (EPS note)")
S["K06"] = source(K["K06"], "Citigroup Inc. FY2006 10-K (and annual report)", F["K06"],
                  "the five-year summary (2002-2006), the five-year loans and cash-basis loans, the 2004-2006 statement of income and EPS "
                  "note: the FY06 history vintage; the 2002-2006 rule-T changes it reports; the business, risk factor and listing "
                  "sentences; the quarterly dividend of $0.54")
for q in ("Q2 2007", "Q3 2007"):
    S[q] = source(REL[q], f"Citigroup {q} earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)", FSUP[q],
                  f"{q}: the statement of income, the balance sheet loans, the cash-basis loans and the Tier 1 ratio by quarter")
S["Q4 2007"] = source(REL["Q4 2007"], "Citigroup Q4 2007 earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)",
                      FSUP["Q4 2007"], "Q4 2007 by quarter and FY2007 actuals; the sub-prime write-downs")
S["DIV08"] = source(DIV08, "Citigroup Inc. 8-K (Items 3.02 and 8.01) of 2008-01-15: capital actions and the quarterly dividend",
                    doc_like(DIV08, "EX-99.1__"), "the quarterly dividend on common stock lowered to $0.32")
S["K07"] = source(K["K07"], "Citigroup Inc. FY2007 10-K (and annual report)", F["K07"],
                  "the five-year summary (2003-2007), the 2005-2007 statement of income and EPS note: the FY07 history vintage")
for q in ("Q1 2008", "Q2 2008"):
    S[q] = source(REL[q], f"Citigroup {q} earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)", FSUP[q],
                  f"{q}: the statement of income, the balance sheet loans, the cash-basis loans and the Tier 1 ratio by quarter")
S["K07R1"] = source(R["K07R1"][0], "Citigroup Inc. 8-K (Item 8.01) of 2008-08-14: the FY2007 10-K's financial statements with CitiCapital "
                    "in discontinued operations", FR["K07R1"], "the 2005-2007 statement of income as revised: the FY07 vintage as revised")
S["Q3 2008"] = source(REL["Q3 2008"], "Citigroup Q3 2008 earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)",
                      FSUP["Q3 2008"], "Q3 2008 by quarter")
S["DIV0810"] = source(DIV0810, "Citigroup Inc. 8-K (Item 8.01) of 2008-10-20: quarterly dividend declared", doc_like(DIV0810, "8-K__"),
                      "a quarterly dividend of $0.16 a share declared")
S["Q4 2008"] = source(REL["Q4 2008"], "Citigroup Q4 2008 earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)",
                      FSUP["Q4 2008"], "Q4 2008 by quarter and FY2008 actuals")
S["K07R2"] = source(R["K07R2"][0], "Citigroup Inc. 8-K (Item 8.01) of 2009-01-23: the FY2007 10-K's financial statements with German "
                    "Retail Banking (and CitiCapital) in discontinued operations", FR["K07R2"],
                    "the 2005-2007 statement of income as revised: the FY07 vintage as revised again")
S["EXCH"] = source(EXCH, "Citigroup Inc. 8-K (Item 8.01) of 2009-02-27: the exchange offer and the dividend suspension",
                   doc_like(EXCH, "EX-99.1__"), "the common stock dividend suspended")
S["GW8K"] = source(GW8K, "Citigroup Inc. 8-K (Item 2.02) of 2009-02-27: the fourth quarter goodwill impairment", doc_like(GW8K, "EX-99.1__"),
                   "FY2008 loss per share from continuing operations of $(6.42) after the goodwill impairment")
S["K08"] = source(K["K08"], "Citigroup Inc. FY2008 10-K (and annual report)", F["K08"],
                  "the five-year summary (2004-2008), the 2006-2008 statement of income and EPS note and the selected quarterly financial "
                  "data: the FY08 history vintage; Q4 2008 as filed")
for q in ("Q1 2009", "Q2 2009"):
    S[q] = source(REL[q], f"Citigroup {q} earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)", FSUP[q],
                  f"{q}: the statement of income, the balance sheet loans, the non-accrual loans and the Tier 1 ratio by quarter")
S["K08R"] = source(R["K08R"][0], "Citigroup Inc. 8-K (Item 8.01) of 2009-10-13: the FY2008 10-K's financial statements with Nikko Cordial "
                   "Securities in discontinued operations", FR["K08R"], "the 2006-2008 statement of income as revised: the FY08 vintage as revised")
S["Q3 2009"] = source(REL["Q3 2009"], "Citigroup Q3 2009 earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)",
                      FSUP["Q3 2009"], "Q3 2009 by quarter")
PUBK = {k: SRC[S[k]]["published"] for k in list(K) + list(R)}

# ── annual tables ──────────────────────────────────────────────────────────────────────────────
YEARRX = re.compile(r"\b(19|20)\d\d\b")


def years_of(line):
    return [int(m.group(0)) for m in YEARRX.finditer(line)]


def summary(k):
    """A 10-K's five-year summary of selected financial data: measure -> (row, {year: value})."""
    f = F[k]
    L = lines(f)
    i0 = [i for i, x in enumerate(L) if re.search(r"FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA", x, re.I)
          and any(len(years_of(L[j])) >= 5 for j in range(i + 1, min(i + 8, len(L))))][0]
    ih = [j for j in range(i0 + 1, i0 + 8) if len(years_of(L[j])) >= 5][0]
    ys = years_of(L[ih])[:5]
    assert ys == list(range(FY[k], FY[k] - 5, -1)), (k, ys)
    i1 = i0 + 60
    spec = {"rev": r"(total )?revenues, net of interest expense",
            "opex": r"operating expenses",
            "prov": r"(benefits, claims,? and credit losses|provisions for benefits, claims, and credit losses|"
                    r"provisions for credit losses and for benefits and claims)"}
    out = {m: labelled(f, rx, ih, i1, 5) for m, rx in spec.items()}
    if FY[k] >= 2002:
        out["pretax"] = labelled(f, r"income (\(loss\) )?from continuing operations before (income )?taxes", ih, i1, 5)
        out["tax"] = labelled(f, r"(income taxes|provision \(benefits?\) for income taxes)", ih, i1, 5)
    idl = [j for j in range(ih, i1) if re.match(r"diluted( earnings per share)?:?", L[j], re.I)][0]
    eps_rx = (r"income (\(loss\) )?from continuing operations" if FY[k] != 2001 else
              r"income before cumulative effect of")
    out["eps"] = labelled(f, eps_rx, idl, idl + 6, 5)
    return {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}


def loans_npa(k):
    """A 10-K's five-year loans (total, net of unearned income) and cash-basis loans (corporate, and consumer loans on which accrual
    of interest had been suspended): measure -> (row, {year: value})."""
    f = F[k]
    L = lines(f)
    lr = labelled(f, r"total loans\W+net\W+of\W+unearned income(?!\s*and)", 0, None, 5)
    if FY[k] >= 2008:                  # the FY2008 10-K's five-year table names them non-accrual loans, one row each
        ys = list(range(FY[k], FY[k] - 5, -1))
        corp = labelled(f, r"corporate non-accrual loans \|", 0, None, 5, join=0)
        cons = labelled(f, r"consumer non-accrual loans \|", 0, None, 5, join=0)
        return {"loans": (lr[0], dict(zip(ys, lr[1]))), "corp": (corp[0], dict(zip(ys, corp[1]))),
                "cons": (cons[0], dict(zip(ys, cons[1])))}
    ia = [i for i, x in enumerate(L) if re.match(r"cash-basis, renegotiated,? and past due loans$", x, re.I)][-1]
    ih = [j for j in range(ia + 1, ia + 8) if len(years_of(L[j])) >= 5][0]
    ys = years_of(L[ih])[:5]
    assert ys == list(range(FY[k], FY[k] - 5, -1)), (k, ys)
    corp = labelled(f, r"total\b", ih, ih + 12, 5)
    ic = [j for j in range(ih, ih + 40) if re.match(r"consumer loans on which accrual", L[j], re.I)][0]
    cons = labelled(f, r"total\b", ic, ic + 8, 5)
    return {"loans": (lr[0], dict(zip(ys, lr[1]))), "corp": (corp[0], dict(zip(ys, corp[1]))),
            "cons": (cons[0], dict(zip(ys, cons[1])))}


def statement_text(k):
    """The FY1998 and FY1999 10-Ks' consolidated statement of income (three years): revenues net of interest expense and income
    before income taxes."""
    f = F[k]
    y = FY[k]
    ys = [y, y - 1, y - 2]
    L = lines(f)
    # the consolidated statement: the first revenue line with three numbers followed within 25 lines by income before income taxes
    # with three numbers (the segment tables before it print revenue lines but no pre-tax line)
    rx_pre = re.compile(r"income (from continuing operations )?before income taxes", re.I)
    i = [j for j, x in enumerate(L) if re.match(r"total revenues, net of interest expense", x, re.I) and len(parse_vals(x[39:])) == 3
         and any(rx_pre.match(L[m]) and len(parse_vals(rx_pre.sub("", L[m]))) >= 3 for m in range(j, j + 25))][0]
    rev = labelled(f, r"total revenues, net of interest expense", i, i + 1, 3)
    pre = labelled(f, r"income (from continuing operations )?before income taxes", i, i + 25, 3)
    return {"rev": (rev[0], dict(zip(ys, rev[1]))), "pretax": (pre[0], dict(zip(ys, pre[1])))}


def eps_note_shares(k):
    """The EPS note's adjusted weighted average diluted shares (three years)."""
    f = F[k] if k in K else FR[k]
    y = FY[k] if k in K else R[k][1]
    rx = r".*(applicable to diluted eps|^diluted eps)" if k in K else r"adjusted weighted average common shares outstanding"
    L = lines(f)
    for i, x in enumerate(L):
        if re.match(rx, x, re.I):
            v = parse_vals(re.sub(r"^.*?(diluted eps|outstanding)", "", x, flags=re.I))
            if len(v) >= 3 and all(abs(z - round(z, 1)) < 1e-9 and z > 1000 for z in v[:3]):
                CHECK.setdefault(f, []).append(x)
                return x, dict(zip([y, y - 1, y - 2], v[:3]))
    raise AssertionError((k, "shares"))


def recast(k):
    """An 8-K's revised consolidated statement of income (three years)."""
    f = FR[k]
    y = R[k][1]
    ys = [y, y - 1, y - 2]
    L = lines(f)
    i = [j for j, x in enumerate(L) if x.startswith("Total revenues, net of interest expense |") and len(parse_vals(x[40:])) == 3][0]
    out = {"rev": labelled(f, r"total revenues, net of interest expense", i, i + 1, 3),
           "prov": labelled(f, r"total provisions for credit losses and for benefits and claims", i, i + 8, 3),
           "opex": labelled(f, r"total operating expenses", i, i + 20, 3),
           "pretax": labelled(f, r"income (\(loss\) )?from continuing operations before income taxes", i, i + 22, 3),
           "tax": labelled(f, r"provision \(benefits?\) for income taxes", i, i + 24, 3),
           "nii": labelled(f, r"net interest revenue", i - 12, i, 3),
           "nonint": labelled(f, r"total non-interest revenues", i - 3, i, 3)}
    idl = [j for j in range(i, i + 60) if re.match(r"diluted earnings per share", L[j], re.I)][0]
    out["eps"] = labelled(f, r"income (\(loss\) )?from continuing operations", idl, idl + 3, 3)
    res = {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}
    res["shares"] = eps_note_shares(k)
    return res


def statement_rows(k):
    """The FY2006-FY2008 10-Ks' consolidated statement of income: net interest revenue and total non-interest revenues (the
    revenue components of the segment bridge, display only)."""
    f = F[k]
    y = FY[k]
    L = lines(f)
    h = first(f, r"^CONSOLIDATED STATEMENT OF INCOME \| Citigroup")
    i = [j for j, x in enumerate(L) if j > h and x.startswith("Total revenues, net of interest expense |") and len(parse_vals(x[40:])) == 3][0]
    nii = labelled(f, r"net interest revenue", i - 12, i, 3)
    non = labelled(f, r"total non-interest revenues", i - 3, i, 3)
    ys = [y, y - 1, y - 2]
    return {"nii": (nii[0], dict(zip(ys, nii[1]))), "nonint": (non[0], dict(zip(ys, non[1])))}


ANN = {k: {} for k in list(K) + list(R)}
for k in K:
    if k in ("K98", "K99"):
        ANN[k]["stmt"] = statement_text(k)
    else:
        ANN[k]["summary"] = summary(k)
        ANN[k]["npa"] = loans_npa(k)
    if k not in ("K98",):
        ANN[k]["shares"] = eps_note_shares(k)
    if k in ("K06", "K07", "K08"):
        ANN[k]["comp"] = statement_rows(k)
for k in R:
    ANN[k]["recast"] = recast(k)
ORDER = sorted(ANN, key=lambda k: (PUBK[k], k))


def has(k, measure, years):
    a = ANN[k]
    if measure in ("rev", "opex", "prov", "pretax", "eps", "tax"):
        for t in ("summary", "recast", "stmt"):
            if t in a and measure in a[t] and all(y in a[t][measure][1] for y in years):
                return a[t][measure]
        return None
    if measure in ("loans", "corp", "cons"):
        return a["npa"][measure] if "npa" in a and all(y in a["npa"][measure][1] for y in years) else None
    if measure == "shares":
        if "recast" in a and all(y in a["recast"]["shares"][1] for y in years):
            return a["recast"]["shares"]
        return a["shares"] if "shares" in a and all(y in a["shares"][1] for y in years) else None
    raise AssertionError(measure)


def latest(measure, years, by, also=None):
    """The latest filing published by `by` that reports `measure` for every one of `years` (and `also`, from the same filing)."""
    for k in reversed([k for k in ORDER if PUBK[k] <= by]):
        t = has(k, measure, years)
        if t is not None and all(has(k, m, years) is not None for m in (also or [])):
            return k, t
    raise AssertionError((measure, years, by))


# ── rule T over the decade of the FY2006 10-K (1997-2006), each change from the latest 10-K published by 2008-01-04 that reports
#    both years ─────────────────────────────────────────────────────────────────────────────────
RT_BY = "2008-01-04"
RULE_T_KEYS = {"revenue": (1, False), "credit_cost": (10, True), "expense_gap": (1, True), "npa_gap": (1, True),
               "pretax_margin": (10, False)}
MEAS = {"revenue": "growth of revenues, net of interest expense, %",
        "credit_cost": "change in the provisions for credit losses and for benefits and claims (benefits, claims and credit losses) as a "
                       "share of revenue, bp",
        "expense_gap": "growth of operating expenses less revenue growth, pp",
        "npa_gap": "growth of cash-basis loans (corporate cash-basis loans plus consumer loans on which accrual of interest had been "
                   "suspended) less growth of year-end loans (net of unearned income), pp",
        "pretax_margin": "change in the pre-tax margin (income from continuing operations before taxes over revenues, net of interest "
                         "expense), bp"}
rule_t = {}
for key, (unit, lower) in RULE_T_KEYS.items():
    vals, raw = {}, {}
    for y in range(1997, 2007):
        ys = [y - 1, y]
        if key == "revenue":
            k, t = latest("rev", ys, RT_BY)
            rv = [t[1][z] for z in ys]
            raw[str(y)] = dict(source=S[k], revenue_m=rv, rows=[t[0]])
            vals[str(y)] = round(pct(*rv) + 0.0, 2)
        elif key == "credit_cost":
            k, t = latest("prov", ys, RT_BY, also=["rev"])
            rv, pv = [has(k, "rev", ys)[1][z] for z in ys], [t[1][z] for z in ys]
            raw[str(y)] = dict(source=S[k], provision_m=pv, revenue_m=rv, rows=[has(k, "rev", ys)[0], t[0]])
            vals[str(y)] = round((pv[1] / rv[1] - pv[0] / rv[0]) * 10000 + 0.0, 1)
        elif key == "expense_gap":
            k, t = latest("opex", ys, RT_BY, also=["rev"])
            rv, ex = [has(k, "rev", ys)[1][z] for z in ys], [t[1][z] for z in ys]
            raw[str(y)] = dict(source=S[k], expense_m=ex, revenue_m=rv, rows=[has(k, "rev", ys)[0], t[0]])
            vals[str(y)] = round(pct(*ex) - pct(*rv) + 0.0, 2)
        elif key == "npa_gap":
            k, t = latest("corp", ys, RT_BY)
            npa = ANN[k]["npa"]
            na = [npa["corp"][1][z] + npa["cons"][1][z] for z in ys]
            lo = [npa["loans"][1][z] for z in ys]
            raw[str(y)] = dict(source=S[k], npa_m=na, loans_m=lo, rows=[npa["corp"][0], npa["cons"][0], npa["loans"][0]])
            vals[str(y)] = round(pct(*na) - pct(*lo) + 0.0, 2)
        else:
            k, t = latest("pretax", ys, RT_BY, also=["rev"])
            rv, pre = [has(k, "rev", ys)[1][z] for z in ys], [t[1][z] for z in ys]
            raw[str(y)] = dict(source=S[k], pretax_m=pre, revenue_m=rv, rows=[has(k, "rev", ys)[0], t[0]])
            vals[str(y)] = round((pre[1] / rv[1] - pre[0] / rv[0]) * 10000 + 0.0, 1)
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    th = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))
    rule_t[key] = dict(measure=MEAS[key] + " (each pair of years from the latest 10-K published by 2008-01-04 that reports both)",
                       unit=unit, lower_is_better=lower, values=vals, thresholds=th, raw=raw)

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
DIVERS = {"K06": "Citigroup Inc. (Citigroup and, together with its subsidiaries, the Company) is a diversified global financial services "
                 "holding company whose businesses provide a broad range of financial services to consumer and corporate customers.",
          "K07": "Citigroup Inc. (Citigroup and, together with its subsidiaries, the Company) is a global diversified financial services "
                 "holding company whose businesses provide a broad range of financial services to consumer and corporate customers.",
          "K08": "Citigroup Inc. (Citigroup and, together with its subsidiaries, the Company, Citi or Citigroup) is a global diversified "
                 "financial services holding company whose businesses provide a broad range of financial services to consumer and "
                 "corporate customers."}
ECON = {"K06": "Revenues and credit costs will be affected by global economic conditions, including the level of interest rates, the "
               "credit environment, unemployment rates, and political and regulatory developments around the world.",
        "K07": "As a worldwide business, Citigroup’s financial results are closely tied to the global economic environment.",
        "K08": "Should economic conditions not improve or further deteriorate, the Company could experience continued revenue pressure "
               "across its businesses and increased costs of credit."}
LIST = {k: "is listed on the New York Stock Exchange (NYSE) under the ticker symbol “C" for k in ("K06", "K07", "K08")}
for k in ("K06", "K07", "K08"):
    quote(F[k], DIVERS[k])
    quote(F[k], ECON[k])
    quote(F[k], LIST[k])
    txt = " ".join(lines(F[k]))
    assert not re.search(r"cyclical", txt, re.I), (k, "a 10-K that uses the word cyclical needs its own reading")
DUR = ("DURABLE, risk 2: the 10-K ties revenue and credit costs to the economy and does not call the business cyclical (the word is not in "
       "it), a cycle in the \"why\", not the company's own label (the JPM, WFC, SCHW, LOW and SHW reading); no theme in taxonomy_eras.json "
       "is live for a bank holding company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these "
       "words stay here (the PEP obesity rule)")
NORM = ("diluted EPS from income from continuing operations (before the cumulative effect of accounting changes), each year from the "
        "latest filing that reports it, GAAP: no filing publishes a figure excluding one-offs; the sub-prime write-downs and the "
        "provisions are trading results and credit costs, not listed one-offs (the JPM reading of its markdowns and the CIO losses, "
        "the WFC reading of its provisions), so no year 1997-2007 meets the AAPL FY2002 test (the largest listed item, 2007's "
        "restructuring charge of $1.4 billion before tax, is under the year's $3.6 billion of income)")


def vintage(k):
    """A history vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it."""
    y = FY[k] if k in K else R[k][1]
    by = PUBK[k]
    years = list(range(y - 9, y + 1))
    eps, rev, sh, eps_src, sh_src, eps_pub, sh_pub, rows = {}, {}, {}, {}, {}, {}, {}, []
    for z in years:
        ke, te = latest("eps", [z], by)
        kr, tr = latest("rev", [z], by)
        assert ke == kr, (k, z, ke, kr)
        eps[str(z)] = te[1][z]
        rev[str(z)] = round(tr[1][z] / 1000, 3)
        eps_src[str(z)], eps_pub[str(z)] = S[ke], PUBK[ke]
        ks, ts = latest("shares", [z], by)
        sh[str(z)] = ts[1][z]
        sh_src[str(z)], sh_pub[str(z)] = S[ks], PUBK[ks]
    used = sorted({x for x in list(eps_src.values()) + list(sh_src.values())}, key=lambda s: int(s[1:]))
    a = ANN[k].get("summary") or ANN[k]["recast"]
    rev_y, pre, tax, prov = (a["rev"][1][y], a["pretax"][1][y], a["tax"][1][y], a["prov"][1][y])
    rows = [a[m][0] for m in ("rev", "opex", "prov", "pretax", "tax", "eps")]
    comp = ANN[k].get("comp") or {m: ANN[k]["recast"][m] for m in ("nii", "nonint")}
    rows += [comp["nii"][0], comp["nonint"][0]]
    margin = r2(pre / rev_y * 100)
    groups = [["Net interest revenue", round(comp["nii"][1][y] / 1000, 3), r1(pct(comp["nii"][1][y - 1], comp["nii"][1][y]))],
              ["Non-interest revenues", round(comp["nonint"][1][y] / 1000, 3), r1(pct(comp["nonint"][1][y - 1], comp["nonint"][1][y]))]]
    groups.sort(key=lambda g: -g[1])
    lab = f"FY{y % 100:02d}"
    wk = {"K07R1": "K07", "K07R2": "K07", "K08R": "K08"}.get(k, k)
    why = (f"'{DIVERS[wk]}' (FY{FY[wk]} 10-K, the company) '{ECON[wk]}' (FY{FY[wk]} 10-K, management's discussion and analysis); "
           f"{DUR}")
    excluded = {}
    if eps[str(y)] < 0:                  # a loss year: reported, but out of the EPS history (the F, MU and CRM loss rule)
        excluded[str(y)] = (f"a loss ({ep(eps[str(y)])} diluted from continuing operations, source {eps_src[str(y)]}): no P/E, so "
                            "it is excluded as the latest year, its days out of the P/E window (the NKE FY2018 and XOM FY2020 rules)")
        eps.pop(str(y))
    rev_prev = latest("rev", [y - 1], by)[1][1][y - 1]
    tlabel = "income tax benefit" if tax < 0 else "income taxes"
    return dict(
        published=by, sources=[S[k]] + ([S[wk]] if wk != k else []) + [s for s in used if s not in (S[k], S[wk])], fy_label=lab,
        kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded=excluded, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=eps_src, diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin,
        prev_fy_op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_credit_cost=r2(prov / rev_y * 100),
        prev_fy_sales_growth=r1(pct(rev_prev, rev_y)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab} {tlabel} {mm(abs(tax))} on pre-tax {mm(pre)}",
        dividend_annual=0.0, dividend_note=None,
        business_line="bank holding company: global consumer banking and cards, securities and banking, transaction services, wealth management",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest revenue, non-interest revenues; {lab} growth)",
        company="Citigroup Inc.", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=NORM)


V = [vintage(k) for k in ("K06", "K07", "K07R1", "K07R2", "K08", "K08R")]
for v, k in zip(V, ("K06", "K07", "K07R1", "K07R2", "K08", "K08R")):
    if k in R:
        v["normalization"] += (f"; the 8-K of {SRC[S[k]]['filed'][9:19]} revises the FY{R[k][1]} 10-K's financial statements for "
                               f"{R[k][2]} in discontinued operations (revenue, pre-tax income and EPS from continuing operations change): "
                               f"{R[k][1] - 2}-{R[k][1]} from it, earlier years from the latest filing that reports them")

# ── prints: each financial data supplement's quarterly columns (the quarter, the quarter before, the year-ago quarter) ─────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def qrow(f, rx, n, start=0):
    """The first row matching rx with at least n numbers; its first n numbers (the quarter columns, oldest first)."""
    row, v = labelled(f, rx, start, None, n, join=0)
    return row, v[:n]


def npa_row(f):
    """Corporate plus consumer cash-basis (non-accrual) loans: each row's quarter columns end at its last number before a '%' or
    'NM' cell (the page prints more quarters than the statement of income in some supplements)."""
    out = []
    for rx in (r"(total )?corporate (cash.basis|non-accrual) loans( \(\d\))*( ?\(\d\))* \|",
               r"(total )?consumer (cash.basis|non-accrual basis) loans( \(\d\))*( ?\(\d\))* \|"):
        L = lines(f)
        i = [j for j, x in enumerate(L) if re.match(rx, x, re.I)][0]
        x = L[i]
        cellsx = [c.strip() for c in x.split("|")[1:]]
        vals = []
        for c in cellsx:
            if "%" in c or c in ("NM", ""):
                break
            vals.append(parse_vals(c)[0])
        CHECK.setdefault(f, []).append(x)
        out.append((x, vals))
    return out


prints = []
for q, f in FSUP.items():
    qn, fy = int(q[1]), int(q[3:])
    n = 4 + qn
    L = lines(f)
    i0 = [j for j, x in enumerate(L) if x.startswith("Total revenues, net of interest expense |")][0]
    st = {"rev": qrow(f, r"Total revenues, net of interest expense \|", n, i0),
          "prov": qrow(f, r"Total provisions for credit losses and for benefits and claims \|", n, i0),
          "opex": qrow(f, r"Total operating expenses \|", n, i0),
          "pretax": qrow(f, r"Income (\(Loss\) )?(from Continuing Operations )?before Income( Income)? Taxes", n, i0)}
    idl = [j for j, x in enumerate(L) if x.startswith("Diluted Earnings Per Share")][0]
    st["eps"] = (labelled(f, r"(Diluted Earnings Per Share: \||Income (\(Loss\) )?from Continuing Operations \|)", idl, idl + 2, n, join=0)[0],
                 labelled(f, r"(Diluted Earnings Per Share: \||Income (\(Loss\) )?from Continuing Operations \|)", idl, idl + 2, n, join=0)[1][:n])
    # the diluted share count: one row, a 'Diluted' row under 'Adjusted weighted average common shares applicable to:' (Q1 2008) or
    # 'Average Diluted' under 'Shares (in millions):' (from Q2 2008)
    st["shares"] = qrow(f, r"(Adjusted weighted average common shares applicable to Diluted EPS|Diluted \||Average Diluted \|)", n, idl)
    st["loans"] = qrow(f, r"Loans, net of unearned income \|", n)
    tr = [x for x in L if x.startswith("Tier 1 Capital Ratio |")][0]
    tier = [float(c) for c in re.findall(r"(\d+\.\d+)", tr)][:n]
    CHECK.setdefault(f, []).append(tr)
    (rc, vc), (rn, vn_) = npa_row(f)
    npa = [a + b for a, b in zip(vc, vn_)]
    assert len(vc) == len(vn_) and len(npa) >= 5, (q, vc, vn_)
    v = {m: x[1] for m, x in st.items()}
    for m in v:
        assert len(v[m]) == n, (q, m, v[m])
    cur, ago, prv = n - 1, qn - 1, n - 2
    raw = dict(revenue_m=v["rev"][cur], revenue_prior_m=v["rev"][ago], revenue_prev_q_m=v["rev"][prv],
               provision_m=v["prov"][cur], provision_prior_m=v["prov"][ago], expense_m=v["opex"][cur], expense_prior_m=v["opex"][ago],
               pretax_m=v["pretax"][cur], pretax_prior_m=v["pretax"][ago], npa_m=npa[-1], npa_prior_m=npa[-5],
               loans_m=v["loans"][cur], loans_prior_m=v["loans"][ago])
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    d = dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
             credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
             expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
             expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
             npa_pct=r1(pct(raw["npa_prior_m"], raw["npa_m"])), loans_pct=r1(pct(raw["loans_prior_m"], raw["loans_m"])),
             npa_gap_pp=r1(pct(raw["npa_prior_m"], raw["npa_m"]) - pct(raw["loans_prior_m"], raw["loans_m"])))
    p = dict(quarter=q, fy=fy, q=qn, published=SRC[S[q]]["published"], source=S[q], raw=raw, **d, eps_q=v["eps"][cur],
             eps_q_prior=v["eps"][ago], diluted_shares_m=v["shares"][cur], tier1=tier[cur], npa_b=round(npa[-1] / 1000, 3),
             sales_b=round(raw["revenue_m"] / 1000, 3),
             rows=dict(revenue=st["rev"][0], provision=st["prov"][0], expense=st["opex"][0], pretax=st["pretax"][0], eps=st["eps"][0],
                       shares=st["shares"][0], loans=st["loans"][0], npa_corporate=rc, npa_consumer=rn, tier1=tr))
    if qn == 4:
        fyv = {}
        for m, rx in (("rev", r"Total revenues, net of interest expense \|"),
                      ("prov", r"Total provisions for credit losses and for benefits and claims \|"),
                      ("pretax", r"Income (\(Loss\) )?(from Continuing Operations )?before Income( Income)? Taxes"),
                      ("tax", r"Provision \(benefits?\) for income taxes \|")):
            row = [x for x in L[i0:] if re.match(rx, x)][0]
            cl = [c.strip() for c in re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", row).split("|")[1:]]
            fyv[m] = (row, parse_vals(cl[n + 1])[0], parse_vals(cl[n + 2])[0])
            CHECK.setdefault(f, []).append(row)
        cl = [c.strip() for c in re.sub(r"\)\s*(\(\d\))+", ")", re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", st["eps"][0])).split("|")[1:]]
        fyv["eps"] = (st["eps"][0], parse_vals(cl[n + 1])[0], parse_vals(cl[n + 2])[0])
        sr = st["shares"][0]
        cl = [c.strip() for c in sr.split("|")[1:]]
        fyv["shares"] = (sr, parse_vals(cl[-2])[0], parse_vals(cl[-1])[0])
        p["_fy"] = fyv
    prints.append(p)

# the 10-Qs' statements of income match their releases on every signal row (Q1-Q3): checked on the revenue, provision, expense and
# pre-tax rows where the 10-Q prints the release's columns
NOTES = {
    "Q3 2007": ("the quarter's revenues include write-downs on sub-prime related exposures and leveraged loan commitments, as published",
                ["CITI REPORTS NET INCOME OF $2.4 BILLION, EARNINGS PER SHARE OF $0.47"]),
    "Q4 2007": ("revenues include the write-downs on sub-prime related direct exposures and the provisions the increase in U.S. "
                "consumer credit costs; the release gives no figure excluding them, so EPS stays GAAP and the write-downs are revenue "
                "the signals score (the JPM reading of trading markdowns)",
                ["Results include $18.1 billion in pre-tax write-downs and credit costs on sub-prime related direct exposures in fixed "
                 "income markets, and a $4.1 billion increase in credit costs in U.S. consumer primarily related to higher current and "
                 "estimated losses on consumer loans."]),
    "Q4 2008": ("the release says the company is continuing to review its goodwill for impairment; FY2008 is a loss",
                ["In light of recent market and economic events and today’s restructuring announcement, Citi is continuing to review "
                 "goodwill to determine whether an impairment results"]),
    "Q2 2009": ("the quarter's revenues include the gain on the sale of Smith Barney into the Morgan Stanley Smith Barney joint venture, "
                "as published", ["$6.7 BILLION AFTER-TAX GAIN ON SALE OF SMITH BARNEY"]),
    "Q3 2009": ("the quarter's EPS is after the exchange offers' conversion of preferred stock into common stock (the diluted share "
                "count rises accordingly), as published", ["During the third quarter, Citigroup completed its previously announced "
                                                          "exchange offers"]),
}
for p in prints:
    q, f = p["quarter"], FSUP[p["quarter"]]
    qn, fy = p["q"], p["fy"]
    raw = p["raw"]
    rel_date = dt.date.fromisoformat(p["published"])
    p["release"] = f"{rel_date:%b} {rel_date.day}"
    filed = SRC[S[q]]["filed"]
    p["release_time"] = ("before the open on " if "before the open" in filed else "during the session on ") + f"{p['release']}: 8-K {filed}"
    p["period_end"] = f"{fy}-{PE[qn]}"
    p["sales_note"] = (f"revenues, net of interest expense ${raw['revenue_m']:,.0f}M vs ${raw['revenue_prior_m']:,.0f}M a year earlier, "
                       f"${raw['revenue_prev_q_m']:,.0f}M the quarter before")
    p["credit_note"] = (f"provisions for credit losses and for benefits and claims ${raw['provision_m']:,.0f}M vs "
                        f"${raw['provision_prior_m']:,.0f}M; cash-basis (non-accrual) loans ${raw['npa_m']:,.0f}M vs ${raw['npa_prior_m']:,.0f}M "
                        f"a year earlier; loans ${raw['loans_m']:,.0f}M vs ${raw['loans_prior_m']:,.0f}M")
    e = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    p["eps_note"] = f"diluted EPS from continuing operations {e(p['eps_q'])} vs {e(p['eps_q_prior'])}, GAAP"
    p["shares_note"] = (f"diluted shares {p['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p['tier1']:.2f}%; operating expenses "
                        f"${raw['expense_m']:,.0f}M vs ${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(FPR[q], x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        a = p.pop("_fy")
        lab = f"FY{fy % 100:02d}"
        rv, pre, tax, prov, eps, sh = a["rev"][2], a["pretax"][2], a["tax"][2], a["prov"][2], a["eps"][2], a["shares"][2]
        m = r2(pre / rv * 100)
        fa = dict(fy=fy, fy_label=lab, eps_normalized=eps, revenue_usd_b=round(rv / 1000, 3), diluted_shares_m=sh,
                  normalization_note=f"{lab} {ep(eps)}, diluted EPS from continuing operations, GAAP ({q} release)",
                  op_margin=m, op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  pretax_margin=m, pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  credit_cost=r2(prov / rv * 100), sales_growth=r1(pct(a["rev"][1], rv)),
                  tax_rate=round(tax / pre, 4),
                  tax_note=f"{lab} {'income tax benefit' if tax < 0 else 'income taxes'} {mm(abs(tax))} on pre-tax {mm(pre)}",
                  rows=[a[k][0] for k in ("rev", "prov", "pretax", "tax", "eps", "shares")])
        if eps < 0:
            fa["eps_normalized"] = None
            fa["excluded_note"] = (f"a loss ({ep(eps)} diluted from continuing operations, the {q} release): no P/E, so it is excluded as the "
                                   "latest year, its days out of the P/E window (the NKE FY2018 and XOM FY2020 rules)")
            fa["normalization_note"] = f"{lab} excluded: {fa['excluded_note']}"
        p["fy_actual"] = fa

# the Q4 2008 print is restated by the FY2008 10-K's selected quarterly financial data (2009-03-02), which first prints the quarter with
# the goodwill and intangible impairments the 8-K of 2009-02-27 announced (that 8-K states the year's figures and approximate charges,
# no quarter line, so the quarter changes from the 10-K's date); loans and non-accrual loans are not in the 10-K's quarterly table and
# stay as released ('restated', the JPM encoding: a quarter from the latest filing that reports it)
F8 = F["K08"]
iq = first(F8, r"^34\. SELECTED QUARTERLY FINANCIAL DATA")
qrows = {m: labelled(F8, rx, iq, iq + 40, 8, join=0) for m, rx in (
    ("rev", r"Revenues, net of interest expense \|"), ("opex", r"Operating expenses \|"),
    ("prov", r"Provisions for credit losses and for benefits and claims \|"),
    ("pretax", r"Income \(loss\) from continuing operations before (income )?taxes"))}
idq = [j for j in range(iq, iq + 30) if lines(F8)[j] == "Diluted"][0]
qrows["eps"] = labelled(F8, r"Income from continuing operations \|", idq, idq + 2, 8, join=0)
p08 = [p for p in prints if p["quarter"] == "Q4 2008"][0]
qv = {m: x[1] for m, x in qrows.items()}           # Fourth, Third, Second, First of 2008, then of 2007
raw10 = dict(p08["raw"], revenue_m=qv["rev"][0], revenue_prior_m=qv["rev"][4], revenue_prev_q_m=qv["rev"][1],
             provision_m=qv["prov"][0], provision_prior_m=qv["prov"][4], expense_m=qv["opex"][0], expense_prior_m=qv["opex"][4],
             pretax_m=qv["pretax"][0], pretax_prior_m=qv["pretax"][4])
cc, cc0 = raw10["provision_m"] / raw10["revenue_m"] * 100, raw10["provision_prior_m"] / raw10["revenue_prior_m"] * 100
pm, pm0 = raw10["pretax_m"] / raw10["revenue_m"] * 100, raw10["pretax_prior_m"] / raw10["revenue_prior_m"] * 100
der10 = dict(sales_pct=r1(pct(raw10["revenue_prior_m"], raw10["revenue_m"])), seq_pct=r1(pct(raw10["revenue_prev_q_m"], raw10["revenue_m"])),
             credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
             expense_pct=r1(pct(raw10["expense_prior_m"], raw10["expense_m"])),
             expense_gap_pp=r1(pct(raw10["expense_prior_m"], raw10["expense_m"]) - pct(raw10["revenue_prior_m"], raw10["revenue_m"])),
             npa_pct=p08["npa_pct"], loans_pct=p08["loans_pct"], npa_gap_pp=p08["npa_gap_pp"])
GWQ = quote(doc_like(GW8K, "EX-99.1__"), "Giving effect to these charges, Net Income (Loss) from Continuing Operations for 2008 was $(32.1) billion "
                                     "and Net Income (Loss) was $(27.7) billion, resulting in Diluted Earnings per Share of $(6.42) and $(5.59) "
                                     "respectively.")
rs = dict(published=SRC[S["K08"]]["published"], source=S["K08"], raw=raw10, **der10, sales_b=round(raw10["revenue_m"] / 1000, 3),
          eps_q=qv["eps"][0], eps_q_prior=qv["eps"][4],
          eps_note=f"diluted EPS from continuing operations {ep(qv['eps'][0])} vs {ep(qv['eps'][4])}, GAAP (the FY2008 10-K's quarter)",
          rows=[x[0] for x in qrows.values()],
          sales_note=(f"revenues, net of interest expense ${raw10['revenue_m']:,.0f}M vs ${raw10['revenue_prior_m']:,.0f}M a year earlier, "
                      f"${raw10['revenue_prev_q_m']:,.0f}M the quarter before (the FY2008 10-K's selected quarterly financial data, with the "
                      "goodwill impairment of the 8-K of 2009-02-27)"),
          credit_note=(f"provisions for credit losses and for benefits and claims ${raw10['provision_m']:,.0f}M vs "
                       f"${raw10['provision_prior_m']:,.0f}M; cash-basis (non-accrual) loans ${raw10['npa_m']:,.0f}M vs "
                       f"${raw10['npa_prior_m']:,.0f}M a year earlier; loans ${raw10['loans_m']:,.0f}M vs ${raw10['loans_prior_m']:,.0f}M (as released)"),
          shares_note=(f"diluted shares {p08['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p08['tier1']:.2f}%; operating expenses "
                       f"${raw10['expense_m']:,.0f}M vs ${raw10['expense_prior_m']:,.0f}M (the FY2008 10-K's quarter)"))
# the 8-K of 2009-02-27 (Item 2.02, during the session) restates the year's loss from its own date (the year stays excluded; its note
# quotes the 8-K): a restatement with the release's quarter lines unchanged, then the 10-K's quarter lines with the same year (the first
# draft appended the 8-K's words to the release's own note, a later filing's words on earlier dates; retro_tool run refused the six
# dates from 2009-01-16 to 2009-02-20 before any outcome)
fa8 = copy.deepcopy(p08["fy_actual"])
fa8.pop("rows", None)
fa8["excluded_note"] += f"; the 8-K of 2009-02-27 (Item 2.02): '{GWQ}'"
fa8["normalization_note"] = f"FY08 excluded: {fa8['excluded_note']}"
der8 = {k: p08[k] for k in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp", "expense_pct",
                            "expense_gap_pp", "npa_pct", "loans_pct", "npa_gap_pp")}
rs0 = dict(published=SRC[S["GW8K"]]["published"], source=S["GW8K"], raw=dict(p08["raw"]), **der8, fy_actual=fa8, rows=[GWQ])
rs["fy_actual"] = fa8
p08["restated"] = [rs0, rs]

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
D0 = quote(F["K06"], "The Board of Directors increased the quarterly common dividend by 11% during 2006 and by an additional 10% in January "
                     "2007, bringing the current quarterly payout to $0.54 per share.")
D1 = quote(doc_like(DIV08, "EX-99.1__"), "The Board has declared a quarterly dividend on the company’s common stock of $.32 per share, "
                                       "payable on February 22, 2008, to stockholders of record on February 4, 2008")
D2 = quote(doc_like(DIV0810, "8-K__"), "On October 20, 2008, Citigroup Inc. (the “Company”) announced that its Board of Directors had declared a "
                                       "quarterly dividend on the Company’s common stock of $0.16 per share, payable on November 26, 2008 to "
                                       "stockholders of record on November 3, 2008.")
D3 = quote(doc_like(EXCH, "EX-99.1__"), "As a result, the common stock dividend also will be suspended")
dividends = [dict(published=SRC[S["K06"]]["published"], quarterly=0.54, source=S["K06"], note=f"$0.54 a quarter: '{D0}' (FY2006 10-K)"),
             dict(published=SRC[S["DIV08"]]["published"], quarterly=0.32, source=S["DIV08"],
                  note=f"$0.32 a quarter: '{D1}' (8-K of 2008-01-15, exhibit 99.1)"),
             dict(published=SRC[S["DIV0810"]]["published"], quarterly=0.16, source=S["DIV0810"],
                  note=f"$0.16 a quarter: '{D2}' (8-K of 2008-10-20)"),
             dict(published=SRC[S["EXCH"]]["published"], quarterly=0.0, source=S["EXCH"],
                  note=f"suspended: 'In connection with the transactions, Citi will suspend dividends on its preferred shares. {D3}.' (8-K of 2009-02-27)")]
quote(doc_like(EXCH, "EX-99.1__"), "In connection with the transactions, Citi will suspend dividends on its preferred shares")
# the $0.01 declared on 2009-01-20 is first stated in the FY2008 10-K, after the suspension of 2009-02-27; it is not encoded (the latest
# act is the suspension), and the 8-K of 2008-11-26's cap ("not to pay a quarterly common stock dividend exceeding $0.01") is an
# agreement, not a declaration (both quoted for the record)
D01 = quote(F["K08"], "On January 20, 2009, Citigroup declared a $0.01 quarterly dividend on the Company’s common stock.")
DCAP = quote(doc_like(TARP2, "8-K__"), "Citi has agreed not to pay a quarterly common stock dividend exceeding $0.01 (one cent) per share for "
                                           "three years effective on the next quarterly common stock dividend payment")

# ── splits: Yahoo's 1999 and 2000 splits are inside the P/E window; the series is on the post-2000 basis (times the 2011 reverse
#    split's factor, which the builder applies), so a per-share fact published before a split is restated by the shared helper ──
SPLIT00 = quote(F["K00"], "Shares have been adjusted to give effect to the four-for-three stock split in Citigroup's common stock in")
SPLIT99 = quote(F["K99"], "three-for-two stock split")
splits = [dict(effective="1999-06-01", ratio=1.5, source=S["K99"], published=SRC[S["K99"]]["published"],
               note=f"the three-for-two split of 1999 ('{SPLIT99}', FY1999 10-K); Yahoo's split date 1999-06-01; no fact read was "
                    "published before it"),
          dict(effective="2000-08-28", ratio=4 / 3, source=S["K00"], published=SRC[S["K00"]]["published"],
               note=f"the four-for-three split of 2000 ('{SPLIT00} August 2000', FY2000 10-K); Yahoo's split date 2000-08-28; the FY1999 "
                    "10-K's 1997 diluted share count, published before it, is multiplied by 4/3")]

facts = dict(
    _doc=("Point-in-time fact sheet for C (Citigroup Inc.) retrospectives (retro/build_c.py), generated by retro/generators/c/gen_c.py "
          "from Citigroup's own filings: every raw figure is read from the row it appears in (kept in 'rows'), checked against its "
          "filing, and every growth rate, margin, gap and rule-T value is computed from those figures. Every value carries a source "
          "with its publication date (EDGAR acceptance time, ET; a filing accepted after the 16:00 ET close is dated the next trading "
          "day). Per-share figures are as published; the builder restates those published before a split ('splits', the shared "
          "on_basis helper) and puts Yahoo's series back on the share basis of AS_OF (the 2011 reverse split undone). Decisions: "
          "retro/README.md, 'C'."),
    ticker="C", sources=SRC, history_vintages=V, prints=prints, guides=[], dividends=dividends, events=[], company_names=[],
    splits=splits, listings=[], distributions=[], rule_t=rule_t,
    no_dividend_fact=dict(note=f"'{D01}' (FY2008 10-K, first stated after the suspension of 2009-02-27; not encoded) and '{DCAP}' (8-K of "
                               "2008-11-26: an agreement, not a declaration)", sources=[S["K08"]]),
    fiscal_calendar=dict(rule="the calendar year", quote=quote(F["K06"], "FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA | Citigroup Inc. and Subsidiaries"),
                         source=S["K06"]),
    price_basis=("Yahoo's C series is the common stock of the registrant (CIK 831001): Travelers Group Inc. until its merger with Citicorp "
                 "on 1998-10-08, Citigroup Inc. (NYSE: C) since. Its 1999-06-01 three-for-two and 2000-08-28 four-for-three splits are "
                 "inside the P/E window and its 2011-05-09 one-for-ten reverse split follows every date of the range: the builder "
                 "multiplies the split-adjusted series by the splits after AS_OF (x0.1), so every close from 2000-08-28 to AS_OF is the "
                 "price as traded, and restates the per-share facts published before a split, so each P/E pairs a price and an EPS on the "
                 "same basis. The 2002-08-20 distribution of Travelers Property Casualty has no factor in Yahoo's series: the days before "
                 "it are priced as traded, with the business in, against EPS from continuing operations as each later 10-K restates it "
                 "without it (the SO Mirant and OKE ONE Gas reading)."))
out = A.out or os.path.join(REPO, "retro", "facts", "C.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_c.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"], {y: r["source"] for y, r in v["raw"].items()})
for v in V:
    print("vintage", v["published"], v["fy_label"], v["eps_normalized"], v["eps_excluded"].keys(), v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), [r["published"] for r in p.get("restated", [])])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
