#!/usr/bin/env python3
"""Extend retro/facts/COP.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_cop.py, gen_cop_2010.py and gen_cop_2014.py, whose reading helpers are copied here: each figure is read
from its own labelled row (the row text is kept in the fact), every rate, margin and change is computed, every quoted sentence is asserted
word for word in its own filing, and a verbatim checklist is written. No filing accepted after 2021-12-31 is read. The downloads (keep
them outside the repository; the HTML of the FY2019 and FY2020 10-Ks, of the 8-K of 2020-11-16 and of the 10-Qs from 2020 places each line by
position, so pos2rows.py writes their rows):

    python3 retro/tools/edgar.py index 1163165 <dir>/cop
    python3 retro/tools/edgar.py fetch 1163165 <dir>/cop --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/cop/pos2rows.py <dir>/cop/tenk/0001193125-20-039954/10-K__*.htm <dir>/cop/tenk/0001562762-21-000027/10-K__*.htm \\
        <dir>/cop/eightk/0001562762-20-000421/EX-99.1__*.htm <dir>/cop/tenq/0001562762-*/10-Q__*.htm

    python3 -I retro/generators/cop/gen_cop_2018.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/COP.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cop_2018.json

Without --facts-in the sheet on disk is cut back to its facts of 2008-2017. Either way its SHA-256 must be the committed 2008-2017 sheet's.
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
START, CUT, OLD_END, NEW = "2018-01-01", "2021-12-31", "2017-12-31", "2018-2021"
OLD_SHA = "c2f7ab13efda7dfff7960ccb77cf5ce40ddae1d7d0807389df9d11614f0b0dbd"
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
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "cop", "*", acc, pat))
    hits = [x for x in hits if x.endswith(".pos.rows.txt")] or hits          # pos2rows.py's rows, where the HTML needs them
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
REL = {(4, 2017): ("CP83", "0001157523-18-000186", "Feb 1"), (1, 2018): ("CP84", "0001157523-18-000817", "Apr 26"),
       (2, 2018): ("CP85", "0001157523-18-001539", "Jul 26"), (3, 2018): ("CP86", "0001157523-18-002141", "Oct 25"),
       (4, 2018): ("CP87", "0001157523-19-000196", "Jan 31"), (1, 2019): ("CP88", "0001157523-19-000952", "Apr 30"),
       (2, 2019): ("CP89", "0001157523-19-001619", "Jul 30"), (3, 2019): ("CP90", "0001157523-19-002117", "Oct 29"),
       (4, 2019): ("CP91", "0001157523-20-000143", "Feb 4"), (1, 2020): ("CP92", "0001157523-20-000612", "Apr 30"),
       (2, 2020): ("CP93", "0001157523-20-001070", "Jul 30"), (3, 2020): ("CP94", "0001157523-20-001371", "Oct 29"),
       (4, 2020): ("CP95", "0001157523-21-000121", "Feb 2"), (1, 2021): ("CP96", "0001157523-21-000576", "May 4"),
       (2, 2021): ("CP97", "0001157523-21-000976", "Aug 3"), (3, 2021): ("CP98", "0001157523-21-001302", "Nov 2")}
RP, XP = {}, {}
for (q, fy), (sid, acc, _) in REL.items():
    src(sid, acc, f"{C} Q{q} {fy} results (8-K exhibits 99.1 and 99.2)", f"Q{q} {fy}: revenues, pre-tax income, diluted EPS, production, cash and debt"
        + ("; the full year" if q == 4 else ""))
    RP[(q, fy)], XP[(q, fy)] = path(acc, "EX-99.1__*.rows.txt"), path(acc, "EX-99.2__*.rows.txt")
R = lambda q, fy: RP[(q, fy)]
# the company's adjusted earnings per share: this quarter, the year-ago quarter and, on a Q4 release, this year and the one before
OWN_Q, OWN_Y = {}, {}
for (q, fy), p in RP.items():                    # one row, dollars in millions and per share side by side
    v = row(p, r"Adjusted earnings / \(loss\)", 4 if q == 1 else 8)[1::2]
    OWN_Q[(q, fy)] = (v[0], v[1])
    if q == 4:
        OWN_Y[fy] = (v[2], v[3])
assert OWN_Y == {2017: (0.60, -2.66), 2018: (4.54, 0.60), 2019: (3.59, 4.54), 2020: (-0.97, 3.59)}, OWN_Y
was = {(p["q"], p["fy"]): p["eps_q"] for p in old["prints"]}
was.update({k: v[0] for k, v in OWN_Q.items()})
moved = {(q, fy): (was[(q, fy - 1)], e0) for (q, fy), (e, e0) in OWN_Q.items() if e0 != was[(q, fy - 1)]}
print("year-ago adjusted figures restated in the next release:", moved)

# ── the annual filings: the FY2017-FY2020 10-Ks and the 8-K that files the FY2019 statements again on new segments ──────────────
KF = {"FY2017": ("CP99", "0001193125-18-049729"), "FY2018": ("CP100", "0001193125-19-043841"),
      "FY2019": ("CP101", "0001193125-20-039954"), "FY2020": ("CP102", "0001562762-21-000027")}
Y5 = {k: int(k[2:]) for k in KF}
K = {}
for k, (sid, acc) in KF.items():
    src(sid, acc, f"{C} {k} 10-K", f"history vintage {k}; dividend; the 'why'; the live themes")
    K[k] = path(acc, "10-K__*.rows.txt")
    t = text(K[k])[0]
    # the themes' readings and the durability label rest on these words
    assert not re.search(r"e-commerce|electronic commerce|online retail|\bamazon|streaming|outsourc|electric vehicle|electric car|crypto|bitcoin|blockchain", t, re.I), k
    cl = re.findall(r"\bcloud\w*", t, re.I)
    assert len(cl) == (1 if k == "FY2019" else 0) and (not cl or "imaging beneath the gas cloud in support of future" in t), (k, cl)
    assert "in a cyclical business" in t, k
RECAST = "0001562762-20-000421"
src("CP103", RECAST, f"{C} 8-K: Items 1, 2, 7, 8 and 15 of the FY2019 10-K filed again on the realigned segments (exhibit 99.1)", "FY2019 sales by segment")
K20 = path(RECAST, "EX-99.1__*.rows.txt")
T, PT, TX, SH, PROD, RESV = {}, {}, {}, {}, {}, {}
ITEM6 = r"^Item 6\.? *\|? *SELECTED FINANCIAL DATA"
INC = [r"^Consolidated Income Statement( \|)? ConocoPhillips$", r"^Revenues and Other Income\s*$"]
TAX = r"(Provision( \(benefit\))? for income taxes|Income tax (provision( \(benefit\))?|benefit))"


def annual(p, last, five):
    """the figures of an annual filing: five years of revenue and EPS where it has selected data, else the statements' three"""
    y5, y3 = [str(last - i) for i in range(5)], [str(last - i) for i in range(3)]
    s3 = row(p, "Sales and other operating revenues", 3, after=INC)
    e3 = row(p, "Diluted", 3, after=INC)
    t = {"rev": dict(zip(y3, s3)), "eps": dict(zip(y3, e3))}
    if five:
        t5 = {"rev": dict(zip(y5, row(p, "Sales and other operating revenues", 5, after=ITEM6))),
              "eps": dict(zip(y5, row(p, "Diluted", 5, after=[ITEM6, r"^Sales and other operating revenues"])))}
        assert all(t5[v][y] == t[v][y] for v in t for y in y3)
        t = t5
    pt = dict(zip(y3, row(p, r"Income (\(loss\) )?before income taxes|Loss before income taxes", 3, after=INC)))
    tx = dict(zip(y3, row(p, TAX, 3, after=INC)))
    sh = dict(zip(y3, [round(v / 1000, 3) for v in row(p, "Diluted", 3, after=INC + [r"^Average Common Shares Outstanding"])]))
    prod = dict(zip(y3, row(p, r"Total Production( \(MBOED\)(\*+|\(3\))?)?", 3)))
    return t, pt, tx, sh, prod, row(p, "Total company", 3, after=r"^Net Proved Reserves at December 31")[0]


for k, last in Y5.items():
    T[k], PT[k], TX[k], SH[k], PROD[k], RESV[k] = annual(K[k], last, k != "FY2020")      # the FY2020 10-K has no table of selected data
assert not re.search("Item 6. SELECTED FINANCIAL DATA", text(K["FY2020"])[0])
assert annual(K20, 2019, False) == ({v: {y: T["FY2019"][v][y] for y in ("2019", "2018", "2017")} for v in ("rev", "eps")}, *(x["FY2019"] for x in (PT, TX, SH, PROD, RESV))), "the recast"
# no filing of the range restates a year already in the history: EPS from continuing operations and revenue as first reported
for v in ("rev", "eps"):
    seen = ({y: round(x * 1000, 3) for y, x in old["history_vintages"][-1]["revenue_usd_b"].items()} if v == "rev" else
            {"2009": 2.44, "2010": 6.88, "2011": 5.14, "2012": 5.91, "2013": 6.43, "2014": 4.60, "2015": -3.58, "2016": -2.91})
    for k in KF:
        for y, x in T[k][v].items():
            assert seen.setdefault(y, x) == x, (k, v, y, x, seen[y])

# ── EPS: the company's adjusted earnings per share, each year from its own Q4 release; 2009 and 2010 at GAAP as before; a year that is a
#    loss on that figure too is excluded (the XOM FY2020 and FCX rule) ──────────────────────────────────────────────────────────
OWN = {"2011": (5.75, "CP43"), "2012": (5.37, "CP43"), "2013": (5.70, "CP59"), "2014": (5.30, "CP63"), "2017": (0.60, "CP83"), "2018": (4.54, "CP87"),
       "2019": (3.59, "CP91")}
assert all(OWN[str(y)][0] == OWN_Y[y][0] for y in (2017, 2018, 2019))
LOSS = {**old["history_vintages"][-1]["eps_excluded"],
        "2020": f"a loss: {usd(T['FY2020']['eps']['2020'])} diluted (GAAP), {usd(OWN_Y[2020][0])} on the company's adjusted earnings"}
assert OWN_Y[2020][0] < 0 and T["FY2020"]["eps"]["2020"] < 0 and list(LOSS) == ["2015", "2016", "2020"]
GAAPS = {"2011": 5.14, "2012": 5.91, "2013": 6.43, "2014": 4.60, **{str(y): T[f"FY{y}"]["eps"][str(y)] for y in (2017, 2018, 2019)}}
KEEP = {k: [y for y in OWN if Y5[k] - 9 <= int(y) <= Y5[k]] for k in KF}


def hist(k, prev):
    """the ten fiscal years to the latest one (from 2009), each from the latest filing that reports it; the loss years leave the EPS only"""
    last, sid, o = Y5[k], KF[k][0], {}
    for a, s, new in (("eps_normalized", "eps_sources", T[k]["eps"]), ("revenue_usd_b", "revenue_sources", {y: round(v / 1000, 6) for y, v in T[k]["rev"].items()}),
                      ("diluted_shares_m", "shares_sources", SH[k])):
        v, w = {**prev[a], **new}, {**prev[s], **dict.fromkeys(new, sid)}
        ys = [str(y) for y in range(max(2009, last - 9), last + 1)]
        if a == "eps_normalized":
            for y in KEEP[k]:
                v[y], w[y] = OWN[y]
            ys = [y for y in ys if y not in LOSS]
        o[a], o[s] = {y: v[y] for y in ys}, {y: w[y] for y in ys}
    return o


def why(p, qs, note):
    return " ".join(f"'{quote(p, s)}'" for s in qs) + f" ({note})"


INDEP = "independent oil and gas exploration and production"
FOCUS16 = "ConocoPhillips is the world’s largest independent exploration and production (E&P) company, based on proved reserves and production of liquids and natural gas."
RISK7 = "Our operating results, our future rate of growth and the carrying value of our assets are exposed to the effects of changing commodity prices."
RISKA = "Our revenues, operating results and future rate of growth are highly dependent on the prices we receive for our crude oil, bitumen, natural gas, {} and LNG."
CYC = "We believe {} strength is critical in a cyclical business such as ours."
WHY = {"FY2017": [FOCUS16, RISK7, RISKA.format("natural gas liquids"), CYC.format("financial")],
       "FY2018": [FOCUS16, RISK7, RISKA.format("natural gas liquids"), CYC.format("financial")],
       "FY2019": ["ConocoPhillips is an independent E&P company with operations and activities in 17 countries.", RISK7, RISKA.format("NGLs"), CYC.format("balance sheet")],
       "FY2020": ["ConocoPhillips is an independent E&P company headquartered in Houston, Texas with operations and activities in 15 countries.",
                  "The oil and gas business is fundamentally a commodity business and our revenues, operating results and future rate of growth are highly dependent on the prices "
                  "we receive for crude oil, bitumen, natural gas, NGLs and LNG.", CYC.format("balance sheet")]}
PARIS = ("Demand for our products may also be adversely affected by conservation plans and efforts undertaken in response to global climate change, including plans developed in "
         "connection with the Paris climate conference in December 2015.")
AGREED = ("The implementation of current agreements and regulatory measures, as well as any future agreements or measures addressing climate change and {} emissions, may adversely "
          "impact the demand for our products, impose taxes on our products or operations or require us to purchase emission credits or reduce emission of {} from our operations.")
CLIMATE = {"FY2017": PARIS, "FY2018": AGREED.format("greenhouse gas", "greenhouse gases"), "FY2019": AGREED.format("GHG", "GHGs"), "FY2020": AGREED.format("GHG", "GHGs")}
SEG = ("Alaska", "Lower 48", "Canada", "Europe and North Africa", "Asia Pacific and Middle East", "Other International", "Corporate and Other")
SEG20 = ("Alaska", "Lower 48", "Canada", "Europe, Middle East and North Africa", "Asia Pacific", "Other International", "Corporate and Other")
ELIM = {"FY2017": SEG[1:3] + SEG[3:5], "FY2018": SEG[1:3], "FY2019": SEG[1:3], "FY2020": SEG20[:4], "recast": SEG[1:3]}      # segments shown before and after eliminations
BASIS = {y: f"the company's adjusted earnings; GAAP {usd(GAAPS[y])}" for y in GAAPS}


def reads(k):
    """each live theme read on the 10-K's own words (the FCX 2014-2017 encoding); the words' absence is asserted above"""
    o = {"OFFSHORE": "out of scope, offshore delivery of consulting and IT services is not an oil and gas producer's business",
         "CLOUD": "out of scope, the 10-K uses the word cloud only of a gas cloud under seismic imaging" if k == "FY2019" else "out of scope, the 10-K does not contain the word cloud",
         "ECOMMERCE": "out of scope, the 10-K names neither e-commerce nor Amazon",
         "STREAMING": "out of scope, the 10-K does not contain the word streaming",
         "ENERGY_TRANSITION": f"in scope, the 10-K counts {RESV[k]:,.0f} million barrels of oil equivalent of net proved oil and gas reserves and names climate policy as a risk"}
    if k != "FY2017":
        o["EV"] = "out of scope, the company makes no vehicles or parts and retails no fuel, and the 10-K does not name electric vehicles"
    if k in ("FY2019", "FY2020"):
        o["CRYPTO"] = "out of scope, the company runs no payments network, bank or exchange, and the 10-K names neither cryptocurrencies nor blockchains"
    return o


def segments(p, names, elim, rev):
    seg = r"^Sales and Other Operating Revenues\s*$"
    g = {n: row(p, re.escape(n), 3, after=seg, nth=1 if n in elim else 0) for n in names}
    tot = row(p, "Consolidated sales and other operating revenues", 3, after=seg)
    assert all(sum(v[i] for v in g.values()) == tot[i] for i in range(3)) and tot[0] == rev, (p, g, tot)
    return [[n, round(v[0] / 1000, 6), pct1(v[1], v[0]) if v[1] else None] for n, v in g.items() if v[0]]


def vintage(k, prev):
    y, y0 = str(Y5[k]), str(Y5[k] - 1)
    p, sid, fl, doc = K[k], KF[k][0], f"FY{Y5[k] % 100:02d}", f"{k} 10-K"
    pt, rv, tx = PT[k][y], T[k]["rev"][y], TX[k][y]
    flow = r"^Consolidated Statement of Cash Flows( \|)? ConocoPhillips$"
    cf = row(p, "Net Cash Provided by Operating Activities", 3, after=flow)
    cx = row(p, "Capital expenditures and investments", 3, after=[flow, r"^Cash Flows [Ff]rom Investing Activities"])
    ca = row(p, "Cash and cash equivalents", 2, after=r"^Consolidated Balance Sheet( \|)? ConocoPhillips$")
    own, ys = KEEP[k], range(max(2009, Y5[k] - 9), Y5[k] + 1)
    gone, fy = [x for x in LOSS if int(x) in ys], own[-1]
    gaap = [x for x in ("2009", "2010") if int(x) in ys]
    nt = ("the company's adjusted earnings per share where a filing prints it on this basis: " + ", ".join(f"{x} {usd(OWN[x][0])}" for x in own)
          + f" (GAAP {', '.join(usd(GAAPS[x]) for x in own)}; each from the release of its fourth quarter or, for 2011, the next year's)"
          + ("; " + " and ".join(f"{x} {usd({'2009': 2.44, '2010': 6.88}[x])}" for x in gaap) + (" are" if len(gaap) > 1 else " is") + " GAAP diluted EPS from continuing operations (no "
             "adjusted figure is printed on that basis)" if gaap else "")
          + "; Phillips 66, Algeria, Nigeria and Kashagan are in discontinued operations in every year"
          + "".join(f"; {x} is excluded, {LOSS[x]}" for x in gone) + ("; 2008 is a loss, $(12.83), and takes the years before it" if k == "FY2017" else ""))
    h = hist(k, prev)
    return {"company": C, "exchange": "NYSE", "business_line": INDEP, "eps_excluded": {x: LOSS[x] for x in gone},
            "eps_first_excluded": prev["eps_first_excluded"] if k == "FY2017" else {}, "margin_signal_name": "Pre-tax margin change", **h, "published": D(sid),
            "sources": list(dict.fromkeys([sid] + [s for s in (*h["eps_sources"].values(), *h["revenue_sources"].values(), *h["shares_sources"].values(), *(["CP51"] if gaap else []))])),
            "fy_label": fl, "normalization": nt, "pe_window_start": "2009-01-01" if k == "FY2017" else None, "prev_fy_margin": round(pt / rv * 100, 2),
            "prev_fy_margin_note": f"{fl} income before income taxes {mil(pt)} / sales and other operating revenues {mil(rv)} ({doc})",
            "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({doc})",
            "prev_fy_sales_growth": pct1(T[k]["rev"][y0], rv), "prev_fy_prod": round(PROD[k][y]), "prev_fy_prod_pct": pct1(PROD[k][y0], PROD[k][y]),
            "prev_fy_pps": None, "prev_fy_pps_pct": None, "franchise_source": doc, "cash_b": round(ca[0] / 1000, 3), "fcf_b": round((cf[0] + cx[0]) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"operating cash flow {mil(cf[0])} less capital expenditures and investments {mil(-cx[0])} ({doc})",
            "groups": segments(p, SEG20 if k == "FY2020" else [n for n in SEG if (k, n) != ("FY2018", "Other International")], ELIM[k], rv),
            "groups_basis": f"{fl} sales and other operating revenues by segment after intersegment eliminations ({doc})", "kind": "CYCLICAL",
            "why": why(p, WHY[k], f"the {k} 10-K's own words; it calls the business cyclical, so CYCLICAL"), "last_eps_basis": BASIS[fy], "theme_reads": reads(k),
            "reserves_words": f"counts {RESV[k]:,.0f} million barrels of oil equivalent of net proved reserves at the end of {y}", "transition_quote": quote(p, CLIMATE[k])}


V = [old["history_vintages"][-1]]
for k in KF:
    if k == "FY2020":                            # the FY2019 vintage again on the segments of the 8-K of 2020-11-16: the split of revenue only
        r = copy.deepcopy(V[-1])
        r.update(published=D("CP103"), sources=["CP103"] + r["sources"], groups=segments(K20, SEG20, ELIM["recast"], T["FY2019"]["rev"]["2019"]),
                 groups_basis=f"FY19 sales and other operating revenues by segment after intersegment eliminations, the segments as realigned (8-K of {D('CP103')})")
        V.append(r)
    V.append(vintage(k, V[-1]))
quote(K20, "The segments have been renamed the Asia Pacific segment and the Europe, Middle East and North Africa segment.") if "The segments have been renamed" in text(K20)[0] else None
f["history_vintages"] += V[1:]
VK = {v["fy_label"]: v for v in reversed(V)}      # each year's 10-K

# ── the quarterly prints: each figure from the release's own supplement, against the year-ago quarter as that supplement shows it ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
PR = []
seenq = {(p["q"], p["fy"]): p["raw"] for p in old["prints"]}
for (q, fy), (sid, acc, release) in REL.items():
    s, quarter = XP[(q, fy)], f"Q{q} {fy}"
    k0, n, cur, pri = len(LAST_ROW), 5 + q + 1, 5 + q - 1, q - 1    # the year before's four quarters and year, then this year's quarters and year to date
    inc = r"^Sales and other operating revenues"
    rev = row(s, "Sales and other operating revenues", n)
    pt = row(s, r"(Income|Loss|Income \(loss\)) before income taxes", n, after=inc)
    eps = row(s, "Diluted", n, after=inc)
    sh = row(s, r"Diluted\*?", n, after=[inc, r"^\s*Average [Cc]ommon [Ss]hares [Oo]utstanding"])
    prod = row(s, r"Total \(MBOED\)", n)
    limited = fy == 2018 and q < 4                # these three supplements print cash only with the restricted cash in it
    cash = row(s, "Cash, Cash Equivalents and Restricted Cash at End of Period" if limited else r"Cash and Cash Equivalents at End of Period" if (q, fy) == (4, 2017) else
               "Cash and cash equivalents", n)
    debt = row(s, r"Total debt \(\$ Millions\)", n)
    e, e0 = OWN_Q[(q, fy)]
    m, m0 = pt[cur] / rev[cur] * 100, pt[pri] / rev[pri] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": D(sid), "release": release, "release_time": SOURCES[sid]["filed"], "source": sid,
         "raw": {"rev_m": rev[cur], "rev_prior_m": rev[pri], "pretax_m": pt[cur], "pretax_prior_m": pt[pri], "prod_mboed": prod[cur], "prod_prior_mboed": prod[pri],
                 "pps_mbd": None, "pps_prior_mbd": None},
         "sales_b": round(rev[cur] / 1000, 3), "sales_pct": pct1(rev[pri], rev[cur]), "prod_pct": pct1(prod[pri], prod[cur]), "pps_pct": None,
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": grow(e0, e), "diluted_shares_m": round(sh[cur] / 1000, 3), "cash_b": round(cash[cur] / 1000, 3),
         "debt_note": ("restricted cash included, " if limited else "") + f"total debt ${debt[cur] / 1000:.3f}B",
         "rev_note": f"sales and other operating revenues {mil(rev[cur])} vs {mil(rev[pri])} a year earlier",
         "prod_note": f"production {prod[cur]:,.0f} thousand BOE a day (equity affiliates in) vs {prod[pri]:,.0f}",
         "pps_note": "petroleum products sales no longer reported (Phillips 66 separated)",
         "eps_note": f"diluted EPS on the company's adjusted earnings, {usd(e)} vs {usd(e0)} (GAAP {usd(eps[cur])} vs {usd(eps[pri])})",
         "next_print": NEXT[q]}
    o = seenq[(q, fy - 1)]                       # the year-ago quarter as its own release printed it
    for a, b in (("rev_m", "rev_prior_m"), ("pretax_m", "pretax_prior_m"), ("prod_mboed", "prod_prior_mboed")):
        if o[a] != d["raw"][b]:
            print("restated year-ago figure:", quarter, a, o[a], "->", d["raw"][b])
    seenq[(q, fy)] = d["raw"]
    if q == 4:
        i, j, y = n - 1, 4, str(fy)
        assert (eps[i], rev[i]) == (T["FY" + y]["eps"][y], T["FY" + y]["rev"][y]), (quarter, eps[i])
        tx = row(s, TAX, n, after=inc)
        cf = row(s, "Net Cash Provided by Operating Activities", n)
        cx = row(s, "Capital expenditures and investments", n)
        capex, fl, own = abs(cx[i]), f"FY{fy % 100:02d}", OWN_Y[fy][0]
        out = y in LOSS
        a = {"fy": fy, "fy_label": fl, "eps": own, "revenue_usd_b": round(rev[i] / 1000, 6), "diluted_shares_m": round(sh[i] / 1000, 3), "margin": round(pt[i] / rev[i] * 100, 2),
             "margin_note": f"{fl} income before income taxes {mil(pt[i])} / sales and other operating revenues {mil(rev[i])} ({quarter} release)",
             "tax_rate": round(tx[i] / pt[i], 4), "tax_note": f"{fl} provision for income taxes {mil(tx[i])} / pre-tax {mil(pt[i])} ({quarter} release)",
             "sales_growth": pct1(rev[j], rev[i]), "prod": prod[i], "prod_pct": pct1(prod[j], prod[i]), "pps": None, "pps_pct": None, "cash_b": round(cash[i] / 1000, 3),
             "fcf_b": round((cf[i] - capex) / 1000, 3),
             "fcf_note": f"operating cash flow {mil(cf[i])} less capital expenditures and investments {mil(capex)} ({quarter} release)",
             "note": (f"excluded, {LOSS[y]}" if out else f"the company's adjusted earnings per share, {usd(own)} (GAAP {usd(eps[i])})"),
             "eps_basis": BASIS["2019"] if out else BASIS[y]}      # an excluded year leaves the last kept year's EPS, with its own basis
        if out:
            a["eps_excluded"] = LOSS[y]
        d["fy_actual"] = a
    d["rows"] = LAST_ROW[k0:]
    PR.append(d)
for p in PR:                                     # the full years in the releases against the 10-Ks that followed
    a = p.get("fy_actual")
    if a:
        v, y = VK[a["fy_label"]], str(a["fy"])
        assert (a["revenue_usd_b"], a["margin"], a["tax_rate"], a["fcf_b"], a["cash_b"], a["diluted_shares_m"], a["prod"]) == (
            v["revenue_usd_b"][y], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["cash_b"], v["diluted_shares_m"][y], v["prev_fy_prod"]), (a, v)
        assert v["eps_normalized"].get(y, a["eps"]) == a["eps"] and v["eps_excluded"].get(y) == a.get("eps_excluded"), y
f["prints"] += PR

# ── outlooks: production volumes, display only ('q': the quarter an outlook covers, None: the year) ───────────────────────────
UNUSED = "a production outlook, no input of method r2 (a volume, not revenue, EPS or a margin)"
G = []


def guide(fy, sid, doc, p, *qs, q=None, unused=UNUSED):
    G.append({"fy": fy, "q": q, "published": D(sid), "source": sid, "doc": doc, "display": "' and '".join(quote(p, s) for s in qs), "unused": unused})


guide(2018, "CP83", "Q4 2017 release", R(4, 2017), "Full-year 2018 production is expected to be 1,195 to 1,235 MBOED.", "Production guidance for 2018 excludes Libya.")
guide(2018, "CP99", "FY2017 10-K", K["FY2017"], "Full-year 2018 production is expected to be 1,195 to 1,235 MBOED.")
guide(2018, "CP84", "Q1 2018 release", R(1, 2018), "The company increased full-year 2018 production guidance to 1,200 to 1,240 MBOED to reflect first-quarter outperformance and a change in disposition assumptions.")
guide(2018, "CP85", "Q2 2018 release", R(2, 2018), "The company increased full-year 2018 production guidance to 1,225 to 1,255 MBOED to reflect the higher-than-budgeted partner-operated activity, improved "
      "performance across several operating areas and completion of the Alaska Western North Slope bolt-on acquisition.")
guide(2018, "CP86", "Q3 2018 release", R(3, 2018), "Fourth-quarter 2018 production is expected to be 1,275 to 1,315 MBOED, reflecting the completion of seasonal turnarounds, growth from several "
      "conventional project startups and ongoing development in the unconventionals.", "This guidance includes impacts expected from the previously announced Barnett disposition and excludes Libya.", q=4)
guide(2019, "CP87", "Q4 2018 release", R(4, 2018), "Production is expected to ramp-up in the second half of the year, with full-year 2019 production guidance unchanged from the previously communicated "
      "1,300 to 1,350 MBOED.")
guide(2019, "CP100", "FY2018 10-K", K["FY2018"], "Production is expected to ramp up in the second half of the year, with full-year 2019 production expected to be 1,300 to 1,350 MBOED.")
guide(2019, "CP88", "Q1 2019 release", R(1, 2019), "Second-quarter 2019 production is expected to be 1,240 to 1,280 MBOED, reflecting the impact from seasonal turnarounds planned in Alaska, Canada and Europe.",
      "The company’s other full-year guidance is unchanged and does not include impacts from the U.K. divestiture agreement.", q=2)
guide(2019, "CP89", "Q2 2019 release", R(2, 2019), "Full-year production guidance is 1,310 to 1,340 MBOED.", "The guidance excludes Libya.")
guide(2019, "CP90", "Q3 2019 release", R(3, 2019), "Fourth-quarter 2019 production is expected to be 1,265 to 1,305 MBOED.",
      "The guidance excludes Libya and reflects the impacts from the completed U.K. divestiture.", q=4)
guide(2020, "CP91", "Q4 2019 release", R(4, 2019), "The company’s 2020 production guidance is 1,230 MBOED to 1,270 MBOED, including the impact of a recent third-party pipeline outage on the Kebabangan "
      "Field in Malaysia.", "Production guidance excludes Libya.")
guide(2020, "CP101", "FY2019 10-K", K["FY2019"], "Full-year 2020 production is expected to be 1,230 MBOED to 1,270 MBOED, including the impact of a recent third-party pipeline outage on the Kebabangan "
      "Field in Malaysia.")
guide(2020, "CP92", "Q1 2020 release", R(1, 2020), "Given ongoing uncertainty, continued market volatility, and production curtailments over the coming months, the company recently announced that its "
      "original 2020 guidance items should not be relied upon and that further guidance has been temporarily suspended.", unused="the production outlook withdrawn; it was no input of method r2")
guide(2020, "CP94", "Q3 2020 release", R(3, 2020), "Fourth-quarter 2020 production is expected to be 1,125 to 1,165 MBOED, resulting in full-year 2020 production guidance of 1,115 to 1,125 MBOED.",
      "This guidance excludes Libya.")
guide(2021, "CP95", "Q4 2020 release", R(4, 2020), "The operating plan capital budget of $5.5 billion is expected to maintain flat production as compared to 2020 pro forma production of approximately "
      "1.5 million BOED.")
guide(2021, "CP102", "FY2020 10-K", K["FY2020"], "The operating plan capital budget of $5.5 billion is expected to deliver production from the combined company of approximately 1.5 MMBOED in 2021.")
guide(2021, "CP96", "Q1 2021 release", R(1, 2021), "Second-quarter 2021 production excluding Libya is expected to be 1.50 to 1.54 MMBOED, reflecting the impact of seasonal turnarounds planned in Europe "
      "and the Asia Pacific region.", "All other guidance items are unchanged.", q=2)
guide(2021, "CP97", "Q2 2021 release", R(2, 2021), "Third-quarter 2021 production is expected to be 1.48 to 1.52 MMBOED, reflecting seasonal turnarounds planned in Alaska and the Asia Pacific region.",
      "This guidance excludes Libya and assumes that previously announced divestitures close during the third quarter of 2021.", q=3)
guide(2021, "CP98", "Q3 2021 release", R(3, 2021), "Fourth-quarter 2021 production is expected to be 1.53 to 1.57 MMBOED, excluding Libya as well as impacts from the pending Shell Permian acquisition.", q=4)
f["guides"] += sorted(G, key=lambda g: g["published"])

# ── dividends and repurchases, each from the filing that states them ─────────────────────────────────────────────────────────
src("CP104", "0001104659-18-001245", f"{C} 8-K: the expected effect of the Tax Cuts and Jobs Act (Items 2.02 and 7.01)", "a non-cash benefit expected, no figure")
src("CP105", "0001193125-18-145507", f"{C} 10-Q for the first quarter of 2018", "the ICC award against PDVSA")
src("CP106", "0001562762-20-000162", f"{C} 10-Q for the first quarter of 2020", "the repurchase program suspended")
src("CP107", "0001104659-20-115818", f"{C} 8-K: the agreement to acquire Concho Resources (exhibit 99.1)", "the exchange ratio, pending; repurchases suspended")
src("CP108", "0001562762-20-000367", f"{C} 10-Q for the third quarter of 2020", "$0.43 a quarter")
src("CP109", "0001104659-21-004775", f"{C} 8-K: the acquisition of Concho Resources completed", "the exchange ratio")
src("CP110", "0001104659-21-117416", f"{C} 8-K: the agreement to acquire Shell's Permian assets (exhibit 99.1)", "the price, pending; $0.46 a quarter")
src("CP111", "0001104659-21-145670", f"{C} 8-K: the acquisition of Shell's Permian assets completed", "the price paid")
tenq = lambda acc: path(acc, "10-Q__*.rows.txt")
E8 = lambda acc: path(acc, "8-K__*.rows.txt")
X8 = lambda acc: path(acc, "EX-99.1__*.rows.txt")
Q118, Q120, Q320 = tenq("0001193125-18-145507"), tenq("0001562762-20-000162"), tenq("0001562762-20-000367")
TAX18, C20, C21, S21, S22 = (E8(x) for x in ("0001104659-18-001245", "0001104659-20-115818", "0001104659-21-004775", "0001104659-21-117416", "0001104659-21-145670"))


def div(sid, q, dq, *cap):
    rate = f"${q:.3f}" if round(q * 100, 6) % 1 else f"${q:.2f}"
    f["dividends"].append({"published": D(sid), "source": sid, "quarterly": q, "note": f"{rate} a quarter: '{quote(*dq)}'",
                           "capital": " and ".join(f"'{quote(*c)}'" for c in cap) + f"; dividend {rate} a quarter"})


UP18 = (R(4, 2017), "The board of directors approved a 7.5 percent increase to the quarterly dividend, from 26.5 cents to 28.5 cents per share.")
div("CP83", 0.285, UP18, (R(4, 2017), "The company expanded its previously announced 2018 share repurchases by 33 percent, from $1.5 billion to $2.0 billion."))
div("CP85", 0.285, (R(2, 2018), "Expanded 2018 planned share repurchases by 50 percent to $3 billion and increased the total share repurchase authorization from $6 billion to $15 billion."),
    (R(2, 2018), "Expanded 2018 planned share repurchases by 50 percent to $3 billion and increased the total share repurchase authorization from $6 billion to $15 billion."))
f["dividends"][-1]["note"] = "$0.285 a quarter (the rate of the Q4 2017 release)"
div("CP86", 0.305, (R(3, 2018), "Announced quarterly dividend increase of 7 percent to 30.5 cents per share."),
    (R(3, 2018), "Repurchased $0.9 billion of common shares outstanding, bringing year-to-date repurchases to $2.1 billion."))
div("CP90", 0.42, (R(3, 2019), "Announced a 38 percent increase in the quarterly dividend to 42 cents per share, and $3.0 billion in planned 2020 share repurchases."),
    (R(3, 2019), "Announced a 38 percent increase in the quarterly dividend to 42 cents per share, and $3.0 billion in planned 2020 share repurchases."))
div("CP91", 0.42, (R(4, 2019), "ConocoPhillips announced a quarterly dividend of 42 cents per share, payable March 2, 2020, to stockholders of record at the close of business on Feb. 14, 2020."),
    (R(4, 2019), "The company also announced that the Board of Directors approved a $10 billion increase in the existing share repurchase program to $25 billion, consistent with the company’s "
                 "plan for future share repurchases."))
div("CP106", 0.42, (Q120, "On April 30, 2020, we announced a quarterly dividend of $0.420 per share, payable June 1, 2020, to stockholders of record at the close of business on May 11, 2020."),
    (Q120, "We suspended our share repurchase program for the remainder of 2020, further reducing cash outlays by approximately $2.3 billion in 2020."))
div("CP108", 0.43, (Q320, "On October 9, 2020, we announced an increase to our quarterly dividend from 42 cents per share to 43 cents per share."),
    (Q320, "We suspended our share repurchase program, further reducing cash outlays by approximately $2 billion."))
div("CP96", 0.43, (R(1, 2021), "ConocoPhillips announced a quarterly dividend of 43 cents per share, payable June 1, 2021, to stockholders of record at the close of business on May 14, 2021."),
    (R(1, 2021), "Resumed the share repurchase program at an annualized level of $1.5 billion."))
SHD = "An increase in the company’s quarterly ordinary dividend from 43 cents per share to 46 cents per share, representing a ~7% increase and a current dividend yield of 3%."
div("CP110", 0.46, (X8("0001104659-21-117416"), SHD), (X8("0001104659-21-117416"), SHD))
div("CP98", 0.46, (R(3, 2021), "Increased the quarterly dividend by 7% to 46 cents per share."),
    (R(3, 2021), "Distributed a total of $4.0 billion to shareholders year to date, comprised of $2.2 billion in share repurchases and $1.8 billion in dividends as part of the company’s plan to "
                 "return approximately $6 billion to shareholders during 2021."))
f["dividends"].sort(key=lambda d: d["published"])

# ── the tax law, the arbitration award, the Cenovus shares, disposals, curtailments and acquisitions: text only, each from the filing that
#    makes it public; an acquisition reaches production, revenue and the share count only through the quarters that hold it ─────────────
DEALS = [
    ("CP104", "tax law:", [(TAX18, "Currently, the Company expects to recognize a non-cash tax benefit in the fourth quarter of 2017, primarily from a revaluation of deferred taxes at the lower 21 "
                                   "percent federal statutory rate.")], "in no reported quarter yet"),
    ("CP83", "tax law and settlement:", [(R(4, 2017), "Special items for the current quarter were primarily driven by benefits from U.S. tax reform and the settlement of Ecuador arbitration.")],
     "in GAAP, out of the adjusted EPS"),
    ("CP84", "Cenovus shares:", [(R(1, 2018), "Special items for the current quarter were primarily driven by premiums on early debt retirement and unrealized losses on Cenovus Energy equity, "
                                              "partially offset by favorable outcomes from pending claims and settlements.")], "in GAAP, out of the adjusted EPS"),
    ("CP105", "arbitration:", [(Q118, "In those proceedings, the ICC Tribunal ruled in April 2018 that PDVSA and two of its subsidiaries owed ConocoPhillips an indemnity of approximately $2.04 billion in "
                                      "connection with the expropriation of the projects and other pre-expropriation fiscal measures.")], "in no figure"),
    ("CP85", "acquisition closed, exchange agreed:", [
        (R(2, 2018), "Closed previously announced Alaska bolt-on acquisition on the Western North Slope."),
        (R(2, 2018), "Agreed to acquire 39.2 percent interest in the Greater Kuparuk Area in Alaska and sell a subsidiary that will hold a 16.5 percent interest in the UK Clair Field, subject to "
                     "regulatory approval.")], "the exchange pending: in no figure"),
    ("CP86", "arbitration settlement and disposals:", [
        (R(3, 2018), "Reached a settlement agreement with PDVSA to fully recover an arbitration award of approximately $2 billion; recognized cash and commodities totaling $345 million in the quarter, "
                     "with the remainder of the approximately $500 million in initial payments due in the fourth quarter."),
        (R(3, 2018), "Announced Barnett and Greater Sunrise dispositions for $580 million before customary adjustments.")], "the settlement in GAAP as recognized, out of the adjusted EPS"),
    ("CP87", "arbitration settlement and disposals:", [
        (R(4, 2018), "Reached a settlement agreement with PDVSA to fully recover the ICC arbitration award of approximately $2 billion; recognized $430 million toward the settlement."),
        (R(4, 2018), "Generated disposition proceeds of $1.1 billion from non-core asset sales.")], "in GAAP as recognized, out of the adjusted EPS"),
    ("CP88", "arbitration and disposal agreed:", [
        (R(1, 2019), "Received a ruling from the International Centre for Settlement of Investment Disputes (ICSID) ordering Venezuela to pay $8.7 billion for unlawful expropriation."),
        (R(1, 2019), "Announced $2.7 billion United Kingdom divestiture agreement in April, plus interest and customary adjustments, subject to regulatory and other approvals.")],
     "the award in no figure, the disposal pending"),
    ("CP90", "disposals:", [(R(3, 2019), "Completed the U.K. divestiture, generating $2.2 billion in proceeds."),
                            (R(3, 2019), "Announced the Australia-West divestiture agreement for $1.4 billion, plus customary closing adjustments, subject to regulatory and other approvals.")],
     "the U.K. in the figures only to its closing, Australia-West still in them"),
    ("CP91", "disposals agreed:", [(R(4, 2019), "Generated $3 billion in disposition proceeds; entered into agreements to sell Australia-West assets for $1.4 billion and Niobrara for $0.4 billion, both "
                                                "subject to customary closing adjustments, as well as regulatory and other approvals.")], "pending: production and revenue still hold them"),
    ("CP92", "disposals and curtailments:", [
        (R(1, 2020), "The company also generated $0.5 billion in disposition proceeds from the sale of the Lower 48 Niobrara and Waddell assets."),
        (R(1, 2020), "The company recently announced that it expects to voluntarily curtail production due to weak prices.")], "the curtailments in no reported quarter yet"),
    ("CP93", "disposal completed, curtailments:", [(R(2, 2020), "Completed the Australia-West divestiture, generating $0.8 billion in proceeds."),
                                                   (R(2, 2020), "Produced 981 MBOED excluding Libya during the second quarter; curtailed approximately 225 MBOED.")], "in the figures as published"),
    ("CP107", "acquisition agreed:", [(X8("0001104659-20-115818"), "Under the terms of the transaction, which has been unanimously approved by the board of directors of each company, each share of Concho "
                                       "Resources (Concho) common stock will be exchanged for a fixed ratio of 1.46 shares of ConocoPhillips common stock, representing a 15 percent premium to closing "
                                       "share prices on October 13."),
                                      (X8("0001104659-20-115818"), "In light of the pending merger, ConocoPhillips has suspended share repurchases until after the transaction closes.")],
     "pending: in no figure"),
    ("CP94", "acquisition agreed, curtailments ended:", [
        (R(3, 2020), "Announced agreement to acquire Concho Resources in an all-stock transaction for 1.46 shares of ConocoPhillips common stock per share of Concho Resources."),
        (R(3, 2020), "In the third quarter we ended our curtailment program and successfully completed our seasonal turnarounds.")], "the acquisition pending: in no figure"),
    ("CP109", "acquisition completed:", [(C21, "On January 15, 2021, ConocoPhillips, a Delaware corporation (the “Company”), completed its previously announced acquisition of Concho Resources Inc.")],
     "in no reported quarter yet: production, revenue and the diluted share count are without it"),
    ("CP95", "acquisition completed:", [(R(4, 2020), "The 2020 results discussed herein reflect the performance of ConocoPhillips prior to the acquisition of Concho, which closed in January 2021.")],
     "in no reported quarter yet: production, revenue and the diluted share count are without it"),
    ("CP96", "acquisition completed, Cenovus shares:", [
        (R(1, 2021), "Completed the Concho acquisition, enhancing both our asset portfolio and financial framework."),
        (R(1, 2021), "Announced plans to sell its Cenovus Energy shares in the open market in a disciplined manner by year-end 2022 beginning in the second quarter of 2021, utilizing the proceeds to "
                     "fund incremental ConocoPhillips share repurchases.")], "Concho in the figures from its closing, the year-ago quarter without it"),
    ("CP97", "disposals agreed, Cenovus shares:", [
        (R(2, 2021), "Entered into divestiture agreements during July for certain Lower 48 non-core assets totaling nearly $0.2 billion, subject to customary closing adjustments, as part of the "
                     "company’s plan to generate $2 to $3 billion in disposition proceeds over the next 18 months."),
        (R(2, 2021), "Special items for the current quarter included a gain on Cenovus Energy shares and a contingent payment from Cenovus associated with the 2017 Canadian disposition, partially "
                     "offset by corporate expenses.")], "the gain in GAAP, out of the adjusted EPS"),
    ("CP110", "acquisition agreed:", [(X8("0001104659-21-117416"), "A complementary, highly accretive acquisition of Shell Enterprises LLC’s prolific Delaware basin position for $9.5 billion in cash.")],
     "pending: in no figure"),
    ("CP98", "acquisition agreed:", [(R(3, 2021), "Announced highly accretive pending acquisition of Shell Enterprises LLC’s (Shell) complementary Delaware Basin position in the Permian for $9.5 billion "
                                                  "in cash, before customary closing adjustments.")], "pending: in no figure"),
    ("CP111", "acquisition completed:", [(S22, "The base purchase price for the Acquisition was $9.5 billion in cash, and after customary closing adjustments, cash paid for the Acquisition was "
                                               "approximately $8.6 billion.")], "Shell's Permian assets, in no reported quarter yet")]
f["deals"] += [{"published": D(s), "source": s, "label": lab, "text": " and ".join(f"'{quote(*q)}'" for q in qs) + f" ({st})"} for s, lab, qs, st in DEALS]
f["deals"].sort(key=lambda x: x["published"])
# the variable return of cash is in none of the range's filings read: no record carries it
for p in [*RP.values(), *K.values(), tenq("0001562762-21-000409"), S21, S22, X8("0001104659-21-117416"), X8("0001104659-21-145670")]:
    assert not re.search(r"variable return|VROC|three-tier", text(p)[0], re.I), p

# ── the price series against the 10-Ks' own NYSE tables ──────────────────────────────────────────────────────────────────────
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}
assert not [v for v in chart["events"]["splits"].values() if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "2012-05-01"], "a later Yahoo factor"
K12 = lambda d: 1.311791 if d < "2012-05-01" else 1.0
for k, y1 in list(Y5.items())[:1]:              # the later 10-Ks print no table of quarterly highs and lows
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
with open(os.path.join(SP, "checklist_cop_2018.json"), "w") as fh:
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
