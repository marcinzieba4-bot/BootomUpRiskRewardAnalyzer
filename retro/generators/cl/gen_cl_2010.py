#!/usr/bin/env python3
"""Extend retro/facts/CL.json with 2010-2013 (filings accepted 2010-01-28 to 2013-10-24), asserting that every earlier fact is unchanged.
Same discipline as gen_cl.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own filing.
Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 21665 <dir>
    python3 retro/tools/edgar.py fetch 21665 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K

    python3 -I retro/generators/cl/gen_cl_2010.py --filings <dir> --facts-in <the 2008-2009 sheet> [--out retro/facts/CL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cl_2010.json

--facts-in is the 2008-2009 sheet gen_cl.py writes (default: retro/facts/CL.json, which must then hold 2008-2009 only). What the batch
reads and decides is in retro/README.md, "CL 2010-2013".
"""
import argparse
import copy
import datetime as dt
import glob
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 21665
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("CL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "CL.json"), encoding="utf-8"))
f = copy.deepcopy(old)
assert max(p["published"] for p in old["prints"]) == "2009-10-29" and len(old["history_vintages"]) == 3, "--facts-in must be the 2008-2009 sheet"
FY08 = old["history_vintages"][-1]


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|CAPTION|PAGE|FN|F\d)>", " ", s)
    s = " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))
    return s


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's cells, with the converter's split negative cells ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+) \| (?:\)%?|%\))", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)? ?%?\)? ?%?$|^[—–-]%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0) or r[1].endswith("T05:00:00.000Z"):
        when = f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
        day = r[0]
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def typed(p, line, *toks):
    """One converted row, word for word in its filing, whose cells hold the typed tokens in order (for rows with '$' cells); returns
    the numbers."""
    quote(p, line)
    cs = cells(line)[1:]
    assert cs[:len(toks)] == list(toks), (line, toks)
    return [num(t) for t in toks]


# ── sources, in the order they were filed ──
SID, PUB, F = {}, {}, {}


def add(key, acc, pat, title, supports):
    sid = f"CL{29 + len(SID)}"
    src(sid, acc, title, supports)
    SID[key], PUB[key], F[key] = sid, SOURCES[sid]["published"], path(acc, pat)


def release(q, acc, extra="", pat="EX-99*__*.rows.txt"):
    add(q, acc, pat, f"Colgate-Palmolive {q} earnings release (8-K Item 2.02, exhibit 99)",
        f"the {q} print: the income statement, the figures excluding the items the company lists, the components of the sales change, the "
        f"outlook{extra}")


def annual(y, acc):
    add(y, acc, "10-K__*.rows.txt", f"Colgate-Palmolive Company FY{y} 10-K",
        f"history vintage FY{y} ({y - 9}-{y})" + ("; the quarterly dividend raised in February 2010" if y == 2009 else ""))


def quarterly(q, acc, what):
    add(q + " 10-Q", acc, "10-Q__*.rows.txt", f"Colgate-Palmolive {q} 10-Q", what)


release("Q4 2009", "0001157523-10-000417")
annual(2009, "0001140361-10-008522")
release("Q1 2010", "0001157523-10-002483")
release("Q2 2010", "0001157523-10-004449")
release("Q3 2010", "0001157523-10-006223")
release("Q4 2010", "0001157523-11-000402")
annual(2010, "0001140361-11-011883")
release("Q1 2011", "0001157523-11-002393")
quarterly("Q1 2011", "0001140361-11-023652", "the annualized common stock dividend")
release("Q2 2011", "0001157523-11-004364")
release("Q3 2011", "0001157523-11-006045")
quarterly("Q3 2011", "0001445305-11-003083", "the quarterly common stock dividend declared")
release("Q4 2011", "0001157523-12-000307")
annual(2011, "0001445305-12-000409")
release("Q1 2012", "0001157523-12-002127")
quarterly("Q1 2012", "0001545547-12-000005", "the annualized common stock dividend")
release("Q2 2012", "0001157523-12-003912")
release("Q3 2012", "0001157523-12-005370")
release("Q4 2012", "0001157523-13-000392")
annual(2012, "0001445305-13-000275")
add("2013-03-07", "0001157523-13-001289", "EX-99__*.rows.txt", "Colgate-Palmolive 8-K of 2013-03-07 (Item 8.01, exhibit 99)",
    "the two-for-one stock split and the quarterly dividend of $0.68 before it")
release("Q1 2013", "0001157523-13-002005", "; exhibit 99.2: the segments reclassified from 2013", "EX-99.1__*.rows.txt")
release("Q2 2013", "0001157523-13-003547")
release("Q3 2013", "0001157523-13-004897", "; exhibit 99.2: the Greater Asia/Africa segment reported as two", "EX-99.1__*.rows.txt")
assert [PUB[k] for k in PUB] == sorted(PUB.values())
R992 = {q: path(a, "EX-99.2__*.rows.txt") for q, a in (("Q1 2013", "0001157523-13-002005"), ("Q3 2013", "0001157523-13-004897"))}
QTRS = [k for k in SID if isinstance(k, str) and re.fullmatch(r"Q\d \d{4}", k)]
assert len(QTRS) == 16

# ── the income statement as reported (table 1: the quarter; table 2: the year), and the figures excluding the listed items ──
NI = r"Net income( attributable to Colgate-Palmolive Company)?"


def reported(q, table):
    """This year and last year as reported (Q4 2009: the four-column table, whose fourth column is last year excluding its charges)."""
    p, n = F[q], 4 if q == "Q4 2009" else 2
    tab, out, rows_ = rf"^Table {table}$", {}, []
    for k, rx in (("rev", r"Net sales"), ("cogs", r"Cost of sales"), ("gp", r"Gross profit"), ("oi", r"Operating profit"),
                  ("pt", r"Income before income taxes"), ("tx", r"Provision for income taxes"), ("ni", NI), ("eps", r"Diluted")):
        out[k], t = row(p, rx, tab, n=n)
        rows_.append(t)
    if q == "Q2 2010":                           # this release prints no share count, and the 10-Q that does came after the close: net income
        out["sh"] = [round(out["ni"][j] / out["eps"][j], 1) for j in (0, 1)]      # over diluted EPS (display only: the EPS check)
    else:
        out["sh"], t = row(p, r"Diluted", tab, after=r"^Average common shares outstanding", n=n)
        rows_.append(t)
    gm, _ = row(p, r"Gross profit margin", tab)
    om, _ = row(p, r"Operating profit margin", tab)
    for j in (0, 1):
        assert abs(out["rev"][j] - out["cogs"][j] - out["gp"][j]) < 1.01, (q, j)
        assert abs(out["gp"][j] / out["rev"][j] * 100 - gm[j]) < 0.0751 and abs(out["oi"][j] / out["rev"][j] * 100 - om[j]) < 0.0751, (q, j)
        assert abs(out["ni"][j] / out["sh"][j] - out["eps"][j]) < 0.0125, (q, j)
    return out, rows_


# where each release prints the figures excluding its listed items: q -> (table of the quarter, table of the year); None: no item
XT = {"Q4 2009": (1, 2), "Q1 2010": (2, None), "Q4 2010": (3, 4), "Q1 2011": (2, None), "Q3 2011": (3, None), "Q4 2011": (3, 4), "Q1 2012": (7, None),
      "Q2 2012": (8, None), "Q3 2012": (8, None), "Q4 2012": (8, 9), "Q1 2013": (6, None), "Q2 2013": (8, None), "Q3 2013": (8, None)}
# the adjusted columns of the wide tables (this year, last year) of each row, and the row's number of cells
WIDE = {("Q1 2010", 2): {"oi": (4, 2, 3), "eps": (4, 2, 3)}, ("Q4 2010", 3): {"oi": (6, 4, 5), "eps": (6, 4, 5)},
        ("Q4 2010", 4): {"oi": (7, 5, 6), "eps": (7, 5, 6)}, ("Q1 2011", 2): {"oi": (4, 0, 3), "eps": (4, 0, 3)},
        ("Q3 2011", 3): {"cogs": (4, 2, 3), "oi": (6, 4, 5), "eps": (6, 4, 5)},
        ("Q4 2011", 3): {"cogs": (3, 2, None), "oi": (10, 4, 9), "eps": (10, 4, 9)},
        ("Q4 2011", 4): {"cogs": (3, 2, None), "oi": (12, 5, 11), "eps": (12, 5, 11)}}


def excluding(q, table, s):
    """(cost of sales, operating profit, diluted EPS) x (this year, last year), excluding the items the release lists."""
    ex = {k: [s[k][0], s[k][1]] for k in ("cogs", "oi", "eps")}
    if table is None:
        return ex, []
    p, tab, rows_ = F[q], rf"^Table {table}$", []
    if q == "Q4 2009":                           # 2009 carries no item; 2008 excluding its restructuring charges is the fourth column
        return {k: [s[k][0], s[k][3]] for k in ex}, []
    if (q, table) in WIDE:
        for k, (n, a_, b_) in WIDE[(q, table)].items():
            v, t = row(p, {"cogs": r"Cost of sales", "oi": r"Operating profit", "eps": r"Diluted"}[k], tab, n=n)
            ex[k] = [v[a_], v[b_] if b_ is not None else s[k][1]]
            assert v[0] == s[k][0], (q, k, v)
            rows_.append(t)
    else:                                        # from Q1 2012: 'GAAP' and 'non-GAAP' rows
        g, t = row(p, r"Gross profit, non-GAAP", tab, n=2)
        ex["cogs"] = [round(s["rev"][j] - g[j], 1) for j in (0, 1)]
        g0, _ = row(p, r"Gross profit, GAAP", tab, n=2)
        assert g0 == s["gp"][:2], (q, g0)
        o, t_ = row(p, r"Operating profit, non-GAAP", tab)
        e, te = row(p, r"(Diluted earnings per common share, non-GAAP|Earnings per common share, diluted, non-GAAP)", tab)
        e0, _ = row(p, r"(Diluted earnings per common share, GAAP|Earnings per common share, diluted, GAAP)", tab)
        assert e0[:2] == s["eps"][:2], (q, e0)
        ex["oi"], ex["eps"] = o[:2], e[:2]
        rows_ += [t, t_, te]
    return ex, rows_


# the components of the sales change (the Total Company row): the columns each release prints
C6 = ("reported", "ex_divest", "organic", "volume", "price", "fx")
C5 = ("reported", "organic", "volume", "price", "fx")
C7 = ("reported", "organic", "volume_reported", "organic_volume", "volume", "price", "fx")      # 'volume': excluding divested businesses
COLS = {q: C6 if i < 2 else C5 if i < 7 else C7 for i, q in enumerate(QTRS)}      # Q4 2009-Q1 2010; to Q2 2011; from Q3 2011
assert [len(COLS[q]) for q in QTRS] == [6, 6, 5, 5, 5, 5, 5] + [7] * 9
CTAB = {"Q4 2009": 6, "Q1 2010": 6, "Q2 2010": 7, "Q3 2010": 7, "Q4 2010": 8, "Q1 2011": 6, "Q2 2011": 7, "Q3 2011": 8, "Q4 2011": 8, "Q1 2012": 6,
        "Q2 2012": 6, "Q3 2012": 6, "Q4 2012": 6, "Q1 2013": 5, "Q2 2013": 6, "Q3 2013": 6}


def components(q, year=False):
    cols = COLS[q]
    two = len(cols) < 7                          # the quarter and the year to date side by side; from Q3 2011 a table each
    v, t = row(F[q], r"Total Company( \(1\) \(2\))?", rf"^Table {CTAB[q] + (1 if year and not two else 0)}$")
    quote(F[q], "Organic")
    v = v[len(cols):] if year and two else v[:len(cols)]
    c = dict(zip(cols, v))
    assert len(c) == len(cols), (q, v)
    ov = c.get("organic_volume", c["volume"])
    assert abs(ov + c["price"] - c["organic"]) < 0.01, (q, c)        # the company's organic figure is (organic) volume plus pricing
    assert abs(c.get("volume_reported", c["volume"]) + c["price"] + c["fx"] - c["reported"]) < 1.01, (q, c)
    return c, t


# what each release says of the quarter's sales, in its own words
WORDS = {
    "Q4 2009": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 6.5%.",
    "Q1 2010": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 6.0%.",
    "Q2 2010": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 3.5%.",
    "Q3 2010": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 3.0%.",
    "Q4 2010": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 1.0%.",
    "Q1 2011": "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew 1.5%.",
    "Q2 2011": "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew 3.5%.",
    "Q3 2011": "The Sanex acquisition contributed 2.0% to sales and volume growth. Organic sales (Net sales excluding foreign exchange, acquisitions and "
               "divestments) grew 5.0%.",
    "Q4 2011": "The Sanex acquisition contributed 1.5% to sales and volume growth. Organic sales (Net sales excluding foreign exchange, acquisitions and "
               "divestments) grew 6.0%.",
    "Q1 2012": "The Sanex acquisition contributed 1.5% to sales and volume growth. Organic sales (Net sales excluding foreign exchange, acquisitions and "
               "divestments) grew 6.5%.",
    "Q2 2012": "The Sanex acquisition contributed 1.0% to sales and volume growth. Organic sales (Net sales excluding foreign exchange, acquisitions and "
               "divestments) grew 8.0%.",
    "Q3 2012": "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew 5.0%.",
    "Q4 2012": "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew 4.0%.",
    "Q1 2013": "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew 6.0%.",
    "Q2 2013": "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew 5.5%.",
    "Q3 2013": "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew 6.0%."}
VZ = "the one-time charge for the transition to hyperinflationary accounting in Venezuela"
BR = "business realignment and other cost-saving initiatives"
LAND = "costs related to the sale of land in Mexico"
ITEMQ = {  # what the figures excluding items leave out: (this year's quarter, the year-ago quarter)
    "Q4 2009": (None, "restructuring charges"), "Q1 2010": (VZ, None), "Q2 2010": (None, None), "Q3 2010": (None, None),
    "Q4 2010": ("termination benefits, a gain on the sale of non-core product lines and a tax initiative, which offset each other", None),
    "Q1 2011": (None, VZ), "Q2 2011": (None, None),
    "Q3 2011": (f"the gain on the sale of the Colombia laundry detergent brands, {BR} and {LAND}", None),
    "Q4 2011": (f"{BR}, {LAND} and a French competition law matter", "termination benefits, a gain on the sale of non-core product lines and a tax "
                                                                    "initiative, which offset each other"),
    "Q1 2012": (f"{BR} and {LAND}", None), "Q2 2012": (f"{BR} and {LAND}", None),
    "Q3 2012": (f"{BR} and {LAND}", f"the gain on the sale of the Colombia laundry detergent brands, {BR} and {LAND}"),
    "Q4 2012": (f"the 2012 Restructuring Program and {LAND}", f"{BR}, {LAND} and a French competition law matter"),
    "Q1 2013": (f"the remeasurement charge for the devaluation in Venezuela, the 2012 Restructuring Program and {LAND}", f"{BR} and {LAND}"),
    "Q2 2013": (f"the 2012 Restructuring Program, {LAND} and a charge for a European competition law matter", f"{BR} and {LAND}"),
    "Q3 2013": (f"the 2012 Restructuring Program and {LAND}", f"{BR} and {LAND}")}
ORDER = [p_["quarter"] for p_ in old["prints"]] + QTRS
mg = lambda a_, b_: round(a_ / b_ * 100, 2)
PRINTS, REP = [], {}
for q in QTRS:
    p, sid = F[q], SID[q]
    qn, fy = int(q[1]), int(q[3:])
    s_, rows_ = reported(q, 1)
    REP[q] = s_
    ex, rx_ = excluding(q, XT.get(q, (None, None))[0], s_)
    c, ct = components(q)
    words = quote(p, WORDS[q])
    raw = {"rev_m": s_["rev"][0], "rev_prior_m": s_["rev"][1], "ex_rev_m": s_["rev"][0], "ex_rev_prior_m": s_["rev"][1],
           "ex_cogs_m": ex["cogs"][0], "ex_cogs_prior_m": ex["cogs"][1], "ex_oi_m": ex["oi"][0], "ex_oi_prior_m": ex["oi"][1],
           "eps_q": ex["eps"][0], "eps_q_prior": ex["eps"][1], "eps_gaap": s_["eps"][0], "eps_gaap_prior": s_["eps"][1],
           "dil_sh_m": s_["sh"][0], "volume_pct": c["volume"], "price_pct": c["price"], "fx_pct": c["fx"],
           "ex_divest_pct": c.get("ex_divest"), "organic_stated": c["organic"]}
    if "organic_volume" in c:                    # an acquisition in the volume: the organic figure has its own volume column
        raw["organic_volume_pct"] = c["organic_volume"]
        assert c["organic_volume"] <= c["volume"], q
    assert abs(pct1(raw["rev_prior_m"], raw["rev_m"]) - c["reported"]) < 0.51, (q, c)
    g, g0 = mg(raw["ex_rev_m"] - raw["ex_cogs_m"], raw["ex_rev_m"]), mg(raw["ex_rev_prior_m"] - raw["ex_cogs_prior_m"], raw["ex_rev_prior_m"])
    m, m0 = mg(raw["ex_oi_m"], raw["ex_rev_m"]), mg(raw["ex_oi_prior_m"], raw["ex_rev_prior_m"])
    a_, b_ = ITEMQ[q]
    rep_ = f"diluted EPS ${raw['eps_gaap']:.2f} as reported (${raw['eps_gaap_prior']:.2f} a year ago)"
    ex_ = "; ".join(x for x in (f"the figures without items leave out {a_}" if a_ else "", f"the year-ago quarter's leave out {b_}" if b_ else "") if x)
    note = f"organic sales growth is the release's own organic figure; {rep_}; " + (ex_ or "the release lists no item") + ("; the release prints no share count: net income over diluted EPS" if q == "Q2 2010" else "") + f"; the release: '{words}'"
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB[q], "release_time": SOURCES[sid]["filed"], "release": PUB[q], "raw": raw,
          "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct1(raw["rev_prior_m"], raw["rev_m"]), "organic_pct": c["organic"],
          "volume_pct": c["volume"], "price_pct": c["price"], "fx_pct": c["fx"], "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
          "gross_margin": g, "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"],
          "eps_pct": pct1(raw["eps_q_prior"], raw["eps_q"]), "diluted_shares_m": raw["dil_sh_m"], "rows": rows_ + rx_ + [ct],
          "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print", "note": note}
    if "organic_volume" in c:
        pr["organic_volume_pct"] = c["organic_volume"]
    assert "before the open" in pr["release_time"], q
    PRINTS.append(pr)
P = {p_["quarter"]: p_ for p_ in PRINTS}
for q in QTRS:                                   # each year-ago figure is the one its own release printed (after the split, half of it to the cent)
    y0 = f"{q[:3]}{int(q[3:]) - 1}"
    prior = P.get(y0) or next(x for x in old["prints"] if x["quarter"] == y0)
    k = 2 if q in ("Q2 2013", "Q3 2013") else 1
    assert abs(prior["eps_q"] / k - P[q]["eps_q_prior"]) < 0.0101, (q, prior["eps_q"], P[q]["eps_q_prior"])
    assert q == "Q4 2009" or abs(prior["op_margin"] - (P[q]["op_margin"] - P[q]["op_margin_bp"] / 100)) < 0.011, (q, "year-ago operating margin")      # Q4 2008: SFAS 160 basis since

# ── a Q4 print's full-year actuals ──
YI = {2009: None, 2010: f"{VZ}, termination benefits, a gain on the sale of non-core product lines and a tax initiative",
      2011: f"the gain on the sale of the Colombia laundry detergent business, {BR}, {LAND} and a French competition law matter",
      2012: f"the 2012 Restructuring Program, {BR} and {LAND}"}
EPS = {}
for y in (2009, 2010, 2011, 2012):
    q = f"Q4 {y}"
    sid = SID[q]
    s_, rows_ = reported(q, 2)
    ex, rx_ = excluding(q, XT[q][1], s_)
    c, ct = components(q, year=True)
    e, gaap, lab = ex["eps"][0], s_["eps"][0], f"FY{y % 100:02d}"
    EPS[y] = (e, sid, f"the {q} release's ${e:.2f} excluding {YI[y]} (GAAP ${gaap:.2f})" if YI[y] else f"${e:.2f} as reported (the {q} release lists no item in it)")
    assert 0.5 < gaap / e < 2, y                 # the AAPL FY2002 test and its mirror
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": lab, "eps_normalized": e, "revenue_usd_b": round(s_["rev"][0] / 1000, 4), "diluted_shares_m": s_["sh"][0],
        "op_margin": mg(ex["oi"][0], s_["rev"][0]), "pretax_margin": mg(s_["pt"][0], s_["rev"][0]),
        "pretax_margin_note": f"{lab} income before income taxes on net sales, as reported ({sid})",
        "tax_rate": round(s_["tx"][0] / s_["pt"][0], 4), "tax_note": f"{lab} provision for income taxes on income before income taxes",
        "sales_growth": pct1(s_["rev"][1], s_["rev"][0]), "organic_growth": c["organic"], "normalization_note": f"{lab} {EPS[y][2]}",
        "rows": rows_ + rx_ + [ct]}
assert [EPS[y][0] for y in EPS] == [4.37, 4.84, 5.03, 5.36]
quote(F["Q4 2009"], "Excluding restructuring charges (which pertain only to 2008), net income and diluted earnings per share increased 11% and 13%, respectively.")
# ── the history vintages ──
WHO = "is a leading consumer products company whose products are marketed in over 200 countries and territories throughout the world."
RISK = {2009: "We face vigorous competition around the world, including from other large, multinational consumer product companies, some of which have greater "
              "resources than we do.",
        2010: "We face vigorous competition around the world, including from other large, multinational companies, some of which have greater resources than "
              "we do.",
        2012: "We face vigorous competition worldwide, including from other large, multinational companies, some of which have greater resources than we do."}
RISK[2011] = RISK[2010]
COMP = {y: "The Company’s products are sold in a highly competitive global marketplace" + ("," if y < 2012 else "") + " which has experienced increased trade "
           "concentration and the growing presence of large-format retailers and discounters." for y in (2009, 2010, 2011, 2012)}
RAWM = {2009: "Raw and packaging material commodities such as resins, tallow, corn and soybeans are subject to wide price variations.",
        2010: "Raw and packaging material commodities such as resins, tallow, essential oils, tropical oils, corn and soybeans are subject to wide price variations.",
        2011: "Raw and packaging material commodities such as resins, tropical oils, essential oils, tallow, corn and soybeans are subject to wide price variations.",
        2012: "Raw and packaging material commodities such as resins, tropical oils, essential oils, tallow, poultry, corn and soybeans are subject to wide price "
              "variations."}
BUY = {2009: "The 2010 Program authorizes the repurchase of up to 40 million shares of the Company’s common stock.",
       2010: "The 2010 Program authorizes the repurchase of up to 40 million shares of the Company’s common stock.",
       2011: "The 2011 Program authorizes the repurchase of up to 50 million shares of the Company’s common stock.",
       2012: "Under the 2011 Program, the Company was authorized to purchase up to 50 million shares of the Company’s common stock."}
DIVQ = {2009: 0.44, 2010: 0.53, 2011: 0.58, 2012: 0.62}
SEG = ["North America", "Latin America", "Europe/South Pacific", "Greater Asia/Africa", "Pet Nutrition"]
# 2004-2008: the notes of the FY2008 vintage, year by year
OLDNOTE = dict((x[:4], x[5:]) for x in re.split(r"; (?=FY\d\d )", FY08["normalization"].split("prints one: ")[1]))
assert sorted(OLDNOTE) == ["FY04", "FY05", "FY06", "FY07", "FY08"]
COMPANY = {2000 + int(k[2:]): (FY08["eps_normalized"]["20" + k[2:]], FY08["eps_sources"]["20" + k[2:]], n) for k, n in OLDNOTE.items()}
COMPANY.update(EPS)
SRCPUB = {k: s["published"] for k, s in {**old["sources"], **SOURCES}.items()}
SH, SHSID = {int(k): x for k, x in FY08["diluted_shares_m"].items()}, {}
for k, d_ in FY08["shares_published"].items():     # the 10-K each earlier share count came from, by its date
    SHSID[int(k)] = next(s for s, x in old["sources"].items() if x["published"] == d_ and "10-K" in x["title"])
VINT = []
for y in (2009, 2010, 2011, 2012):
    p, sid = F[y], SID[y]
    yrs = range(y - 9, y + 1)
    lines = text(p)[2]
    i0 = [k for k, ln in enumerate(lines) if ln.startswith("Historical Financial Summary")]
    hdr = " | ".join(str(k) for k in range(y, y - 10, -1))
    i0 = next(k for k in i0 if hdr in lines[k:k + 5])
    got = {}
    for k, rx in (("total", r"Net sales(\(\d\))? \|"), ("eps", r"Per (common )?share, diluted \|")):
        ln = next(x for x in lines[i0:i0 + 12] if re.match(rx, x))
        CHECK.setdefault(p, []).append(ln)
        v = [num(x) for x in cells(ln)[1:] if x and not re.fullmatch(r"\(\d\)", x)]
        assert len(v) == 10, (y, k, v)
        got[k] = {y - j: v[j] for j in range(10)}
    for k in yrs:                                  # no seam: sales and reported EPS agree with the earlier vintages and releases
        o_ = FY08["revenue_usd_b"].get(str(k))
        assert o_ is None or abs(o_ * 1000 - got["total"][k]) < 0.51, (y, k)
        gaap = re.search(r"\(GAAP \$([\d.]+)\)", COMPANY[k][2]) if k in COMPANY else None
        want = float(gaap.group(1)) if gaap else COMPANY[k][0] if k in COMPANY else FY08["eps_normalized"][str(k)]
        assert got["eps"][k] == want, (y, k, got["eps"][k], want)
    v, _ = row(p, r"Diluted EPS", n=9)
    for j in range(3):
        assert abs(v[3 * j] / v[3 * j + 1] - v[3 * j + 2]) < 0.0061 and v[3 * j + 2] == got["eps"][y - j], (y, j)
        assert (y - j) not in SH or SH[y - j] == v[3 * j + 1], (y, j)
        SH[y - j], SHSID[y - j] = v[3 * j + 1], sid
    eps = {k: COMPANY[k][0] if k in COMPANY else got["eps"][k] for k in yrs}
    srcs = {k: COMPANY[k][1] if k in COMPANY else sid for k in yrs}
    three = lambda rx, a_: row(p, rx, a_, n=3)[0]
    pt, tx = three(r"Income before income taxes", r"^Consolidated Statements of Income$"), three(r"Provision for income taxes", r"^Consolidated Statements of Income$")
    oc, cp = three(r"Net cash provided by operations", r"^Consolidated Statements of Income$"), three(r"Capital expenditures", r"^Consolidated Statements of Income$")
    dv, dvt = row(p, r"December 31", r"^Dividends Paid Per Common Share", n=2)
    assert dv[0] == DIVQ[y]
    gr = []
    for name in SEG:
        v, _ = row(p, re.escape(name) + r"(\(\d\))?", r"The Company operates in two product segments: Oral, Personal and Home Care; and Pet Nutrition. The operations",
                   after=r"^Oral, Personal and Home Care$", n=3)
        gr.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(x[1] for x in gr) - got["total"][y] / 1000) < 0.0011, (y, gr)
    fa = P[f"Q4 {y}"]["fy_actual"]
    low = text(p)[0].lower()
    assert "cyclical" not in low and "commodity business" not in low and not re.search(r"\bcloud\b", low), y
    who, risk, comp, rawm = quote(p, WHO), quote(p, RISK[y]), quote(p, COMP[y]), quote(p, RAWM[y])
    notes = [f"FY{k % 100:02d} {COMPANY[k][2]}" for k in yrs if k in COMPANY]
    shs = {k: SHSID[k] for k in yrs}
    lab = f"FY{y % 100:02d}"
    VINT.append({
        "published": PUB[y], "sources": [sid] + sorted({x for x in list(srcs.values()) + list(shs.values()) if x != sid}, key=lambda s: int(s[2:])),
        "company": "Colgate-Palmolive Company", "exchange": "NYSE", "business_line": FY08["business_line"],
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
        "eps_normalized": {str(k): eps[k] for k in yrs}, "eps_published": {str(k): SRCPUB[srcs[k]] for k in yrs},
        "eps_sources": {str(k): srcs[k] for k in yrs},
        "normalization": "diluted EPS as reported, at the company's figure excluding one-off items where a release prints one: " + "; ".join(notes),
        "revenue_usd_b": {str(k): FY08["revenue_usd_b"].get(str(k), round(got["total"][k] / 1000, 4)) for k in yrs},
        "diluted_shares_m": {str(k): SH[k] for k in yrs}, "shares_published": {str(k): SRCPUB[shs[k]] for k in yrs},
        "fy_label": lab, "prev_fy_op_margin": fa["op_margin"],
        "prev_fy_op_margin_note": f"{lab} operating profit excluding the items above on net sales ({SID[f'Q4 {y}']})",
        "prev_fy_pretax_margin": mg(pt[0], got["total"][y]), "prev_fy_pretax_margin_note": f"{lab} income before income taxes on net sales, as reported",
        "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{lab} provision for income taxes on income before income taxes",
        "prev_fy_sales_growth": pct1(got["total"][y - 1], got["total"][y]), "prev_fy_organic_growth": fa["organic_growth"],
        "dividend_annual": round(DIVQ[y] * 4, 2), "dividend_note": f"${DIVQ[y]:.2f} a quarter, the rate paid in the fourth quarter of {y} ({sid})",
        "dividend_row": dvt, "groups": gr, "groups_basis": f"{y} net sales by operating segment, as reported",
        "why": f"the FY{y} 10-K: Colgate '{who.rstrip('.')}'; '{comp.rstrip('.')}'; its risk factors: '{risk.rstrip('.')}' and '{rawm.rstrip('.')}'; "
               f"the 10-K does not contain the word cyclical",
        "cloud_note": f"the FY{y} 10-K does not contain the word cloud",
        "ocf_b": round(oc[0] / 1000, 4), "capex_b": round(-cp[0] / 1000, 4), "fcf_b": round((oc[0] + cp[0]) / 1000, 4), "fcf_label": lab,
        "cash_return_text": quote(p, BUY[y])[:-1], "pe_window_start": None})
    assert VINT[-1]["prev_fy_pretax_margin"] == fa["pretax_margin"] and VINT[-1]["tax_rate"] == fa["tax_rate"], y

# the segments regrouped in 2013: the 8-Ks of the Q1 and Q3 2013 releases recast 2012 (the MSFT recast rule: a vintage of its own from its
# day; only the segment lines move). 'annual_published' keeps the 10-K's date for the dividends announced after it
q8 = {q: path(a, "8-K__*.rows.txt") for q, a in (("Q1 2013", "0001157523-13-002005"), ("Q3 2013", "0001157523-13-004897"))}
quote(q8["Q1 2013"], "This reclassification has no impact on the Company’s historical consolidated results.")
quote(q8["Q3 2013"], "This change has no impact on the Company’s historical consolidated financial position, results of operations or cash flows.")
SEG2 = {"Q1 2013": (SEG, "2012 net sales by operating segment, reclassified from the first quarter of 2013 (Puerto Rico and the Caribbean in Latin America)"),
        "Q3 2013": (SEG[:3] + ["Asia", "Africa/Eurasia", "Pet Nutrition"],
                    "2012 net sales by operating segment, recast from the third quarter of 2013 (Asia and Africa/Eurasia reported separately)")}
for q, (names, basis) in SEG2.items():
    gr = []
    for name in names:
        v, _ = row(R992[q], re.escape(name) + r"(\(\d\))?", r"^Years [Ee]nded December 31,", after=r"^Net sales$", n=5)
        gr.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(x[1] for x in gr) - 17.085) < 0.0011, gr
    v_ = copy.deepcopy(VINT[3])
    v_.update(published=PUB[q], annual_published=PUB[2012], sources=[SID[q]] + v_["sources"], groups=gr, groups_basis=basis)
    VINT.append(v_)

# ── dividends: the rate from the first filing that states it ──
T11 = "Dividends declared per common share | 0.58 | 0.53 | 1.69 | 1.50"
DIVS = [
    {"published": PUB[2009], "source": SID[2009], "quarterly": 0.53, "note": "the FY2009 10-K",
     "quote": quote(F[2009], "On February 4, 2010, the Company’s Board of Directors increased the quarterly common stock cash dividend to $0.53 per share, "
                             "effective as of the second quarter 2010.")[:-1]},
    {"published": PUB["Q1 2011 10-Q"], "source": SID["Q1 2011 10-Q"], "quarterly": 0.5675, "note": "the Q1 2011 10-Q",
     "quote": quote(F["Q1 2011 10-Q"], "In the first quarter of 2011, the Company increased the annualized common stock dividend by 12% to $2.27 per share")},
    {"published": PUB["Q3 2011 10-Q"], "source": SID["Q3 2011 10-Q"], "quarterly": 0.58, "note": "the Q3 2011 10-Q, the quarter's dividend declared",
     "quote": quote(F["Q3 2011 10-Q"], T11)},
    {"published": PUB["Q1 2012 10-Q"], "source": SID["Q1 2012 10-Q"], "quarterly": 0.62, "note": "the Q1 2012 10-Q",
     "quote": quote(F["Q1 2012 10-Q"], "In the first quarter of 2012, the Company increased the annualized common stock dividend by 7% to $2.48 per share")},
    {"published": PUB["2013-03-07"], "source": SID["2013-03-07"], "quarterly": 0.68, "note": "the 8-K of 2013-03-07",
     "quote": quote(F["2013-03-07"], "The higher quarterly dividend of $0.68 per share on a pre-split basis, up from $0.62, is to be paid May 15, 2013")}]
quote(F["2013-03-07"], "On an annualized basis, the new rate is $2.72 per share (or $1.36 after giving effect to the split).")

# ── the two-for-one split of 2013: trading on the new basis from 2013-05-16, the day after the distribution ──
SPLIT = {"published": PUB["2013-03-07"], "effective": "2013-05-16", "ratio": 2, "source": SID["2013-03-07"],
         "quote": quote(F["2013-03-07"], "The record date for the two-for-one split is the close of business on April 23, 2013, with share distribution scheduled for "
                                         "May 15, 2013.")}

# ── guides: words, a gross margin range (a component), and from Q1 2013 a growth range for the year's EPS, converted on 2012's EPS ──
G = []


def guide(fy, q, eps=None, gm=None, growth=None, base=None):
    g = {"fy": fy, "published": PUB[q], "source": SID[q], "doc": f"{q} release"}
    if eps:
        g["eps_words"] = quote(F[q], eps)
    if gm:
        g["gm_words"] = quote(F[q], gm)
    if growth:
        lo, hi = growth
        assert f"{lo}% to {hi}%" in eps, eps
        g.update(eps_growth=[lo, hi], growth_base=base, eps_guide=[round(base * (1 + x / 100), 4) for x in (lo, hi)])
    G.append(g)


guide(2010, "Q4 2009", "our strong top and bottom line momentum should continue which bodes well for another year of double-digit earnings per share growth in 2010",
      "We expect the excellent gross profit margin to continue")
guide(2010, "Q1 2010", "this momentum will continue, which bodes well for another year of double-digit earnings per share growth in 2010",
      "We expect the excellent gross profit margin to continue")
guide(2010, "Q2 2010", "based on current exchange rates, we remain optimistic that 2010 will be another year of double-digit earnings per share growth, excluding the "
      "previously announced first quarter 2010 one-time charge related to the transition to hyperinflationary accounting in Venezuela",
      "Gross profit margin is expected to be up nicely for the year")
guide(2010, "Q3 2010", "we remain optimistic that 2010 will be another year of double-digit earnings per share growth",
      "We expect this progress to continue, which bodes well for gross profit margin to be up nicely for the year.")
guide(2011, "Q3 2010", "we anticipate mid-single digit earnings per share growth for the year")
guide(2011, "Q4 2010", "we anticipate mid-single digit earnings per share growth for the year",
      "We expect our sharp focus on cost-saving initiatives to deliver another year of gross margin expansion")
guide(2011, "Q1 2011", "achieve our profit target of mid-single digit earnings per share growth for the year",
      "we expect gross profit margin to remain at around the first quarter level throughout the rest of 2011")
guide(2011, "Q2 2011", "achieve our profit target of mid-single digit earnings per share growth for the year",
      "we continue to expect gross profit margin for the year to decline between 80 and 100 basis points versus 2010")
guide(2011, "Q3 2011", "achieve our profit target of mid-single digit earnings per share growth for the year",
      "we currently expect gross profit margin for the year to decline between 150 and 170 basis points versus 2010")
guide(2012, "Q3 2011", "our goal is to return to double-digit earnings per share growth in 2012")
guide(2012, "Q4 2011", "grow diluted earnings per share for the year at a double-digit rate, on a currency neutral basis. If average exchange rates for full year 2012 "
      "were to equal current spot rates, currency translation would decrease full year diluted earnings per share growth by approximately 4%",
      "achieve gross margin expansion in 2012")
guide(2012, "Q1 2012", "we continue to expect diluted earnings per share for the year to grow at a double-digit rate, on a currency neutral basis and, as such, we "
      "remain comfortable with external profit growth expectations for the year", "achieve gross margin expansion in 2012")
W67 = ("we continue to expect diluted earnings per share for {} to grow at a double-digit rate, on a currency neutral basis. If average exchange rates in the "
       "balance of the year were to remain at current spot rates, currency translation would decrease full year diluted earnings per share growth by "
       "approximately 6-7%")
guide(2012, "Q2 2012", W67.format("the year"), "achieve gross margin expansion in 2012")
guide(2012, "Q3 2012", W67.format("2012"), "achieve gross margin expansion in 2012 within our targeted range of 75 to 125 basis points")
guide(2013, "Q3 2012", "we are planning for a return to our long-term target of double-digit earnings per share growth on a dollar basis and another year of gross "
      "margin expansion, excluding charges related to the 2012 Restructuring Program")
guide(2013, "Q4 2012", "diluted earnings per share will grow at a double-digit rate, on a dollar basis, excluding charges related to the 2012 Restructuring Program and "
      "absent any major currency devaluations or significant macroeconomic events", "we anticipate another year of gross margin expansion in 2013")
guide(2013, "Q1 2013", "we continue to expect diluted earnings per share to grow 5.5% to 6.5% for the year, on a dollar basis",
      "we anticipate another year of strong organic sales growth and gross margin expansion in 2013", (5.5, 6.5), 5.36)
guide(2013, "Q2 2013", "we now expect diluted earnings per share to grow 4.5% to 5.5% for the year, on a dollar basis, assuming average exchange rates in the balance of "
      "the year are equal to current spot rates", "we continue to anticipate another year of strong organic sales growth and gross margin expansion in 2013",
      (4.5, 5.5), 2.68)                          # the release is on the new share basis: 2012's $5.36 halved
guide(2013, "Q3 2013", "we continue to expect diluted earnings per share to grow 4.5% to 5.5% for the year, on a dollar basis, assuming average exchange rates in the "
      "balance of the year are equal to current spot rates", "we continue to anticipate another year of strong organic sales growth and gross margin expansion",
      (4.5, 5.5), 2.68)
guide(2014, "Q3 2013", "we are planning for a year of gross margin expansion and double-digit earnings per share growth, on a dollar basis based on current spot rates, "
      "excluding charges related to the 2012 Restructuring Program")
for q in ("Q1 2013", "Q2 2013", "Q3 2013"):       # the growth is measured without both years' listed items
    quote(F[q], "commented on the results and outlook excluding the 2013 and 2012 items noted above")
assert EPS[2012][0] == 5.36 and round(5.36 / 2, 4) == 2.68

# ── the price series on the share basis before the 2013 split against the 10-Ks' quarterly highs and lows (closing prices) and year-end closes ──
q_ = chart["indicators"]["quote"][0]
days_ = [(dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(), i) for i, t in enumerate(chart["timestamp"]) if q_["close"][i] is not None]
fx_ = retro_tool.split_factor(chart, "2013-05-15")
assert fx_ == 2 and retro_tool.split_factor(chart, CUT) == 1
worst_px = 0.0
for w in (2009, 2010, 2011, 2012):
    for qn, lab in ((1, "March 31"), (2, "June 30"), (3, "September 30"), (4, "December 31")):
        v, _ = row(F[w], lab, r"^Market Price of Common Stock", n=4)
        for y, hi, lo in ((w, v[0], v[1]), (w - 1, v[2], v[3])):
            c_ = [q_["close"][i] * fx_ for d_, i in days_ if d_[:4] == str(y) and (int(d_[5:7]) + 2) // 3 == qn]
            worst_px = max(worst_px, abs(max(c_) / hi - 1), abs(min(c_) / lo - 1))
            assert abs(max(c_) / hi - 1) < 0.001 and abs(min(c_) / lo - 1) < 0.001, (y, qn, max(c_), hi, min(c_), lo)
for y, c_ in zip(range(2012, 2002, -1), [num(x) for x in cells(next(x for x in text(F[2012])[2] if x.startswith("Closing price |")))[1:]]):
    i = max((d_, i) for d_, i in days_ if d_[:4] == str(y))[1]
    assert abs(q_["close"][i] * fx_ / c_ - 1) < 0.002, (y, q_["close"][i] * fx_, c_)

# ── assemble, asserting every earlier fact is unchanged ──
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["splits"].append(SPLIT)
f["_doc"] = old["_doc"].replace("for the 2008-2009 retrospective, generated by retro/generators/cl/gen_cl.py",
                                "for the 2008-2013 retrospective, generated by retro/generators/cl/gen_cl.py (2008-2009) and gen_cl_2010.py (2010-2013)")
assert f["_doc"] != old["_doc"]
for k, x in old.items():
    if isinstance(x, list):
        assert f[k][:len(x)] == x, k
    elif isinstance(x, dict):
        assert all(f[k][i] == x[i] for i in x), k
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "CL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_cl_2010.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends, +1 split; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}; worst quarterly high/low gap {worst_px * 100:.2f}%")
for x in PRINTS:
    print(f"  {x['quarter']} {x['published']} org {x['organic_pct']:+.1f} vol {x['volume_pct']:+.1f} sales {x['sales_pct']:+.1f} eps {x['eps_q']:.2f}/"
          f"{x['eps_q_prior']:.2f} om {x['op_margin']:.2f} ({x['op_margin_bp']:+.0f}bp) gm {x['gross_margin']:.2f} ({x['gross_margin_bp']:+.0f}bp) sh "
          f"{x['diluted_shares_m']}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} eps {list(v['eps_normalized'].values())} om {v['prev_fy_op_margin']} org {v['prev_fy_organic_growth']} "
          f"groups {v['groups']}")
