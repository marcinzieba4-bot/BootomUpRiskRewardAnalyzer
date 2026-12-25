#!/usr/bin/env python3
"""Extend retro/facts/PNC.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pnc_1013.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2017-12-31 are read.
Run (the downloads, CIK 713676):

    edgar.py index 713676 <dir>
    edgar.py fetch 713676 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/pnc/gen_pnc_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/PNC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pnc_1417.json

--facts-in is the 2008-2013 sheet gen_pnc_1013.py writes (default: retro/facts/PNC.json, which must then hold 2008-2013 only).
A year no 2014-2017 filing reports keeps the FY2012 vintage's figure, source and publication date (each year from the latest filing that
reports it). Two outlook slides (January and April 2017) are pictures: their words were read by eye and are marked so (IMAGE below).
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
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/PNC.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PNC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pnc_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 713676
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PNC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PNC.json"), encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2013 only"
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
K = {"K13": "0001193125-14-077944", "K14": "0001193125-15-070443", "K15": "0001193125-16-482577", "K16": "0001193125-17-062524"}
FY = {k: 2000 + int(k[1:]) for k in K}
F = {k: doc_like(a, "10-K__") for k, a in K.items()}
REL = {"Q4 2013": ("0001193125-14-012604", "0001193125-14-012957"), "Q1 2014": ("0001193125-14-144978", "0001193125-14-145610"),
       "Q2 2014": ("0001193125-14-269744", "0001193125-14-270198"), "Q3 2014": ("0001193125-14-371874", "0001193125-14-372360"),
       "Q4 2014": ("0001193125-15-012457", "0001193125-15-012792"), "Q1 2015": ("0001193125-15-130184", "0001193125-15-130854"),
       "Q2 2015": ("0001193125-15-252913", "0001193125-15-253398"), "Q3 2015": ("0001193125-15-343181", "0001193125-15-343684"),
       "Q4 2015": ("0001193125-16-430398", "0001193125-16-430799"), "Q1 2016": ("0001193125-16-540614", "0001193125-16-541135"),
       "Q2 2016": ("0001193125-16-648803", "0001193125-16-649258"), "Q3 2016": ("0001193125-16-738130", "0001193125-16-738480"),
       "Q4 2016": ("0001193125-17-009255", "0001193125-17-009658"), "Q1 2017": ("0001193125-17-122062", "0001193125-17-122738"),
       "Q2 2017": ("0001193125-17-227952", "0001193125-17-228257"), "Q3 2017": ("0001628280-17-009872", "0001628280-17-009879")}
TENQ = {"Q1 2014": "0001193125-14-189806", "Q2 2014": "0001193125-14-300595", "Q3 2014": "0001193125-14-398221",
        "Q1 2015": "0001193125-15-176399", "Q2 2015": "0001193125-15-277885", "Q3 2015": "0001193125-15-366426",
        "Q1 2016": "0001193125-16-577177", "Q2 2016": "0001193125-16-669661", "Q3 2016": "0001193125-16-759559",
        "Q1 2017": "0001193125-17-155839", "Q2 2017": "0001193125-17-245392", "Q3 2017": "0000713676-17-000013"}
DIV15, DIV17 = "0001193125-15-117376", "0001193125-17-227486"      # the 8-Ks (Item 8.01) that first state 51 and 75 cents
SEG_M, SEG_Y = "0001193125-17-105540", "0001193125-17-155982"      # the segment realignment of 2017: checked below, no fact
FNEWS = {q: doc_like(a[0], "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a[1], "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FD15, FD17 = doc_like(DIV15, "EX-99.1__"), doc_like(DIV17, "8-K__")
SLIDES = {"Q4 2016": doc_like(REL["Q4 2016"][1], "EX-99.2__"), "Q1 2017": doc_like(REL["Q1 2017"][1], "EX-99.2__")}
NM = "The PNC Financial Services Group, Inc."
OUTQ = {"Q1 2014": "2014", "Q2 2014": "2014", "Q1 2015": "2015", "Q1 2016": "2016", "Q2 2016": "2016", "Q1 2017": "2017",
        "Q2 2017": "2017"}                   # the 10-Qs whose outlook words are shown
S = {}
n = 1 + max(int(s[3:]) for s in f["sources"])          # numbered in filing order after the 2008-2013 sources
order = sorted([(FILINGS[a[0]][1], "rel", q, a[0]) for q, a in REL.items()] + [(FILINGS[a[1]][1], "sup", q, a[1]) for q, a in REL.items()]
               + [(FILINGS[a][1], "10-K", k, a) for k, a in K.items()] + [(FILINGS[TENQ[q]][1], "10-Q", q, TENQ[q]) for q in OUTQ]
               + [(FILINGS[REL[q][1]][1], "zslides", q, REL[q][1]) for q in SLIDES]
               + [(FILINGS[DIV15][1], "8-K", "D15", DIV15), (FILINGS[DIV17][1], "8-K", "D17", DIV17)])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, f"{NM} {x} news release (8-K exhibit 99.1)", HTM(FNEWS[x]),
                      f"{x} diluted EPS, Tier 1 ratio, the company's comments"
                      + {"Q1 2014": "; the quarterly dividend raised to 48 cents", "Q2 2016": "; the quarterly dividend raised to 55 cents"}.get(x, ""))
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
                               HTM(FTENQ[x]), f"outlook words for {OUTQ[x]} revenue")
    elif kind == "zslides":
        S["S " + x] = source(n, a, f"{NM} slides of the {x} earnings call (8-K exhibit 99.2)", HTM(SLIDES[x]), "outlook words for 2017 revenue")
    elif x == "D15":
        S[x] = source(n, a, f"{NM} 8-K (Item 8.01) of April 2, 2015: news release on dividends", HTM(FD15), "the quarterly dividend raised to 51 cents")
    else:
        S[x] = source(n, a, f"{NM} 8-K (Item 8.01) of July 13, 2017", HTM(FD17), "the quarterly dividend of 75 cents")
    n += 1
PUB = {k: SRC[S[k]]["published"] for k in K}


# ── annual tables: the selected data (five years), the diluted shares of the EPS note (three years), nonperforming assets (five years) ──
def annual(k):
    """A 10-K's annual tables on the reported (not taxable-equivalent) basis: measure -> ([row], {year: value})."""
    p, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    a = first(p, r"^SUMMARY OF OPERATIONS$")
    z = first(p, r"^BALANCE SHEET HIGHLIGHTS$", a)
    out = {}
    cont = k in ("K13", "K14")            # while the five years still hold a discontinued business (2010 and before)
    spec = {"nii": r"Net interest income \|", "nonint": r"Noninterest income( \([a-z]\))? \|", "provision": r"Provision for credit losses \|",
            "expense": r"Noninterest expense( \([a-z]\))? \|", "tax": r"Income taxes( \([a-z]\))? \|", "total": r"Total revenue \|",
            "pretax": r"Income (from continuing operations )?before income taxes and noncontrolling interests \|"}
    for m, lab in spec.items():
        r, v = rrow(p, lab, a, z, 5, ncells=5, regex=True)
        out[m] = ([r], dict(zip(ys, v)))
    if cont:
        e = first(p, r"^Diluted earnings$", a)
        for m, lab in (("eps", r"Continuing operations( \([a-z]\))? \|"), ("eps_net", r"Net income \|")):
            r, v = rrow(p, lab, e, e + 5, 5, ncells=5, regex=True)
            out[m] = ([r], dict(zip(ys, v)))
    else:
        r, v = rrow(p, "Diluted earnings |", a, z, 5, ncells=5)
        out["eps"] = ([r], dict(zip(ys, v)))
        out["eps_net"] = ([], dict(zip(ys, v)))
    r, v = rrow(p, r"Loans( \([a-z]\))* \|", z, z + 8, 5, ncells=5, regex=True)
    out["loans"] = ([r], dict(zip(ys, v)))
    r, v = rrow(p, "Diluted weighted-average common shares outstanding |", ncells=3)
    out["shares"] = ([r], dict(zip(ys, v)))
    r, v = rrow(p, r"Total nonperforming assets \|(?!.*%)", ncells=5, regex=True)          # the five years, not a two-year comparison
    out["npa"] = ([r], dict(zip(ys, v)))
    for z_ in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: out[m][1][z_] for m in ("nii", "nonint", "provision", "expense", "pretax", "total")}
        assert abs(g["nii"] + g["nonint"] - g["total"]) <= 1 and abs(g["total"] - g["provision"] - g["expense"] - g["pretax"]) <= 2, (k, z_, g)
    return out


ANN = {k: annual(k) for k in K}
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY12" and not PREV["eps_excluded"]

# ── EPS: no release or 10-K of the range prints an EPS without named items, so 2013-2016 are GAAP (the section's rule, each year on its own
# Q4 release); the company's figures of earlier releases for 2006-2010 stay ('eps_company') ──
CO = {int(y): t for y, t in PREV["eps_company"].items()}
assert sorted(CO) == [2006, 2007, 2008, 2009, 2010]
for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016"):
    for p in (FNEWS[q], FSUP[q]):
        assert not [x for x in lines(p) if re.search(r"as adjusted \|", x, re.I) and re.search(r"net income|earnings per|\bEPS\b", x, re.I)], q
# the largest items the four Q4 releases name, all far from the AAPL FY2002 test and its mirror ($ millions before tax against net income)
quote(FNEWS["Q4 2013"], "a benefit from release of reserves for residential mortgage repurchase obligations of $124 million")
quote(FNEWS["Q4 2014"], "a $94 million gain on the sale of PNC’s Washington, D.C. regional headquarters building")
# the accounting for investments in low income housing tax credits adopted in 2014 (ASU 2014-01): the Q4 2014 release prints 2013 at $7.36, the
# FY2014 10-K 2012 at $5.28, 2011 at $5.62 and 2010 at $5.00 ($5.72 on net income); revenue does not move
assert [ANN["K13"]["eps"][1][y] for y in (2013, 2012, 2011, 2010)] == [7.39, 5.30, 5.64, 5.02]
assert [ANN["K14"]["eps"][1][y] for y in (2013, 2012, 2011, 2010)] == [7.36, 5.28, 5.62, 5.00] and ANN["K14"]["eps_net"][1][2010] == 5.72
quote(FTENQ["Q1 2014"], "Prior period amounts have been updated to reflect the first quarter 2014 adoption of Accounting Standards Update (ASU) 2014-01 related "
                        "to investments in low income housing tax credits.")
LIHTC = "updated for the accounting for investments in low income housing tax credits adopted in the first quarter of 2014"

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = "We operate in a highly competitive environment"
LISTED = "Our common stock is listed on the New York Stock Exchange and is traded under the symbol “PNC.”"
ECON = "Our businesses, financial results and balance sheet values are affected by business and economic conditions"
BUS = "Headquartered in Pittsburgh, Pennsylvania, we are one of the largest diversified financial services companies in the United States."
LINES = "retail banking, corporate and institutional banking, asset management, and residential mortgage banking"
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]    # the FY2012 vintage's reading, word for word
FLOWS = " and in 'cyclical client activities' (one segment's asset flows)"
assert DUR.count(FLOWS) == 1 and "'countercyclical capital buffer'" in DUR and "(OFFSHORE is scoped to IT services)" in DUR
# the themes that go live in 2015, each read on the vintage's own 10-K words (the USB and WFC encoding, 'theme_text')
TECH = "The ability to access and use technology is an increasingly important competitive factor in the financial services industry"
ENERGY = {"K15": "Our portfolio in the oil and gas industry totaled $2.6 billion as of December 31, 2015, or 1% of our total loan portfolio",
          "K16": "Our portfolio of loans outstanding in the oil and gas industry totaled $2.4 billion as of December 31, 2016, or 1% of our total loan portfolio"}
FLEET = "We provide financing for various types of equipment, including aircraft, energy and power systems, and vehicles"
CLOUD16 = "Examples at the present time include expanded use of cloud computing, biometric authentication, data protection enhancements"


def theme_text(k):
    y, text = FY[k], " ".join(lines(F[k]))
    quote(F[k], TECH)
    assert not re.search(r"e-commerce|\bstreaming|climate|global warming|fossil", text, re.I), k
    t = {"ECOMMERCE": (f"its words on technology are of competition among financial firms ('{TECH}', FY{y} 10-K) and it does not name e-commerce, so it "
                       "is out of scope")}
    if k != "K13":                         # no other of these themes is live while the FY2013 10-K is in force
        t["STREAMING"] = f"the FY{y} 10-K does not contain the word, so it is out of scope"
        e = ENERGY.get(k, FLEET)
        quote(F[k], e)
        t["ENERGY_TRANSITION"] = (f"its words are of {'loans to energy borrowers' if k in ENERGY else 'equipment it finances'} ('{e}', FY{y} 10-K), not of "
                                  "reserves or refining of its own, and it does not name climate, so it is out of scope")
    return t


def cloud_note(k):
    text = " ".join(lines(F[k]))
    hits = re.findall(r"\bcloud\w*", text, re.I)
    if k != "K16":
        assert not hits, k
        return f"the FY{FY[k]} 10-K does not contain the word cloud"
    assert hits == ["cloud"], hits
    quote(F[k], CLOUD16)
    return f"the FY{FY[k]} 10-K uses the word once, of technology banks adopt ('{CLOUD16}')"


def norm_text(k):
    y0 = FY[k] - 9
    t = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
         "reports it; ")
    t += "; ".join(f"{z} at the company's {company(k, z)}" for z in range(y0, FY[k] + 1) if z in CO)
    if y0 <= 2010:
        t += ("; Global Investment Servicing, sold on 2010-07-01, is in discontinued operations since the FY2009 10-K: revenue, margins and the GAAP "
              "years from 2005 on are without it, the company's figures (on net income)" + (" and the year 2004" if y0 <= 2004 else "") + " with it")
    if k != "K13":
        t += f"; the GAAP years from 2010 on {LIHTC}"
    return t + ("; the other years GAAP; the provision for credit losses is a bank's recurring cost, not a one-off item, unless the company's own "
                "figure leaves it out")


def last_k(k, z, m):
    """The latest 10-K up to k that reports measure m of year z (None: only an earlier vintage does)."""
    ks = [j for j in sorted(K) if FY[j] <= FY[k] and z in ANN[j][m][1]]
    return ks[-1] if ks else None


def company(k, z):
    """The company's figure for year z with its words, the GAAP amounts in parentheses from the latest 10-K up to k that reports them."""
    j = last_k(k, z, "eps_net")
    if j is None:
        return CO[z]
    return re.sub(r"\(GAAP \$[\d.]+, \$[\d.]+ from", f"(GAAP ${ANN[j]['eps_net'][1][z]:.2f}, ${ANN[j]['eps'][1][z]:.2f} from", CO[z])


def vintage(k):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no filing of
    2014-2017 reports keeps the FY2012 vintage's figure, source and date)."""
    y, by = FY[k], PUB[k]
    eps, rev, sh, src, ssrc, spub, esrc, epub, exc = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        zs = str(z)
        j, h = last_k(k, z, "nii"), last_k(k, z, "shares")
        if j:
            rev[zs], src[zs] = round((ANN[j]["nii"][1][z] + ANN[j]["nonint"][1][z]) / 1000, 4), S[j]
        else:
            rev[zs], src[zs] = PREV["revenue_usd_b"][zs], PREV["revenue_sources"][zs]
        if h:
            sh[zs], ssrc[zs], spub[zs] = ANN[h]["shares"][1][z], S[h], PUB[h]
        else:
            sh[zs], ssrc[zs], spub[zs] = PREV["diluted_shares_m"][zs], PREV["shares_sources"][zs], PREV["shares_published"][zs]
        if z in CO or not j:
            eps[zs], esrc[zs], epub[zs] = PREV["eps_normalized"][zs], PREV["eps_sources"][zs], PREV["eps_published"][zs]
            if z in CO:
                exc[zs] = company(k, z)
                assert exc[zs].startswith(f"${eps[zs]:.2f} "), (k, z)
        else:
            eps[zs], esrc[zs], epub[zs] = ANN[j]["eps"][1][z], S[j], PUB[j]
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income {'from continuing operations ' if k in ('K13', 'K14') else ''}before income taxes and noncontrolling interests ${g['pretax'][y]:,.0f}M / revenue ${revy:,.0f}M, as reported"
    for x in (COMP, ECON, BUS, LISTED, LINES, "countercyclical capital buffer"):
        quote(F[k], x)
    text = " ".join(lines(F[k]))
    cyc = [x for x in re.findall(r"\w*cyclical[\w ]*", text, re.I) if not x.startswith("countercyclical capital buffer")]
    if k == "K16":
        assert all(x.startswith("countercyclical") for x in cyc), cyc
        dur = DUR.replace(FLOWS, "")
    else:
        assert cyc and all(x.startswith(("cyclical client activities", "countercyclical")) for x in cyc), (k, cyc)
        quote(F[k], "cyclical client activities")
        dur = DUR
    used = sorted(set(src.values()) | set(ssrc.values()) | set(esrc.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS}' '{COMP}'; '{ECON}' (FY{y} 10-K, business description and risk factors); " + dur),
        eps_normalized=eps, eps_sources=esrc, eps_published=epub, eps_excluded={}, eps_first_excluded={}, eps_company=exc, revenue_usd_b=rev,
        revenue_sources=src, diluted_shares_m=sh, shares_sources=ssrc, shares_published=spub, margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote,
        prev_fy_credit_cost=r2(g["provision"][y] / revy * 100), prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(g["tax"][y] / g["pretax"][y], 4), tax_note=f"{lab} income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line="diversified financial services: retail, corporate and institutional banking, asset management, residential mortgage banking",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company=NM, exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[x for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "eps_net", "shares", "loans", "npa") for x in a[m][0]],
        normalization=norm_text(k), cloud_note=cloud_note(k), theme_text=theme_text(k))


V = [vintage(k) for k in sorted(K)]

# the segment realignment of 2017 (8-Ks of 2017-03-31 and 2017-05-03) moves no consolidated figure and not the bridge's two lines: no vintage
fm, fy_ = doc_like(SEG_M, "EX-99.1__"), doc_like(SEG_Y, "EX-99.2__")
rrow(fm, "Total revenue | 3,874 | 3,829 | 3,794 | 3,665")
for lab, m in ((r"Net interest income \|", "nii"), (r"Total noninterest income \|", "nonint"), (r"Income before income taxes and noncontrolling interests \|", "pretax")):
    want = [ANN["K16"][m][1][y] for y in (2016, 2015, 2014)]
    hits = [x for x in lines(fy_) if re.match(lab, x) and cells(x)[:3] == want]
    assert hits, (lab, want)
    CHECK.setdefault(fy_, []).append(hits[0])

# ── prints: each quarter's financial supplement, with the news release's EPS and Tier 1 ratio (gen_pnc_1013.py's reading) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"nii": r"Net interest income \|", "provision": r"Provision for credit losses \|", "nonint": r"Total noninterest income \|",
        "expense": r"Total noninterest expense( \([a-z]\))? \|", "tax": r"Income taxes( \([a-z]\))? \|",
        "pretax": r"Income before income taxes and noncontrolling interests \|", "total": r"Total revenue \|"}


def statement(q):
    """The supplement's income statement: measure -> (row, the quarter and the four before it, the year to date and the year before's)."""
    p = FSUP[q]
    L = lines(p)
    qn = int(q[1])
    t0 = first(p, r"^(Table \d+: )?Consolidated Income Statement \(Unaudited\)$")
    end = first(p, r"^(Table \d+: )?Consolidated Balance Sheet \(Unaudited\)$", t0)
    out = {}
    dil = [i for i in range(t0, end) if L[i].startswith("Diluted |")]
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


TIER = "the Tier 1 ratio is on the transitional Basel III basis from this quarter, Basel I before"
NOTES = {
    "Q4 2013": ("the year-ago quarter's revenue was reduced by a $254 million provision for residential mortgage repurchase obligations and holds a gain on "
                "Visa shares", ["A fourth quarter benefit from release of reserves for residential mortgage repurchase obligations of $124 million was largely "
                                "attributable to the impact of previously disclosed agreements with FNMA and FHLMC."]),
    "Q1 2014": ("the supplement's year-ago quarter is " + LIHTC.replace("adopted in the first quarter of 2014", "adopted this quarter") + ", which moves "
                "expenses, taxes and EPS and no revenue; " + TIER,
                ["Higher noninterest income reflected a gain of $62 million on the sale of 1 million Visa Class B common shares in the first quarter of 2014."]),
    "Q2 2014": ("", ["Noninterest income included gains on sales of Visa Class B common shares of $54 million in the second quarter of 2014, $62 million in the "
                     "first quarter and $83 million in the second quarter of 2013."]),
    "Q3 2014": ("", ["Noninterest income also reflected gains on sales of Visa Class B common shares of $57 million in the third quarter of 2014, $54 million in "
                     "the second quarter and $85 million in the third quarter of 2013."]),
    "Q4 2014": ("the quarter's revenue holds a $94 million gain on the sale of a building in Washington, D.C.",
                ["Gains on sales of Visa Class B common shares were $36 million in the fourth quarter of 2014 and $57 million in the third quarter."]),
    "Q1 2015": ("", ["Noninterest income declined in both comparisons due to gains on sales of Visa Class B common shares of $36 million in the fourth quarter "
                     "and $62 million in the first quarter of 2014."]),
    "Q2 2015": ("the quarter's revenue holds a $30 million trust settlement",
                ["Noninterest income included gains on sales of Visa Class B common shares of $79 million in the second quarter of 2015 and $54 million in the "
                 "second quarter of 2014."]),
    "Q3 2015": ("", ["The effective tax rate was 20.0 percent for the third quarter reflecting tax benefits and additions to reserves, the largest components of "
                     "which were a benefit of $75 million attributable to effectively settling acquired entity tax contingencies offset by additions to reserves "
                     "of $10 million for various tax matters."]),
    "Q4 2015": ("the year-ago quarter's revenue holds a $94 million gain on the sale of a building in Washington, D.C.",
                ["Noninterest income included gains on sales of Visa Class B common shares of $47 million in the fourth quarter of 2015, $43 million in the third "
                 "quarter of 2015 and $36 million in the fourth quarter of 2014."]),
    "Q1 2016": ("", ["Provision for credit losses of $152 million for the first quarter increased $78 million compared with the fourth quarter primarily attributable "
                     "to certain energy related loans."]),
    "Q2 2016": ("", ["Noninterest income included net gains on sales of Visa Class B common shares of $31 million in the second quarter of 2016 compared with $32 "
                     "million in the first quarter and $79 million in the second quarter of 2015."]),
    "Q3 2016": ("", ["Provision for credit losses was $87 million, a decrease of $40 million primarily attributable to stabilization of the energy related portfolio."]),
    "Q4 2016": ("", ["Other noninterest income decreased $41 million reflecting the impact of fourth quarter 2015 sales of Visa Class B common shares."]),
    "Q1 2017": ("", []),
    "Q2 2017": ("a commercial and vendor finance business with $1.0 billion of loans and leases, acquired in the quarter, is in quarter-end loans and in income from "
                "its acquisition", []),
    "Q3 2017": ("the commercial and vendor finance business acquired in the second quarter of 2017 is in no line of the year-ago quarter", []),
}
quote(FNEWS["Q2 2017"], "which included the acquisition of a commercial and vendor finance business with $1.0 billion of loans and leases.")
quote(FNEWS["Q3 2017"], "the second quarter 2017 acquisition of a commercial and vendor finance business")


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


prints, SEAMS, moved = [], [], []
byq = {p["quarter"]: p for p in old["prints"]}
for q, fs in FSUP.items():
    qn, fy = int(q[1]), int(q[3:])
    st = statement(q)
    v = {m: st[m][1] for m in st}
    N = FNEWS[q]
    rev = [v["nii"][j] + v["nonint"][j] for j in range(5)]
    assert all(abs(a - b) <= 1 for a, b in zip(rev, v["total"])), (q, rev, v["total"])
    b0 = first(fs, r"^(Table \d+: )?Consolidated Balance Sheet \(Unaudited\)$")
    rl, vl = rrow(fs, r"Loans( \([a-z]\))* \|", b0, b0 + 20, regex=True, ncells=5)
    n0 = first(fs, r"^Details of Nonperforming Assets \(Unaudited\)$")
    rn, vn = rrow(fs, r"Total nonperforming assets \|", n0, n0 + 45, regex=True, ncells=5)
    ti = [x for x in lines(N) if re.match(r"Tier 1 risk-based( \([a-z]\))* \|", x) and len(cells(x.replace("%", ""))) == 3]
    assert len(ti) == 1, (q, ti)
    CHECK.setdefault(N, []).append(ti[0])
    ne = [x for x in lines(N) if re.match(r"Diluted earnings per common share \|", x)][-1]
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
            hit = [cells(x)[:2] for e in es for x in T[max(0, e - 45):e + 8] if re.match(lab, x, re.I) and x.count("|") == ncol]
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
    assert SRC[S[q + "s"]]["published"] == p["published"], q                 # both 8-Ks of a quarter are public on the release day
    rel = dt.date.fromisoformat(p["published"])
    p.update(release=f"{rel:%b} {rel.day}", period_end=f"{fy}-{PE[qn]}")
    assert "before the open" in SRC[S[q]]["filed"], q
    p["release_time"] = f"before the open on {p['release']}: news release 8-K {SRC[S[q]]['filed']}; financial supplement 8-K {SRC[S[q + 's']]['filed']}"
    p.update(notes(p, False))
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(N, x)
    p["note"] = "; ".join(x for x in (note, " ".join(f"'{x}'" for x in qs)) if x)
    if qn == 4:
        lab, ys, y0 = f"FY{fy % 100:02d}", str(fy), str(fy - 1)
        y2 = {m: st[m][2] for m in st}
        revy, revy0 = y2["nii"][0] + y2["nonint"][0], y2["nii"][1] + y2["nonint"][1]
        m = r2(y2["pretax"][0] / revy * 100)
        mnote = f"{lab} income before income taxes ${y2['pretax'][0]:,.0f}M / revenue ${revy:,.0f}M, as reported ({q} supplement)"
        e_ = y2["eps"][0]
        fa = dict(fy=fy, fy_label=lab, eps_normalized=e_, revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=y2["shares"][0],
                  normalization_note=f"{lab} ${e_:.2f}, diluted EPS, GAAP ({q} release)",
                  op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, credit_cost=r2(y2["provision"][0] / revy * 100),
                  sales_growth=r1(pct(revy0, revy)), tax_rate=round(y2["tax"][0] / y2["pretax"][0], 4),
                  tax_note=f"{lab} income taxes ${y2['tax'][0]:,.0f}M on pre-tax ${y2['pretax'][0]:,.0f}M", rows=[st[x][0] for x in st])
        pv = {2013: PREV, 2014: V[0], 2015: V[1], 2016: V[2]}[fy]
        assert abs(pv["revenue_usd_b"][y0] - revy0 / 1000) < 1e-9, (q, "the year before's revenue is reclassified: encode 'restates_revenue'")
        if fy == 2014:                       # the release prints 2013 updated for the tax credit accounting
            assert (pv["eps_normalized"][y0], y2["eps"][1]) == (7.39, 7.36)
            fa["restates"] = {y0: y2["eps"][1]}
            fa["restates_note"] = f"FY13 ${y2['eps'][1]:.2f} as the {q} release prints it, {LIHTC} ($7.39 before)"
        else:
            assert pv["eps_normalized"][y0] == y2["eps"][1], (q, "the year before's EPS is revised: encode 'restates'")
        nv = [x for x in V if x["fy_label"] == lab][-1]          # the 10-K that follows prints the year as the release did
        assert (nv["eps_normalized"][ys], nv["revenue_usd_b"][ys], nv["diluted_shares_m"][ys]) == (e_, fa["revenue_usd_b"], fa["diluted_shares_m"]), q
        p["fy_actual"] = fa
    prints.append(p)
    byq[q] = p

# the 10-Ks' quarterly tables print each quarter's EPS as the supplements did (checked)
for k in K:
    want = [byq[f"Q{j} {FY[k]}"]["eps_q"] for j in (4, 3, 2, 1)]
    hits = [x for x in lines(F[k]) if x.startswith("Diluted earnings from net income") and x.count("|") == 8 and cells(x)[:4] == want]
    assert len(hits) == 1, (k, want, hits)
    CHECK[F[k]].append(hits[0])

# ── outlook words: no filing guides the next quarter's or the year's revenue or EPS in a form method r2 takes ──────────────────────
Y17 = "For the full year 2017 compared to full year 2016, we expect:"
G = {"K13": quote(F["K13"], "For full year 2014, we expect total revenue to continue to be under pressure and likely to be down compared to 2013 due to an expected "
                            "$300 million decline in purchase accounting accretion as well as lower expected residential mortgage revenue, partially offset by "
                            "the impact of our ability to grow loans and sustain growth in our fee-based businesses."),
     "10Q Q1 2014": quote(FTENQ["Q1 2014"], "we expect that full year 2014 revenue will be under some pressure, and as a result, could likely be down compared to full "
                          "year 2013 revenue due to expected purchase accounting accretion declines as well as lower residential mortgage revenues."),
     "10Q Q2 2014": quote(FTENQ["Q2 2014"], "we continue to expect that full year 2014 revenue will be under pressure, and as a result, could likely be down compared to "
                          "full year 2013 revenue due to expected purchase accounting accretion declines and lower residential mortgage revenues."),
     "K14": quote(F["K14"], "For full year 2015, we expect revenue to continue to be under pressure compared with 2014, as we expect the combined revenue growth from "
                            "our businesses to partially offset the decline in purchase accounting accretion."),
     "10Q Q1 2015": quote(FTENQ["Q1 2015"], "full year revenues are expected to remain under pressure as the delay in expected interest rate increases will make growing "
                          "core net interest income (net interest income exclusive of purchase accounting accretion) that much more difficult."),
     "K15": quote(F["K15"], "For full year 2016, we expect modest growth in revenue."),
     "10Q Q1 2016": quote(FTENQ["Q1 2016"], "For full year 2016, we expect modest growth in revenue."),
     "10Q Q2 2016": quote(FTENQ["Q2 2016"], "For full year 2016, we expect total revenue to be stable compared to 2015."),
     "K16": quote(F["K16"], "Revenue to increase mid-single digits, on a percentage basis"),
     "10Q Q1 2017": quote(FTENQ["Q1 2017"], "Revenue growth in the upper end of the mid-single digit range, on a percentage basis"),
     "10Q Q2 2017": quote(FTENQ["Q2 2017"], "Revenue growth in the upper end of the mid-single digit range, on a percentage basis"),
     # IMAGE: slide 10 of each deck is a picture without text; the words are read by eye and stand in no checklist
     "S Q4 2016": "Outlook: Full Year 2017 Compared to Full Year 2016 ... Revenue Up mid-single digits",
     "S Q1 2017": "Outlook: Full Year 2017 Compared to Full Year 2016 ... Revenue Growth in the upper end of the mid-single digit range"}
quote(F["K16"], Y17)
quote(FTENQ["Q1 2017"], Y17)
quote(FTENQ["Q2 2017"], "For the full year 2017 compared to full year 2016, we continue to expect:")
outlook_words = []
for key, period in (("K13", 2014), ("10Q Q1 2014", 2014), ("10Q Q2 2014", 2014), ("K14", 2015), ("10Q Q1 2015", 2015), ("K15", 2016), ("10Q Q1 2016", 2016),
                    ("10Q Q2 2016", 2016), ("S Q4 2016", 2017), ("K16", 2017), ("S Q1 2017", 2017), ("10Q Q1 2017", 2017), ("10Q Q2 2017", 2017)):
    d = SRC[S[key]]["published"]
    what = (f"the FY20{key[1:]} 10-K" if key[0] == "K" else f"the 10-Q of {d}" if key[:3] == "10Q" else f"the slides of {d}")
    on = f" on {period}" if str(period) not in G[key] else ""
    outlook_words.append(dict(published=d, source=S[key], period=f"FY {period}", text=f"{what}{on}: '{G[key]}' (words, no figure)"))
assert [w["published"] for w in outlook_words] == sorted(w["published"] for w in outlook_words)

# ── dividends: the latest declared quarterly rate, each from the first filing found to state it ─────────────────────────────
DT = {"Q1 2014": (.48, quote(FNEWS["Q1 2014"], "In April 2014 the board of directors raised the quarterly cash dividend on common stock to 48 cents per share, an "
                                               "increase of 4 cents per share, or 9 percent, effective with the May dividend."), "Q1 2014 release"),
      "D15": (.51, quote(FD15, "declared a quarterly cash dividend on the common stock of 51 cents per share, an increase of 3 cents per share, or 6 percent, from the "
                               "first quarter dividend of 48 cents per share."), "8-K of 2015-04-02"),
      "Q2 2016": (.55, quote(FNEWS["Q2 2016"], "raised the quarterly dividend on common stock to 55 cents per share, an increase of 4 cents per share, or 8 percent, "
                                               "effective with the August dividend."), "Q2 2016 release"),
      "D17": (.75, quote(FD17, "declared a quarterly dividend of $0.75 per share on the outstanding shares of the Company’s common stock."), "8-K of 2017-07-13")}
DIVS = [dict(published=SRC[S[k]]["published"], quarterly=x, source=S[k], note=f"${x:.2f} a quarter: '{t}' ({w})") for k, (x, t, w) in DT.items()]
for q, c in (("Q4 2013", "44"), ("Q2 2014", "48"), ("Q3 2014", "48"), ("Q4 2014", "48"), ("Q2 2015", "51"), ("Q3 2015", "51"), ("Q4 2015", "51"), ("Q1 2016", "51")):
    quote(FNEWS[q], f"the PNC board of directors declared a quarterly common stock cash dividend of {c} cents per share")      # the rate in force, repeated
for q, c in (("Q3 2016", "55"), ("Q4 2016", "55"), ("Q1 2017", "55"), ("Q3 2017", "75")):
    quote(FNEWS[q], f"the PNC board of directors declared a quarterly cash dividend on common stock of {c} cents per share")

# ── the priced share: Yahoo's closes against the 10-Ks' price tables for 2012-2016 ────────────────────────────────
PX = {}
_q = chart["indicators"]["quote"][0]
for t, h_, l_, c_ in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]):
    if c_ is not None:
        PX[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
proof, off_px = 0, []
for k in sorted(K):
    L = lines(F[k])
    ip = first(F[k], r"^High \| Low \| Close \| Cash ?DividendsDeclared( ?\([a-z]\))?$")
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
f["price_basis"] += f" The FY2013-FY2016 10-Ks' tables (the quarterly high, low and close of 2012-2016) match it too: {proof} more printed prices."
assert f["_doc"].count("gen_pnc.py and gen_pnc_1013.py (2010-2013)") == 1
f["_doc"] = f["_doc"].replace("gen_pnc.py and gen_pnc_1013.py (2010-2013)", "gen_pnc.py, gen_pnc_1013.py (2010-2013) and gen_pnc_1417.py (2014-2017)")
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
with open(A.checklist or os.path.join(SP, "checklist_pnc_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "printed prices matched")
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for x in SEAMS:
    print("10-Q row differs from the supplement's:", *x)
for x in moved:
    print("year-ago column differs from the first print:", *x)
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
