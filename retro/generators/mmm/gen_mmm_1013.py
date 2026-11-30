#!/usr/bin/env python3
"""Extend retro/facts/MMM.json with 2010-2013 (filings accepted 2009-12-08 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_mmm.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its
own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the
session scratchpad):

    python3 retro/tools/edgar.py index 66740 <dir>
    python3 retro/tools/edgar.py fetch 66740 <dir> --from 2009-10-01 --to 2014-02-28 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/mmm/gen_mmm_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/MMM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mmm_1013.json

--facts-in is the 2008-2009 sheet gen_mmm.py writes (default: retro/facts/MMM.json, which must then hold 2008-2009 only). The one
fact this batch adds from an earlier filing is the FY2010 outlook of the 8-K of 2009-12-08 (MM29), which the 2008-2009 sheet left out
as no built date then reached FY2010; it changes no 2008-2009 model (FY2010 is current from the Q4 2009 print of 2010-01-28).
(The fetch reaches 2014-02-28 only so the listing is complete; nothing accepted after 2013-12-31 is read.)
What the batch reads and decides is in retro/README.md, "MMM 2010-2013".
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
CIK = 66740
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MMM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "MMM.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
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
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(ls[k])
                    return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}
NEXT_ID = [max(int(k[2:]) for k in old["sources"]) + 1]


def src(acc, title, supports):
    sid = f"MM{NEXT_ID[0]}"
    NEXT_ID[0] += 1
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources: the 10-Ks (FY2009-FY2012), the 8-Ks updating them (segment recasts), the sixteen releases, the outlook 8-Ks, the Medicare
# Part D charge 8-K, the Q2 2010 sales update and the December 2013 dividend 8-K ──
TK = {2009: "0001104659-10-007295", 2010: "0001104659-11-007845", 2011: "0001104659-12-010566", 2012: "0001104659-13-010881"}
RCK = {2009: "0001104659-10-029054", 2010: "0001104659-11-031722", 2012: "0001104659-13-042408"}
REL = {"Q4 2009": "0001104659-10-003430", "Q1 2010": "0001104659-10-021955", "Q2 2010": "0001104659-10-038997",
       "Q3 2010": "0001104659-10-054164", "Q4 2010": "0001104659-11-002755", "Q1 2011": "0001104659-11-022260",
       "Q2 2011": "0001104659-11-040665", "Q3 2011": "0001104659-11-057549", "Q4 2011": "0001104659-12-004056",
       "Q1 2012": "0001104659-12-027600", "Q2 2012": "0001104659-12-051193", "Q3 2012": "0001104659-12-070464",
       "Q4 2012": "0001104659-13-004260", "Q1 2013": "0001104659-13-032690", "Q2 2013": "0001104659-13-056468",
       "Q3 2013": "0001104659-13-077472"}
OUT8K = {"2010-12-07": "0001104659-10-061473", "2011-12-06": "0001104659-11-067751", "2012-12-12": "0001104659-12-083422",
         "2013-12-17": "0001104659-13-090593"}
D, SID, RC, RCID, RP, RID, OP, OID = {}, {}, {}, {}, {}, {}, {}, {}
# chronological order of acceptance, so the ids run with the dates
EVENTS = sorted([(ROWS[a][1], "k", y, a) for y, a in TK.items()] + [(ROWS[a][1], "r", y, a) for y, a in RCK.items()] +
                [(ROWS[a][1], "p", q, a) for q, a in REL.items()] + [(ROWS[a][1], "o", d, a) for d, a in OUT8K.items()] +
                [(ROWS["0001104659-10-016723"][1], "m", None, "0001104659-10-016723"),
                 (ROWS["0001104659-10-035858"][1], "s", None, "0001104659-10-035858")])
for _, kind, key, acc in EVENTS:
    if kind == "k":
        D[key] = path(acc, "10-K__*.rows.txt")
        SID[key] = src(acc, f"3M Company FY{key} 10-K", f"history vintage FY{key}: Item 6, the statements of income and cash flows, "
                       "the business segments table, the dividend and repurchase paragraphs, Item 1 and Item 1A")
    elif kind == "r":
        RC[key] = path(acc, "EX-99*.rows.txt")
        RCID[key] = src(acc, f"3M 8-K updating the FY{key} 10-K (Item 8.01, exhibit 99: the annual report recast)",
                        {2009: "history vintage FY2009 recast: the 2010 product moves between business segments (segment sales only "
                               "change)",
                         2010: "history vintage FY2010 recast: the 2011 product moves between business segments (segment sales only "
                               "change)",
                         2012: "history vintage FY2012 recast: the 2013 realignment into five business segments and Puerto Rico in "
                               "the United States (segment sales only change)"}[key])
    elif kind == "p":
        RP[key] = path(acc, "EX-99*.rows.txt")
        RID[key] = src(acc, f"3M {key} earnings release (8-K Item 2.02, exhibit 99)",
                       f"the {key} print: the statement of income, the reconciliation of the company's figures excluding special items "
                       "where the release has one, the sales change analysis, the outlook")
    elif kind == "o":
        OP[key] = path(acc, "EX-99.2*.rows.txt" if key == "2013-12-17" else "EX-99*.rows.txt")
        OID[key] = src(acc, f"3M 8-K of {key} ({'Item 7.01, exhibits 99.1 and 99.2: the dividend declared and the outlook' if key == '2013-12-17' else 'Item 2.02, exhibit 99: the outlook announced for the institutional investor meeting'})",
                       "the first quarterly dividend of 2014 and the FY2014 outlook" if key == "2013-12-17" else
                       "an EPS guide in numbers and the next year's outlook")
    elif kind == "m":
        MED = path(acc, "EX-99*.rows.txt")
        MEDID = src(acc, "3M 8-K of 2010-03-26 (Item 8.01, exhibit 99: the Medicare Part D charge)",
                    "the one-time charge expected in the first quarter of 2010; no new EPS range (words)")
    else:
        Q2S = path(acc, "EX-99*.rows.txt")
        Q2SID = src(acc, "3M 8-K of 2010-06-28 (Items 2.02 and 7.01, exhibit 99: second quarter sales trends)",
                    "a sales range for the second quarter of 2010, in dollars only (display)")
DIV13 = path(OUT8K["2013-12-17"], "EX-99.1*.rows.txt")

# the 8-Ks that add nothing (read by their items and exhibits; none states a guided number): the segment reclassification supplements
# (Item 2.02 of 2010-04-07, 2011-04-07 and 2013-03-01: prior periods recast for the realigned segments, no guide), the officers,
# directors, plans and award letters (Items 5.02 and 5.07), the insider trading plans (Item 8.01, 2011-2013), the Cogent proposal
# (2010-08-30) and the Ceradyne agreement (2012-10-01), the credit agreements (Items 1.01 and 2.03), the debt offerings' exhibits
# (2011-09-08, 2011-09-29, 2012-06-26), the proxy statement correction (2012-04-17)
for acc, s in (("0001104659-10-018790", "this Current Report on Form 8-K includes supplemental unaudited reclassified business segment "
                                        "net sales and operating income information"),
               ("0001104659-11-019121", "this Current Report on Form 8-K includes supplemental unaudited reclassified business segment "
                                        "net sales and operating income information"),
               ("0001104659-13-016680", "This Current Report on Form 8-K includes supplemental unaudited historical business segment "
                                        "net sales and operating income information")):
    quote(path(acc, "EX-99*.rows.txt"), s)

# ── the history vintages: each year from the latest filing that reports it, the ten fiscal years to the latest one; EPS, net sales
# from each Item 6 (five years), diluted shares from each statement of income (three years), earlier years from the latest earlier
# vintage; EPS at the company's figure excluding special items where a filing on the same basis prints it (the ACN rule) ──
SI = r"(?i)^CONSOLIDATED STATEMENT OF INCOME"
EPS6 = r"(Net income before cumulative effect of accounting change attributable to 3M|Net income attributable to 3M) — diluted"


def item6(p, last):
    ns_, t1 = row(p, r"Net sales", r"Selected Financial Data\.")
    ep, t2 = row(p, EPS6, r"Selected Financial Data\.")
    return {last - i: ns_[i] for i in range(5)}, {last - i: ep[i] for i in range(5)}


def stmt(p, last):
    ns_, _ = row(p, r"Net sales", SI)
    sh_, _ = row(p, r"Weighted average 3M common shares outstanding — diluted", SI)
    ep_, _ = row(p, r"Earnings per share attributable to 3M common shareholders — diluted", SI)
    pt_, _ = row(p, r"Income before income taxes", SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    return {"ns": ns_, "sh": {last - i: sh_[i] for i in range(3)}, "eps": ep_, "pt": pt_, "tx": tx_}


I6, ST = {}, {}
for y in TK:
    I6[y] = item6(D[y], y)
    ST[y] = stmt(D[y], y)
    assert [I6[y][0][y - i] for i in range(3)] == ST[y]["ns"][:3] and I6[y][1][y] == ST[y]["eps"][0], y
for y in RCK:                                      # a recast changes segment figures only (asserted on the statement of income)
    s_ = stmt(RC[y], y)
    assert {k: v for k, v in s_.items()} == {k: v for k, v in ST[y].items()}, (y, "a recast changed a consolidated figure")
assert I6[2009][1] == {2009: 4.52, 2008: 4.89, 2007: 5.60, 2006: 5.06, 2005: 4.02}, I6[2009][1]
assert [I6[y][1][y] for y in (2010, 2011, 2012)] == [5.63, 5.96, 6.32]

# ── the prints ──
MONTH = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}


def recon(p, year, q, which):
    """The release's reconciliation row for the quarter of `year` ('gaap' or 'adj'): (operating income, net income, diluted EPS) of its
    three-month columns, or None if the release has no reconciliation for that quarter. A reconciliation of 'the three-months ended
    March 31, 2010 and 2009' (Q1 2010) carries both years, the earlier in its last three columns."""
    ls = lines(p)
    lab = r"Reported GAAP measure" if which == "gaap" else r"Adjusted Non-GAAP measure"
    for k, ln in enumerate(ls):
        if "reconciles the non-GAAP financial measures with the most directly comparable" not in ln:
            continue
        head = ln.split(". There were no special items")[0]    # the sentence that names the periods reconciled
        both = re.search(rf"three-months ended {MONTH[q]}, (\d{{4}}) and (\d{{4}})", head)
        one = re.search(rf"three-months (and \w+-months )?ended {MONTH[q]}, (\d{{4}})", head)
        if both and str(year) in both.groups():
            v, t = row(p, lab, "^" + re.escape(ln) + "$")
            return (v[:3] if both.group(1) == str(year) else v[3:6]), t
        if one and one.group(2) == str(year) and not both:
            v, t = row(p, lab, "^" + re.escape(ln) + "$")
            return v[:3], t
    return None, None


def sales_change(p, period=r"(?i)Three-months ended"):
    """Worldwide local-currency sales growth including acquisitions and the price contribution, from the first sales change analysis
    table by geographic area of the period (its last column). From Q1 2012 the table has no 'Local-currency sales' row: the measure is
    'Organic local-currency sales' plus 'Acquisitions' (the two rows the table states), the same definition."""
    ls = lines(p)
    k0 = next(k for k, ln in enumerate(ls) if "SALES CHANGE ANALYSIS" in ln)
    k0 = next(k for k in range(k0, len(ls)) if re.search(period, ls[k]))
    got, rows_ = {}, []
    for k in range(k0, k0 + 16):
        cs = cells(ls[k])
        for key, lab in (("price", r"Price"), ("lc", r"Local-currency sales"), ("org", r"Organic local-currency sales"),
                         ("acq", r"Acquisitions"), ("tot", r"Total sales change")):
            if key not in got and re.fullmatch(lab, cs[0]) and len(cs) > 2:
                got[key] = num(cs[-1])
                rows_.append(ls[k])
        if "tot" in got:
            break
    for r_ in rows_:
        CHECK.setdefault(p, []).append(r_)
    if "lc" in got:
        lc, how = got["lc"], "as stated"
    else:
        lc, how = round(got["org"] + got["acq"] + 0.0, 1), f"organic {got['org']:+.1f}% plus acquisitions {got['acq']:+.1f}%"
    return lc, got["price"], got["org"], how, rows_


QS = list(REL)
PRINTS = []
for i, q in enumerate(QS):
    p, sid = RP[q], RID[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"
    st_ns, t_ns = row(p, r"Net sales", SI)
    st_oi, t_oi = row(p, r"Operating income", SI)
    st_ep, t_ep = row(p, r"Earnings per share attributable to 3M common shareholders (—|–) diluted( \(a\))?", SI)
    st_sh, t_sh = row(p, r"Weighted average 3M common shares outstanding (—|–) diluted", SI)
    cur_g, cur_gt = recon(p, fy, qn, "gaap")
    cur_a, cur_at = recon(p, fy, qn, "adj")
    pri_g, pri_gt = recon(p, fy - 1, qn, "gaap")
    pri_a, pri_at = recon(p, fy - 1, qn, "adj")
    rows_ = [t_ns, t_oi, t_ep, t_sh] + [x for x in (cur_gt, cur_at, pri_gt, pri_at) if x]
    if cur_a:                                       # the company's figures excluding special items
        assert cur_g[0] == st_oi[0] and abs(cur_g[2] - st_ep[0]) < 1e-9, (q, "the reconciliation starts from the statement")
        oi, eps = cur_a[0], cur_a[2]
    else:                                           # no special item in the quarter: as reported
        oi, eps = st_oi[0], st_ep[0]
    if pri_a:
        assert pri_g[0] == st_oi[1] and abs(pri_g[2] - st_ep[1]) < 1e-9, (q, "the year-ago reconciliation starts from the statement")
        oi0, eps0 = pri_a[0], pri_a[2]
    else:
        oi0, eps0 = st_oi[1], st_ep[1]
    lc, price, org, how, srows = sales_change(p)
    rows_ += srows
    rev, rev0 = st_ns[0], st_ns[1]
    m, m0 = round(oi / rev * 100, 2), round(oi0 / rev0 * 100, 2)
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"],
           "raw": {"rev_m": rev, "rev_prior_m": rev0, "oi_m": oi, "oi_prior_m": oi0, "eps_q": eps, "eps_q_prior": eps0,
                   "oi_gaap_m": st_oi[0], "eps_gaap": st_ep[0], "dil_sh_m": st_sh[0], "lc_pct": lc, "price_pct": price},
           "sales_b": round(rev / 1000, 3), "sales_pct": pct1(rev0, rev), "lc_pct": lc, "price_pct": price,
           "op_margin": m, "op_margin_bp": round((m - m0) * 100, 1), "eps_q": eps, "eps_q_prior": eps0,
           "eps_pct": pct1(eps0, eps), "diluted_shares_m": st_sh[0], "rows": rows_, "next_print": nxt}
    notes = []
    if cur_a and (cur_a[0] != st_oi[0] or cur_a[2] != st_ep[0]):
        notes.append(f"the company's figures excluding special items: operating income ${oi:,.0f}M (GAAP ${st_oi[0]:,.0f}M), diluted "
                     f"EPS ${eps:.2f} (GAAP ${st_ep[0]:.2f})")
    else:
        notes.append(f"no special item in the quarter: operating income ${oi:,.0f}M and diluted EPS ${eps:.2f} as reported")
    notes.append(f"the year-ago quarter ${oi0:,.0f}M and ${eps0:.2f}" + (" excluding special items, as the release reconciles it"
                                                                         if pri_a and (pri_a[0] != pri_g[0] or pri_a[2] != pri_g[2])
                                                                         else " as reported (no special item in it)"))
    if how != "as stated":
        notes.append(f"local-currency sales including acquisitions: {how} (the table prints no total from Q1 2012)")
    pr_["note"] = "; ".join(notes)
    PRINTS.append(pr_)
P = {p_["quarter"]: p_ for p_ in PRINTS}
# spot checks against the releases' own statements (the text of each release states these figures)
assert (P["Q4 2009"]["eps_q"], P["Q4 2009"]["eps_q_prior"], P["Q4 2009"]["lc_pct"], P["Q4 2009"]["raw"]["oi_prior_m"]) == (1.30, 0.97, 6.4, 974)
assert (P["Q1 2010"]["eps_q"], P["Q1 2010"]["eps_q_prior"], P["Q1 2010"]["eps_gaap"] if False else P["Q1 2010"]["raw"]["eps_gaap"]) == (1.40, 0.81, 1.29)
assert (P["Q2 2010"]["eps_q"], P["Q2 2010"]["eps_q_prior"]) == (1.54, 1.20)
assert (P["Q3 2010"]["eps_q"], P["Q3 2010"]["eps_q_prior"]) == (1.53, 1.37)
assert (P["Q1 2011"]["eps_q"], P["Q1 2011"]["eps_q_prior"]) == (1.49, 1.40)
assert (P["Q4 2011"]["eps_q"], P["Q4 2011"]["lc_pct"], P["Q4 2011"]["price_pct"]) == (1.35, 5.6, 2.0)
assert (P["Q1 2012"]["eps_q"], P["Q1 2012"]["lc_pct"], P["Q1 2012"]["price_pct"]) == (1.59, 3.3, 1.7)
assert (P["Q4 2012"]["eps_q"], P["Q4 2012"]["lc_pct"]) == (1.41, 5.2)
assert (P["Q3 2013"]["lc_pct"], P["Q3 2013"]["price_pct"]) == (7.3, 1.0)
quote(RP["Q4 2009"], "3M (NYSE: MMM) today reported fourth-quarter earnings of $1.30 per share on sales of $6.1 billion")
quote(RP["Q1 2012"], "3M (NYSE: MMM) today reported record first-quarter sales of $7.5 billion")
quote(RP["Q4 2011"], "There were no special items for the three-months and twelve-months ended December 31, 2011, or for the "
      "three-months ended December 31, 2010.")

# a Q4 print's full-year actuals (the release's twelve-month columns): they extend the history until the 10-K (the rollover rule)
for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012"):
    p, fy = RP[q], int(q[3:])
    ns_, _ = row(p, r"Net sales", SI)
    oi_, _ = row(p, r"Operating income", SI)
    ep_, _ = row(p, r"Earnings per share attributable to 3M common shareholders (—|–) diluted( \(a\))?", SI)
    pt_, _ = row(p, r"Income before income taxes", SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    sh_, _ = row(p, r"Weighted average 3M common shares outstanding (—|–) diluted", SI)
    rows_ = []
    hit = [k for k, ln in enumerate(lines(p)) if "reconciles the non-GAAP financial measures with the most directly comparable" in ln
           and re.search(rf"twelve-months ended December 31, {fy}\.", ln)]
    if hit:
        ad_, adt = row(p, r"Adjusted Non-GAAP measure", "^" + re.escape(lines(p)[hit[0]]) + "$")
        g_, _ = row(p, r"Reported GAAP measure", "^" + re.escape(lines(p)[hit[0]]) + "$")
        assert g_[3] == oi_[2] and g_[5] == ep_[2]
        oi_y, eps_y, rows_ = ad_[3], ad_[5], [adt]
        nn = f"FY{fy % 100:02d} ${eps_y:.2f}, the {q} release's figure excluding special items (GAAP ${ep_[2]:.2f})"
    else:
        oi_y, eps_y = oi_[2], ep_[2]
        nn = f"FY{fy % 100:02d} ${eps_y:.2f} as reported (the {q} release lists no special item for the year)"
    lcy, _, orgy, howy, srows = sales_change(p, rf"(?i)Twelve-months ended December 31, {fy}$")
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_y, "revenue_usd_b": round(ns_[2] / 1000, 3),
        "diluted_shares_m": sh_[2], "op_margin": round(oi_y / ns_[2] * 100, 2), "pretax_margin": round(pt_[2] / ns_[2] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[2] / pt_[2], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[3], ns_[2]), "lc_growth": lcy, "normalization_note": nn, "rows": rows_ + srows,
        "op_margin_note": (f"FY{fy % 100:02d} operating income excluding special items on net sales ({P[q]['source']})" if hit else
                           f"FY{fy % 100:02d} operating income on net sales, as reported (no special item; {P[q]['source']})")}
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012")] == [4.69, 5.75, 5.96, 6.32]
assert [P[q]["fy_actual"]["lc_growth"] for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012")] == [-5.6, 14.4, 8.0, 3.4], \
    [P[q]["fy_actual"]["lc_growth"] for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012")]
quote(RP["Q4 2010"], "The twelve-months ended December 31, 2010 includes a one-time, non-cash income tax charge of $84 million, or 12 "
      "cents per diluted share, resulting from the March 2010 enactment of the Patient Protection and Affordable Care Act")

# ── the vintages ──
PUB = {**{k: v["published"] for k, v in old["sources"].items()}, **{k: v["published"] for k, v in SOURCES.items()}}
COMPANY = {2009: (4.69, RID["Q4 2009"], "the Q4 2009 release's $4.69 excluding special items (GAAP $4.52)"),
           2010: (5.75, RID["Q4 2010"], "the Q4 2010 release's $5.75 excluding the Medicare Part D-related charge (GAAP $5.63)")}
WHY_S = {y: quote(D[y], "3M is a diversified technology company with a global presence in the following businesses: " + {
    2009: "Industrial and Transportation; Health Care; Consumer and Office; Safety, Security and Protection Services; Display and "
          "Graphics; and Electro and Communications.",
    2010: "Industrial and Transportation; Health Care; Display and Graphics; Consumer and Office; Safety, Security and Protection "
          "Services; and Electro and Communications.",
    2011: "Industrial and Transportation; Health Care; Consumer and Office; Safety, Security and Protection Services; Display and "
          "Graphics; and Electro and Communications.",
    2012: "Industrial and Transportation; Health Care; Consumer and Office; Safety, Security and Protection Services; Display and "
          "Graphics; and Electro and Communications."}[y]) for y in TK}
WHY_R12 = quote(RC[2012], "3M is a diversified technology company with a global presence in the following businesses: Industrial; "
                "Safety and Graphics; Electronics and Energy; Health Care; and Consumer.")
RF = "Results are impacted by the effects of, and changes in, worldwide economic and capital markets conditions."
for p_ in list(D.values()) + list(RC.values()):
    quote(p_, RF)
    assert "cyclic" not in joined(p_).lower(), p_      # no 10-K of the period calls the business cyclical (DURABLE, the MU and CAT rule)
    assert "cloud" not in joined(p_).lower(), p_       # nor uses the word cloud (CLOUD, live 2012-10-30: no evidence)
DIVQ = {2009: quote(D[2009], "In February 2010, the Board of Directors increased the quarterly dividend on 3M common stock by 2.9 percent "
                    "to 52.5 cents per share, equivalent to an annual dividend of $2.10 per share."),
        2010: quote(D[2010], "In February 2011, the Board of Directors increased the quarterly dividend on 3M common stock by 4.8 percent "
                    "to 55 cents per share, equivalent to an annual dividend of $2.20 per share."),
        2011: quote(D[2011], "In February 2012, the Board of Directors increased the quarterly dividend on 3M common stock by 7.3 percent "
                    "to 59 cents per share, equivalent to an annual dividend of $2.36 per share."),
        2012: quote(D[2012], "In February 2013, the Board of Directors increased the quarterly dividend on 3M common stock by 7.6 percent "
                    "to 63.5 cents per share, equivalent to an annual dividend of $2.54 per share.")}
DIV_RATE = {2009: 0.525, 2010: 0.55, 2011: 0.59, 2012: 0.635}
BUY = {2009: " ".join([quote(D[2009], "In February 2009, 3M’s Board of Directors extended this share repurchase authorization until the "
                              "remaining amount is fully utilized."),
                        quote(D[2009], "As of December 31, 2009, approximately $2.6 billion remained available for repurchase.")]),
       2010: " ".join([quote(D[2010], "In February 2011, 3M’s Board of Directors authorized the repurchase of up to $7.0 billion of "
                              "3M’s outstanding common stock, replacing the Company’s existing repurchase program."),
                        quote(D[2010], "The Company repurchased $854 million of 3M common stock in 2010.")]),
       2011: " ".join([quote(D[2011], "In 2011, the Company purchased $2.701 billion of treasury stock") + ".",
                        quote(D[2011], "As of December 31, 2011, approximately $4.6 billion of 3M common stock remained available for "
                              "repurchase under the current authorization.")]),
       2012: " ".join([quote(D[2012], "In February 2013, 3M’s Board of Directors authorized the repurchase of up to $7.5 billion of 3M’s "
                              "outstanding common stock, which replaced the Company’s previous repurchase program."),
                        quote(D[2012], "In 2012, the Company purchased $2.204 billion of treasury stock") + "."])}


def groups(p):
    """Each segment's net sales of the vintage's last year and their growth, from the MD&A's Business Segments table."""
    ls = lines(p)
    k0 = next(k for k, ln in enumerate(ls) if ln.strip() == "Business Segments" and re.match(r"Industrial( and Transportation)? \|",
                                                                                              ls[k + 1]))
    out = []
    k = k0 + 1
    while not ls[k].startswith("Total Company"):
        cs = cells(ls[k])
        if not re.match(r"(Corporate|Elimination)", cs[0]):
            out.append([cs[0], round(num(cs[1]) / 1000, 3), round(num(cs[-2]), 1)])
        CHECK.setdefault(p, []).append(ls[k])
        k += 1
    return out


prev = old["history_vintages"][-1]
assert prev["published"] == "2009-05-13" and prev["recast"]
PREV_NORM = prev["normalization"].split(": ", 1)[1].rsplit("; the other years as reported", 1)[0].split("; FY")
PREV_NORM = [x if x.startswith("FY") else "FY" + x for x in PREV_NORM]
assert [x[:4] for x in PREV_NORM] == ["FY99", "FY00", "FY01", "FY05", "FY06", "FY07", "FY08"], PREV_NORM
VINT = []
for y, rec in ((2009, False), (2009, True), (2010, False), (2010, True), (2011, False), (2012, False), (2012, True)):
    sid = RCID[y] if rec else SID[y]
    p = RC[y] if rec else D[y]
    pub_k = SOURCES[SID[y]]["published"]
    base = VINT[-1] if VINT else prev
    eps, eps_pub, eps_src, rev, sh, sh_pub = {}, {}, {}, {}, {}, {}
    ns6, ep6 = I6[y]
    for yy in range(y - 9, y + 1):
        k = str(yy)
        if yy in COMPANY:
            eps[k], eps_src[k] = COMPANY[yy][0], COMPANY[yy][1]
        elif yy in ep6 and k not in prev["eps_normalized"] or (yy in ep6 and yy >= 2009):
            eps[k], eps_src[k] = ep6[yy], SID[y]
        else:                                        # the latest earlier vintage's figure (company figures where it has them)
            eps[k], eps_src[k] = base["eps_normalized"][k], base["eps_sources"][k]
        eps_pub[k] = PUB[eps_src[k]]
        rev[k] = round(ns6[yy] / 1000, 3) if yy in ns6 else base["revenue_usd_b"][k]
        if yy in ST[y]["sh"]:
            sh[k], sh_pub[k] = ST[y]["sh"][yy], pub_k
        else:
            sh[k], sh_pub[k] = base["diluted_shares_m"][k], base["shares_published"][k]
    # every GAAP year this 10-K's Item 6 prints that the history holds at the company's figure is the company's (listed above), and
    # every other year of Item 6 equals the history's figure (no restatement of 2005-2008 beyond the FY2008 recast's)
    for yy, v_ in ep6.items():
        if yy not in COMPANY and str(yy) in base["eps_normalized"] and base["eps_sources"][str(yy)] not in ("MM13", "MM17", "MM21"):
            assert v_ == base["eps_normalized"][str(yy)], (y, yy, v_)
    ocf, _ = row(D[y], r"Net cash provided by operating activities", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(D[y], r"Purchases of property, plant and equipment \(PP&E\)", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    st = ST[y]
    fa = P[f"Q4 {y}"]["fy_actual"]
    srcs = [sid] + sorted({s for s in list(eps_src.values()) + ([SID[y]] if rec else []) if s != sid},
                          key=lambda s: int(s[2:]))
    v = {"published": SOURCES[sid]["published"], "sources": srcs, "company": "3M Company", "exchange": "NYSE",
         "business_line": ("Diversified technology and manufacturing: industrial, safety and graphics, electronics and energy, health "
                           "care, consumer" if (y, rec) == (2012, True) else prev["business_line"]),
         "fiscal_year_ends": {k: f"{k}-12-31" for k in eps},
         "eps_normalized": eps, "eps_published": eps_pub, "eps_sources": eps_src,
         "normalization": "diluted EPS before the extraordinary item and cumulative effects, the company's figure excluding special "
                          "(non-recurring) items where a filing prints it: " + "; ".join(
                              [x for x in PREV_NORM if 1900 + int(x[2:4]) + (100 if int(x[2:4]) < 50 else 0) >= y - 9] +
                              [f"FY{yy % 100:02d} {COMPANY[yy][2]}" for yy in sorted(COMPANY) if yy <= y]) +
                          "; the other years as reported",
         "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_published": sh_pub,
         "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": fa["op_margin"],
         "prev_fy_op_margin_note": fa["op_margin_note"],
         "prev_fy_pretax_margin": round(st["pt"][0] / st["ns"][0] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
         "tax_rate": round(st["tx"][0] / st["pt"][0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(st["ns"][1], st["ns"][0]), "prev_fy_lc_growth": fa["lc_growth"],
         "dividend_annual": round(DIV_RATE[y] * 4, 2), "dividend_note": f"${DIV_RATE[y]:.3f} a quarter: '{DIVQ[y]}' ({SID[y]})".replace(
             f"${DIV_RATE[y]:.3f}", f"${DIV_RATE[y]:.2f}" if round(DIV_RATE[y], 2) == DIV_RATE[y] else f"${DIV_RATE[y]:.3f}"),
         "groups": groups(p), "groups_basis": f"{y} net sales by business segment" + (" as recast" if rec else ""),
         "why": (f"'{WHY_R12 if (y, rec) == (2012, True) else WHY_S[y]}' The first risk factor: '{RF}' No 3M 10-K of FY2006-FY{y} calls "
                 "the business cyclical"),
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUY[y].replace("’", "'"),
         "pe_window_start": None, "recast": rec,
         "cloud_note": f"no 3M 10-K of FY2006-FY{y} uses the word cloud"}
    if rec:
        v["recast_note"] = {2009: "the 2010 product moves between business segments: segment net sales recast, every consolidated figure "
                                  "unchanged",
                            2010: "the 2011 product moves between business segments: segment net sales recast, every consolidated figure "
                                  "unchanged",
                            2012: "the 2013 realignment into five business segments (and Puerto Rico in the United States): segment net "
                                  "sales recast, every consolidated figure unchanged"}[y]
    assert fa["revenue_usd_b"] == rev[str(y)] and fa["diluted_shares_m"] == sh[str(y)] and fa["eps_normalized"] == eps[str(y)], y
    VINT.append(v)
assert VINT[0]["eps_normalized"] == {"2000": 4.68, "2001": 4.36, "2002": 2.32, "2003": 2.88, "2004": 3.55, "2005": 4.12, "2006": 4.49,
                                     "2007": 4.98, "2008": 5.17, "2009": 4.69}, VINT[0]["eps_normalized"]
assert VINT[-1]["eps_normalized"] == {"2003": 2.88, "2004": 3.55, "2005": 4.12, "2006": 4.49, "2007": 4.98, "2008": 5.17, "2009": 4.69,
                                      "2010": 5.75, "2011": 5.96, "2012": 6.32}, VINT[-1]["eps_normalized"]

# ── guides (current fiscal year) ──
G = []


def guide(fy, doc, sid, p, quotes, **kw):
    g = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    g.update(kw)
    G.append(g)


OLD_OP = glob.glob(os.path.join(SP, "*", "0001104659-09-068936", "EX-99*.rows.txt"))[0]
guide(2010, "8-K of 2009-12-08", "MM29", OLD_OP,
      ["The company anticipates sales of $24.5 billion to $25.5 billion, with organic sales volumes growing 5 to 7 percent and currency "
       "effects adding 2 to 3 percent to sales for the year.",
       "3M also expects that 2010 earnings will be between $4.85 and $5.00 per share."],
      eps_guide=[4.85, 5.00], eps_guide_note="as published", rev_guide_usd_b=[24.5, 25.5], volume_guide=[5, 7], fx_guide=[2, 3])
guide(2010, "Q4 2009 release", RID["Q4 2009"], RP["Q4 2009"],
      ["3M increased its 2010 GAAP per-share earnings expectations to a range of $4.90 to $5.10 versus a prior expected range of $4.85 "
       "to $5.00. The company expects organic sales volumes to grow 5 to 7 percent and currency effects to add 1 to 2 percent to sales "
       "for the year."],
      eps_guide=[4.90, 5.10], eps_guide_note="GAAP", volume_guide=[5, 7], fx_guide=[1, 2])
guide(2010, "8-K of 2010-03-26", MEDID, MED,
      ["it expects to record a one-time non-cash charge of $85 to $90 million after tax, or approximately 12 cents per share, in the "
       "first quarter of 2010",
       "The company’s 2010 GAAP earnings expectations, as provided in 3M’s Form 8-K dated January 28, 2010, were based on tax law in "
       "effect as of that date and therefore did not include the impact of the Act."],
      eps_words="the January range excludes the expected one-time Medicare Part D charge of about 12 cents (no new range)")
guide(2010, "Q1 2010 release", RID["Q1 2010"], RP["Q1 2010"],
      ["The company now expects organic sales volumes to grow 10 to 12 percent versus a prior expected range of 5 to 7 percent. "
       "Operating income margins, previously anticipated to be in the range of 21 to 22 percent, are now expected to exceed 22 percent "
       "for the year. Finally, the company expects that per-share earnings will be in the range of $5.40 to $5.60, excluding the "
       "Medicare Part D-related charge, versus a prior expected range of $4.90 to $5.10."],
      eps_guide=[5.40, 5.60], eps_guide_note="excluding the Medicare Part D-related charge", volume_guide=[10, 12],
      op_margin_bound="to exceed 22 percent")
guide(2010, "8-K of 2010-06-28", Q2SID, Q2S,
      ["second quarter 2010 sales are projected to be in the range of $6.6 billion to $6.75 billion, reflecting an estimated 16 to 18 "
       "percent growth in organic sales volumes versus the second quarter of 2009."],
      q_sales_note="Q2 2010 sales $6.6-6.75 billion, in dollars only (the ACN FY08 rule: no local-currency quarter guide; display)")
guide(2010, "Q2 2010 release", RID["Q2 2010"], RP["Q2 2010"],
      ["The company now expects organic sales volumes to grow 13 to 15 percent versus a prior expected range of 10 to 12 percent. "
       "Operating income margins, previously anticipated to exceed 22 percent, are now expected to exceed 22.5 percent for the year. "
       "Finally, the company expects that per-share earnings will be in the range of $5.65 to $5.80, excluding the Medicare Part "
       "D-related charge recorded in the first quarter of this year, versus a prior expected range of $5.40 to $5.60."],
      eps_guide=[5.65, 5.80], eps_guide_note="excluding the Medicare Part D-related charge", volume_guide=[13, 15],
      op_margin_bound="to exceed 22.5 percent")
guide(2010, "Q3 2010 release", RID["Q3 2010"], RP["Q3 2010"],
      ["The company expects that full-year organic sales volume growth will be in the range of 13.5 to 14 percent and that operating "
       "margins will equal approximately 22.5 percent for the year.",
       "The company also expects that full-year earnings per share, excluding the Medicare Part D-related charge recorded in the first "
       "quarter of this year, will be in the range of $5.70 to $5.74.",
       "GAAP earnings are expected to be in the range of $5.59 to $5.63 per share for 2010 in total."],
      eps_guide=[5.70, 5.74], eps_guide_note="excluding the Medicare Part D-related charge; $5.59-5.63 GAAP", volume_guide=[13.5, 14],
      op_margin_guide=[22.5, 22.5], op_margin_note="approximately 22.5 percent")
guide(2010, "8-K of 2010-12-07", OID["2010-12-07"], OP["2010-12-07"],
      ["The company continues to expect 2010 earnings per share to be in the range of $5.59 to $5.63 per share, or $5.70 to $5.74 per "
       "share excluding the Medicare Part D-related charge recorded in the first quarter of 2010."],
      eps_guide=[5.70, 5.74], eps_guide_note="excluding the Medicare Part D-related charge; $5.59-5.63 GAAP")
guide(2011, "8-K of 2010-12-07", OID["2010-12-07"], OP["2010-12-07"],
      ["The company anticipates sales of $29 billion to $30.5 billion, with organic sales volumes growing 5.5 to 7.5 percent, currency "
       "effects adding 1 to 2 percent and acquisitions adding 4 to 6 percent to sales for the year.",
       "3M also expects that 2011 earnings will be between $5.90 and $6.10 per share, which includes a $0.27 per share year-on-year "
       "increase in pension expense."],
      eps_guide=[5.90, 6.10], eps_guide_note="as published, with the pension expense increase (a recurring cost: the figure without it "
      "is shown only)", rev_guide_usd_b=[29.0, 30.5], volume_guide=[5.5, 7.5], fx_guide=[1, 2], acq_guide=[4, 6])
guide(2011, "Q4 2010 release", RID["Q4 2010"], RP["Q4 2010"],
      ["3M increased its 2011 earnings expectation to a range of $5.95 to $6.20 per share versus a prior expectation of $5.90 to $6.10.",
       "The company also expects double-digit sales growth in 2011, with organic sales volume growing 5.5 to 7.5 percent, currency "
       "effects adding 1 to 2 percent and acquisitions adding 4 to 6 percent to sales for the year."],
      eps_guide=[5.95, 6.20], eps_guide_note="as published, with the pension and postretirement expense increase", volume_guide=[5.5, 7.5],
      fx_guide=[1, 2], acq_guide=[4, 6], rev_words="double-digit sales growth")
guide(2011, "Q1 2011 release", RID["Q1 2011"], RP["Q1 2011"],
      ["The company now expects full-year earnings will be in the range of $6.05 to $6.25 per share versus a prior expectation of $5.95 "
       "to $6.20 per share.",
       "The company also updated its expectation for organic sales volume growth to a range of 6.0 to 7.5 percent versus a prior range "
       "of 5.5 to 7.5 percent. 3M expects that currency effects will add 2 to 3 percent to sales for the year and acquisitions will add "
       "another 4 to 6 percent."],
      eps_guide=[6.05, 6.25], eps_guide_note="as published, with the pension and postretirement expense increase", volume_guide=[6.0, 7.5],
      fx_guide=[2, 3], acq_guide=[4, 6])
guide(2011, "Q2 2011 release", RID["Q2 2011"], RP["Q2 2011"],
      ["3M refined its previous guidance and now expects that 2011 full-year earnings will be in the range of $6.10 to $6.25 per share "
       "versus a prior expectation of $6.05 to $6.25 per share.",
       "The company affirmed its expectation for full-year organic sales volume growth in the range of 6.0 to 7.5 percent. 3M expects "
       "that currency effects will add 3.5 to 4.5 percent to sales for the year and acquisitions will add another 3 to 4 percent."],
      eps_guide=[6.10, 6.25], eps_guide_note="as published, with the pension and postretirement expense increase", volume_guide=[6.0, 7.5],
      fx_guide=[3.5, 4.5], acq_guide=[3, 4])
guide(2011, "Q3 2011 release", RID["Q3 2011"], RP["Q3 2011"],
      ["The company now expects earnings to be in the range of $5.85 to $5.95 per share versus a prior expected range of $6.10 to $6.25.",
       "3M also expects full-year organic sales volume growth of 3 to 4 percent versus a prior expected range of 6 to 7.5 percent. The "
       "company now expects that currency effects will add 3 to 3.5 percent to sales for the year and acquisitions will add another 3 to "
       "3.5 percent."],
      eps_guide=[5.85, 5.95], eps_guide_note="as published, with the pension and postretirement expense increase", volume_guide=[3, 4],
      fx_guide=[3, 3.5], acq_guide=[3, 3.5])
guide(2011, "8-K of 2011-12-06", OID["2011-12-06"], OP["2011-12-06"],
      ["3M (NYSE: MMM) will affirm its 2011 earnings-per-share expectation of $5.85 to $5.95"],
      eps_guide=[5.85, 5.95], eps_guide_note="as published, affirmed")
guide(2012, "8-K of 2011-12-06", OID["2011-12-06"], OP["2011-12-06"],
      ["The company anticipates 2012 sales of $30.2 billion to $31.5 billion, operating margins of 21 percent to 22.5 percent and "
       "earnings of $6.25 to $6.50 per share."],
      eps_guide=[6.25, 6.50], eps_guide_note="as published", rev_guide_usd_b=[30.2, 31.5], op_margin_guide=[21.0, 22.5])
guide(2012, "Q4 2011 release", RID["Q4 2011"], RP["Q4 2011"],
      ["3M affirmed its 2012 full-year performance expectations. The company expects earnings to be in the range of $6.25 to $6.50 per "
       "share with organic sales volume growth of 2 to 5 percent. Operating income margins are expected to be between 21 and 22.5 "
       "percent for the year."],
      eps_guide=[6.25, 6.50], eps_guide_note="as published", volume_guide=[2, 5], op_margin_guide=[21.0, 22.5])
guide(2012, "Q1 2012 release", RID["Q1 2012"], RP["Q1 2012"],
      ["The company now expects full-year earnings to be in the range of $6.35 to $6.50 per share versus a previous expected range of "
       "$6.25 to $6.50 per share. 3M continues to expect organic sales volume growth of 2 to 5 percent, and operating income margins in "
       "the range of 21.0 to 22.5 percent for the year."],
      eps_guide=[6.35, 6.50], eps_guide_note="as published", volume_guide=[2, 5], op_margin_guide=[21.0, 22.5])
guide(2012, "Q2 2012 release", RID["Q2 2012"], RP["Q2 2012"],
      ["Looking ahead, 3M maintained its full-year 2012 earnings expectations of $6.35 to $6.50 per share. The company anticipates "
       "full-year organic local-currency sales growth of 2 to 5 percent and that foreign currency translation will reduce sales by "
       "approximately 3 percent for the year. 3M expects operating income margins in the range of 21.5 to 22.5 percent for the year."],
      eps_guide=[6.35, 6.50], eps_guide_note="as published", rev_guide_lc=[2, 5],
      rev_note="organic local-currency sales growth, excluding acquisitions", fx_guide=[-3, -3], op_margin_guide=[21.5, 22.5])
guide(2012, "Q3 2012 release", RID["Q3 2012"], RP["Q3 2012"],
      ["Reflecting current economic realities, the company now expects full-year earnings to be in the range of $6.27 to $6.35 per "
       "share, including $0.03 per share of anticipated acquisition-related costs. 3M previously expected a range of $6.35 to $6.50 per "
       "share, which did not include acquisition-related costs. The company anticipates full-year organic local-currency sales growth of "
       "2 to 2.5 percent and that currency translation will reduce sales by approximately 2.5 percent for the year. 3M expects that "
       "full-year operating income margins will be in the range of 21.5 to 22 percent."],
      eps_guide=[6.27, 6.35], eps_guide_note="as published, with $0.03 of anticipated acquisition-related costs; no range without them",
      rev_guide_lc=[2, 2.5], rev_note="organic local-currency sales growth, excluding acquisitions", fx_guide=[-2.5, -2.5],
      op_margin_guide=[21.5, 22.0])
guide(2012, "8-K of 2012-12-12", OID["2012-12-12"], OP["2012-12-12"],
      ["3M (NYSE: MMM) today will affirm its 2012 earnings-per-share target of $6.27 to $6.35"],
      eps_guide=[6.27, 6.35], eps_guide_note="as published, affirmed")
guide(2013, "8-K of 2012-12-12", OID["2012-12-12"], OP["2012-12-12"],
      ["3M anticipates 2013 earnings to be in the range of $6.70 to $6.95 per share with organic local-currency sales growth of 2 to 5 "
       "percent for the year."],
      eps_guide=[6.70, 6.95], eps_guide_note="as published", rev_guide_lc=[2, 5],
      rev_note="organic local-currency sales growth, excluding acquisitions")
guide(2013, "Q4 2012 release", RID["Q4 2012"], RP["Q4 2012"],
      ["3M affirmed its 2013 full-year performance expectations. The company anticipates 2013 earnings to be in the range of $6.70 to "
       "$6.95 per share with organic local-currency sales growth of 2 to 5 percent."],
      eps_guide=[6.70, 6.95], eps_guide_note="as published", rev_guide_lc=[2, 5],
      rev_note="organic local-currency sales growth, excluding acquisitions")
guide(2013, "Q1 2013 release", RID["Q1 2013"], RP["Q1 2013"],
      ["3M anticipates 2013 earnings to be in the range of $6.60 to $6.85 per share versus a previous expected range of $6.70 to $6.95 "
       "per share. The company continues to forecast organic local-currency sales growth of 2 to 5 percent for the year. Foreign "
       "currency translation is expected to reduce full-year sales by approximately 1.5 percent."],
      eps_guide=[6.60, 6.85], eps_guide_note="as published", rev_guide_lc=[2, 5],
      rev_note="organic local-currency sales growth, excluding acquisitions", fx_guide=[-1.5, -1.5])
guide(2013, "Q2 2013 release", RID["Q2 2013"], RP["Q2 2013"],
      ["3M reiterated its 2013 full-year performance expectations. The company anticipates 2013 earnings to be in the range of $6.60 to "
       "$6.85 per share with organic local-currency sales growth of 2 to 5 percent."],
      eps_guide=[6.60, 6.85], eps_guide_note="as published", rev_guide_lc=[2, 5],
      rev_note="organic local-currency sales growth, excluding acquisitions")
guide(2013, "Q3 2013 release", RID["Q3 2013"], RP["Q3 2013"],
      ["The company anticipates 2013 earnings to be in the range of $6.65 to $6.75 per share versus a previous expectation of $6.60 to "
       "$6.85 per share. 3M expects full year organic local-currency sales growth of 3 to 4 percent versus a previous expectation of 2 to "
       "5 percent."],
      eps_guide=[6.65, 6.75], eps_guide_note="as published", rev_guide_lc=[3, 4],
      rev_note="organic local-currency sales growth, excluding acquisitions")
guide(2014, "8-K of 2013-12-17", OID["2013-12-17"], OP["2013-12-17"],
      ["For 2014, 3M anticipates earnings to be in the range of $7.30 to $7.55 per share with organic local currency sales growth of 3 "
       "to 6 percent."],
      eps_guide=[7.30, 7.55], eps_guide_note="as published", rev_guide_lc=[3, 6],
      rev_note="organic local-currency sales growth, excluding acquisitions")
for g in G:                                        # each fiscal year's guides in order of publication
    assert all(a["published"] <= b["published"] for a, b in zip([x for x in G if x["fy"] == g["fy"]],
                                                                  [x for x in G if x["fy"] == g["fy"]][1:])), g["fy"]

# ── the dividend declared outside a 10-K (the OKE rule: each rate from the filing that first states it) ──
DIVS = [{"published": PUB[OID["2013-12-17"]], "source": OID["2013-12-17"], "quarterly": 0.855,
         # the quote stops before the quarter it names, a later year (the text-only rule of retro_tool's year check; MMM 2008-2009)
         "quote": quote(DIV13, "The board of directors of 3M (NYSE:MMM) today declared a dividend on the company’s common stock of 85.5 "
                               "cents per share"),
         "note": "$0.855 a quarter, declared for the next quarter (a 35 percent increase over the quarterly rate paid in the year)"}]
quote(DIV13, "a 35 percent increase over the quarterly dividend paid in 2013")

# ── assemble, asserting every earlier fact is unchanged ──
for k in ("sources", "splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events", "rule_t"):
    assert f[k] == old[k]
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["_doc"] = old["_doc"].replace("for the 2008-2009 retrospective, generated by retro/generators/mmm/gen_mmm.py",
                                "for the 2008-2013 retrospective, generated by retro/generators/mmm/gen_mmm.py (2008-2009) and "
                                "gen_mmm_1013.py (2010-2013)")
assert f["_doc"] != old["_doc"]
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "MMM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_mmm_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividend; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for p_ in PRINTS:
    print(f"  {p_['quarter']} {p_['published']} lc {p_['lc_pct']:+.1f} price {p_['price_pct']:+.1f} sales {p_['sales_pct']:+.1f} "
          f"eps {p_['eps_q']:.2f}/{p_['eps_q_prior']:.2f} ({p_['eps_pct']:+.1f}) om {p_['op_margin']:.2f} ({p_['op_margin_bp']:+.0f}bp)")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} recast={v['recast']} eps {v['eps_normalized']}")
