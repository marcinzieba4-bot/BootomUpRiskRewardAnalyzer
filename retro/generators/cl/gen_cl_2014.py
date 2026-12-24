#!/usr/bin/env python3
"""Extend retro/facts/CL.json with 2014-2017 (filings accepted 2014-01-30 to 2017-10-27), asserting that every earlier fact is unchanged.
Same discipline as gen_cl_2010.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own filing.
Only filings accepted on or before 2017-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 21665 <dir>
    python3 retro/tools/edgar.py fetch 21665 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/cl/gen_cl_2014.py --filings <dir> --facts-in <the 2008-2013 sheet> [--out retro/facts/CL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cl_2014.json

--facts-in is the 2008-2013 sheet gen_cl_2010.py writes (default: retro/facts/CL.json, which must then hold 2008-2013 only). What the
batch reads and decides is in retro/README.md, "CL 2014-2017".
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
START, CUT = "2014-01-01", "2017-12-31"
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
assert max(p["published"] for p in old["prints"]) == "2013-10-24" and len(old["history_vintages"]) == 9, "--facts-in must be the 2008-2013 sheet"
FY12 = old["history_vintages"][-1]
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


NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)? ?%?\)? ?%?$|^[—–-] ?%?$")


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
    sid = f"CL{53 + len(SID)}"
    assert sid not in old["sources"]
    src(sid, acc, title, supports)
    SID[key], PUB[key], F[key] = sid, SOURCES[sid]["published"], path(acc, pat)


def release(q, acc, extra="", pat="EX-99__*.rows.txt"):
    add(q, acc, pat, f"Colgate-Palmolive {q} earnings release (8-K Item 2.02, exhibit 99)",
        f"the {q} print: the income statement, the figures excluding the items the company lists, the components of the sales change, the "
        f"outlook{extra}")


def annual(y, acc):
    add(y, acc, "10-K__*.rows.txt", f"Colgate-Palmolive Company FY{y} 10-K", f"history vintage FY{y} ({y - 9}-{y})")


def quarterly(q, acc):
    add(q + " 10-Q", acc, "10-Q__*.rows.txt", f"Colgate-Palmolive {q} 10-Q", "the annualized common stock dividend")


release("Q4 2013", "0001157523-14-000296")
annual(2013, "0001545547-14-000003")
release("Q1 2014", "0001157523-14-001590")
quarterly("Q1 2014", "0001545547-14-000007")
release("Q2 2014", "0001157523-14-003165")
release("Q3 2014", "0001157523-14-004066")
release("Q4 2014", "0001157523-15-000253")
annual(2014, "0001628280-15-000846")
release("Q1 2015", "0001157523-15-001462")
quarterly("Q1 2015", "0001628280-15-003104")
release("Q2 2015", "0001157523-15-002628")
release("Q3 2015", "0001157523-15-003580")
release("Q4 2015", "0001157523-16-004358")
annual(2015, "0001628280-16-011343")
release("Q1 2016", "0001157523-16-005295")
quarterly("Q1 2016", "0001628280-16-014877")
R2 = "0001157523-16-006271"
release("Q2 2016", R2, "; exhibit 99.2: the segments recast from the second quarter of 2016", "EX-99.1__*.rows.txt")
release("Q3 2016", "0001157523-16-007062")
release("Q4 2016", "0001157523-17-000205")
annual(2016, "0000021665-17-000002")
release("Q1 2017", "0001157523-17-001279")
quarterly("Q1 2017", "0000021665-17-000006")
release("Q2 2017", "0001157523-17-002024")
release("Q3 2017", "0001157523-17-002846")
assert [PUB[k] for k in PUB] == sorted(PUB.values())
QTRS = [k for k in SID if isinstance(k, str) and re.fullmatch(r"Q\d \d{4}", k)]
assert len(QTRS) == 16

# ── the income statement as reported (table 1: the quarter; table 2: the year), and the figures excluding the listed items ──
NI = r"Net income( \(loss\))? attributable to Colgate-Palmolive Company"


def reported(q, table):
    """This year and last year as reported."""
    p, tab, out, rows_ = F[q], rf"^Table {table}$", {}, []
    for k, rx in (("rev", r"Net sales"), ("cogs", r"Cost of sales"), ("gp", r"Gross profit"), ("oi", r"Operating profit( \(loss\))?"),
                  ("pt", r"Income( \(loss\))? before income taxes"), ("tx", r"Provision for income taxes"), ("ni", NI), ("eps", r"Diluted( ?\(1\))?")):
        out[k], t = row(p, rx, tab, n=2)
        rows_.append(t)
    out["sh"], t = row(p, r"Diluted( ?\(1\))?", tab, after=r"^Average common shares outstanding", n=2)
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
MATRIX = {"Q2 2016", "Q3 2016", "Q4 2016", "Q1 2017", "Q2 2017", "Q3 2017"}     # EPS in a statement per year, one row for each item


def excluding(q, table, s):
    """(cost of sales, operating profit, diluted EPS) x (this year, last year), excluding the items the release lists."""
    p, tab, rows_ = F[q], rf"^Table {table}$", []
    g, t = row(p, r"Gross profit, non-GAAP", tab, n=2)
    g0, _ = row(p, r"Gross profit, GAAP", tab, n=2)
    assert g0 == s["gp"][:2], (q, g0)
    o, t_ = row(p, r"Operating profit( \(loss\))?, non-GAAP", tab)
    o0, _ = row(p, r"Operating profit( \(loss\))? ?, GAAP", tab)
    assert o0[:2] == s["oi"][:2], (q, o0)
    rows_ += [t, t_]
    if q in MATRIX:
        e, e0 = [], []
        for nth in (1, 2):
            v, te = row(p, r"Non-GAAP", tab, nth=nth)
            v0, _ = row(p, r"As Reported GAAP", tab, nth=nth)
            assert len(v) == len(v0) and v0[0] == s["pt"][nth - 1] and s["ni"][nth - 1] in v0, (q, v0)
            e.append(v[-1])
            e0.append(v0[-1])
            rows_.append(te)
    else:
        e, te = row(p, r"Diluted earnings( \(loss\))? per common share, non-GAAP", tab)
        e0, _ = row(p, r"Diluted earnings( \(loss\))? per common share, GAAP", tab)
        rows_.append(te)
    assert e0[:2] == s["eps"][:2], (q, e0)
    return {"cogs": [round(s["rev"][j] - g[j], 1) for j in (0, 1)], "oi": o[:2], "eps": e[:2]}, rows_


# the components of the sales change (the Total Company row); 'volume': excluding divested businesses (from Q1 2016 also Venezuela's deconsolidation)
COLS = ("reported", "organic", "volume_reported", "organic_volume", "volume", "price", "fx")


def components(q, year=False):
    tab = rf"^Table {(5 if q[:2] == 'Q1' else 6) + (1 if year else 0)}$"
    v, t = row(F[q], r"Total Company( \(\d\))*(\(\d\))*", tab, n=7)
    lines = text(F[q])[2]
    k = next(i for i, x in enumerate(lines) if re.search(tab, x))
    hd = next(i for i in range(k, len(lines)) if lines[i].startswith("Region |"))
    h1, h2 = cells(lines[hd - 1]), cells(re.sub(r" ?\(\d\)", "", lines[hd]))
    assert h1 in (["Change", "Organic", "As Reported", "Organic", "Ex-Divested", "Trade", "Foreign"],
                  ["Change", "Organic", "Organic", "Ex-Divested", "Trade", "Foreign"]), (q, h1)         # Q1 2016 leaves the first volume bare
    assert h2 == ["Region", "As Reported", "Sales Change", "Volume", "Volume", "Volume", "Incentives", "Exchange"], (q, h2)
    c = dict(zip(COLS, v))
    assert abs(c["organic_volume"] + c["price"] - c["organic"]) < 0.01, (q, c)       # the company's organic figure is organic volume plus pricing
    assert abs(c["volume_reported"] + c["price"] + c["fx"] - c["reported"]) < 1.01, (q, c)
    return c, t


# what each release says of the quarter's sales, in its own words
S1 = "Organic sales (Net sales excluding foreign exchange, acquisitions and divestments) grew {}%."
S2 = ("Organic sales (Net sales excluding the impact of foreign exchange, acquisitions, divestments and the deconsolidation of the Company’s Venezuelan "
      "operations) grew {}%.")
S3 = "Organic sales (Net sales excluding the impact of foreign exchange, acquisitions and divestments) "
WORDS = {"Q4 2013": S1.format("6.5"), "Q1 2014": S1.format("6.5"), "Q2 2014": S1.format("4.0"), "Q3 2014": S1.format("3.5"), "Q4 2014": S1.format("6.0"),
         "Q1 2015": S1.format("4.0"), "Q2 2015": S1.format("5.5"), "Q3 2015": "Divestments decreased volume by 0.5%. " + S1.format("5.0"),
         "Q4 2015": "Excluding divested businesses, unit volume increased 1.0%. Pricing increased 4.0% and foreign exchange was negative 11.5%. "
                    + S1.format("5.0"),
         "Q1 2016": "Organic sales (Net sales excluding foreign exchange, acquisitions, divestments and the impact of the deconsolidation of the Company’s "
                    "Venezuelan operations) grew 5.0%.",
         "Q2 2016": "Excluding divested businesses and the impact of the previously disclosed deconsolidation of the Company’s Venezuelan operations, unit "
                    "volume increased 1.5%. " + S2.format("4.5"),
         "Q3 2016": "Excluding divested businesses and the impact of the previously disclosed deconsolidation of the Company’s Venezuelan operations, unit "
                    "volume increased 1.5%. " + S2.format("4.5"),
         "Q4 2016": "Excluding the impact of the deconsolidation of the Company’s Venezuelan operations, unit volume decreased 1.0%. " + S2.format("1.5"),
         "Q1 2017": S3 + "grew 0.5%.", "Q2 2017": S3 + "were even with the year ago period.", "Q3 2017": S3 + "increased 1.5%."}
RP = "the 2012 Restructuring Program"
GP = "the Global Growth and Efficiency Program"
LAND = "costs related to the sale of land in Mexico"
FR = "a charge for a French competition law matter"
EU = "a charge for a European competition law matter"
VR = "the Venezuela remeasurement charge"
VC = "the charge for the change in accounting for the Venezuelan operations"
SPG = "the gain on the sale of the South Pacific laundry detergent business"
ITEMQ = {  # what the figures excluding items leave out: (this year's quarter, the year-ago quarter)
    "Q4 2013": (f"{RP}, {FR} and {LAND}", f"{RP} and {LAND}"),
    "Q1 2014": (f"{VR}, {RP} and {LAND}", f"{VR} of 2013, {RP} and {LAND}"),
    "Q2 2014": (f"{RP} and {LAND}", f"{RP}, {LAND} and {EU}"),
    "Q3 2014": (f"{RP}, {VR}, {LAND}, a charge for a foreign tax matter and {EU}", f"{RP} and {LAND}"),
    "Q4 2014": (f"{RP} and {EU}", f"{RP}, {EU} and {LAND}"),
    "Q1 2015": (RP, f"{VR}, {RP} and {LAND}"),
    "Q2 2015": (f"{RP}, {VR} and a charge for a foreign tax matter", f"{RP} and {LAND}"),
    "Q3 2015": (f"{SPG}, {RP} and {VR}", f"{RP}, {VR}, {LAND}, a charge for a foreign tax matter and {EU}"),
    "Q4 2015": (f"{VC}, {RP} and a charge for a foreign competition law matter", f"{RP} and a charge for a foreign competition law matter"),
    "Q1 2016": (RP, RP), "Q2 2016": (f"{RP} and a net benefit from a foreign tax matter", f"{RP}, {VR} and a charge for a foreign tax matter"),
    "Q3 2016": (f"{RP}, the gain on the sale of land in Mexico, benefits from tax matters and a charge for a litigation matter", f"{SPG}, {RP} and {VR}"),
    "Q4 2016": (f"{RP} and a charge for a litigation matter", f"{VC}, {RP} and a charge for a litigation matter"),
    "Q1 2017": (RP, RP), "Q2 2017": (RP, f"{RP} and a net benefit from a foreign tax matter"),
    "Q3 2017": (GP, f"{GP}, the gain on the sale of land in Mexico, benefits from tax matters and a charge for a litigation matter")}
VZNOTE = "the volume excluding divested businesses also leaves out the deconsolidation of the Venezuelan operations"
LOSSNOTE = "the quarter is a loss as reported, so its diluted share count leaves out 6.6 million incremental shares"
quote(F["Q4 2015"], "excludes 6.6 million of incremental common shares outstanding during the period as they are anti-dilutive.")
mg = lambda a_, b_: round(a_ / b_ * 100, 2)
PRINTS = []
for q in QTRS:
    p, sid = F[q], SID[q]
    qn, fy = int(q[1]), int(q[3:])
    s_, rows_ = reported(q, 1)
    ex, rx_ = excluding(q, XT[q][0], s_)
    c, ct = components(q)
    words = quote(p, WORDS[q])
    assert (f" {c['organic']}%." in words) if c["organic"] else "were even with" in words, (q, words, c)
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
    usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    rep_ = f"diluted EPS {usd(raw['eps_gaap'])} as reported ({usd(raw['eps_gaap_prior'])} a year ago)"
    note = (f"organic sales growth is the release's own organic figure; {rep_}; the figures without items leave out {a_}; the year-ago quarter's leave out "
            f"{b_}" + (f"; {VZNOTE}" if fy == 2016 else "") + (f"; {LOSSNOTE}" if q == "Q4 2015" else "") + f"; the release: '{words}'")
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
    k = 2 if prior["published"] < SPLIT else 1
    assert abs(prior["eps_q"] / k - P[q]["eps_q_prior"]) < 0.0101, (q, prior["eps_q"], P[q]["eps_q_prior"])
    for key in ("op_margin", "gross_margin"):
        assert abs(prior[key] - (P[q][key] - P[q][key + "_bp"] / 100)) < 0.031, (q, "year-ago", key, prior[key], P[q][key], P[q][key + "_bp"])

# ── a Q4 print's full-year actuals ──
YI = {2013: f"{RP}, the charge for the 2013 devaluation in Venezuela, a charge for a European competition law matter and {LAND}",
      2014: f"{RP}, the Venezuela remeasurement charges, charges for European competition law matters, {LAND} and a charge for a foreign tax matter",
      2015: f"{SPG}, {VC}, {RP}, the Venezuela remeasurement charges, a charge for a foreign competition law matter and a charge for a foreign tax matter",
      2016: f"{RP}, the gain on the sale of land in Mexico, benefits from tax matters and a charge for a litigation matter"}
EPS = {}
for y in YI:
    q = f"Q4 {y}"
    sid = SID[q]
    s_, rows_ = reported(q, 2)
    ex, rx_ = excluding(q, XT[q][1], s_)
    c, ct = components(q, year=True)
    e, gaap, lab = ex["eps"][0], s_["eps"][0], f"FY{y % 100:02d}"
    EPS[y] = (e, sid, f"the {q} release's ${e:.2f} excluding {YI[y]} (GAAP ${gaap:.2f})")
    assert y == 2013 or ex["eps"][1] == EPS[y - 1][0], y           # each Q4 release prints the year before as its own release did
    assert 0.5 < gaap / e < 2, y                 # the AAPL FY2002 test and its mirror
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": lab, "eps_normalized": e, "revenue_usd_b": round(s_["rev"][0] / 1000, 4), "diluted_shares_m": s_["sh"][0],
        "op_margin": mg(ex["oi"][0], s_["rev"][0]), "pretax_margin": mg(s_["pt"][0], s_["rev"][0]),
        "pretax_margin_note": f"{lab} income before income taxes on net sales, as reported ({sid})",
        "tax_rate": round(s_["tx"][0] / s_["pt"][0], 4), "tax_note": f"{lab} provision for income taxes on income before income taxes",
        "sales_growth": pct1(s_["rev"][1], s_["rev"][0]), "organic_growth": c["organic"], "normalization_note": f"{lab} {EPS[y][2]}",
        "rows": rows_ + rx_ + [ct]}
assert [EPS[y][0] for y in EPS] == [2.84, 2.93, 2.81, 2.81], EPS

# ── the history vintages ──
WHO = "is a leading consumer products company whose products are marketed in over 200 countries and territories throughout the world."
RISK = {2013: "We face vigorous competition worldwide, including from local competitors and other large, multinational companies, some of which have greater "
              "resources than we do.",
        2015: "We face vigorous competition worldwide, including from strong local competitors and from other large, multinational companies, some of which "
              "may have greater resources than we do."}
RISK[2014], RISK[2016] = RISK[2013], RISK[2015]
COMP = {y: "The Company’s products are sold in a highly competitive global marketplace which has experienced increased trade concentration and the growing "
           "presence of large-format retailers and discounters." for y in (2013, 2014, 2015)}
COMP[2016] = ("The Company’s products are sold in a highly competitive global marketplace which has experienced increased trade concentration and the growing "
              "presence of e-commerce retailers, large-format retailers and discounters.")
RAWM = {y: "Raw and packaging material commodities such as resins, pulp, essential oils, tropical oils, tallow, poultry, corn and soybeans are subject to wide "
           "price variations." for y in (2014, 2015, 2016)}
RAWM[2013] = ("Raw and packaging material commodities such as resins, pulp, essential oils, tropical oils, poultry, corn, soybeans and tallow are subject to wide "
              "price variations.")
BUY = {2013: "The 2011 Program authorized the Company to repurchase up to 50 million shares of its common stock. The Board authorized that the number of shares "
             "remaining under the 2011 Program as of May 15, 2013 be increased by 100% as a result of the 2013 Stock Split.",
       2014: "On February 19, 2015, the Board authorized the repurchase of shares of the Company’s common stock having an aggregate purchase price of up to $5 "
             "billion under a new share repurchase program (the “2015 Program”), which replaced the 2011 Program.",
       2015: "On February 19, 2015, the Company’s Board of Directors (the “Board”) authorized the repurchase of shares of the Company’s common stock having an "
             "aggregate purchase price of up to $5 billion under a new share repurchase program (the “2015 Program”), which replaced a previously authorized "
             "share repurchase program.",
       2016: "On February 19, 2015, the Company’s Board of Directors (the “Board”) authorized the repurchase of shares of the Company’s common stock having an "
             "aggregate purchase price of up to $5 billion under a share repurchase program (the “2015 Program”), which replaced a previously authorized share "
             "repurchase program."}
ECOM = {y: ("The emergence of new sales channels, such as sales via e-commerce," if y < 2015 else "The emergence of new sales channels for our products, such as "
            "e-commerce,") + " may affect consumer preferences and market dynamics and could also adversely impact our business, results of operations, cash flows "
           "and financial condition." for y in YI}
DIVQ = {2013: 0.34, 2014: 0.36, 2015: 0.38, 2016: 0.39}
SEG6 = ["North America", "Latin America", "Europe/South Pacific", "Asia", "Africa/Eurasia", "Pet Nutrition"]
SEGN = ["North America", "Latin America", "Europe", "Asia Pacific", "Africa/Eurasia", "Pet Nutrition"]
# 2004-2012: the notes of the last FY2012 vintage, year by year
OLDNOTE = dict((x[:4], x[5:]) for x in re.split(r"; (?=FY\d\d )", FY12["normalization"].split("prints one: ")[1]))
assert sorted(OLDNOTE) == [f"FY{k:02d}" for k in range(4, 13)]
COMPANY = {2000 + int(k[2:]): (FY12["eps_normalized"]["20" + k[2:]], FY12["eps_sources"]["20" + k[2:]], n) for k, n in OLDNOTE.items()}
COMPANY.update(EPS)
SRCPUB = {k: s["published"] for k, s in {**old["sources"], **SOURCES}.items()}
presplit = lambda sid: 2 if SRCPUB[sid] < SPLIT else 1
SH, SHSID = {int(k): x for k, x in FY12["diluted_shares_m"].items()}, {}
for k, d_ in FY12["shares_published"].items():     # the 10-K each earlier share count came from, by its date
    SHSID[int(k)] = next(s for s, x in old["sources"].items() if x["published"] == d_ and "10-K" in x["title"])
REV = dict(FY12["revenue_usd_b"])
VINT = []
for y in YI:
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
    dv, dvt = row(p, r"December 31", r"^Dividends Paid Per Common Share", n=2)
    assert dv[0] == DIVQ[y]
    gr = []
    for name in SEG6 if y < 2016 else SEGN:
        v, _ = row(p, re.escape(name) + r"(\(\d\))?", r"The Company operates in two product segments: Oral, Personal and Home Care; and Pet Nutrition. The operations"
                   if y < 2016 else r"^The Company operates in two product segments: Oral, Personal and Home Care; and Pet Nutrition\.$",
                   after=r"^Oral, Personal and Home Care$", n=3)
        gr.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(x[1] for x in gr) - got["total"][y] / 1000) < 0.0011, (y, gr)
    fa = P[f"Q4 {y}"]["fy_actual"]
    assert fa["diluted_shares_m"] == SH[y], (y, fa["diluted_shares_m"], SH[y])
    low = text(p)[0].lower()
    assert "cyclical" not in low and "commodity business" not in low and not re.search(r"\bcloud\b", low), y
    assert not re.search(r"stream(ing|ed)\b|television|greenhouse|global warming", low), y
    assert "climate change" not in low.replace("environment and climate change canada", ""), y
    who, risk, comp, rawm, ecom = quote(p, WHO), quote(p, RISK[y]), quote(p, COMP[y]), quote(p, RAWM[y]), quote(p, ECOM[y])
    notes = [f"FY{k % 100:02d} {COMPANY[k][2]}" for k in yrs]
    shs = {k: SHSID[k] for k in yrs}
    lab = f"FY{y % 100:02d}"
    VINT.append({
        "published": PUB[y], "sources": [sid] + sorted({x for x in list(srcs.values()) + list(shs.values()) if x != sid}, key=lambda s: int(s[2:])),
        "company": "Colgate-Palmolive Company", "exchange": "NYSE", "business_line": FY12["business_line"],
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
        "dividend_annual": round(DIVQ[y] * 4, 2), "dividend_note": f"${DIVQ[y]:.2f} a quarter, the rate paid in the fourth quarter of {y} ({sid})",
        "dividend_row": dvt, "groups": gr, "groups_basis": f"{y} net sales by operating segment, as reported",
        "why": f"the FY{y} 10-K: Colgate '{who.rstrip('.')}'; '{comp.rstrip('.')}'; its risk factors: '{risk.rstrip('.')}' and '{rawm.rstrip('.')}'; "
               f"the 10-K does not contain the word cyclical",
        "cloud_note": f"the FY{y} 10-K does not contain the word cloud",
        "theme_reads": {
            "ECOMMERCE": f"Colgate makes the goods and sells them through retailers, so online stores are a channel, not a substitute for its business; the FY{y} "
                         f"10-K's risk factor on sales channels: '{ecom.rstrip('.')}'",
            "STREAMING": f"the FY{y} 10-K has no word on streaming or television networks",
            "ENERGY_TRANSITION": f"Colgate owns no oil, gas or coal reserves and refines nothing, and the FY{y} 10-K names no effect of climate change on it"},
        "ocf_b": round(oc[0] / 1000, 4), "capex_b": round(-cp[0] / 1000, 4), "fcf_b": round((oc[0] + cp[0]) / 1000, 4), "fcf_label": lab,
        "cash_return_text": quote(p, BUY[y])[:-1], "pe_window_start": None})
    assert VINT[-1]["prev_fy_pretax_margin"] == fa["pretax_margin"] and VINT[-1]["tax_rate"] == fa["tax_rate"], y

# the segments recast from the second quarter of 2016: exhibit 99.2 of the Q2 2016 release's 8-K recasts 2015 (a vintage of its own from its
# day, as in 2013; only the segment lines move). 'annual_published' keeps the 10-K's date for the dividends announced after it
q8 = path(R2, "8-K__*.rows.txt")
quote(q8, "the segment change and supplemental disclosures discussed above have no impact on the Company’s historical consolidated financial position, results of "
          "operations or cash flows.")
gr = []
for name in SEGN:
    v, _ = row(path(R2, "EX-99.2__*.rows.txt"), re.escape(name) + r"(\(\d\))?", r"^Years [Ee]nded December 31,", after=r"^Net sales$", n=5)
    gr.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
assert abs(sum(x[1] for x in gr) - 16.034) < 0.0011, gr
v_ = copy.deepcopy(VINT[2])
v_.update(published=PUB["Q2 2016"], annual_published=PUB[2015], sources=[SID["Q2 2016"]] + v_["sources"], groups=gr,
          groups_basis="2015 net sales by operating segment, recast from the second quarter of 2016 (Europe, and the South Pacific with Asia as Asia Pacific)")
VINT.insert(3, v_)
assert [v["published"] for v in VINT] == sorted(v["published"] for v in VINT)

# ── dividends: the annualized rate from the first filing that states it, each year's first-quarter 10-Q ──
DIVS = []
for y, pc, ann in ((2014, 6, 1.44), (2015, 6, 1.52), (2016, 3, 1.56), (2017, 3, 1.60)):
    k = f"Q1 {y} 10-Q"
    DIVS.append({"published": PUB[k], "source": SID[k], "quarterly": round(ann / 4, 4), "note": f"the {k}",
                 "quote": quote(F[k], f"In the first quarter of {y}, the Company increased the annualized common stock dividend by {pc}% to ${ann:.2f} per share, "
                                      f"effective in the second quarter of {y}.")[:-1]})

# ── guides: words, a gross margin range (a component), and for 2014 a growth range for the year's EPS, converted on 2013's EPS ──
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


W15 = ("based on current spot rates, we {} a low-single-digit earnings per share decline on a dollar basis, excluding charges related to the 2012 Restructuring "
       "Program. This earnings per share decline would reflect a double-digit increase on a currency-neutral basis")
guide(2014, "Q4 2013", "strong earnings per share growth in line with the consensus of external analyst estimates, excluding charges related to the 2012 Restructuring "
      "Program. This takes into account recent movements in foreign exchange rates but excludes the impact of the recent economic announcements in Venezuela",
      "we are planning for a year of gross margin expansion")
guide(2014, "Q1 2014", "expect diluted earnings per share for the year to grow 4% to 5% on a dollar basis and at a double-digit rate on a currency neutral basis",
      "we anticipate another year of strong organic sales growth and gross margin expansion in 2014", (4, 5), 2.84)
guide(2014, "Q2 2014", "expect diluted earnings per share for the year to grow 4% to 5% on a dollar basis",
      "we anticipate another year of strong organic sales growth and gross margin expansion in 2014", (4, 5), 2.84)
guide(2014, "Q3 2014", "expect diluted earnings per share to grow 3% to 4% on a dollar basis, based on current spot rates",
      "we now expect gross margin may be flat for the year", (3, 4), 2.84)
guide(2015, "Q3 2014", "we are planning for a year of gross margin expansion and mid to high single-digit earnings per share growth, on a dollar basis based on current "
      "spot rates, excluding charges related to the 2012 Restructuring Program")
guide(2015, "Q4 2014", "low-single-digit earnings per share growth on a dollar basis, based on current spot rates and excluding charges related to the 2012 Restructuring "
      "Program. This earnings per share growth would reflect a double-digit increase on a currency neutral basis",
      "we are planning for a year of gross margin expansion")
guide(2015, "Q1 2015", W15.format("now expect"), "We are planning for a year of gross margin expansion")
guide(2015, "Q2 2015", W15.format("expect"), "We continue to plan for a year of gross margin expansion")
guide(2015, "Q3 2015", "expect a low to mid-single-digit earnings per share decline on a dollar basis, excluding charges related to the 2012 Restructuring Program. This "
      "earnings per share decline continues to reflect a double-digit increase on a currency-neutral basis",
      "we now plan for full year gross profit margin to be even with the year ago level")
guide(2016, "Q3 2015", "providing guidance on a dollar basis at this time would be premature. However, as we enter our global budget process, we are planning for a year of "
      "gross margin expansion and double-digit earnings per share growth on a currency-neutral basis, excluding charges related to the 2012 Restructuring Program")
guide(2016, "Q4 2015", "expect a low single-digit earnings per share decline on a dollar basis, excluding charges related to the 2012 Restructuring Program. This earnings "
      "per share decline includes a $0.10 impact in 2016 resulting from the change in accounting for our Venezuelan operations and reflects a double-digit "
      "increase on a currency-neutral basis, excluding Venezuela from 2016 and 2015 results", "we are planning for a year of gross margin expansion")
guide(2016, "Q1 2016", "now expect earnings per share to be flat with 2015 on a dollar basis, excluding charges related to the 2012 Restructuring Program",
      "we continue to plan for a year of gross margin expansion")
guide(2016, "Q2 2016", "continue to expect earnings per share to be flat with 2015 on a dollar basis", "we continue to plan for a year of gross margin expansion")
guide(2016, "Q3 2016", "continue to expect earnings per share to be flat with 2015 on a dollar basis", "we continue to plan for a year of gross margin expansion")
guide(2017, "Q3 2016", "Excluding charges related to the 2012 Restructuring Program in both periods and the other 2016 one-time items, we are planning for a year of gross margin expansion and, "
      "consistent with our long-term strategy, our goal is to return to double-digit earnings per share growth on a dollar basis")
guide(2017, "Q4 2016", "Excluding charges related to the 2012 Restructuring Program and the other 2016 one-time items noted above, based on current spot rates, we are "
      "planning for a year of strong operating cash flow, gross margin expansion and increased advertising investment and expect low-single-digit earnings per share "
      "growth on a dollar basis", "we are planning for a year of gross margin expansion")
W17 = ("Excluding charges resulting from {} and the other 2016 one-time items previously disclosed, based on current spot rates, we continue to plan for a year of "
       "strong operating cash flow, gross margin expansion, increased advertising investment and low-single-digit earnings per share growth")
guide(2017, "Q1 2017", W17.format("the 2012 Restructuring Program") + " on a dollar basis", "we are planning for a year of gross margin expansion")
guide(2017, "Q2 2017", W17.format("the 2012 Restructuring Program") + " on a dollar basis", "we are planning for a year of gross margin expansion")
guide(2017, "Q3 2017", W17.format("the Global Growth and Efficiency Program"), "we continue to plan for a year of gross margin expansion")
for q in ("Q1 2014", "Q2 2014", "Q3 2014"):       # the growth is measured without both years' listed items
    quote(F[q], "excluding the 2014 and 2013 items noted above" if q == "Q1 2014" else "excluding the other 2014 and 2013 items noted above")
assert EPS[2013][0] == 2.84

# ── the price series against the 10-Ks' quarterly highs and lows (closing prices) and year-end closes ──
q_ = chart["indicators"]["quote"][0]
days_ = [(dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(), i) for i, t in enumerate(chart["timestamp"]) if q_["close"][i] is not None]
assert retro_tool.split_factor(chart, "2013-05-16") == 1
worst_px = 0.0
for w in YI:
    for qn, lab in ((1, "March 31"), (2, "June 30"), (3, "September 30"), (4, "December 31")):
        v, _ = row(F[w], lab, r"^Market Price of Common Stock", n=4)
        for y, hi, lo in ((w, v[0], v[1]), (w - 1, v[2], v[3])):
            c_ = [q_["close"][i] for d_, i in days_ if d_[:4] == str(y) and (int(d_[5:7]) + 2) // 3 == qn]
            worst_px = max(worst_px, abs(max(c_) / hi - 1), abs(min(c_) / lo - 1))
            assert abs(max(c_) / hi - 1) < 0.001 and abs(min(c_) / lo - 1) < 0.001, (y, qn, max(c_), hi, min(c_), lo)
for y, c_ in zip(range(2016, 2006, -1), [num(x) for x in cells(next(x for x in text(F[2016])[2] if x.startswith("Closing price |")))[1:]]):
    i = max((d_, i) for d_, i in days_ if d_[:4] == str(y))[1]
    assert abs(q_["close"][i] / c_ - 1) < 0.002, (y, q_["close"][i], c_)

# ── assemble, asserting every earlier fact is unchanged ──
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["_doc"] = old["_doc"].replace("for the 2008-2013 retrospective, generated by retro/generators/cl/gen_cl.py (2008-2009) and gen_cl_2010.py (2010-2013)",
                                "for the 2008-2017 retrospective, generated by retro/generators/cl/gen_cl.py (2008-2009), gen_cl_2010.py (2010-2013) and "
                                "gen_cl_2014.py (2014-2017)")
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
ck = A.checklist or os.path.join(SP, "checklist_cl_2014.json")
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
