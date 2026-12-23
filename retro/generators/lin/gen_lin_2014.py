#!/usr/bin/env python3
"""Extend retro/facts/LIN.json with 2014-2017 (Praxair, Inc.'s filings accepted 2014-01-29 to 2017-12-31), asserting that every
earlier fact is unchanged. Same discipline as gen_lin.py and gen_lin_2010.py: every raw figure is read from its own filing by the
label of its row, the matched text is kept in the fact and written to the verbatim checklist, every rate, margin and change is
computed, and every quoted sentence is asserted present word for word. Only filings accepted on or before 2017-12-31 are read. The
downloads (outside the repo):

    python3 retro/tools/edgar.py index 884905 <dir>
    python3 retro/tools/edgar.py fetch 884905 <dir> --from 2014-01-01 --to 2018-02-28 --forms 8-K 10-Q 10-K

    python3 -I retro/generators/lin/gen_lin_2014.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/LIN.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_lin_2014.json

--facts-in is the 2008-2013 sheet gen_lin_2010.py writes (default: retro/facts/LIN.json, which must then hold 2008-2013 only).
(The fetch reaches 2018-02-28 only so the listing is complete; nothing accepted after 2017-12-31 is read here.)
What the batch reads and decides is in retro/README.md, "LIN 2014-2017".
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
CIK = 884905
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("LIN")
off = chart["meta"]["gmtoffset"]
CLOSE = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c
         for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None}
TDAYS = sorted(CLOSE)
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "LIN.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


# ── the readers of gen_lin.py ──
def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = re.sub(r"\s+", " ", fh.read())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    s = re.sub(r"\s+", " ", s)
    assert s in text(p), (os.path.basename(p), s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


NUM = r"\(?\d[\d,]*(?:\.\d+)?(?: ?\))?|\(?\.\d+\)?|—|--|-(?![\w-])"
SEP = r"(?:[\s|$%]|\) ?%?)*"


def num(t):
    t = t.replace(",", "").replace(" ", "")
    if t in ("—", "--", "-"):
        return 0.0
    return -float(t.strip("()")) if t.startswith("(") else float(t.rstrip(")"))


def row(p, label, n, *anchors):
    """The first `label` (a regex) followed by at least n figures, after each of `anchors` in turn; returns (figures, the text)."""
    t, i = text(p), 0
    for a in anchors:
        if isinstance(a, int):
            i = a
            continue
        m = re.compile(a).search(t, i)
        assert m, (os.path.basename(p), "no anchor", a)
        i = m.end()
    m = re.compile(r"(?<![\w-])" + label + r"(?: ?\([a-z](?:,[a-z])*\))*" + (SEP + f"({NUM})") * n).search(t, i)
    assert m, (os.path.basename(p), label, n, anchors)
    CHECK.setdefault(p, []).append(m.group(0))
    return [num(x) for x in m.groups()[-n:]], m.group(0)


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── the sources, numbered in the order they became public ──
REL = {"Q4 2013": "0001157523-14-000254", "Q1 2014": "0001157523-14-001492", "Q2 2014": "0001157523-14-002909",
       "Q3 2014": "0001157523-14-004152", "Q4 2014": "0001157523-15-000224", "Q1 2015": "0001157523-15-001395",
       "Q2 2015": "0001157523-15-002567", "Q3 2015": "0001157523-15-003530", "Q4 2015": "0001157523-16-004356",
       "Q1 2016": "0001157523-16-005331", "Q2 2016": "0001157523-16-006270", "Q3 2016": "0001157523-16-007051",
       "Q4 2016": "0001157523-17-000180", "Q1 2017": "0001157523-17-001227", "Q2 2017": "0001157523-17-002120",
       "Q3 2017": "0001157523-17-002816"}
TK = {2013: "0000884905-14-000013", 2014: "0000884905-15-000016", 2015: "0000884905-16-000108", 2016: "0000884905-17-000007"}
# the quarter's 10-Q, filed the same day, tabulates the currency effect in whole percent (the fourth quarter has no 10-Q)
TQ = {"Q1 2014": "0000884905-14-000047", "Q2 2014": "0000884905-14-000081", "Q3 2014": "0000884905-14-000091",
      "Q1 2015": "0000884905-15-000048", "Q2 2015": "0000884905-15-000084", "Q3 2015": "0000884905-15-000096",
      "Q1 2016": "0000884905-16-000151", "Q2 2016": "0000884905-16-000172", "Q3 2016": "0000884905-16-000179",
      "Q1 2017": "0000884905-17-000029", "Q2 2017": "0000884905-17-000066", "Q3 2017": "0000884905-17-000072"}
DEAL = {"term sheet": "0001193125-16-798826", "agreement": "0001193125-17-191218", "vote": "0001193125-17-295991"}
DEAL_TITLE = {"term sheet": ("Praxair, Inc. 8-K of 2016-12-20 (Item 8.01)", "the non-binding term sheet with Linde AG"),
              "agreement": ("Praxair, Inc. 8-K of 2017-06-01 (Item 1.01)", "the business combination agreement with Linde AG"),
              "vote": ("Praxair, Inc. 8-K of 2017-09-27 (Item 5.07)", "the stockholders' vote on the business combination")}
SOURCES, SID = {}, {}
items = [(ROWS[a][1], ("rel", q), a) for q, a in REL.items()] + [(ROWS[a][1], ("tk", y), a) for y, a in TK.items()] + \
        [(ROWS[a][1], ("tq", q), a) for q, a in TQ.items()] + [(ROWS[a][1], ("deal", k), a) for k, a in DEAL.items()]
n0 = max(int(k[2:]) for k in old["sources"])
for i, (_, key, acc) in enumerate(sorted(items)):
    sid, (kind, k) = f"PX{n0 + 1 + i}", key
    day, when = pub(acc)
    if kind == "deal":
        title, sup = DEAL_TITLE[k]
    else:
        title, sup = {
            "rel": (f"Praxair {k} earnings release (8-K Item 2.02, exhibit 99.1)",
                    f"the {k} print: the statement of income, the company's adjusted figures, the return on capital by quarter, the outlook" +
                    ("; exhibit 99.2 of the same 8-K: the dividend declared" if k in ("Q4 2013", "Q2 2015") else "")),
            "tk": (f"Praxair, Inc. FY{k} 10-K", f"history vintage FY{k}"),
            "tq": (f"Praxair, Inc. {k} 10-Q", "the currency effect on the quarter's sales, in whole percent")}[kind]
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": sup}
    SID[key] = sid
f["sources"].update(SOURCES)
PUB = lambda sid: f["sources"][sid]["published"]
RP = {q: path(a, "EX-99.1*.rows.txt") for q, a in REL.items()}
QP = {q: path(a, "10-Q__*.rows.txt") for q, a in TQ.items()}
K = {y: path(a, "10-K__*.rows.txt") for y, a in TK.items()}
DP = {k: path(a, "8-K__*.rows.txt") for k, a in DEAL.items()}
for q in TQ:
    assert PUB(SID["tq", q]) == PUB(SID["rel", q]), (q, "the 10-Q counts from the release's own day")

# ── EPS: diluted, at the company's figure excluding only one-offs where a filing prints it (the ACN rule); every year of the range has
# one, in its own fourth-quarter release (each item excluded is named there) ──
EO, EE, SI = r"Reported operating profit \|", r"Reported diluted EPS \|", r"(?i)CONSOLIDATED STATEMENTS OF INCOME"
adj_oi = lambda q, n: row(RP[q], r"Adjusted operating profit", n, EO)
adj_e = lambda q, n: row(RP[q], r"Adjusted diluted EPS", n, EE)
V12 = old["history_vintages"][-1]                   # the FY2012 vintage: its adjusted years, and the years no new summary reports
assert V12["fy_label"] == "FY12"
EPS_CO = {}
for yy, words in re.findall(r"FY(\d\d) (\$.*?)(?=; FY\d\d \$|; the other years)", V12["normalization"]):
    EPS_CO[2000 + int(yy)] = (V12["eps_normalized"][f"20{yy}"], V12["eps_sources"][f"20{yy}"], words)
assert set(EPS_CO) == {2005, 2008, 2009, 2010, 2011, 2012}
for y, want, words, quotes in (
        (2013, 5.93, "excluding the first quarter's Venezuela currency devaluation ($0.08), the third quarter's pension settlement ($0.02) and "
                     "the fourth quarter's bond redemption ($0.04) and income tax benefit ($0.08) (the Q4 2013 release; $5.87 with them)",
         ["Reported diluted EPS | 5.87 | 1.59 | 1.49 | 1.30 | 5.61 | 1.43 | 1.38 Add: Bond redemption | 0.04 | 0.04 | - | - | - | - | - Less: "
          "Income tax benefit | (0.08) | (0.08)", "Add: Venezuela currency devaluation | 0.08 | - | - | 0.08"]),
        (2014, 6.27, "excluding the fourth quarter's Venezuela currency devaluation ($0.45), bond redemption ($0.07) and pension settlement "
                     "($0.02) (the Q4 2014 release; $5.73 with them)",
         ["Reported diluted EPS | 5.73 | 1.03 | 5.87 | 1.59 | 1.49 | 1.30 | 1.43 Add: Bond redemption | 0.07 | 0.07",
          "Add: Venezuela currency devaluation | 0.45 | 0.45", "Total adjustments | 0.54 | 0.54"]),
        (2015, 5.80, "excluding the second and third quarters' cost reduction program and other charges ($0.43) and a pension settlement ($0.02) "
                     "(the Q4 2015 release; $5.35 with them)",
         ["Reported diluted EPS | 5.35 | 1.40 | 1.06 | 5.73 | 1.03 | 5.87 | 1.59 | 1.49 | 1.30 Add: Cost reduction program and other charges "
          "| 0.43 | 0.04 | 0.39", "Total adjustments | 0.45 | 0.06 | 0.39 | 0.54"]),
        (2016, 5.48, "excluding the third quarter's cost reduction program and other charges ($0.22) and pension settlement ($0.01) and the first "
                     "quarter's bond redemption ($0.04) (the Q4 2016 release; $5.21 with them)",
         ["Reported diluted EPS | 5.21 | 1.18 | 1.24 | 5.35 | 1.40 | 1.06 | 5.73 | 1.03 Add: Cost reduction program and other charges | 0.22 | "
          "0.22", "Add: Bond redemption | 0.04 | - | 0.04", "Total adjustments | 0.27 | 0.23 | 0.04 | 0.45"])):
    q = f"Q4 {y}"
    v, _ = adj_e(q, 3)
    assert v[0] == want, (y, v)
    for s in quotes:
        quote(RP[q], s)
    EPS_CO[y] = (want, SID["rel", q], f"${want:.2f} {words}")

# ── the annual figures: each new 10-K's five-year summary ──
TAB = {}
EPSROW = {2013: 5.87, 2014: 5.73, 2015: 5.35, 2016: 5.21}
for y, p in K.items():
    t = text(p)
    starts = [m.start() for m in re.finditer(r"FIVE-YEAR FINANCIAL SUMMARY", t)
              if re.search(rf"{y}(?: ?\([a-z]\))?[\s|]+(?:\([a-z]\)[\s|]+)?{y - 1}", t[m.start():m.start() + 420])]
    assert len(starts) == 1, (y, starts)
    a, g = starts[0], {}
    g["sales"], _ = row(p, "Sales", 5, a)
    g["op"], _ = row(p, "Operating profit", 5, a)
    g["eps"], _ = row(p, r"Diluted earnings per share", 5, a)
    g["sh"], _ = row(p, r"Diluted shares outstanding", 5, a)
    TAB[y] = {k: {y - i: v[i] for i in range(5)} for k, v in g.items()}
    assert TAB[y]["eps"][y] == EPSROW[y], (y, TAB[y]["eps"])
by_pub = {}
for sid, s in old["sources"].items():
    by_pub.setdefault(s["published"], []).append(sid)


def hist(last):
    eps, es, rev, sh, ss = {}, {}, {}, {}, {}
    for y in range(last - 9, last + 1):
        fs = [k for k in TAB if k <= last and y in TAB[k]["sales"]]
        if fs:
            k = max(fs)
            sid = SID["tk", k]
            rev[y], sh[y], ss[y] = round(TAB[k]["sales"][y] / 1000, 3), round(TAB[k]["sh"][y] / 1000, 3), sid
            eps[y], es[y] = EPS_CO[y][:2] if y in EPS_CO else (TAB[k]["eps"][y], sid)
        else:                                       # no newer filing reports it
            s = str(y)
            rev[y], sh[y], eps[y], es[y] = V12["revenue_usd_b"][s], V12["diluted_shares_m"][s], V12["eps_normalized"][s], V12["eps_sources"][s]
            (ss[y],) = by_pub[V12["shares_published"][s]]
    return eps, es, rev, sh, ss


# ── the prints ──
# the adjusted columns: (figures in the row, this quarter's place or None if as reported, the year-ago quarter's place or None)
ADJ = {"Q4 2013": (7, 1, None), "Q1 2014": (5, None, 4), "Q3 2014": (4, None, 3), "Q4 2014": (4, 1, 3), "Q2 2015": (3, 1, None),
       "Q3 2015": (3, 1, None), "Q4 2015": (5, None, 4), "Q1 2016": (2, 0, None), "Q2 2016": (5, None, 4), "Q3 2016": (6, 1, 5),
       "Q1 2017": (4, 0, 3), "Q2 2017": (3, 1, None), "Q3 2017": (7, 1, 6)}
BITS = {"Q4 2013": "excluding a bond redemption charge and an income tax benefit (a net gain of $0.04 a share)",
        "Q1 2014": "as reported; the year-ago quarter excluding its Venezuela currency devaluation charge",
        "Q3 2014": "as reported; the year-ago quarter excluding its pension settlement charge",
        "Q4 2014": "excluding the Venezuela currency devaluation charge ($0.45 a share), a bond redemption and a pension settlement; the "
                   "year-ago quarter excluding its bond redemption and income tax benefit",
        "Q2 2015": "excluding the cost reduction program and other charges of $146 million ($0.39 a share)",
        "Q3 2015": "excluding cost reduction and other charges and a pension settlement ($0.06 a share)",
        "Q4 2015": "as reported; the year-ago quarter excluding its Venezuela devaluation, bond redemption and pension settlement charges",
        "Q1 2016": "excluding a bond redemption charge ($0.04 a share)",
        "Q2 2016": "as reported; the year-ago quarter excluding its cost reduction program and other charges",
        "Q3 2016": "excluding the cost reduction program and other charges of $96 million and a pension settlement ($0.23 a share); the "
                   "year-ago quarter excluding its cost reduction, other and pension settlement charges",
        "Q1 2017": "excluding transaction costs of $6 million ($0.02 a share); the year-ago quarter excluding its bond redemption charge",
        "Q2 2017": "excluding transaction costs of $15 million ($0.05 a share)",
        "Q3 2017": "excluding transaction costs of $14 million and a pension settlement ($0.05 a share); the year-ago quarter excluding its "
                   "cost reduction, other and pension settlement charges"}
for q, s in (("Q4 2013", "Total adjustments | 0.06 | (0.04) | 0.02 | 0.08"), ("Q2 2015", "Add: Cost reduction program and other charges | 146 | 146"),
             ("Q2 2015", "Add: Cost reduction program and other charges | 0.39 | 0.39"), ("Q3 2015", "Total adjustments | 0.45 | 0.06 | 0.39"),
             ("Q1 2016", "Add: Bond redemption | 0.04"), ("Q3 2016", "Add: Cost reduction program and other charges | 96 | 96"),
             ("Q3 2016", "Total adjustments | 0.27 | 0.23 | 0.04"), ("Q1 2017", "Add: Transaction costs | 6"),
             ("Q1 2017", "Add: Transaction costs | 0.02"), ("Q2 2017", "Add: Transaction costs | 21 | 15 | 6"),
             ("Q2 2017", "Add: Transaction costs | 0.07 | 0.05 | 0.02"), ("Q3 2017", "Add: Transaction costs | 35 | 14 | 15 | 6"),
             ("Q3 2017", "Add: Transaction costs | 0.12 | 0.05 | 0.05 | 0.02")):
    quote(RP[q], s)
# sales growth without currency as a fourth quarter's own release states it, in whole percent (it has no 10-Q)
STATED = {"Q4 2013": (10, "Sales in the fourth quarter were $3,010 million, 10% above the prior-year quarter excluding currency translation effects"),
          "Q4 2014": (3, "Sales in the fourth quarter were $2,990 million, 3% above the prior-year quarter excluding negative currency translation "
                         "effects")}
FXREL = {"Q4 2015": (-10, "primarily due to the impacts of negative currency translation and lower cost pass-through, which reduced sales by 10% and "
                          "2%, respectively")}
NOFX = {"Q4 2016": "Excluding negative currency translation effects and higher cost pass through, sales were 2% higher than the prior-year quarter"}
FYLC = {2013: (8.0, "Full-year sales were $11,925, 8% above 2012, excluding negative currency translation"),
        2014: (6.0, "Full-year sales were $12,273, 6% above 2013 excluding negative currency translation"), 2015: (None, None), 2016: (None, None)}
PRINTS = []
for q in REL:
    p, sid = RP[q], SID["rel", q]
    qn, fy = int(q[1]), int(q[3:])
    n = 2 if qn == 1 else 4
    sales, t1 = row(p, r"SALES", n, SI)
    op, t2 = row(p, r"OPERATING PROFIT", n, SI)
    ep, t3 = row(p, r"Diluted earnings per share", n, SI, r"PER SHARE DATA")
    sh, t4 = row(p, r"Diluted shares outstanding \(000[’']s\)", n, SI)
    rows_ = [t1, t2, t3, t4]
    fxsrc = None
    if q in TQ:
        qs, _ = row(QP[q], r"SALES", 2, SI)
        assert qs == sales[:2], (q, "the 10-Q repeats the release's sales")
        (c,), t5 = row(QP[q], r"Currency", 1, r"Volume \|")
        fxsrc, fx, lc = SID["tq", q], {"fx_pct": int(c)}, round(pct1(sales[1], sales[0]) - c, 1)
        rows_.append(t5)
        fxt = (f"currency {'added' if c > 0 else 'took'} {abs(int(c))}% {'to' if c > 0 else 'from'} sales" if c else
               "currency had no effect on sales in whole percent") + f" (the quarter's 10-Q, {fxsrc})"
    elif q in FXREL:
        c, s = FXREL[q]
        rows_.append(quote(p, s))
        fxsrc, fx, lc = sid, {"fx_pct": c}, round(pct1(sales[1], sales[0]) - c, 1)
        fxt = f"currency took {abs(c)}% from sales (the release)"
    elif q in STATED:
        c, s = STATED[q]
        rows_.append(quote(p, s))
        fx, lc = {"lc_stated": c}, float(c)
        fxt = f"sales growth without currency as the release states it ('{c}% above the prior-year quarter excluding" + \
              (" negative" if q == "Q4 2014" else "") + " currency translation effects')"
    else:
        fx, lc = {"fx_m": None}, None
        fxt = f"the release gives currency and cost pass-through together ('{quote(p, NOFX[q])}'), no currency effect alone"
    oi, oi0, e1, e0 = op[0], op[1], ep[0], ep[1]
    if q in ADJ:
        k, a, b = ADJ[q]
        o, t6 = adj_oi(q, k)
        e, t7 = adj_e(q, k)
        rows_ += [t6, t7]
        if a is not None:
            oi, e1 = o[a], e[a]
        if b is not None:
            oi0, e0 = o[b], e[b]
    # the return on capital before the named items: from the second quarter of 2017 the release prints it as 'Adjusted after-tax ROC',
    # beside a new line that includes them
    lab = r"Adjusted after-tax ROC \(a\)" if q in ("Q2 2017", "Q3 2017") else r"After-tax return on capital \(ROC\)"
    v, t8 = row(p, lab, 5, SI)
    rows_.append(t8)
    roc, roc0 = v[0], v[4]                           # newest first: the fifth is a year earlier
    m1, m0 = round(oi / sales[0] * 100, 2), round(oi0 / sales[1] * 100, 2)
    note = f"operating profit ${oi:,.0f}M and diluted EPS ${e1:.2f} " + BITS.get(q, "as reported")
    if (oi, e1) != (op[0], ep[0]):
        note += f"; ${op[0]:,.0f}M and ${ep[0]:.2f} as reported"
    note += f"; {fxt}"
    if q == "Q2 2017":
        (g,), _ = row(p, r"After-tax return on capital \(ROC\)", 1, SI)
        note += (f"; the return on capital is the release's '{quote(p, 'Adjusted after-tax ROC')}', the basis of the earlier releases' figure "
                 f"({g:.1f}% with the items)")
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB(sid), "release_time": f["sources"][sid]["filed"],
          "release": PUB(sid),
          "raw": {"rev_m": sales[0], "rev_prior_m": sales[1], **fx, "oi_m": oi, "oi_prior_m": oi0, "eps_q": e1,
                  "eps_q_prior": e0, "oi_gaap_m": op[0], "eps_gaap": ep[0], "dil_sh_m": round(sh[0] / 1000, 3), "roc": roc,
                  "roc_prior": roc0},
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct1(sales[1], sales[0]), "lc_pct": lc,
          "op_margin": m1, "op_margin_bp": round((m1 - m0) * 100, 1), "eps_q": e1, "eps_q_prior": e0, "eps_pct": pct1(e0, e1),
          "roc": roc, "roc_bp": round((roc - roc0) * 100 + 0.0, 1), "diluted_shares_m": round(sh[0] / 1000, 3), "rows": rows_,
          "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} print", "note": note}
    if fxsrc:
        pr["fx_source"] = fxsrc
    if qn == 4:                                      # the full year, until the 10-K (the rollover rule)
        y2 = f"FY{fy % 100:02d}"
        pt, _ = row(p, r"INCOME BEFORE INCOME TAXES AND EQUITY INVESTMENTS", 4, SI)
        tx, _ = row(p, r"Income taxes", 4, SI)
        opy = adj_oi(q, 1)[0][0]                    # the year without its items
        ylc, ys = FYLC[fy]
        if ys:
            rows_.append(quote(p, ys))
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": EPS_CO[fy][0], "revenue_usd_b": round(sales[2] / 1000, 3),
            "diluted_shares_m": round(sh[2] / 1000, 3), "op_margin": round(opy / sales[2] * 100, 2),
            "pretax_margin": round(pt[2] / sales[2] * 100, 2), "tax_rate": round(tx[2] / pt[2], 4),
            "sales_growth": pct1(sales[3], sales[2]), "lc_growth": ylc, "normalization_note": f"{y2} {EPS_CO[fy][2]}"}
        assert ep[2] == TAB[fy]["eps"][fy] and sales[2] == TAB[fy]["sales"][fy], (q, "the 10-K repeats the release")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in old["prints"] + PRINTS}
new = list(REL)
assert [P[q]["eps_q"] for q in new] == [1.55, 1.51, 1.58, 1.62, 1.57, 1.43, 1.45, 1.46, 1.47, 1.28, 1.39, 1.41, 1.41, 1.37, 1.46, 1.50]
assert [P[q]["raw"]["oi_m"] for q in new] == [690, 675, 697, 711, 663, 623, 626, 620, 624, 554, 588, 597, 599, 588, 619, 642]
assert [P[q]["roc"] for q in new] == [12.8, 12.6, 12.6, 12.6, 12.7, 12.6, 12.6, 12.5, 12.6, 12.4, 12.2, 12.1, 12.0, 12.0, 12.1, 12.3]
assert [P[q]["raw"].get("fx_pct") for q in new] == [None, -4, -2, -1, None, -8, -9, -11, -10, -7, -4, -1, None, 1, 0, 1]
# each year-ago column equals the year-ago release's own; the return on capital too, but where a later release restates it by a tenth
for q in new:
    x, z = P[f"{q[:3]}{int(q[3:]) - 1}"]["raw"], P[q]["raw"]
    assert (x["rev_m"], x["oi_m"], x["eps_q"]) == (z["rev_prior_m"], z["oi_prior_m"], z["eps_q_prior"]), q
ROC_RESTATED = {q: (P[f"{q[:3]}{int(q[3:]) - 1}"]["raw"]["roc"], P[q]["raw"]["roc_prior"]) for q in new
                if P[f"{q[:3]}{int(q[3:]) - 1}"]["raw"]["roc"] != P[q]["raw"]["roc_prior"]}
assert ROC_RESTATED == {"Q1 2016": (12.6, 12.7)}, ROC_RESTATED

# ── the history vintages ──
SEG = ["North America", "Europe", "South America", "Asia", "Surface Technologies"]
LARGEST = "Praxair is the largest industrial gas supplier in North and South America, is {} in Asia, and has strong, well-established businesses in " \
          "Europe."
WHY = {2013: LARGEST.format("rapidly growing"), 2014: LARGEST.format("rapidly growing"), 2015: LARGEST.format("growing"),
       2016: "Praxair is a leading industrial gas company in North and South America and one of the largest worldwide."}
CYC = {y: "many of the company’s customers are in businesses that are cyclical in nature, such as the chemicals, electronics, metals and " +
          ("refining" if y <= 2014 else "energy") + " industries." for y in K}
DIV = {2013: (0.65, "On January 28, 2014, Praxair’s Board of Directors declared a dividend of $0.65 per share for the first quarter of 2014"),
       2014: (0.715, "On January 28, 2015, Praxair’s Board of Directors declared a dividend of $0.715 per share for the first quarter of 2015"),
       2015: (0.75, "On January 26, 2016, Praxair’s Board of Directors declared a dividend of $0.75 per share for the first quarter of 2016"),
       2016: (0.7875, "On January 26, 2017, Praxair’s Board of Directors declared a dividend of $0.7875 per share for the first quarter of 2017")}
B14 = "On January 28, 2014, the Company’s board of directors approved the repurchase of $1.5 billion of its common stock"
B15 = "on July 28, 2015, the Company's board of directors approved the repurchase of $1.5 billion of its common stock"
BUY = {2013: B14, 2014: B14, 2015: B15, 2016: B15}
STMT = r"CONSOLIDATED STATEMENTS OF INCOME (?:PRAXAIR, INC. AND SUBSIDIARIES )?\((?:Dollar amounts in millions|Millions of dollars)"
FYFX = {2013: -2, 2014: -3, 2015: -10, 2016: -3}
ENERGY = {2014: 14, 2015: 13, 2016: 12}
H2 = {2014: "Praxair anticipates continued growth in its hydrogen business, as hydrogen is essential to refineries which use it to remove sulfur from "
            "transportation fuels"}
H2[2015] = H2[2016] = H2[2014].replace("refineries which", "refineries that")
ABSENT = {"ECOMMERCE": r"(?i)e-commerce|electronic commerce|online retail|\binternet", "STREAMING": r"(?i)\bstreaming|television|cord.cutting"}
OWN = r"(?i)proved reserves|(?:oil|gas|coal) reserves|crude oil|our refiner|coal mine|strand"
VINT = []
for y, p in K.items():
    sid = SID["tk", y]
    eps, es, rev, sh, ss = hist(y)
    ocf, _ = row(p, r"(?:Total|Net cash) provided by operating activities", 3)
    cap, _ = row(p, r"Capital expenditures", 3, r"CONSOLIDATED STATEMENTS OF CASH FLOWS", r"OPERATIONS|Operations")
    pt, _ = row(p, r"(?:INCOME BEFORE INCOME TAXES AND EQUITY INVESTMENTS|Income Before Income Taxes and Equity Investments)", 3, STMT)
    tx, _ = row(p, r"Income taxes", 3, STMT)
    groups = []
    for s in SEG:
        v, _ = row(p, s.replace("Technologies", "[Tt]echnologies"), 3, r"SEGMENT DISCUSSION The following summary", r"Sales (?=North America)")
        groups.append([s, round(v[0] / 1000, 3), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in groups) - rev[y]) < 0.0015, (y, groups, rev[y])
    a = P[f"Q4 {y}"]["fy_actual"]
    (c,), _ = row(p, r"Currency", 1, r"Volume \|")   # the 10-K tabulates the year's currency effect in whole percent
    assert c == FYFX[y], (y, c)
    rate, dq = DIV[y]
    used = [k for k in sorted(eps) if k in EPS_CO]
    # the 'why' speaks for this 10-K alone: every 'cyclical' in it is said of its customers' businesses
    said = [text(p)[m.start() - 60:m.end()] for m in re.finditer(r"(?i)cyclical", text(p))]
    assert said and all("customers are in businesses that are cyclical" in x for x in said), (y, said)
    v = {
        "published": PUB(sid), "sources": [sid] + sorted({s for d_ in (es, ss) for s in d_.values() if s != sid}, key=lambda s: int(s[2:])),
        "company": "Praxair, Inc.", "exchange": "NYSE", "business_line": V12["business_line"],
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in eps},
        "eps_normalized": {str(k): v for k, v in eps.items()}, "eps_published": {str(k): PUB(es[k]) for k in eps},
        "eps_sources": {str(k): v for k, v in es.items()},
        "normalization": "diluted EPS before the cumulative effects of accounting changes, at the company's figure excluding only "
                         "one-offs where a filing prints it: " + "; ".join(f"FY{k % 100:02d} {EPS_CO[k][2]}" for k in used) +
                         "; the other years as reported",
        "revenue_usd_b": {str(k): v for k, v in rev.items()},
        "diluted_shares_m": {str(k): v for k, v in sh.items()}, "shares_published": {str(k): PUB(ss[k]) for k in sh},
        "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": a["op_margin"],
        "prev_fy_op_margin_note": f"FY{y % 100:02d} operating profit excluding the year's named items on sales",
        "prev_fy_pretax_margin": round(pt[0] / (rev[y] * 1000) * 100, 2), "tax_rate": round(tx[0] / pt[0], 4),
        "prev_fy_sales_growth": a["sales_growth"], "prev_fy_lc_growth": round(a["sales_growth"] - c, 1),
        "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.4f}".removesuffix("0") + f" a quarter: '{quote(p, dq)}' ({sid})",
        "groups": groups, "groups_basis": f"{y} sales by segment",
        "why": f"'{quote(p, WHY[y])}' The 10-K's risk factors: '{quote(p, CYC[y])}' It calls its customers' businesses cyclical, "
               "not its own",
        "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
        "fcf_label": f"FY{y % 100:02d}", "cash_return_text": quote(p, BUY[y]).replace("’", "'").replace("on July", "On July"),
        "pe_window_start": None}
    assert not re.search(r"(?i)\bcloud", text(p)), y
    v["cloud_note"] = f"the FY{y} 10-K ({sid}) never uses the word 'cloud'"
    for k, rx in ABSENT.items():
        assert not re.search(rx, text(p)), (y, k)
    # the later themes, each read on this 10-K's own words and printed only from the theme's live date (2015)
    reads = {"ECOMMERCE": f"ECOMMERCE is out of scope: the FY{y} 10-K names no e-commerce, and Praxair serves '{quote(p, "a diverse group of industries")}'"}
    if y >= 2014:
        reads["STREAMING"] = f"STREAMING is out of scope: the FY{y} 10-K names no streaming or television"
        assert not re.search(OWN, text(p)), (y, re.search(OWN, text(p)).group(0))
        (e_,), _ = row(p, "Energy", 1, r"(?i)Sales by End-?[ ]?Markets?")
        assert e_ == ENERGY[y], (y, e_)
        reads["ENERGY_TRANSITION"] = (
            f"ENERGY_TRANSITION is read as out of scope: Praxair supplies refiners and energy producers ({ENERGY[y]}% of {y} sales were to energy "
            f"customers) and the FY{y} 10-K names no reserves or refinery of its own; it says '{quote(p, H2[y])}' and reads climate rules as a cost: "
            f"'{quote(p, 'such regulations are expected to raise the costs of energy, which is a significant cost for Praxair')}'")
    v["theme_reads"] = reads
    assert (v["prev_fy_pretax_margin"], v["tax_rate"]) == (a["pretax_margin"], a["tax_rate"]), (y, v["prev_fy_pretax_margin"], v["tax_rate"], a)
    VINT.append(v)
assert [list(v["eps_normalized"].values()) for v in VINT] == [
    [2.10, 2.50, 3.00, 3.62, 4.20, 3.99, 4.74, 5.43, 5.57, 5.93], [2.50, 3.00, 3.62, 4.20, 3.99, 4.74, 5.43, 5.57, 5.93, 6.27],
    [3.00, 3.62, 4.20, 3.99, 4.74, 5.43, 5.57, 5.93, 6.27, 5.80], [3.62, 4.20, 3.99, 4.74, 5.43, 5.57, 5.93, 6.27, 5.80, 5.48]]

# ── the dividends a release's own 8-K declares with a rate (the OKE rule); the releases of Q4 2014, 2015 and 2016 give a percentage only ──
for q, rate, s in (("Q4 2013", 0.65, "The board of directors has also declared an 8% increase in Praxair’s quarterly dividend to 65 cents per share, "
                                     "payable on March 17, 2014"),
                   ("Q2 2015", 0.715, "has declared a quarterly dividend of 71.5 cents per share, unchanged from the previous quarter")):
    f["dividends"].append({"published": PUB(SID["rel", q]), "source": SID["rel", q], "quarterly": rate,
                           "quote": quote(path(REL[q], "EX-99.2*.rows.txt"), s)})

# ── the guides (each release's outlook, and a 10-K's where it adds the basis; the next quarter's EPS is display only) ──
G = []


def guide(q, fy, quotes, **kw):
    sid, p, doc = (SID["rel", q], RP[q], f"{q} release") if isinstance(q, str) else (SID["tk", q], K[q], f"FY{q} 10-K")
    G.append({"fy": fy, "published": PUB(sid), "source": sid, "doc": doc, "quote": " ".join(quote(p, s) + "." for s in quotes), **kw})


NQ = lambda o, y, a, b, w="": f"For the {o} quarter of {y}, Praxair expects {w}diluted earnings per share in the range of {a} to {b}"
SR = lambda lead, a, b: f"{lead}, Praxair expects sales in the range of {a} billion to {b} billion"
E = lambda a, b: f"The company expects diluted earnings per share to be in the range of {a} to {b}"
EY = lambda y, a, b, w="adjusted ": f"For full-year {y}, Praxair expects {w}diluted earnings per share to be in the range of {a} to {b}"
AS = "as guided, with no item excluded"
nq = lambda q, a, b: {"quarter": q, "range": [a, b]}
FXN = lambda s: f"'{s}'"
s14 = "This sales guidance assumes a negative currency impact of about 3% versus 2013"
guide("Q4 2013", 2014, [SR("For full year 2014", "$12.3", "$12.8"), s14, E("$6.25", "$6.55"), NQ("first", 2014, "$1.48", "$1.53")],
      rev_guide_usd_b=[12.3, 12.8], rev_note=FXN("assumes a negative currency impact of about 3% versus 2013"), eps_guide=[6.25, 6.55],
      eps_guide_note=AS, q_eps_guide=nq("Q1 2014", 1.48, 1.53))
guide("Q1 2014", 2014, [NQ("second", 2014, "$1.55", "$1.60"), SR("For the full year of 2014", "$12.4", "$12.8"), E("$6.30", "$6.50")],
      rev_guide_usd_b=[12.4, 12.8], eps_guide=[6.30, 6.50], eps_guide_note=AS, q_eps_guide=nq("Q2 2014", 1.55, 1.60))
guide("Q2 2014", 2014, [NQ("third", 2014, "$1.58", "$1.65"), SR("For the full year of 2014", "$12.4", "$12.7"), E("$6.30", "$6.45")],
      rev_guide_usd_b=[12.4, 12.7], eps_guide=[6.30, 6.45], eps_guide_note=AS, q_eps_guide=nq("Q3 2014", 1.58, 1.65))
guide("Q3 2014", 2014, [NQ("fourth", 2014, "$1.53", "$1.60"), SR("For the full year of 2014", "$12.3", "$12.4"), E("$6.23", "$6.30"),
                        "Fourth-quarter guidance excludes a potential pension settlement charge"],
      rev_guide_usd_b=[12.3, 12.4], eps_guide=[6.23, 6.30], eps_guide_note="excluding a potential fourth-quarter pension settlement charge",
      q_eps_guide=nq("Q4 2014", 1.53, 1.60))
guide("Q4 2014", 2015, [SR("For full-year 2015", "$12", "$12.4"), "This sales guidance assumes a negative currency impact of about 6% versus 2014",
                        E("$6.15", "$6.50"), NQ("first", 2015, "$1.39", "$1.47")],
      rev_guide_usd_b=[12.0, 12.4], rev_note=FXN("assumes a negative currency impact of about 6% versus 2014"), eps_guide=[6.15, 6.50],
      eps_guide_note=AS, q_eps_guide=nq("Q1 2015", 1.39, 1.47))
guide("Q1 2015", 2015, [SR("For full-year 2015", "$11.4", "$11.7"),
                        "This sales guidance assumes a negative currency impact of approximately 10% versus 2014", E("$5.90", "$6.15"),
                        NQ("second", 2015, "$1.40", "$1.48")],
      rev_guide_usd_b=[11.4, 11.7], rev_note=FXN("assumes a negative currency impact of approximately 10% versus 2014"), eps_guide=[5.90, 6.15],
      eps_guide_note=AS, q_eps_guide=nq("Q2 2015", 1.40, 1.48))
guide("Q2 2015", 2015, [NQ("third", 2015, "$1.42", "$1.49"),
                        "It also excludes the impact of pension settlement charges expected to be recorded in the third quarter",
                        EY(2015, "$5.80", "$5.95")],
      eps_guide=[5.80, 5.95], q_eps_guide=nq("Q3 2015", 1.42, 1.49),
      eps_guide_note="excluding the second quarter's cost reduction program and other charges and an expected pension settlement charge")
guide("Q3 2015", 2015, [NQ("fourth", 2015, "$1.45", "$1.52"), EY(2015, "$5.78", "$5.85")], eps_guide=[5.78, 5.85],
      eps_guide_note="excluding the cost reduction program and other charges and the pension settlement charge",
      q_eps_guide=nq("Q4 2015", 1.45, 1.52))
guide("Q4 2015", 2016, [EY(2016, "$5.30", "$5.70", ""), "This guidance assumes a negative currency impact of approximately 7% versus 2015",
                        NQ("first", 2016, "$1.20", "$1.28")],
      eps_guide=[5.30, 5.70], eps_guide_note=AS, q_eps_guide=nq("Q1 2016", 1.20, 1.28))
guide(2015, 2016, ["Diluted earnings per share are forecasted to be in the range of $5.30 to $5.70",
                   "This guidance excludes the impact of a bond redemption expected to occur in the first quarter"],
      eps_guide=[5.30, 5.70], eps_guide_note="excluding a bond redemption expected in the first quarter")
guide("Q1 2016", 2016, [NQ("second", 2016, "$1.32", "$1.39"), EY(2016, "$5.35", "$5.70")], eps_guide=[5.35, 5.70],
      eps_guide_note="excluding the first quarter's bond redemption charge", q_eps_guide=nq("Q2 2016", 1.32, 1.39))
guide("Q2 2016", 2016, [NQ("third", 2016, "$1.35", "$1.42", "adjusted "), EY(2016, "$5.45", "$5.60"),
                        "This full-year guidance excludes a $0.05 per share impact of a bond redemption charge taken in the first quarter and a "
                        "pension settlement expected to be recorded in the third quarter"],
      eps_guide=[5.45, 5.60], eps_guide_note="excluding the bond redemption charge and an expected pension settlement charge",
      q_eps_guide=nq("Q3 2016", 1.35, 1.42))
guide("Q3 2016", 2016, [NQ("fourth", 2016, "$1.36", "$1.43"), EY(2016, "$5.44", "$5.51"),
                        "This full-year guidance excludes a bond redemption charge taken in the first quarter and charges primarily related to a "
                        "cost reduction program in the third quarter"],
      eps_guide=[5.44, 5.51], eps_guide_note="excluding the bond redemption charge and the third quarter's cost reduction and other charges",
      q_eps_guide=nq("Q4 2016", 1.36, 1.43))
guide("Q4 2016", 2017, [EY(2017, "$5.45", "$5.80", ""), "This guidance assumes a negative currency impact of approximately 3%",
                        NQ("first", 2017, "$1.28", "$1.35")],
      eps_guide=[5.45, 5.80], eps_guide_note=AS, q_eps_guide=nq("Q1 2017", 1.28, 1.35))
guide(2016, 2017, ["Diluted earnings per share are forecasted to be in the range of $5.45 to $5.80",
                   "2017 EPS guidance does not include transaction costs related to the potential Linde merger"],
      eps_guide=[5.45, 5.80], eps_guide_note="excluding transaction costs related to the potential merger")
TC = "This full-year guidance excludes transaction costs related to the potential merger"
TN = "excluding transaction costs related to the potential merger"
guide("Q1 2017", 2017, [NQ("second", 2017, "$1.38", "$1.43"), EY(2017, "$5.55", "$5.80"), TC], eps_guide=[5.55, 5.80], eps_guide_note=TN,
      q_eps_guide=nq("Q2 2017", 1.38, 1.43))
guide("Q2 2017", 2017, [NQ("third", 2017, "$1.40", "$1.46"), EY(2017, "$5.63", "$5.75"), TC], eps_guide=[5.63, 5.75], eps_guide_note=TN,
      q_eps_guide=nq("Q3 2017", 1.40, 1.46))
guide("Q3 2017", 2017, ["For fourth-quarter 2017, Praxair expects diluted earnings per share in the range of $1.45 to $1.50",
                        EY(2017, "$5.78", "$5.83"),
                        "This range excludes transaction costs related to the proposed merger and a pension settlement charge"],
      eps_guide=[5.78, 5.83], eps_guide_note="excluding transaction costs related to the proposed merger and a pension settlement charge",
      q_eps_guide=nq("Q4 2017", 1.45, 1.50))
# a sales outlook is in no filing after the Q1 2015 release and its 10-Q: neither the later releases nor the outlooks of the 10-Qs and 10-Ks
SALES_OUT = re.compile(r"(?i)expects sales|sales are (?:forecasted|expected)|sales guidance|full-year sales in the")
for q in new:
    assert bool(SALES_OUT.search(text(RP[q]))) == (int(q[3:]) == 2014 or q in ("Q4 2013", "Q1 2015")), q
    assert q not in QP or bool(SALES_OUT.search(text(QP[q]))) == (int(q[3:]) == 2014 or q == "Q1 2015"), (q, "10-Q")
assert [bool(SALES_OUT.search(text(K[y]))) for y in K] == [True, True, False, False]

# ── the combination with Linde AG: text only while pending (the pending-deal rule), each step from the first Praxair 8-K or release that
# makes it public; the latest step in force is the one printed ──
for q in new[:12]:                                  # no filing before it speaks of a merger with the competitor its 10-Ks list
    assert not re.search(r"(?i)merge (?:with|of equals)|business combination with|potential merger", text(RP[q])), q
    assert q not in QP or not re.search(r"(?i)merge (?:with|of equals)|business combination with|potential merger|Linde AG", text(QP[q])), q
ONLY = "text only: no figure, guide or signal here includes it"
DEALS = []
for key, note in (
        (("deal", "term sheet"), "'" + quote(DP["term sheet"], "Praxair and Linde intend to combine in a merger of equals under a new holding company "
                                             "through an all-stock transaction and have signed a non-binding term sheet") + "' (Linde AG)"),
        (("deal", "agreement"), "a business combination agreement with Linde AG, under which '" +
         quote(DP["agreement"], "each share of Praxair common stock will be converted into the right to receive one Linde plc ordinary share") +
         "' of a new Irish holding company, subject to conditions"),
        (("deal", "vote"), "Praxair's stockholders '" + quote(DP["vote"], "approved each of the proposals relating to the proposed business combination of "
                                                              "Praxair with Linde Aktiengesellschaft") + "'; the agreement's other conditions stand"),
        (("rel", "Q3 2017"), "the agreed combination with Linde AG '" +
         quote(RP["Q3 2017"], "remains subject to the satisfaction of all other transaction closing conditions, including successfully completing Linde plc’s "
                              "exchange offer for Linde AG shares, and the receipt of all regulatory approvals") + "'")):
    sid = SID[key]
    DEALS.append({"published": PUB(sid), "source": sid, "note": f"pending ({sid}, {PUB(sid)}): {note}; {ONLY}"})
quote(DP["agreement"], "a new Irish holding company, Zamalight plc, to be renamed Linde plc")
# read and not encoded: the notice of 2015-01-16 sizes a fourth-quarter charge and its effect on 2015, and guides no figure
quote(path("0001157523-15-000127", "EX-99.1*.rows.txt"), "will reduce the Company’s full-year 2015 revenues by approximately $100 million and diluted "
                                                         "earnings per share by about $0.07 as compared to 2014")

# ── the price series against the company's own price tables ──
QEND = {"First": "03-31", "Second": "06-30", "Third": "09-30", "Fourth": "12-31"}
checked = 0
for y, p in K.items():
    for yy in (y, y - 1):
        for k, end in QEND.items():
            v, _ = row(p, f"{k} Quarter", 4, r"Market Price \| Trading ?High", rf"(?<!\d){yy}(?!\d)")
            day = max(d for d in TDAYS if d <= f"{yy}-{end}")
            assert abs(CLOSE[day] - v[2]) < 0.006, (yy, k, CLOSE[day], v[2])
            checked += 1

f["_doc"] = old["_doc"].replace("2008-2013 retrospective", "2008-2017 retrospective").replace(
    "gen_lin.py and gen_lin_2010.py from", "gen_lin.py, gen_lin_2010.py and gen_lin_2014.py from")
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["pending_deals"] = DEALS
for k, v in old.items():                            # every earlier fact unchanged, in its place
    if k == "_doc":
        assert f[k] != v
    elif isinstance(v, dict):
        assert {x: f[k][x] for x in v} == v and (k == "sources" or f[k] == v), k
    elif isinstance(v, list):
        assert f[k][:len(v)] == v, k
    else:
        assert f[k] == v, k
assert set(f) == set(old) | {"pending_deals"} and all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "LIN.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_lin_2014.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DEALS)} pending-deal texts; "
      f"{checked} quarter-end closes equal the company's; checklist {sum(len(set(v)) for v in CHECK.values())} strings -> {ck}")
for q in new:
    x = P[q]
    print(f"  {q} {x['published']} sales {x['sales_pct']:+.1f} lc {x['lc_pct']} eps {x['eps_pct']:+.1f} bp {x['op_margin_bp']:+.0f} roc {x['roc_bp']:+.0f}")
