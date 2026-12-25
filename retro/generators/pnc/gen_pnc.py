#!/usr/bin/env python3
"""Generate retro/facts/PNC.json (2008-2009) from The PNC Financial Services Group's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is
asserted present in its own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted
on or before 2009-12-31 are read. Run (the downloads, CIK 713676):

    edgar.py index 713676 <dir>
    edgar.py fetch 713676 <dir> --from 1999-01-01 --to 2009-12-31 --forms 10-K 10-K405
    edgar.py fetch 713676 <dir> --from 2006-10-01 --to 2009-12-31 --forms 10-Q 10-Q/A
    edgar.py fetch 713676 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K 8-K/A

    python3 -I retro/generators/pnc/gen_pnc.py --filings <dir> [--out retro/facts/PNC.json] [--checklist <dir>/checklist_pnc.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pnc.json

The annual reports of FY1999-FY2002 are text documents: their tables are read line by line (label, then the numbers in the printed
order); the later ones are HTML, read from html2rows.py's rows ("label | cell | cell"). Each quarter has two 8-Ks of the same day: the
news release, before the open (EPS, the company's adjusted figures, Tier 1 ratio, dividends), and the financial supplement, during
market hours or after the close (the income statement, balance sheet and nonperforming assets over five quarters).
Later ranges extend this script or a sibling (gen_pnc_1013.py) appending to the sheet, the SCHW, WFC and USB pattern.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/pnc -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PNC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pnc.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 713676
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PNC")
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


def trow(path, label, start=0, stop=None, k=5):
    """The first text-format table line in [start, stop) made of `label` (a regex), dot leaders or spaces and exactly k numbers;
    returns (the line as printed, the numbers)."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    for i in range(start, stop):
        m = re.fullmatch(label + r"(?:\s*\.{2,})?\s*((?:\$?\s*\(?[\d,]*\.?\d+\)?%?\s*)+)", L[i])
        if m:
            v = [num(t) for t in m.group(1).replace("$", " ").split()]
            if len(v) == k:
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v
    raise AssertionError((path, label, start, stop))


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
    SRC[f"PNC{i}"] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    return f"PNC{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
# ── filings ─────────────────────────────────────────────────────────────────────
K = {"K99": "0000950128-00-000575", "K00": "0000950128-01-000481", "K01": "0000950128-02-000329", "K02": "0000950128-03-000346",
     "K03": "0001193125-04-040348", "K04": "0001193125-05-052209", "K05": "0001193125-06-054637", "K06": "0001193125-07-043840",
     "K07": "0001193125-08-043429", "K08": "0001193125-09-042518"}
KF = {"K99": "EX-13__12", "K00": "EX-13__j8606301ex13.txt", "K01": "EX-13__j9348001ex13.txt", "K02": "EX-13__j9925001exv13.txt"}
KF.update({k: "10-K__d10k.rows.txt" for k in K if k not in KF})
F = {k: doc(K[k], KF[k]) for k in K}
FY = {k: (1900 if k == "K99" else 2000) + int(k[1:]) for k in K}
URLN = {k: (f"{K[k]}.txt" if k == "K99" else KF[k].split("__", 1)[1].replace(".rows.txt", ".htm")) for k in K}
REL = {"Q4 2006": ("0001193125-07-010476", "0001193125-07-010652"), "Q1 2007": ("0001193125-07-083421", "0001193125-07-083651"),
       "Q2 2007": ("0001193125-07-157710", "0001193125-07-157948"), "Q3 2007": ("0001193125-07-220784", "0001193125-07-221030"),
       "Q4 2007": ("0001193125-08-007715", "0001193125-08-007827"), "Q1 2008": ("0001193125-08-083194", "0001193125-08-083405"),
       "Q2 2008": ("0001193125-08-152391", "0001193125-08-152539"), "Q3 2008": ("0001193125-08-211335", "0001193125-08-211391"),
       "Q4 2008": ("0001193125-09-017001", "0001193125-09-017184"), "Q1 2009": ("0001193125-09-085152", "0001193125-09-085854"),
       "Q2 2009": ("0001193125-09-153596", "0001193125-09-154090"), "Q3 2009": ("0001193125-09-211523", "0001193125-09-211665")}
TENQ = {"Q1 2007": "0001193125-07-108115", "Q2 2007": "0001193125-07-175385", "Q3 2007": "0001193125-07-239957",
        "Q1 2008": "0001193125-08-110916", "Q2 2008": "0001193125-08-171626", "Q3 2008": "0001193125-08-227816",
        "Q1 2009": "0001193125-09-107165", "Q2 2009": "0001193125-09-170563", "Q3 2009": "0001193125-09-227195"}
G07, G08, DIV8K = "0001193125-07-263456", "0001193125-08-192987", "0001193125-09-043396"
FNEWS = {q: doc_like(a[0], "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a[1], "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FG07, FG08, FDIV = doc_like(G07, "8-K__"), doc_like(G08, "8-K__"), doc_like(DIV8K, "EX-99.2__")
HTM = lambda f: os.path.basename(f).split("__", 1)[1].replace(".rows.txt", ".htm")

NM = "The PNC Financial Services Group, Inc."
S = {}
_n = 0


def add(key, acc, title, fn, supports):
    global _n
    _n += 1
    S[key] = source(_n, acc, title, fn, supports)


add("K99", K["K99"], f"{NM} FY1999 10-K (annual report, exhibit 13)", URLN["K99"], "the 1997 diluted shares (earnings per share note)")
add("K00", K["K00"], f"{NM} FY2000 10-K (annual report, exhibit 13)", URLN["K00"],
    "the selected financial data and nonperforming assets (1996-2000): the 1996-1997 changes for rule T; the 1998 diluted shares; the "
    "company's core earnings per share for 1999 on continuing operations")
for k in ("K01", "K02", "K03", "K04", "K05"):
    y = FY[k]
    add(k, K[k], f"{NM} FY{y} 10-K" + (" (annual report, exhibit 13)" if k in ("K01", "K02") else ""), URLN[k],
        f"the selected financial data and nonperforming assets ({y - 4}-{y}): the {y - 4}-{y - 3} changes for rule T, the {y - 4} EPS and "
        f"revenue; the {y - 2} diluted shares")
add("Q4 2006", REL["Q4 2006"][0], f"{NM} Q4 2006 news release (8-K exhibit 99.1)", HTM(FNEWS["Q4 2006"]),
    "Q4 2006 and full-year 2006 earnings; the company's adjusted 2006 diluted EPS of $5.06")
add("Q4 2006s", REL["Q4 2006"][1], f"{NM} Q4 2006 financial supplement (8-K exhibit 99.1)", HTM(FSUP["Q4 2006"]),
    "Q4 2006 income statement, loans and nonperforming assets")
add("K06", K["K06"], f"{NM} FY2006 10-K", URLN["K06"],
    "the selected financial data and nonperforming assets (2002-2006): the FY06 history vintage; the 2002-2006 rule-T changes; Items 1, 1A and 5")


def add_quarter(q):
    add(q, REL[q][0], f"{NM} {q} news release (8-K exhibit 99.1)", HTM(FNEWS[q]),
        f"{q} diluted EPS, Tier 1 ratio, the company's comments" + (f"; the company's adjusted EPS for {q[3:]} and the year before" if q[:2] == "Q4" else ""))
    add(q + "s", REL[q][1], f"{NM} {q} financial supplement (8-K exhibit 99.1)", HTM(FSUP[q]),
        f"{q} income statement, loans and nonperforming assets, five quarters" + ("; full-year actuals" if q[:2] == "Q4" else ""))


add_quarter("Q1 2007")
add("10Q Q1 2007", TENQ["Q1 2007"], f"{NM} 10-Q for the quarter ended March 31, 2007", HTM(FTENQ["Q1 2007"]), "the quarterly dividend raised to $.63")
add_quarter("Q2 2007")
add_quarter("Q3 2007")
add("G07", G07, f"{NM} 8-K (Item 7.01) of December 12, 2007: revised fourth quarter expectation", HTM(FG07),
    "a range for the fourth quarter's diluted EPS, reported and adjusted (shown, no input)")
add_quarter("Q4 2007")
add("K07", K["K07"], f"{NM} FY2007 10-K", URLN["K07"],
    "the selected financial data and nonperforming assets (2003-2007): the FY07 history vintage; business, competition and risk factors; outlook words for 2008")
add_quarter("Q1 2008")
add("10Q Q1 2008", TENQ["Q1 2008"], f"{NM} 10-Q for the quarter ended March 31, 2008", HTM(FTENQ["Q1 2008"]), "outlook words for 2008 revenue")
add_quarter("Q2 2008")
add("10Q Q2 2008", TENQ["Q2 2008"], f"{NM} 10-Q for the quarter ended June 30, 2008", HTM(FTENQ["Q2 2008"]), "outlook words for 2008 revenue")
add("G08", G08, f"{NM} 8-K (Item 7.01) of September 9, 2008: third quarter information", HTM(FG08), "a lower bound for 2008 revenue growth (shown, no input)")
add_quarter("Q3 2008")
add("10Q Q3 2008", TENQ["Q3 2008"], f"{NM} 10-Q for the quarter ended September 30, 2008", HTM(FTENQ["Q3 2008"]), "a lower bound for 2008 revenue growth")
add_quarter("Q4 2008")
add("K08", K["K08"], f"{NM} FY2008 10-K", URLN["K08"],
    "the selected financial data and nonperforming assets (2004-2008): the FY08 history vintage; business, competition and risk factors; outlook words for 2009")
add("DIV09", DIV8K, f"{NM} 8-K (Items 2.02, 8.01) of March 3, 2009: reduction of the quarterly dividend", HTM(FDIV),
    "the quarterly common stock dividend reduced from $.66 to $.10")
add_quarter("Q1 2009")
add_quarter("Q2 2009")
add_quarter("Q3 2009")
add("10Q Q3 2009", TENQ["Q3 2009"], f"{NM} 10-Q for the quarter ended September 30, 2009", HTM(FTENQ["Q3 2009"]),
    "outlook words for the fourth quarter of 2009")

# ── annual tables: the selected data (five years), the diluted shares of the EPS note (three years), nonperforming assets (five years) ──


def annual(k):
    """A filing's annual tables on the reported (not taxable-equivalent) basis: measure -> (rows, {year: value})."""
    f, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    L = lines(f)
    out = {}
    if k in ("K99", "K00", "K01", "K02"):
        lab = r"Diluted weighted-average common shares outstanding \(in thousands\)"
        i0 = first(f, lab)
        r, v = trow(f, "(?i:" + lab + ")", i0, i0 + 1, 3)
        out["shares"] = ([r], {z: round(x / 1000, 3) for z, x in zip(ys, v)})
        if k == "K99":                     # only its 1997 share count is used
            return out
        a = [i for i, x in enumerate(L) if x == "SUMMARY OF OPERATIONS"][0]
        z = first(f, r"^BALANCE SHEET HIGHLIGHTS", a) + 40
        prow = [x for x in L[a:a + 20] if x.startswith("Provision for credit losses")][0]
        spec = {"nii": "Net interest income", "nonint1": r"Noninterest income before net securities gains", "gains": "Net securities gains",
                "expense": "Noninterest expense", "loans": "Loans, net of unearned income", "tax": "Income taxes",
                "pretax": {"K00": "income taxes", "K01": "Income from continuing operations before income taxes", "K02": "interest and income taxes"}[k]}
        for m, lab in spec.items():
            r, v = trow(f, lab, a, z, 5)
            out[m] = ([r], dict(zip(ys, v)))
        if k == "K00":                     # the 1996 column of the provision row is blank: no provision (the pre-tax check below proves it)
            r, v = trow(f, "Provision for credit losses", a, z, 4)
            v = v + [0.0]
        else:
            r, v = trow(f, "Provision for credit losses", a, z, 5)
        assert r == prow
        out["provision"] = ([r], dict(zip(ys, v)))
        out["nonint"] = (out["nonint1"][0] + out["gains"][0], {z_: out["nonint1"][1][z_] + out["gains"][1][z_] for z_ in ys})
        e = first(f, r"^Diluted earnings", a)
        r, v = trow(f, "Continuing operations", e, e + 4, 5)
        out["eps"] = ([r], dict(zip(ys, v)))
        r, v = trow(f, r"Total nonperforming assets \([ab]\)", 0, None, 5)
        out["npa"] = ([r], dict(zip(ys, v)))
        return out
    a = [i for i, x in enumerate(L) if x == "SUMMARY OF OPERATIONS"][0]
    z = first(f, r"^BALANCE SHEET HIGHLIGHTS", a) if k != "K08" else first(f, r"^SELECTED RATIOS", a)
    spec = {"nii": r"Net interest income \|", "provision": r"Provision for credit losses( \(c\))? \|", "nonint": r"Noninterest income \|",
            "expense": r"Noninterest expense \|", "tax": r"Income taxes \|",
            "pretax": r"Income (from continuing operations )?before minority (and noncontrolling )?interests( in income of consolidated entities)? and income taxes \|"}
    for m, lab in spec.items():
        r, v = rrow(f, lab, a, z, 5, ncells=5, regex=True)
        out[m] = ([r], dict(zip(ys, v)))
    r, v = rrow(f, r"Loans(, net of unearned income)?( \([a-z]\))* \|", z if k != "K08" else a, z + 20 if k != "K08" else a + 75, 5, ncells=5, regex=True)
    out["loans"] = ([r], dict(zip(ys, v)))
    if k == "K08":
        r, v = rrow(f, "Diluted earnings |", a, z, 5)
    else:
        e = first(f, r"^Diluted earnings \(loss\)$|^Diluted earnings$", a)
        r, v = rrow(f, r"(Continuing operations|Before cumulative effect of accounting change) \|", e, e + 2, 5, regex=True)
    out["eps"] = ([r], dict(zip(ys, v)))
    r, v = rrow(f, "Diluted weighted-average common shares outstanding (in thousands) |", ncells=3)
    out["shares"] = ([r], {z_: round(x / 1000, 3) for z_, x in zip(ys, v)})
    r, v = rrow(f, r"Total nonperforming assets( \([a-z]\))+ \|", ncells=5, regex=True)
    out["npa"] = ([r], dict(zip(ys, v)))
    return out


ANN = {k: annual(k) for k in K}
PUB = {k: SRC[S[k]]["published"] for k in K}
ORDER = sorted(K, key=lambda k: PUB[k])
for k in K:                                 # each filing's own arithmetic (rounding to $ millions)
    for y in ANN[k].get("nii", ({}, {}))[1]:
        a = {m: ANN[k][m][1][y] for m in ("nii", "nonint", "provision", "expense", "pretax")}
        assert abs(a["nii"] + a["nonint"] - a["provision"] - a["expense"] - a["pretax"]) <= 2, (k, y, a)


def latest(years, by, m="nii"):
    """The latest 10-K published by `by` that reports measure m for every one of `years`."""
    for k in reversed([k for k in ORDER if PUB[k] <= by]):
        if m in ANN[k] and all(y in ANN[k][m][1] for y in years):
            return k
    raise AssertionError((years, by, m))


# ── rule T over the decade of the FY2006 10-K (1997-2006), each change from the latest filing published by 2008-01-04 that reports
#    both years ─────────────────────────────────────────────────────────────────────────────────
RT_BY = "2008-01-04"
RULE_T_KEYS = {"revenue": (1, False), "credit_cost": (10, True), "expense_gap": (1, True), "npa_gap": (1, True),
               "pretax_margin": (10, False)}
MEAS = {"revenue": "revenue growth, % (net interest income plus noninterest income, the selected financial data)",
        "credit_cost": "change in the provision for credit losses as a share of revenue, bp",
        "expense_gap": "growth of noninterest expense less revenue growth, pp",
        "npa_gap": "growth of nonperforming assets less growth of year-end loans, pp",
        "pretax_margin": "change in the pre-tax margin (income from continuing operations before income taxes over revenue), bp"}
rule_t = {}
for key, (unit, lower) in RULE_T_KEYS.items():
    vals, raw = {}, {}
    for y in range(1997, 2007):
        k = latest([y - 1, y], RT_BY)
        two = lambda m: [ANN[k][m][1][z] for z in (y - 1, y)]
        rev = [r1(a + b) for a, b in zip(two("nii"), two("nonint"))]
        base = ANN[k]["nii"][0] + ANN[k]["nonint"][0]
        if key == "revenue":
            raw[str(y)] = dict(source=S[k], revenue_m=rev, rows=base)
            v = round(pct(*rev) + 0.0, 2)
        elif key == "credit_cost":
            p_ = two("provision")
            raw[str(y)] = dict(source=S[k], provision_m=p_, revenue_m=rev, rows=base + ANN[k]["provision"][0])
            v = round((p_[1] / rev[1] - p_[0] / rev[0]) * 10000 + 0.0, 1)
        elif key == "expense_gap":
            e_ = two("expense")
            raw[str(y)] = dict(source=S[k], expense_m=e_, revenue_m=rev, rows=base + ANN[k]["expense"][0])
            v = round(pct(*e_) - pct(*rev) + 0.0, 2)
        elif key == "npa_gap":
            n_, l_ = two("npa"), two("loans")
            raw[str(y)] = dict(source=S[k], npa_m=n_, loans_m=l_, rows=ANN[k]["npa"][0] + ANN[k]["loans"][0])
            v = round(pct(*n_) - pct(*l_) + 0.0, 2)
        else:
            o_ = two("pretax")
            raw[str(y)] = dict(source=S[k], pretax_m=o_, revenue_m=rev, rows=base + ANN[k]["pretax"][0])
            v = round((o_[1] / rev[1] - o_[0] / rev[0]) * 10000 + 0.0, 1)
        vals[str(y)] = v
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    th = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))
    rule_t[key] = dict(measure=MEAS[key] + " (each pair of years from the latest annual filing published by 2008-01-04 that reports both)",
                       unit=unit, lower_is_better=lower, values=vals, thresholds=th, raw=raw)

# ── EPS: diluted EPS from continuing operations before changes in accounting; the company's figure excluding named one-off items where a
#    filing prints one on that basis (the ACN rule): 1999 (FY2000 10-K, "core"), 2006, 2007 and 2008 (the Q4 releases, "adjusted"). 2001
#    meets the AAPL FY2002 test and has no company figure excluding only its one-off items, so it is excluded ──
C99 = quote(F["K00"], "Core earnings, which exclude one-time gains and the cost of certain strategic initiatives, were $1.137 billion or $3.72 per diluted share")
C01 = quote(F["K01"], "These charges, totaling $1.2 billion pretax, reduced 2001 net income by $768 million or $2.65 per diluted share.")
C01B = quote(F["K02"], "Excluding the effects of the strategic repositioning charges and goodwill amortization expense, net income for 2001 would have been "
                       "$1.238 billion, or $4.23 per diluted share.")
r06, v06 = rrow(FNEWS["Q4 2006"], "Net income, as adjusted |", ncells=4)
assert v06 == [380, 1.28, 1507, 5.06]
i07 = first(FNEWS["Q4 2007"], r"^YEAR ENDED \| December 31, 2007 \| December 31, 2006$")
r07, v07 = rrow(FNEWS["Q4 2007"], "Net income, as adjusted |", i07, i07 + 14)
assert v07 == [1702, 5.05, 1514, 5.08]
i08 = first(FNEWS["Q4 2008"], r"^YEAR ENDED \| December 31, 2008 \| December 31, 2007$")
r08, v08 = rrow(FNEWS["Q4 2008"], "Net income, as adjusted |", i08, i08 + 10)
assert v08 == [1304, 3.68, 1566, 4.65]
WHAT = {"core": "excluding one-time gains and the cost of certain strategic initiatives",
        "a06": "excluding the gain on the BlackRock/MLIM transaction, its integration costs and the losses on repositioning the securities and mortgage loan portfolios",
        "a07": "excluding the BlackRock LTIP effect, the Visa indemnification and integration costs",
        "a06b": "excluding the BlackRock/MLIM gain, integration costs, the two repositioning losses and the BlackRock LTIP effect",
        "a08": "excluding integration costs and the conforming provision for credit losses for National City",
        "a07b": "excluding integration costs"}
# year -> [(source key, published, the company's figure, GAAP on the same basis, what it leaves out, row)], in order of publication
COMPANY = {1999: [("K00", 3.72, 3.94, "core", C99)], 2006: [("Q4 2006", 5.06, 8.73, "a06", r06), ("Q4 2007", 5.08, 8.73, "a06b", r07)],
           2007: [("Q4 2007", 5.05, 4.35, "a07", r07), ("Q4 2008", 4.65, 4.35, "a07b", r08)], 2008: [("Q4 2008", 3.68, 2.46, "a08", r08)]}
EXCL01 = ("a distorted year: the charges for strategic initiatives took $768M after tax ($2.65 a share), more than the year's $377M of income from "
          "continuing operations (GAAP $1.26), and no filing prints a figure without them alone (the FY2002 10-K's $4.23 also leaves out goodwill "
          "amortization)")
assert 768 > 377 and ANN["K01"]["eps"][1][2001] == 1.26 < (1.26 + 2.65) / 2


def company_eps(z, by):
    """The company's figure for a year, from the latest filing public on `by` that prints one: (source key, figure, GAAP, what) or None."""
    c = [x for x in COMPANY.get(z, []) if SRC[S[x[0]]]["published"] <= by]
    return c[-1] if c else None


# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = "We operate in a highly competitive environment"
LISTED = "Our common stock is listed on the New York Stock Exchange and is traded under the symbol “PNC.”"
ECON = {"K06": "A sustained weakness or weakening in business and economic conditions generally or specifically in the principal markets in which we "
               "do business could adversely affect our business and operating results.",
        "K08": "Our businesses and financial results are affected by business and economic conditions, both generally and specifically in the "
               "principal markets in which we operate."}
ECON["K07"] = ECON["K06"]
BUS = {"K06": "We are one of the largest diversified financial services companies in the United States based on assets, with businesses engaged in "
              "retail banking, corporate and institutional banking, asset management and global fund processing services.",
       "K08": "We are one of the largest diversified financial services companies in the United States and are headquartered in Pittsburgh, Pennsylvania."}
BUS["K07"] = BUS["K06"]
for k in ("K06", "K07", "K08"):
    for x in (COMP, ECON[k], LISTED, BUS[k]):
        quote(F[k], x)
    assert not re.search(r"cyclical", " ".join(lines(F[k])), re.I), k
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and names competition, a cycle and a competitive field, and does not call its own "
       "business cyclical: the word is not in it (the JPM, WFC, USB and SCHW reading); no theme in taxonomy_eras.json is live for a bank holding "
       "company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP obesity rule)")


def norm_text(k):
    y0, by = FY[k] - 9, PUB[k]
    t = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
         "reports it; ")
    c = [(z, company_eps(z, by)) for z in range(y0, FY[k] + 1)]
    t += "; ".join(f"{z} at the company's ${x[1]:.2f} {WHAT[x[3]]} (GAAP ${x[2]:.2f})" for z, x in c if x)
    t += (f"; 2001 excluded: {EXCL01}; the other years GAAP; the provision for credit losses is a bank's recurring cost, not a one-off item, "
          "unless the company's own figure leaves it out")
    return t


def vintage(k):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it."""
    y, by = FY[k], PUB[k]
    years = list(range(y - 9, y + 1))
    eps, rev, sh, src, pub, ssrc, spub, exc, esrc, epub, crow = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, []
    for z in years:
        ks = latest([z], by)
        a = ANN[ks]
        e, gaap = a["eps"][1][z], a["eps"][1][z]
        esrc[str(z)], epub[str(z)] = S[ks], PUB[ks]
        c = company_eps(z, by)
        if c:
            assert c[2] == gaap, (k, z, "the GAAP figure moved after the company's figure was printed")
            e = c[1]
            esrc[str(z)], epub[str(z)] = S[c[0]], SRC[S[c[0]]]["published"]
            exc[str(z)] = f"${e:.2f} {WHAT[c[3]]} (GAAP ${gaap:.2f})"
            crow.append(c[4])
        if z != 2001:
            eps[str(z)] = e
        rev[str(z)] = round((a["nii"][1][z] + a["nonint"][1][z]) / 1000, 4)
        src[str(z)], pub[str(z)] = S[ks], PUB[ks]
        kh = latest([z], by, "shares")
        sh[str(z)], ssrc[str(z)], spub[str(z)] = ANN[kh]["shares"][1][z], S[kh], PUB[kh]
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income before minority interests and income taxes ${g['pretax'][y]:,.0f}M / revenue ${revy:,.0f}M, as reported"
    if k == "K06":
        mnote += " (the BlackRock/MLIM gain included)"
    used = sorted(set(src.values()) | set(ssrc.values()) | set(esrc.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS[k]}' '{COMP}'; '{ECON[k]}' (FY{y} 10-K, business description and risk factors); " + DUR),
        eps_normalized=eps, eps_sources=esrc, eps_published=epub, eps_excluded={"2001": EXCL01}, eps_first_excluded={}, eps_company=exc,
        revenue_usd_b=rev, revenue_sources=src, diluted_shares_m=sh, shares_sources=ssrc, shares_published=spub,
        margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote,
        prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_credit_cost=r2(g["provision"][y] / revy * 100),
        prev_fy_sales_growth=r1(pct(rev0, revy)), tax_rate=round(g["tax"][y] / g["pretax"][y], 4),
        tax_note=f"{lab} income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line="diversified financial services: retail, corporate and institutional banking, asset management, global fund processing",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company=NM, exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[x for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "shares", "loans", "npa") for x in a[m][0]] + crow,
        normalization=norm_text(k))


V = [vintage("K06"), vintage("K07"), vintage("K08")]

# ── prints: each quarter's financial supplement (income statement, balance sheet and nonperforming assets over five quarters), with the
#    news release's EPS, adjusted EPS and Tier 1 ratio ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"nii": r"Net interest income \|", "provision": r"Provision for credit losses \|", "nonint": r"Total noninterest income \|",
        "expense": r"Total noninterest expense \|", "tax": r"Income taxes( \(benefit\))? \|",
        "pretax": r"Income( \(loss\))? before (minority interests? and )?income taxes( and noncontrolling interests)? \|"}


def statement(q):
    """The supplement's income statement: measure -> (row, the quarter and the four before it, the year to date and the year before's)."""
    f = FSUP[q]
    L = lines(f)
    qn, fy = int(q[1]), int(q[3:])
    t0 = first(f, r"^Consolidated Income Statement (Quarterly Trend )?\(Unaudited\)$" if q != "Q4 2006" else r"^Consolidated Income Statement Quarterly Trend \(Unaudited\)$")
    end = first(f, r"^Consolidated Balance Sheet \(Unaudited\)$", t0)
    out = {}
    spec = dict(STMT, eps=r"Diluted \|", shares=r"Diluted \|")
    for m, lab in spec.items():
        idx = [i for i in range(t0, end) if re.match(lab, L[i])]
        i = idx[1] if m == "shares" else idx[0]
        r, v = L[i], cells(L[i])
        assert None not in v, (q, m, r)
        CHECK.setdefault(f, []).append(r)
        if len(v) == 7:                      # the year to date comes first to the end of 2008 and last from the Q2 2009 supplement
            v, ytd = (v[2:], v[:2]) if fy < 2009 else (v[:5], v[5:])
            if m not in ("eps", "shares"):
                assert abs(sum(v[:qn]) - ytd[0]) <= 2, (q, m, v, ytd)
        else:
            ytd = None
        assert len(v) == 5, (q, m, r)
        out[m] = (r, v, ytd)
    if q == "Q4 2006":                       # the year is in a statement of its own (2006, 2005, 2004)
        a = first(f, r"^Consolidated Income Statement \(Unaudited\)$")
        for m, lab in spec.items():
            idx = [i for i in range(a, t0) if re.match(lab, L[i])]
            i = idx[1] if m == "shares" else idx[0]
            CHECK[f].append(L[i])
            out[m] = out[m][:2] + (cells(L[i])[:2],)
    return out


def der(r):
    cc, cc0 = r["provision_m"] / r["revenue_m"] * 100, r["provision_prior_m"] / r["revenue_prior_m"] * 100
    pm, pm0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    g = lambda m: pct(r[f"{m}_prior_m"], r[f"{m}_m"])
    return dict(sales_pct=r1(g("revenue")), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])), credit_cost=r2(cc),
                credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                expense_pct=r1(g("expense")), expense_gap_pp=r1(g("expense") - g("revenue")), npa_pct=r1(g("npa")), loans_pct=r1(g("loans")),
                npa_gap_pp=r1(g("npa") - g("loans")))


# the company's own figure for the quarter excluding named items, where the quarter's release prints one (display only: the quarter's EPS feeds
# no rule); and the release's sentences
ADJ = {"Q4 2006": 1.30, "Q1 2007": 1.38, "Q2 2007": 1.25, "Q3 2007": 1.37, "Q4 2007": 1.07, "Q2 2008": 1.37, "Q4 2008": 0.32}
NOTES = {
    "Q3 2007": ("the year-ago quarter's revenue held the $2,078M gain on the BlackRock/MLIM transaction and BlackRock's own revenue, consolidated until "
                "September 29, 2006; growth, credit cost, expenses and margin are measured on the reported figures", []),
    "Q4 2007": ("quarter figures as reported",
                ["Adjusted net income for 2007 increased 12 percent over 2006 and was positively impacted by higher revenue from the Mercantile "
                 "Bankshares Corporation acquisition"]),
    "Q1 2008": ("items given in words, never an EPS without them, so the quarter's EPS is GAAP only",
                ["First quarter 2008 noninterest income included several gains that were mostly offset by loss items"]),
    "Q2 2008": ("", ["Apart from these items, net income for the second quarter was $477 million, or $1.37 per diluted share."]),
    "Q3 2008": ("", ["Nonetheless, PNC was not immune to the effects of market dislocation on certain fair value assets."]),
    "Q4 2008": ("National City, acquired December 31, 2008, is in year-end loans and nonperforming assets and in the provision (the conforming "
                "provision), not in revenue or the rest of the quarter's income statement; provision and margin as reported", []),
    "Q1 2009": ("National City is in every line of the quarter and in none of the year-ago quarter's; the year-ago quarter as this supplement prints it", []),
    "Q2 2009": ("National City is in no line of the year-ago quarter; items given per share, never an EPS without them",
                ["Net income reflected a special FDIC assessment of $.19 per diluted common share and integration costs of $.20 per diluted common share."]),
    "Q3 2009": ("National City is in no line of the year-ago quarter", []),
}


def notes(p):
    """The display sentences of a print from its raw figures."""
    w = p["raw"]
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    return dict(
        sales_note=(f"revenue (net interest income plus noninterest income) ${w['revenue_m']:,.0f}M vs ${w['revenue_prior_m']:,.0f}M a year "
                    f"earlier, ${w['revenue_prev_q_m']:,.0f}M the quarter before"),
        credit_note=(f"provision for credit losses ${w['provision_m']:,.0f}M vs ${w['provision_prior_m']:,.0f}M; nonperforming assets "
                     f"${w['npa_m']:,.0f}M vs ${w['npa_prior_m']:,.0f}M a year earlier; loans ${w['loans_m']:,.0f}M vs ${w['loans_prior_m']:,.0f}M"),
        eps_note=(f"diluted EPS {usd(p['eps_q'])} vs {usd(p['eps_q_prior'])}, GAAP"
                  + (f" (the company's figure excluding named items: {usd(p['eps_q_company'])})" if p.get("eps_q_company") is not None else "")),
        shares_note=(f"diluted shares {p['diluted_shares_m']:,.0f}M; Tier 1 risk-based capital ratio {p['tier1']:.1f}%; noninterest expense "
                     f"${w['expense_m']:,.0f}M vs ${w['expense_prior_m']:,.0f}M"))


prints = []
SEAMS = []
for q, f in FSUP.items():
    qn, fy = int(q[1]), int(q[3:])
    st = statement(q)
    v = {m: st[m][1] for m in st}
    L, N = lines(f), FNEWS[q]
    rev = [v["nii"][j] + v["nonint"][j] for j in range(5)]
    b0 = first(f, r"^Consolidated Balance Sheet \(Unaudited\)$")
    rl, vl = rrow(f, r"Loans(, net of unearned income[^|]*)?( \([a-z]\))* \|", b0, b0 + 40, regex=True, ncells=5)
    n0 = first(f, r"^Details of Nonperforming Assets \(Unaudited\)$")
    ni = [i for i in range(n0, n0 + 45) if re.match(r"Total nonperforming assets( \([a-z]\))* \|", L[i]) and L[i].count("|") == 5]
    assert len(ni) == 1, (q, ni)
    rn, vn = L[ni[0]], cells(L[ni[0]])
    CHECK[f].append(rn)
    ti = [x for x in lines(N) if re.match(r"Tier 1 risk-based( \([a-z]\))* \|", x)]
    assert len(ti) == 1, (q, ti)
    CHECK.setdefault(N, []).append(ti[0])
    ne = [x for x in lines(N) if re.match(r"Diluted earnings( \(loss\))? per common share \|", x)][0]
    CHECK[N].append(ne)
    assert cells(ne)[0] == v["eps"][0], (q, ne)
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], provision_m=v["provision"][0],
               provision_prior_m=v["provision"][4], expense_m=v["expense"][0], expense_prior_m=v["expense"][4], pretax_m=v["pretax"][0],
               pretax_prior_m=v["pretax"][4], npa_m=vn[0], npa_prior_m=vn[4], loans_m=vl[0], loans_prior_m=vl[4])
    for j in (0, 4):
        assert abs(rev[j] - v["provision"][j] - v["expense"][j] - v["pretax"][j]) <= 1, (q, j)
    if q in FTENQ:                          # the 10-Q's own income statement, loans and nonperforming assets match the supplement
        T = lines(FTENQ[q])
        ncol = 2 if qn == 1 else 4
        e = [i for i, x in enumerate(T) if re.match(STMT["pretax"], x) and x.count("|") == ncol][0]
        for m, lab in STMT.items():
            hit = [cells(x)[:2] for x in T[e - 40:e + 8] if re.match(lab, x) and x.count("|") == ncol]
            if [v[m][0], v[m][4]] not in hit:
                SEAMS.append((q, m, [v[m][0], v[m][4]], hit))
        for lab, x in ((r"Total nonperforming assets", vn[0]), (r"Loans", vl[0])):
            if not any(re.match(lab, y_) and "|" in y_ and cells(y_)[0] == x for y_ in T) and f"Total nonperforming assets at {Q_END[qn]}" not in " ".join(
                    y_ for y_ in T if f"to ${x:,.0f} million, from the balance" in y_):       # (2008: the 10-Q's total is in a sentence)
                SEAMS.append((q, lab, x))
    p = dict(quarter=q, fy=fy, q=qn, published=SRC[S[q]]["published"], source=S[q], extra_sources=[S[q + "s"]], raw=raw, **der(raw), eps_q=v["eps"][0],
             eps_q_prior=v["eps"][4], diluted_shares_m=v["shares"][0], tier1=cells(ti[0])[0], npa_b=round(vn[0] / 1000, 3), sales_b=round(rev[0] / 1000, 3),
             rows=dict({m: st[m][0] for m in st}, loans=rl, npa=rn, tier1=ti[0], eps_release=ne))
    # the supplements of Q1 and Q2 2009 were accepted after the close, so they are public the next trading day: the weekly date after the release.
    # The builder refuses a date before every source of the print is public
    assert SRC[S[q + "s"]]["published"] == (next_tday(p["published"]) if q in ("Q1 2009", "Q2 2009") else p["published"]), q
    if q in ADJ:
        if q == "Q2 2008":
            pass                            # quoted in NOTES
        elif q == "Q4 2008":
            r_, v_ = rrow(N, "Net income, as adjusted |", 0, i08, ncells=4)
            assert v_[1] == ADJ[q]
        else:
            assert ADJ[q] in cells(ne)[1:], (q, ne)
        p["eps_q_company"] = ADJ[q]
    rel = dt.date.fromisoformat(p["published"])
    p.update(release=f"{rel:%b} {rel.day}", period_end=f"{fy}-{PE[qn]}")
    assert "before the open" in SRC[S[q]]["filed"], q
    p["release_time"] = f"before the open on {p['release']}: news release 8-K {SRC[S[q]]['filed']}; financial supplement 8-K {SRC[S[q + 's']]['filed']}"
    p.update(notes(p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(N, x)
    p["note"] = "; ".join(x for x in (note, " ".join(f"'{x}'" for x in qs)) if x)
    if qn == 4:
        lab = f"FY{fy % 100:02d}"
        y2 = {m: st[m][2] for m in st}
        revy, revy0 = y2["nii"][0] + y2["nonint"][0], y2["nii"][1] + y2["nonint"][1]
        m = r2(y2["pretax"][0] / revy * 100)
        mnote = f"{lab} income before income taxes ${y2['pretax'][0]:,.0f}M / revenue ${revy:,.0f}M, as reported ({q} supplement)"
        c = company_eps(fy, p["published"])
        assert c[0] == q and c[2] == y2["eps"][0], (q, c, y2["eps"])
        fa = dict(fy=fy, fy_label=lab, eps_normalized=c[1], revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=y2["shares"][0],
                  normalization_note=f"{lab} at the company's ${c[1]:.2f} {WHAT[c[3]]} (GAAP ${c[2]:.2f}; {q} release)", op_margin=m, op_margin_note=mnote,
                  pretax_margin=m, pretax_margin_note=mnote, credit_cost=r2(y2["provision"][0] / revy * 100), sales_growth=r1(pct(revy0, revy)),
                  tax_rate=round(y2["tax"][0] / y2["pretax"][0], 4),
                  tax_note=f"{lab} income taxes ${y2['tax'][0]:,.0f}M on pre-tax ${y2['pretax'][0]:,.0f}M", rows=[st[x][0] for x in st] + [c[4]])
        pv = {2006: None, 2007: V[0], 2008: V[1]}[fy]
        if pv:
            y0 = str(fy - 1)
            c0 = company_eps(fy - 1, p["published"])
            assert c0[0] == q and c0[2] == y2["eps"][1]
            if pv["eps_normalized"][y0] != c0[1]:                 # the release prints the year before on its own adjusted basis
                fa["restates"] = {y0: c0[1]}
                fa["restates_note"] = (f"FY{y0[2:]} ${c0[1]:.2f} as the {q} release prints it, {WHAT[c0[3]]} (${pv['eps_normalized'][y0]:.2f} before; GAAP "
                                       f"${c0[2]:.2f} unchanged)")
            assert abs(pv["revenue_usd_b"][y0] - revy0 / 1000) < 1e-9, (q, "the year before's revenue is reclassified: encode 'restates_revenue'")
        p["fy_actual"] = fa
    prints.append(p)
# the 10-Ks' quarterly tables print each quarter's EPS as the supplements did (checked)
for k in ("K07", "K08"):
    want = [p["eps_q"] for p in reversed(prints) if p["fy"] == FY[k]]
    hits = [x for x in lines(F[k]) if re.match(r"(Diluted( earnings)?|Net income)( \(loss\))?( \([a-z]\))* \|", x) and x.count("|") == 8 and cells(x)[:4] == want]
    assert hits, (k, want)
    CHECK[F[k]].append(hits[0])

assert [x[:2] for x in SEAMS] == [("Q1 2007", "nonint"), ("Q1 2007", "expense")], SEAMS     # $92M moved between the two by the 10-Q; revenue
#    growth, expenses and margin of that print reach no model of 2008-2009 (it is neither the latest print nor the one before it)

# ── outlook words: no filing guides the next quarter or the year in a form method r2 takes. Shown from their date until the period is
#    reported, the latest statement on a period replacing the one before; they set no input ──
G1 = quote(FG07, "expects to report diluted earnings per share within the range of $0.60 to $0.75 and adjusted diluted earnings per share within the "
                 "range of $1.00 to $1.15 for the fourth quarter of 2007")
G2 = quote(F["K07"], "We expect that net interest income and noninterest income will increase in 2008 compared with 2007.")
G3 = quote(FTENQ["Q1 2008"], "We expect that total revenue will increase by a low teens percentage for full year 2008 compared with full year 2007")
G4 = quote(FTENQ["Q2 2008"], "We expect that total revenue will increase by a mid-teens percentage for full year 2008 compared with full year 2007")
G5 = quote(FG08, "the Corporation now expects total revenue growth to exceed ten percent for the full year 2008 compared with the full year 2007")
G6 = quote(FTENQ["Q3 2008"], "We expect that total revenue growth will exceed 10% for full year 2008 compared with full year 2007")
G7 = quote(F["K08"], "We expect noninterest income in 2009 to reflect customer growth, offset by softening consumer fees and by ongoing volatility of the "
                     "more market-related categories.")
G8 = quote(FTENQ["Q3 2009"], "We expect the provision for credit losses in the fourth quarter of 2009 to be relatively consistent with the provision "
                             "recognized in the third quarter of 2009.")
W = lambda key, period, text: dict(published=SRC[S[key]]["published"], source=S[key], period=period, text=text)
outlook_words = [
    W("G07", "Q4 2007", f"the 8-K of 2007-12-12 '{G1}' (a quarter's EPS guide feeds no input, the UNP 2008 rule)"),
    W("K07", "FY 2008", f"the FY2007 10-K: '{G2}' (words, no figure)"),
    W("10Q Q1 2008", "FY 2008", f"the 10-Q of 2008-05-12: '{G3}' (words, no figure)"),
    W("10Q Q2 2008", "FY 2008", f"the 10-Q of 2008-08-08: '{G4}' (words, no figure)"),
    W("G08", "FY 2008", f"the 8-K accepted after the close on 2008-09-09: '{G5}' (a one-sided bound gives no field, the PEP and UNP rule)"),
    W("10Q Q3 2008", "FY 2008", f"the 10-Q of 2008-11-06: '{G6}' (a one-sided bound gives no field, the PEP and UNP rule)"),
    W("K08", "FY 2009", f"the FY2008 10-K: '{G7}' (words, no figure)"),
    W("10Q Q3 2009", "Q4 2009", f"the 10-Q of 2009-11-06: '{G8}' (a component in words)"),
]
for w in outlook_words:
    for d in re.findall(r"of (20\d\d-\d\d-\d\d):?", w["text"]):
        assert d == w["published"], (d, w["published"])

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
D1 = quote(FTENQ["Q1 2007"], "On April 5, 2007, our Board of Directors approved a quarterly cash dividend payable on April 24, 2007 of $.63 per common share, "
                             "an increase of 15% from the previous dividend paid in the first quarter of 2007.")
D2 = quote(FNEWS["Q1 2008"], "In April, the company announced a modest five percent increase of the cash dividend on common stock to 66 cents per share")
D3 = quote(FDIV, "today announced that its Board of Directors will reduce the company’s quarterly common stock dividend from $.66 to $.10 per share.")
Dv = lambda key, rate, note: dict(published=SRC[S[key]]["published"], quarterly=rate, source=S[key], note=note)
dividends = [Dv("10Q Q1 2007", 0.63, f"$0.63 a quarter: '{D1}' (10-Q for the first quarter of 2007)"),
             Dv("Q1 2008", 0.66, f"$0.66 a quarter: '{D2}' (Q1 2008 release)"),
             Dv("DIV09", 0.10, f"$0.10 a quarter: 'The PNC Financial Services Group, Inc. (NYSE: PNC) {D3}' (release of March 2, 2009, 8-K of 2009-03-03)")]

# ── the priced share: Yahoo's closes against every price table the annual reports print (asserted) ─────────────────────────
PX = {}
_q = chart["indicators"]["quote"][0]
for t, h_, l_, c_ in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]):
    if c_ is not None:
        PX[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
proof = 0
for k in ("K99", "K01", "K03", "K05", "K07", "K08"):
    L = lines(F[k])
    ip = [i for i, x in enumerate(L) if x.startswith("COMMON STOCK PRICES" if k in KF and KF[k].startswith("EX-13") else "High | Low | Close")][-1]
    n = 0
    for i in range(ip, ip + 45):
        if n < 8 and re.match(r"(First|Second|Third|Fourth)\b", L[i], re.I):
            hi, lo, cl = [float(x) for x in re.findall(r"\d+\.\d+", L[i])][:3]
            CHECK.setdefault(F[k], []).append(L[i])
            y, j = FY[k] - n // 4, n % 4
            ds = sorted(d for d in PX if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == j)
            got = (max(PX[d][0] for d in ds), min(PX[d][1] for d in ds), PX[ds[-1]][2])
            assert all(abs(a - b) <= 0.011 for a, b in zip(got, (hi, lo, cl))), (k, y, j, got, (hi, lo, cl))
            proof += 3
            n += 1
    assert n == 8, (k, n)
splits = [e for e in (chart.get("events", {}).get("splits") or {}).values()]
assert [dt.datetime.fromtimestamp(e["date"], dt.timezone.utc).year for e in splits] == [1992]

facts = dict(
    _doc=("Point-in-time fact sheet for PNC retrospectives (retro/build_pnc.py), generated by retro/generators/pnc/gen_pnc.py from The PNC "
          "Financial Services Group's own filings: every raw figure is read from the row it appears in (kept in 'rows'), checked against its "
          "filing, and every growth rate, margin, gap and rule-T value is computed from those figures. Every value carries a source with its "
          "publication date (EDGAR acceptance time, ET; a filing accepted after the 16:00 ET close is dated the next trading day). "
          "Decisions: retro/README.md, 'PNC'."),
    ticker="PNC", sources=SRC, history_vintages=V, prints=prints, guides=[], outlook_words=outlook_words, dividends=dividends, events=[],
    company_names=[], splits=[], listings=[], distributions=[], rule_t=rule_t,
    fiscal_calendar=dict(rule="the calendar year", quote=quote(F["K06"], "For the year ended December 31,"), source=S["K06"]),
    price_basis=("Yahoo's PNC series is the common stock of PNC Bank Corp., renamed The PNC Financial Services Group, Inc. in 2000 (NYSE: PNC). Its one "
                 "split (2:1 in 1992) precedes every price and per-share figure used, so the closes and the EPS are on one basis. "
                 f"{proof} printed prices (the quarterly high, low and close of 1998-2008) match it within a cent."))
out = A.out or os.path.join(REPO, "retro", "facts", "PNC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_pnc.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "printed prices matched")
print("10-Q rows that differ from the supplement's:", SEAMS)
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"], {y: r["source"] for y, r in v["raw"].items()})
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates"), p["raw"])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
