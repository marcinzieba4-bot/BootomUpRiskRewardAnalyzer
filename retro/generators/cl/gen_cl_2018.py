#!/usr/bin/env python3
"""Extend retro/facts/CL.json with 2018-2021 (filings accepted 2018-01-26 to 2021-10-29), asserting that every earlier fact is unchanged.
Same discipline as gen_cl_2014.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own filing.
Only filings accepted on or before 2021-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 21665 <dir>
    python3 retro/tools/edgar.py fetch 21665 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/cl/gen_cl_2018.py --filings <dir> --facts-in <the 2008-2017 sheet> [--out retro/facts/CL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cl_2018.json

--facts-in is the 2008-2017 sheet gen_cl_2014.py writes (default: retro/facts/CL.json, which must then hold 2008-2017 only). What the
batch reads and decides is in retro/README.md, "CL 2018-2021".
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
START, CUT = "2018-01-01", "2021-12-31"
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
assert max(p["published"] for p in old["prints"]) == "2017-10-27" and len(old["history_vintages"]) == 14, "--facts-in must be the 2008-2017 sheet"
FY16 = old["history_vintages"][-1]
SPLIT = old["splits"][-1]["effective"]                   # per-share facts published before it are on twice today's basis (on_basis restates them)
assert SPLIT == "2013-05-16"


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


NUMCELL = re.compile(r"^\$?\(?[+-]?[\d,]+(\.\d+)? ?%?\)? ?%?$|^[—–-] ?%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
        i0 = i if a == anchor else i0
    stop = r"Table \d+$" if anchor and anchor.startswith("^Table ") else None
    seen = 0
    for k in range(i, len(lines)):
        if stop and lines[k] != lines[i0] and re.match(stop, lines[k]):        # never past the anchored table
            break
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


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources, in the order they were filed ──
SID, PUB, F = {}, {}, {}


def add(key, acc, pat, title, supports):
    sid = f"CL{77 + len(SID)}"
    assert sid not in old["sources"] and f"CL{76 + len(SID)}" in {**old["sources"], **SOURCES}
    src(sid, acc, title, supports)
    SID[key], PUB[key], F[key] = sid, SOURCES[sid]["published"], path(acc, pat)


def release(q, acc, extra="", pat="EX-99__*.rows.txt"):
    add(q, acc, pat, f"Colgate-Palmolive {q} earnings release (8-K Item 2.02, exhibit 99)",
        f"the {q} print: the income statement, the figures excluding the items the company lists, the components of the sales change, the "
        f"outlook{extra}")


def annual(y, acc):
    add(y, acc, "10-K__*.rows.txt", f"Colgate-Palmolive Company FY{y} 10-K", f"history vintage FY{y} ({y - 9}-{y})")


def quarterly(q, acc):
    add(q + " 10-Q", acc, "10-Q__*.rows.txt", f"Colgate-Palmolive {q} 10-Q", "the common stock dividend rate")


release("Q4 2017", "0001157523-18-000124")
annual(2017, "0000021665-18-000003")
release("Q1 2018", "0001157523-18-000849")
quarterly("Q1 2018", "0000021665-18-000008")
release("Q2 2018", "0001157523-18-001570")
release("Q3 2018", "0001157523-18-002167")
release("Q4 2018", "0001157523-19-000146")
annual(2018, "0000021665-19-000003")
release("Q1 2019", "0001157523-19-000908")
quarterly("Q1 2019", "0000021665-19-000007")
release("Q2 2019", "0001157523-19-001594")
release("Q3 2019", "0001157523-19-002168")
release("Q4 2019", "0001157523-20-000130")
annual(2019, "0000021665-20-000004")
release("Q1 2020", "0001157523-20-000631")
quarterly("Q1 2020", "0000021665-20-000007")
release("Q2 2020", "0001157523-20-001092")
release("Q3 2020", "0001157523-20-001396")
release("Q4 2020", "0001157523-21-000105")
annual(2020, "0000021665-21-000007")
release("Q1 2021", "0001157523-21-000553")
quarterly("Q1 2021", "0000021665-21-000010")
release("Q2 2021", "0001157523-21-000956")
release("Q3 2021", "0001157523-21-001285")
assert [PUB[k] for k in PUB] == sorted(PUB.values())
QTRS = [k for k in SID if isinstance(k, str) and re.fullmatch(r"Q\d \d{4}", k)]
assert len(QTRS) == 16

# ── the income statement as reported (table 1: the quarter; table 2: the year), and the figures excluding the listed items ──
NI = r"Net income( \(loss\))? attributable to Colgate-Palmolive Company"


def reported(q, table):
    """This year and last year as reported."""
    p, tab, out, rows_ = F[q], rf"^Table {table}$", {}, []
    for k, rx in (("rev", r"Net sales"), ("cogs", r"Cost of sales"), ("gp", r"Gross profit"), ("oi", r"Operating profit( \(loss\))?(\*|\(\d\))?"),
                  ("pt", r"Income( \(loss\))? before income taxes"), ("tx", r"Provision for income taxes"), ("ni", NI), ("eps", r"Diluted( ?\(\d\))?")):
        out[k], t = row(p, rx, tab, n=2)
        rows_.append(t)
    out["sh"], t = row(p, r"Diluted( ?\(\d\))?", tab, after=r"^Average common shares outstanding", n=2)
    rows_.append(t)
    gm, _ = row(p, r"Gross profit margin", tab)
    om, _ = row(p, r"Operating profit margin", tab)
    for j in (0, 1):
        assert abs(out["rev"][j] - out["cogs"][j] - out["gp"][j]) < 1.01, (q, j)
        assert abs(out["gp"][j] / out["rev"][j] * 100 - gm[j]) < 0.0751 and abs(out["oi"][j] / out["rev"][j] * 100 - om[j]) < 0.0751, (q, j)
        assert abs(out["ni"][j] / out["sh"][j] - out["eps"][j]) < 0.0125, (q, j)
    return out, rows_


# where each release prints the reconciliation of its listed items: q -> (table of the quarter, table of the year)
XT = {q: (6 if q[:2] == "Q1" else 8, 9 if q[:2] == "Q4" else None) for q in QTRS}

NOITEMS = []


def table(p, k):
    """The lines of Table k (its continuation included)."""
    lines = text(p)[2]
    i = next(n for n, x in enumerate(lines) if x == f"Table {k}")
    j = next((n for n in range(i, len(lines)) if re.match(r"Table \d+", lines[n]) and lines[n] != f"Table {k}"), len(lines))
    return lines[i:j]


def excluding(q, k, s):
    """(cost of sales, operating profit, diluted EPS) x (this year, last year), excluding the items the release lists. From the Q2 2020 release a
    measure or a year without any item has no reconciliation: its GAAP figure is the company's, and the release's own Base Business
    figures must say so."""
    p, tab, rows_, tl = F[q], rf"^Table {k}$", [], table(F[q], k)
    if any(x.startswith("Gross profit, non-GAAP") for x in tl):
        g, t = row(p, r"Gross profit, non-GAAP", tab, n=2)
        g0, _ = row(p, r"Gross profit, GAAP", tab, n=2)
        assert g0 == s["gp"][:2], (q, g0)
        rows_.append(t)
    else:
        assert q in ("Q2 2021", "Q3 2021") and not any(x.startswith("Gross profit") for x in tl), q
        g = s["gp"][:2]
        w = {"Q2 2021": "GAAP Gross profit margin and Base Business Gross profit margin* decreased 80 basis points to 60.0%",
             "Q3 2021": "GAAP Gross profit margin and Base Business Gross profit margin* decreased 180 basis points to 59.4%"}[q]
        quote(p, w)
        assert abs(g[0] / s["rev"][0] * 100 - float(w.split()[-1][:-1])) < 0.0501, q
        NOITEMS.append((q, "gross profit"))
    o, t_ = row(p, r"Operating profit( \(loss\))?, non-GAAP", tab)
    o0, _ = row(p, r"Operating profit( \(loss\))? ?, GAAP", tab)
    assert o0[:2] == s["oi"][:2], (q, o0)
    rows_.append(t_)
    e = []
    for y in (0, 1):                               # each year's statement is found by its own pre-tax income as reported
        at = [n for n, x in enumerate(tl) if x.startswith("As Reported GAAP |") and num(cells(x)[1]) == s["pt"][y]]
        if not at:
            assert (q, y) in (("Q1 2021", 0), ("Q2 2021", 1)), (q, y)
            e.append(s["eps"][y])
            NOITEMS.append((q, f"EPS, year {-y}"))
            continue
        assert len(at) == 1, (q, y, at)
        v0 = [num(c) for c in cells(tl[at[0]])[1:]]
        ln = next(x for x in tl[at[0]:] if x.startswith("Non-GAAP |"))
        v = [num(c) for c in cells(ln)[1:]]
        assert len(v) == len(v0) and s["ni"][y] in v0 and v0[-1] == s["eps"][y], (q, v0)
        CHECK.setdefault(p, []).append(ln)
        e.append(v[-1])
        rows_.append(ln)
    if int(q[3:]) >= 2020 and k == XT[q][0]:       # the summary's own two figures
        v, _ = row(p, r"Base Business EPS \(diluted\)")
        assert v[:2] == e, (q, v, e)
    return {"cogs": [round(s["rev"][j] - g[j], 1) for j in (0, 1)], "oi": o[:2], "eps": e}, rows_


# the components of the sales change (the Total Company row); 'volume': excluding divested businesses. From the Q2 2020 release that column is gone:
# the volume as reported stands, and no release's notes name a divestment
COLS = ("reported", "organic", "volume_reported", "organic_volume", "volume", "price", "fx")
SIX = {q for q in QTRS if (int(q[3:]), q[1]) >= (2020, "2")}


def components(q, year=False):
    tab = rf"^Table {(5 if q[:2] == 'Q1' else 6) + (1 if year else 0)}$"
    v, t = row(F[q], r"Total Company( \(\d\))*(\(\d\))*", tab, n=6 if q in SIX else 7)
    tl = table(F[q], tab[7:-1])
    hd = next(i for i, x in enumerate(tl) if x.startswith("Region |"))
    h1, h2 = cells(tl[hd - 1]), cells(re.sub(r" ?\(\d\)", "", tl[hd]))
    if q in SIX:
        assert h1 == ["Change", "Organic", "As Reported", "Organic", "Trade", "Foreign"], (q, h1)
        assert h2 == ["Region", "As Reported", "Sales Change", "Volume", "Volume", "Incentives", "Exchange"], (q, h2)
        v = v[:4] + [v[2]] + v[4:]
        assert not re.search(r"divest|sale of", " ".join(tl[hd:]), re.I), q
    else:
        assert h1 == ["Change", "Organic", "As Reported", "Organic", "Ex-Divested", "Trade", "Foreign"], (q, h1)
        assert h2 == ["Region", "As Reported", "Sales Change", "Volume", "Volume", "Volume", "Incentives", "Exchange"], (q, h2)
        assert v[2] == v[4], (q, v)                 # nothing divested in the range
    c = dict(zip(COLS, v))
    assert abs(c["organic_volume"] + c["price"] - c["organic"]) < 0.01, (q, c)       # the company's organic figure is organic volume plus pricing
    assert abs(c["volume_reported"] + c["price"] + c["fx"] - c["reported"]) < 1.01, (q, c)
    return c, t


# what each release says of the quarter's sales, in its own words
S = "Organic sales (Net sales excluding the impact of foreign exchange, acquisitions and divestments) "
SKIN = "The previously disclosed professional skin care acquisitions contributed {} to unit volume growth. "
SKIN2 = "The previously disclosed professional skin care acquisitions contributed {} to Net sales and unit volume growth in the quarter. "
WORDS = {"Q4 2017": S + "increased 2.0%.", "Q1 2018": SKIN.format("0.5%") + S + "increased 1.5%.", "Q2 2018": SKIN2.format("1.0%") + S + "increased 0.5%.",
         "Q3 2018": SKIN2.format("1.5%") + S + "decreased 0.5%.", "Q4 2018": SKIN2.format("1.0%") + S + "increased 2.0%.",
         "Q1 2019": S + "increased 3.0%.", "Q2 2019": S + "increased 4.0%.", "Q3 2019": S + "increased 4.5%.",
         "Q4 2019": "The previously disclosed acquisition of the Laboratoires Filorga Cosmétiques (\"Filorga\") skin health business contributed 2.0% to Net "
                    "sales and unit volume growth in the quarter. " + S + "increased 5.0%.",
         "Q1 2020": "Net sales increased 5.5%, Organic sales* increased 7.5%", "Q2 2020": "Net sales increased 1.0%, Organic sales* increased 5.5%",
         "Q3 2020": "Net sales increased 5.5%, Organic sales* increased 7.5%", "Q4 2020": "Net sales increased 7.5%, Organic sales* increased 8.5%",
         "Q1 2021": "Net sales increased 6.0%, Organic sales* increased 5.0%", "Q2 2021": "Net sales increased 9.5%, Organic sales* increased 5.0%",
         "Q3 2021": "Net sales increased 6.5%, Organic sales* increased 4.5%"}
GP = "the Global Growth and Efficiency Program"
TR = "the charge related to U.S. tax reform"
FT = "the benefit from a foreign tax matter"
LT = "a charge for a litigation matter"
BR = "the benefit from a value-added tax matter in Brazil"
CH = "the benefit from Swiss income tax reform"
SU = "the benefit from subsidiary and operating structure initiatives"
AQ = "acquisition-related costs"
XD = "the loss on early extinguishment of debt"
NONE = "nothing (the release lists no item)"
ITEMQ = {  # what the figures excluding items leave out: (this year's quarter, the year-ago quarter)
    "Q4 2017": (f"{GP} and the provisional charge related to U.S. tax reform", f"{GP} and {LT}"),
    "Q1 2018": (GP, GP), "Q2 2018": (f"{GP} and {FT}", GP), "Q3 2018": (f"{GP} and {TR}", GP), "Q4 2018": (GP, f"{GP} and {TR}"),
    "Q1 2019": (GP, GP), "Q2 2019": (GP, f"{GP} and {FT}"), "Q3 2019": (f"{GP} and acquisition costs", f"{GP} and {TR}"),
    "Q4 2019": (f"{GP}, {AQ}, {BR} and {CH}", GP),
    "Q1 2020": (f"{SU} and {AQ}", GP), "Q2 2020": (NONE, GP), "Q3 2020": (f"the benefit resulting from {GP}", f"{GP} and {AQ}"),
    "Q4 2020": (XD, f"{GP}, {AQ}, {BR} and {CH}"), "Q1 2021": (NONE, f"{SU} and {AQ}"),
    "Q2 2021": (BR, NONE), "Q3 2021": (XD, f"the benefit resulting from {GP}")}
# the words each reconciliation must hold for the items named above, this year's and last year's
IWORD = {GP: "Global Growth and Efficiency Program", TR: "U.S. tax reform", "U.S. tax reform": "U.S. tax reform", FT: "Benefit from a foreign tax matter",
         LT: "Charge for a litigation matter", BR: "Value-added tax matter in Brazil", CH: "Swiss income tax reform",
         SU: "Subsidiary and operating structure initiatives", AQ: "Acquisition-related costs", "acquisition costs": "Acquisition costs",
         XD: "Loss on early extinguishment of debt"}


def items_match(q, k, y, words, s):
    """The items a note names are exactly the lines between the year's GAAP and non-GAAP rows."""
    tl = table(F[q], k)
    at = [n for n, x in enumerate(tl) if x.startswith("As Reported GAAP |") and num(cells(x)[1]) == s["pt"][y]]
    got = set()
    if at:
        n = at[0] + 1
        while not tl[n].startswith("Non-GAAP |"):
            got.add(re.sub(r" ?\(\d\)$", "", cells(tl[n])[0]))
            n += 1
    want = {v for w, v in IWORD.items() if w in words}
    assert got == want, (q, y, got, want)


PENS = ("the release restates the year-ago operating profit for the new pension accounting (ASU 2017-07, adopted on 2018-01-01), so the operating margin "
        "change is on one basis and the net income and EPS are untouched")
quote(F["Q1 2018"], "The reclassification had no effect on Net income attributable to Colgate-Palmolive Company, Earnings per common share or Cash flow.")
NOEX = "the release prints no volume excluding divested businesses, and its notes name no divestment, so the volume as reported stands"
mg = lambda a_, b_: round(a_ / b_ * 100, 2)
PRINTS = []
for q in QTRS:
    p, sid = F[q], SID[q]
    qn, fy = int(q[1]), int(q[3:])
    s_, rows_ = reported(q, 1)
    ex, rx_ = excluding(q, XT[q][0], s_)
    c, ct = components(q)
    words = quote(p, WORDS[q])
    assert re.search(rf"{'in' if c['organic'] > 0 else 'de'}creased {abs(c['organic'])}%\.?$", words), (q, words, c)
    raw = {"rev_m": s_["rev"][0], "rev_prior_m": s_["rev"][1], "ex_rev_m": s_["rev"][0], "ex_rev_prior_m": s_["rev"][1],
           "ex_cogs_m": ex["cogs"][0], "ex_cogs_prior_m": ex["cogs"][1], "ex_oi_m": ex["oi"][0], "ex_oi_prior_m": ex["oi"][1],
           "eps_q": ex["eps"][0], "eps_q_prior": ex["eps"][1], "eps_gaap": s_["eps"][0], "eps_gaap_prior": s_["eps"][1],
           "dil_sh_m": s_["sh"][0], "volume_pct": c["volume"], "price_pct": c["price"], "fx_pct": c["fx"],
           "ex_divest_pct": None, "organic_stated": c["organic"], "organic_volume_pct": c["organic_volume"], "volume_reported_pct": c["volume_reported"]}
    assert c["organic_volume"] <= c["volume"], q
    assert abs(pct1(raw["rev_prior_m"], raw["rev_m"]) - c["reported"]) < 0.51, (q, c)
    g, g0 = mg(raw["ex_rev_m"] - raw["ex_cogs_m"], raw["ex_rev_m"]), mg(raw["ex_rev_prior_m"] - raw["ex_cogs_prior_m"], raw["ex_rev_prior_m"])
    m, m0 = mg(raw["ex_oi_m"], raw["ex_rev_m"]), mg(raw["ex_oi_prior_m"], raw["ex_rev_prior_m"])
    a_, b_ = ITEMQ[q]
    items_match(q, XT[q][0], 0, a_, s_)
    items_match(q, XT[q][0], 1, b_, s_)
    usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    rep_ = f"diluted EPS {usd(raw['eps_gaap'])} as reported ({usd(raw['eps_gaap_prior'])} a year ago)"
    note = (f"organic sales growth is the release's own organic figure; {rep_}; the figures without items leave out {a_}; the year-ago quarter's leave out "
            f"{b_}" + (f"; {PENS}" if fy == 2018 else "") + (f"; {NOEX}" if q in SIX else "") + f"; the release: '{words}'")
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB[q], "release_time": SOURCES[sid]["filed"], "release": PUB[q], "raw": raw,
          "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct1(raw["rev_prior_m"], raw["rev_m"]), "organic_pct": c["organic"],
          "volume_pct": c["volume"], "price_pct": c["price"], "fx_pct": c["fx"], "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
          "gross_margin": g, "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"],
          "eps_pct": pct1(raw["eps_q_prior"], raw["eps_q"]), "diluted_shares_m": raw["dil_sh_m"], "rows": rows_ + rx_ + [ct],
          "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print", "note": note, "organic_volume_pct": c["organic_volume"]}
    assert "before the open" in pr["release_time"], q
    PRINTS.append(pr)
P = {p_["quarter"]: p_ for p_ in PRINTS}
for q in QTRS:                                   # each year-ago figure is the one its own release printed (before the split: half of it to the cent)
    y0 = f"{q[:3]}{int(q[3:]) - 1}"
    prior = P.get(y0) or next(x for x in old["prints"] if x["quarter"] == y0)
    assert abs(prior["eps_q"] - P[q]["eps_q_prior"]) < 0.0101, (q, prior["eps_q"], P[q]["eps_q_prior"])
    for key in ("op_margin", "gross_margin"):
        d = P[q][key] - P[q][key + "_bp"] / 100 - prior[key]
        if key == "op_margin" and q[3:] == "2018":      # the year-ago operating profit without the non-service pension costs (ASU 2017-07)
            assert 0.4 < d < 0.8, (q, "the pension reclassification", d)
        else:
            assert abs(d) < 0.031, (q, "year-ago", key, prior[key], d)

# ── a Q4 print's full-year actuals ──
YI = {2017: f"{GP} and the provisional charge related to U.S. tax reform", 2018: f"{GP}, {FT} and {TR}", 2019: f"{GP}, {AQ}, {BR} and {CH}",
      2020: f"the benefit resulting from {GP}, {SU}, {AQ} and {XD}"}
EPS = {}
for y in YI:
    q = f"Q4 {y}"
    sid = SID[q]
    s_, rows_ = reported(q, 2)
    ex, rx_ = excluding(q, XT[q][1], s_)
    c, ct = components(q, year=True)
    items_match(q, XT[q][1], 0, YI[y], s_)
    e, gaap, lab = ex["eps"][0], s_["eps"][0], f"FY{y % 100:02d}"
    EPS[y] = (e, sid, f"the {q} release's ${e:.2f} excluding {YI[y]} (GAAP ${gaap:.2f})")
    assert ex["eps"][1] == (EPS[y - 1][0] if y > 2017 else FY16["eps_normalized"]["2016"]), y           # each Q4 release prints the year before as its own release did
    assert 0.5 < gaap / e < 2, y                 # the AAPL FY2002 test and its mirror
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": lab, "eps_normalized": e, "revenue_usd_b": round(s_["rev"][0] / 1000, 4), "diluted_shares_m": s_["sh"][0],
        "op_margin": mg(ex["oi"][0], s_["rev"][0]), "pretax_margin": mg(s_["pt"][0], s_["rev"][0]),
        "pretax_margin_note": f"{lab} income before income taxes on net sales, as reported ({sid})",
        "tax_rate": round(s_["tx"][0] / s_["pt"][0], 4), "tax_note": f"{lab} provision for income taxes on income before income taxes",
        "sales_growth": pct1(s_["rev"][1], s_["rev"][0]), "organic_growth": c["organic"], "normalization_note": f"{lab} {EPS[y][2]}",
        "rows": rows_ + rx_ + [ct]}
assert [EPS[y][0] for y in EPS] == [2.87, 2.97, 2.83, 3.06], EPS

# ── the history vintages ──
WHO = {y: "is a leading consumer products company whose products are marketed in over 200 countries and territories throughout the world." for y in (2017, 2018, 2019)}
WHO[2020] = "is a caring, innovative growth company reimagining a healthier future for all people, their pets and our planet."
RISK = {y: "We face vigorous competition worldwide, including from strong local competitors and from other large, multinational companies, some of which "
           "may have greater resources than we do." for y in (2017, 2018, 2019)}
RISK[2020] = RISK[2019].replace("may have greater", "have greater")
HC = "products are sold in a highly competitive global marketplace which has experienced increased "
COMP = {2017: f"The Company’s {HC}trade concentration and the growing presence of e-commerce retailers, large-format retailers and discounters.",
        2018: f"The Company’s {HC}trade concentration, the rapid growth of e-commerce, the integration of traditional and digital operations at key retailers and "
              "the growing presence of large-format retailers and discounters."}
COMP[2019] = COMP[2018].replace("e-commerce", "eCommerce")
COMP[2020] = COMP[2019].replace("The Company’s", "Our").replace("increased trade", "increased retail trade")
RAWM = {y: "Raw and packaging material commodities such as resins, pulp, essential oils, tropical oils, tallow, poultry, corn and soybeans are subject to "
           "market price variations." for y in (2017, 2018)}
RAWM[2019] = ("Raw and packaging material commodities, such as resins, essential oils, pulp, tropical oils, tallow, poultry, corn and soybeans, are subject to market "
              "price variations.")
RAWM[2020] = ("Raw and packaging material commodities, such as essential oils, resins, pulp, tropical oils, tallow, corn, poultry and soybeans, are subject to market "
              "price variations.")
BUY = {2017: "On February 19, 2015, the Company’s Board of Directors (the “Board”) authorized the repurchase of shares of the Company’s common stock having an "
             "aggregate purchase price of up to $5 billion under a share repurchase program (the “2015 Program”), which replaced a previously authorized share "
             "repurchase program.",
       2018: "On June 18, 2018, the Company’s Board of Directors (the “Board”) authorized the repurchase of shares of the Company’s common stock having an aggregate "
             "purchase price of up to $5 billion under a new share repurchase program (the “2018 Program”), which replaced the previous program approved by the "
             "Board in 2015 (the “2015 Program”).",
       2019: "On June 18, 2018, the Board authorized the repurchase of shares of the Company’s common stock having an aggregate purchase price of up to $5 billion "
             "under a new share repurchase program (the “2018 Program”), which replaced a previously authorized share repurchase program (the \"2015 Program\").",
       2020: "On June 18, 2018, the Board authorized the repurchase of shares of the Company’s common stock having an aggregate purchase price of up to $5 billion "
             "under a new share repurchase program (the “2018 Program”), which replaced a previously authorized share repurchase program."}
ECOM = {2017: "The emergence of new sales channels for our products may affect, and the growing presence of e-commerce retailers have affected and may continue to "
              "affect, consumer preferences and market dynamics and could also adversely impact our business, results of operations, cash flows and financial condition.",
        2018: "The rapid growth in e-commerce and emergence of alternative retail channels may create pricing pressures and/or adversely affect our relationships with "
              "our key retailers.",
        2019: "The rapid growth in eCommerce and the emergence of alternative retail channels have created and may continue to create pricing pressures and/or adversely "
              "affect our relationships with our key retailers."}
ECOM[2020] = ECOM[2019]
CLIM = {2018: "Climate change may have an adverse impact on our business and results of operations.",
        2020: "Climate change and other sustainability matters may have an adverse impact on our business and results of operations."}
CLIM[2019] = CLIM[2018]
CLIM2 = {y: "The predicted effects of climate change may also exacerbate challenges regarding the availability and quality of water" + x for y, x in
         ((2018, "."), (2019, "."), (2020, " and other ingredients."))}
CLOUD = "including cloud-based service providers"
DIVQ = {2017: 0.40, 2018: 0.42, 2019: 0.43, 2020: 0.44}
DIVW = {2018: "In the first quarter of 2018, the Company’s Board increased the quarterly common stock cash dividend to $0.42 per share from $0.40 per share, "
              "effective in the second quarter of 2018.",
        2019: "In the first quarter of 2019, the Company increased the quarterly common stock dividend to $0.43 per share from $0.42 per share, effective in the "
              "second quarter of 2019.",
        2020: "In the first quarter of 2020, the Company increased the quarterly common stock dividend to $0.44 per share from $0.43 per share, effective in the "
              "second quarter of 2020."}
SEGN = ["North America", "Latin America", "Europe", "Asia Pacific", "Africa/Eurasia", "Pet Nutrition"]
# 2007-2016: the notes of the FY2016 vintage, year by year
OLDNOTE = dict((x[:4], x[5:]) for x in re.split(r"; (?=FY\d\d )", FY16["normalization"].split("prints one: ")[1]))
assert sorted(OLDNOTE) == [f"FY{k:02d}" for k in range(7, 17)]
COMPANY = {2000 + int(k[2:]): (FY16["eps_normalized"]["20" + k[2:]], FY16["eps_sources"]["20" + k[2:]], n) for k, n in OLDNOTE.items()}
COMPANY.update(EPS)
SRCPUB = {k: s["published"] for k, s in {**old["sources"], **SOURCES}.items()}
presplit = lambda sid: 2 if SRCPUB[sid] < SPLIT else 1
SH, SHSID = {int(k): x for k, x in FY16["diluted_shares_m"].items()}, {}
for k, d_ in FY16["shares_published"].items():     # the 10-K each earlier share count came from, by its date
    SHSID[int(k)] = next(s for s, x in old["sources"].items() if x["published"] == d_ and "10-K" in x["title"])
REV = dict(FY16["revenue_usd_b"])
VINT = []
for y in YI:
    p, sid = F[y], SID[y]
    yrs = range(y - 9, y + 1)
    lines = text(p)[2]
    i0 = [k for k, ln in enumerate(lines) if ln.startswith("Historical Financial Summary")]
    hdr = " | ".join(str(k) for k in range(y, y - 10, -1))
    i0 = next(k for k in i0 if hdr in lines[k:k + 5])
    got = {}
    for k, rx in (("total", r"Net sales(\(\d\))? \|"), ("eps", r"Earnings per common share, diluted \|")):
        ln = next(x for x in lines[i0:i0 + 12] if re.match(rx, x))
        CHECK.setdefault(p, []).append(ln)
        v = [num(x) for x in cells(ln)[1:] if x and not re.fullmatch(r"\(\d\d?\)", x)]
        assert len(v) == 10, (y, k, v)
        got[k] = {y - j: v[j] for j in range(10)}
    for k in yrs:                                  # no seam: sales and reported EPS agree with the earlier vintages and releases
        o_ = REV.setdefault(str(k), round(got["total"][k] / 1000, 4))
        assert abs(o_ * 1000 - got["total"][k]) < 0.51, (y, k)
        gaap = re.search(r"\(GAAP \$([\d.]+)\)", COMPANY[k][2])
        want = float(gaap.group(1)) if gaap else COMPANY[k][0]
        assert abs(got["eps"][k] - want / presplit(COMPANY[k][1])) < 0.0051, (y, k, got["eps"][k], want)
    v, _ = row(p, r"Diluted EPS", n=9)
    for j in range(3):
        assert abs(v[3 * j] / v[3 * j + 1] - v[3 * j + 2]) < 0.0061 and v[3 * j + 2] == got["eps"][y - j], (y, j)
        if y - j in SH:
            assert abs(SH[y - j] * presplit(SHSID[y - j]) - v[3 * j + 1]) < 0.21, (y, j, SH[y - j], v[3 * j + 1])
        SH[y - j], SHSID[y - j] = v[3 * j + 1], sid
    srcs = {k: COMPANY[k][1] for k in yrs}
    three = lambda rx, a_: row(p, rx, a_, n=3)[0]
    IS = r"^Consolidated Statements of Income$"
    pt, tx = three(r"Income before income taxes", IS), three(r"Provision for income taxes", IS)
    oc, cp = three(r"Net cash provided by operations", IS), three(r"Capital expenditures", IS)
    if y == 2017:
        dv, dvt = row(p, r"December 31", r"^Dividends Paid Per Common Share", n=2)
        assert dv[0] == DIVQ[y]
        dvn = f"${DIVQ[y]:.2f} a quarter, the rate paid in the fourth quarter of {y} ({sid})"
    else:                                          # the table of quarterly payments is gone from the FY2018 10-K on
        dvt = quote(p, DIVW[y])
        assert f"to ${DIVQ[y]:.2f} per share" in dvt and f"second quarter of {y}." in dvt, y
        dvn = f"${DIVQ[y]:.2f} a quarter, the rate since the second quarter of {y} ({sid})"
    gr = []
    for name in SEGN:
        v, _ = row(p, re.escape(name) + r"(\(\d\))?", r"^The Company operates in two product segments: Oral, Personal and Home Care; and Pet Nutrition\.$",
                   after=r"^Oral, Personal and Home Care$", n=3)
        gr.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(x[1] for x in gr) - got["total"][y] / 1000) < 0.0011, (y, gr)
    fa = P[f"Q4 {y}"]["fy_actual"]
    assert fa["diluted_shares_m"] == SH[y], (y, fa["diluted_shares_m"], SH[y])
    low = text(p)[0].lower()
    assert "cyclical" not in low and "commodity business" not in low, y
    assert not re.search(r"stream(ing|ed)\b.{0,40}(video|service|media|content)|television|\bnetflix\b", low), y
    assert not re.search(r"electric vehicle|battery-electric|crypto|blockchain|bitcoin|digital currenc|\bevs?\b", low), y
    n_cloud = len(re.findall(r"\bcloud\b", low))
    who, risk, comp, rawm, ecom = quote(p, WHO[y]), quote(p, RISK[y]), quote(p, COMP[y]), quote(p, RAWM[y]), quote(p, ECOM[y])
    if y == 2017:
        assert not n_cloud and "climate change" not in low.replace("environment and climate change canada", ""), y
        cloud = f"the FY{y} 10-K does not contain the word cloud"
        energy = f"Colgate owns no oil, gas or coal reserves and refines nothing, and the FY{y} 10-K names no effect of climate change on it"
    else:
        quote(p, CLOUD)
        assert n_cloud == {2018: 3, 2019: 3, 2020: 1}[y] and len(re.findall(r"cloud-based service providers|cloud computing arrangement", low)) == n_cloud, (y, n_cloud)
        cloud = (f"the FY{y} 10-K uses the word cloud only for providers of its information systems" + (" and an accounting standard" if y < 2020 else "")
                 + f" ('{CLOUD}')")
        energy = (f"Colgate owns no oil, gas or coal reserves and refines nothing; the FY{y} 10-K's risk factor '{quote(p, CLIM[y]).rstrip('.')}' speaks of weather, "
                  f"rules and reputation ('{quote(p, CLIM2[y]).rstrip('.')}'), not of demand for its products")
    notes = [f"FY{k % 100:02d} {COMPANY[k][2]}" for k in yrs]
    shs = {k: SHSID[k] for k in yrs}
    lab = f"FY{y % 100:02d}"
    VINT.append({
        "published": PUB[y], "sources": [sid] + sorted({x for x in list(srcs.values()) + list(shs.values()) if x != sid}, key=lambda s: int(s[2:])),
        "company": "Colgate-Palmolive Company", "exchange": "NYSE", "business_line": FY16["business_line"],
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
        "eps_normalized": {str(k): COMPANY[k][0] for k in yrs}, "eps_published": {str(k): SRCPUB[srcs[k]] for k in yrs},
        "eps_sources": {str(k): srcs[k] for k in yrs},
        "normalization": "diluted EPS as reported, at the company's figure excluding one-off items where a release prints one: " + "; ".join(notes),
        "revenue_usd_b": {str(k): REV[str(k)] for k in yrs},
        "diluted_shares_m": {str(k): SH[k] for k in yrs}, "shares_published": {str(k): SRCPUB[shs[k]] for k in yrs},
        "fy_label": lab, "prev_fy_op_margin": fa["op_margin"],
        "prev_fy_op_margin_note": f"{lab} operating profit excluding the items above on net sales ({SID[f'Q4 {y}']})",
        "prev_fy_pretax_margin": mg(pt[0], got["total"][y]), "prev_fy_pretax_margin_note": f"{lab} income before income taxes on net sales, as reported",
        "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{lab} provision for income taxes on income before income taxes",
        "prev_fy_sales_growth": pct1(got["total"][y - 1], got["total"][y]), "prev_fy_organic_growth": fa["organic_growth"],
        "dividend_annual": round(DIVQ[y] * 4, 2), "dividend_note": dvn,
        "dividend_row": dvt, "groups": gr, "groups_basis": f"{y} net sales by operating segment, as reported",
        "why": f"the FY{y} 10-K: Colgate '{who.rstrip('.')}'; '{comp.rstrip('.')}'; its risk factors: '{risk.rstrip('.')}' and '{rawm.rstrip('.')}'; "
               f"the 10-K does not contain the word cyclical",
        "cloud_note": cloud,
        "theme_reads": {
            "ECOMMERCE": f"Colgate makes the goods and sells them through retailers, so online stores are a channel, not a substitute for its business; the FY{y} "
                         f"10-K's risk factor on sales channels: '{ecom.rstrip('.')}'",
            "STREAMING": f"the FY{y} 10-K has no word on streaming or television networks",
            "ENERGY_TRANSITION": energy,
            "EV": f"Colgate makes no vehicles, parts or fuels, and the FY{y} 10-K has no word on electric vehicles",
            "CRYPTO": f"Colgate moves no money for others, and the FY{y} 10-K has no word on crypto-assets, blockchain or digital currency"},
        "ocf_b": round(oc[0] / 1000, 4), "capex_b": round(-cp[0] / 1000, 4), "fcf_b": round((oc[0] + cp[0]) / 1000, 4), "fcf_label": lab,
        "cash_return_text": quote(p, BUY[y])[:-1], "pe_window_start": None})
    assert VINT[-1]["prev_fy_pretax_margin"] == fa["pretax_margin"] and VINT[-1]["tax_rate"] == fa["tax_rate"], y

assert [v["published"] for v in VINT] == sorted(v["published"] for v in VINT)

# ── dividends: the annualized rate from the first filing that states it, each year's first-quarter 10-Q ──
DIVS = []
for y, rate, w in ((2018, 0.42, "increased the annualized common stock dividend by 5% to $1.68 per share, effective in the second quarter of 2018."),
                   (2019, 0.43, "increased the annualized common stock dividend to $1.72 per share from $1.68 per share previously, effective in the second quarter of 2019."),
                   (2020, 0.44, "increased the quarterly common stock dividend to $0.44 per share from $0.43 per share previously, effective in the second quarter of 2020."),
                   (2021, 0.45, "increased the quarterly common stock dividend to $0.45 per share from $0.44 per share previously, effective in the second quarter of 2021.")):
    k = f"Q1 {y} 10-Q"
    x = float(re.search(r"to \$([\d.]+) per share", w).group(1))
    assert abs((x / 4 if "annualized" in w else x) - rate) < 1e-9, y
    DIVS.append({"published": PUB[k], "source": SID[k], "quarterly": rate, "note": f"the {k}",
                 "quote": quote(F[k], f"In the first quarter of {y}, the Company {w}")[:-1]})

# ── guides: words or a growth range for the year's EPS, a gross margin in words (a component), and from the Q4 2018 release a range for the
# year's organic sales growth (and from the Q4 2019 one for its net sales growth); the Q1 2020 release withdraws the year ──
G = []


def guide(fy, q, eps, gm=None, growth=None, base=None, organic=None, owords=None, sales=None, swords=None, withdrawn=False):
    g = {"fy": fy, "published": PUB[q], "source": SID[q], "doc": f"{q} release", "eps_words": quote(F[q], eps)}
    if gm:
        g["gm_words"] = quote(F[q], gm)
    if growth:
        lo, hi = growth
        assert re.search(rf"\b{lo}(%| to|-| ).{{0,4}}{hi}% earnings", eps), eps
        g.update(eps_growth=[lo, hi], growth_base=base, eps_guide=[round(base * (1 + x / 100), 4) for x in (lo, hi)])
    for key, rng, w in (("organic", organic, owords), ("sales", sales, swords)):
        if w:
            g[key + "_words"] = quote(F[q], w)
        if rng:
            assert re.search(rf"\b{rng[0]}% (to|and) {rng[1]}%", w), w
            g[key + "_guide"] = list(rng)
    if withdrawn:
        g["withdrawn"] = True
    G.append(g)


X18 = "Excluding charges resulting from the Global Growth and Efficiency Program"
W18 = X18 + (" and the one-time charge related to U.S. tax reform in 2017, based on current spot rates, we are planning for a year of increased operating cash flow, "
             "gross margin expansion, increased advertising investment and ")
guide(2018, "Q4 2017", W18 + "low double-digit earnings per share growth, including the impact of U.S. tax reform",
      "we are planning for a year of gross margin expansion", owords="we expect a mid-single-digit net sales increase and low to mid-single-digit organic sales growth in 2018")
guide(2018, "Q1 2018", W18 + "low-double-digit earnings per share growth", "we are planning for a year of gross margin expansion",
      owords="we expect a mid-single-digit net sales increase and low-single-digit organic sales growth in 2018")
guide(2018, "Q2 2018", X18 + ", the one-time charge related to U.S. tax reform in 2017 and the benefit from a foreign tax matter in 2018, based on current spot rates, we are "
      "planning for a year of increased operating cash flow, modestly lower gross margin, increased advertising investment and mid-single-digit earnings per share growth "
      "versus 2017", "we expect gross margin for the year to be even with 2017",
      owords="we expect a low-single-digit net sales increase and low-single-digit organic sales growth in 2018")
guide(2018, "Q3 2018", X18 + ", charges related to U.S. tax reform and the benefit from a foreign tax matter in 2018, based on current spot rates, we are planning for a year of "
      "continued strong operating cash flow, lower gross margin, sustained advertising investment and 3-4% earnings per share growth versus 2017",
      "we expect lower gross margin", (3, 4), 2.87, owords="for the fourth quarter we expect a low-single-digit net sales decrease due to foreign exchange and "
      "low-single-digit organic sales growth")
X19 = X18 + (" in both 2018 and 2019, {}the charge related to U.S. tax reform in 2018 and the benefit from a foreign tax matter in 2018, based on current spot rates, we {} "
             "increased advertising investment and a mid-single-digit decline in earnings per share")
guide(2019, "Q4 2018", X19.format("", "are planning for a year of gross margin expansion,"), "we are planning for a year of gross margin expansion", organic=(2, 4),
      owords="we expect net sales to be flat to up low-single-digits, with organic sales growth of 2% to 4%")
guide(2019, "Q1 2019", X19.format("", "continue to plan for a year of gross margin expansion,"), "we expect gross margin expansion", organic=(2, 4),
      owords="we continue to expect 2019 net sales to be flat to up low-single-digits, with organic sales growth of 2% to 4%")
guide(2019, "Q2 2019", X19.format("", "continue to plan for a year of gross margin expansion,"), "we expect gross margin expansion", organic=(2, 4),
      owords="we continue to expect 2019 net sales to be flat to up low-single-digits, with organic sales up between 2% and 4%, though we now expect to be toward the "
             "higher end of that range")
guide(2019, "Q3 2019", X19.format("acquisition costs in 2019, ", "now expect a slight decline in gross margin and continue to plan for"),
      "we now expect a slight decline in gross margin", organic=(3, 4),
      owords="we continue to expect 2019 net sales to be flat to up low-single-digits, with organic sales now expected to be up between 3% and 4%, roughly in line with "
             "year-to-date growth")
guide(2020, "Q4 2019", X18 + ", acquisition-related costs and the benefits from the value-added tax matter in Brazil and Swiss income tax reform in 2019, based on current "
      "spot rates, we are planning for a year of gross margin expansion, increased advertising investment and a low to mid-single-digit increase in earnings per share",
      "we are planning for a year of gross margin expansion", organic=(3, 5), owords="we expect 4% to 6% net sales growth and 3% to 5% organic sales growth",
      sales=(4, 6), swords="we expect 4% to 6% net sales growth and 3% to 5% organic sales growth")
guide(2020, "Q1 2020", "The Company is withdrawing its 2020 financial guidance due to the uncertainty surrounding the business impacts from COVID-19 and related "
      "macroeconomic volatility", withdrawn=True)
guide(2020, "Q2 2020", "The Company is not providing 2020 financial guidance due to the continued uncertainty surrounding the business impacts from COVID-19 and related "
      "macroeconomic volatility", withdrawn=True)
BB = "On a non-GAAP (Base Business) basis, the Company "
guide(2020, "Q3 2020", BB + "expects gross margin expansion, increased advertising investment and 6% to 7% earnings-per-share growth",
      "the Company expects gross margin expansion", (6, 7), 2.83,
      owords="The Company expects 2020 net sales and organic sales to both be up mid-single digits, with organic sales up at the high end of that range")
O21, S21 = "organic sales to be up within its long-term targeted range of 3% to 5%", "net sales to be up 4% to 7% including a low-single-digit benefit from foreign exchange"
E21 = "gross margin expansion, increased advertising investment and mid to high-single-digit earnings-per-share growth"
E21L = "a decline in gross profit margin, increased advertising investment and earnings-per-share growth at the lower end of its mid to high-single-digit range"
for q, verb, still, e_ in (("Q4 2020", "expects", "expects", E21), ("Q1 2021", "expects", "expects", E21), ("Q2 2021", "now expects", "still expects", E21L),
                           ("Q3 2021", "expects", "expects", E21L)):
    guide(2021, q, f"{BB}{verb} {e_}", f"the Company {verb} {e_.split(',')[0]}", organic=(3, 5), owords=f"The Company {still} {O21}", sales=(4, 7),
          swords=f"The Company {still} {S21}")
assert EPS[2017][0] == 2.87 and EPS[2019][0] == 2.83

# ── the price series against the 10-Ks' quarterly highs and lows (closing prices) and year-end closes ──
q_ = chart["indicators"]["quote"][0]
days_ = [(dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(), i) for i, t in enumerate(chart["timestamp"]) if q_["close"][i] is not None]
assert retro_tool.split_factor(chart, "2013-05-16") == 1
worst_px = 0.0
for w in (2017,):                                  # the quarterly table is gone from the FY2018 10-K on
    for qn, lab in ((1, "March 31"), (2, "June 30"), (3, "September 30"), (4, "December 31")):
        v, _ = row(F[w], lab, r"^Market Price of Common Stock", n=4)
        for y, hi, lo in ((w, v[0], v[1]), (w - 1, v[2], v[3])):
            c_ = [q_["close"][i] for d_, i in days_ if d_[:4] == str(y) and (int(d_[5:7]) + 2) // 3 == qn]
            worst_px = max(worst_px, abs(max(c_) / hi - 1), abs(min(c_) / lo - 1))
            assert abs(max(c_) / hi - 1) < 0.001 and abs(min(c_) / lo - 1) < 0.001, (y, qn, max(c_), hi, min(c_), lo)
for y, c_ in zip(range(2020, 2010, -1), [num(x) for x in cells(next(x for x in text(F[2020])[2] if x.startswith("Closing price |")))[1:]]):
    i = max((d_, i) for d_, i in days_ if d_[:4] == str(y))[1]
    assert abs(q_["close"][i] / c_ - 1) < 0.002, (y, q_["close"][i], c_)

# ── assemble, asserting every earlier fact is unchanged ──
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["_doc"] = old["_doc"].replace("for the 2008-2017 retrospective, generated by retro/generators/cl/gen_cl.py (2008-2009), gen_cl_2010.py (2010-2013) and gen_cl_2014.py (2014-2017)",
                                "for the 2008-2021 retrospective, generated by retro/generators/cl/gen_cl.py (2008-2009), gen_cl_2010.py (2010-2013), "
                                "gen_cl_2014.py (2014-2017) and gen_cl_2018.py (2018-2021)")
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
ck = A.checklist or os.path.join(SP, "checklist_cl_2018.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}; worst quarterly high/low gap {worst_px * 100:.2f}%")
for x in PRINTS:
    print(f"  {x['quarter']} {x['published']} org {x['organic_pct']:+.1f} vol {x['volume_pct']:+.1f} sales {x['sales_pct']:+.1f} eps {x['eps_q']:.2f}/"
          f"{x['eps_q_prior']:.2f} om {x['op_margin']:.2f} ({x['op_margin_bp']:+.0f}bp) gm {x['gross_margin']:.2f} ({x['gross_margin_bp']:+.0f}bp) sh "
          f"{x['diluted_shares_m']}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} eps {list(v['eps_normalized'].values())} om {v['prev_fy_op_margin']} org {v['prev_fy_organic_growth']} "
          f"groups {v['groups']}")
