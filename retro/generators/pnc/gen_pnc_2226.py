#!/usr/bin/env python3
"""Extend retro/facts/PNC.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as gen_pnc_1821.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2026-12-18 are read.
Run (the downloads, CIK 713676):

    edgar.py index 713676 <dir>
    edgar.py fetch 713676 <dir> --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-Q 8-K 8-K/A

    python3 -I retro/generators/pnc/gen_pnc_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/PNC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pnc_2226.json

--facts-in is the 2008-2021 sheet gen_pnc_1821.py writes (default: retro/facts/PNC.json, which must then hold 2008-2021 only).
The 10-Ks from FY2021 on print three years; a year none of them reports keeps the FY2020 vintage's figure, source and publication date (each year
from the latest filing that reports it). The outlook slides of July and October 2022 are pictures: their words were read by eye and are marked so (IMAGE
below); the 10-Q that follows each states the same figure in text, asserted here.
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
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/PNC.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PNC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pnc_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
CIK = 713676
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PNC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PNC.json"), encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2021 only"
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
K = {"K21": "0000713676-22-000019", "K22": "0000713676-23-000020", "K23": "0000713676-24-000028", "K24": "0000713676-25-000027",
     "K25": "0000713676-26-000020"}
FY = {k: 2000 + int(k[1:]) for k in K}
F = {k: doc_like(a, "10-K__") for k, a in K.items()}
# the news release, the financial supplement (its own 8-K to Q2 2022, exhibit 99.2 of the release's 8-K after) and the slides
REL = {"Q4 2021": ("0000713676-22-000005", "0000713676-22-000007", "0000713676-22-000007"), "Q1 2022": ("0000713676-22-000031", "0000713676-22-000033", "0000713676-22-000033"),
       "Q2 2022": ("0000713676-22-000066", "0000713676-22-000068", "0000713676-22-000068")}
for q_, a_, z_ in (("Q3 2022", "0000713676-22-000085", "0000713676-22-000087"), ("Q4 2022", "0000713676-23-000005", "0000713676-23-000007"),
                   ("Q1 2023", "0000713676-23-000029", "0000713676-23-000031"), ("Q2 2023", "0000713676-23-000050", "0000713676-23-000052"),
                   ("Q3 2023", "0000713676-23-000069", "0000713676-23-000071"), ("Q4 2023", "0000713676-24-000006", "0000713676-24-000009"),
                   ("Q1 2024", "0000713676-24-000037", "0000713676-24-000039"), ("Q2 2024", "0000713676-24-000058", "0000713676-24-000060"),
                   ("Q3 2024", "0000713676-24-000070", "0000713676-24-000073"), ("Q4 2024", "0001628280-25-001669", "0001628280-25-001687"),
                   ("Q1 2025", "0001628280-25-017763", "0001628280-25-017795"), ("Q2 2025", "0000713676-25-000048", "0000713676-25-000051"),
                   ("Q3 2025", "0000713676-25-000126", "0000713676-25-000128"), ("Q4 2025", "0000713676-26-000006", "0000713676-26-000008"),
                   ("Q1 2026", "0000713676-26-000026", "0000713676-26-000029"), ("Q2 2026", "0001628280-26-048244", "0001628280-26-048308"),
                   ("Q3 2026", "0001628280-26-065936", "0001628280-26-065997")):
    REL[q_] = (a_, a_, z_)
TENQ = {"Q1 2022": "0000713676-22-000047", "Q2 2022": "0000713676-22-000072", "Q3 2022": "0000713676-22-000092",
        "Q1 2023": "0000713676-23-000037", "Q2 2023": "0000713676-23-000058", "Q3 2023": "0000713676-23-000079",
        "Q1 2024": "0000713676-24-000046", "Q2 2024": "0000713676-24-000068", "Q3 2024": "0000713676-24-000081",
        "Q1 2025": "0001628280-25-021752", "Q2 2025": "0000713676-25-000060", "Q3 2025": "0000713676-25-000132",
        "Q1 2026": "0000713676-26-000038", "Q2 2026": "0001628280-26-053170", "Q3 2026": "0001628280-26-069377"}
FNEWS = {q: doc_like(a[0], "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a[1], "EX-99.1__" if a[0] != a[1] else "EX-99.2__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FSLD = {q: doc_like(a[2], "EX-99.2__" if a[1] == a[2] else "EX-99.1__") for q, a in REL.items()}
SLIDES = {q: p for q, p in FSLD.items() if q != "Q3 2023"}            # the October 2023 deck guides components only: no fact taken from it
NM = "The PNC Financial Services Group, Inc."
OUTQ = {"Q2 2024": "2024", "Q2 2026": "2026", "Q3 2026": "2026"}      # the 10-Qs that state the year's revenue outlook with the named items in it
NEXTQ = lambda q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (q[1] == '4')}"
S = {}
n = 1 + max(int(s[3:]) for s in f["sources"])          # numbered in filing order after the 2008-2021 sources
order = sorted([(FILINGS[a[0]][1], "rel", q, a[0]) for q, a in REL.items()] + [(FILINGS[a[1]][1], "sup", q, a[1]) for q, a in REL.items()]
               + [(FILINGS[a][1], "10-K", k, a) for k, a in K.items()] + [(FILINGS[TENQ[q]][1], "10-Q", q, TENQ[q]) for q in OUTQ]
               + [(FILINGS[REL[q][2]][1], "zslides", q, REL[q][2]) for q in SLIDES])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, f"{NM} {x} news release (8-K exhibit 99.1)", HTM(FNEWS[x]),
                      f"{x} diluted EPS, Tier 1 ratio, the company's comments"
                      + {"Q4 2021": "; 2021 and 2020 EPS excluding integration costs", "Q4 2022": "; 2022 and 2021 EPS excluding integration costs",
                         "Q4 2023": "; 2023 EPS excluding the FDIC special assessment and workforce reduction charges, and 2022's",
                         "Q1 2022": "; the quarterly dividend raised to $1.50", "Q2 2023": "; the quarterly dividend raised to $1.55",
                         "Q2 2024": "; the quarterly dividend raised to $1.60", "Q2 2025": "; the quarterly dividend raised to $1.70",
                         "Q2 2026": "; the quarterly dividend raised to $2.00"}.get(x, ""))
    elif kind == "sup":
        S[x + "s"] = source(n, a, f"{NM} {x} financial supplement (8-K exhibit {'99.1' if REL[x][0] != a else '99.2'})", HTM(FSUP[x]),
                            f"{x} income statement, loans and nonperforming assets, five quarters" + ("; full-year actuals" if x[:2] == "Q4" else ""))
    elif kind == "10-K":
        y = FY[x]
        S[x] = source(n, a, f"{NM} FY{y} 10-K", HTM(F[x]),
                      f"the statements ({y - 2}-{y}): the FY{x[1:]} history vintage; business, competition and risk factors"
                      + ("; outlook words for 2022" if x == "K21" else ""))
    elif kind == "10-Q":
        S["10Q " + x] = source(n, a, f"{NM} 10-Q for the quarter ended {({'1': 'March 31', '2': 'June 30', '3': 'September 30'})[x[1]]}, {x[3:]}",
                               HTM(FTENQ[x]), f"the {OUTQ[x]} revenue outlook with and without named items")
    else:
        S["S " + x] = source(n, a, f"{NM} slides of the {x} earnings call (8-K exhibit {'99.2' if REL[x][1] == a else '99.1'})", HTM(SLIDES[x]),
                             "outlook for total revenue: the next quarter's and the year's, where given")
    n += 1
PUB = {k: SRC[S[k]]["published"] for k in K}
KORD = sorted(K, key=lambda k: PUB[k])                 # in publication order
assert KORD == ["K21", "K22", "K23", "K24", "K25"]


# ── annual tables: the 10-K's summary income statement (three years), the diluted shares of the EPS note, nonperforming assets and loans (two years) ──
def annual(k):
    """An annual filing's tables on the reported (not taxable-equivalent) basis: measure -> ([row], {year: value})."""
    p, y = F[k], FY[k]
    ys = [y, y - 1, y - 2]
    out = {}
    L = lines(p)
    cont = k in ("K21", "K22")            # 2020 holds BlackRock in discontinued operations: the rows say so while the filing prints that year
    a = [i for i in range(len(L) - 1) if re.match(r"Net interest income \|", L[i]) and L[i].count("|") == 3 and L[i + 1].startswith("Noninterest income |")]
    assert len(a) == 1, (k, a)
    a, z = a[0], a[0] + 20
    dis = r"from continuing operations " if cont else ""
    spec = {"nii": r"Net interest income \|", "nonint": r"Noninterest income \|", "provision": r"Provision for( \(recapture of\))? credit losses \|",
            "expense": r"Noninterest expense \|", "tax": r"Income taxes " + dis + r"\|", "total": r"Total revenue \|",
            "pretax": r"Income " + dis + r"before income taxes and noncontrolling interests \|", "eps": r"Diluted earnings " + dis + r"\|"}
    for m, lab in spec.items():
        r, v = rrow(p, lab, a, z, 3, ncells=3, regex=True)
        out[m] = ([r], dict(zip(ys, v)))
    r, v = rrow(p, r"Loans \|", z, z + 25, 2, ncells=2, regex=True)
    out["loans"] = ([r], dict(zip(ys, v)))
    r, v = rrow(p, "Diluted weighted-average common shares outstanding |", ncells=3)
    out["shares"] = ([r], dict(zip(ys, v)))
    r, v = rrow(p, r"Total nonperforming assets \|", ncells=2, regex=True)
    out["npa"] = ([r], dict(zip(ys, v)))
    for z_ in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: out[m][1][z_] for m in ("nii", "nonint", "provision", "expense", "pretax", "total")}
        assert abs(g["nii"] + g["nonint"] - g["total"]) <= 1 and abs(g["total"] - g["provision"] - g["expense"] - g["pretax"]) <= 2, (k, z_, g)
    return out


ANN = {}
for k in KORD:
    ANN[k] = annual(k)
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY20" and not PREV["eps_excluded"]
for k in KORD:                                 # no 10-K revises a year: revenue, GAAP EPS and shares as first reported
    for y in (FY[k] - 1, FY[k] - 2):
        for m, was in (("eps", PREV["eps_normalized"]), ("shares", PREV["diluted_shares_m"])):
            first_ = was[str(y)] if y <= 2020 else ANN[f"K{y - 2000}"][m][1][y]
            assert ANN[k][m][1][y] == first_, (k, y, m)
        first_ = PREV["revenue_usd_b"][str(y)] if y <= 2020 else round(sum(ANN[f"K{y - 2000}"][m][1][y] for m in ("nii", "nonint")) / 1000, 4)
        assert abs((ANN[k]["nii"][1][y] + ANN[k]["nonint"][1][y]) / 1000 - first_) < 1e-9, (k, y)

# ── EPS: 2020-2023 at the company's figure without named items (the ACN rule: each Q4 release prints two years on its own basis, so the year before is
# restated, as in 2008-2011); 2024 and 2025 GAAP, because no release or 10-K prints a year's EPS without named items ──
assert set(PREV["eps_company"]) == {"2017"}
CO = {2017: PREV["eps_company"]["2017"], 2020: "$6.37 excluding integration costs (GAAP $6.36 from continuing operations)",
      2021: "$14.18 excluding integration costs (GAAP $12.70)", 2022: "$13.96 excluding integration costs (GAAP $13.85)",
      2023: "$14.10 excluding the FDIC special assessment and workforce reduction charges (GAAP $12.79)"}
CO22B = "$13.85 on the basis of the Q4 2023 release, which prints it as adjusted (GAAP $13.85; $13.96 excluding integration costs in the release a year earlier)"
COV = {2017: 8.50, 2020: 6.37, 2021: 14.18, 2022: 13.96, 2023: 14.10}
COS = {2020: "Q4 2021", 2021: "Q4 2021", 2022: "Q4 2022", 2023: "Q4 2023"}
for q, (lab, col, want) in {"Q4 2021": (r"Diluted earnings from continuing operations - as adjusted \(non-GAAP\) \|", 2, [14.18, 6.37]),
                            "Q4 2022": (r"Diluted earnings - as adjusted \(non-GAAP\) \|", 2, [13.96, 14.18]),
                            "Q4 2023": (r"Diluted earnings - as adjusted \(non-GAAP\) \|", 2, [14.10, 13.85])}.items():
    hits = [x for x in lines(FNEWS[q]) if re.match(lab, x) and x.count("|") == 4]
    assert len(hits) == 1 and cells(hits[0])[col:] == want, (q, hits)
    CHECK.setdefault(FNEWS[q], []).append(hits[0])
quote(FNEWS["Q4 2021"], "Diluted earnings as adjusted is a non-GAAP measure calculated by excluding post-tax integration costs for BBVA USA.")
quote(FNEWS["Q4 2023"], "Core noninterest expense excludes $515 million related to the FDIC special assessment and $150 million of workforce")
quote(FSLD["Q4 2023"], "Adjusted Diluted EPS (non-GAAP) $3.16 N/A N/A $14.10 N/A")          # the slides leave 2022's column empty
for q in ("Q4 2024", "Q4 2025"):                       # no year's EPS without named items in the release, the supplement or the slides
    for p in (FNEWS[q], FSUP[q]):
        assert not [x for x in lines(p) if re.search(r"as adjusted|adjusted diluted", x, re.I) and re.search(r"earnings per|\bEPS\b|diluted earnings", x, re.I)], q
    assert not re.search(r"adjusted (diluted )?(EPS|earnings per)|diluted (EPS|earnings per share),? (- )?as adjusted", " ".join(lines(FSLD[q])), re.I), q
LIHTC = "updated for the accounting for investments in low income housing tax credits adopted in the first quarter of 2014"

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = "We operate in a highly competitive environment"
LISTED = "Our common stock is listed on the New York Stock Exchange and is traded under the symbol “PNC.”"
ECON = "Our businesses, financial results and balance sheet values are affected by business and economic conditions"
BUS_ = "Headquartered in Pittsburgh, Pennsylvania, we are one of the largest diversified financial services companies in the "
BUS = {k: BUS_ + "U.S." for k in K}
LINES = "retail banking, including residential mortgage, corporate and institutional banking and asset management"
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]    # the FY2020 vintage's reading, word for word
assert "'countercyclical capital buffer'" in DUR and "(OFFSHORE is scoped to IT services)" in DUR and "client activities" not in DUR
# the live themes, each read on the 10-K in force (the USB and WFC encoding, 'theme_text')
# the live themes, each read on the 10-K in force (the USB and WFC encoding, 'theme_text'); CRYPTO from the FY2021 10-K on by 'crypto_quote'
for k in ("K21", "K22", "K23", "K24"):
    BUS[k] = "Headquartered in Pittsburgh, Pennsylvania, we are one of the largest diversified financial institutions in the U.S."
BUS["K25"] = ("The PNC Financial Services Group, Inc. is a financial services holding company headquartered in Pittsburgh, Pennsylvania and one of the largest "
              "diversified financial institutions in the U.S.")
LINESK = {k: LINES for k in K}
LINESK["K25"] = "retail banking, corporate and institutional banking and asset management"
TECH = "The use of technology is critical to our ability to maintain or enhance the competitiveness of our businesses"
CLIMATE = {k: "PNC and its customers will need to respond to new laws and regulations as well as consumer and business preferences as a result." for k in ("K21", "K22", "K23")}
CLIMATE.update({k: "PNC and its customers will need to respond to any new laws and regulations as well as any changes in consumer and business preferences related to "
                   "climate change." for k in ("K24", "K25")})
CLOUD = {k: "Examples include expanded use of cloud computing, artificial intelligence and machine learning" for k in ("K21", "K22", "K23")}
CLOUD.update({k: "Examples include expanded use of cloud computing, artificial intelligence (AI) and machine learning" for k in ("K24", "K25")})
CRYPTO = {"K21": "Emerging financial technologies, including with respect to payment services, lending and digital and crypto currencies, may affect our customers’ needs "
                 "and expectations for products and services."}
CRYPTO.update({k: "Emerging financial technologies, including with respect to payment services and systems, lending, digital wallets, non-fungible tokens and digital "
                  "currencies and cryptocurrencies, may affect our customers’ needs and expectations for products and services." for k in ("K22", "K23", "K24")})
CRYPTO["K25"] = ("Developments in the regulatory landscape relating to emerging financial technologies, including with respect to payment services and systems, lending, "
                 "digital wallets, non-fungible tokens and digital currencies and cryptocurrencies (including stablecoins), may affect our customers’ needs and "
                 "expectations for products and services.")
GENAI = {"K23": "including through the use of generative artificial intelligence and deepfakes", "K24": "including through the use of generative AI and deepfakes",
         "K25": "including through the use of generative AI and deepfakes"}


def theme_text(k):
    y, text = FY[k], " ".join(lines(F[k]))
    quote(F[k], TECH)
    assert not re.search(r"e-commerce|\bstreaming|electric vehicle|\bGLP|obesity|blockchain|distributed ledger", text, re.I), k
    assert re.search(r"climate change", text, re.I), k
    t = {"ECOMMERCE": (f"its words on technology are of competition among financial firms ('{TECH}', FY{y} 10-K) and it does not name e-commerce, so it "
                       "is out of scope"),
         "STREAMING": f"the FY{y} 10-K does not contain the word, so it is out of scope",
         "ENERGY_TRANSITION": (f"its words on climate change are of rules, preferences and lending decisions ('{quote(F[k], CLIMATE[k])}', FY{y} 10-K), not of reserves "
                               "or refining of its own, so it is out of scope"),
         "EV": f"the FY{y} 10-K does not name electric vehicles, so it is out of scope"}
    if k in GENAI:                       # GENAI is live from 2022-11-30, while the FY2021 10-K is in force
        t["GENAI"] = (f"the FY{y} 10-K names generative AI only as a tool of cyber attackers ('{quote(F[k], GENAI[k])}') and artificial intelligence as a technology "
                      "banks adopt and use in their own models, not as a substitute for a bank's products, so it is out of scope")
    else:
        assert not re.search(r"generative|large language", text, re.I), k
        t["GENAI"] = (f"the FY{y} 10-K does not name generative AI, only artificial intelligence as a technology banks adopt ('{quote(F[k], CLOUD[k])}'), so it is "
                      "out of scope")
    if k != "K21":                       # GLP1 is live from 2023-08-08, while the FY2022 10-K is in force
        t["GLP1"] = f"the FY{y} 10-K names neither these drugs nor obesity, so it is out of scope"
    return t


def cloud_note(k):
    hits = re.findall(r"\bcloud\w*", " ".join(lines(F[k])), re.I)
    assert hits and {h.lower() for h in hits} == {"cloud"}, (k, hits)
    quote(F[k], CLOUD[k])
    times = "the word once, of technology" if len(hits) == 1 else "the word of technology"
    return f"the FY{FY[k]} 10-K uses {times} banks adopt ('{CLOUD[k]}')"

def norm_text(k):
    y0 = FY[k] - 9
    t = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
         "reports it; ")
    t += "; ".join(f"{z} at the company's {company(k, z)}" for z in range(y0, FY[k] + 1) if z in CO)
    if y0 <= 2014:
        t += (f"; the investment in BlackRock, sold in May 2020, is in discontinued operations: revenue, margins and the GAAP years from 2015 on are without its "
              f"income, {f'{y0}-2014' if y0 < 2014 else '2014'} and the company's figure for 2017 (on net income) with it")
    else:
        t += ("; the investment in BlackRock, sold in May 2020, is in discontinued operations: revenue, margins and the GAAP years are without its income, the "
              "company's figure for 2017 (on net income) with it")
    if y0 <= 2013:
        t += f"; the GAAP years {f'of {y0}-2013' if y0 < 2013 else 'of 2013'} {LIHTC}"
    return t + ("; the other years GAAP; the provision for credit losses is a bank's recurring cost, not a one-off item, unless the company's own "
                "figure leaves it out")


def upto(k):
    return KORD[:KORD.index(k) + 1]


def last_k(k, z, m):
    """The latest annual filing up to k that reports measure m of year z (None: only an earlier vintage does)."""
    ks = [j for j in upto(k) if z in ANN[j][m][1]]
    return ks[-1] if ks else None


def company(k, z):
    """The company's figure for year z with its words: 2022's on the basis of the Q4 2023 release once the FY2023 10-K is out."""
    return CO22B if z == 2022 and FY[k] >= 2023 else CO[z]


def vintage(k):
    """An annual vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no filing of
    2022-2026 reports keeps the FY2020 vintage's figure, source and date)."""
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
        if z in COS:
            q_ = "Q4 2023" if z == 2022 and y >= 2023 else COS[z]
            eps[zs], esrc[zs], epub[zs] = (13.85 if q_ != COS[z] else COV[z]), S[q_], SRC[S[q_]]["published"]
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
    cont = k in ("K21", "K22")
    mnote = (f"{lab} income {'from continuing operations ' if cont else ''}before income taxes and noncontrolling interests ${g['pretax'][y]:,.0f}M / revenue "
             f"${revy:,.0f}M, as reported")
    for x in (COMP, ECON, BUS[k], LISTED, LINESK[k], "countercyclical capital buffer"):
        quote(F[k], x)
    cyc = re.findall(r"\w*cyclical[\w ]*", " ".join(lines(F[k])), re.I)
    assert cyc and all(x.lower().startswith("countercyclical") for x in cyc), (k, cyc)
    used = sorted(set(src.values()) | set(ssrc.values()) | set(esrc.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS[k]}' '{COMP}'; '{ECON}' (FY{y} 10-K, business description and risk factors); " + DUR),
        eps_normalized=eps, eps_sources=esrc, eps_published=epub, eps_excluded={}, eps_first_excluded={}, eps_company=exc, revenue_usd_b=rev,
        revenue_sources=src, diluted_shares_m=sh, shares_sources=ssrc, shares_published=spub, margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote,
        prev_fy_credit_cost=r2(g["provision"][y] / revy * 100), prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(g["tax"][y] / g["pretax"][y], 4), tax_note=f"{lab} income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line="diversified financial services: retail banking" + (" with residential mortgage" if k != "K25" else "") + ", corporate and institutional banking, asset management",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company=NM, exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[x for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "shares", "loans", "npa") for x in a[m][0]],
        normalization=norm_text(k), cloud_note=cloud_note(k), theme_text=theme_text(k), crypto_quote=quote(F[k], CRYPTO[k]))


V = [vintage(k) for k in KORD]

# ── prints: each quarter's financial supplement, with the news release's EPS and Tier 1 ratio (gen_pnc_1013.py's reading) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
DISC = lambda q: q == "Q4 2021"        # the last supplement that prints 2020's discontinued operations (BlackRock)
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


BBVA = "BBVA USA, acquired on 2021-06-01, is in no line of the year-ago quarter"
FBH = "FirstBank Holding Company, acquired on 2026-01-05, is in no line of the year-ago quarter"
NOTES = {
    "Q4 2021": (BBVA, ["Fourth quarter 2021 net income of $1.3 billion, or $2.86 per diluted common share, included integration costs of $438 million pretax resulting from the "
                       "acquisition of BBVA USA."]),
    "Q1 2022": (BBVA, []),
    "Q2 2022": ("BBVA USA, acquired on 2021-06-01, is in the year-ago quarter for one month", []),
    "Q3 2022": ("", []), "Q4 2022": ("", []), "Q1 2023": ("", []), "Q2 2023": ("", []), "Q3 2023": ("", []),
    "Q4 2023": ("", ["Fourth quarter 2023 net income of $0.9 billion, or $1.85 per diluted common share, included $525 million of post-tax expenses pertaining to the FDIC special "
                     "assessment for the recovery of losses related to the closure of SVB and Signature Bank as well as workforce reduction charges."]),
    "Q1 2024": ("", ["First quarter 2024 net income of $1.3 billion, or $3.10 per diluted common share, included $103 million of post-tax expenses pertaining to the increased FDIC "
                     "special assessment."]),
    "Q2 2024": ("", ["Gain on Visa share exchange of $754 million substantially offset by other significant items, resulting in a 9 cent benefit to EPS"]),
    "Q3 2024": ("", []),
    "Q4 2024": ("the year-ago quarter's expense holds the FDIC special assessment and workforce reduction charges", []),
    "Q1 2025": ("", []),
    "Q2 2025": ("the year-ago quarter's revenue holds $141 million of significant items", []),
    "Q3 2025": ("", []), "Q4 2025": ("", []),
    "Q1 2026": (FBH, ["First quarter results include FirstBank operations since acquisition close on Jan. 5th 2026"]),
    "Q2 2026": (FBH, ["PNC participated in the Visa exchange program monetizing 50% of its Visa Class B-2 shares resulting in a gain of $448 million and converting its remaining "
                      "holdings into 0.9 million of Visa Class B-3 shares."]),
    "Q3 2026": (FBH, []),
}
for q, x in (("Q2 2025", "partially offset by $141 million of significant items recognized in the second quarter of 2024"),
             ("Q1 2026", "On January 5, 2026, PNC completed its acquisition of FirstBank Holding Company, including its banking subsidiary FirstBank."),
             ("Q4 2023", "included $515 million related to the FDIC special assessment as well as $150 million of workforce reduction charges")):
    quote(FNEWS[q], x)
# a quarter's EPS on the company's own figure, where its release prints one (display only)
AQ = r"Diluted (earnings|EPS)( from continuing operations)? - as adjusted \(non-GAAP\) \|"
EPSQ = {"Q4 2021": 3.68, "Q1 2022": 3.29, "Q2 2022": 3.42, "Q3 2022": 3.78, "Q4 2022": 3.49, "Q4 2023": 3.16, "Q1 2024": 3.36, "Q1 2026": 4.32, "Q2 2026": 4.85, "Q3 2026": 5.09}
for q in REL:
    hits = [y for y in lines(FNEWS[q]) if re.match(AQ, y)]
    if q not in EPSQ:
        assert not hits, (q, hits)
        continue
    assert len(hits) == 1 and num(hits[0].split("|")[1]) == EPSQ[q], (q, hits)
    CHECK.setdefault(FNEWS[q], []).append(hits[0])
EPSQ = {q: (x, None) for q, x in EPSQ.items()}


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
    if q == "Q3 2023":                      # the release's exhibit is pictures with one line of text to a page
        text = norm(" ".join(lines(N)))
        ti = re.findall(r"Tier 1 risk-based (?:\([a-z]\) )?[\d.]+ ?% [\d.]+ ?% [\d.]+ ?%", text)
        ti = [re.sub(r"(?<=based) ", " | ", x) for x in dict.fromkeys(ti)]
        ne = re.findall(r"Diluted earnings per common share \$ [\d.]+ \$ [\d.]+", text)[0]
        assert len(ti) == 1 and num(ne.split("$")[1]) == v["eps"][0], (q, ti, ne)
        CHECK.setdefault(N, []).extend([ti[0].replace(" | ", " "), ne])
    else:
        ti = [x for x in lines(N) if re.match(r"Tier 1 risk-based( \([a-z]\))* \|", x) and "%" in x.split("|")[1]]
        assert len(ti) == 1, (q, ti)
        CHECK.setdefault(N, []).append(ti[0])
        lab_e = r"Diluted earnings( \(loss\))? from continuing operations \|" if DISC(q) else r"(Diluted earnings per common share|Diluted) \|"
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
             eps_q_prior=v["eps"][4], diluted_shares_m=v["shares"][0], tier1=num(ti[0].split("|")[1].split("%")[0]), npa_b=round(vn[0] / 1000, 3),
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
        if fy in COS:
            e_, nt = COV[fy], f"{lab} at the company's {CO[fy]} ({q} release)"
        else:
            e_, nt = gaap, f"{lab} ${gaap:.2f}, diluted EPS{co_}, GAAP ({q} release)"
        assert gaap == {2021: 12.70, 2022: 13.85, 2023: 12.79, 2024: 13.74, 2025: 16.59}[fy]
        fa = dict(fy=fy, fy_label=lab, eps_normalized=e_, revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=y2["shares"][0],
                  normalization_note=nt, op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote,
                  credit_cost=r2(y2["provision"][0] / revy * 100),
                  sales_growth=r1(pct(revy0, revy)), tax_rate=round(y2["tax"][0] / y2["pretax"][0], 4),
                  tax_note=f"{lab} income taxes{co_} ${y2['tax'][0]:,.0f}M on pre-tax ${y2['pretax'][0]:,.0f}M", rows=[st[x][0] for x in st])
        pv = PREV if fy == 2021 else V[fy - 2022]                # the vintage in force on the release day
        assert pv["published"] < p["published"]
        assert abs(pv["revenue_usd_b"][y0] - revy0 / 1000) < 1e-9, (q, "the year before's revenue is reclassified: encode 'restates_revenue'")
        # the year before as this release prints it: on the company's basis where it prints one (a changed figure restates it), else the figure in force stays
        prior = {2021: 6.37, 2022: 14.18, 2023: 13.85}.get(fy)
        if prior is not None and pv["eps_normalized"][y0] != prior:
            fa.update(restates={y0: prior}, restates_note=f"{y0} at the company's {CO22B if fy == 2023 else CO[fy - 1]} ({q} release)")
        elif prior is None:
            assert y2["eps"][1] == {2024: 12.79, 2025: 13.74}[fy] and pv["eps_normalized"][y0] == {2024: 14.10, 2025: 13.74}[fy], q
        nv = [x for x in V if x["fy_label"] == lab][0]           # the 10-K that follows prints the year as the release did
        assert (nv["eps_normalized"][ys], nv["revenue_usd_b"][ys], nv["diluted_shares_m"][ys]) == (e_, fa["revenue_usd_b"], fa["diluted_shares_m"]), q
        assert nv["eps_normalized"][y0] == fa.get("restates", pv["eps_normalized"])[y0], q
        p["fy_actual"] = fa
    prints.append(p)
    byq[q] = p

# the 8-K of 2022-03-31 sorts 2021's noninterest income into other lines: the four quarters' totals are the ones first printed, so it is no vintage
R22 = doc_like("0000713676-22-000028", "EX-99.1__")
for lab, m in ((r"Net interest income \|", None), (r"Total revenue \|", "revenue_m"), (r"Income (from continuing operations )?before income taxes and noncontrolling interests \|", "pretax_m")):
    r_ = [x for x in lines(R22) if re.match(lab, x) and x.count("|") == 4][0]          # 2021's quarters come first, 2020's after them
    v_ = cells(r_)
    CHECK.setdefault(R22, []).append(r_)
    if m:
        assert all(abs(a - byq[f"Q{j} 2021"]["raw"][m]) <= 1 for a, j in zip(v_, (4, 3, 2, 1))), (r_, m)

# ── total revenue guided in numbers: each deck's next quarter (against the quarter just reported) and year; the 10-Q or 10-K that follows repeats them ──
W_ = "words"                                # the deck gives the period's total in a word without a figure ("Stable"): outlook_words, no guide
GD = {  # deck: (next quarter: range, slide words, the later filing's words), (year, range, slide words, the later filing's words)
    "Q4 2021": (((-5.0, -3.0), "Revenue $5,127 Down 3 – 5%", "Total revenue to decline approximately 3% to 5%"),
                (2022, (8.0, 10.0), "Revenue $19,211 Up 8 – 10%", "Revenue growth to be 8% to 10%")),
    "Q1 2022": (((9.0, 11.0), "Revenue $4,692 Up 9 – 11%", "Revenue to be up 9% to 11%"), (2022, (9.0, 11.0), "Revenue $19,211 Up 9 – 11%", "Revenue to be up 9% to 11%")),
    # IMAGE: slides 12 and 13 of July 2022 and slide 11 of October 2022 are pictures; read by eye, in no checklist (the 10-Qs' words are)
    "Q2 2022": (((4.0, 6.0), "Revenue $5,116 Up 4% – 6%", "Revenue to be up 4% to 6%"), (2022, (9.0, 11.0), "Revenue $19,211 Up 9% – 11%", "Revenue to be up 9% to 11%")),
    "Q3 2022": (((2.0, 2.0), "Revenue $5,549 Up ~2%", "Revenue to be up approximately 2%"), None),
    "Q4 2022": (((-3.0, -3.0), "Revenue $5,763 Down approximately 3%", "Total revenue to decline approximately 3%"),
                (2023, (6.0, 8.0), "Revenue $21,120 Up 6% - 8%", "Revenue to be up 6% to 8%")),
    "Q1 2023": (((-3.0, -3.0), "Revenue $5,603 Down ~3%", "Revenue to be down approximately 3%"), (2023, (4.0, 5.0), "Revenue $21,120 Up 4% – 5%", "Revenue to be up 4% to 5%")),
    "Q2 2023": (((1.0, 1.0), "Revenue $5,293 Up ~1%", "Revenue to be up approximately 1%"),
                (2023, (2.0, 2.5), "Revenue $21,120 Up 4% - 5% Up 2% - 2.5%", "Revenue to be up 2% to 2.5%")),
    "Q4 2023": (((-4.0, -3.0), "Total Revenue $5,361 Down 3% – 4%", "Total revenue to be down 3% to 4%"),
                (2024, (-2.0, 0.0), "Total revenue $21,490 Stable to down 2%", "Revenue to be stable to down 2%")),
    "Q1 2024": ((W_, "Total revenue $5,145 Stable", "Revenue to be stable,"), (2024, (-2.0, 0.0), "Total revenue $21,490 Stable to down 2%", "Revenue to be stable to down 2%")),
    "Q2 2024": (None, (2024, (-2.0, -1.0), "Total revenue $21,490 Down 1% – 2%", "Revenue, excluding significant items, to be down 1% to 2%")),
    "Q3 2024": ((W_, "Total revenue $5,432 Stable", "Total revenue to be stable,"), None),
    "Q4 2024": (((-2.0, -1.0), "Total revenue $5,567 Down 1% – 2%", "Revenue to be down 1% to 2%"), (2025, (6.0, 6.0), "Total revenue $21,555 Up ~6%", "Revenue to be up approximately 6%")),
    "Q1 2025": (((1.0, 3.0), "Total revenue $5,452 Up 1% – 3%", "Total revenue to be up 1% to 3%"), (2025, (6.0, 6.0), "Total revenue $21,555 Up ~6%", "Revenue to be up approximately 6%")),
    "Q2 2025": (((2.0, 3.0), "Total revenue $5,661 Up 2% – 3%", "Total revenue to be up 2% to 3%"),
                (2025, (6.0, 6.0), "Total revenue $21,555 Up ~6% Up ~6%", "Revenue to be up approximately 6%")),
    "Q3 2025": (((-1.0, 0.0), "Total revenue $5,915 Stable to down 1%", "Total revenue to be stable to down 1%"), None),
    "Q4 2025": (((2.0, 3.0), "Total revenue: (4Q25 baseline: $6.1 billion) Up 2% to 3%", "Revenue to be up 2% to 3%"),
                (2026, (11.0, 11.0), "Total revenue: (FY25 baseline: $23.1 billion) Up ~11%", "Revenue to be up approximately 11%")),
    "Q1 2026": (((3.5, 3.5), "Total revenue: (1Q26 baseline: $6,165 million) Up ~3.5%", "Total revenue to be up approximately 3.5%"),
                (2026, (11.0, 11.0), "Total revenue: (FY25 baseline: $23,099 million) Up ~11% Up ~11%", "Total revenue to be up approximately 11%")),
    "Q2 2026": (None, (2026, (13.0, 13.0), "Total revenue: (FY25 baseline: $23,099 million) Up ~ 11% Up ~13%",
                       "Total revenue, excluding integration costs and significant items, to be up approximately 13%")),
    "Q3 2026": (None, (2026, (13.7, 13.7), "Total revenue: (FY25 baseline: $23,099 million) Up ~13% Up ~13.7%",
                       "Total revenue, excluding integration costs and significant items, to be up approximately 13.7%"))}
assert set(GD) == set(SLIDES)
IMAGE = {"Q2 2022", "Q3 2022"}
for q in IMAGE:                             # no slide of these two decks holds the outlook as text
    assert "Guidance" not in " ".join(lines(SLIDES[q])), q
TENK_AFTER = {f"Q4 {FY[k]}": k for k in K}
sg = lambda x: f"{x:g}%"


def seq_words(g):
    lo, hi = g
    if lo == hi:
        return f"{'up' if lo > 0 else 'down'} about {sg(abs(lo))}"
    return f"up {sg(lo)} to {sg(hi)}" if lo > 0 else f"stable to down {sg(-lo)}" if hi == 0 else f"down {sg(-hi)} to {sg(-lo)}"


def rng(g):
    w = lambda x: f"{x:+.1f}%" if x else "0.0%"
    return w(g[0]) if g[0] == g[1] else f"{w(g[0])} to {w(g[1])}"


guides, outlook_words = [], []
for q, (nx, yr) in GD.items():
    later = F[TENK_AFTER[q]] if q in TENK_AFTER else FTENQ[q]
    d, src = SRC[S["S " + q]]["published"], S["S " + q]
    assert d == byq[q]["published"] or (q == "Q3 2026" and d == "2026-10-16"), (q, d)      # the last deck was accepted after the close
    if nx:
        g, t, t2 = nx
        if q not in IMAGE:
            quote(SLIDES[q], t)
        quote(later, t2)
        nq = NEXTQ(q)
        cur, base = byq[q]["raw"]["revenue_m"], byq[f"{nq[:2]} {int(nq[3:]) - 1}"]["raw"]["revenue_m"]
        assert f"${cur:,.0f}" in t or "$6.1 billion" in t and round(cur / 1000, 1) == 6.1, (q, t)          # the slide's base is the quarter as reported
        if g == W_:
            outlook_words.append(dict(published=d, source=src, period=nq, text=f"the slides of {d} on {nq} against the quarter before: '{t}' (words, no figure)"))
        else:
            gr = [r1((cur * (1 + x / 100) / base - 1) * 100) for x in g]
            guides.append(dict(published=d, source=src, base_source=byq[f"{nq[:2]} {int(nq[3:]) - 1}"]["source"], kind="q_revenue", period=nq, fy=int(nq[3:]), growth=gr,
                               raw=dict(prior_m=cur, seq=list(g), base_m=base), quote=t,
                               note=f"{nq} total revenue {seq_words(g)} on the quarter before (${cur:,.0f}M), {rng(gr)} on the year-ago quarter (${base:,.0f}M)"
                                    + (", which is without BBVA USA" if nq == "Q1 2022" else ", which holds BBVA USA for one month" if nq == "Q2 2022"
                                       else ", which is without FirstBank" if nq in ("Q1 2026", "Q2 2026") else "")))
    if yr:
        y, g, t, t2 = yr
        if q not in IMAGE:
            quote(SLIDES[q], t)
        quote(later, t2)
        guides.append(dict(published=d, source=src, kind="fy_revenue", fy=y, growth=list(g), quote=t,
                           note=f"FY{y % 100} total revenue {rng(g)} on the year before"
                                + (", without the significant items of the second quarter" if q == "Q2 2024" else ", with FirstBank from 2026-01-05" if q in ("Q4 2025", "Q1 2026")
                                   else ", with FirstBank from 2026-01-05 and without integration costs and significant items" if y == 2026 else "")))
quote(SLIDES["Q2 2024"], "exclude $141 million of 2Q24 significant items")
# the October 2023 deck, the July 2024 deck and those of July and October 2026 give no total for the next quarter: components only, none derived
for q in ("Q3 2023", "Q2 2024", "Q2 2026", "Q3 2026"):
    t = " ".join(lines(FTENQ[q]))
    a = t.index("compared to the " + {"Q3 2023": "third quarter of 2023", "Q2 2024": "second quarter of 2024", "Q2 2026": "second quarter of 2026",
                                      "Q3 2026": "third quarter of 2026"}[q] + ", we expect:")
    assert "evenue" not in t[a:t.index("Net loan charge-offs to be", a)], q
# the other decks of the range guide no total revenue either
for acc in ("0000713676-22-000094", "0000713676-23-000062", "0000713676-23-000082", "0000713676-24-000034", "0000713676-24-000084", "0000713676-25-000136"):
    assert not re.search(r"[Rr]evenue:? (\([^)]*\) )?[$\d.,]* ?(Up|Down|Stable) ?~?\d?", " ".join(lines(doc_like(acc, "EX-99.1__")))), acc
# the 10-Qs of August 2024, August 2026 and November 2026 give the same guide ("Consistent with the forward guidance") with the named items in it as well: the published
# range stands and the other figure is shown (the ACN FY26 rule); the FY2021 10-K narrows its range in words
for q, t in (("Q2 2024", "Revenue to be stable to down 1%"), ("Q2 2026", "Total revenue to be up approximately 14%"), ("Q3 2026", "Total revenue to be up approximately 14.5%")):
    d = SRC[S["10Q " + q]]["published"]
    outlook_words.append(dict(published=d, source=S["10Q " + q], period=f"FY {q[3:]}", text=f"the 10-Q of {d} gives the same {q[3:]} guide with the named items in it: "
                              f"'{quote(FTENQ[q], t)}' (the slides' figure stands, the ACN rule)"))
d = PUB["K21"]
outlook_words.append(dict(published=d, source=S["K21"], period="FY 2022", text="the FY2021 10-K on 2022: '" + quote(
    F["K21"], "we now expect revenue growth to be on the higher end of this range") + "' (words, the range stands)"))
outlook_words.sort(key=lambda w: w["published"])
guides.sort(key=lambda g: g["published"])

# ── dividends: the latest declared quarterly rate, each from the first filing found to state it ─────────────────────────────
RAISED = "the PNC board of directors raised the quarterly cash dividend on common stock to "
DT = {"Q1 2022": (1.50, "On April 1, 2022, " + RAISED + "$1.50 per share, an increase of 25 cents per share, or 20%"),
      "Q2 2023": (1.55, "On July 3, 2023, " + RAISED + "$1.55 per share, an increase of 5 cents per share"),
      "Q2 2024": (1.60, "On July 2, 2024, " + RAISED + "$1.60 per share, an increase of 5 cents per share"),
      "Q2 2025": (1.70, "On July 3, 2025, " + RAISED + "$1.70 per share, an increase of 10 cents per share"),
      "Q2 2026": (2.00, "On July 6, 2026, " + RAISED + "$2.00 per share, an increase of 30 cents, or 18%")}
DIVS = [dict(published=SRC[S[q]]["published"], quarterly=x, source=S[q], note=f"${x:.2f} a quarter: '{quote(FNEWS[q], t)}' ({q} release)") for q, (x, t) in DT.items()]
for q, c in {"Q4 2021": "$1.25", "Q2 2022": "$1.50", "Q3 2022": "$1.50", "Q4 2022": "$1.50", "Q1 2023": "$1.50", "Q3 2023": "$1.55", "Q4 2023": "$1.55", "Q1 2024": "$1.55",
             "Q3 2024": "$1.60", "Q4 2024": "$1.60", "Q1 2025": "$1.60", "Q3 2025": "$1.70", "Q4 2025": "$1.70", "Q1 2026": "$1.70", "Q3 2026": "$2.00"}.items():
    quote(FNEWS[q], f"the PNC board of directors declared a quarterly cash dividend on common stock of {c} per share")      # the rate in force, repeated

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["outlook_words"] += outlook_words
f["guides"] += guides
a_, b_ = "gen_pnc_1417.py (2014-2017) and gen_pnc_1821.py (2018-2021)", "gen_pnc_1417.py (2014-2017), gen_pnc_1821.py (2018-2021) and gen_pnc_2226.py (2022-2026)"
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
with open(A.checklist or os.path.join(SP, "checklist_pnc_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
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
