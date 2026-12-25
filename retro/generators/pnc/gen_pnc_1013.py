#!/usr/bin/env python3
"""Extend retro/facts/PNC.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pnc.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2013-12-31 are read.
Run (the downloads, CIK 713676):

    edgar.py index 713676 <dir>
    edgar.py fetch 713676 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/pnc/gen_pnc_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/PNC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pnc_1013.json

--facts-in is the 2008-2009 sheet gen_pnc.py writes (default: retro/facts/PNC.json, which must then hold 2008-2009 only).
A year no 2010-2013 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest
filing that reports it, as gen_pnc.py does with the earlier filings).
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/pnc -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/PNC.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PNC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pnc_1013.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 713676
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PNC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PNC.json"), encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2009 only"
f = copy.deepcopy(old)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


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
    assert START <= d <= CUT, acc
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
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
HTM = lambda p: os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")


def source(i, acc, title, fn, supports):
    p, filed = published(acc)
    assert f"PNC{i}" not in f["sources"] and f"PNC{i}" not in SRC
    SRC[f"PNC{i}"] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    return f"PNC{i}"


# ── filings ─────────────────────────────────────────────────────────────────────
K = {"K09": "0001193125-10-052794", "K10": "0001193125-11-051725", "K11": "0001193125-12-087345", "K12": "0001193125-13-085012"}
FY = {k: 2000 + int(k[1:]) for k in K}
F = {k: doc_like(a, "10-K__") for k, a in K.items()}
R08 = "0001193125-10-007199"                 # the 8-K of 2010-01-15: the FY2008 financial statements as revised
REL = {"Q4 2009": ("0001193125-10-009306", "0001193125-10-009475"), "Q1 2010": ("0001193125-10-089504", "0001193125-10-089712"),
       "Q2 2010": ("0001193125-10-163347", "0001193125-10-163430"), "Q3 2010": ("0001193125-10-233147", "0001193125-10-233281"),
       "Q4 2010": ("0001193125-11-010619", "0001193125-11-010796"), "Q1 2011": ("0001193125-11-104458", "0001193125-11-104855"),
       "Q2 2011": ("0001193125-11-191779", "0001193125-11-191958"), "Q3 2011": ("0001193125-11-274343", "0001193125-11-274671"),
       "Q4 2011": ("0001193125-12-014719", "0001193125-12-015254"), "Q1 2012": ("0001193125-12-167145", "0001193125-12-168283"),
       "Q2 2012": ("0001193125-12-305282", "0001193125-12-306067"), "Q3 2012": ("0001193125-12-423955", "0001193125-12-424559"),
       "Q4 2012": ("0001193125-13-015372", "0001193125-13-016113"), "Q1 2013": ("0001193125-13-157730", "0001193125-13-158256"),
       "Q2 2013": ("0001193125-13-292327", "0001193125-13-292829"), "Q3 2013": ("0001193125-13-400492", "0001193125-13-400875")}
TENQ = {"Q1 2010": "0001193125-10-112660", "Q2 2010": "0001193125-10-182882", "Q3 2010": "0001193125-10-253305",
        "Q1 2011": "0001193125-11-131571", "Q2 2011": "0001193125-11-214122", "Q3 2011": "0001193125-11-301292",
        "Q1 2012": "0001193125-12-222424", "Q2 2012": "0001193125-12-343279", "Q3 2012": "0001193125-12-460110",
        "Q1 2013": "0001193125-13-210673", "Q2 2013": "0001193125-13-326063", "Q3 2013": "0001193125-13-430324"}
SEP12 = "0001193125-12-385906"
FNEWS = {q: doc_like(a[0], "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a[1], "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FR08, FSEP12 = doc_like(R08, "EX-99.1__"), doc_like(SEP12, "EX-99.1__")
FS11, FS12 = doc_like(REL["Q4 2011"][1], "EX-99.2__"), doc_like(REL["Q1 2012"][1], "EX-99.2__")
NM = "The PNC Financial Services Group, Inc."
OUTQ = {"Q1 2010": "2010", "Q2 2010": "2010", "Q1 2011": "2011", "Q2 2011": "2011", "Q1 2012": None, "Q2 2012": "2012", "Q3 2012": "2013", "Q1 2013": "2013",
        "Q3 2013": "2013"}                   # the 10-Qs whose outlook words are shown, and Q1 2012's restated figure
S = {}
n = 1 + max(int(s[3:]) for s in f["sources"])          # numbered in filing order after the 2008-2009 sources
order = sorted([(FILINGS[a[0]][1], "rel", q, a[0]) for q, a in REL.items()] + [(FILINGS[a[1]][1], "sup", q, a[1]) for q, a in REL.items()]
               + [(FILINGS[a][1], "10-K", k, a) for k, a in K.items()] + [(FILINGS[TENQ[q]][1], "10-Q", q, TENQ[q]) for q in OUTQ]
               + [(FILINGS[R08][1], "8-K", "R08", R08), (FILINGS[SEP12][1], "8-K", "SEP12", SEP12)]
               + [(FILINGS[REL["Q4 2011"][1]][1], "zslides", "S11", REL["Q4 2011"][1]), (FILINGS[REL["Q1 2012"][1]][1], "zslides", "S12", REL["Q1 2012"][1])])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, f"{NM} {x} news release (8-K exhibit 99.1)", HTM(FNEWS[x]),
                      f"{x} diluted EPS, Tier 1 ratio, the company's comments"
                      + (f"; the company's adjusted EPS for {x[3:]} and the year before" if x in ("Q4 2009", "Q4 2010") else "")
                      + {"Q1 2011": "; the quarterly dividend raised to 35 cents", "Q1 2012": "; the quarterly dividend raised to 40 cents",
                         "Q1 2013": "; the quarterly dividend raised to 44 cents"}.get(x, ""))
    elif kind == "sup":
        S[x + "s"] = source(n, a, f"{NM} {x} financial supplement (8-K exhibit 99.1)", HTM(FSUP[x]),
                            f"{x} income statement, loans and nonperforming assets, five quarters" + ("; full-year actuals" if x[:2] == "Q4" else ""))
    elif kind == "10-K":
        y = FY[x]
        S[x] = source(n, a, f"{NM} FY{y} 10-K", HTM(F[x]),
                      f"the selected financial data and nonperforming assets ({y - 4}-{y}): the FY{x[1:]} history vintage; business, competition and "
                      f"risk factors; outlook words for {y + 1}")
    elif kind == "10-Q":
        S["10Q " + x] = source(n, a, f"{NM} 10-Q for the quarter ended {({'1': 'March 31', '2': 'June 30', '3': 'September 30'})[x[1]]}, {x[3:]}",
                               HTM(FTENQ[x]), "; ".join(([f"outlook words for {OUTQ[x]} revenue"] if OUTQ[x] else [])
                                                     + (["the quarter's nonperforming assets as reported in the 10-Q"] if x in ("Q2 2010", "Q1 2012") else [])))
    elif kind == "zslides":
        S[x] = source(n, a, f"{NM} slides of the {'Q4 2011' if x == 'S11' else 'Q1 2012'} earnings call (8-K exhibit 99.2)",
                      HTM(FS11 if x == "S11" else FS12), "outlook words for 2012 revenue")
    elif x == "R08":
        S[x] = source(n, a, f"{NM} 8-K (Items 2.02, 8.01) of January 15, 2010: the FY2008 financial statements as revised", HTM(FR08),
                      "the income statements of 2006-2008 and the diluted shares after two accounting changes adopted in 2009")
    else:
        S[x] = source(n, a, f"{NM} 8-K (Item 2.02) of September 10, 2012: investor conference slides", HTM(FSEP12), "outlook words for 2013 revenue")
    n += 1
PUB = {k: SRC[S[k]]["published"] for k in K}


# ── annual tables: the selected data (five years), the diluted shares of the EPS note (three years), nonperforming assets (five years) ──
def annual(k):
    """A 10-K's annual tables on the reported (not taxable-equivalent) basis: measure -> ([row], {year: value})."""
    p, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    L = lines(p)
    a = first(p, r"^SUMMARY OF OPERATIONS$")
    z = first(p, r"^BALANCE SHEET HIGHLIGHTS$", a)
    out = {}
    spec = {"nii": r"Net interest income \|", "nonint": r"Noninterest income \([a-z]\) \|", "provision": r"Provision for credit losses \([a-z]\) \|",
            "expense": r"Noninterest expense \|", "tax": r"Income taxes \|", "total": r"Total revenue \|",
            "pretax": r"Income from continuing operations before income taxes and noncontrolling interests \|"}
    for m, lab in spec.items():
        r, v = rrow(p, lab, a, z, 5, ncells=5, regex=True)
        out[m] = ([r], dict(zip(ys, v)))
    e = first(p, r"^Diluted earnings$", a)
    for m, lab in (("eps", r"Continuing operations \|"), ("eps_net", r"Net income \|")):
        r, v = rrow(p, lab, e, e + 5, 5, ncells=5, regex=True)
        out[m] = ([r], dict(zip(ys, v)))
    r, v = rrow(p, r"Loans \|", z, z + 8, 5, ncells=5, regex=True)
    out["loans"] = ([r], dict(zip(ys, v)))
    r, v = rrow(p, "Diluted weighted-average common shares outstanding |", ncells=3)
    out["shares"] = ([r], {z_: round(x / 1000, 3) if k == "K09" else x for z_, x in zip(ys, v)})      # thousands in the FY2009 10-K, then millions
    r, v = rrow(p, r"Total nonperforming assets \|", ncells=5, regex=True)
    out["npa"] = ([r], dict(zip(ys, v)))
    for z_ in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: out[m][1][z_] for m in ("nii", "nonint", "provision", "expense", "pretax", "total")}
        assert abs(g["nii"] + g["nonint"] - g["total"]) <= 1 and abs(g["total"] - g["provision"] - g["expense"] - g["pretax"]) <= 2, (k, z_, g)
    return out


ANN = {k: annual(k) for k in K}

# ── the company's own figures excluding named items: diluted EPS from net income without them (the ACN rule, the section's EPS rule) ──
r09, v09 = rrow(FNEWS["Q4 2009"], "Net income, as adjusted | 1,990 |")
assert v09 == [1990, 3.45, 1336, 3.66]
r10, v10 = rrow(FNEWS["Q4 2010"], "Net income and diluted EPS, as adjusted | 3,320 |")
assert v10 == [3320, 3184, 6.07]
r10b, v10b = rrow(FNEWS["Q4 2010"], "Net income and diluted EPS, as adjusted | 1,990 |")
assert v10b == [1990, 1590, 3.45]              # printed again after the FY2009 10-K's reclassification, unchanged
quote(FNEWS["Q4 2009"], "Net income for 2009 would have been $2.0 billion, or $3.45 per diluted common share")
quote(FNEWS["Q4 2009"], "net income for full year 2008 would have been $1.3 billion, or $3.66 per diluted common share, excluding integration costs.")
W08 = "excluding the conforming provision for credit losses for National City and other integration costs"
W09 = "excluding the gain on the BlackRock/BGI transaction and integration costs"
W10 = ("excluding the gain on the sale of Global Investment Servicing, integration costs and the accelerated discount accretion on the redeemed TARP "
       "preferred stock")
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY08"
WHAT = lambda y: re.match(r"\$[\d.]+ (.*) \(GAAP", PREV["eps_company"][str(y)]).group(1)
# year -> (figure, what it leaves out, source, publication date) from the Q4 2009 release on
CO = {2006: (5.08, WHAT(2006), PREV["eps_sources"]["2006"], PREV["eps_published"]["2006"]),
      2007: (4.65, WHAT(2007), PREV["eps_sources"]["2007"], PREV["eps_published"]["2007"]),
      2008: (3.66, W08, S["Q4 2009"], SRC[S["Q4 2009"]]["published"]), 2009: (3.45, W09, S["Q4 2009"], SRC[S["Q4 2009"]]["published"]),
      2010: (6.07, W10, S["Q4 2010"], SRC[S["Q4 2010"]]["published"])}
assert all(PREV["eps_normalized"][str(y)] == CO[y][0] for y in (2006, 2007)) and PREV["eps_normalized"]["2008"] == 3.68
# 2011 and 2012: the releases give what items cost a share, never an EPS without them, so both years are GAAP; far from the AAPL FY2002 test
Q11 = quote(FNEWS["Q4 2011"], "Full year 2011 net income per diluted common share of $5.64 included $.40 per diluted common share of residential mortgage "
            "foreclosure-related expenses primarily as a result of ongoing governmental matters, $.24 per diluted common share related to redemption "
            "of trust preferred securities and $.05 per diluted common share for integration costs.")
r12, v12 = rrow(FNEWS["Q4 2012"], "Total impact of selected items on diluted earnings per share |", ncells=5)
assert v12[3:] == [-1.65, -0.82]
for y, e, eff in ((2011, 5.64, .82), (2012, 5.30, 1.65)):
    assert ANN["K12"]["eps"][1][y] == e and e > (e + eff) / 2, y

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = "We operate in a highly competitive environment"
LISTED = "Our common stock is listed on the New York Stock Exchange and is traded under the symbol “PNC.”"
E1 = ("Our businesses and financial results are affected by business and economic conditions, both generally and specifically in the principal "
      "markets in which we operate.")
E2 = "Our businesses, financial results and balance sheet values are affected by business and economic conditions"
ECON = {"K09": E1, "K10": E1, "K11": E2, "K12": E2}
BUS = "Headquartered in Pittsburgh, Pennsylvania, we are one of the largest diversified financial services companies in the United States."
LINES = {"K09": "retail banking, corporate and institutional banking, asset management, residential mortgage banking and global investment servicing",
         "K10": "retail banking, corporate and institutional banking, asset management, and residential mortgage banking"}
LINES["K11"] = LINES["K12"] = LINES["K10"]
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]    # the FY2008 vintage's reading, word for word
WORD = "the word is not in it"
assert DUR.count(WORD) == 1 and "(OFFSHORE is scoped to IT services)" in DUR
COUNTER = "the word stands in it only inside 'countercyclical capital buffer'"
GIS = {"K09": "whose sale was agreed on 2010-02-02", "K10": "sold on 2010-07-01"}
GIS["K11"] = GIS["K12"] = GIS["K10"]
quote(F["K09"], "On February 2, 2010, we entered into a definitive agreement to sell PNC Global Investment Servicing Inc. (GIS)")
quote(F["K10"], "We sold GIS effective July 1, 2010")


def norm_text(k):
    a, y0 = ANN[k], FY[k] - 9
    t = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
         "reports it; ")
    c = [z for z in range(y0, FY[k] + 1) if z in CO]
    t += "; ".join(f"{z} at the company's ${CO[z][0]:.2f} {CO[z][1]} (GAAP ${ANNX(k, z, 'eps_net'):.2f}, ${ANNX(k, z, 'eps'):.2f} from continuing "
                   "operations)" for z in c)
    t += (f"; Global Investment Servicing, {GIS[k]}, is in discontinued operations since the FY2009 10-K: revenue, margins and the GAAP years from "
          "2005 on are without it, the company's figures (on net income) and the years to 2004 with it") if y0 <= 2010 else ""
    if y0 <= 2001:
        t += f"; 2001 excluded: {PREV['eps_excluded']['2001']}"
    return t + ("; the other years GAAP; the provision for credit losses is a bank's recurring cost, not a one-off item, unless the company's own "
                "figure leaves it out")


def ANNX(k, z, m):
    """Measure m of year z in the latest 10-K up to k that reports it."""
    ks = [j for j in sorted(K) if FY[j] <= FY[k] and z in ANN[j][m][1]]
    return ANN[ks[-1]][m][1][z]


def vintage(k):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no filing of
    2010-2013 reports keeps the FY2008 vintage's figure, source and date)."""
    y, by = FY[k], PUB[k]
    eps, rev, sh, src, pub, ssrc, spub, esrc, epub, exc, crow = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, []
    for z in range(y - 9, y + 1):
        zs = str(z)
        ks = [j for j in sorted(K) if FY[j] <= y and z in ANN[j]["nii"][1]]
        kh = [j for j in sorted(K) if FY[j] <= y and z in ANN[j]["shares"][1]]
        if ks:
            a = ANN[ks[-1]]
            eps[zs], esrc[zs], epub[zs] = a["eps"][1][z], S[ks[-1]], PUB[ks[-1]]
            rev[zs] = round((a["nii"][1][z] + a["nonint"][1][z]) / 1000, 4)
            src[zs], pub[zs] = S[ks[-1]], PUB[ks[-1]]
        else:
            rev[zs], src[zs] = PREV["revenue_usd_b"][zs], PREV["revenue_sources"][zs]
            esrc[zs], epub[zs] = PREV["eps_sources"][zs], PREV["eps_published"][zs]
            if zs in PREV["eps_normalized"]:
                assert zs not in PREV["eps_company"], zs
                eps[zs] = PREV["eps_normalized"][zs]
        if kh:
            sh[zs], ssrc[zs], spub[zs] = ANN[kh[-1]]["shares"][1][z], S[kh[-1]], PUB[kh[-1]]
        else:
            v_ = R08V if zs in R08V["shares_sources"] and R08V["shares_sources"][zs] == S["R08"] else PREV
            sh[zs], ssrc[zs], spub[zs] = v_["diluted_shares_m"][zs], v_["shares_sources"][zs], v_["shares_published"][zs]
        if z in CO:
            assert CO[z][3] <= by, (k, z)
            gaap = f"GAAP ${ANNX(k, z, 'eps_net'):.2f}, ${eps[zs]:.2f} from continuing operations"
            eps[zs], esrc[zs], epub[zs] = CO[z][0], CO[z][2], CO[z][3]
            exc[zs] = f"${CO[z][0]:.2f} {CO[z][1]} ({gaap})"
            crow += {2009: [r09], 2010: [r10, r10b]}.get(z, [])
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income from continuing operations before income taxes and noncontrolling interests ${g['pretax'][y]:,.0f}M / revenue ${revy:,.0f}M, as reported"
    if k == "K09":
        mnote += " (the BlackRock/BGI gain included)"
    for x in (COMP, ECON[k], BUS, LISTED, LINES[k]):
        quote(F[k], x)
    text = " ".join(lines(F[k]))
    cyc = re.findall(r"\w*cyclical[\w ]*", text, re.I)
    if k in ("K09", "K10"):
        assert not cyc, (k, cyc)
        dur = DUR
    else:
        assert cyc[0].startswith("countercyclical capital buffer") and cyc[1:] == ([] if k == "K11" else ["cyclical client activities"]), (k, cyc)
        quote(F[k], "countercyclical capital buffer")
        dur = DUR.replace(WORD, COUNTER)
        if k == "K12":
            quote(F[k], "after adjustments to total net flows for cyclical client activities")
            dur = dur.replace(COUNTER, COUNTER + " and in 'cyclical client activities' (one segment's asset flows)")
    assert not re.search(r"\bcloud", text, re.I), k
    used = sorted(set(src.values()) | set(ssrc.values()) | set(esrc.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS}' '{COMP}'; '{ECON[k]}' (FY{y} 10-K, business description and risk factors); " + dur),
        eps_normalized=eps, eps_sources=esrc, eps_published=epub, eps_excluded=dict(PREV["eps_excluded"]) if y - 9 <= 2001 else {},
        eps_first_excluded={}, eps_company=exc, revenue_usd_b=rev, revenue_sources=src, diluted_shares_m=sh, shares_sources=ssrc,
        shares_published=spub, margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote,
        prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_credit_cost=r2(g["provision"][y] / revy * 100),
        prev_fy_sales_growth=r1(pct(rev0, revy)), tax_rate=round(g["tax"][y] / g["pretax"][y], 4),
        tax_note=f"{lab} income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M", dividend_annual=0.0, dividend_note=None,
        business_line="diversified financial services: retail, corporate and institutional banking, asset management, residential mortgage banking"
                      + (", global investment servicing" if k == "K09" else ""),
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company=NM, exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[x for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "eps_net", "shares", "loans", "npa") for x in a[m][0]] + crow,
        normalization=norm_text(k), cloud_note=f"the FY{y} 10-K does not contain the word cloud")


def revised_2008():
    """The 8-K of 2010-01-15: the FY2008 10-K's income statements (2006-2008) as revised for noncontrolling interests and participating share
    awards, a vintage of its own from its day. Net income per share moves by one to three cents; revenue does not. The years with a company figure
    keep it, and the business description and the older years stay the FY2008 10-K's."""
    a = first(FR08, r"^Net interest income \| 3,823 \| 2,915 \| 2,245$")
    spec = {"nii": r"Net interest income \|", "nonint": r"Total noninterest income \|", "total": r"Total revenue \|", "provision": r"Provision for credit losses \|",
            "expense": r"Total noninterest expense \|", "pretax": r"Income before income taxes and noncontrolling interests \|", "tax": r"Income taxes \|"}
    g, rows = {}, []
    for m, lab in spec.items():
        r, v = rrow(FR08, lab, a, a + 24, 3, ncells=3, regex=True)
        g[m] = dict(zip((2008, 2007, 2006), v))
        rows.append(r)
    r, v = rrow(FR08, "Diluted earnings per common share | 2.44 |", ncells=3)
    rs, sh = rrow(FR08, "Diluted weighted-average common shares outstanding (in thousands) |", ncells=3)
    rows += [r, rs]
    net = dict(zip((2008, 2007, 2006), v))
    assert net == {2008: 2.44, 2007: 4.32, 2006: 8.71}
    h = copy.deepcopy(PREV)
    by = SRC[S["R08"]]["published"]
    for y in (2006, 2007, 2008):
        assert abs(h["revenue_usd_b"][str(y)] - g["total"][y] / 1000) < 1e-9 and abs(g["nii"][y] + g["nonint"][y] - g["total"][y]) <= 1, y
        h["revenue_sources"][str(y)] = h["shares_sources"][str(y)] = S["R08"]
        h["shares_published"][str(y)] = by
        old_g = re.search(r"GAAP \$([\d.]+)\)", h["eps_company"][str(y)]).group(1)
        for key in ("eps_company",):
            h[key][str(y)] = h[key][str(y)].replace(f"(GAAP ${old_g})", f"(GAAP ${net[y]:.2f})")
        assert h["normalization"].count(f"(GAAP ${old_g})") == 1, (y, old_g)
        h["normalization"] = h["normalization"].replace(f"(GAAP ${old_g})", f"(GAAP ${net[y]:.2f})")
    for y, x in zip((2008, 2007, 2006), sh):
        h["diluted_shares_m"][str(y)] = round(x / 1000, 3)
    margin = r2(g["pretax"][2008] / g["total"][2008] * 100)
    mnote = (f"FY08 income before income taxes and noncontrolling interests ${g['pretax'][2008]:,.0f}M / revenue ${g['total'][2008]:,.0f}M, as revised in the "
             "8-K of 2010-01-15")
    h.update(published=by, sources=[S["R08"]] + PREV["sources"], prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin,
             prev_fy_pretax_margin_note=mnote, tax_rate=round(g["tax"][2008] / g["pretax"][2008], 4),
             tax_note=f"FY08 income taxes ${g['tax'][2008]:,.0f}M on pre-tax ${g['pretax'][2008]:,.0f}M", rows=rows)
    quote(doc_like(R08, "8-K__"), "to update its historical audited consolidated financial statements and other unaudited disclosures included in its Annual "
                                  "Report on Form 10-K for the year ended December 31, 2008")
    return h, net


R08V, NET08 = revised_2008()
V = [R08V] + [vintage(k) for k in sorted(K)]

# ── prints: each quarter's financial supplement, with the news release's EPS and Tier 1 ratio (gen_pnc.py's reading) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"nii": r"Net interest income \|", "provision": r"Provision for credit losses \|", "nonint": r"Total noninterest income \|",
        "expense": r"Total noninterest expense( \([a-z]\))? \|", "tax": r"Income taxes( \(benefit\))? \|",
        "pretax": r"Income( \(loss\))? (from continuing operations )?before income taxes and noncontrolling interests \|", "total": r"Total revenue \|"}


def statement(q):
    """The supplement's income statement: measure -> (row, the quarter and the four before it, the year to date and the year before's)."""
    p = FSUP[q]
    L = lines(p)
    qn = int(q[1])
    t0 = first(p, r"^Consolidated Income Statement \(Unaudited\)$")
    end = first(p, r"^Consolidated Balance Sheet \(Unaudited\)$", t0)
    out = {}
    i_eps = first(p, r"^Diluted Earnings Per Common Share$", t0) if "Q1 2010" <= f"Q{qn} {q[3:]}" and q[3:] in ("2010", "2011") else None
    dil = [i for i in range(t0, end) if L[i].startswith("Diluted |")]
    if i_eps:
        assert i_eps < end and L[i_eps + 1].startswith("Continuing operations |") and len(dil) == 1, q
        where = {"eps": i_eps + 1, "shares": dil[0]}
    else:
        assert len(dil) == 2, (q, dil)
        where = {"eps": dil[0], "shares": dil[1]}
    for m, lab in STMT.items():
        idx = [i for i in range(t0, end) if re.match(lab, L[i], re.I)]
        assert len(idx) == 1, (q, m, idx)
        where[m] = idx[0]
    for m, i in where.items():
        r, v = L[i], cells(L[i])
        assert None not in v, (q, m, r)
        CHECK.setdefault(p, []).append(r)
        ytd = None
        if len(v) == 7:                      # the year to date comes last
            v, ytd = v[:5], v[5:]
            if m not in ("eps", "shares"):
                assert abs(sum(v[:qn]) - ytd[0]) <= 2, (q, m, v, ytd)
        assert len(v) == 5 and (ytd is None) == (qn == 1), (q, m, r)
        out[m] = (r, v, ytd)
    return out


def der(r):
    cc, cc0 = r["provision_m"] / r["revenue_m"] * 100, r["provision_prior_m"] / r["revenue_prior_m"] * 100
    pm, pm0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    g = lambda m: pct(r[f"{m}_prior_m"], r[f"{m}_m"])
    return dict(sales_pct=r1(g("revenue")), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])), credit_cost=r2(cc),
                credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                expense_pct=r1(g("expense")), expense_gap_pp=r1(g("expense") - g("revenue")), npa_pct=r1(g("npa")), loans_pct=r1(g("loans")),
                npa_gap_pp=r1(g("npa") - g("loans")))


NCITY = "National City, acquired December 31, 2008, "
SERV = "the servicing business to be sold is in discontinued operations, and every quarter in the supplement is without it"
NOTES = {
    "Q4 2009": ("the quarter's revenue holds the $1,076M gain on the BlackRock/BGI transaction; " + NCITY + "is in the year-ago quarter's year-end loans and "
                "nonperforming assets and in its provision, in none of its revenue or expenses",
                ["fourth quarter 2009 net income would have been $521 million, or $.90 per diluted common share, excluding a gain related to the BlackRock "
                 "acquisition of Barclays Global Investors and integration costs described below."]),
    "Q1 2010": (SERV, []),
    "Q2 2010": (SERV, []),
    "Q3 2010": ("the servicing business was sold on July 1, 2010; its gain is in discontinued operations, outside these figures",
                ["Third quarter 2010 net income would have been $837 million, or $1.56 per diluted common share excluding $.62 per diluted common share for "
                 "the gain on the sale of PNC Global Investment Servicing and $.11 per diluted common share for integration costs."]),
    "Q4 2010": ("the year-ago quarter's revenue holds the $1,076M gain on the BlackRock/BGI transaction, this quarter's a $160M gain on the sale of BlackRock "
                "shares; growth, credit cost, expenses and margin are measured on the reported figures", []),
    "Q1 2011": ("", []),
    "Q2 2011": ("", []),
    "Q3 2011": ("", []),
    "Q4 2011": ("items given per share, never an EPS without them",
                ["Fourth quarter 2011 net income of $493 million, or $.85 per diluted common share, included $156 million after tax, or $.30 per diluted common "
                 "share, of residential mortgage foreclosure-related expenses primarily as a result of ongoing governmental matters and a noncash "
                 "after-tax charge of $129 million, or $.24 per diluted common share, related to redemption of trust preferred securities."]),
    "Q1 2012": ("RBC Bank (USA), acquired March 2, 2012, is in quarter-end loans and nonperforming assets and in income from that day",
                ["First quarter included integration costs of $145 million, additions to legal reserves of $72 million, and operating expense of $40 million for "
                 "the RBC Bank (USA) acquisition."]),
    "Q2 2012": ("RBC Bank (USA) is in no line of the year-ago quarter; items given per share, never an EPS without them",
                ["Second quarter included a $438 million provision for residential mortgage loan repurchase obligations compared with $32 million in the first "
                 "quarter."]),
    "Q3 2012": ("RBC Bank (USA) is in no line of the year-ago quarter", ["Third quarter included a $137 million pretax gain on the sale of a portion of PNC’s "
                                                                        "investment in Visa shares."]),
    "Q4 2012": ("RBC Bank (USA) is in no line of the year-ago quarter; items given per share, never an EPS without them",
                ["Fourth quarter 2012 earnings were reduced by $.47 per diluted common share for the net impact of previously disclosed actions taken in the "
                 "fourth quarter associated with residential mortgage banking activities and other items."]),
    "Q1 2013": ("RBC Bank (USA) is in the year-ago quarter's income from March 2, 2012", []),
    "Q2 2013": ("the year-ago quarter's revenue was reduced by a $438 million provision for residential mortgage repurchase obligations", []),
    "Q3 2013": ("", ["Results included an after tax gain on the sale of Visa Class B common shares of $55 million, or $.10 per diluted common share."]),
}
ADJ = {"Q4 2009": ("Net income, as adjusted |", 1, .90), "Q1 2010": ("Net income, as adjusted |", -1, 1.31),
       "Q2 2010": ("Net income and diluted EPS, as adjusted |", -1, 1.60), "Q3 2010": ("Net income and diluted EPS, as adjusted |", -1, 1.56),
       "Q4 2010": ("Net income and diluted EPS, as adjusted |", -1, 1.60)}      # display only: the quarter's EPS feeds no rule


def notes(p, cont):
    """The display sentences of a print from its raw figures."""
    w = p["raw"]
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    return dict(
        sales_note=(f"revenue (net interest income plus noninterest income) ${w['revenue_m']:,.0f}M vs ${w['revenue_prior_m']:,.0f}M a year "
                    f"earlier, ${w['revenue_prev_q_m']:,.0f}M the quarter before"),
        credit_note=(f"provision for credit losses ${w['provision_m']:,.0f}M vs ${w['provision_prior_m']:,.0f}M; nonperforming assets "
                     f"${w['npa_m']:,.0f}M vs ${w['npa_prior_m']:,.0f}M a year earlier; loans ${w['loans_m']:,.0f}M vs ${w['loans_prior_m']:,.0f}M"),
        eps_note=(f"diluted EPS {'from continuing operations ' if cont else ''}{usd(p['eps_q'])} vs {usd(p['eps_q_prior'])}, GAAP"
                  + (f" (the company's figure{' on net income' if cont else ''} excluding named items: {usd(p['eps_q_company'])})"
                     if p.get("eps_q_company") is not None else "")),
        shares_note=(f"diluted shares {p['diluted_shares_m']:,.0f}M; Tier 1 risk-based capital ratio {p['tier1']:.1f}%; noninterest expense "
                     f"${w['expense_m']:,.0f}M vs ${w['expense_prior_m']:,.0f}M"))


RESTATED = {"Q2 2010": 5904, "Q1 2012": 4361}         # total nonperforming assets in the quarter's 10-Q, against the supplement's 6,075 and 4,418
prints, SEAMS, moved = [], [], []
byq = {p["quarter"]: p for p in old["prints"]}
for q, fs in FSUP.items():
    qn, fy = int(q[1]), int(q[3:])
    st = statement(q)
    v = {m: st[m][1] for m in st}
    N = FNEWS[q]
    rev = [v["nii"][j] + v["nonint"][j] for j in range(5)]
    assert all(abs(a - b) <= 1 for a, b in zip(rev, v["total"])), (q, rev, v["total"])
    b0 = first(fs, r"^Consolidated Balance Sheet \(Unaudited\)$")
    rl, vl = rrow(fs, r"Loans( \([a-z]\))* \|", b0, b0 + 20, regex=True, ncells=5)
    n0 = first(fs, r"^Details of Nonperforming Assets \(Unaudited\)$")
    rn, vn = rrow(fs, r"Total nonperforming assets \|", n0, n0 + 45, regex=True, ncells=5)
    ti = [x for x in lines(N) if re.match(r"Tier 1 risk-based( - as reported)?( \([a-z]\))* \|", x)]
    ti = [x for x in ti if len(cells(x.replace("%", ""))) == 3]
    assert len(ti) == 1, (q, ti)
    CHECK.setdefault(N, []).append(ti[0])
    cont = fy in (2010, 2011)
    if cont:
        i = first(N, r"^Diluted earnings per common share$")
        ne = lines(N)[i + 1]
        assert ne.startswith("Continuing operations |"), (q, ne)
    else:
        ne = [x for x in lines(N) if re.match(r"Diluted earnings( \(loss\))? per common share \|", x)][-1]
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
        es = [i for i, x in enumerate(T) if re.match(STMT["pretax"], x, re.I) and x.count("|") == ncol]      # the highlights and the statement
        for m, lab in STMT.items():
            hit = [cells(x)[:2] for e in es for x in T[e - 45:e + 8] if re.match(lab, x, re.I) and x.count("|") == ncol]
            if [v[m][0], v[m][4]] not in hit:
                SEAMS.append((q, m, [v[m][0], v[m][4]], hit))
        for lab, x in (("Total nonperforming assets", vn[0]), ("Loans", vl[0])):
            if not any(re.match(lab + r"( \([a-z]\))* \|", y_) and cells(y_)[0] == x for y_ in T):
                SEAMS.append((q, lab, x))
    yp = byq[f"Q{qn} {fy - 1}"]
    for m in ("revenue", "provision", "expense", "pretax", "npa", "loans"):
        if yp["raw"][f"{m}_m"] != raw[f"{m}_prior_m"]:
            moved.append((q, m, yp["raw"][f"{m}_m"], raw[f"{m}_prior_m"]))
    p = dict(quarter=q, fy=fy, q=qn, published=SRC[S[q]]["published"], source=S[q], extra_sources=[S[q + "s"]], raw=raw, **der(raw), eps_q=v["eps"][0],
             eps_q_prior=v["eps"][4], diluted_shares_m=v["shares"][0], tier1=cells(ti[0].replace("%", ""))[0], npa_b=round(vn[0] / 1000, 3),
             sales_b=round(rev[0] / 1000, 3), rows=dict({m: st[m][0] for m in st}, loans=rl, npa=rn, tier1=ti[0], eps_release=ne))
    assert SRC[S[q + "s"]]["published"] <= next_tday(p["published"]), q     # public by the weekly date after the release
    if q in ADJ:
        lab, j, want = ADJ[q]
        ra = [x for x in lines(N) if x.startswith(lab)][0]
        assert cells(ra)[j] == want, (q, ra)
        CHECK[N].append(ra)
        p["eps_q_company"] = want
    rel = dt.date.fromisoformat(p["published"])
    p.update(release=f"{rel:%b} {rel.day}", period_end=f"{fy}-{PE[qn]}")
    assert "before the open" in SRC[S[q]]["filed"], q
    p["release_time"] = f"before the open on {p['release']}: news release 8-K {SRC[S[q]]['filed']}; financial supplement 8-K {SRC[S[q + 's']]['filed']}"
    p.update(notes(p, cont))
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    if q in RESTATED:                       # the quarter's 10-Q reports nonperforming assets differently: public from its own date
        was, now = vn[0], float(RESTATED[q])
        rq = [x for x in lines(FTENQ[q]) if x.startswith(f"Total nonperforming assets | {RESTATED[q]:,} |") and x.count("|") == 2]
        assert rq and was != now, (q, rq)
        CHECK.setdefault(FTENQ[q], []).append(rq[0])
        raw2 = dict(raw, npa_m=now)
        x = dict(p, raw=raw2, **der(raw2))
        p["restated"] = [dict(published=SRC[S["10Q " + q]]["published"], source=S["10Q " + q], raw=raw2, **der(raw2), npa_b=round(now / 1000, 3),
                              credit_note=notes(x, cont)["credit_note"] + f" (nonperforming assets as the 10-Q reports them; ${was:,.0f}M in the supplement)",
                              rows=dict(npa=rq[0]))]
    note, qs = NOTES[q]
    for x in qs:
        quote(N, x)
    p["note"] = "; ".join(x for x in (note, " ".join(f"'{x}'" for x in qs)) if x)
    if qn == 4:
        lab, ys = f"FY{fy % 100:02d}", str(fy)
        y2 = {m: st[m][2] for m in st}
        revy, revy0 = y2["nii"][0] + y2["nonint"][0], y2["nii"][1] + y2["nonint"][1]
        m = r2(y2["pretax"][0] / revy * 100)
        mnote = f"{lab} income before income taxes ${y2['pretax'][0]:,.0f}M / revenue ${revy:,.0f}M, as reported ({q} supplement)"
        gaap = y2["eps"][0]
        if fy in CO:
            assert CO[fy][2] == S[q]
            e_, nn = CO[fy][0], f"{lab} at the company's ${CO[fy][0]:.2f} {CO[fy][1]} (GAAP ${gaap:.2f}{' from continuing operations' if cont else ''}; {q} release)"
        else:
            e_, nn = gaap, f"{lab} ${gaap:.2f}, diluted EPS{' from continuing operations' if cont else ''}, GAAP ({q} release)"
        fa = dict(fy=fy, fy_label=lab, eps_normalized=e_, revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=y2["shares"][0], normalization_note=nn,
                  op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, credit_cost=r2(y2["provision"][0] / revy * 100),
                  sales_growth=r1(pct(revy0, revy)), tax_rate=round(y2["tax"][0] / y2["pretax"][0], 4),
                  tax_note=f"{lab} income taxes ${y2['tax'][0]:,.0f}M on pre-tax ${y2['pretax'][0]:,.0f}M",
                  rows=[st[x][0] for x in st] + {2009: [r09], 2010: [r10, r10b]}.get(fy, []))
        pv = {2009: V[0], 2010: V[1], 2011: V[2], 2012: V[3]}[fy]
        y0 = str(fy - 1)
        assert abs(pv["revenue_usd_b"][y0] - revy0 / 1000) < 1e-9, (q, "the year before's revenue is reclassified: encode 'restates_revenue'")
        if fy == 2009:                       # the release prints 2008 on its own adjusted basis
            assert y2["eps"][1] == NET08[2008] and pv["eps_normalized"][y0] == 3.68
            fa["restates"] = {y0: CO[2008][0]}
            fa["restates_note"] = f"FY08 ${CO[2008][0]:.2f} as the {q} release prints it, {W08} ($3.68 before; GAAP $2.44 unchanged)"
        elif fy - 1 in CO:
            assert pv["eps_normalized"][y0] == CO[fy - 1][0] and y2["eps"][1] == ANNX("K%02d" % ((fy - 1) % 100), fy - 1, "eps"), q
        else:
            assert pv["eps_normalized"][y0] == y2["eps"][1], (q, "the year before's EPS is revised: encode 'restates'")
        nv = [x for x in V if x["fy_label"] == lab][-1]          # the 10-K that follows prints the year as the release did, but for 2009's reclassification
        same = (nv["eps_normalized"][ys] == e_, nv["revenue_usd_b"][ys] == fa["revenue_usd_b"], abs(nv["diluted_shares_m"][ys] - fa["diluted_shares_m"]) < .5)
        assert same == (True, fy != 2009, True), (q, same)
        p["fy_actual"] = fa
    prints.append(p)
    byq[q] = p

# the 10-Ks' quarterly tables print each quarter's EPS as the supplements did (checked)
for k, lab in (("K09", "Net income (loss) |"), ("K10", "Continuing operations |"), ("K11", "Continuing operations |"), ("K12", "Diluted earnings from net income (c) |")):
    want = [byq[f"Q{j} {FY[k]}"]["eps_q"] for j in (4, 3, 2, 1)]
    hits = [x for x in lines(F[k]) if x.startswith(lab) and x.count("|") == 8 and cells(x)[:4] == want]
    assert len(hits) == 1, (k, want, hits)
    CHECK[F[k]].append(hits[0])

# ── outlook words: no filing guides the next quarter's or the year's revenue or EPS in a form method r2 takes ──────────────────────
G = {"K09": quote(F["K09"], "With the exception of hedging gains related to residential mortgage servicing and the BlackRock/BGI gain, we expect noninterest income "
                            "to be relatively flat in 2010 compared with 2009 levels."),
     "10Q Q1 2010": quote(FTENQ["Q1 2010"], "We expect total revenue for full year 2010 to be relatively stable with the level for full year 2009 apart from the "
                          "impact of the $1.1 billion gain we recognized in the fourth quarter of 2009 in connection with BlackRock’s acquisition of BGI."),
     "10Q Q2 2010": quote(FTENQ["Q2 2010"], "We expect total revenue for full year 2010 to be relatively consistent with the level for full year 2009 apart from "
                          "the impact of the $1.1 billion pretax gain we recognized in the fourth quarter of 2009 in connection with BlackRock’s acquisition of BGI."),
     "K10": quote(F["K10"], "we expect noninterest income in 2011 to increase in the low-to-mid single digits compared with 2010."),
     "10Q Q1 2011": quote(FTENQ["Q1 2011"], "we expect noninterest income for full year 2011 to increase in the low-to-mid single digits (in terms of "
                          "percentages) compared with 2010."),
     "10Q Q2 2011": quote(FTENQ["Q2 2011"], "Excluding the expected incremental negative impact of these two regulatory changes, we expect noninterest income for "
                          "full year 2011 to increase in the low-to-mid single digits (in terms of percentages) compared with 2010."),
     "S11": quote(FS11, "Total revenue Increase mid to high single digits"), "S12": quote(FS12, "Total revenue Increase high single digits"),
     "10Q Q2 2012": quote(FTENQ["Q2 2012"], "Looking to full year 2012, we expect noninterest income to be essentially flat and continue to see total revenue "
                          "increasing in the high single digits in percentage terms"),
     "SEP12": quote(FSEP12, "Total revenue in 2013 expected to increase when compared to 2012"),
     "10Q Q3 2012": quote(FTENQ["Q3 2012"], "Despite this decline, we expect total revenues in 2013 to exceed total revenues in 2012."),
     "K12": quote(F["K12"], "For 2013, we currently expect both noninterest income and total revenue to increase compared with 2012."),
     "10Q Q1 2013": quote(FTENQ["Q1 2013"], "For 2013, we continue to expect both full year 2013 noninterest income and total revenue to increase compared with 2012."),
     "10Q Q3 2013": quote(FTENQ["Q3 2013"], "We continue to expect both full year 2013 noninterest income and total revenue to increase compared with 2012.")}
EXREG = " (without about $400 million of regulatory limits on fees)"
quote(F["K10"], "Excluding the expected incremental negative impact of two aspects of anticipated regulatory changes on fees related to Regulation E and interchange "
                "rates of approximately $400 million in 2011")
quote(FTENQ["Q1 2011"], "Excluding the expected incremental negative impact of two aspects of anticipated regulatory changes on fees related to Regulation E and "
                        "interchange rates of approximately $400 million for full year 2011")
outlook_words = []
for key, period, extra in (("K09", 2010, ""), ("10Q Q1 2010", 2010, ""), ("10Q Q2 2010", 2010, ""), ("K10", 2011, EXREG), ("10Q Q1 2011", 2011, EXREG),
                           ("10Q Q2 2011", 2011, ""), ("S11", 2012, ""), ("S12", 2012, ""), ("10Q Q2 2012", 2012, ""), ("SEP12", 2013, ""),
                           ("10Q Q3 2012", 2013, ""), ("K12", 2013, ""), ("10Q Q1 2013", 2013, ""), ("10Q Q3 2013", 2013, "")):
    d = SRC[S[key]]["published"]
    what = (f"the FY20{key[1:]} 10-K" if key[0] == "K" else f"the 10-Q of {d}" if key[:3] == "10Q" else f"the slides of {d} on {period}")
    kind = "a component in words" if "total revenue" not in G[key].lower() else "words, no figure"
    outlook_words.append(dict(published=d, source=S[key], period=f"FY {period}", text=f"{what}: '{G[key]}'{extra} ({kind})"))

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
D1 = quote(FNEWS["Q1 2011"], "In April 2011, the PNC Board of Directors declared a quarterly cash dividend on common stock of 35 cents per share, an increase of 25 "
                             "cents per share, or 250%, from the prior quarterly dividend of 10 cents per share.")
D2 = quote(FNEWS["Q1 2012"], "On April 5, 2012 the PNC board of directors raised the quarterly cash dividend on common stock to 40 cents per share, an increase of 5 "
                             "cents per share, or 14 percent.")
D3 = quote(FNEWS["Q1 2013"], "On April 4, 2013, the PNC board of directors raised the quarterly cash dividend on common stock to 44 cents per share, an increase of 4 "
                             "cents per share, or 10 percent.")
DIVS = [dict(published=SRC[S[q]]["published"], quarterly=x, source=S[q], note=f"${x:.2f} a quarter: '{t}' ({q} release)")
        for q, x, t in (("Q1 2011", .35, D1), ("Q1 2012", .40, D2), ("Q1 2013", .44, D3))]
for q, c in (("Q4 2009", "10"), ("Q1 2010", "10"), ("Q2 2010", "10"), ("Q3 2010", "10"), ("Q4 2010", "10"), ("Q2 2011", "35"), ("Q2 2012", "40"),
             ("Q3 2012", "40"), ("Q4 2012", "40")):            # the releases between repeat the rate in force
    quote(FNEWS[q], f"The PNC board of directors recently declared a quarterly common stock cash dividend of {c} cents per share")
for q, c in (("Q3 2011", "35"), ("Q4 2011", "35"), ("Q2 2013", "44")):
    quote(FNEWS[q], f"The PNC board of directors declared a quarterly common stock cash dividend of {c} cents per share")
quote(FNEWS["Q3 2013"], "On October 3, 2013, the PNC board of directors declared a quarterly common stock cash dividend of 44 cents per share")

# ── the priced share: Yahoo's closes against the 10-Ks' price tables for 2008-2012 (asserted) ────────────────────────────────
PX = {}
_q = chart["indicators"]["quote"][0]
for t, h_, l_, c_ in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]):
    if c_ is not None:
        PX[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
proof, off_px = 0, []
for k in sorted(K):
    L = lines(F[k])
    ip = first(F[k], r"^High \| Low \| Close \| Cash ?DividendsDeclared$")
    for y in (FY[k], FY[k] - 1):
        i = [i for i in range(ip, ip + 16) if L[i] == f"{y} Quarter"][0]
        for j, name in enumerate(("First", "Second", "Third", "Fourth")):
            r = L[i + 1 + j]
            assert r.startswith(name + " |"), (k, y, r)
            CHECK[F[k]].append(r)
            ds = sorted(d for d in PX if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == j)
            got = (max(PX[d][0] for d in ds), min(PX[d][1] for d in ds), PX[ds[-1]][2])
            for a, b in zip(got, cells(r)[:3]):
                proof += abs(a - b) <= 0.011
                if abs(a - b) > 0.011:
                    off_px.append((k, y, name, round(a, 2), b))

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["outlook_words"] += outlook_words
print("prices off:", off_px)
f["price_basis"] += f" The FY2009-FY2012 10-Ks' tables (the quarterly high, low and close of 2008-2012) match it too: {proof} more printed prices."
assert f["_doc"].count("generated by retro/generators/pnc/gen_pnc.py") == 1
f["_doc"] = f["_doc"].replace("generated by retro/generators/pnc/gen_pnc.py", "generated by retro/generators/pnc/gen_pnc.py and gen_pnc_1013.py (2010-2013)")
# every earlier fact is unchanged
for key, val in old.items():
    if key in ("_doc", "price_basis"):
        continue
    new = f[key]
    if isinstance(val, list):
        assert new[:len(val)] == val, key
    elif key == "sources":
        assert {i: new[i] for i in val} == val, key
    else:
        assert new == val, key
out = A.out or os.path.join(REPO, "retro", "facts", "PNC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_pnc_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "printed prices matched")
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
assert [x[:2] for x in SEAMS] == [("Q2 2010", "Total nonperforming assets"), ("Q1 2012", "Total nonperforming assets")], SEAMS
for x in SEAMS:
    print("10-Q row differs from the supplement's:", *x)
for x in moved:
    print("year-ago column differs from the first print:", *x)
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
