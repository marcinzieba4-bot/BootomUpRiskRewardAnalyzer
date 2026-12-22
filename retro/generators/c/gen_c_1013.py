#!/usr/bin/env python3
"""Extend retro/facts/C.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_c.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2013-12-31 are read.
Run (the downloads, CIK 831001):

    edgar.py index 831001 <dir>
    edgar.py fetch 831001 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-Q
    edgar.py fetch 831001 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K --acc <every 8-K with an item besides 9.01, 5.02 and
                                                                                     5.03 alone>

    python3 -I retro/generators/c/gen_c_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/C.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_c_1013.json

--facts-in is the 2008-2009 sheet gen_c.py writes (default: retro/facts/C.json, which must then hold 2008-2009 only). A year no
2010-2013 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest filing that
reports it, as gen_c.py does). Later ranges extend this with a sibling (gen_c_1417.py appending to the sheet this writes).

The earnings releases are read from their financial data supplements (exhibit 99.2), whose quarterly columns change layout: to Q1 2012
they run from the first quarter of the prior year (five to eight quarters), from Q2 2012 they are the latest five quarters; each print's
columns are found from the page's own header (the quarter and year labels above the row), never by position alone.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/C.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/C.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_c_1013.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 831001
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("C")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "C.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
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


def merged(r):
    """A rows-format line with a figure split over two cells joined back ('(4 | )%' -> '(4)%', '12.9 | %*' -> '12.9%*')."""
    r = re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", r)
    return re.sub(r"(\d)\s*\|\s*%", r"\1%", r)


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").strip()
    t = re.sub(r"(\s*\(\d\))+$", "", t)                  # a footnote mark after a figure
    if t in ("—", "-", "–", "--"):
        return 0.0
    if not re.fullmatch(r"\(?-?\d*\.?\d+\)?", t):
        raise ValueError(tok)
    neg = t.startswith("(") and t.endswith(")")
    v = float(t.strip("()"))
    return -v if neg else v


def cells(r):
    out = []
    for t in merged(r).split("|")[1:]:
        try:
            out.append(num(t))
        except ValueError:
            out.append(None)
    return out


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
    assert START <= d <= CUT, acc
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next_tday(d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return d, f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


URL = lambda acc, fn: f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}"
HTM = lambda path: os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm")
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
mm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
ep = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── filings ─────────────────────────────────────────────────────────────────────────────────────────────
K = {"K09": "0001206774-10-000406", "K10": "0001206774-11-000316", "K11": "0001206774-12-000799", "K12": "0001206774-13-000852"}
FY = {"K09": 2009, "K10": 2010, "K11": 2011, "K12": 2012}
F = {k: doc_like(a, "10-K__") for k, a in K.items()}
# the 8-K of 2013-08-30 revises the FY2012 10-K's financial statements for Credicard in discontinued operations (a vintage of its own,
# the MSFT recast rule and the C 2008-2009 encoding: revenue, pre-tax income and EPS from continuing operations change)
R = {"K12R": ("0001104659-13-067493", 2012, "Credicard")}
FR = {k: doc_like(a, "EX-99.01__") for k, (a, y, b) in R.items()}
REL = {"Q4 2009": "0001104659-10-001969", "Q1 2010": "0001104659-10-020186", "Q2 2010": "0001104659-10-038273",
       "Q3 2010": "0001104659-10-052586", "Q4 2010": "0001104659-11-001741", "Q1 2011": "0001104659-11-020489",
       "Q2 2011": "0001104659-11-039183", "Q3 2011": "0001104659-11-056259", "Q4 2011": "0001104659-12-002210",
       "Q1 2012": "0001104659-12-025434", "Q2 2012": "0001104659-12-049001", "Q3 2012": "0001104659-12-069023",
       "Q4 2012": "0001104659-13-003060", "Q1 2013": "0001104659-13-029154", "Q2 2013": "0001104659-13-054346",
       "Q3 2013": "0001104659-13-075535"}
TENQ = {"Q1 2010": "0001047469-10-004978", "Q2 2010": "0001047469-10-007153", "Q3 2010": "0001047469-10-009274",
        "Q1 2011": "0001047469-11-004635", "Q2 2011": "0001047469-11-007016", "Q3 2011": "0001047469-11-009017",
        "Q1 2012": "0001047469-12-005382", "Q2 2012": "0001047469-12-007741", "Q3 2012": "0001047469-12-010096",
        "Q1 2013": "0001047469-13-005492", "Q2 2013": "0001047469-13-008011", "Q3 2013": "0001047469-13-010160"}
FSUP = {q: doc_like(a, "EX-99.2__") for q, a in REL.items()}
FPR = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
QADJ = "0001144204-12-007036"          # 8-K (Items 2.02, 8.01) of 2012-02-09: the fourth quarter and full year 2011 adjusted
SPLIT_ANN, SPLIT_EFF = "0001144204-11-016019", "0001193125-11-131957"
SEG8K = {"0001104659-10-035640": "2010-06-25", "0001047469-12-006346": "2012-05-25", "0001104659-13-042872": "2013-05-17"}
CCAR13 = "0001144204-13-015143"

# ── sources, numbered in publication order from C29 ─────────────────────────────────────────────────────────
SRC, S, items = {}, {}, []
for q, a in REL.items():
    items.append((q, a, f"Citigroup {q} earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)", HTM(FSUP[q]),
                  f"{q}: the statement of income, the balance sheet loans, the non-accrual loans and the Tier 1 ratio by quarter"
                  + ("; the full year's actuals" if q.startswith("Q4") else "")))
for k, a in K.items():
    y = FY[k]
    items.append((k, a, f"Citigroup Inc. FY{y} 10-K", HTM(F[k]),
                  f"the five-year summary ({y - 4}-{y}), the EPS note's diluted shares ({y - 2}-{y}) and the selected quarterly financial "
                  f"data: the FY{y % 100:02d} history vintage; the business, risk factor and listing sentences"))
items.append(("K12R", R["K12R"][0], "Citigroup Inc. 8-K (Item 8.01) of 2013-08-30: the FY2012 10-K's financial statements with Credicard "
              "in discontinued operations", HTM(FR["K12R"]), "the five-year summary (2008-2012) and EPS note as revised: the FY12 vintage as "
              "revised"))
items.append(("QADJ", QADJ, "Citigroup Inc. 8-K (Items 2.02 and 8.01) of 2012-02-09: fourth quarter and full year 2011 results adjusted for "
              "the mortgage settlement", HTM(doc_like(QADJ, "8-K__")), "FY2011 as reported on January 17, 2012 and as adjusted"))
items.append(("SPLIT", SPLIT_EFF, "Citigroup Inc. 8-K (Items 3.03, 5.03 and 8.01) of 2011-05-09: the 1-for-10 reverse stock split effected",
              HTM(doc_like(SPLIT_EFF, "EX-99.1__")), "the 1-for-10 reverse stock split, effective after the close on May 6, 2011; "
              "split-adjusted trading from May 9, 2011"))
items.append(("SPLITANN", SPLIT_ANN, "Citigroup Inc. 8-K (Item 8.01) of 2011-03-21: reverse stock split announced",
              HTM(doc_like(SPLIT_ANN, "EX-99.1__")), "the 1-for-10 reverse stock split announced; the intention to reinstate a $0.01 "
              "quarterly dividend"))
items.append(("DIVQ", TENQ["Q2 2011"], "Citigroup Inc. Q2 2011 10-Q", HTM(FTENQ["Q2 2011"]),
              "the quarterly common stock dividend of $0.01 a share, reinstated in the second quarter of 2011"))
items.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1], x[0]))
n0 = max(int(k[1:]) for k in old["sources"]) + 1
for i, (key, acc, title, fn, supports) in enumerate(items, start=n0):
    p, filed = published(acc)
    sid = f"C{i}"
    SRC[sid] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    S[key] = sid
PUB = lambda key: SRC[S[key]]["published"]

# ── annual: the five-year summary and the EPS note ─────────────────────────────────────────────────────────
YEARRX = re.compile(r"\b(19|20)\d\d\b")


def rrow(path, rx, start, stop, n):
    """The first line in [start, stop) matching regex rx (at the start, case-insensitive) with at least n numbers in its first n
    cells; returns (row, the first n values)."""
    L = lines(path)
    for i in range(start, stop):
        if re.match(rx, L[i], re.I):
            v = cells(L[i])[:n]
            if len(v) == n and None not in v:
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v
    raise AssertionError((path, rx, start, stop))


def summary(fp, y):
    """A five-year summary of selected financial data: measure -> (row, {year: value})."""
    L = lines(fp)
    i0 = [i for i, x in enumerate(L) if x.upper().startswith("FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA")
          and any(len(YEARRX.findall(L[j])) >= 5 for j in range(i + 1, min(i + 4, len(L))))][0]
    ih = [j for j in range(i0 + 1, i0 + 4) if len(YEARRX.findall(L[j])) >= 5][0]
    ys = [int(m.group(0)) for m in YEARRX.finditer(L[ih])][:5]
    assert ys == list(range(y, y - 5, -1)), (fp, ys)
    spec = {"nii": r"net interest revenue \|", "nonint": r"non-interest revenue \|", "rev": r"revenues, net of interest expense \|",
            "opex": r"operating expenses \|", "prov": r"provisions for credit losses and for benefits and claims \|",
            "pretax": r"income \(loss\) from continuing operations before income taxes \|", "tax": r"income taxes \(benefits\) \|"}
    out = {m: rrow(fp, rx, ih, ih + 15, 5) for m, rx in spec.items()}
    idl = [j for j in range(ih, ih + 60) if re.match(r"diluted( ?\(\d\))*:?$", L[j], re.I)][0]
    out["eps"] = rrow(fp, r"income \(loss\) from continuing operations \|", idl, idl + 2, 5)
    res = {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}
    for z in ys:            # the components add to the total, and the pre-tax line to its parts (checked)
        assert abs(res["nii"][1][z] + res["nonint"][1][z] - res["rev"][1][z]) < 1.5, (fp, z)
        assert abs(res["rev"][1][z] - res["opex"][1][z] - res["prov"][1][z] - res["pretax"][1][z]) < 1.5, (fp, z)
    return res


def eps_note_shares(fp, y):
    """The EPS note's adjusted weighted average diluted shares (three years)."""
    for x in lines(fp):
        if re.match(r"adjusted weighted(-| )average common shares outstanding( applicable to diluted EPS| \(\d\) \|)", x, re.I):
            v = cells(x)[:3]
            if None not in v and len(v) == 3 and all(z > 1000 for z in v):
                CHECK.setdefault(fp, []).append(x)
                return x, dict(zip([y, y - 1, y - 2], v))
    raise AssertionError((fp, "shares"))


ANN = {k: dict(summary=summary(F[k], FY[k]), shares=eps_note_shares(F[k], FY[k])) for k in K}
FR2 = {"K12R": doc_like(R["K12R"][0], "EX-99.02__")}            # the recast's statements (the shares are in its statement of income)
ANN["K12R"] = dict(summary=summary(FR["K12R"], 2012), shares=eps_note_shares(FR2["K12R"], 2012))
PUBK = {k: PUB(k) for k in ANN}

# the business, risk factor and listing sentences, each 10-K's own
DIVERS = ("Citigroup is a global diversified financial services holding company whose businesses provide consumers, corporations, "
          "governments and institutions with a broad range of financial products and services")
ECON = {"K09": "The economic recession and disruptions in the global financial markets have adversely affected, and may continue to "
               "adversely affect, Citigroup’s business and results of operations.",
        "K10": "The continued uncertainty relating to the sustainability and pace of economic recovery has adversely affected, and may "
               "continue to adversely affect, Citigroup’s businesses and results of operations.",
        "K11": "The continued uncertainty relating to the sustainability and pace of economic recovery and market volatility has adversely "
               "affected, and may continue to adversely affect, certain of Citi’s businesses, particularly S&B and the U.S. mortgage "
               "businesses within Citi Holdings – Local Consumer Lending.",
        "K12": "Lower or negative growth in these or other emerging market economies could make execution of Citi’s global strategy more "
               "challenging and could adversely affect Citi’s results of operations."}
LIST = "Citigroup common stock is listed on the NYSE under the ticker symbol “C”"
for k in K:
    quote(F[k], DIVERS)
    quote(F[k], ECON[k])
    quote(F[k], LIST)
    txt = norm(" ".join(lines(F[k])))
    # each 10-K's only form of the word is the countercyclical capital buffer (FY2010-FY2012; none in FY2009), and no 10-K of the
    # period contains the word cloud (asserted)
    uses = [m.group(0).lower() for m in re.finditer(r"\w*cyclical\w*", txt, re.I)]
    assert all(u == "countercyclical" for u in uses), (k, uses)
    assert (len(uses) == 0) == (k == "K09"), (k, uses)
    assert not re.search(r"cloud", txt, re.I), k
CYC = {"K09": "the word is not in it",
       "K10": "its only form of the word is the 'countercyclical' capital buffer",
       "K11": "its only form of the word is the 'countercyclical' capital buffer",
       "K12": "its only form of the word is the 'countercyclical' capital buffer"}
CNTC = {k: [x for x in re.findall(r"[^.|]*countercyclical[^.|]*", norm(" ".join(lines(F[k]))), re.I)][:1] for k in ("K10", "K11", "K12")}
for k, v in CNTC.items():
    quote(F[k], v[0].strip())
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and does not call the business cyclical ({cyc}), a cycle in the \"why\", not "
       "the company's own label (the JPM, WFC, SCHW, LOW and SHW reading); no theme in taxonomy_eras.json is live for a bank holding "
       "company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP "
       "obesity rule)")
# the FY2012 one-offs the Q4 2012 release lists, under the AAPL FY2002 test (each vintage names only what its own date allows)
ONEOFF12 = quote(FPR["Q4 2012"], "Citigroup’s full year 2012 results also included a loss of $4.6 billion ($2.9 billion after-tax) related "
                                 "to the sale of minority investments")
REPO12 = quote(FPR["Q4 2012"], "Fourth quarter 2012 results also included the previously announced $1.0 billion of repositioning charges "
                               "($653 million after-tax)")
CVA = quote(FPR["Q4 2011"], "Full year CVA/DVA in 2011 was $1.8 billion compared to $(469) million in 2010.")
CVA10 = quote(FPR["Q4 2010"], "FOURTH QUARTER INCLUDED NEGATIVE CVA OF $1.1 BILLION PRE-TAX DUE TO CITI CREDIT SPREADS TIGHTENING")
TARP09 = quote(FPR["Q4 2009"], "Excluding the $6.2 billion after-tax loss associated with TARP repayment and exiting the loss-sharing "
                               "agreement, the fourth quarter net loss was $1.4 billion or $0.06 per share.")
NORM0 = ("diluted EPS from income from continuing operations, each year from the latest filing that reports it, GAAP; a loss year has no "
         "P/E and is excluded, the latest one with its days out of the P/E window and an earlier one a gap (the MU and NEM rule)")
NORMS = {
    "K09": NORM0 + ("; no filing publishes a year excluding only one-offs: the Q4 2009 release gives the quarter without the TARP repayment "
                    "and the loss-sharing exit ('" + TARP09 + "'), not the year, which is a loss either way"),
    "K10": NORM0 + ("; no filing publishes a year excluding only one-offs, and no year meets the AAPL FY2002 test; the credit valuation "
                    "adjustment is a mark recorded every quarter, in revenue as published ('" + CVA10 + "', Q4 2010 release)"),
    "K11": NORM0 + ("; the releases' figures excluding CVA/DVA (the credit and debt valuation adjustments, marks recorded every quarter: '"
                    + CVA + "', Q4 2011 release) also remove a recurring item, so none excludes only one-offs and none is used (the NEE "
                    "and PEP 2008 core rule); no year meets the AAPL FY2002 test"),
}
NORMS["K12"] = NORMS["K11"] + (" (2012's listed one-offs, '" + ONEOFF12 + "' and '" + REPO12 + "', against $7.5 billion of net income, "
                               "Q4 2012 release)")
NORMS["K12R"] = NORMS["K12"]


def vintage(k, prev):
    """A history vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no
    2010-2013 filing reports keeps the previous vintage's figure, source and date)."""
    y, by = (FY[k] if k in K else R[k][1]), PUBK[k]
    years = [str(z) for z in range(y - 9, y + 1)]
    sm, (shrow, shv) = ANN[k]["summary"], ANN[k]["shares"]
    eps, rev, sh, eps_src, eps_pub, sh_src, sh_pub = {}, {}, {}, {}, {}, {}, {}
    for z in years:
        if int(z) in sm["eps"][1]:
            eps[z], eps_src[z], eps_pub[z] = sm["eps"][1][int(z)], S[k], by
            rev[z] = round(sm["rev"][1][int(z)] / 1000, 3)
        else:
            assert z in prev["eps_normalized"], (k, z)
            eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            rev[z] = prev["revenue_usd_b"][z]
            assert prev["revenue_sources"][z] == prev["eps_sources"][z]
        if int(z) in shv:
            sh[z], sh_src[z], sh_pub[z] = shv[int(z)], S[k], by
        else:
            sh[z], sh_src[z], sh_pub[z] = prev["diluted_shares_m"][z], prev["shares_sources"][z], prev["shares_published"][z]
    used = [s for s in dict.fromkeys(list(eps_src.values()) + list(sh_src.values())) if s != S[k]]
    used.sort(key=lambda s: int(s[1:]))
    wk = "K12" if k == "K12R" else k
    lab = f"FY{y % 100:02d}"
    rev_y, pre, tax, prov = (sm[m][1][y] for m in ("rev", "pretax", "tax", "prov"))
    margin = r2(pre / rev_y * 100)
    nii, nonint = sm["nii"][1], sm["nonint"][1]
    groups = [["Net interest revenue", round(nii[y] / 1000, 3), r1(pct(nii[y - 1], nii[y]))],
              ["Non-interest revenues", round(nonint[y] / 1000, 3), r1(pct(nonint[y - 1], nonint[y]))]]
    groups.sort(key=lambda g: -g[1])
    why = (f"'{DIVERS}.' (FY{FY[wk]} 10-K, the company) '{ECON[wk]}' (FY{FY[wk]} 10-K, risk factors); "
           + DUR.format(cyc=CYC[wk]))
    excluded = {}
    for z in years:                            # every loss year: reported, but out of the EPS history (the F, MU and CRM loss rule)
        if eps[z] < 0:
            excluded[z] = (f"a loss ({ep(eps[z])} diluted from continuing operations, source {eps_src[z]}): no P/E, so it is excluded"
                           + (", as the latest year, its days out of the P/E window (the NKE FY2018 and XOM FY2020 rules)" if z == str(y)
                              else ", a gap: its days leave the P/E window and EPS growth is measured only between years in the history "
                                   "(the MU and NEM rule)"))
    for z in excluded:
        eps.pop(z)
    tlabel = "income tax benefit" if tax < 0 else "income taxes"
    rows = [sm[m][0] for m in ("rev", "opex", "prov", "pretax", "tax", "eps", "nii", "nonint")] + [shrow]
    v = dict(
        published=by, sources=[S[k]] + ([S[wk]] if wk != k else []) + [s for s in used if s not in (S[k], S[wk])], fy_label=lab,
        kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded=excluded, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=dict(eps_src), diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin,
        prev_fy_op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_credit_cost=r2(prov / rev_y * 100),
        prev_fy_sales_growth=r1(pct(sm["rev"][1][y - 1], rev_y)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab} {tlabel} {mm(abs(tax))} on pre-tax {mm(pre)}",
        dividend_annual=0.0, dividend_note=None,
        business_line="bank holding company: global consumer banking and cards, securities and banking, transaction services, wealth management",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest revenue, non-interest revenues; {lab} growth)",
        company="Citigroup Inc.", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=NORMS[k],
        cloud_note=f"the FY{FY[wk]} 10-K does not contain the word cloud (asserted), so it names cloud computing neither as a threat to "
                   "nor as a business of the company")
    if k in R:
        v["normalization"] += (f"; the 8-K of 2013-08-30 revises the FY{R[k][1]} 10-K's financial statements for {R[k][2]} in "
                               f"discontinued operations (revenue, pre-tax income and EPS from continuing operations change): "
                               f"{R[k][1] - 4}-{R[k][1]} from it, earlier years from the latest filing that reports them")
    return v


newV, prev = [], old["history_vintages"][-1]
for k in ("K09", "K10", "K11", "K12", "K12R"):
    v = vintage(k, prev)
    newV.append(v)
    prev = v
assert [v["published"] for v in newV] == sorted(v["published"] for v in newV)
f["history_vintages"] = old["history_vintages"] + newV

# ── prints: each financial data supplement's quarterly columns, located by the page header ───────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def header(fp, i):
    """The quarter header above row i: [(q, year)] of the quarterly columns, and the year-line tokens (to find the full-year columns)."""
    L = lines(fp)
    for j in range(i - 1, max(i - 60, 0), -1):
        toks = [t.strip() for t in L[j].split("|")]
        qs = []
        for t in toks:              # '1Q' (the statements) or 'March 31,' (the balance sheet pages)
            mq = re.fullmatch(r"([1-4])Q", t) or re.fullmatch(r"(March 31|June 30|September 30|December 31),?", t)
            if not mq:
                break
            qs.append(int(t[0]) if t[1] == "Q" else {"March 31": 1, "June 30": 2, "September 30": 3, "December 31": 4}[mq.group(1)])
        if len(qs) >= 5:
            yt = [t.strip() for t in L[j + 1].split("|")]
            ys = [int(re.match(r"\d{4}", t).group(0)) for t in yt[:len(qs)]]
            return list(zip(qs, ys)), yt
    raise AssertionError((fp, i))


def qcols(fp, rx, start=0, stop=None, want=None):
    """The first row matching rx after `start`: (row, {(q, year): value}, values after the quarter columns, the header's year line)."""
    L = lines(fp)
    stop = len(L) if stop is None else stop
    # a label printed over two lines ('Income from Continuing Operations before' / 'Income Taxes | ...', Q3 2012) is joined
    txt = lambda j: L[j] if "|" in L[j] or j + 1 >= len(L) else L[j] + " " + L[j + 1]
    i = [j for j in range(start, stop) if re.match(rx, txt(j))][0]
    hd, yt = header(fp, i)
    row = txt(i)
    c = cells(row)
    vals = c[:len(hd)]
    assert None not in vals, (fp, row)
    CHECK.setdefault(fp, []).append(row)
    return row, dict(zip(hd, vals)), c, yt, i


def fy_pair(c, yt, fy):
    """The full-year columns of a Q4 supplement row: (prior year, current year), located by the year line's labels after the quarters."""
    j = [k for k, t in enumerate(yt) if t == str(fy - 1) and k + 1 < len(yt) and yt[k + 1] == str(fy) and k >= 5][-1]
    return c[j], c[j + 1]


def tenq_check(q, raw, eps_q):
    """The 10-Q's statement of income for the quarter (the first column of its three-months statement) against the release; returns the
    differences."""
    fq = FTENQ[q]
    L = lines(fq)
    h = first(fq, r"^CONSOLIDATED STATEMENT OF INCOME")
    out = {}
    for m, rx, v in (("revenue", r"Total revenues, net of interest expense \|", raw["revenue_m"]),
                     ("provision", r"Total provisions for credit losses and for benefits and claims \|", raw["provision_m"]),
                     ("expense", r"Total operating expenses \|", raw["expense_m"]),
                     ("pretax", r"Income (\(loss\) )?from continuing operations before income taxes \|", raw["pretax_m"])):
        row = [x for x in L[h:h + 120] if re.match(rx, x, re.I)][0]
        if cells(row)[0] != v:
            out[m] = (cells(row)[0], v)
    return out


NOTES = {
    "Q4 2009": ("the quarter's revenues include the loss on exiting the loss-sharing agreement with the U.S. government and its EPS the TARP "
                "repayment; the release gives the quarter without them, never the year, and the year is a loss either way, so EPS stays "
                "GAAP and the revenue the signals score is as published", [TARP09]),
    "Q4 2010": ("the quarter's revenues include a negative credit valuation adjustment, a mark recorded every quarter, as published",
                [CVA10]),
    "Q2 2011": ("per-share figures from this release are after the 1-for-10 reverse stock split of May 6, 2011, as published",
                ["Earnings per share, book value per share and tangible book value per share, each as used throughout this release, "
                 "reflect Citigroup’s 1-for-10 reverse stock split, which was effective May 6, 2011."]),
    "Q4 2011": ("revenues include CVA/DVA, marks recorded every quarter, as published", [CVA]),
    "Q3 2012": ("the quarter's revenues include the loss on the Morgan Stanley Smith Barney joint venture interest and CVA/DVA, as "
                "published; EPS is GAAP", []),
    "Q4 2012": ("the year includes the loss on minority investments, the repositioning charges and a tax benefit, all under the AAPL FY2002 "
                "test; revenues include CVA/DVA, as published", [ONEOFF12]),
    "Q2 2013": ("Credicard is in discontinued operations from this release, both columns as the release prints them", []),
}
MSSB = quote(FPR["Q3 2012"], "Morgan Stanley Smith Barney")
prints = []
for q, fp in FSUP.items():
    qn, fy = int(q[1]), int(q[3:])
    L = lines(fp)
    i0 = [j for j, x in enumerate(L) if x.startswith("Total revenues, net of interest expense |")][0]
    st = {m: qcols(fp, rx, i0, i0 + 40) for m, rx in (
        ("rev", r"Total revenues, net of interest expense \|"),
        ("prov", r"Total provisions for credit losses and for benefits and claims \|"),
        ("opex", r"Total operating expenses \|"),
        ("pretax", r"Income (\(Loss\) )?from Continuing Operations before Income Taxes \|"),
        ("tax", r"Provision \(benefits\) for income taxes \|"))}
    idl = [j for j, x in enumerate(L) if x.startswith("Diluted Earnings Per Share")][0]
    st["eps"] = qcols(fp, r"Income (\(Loss\) )?from Continuing Operations( \(\d\))* \|", idl, idl + 2)
    st["shares"] = qcols(fp, r"Average Diluted \|", idl, idl + 12)
    st["loans"] = qcols(fp, r"Loans, net of unearned income \|")
    ina = [j for j, x in enumerate(L) if x.startswith("Non-Accrual Assets (NAA)")][0]
    st["corp"] = qcols(fp, r"Corporate Non-Accrual Loans \|", ina, ina + 3)
    st["cons"] = qcols(fp, r"Consumer Non-Accrual (Basis )?Loans \|", ina, ina + 4)
    st["nal"] = qcols(fp, r"Non-Accrual Loans \(NAL\) \|", ina, ina + 5)
    tr = [x for x in L if x.startswith("Tier 1 Capital Ratio |")][0]
    itr = L.index(tr)
    hd, _ = header(fp, itr)
    tier = dict(zip(hd, [float(c) for c in re.findall(r"(\d+\.\d+)", tr)]))
    CHECK.setdefault(fp, []).append(tr)
    cur, ago = (qn, fy), (qn, fy - 1)
    prv = (qn - 1, fy) if qn > 1 else (4, fy - 1)
    v = {m: x[1] for m, x in st.items()}
    for z in (cur, ago):
        assert abs(v["corp"][z] + v["cons"][z] - v["nal"][z]) < 1.5, (q, z)          # the two rows add to the total (checked)
        assert abs(v["rev"][z] - v["prov"][z] - v["opex"][z] - v["pretax"][z]) < 1.5, (q, z)
    raw = dict(revenue_m=v["rev"][cur], revenue_prior_m=v["rev"][ago], revenue_prev_q_m=v["rev"][prv],
               provision_m=v["prov"][cur], provision_prior_m=v["prov"][ago], expense_m=v["opex"][cur], expense_prior_m=v["opex"][ago],
               pretax_m=v["pretax"][cur], pretax_prior_m=v["pretax"][ago], npa_m=v["nal"][cur], npa_prior_m=v["nal"][ago],
               loans_m=v["loans"][cur], loans_prior_m=v["loans"][ago])
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    d = dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
             credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
             expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
             expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
             npa_pct=r1(pct(raw["npa_prior_m"], raw["npa_m"])), loans_pct=r1(pct(raw["loans_prior_m"], raw["loans_m"])),
             npa_gap_pp=r1(pct(raw["npa_prior_m"], raw["npa_m"]) - pct(raw["loans_prior_m"], raw["loans_m"])))
    if q in TENQ:
        diffs = tenq_check(q, raw, v["eps"][cur])
        assert not diffs, (q, diffs)            # every 10-Q's quarter matches its release on the statement rows (checked)
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    rel_date = dt.date.fromisoformat(pub)
    rel = f"{rel_date:%b} {rel_date.day}"
    assert "before the open" in filed, (q, filed)
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **d, eps_q=v["eps"][cur], eps_q_prior=v["eps"][ago],
             diluted_shares_m=v["shares"][cur], tier1=tier[cur], npa_b=round(raw["npa_m"] / 1000, 3), sales_b=round(raw["revenue_m"] / 1000, 3),
             release=rel, release_time=f"before the open on {rel}: 8-K {filed}", period_end=f"{fy}-{PE[qn]}",
             rows=dict(revenue=st["rev"][0], provision=st["prov"][0], expense=st["opex"][0], pretax=st["pretax"][0], eps=st["eps"][0],
                       shares=st["shares"][0], loans=st["loans"][0], npa_corporate=st["corp"][0], npa_consumer=st["cons"][0],
                       npa_total=st["nal"][0], tier1=tr))
    p["sales_note"] = (f"revenues, net of interest expense ${raw['revenue_m']:,.0f}M vs ${raw['revenue_prior_m']:,.0f}M a year earlier, "
                       f"${raw['revenue_prev_q_m']:,.0f}M the quarter before")
    p["credit_note"] = (f"provisions for credit losses and for benefits and claims ${raw['provision_m']:,.0f}M vs "
                        f"${raw['provision_prior_m']:,.0f}M; non-accrual loans ${raw['npa_m']:,.0f}M vs ${raw['npa_prior_m']:,.0f}M a year "
                        f"earlier; loans ${raw['loans_m']:,.0f}M vs ${raw['loans_prior_m']:,.0f}M")
    p["eps_note"] = f"diluted EPS from continuing operations {ep(p['eps_q'])} vs {ep(p['eps_q_prior'])}, GAAP"
    p["shares_note"] = (f"diluted shares {p['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p['tier1']:.2f}%; operating expenses "
                        f"${raw['expense_m']:,.0f}M vs ${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(FPR[q], x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        fyv = {m: fy_pair(st[m][2], st[m][3], fy) for m in ("rev", "prov", "pretax", "tax", "eps", "shares")}
        rv0, rv = fyv["rev"]
        pre, tax, prov, eps, sh = fyv["pretax"][1], fyv["tax"][1], fyv["prov"][1], fyv["eps"][1], fyv["shares"][1]
        lab = f"FY{fy % 100:02d}"
        m_ = r2(pre / rv * 100)
        fa = dict(fy=fy, fy_label=lab, eps_normalized=eps, revenue_usd_b=round(rv / 1000, 3), diluted_shares_m=sh,
                  normalization_note=f"{lab} {ep(eps)}, diluted EPS from continuing operations, GAAP ({q} release)",
                  op_margin=m_, op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  pretax_margin=m_, pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  credit_cost=r2(prov / rv * 100), sales_growth=r1(pct(rv0, rv)), tax_rate=round(tax / pre, 4),
                  tax_note=f"{lab} {'income tax benefit' if tax < 0 else 'income taxes'} {mm(abs(tax))} on pre-tax {mm(pre)}",
                  rows=[st[m][0] for m in ("rev", "prov", "pretax", "tax", "eps", "shares")])
        if eps < 0:
            fa["eps_normalized"] = None
            fa["excluded_note"] = (f"a loss ({ep(eps)} diluted from continuing operations, the {q} release): no P/E, so it is excluded as the "
                                   "latest year, its days out of the P/E window (the NKE FY2018 and XOM FY2020 rules)")
            fa["normalization_note"] = f"{lab} excluded: {fa['excluded_note']}"
        # the year before as this release prints it, against the vintage in force (on the release's share basis): a year a release
        # republishes on a new basis restates it from the release until the next 10-K ('restates', the CB and LMT encoding)
        vin = [x for x in f["history_vintages"] if x["published"] <= pub][-1]
        e0, r0 = fyv["eps"][0], fyv["rev"][0]
        y0 = str(fy - 1)
        basis = 10.0 if (vin["eps_published"][y0] < "2011-05-09" <= pub) else 1.0        # the 1-for-10 reverse split between them
        held = vin["eps_normalized"].get(y0)
        if held is None:
            assert e0 < 0 and y0 in vin["eps_excluded"], (q, e0)
        elif round(held * basis, 2) != e0:
            fa["restates"] = {y0: e0}
            fa["restates_note"] = (f"FY{(fy - 1) % 100:02d} {ep(e0)} as the {q} release prints it after the 1-for-10 reverse stock split "
                                   f"(the vintage's {ep(held)} before it: a rounding of the same year, the release's figure in force until "
                                   "the next 10-K)")
        assert abs(vin["revenue_usd_b"][y0] - r0 / 1000) < 0.0006, (q, vin["revenue_usd_b"][y0], r0)
        p["fy_actual"] = fa
    prints.append(p)
PR = {p["quarter"]: p for p in prints}
print("note: MSSB named in the Q3 2012 release:", MSSB)

# ── each 10-K's selected quarterly financial data against its Q4 release: a quarter the 10-K prints differently takes the 10-K's
#    figures from its date ('restated', the JPM encoding: a quarter from the latest filing that reports it) ──────────────────────
def k_quarter(k):
    fp = F[k]
    L = lines(fp)
    i = [j for j, x in enumerate(L) if x.startswith("In millions of dollars, except per share amounts | Fourth")][-1]
    out = {m: rrow(fp, rx, i, i + 12, 8) for m, rx in (
        ("rev", r"Revenues, net of interest expense \|"), ("opex", r"Operating expenses \|"),
        ("prov", r"Provisions for credit losses and for benefits and claims \|"),
        ("pretax", r"Income (\(loss\) )?from continuing operations before income taxes \|"))}
    idq = [j for j in range(i, i + 30) if L[j] == "Diluted"][0]
    out["eps"] = rrow(fp, r"Income (\(loss\) )?from continuing operations \|", idq, idq + 2, 8)
    return out


QADJ_DOC = doc_like(QADJ, "8-K__")
for k in K:
    fy = FY[k]
    p = PR[f"Q4 {fy}"]
    kq = k_quarter(k)
    v10 = {m: x[1] for m, x in kq.items()}          # Fourth, Third, Second, First of the year, then of the year before
    rel = dict(rev=p["raw"]["revenue_m"], opex=p["raw"]["expense_m"], prov=p["raw"]["provision_m"], pretax=p["raw"]["pretax_m"], eps=p["eps_q"])
    rel0 = dict(rev=p["raw"]["revenue_prior_m"], opex=p["raw"]["expense_prior_m"], prov=p["raw"]["provision_prior_m"],
                pretax=p["raw"]["pretax_prior_m"], eps=p["eps_q_prior"])
    diff = {m: (v10[m][0], rel[m]) for m in rel if v10[m][0] != rel[m]}
    diff0 = {m: (v10[m][4], rel0[m]) for m in rel0 if v10[m][4] != rel0[m] and not (m == "eps" and fy == 2011)}
    assert not diff0, (k, diff0)
    if fy != 2011:
        assert not diff, (k, diff)                      # the 10-K prints the fourth quarter as released (checked)
        continue
    # FY2011: the 8-K of 2012-02-09 (after the close: 2012-02-10) adjusts the year for the mortgage settlement, stating the year
    # only; the FY2011 10-K (2012-02-24) then prints the quarter with the charge
    assert set(diff) == {"opex", "pretax", "eps"}, diff
    L = lines(QADJ_DOC)
    ia = [j for j, x in enumerate(L) if x.startswith("In millions of dollars, except per-share amounts and ratios | 2011 As reported")][0]
    adj = {m: rrow(QADJ_DOC, rx, ia, ia + 30, 3) for m, rx in (
        ("rev", r"Revenues, net of interest expense \|"), ("opex", r"Operating expenses \|"),
        ("prov", r"Provisions for credit losses and for benefits and claims \|"),
        ("pretax", r"Income from continuing operations before income taxes \|"), ("tax", r"Income taxes \|"))}
    ide = [j for j in range(ia, ia + 40) if L[j] == "Diluted earnings per share"][0]
    adj["eps"] = rrow(QADJ_DOC, r"Income from continuing operations \|", ide, ide + 2, 3)
    fa = p["fy_actual"]
    assert adj["eps"][1][0] == fa["eps_normalized"] and adj["rev"][1][0] == fa["revenue_usd_b"] * 1000, (adj["eps"], fa["eps_normalized"])
    W1 = quote(QADJ_DOC, "However, Citi will adjust its fourth quarter and full year 2011 financial results to reflect an additional $84 "
                         "million (after tax) charge.")
    W2 = quote(QADJ_DOC, "In addition, Citi will adjust its fourth quarter and full year 2011 financial results to reflect an additional "
                         "$125 million (after tax) charge in connection with the resolution of related mortgage litigation.")
    rv, pre, tax, prov, eps = adj["rev"][1][1], adj["pretax"][1][1], adj["tax"][1][1], adj["prov"][1][1], adj["eps"][1][1]
    fa8 = {kk: vv for kk, vv in fa.items() if kk != "rows"}
    m_ = r2(pre / rv * 100)
    fa8.update(eps_normalized=eps, normalization_note=f"FY11 {ep(eps)}, diluted EPS from continuing operations, GAAP, as adjusted by the 8-K "
                                                      f"of 2012-02-09 ('{W1}' '{W2}'; {ep(fa['eps_normalized'])} as the Q4 2011 release reported it)",
               op_margin=m_, op_margin_note=f"FY11 income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} (the 8-K of 2012-02-09, as adjusted)",
               pretax_margin=m_, pretax_margin_note=f"FY11 income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} (the 8-K of 2012-02-09, as adjusted)",
               credit_cost=r2(prov / rv * 100), tax_rate=round(tax / pre, 4),
               tax_note=f"FY11 income taxes {mm(abs(tax))} on pre-tax {mm(pre)} (as adjusted)")
    der = {kk: p[kk] for kk in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp", "expense_pct",
                                "expense_gap_pp", "npa_pct", "loans_pct", "npa_gap_pp")}
    rs0 = dict(published=PUB("QADJ"), source=S["QADJ"], raw=dict(p["raw"]), **der, fy_actual=fa8,
               rows=[adj[m][0] for m in ("rev", "opex", "prov", "pretax", "tax", "eps")])
    raw10 = dict(p["raw"], expense_m=v10["opex"][0], pretax_m=v10["pretax"][0])
    assert raw10["revenue_m"] == v10["rev"][0] and raw10["provision_m"] == v10["prov"][0]
    cc, cc0 = raw10["provision_m"] / raw10["revenue_m"] * 100, raw10["provision_prior_m"] / raw10["revenue_prior_m"] * 100
    pm, pm0 = raw10["pretax_m"] / raw10["revenue_m"] * 100, raw10["pretax_prior_m"] / raw10["revenue_prior_m"] * 100
    der10 = dict(der, credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                 expense_pct=r1(pct(raw10["expense_prior_m"], raw10["expense_m"])),
                 expense_gap_pp=r1(pct(raw10["expense_prior_m"], raw10["expense_m"]) - pct(raw10["revenue_prior_m"], raw10["revenue_m"])))
    rs = dict(published=PUB(k), source=S[k], raw=raw10, **der10, eps_q=v10["eps"][0], eps_q_prior=v10["eps"][4], fy_actual=fa8,
              eps_note=f"diluted EPS from continuing operations {ep(v10['eps'][0])} vs {ep(v10['eps'][4])}, GAAP (the FY2011 10-K's quarter, "
                       "with the mortgage settlement charges)",
              shares_note=(f"diluted shares {p['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p['tier1']:.2f}%; operating expenses "
                           f"${raw10['expense_m']:,.0f}M vs ${raw10['expense_prior_m']:,.0f}M (the FY2011 10-K's quarter)"),
              rows=[x[0] for x in kq.values()])
    p["restated"] = [rs0, rs]

# ── the 10-Qs and 8-Ks that change no figure the models read ──────────────────────────────────────────────────────────────
SEGQ = {}
for a, dte in SEG8K.items():
    fp = doc_like(a, "8-K__")
    m = re.search(r"[^.]*does not (in any way )?restate or revise[^.]*\.", norm(" ".join(lines(fp))))
    SEGQ[dte] = quote(fp, m.group(0).strip())

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
DINT = quote(doc_like(SPLIT_ANN, "8-K__"), "Citi also announced that it intends to reinstate a quarterly dividend of $0.01 per common share in "
                                           "the second quarter of 2011, following the effective date of the reverse stock split.")
D11 = quote(FTENQ["Q2 2011"], "In the second quarter of 2011, Citigroup reinstated a quarterly dividend on its common stock of $0.01 per share.")
D13 = quote(doc_like(CCAR13, "8-K__"), "The planned capital actions include a $1.2 billion common stock buyback program through the first "
                                       "quarter of 2014 and the maintenance of current common stock dividends ($0.01 per share per quarter).")
f["dividends"] = old["dividends"] + [
    dict(published=PUB("DIVQ"), quarterly=0.01, source=S["DIVQ"],
         note=f"$0.01 a quarter: '{D11}' (Q2 2011 10-Q, the first filing that states it as declared; the 8-K of 2011-03-21 gave it as an "
              f"intention: '{DINT}')")]

# ── the reverse split: Yahoo's 1:10 factor of 2011-05-09 (the first split-adjusted trading day) ───────────────────────────────
SPQ = quote(doc_like(SPLIT_EFF, "EX-99.1__"), "Citigroup Inc. today announced the effectiveness of its 1-for-10 reverse stock split of "
                                              "Citigroup common stock as of 4:10 p.m. Friday, May 6, 2011.")
SPQ2 = quote(doc_like(SPLIT_EFF, "EX-99.1__"), "Shares of Citigroup common stock will begin trading on a split-adjusted basis on the New York "
                                               "Stock Exchange under the symbol “C” when the exchange opens this morning.")
f["splits"] = old["splits"] + [
    dict(effective="2011-05-09", ratio=0.1, source=S["SPLIT"], published=PUB("SPLIT"),
         note=f"the 1-for-10 reverse split of 2011 ('{SPQ}' '{SPQ2}', 8-K of 2011-05-09, exhibit 99.1); Yahoo's split date 2011-05-09, "
              "the first split-adjusted trading day; per-share facts published before it are multiplied by 10 and share counts divided by "
              "10 (the FY2011 and later filings print every period on the new basis)")]
assert PUB("SPLIT") == "2011-05-09"         # accepted during the session of the first split-adjusted trading day

f["sources"] = {**old["sources"], **SRC}
f["prints"] = old["prints"] + prints
# the releases give no revenue, EPS or margin outlook in numbers; the one target is a capital ratio (a capital level, not scored):
# quoted, not encoded (the WFC 'no_guide' record)
NOG = quote(FPR["Q2 2011"], "We expect to begin returning capital to shareholders next year and end that year with an 8%-9% Tier 1 Common "
                            "Capital Ratio under Basel III.")
f["no_guide"] = [dict(published=PUB("Q2 2011"), source=S["Q2 2011"],
                      note=f"'{NOG}': a capital ratio target, not a revenue, EPS or margin guide (capital is displayed, never scored)")]
f["no_change_8k"] = [dict(published=dte, note=f"'{q}' (the 8-K of {dte}: segment disclosures only, not a vintage)") for dte, q in SEGQ.items()]
f["no_change_8k"].append(dict(published=published(CCAR13)[0], note=f"'{D13}' (8-K of 2013-03-14: the dividend rate unchanged; the buyback "
                                                                      "program a capital plan, reaching the models through the diluted shares)"))
for key in ("_doc", "ticker", "guides", "events", "company_names", "listings", "distributions", "rule_t", "no_dividend_fact",
            "fiscal_calendar", "price_basis"):
    assert f[key] == old[key], key
for key in ("history_vintages", "prints", "dividends", "splits"):
    assert f[key][:len(old[key])] == old[key], key
assert list(f["sources"].items())[:len(old["sources"])] == list(old["sources"].items())
out = A.out or os.path.join(REPO, "retro", "facts", "C.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_c_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in newV:
    print("vintage", v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["tax_rate"])
    print("   shares", v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates"),
          [r["published"] for r in p.get("restated", [])])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
