#!/usr/bin/env python3
"""Extend retro/facts/PNC.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pnc_1417.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2021-12-31 are read.
Run (the downloads, CIK 713676):

    edgar.py index 713676 <dir>
    edgar.py fetch 713676 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/pnc/gen_pnc_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/PNC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pnc_1821.json

--facts-in is the 2008-2017 sheet gen_pnc_1417.py writes (default: retro/facts/PNC.json, which must then hold 2008-2017 only).
A year no 2018-2021 filing reports keeps the FY2016 vintage's figure, source and publication date (each year from the latest filing that
reports it). Three outlook slides (January, April and July 2018) are pictures: their words were read by eye and are marked so (IMAGE below).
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
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/PNC.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PNC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pnc_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 713676
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PNC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PNC.json"), encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2017 only"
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
K = {"K17": "0000713676-18-000032", "K18": "0000713676-19-000015", "K19": "0000713676-20-000042", "R19": "0000713676-20-000117",
     "K20": "0000713676-21-000025"}          # R19: the 8-K of 2020-08-04 that recasts the FY2019 10-K for the BlackRock stake (discontinued)
FY = {k: 2000 + int(k[1:]) for k in K}
F = {k: doc_like(a, "10-K__") for k, a in K.items() if k != "R19"}
R_SEL, R_FIN = doc_like(K["R19"], "EX-99.1__"), doc_like(K["R19"], "EX-99.3__")
F["R19"] = F["K19"]                          # its business description and risk factors are the FY2019 10-K's: the recast leaves them alone
REL = {"Q4 2017": ("0000713676-18-000014", "0000713676-18-000016"), "Q1 2018": ("0000713676-18-000036", "0000713676-18-000041"),
       "Q2 2018": ("0000713676-18-000056", "0000713676-18-000059"), "Q3 2018": ("0000713676-18-000071", "0000713676-18-000073"),
       "Q4 2018": ("0000713676-19-000005", "0000713676-19-000008"), "Q1 2019": ("0000713676-19-000025", "0000713676-19-000027"),
       "Q2 2019": ("0000713676-19-000045", "0000713676-19-000047"), "Q3 2019": ("0000713676-19-000061", "0000713676-19-000064"),
       "Q4 2019": ("0000713676-20-000015", "0000713676-20-000017"), "Q1 2020": ("0000713676-20-000068", "0000713676-20-000070"),
       "Q2 2020": ("0000713676-20-000096", "0000713676-20-000100"), "Q3 2020": ("0000713676-20-000130", "0000713676-20-000135"),
       "Q4 2020": ("0000713676-21-000011", "0000713676-21-000016"), "Q1 2021": ("0000713676-21-000037", "0000713676-21-000039"),
       "Q2 2021": ("0000713676-21-000083", "0000713676-21-000086"), "Q3 2021": ("0000713676-21-000109", "0000713676-21-000112")}
TENQ = {"Q1 2018": "0000713676-18-000052", "Q2 2018": "0000713676-18-000065", "Q3 2018": "0000713676-18-000081",
        "Q1 2019": "0000713676-19-000035", "Q2 2019": "0000713676-19-000055", "Q3 2019": "0000713676-19-000073",
        "Q1 2020": "0000713676-20-000078", "Q2 2020": "0000713676-20-000115", "Q3 2020": "0000713676-20-000139",
        "Q1 2021": "0000713676-21-000063", "Q2 2021": "0000713676-21-000095", "Q3 2021": "0000713676-21-000122"}
FNEWS = {q: doc_like(a[0], "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a[1], "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
SLQ = {"Q4 2017": "2018", "Q1 2018": "2018", "Q2 2018": "2018", "Q4 2018": "2019", "Q1 2019": "2019", "Q2 2019": "2019", "Q4 2019": "2020",
       "Q1 2020": "2020", "Q2 2020": "2020", "Q4 2020": "2021", "Q1 2021": "2021", "Q2 2021": "2021"}     # decks with a full-year outlook slide
SLIDES = {q: doc_like(REL[q][1], "EX-99.2__") for q in SLQ}
NM = "The PNC Financial Services Group, Inc."
OUTQ = {"Q1 2018": "2018", "Q2 2018": "2018", "Q1 2019": "2019", "Q2 2019": "2019", "Q1 2021": "2021"}       # the 10-Qs whose outlook words are shown
GUIDED = {"Q1 2020": 2020, "Q2 2020": 2020, "Q2 2021": 2021}                       # the decks that guide the year's total revenue in numbers
S = {}
n = 1 + max(int(s[3:]) for s in f["sources"])          # numbered in filing order after the 2008-2017 sources
order = sorted([(FILINGS[a[0]][1], "rel", q, a[0]) for q, a in REL.items()] + [(FILINGS[a[1]][1], "sup", q, a[1]) for q, a in REL.items()]
               + [(FILINGS[a][1], "10-K", k, a) for k, a in K.items()] + [(FILINGS[TENQ[q]][1], "10-Q", q, TENQ[q]) for q in OUTQ]
               + [(FILINGS[REL[q][1]][1], "zslides", q, REL[q][1]) for q in SLIDES])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, f"{NM} {x} news release (8-K exhibit 99.1)", HTM(FNEWS[x]),
                      f"{x} diluted EPS, Tier 1 ratio, the company's comments"
                      + {"Q4 2017": "; 2017 EPS excluding tax legislation and significant items", "Q2 2018": "; the quarterly dividend raised to 95 cents",
                         "Q2 2019": "; the quarterly dividend raised to $1.15", "Q2 2021": "; the quarterly dividend raised to $1.25"}.get(x, ""))
    elif kind == "sup":
        S[x + "s"] = source(n, a, f"{NM} {x} financial supplement (8-K exhibit 99.1)", HTM(FSUP[x]),
                            f"{x} income statement, loans and nonperforming assets, five quarters" + ("; full-year actuals" if x[:2] == "Q4" else ""))
    elif kind == "10-K" and x == "R19":
        S[x] = source(n, a, f"{NM} 8-K (Item 8.01) of August 4, 2020: the FY2019 10-K's financial data recast", HTM(R_SEL),
                      "2015-2019 with the investment in BlackRock in discontinued operations: selected financial data (exhibit 99.1), statements (99.3)")
    elif kind == "10-K":
        y = FY[x]
        S[x] = source(n, a, f"{NM} FY{y} 10-K", HTM(F[x]),
                      f"the selected financial data and nonperforming assets ({y - 4}-{y}): the FY{x[1:]} history vintage; business, competition and "
                      f"risk factors; outlook words for {y + 1}")
    elif kind == "10-Q":
        S["10Q " + x] = source(n, a, f"{NM} 10-Q for the quarter ended {({'1': 'March 31', '2': 'June 30', '3': 'September 30'})[x[1]]}, {x[3:]}",
                               HTM(FTENQ[x]), f"outlook words for {OUTQ[x]} revenue")
    else:
        S["S " + x] = source(n, a, f"{NM} slides of the {x} earnings call (8-K exhibit 99.2)", HTM(SLIDES[x]),
                             f"the {SLQ[x]} revenue guide" if x in GUIDED else f"outlook words for {SLQ[x]} revenue")
    n += 1
PUB = {k: SRC[S[k]]["published"] for k in K}
KORD = sorted(K, key=lambda k: PUB[k])                 # in publication order
assert KORD == ["K17", "K18", "K19", "R19", "K20"]


# ── annual tables: the selected data (five years), the diluted shares of the EPS note (three years), nonperforming assets (five years) ──
def recast_row(label):
    """One row of the recast's selected data (exhibit 99.1 is a single line of text): the five years 2019-2015 after `label`, kept word for word."""
    text = norm(" ".join(lines(R_SEL)))
    a, z = text.index("Year ended December 31 Dollars in millions, except per share data 2019 2018 2017 2016 2015"), text.index("Performance Ratios")
    hits = re.findall(r"(?<=[\d)] )(" + re.escape(label) + r"(?: \$? ?\(?[\d,.]+\)?){5})(?= )", text[a:z])
    assert len(hits) == 1, (label, hits)
    CHECK.setdefault(R_SEL, []).append(hits[0])
    v = [num(t) for t in re.sub(r"\$ ", "", hits[0][len(label):]).split()]
    assert len(v) == 5, (label, v)
    return hits[0], v


def annual(k):
    """An annual filing's tables on the reported (not taxable-equivalent) basis: measure -> ([row], {year: value})."""
    p, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    out = {}
    cont = k in ("R19", "K20")            # the investment in BlackRock in discontinued operations
    if k == "R19":
        for m, lab in (("nii", "Net interest income"), ("nonint", "Noninterest income"), ("total", "Total revenue"), ("provision", "Provision for credit losses"),
                       ("expense", "Noninterest expense"), ("pretax", "Income from continuing operations before income taxes and noncontrolling interests"),
                       ("tax", "Income taxes from continuing operations"), ("eps", "Diluted earnings from continuing operations"),
                       ("eps_net", "Total diluted earnings")):
            r, v = recast_row(lab)
            out[m] = ([r], dict(zip(ys, v)))
        r, v = rrow(R_FIN, "Diluted weighted-average common shares outstanding |", ncells=3)
        out["shares"] = ([r], dict(zip(ys, v)))
        r, v = rrow(R_FIN, r"Total nonperforming assets \|(?!.*%)", ncells=5, regex=True)
        out["npa"] = ([r], dict(zip(ys, v)))
        out["loans"] = ANN["K19"]["loans"]             # the recast does not repeat the balance sheet highlights
    else:
        a = first(p, r"^Summary of Operations$")
        z = first(p, r"^Balance Sheet Highlights$", a)
        dis = r"from continuing operations " if cont else ""
        spec = {"nii": r"Net interest income \|", "nonint": r"Noninterest income \|", "provision": r"Provision for credit losses \|",
                "expense": r"Noninterest expense \|", "tax": r"Income taxes " + dis + r"\|", "total": r"Total revenue \|",
                "pretax": r"Income " + dis + r"before income taxes and noncontrolling interests \|",
                "eps": r"Diluted earnings " + dis + r"\|", "eps_net": r"Total diluted earnings \|" if cont else r"Diluted earnings \|"}
        for m, lab in spec.items():
            r, v = rrow(p, lab, a, z, 5, ncells=5, regex=True)
            out[m] = ([r] if m != "eps_net" or cont else [], dict(zip(ys, v)))
        r, v = rrow(p, r"Loans( \([a-z]\))* \|", z, z + 8, 5, ncells=5, regex=True)
        out["loans"] = ([r], dict(zip(ys, v)))
        r, v = rrow(p, "Diluted weighted-average common shares outstanding |", ncells=3)
        out["shares"] = ([r], dict(zip(ys, v)))
        r, v = rrow(p, r"Total nonperforming assets \|(?!.*%)", ncells=5, regex=True)      # the five years, not a two-year comparison
        out["npa"] = ([r], dict(zip(ys, v)))
    for z_ in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: out[m][1][z_] for m in ("nii", "nonint", "provision", "expense", "pretax", "total")}
        assert abs(g["nii"] + g["nonint"] - g["total"]) <= 1 and abs(g["total"] - g["provision"] - g["expense"] - g["pretax"]) <= 2, (k, z_, g)
    return out


ANN = {}
for k in KORD:
    ANN[k] = annual(k)
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY16" and not PREV["eps_excluded"]
# the recast moves BlackRock's income and tax out of noninterest income and taxes, and no net income: EPS on net income is unchanged
for y in range(2015, 2020):
    assert ANN["R19"]["eps_net"][1][y] == ANN["K19"]["eps_net"][1][y] and ANN["R19"]["nii"][1][y] == ANN["K19"]["nii"][1][y], y
quote(doc_like(K["R19"], "8-K__"), "to reflect PNC’s investment in BlackRock, Inc. (“BlackRock”) as discontinued operations, which took effect May 15, 2020")

# ── EPS: 2017 at the company's figure without tax legislation and significant items (the ACN rule: the Q4 2017 release prints it); 2018, 2019 and
# 2020 GAAP, because no release or 10-K prints a year's EPS without named items; the company's figures of earlier releases for 2008-2010 stay ──
CO = {int(y): t for y, t in PREV["eps_company"].items() if int(y) >= 2008}
assert sorted(CO) == [2008, 2009, 2010]
A17 = [x for x in lines(FNEWS["Q4 2017"]) if x.startswith("2017 full year impact |")]
assert len(A17) == 1 and cells(A17[0]) == [911, 1.86, 10.36, 8.50]
A4Q = [x for x in lines(FNEWS["Q4 2017"]) if x.startswith("4Q17 impact |")]
assert len(A4Q) == 1 and cells(A4Q[0]) == [911, 1.89, 4.18, 2.29]
CHECK.setdefault(FNEWS["Q4 2017"], []).extend(A17 + A4Q)
quote(FNEWS["Q4 2017"], "EPS Excluding Impact of Tax Legislation & Significant Items (non-GAAP)")
for x in ("Tax legislation | 1,129 | 2.35", "Significant items, net | (218) | (0.46)"):
    assert x in lines(FNEWS["Q4 2017"])
    CHECK[FNEWS["Q4 2017"]].append(x)
# for the record, the tests of method r2 on GAAP $10.36: the benefit ($1,129M after tax) is far under the year's net income without it ($4,259M), so the
# mirror of the AAPL FY2002 test does not exclude the year either
assert 1129 < 5388 - 1129
CO[2017] = "$8.50 excluding the impact of tax legislation and significant items (GAAP $10.36)"
CO17 = 8.50
for q in ("Q4 2018", "Q4 2019", "Q4 2020"):
    for p in (FNEWS[q], FSUP[q]):
        assert not [x for x in lines(p) if re.search(r"as adjusted|non-GAAP|excluding", x, re.I) and re.search(r"earnings per|\bEPS\b|diluted earnings", x, re.I)
                    and x.count("|") >= 2], q
LIHTC = "updated for the accounting for investments in low income housing tax credits adopted in the first quarter of 2014"

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = "We operate in a highly competitive environment"
LISTED = "Our common stock is listed on the New York Stock Exchange and is traded under the symbol “PNC.”"
ECON = "Our businesses, financial results and balance sheet values are affected by business and economic conditions"
BUS_ = "Headquartered in Pittsburgh, Pennsylvania, we are one of the largest diversified financial services companies in the "
BUS = {"K17": BUS_ + "United States.", "K18": BUS_ + "United States.", "K19": BUS_ + "United States (U.S.).", "K20": BUS_ + "U.S."}
BUS["R19"] = BUS["K19"]
LINES = "retail banking, including residential mortgage, corporate and institutional banking and asset management"
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]    # the FY2016 vintage's reading, word for word
assert "'countercyclical capital buffer'" in DUR and "(OFFSHORE is scoped to IT services)" in DUR and "client activities" not in DUR
# the live themes, each read on the 10-K in force (the USB and WFC encoding, 'theme_text')
TECH = {"K17": "The ability to access and use technology is an increasingly important competitive factor in the financial services industry",
        "K19": "The use of technology is critical to our ability to maintain or enhance the competitiveness of our businesses"}
TECH.update(K18=TECH["K17"], K20=TECH["K19"], R19=TECH["K19"])
FLEET = "We provide financing for various types of equipment, including aircraft, energy and power systems, and vehicles"
CLIMATE = ("PNC and its customers will need to respond to new laws and regulations as well as consumer and business preferences resulting from climate "
           "change concerns")
CLOUD = {"K17": "Examples at the present time include expanded use of cloud computing, artificial intelligence and machine learning",
         "K18": "Examples include expanded use of cloud computing, artificial intelligence and machine learning"}
CLOUD.update(K19=CLOUD["K18"], K20=CLOUD["K18"], R19=CLOUD["K18"])


def theme_text(k):
    y, text = FY[k], " ".join(lines(F[k]))
    quote(F[k], TECH[k])
    assert not re.search(r"e-commerce|\bstreaming|electric vehicle|crypto|bitcoin|blockchain|distributed ledger|digital (asset|currenc)|virtual currenc|"
                         r"digital wallet", text, re.I), k
    t = {"ECOMMERCE": (f"its words on technology are of competition among financial firms ('{TECH[k]}', FY{y} 10-K) and it does not name e-commerce, so it "
                       "is out of scope"),
         "STREAMING": f"the FY{y} 10-K does not contain the word, so it is out of scope"}
    if k == "K17":
        assert not re.search(r"climate|global warming|fossil", text, re.I)
        quote(F[k], FLEET)
        t["ENERGY_TRANSITION"] = (f"its words are of equipment it finances ('{FLEET}', FY{y} 10-K), not of "
                                  "reserves or refining of its own, and it does not name climate, so it is out of scope")
    else:
        quote(F[k], CLIMATE)
        t["ENERGY_TRANSITION"] = (f"its words are of rules, preferences and lending decisions ('{CLIMATE}', FY{y} 10-K), not of reserves or refining of its "
                                  "own, so it is out of scope")
    if k != "K17":                         # EV is live from 2020-01-01, while the FY2018 10-K is in force
        t["EV"] = f"the FY{y} 10-K does not name electric vehicles, so it is out of scope"
    if k in ("K19", "R19", "K20"):         # CRYPTO is live from 2020-10-21, while the FY2019 10-K is in force
        t["CRYPTO"] = (f"the scope names banks, but the FY{y} 10-K does not name cryptocurrency, blockchain, digital assets or digital currencies, so no "
                       "company words tie the theme to it and it is not on the watch list")
    return t


for q in ("Q3 2020", "Q1 2021", "Q2 2021", "Q3 2021"):      # nor does a 10-Q filed while CRYPTO is live
    assert not re.search(r"crypto|bitcoin|blockchain|distributed ledger|digital (asset|currenc)|virtual currenc", " ".join(lines(FTENQ[q])), re.I), q


def cloud_note(k):
    hits = re.findall(r"\bcloud\w*", " ".join(lines(F[k])), re.I)
    assert hits and set(hits) <= {"cloud", "cloud-based"}, (k, hits)
    quote(F[k], CLOUD[k])
    times = "the word once, of technology" if len(hits) == 1 else "the word of technology"
    return f"the FY{FY[k]} 10-K uses {times} banks adopt ('{CLOUD[k]}')"


def norm_text(k):
    y0 = FY[k] - 9
    t = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
         "reports it; ")
    t += "; ".join(f"{z} at the company's {company(k, z)}" for z in range(y0, FY[k] + 1) if z in CO)
    if y0 <= 2010:
        t += ("; Global Investment Servicing, sold on 2010-07-01, is in discontinued operations since the FY2009 10-K: revenue, margins and the GAAP "
              "years are without it, the company's figures (on net income) with it")
    if k in ("R19", "K20"):
        z0 = min(ANN["R19"]["eps"][1])
        t += (f"; the investment in BlackRock, sold in May 2020, is in discontinued operations since the second quarter of 2020: revenue, margins and the GAAP "
              f"years from {z0} on are without its income, {y0}-{z0 - 1} and the company's figures (on net income) with it")
    t += f"; the GAAP years {'from 2010 on' if y0 <= 2010 else 'of 2011-2013'} {LIHTC}"
    return t + ("; the other years GAAP; the provision for credit losses is a bank's recurring cost, not a one-off item, unless the company's own "
                "figure leaves it out")


def upto(k):
    return KORD[:KORD.index(k) + 1]


def last_k(k, z, m):
    """The latest annual filing up to k that reports measure m of year z (None: only an earlier vintage does)."""
    ks = [j for j in upto(k) if z in ANN[j][m][1]]
    return ks[-1] if ks else None


def company(k, z):
    """The company's figure for year z with its words, the GAAP amounts in parentheses from the latest annual filing up to k that reports them."""
    j = last_k(k, z, "eps_net")
    if j is None:
        return CO[z]
    g, c = ANN[j]["eps_net"][1][z], ANN[j]["eps"][1][z]
    assert CO[z].count(f"(GAAP ${g:.2f})") == 1, (k, z)
    return CO[z] if g == c else CO[z].replace(f"(GAAP ${g:.2f})", f"(GAAP ${g:.2f}, ${c:.2f} from continuing operations)")


def vintage(k):
    """An annual vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no filing of
    2018-2021 reports keeps the FY2016 vintage's figure, source and date)."""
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
        if z == 2017:
            eps[zs], esrc[zs], epub[zs] = CO17, S["Q4 2017"], SRC[S["Q4 2017"]]["published"]
        elif z in CO or not j:
            eps[zs], esrc[zs], epub[zs] = PREV["eps_normalized"][zs], PREV["eps_sources"][zs], PREV["eps_published"][zs]
        else:
            eps[zs], esrc[zs], epub[zs] = ANN[j]["eps"][1][z], S[j], PUB[j]
        if z in CO:
            exc[zs] = company(k, z)
            assert exc[zs].startswith(f"${eps[zs]:.2f} "), (k, z)
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    cont = k in ("R19", "K20")
    mnote = (f"{lab} income {'from continuing operations ' if cont else ''}before income taxes and noncontrolling interests ${g['pretax'][y]:,.0f}M / revenue "
             f"${revy:,.0f}M, as {'recast in the 8-K of ' + by if k == 'R19' else 'reported'}")
    for x in (COMP, ECON, BUS[k], LISTED, LINES, "countercyclical capital buffer"):
        quote(F[k], x)
    cyc = re.findall(r"\w*cyclical[\w ]*", " ".join(lines(F[k])), re.I)
    assert cyc and all(x.lower().startswith("countercyclical") for x in cyc), (k, cyc)
    used = sorted(set(src.values()) | set(ssrc.values()) | set(esrc.values()) | ({S["K19"]} if k == "R19" else set()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS[k]}' '{COMP}'; '{ECON}' (FY{y} 10-K, business description and risk factors); " + DUR),
        eps_normalized=eps, eps_sources=esrc, eps_published=epub, eps_excluded={}, eps_first_excluded={}, eps_company=exc, revenue_usd_b=rev,
        revenue_sources=src, diluted_shares_m=sh, shares_sources=ssrc, shares_published=spub, margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote,
        prev_fy_credit_cost=r2(g["provision"][y] / revy * 100), prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(g["tax"][y] / g["pretax"][y], 4), tax_note=f"{lab} income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line="diversified financial services: retail banking with residential mortgage, corporate and institutional banking, asset management",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company=NM, exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[x for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "eps_net", "shares", "loans", "npa") for x in a[m][0]],
        normalization=norm_text(k), cloud_note=cloud_note(k), theme_text=theme_text(k))


V = [vintage(k) for k in KORD]

# ── prints: each quarter's financial supplement, with the news release's EPS and Tier 1 ratio (gen_pnc_1013.py's reading) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
DISC = lambda q: (int(q[3:]), int(q[1])) >= (2020, 2)        # from the Q2 2020 release BlackRock is in discontinued operations
B_ = r"( \((benefit|loss)\))?"
STMT = {"nii": r"Net interest income \|", "provision": r"Provision for( \(recapture of\))? credit losses \|", "nonint": r"Total noninterest income \|",
        "expense": r"Total noninterest expense( \([a-z]\))? \|", "tax": r"Income taxes" + B_ + r"( from continuing operations)?( \([a-z]\))? \|",
        "pretax": r"Income" + B_ + r"( from continuing operations)? before income taxes" + B_ + r" and noncontrolling interests \|", "total": r"Total revenue \|"}


def statement(q):
    """The supplement's income statement: measure -> (row, the quarter and the four before it, the year to date and the year before's)."""
    p = FSUP[q]
    L = lines(p)
    qn = int(q[1])
    t0 = first(p, r"^Table \d+: Consolidated Income Statement \(Unaudited\)( \([a-z]\))?$")
    end = first(p, r"^Table \d+: Consolidated Balance Sheet \(Unaudited\)( \([a-z]\))?$", t0)
    out = {}
    dil = [i for i in range(t0, end) if L[i].startswith("Diluted |")]
    if DISC(q):
        e = [i for i in range(t0, end) if re.match(r"Diluted earnings( \(loss\))? from continuing operations \|", L[i])]
        assert len(e) == 1 and len(dil) == 1, (q, e, dil)
        where = {"eps": e[0], "shares": dil[0]}
    else:
        assert len(dil) == 2, (q, dil)
        where = {"eps": dil[0], "shares": dil[1]}
    for m, lab in STMT.items():
        idx = [i for i in range(t0, end) if re.match(lab, L[i], re.I)]
        assert len(idx) == 1, (q, m, idx)
        assert ("from continuing operations" in L[idx[0]]) == (DISC(q) and m in ("tax", "pretax")), (q, m)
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


BLK = "the investment in BlackRock, sold in May 2020, is in discontinued operations"
NOTES = {
    "Q4 2017": ("the Tier 1 ratio is on the transitional Basel III basis",
                ["Asset management revenue increased $299 million over the third quarter and $321 million compared with fourth quarter 2016 reflecting a $254 million "
                 "fourth quarter flow through impact of tax legislation from PNC’s equity investment in BlackRock as well as higher equity markets.",
                 "Fourth quarter 2017 other noninterest income included $248 million of negative derivative fair value adjustments related to swap agreements "
                 "with purchasers of Visa Class B common shares."]),
    "Q1 2018": ("the Tier 1 ratio is on the fully phased-in Basel III basis from this quarter, transitional before", []),
    "Q2 2018": ("", ["Additionally, second quarter 2018 included positive derivative fair value adjustments of $27 million related to Visa Class B common shares "
                     "primarily due to developments relevant to the litigation."]),
    "Q3 2018": ("", ["Other noninterest income for the third quarter of 2018 decreased $33 million primarily due to negative derivative fair value adjustments of "
                     "$32 million related to Visa Class B common shares in the third quarter compared with a benefit of $27 million in the second quarter "
                     "partially offset by higher revenue from private equity investments."]),
    "Q4 2018": ("the year-ago quarter's expense holds $502 million of significant items",
                ["Asset management revenue declined $292 million reflecting a $254 million fourth quarter 2017 flow-through impact of tax legislation on PNC's "
                 "equity investment in BlackRock."]),
    "Q1 2019": ("", ["Other noninterest income decreased $17 million reflecting negative derivative fair value adjustments related to Visa Class B common shares of "
                     "$31 million compared with positive adjustments of $42 million in the fourth quarter partially offset by asset gains and higher revenue "
                     "from private equity investments."]),
    "Q2 2019": ("the quarter's revenue holds a gain on the sale of the retirement recordkeeping business", []),
    "Q3 2019": ("", []),
    "Q4 2019": ("the quarter's revenue holds a gain on the sale of proprietary mutual funds", []),
    "Q1 2020": ("", ["Provision for credit losses of $914 million, which was calculated under the Current Expected Credit Loss (CECL) accounting standard "
                     "effective January 1, 2020, increased $693 million primarily due to the significant economic impact of COVID-19 and loan growth."]),
    "Q2 2020": (BLK + " from this quarter, in the year-ago column too", ["Provision was calculated under the Current Expected Credit Loss (CECL) accounting "
                                                                          "standard adopted January 1, 2020."]),
    "Q3 2020": (BLK + ", in the year-ago column too", ["Provision for credit losses was $52 million, a decrease of $2.4 billion."]),
    "Q4 2020": (BLK + ", in the year-ago column too", ["Provision recapture was $254 million compared with a provision for credit losses of $52 million in the third "
                                                        "quarter reflecting improvements in macroeconomic factors."]),
    "Q1 2021": (BLK + ", in the year-ago column too", ["Provision recapture was $551 million in the first quarter driven by improvements in macroeconomic factors and lower "
                                                        "loans outstanding."]),
    "Q2 2021": ("BBVA USA, acquired on 2021-06-01, is in the quarter's income for one month and in quarter-end loans and nonperforming assets, in no line of the year-ago "
                "quarter; the quarter's provision holds an initial $1.0 billion for its loans", ["Second quarter results include one month impact of BBVA USA"]),
    "Q3 2021": ("BBVA USA, acquired on 2021-06-01, is in no line of the year-ago quarter", ["Third quarter results reflect full quarter benefit from BBVA USA"]),
}
for q, x in (("Q4 2018", "Fourth quarter 2017 included significant items of $502 million"), ("Q2 2019", "a gain on the sale of the retirement recordkeeping business"),
             ("Q4 2019", "a gain on the sale of proprietary mutual funds of $57 million"), ("Q2 2021", "On June 1, 2021, PNC completed the acquisition of BBVA USA Bancshares, Inc."),
             ("Q2 2021", "was more than offset by an initial provision for credit losses related to the BBVA USA acquisition of $1.0 billion"),
             ("Q2 2020", "BlackRock's historical results, are reported in PNC's consolidated financial statements as discontinued operations")):
    quote(FNEWS[q], x)
# a quarter's EPS on the company's own figure, where its release prints one (display only)
EPSQ = {"Q4 2017": (2.29, None), "Q2 2021": (4.50, r"Diluted earnings \(loss\) from continuing operations - as adjusted \(non-GAAP\) \|"),
        "Q3 2021": (3.75, r"Diluted earnings - as adjusted \(non-GAAP\) \|")}
for q, (x, rx) in EPSQ.items():
    if rx:
        hits = [y for y in lines(FNEWS[q]) if re.match(rx, y)]
        assert len(hits) == 1 and num(hits[0].split("|")[1]) == x, (q, hits)
        CHECK.setdefault(FNEWS[q], []).append(hits[0])


def notes(p, cont):
    """The display sentences of a print from its raw figures."""
    w = p["raw"]
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"          # a recapture of the provision in parentheses, as the filings print it
    return dict(
        sales_note=(f"revenue (net interest income plus noninterest income) ${w['revenue_m']:,.0f}M vs ${w['revenue_prior_m']:,.0f}M a year "
                    f"earlier, ${w['revenue_prev_q_m']:,.0f}M the quarter before"),
        credit_note=(f"provision for credit losses {m(w['provision_m'])} vs {m(w['provision_prior_m'])}; nonperforming assets "
                     f"${w['npa_m']:,.0f}M vs ${w['npa_prior_m']:,.0f}M a year earlier; loans ${w['loans_m']:,.0f}M vs ${w['loans_prior_m']:,.0f}M"),
        eps_note=(f"diluted EPS {'from continuing operations ' if cont else ''}{usd(p['eps_q'])} vs {usd(p['eps_q_prior'])}, GAAP"
                  + (f" (the company's figure excluding named items: {usd(p['eps_q_company'])})" if p.get("eps_q_company") is not None else "")),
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
    b0 = first(fs, r"^Table \d+: Consolidated Balance Sheet \(Unaudited\)( \([a-z]\))?$")
    rl, vl = rrow(fs, r"Loans( \([a-z]\))* \|", b0, b0 + 20, regex=True, ncells=5)
    n0 = first(fs, r"^Details of Nonperforming Assets \(Unaudited\)$")
    rn, vn = rrow(fs, r"Total nonperforming assets \|", n0, n0 + 45, regex=True, ncells=5)
    ti = [x for x in lines(N) if re.match(r"Tier 1 risk-based( \([a-z]\))* \|", x) and "%" in x.split("|")[1]]
    assert len(ti) == 1, (q, ti)
    CHECK.setdefault(N, []).append(ti[0])
    lab_e = r"Diluted earnings( \(loss\))? from continuing operations \|" if DISC(q) else r"Diluted earnings per common share \|"
    ne = [x for x in lines(N) if re.match(lab_e, x)][-1]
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
             eps_q_prior=v["eps"][4], diluted_shares_m=v["shares"][0], tier1=num(ti[0].split("|")[1].replace("%", "")), npa_b=round(vn[0] / 1000, 3),
             sales_b=round(rev[0] / 1000, 3), rows=dict({m: st[m][0] for m in st}, loans=rl, npa=rn, tier1=ti[0], eps_release=ne))
    if q in EPSQ:
        p["eps_q_company"] = EPSQ[q][0]
    assert SRC[S[q + "s"]]["published"] == p["published"], q                 # both 8-Ks of a quarter are public on the release day
    rel = dt.date.fromisoformat(p["published"])
    p.update(release=f"{rel:%b} {rel.day}", period_end=f"{fy}-{PE[qn]}")
    assert "before the open" in SRC[S[q]]["filed"], q
    p["release_time"] = f"before the open on {p['release']}: news release 8-K {SRC[S[q]]['filed']}; financial supplement 8-K {SRC[S[q + 's']]['filed']}"
    p.update(notes(p, DISC(q)))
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
        co_ = " from continuing operations" if DISC(q) else ""
        mnote = f"{lab} income{co_} before income taxes ${y2['pretax'][0]:,.0f}M / revenue ${revy:,.0f}M, as reported ({q} supplement)"
        gaap = y2["eps"][0]
        e_, nt = (CO17, f"{lab} at the company's {CO[2017]} ({q} release)") if fy == 2017 else (gaap, f"{lab} ${gaap:.2f}, diluted EPS{co_}, GAAP ({q} release)")
        assert fy != 2017 or gaap == 10.36
        fa = dict(fy=fy, fy_label=lab, eps_normalized=e_, revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=y2["shares"][0],
                  normalization_note=nt, op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote,
                  credit_cost=r2(y2["provision"][0] / revy * 100),
                  sales_growth=r1(pct(revy0, revy)), tax_rate=round(y2["tax"][0] / y2["pretax"][0], 4),
                  tax_note=f"{lab} income taxes{co_} ${y2['tax'][0]:,.0f}M on pre-tax ${y2['pretax'][0]:,.0f}M", rows=[st[x][0] for x in st])
        pv = {2017: PREV, 2018: V[0], 2019: V[1], 2020: V[3]}[fy]        # the vintage in force on the release day
        assert pv["published"] < p["published"]
        assert abs(pv["revenue_usd_b"][y0] - revy0 / 1000) < 1e-9, (q, "the year before's revenue is reclassified: encode 'restates_revenue'")
        if fy == 2018:                       # the release prints 2017 at GAAP only: the company's figure stays (the ACN rule)
            assert y2["eps"][1] == 10.36 and pv["eps_normalized"][y0] == CO17
        else:
            assert pv["eps_normalized"][y0] == y2["eps"][1], (q, "the year before's EPS is revised: encode 'restates'")
        nv = [x for x in V if x["fy_label"] == lab][0]           # the 10-K that follows prints the year as the release did
        assert (nv["eps_normalized"][ys], nv["revenue_usd_b"][ys], nv["diluted_shares_m"][ys]) == (e_, fa["revenue_usd_b"], fa["diluted_shares_m"]), q
        p["fy_actual"] = fa
    prints.append(p)
    byq[q] = p

# the 10-Ks' quarterly tables print each quarter's EPS as the supplements did, 2020's on continuing operations (checked)
for k in ("K17", "K18", "K19", "K20"):
    lab = "Diluted earnings (loss) from continuing operations" if k == "K20" else "Diluted earnings from net income"
    want = [byq[f"Q{j} {FY[k]}"]["eps_q"] for j in (4, 3, 2, 1)]
    if k == "K20":
        want[3] = 1.59                      # Q1 2020 was first printed with BlackRock's income ($1.95); the Q2 2020 supplement prints $1.59
    hits = [x for x in lines(F[k]) if x.startswith(lab + " |") and x.count("|") == 8 and cells(x)[:4] == want]
    assert len(hits) == 1, (k, want, hits)
    CHECK[F[k]].append(hits[0])

# ── the year's total revenue guided in numbers: three decks and the 10-Qs after them (method r2: no next-quarter total, so the full-year guide) ──
GD = {"Q1 2020": ((-10.0, -5.0), "Revenue Down 5 – 10%", "For the full year 2020, we expect total revenue and noninterest expense to each be down between 5% and 10%."),
      "Q2 2020": ((-5.0, -2.0), "Revenue Down 2 – 5%", "For the full year 2020, we expect total revenue and noninterest expense to each be down between 2% and 5%"),
      "Q2 2021": ((12.0, 14.0), "Revenue $16,901 (Full Year 2020) 12 - 14%", "Revenue to be up approximately 12% to 14%")}
guides = []
for q, (g, t, t10q) in GD.items():
    y = GUIDED[q]
    quote(SLIDES[q], t)
    quote(FTENQ[q], t10q)                   # the 10-Q weeks later repeats the range: no fact of its own
    d = SRC[S["S " + q]]["published"]
    assert d == byq[q]["published"]
    guides.append(dict(published=d, source=S["S " + q], kind="fy_revenue", fy=y, growth=list(g), quote=t,
                       note=f"FY{y % 100} total revenue {g[0]:+.0f}% to {g[1]:+.0f}% on the year before"
                            + (", with BBVA USA from 2021-06-01" if y == 2021 else "")))
quote(SLIDES["Q2 2021"], "represent estimated percentage change for full year 2021 compared to the respective full year 2020 figure")
for q in ("Q1 2020", "Q2 2020"):
    quote(SLIDES[q], "Full year 2020 revenue and noninterest expense outlook represents estimated percentage change for full year 2020 compared to full year 2019.")
for q in ("Q3 2018", "Q3 2019", "Q3 2020", "Q3 2021"):      # the autumn decks and 10-Qs guide no total revenue: components of the next quarter only
    for p in (doc_like(REL[q][1], "EX-99.2__"), FTENQ[q]):
        for x in lines(p):
            assert not (re.search(r"Outlook:|we expect:|^• ?\|? ?(Total )?Revenue", x) and re.search(r"(^|[ |•])(Total )?[Rr]evenue (Up|Down|Stable|growth|to (be|increase|decline))", x)), (q, x[:200])

# ── outlook words: where the year's revenue is given in words only ──────────────────────
MID, UPMID = "Revenue to increase mid-single digits, on a percentage basis", "Revenue to increase on the upper end of mid-single digits, on a percentage basis"
HILOW, LOLOW = "Revenue growth on the higher end of low-single digits, on a percentage basis", "Revenue growth on the low end of low-single digits, on a percentage basis"
STABLE = "Revenue growth to be stable, which includes net interest income down modestly"
G = {"K17": quote(F["K17"], MID), "10Q Q1 2018": quote(FTENQ["Q1 2018"], MID), "10Q Q2 2018": quote(FTENQ["Q2 2018"], UPMID),
     "S Q4 2018": quote(SLIDES["Q4 2018"], "Revenue Up higher end of low-single digits"), "K18": quote(F["K18"], HILOW),
     "S Q1 2019": quote(SLIDES["Q1 2019"], "Revenue Up higher end of low-single digits"), "10Q Q1 2019": quote(FTENQ["Q1 2019"], HILOW),
     "S Q2 2019": quote(SLIDES["Q2 2019"], "Revenue Up higher end of low-single digits"), "10Q Q2 2019": quote(FTENQ["Q2 2019"], HILOW),
     "S Q4 2019": quote(SLIDES["Q4 2019"], "Revenue Up low-end of low-single digits"), "K19": quote(F["K19"], LOLOW),
     "S Q4 2020": quote(SLIDES["Q4 2020"], "Outlook: PNC Standalone FY 2021 Compared to FY 2020"), "K20": quote(F["K20"], STABLE),
     "S Q1 2021": quote(SLIDES["Q1 2021"], "Outlook: PNC Standalone FY 2021 Compared to FY 2020"), "10Q Q1 2021": None,
     # IMAGE: slide 12 of each deck is a picture without text; the words are read by eye and stand in no checklist
     "S Q4 2017": "Outlook: Full Year 2018 Compared to Adjusted Full Year 2017 ... Revenue Up mid-single digits",
     "S Q1 2018": "Outlook: Full Year 2018 Compared to Adjusted Full Year 2017 ... Revenue Up mid-single digits",
     "S Q2 2018": "Outlook: Full Year 2018 Compared to Adjusted Full Year 2017 ... Revenue Up higher end of mid-single digits"}
for q in ("Q4 2020", "Q1 2021"):
    quote(SLIDES[q], "Revenue Stable")
    G["S " + q] += " ... Revenue Stable"
quote(F["K20"], "For the PNC standalone full year 2021, excluding one-time costs related to the BBVA transaction, compared to full year 2020 where appropriate, we expect:")
hit = [x for x in lines(FTENQ["Q1 2021"]) if re.match(r"^•.*[Rr]evenue.*stable", x)]
assert len(hit) == 1, hit
G["10Q Q1 2021"] = quote(FTENQ["Q1 2021"], hit[0].lstrip("•").rstrip(",;. "))
outlook_words = []
for key, period in (("S Q4 2017", 2018), ("K17", 2018), ("S Q1 2018", 2018), ("10Q Q1 2018", 2018), ("S Q2 2018", 2018), ("10Q Q2 2018", 2018), ("S Q4 2018", 2019),
                    ("K18", 2019), ("S Q1 2019", 2019), ("10Q Q1 2019", 2019), ("S Q2 2019", 2019), ("10Q Q2 2019", 2019), ("S Q4 2019", 2020), ("K19", 2020),
                    ("S Q4 2020", 2021), ("K20", 2021), ("S Q1 2021", 2021), ("10Q Q1 2021", 2021)):
    d = SRC[S[key]]["published"]
    what = (f"the FY20{key[1:]} 10-K" if key[0] == "K" else f"the 10-Q of {d}" if key[:3] == "10Q" else f"the slides of {d}")
    on = f" on {period}" if str(period) not in G[key] else ""
    alone = " without BBVA USA" if period == 2021 and "Standalone" not in G[key] else ""
    outlook_words.append(dict(published=d, source=S[key], period=f"FY {period}", text=f"{what}{on}{alone}: '{G[key]}' (words, no figure)"))
assert [w["published"] for w in outlook_words] == sorted(w["published"] for w in outlook_words)

# ── dividends: the latest declared quarterly rate, each from the first filing found to state it ─────────────────────────────
DT = {"Q2 2018": (.95, "On July 5, 2018, the PNC board of directors raised the quarterly cash dividend on common stock to 95 cents per share, an increase of 20 cents per "
                       "share, or 27 percent, effective with the August 5, 2018 dividend payment date."),
      "Q2 2019": (1.15, "On July 9, 2019, the PNC board of directors raised the quarterly cash dividend on common stock to $1.15 per share, an increase of 20 cents per "
                        "share, or 21 percent, effective with the August 5, 2019 dividend payment date."),
      "Q2 2021": (1.25, "On July 1, 2021, the PNC board of directors raised the quarterly cash dividend on common stock to $1.25 cents per share, an increase of 10 cents "
                        "per share, or 9%, effective with the August 5, 2021 dividend payment.")}
DIVS = [dict(published=SRC[S[q]]["published"], quarterly=x, source=S[q], note=f"${x:.2f} a quarter: '{quote(FNEWS[q], t)}' ({q} release)") for q, (x, t) in DT.items()]
quote(FTENQ["Q2 2021"], "raised the quarterly cash dividend on common stock to $1.25 per share")
RATE = {"Q4 2017": "75 cents", "Q1 2018": "75 cents", "Q3 2018": "95 cents", "Q4 2018": "95 cents", "Q1 2019": "95 cents", "Q3 2019": "$1.15", "Q4 2019": "$1.15",
        "Q1 2020": "$1.15", "Q3 2020": "$1.15", "Q4 2020": "$1.15", "Q1 2021": "$1.15", "Q3 2021": "$1.25"}
for q, c in RATE.items():
    quote(FNEWS[q], f"the PNC board of directors declared a quarterly cash dividend on common stock of {c} per share")      # the rate in force, repeated

# ── the priced share: Yahoo's closes against the FY2017 10-K's price table (2017; from FY2018 no 10-K prints one) ────────────────
PX = {}
_q = chart["indicators"]["quote"][0]
for t, h_, l_, c_ in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]):
    if c_ is not None:
        PX[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
proof, off_px = 0, []
L = lines(F["K17"])
ip = first(F["K17"], r"^High \| Low \| Close \| Cash ?DividendsDeclared( ?\([a-z]\))?$")
for y in (2017, 2016):
    i = [i for i in range(ip, ip + 16) if L[i] == f"{y} Quarter"][0]
    for j, name in enumerate(("First", "Second", "Third", "Fourth")):
        r = L[i + 1 + j]
        assert r.startswith(name + " |"), (y, r)
        CHECK[F["K17"]].append(r)
        ds = sorted(d for d in PX if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == j)
        got = (max(PX[d][0] for d in ds), min(PX[d][1] for d in ds), PX[ds[-1]][2])
        for a, b in zip(got, cells(r)[:3]):
            proof += abs(a - b) <= 0.011
            if abs(a - b) > 0.011:
                off_px.append((y, name, round(a, 2), b))

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["outlook_words"] += outlook_words
f["guides"] += guides
print("prices off:", off_px)
f["price_basis"] += f" The FY2017 10-K's table (2016 and 2017) matches it too: {proof} more printed prices; later 10-Ks print none."
a_, b_ = "gen_pnc_1013.py (2010-2013) and gen_pnc_1417.py (2014-2017)", "gen_pnc_1013.py (2010-2013), gen_pnc_1417.py (2014-2017) and gen_pnc_1821.py (2018-2021)"
assert f["_doc"].count(a_) == 1
f["_doc"] = f["_doc"].replace(a_, b_)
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
with open(A.checklist or os.path.join(SP, "checklist_pnc_1821.json"), "w", encoding="utf-8") as fh:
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
