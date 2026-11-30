#!/usr/bin/env python3
"""Extend retro/facts/MMM.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_mmm.py and gen_mmm_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 66740 <dir>
    python3 retro/tools/edgar.py fetch 66740 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/mmm/gen_mmm_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/MMM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mmm_1417.json

--facts-in is the 2008-2013 sheet gen_mmm.py and gen_mmm_1013.py write (default: retro/facts/MMM.json, which must then hold
2008-2013 only). What the batch reads and decides is in retro/README.md, "MMM 2014-2017".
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
CIK = 66740
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MMM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "MMM.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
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

# ── sources: the 10-Ks (FY2013-FY2016), the 8-Ks updating them (segment recasts), the sixteen releases (Q4 2013-Q3 2017), the outlook
# 8-Ks (December 2014-2017, the investor meeting of March 2016), the two acquisition 8-Ks that speak to the FY2015 guide and the
# dividend declared in December 2014 ──
TK = {2013: "0001104659-14-009773", 2014: "0001104659-15-009560", 2015: "0001558370-16-003162", 2016: "0001558370-17-000479"}
RCK = {2013: "0001104659-14-039325", 2015: "0001558370-16-006059", 2016: "0001558370-17-003500"}
REL = {"Q4 2013": "0001104659-14-005042", "Q1 2014": "0001104659-14-029727", "Q2 2014": "0001104659-14-053127",
       "Q3 2014": "0001104659-14-073202", "Q4 2014": "0001104659-15-004598", "Q1 2015": "0001104659-15-029530",
       "Q2 2015": "0001104659-15-052731", "Q3 2015": "0001104659-15-072044", "Q4 2015": "0001104659-16-091334",
       "Q1 2016": "0001104659-16-113961", "Q2 2016": "0001104659-16-134253", "Q3 2016": "0001104659-16-151786",
       "Q4 2016": "0001104659-17-003686", "Q1 2017": "0001104659-17-025639", "Q2 2017": "0001104659-17-046666",
       "Q3 2017": "0001104659-17-063455"}
OUT8K = {"2014-12-16": "0001104659-14-086883", "2015-12-15": "0001104659-15-084790", "2016-03-29": "0001104659-16-108099",
         "2016-12-13": "0001104659-16-161775", "2017-12-12": "0001104659-17-072834"}
ACQ8K = {"2015-08-04": "0001104659-15-055789", "2015-08-26": "0001104659-15-061821"}
D, SID, RC, RCID, RP, RID, OP, OID, AP, AID = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
EVENTS = sorted([(ROWS[a][1], "k", y, a) for y, a in TK.items()] + [(ROWS[a][1], "r", y, a) for y, a in RCK.items()] +
                [(ROWS[a][1], "p", q, a) for q, a in REL.items()] + [(ROWS[a][1], "o", d, a) for d, a in OUT8K.items()] +
                [(ROWS[a][1], "a", d, a) for d, a in ACQ8K.items()])
for _, kind, key, acc in EVENTS:
    if kind == "k":
        D[key] = path(acc, "10-K__*.rows.txt")
        SID[key] = src(acc, f"3M Company FY{key} 10-K", f"history vintage FY{key}: Item 6, the statements of income and cash flows, "
                       "the business segments table, the dividend and repurchase paragraphs, Item 1 and Item 1A")
    elif kind == "r":
        RC[key] = path(acc, "EX-99*.rows.txt")
        RCID[key] = src(acc, f"3M 8-K updating the FY{key} 10-K (Item 8.01, exhibit 99: the annual report recast)",
                        {2013: "history vintage FY2013 recast: the 2014 product line transfer between business segments (segment "
                               "sales only change)",
                         2015: "history vintage FY2015 recast: the 2016 electronic bonding product lines divided between two business "
                               "segments (segment sales only change)",
                         2016: "history vintage FY2016 recast: the 2017 product line realignment and dual credit reporting change "
                               "(segment sales only change)"}[key])
    elif kind == "p":
        RP[key] = path(acc, "EX-99*.rows.txt")
        RID[key] = src(acc, f"3M {key} earnings release (8-K Item 2.02, exhibit 99)",
                       f"the {key} print: the statement of income, the special items the release states, the sales change "
                       "analysis, the outlook")
    elif kind == "o":
        OP[key] = path(acc, "EX-99.2*.rows.txt" if key == "2014-12-16" else "EX-99*.rows.txt")
        OID[key] = src(acc, f"3M 8-K of {key} (Item 7.01, " + ("exhibits 99.1 and 99.2: the dividend declared and the outlook"
                                                               if key == "2014-12-16" else
                                                               "exhibit 99: the outlook announced for the investor meeting") + ")",
                       "the first quarterly dividend of 2015 and the FY2015 outlook" if key == "2014-12-16" else
                       "the FY2016 EPS and organic local-currency sales guide reaffirmed (the five-year objectives: display)"
                       if key == "2016-03-29" else "the current year's outlook and the next year's")
    else:
        AP[key] = path(acc, "EX-99*.rows.txt")
        AID[key] = src(acc, f"3M 8-K of {key} (Items 7.01 and 8.01, exhibit 99.1: an acquisition completed)",
                       "the FY2015 EPS guide's treatment of the acquisitions (words)" if key == "2015-08-04" else
                       "the FY2015 GAAP EPS range including the closed acquisitions")
DIV14 = path(OUT8K["2014-12-16"], "EX-99.1*.rows.txt")

# the 8-Ks that add nothing (read by their items and exhibits; none states a guided number for the year): the segment
# reclassification supplements (Item 2.02 of 2014-03-05, 2016-03-15 and 2017-03-09: prior periods recast, no guide), the Polypore
# and Capital Safety agreements (2015-02-23, 2015-06-24: an acquisition's estimated first-year EPS effect, no range), the Health
# Information Systems review and decision (2015-09-10, 2016-02-03), the CFO appointment (2014-06-09), officers, directors, plans and
# votes (Items 5.02, 5.03, 5.07), the insider trading plans (Item 8.01), the credit agreements (Items 1.01 and 2.03), the debt
# offerings' exhibits and the 2017 tender offers (2017-09-21, 2017-10-06)
for acc, s in (("0001104659-14-016372", "This Current Report on Form 8-K includes supplemental unaudited historical business segment "
                                        "net sales and operating income information"),
               ("0001558370-16-004144", "This Current Report on Form 8-K includes supplemental unaudited historical business segment "
                                        "net sales and operating income information"),
               ("0001558370-17-001519", "This Current Report on Form 8-K includes supplemental unaudited historical business segment "
                                        "net sales and operating income information")):
    quote(path(acc, "EX-99*.rows.txt"), s)
quote(path("0001104659-15-012994", "EX-99.1*.rows.txt"), "On a GAAP reported basis, 3M estimates the acquisition to be $0.03 dilutive "
      "to earnings in the first 12 months following completion of the transaction.")
quote(path("0000903423-15-000399", "EX-99.1*.rows.txt"), "On a GAAP reported basis, 3M estimates the acquisition to be $0.04 dilutive "
      "to earnings in the first 12 months following completion of the transaction.")

# ── the history vintages: each year from the latest filing that reports it, the ten fiscal years to the latest one; EPS, net sales
# from each Item 6 (five years), diluted shares from each statement of income (three years), earlier years from the latest earlier
# vintage; EPS at the company's figure excluding special items where a filing on the same basis prints it (the ACN rule) ──
SI = r"(?i)^CONSOLIDATED STATEMENT OF INCOME"
EPS6 = r"Net income attributable to 3M — diluted"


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
    assert stmt(RC[y], y) == ST[y], (y, "a recast changed a consolidated figure")
assert [I6[y][1][y] for y in TK] == [6.72, 7.49, 7.58, 8.16]

# ── the prints ──
MONTH = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}


def sales_change(p, period=r"(?i)Three[- ]months ended"):
    """Worldwide local-currency sales growth including acquisitions and the price contribution, from the first sales change analysis
    table by geographic area of the period (its last column). The tables print no 'Local-currency sales' row (from Q1 2012): the
    measure is 'Organic local-currency sales' plus 'Acquisitions' (the two rows the table states), the same definition; a table with
    no 'Acquisitions' row (Q1 2017 on) has none, so the measure is the organic row."""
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
    assert "lc" not in got
    if "acq" in got:
        lc, how = round(got["org"] + got["acq"] + 0.0, 1), f"organic {got['org']:+.1f}% plus acquisitions {got['acq']:+.1f}%"
    else:
        lc, how = got["org"], f"organic {got['org']:+.1f}% (the table has no acquisitions row)"
    return lc, got["price"], got["org"], how, rows_


QS = list(REL)
EPSROW = r"Earnings per share attributable to 3M common shareholders (—|–) diluted( \(a\))?"
SHROW = r"Weighted average 3M common shares outstanding (—|–) diluted"
# the one special item a release of the range states with a per-share figure excluding it: the Q4 2015 restructuring (the release
# prints the quarter's EPS, operating margin and the pre-tax charge excluding it; the year's EPS growth only, not the year's EPS)
R15 = RP["Q4 2015"]
Q415 = {"eps": 1.80, "charge_m": 114,
        "quotes": [quote(R15, "During the fourth quarter the company incurred a pre-tax charge of $114 million ($88 million after-tax), "
                              "or $0.14 per share, related to the corporate restructuring it announced in October."),
                   quote(R15, "Excluding restructuring, fourth-quarter earnings were $1.80 per share, a decrease of 0.6 percent versus "
                              "the prior year."),
                   quote(R15, "Excluding restructuring, operating income was $1.6 billion in the quarter and operating margins were "
                              "22.1 percent, up 0.6 percentage points year-on-year.")]}
quote(R15, "GAAP operating income margins of 22.9 percent; 23.3 percent excluding restructuring")
quote(R15, "Full-year 2015 GAAP earnings were $7.58 per share, an increase of 1.2 percent, or up 3.1 percent excluding the "
      "fourth-quarter restructuring.")
NOTE_EXTRA = {
    "Q1 2016": quote(RP["Q1 2016"], "The adoption of this ASU resulted in a first-quarter tax benefit to earnings of $0.10 per share, "
                     "net of tax cost related to global cash optimization actions."),
    "Q2 2017": quote(RP["Q2 2017"], "GAAP EPS of $2.58, up 24.0 percent year-on-year; includes $0.33 benefit from divestiture gains net "
                     "of strategic investments")}
PRINTS = []
for i, q in enumerate(QS):
    p, sid = RP[q], RID[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"
    st_ns, t_ns = row(p, r"Net sales", SI)
    st_oi, t_oi = row(p, r"Operating income", SI)
    st_ep, t_ep = row(p, EPSROW, SI)
    st_sh, t_sh = row(p, SHROW, SI)
    assert not any("reconciles the non-GAAP financial measures" in ln for ln in lines(p)), (q, "a reconciliation: read it first")
    rows_ = [t_ns, t_oi, t_ep, t_sh]
    oi, eps, oi0, eps0 = st_oi[0], st_ep[0], st_oi[1], st_ep[1]
    notes = []
    if q == "Q4 2015":                              # the company's figures excluding the restructuring, as the release states them
        oi, eps = st_oi[0] + Q415["charge_m"], Q415["eps"]
        assert round(oi / st_ns[0] * 100, 1) == 22.1 and round(st_ep[0] + 0.14, 2) == eps
        notes.append(f"the company's figures excluding the fourth-quarter restructuring: operating income ${oi:,.0f}M (GAAP "
                     f"${st_oi[0]:,.0f}M plus the ${Q415['charge_m']}M pre-tax charge; 22.1 percent of sales as the release states), "
                     f"diluted EPS ${eps:.2f} (GAAP ${st_ep[0]:.2f})")
    else:
        notes.append(f"no special item in the quarter: operating income ${oi:,.0f}M and diluted EPS ${eps:.2f} as reported")
    if q in NOTE_EXTRA:
        notes[-1] += f" ('{NOTE_EXTRA[q]}'; no figure without it is printed)"
    notes.append(f"the year-ago quarter ${oi0:,.0f}M and ${eps0:.2f} as reported, as the release shows it")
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
    notes.append(f"local-currency sales including acquisitions: {how}")
    pr_["note"] = "; ".join(notes)
    PRINTS.append(pr_)
P = {p_["quarter"]: p_ for p_ in PRINTS}
# spot checks against the releases' own statements (the text of each release states these figures)
assert (P["Q4 2013"]["eps_q"], P["Q4 2013"]["eps_q_prior"], P["Q4 2013"]["lc_pct"], P["Q4 2013"]["price_pct"]) == (1.62, 1.41, 4.1, 1.4)
assert (P["Q1 2014"]["eps_q"], P["Q1 2014"]["lc_pct"]) == (1.79, 4.6)
assert (P["Q4 2014"]["eps_q"], P["Q4 2014"]["eps_q_prior"], P["Q4 2014"]["lc_pct"]) == (1.81, 1.62, 6.4)
assert (P["Q4 2015"]["eps_q"], P["Q4 2015"]["eps_q_prior"], P["Q4 2015"]["lc_pct"], P["Q4 2015"]["raw"]["oi_m"]) == (1.80, 1.81, 0.8, 1614)
assert (P["Q4 2016"]["eps_q"], P["Q4 2016"]["eps_q_prior"], P["Q4 2016"]["lc_pct"]) == (1.88, 1.66, 1.6)
assert (P["Q2 2017"]["eps_q"], P["Q2 2017"]["eps_q_prior"]) == (2.58, 2.08)
assert (P["Q3 2017"]["eps_q"], P["Q3 2017"]["lc_pct"], P["Q3 2017"]["price_pct"]) == (2.33, 6.6, 0.0)
quote(RP["Q4 2013"], "3M (NYSE: MMM) today reported fourth-quarter earnings of $1.62 per share")
quote(RP["Q3 2017"], "3M (NYSE: MMM) today reported third-quarter earnings of $2.33 per share")

# a Q4 print's full-year actuals (the release's twelve-month columns): they extend the history until the 10-K (the rollover rule)
for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016"):
    p, fy = RP[q], int(q[3:])
    ns_, _ = row(p, r"Net sales", SI)
    oi_, _ = row(p, r"Operating income", SI)
    ep_, _ = row(p, EPSROW, SI)
    pt_, _ = row(p, r"Income before income taxes", SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    sh_, _ = row(p, SHROW, SI)
    eps_y = ep_[2]
    if fy == 2015:                                  # the year's operating margin excluding the restructuring is printed (23.3%),
        oi_y = oi_[2] + Q415["charge_m"]            # the year's EPS excluding it is not (only its growth): GAAP stands
        assert round(oi_y / ns_[2] * 100, 1) == 23.3
        nn = (f"FY15 ${eps_y:.2f} as reported (the Q4 2015 release states the year's EPS growth excluding the fourth-quarter "
              f"restructuring, 3.1 percent, but prints no diluted EPS without it)")
        omn = f"FY15 operating income excluding the fourth-quarter restructuring on net sales, 23.3 percent as the release states ({P[q]['source']})"
    else:
        oi_y = oi_[2]
        nn = f"FY{fy % 100:02d} ${eps_y:.2f} as reported (the {q} release states no special item for the year)"
        omn = f"FY{fy % 100:02d} operating income on net sales, as reported (no special item; {P[q]['source']})"
    lcy, _, orgy, howy, srows = sales_change(p, rf"(?i)(Twelve[- ]months|Year) ended December 31, {fy}$")
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_y, "revenue_usd_b": round(ns_[2] / 1000, 3),
        "diluted_shares_m": sh_[2], "op_margin": round(oi_y / ns_[2] * 100, 2), "pretax_margin": round(pt_[2] / ns_[2] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[2] / pt_[2], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[3], ns_[2]), "lc_growth": lcy, "normalization_note": nn, "rows": srows, "op_margin_note": omn}
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016")] == [6.72, 7.49, 7.58, 8.16]
assert [P[q]["fy_actual"]["lc_growth"] for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016")] == [4.8, 5.0, 2.1, 1.1], \
    [P[q]["fy_actual"]["lc_growth"] for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016")]

# ── the vintages ──
PUB = {**{k: v["published"] for k, v in old["sources"].items()}, **{k: v["published"] for k, v in SOURCES.items()}}
WHY_S = {y: quote(D[y], "3M is a diversified technology company with a global presence in the following businesses: " + {
    2013: "Industrial; Safety and Graphics; Electronics and Energy; Health Care; and Consumer.",
    2014: "Industrial; Safety and Graphics; Electronics and Energy; Health Care; and Consumer.",
    2015: "Industrial; Safety and Graphics; Health Care; Electronics and Energy; and Consumer.",
    2016: "Industrial; Safety and Graphics; Health Care; Electronics and Energy; and Consumer."}[y]) for y in TK}
RF = {2013: "Results are impacted by the effects of, and changes in, worldwide economic and capital markets conditions.",
      2014: "Results are impacted by the effects of, and changes in, worldwide economic and capital markets conditions.",
      2015: "Results are impacted by the effects of, and changes in, worldwide economic, political, and capital markets conditions.",
      2016: "Results are impacted by the effects of, and changes in, worldwide economic, political, and capital markets conditions."}
for y in TK:
    for p_ in [D[y]] + ([RC[y]] if y in RC else []):
        quote(p_, RF[y])
        quote(p_, WHY_S[y])
        low = joined(p_).lower()
        assert "cyclic" not in low, p_          # no 10-K of the period calls the business cyclical (DURABLE, the MU and CAT rule)
        for w in ("e-commerce", "ecommerce", "online", "internet", "streaming", "greenhouse"):
            assert w not in low, (p_, w)        # ECOMMERCE and STREAMING: no evidence; ENERGY_TRANSITION below
        assert ("cloud" in low) == (y >= 2015) and ("climate" in low) == (y >= 2015), p_
CLOUD_Q = {y: (quote(D[y], "Customer’s Accounting for Fees Paid in a Cloud Arrangement"),
               quote(D[y], "an emerging cloud-based digital lending platform")) for y in (2015, 2016)}
CLIMATE_Q = {y: quote(D[y], "natural and other disasters or climate change affecting the operations of the Company or its customers "
                      "and suppliers") for y in (2015, 2016)}


def cloud_note(y):
    if y < 2015:
        return f"no 3M 10-K of FY2006-FY{y} uses the word cloud"
    a, b = CLOUD_Q[y]
    return (f"the FY{y} 10-K uses the word cloud only for an accounting standard ('{a}') and for its library systems business's own "
            f"'{b}', neither a substitute for 3M's products (the SCHW cloud_words reading)")


def theme_note(y):
    base = f"no 3M 10-K of FY2006-FY{y} names e-commerce, online or streaming competition"
    if y < 2015:
        return base + " or climate change"
    return (base + f"; the FY{y} 10-K names climate change only as a disaster that could strike operations ('{CLIMATE_Q[y]}'), not "
            "the stranding of reserves ENERGY_TRANSITION is scoped to (3M holds none)")


DIVQ = {2013: quote(D[2013], "In December 2013, 3M’s Board of Directors declared a first-quarter 2014 dividend of $0.855 per share, an "
                    "increase of 34.6 percent."),
        2014: quote(D[2014], "In December 2014, 3M’s Board of Directors declared a first-quarter 2015 dividend of $1.025 per share, an "
                    "increase of 20 percent."),
        2015: quote(D[2015], "In February 2016, 3M’s Board of Directors declared a first-quarter 2016 dividend of $1.11 per share, an "
                    "increase of 8 percent."),
        2016: quote(D[2016], "In February 2017, 3M’s Board of Directors declared a first-quarter 2017 dividend of $1.175 per share, an "
                    "increase of 6 percent.")}
DIV_RATE = {2013: 0.855, 2014: 1.025, 2015: 1.11, 2016: 1.175}
BUY = {2013: " ".join([quote(D[2013], "In February 2014, 3M’s Board of Directors authorized the repurchase of up to $12 billion of 3M’s "
                              "outstanding common stock, which replaced the Company’s February 2013 repurchase program."),
                        quote(D[2013], "In 2013, the Company purchased $5.212 billion of stock, up significantly from $2.204 billion in "
                              "2012 and $2.701 billion in 2011.")]),
       2014: " ".join([quote(D[2014], "In February 2014, 3M’s Board of Directors authorized the repurchase of up to $12 billion of 3M’s "
                              "outstanding common stock, which replaced the Company’s February 2013 repurchase program."),
                        quote(D[2014], "In 2014, the Company purchased $5.652 billion of stock, and in 2013 the Company purchased $5.212 "
                              "billion of stock, up significantly from $2.204 billion in 2012.")]),
       2015: " ".join([quote(D[2015], "In February 2016, 3M’s Board of Directors authorized the repurchase of up to $10 billion of 3M’s "
                              "outstanding common stock, which replaced the Company’s February 2014 repurchase program."),
                        quote(D[2015], "In 2015, 2014, and 2013, the Company purchased more than $5 billion of its own stock each year.")]),
       2016: " ".join([quote(D[2016], "In February 2016, 3M’s Board of Directors authorized the repurchase of up to $10 billion of 3M’s "
                              "outstanding common stock, which replaced the Company’s February 2014 repurchase program."),
                        quote(D[2016], "In 2016, the Company purchased $3.75 billion of its own stock, compared to purchases in 2015 and "
                              "2014 of more than $5 billion of its own stock in each year.")])}


def groups(p):
    """Each segment's net sales of the vintage's last year and their growth, from the MD&A's Business Segments table."""
    ls = lines(p)
    k0 = next(k for k, ln in enumerate(ls) if ln.strip() == "Business Segments" and re.match(r"Industrial \|", ls[k + 1]))
    out = []
    k = k0 + 1
    while not ls[k].startswith("Total Company"):
        cs = cells(ls[k])
        if not re.match(r"(Corporate|Elimination)", cs[0]):
            out.append([cs[0], round(num(cs[1]) / 1000, 3), round(num(cs[-2]), 1)])
        CHECK.setdefault(p, []).append(ls[k])
        k += 1
    assert len(out) == 5, out
    return out


prev = old["history_vintages"][-1]
assert prev["published"] == "2013-05-16" and prev["recast"]
# the company's figures the earlier vintages hold (2005-2010), each with its own source and wording, kept as published
PREV_NORM = re.findall(r"FY(\d\d) (.*?)(?=; FY\d\d |; the other years as reported$)", prev["normalization"].split(": ", 1)[1])
assert [x[0] for x in PREV_NORM] == ["05", "06", "07", "08", "09", "10"], PREV_NORM
COMPANY = {2000 + int(yy) for yy, _ in PREV_NORM}
VINT = []
for y, rec in ((2013, False), (2013, True), (2014, False), (2015, False), (2015, True), (2016, False), (2016, True)):
    sid = RCID[y] if rec else SID[y]
    p = RC[y] if rec else D[y]
    pub_k = SOURCES[SID[y]]["published"]
    base = VINT[-1] if VINT else prev
    eps, eps_pub, eps_src, rev, sh, sh_pub = {}, {}, {}, {}, {}, {}
    ns6, ep6 = I6[y]
    for yy in range(y - 9, y + 1):
        k = str(yy)
        if yy in COMPANY or yy not in ep6:           # the company's figures and the years before Item 6: the latest earlier vintage
            eps[k], eps_src[k] = base["eps_normalized"][k], base["eps_sources"][k]
        else:                                        # a GAAP year of this 10-K's Item 6 (no restatement of an earlier figure: asserted)
            assert k not in base["eps_normalized"] or base["eps_normalized"][k] == ep6[yy], (y, yy)
            eps[k], eps_src[k] = ep6[yy], SID[y]
        eps_pub[k] = PUB[eps_src[k]]
        if yy in ns6:
            assert k not in base["revenue_usd_b"] or base["revenue_usd_b"][k] == round(ns6[yy] / 1000, 3), (y, yy)
        rev[k] = round(ns6[yy] / 1000, 3) if yy in ns6 else base["revenue_usd_b"][k]
        if yy in ST[y]["sh"]:
            sh[k], sh_pub[k] = ST[y]["sh"][yy], pub_k
        else:
            sh[k], sh_pub[k] = base["diluted_shares_m"][k], base["shares_published"][k]
    for yy in COMPANY & set(ep6):                    # Item 6 still prints GAAP for 2009-2010; the history keeps the company's figure
        assert ep6[yy] != eps[str(yy)], (y, yy)
    ocf, _ = row(D[y], r"Net cash provided by operating activities", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(D[y], r"Purchases of property, plant and equipment \(PP&E\)", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    st = ST[y]
    fa = P[f"Q4 {y}"]["fy_actual"]
    srcs = [sid] + sorted({s for s in list(eps_src.values()) + ([SID[y]] if rec else []) if s != sid},
                          key=lambda s: int(s[2:]))
    v = {"published": SOURCES[sid]["published"], "sources": srcs, "company": "3M Company", "exchange": "NYSE",
         "business_line": prev["business_line"],
         "fiscal_year_ends": {k: f"{k}-12-31" for k in eps},
         "eps_normalized": eps, "eps_published": eps_pub, "eps_sources": eps_src,
         "normalization": "diluted EPS before the extraordinary item and cumulative effects, the company's figure excluding special "
                          "(non-recurring) items where a filing prints it: " + "; ".join(
                              f"FY{yy} {t}" for yy, t in PREV_NORM if 2000 + int(yy) >= y - 9) + "; the other years as reported",
         "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_published": sh_pub,
         "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": fa["op_margin"],
         "prev_fy_op_margin_note": fa["op_margin_note"],
         "prev_fy_pretax_margin": round(st["pt"][0] / st["ns"][0] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
         "tax_rate": round(st["tx"][0] / st["pt"][0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(st["ns"][1], st["ns"][0]), "prev_fy_lc_growth": fa["lc_growth"],
         "dividend_annual": round(DIV_RATE[y] * 4, 2),
         "dividend_note": f"${DIV_RATE[y]:g} a quarter: '{DIVQ[y]}' ({SID[y]})",
         "groups": groups(p), "groups_basis": f"{y} net sales by business segment" + (" as recast" if rec else ""),
         "why": (f"'{WHY_S[y]}' The first risk factor: '{RF[y]}' No 3M 10-K of FY2006-FY{y} calls the business cyclical"),
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUY[y].replace("’", "'"),
         "pe_window_start": None, "recast": rec, "cloud_note": cloud_note(y), "theme_note": theme_note(y)}
    if rec:
        v["recast_note"] = {2013: "the 2014 product line transfer between business segments: segment net sales recast, every "
                                  "consolidated figure unchanged",
                            2015: "the 2016 electronic bonding product lines divided between two business segments: segment net sales "
                                  "recast, every consolidated figure unchanged",
                            2016: "the 2017 product line realignment and dual credit reporting change: segment net sales recast, "
                                  "every consolidated figure unchanged"}[y]
    assert fa["revenue_usd_b"] == rev[str(y)] and fa["diluted_shares_m"] == sh[str(y)] and fa["eps_normalized"] == eps[str(y)], y
    VINT.append(v)
assert VINT[0]["eps_normalized"] == {"2004": 3.55, "2005": 4.12, "2006": 4.49, "2007": 4.98, "2008": 5.17, "2009": 4.69, "2010": 5.75,
                                     "2011": 5.96, "2012": 6.32, "2013": 6.72}, VINT[0]["eps_normalized"]
assert VINT[-1]["eps_normalized"] == {"2007": 4.98, "2008": 5.17, "2009": 4.69, "2010": 5.75, "2011": 5.96, "2012": 6.32, "2013": 6.72,
                                      "2014": 7.49, "2015": 7.58, "2016": 8.16}, VINT[-1]["eps_normalized"]

# ── guides (current fiscal year) ──
G = []


def guide(fy, doc, sid, p, quotes, **kw):
    g = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    g.update(kw)
    G.append(g)


ORG = "organic local-currency sales growth, excluding acquisitions"
guide(2014, "Q4 2013 release", RID["Q4 2013"], RP["Q4 2013"],
      ["3M affirmed its 2014 full-year performance expectations. The company expects 2014 earnings to be in the range of $7.30 to $7.55 "
       "per share with organic local-currency sales growth of 3 to 6 percent."],
      eps_guide=[7.30, 7.55], eps_guide_note="as published, affirmed", rev_guide_lc=[3, 6], rev_note=ORG)
guide(2014, "Q1 2014 release", RID["Q1 2014"], RP["Q1 2014"],
      ["3M maintained its full-year earnings expectation of $7.30 to $7.55 per share with organic local-currency sales growth of 3 to 6 "
       "percent. Foreign currency is expected to reduce sales by approximately 1 percent for the year versus a previous expectation of "
       "neutral to minus 1 percent."],
      eps_guide=[7.30, 7.55], eps_guide_note="as published, maintained", rev_guide_lc=[3, 6], rev_note=ORG, fx_guide=[-1, -1])
guide(2014, "Q2 2014 release", RID["Q2 2014"], RP["Q2 2014"],
      ["The company continues to expect earnings of $7.30 to $7.55 per share and organic local-currency sales growth of 3 to 6 percent. "
       "Foreign currency impacts are expected to reduce sales by approximately 1 percent for the year."],
      eps_guide=[7.30, 7.55], eps_guide_note="as published, maintained", rev_guide_lc=[3, 6], rev_note=ORG, fx_guide=[-1, -1])
guide(2014, "Q3 2014 release", RID["Q3 2014"], RP["Q3 2014"],
      ["The company now anticipates earnings in the range of $7.40 to $7.50 per share versus a prior expectation of $7.30 to $7.55. "
       "Organic local-currency sales growth is expected to be 4 to 5 percent versus 3 to 6 percent previously."],
      eps_guide=[7.40, 7.50], eps_guide_note="as published", rev_guide_lc=[4, 5], rev_note=ORG)
guide(2015, "8-K of 2014-12-16", OID["2014-12-16"], OP["2014-12-16"],
      ["For 2015, 3M anticipates earnings to be in the range of $8.00 to $8.30 per share with organic local currency sales growth of 3 "
       "to 6 percent."],
      eps_guide=[8.00, 8.30], eps_guide_note="as published", rev_guide_lc=[3, 6], rev_note=ORG)
guide(2015, "Q4 2014 release", RID["Q4 2014"], RP["Q4 2014"],
      ["3M affirmed its 2015 full-year performance expectations. The company expects 2015 earnings to be in the range of $8.00 to $8.30 "
       "per share with organic local-currency sales growth of 3 to 6 percent."],
      eps_guide=[8.00, 8.30], eps_guide_note="as published, affirmed", rev_guide_lc=[3, 6], rev_note=ORG)
guide(2015, "Q1 2015 release", RID["Q1 2015"], RP["Q1 2015"],
      ["The company now expects earnings to be in the range of $7.80 to $8.10 per share versus $8.00 to $8.30 per share previously. "
       "Foreign currency translation is expected to reduce 2015 sales by 6 to 7 percent versus a previous expected reduction of 4 to 5 "
       "percent.",
       "For the full year, 3M maintained its forecast for organic local-currency sales growth in the range of 3 to 6 percent."],
      eps_guide=[7.80, 8.10], eps_guide_note="as published", rev_guide_lc=[3, 6], rev_note=ORG, fx_guide=[-7, -6])
guide(2015, "Q2 2015 release", RID["Q2 2015"], RP["Q2 2015"],
      ["The company expects earnings will be in the range of $7.80 to $8.00 per share, versus a prior range of $7.80 to $8.10 per share. "
       "Organic local-currency sales growth is expected to be in the range of 2.5 to 4 percent, versus previous guidance of 3 to 6 "
       "percent."],
      eps_guide=[7.80, 8.00], eps_guide_note="as published", rev_guide_lc=[2.5, 4], rev_note=ORG)
guide(2015, "8-K of 2015-08-04", AID["2015-08-04"], AP["2015-08-04"],
      ["On a GAAP reported basis, 3M estimates the Capital Safety acquisition to be $0.04 per share dilutive to 2015 earnings, all of "
       "which will be incurred in the third quarter.",
       "3M’s 2015 earnings guidance of $7.80 to $8.00, announced on July 23, 2015, excluded the estimated impact from its pending "
       "acquisitions of Capital Safety and Polypore’s Separations Media business at that time."],
      eps_words="the July range excludes the closed acquisition's estimated $0.04 of dilution (no new range)")
guide(2015, "8-K of 2015-08-26", AID["2015-08-26"], AP["2015-08-26"],
      ["Including these transactions, 3M now expects full-year 2015 GAAP earnings per share to be in the range of $7.73 to $7.93 versus "
       "its previous guidance of $7.80 to $8.00."],
      eps_guide=[7.73, 7.93], eps_guide_note="GAAP, including the closed acquisitions")
guide(2015, "Q3 2015 release", RID["Q3 2015"], RP["Q3 2015"],
      ["Excluding the announced restructuring charges, 3M now expects earnings will be in the range of $7.73 to $7.78 per share, versus "
       "a prior range of $7.73 to $7.93 per share. On a GAAP basis, including the announced restructuring charges, the company expects "
       "earnings will be in the range of $7.60 to $7.65 per share.",
       "Organic local-currency sales growth is expected to be in the range of 1.5 to 2.0 percent, versus previous guidance of 2.5 to 4 "
       "percent."],
      eps_guide=[7.73, 7.78], eps_guide_note="excluding the announced restructuring charges; $7.60-7.65 GAAP", rev_guide_lc=[1.5, 2.0],
      rev_note=ORG)
guide(2015, "8-K of 2015-12-15", OID["2015-12-15"], OP["2015-12-15"],
      ["Reflecting the realities of a continued slow-growth global economy, 3M expects 2015 full-year organic growth of approximately 1 "
       "percent, versus prior guidance of 1.5 to 2 percent. Earnings per share is anticipated to be approximately $7.55, against a prior "
       "range of $7.60 to $7.65."],
      eps_guide=[7.55, 7.55], eps_guide_note="approximately, as published: a point on the GAAP basis of the prior range it names, with no "
      "figure excluding the restructuring", rev_guide_lc=[1, 1], rev_note="organic growth of approximately 1 percent (a point)")
guide(2016, "8-K of 2015-12-15", OID["2015-12-15"], OP["2015-12-15"],
      ["For 2016, the company anticipates:", "Earnings per share of $8.10 to $8.45, an increase of 7 to 12 percent",
       "Organic local-currency sales growth of 1 to 3 percent"],
      eps_guide=[8.10, 8.45], eps_guide_note="as published", rev_guide_lc=[1, 3], rev_note=ORG)
guide(2016, "Q4 2015 release", RID["Q4 2015"], RP["Q4 2015"],
      ["3M affirmed its 2016 full-year performance expectations. The company expects 2016 earnings to be in the range of $8.10 to $8.45 "
       "per share with organic local-currency sales growth of 1 to 3 percent."],
      eps_guide=[8.10, 8.45], eps_guide_note="as published, affirmed", rev_guide_lc=[1, 3], rev_note=ORG)
guide(2016, "8-K of 2016-03-29", OID["2016-03-29"], OP["2016-03-29"],
      ["3M also reaffirmed its 2016 full-year performance expectations. The company expects 2016 earnings to be in the range of $8.10 to "
       "$8.45 per share with organic local-currency sales growth of 1 to 3 percent."],
      eps_guide=[8.10, 8.45], eps_guide_note="as published, reaffirmed", rev_guide_lc=[1, 3], rev_note=ORG)
guide(2016, "Q1 2016 release", RID["Q1 2016"], RP["Q1 2016"],
      ["For full-year 2016, 3M maintained its forecast for earnings per share in the range of $8.10 to $8.45 with organic local-currency "
       "sales growth of 1 to 3 percent."],
      eps_guide=[8.10, 8.45], eps_guide_note="as published, maintained", rev_guide_lc=[1, 3], rev_note=ORG)
guide(2016, "Q2 2016 release", RID["Q2 2016"], RP["Q2 2016"],
      ["Looking ahead, 3M now expects 2016 earnings to be in the range of $8.15 to $8.30 per share — up 8 to 10 percent year-on-year — "
       "versus a prior expectation of $8.10 to $8.45.",
       "To reflect the current economic environment and outlook, the company also updated its organic local-currency sales growth "
       "guidance to be in the range of 0 to 1 percent, versus a previous range of 1 to 3 percent."],
      eps_guide=[8.15, 8.30], eps_guide_note="as published", rev_guide_lc=[0, 1], rev_note=ORG)
guide(2016, "Q3 2016 release", RID["Q3 2016"], RP["Q3 2016"],
      ["For full-year 2016, 3M updated its forecast for earnings per share to be in the range of $8.15 to $8.20 versus a prior range of "
       "$8.15 to $8.30. The company now expects organic local-currency sales growth to be approximately flat versus a previous range of "
       "0 to 1 percent."],
      eps_guide=[8.15, 8.20], eps_guide_note="as published", rev_guide_lc=[0, 0],
      rev_note="organic local-currency sales growth 'approximately flat' (a point at 0, the flat-is-0 rule)")
guide(2017, "8-K of 2016-12-13", OID["2016-12-13"], OP["2016-12-13"],
      ["Earnings per share of $8.45 to $8.80, an increase of 4 to 8 percent", "Organic local-currency sales growth of 1 to 3 percent"],
      eps_guide=[8.45, 8.80], eps_guide_note="as published", rev_guide_lc=[1, 3], rev_note=ORG)
guide(2017, "Q4 2016 release", RID["Q4 2016"], RP["Q4 2016"],
      ["3M affirmed its 2017 full-year performance expectations. The company expects 2017 earnings to be in the range of $8.45 to $8.80 "
       "per share with organic local-currency sales growth of 1 to 3 percent."],
      eps_guide=[8.45, 8.80], eps_guide_note="as published, affirmed", rev_guide_lc=[1, 3], rev_note=ORG)
guide(2017, "Q1 2017 release", RID["Q1 2017"], RP["Q1 2017"],
      ["The company now forecasts organic local-currency sales growth to be 2 to 5 percent, up from previous guidance of 1 to 3 percent.",
       "3M expects earnings in the range of $8.70 to $9.05 per share — up 7 to 11 percent year-on-year — versus a prior expectation of "
       "$8.45 to $8.80. This includes a $0.05 to $0.10 benefit from the gain on sale of the pending Identity Management divestiture, net "
       "of various investments to drive growth and improve productivity."],
      eps_guide=[8.70, 9.05], eps_guide_note="as published, with a $0.05-0.10 net divestiture gain; no range without it",
      rev_guide_lc=[2, 5], rev_note=ORG)
guide(2017, "Q2 2017 release", RID["Q2 2017"], RP["Q2 2017"],
      ["The company now forecasts organic local-currency sales growth to be 3 to 5 percent, up from previous guidance of 2 to 5 percent. "
       "3M expects earnings in the range of $8.80 to $9.05 per share — up 8 to 11 percent year-on-year — versus a prior expectation of "
       "$8.70 to $9.05."],
      eps_guide=[8.80, 9.05], eps_guide_note="GAAP, as published, with the divestiture gains", rev_guide_lc=[3, 5], rev_note=ORG)
guide(2017, "Q3 2017 release", RID["Q3 2017"], RP["Q3 2017"],
      ["The company now forecasts organic local-currency sales growth of 4 to 5 percent, up from previous guidance of 3 to 5 percent. "
       "3M expects earnings in the range of $9.00 to $9.10 per share"],
      eps_guide=[9.00, 9.10], eps_guide_note="GAAP, as published, with the divestiture gains", rev_guide_lc=[4, 5], rev_note=ORG)
guide(2017, "8-K of 2017-12-12", OID["2017-12-12"], OP["2017-12-12"],
      ["The company will also report that it is tracking to the top half of both its full-year 2017 organic growth range of 4 to 5 "
       "percent and earnings per share range of $9.00 to $9.10."],
      eps_words="tracking to the top half of the $9.00-9.10 range and of the 4-5 percent organic growth range (words: the ranges stand)")
guide(2018, "8-K of 2017-12-12", OID["2017-12-12"], OP["2017-12-12"],
      ["GAAP earnings per share of $9.60 to $10.00, an increase of 6 to 10 percent",
       "Total sales growth of 5 to 7 percent; organic local-currency sales growth of 3 to 5 percent"],
      eps_guide=[9.60, 10.00], eps_guide_note="GAAP", rev_guide_lc=[3, 5], rev_note=ORG + " (total sales growth 5 to 7 percent)")
for g in G:                                        # each fiscal year's guides in order of publication
    same = [x for x in G if x["fy"] == g["fy"]]
    assert all(a["published"] <= b["published"] for a, b in zip(same, same[1:])), g["fy"]

# ── the dividend declared outside a 10-K (the OKE rule: each rate from the filing that first states it) ──
DIVS = [{"published": PUB[OID["2014-12-16"]], "source": OID["2014-12-16"], "quarterly": 1.025,
         # the quote stops before the quarter it names, a later year (the text-only rule of retro_tool's year check; MMM 2010-2013)
         "quote": quote(DIV14, "The board of directors of 3M (NYSE:MMM) today declared a dividend on the company’s common stock of "
                               "$1.025 per share"),
         "note": "$1.025 a quarter, declared for the next quarter (a 20 percent increase over the quarterly dividend paid in the year)"}]
quote(DIV14, "a 20 percent increase over the quarterly dividend paid in 2014")

# ── assemble, asserting every earlier fact is unchanged ──
for k in ("sources", "splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events", "rule_t"):
    assert f[k] == old[k]
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["_doc"] = old["_doc"].replace("gen_mmm.py (2008-2009) and gen_mmm_1013.py (2010-2013)",
                                "gen_mmm.py (2008-2009), gen_mmm_1013.py (2010-2013) and gen_mmm_1417.py (2014-2017)").replace(
    "for the 2008-2013 retrospective", "for the 2008-2017 retrospective")
assert f["_doc"] != old["_doc"]
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "MMM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_mmm_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividend; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for p_ in PRINTS:
    print(f"  {p_['quarter']} {p_['published']} lc {p_['lc_pct']:+.1f} price {p_['price_pct']:+.1f} sales {p_['sales_pct']:+.1f} "
          f"eps {p_['eps_q']:.2f}/{p_['eps_q_prior']:.2f} ({p_['eps_pct']:+.1f}) om {p_['op_margin']:.2f} ({p_['op_margin_bp']:+.0f}bp)")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} recast={v['recast']} eps {v['eps_normalized']}")
