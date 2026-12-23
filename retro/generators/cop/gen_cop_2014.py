#!/usr/bin/env python3
"""Extend retro/facts/COP.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_cop.py and gen_cop_2010.py, whose reading helpers are copied here: each figure is read from its own
labelled row (the row text is kept in the fact), every rate, margin and change is computed, every quoted sentence is asserted word for
word in its own filing, and a verbatim checklist is written. No filing accepted after 2017-12-31 is read. The downloads (keep them
outside the repository):

    python3 retro/tools/edgar.py index 1163165 <dir>/cop
    python3 retro/tools/edgar.py fetch 1163165 <dir>/cop --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/cop/gen_cop_2014.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/COP.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cop_2014.json

Without --facts-in the sheet on disk is cut back to its facts of 2008-2013. Either way its SHA-256 must be the committed 2008-2013 sheet's.
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "COP.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END, NEW = "2014-01-01", "2017-12-31", "2013-12-31", "2014-2017"
OLD_SHA = "7a506ff312834349446ae079c42287c07cc175431bfe0fb6fff2d0742295d99b"
CIK = 1163165
C = "ConocoPhillips"
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "cop", "allrows.json")))}
chart = retro_tool.chart("COP")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c) for t, h, l, c in
      zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if h is not None}
TDAYS = sorted(PX)
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
LISTS = ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names", "deals")


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if NEW not in k}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "cop", "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[\s$,%]", "", t)
    if t in ("—", "--", "–", "-"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


FIG = re.compile(r"\$?\s*\(?\$?[\d,]*\.?\d+\)?%?|[—–-]+")
LAST_ROW = []


def start(p, after):
    lines, i = text(p)[1], 0
    for a in ([after] if isinstance(after, str) else after or []):          # headings, one after another
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k])) + 1
    return i


def keep(p, x, name=""):
    x = re.sub(r"\s+", " ", x).strip()
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(name + x)


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell is `label` (a regular expression) after the heading(s) `after`."""
    hits = [x for x in text(p)[1][start(p, after):] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())
            and any(FIG.fullmatch(c.strip()) for c in x.split("|")[1:])]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    v = [num(c) for c in (c.strip() for c in hits[nth].split("|")[1:]) if FIG.fullmatch(c)]
    assert len(v) == n, (os.path.basename(p), hits[nth], v, n)
    keep(p, hits[nth])
    return v


def total(p, after, n, nth=0):
    """The n figures of the nth unlabelled total (a line of figures only) under the heading(s) `after`."""
    k = 0
    for x in text(p)[1][start(p, after):]:
        cells = [c.strip() for c in x.split("|")]
        if len(cells) == n and all(FIG.fullmatch(c) for c in cells):
            if k == nth:
                keep(p, x, f"{(after if isinstance(after, str) else after[-1]).strip('^$')}: ")
                return [num(c) for c in cells]
            k += 1
    raise AssertionError((os.path.basename(p), after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0) or day not in PX:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    assert START <= day <= CUT, acc
    return day, when


SOURCES = f["sources"]


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in SOURCES
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


D = lambda sid: SOURCES[sid]["published"]
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
grow = lambda a, b: pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── the releases (8-K exhibits: the release and the supplement with the statements) ─────────────────────────────────────────
REL = {(4, 2013): ("CP59", "0001157523-14-000299", "Jan 30"), (1, 2014): ("CP60", "0001157523-14-001788", "May 1"),
       (2, 2014): ("CP61", "0001157523-14-003168", "Jul 31"), (3, 2014): ("CP62", "0001157523-14-004218", "Oct 30"),
       (4, 2014): ("CP63", "0001157523-15-000254", "Jan 29"), (1, 2015): ("CP64", "0001157523-15-001461", "Apr 30"),
       (2, 2015): ("CP65", "0001157523-15-002627", "Jul 30"), (3, 2015): ("CP66", "0001157523-15-003543", "Oct 29"),
       (4, 2015): ("CP67", "0001157523-16-004452", "Feb 4"), (1, 2016): ("CP68", "0001157523-16-005294", "Apr 28"),
       (2, 2016): ("CP69", "0001157523-16-006279", "Jul 28"), (3, 2016): ("CP70", "0001157523-16-007060", "Oct 27"),
       (4, 2016): ("CP71", "0001157523-17-000312", "Feb 2"), (1, 2017): ("CP72", "0001157523-17-001334", "May 2"),
       (2, 2017): ("CP73", "0001157523-17-002128", "Jul 27"), (3, 2017): ("CP74", "0001157523-17-002812", "Oct 26")}
RP, XP = {}, {}
for (q, fy), (sid, acc, _) in REL.items():
    src(sid, acc, f"{C} Q{q} {fy} results (8-K exhibits 99.1 and 99.2)", f"Q{q} {fy}: revenues, pre-tax income, diluted EPS, production, cash and debt"
        + ("; the full year" if q == 4 else ""))
    RP[(q, fy)] = path(acc, "EX-99__*.rows.txt" if (q, fy) == (1, 2017) else "EX-99.1__*.rows.txt")      # that exhibit's type is given as EX-99
    XP[(q, fy)] = path(acc, "EX-99.2__*.rows.txt")
R = lambda q, fy: RP[(q, fy)]
# the company's adjusted earnings per share: this quarter, the year-ago quarter and, on a Q4 release, this year and the one before
OWN_Q, OWN_Y = {}, {}
for (q, fy), p in RP.items():
    if (fy, q) >= (2016, 3):                     # one row, dollars in millions and per share side by side
        v = row(p, r"Adjusted earnings / \(loss\)", 4 if q == 1 else 8)[1::2]
    else:
        v = row(p, r"Adjusted earnings( / \(loss\))? per share of common stock \(dollars\)", 2 if q == 1 else 4)
    OWN_Q[(q, fy)] = (v[0], v[1])
    if q == 4:
        OWN_Y[fy] = (v[2], v[3])
assert OWN_Y == {2013: (5.70, 5.37), 2014: (5.30, 5.70), 2015: (-1.40, 5.30), 2016: (-2.66, -1.40)}, OWN_Y

# ── the annual filings: the FY2013-FY2016 10-Ks ──────────────────────────────────────────────────────────────────────────────
KF = {"FY2013": ("CP75", "0001193125-14-066358"), "FY2014": ("CP76", "0001193125-15-059281"),
      "FY2015": ("CP77", "0001193125-16-472901"), "FY2016": ("CP78", "0001193125-17-050077")}
Y5 = {k: int(k[2:]) for k in KF}
K = {}
for k, (sid, acc) in KF.items():
    src(sid, acc, f"{C} {k} 10-K", f"history vintage {k}; dividend; the 'why'; the live themes")
    K[k] = path(acc, "10-K__*.rows.txt")
    # the themes' readings (OFFSHORE, CLOUD, ECOMMERCE, STREAMING) and the durability label rest on these words
    assert not re.search(r"\bcloud|e-commerce|electronic commerce|online retail|\bamazon|streaming|outsourc", text(K[k])[0], re.I), k
    n = len(re.findall("cyclical", text(K[k])[0], re.I))
    assert n == (1 if k == "FY2016" else 0), (k, "the word cyclical", n)
T, PT, TX, SH, PROD, RESV = {}, {}, {}, {}, {}, {}
ITEM6 = r"^Item 6\.? *\|? *SELECTED FINANCIAL DATA"
INC = [r"^Consolidated Income Statement\s*(\|.*)?$", r"^Revenues and Other Income\s*$"]
TAX = r"(Provision( \(benefit\))? for income taxes|Income tax provision \(benefit\))"
for k, last in Y5.items():
    y5, y3, p = [str(last - i) for i in range(5)], [str(last - i) for i in range(3)], K[k]
    T[k] = {"rev": dict(zip(y5, row(p, "Sales and other operating revenues", 5, after=ITEM6))),
            "eps": dict(zip(y5, row(p, "Diluted", 5, after=[ITEM6, r"^Sales and other operating revenues"])))}
    s3 = row(p, "Sales and other operating revenues", 3, after=INC)
    assert s3 == [T[k]["rev"][y] for y in y3], k
    PT[k] = dict(zip(y3, row(p, r"Income (\(loss\) )?from continuing operations before income taxes", 3, after=INC)))
    TX[k] = dict(zip(y3, row(p, TAX, 3, after=INC)))
    SH[k] = dict(zip(y3, [round(v / 1000, 3) for v in row(p, "Diluted", 3, after=INC + [r"^Average Common Shares Outstanding"])]))
    PROD[k] = dict(zip(y3, row(p, r"Total Production \(MBOED\)\*+", 3)))
    RESV[k] = row(p, "Total company", 3, after=r"^Net Proved Reserves at December 31")[0]
# no 10-K of the range restates a year already in the history: EPS from continuing operations and revenue as first reported
for v in ("rev", "eps"):
    seen = {y: x for y, x in (old["history_vintages"][-1]["revenue_usd_b"] if v == "rev" else {"2009": 2.44, "2010": 6.88, "2011": 5.14, "2012": 5.91}).items()}
    seen = {y: round(x * 1000, 3) for y, x in seen.items()} if v == "rev" else seen
    for k in KF:
        for y, x in T[k][v].items():
            assert seen.setdefault(y, x) == x, (k, v, y, x, seen[y])

# ── EPS: the company's adjusted earnings per share, which every Q4 release of the range prints on the 10-Ks' basis; 2009 and 2010 at
#    GAAP as before; a year that is a loss on that figure too is excluded (the XOM FY2020 and FCX rule) ─────────────────────────
OWN = {"2011": (5.75, "CP43"), "2012": (5.37, "CP43"), "2013": (5.70, "CP59"), "2014": (5.30, "CP63")}
loss = lambda y: f"a loss: {usd(T['FY' + y]['eps'][y])} diluted from continuing operations (GAAP), {usd(OWN_Y[int(y)][0])} on the company's adjusted earnings"
LOSS = {y: loss(y) for y in ("2015", "2016")}
assert all(OWN_Y[int(y)][0] < 0 and T["FY" + y]["eps"][y] < 0 for y in LOSS)
KEEP = {k: [y for y in OWN if int(y) <= Y5[k]] for k in KF}


def hist(k, prev):
    """the fiscal years from 2009 to the latest one, each from the latest filing that reports it; the loss years leave the EPS only"""
    last, sid, o = Y5[k], KF[k][0], {}
    for a, s, new in (("eps_normalized", "eps_sources", T[k]["eps"]), ("revenue_usd_b", "revenue_sources", {y: round(v / 1000, 6) for y, v in T[k]["rev"].items()}),
                      ("diluted_shares_m", "shares_sources", SH[k])):
        v, w = {**prev[a], **new}, {**prev[s], **dict.fromkeys(new, sid)}
        ys = [str(y) for y in range(2009, last + 1)]
        if a == "eps_normalized":
            for y in KEEP[k]:
                v[y], w[y] = OWN[y]
            ys = [y for y in ys if y not in LOSS]
        o[a], o[s] = {y: v[y] for y in ys}, {y: w[y] for y in ys}
    return o


def why(p, qs, note):
    return " ".join(f"'{quote(p, s)}'" for s in qs) + f" ({note})"


INDEP = "independent oil and gas exploration and production"
FOCUS = "We are an independent E&P company focused on exploring for, developing and producing crude oil and natural gas globally."
FOCUS16 = "ConocoPhillips is the world’s largest independent exploration and production (E&P) company, based on proved reserves and production of liquids and natural gas."
RISK7 = "Our operating results, our future rate of growth and the carrying value of our assets are exposed to the effects of changing commodity prices."
RISKA = ("Our revenues, operating results and future rate of growth are highly dependent on the prices we receive for our crude oil, bitumen, natural gas, "
         "natural gas liquids and LNG.")
CYC = "We believe financial strength is critical in a cyclical business such as ours."
GHG = "There has been a broad range of proposed or promulgated state, national and international laws focusing on greenhouse gas (GHG) reduction."
GHG2 = "such laws, if enacted, could have a material impact on our results of operations and financial condition."
PARIS = ("Demand for our products may also be adversely affected by conservation plans and efforts undertaken in response to global climate change, including plans developed in "
         "connection with the {}Paris climate conference in December 2015.")
GAAPS = {"2011": 5.14, "2012": 5.91, "2013": 6.43, "2014": 4.60}
GEO = {"FY2013": (("Alaska", 0), ("Lower 48 and Latin America", 1), ("Canada", 1), ("Europe", 1), ("Asia Pacific and Middle East", 1), ("Other International", 0), ("Corporate and Other", 0)),
       "FY2014": (("Alaska", 0), ("Lower 48", 1), ("Canada", 1), ("Europe", 1), ("Asia Pacific and Middle East", 1), ("Other International", 0), ("Corporate and Other", 0)),
       "FY2015": (("Alaska", 0), ("Lower 48", 1), ("Canada", 1), ("Europe and North Africa", 1), ("Asia Pacific and Middle East", 1), ("Other International", 0), ("Corporate and Other", 0))}
GEO["FY2016"] = GEO["FY2015"]
BASIS = {y: f"the company's adjusted earnings on continuing operations; GAAP {usd(GAAPS[y])}" for y in GAAPS}


def reads(k):
    """each live theme read on the 10-K's own words (the FCX 2014-2017 encoding); the words' absence is asserted above"""
    o = {"OFFSHORE": "out of scope, offshore delivery of consulting and IT services is not an oil and gas producer's business",
         "CLOUD": "out of scope, the 10-K does not contain the word cloud",
         "ECOMMERCE": "out of scope, the 10-K names neither e-commerce nor Amazon",
         "STREAMING": "out of scope, the 10-K does not contain the word streaming"}
    if k != "FY2013":
        o["ENERGY_TRANSITION"] = f"in scope, the 10-K counts {RESV[k]:,.0f} million barrels of oil equivalent of net proved oil and gas reserves and names climate policy as a risk"
    return o


def vintage(k, prev):
    y, y0 = str(Y5[k]), str(Y5[k] - 1)
    p, sid, fl, doc = K[k], KF[k][0], f"FY{Y5[k] % 100:02d}", f"{k} 10-K"
    pt, rv, tx = PT[k][y], T[k]["rev"][y], TX[k][y]
    flow = r"^Consolidated Statement of Cash Flows\s*(\|.*)?$"
    cf = row(p, "Net cash provided by continuing operating activities", 3, after=flow)
    cx = row(p, "Capital expenditures and investments", 3, after=[flow, r"^Cash Flows [Ff]rom Investing Activities"])
    ca = row(p, "Cash and cash equivalents", 2, after=r"^Consolidated Balance Sheet \| ConocoPhillips")
    seg = r"^Sales and Other Operating Revenues\s*$"
    g = {n: row(p, re.escape(n), 3, after=seg, nth=i) for n, i in GEO[k]}
    tot = row(p, "Consolidated sales and other operating revenues", 3, after=seg)
    assert all(sum(v[i] for v in g.values()) == tot[i] for i in range(3)) and tot[0] == rv, k
    own = KEEP[k]
    gone = [x for x in LOSS if int(x) <= Y5[k]]
    fy = max(int(x) for x in own)
    nt = ("the company's adjusted earnings per share on continuing operations where a filing prints it on this basis: "
          + ", ".join(f"{x} {usd(OWN[x][0])}" for x in own) + f" (GAAP {', '.join(usd(GAAPS[x]) for x in own)}; the Q4 {own[1]} to Q4 {own[-1]} releases); 2009 $2.44 and 2010 $6.88 are GAAP "
          f"diluted EPS from continuing operations (no adjusted figure is printed on that basis); Phillips 66, Algeria, Nigeria and Kashagan are in discontinued operations in every year"
          + "".join(f"; {x} is excluded, {LOSS[x]}" for x in gone) + "; 2008 is a loss, $(12.83), and takes the years before it")
    cyc = k == "FY2016"
    w = why(p, [FOCUS16, RISK7, RISKA, CYC] if cyc else [FOCUS, RISK7, RISKA],
            f"the {k} 10-K's own words; " + ("it calls the business cyclical, so CYCLICAL" if cyc else "it does not contain the word cyclical, so DURABLE"))
    h = hist(k, prev)
    o = {"company": C, "exchange": "NYSE", "business_line": INDEP, "eps_excluded": {x: LOSS[x] for x in gone},
         "eps_first_excluded": prev["eps_first_excluded"], "margin_signal_name": "Pre-tax margin change", **h, "published": D(sid),
         "sources": list(dict.fromkeys([sid] + [s for s in (*h["eps_sources"].values(), *h["revenue_sources"].values(), *h["shares_sources"].values(), "CP51")])),
         "fy_label": fl, "normalization": nt, "pe_window_start": "2009-01-01", "prev_fy_margin": round(pt / rv * 100, 2),
         "prev_fy_margin_note": f"{fl} income from continuing operations before income taxes {mil(pt)} / sales and other operating revenues {mil(rv)} ({doc})",
         "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({doc})",
         "prev_fy_sales_growth": pct1(T[k]["rev"][y0], rv), "prev_fy_prod": round(PROD[k][y]), "prev_fy_prod_pct": pct1(PROD[k][y0], PROD[k][y]),
         "prev_fy_pps": None, "prev_fy_pps_pct": None, "franchise_source": doc, "cash_b": round(ca[0] / 1000, 3), "fcf_b": round((cf[0] + cx[0]) / 1000, 3), "fcf_label": fl,
         "fcf_note": f"operating cash flow from continuing operations {mil(cf[0])} less capital expenditures and investments {mil(-cx[0])} ({doc})",
         "groups": [[n, round(v[0] / 1000, 6), pct1(v[1], v[0]) if v[1] else None] for n, v in g.items() if v[0]],
         "groups_basis": f"{fl} sales and other operating revenues by segment after intersegment eliminations ({doc})", "kind": "CYCLICAL" if cyc else "DURABLE", "why": w,
         "last_eps_basis": BASIS[str(fy)], "theme_reads": reads(k)}
    if k in ("FY2013", "FY2014"):
        o["cloud_words"] = f"neither the {k} 10-K nor the one before it contains the word cloud"
    if k != "FY2013":
        o["reserves_words"] = f"counts {RESV[k]:,.0f} million barrels of oil equivalent of net proved reserves at the end of {y}"
        o["transition_quote"] = (quote(p, GHG) + "' and '" + quote(p, GHG2)) if k == "FY2014" else quote(p, PARIS.format("recent " if k == "FY2015" else ""))
    return o


V = [old["history_vintages"][-1]]
for k in KF:
    V.append(vintage(k, V[-1]))
f["history_vintages"] += V[1:]

# ── the quarterly prints: each figure from the release's own supplement, against the year-ago quarter as that supplement shows it ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
PR = []
for (q, fy), (sid, acc, release) in REL.items():
    s, quarter, plain = XP[(q, fy)], f"Q{q} {fy}", fy >= 2016      # from the Q1 2016 supplement no line on discontinued operations
    k0, n, cur, pri = len(LAST_ROW), 5 + q + 1, 5 + q - 1, q - 1    # the year before's four quarters and year, then this year's quarters and year to date
    inc = r"^Sales and other operating revenues"
    rev = row(s, "Sales and other operating revenues", n)
    pt = row(s, r"(Income|Loss|Income \(loss\)) (from continuing operations )?before income taxes", n, after=inc)
    eps = row(s, "Diluted" if plain else "Continuing operations", n, after=inc if plain else [inc, r"^Diluted\s*$"])
    sh = row(s, r"Diluted\*?", n, after=[inc, r"^\s*Average [Cc]ommon [Ss]hares [Oo]utstanding"])
    prod = row(s, r"Total \(MBOED\)", n) if plain else row(s, "Continuing operations, including equity affiliates", n, after=r"^Total \(MBOED\)")
    cash = row(s, r"Cash and Cash Equivalents at End of Period", n)
    debt = row(s, r"Total debt \(\$ Millions\)", n)
    e, e0 = OWN_Q[(q, fy)]
    m, m0 = pt[cur] / rev[cur] * 100, pt[pri] / rev[pri] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": D(sid), "release": release, "release_time": SOURCES[sid]["filed"], "source": sid,
         "raw": {"rev_m": rev[cur], "rev_prior_m": rev[pri], "pretax_m": pt[cur], "pretax_prior_m": pt[pri], "prod_mboed": prod[cur], "prod_prior_mboed": prod[pri],
                 "pps_mbd": None, "pps_prior_mbd": None},
         "sales_b": round(rev[cur] / 1000, 3), "sales_pct": pct1(rev[pri], rev[cur]), "prod_pct": pct1(prod[pri], prod[cur]), "pps_pct": None,
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": grow(e0, e), "diluted_shares_m": round(sh[cur] / 1000, 3), "cash_b": round(cash[cur] / 1000, 3),
         "debt_note": f"total debt ${debt[cur] / 1000:.3f}B",
         "rev_note": f"sales and other operating revenues {mil(rev[cur])} vs {mil(rev[pri])} a year earlier" + ("" if plain else ", both from continuing operations"),
         "prod_note": (f"production {prod[cur]:,.0f} thousand BOE a day (equity affiliates in) vs {prod[pri]:,.0f}" if plain else
                       f"production from continuing operations {prod[cur]:,.0f} thousand BOE a day (equity affiliates in; Algeria, Nigeria and Kashagan out) vs {prod[pri]:,.0f}"),
         "pps_note": "petroleum products sales no longer reported (Phillips 66 separated)",
         "eps_note": f"diluted EPS on the company's adjusted earnings, {usd(e)} vs {usd(e0)} (GAAP {'' if plain else 'from continuing operations '}{usd(eps[cur])} vs {usd(eps[pri])})",
         "next_print": NEXT[q]}
    if q == 4:
        i, j, y = n - 1, 4, str(fy)
        assert (eps[i], rev[i]) == (T["FY" + y]["eps"][y], T["FY" + y]["rev"][y]), (quarter, eps[i])
        tx = row(s, TAX, n, after=inc)
        cf = row(s, "Net Cash Provided by Operating Activities" if plain else "Net cash provided by continuing operations", n)
        cx = row(s, "Capital expenditures and investments", n)
        capex, fl, own = abs(cx[i]), f"FY{fy % 100:02d}", OWN_Y[fy][0]
        ops = "" if plain else "from continuing operations "
        out = y in LOSS
        a = {"fy": fy, "fy_label": fl, "eps": own, "revenue_usd_b": round(rev[i] / 1000, 6), "diluted_shares_m": round(sh[i] / 1000, 3), "margin": round(pt[i] / rev[i] * 100, 2),
             "margin_note": f"{fl} income {ops}before income taxes {mil(pt[i])} / sales and other operating revenues {mil(rev[i])} ({quarter} release)",
             "tax_rate": round(tx[i] / pt[i], 4), "tax_note": f"{fl} provision for income taxes {mil(tx[i])} / pre-tax {mil(pt[i])} ({quarter} release)",
             "sales_growth": pct1(rev[j], rev[i]), "prod": prod[i], "prod_pct": pct1(prod[j], prod[i]), "pps": None, "pps_pct": None, "cash_b": round(cash[i] / 1000, 3),
             "fcf_b": round((cf[i] - capex) / 1000, 3),
             "fcf_note": f"operating cash flow {ops}{mil(cf[i])} less capital expenditures and investments {mil(capex)} ({quarter} release)",
             "note": (f"excluded, {LOSS[y]}" if out else f"the company's adjusted earnings per share on continuing operations, {usd(own)} (GAAP {usd(eps[i])})"),
             "eps_basis": BASIS["2014"] if out else BASIS[y]}      # an excluded year leaves the last kept year's EPS, with its own basis
        if out:
            a["eps_excluded"] = LOSS[y]
        d["fy_actual"] = a
    d["rows"] = LAST_ROW[k0:]
    PR.append(d)
for p in PR:                                     # the full years in the releases against the 10-Ks that followed
    a = p.get("fy_actual")
    if a:
        v, y = V[1 + list(KF).index(f"FY{a['fy']}")], str(a["fy"])
        assert (a["revenue_usd_b"], a["margin"], a["tax_rate"], a["fcf_b"], a["cash_b"], a["diluted_shares_m"], a["prod"]) == (
            v["revenue_usd_b"][y], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["cash_b"], v["diluted_shares_m"][y], v["prev_fy_prod"]), (a, v)
        assert v["eps_normalized"].get(y, a["eps"]) == a["eps"] and v["eps_excluded"].get(y) == a.get("eps_excluded"), y
f["prints"] += PR

# ── outlooks: production volumes, display only ('q': the quarter an outlook covers, None: the year) ───────────────────────────
UNUSED = "a production outlook, no input of method r2 (a volume, not revenue, EPS or a margin)"
G = []


def guide(fy, sid, doc, p, *qs):
    G.append({"fy": fy, "q": None, "published": D(sid), "source": sid, "doc": doc, "display": "' and '".join(quote(p, s) for s in qs), "unused": UNUSED})


guide(2014, "CP59", "Q4 2013 release", R(4, 2013), "Excluding Libya, the company’s 2014 full-year production outlook is unchanged at approximately 1,550 MBOED.")
guide(2014, "CP75", "FY2013 10-K", K["FY2013"], "Full-year 2014 production from continuing operations is expected to be approximately 1,550 MBOED, excluding Libya.")
guide(2014, "CP60", "Q1 2014 release", R(1, 2014), "Excluding Libya, the company’s 2014 full-year production outlook for continuing operations is unchanged at approximately 1,510 to 1,550 MBOED.")
guide(2014, "CP61", "Q2 2014 release", R(2, 2014), "The company is raising the midpoint of its 2014 full-year production outlook for continuing operations, excluding Libya.",
      "Full-year production guidance is now approximately 1,525 to 1,550 MBOED.")
guide(2014, "CP62", "Q3 2014 release", R(3, 2014), "Full-year 2014 production from continuing operations, excluding Libya, is expected to be approximately 1,525 to 1,535 MBOED.")
Q15 = "The company expects to deliver 2 to 3 percent production growth in 2015 from continuing operations, excluding Libya."
guide(2015, "CP63", "Q4 2014 release", R(4, 2014), Q15)
guide(2015, "CP76", "FY2014 10-K", K["FY2014"], Q15)
guide(2015, "CP64", "Q1 2015 release", R(1, 2015), "The company is on track to meet its previously stated target of 2 to 3 percent production growth in 2015 from continuing operations, excluding Libya.")
guide(2015, "CP65", "Q2 2015 release", R(2, 2015), "The company is on track to achieve the higher end of its 2015 production target of 2 to 3 percent growth compared with 2014 production from "
      "continuing operations, excluding Libya.")
guide(2015, "CP66", "Q3 2015 release", R(3, 2015), "Full-year 2015 production guidance is 1,585 to 1,595 MBOED, resulting in expected year-over-year growth of 3 to 4 percent from continuing "
      "operations, excluding Libya.")
guide(2016, "CP67", "Q4 2015 release", R(4, 2015), "Consistent with the capital reductions, the company has revised its full-year 2016 production guidance to be essentially flat with 2015 "
      "production of 1,525 MBOED, which excludes 64 MBOED for the full-year impact of completed dispositions.")
guide(2016, "CP77", "FY2015 10-K", K["FY2015"], "Consistent with our revised 2016 operating plan announced in February 2016, our full-year 2016 production from continuing operations is expected "
      "to be flat with 2015 production of 1,525 MBOED, which excludes 64 MBOED for the full-year impact of completed dispositions.")
guide(2016, "CP68", "Q1 2016 release", R(1, 2016), "The company expects to meet its previously stated full-year 2016 production guidance of approximately 1,525 MBOED, in line with 2015 "
      "production adjusted for 64 MBOED for the full-year impact of 2015 dispositions.")
guide(2016, "CP69", "Q2 2016 release", R(2, 2016), "The company is increasing its full-year 2016 production guidance to 1,540 to 1,570 MBOED, reflecting strong year-to-date performance across "
      "most of the portfolio.")
guide(2016, "CP70", "Q3 2016 release", R(3, 2016), "The company increased the midpoint of full-year 2016 production guidance to 1,565 MBOED, reflecting a range of 1,560 to 1,570 MBOED on strong "
      "year-to-date performance across Lower 48, Europe and Asia Pacific.")
guide(2017, "CP71", "Q4 2016 release", R(4, 2016), "Full-year 2017 production is expected to be 1,540 to 1,570 MBOED.", "Production guidance for 2017 excludes Libya and the impact of future dispositions.")
guide(2017, "CP78", "FY2016 10-K", K["FY2016"], "Full-year 2017 production is expected to be 1,540 to 1,570 MBOED.")
guide(2017, "CP73", "Q2 2017 release", R(2, 2017), "Third-quarter 2017 production is expected to be 1,170 to 1,210 MBOED, which excludes Libya and reflects expected impacts from the San Juan, "
      "Barnett and Panhandle dispositions.", "The company’s full-year production on the same basis is expected to be 1,340 to 1,370 MBOED.")
guide(2017, "CP74", "Q3 2017 release", R(3, 2017), "Fourth-quarter and full-year 2017 production is expected to be 1,195 to 1,235 MBOED and 1,350 to 1,360 MBOED, respectively.",
      "This excludes Libya and reflects expected impacts from the Barnett disposition.")
f["guides"] += sorted(G, key=lambda g: g["published"])

# ── dividends and repurchases, each from the filing that states them ─────────────────────────────────────────────────────────
src("CP79", "0001193125-14-294917", f"{C} 10-Q for the second quarter of 2014", "$0.73 a quarter")
src("CP80", "0001104659-17-020011", f"{C} 8-K: the agreement to sell Canadian assets to Cenovus (exhibit 99.1)", "the consideration, pending; the repurchase authorization")
src("CP81", "0001104659-17-033735", f"{C} 8-K: the sale to Cenovus completed", "the consideration received")
src("CP82", "0001104659-17-042332", f"{C} 8-K: the agreement to sell the Barnett (Items 2.06 and 7.01)", "the price and the impairment to be recognized")
Q214 = path("0001193125-14-294917", "10-Q__*.rows.txt")
C17, X17 = path("0001104659-17-020011", "8-K__*.rows.txt"), path("0001104659-17-020011", "EX-99.1__*.rows.txt")
D17, B17 = path("0001104659-17-033735", "8-K__*.rows.txt"), path("0001104659-17-042332", "8-K__*.rows.txt")


def div(sid, q, dq, *cap):
    f["dividends"].append({"published": D(sid), "source": sid, "quarterly": q, "note": f"${q:.3f}".rstrip("0") * (q == 0.265) + f"${q:.2f}" * (q != 0.265) + f" a quarter: '{quote(*dq)}'",
                           "capital": " and ".join(f"'{quote(*c)}'" for c in cap) + f"; dividend ${q:g} a quarter"})


div("CP75", 0.69, (K["FY2013"], "Additionally, on February 5, 2014, we announced a dividend of 69 cents per share."),
    (K["FY2013"], "Our share repurchase program announced on December 2, 2011, to repurchase up to $10 billion of common stock expired on December 2, 2013."),
    (K["FY2013"], "Approximately $5.1 billion of shares were repurchased under the program since its inception."))
div("CP79", 0.73, (Q214, "In July 2014, we announced a 5.8 percent increase in the quarterly dividend rate to 73 cents per share."),
    (R(2, 2014), "“This quarter is evidence of our commitment to deliver annual production and margin growth of 3 to 5 percent, while returning capital to shareholders through an attractive "
                 "dividend,” said Ryan Lance, chairman and CEO."))
div("CP65", 0.74, (R(2, 2015), "Increased quarterly dividend to $0.74 per share in July."),
    (R(2, 2015), "In July, we announced an increase to our quarterly dividend as part of our ongoing commitment to return value to shareholders."))
div("CP67", 0.25, (R(4, 2015), "The company announced that its board of directors approved a reduction in the company’s quarterly dividend to 25 cents per share, compared with the previous "
                               "quarterly dividend of 74 cents per share."),
    (R(4, 2015), "The decision to reduce the dividend was a difficult one."),
    (R(4, 2015), "We still intend to provide a competitive dividend, while significantly lowering the breakeven price for the company and substantially reducing the level of borrowing in 2016."))
div("CP78", 0.265, (K["FY2016"], "On January 31, 2017, we announced that our Board of Directors approved an increase in the quarterly dividend to $0.265 per share, compared with the previous "
                                 "quarterly dividend of $0.25 per share."),
    (K["FY2016"], "As a result, we have set a priority to increase our dividend rate annually and purchase up to $3 billion of our common stock over the next three years."))
f["dividends"].append({"published": D("CP80"), "source": "CP80", "quarterly": 0.265, "note": "$0.265 a quarter (announced on January 31, 2017)",
                       "capital": "'" + quote(X17, "The ConocoPhillips board of directors approved an increase in the existing share repurchase authorization to a total of $6 billion, which is "
                                                    "double the previous $3 billion authorization.") + "'; dividend $0.265 a quarter"})
f["dividends"].sort(key=lambda d: d["published"])

# ── disposals and the arbitration award: text only, each from the filing that makes it public ────────────────────────────────
DEALS = [
    ("CP59", "disposals:", [(R(4, 2013), "During the fourth quarter, the company sold its interests in Kashagan and the Algeria business.")], "in discontinued operations"),
    ("CP61", "disposals:", [(R(2, 2014), "In July 2014, the company completed the sale of its interest in the upstream affiliates of its Nigerian business and transferred its interest in Brass "
                                         "LNG to the remaining shareholders.")], "in discontinued operations"),
    ("CP67", "disposals:", [(R(4, 2015), "Completed approximately $2 billion of non-core asset dispositions across the portfolio.")], "in the figures as published"),
    ("CP71", "disposals:", [(R(4, 2016), "Generated proceeds of $1.3 billion from asset dispositions.")], "in the figures as published"),
    ("CP78", "arbitration:", [(K["FY2016"], "In February 2017, the tribunal unanimously awarded Burlington $380 million for Ecuador’s unlawful expropriation and breach of the U.S.-Ecuador bilateral "
                                            "investment treaty."), (K["FY2016"], "Ecuador recently filed a request for annulment of this decision with ICSID.")], "in no figure"),
    ("CP80", "disposal agreed:", [(X17, "ConocoPhillips Announces Sale of Foster Creek Christina Lake Partnership Interest and Western Canada Deep Basin Gas Assets to Cenovus for $13.3 Billion"),
                                  (C17, "The FCCL Interest and WCBU Assets are to be acquired by Cenovus for total consideration comprised of $10.6 billion in cash (subject to closing adjustments "
                                        "and the exercise of rights of first refusal on certain assets) and 208,000,000 common shares issued by Cenovus")], "pending: in no figure"),
    ("CP72", "disposals agreed:", [(R(1, 2017), "Announced strategic Canada and San Juan Basin asset dispositions in March and April, respectively, for total consideration of more than $16 "
                                                "billion.")], "pending: production and revenue still hold them"),
    ("CP81", "disposal completed:", [(D17, "On May 17, 2017 (the “Closing”), ConocoPhillips (the “Company”) completed its previously announced sale to Cenovus Energy Inc. (“Cenovus”) of the "
                                           "Company’s 50 percent non-operated interest in the FCCL Partnership, the owner of the Foster Creek, Christina Lake and Narrows Lake oil sands projects in "
                                           "northeast Alberta (“FCCL”), as well as the majority of the Company’s western Canada gas assets")], "in no reported quarter yet"),
    ("CP82", "disposal agreed:", [(B17, "As a result of the Purchase and Sale Agreement, the Company will classify Barnett as held for sale and will recognize a non-cash impairment of approximately "
                                        "$0.6 billion pre-tax, or approximately $0.4 billion after tax, during the second quarter of 2017 reflecting the difference between the purchase price and the "
                                        "net book value for Barnett.")], "in no reported quarter yet"),
    ("CP73", "disposals:", [(R(2, 2017), "Closed Canada transaction, announced San Juan and Barnett asset dispositions for total consideration of up to $3.3 billion, and signed an agreement in July "
                                         "for the sale of Panhandle.")], "Canada in the figures only to its closing"),
    ("CP74", "disposals:", [(R(3, 2017), "Closed San Juan and Panhandle dispositions.")], "in the figures only to their closing")]
f["deals"] += [{"published": D(s), "source": s, "label": lab, "text": " and ".join(f"'{quote(*q)}'" for q in qs) + f" ({st})"} for s, lab, qs, st in DEALS]
f["deals"].sort(key=lambda x: x["published"])

# ── the price series against the 10-Ks' own NYSE tables ──────────────────────────────────────────────────────────────────────
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}
assert not [v for v in chart["events"]["splits"].values() if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "2012-05-01"], "a later Yahoo factor"
K12 = lambda d: 1.311791 if d < "2012-05-01" else 1.0
for k, y1 in Y5.items():
    worst = 0
    for nth, y in enumerate((y1, y1 - 1)):
        for name, (a, b) in QM.items():
            hi, lo, _ = row(K[k], name, 3, after=r"^High \| Low \| Dividends", nth=nth)
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] * K12(d) for d in ds) / hi - 1), abs(min(PX[d][1] * K12(d) for d in ds) / lo - 1))
    f["price_check_pct"][f"{NEW}: {k} 10-K, {y1 - 1}-{y1}"] = round(worst * 100, 2)
    s = row(K[k], f"Closing Stock Price at December 31, {y1}", 1)[0]
    d = max(x for x in TDAYS if x <= f"{y1}-12-31")
    f["price_check_pct"][f"{NEW}: close of {d} ({k} 10-K ${s:.2f})"] = round(abs(PX[d][2] / s - 1) * 100, 3)
print("largest gap between Yahoo's prices and the 10-Ks', %:", {k: v for k, v in f["price_check_pct"].items() if NEW in k})
f["sources"] = dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
with open(os.path.join(SP, "checklist_cop_2014.json"), "w") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
print("checklist strings:", sum(len(v) for v in CHECK.values()))
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "prod", p["raw"]["prod_mboed"], p["prod_pct"], "m", p["pretax_margin"], p["margin_bp"],
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["cash_b"], p["debt_note"])
for v in V[1:]:
    print(v["published"], v["eps_normalized"], v["eps_excluded"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"],
          v["prev_fy_prod"], v["prev_fy_prod_pct"], v["sources"])
