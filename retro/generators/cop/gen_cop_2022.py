#!/usr/bin/env python3
"""Extend retro/facts/COP.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as gen_cop.py to gen_cop_2018.py, whose reading helpers are copied here: each figure is read from its own
labelled row (the row text is kept in the fact), every rate, margin and change is computed, every quoted sentence is asserted word for word
in its own filing, and a verbatim checklist is written. No filing accepted after 2026-12-18 is read. The downloads (keep them outside the
repository; the HTML of the FY2021 10-K places each line by position, so pos2rows.py writes its rows):

    python3 retro/tools/edgar.py index 1163165 <dir>/cop
    python3 retro/tools/edgar.py fetch 1163165 <dir>/cop --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/cop/pos2rows.py <dir>/cop/tenk/0001562762-22-000031/10-K__*.htm

    python3 -I retro/generators/cop/gen_cop_2022.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/COP.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cop_2022.json

Without --facts-in the sheet on disk is cut back to its facts of 2008-2021. Either way its SHA-256 must be the committed 2008-2021 sheet's.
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
START, CUT, OLD_END, NEW = "2022-01-01", "2026-12-18", "2021-12-31", "2022-2026"
OLD_SHA = "1ee398c2d0dff0da8a13da8efc8423464c4aad428b49bd04bda7f81caa291edd"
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
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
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
REL = {(4, 2021): ("CP112", "0001157523-22-000144", "Feb 3"), (1, 2022): ("CP113", "0001157523-22-000566", "May 5"),
       (2, 2022): ("CP114", "0001157523-22-001029", "Aug 4"), (3, 2022): ("CP115", "0001157523-22-001504", "Nov 3"),
       (4, 2022): ("CP116", "0001157523-23-000152", "Feb 2"), (1, 2023): ("CP117", "0001157523-23-000730", "May 4"),
       (2, 2023): ("CP118", "0001157523-23-001246", "Aug 3"), (3, 2023): ("CP119", "0001163165-23-000029", "Nov 2"),
       (4, 2023): ("CP120", "0001163165-24-000004", "Feb 8"), (1, 2024): ("CP121", "0001163165-24-000018", "May 2"),
       (2, 2024): ("CP122", "0001163165-24-000034", "Aug 1"), (3, 2024): ("CP123", "0001163165-24-000049", "Oct 31"),
       (4, 2024): ("CP124", "0001163165-25-000006", "Feb 6"), (1, 2025): ("CP125", "0001163165-25-000023", "May 8"),
       (2, 2025): ("CP126", "0001163165-25-000040", "Aug 7"), (3, 2025): ("CP127", "0001163165-25-000056", "Nov 6"),
       (4, 2025): ("CP128", "0001163165-26-000005", "Feb 5"), (1, 2026): ("CP129", "0001163165-26-000016", "Apr 30"),
       (2, 2026): ("CP130", "0001163165-26-000030", "Aug 6"), (3, 2026): ("CP131", "0001163165-26-000043", "Nov 5")}
RP, XP = {}, {}
for (q, fy), (sid, acc, _) in REL.items():
    src(sid, acc, f"{C} Q{q} {fy} results (8-K exhibits 99.1 and 99.2)", f"Q{q} {fy}: revenues, pre-tax income, diluted EPS, production, cash and debt"
        + ("; the full year" if q == 4 else ""))
    RP[(q, fy)], XP[(q, fy)] = path(acc, "EX-99.1__*.rows.txt"), path(acc, "EX-99.2__*.rows.txt")
R = lambda q, fy: RP[(q, fy)]
# the company's adjusted earnings per share: this quarter, the year-ago quarter and, on a Q4 release, this year and the one before
OWN_Q, OWN_Y = {}, {}
for (q, fy), p in RP.items():                    # one row, dollars in millions and per share side by side (Q3 2026 prints the quarter alone)
    v = row(p, r"Adjusted earnings / \(loss\)", 4 if q == 1 or (q, fy) == (3, 2026) else 8)[1::2]
    OWN_Q[(q, fy)] = (v[0], v[1])
    if q == 4:
        OWN_Y[fy] = (v[2], v[3])
# FY2020 stays a loss on the company's figure in the Q4 2021 release; no release restates a year before it
assert OWN_Y == {2021: (6.01, -0.97), 2022: (13.52, 6.01), 2023: (8.77, 13.52), 2024: (7.79, 8.77), 2025: (6.16, 7.79)}, OWN_Y
was = {(p["q"], p["fy"]): p["eps_q"] for p in old["prints"]}
was.update({k: v[0] for k, v in OWN_Q.items()})
moved = {(q, fy): (was[(q, fy - 1)], e0) for (q, fy), (e, e0) in OWN_Q.items() if e0 != was[(q, fy - 1)]}
print("year-ago adjusted figures restated in the next release:", moved)

# ── the annual filings: the FY2021-FY2025 10-Ks ──────────────────────────────────────────────────────────────────────────────
KF = {"FY2021": ("CP132", "0001562762-22-000031"), "FY2022": ("CP133", "0001163165-23-000006"), "FY2023": ("CP134", "0001163165-24-000010"),
      "FY2024": ("CP135", "0001163165-25-000012"), "FY2025": ("CP136", "0001163165-26-000009")}
Y5 = {k: int(k[2:]) for k in KF}
K = {}
NAMES_AI = ("FY2023", "FY2024", "FY2025")
AI = "We also face increased risk with the increased sophistication of generative artificial intelligence capabilities, which may improve or expand the existing capabilities of cybercriminals"
CLOUDS = {"FY2021": 3, "FY2022": 5, "FY2023": 2, "FY2024": 2, "FY2025": 2}
for k, (sid, acc) in KF.items():
    src(sid, acc, f"{C} {k} 10-K", f"history vintage {k}; the 'why'; the live themes")
    K[k] = path(acc, "10-K__*.rows.txt")
    t = text(K[k])[0]
    # the themes' readings and the durability label rest on these words
    assert not re.search(r"e-commerce|electronic commerce|online retail|\bamazon|streaming|outsourc|electric vehicle|electric car|crypto|bitcoin|blockchain|"
                         r"obesity|semaglutide|GLP-1|weight.loss|data cent(er|re)|machine learning", t, re.I), k
    cl = re.findall(r".{0,260}\b[Cc]loud\b.{0,60}", t)
    assert len(re.findall(r"\bcloud\w*", t, re.I)) == CLOUDS[k] and all(re.search("third-party", x) for x in cl), (k, cl)
    ai = len(re.findall(r"artificial intelligence", t, re.I))
    assert ai == (k in NAMES_AI) and (not ai or AI.lower() in t.lower()), k
    assert ("in our cyclical industry" in t) == (k in ("FY2024", "FY2025")) and re.search(r"prices will continue to be cyclical and volatile", t), k
T, PT, TX, SH, PROD, RESV = {}, {}, {}, {}, {}, {}
INC = [r"^Consolidated Income Statement( \|)? ConocoPhillips$", r"^Revenues and [Oo]ther [Ii]ncome\s*$"]
TAX = r"Income tax (provision( \(benefit\))?|benefit)"


def annual(p, last):
    """the figures of a 10-K without selected data: its statements' three years"""
    y3 = [str(last - i) for i in range(3)]
    t = {"rev": dict(zip(y3, row(p, "Sales and other operating revenues", 3, after=INC))), "eps": dict(zip(y3, row(p, "Diluted", 3, after=INC)))}
    pt = dict(zip(y3, row(p, r"Income (\(loss\) )?before income taxes", 3, after=INC)))
    tx = dict(zip(y3, row(p, TAX, 3, after=INC)))
    sh = dict(zip(y3, [round(v / 1000, 3) for v in row(p, "Diluted", 3, after=INC + [r"^(Average Common Shares Outstanding|Weighted-average common shares outstanding)"])]))
    prod = dict(zip(y3, row(p, r"Total Production( \(MBOED\))?", 3)))
    return t, pt, tx, sh, prod, row(p, "Total company", 3, after=r"^Net Proved Reserves at December 31")[0]


for k, last in Y5.items():
    T[k], PT[k], TX[k], SH[k], PROD[k], RESV[k] = annual(K[k], last)
    assert not re.search(r"Item 6\.? \|? ?SELECTED FINANCIAL DATA", text(K[k])[0])
# no filing of the range restates a year already in the history: EPS from continuing operations, revenue and shares as first reported
v0 = old["history_vintages"][-1]
seen = {"rev": {y: round(x * 1000, 3) for y, x in v0["revenue_usd_b"].items()}, "eps": {"2019": 6.40, "2020": -2.51}, "sh": dict(v0["diluted_shares_m"])}
for k in KF:
    for v, d in (("rev", T[k]["rev"]), ("eps", T[k]["eps"]), ("sh", SH[k])):
        for y, x in d.items():
            assert seen[v].setdefault(y, x) == x, (k, v, y, x, seen[v][y])

# ── EPS: the company's adjusted earnings per share, each year from its own Q4 release; a year that is a loss on that figure too is
#    excluded (the XOM FY2020 rule), and FY2020 still is one in the Q4 2021 release ───────────────────────────────────────────────
OWN = {"2012": (5.37, "CP43"), "2013": (5.70, "CP59"), "2014": (5.30, "CP63"), "2017": (0.60, "CP83"), "2018": (4.54, "CP87"), "2019": (3.59, "CP91"),
       "2021": (6.01, "CP112"), "2022": (13.52, "CP116"), "2023": (8.77, "CP120"), "2024": (7.79, "CP124"), "2025": (6.16, "CP128")}
assert all(OWN[y] == (v0["eps_normalized"][y], v0["eps_sources"][y]) for y in OWN if int(y) < 2020) and all(OWN[str(y)][0] == OWN_Y[y][0] for y in OWN_Y)
LOSS = v0["eps_excluded"]
assert list(LOSS) == ["2015", "2016", "2020"]
GAAPS = {"2012": 5.91, "2013": 6.43, "2014": 4.60, "2017": -0.70, "2018": 5.32, "2019": 6.40, **{str(y): T[f"FY{y}"]["eps"][str(y)] for y in OWN_Y}}
KEEP = {k: [y for y in OWN if Y5[k] - 9 <= int(y) <= Y5[k]] for k in KF}


def hist(k, prev):
    """the ten fiscal years to the latest one, each from the latest filing that reports it; the loss years leave the EPS only"""
    last, sid, o = Y5[k], KF[k][0], {}
    for a, s, new in (("eps_normalized", "eps_sources", T[k]["eps"]), ("revenue_usd_b", "revenue_sources", {y: round(v / 1000, 6) for y, v in T[k]["rev"].items()}),
                      ("diluted_shares_m", "shares_sources", SH[k])):
        v, w = {**prev[a], **new}, {**prev[s], **dict.fromkeys(new, sid)}
        ys = [str(y) for y in range(last - 9, last + 1)]
        if a == "eps_normalized":
            for y in KEEP[k]:
                v[y], w[y] = OWN[y]
            ys = [y for y in ys if y not in LOSS]
        o[a], o[s] = {y: v[y] for y in ys}, {y: w[y] for y in ys}
    return o


def why(p, qs, note):
    return " ".join(f"'{quote(p, s)}'" for s in qs) + f" ({note})"


INDEP = "independent oil and gas exploration and production"
HQ = "ConocoPhillips is an independent E&P company headquartered in Houston, Texas with operations and activities in {} countries."
RISKC = "Our operating results, our ability to execute on our strategy and the carrying value of our assets are exposed to the effects of changing commodity prices."
RISKV = ("Our operating results, our ability to execute on our strategy and the carrying value of our assets are exposed to the effects of volatile commodity prices or prolonged periods of "
         "low commodity prices.")
CYCP = ("At ConocoPhillips, we anticipate that commodity prices will continue to be cyclical and volatile, and our view is that a successful business strategy in the E&P industry must be "
        "resilient in lower price environments while also retaining upside during periods of higher prices.")
CYCI = "Managing costs is critical to maintaining a competitive position in our cyclical industry and positively impacts our ability to deliver strong cash from operations."
WHY = {"FY2021": [HQ.format(14), RISKC, "The oil and gas business is a commodity business.",
                  "Our revenues, operating results and future rate of growth are highly dependent on the prices we receive for crude oil, bitumen, natural gas and NGLs.",
                  "After an unprecedented 2020, the energy landscape improved throughout 2021 with prices reaching pre-pandemic levels in the second half of the year; however, we expect "
                  "prices will continue to be cyclical and volatile."],
       "FY2022": [HQ.format(13), RISKC, "We expect prices will continue to be cyclical and volatile."],
       "FY2023": [HQ.format(13), RISKV, CYCP], "FY2024": [HQ.format(14), RISKV, CYCP, CYCI], "FY2025": [HQ.format(14), RISKV, CYCP, CYCI]}
LAWS = ("Existing and future laws, regulations and internal initiatives relating to global climate change, such as limitations on GHG emissions{} may impact or limit our business plans, result in "
        "significant expenditures, promote alternative uses of energy or reduce demand for our products.")
CLIMATE = {"FY2021": LAWS.format(""), "FY2022": LAWS.format(","), "FY2023": LAWS.format(","),
           **dict.fromkeys(("FY2024", "FY2025"), LAWS.format(" or provisions aimed at reducing such emissions,"))}
SEG = ("Alaska", "Lower 48", "Canada", "Europe, Middle East and North Africa", "Asia Pacific", "Other International", "Corporate and Other")
ELIM = {"FY2021": SEG[:4], "FY2022": SEG[:4], "FY2023": SEG[1:4]}                         # segments shown before and after eliminations
BASIS = {y: f"the company's adjusted earnings; GAAP {usd(GAAPS[y])}" for y in GAAPS}


def reads(k):
    """each live theme read on the 10-K's own words (the FCX 2014-2017 encoding); the words' absence is asserted above"""
    o = {"OFFSHORE": "out of scope, offshore delivery of consulting and IT services is not an oil and gas producer's business",
         "CLOUD": "out of scope, the 10-K names cloud service providers only as third parties that hold the company's data, a cybersecurity risk",
         "ECOMMERCE": "out of scope, the 10-K names neither e-commerce nor Amazon",
         "STREAMING": "out of scope, the 10-K does not contain the word streaming",
         "ENERGY_TRANSITION": f"in scope, the 10-K counts {RESV[k]:,.0f} million barrels of oil equivalent of net proved oil and gas reserves and names climate policy as a risk",
         "EV": "out of scope, the company makes no vehicles or parts and retails no fuel, and the 10-K does not name electric vehicles",
         "CRYPTO": "out of scope, the company runs no payments network, bank or exchange, and the 10-K names neither cryptocurrencies nor blockchains",
         "GENAI": ("out of scope, the company sells oil and gas, not software, services or information, and the 10-K names generative artificial intelligence only as a tool of cybercriminals"
                   if k in NAMES_AI else
                   "out of scope, the company sells oil and gas, not software, services or information, and the 10-K does not contain the words artificial intelligence")}
    if k != "FY2021":
        o["GLP1"] = "out of scope, the company sells no food, drinks or medical devices, and the 10-K names no obesity drug"
    return o


def segments(k, rev):
    p, y = K[k], Y5[k]
    if k in ELIM:                                # a table of the three years, a line a segment
        seg = r"^Sales and Other Operating Revenues\s*$"
        g = {n: row(p, re.escape(n), 3, after=seg, nth=1 if n in ELIM[k] else 0) for n in SEG}
        tot = row(p, "Consolidated sales and other operating revenues", 3, after=seg)
    else:                                        # a table a year, a column a segment
        heads = {"FY2024": "Alaska | L48 | Canada | EMENA | AP | OI | Corporate | Consolidated Total",
                 "FY2025": "Alaska | L48 | Canada | EMENA | AP | Segments Total | Corporate | Consolidated Total"}
        cols = []
        for i in range(2):
            a = rf"^{y - i} Segment level net income \(loss\)"
            keep(p, next(x for x in text(p)[1][start(p, a):] if x.startswith("Alaska |")))
            assert LAST_ROW[-1] == heads[k], LAST_ROW[-1]
            cols.append(row(p, r"Consolidated sales and other operating revenues#?\*", 8, after=a))
        names = SEG if k == "FY2024" else SEG[:5] + (None, "Corporate and Other")
        g = {n: [c[i] for c in cols] for i, n in enumerate(names) if n}
        tot = [c[7] for c in cols]
        assert k != "FY2025" or all(sum(c[:5]) == c[5] for c in cols)
    assert all(sum(v[i] for v in g.values()) == tot[i] for i in range(len(tot))) and tot[0] == rev, (k, g, tot)
    return [[n, round(v[0] / 1000, 6), pct1(v[1], v[0]) if v[1] else None] for n, v in g.items() if v[0]]


def vintage(k, prev):
    y, y0 = str(Y5[k]), str(Y5[k] - 1)
    p, sid, fl, doc = K[k], KF[k][0], f"FY{Y5[k] % 100:02d}", f"{k} 10-K"
    pt, rv, tx = PT[k][y], T[k]["rev"][y], TX[k][y]
    flow = r"^Consolidated Statement of Cash Flows( \|)? ConocoPhillips$"
    cf = row(p, r"Net [Cc]ash [Pp]rovided by [Oo]perating [Aa]ctivities", 3, after=flow)
    cx = row(p, "Capital expenditures and investments", 3, after=[flow, r"^Cash [Ff]lows [Ff]rom [Ii]nvesting [Aa]ctivities"])
    ca = row(p, "Cash and cash equivalents", 2, after=r"^Consolidated Balance Sheet( \|)? ConocoPhillips$")
    own, ys = KEEP[k], range(Y5[k] - 9, Y5[k] + 1)
    gone, fy = [x for x in LOSS if int(x) in ys], own[-1]
    assert fy == y
    nt = ("the company's adjusted earnings per share: " + ", ".join(f"{x} {usd(OWN[x][0])}" for x in own)
          + f" (GAAP {', '.join(usd(GAAPS[x]) for x in own)}; each from the release of its fourth quarter)"
          + ("; Phillips 66, Algeria, Nigeria and Kashagan are in no year's EPS")
          + "".join(f"; {x} is excluded, {LOSS[x]}" for x in gone))
    h = hist(k, prev)
    return {"company": C, "exchange": "NYSE", "business_line": INDEP, "eps_excluded": {x: LOSS[x] for x in gone},
            "eps_first_excluded": {}, "margin_signal_name": "Pre-tax margin change", **h, "published": D(sid),
            "sources": list(dict.fromkeys([sid] + [s for s in (*h["eps_sources"].values(), *h["revenue_sources"].values(), *h["shares_sources"].values())])),
            "fy_label": fl, "normalization": nt, "pe_window_start": None, "prev_fy_margin": round(pt / rv * 100, 2),
            "prev_fy_margin_note": f"{fl} income before income taxes {mil(pt)} / sales and other operating revenues {mil(rv)} ({doc})",
            "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({doc})",
            "prev_fy_sales_growth": pct1(T[k]["rev"][y0], rv), "prev_fy_prod": round(PROD[k][y]), "prev_fy_prod_pct": pct1(PROD[k][y0], PROD[k][y]),
            "prev_fy_pps": None, "prev_fy_pps_pct": None, "franchise_source": doc, "cash_b": round(ca[0] / 1000, 3), "fcf_b": round((cf[0] + cx[0]) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"operating cash flow {mil(cf[0])} less capital expenditures and investments {mil(-cx[0])} ({doc})",
            "groups": segments(k, rv), "groups_basis": f"{fl} sales and other operating revenues by segment after intersegment eliminations ({doc})", "kind": "CYCLICAL",
            "why": why(p, WHY[k], f"the {k} 10-K's own words; it calls {'the industry' if k in ('FY2024', 'FY2025') else 'commodity prices'} cyclical, so CYCLICAL"),
            "last_eps_basis": BASIS[fy], "theme_reads": reads(k),
            "reserves_words": f"counts {RESV[k]:,.0f} million barrels of oil equivalent of net proved reserves at the end of {y}", "transition_quote": quote(p, CLIMATE[k])}


for k in NAMES_AI:
    quote(K[k], AI.replace("generative artificial intelligence", "Generative Artificial Intelligence") if k == "FY2023" else AI)
V = [v0]
for k in KF:
    V.append(vintage(k, V[-1]))
f["history_vintages"] += V[1:]
VK = {v["fy_label"]: v for v in V}

# ── the quarterly prints: each figure from the release's own supplement, against the year-ago quarter as that supplement shows it ──
NEXT = {1: "Q2 print (early August)", 2: "Q3 print (early November)", 3: "Q4 and full-year print (early February)", 4: "Q1 print (early May)"}
PR = []
seenq = {(p["q"], p["fy"]): p["raw"] for p in old["prints"]}
for (q, fy), (sid, acc, release) in REL.items():
    s, quarter = XP[(q, fy)], f"Q{q} {fy}"
    wide = 3 if (q, fy) == (1, 2022) else 0      # this supplement prints dashes for the three quarters to come
    k0, n, cur, pri = len(LAST_ROW), 5 + q + 1 + wide, 5 + q - 1, q - 1    # the year before's four quarters and year, then this year's quarters and year to date
    inc = r"^Sales and other operating revenues"
    rev = row(s, "Sales and other operating revenues", n)
    pt = row(s, r"(Income|Loss|Income \(loss\)) before income taxes", n, after=inc)
    eps = row(s, "Diluted", n, after=inc)
    sh = row(s, r"Diluted\*?", n, after=[inc, r"^\s*(Average|Weighted[- ][Aa]verage) [Cc]ommon [Ss]hares [Oo]utstanding"])
    prod = row(s, r"Total \(MBOED\)", n)
    cash = row(s, "Cash and cash equivalents", n)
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
        cf = row(s, r"Net [Cc]ash [Pp]rovided by [Oo]perating [Aa]ctivities", n)
        cx = row(s, "Capital expenditures and investments", n)
        capex, fl, own = abs(cx[i]), f"FY{fy % 100:02d}", OWN_Y[fy][0]
        d["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps": own, "revenue_usd_b": round(rev[i] / 1000, 6), "diluted_shares_m": round(sh[i] / 1000, 3), "margin": round(pt[i] / rev[i] * 100, 2),
            "margin_note": f"{fl} income before income taxes {mil(pt[i])} / sales and other operating revenues {mil(rev[i])} ({quarter} release)",
            "tax_rate": round(tx[i] / pt[i], 4), "tax_note": f"{fl} provision for income taxes {mil(tx[i])} / pre-tax {mil(pt[i])} ({quarter} release)",
            "sales_growth": pct1(rev[j], rev[i]), "prod": prod[i], "prod_pct": pct1(prod[j], prod[i]), "pps": None, "pps_pct": None, "cash_b": round(cash[i] / 1000, 3),
            "fcf_b": round((cf[i] - capex) / 1000, 3),
            "fcf_note": f"operating cash flow {mil(cf[i])} less capital expenditures and investments {mil(capex)} ({quarter} release)",
            "note": f"the company's adjusted earnings per share, {usd(own)} (GAAP {usd(eps[i])})", "eps_basis": BASIS[y]}
    d["rows"] = LAST_ROW[k0:]
    PR.append(d)
for p in PR:                                     # the full years in the releases against the 10-Ks that followed
    a = p.get("fy_actual")
    if a:
        v, y = VK[a["fy_label"]], str(a["fy"])
        assert (a["revenue_usd_b"], a["margin"], a["tax_rate"], a["fcf_b"], a["cash_b"], a["diluted_shares_m"], a["prod"]) == (
            v["revenue_usd_b"][y], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["cash_b"], v["diluted_shares_m"][y], v["prev_fy_prod"]), (a, v)
        assert v["eps_normalized"][y] == a["eps"], y
f["prints"] += PR

# ── outlooks: production volumes, display only ('q': the quarter an outlook covers, None: the year) ───────────────────────────
UNUSED = "a production outlook, no input of method r2 (a volume, not revenue, EPS or a margin)"
G = []


def guide(fy, sid, doc, p, *qs, q=None, unused=UNUSED):
    G.append({"fy": fy, "q": q, "published": D(sid), "source": sid, "doc": doc, "display": "' and '".join(quote(p, s) for s in qs), "unused": unused})


def rel(n, y, *qs, **kw):
    guide(y + (n == 4), REL[(n, y)][0], f"Q{n} {y} release", R(n, y), *qs, **kw)


rel(4, 2021, "The company’s 2022 production guidance is 1.8 million barrels of oil equivalent per day (MMBOED), including Libya but excluding impacts from the pending Indonesia disposition and "
    "acquisition of additional APLNG shareholding interest.")
guide(2022, "CP132", "FY2021 10-K", K["FY2021"], "First quarter 2022 production is expected to be 1.75 MMBOED to 1.79 MMBOED.", q=1)
rel(1, 2022, "The company’s full-year production is expected to be approximately 1.76 MMBOED, reflecting a net reduction of approximately 25 MBOED from acquisitions and dispositions closed as of "
    "May 5, 2022.")
rel(2, 2022, "The company’s full-year production is expected to be approximately 1.74 MMBOED reflecting uncertainty in Libya and modest updates across the portfolio.")
rel(3, 2022, "Fourth-quarter 2022 production is expected to be 1.74 to 1.80 million barrels of oil equivalent per day (MMBOED).",
    "The company’s full-year expected production remains unchanged at 1.74 MMBOED.")
rel(4, 2022, "The company’s 2023 production guidance is 1.76 to 1.80 million barrels of oil equivalent per day (MMBOED).")
guide(2023, "CP133", "FY2022 10-K", K["FY2022"], "First quarter 2023 production is expected to be 1.72 MMBOED to 1.76 MMBOED, which includes 35 MBOED of turnaround and stabilizer expansion in "
      "Eagle Ford.", q=1)
rel(1, 2023, "Full-year production is now expected to be 1.78 to 1.80 MMBOED, as compared to prior guidance of 1.76 to 1.80 MMBOED.")
rel(2, 2023, "Full-year production is now expected to be 1.80 to 1.81 MMBOED, as compared to prior guidance of 1.78 to 1.80 MMBOED.",
    "All guidance excludes any impact from the previously announced Surmont and APLNG transactions.")
rel(3, 2023, "Full-year production is expected to be approximately 1.82 MMBOED, as compared to prior guidance of 1.80 to 1.81 MMBOED, due to the Surmont acquisition.")
rel(4, 2023, "The company’s 2024 production guidance is 1.91 to 1.95 million barrels of oil equivalent per day (MMBOED).")
guide(2024, "CP134", "FY2023 10-K", K["FY2023"], "2024 production guidance is 1.91 to 1.95 MMBOED.")
rel(1, 2024, "Second-quarter 2024 production is expected to be 1.91 to 1.95 million barrels of oil equivalent per day.", "All full-year guidance items remain unchanged.")
rel(2, 2024, "Full-year production is expected to be approximately 1.93 to 1.94 MMBOED, as compared to prior guidance of 1.91 to 1.95 MMBOED, reflecting strong second-quarter results.")
rel(3, 2024, "Full-year production is expected to be approximately 1.94 to 1.95 MMBOED, as compared to prior guidance of 1.93 to 1.94 MMBOED.",
    "Guidance excludes any impact from previously announced transactions.")
rel(4, 2024, "The company’s 2025 production guidance is 2.34 to 2.38 million barrels of oil equivalent per day (MMBOED), which includes impacts of 20 MBOED from planned turnarounds.")
guide(2025, "CP135", "FY2024 10-K", K["FY2024"], "2025 production guidance is 2.34 to 2.38 MMBOED which includes 20 MBOED from planned turnarounds.")
rel(1, 2025, "Second-quarter 2025 production is expected to be 2.34 to 2.38 million barrels of oil equivalent per day (MMBOED).",
    "All other guidance remains unchanged. Guidance includes the impact from closed dispositions.")
rel(2, 2025, "Full-year production is expected to be 2.35 to 2.37 MMBOED.",
    "The midpoint of full-year production guidance remains unchanged, even after adjusting for announced and closed dispositions.")
rel(3, 2025, "Full-year production guidance has been raised to 2.375 MMBOED, compared to prior guidance of 2.35 to 2.37 MMBOED.")
rel(4, 2025, "The company’s 2026 production guidance is 2.33 to 2.36 million barrels of oil equivalent per day (MMBOED).")
guide(2026, "CP136", "FY2025 10-K", K["FY2025"], "First-quarter 2026 production is expected to be 2.30 to 2.34 MMBOED, inclusive of weather-related downtime.", q=1)
rel(1, 2026, "Full-year production is expected to be 2.295 to 2.325 MMBOED.",
    "This reflects a 20 MBOED annual adjustment for Qatar, given the exclusion of Qatar production from second-quarter guidance, as well as a 15 MBOED annual royalty rate adjustment at Surmont "
    "due to higher oil prices.")
rel(2, 2026, "Third-quarter 2026 production is expected to be 2.29 to 2.32 million barrels of oil equivalent per day.", "All full-year guidance items remain unchanged.")
rel(3, 2026, "Fourth-quarter 2026 production is expected to be 2.32 to 2.36 million barrels of oil equivalent per day.", q=4)
f["guides"] += sorted(G, key=lambda g: g["published"])

# ── dividends: the ordinary dividend each release declares. The variable return of cash (first filed on 2022-02-03) is declared apart from it and
#    stays text, not in the rate (the FANG rule), until the release of Q3 2024 declares one dividend of $0.78 that takes its place ─────────────
src("CP137", "0001104659-24-065814", f"{C} 8-K: the agreement to acquire Marathon Oil (exhibit 99.1)", "the exchange ratio, pending; the ordinary dividend planned for the fourth quarter")
src("CP138", "0001104659-24-079373", f"{C} 8-K: the FTC's second request on the Marathon Oil merger (Item 8.01)", "the merger still pending")
src("CP139", "0001104659-24-122112", f"{C} 8-K: the acquisition of Marathon Oil completed", "the exchange ratio")
src("CP140", "0001163165-25-000058", f"{C} 10-Q for the third quarter of 2025", "the workforce reduction")
VROC, ONE = "the variable return of cash is declared apart and left out of the rate", "one ordinary dividend, no variable return declared"
DIVS = [
    ((4, 2021), 0.46, "ConocoPhillips announced a quarterly ordinary dividend of 46 cents per share, payable March 1, 2022, to stockholders of record at the close of business on Feb. 14, 2022.",
     ["In addition, the company announced a second-quarter VROC of 30 cents per share, payable April 14, 2022, to stockholders of record at the close of business on March 31, 2022.",
      "Announced an increase to expected 2022 return of capital to shareholders to a total of $8 billion, with the incremental $1 billion to be distributed through share repurchases and VROC "
      "tiers."], VROC),
    ((1, 2022), 0.46, "ConocoPhillips announced a quarterly ordinary dividend of 46 cents per share, payable June 1, 2022, to stockholders of record at the close of business on May 17, 2022.",
     ["In addition, the company announced a third-quarter VROC of 70 cents per share, payable July 15, 2022, to stockholders of record at the close of business on June 28, 2022.",
      "Announced an increase in expected 2022 returns of capital to shareholders to a total of $10 billion, with the incremental $2 billion to be distributed through share repurchases and VROC "
      "tiers."], VROC),
    ((2, 2022), 0.46, "ConocoPhillips announced a quarterly ordinary dividend of 46 cents per share, payable Sept. 1, 2022, to stockholders of record at the close of business on Aug. 16, 2022.",
     ["In addition, the company announced a fourth-quarter VROC of $1.40 per share, payable Oct. 14, 2022, to stockholders of record at the close of business on Sept. 29, 2022.",
      "Announced a $5 billion increase in expected 2022 return of capital to shareholders to a total of $15 billion."], VROC),
    ((3, 2022), 0.51, "ConocoPhillips announced a quarterly ordinary dividend of 51 cents per share, payable Dec. 1, 2022, to stockholders of record at the close of business on Nov. 15, 2022.",
     ["In addition, the company announced a VROC of 70 cents per share, payable Jan. 13, 2023, to stockholders of record at the close of business on Dec. 27, 2022.",
      "The company also announced the Board of Directors approved a $20 billion increase in the existing share repurchase program to $45 billion, consistent with the company’s plan for future share "
      "repurchases."], VROC),
    ((4, 2022), 0.51, "The company declared a quarterly ordinary dividend of $0.51 per share, payable March 1, 2023, to stockholders of record at the close of business on Feb. 14, 2023.",
     ["In addition, the company announced a VROC of $0.60 per share, payable April 14, 2023, to stockholders of record at the close of business on March 29, 2023.",
      "ConocoPhillips announced its 2023 planned return of capital to shareholders of $11 billion."], VROC),
    ((1, 2023), 0.51, "ConocoPhillips announced a quarterly ordinary dividend of $0.51 per share, payable June 1, 2023, to stockholders of record at the close of business on May 16, 2023.",
     ["In addition, the company announced a VROC of $0.60 per share, payable July 14, 2023, to stockholders of record at the close of business on June 27, 2023.",
      "Distributed $3.2 billion to shareholders through a three-tier return of capital framework, including $1.7 billion through share repurchases and $1.5 billion through the ordinary dividend and "
      "VROC."], VROC),
    ((2, 2023), 0.51, "ConocoPhillips announced a quarterly ordinary dividend of $0.51 per share, payable September 1, 2023, to stockholders of record at the close of business on August 16, 2023.",
     ["In addition, the company announced a VROC of $0.60 per share, payable October 16, 2023, to stockholders of record at the close of business on September 28, 2023.",
      "Distributed $2.7 billion to shareholders through a three-tier framework, including $1.4 billion through the ordinary dividend and variable return of cash (VROC) and $1.3 billion through share "
      "repurchases."], VROC),
    ((3, 2023), 0.58, "ConocoPhillips announced a quarterly ordinary dividend of $0.58 per share, payable Dec. 1, 2023, to stockholders of record at the close of business on Nov. 14, 2023.",
     ["Beginning in the first quarter of 2024, ConocoPhillips plans to pay its quarterly ordinary dividend and VROC concurrently and will announce such payments in the same quarter they will be paid.",
      "Distributed $2.6 billion to shareholders through a three-tier framework, including $1.3 billion through the ordinary dividend and variable return of cash (VROC) and $1.3 billion through share "
      "repurchases."], "the variable return of cash stays out of the rate"),
    ((4, 2023), 0.58, "The company declared an ordinary dividend of $0.58 per share and a VROC of $0.20 per share, both payable March 1, 2024, to stockholders of record at the close of business on "
     "Feb. 19, 2024.",
     ["The company declared an ordinary dividend of $0.58 per share and a VROC of $0.20 per share, both payable March 1, 2024, to stockholders of record at the close of business on Feb. 19, 2024.",
      "ConocoPhillips announced its 2024 planned return of capital to shareholders of $9 billion."], VROC),
    ((1, 2024), 0.58, "ConocoPhillips declared an ordinary dividend of $0.58 per share and a VROC of $0.20 per share, both payable June 3, 2024, to stockholders of record at the close of business on "
     "May 13, 2024.",
     ["ConocoPhillips declared an ordinary dividend of $0.58 per share and a VROC of $0.20 per share, both payable June 3, 2024, to stockholders of record at the close of business on May 13, 2024.",
      "Distributed $2.2 billion to shareholders through a three-tier framework, including $1.3 billion through share repurchases and $0.9 billion through the ordinary dividend and VROC."], VROC),
    ((2, 2024), 0.58, "ConocoPhillips declared a third-quarter ordinary dividend of $0.58 per share and a VROC of $0.20 per share, both payable Sept. 3, 2024, to stockholders of record at the close "
     "of business on Aug. 12, 2024.",
     ["In May, ConocoPhillips announced plans to increase the ordinary dividend by 34% to $0.78 per share starting in the fourth quarter of 2024.",
      "This will incorporate the current VROC of $0.20 per share into the ordinary dividend."], VROC + ", the planned $0.78 not declared yet"),
    ((3, 2024), 0.78, "ConocoPhillips declared a fourth-quarter ordinary dividend of $0.78 per share payable Dec. 2, 2024, to stockholders of record at the close of business on Nov. 11, 2024.",
     ["The Board of Directors approved an increase to the company’s existing share repurchase authorization by up to $20 billion."], ONE),
    ((4, 2024), 0.78, "The company declared a first-quarter ordinary dividend of $0.78 per share payable March 3, 2025, to stockholders of record at the close of business on Feb. 17, 2025.",
     ["ConocoPhillips announced its planned 2025 return of capital to shareholders of $10 billion."], ONE),
    ((1, 2025), 0.78, "ConocoPhillips declared a second-quarter ordinary dividend of $0.78 per share payable June 2, 2025, to stockholders of record at the close of business on May 19, 2025.",
     ["Distributed $2.5 billion to shareholders, including $1.5 billion through share repurchases and $1.0 billion through the ordinary dividend."], ONE),
    ((2, 2025), 0.78, "ConocoPhillips declared a third-quarter ordinary dividend of $0.78 per share payable Sept. 2, 2025, to stockholders of record at the close of business on Aug. 18, 2025.",
     ["Distributed $2.2 billion to shareholders, including $1.2 billion through share repurchases and $1.0 billion through the ordinary dividend."], ONE),
    ((3, 2025), 0.84, "ConocoPhillips raised the fourth-quarter ordinary dividend by 8% to $0.84 per share, payable Dec. 1, 2025, to stockholders of record at the close of business on Nov. 17, 2025.",
     ["Distributed over $2.2 billion to shareholders, including $1.3 billion through share repurchases and $1.0 billion through the ordinary dividend."], ONE),
    ((4, 2025), 0.84, "The company declared a first-quarter ordinary dividend of $0.84 per share payable March 2, 2026, to stockholders of record at the close of business on Feb. 18, 2026.",
     ["ConocoPhillips announced its planned 2026 return of capital to shareholders of 45% of CFO."], ONE),
    ((1, 2026), 0.84, "ConocoPhillips declared a second-quarter ordinary dividend of $0.84 per share, payable June 1, 2026, to stockholders of record at the close of business on May 11, 2026.",
     ["Distributed $2.0 billion to shareholders, including $1.0 billion through share repurchases and $1.0 billion through the ordinary dividend."], ONE),
    ((2, 2026), 0.84, "ConocoPhillips declared a third-quarter ordinary dividend of $0.84 per share, payable Sept. 1, 2026, to stockholders of record at the close of business on Aug. 17, 2026.",
     ["Increased shareholder distributions to $3.0 billion, including $2.0 billion through share repurchases and $1.0 billion through the ordinary dividend."], ONE),
    ((3, 2026), 0.93, "ConocoPhillips raised its quarterly ordinary dividend by 11% to $0.93 per share, effective with the fourth-quarter dividend, payable Dec. 1, 2026, to stockholders of record at "
     "the close of business on Nov. 16, 2026.",
     ["Distributed $3.4 billion to shareholders, consisting of $2.4 billion through share repurchases and $1.0 billion through the ordinary dividend."], ONE)]
for (q, fy), rate, dq, cap, tail in DIVS:
    p, sid = R(q, fy), REL[(q, fy)][0]
    r = f"${rate:.2f}"
    f["dividends"].append({"published": D(sid), "source": sid, "quarterly": rate, "note": f"{r} a quarter: '{quote(p, dq)}'",
                           "capital": " and ".join(f"'{quote(p, c)}'" for c in cap) + f"; dividend {r} a quarter, {tail}"})
f["dividends"].sort(key=lambda d: d["published"])
assert [d[0] for d in DIVS] == list(REL)

# ── acquisitions, disposals, projects and programmes: text only, each from the filing that makes it public; an acquisition reaches production,
#    revenue and the share count only through the quarters that hold it ───────────────────────────────────────────────────────────
X8 = lambda acc: path(acc, "EX-99.1__*.rows.txt")
E8 = lambda acc: path(acc, "8-K__*.rows.txt")
MRO, FTC, MRO2, Q325 = X8("0001104659-24-065814"), E8("0001104659-24-079373"), E8("0001104659-24-122112"), path("0001163165-25-000058", "10-Q__*.rows.txt")
WORK = "As part of these initiatives, we are anticipating a reduction in our employee workforce."
assert "reduction in our employee workforce" not in text(path("0001163165-25-000042", "10-Q__*.rows.txt"))[0]
DEALS = [
    ("CP112", "acquisitions and disposals:", [
        (R(4, 2021), "Acquired and integrated Concho, capturing over $1 billion of savings ahead of schedule; acquired Shell’s Permian assets on Dec. 1, 2021."),
        (R(4, 2021), "Exercised preemption right to purchase additional 10% shareholding interest in APLNG, expected to close in the first quarter of 2022."),
        (R(4, 2021), "Generated $0.3 billion in disposition proceeds from noncore asset sales and entered into agreements to sell an additional $1.8 billion in assets, subject to customary closing "
                     "adjustments.")], "Shell's Permian assets in the figures for one month, the agreed sales still in them"),
    ("CP113", "disposals and Cenovus shares:", [
        (R(1, 2022), "Divested $1.4 billion of noncore assets during the quarter and an additional $0.4 billion in April."),
        (R(1, 2022), "Special items for the current quarter were primarily comprised of a tax benefit related to closure of an audit, a gain associated with the Indonesia divestiture and a gain on "
                     "Cenovus Energy (CVE) equity.")], "in GAAP, out of the adjusted EPS"),
    ("CP114", "LNG projects:", [
        (R(2, 2022), "Expanded global LNG portfolio through participation in QatarEnergy’s North Field East LNG project and announced a non-binding Heads of Agreement with Sempra Infrastructure with "
                     "opportunities to participate in large-scale LNG projects, an LNG offtake of approximately 5 million tonnes per annum and related carbon capture activities.")],
     "in no reported figure"),
    ("CP115", "LNG projects:", [
        (R(3, 2022), "Expanded global LNG portfolio through participation in QatarEnergy’s North Field South LNG project and agreed to terminal services in Germany for a 15-year period at the "
                     "prospective German LNG Terminal.")], "in no reported figure"),
    ("CP116", "projects:", [
        (R(4, 2022), "The company has received and is now reviewing the Bureau of Land Management’s final Supplemental Environmental Impact Statement for Willow Project, a major milestone in the "
                     "permitting process that commenced in 2018."),
        (R(4, 2022), "signed 20-year agreement for 5 MTPA of LNG offtake and executed agreement to purchase 30% equity stake in Phase 1 of Port Arthur LNG (PALNG).")], "in no reported figure"),
    ("CP117", "projects:", [
        (R(1, 2023), "Commenced construction on the Willow project after receiving a positive record of decision from the U.S. Department of the Interior approving a development plan with three core "
                     "pads."),
        (R(1, 2023), "Acquired 30% equity interest in Port Arthur LNG joint venture upon final investment decision for Phase 1.")], "no production from either"),
    ("CP118", "acquisition agreed:", [
        (R(2, 2023), "Executed agreement to purchase the remaining 50% interest in Surmont, subject to regulatory approvals and other closing conditions.")], "pending: in no figure"),
    ("CP119", "acquisition completed:", [
        (R(3, 2023), "Completed the purchase of the remaining 50% interest in Surmont in October for approximately $2.7 billion as well as future contingent payments of up to $0.4 billion CAD "
                     "($0.3 billion).")], "in no reported quarter yet: production and revenue are without it"),
    ("CP120", "acquisition completed, project approved:", [
        (R(4, 2023), "Acquired the remaining 50% interest in Surmont for approximately $2.7 billion as well as future contingent payments of up to $0.4 billion CAD ($0.3 billion)."),
        (R(4, 2023), "Made final investment decision (FID) on the Willow project.")], "the second half of Surmont in the figures from its closing in October, the year-ago quarter without it"),
    ("CP121", "projects:", [
        (R(1, 2024), "Executed a successful first major winter construction season at Willow in Alaska and advanced development of LNG projects in the U.S. and Qatar.")], "no production from them"),
    ("CP137", "acquisition agreed:", [
        (MRO, "Under the terms of the agreement, Marathon Oil shareholders will receive 0.2550 shares of ConocoPhillips common stock for each share of Marathon Oil common stock, representing a 14.7% "
              "premium to the closing share price of Marathon Oil on May 28, 2024, and a 16.0% premium to the prior 10-day volume-weighted average price."),
        (MRO, "Independent of the transaction, ConocoPhillips expects to increase its ordinary base dividend by 34% to 78 cents per share starting in the fourth quarter of 2024.")],
     "pending: in no figure; the higher dividend planned, not declared"),
    ("CP138", "acquisition agreed, under review:", [
        (FTC, "On July 11, 2024, ConocoPhillips and Marathon each received a request for additional information and documentary materials (“Second Request”) from the Federal Trade Commission (“FTC”) "
              "in connection with the FTC’s review of the Merger.")], "pending: in no figure"),
    ("CP122", "acquisition agreed:", [
        (R(2, 2024), "Announced agreement to acquire Marathon Oil in an all-stock transaction."),
        (R(2, 2024), "“Our previously announced plan to acquire Marathon Oil is progressing, and we expect to close late in the fourth quarter.”")], "pending: in no figure"),
    ("CP123", "acquisitions agreed:", [
        (R(3, 2024), "Exercised preferential rights and signed an agreement to acquire additional working interests in the Kuparuk River and Prudhoe Bay units in Alaska for approximately $300 "
                     "million, with expected close by year-end, subject to customary closing conditions.")], "pending, as is the acquisition of Marathon Oil: in no figure"),
    ("CP139", "acquisition completed:", [
        (MRO2, "On November 22, 2024, ConocoPhillips, a Delaware corporation (the “Company”), completed its previously announced acquisition of Marathon Oil Corporation, a Delaware corporation "
               "(“Marathon”).")], "in no reported quarter yet: production, revenue and the diluted share count are without it"),
    ("CP124", "acquisition completed, disposals agreed:", [
        (R(4, 2024), "Completed the acquisition of Marathon Oil, adding high-quality, low cost of supply inventory adjacent to the company’s leading U.S. unconventional position."),
        (R(4, 2024), "Advanced previously announced $2 billion disposition target by signing agreements to divest noncore Lower 48 assets of $0.6 billion, subject to customary closing adjustments and "
                     "expected to close in the first half of 2025.")], "Marathon Oil in the figures for one month, the year-ago quarter without it; the assets to be sold still in them"),
    ("CP125", "disposals:", [
        (R(1, 2025), "Completed $1.3 billion of noncore Lower 48 asset sales, including $0.6 billion during the quarter and $0.7 billion in May with the close of Ursa and associated assets.")],
     "in the figures to each closing; Marathon Oil in the quarter, the year-ago quarter without it"),
    ("CP126", "disposal agreed, cost programme:", [
        (R(2, 2025), "Signed an agreement to sell Anadarko Basin assets for $1.3 billion, expected to close at the beginning of the fourth quarter, exceeding $2 billion disposition target ahead of "
                     "schedule."),
        (R(2, 2025), "Announced incremental cost reductions and margin enhancements of more than $1 billion anticipated on a run-rate basis by year-end 2026.")], "the sale pending, the cost "
     "programme in no figure"),
    ("CP140", "disposal completed, workforce reduction:", [
        (R(3, 2025), "On October 1, 2025, the company closed the disposition of Anadarko Basin assets for $1.3 billion."),
        (R(3, 2025), "Special items for the quarter primarily relate to restructuring costs."), (Q325, WORK)],
     "the Anadarko Basin in every reported quarter; the restructuring costs in GAAP, out of the adjusted EPS"),
    ("CP128", "disposals and concession:", [
        (R(4, 2025), "Closed $3.2 billion in dispositions in 2025 and on track to meet $5 billion total disposition target by year-end 2026."),
        (R(4, 2025), "Signed an agreement to extend the Waha Concession in Libya through 2050, with new fiscal terms, subject to normal regulatory approvals.")], "the disposals in the figures to "
     "each closing"),
    ("CP129", "Qatar:", [
        (R(1, 2026), "For the second quarter, the company is excluding Qatar from production guidance, given uncertainty surrounding the conflict in the Middle East."),
        (R(1, 2026), "Organic growth from Lower 48 was more than offset by downtime, which includes the impact of the Middle East conflict on Qatar, and higher Surmont royalties.")],
     "in the quarter's production as published"),
    ("CP130", "disposals and agreements:", [
        (R(2, 2026), "Signed agreements to sell noncore Lower 48 assets for $1.7 billion, which closed in July, achieving $5 billion disposition target ahead of schedule."),
        (R(2, 2026), "Signed an agreement to acquire a 42% interest in a joint venture in the Kirkuk area of northern Iraq, accessing long-life, conventional redevelopment opportunities at an "
                     "attractive entry cost and competitive cost of supply; closing expected by year-end 2026.")], "the assets sold in July in every reported quarter, the joint venture pending"),
    ("CP131", "Qatar and a tax reserve:", [
        (R(3, 2026), "Organic growth from Lower 48 was more than offset by the impact of the Middle East conflict on Qatar and higher Surmont royalties."),
        (R(3, 2026), "Special items for the quarter primarily reflect the reversal of a tax reserve.")], "Qatar in the quarter's production as published; the tax reserve in GAAP, out of the adjusted "
     "EPS")]
f["deals"] += [{"published": D(s), "source": s, "label": lab, "text": " and ".join(f"'{quote(*q)}'" for q in qs) + f" ({st})"} for s, lab, qs, st in DEALS]
f["deals"].sort(key=lambda x: x["published"])
# what enters late is in no earlier filing read
for (q, fy), p in RP.items():
    t, at = text(p)[0], (fy, q)
    assert at >= (2024, 2) or "Marathon" not in t, at
    assert at >= (2023, 2) or "remaining 50%" not in t, at
    assert at >= (2025, 3) or "restructuring costs" not in t, at
    assert at >= (2026, 1) or "Middle East conflict" not in t and "conflict in the Middle East" not in t, at
    assert at <= (2024, 3) or not re.search(r"declared[^.]*VROC of", t), at

# ── the price series against the closing prices the 10-Ks state for the last business day of June ─────────────────────────────────
assert not [v for v in chart["events"]["splits"].values() if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "2012-05-01"], "a later Yahoo factor"
stated = {}
for k, y in Y5.items():
    x = re.search(rf"on June 30, {y}, the last business day of the registrant’s most recently completed second fiscal quarter, based on the closing price on that date of \$([\d.]+)", text(K[k])[0])
    CHECK.setdefault(K[k], []).append(x.group(0))
    stated[k] = float(x.group(1))
    d = max(t for t in TDAYS if t <= f"{y}-06-30")
    if k == "FY2024":                            # this 10-K repeats the figure of the year before; no check is taken from it
        assert stated[k] == stated["FY2023"]
        continue
    f["price_check_pct"][f"{NEW}: close of {d} ({k} 10-K ${stated[k]:.2f})"] = round(abs(PX[d][2] / stated[k] - 1) * 100, 3)
print("gap between Yahoo's prices and the 10-Ks', %:", {k: v for k, v in f["price_check_pct"].items() if NEW in k})
assert max(v for k, v in f["price_check_pct"].items() if NEW in k) < 0.02
f["sources"] = dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
with open(os.path.join(SP, "checklist_cop_2022.json"), "w") as fh:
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
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"])
for v in V[1:]:
    print(v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"],
          v["prev_fy_prod"], v["prev_fy_prod_pct"], v["sources"])
