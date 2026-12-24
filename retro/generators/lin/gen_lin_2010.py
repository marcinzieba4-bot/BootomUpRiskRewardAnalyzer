#!/usr/bin/env python3
"""Extend retro/facts/LIN.json with 2010-2013 (Praxair, Inc.'s filings accepted 2010-01-27 to 2013-12-31), asserting that every
earlier fact is unchanged. Same discipline as gen_lin.py: every raw figure is read from its own filing by the label of its row, the
matched text is kept in the fact and written to the verbatim checklist, every rate, margin and change is computed, and every quoted
sentence is asserted present word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (outside the repo):

    python3 retro/tools/edgar.py index 884905 <dir>
    python3 retro/tools/edgar.py fetch 884905 <dir> --from 2010-01-01 --to 2014-02-28 --forms 8-K 10-Q 10-K

    python3 -I retro/generators/lin/gen_lin_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/LIN.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_lin_2010.json

--facts-in is the 2008-2009 sheet gen_lin.py writes (default: retro/facts/LIN.json, which must then hold 2008-2009 only).
(The fetch reaches 2014-02-28 only so the listing is complete; nothing accepted after 2013-12-31 is read.)
What the batch reads and decides is in retro/README.md, "LIN 2010-2013".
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
CIK = 884905
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("LIN")
off = chart["meta"]["gmtoffset"]
CLOSE = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c
         for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None}
TDAYS = sorted(CLOSE)
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "LIN.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
REL = {"Q4 2009": "0001157523-10-000343", "Q1 2010": "0001157523-10-002392", "Q2 2010": "0001157523-10-004335",
       "Q3 2010": "0001157523-10-006134", "Q4 2010": "0001157523-11-000374", "Q1 2011": "0001157523-11-002319",
       "Q2 2011": "0001157523-11-004276", "Q3 2011": "0001157523-11-005975", "Q4 2011": "0001193125-12-022941",
       "Q1 2012": "0001157523-12-002052", "Q2 2012": "0001157523-12-003827", "Q3 2012": "0001157523-12-005291",
       "Q4 2012": "0001157523-13-000219", "Q1 2013": "0001157523-13-001940", "Q2 2013": "0001157523-13-003463",
       "Q3 2013": "0001157523-13-005092"}
TK = {2009: "0001193125-10-038766", 2010: "0001193125-11-043054", 2011: "0001193125-12-087618", 2012: "0000884905-13-000011"}
# from the first quarter of 2012 the release's statement has no currency note; the quarter's 10-Q, filed the same day, tabulates the
# currency effect in whole percent (the fourth quarter has no 10-Q and its release gives no figure)
TQ = {"Q1 2012": "0001193125-12-181505", "Q2 2012": "0001193125-12-313986", "Q3 2012": "0001193125-12-432875",
      "Q1 2013": "0000884905-13-000051", "Q2 2013": "0000884905-13-000096", "Q3 2013": "0000884905-13-000115"}
DIV8K = "0001193125-12-022941"
SOURCES, SID = {}, {}
items = [(ROWS[a][1], ("rel", q), a) for q, a in REL.items()] + [(ROWS[a][1], ("tk", y), a) for y, a in TK.items()] + \
        [(ROWS[a][1], ("tq", q), a) for q, a in TQ.items()]
n0 = max(int(k[2:]) for k in old["sources"])
for i, (_, key, acc) in enumerate(sorted(items)):
    sid, (kind, k) = f"PX{n0 + 1 + i}", key
    day, when = pub(acc)
    title, sup = {
        "rel": (f"Praxair {k} earnings release (8-K Item 2.02, exhibit 99.1)",
                f"the {k} print: the statement of income, " + ("the currency effect on sales, " if kind == "rel" and int(k[3:]) < 2012 else "") +
                "the company's adjusted figures, the return on capital by quarter, the outlook" +
                ("; exhibit 99.3 of the same 8-K: the dividend declared" if k == "Q4 2011" else "")),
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
for q in TQ:
    assert PUB(SID["tq", q]) == PUB(SID["rel", q]), (q, "the 10-Q counts from the release's own day")

# ── EPS: diluted, at the company's figure excluding only one-offs where a filing prints it (the ACN rule); every year of the range has
# one, in its own fourth-quarter release (each item excluded is named there) ──
EO, EE, SI = r"Reported operating profit \|", r"Reported diluted EPS \|", r"(?i)CONSOLIDATED STATEMENTS OF INCOME"
adj_oi = lambda q, n: row(RP[q], r"Adjusted operating profit", n, EO)
adj_e = lambda q, n: row(RP[q], r"Adjusted diluted EPS", n, EE)
EPS_CO = {2005: (2.50, "PX13", None), 2008: (4.20, "PX22", None)}
for y, want, words, quotes in (
        (2009, 3.99, "excluding the third quarter's Brazil tax amnesty program and other charges, a net benefit of $0.02 (the Q4 2009 release; "
                     "$4.01 with them)", ["Adjusted diluted earnings per share, excluding a 2 cent tax benefit, was $3.99"]),
        (2010, 4.74, "excluding the Spanish income tax settlement ($0.80), a business divestiture charge ($0.13), the Venezuela currency "
                     "devaluation ($0.08) and a repatriation tax benefit ($0.11) (the Q4 2010 release; $3.84 with them)",
         ["Spanish income tax settlement (a) | - | (250) | 250 | 0.80 Business divestiture (b) | 58 | 18 | 40 | 0.13 Repatriation tax benefit "
          "(c) | - | 35 | (35) | (0.11) Venezuela currency devaluation (d) | 27 | 1 | 26 | 0.08",
          "Adjusted Non-GAAP* | 2,167 | 572 | 1,476 | 4.74"]),
        (2011, 5.43, "excluding the fourth quarter's gain on an acquisition ($0.12) and its cost reduction program ($0.10) (the Q4 2011 "
                     "release; $5.45 with them)", ["Adjusted diluted earnings per share was $5.43, 15% above the prior year.",
                                                   "$0.12 per diluted share) related to a gain on acquisition",
                                                   "$0.10 per diluted share) related to the 2011 cost reduction program"]),
        (2012, 5.57, "excluding the third quarter's income tax benefit ($0.18), cost reduction program ($0.12) and pension settlement ($0.02) "
                     "(the Q4 2012 release; $5.61 with them)",
         ["On an adjusted basis, full-year net income was $1,681 million and diluted earnings per share was $5.57",
          "$0.12 per diluted share) related to the 2012 cost reduction program", "$0.02 per diluted share) related to pension settlement",
          "an income tax benefit of $55 million, or $0.18 per diluted share"])):
    q = f"Q4 {y}"
    v, _ = adj_e(q, 3)
    assert v[0] == want, (y, v)
    for s in quotes:
        quote(RP[q], s)
    EPS_CO[y] = (want, SID["rel", q], f"${want:.2f} {words}")
for y in (2005, 2008):                             # the words of the 2008-2009 sheet
    t = next(v["normalization"] for v in reversed(old["history_vintages"]) if f"FY{y % 100:02d} $" in v["normalization"])
    EPS_CO[y] = EPS_CO[y][:2] + (re.search(rf"FY{y % 100:02d} (\$.*?with (?:it|them)\))", t).group(1),)

# ── the annual figures: each new 10-K's five-year summary ──
TAB = {}
EPSROW = {2009: 4.01, 2010: 3.84, 2011: 5.45, 2012: 5.61}
for y, p in K.items():
    t = text(p)
    starts = [m.start() for m in re.finditer(r"FIVE-YEAR FINANCIAL SUMMARY", t)
              if re.search(rf"{y}(?: ?\([a-z]\))?[\s|]+(?:\([a-z]\)[\s|]+)?{y - 1}", t[m.start():m.start() + 420])]
    assert len(starts) == 1, (y, starts)
    a, g = starts[0], {}
    g["sales"], _ = row(p, "Sales", 5, a)
    g["op"], _ = row(p, "Operating profit", 5, a)
    if y == 2009:                                   # its 2005 has a cumulative effect: the line before it
        g["eps"], _ = row(p, r"Income before cumulative effect of change in accounting principle", 5, a, r"Diluted earnings per share:")
    else:
        g["eps"], _ = row(p, r"Diluted earnings per share", 5, a)
    g["sh"], _ = row(p, r"Diluted shares outstanding", 5, a)
    TAB[y] = {k: {y - i: v[i] for i in range(5)} for k, v in g.items()}
    assert TAB[y]["eps"][y] == EPSROW[y], (y, TAB[y]["eps"])
V8 = old["history_vintages"][-1]                    # the FY2008 vintage: the years no new summary reports
assert V8["fy_label"] == "FY08"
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
            rev[y], sh[y], eps[y], es[y] = V8["revenue_usd_b"][s], V8["diluted_shares_m"][s], V8["eps_normalized"][s], V8["eps_sources"][s]
            (ss[y],) = by_pub[V8["shares_published"][s]]
    return eps, es, rev, sh, ss


# ── the prints ──
FX = r"Sales for the quarter(?: and (?:year(?:-to-date)?) periods?)? (increased|decreased) \$(\d+) million(?: and (?:(increased|decreased) )?\$(\d+) million, respectively,)? due to currency effects"
FX9 = r"Sales (increased|decreased) \$(\d+) million for the quarter and (increased|decreased) \$(\d+) million for the year-to-date period, due to currency effects"


def currency(q):
    """The currency effect on sales in $ millions (quarter, year to date), as the release's note to the statement states it."""
    p, i = RP[q], re.search(SI, text(RP[q])).end()
    m = min((m for m in (re.compile(x).search(text(p), i) for x in (FX, FX9)) if m), key=lambda m: m.start())
    CHECK.setdefault(p, []).append(m.group(0))
    s = lambda w: 1 if w == "increased" else -1
    c = s(m.group(1)) * int(m.group(2))
    return c, (None if m.group(4) is None else s(m.group(3) or m.group(1)) * int(m.group(4))), m.group(0)


# the adjusted columns: (figures in the row, this quarter's place or None if as reported, the year-ago quarter's place or None)
ADJ = {"Q4 2009": (5, None, 3), "Q1 2010": (2, 0, None), "Q3 2010": (3, None, 2), "Q4 2010": (5, 1, None), "Q1 2011": (3, None, 2),
       "Q4 2011": (5, 1, 3), "Q3 2012": (7, 1, None), "Q4 2012": (4, None, 3), "Q1 2013": (4, 0, None), "Q3 2013": (7, 1, 5)}
BITS = {"Q4 2009": "as reported; the year-ago quarter excluding its cost reduction program and other charges",
        "Q1 2010": "excluding the Venezuela currency devaluation charge of $27 million ($0.08 a share)",
        "Q3 2010": "as reported; the year-ago quarter excluding its Brazil tax amnesty program and other charges",
        "Q4 2010": "excluding the Spanish income tax settlement, a business divestiture charge and a repatriation tax benefit ($0.82 a share)",
        "Q1 2011": "as reported; the year-ago quarter excluding its Venezuela currency devaluation charge",
        "Q4 2011": "excluding a gain on an acquisition and cost reduction charges (a net gain of $0.02 a share); the year-ago quarter "
                   "excluding its tax settlement and other items",
        "Q3 2012": "excluding cost reduction charges, a pension settlement charge and an income tax benefit (a net gain of $0.04 a share)",
        "Q4 2012": "as reported; the year-ago quarter excluding its acquisition gain and cost reduction charges",
        "Q1 2013": "excluding the Venezuela currency devaluation charge of $23 million ($0.08 a share)",
        "Q3 2013": "excluding a pension settlement charge of $9 million ($0.02 a share); the year-ago quarter excluding its cost reduction, "
                   "pension settlement and tax items"}
quote(RP["Q1 2010"], "a $27 million pre-tax charge, or 8 cents of diluted earnings per share, related to currency devaluation in Venezuela")
quote(RP["Q4 2010"], "Total Non-GAAP Adjustments | 58 | (197) | 255 | 0.82")
quote(RP["Q3 2012"], "adjusted to exclude cost reduction charges, a pension settlement charge and an income tax benefit")
quote(RP["Q1 2013"], "a $23 million pre-tax charge, or 8 cents of diluted earnings per share, related to currency devaluation in Venezuela")
quote(RP["Q3 2013"], "a pension settlement charge of $9 million pre-tax, or 2 cents of diluted earnings per share")
QROC = r"After-tax return on capital \(ROC\)"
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
    fx, fxsrc = {"fx_m": None}, None
    if fy < 2012:
        fxq, fxy, t5 = currency(q)
        rows_.append(t5)
        fx, lc = {"fx_m": fxq}, pct1(sales[1], sales[0] - fxq)
        fxt = f"currency {'added' if fxq > 0 else 'took'} ${abs(fxq)}M {'to' if fxq > 0 else 'from'} sales"
    elif q in TQ:
        qs, _ = row(QP[q], r"SALES", 2, SI)
        assert qs == sales[:2], (q, "the 10-Q repeats the release's sales")
        (c,), t5 = row(QP[q], r"Currency", 1, r"Volume \|")
        fxsrc, fx, lc = SID["tq", q], {"fx_pct": int(c)}, round(pct1(sales[1], sales[0]) - c, 1)
        rows_.append(t5)
        fxt = f"currency {'added' if c > 0 else 'took'} {abs(int(c))}% {'to' if c > 0 else 'from'} sales (the quarter's 10-Q, {fxsrc})"
    else:
        lc, fxt = None, "the release gives no currency effect on the quarter's sales in numbers"
        i = re.search(SI, text(p)).start()
        assert not re.search(FX, text(p)) and "currency effects versus" not in text(p)[i:]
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
    m = [x for x in re.finditer(QROC + r"(?: ?\([a-z]\))?((?:[\s|%]*\d+\.\d)+)", text(p))]
    v = [float(x) for g_ in m for x in re.findall(r"\d+\.\d", g_.group(1))]
    for g_ in m:
        rows_.append(g_.group(0).strip())
        CHECK.setdefault(p, []).append(g_.group(0))
    roc, roc0 = v[0], v[4]                           # newest first: the fifth is a year earlier
    m1, m0 = round(oi / sales[0] * 100, 2), round(oi0 / sales[1] * 100, 2)
    note = f"operating profit ${oi:,.0f}M and diluted EPS ${e1:.2f} " + BITS.get(q, "as reported")
    if (oi, e1) != (op[0], ep[0]):
        note += f"; ${op[0]:,.0f}M and ${ep[0]:.2f} as reported"
    note += f"; {fxt}"
    if q == "Q3 2012":
        note += ("; the return on capital, '" + quote(p, "effective in the third quarter 2012") + "', is now 'based on a rolling four quarters "
                 "approach', the year-ago figure on the same basis")
        quote(p, "based on a rolling four quarters approach")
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
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": EPS_CO[fy][0], "revenue_usd_b": round(sales[2] / 1000, 3),
            "diluted_shares_m": round(sh[2] / 1000, 3), "op_margin": round(opy / sales[2] * 100, 2),
            "pretax_margin": round(pt[2] / sales[2] * 100, 2), "tax_rate": round(tx[2] / pt[2], 4),
            "sales_growth": pct1(sales[3], sales[2]), "lc_growth": pct1(sales[3], sales[2] - fxy) if fy < 2012 else None,
            "normalization_note": f"{y2} {EPS_CO[fy][2]}"}
        assert ep[2] == TAB[fy]["eps"][fy] and sales[2] == TAB[fy]["sales"][fy], (q, "the 10-K repeats the release")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in old["prints"] + PRINTS}
new = list(REL)
assert [P[q]["eps_q"] for q in new] == [1.09, 1.09, 1.19, 1.21, 1.25, 1.29, 1.38, 1.40, 1.36, 1.38, 1.42, 1.39, 1.38, 1.38, 1.49, 1.51]
assert [P[q]["raw"]["oi_m"] for q in new] == [512, 506, 547, 551, 563, 591, 627, 632, 619, 627, 636, 623, 616, 623, 665, 679], [P[q]["raw"]["oi_m"] for q in new]
assert [P[q]["roc"] for q in new] == [14.1, 13.6, 14.7, 14.7, 14.4, 14.4, 14.7, 14.8, 14.5, 14.2, 14.2, 14.2, 13.9, 13.3, 13.0, 12.8]
assert [P[q]["raw"].get("fx_m") for q in new[:9]] == [142, 142, 82, 4, -6, 50, 125, 119, -34]
assert [P[q]["raw"].get("fx_pct") for q in new[9:]] == [-2, -6, -7, None, -2, -1, -1]
# each year-ago column equals the year-ago release's own; the return on capital where its method is the same (the release of the third
# quarter of 2012 restates the earlier quarters on the new one)
for q in new:
    x, z = P[f"{q[:3]}{int(q[3:]) - 1}"]["raw"], P[q]["raw"]
    assert (x["rev_m"], x["oi_m"], x["eps_q"]) == (z["rev_prior_m"], z["oi_prior_m"], z["eps_q_prior"]), q
ROC_RESTATED = {q for q in new if P[f"{q[:3]}{int(q[3:]) - 1}"]["raw"]["roc"] != P[q]["raw"]["roc_prior"]}
assert ROC_RESTATED == {"Q4 2012", "Q1 2013", "Q2 2013"}, ROC_RESTATED

# ── the history vintages ──
SEG = ["North America", "Europe", "South America", "Asia", "Surface Technologies"]
WHY = "Praxair is the largest industrial gases supplier in North and South America, is rapidly growing in Asia, and has strong, " \
      "well-established businesses in Europe."
CYC = {y: "many of the company’s customers are in businesses that are cyclical in nature, such as the chemicals, " +
          ("electronics, " if y >= 2011 else "") + "metals and refining industries." for y in K}
DIV = {2009: (0.45, "On January 26, 2010, Praxair’s Board of Directors declared a dividend of $0.45 per share for the first quarter of 2010"),
       2010: (0.50, "On January 26, 2011, Praxair’s Board of Directors declared a dividend of $0.50 per share for the first quarter of 2011"),
       2011: (0.55, "On January 24, 2012, Praxair’s Board of Directors declared a dividend of $0.55 per share for the first quarter of 2012"),
       2012: (0.60, "On January 22, 2013, Praxair’s Board of Directors declared a dividend of $0.60 per share for the first quarter of 2013")}
BUY = {2009: "On July 23, 2008, the company’s board of directors approved a share repurchase program authorizing the company to repurchase "
             "$1 billion of common stock",
       2010: "On July 28, 2010, the company announced that the company’s board of directors approved a new $1.5 billion share repurchase "
             "program",
       2011: "On January 24, 2012, the company’s board of directors approved the repurchase of an additional $1.5 billion of its common stock",
       2012: "On January 24, 2012, the Company’s board of directors approved the repurchase of $1.5 billion of its common stock"}
GAAP_YEARS = {2000: "FY00 with $0.73 a share of repositioning and special charges", 2001: "FY01 with $0.35 of restructuring and other actions"}
STMT = r"CONSOLIDATED STATEMENTS OF INCOME (?:PRAXAIR, INC. AND SUBSIDIARIES )?\((?:Dollar amounts in millions|Millions of dollars)"
VINT = []
for y, p in K.items():
    sid = SID["tk", y]
    eps, es, rev, sh, ss = hist(y)
    ocf, _ = row(p, r"Total provided by operating activities", 3)
    cap, _ = row(p, r"Capital expenditures", 3, r"CONSOLIDATED STATEMENTS OF CASH FLOWS", r"OPERATIONS|Operations")
    pt, _ = row(p, r"(?:INCOME BEFORE INCOME TAXES AND EQUITY INVESTMENTS|Income Before Income Taxes and Equity Investments)", 3, STMT)
    tx, _ = row(p, r"Income taxes", 3, STMT)
    groups = []
    for s in SEG:
        v, _ = row(p, s.replace("Technologies", "[Tt]echnologies"), 3, r"SEGMENT DISCUSSION The following summary", r"Sales (?=North America)")
        groups.append([s, round(v[0] / 1000, 3), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in groups) - rev[y]) < 0.0015, (y, groups, rev[y])
    a = P[f"Q4 {y}"]["fy_actual"]
    lcg = a["lc_growth"]
    if y == 2012:                                   # the 10-K tabulates the year's currency effect in whole percent
        (c,), _ = row(p, r"Currency", 1, r"Volume \|")
        assert c == -4
        lcg = round(a["sales_growth"] - c, 1)
    rate, dq = DIV[y]
    used = [k for k in sorted(eps) if k in EPS_CO]
    gaap = [GAAP_YEARS[k] for k in GAAP_YEARS if k in eps]
    # the 'why' speaks for this 10-K alone: every 'cyclical' in it is said of its customers' businesses
    said = [text(p)[m.start() - 60:m.end()] for m in re.finditer(r"(?i)cyclical", text(p))]
    assert said and all("customers are in businesses that are cyclical" in x for x in said), (y, said)
    v = {
        "published": PUB(sid), "sources": [sid] + sorted({s for d_ in (es, ss) for s in d_.values() if s != sid}, key=lambda s: int(s[2:])),
        "company": "Praxair, Inc.", "exchange": "NYSE", "business_line": V8["business_line"],
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in eps},
        "eps_normalized": {str(k): v for k, v in eps.items()}, "eps_published": {str(k): PUB(es[k]) for k in eps},
        "eps_sources": {str(k): v for k, v in es.items()},
        "normalization": "diluted EPS before the cumulative effects of accounting changes, at the company's figure excluding only "
                         "one-offs where a filing prints it: " + "; ".join(f"FY{k % 100:02d} {EPS_CO[k][2]}" for k in used) +
                         "; the other years as reported" +
                         (f" ({', '.join(gaap)}, before the split: no filing public by this 10-K prints EPS without only those)" if gaap else ""),
        "revenue_usd_b": {str(k): v for k, v in rev.items()},
        "diluted_shares_m": {str(k): v for k, v in sh.items()}, "shares_published": {str(k): PUB(ss[k]) for k in sh},
        "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": a["op_margin"],
        "prev_fy_op_margin_note": f"FY{y % 100:02d} operating profit excluding the year's named items on sales",
        "prev_fy_pretax_margin": round(pt[0] / (rev[y] * 1000) * 100, 2), "tax_rate": round(tx[0] / pt[0], 4),
        "prev_fy_sales_growth": a["sales_growth"], "prev_fy_lc_growth": lcg,
        "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.3f} a quarter: '{quote(p, dq)}' ({sid})",
        "groups": groups, "groups_basis": f"{y} sales by segment",
        "why": f"'{quote(p, WHY)}' The 10-K's risk factors: '{quote(p, CYC[y])}' It calls its customers' businesses cyclical, "
               "not its own",
        "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
        "fcf_label": f"FY{y % 100:02d}", "cash_return_text": quote(p, BUY[y]).replace("’", "'"), "pe_window_start": None}
    if y >= 2011:                                   # the vintages in scope from CLOUD's live date (2012-10-30)
        assert not re.search(r"(?i)\bcloud", text(p)), y
        v["cloud_note"] = f"the FY{y} 10-K ({sid}) never uses the word 'cloud'"
    assert (v["prev_fy_pretax_margin"], v["tax_rate"]) == (a["pretax_margin"], a["tax_rate"]), (y, v["prev_fy_pretax_margin"], v["tax_rate"], a)
    VINT.append(v)
assert [list(v["eps_normalized"].values()) for v in VINT] == [
    [1.13, 1.32, 1.66, 1.77, 2.10, 2.50, 3.00, 3.62, 4.20, 3.99], [1.32, 1.66, 1.77, 2.10, 2.50, 3.00, 3.62, 4.20, 3.99, 4.74],
    [1.66, 1.77, 2.10, 2.50, 3.00, 3.62, 4.20, 3.99, 4.74, 5.43], [1.77, 2.10, 2.50, 3.00, 3.62, 4.20, 3.99, 4.74, 5.43, 5.57]]

# ── the dividend the fourth-quarter 2011 release's own 8-K declares, before the 10-K (the OKE rule) ──
P3 = path(DIV8K, "EX-99.3*.rows.txt")
f["dividends"].append({"published": PUB(SID["rel", "Q4 2011"]), "source": SID["rel", "Q4 2011"], "quarterly": 0.55,
                       "quote": quote(P3, "The board of directors also has declared a 10% increase in Praxair’s quarterly dividend to 55 cents "
                                          "per share, payable on March 15, 2012")})

# ── the guides (each release's outlook; the fiscal year's figures are method inputs, the next quarter's EPS is display only) ──
G = []


def rel(q, fy, quotes, **kw):
    sid = SID["rel", q]
    G.append({"fy": fy, "published": PUB(sid), "source": sid, "doc": f"{q} release",
              "quote": " ".join(quote(RP[q], s) + "." for s in quotes), **kw})


NQ = lambda o, y, a, b, w="": f"For the {o} quarter of {y}, Praxair expects {w}diluted earnings per share in the range of {a} to {b}"
AREA = lambda y, x: f"For the full year of {y}, Praxair expects sales in the area of {x}"
E = lambda a, b, w="": f"The company expects {w}diluted earnings per share to be in the range of {a} to {b}"
AS = "as guided, with no item excluded"
VEN10 = "excluding the first quarter's Venezuela currency devaluation charge"
rel("Q4 2009", 2010, [NQ("first", 2010, "$1.05", "$1.10", "adjusted "), AREA(2010, "$10 billion"),
                      E("$4.43", "$4.63", "adjusted ") + "*, excluding the 8 cent impact from Venezuela currency devaluation in the first "
                      "quarter, and any potential effect from the State of Rio de Janeiro tax amnesty program"],
    rev_guide_usd_b=[10.0, 10.0], eps_guide=[4.43, 4.63], eps_guide_note=VEN10 + " and any effect of a Rio de Janeiro tax amnesty program",
    q_eps_guide={"quarter": "Q1 2010", "range": [1.05, 1.10]})
rel("Q1 2010", 2010, [NQ("second", 2010, "$1.10", "$1.15"), AREA(2010, "$10 billion"),
                      E("$4.50", "$4.65", "adjusted ") + ",* excluding the 8-cent impact from Venezuela currency devaluation in the first quarter"],
    rev_guide_usd_b=[10.0, 10.0], eps_guide=[4.50, 4.65], eps_guide_note=VEN10, q_eps_guide={"quarter": "Q2 2010", "range": [1.10, 1.15]})
rel("Q2 2010", 2010, [NQ("third", 2010, "$1.15", "$1.20"), AREA(2010, "$10 billion"),
                      "The company is raising its guidance for adjusted diluted earnings per share to a range of $4.60 to $4.70"],
    rev_guide_usd_b=[10.0, 10.0], eps_guide=[4.60, 4.70], eps_guide_note=VEN10, q_eps_guide={"quarter": "Q3 2010", "range": [1.15, 1.20]})
rel("Q3 2010", 2010, [NQ("fourth", 2010, "$1.18", "$1.23"), AREA(2010, "$10 billion"),
                      "The company is raising its guidance for adjusted diluted earnings per share to a range of $4.67 to $4.72"],
    rev_guide_usd_b=[10.0, 10.0], eps_guide=[4.67, 4.72], eps_guide_note=VEN10, q_eps_guide={"quarter": "Q4 2010", "range": [1.18, 1.23]})
rel("Q4 2010", 2011, [NQ("first", 2011, "$1.23", "$1.28"), AREA(2011, "$11 billion"), E("$5.25", "$5.40")],
    rev_guide_usd_b=[11.0, 11.0], eps_guide=[5.25, 5.40], eps_guide_note=AS, q_eps_guide={"quarter": "Q1 2011", "range": [1.23, 1.28]})
rel("Q1 2011", 2011, [NQ("second", 2011, "$1.33", "$1.38"), AREA(2011, "$11 billion"), E("$5.35", "$5.45")],
    rev_guide_usd_b=[11.0, 11.0], eps_guide=[5.35, 5.45], eps_guide_note=AS, q_eps_guide={"quarter": "Q2 2011", "range": [1.33, 1.38]})
rel("Q2 2011", 2011, [NQ("third", 2011, "$1.35", "$1.40"), AREA(2011, "$11.2 billion"),
                      "Full-year 2011 diluted EPS guidance increased to $5.40 - $5.50"],
    rev_guide_usd_b=[11.2, 11.2], eps_guide=[5.40, 5.50], eps_guide_note=AS, q_eps_guide={"quarter": "Q3 2011", "range": [1.35, 1.40]})
rel("Q3 2011", 2011, [NQ("fourth", 2011, "$1.33", "$1.38"),
                      AREA(2011, "$11.2 billion") + " and diluted earnings per share in the range of $5.40 to $5.45"],
    rev_guide_usd_b=[11.2, 11.2], eps_guide=[5.40, 5.45], eps_guide_note=AS, q_eps_guide={"quarter": "Q4 2011", "range": [1.33, 1.38]})
rel("Q4 2011", 2012, [NQ("first", 2012, "$1.33", "$1.38"), AREA(2012, "$11.7 to $12 billion, up 4% to 7%"),
                      "On an underlying basis, Praxair is expecting to sustain sales growth of 8% to 12%, similar to 2011, from volume, price, "
                      "project start-ups and acquisitions",
                      "However, at current exchange rates sales growth is expected to be negatively impacted by about 5% due to currency "
                      "translation which is reflected in our guidance", E("$5.70", "$5.90")],
    rev_guide_pct=[4, 7], rev_note="'$11.7 to $12 billion'; 'negatively impacted by about 5% due to currency translation'",
    eps_guide=[5.70, 5.90], eps_guide_note=AS, q_eps_guide={"quarter": "Q1 2012", "range": [1.33, 1.38]})
rel("Q1 2012", 2012, [NQ("second", 2012, "$1.40", "$1.45"),
                      "For the full year of 2012, Praxair expects sales in the range of $11.6 to $11.9 billion", E("$5.75", "$5.90")],
    rev_guide_usd_b=[11.6, 11.9], eps_guide=[5.75, 5.90], eps_guide_note=AS, q_eps_guide={"quarter": "Q2 2012", "range": [1.40, 1.45]})
rel("Q2 2012", 2012, [NQ("third", 2012, "$1.35", "$1.40"),
                      "For the full year of 2012, the company expects diluted earnings per share to be in the range of $5.60 to $5.70 at current "
                      "exchange rates",
                      "The third quarter and 2012 full-year diluted earnings per share guidance excludes the impact of potential restructuring "
                      "and pension settlement costs",
                      "For the full year of 2012, Praxair expects sales in the range of $11.2 to $11.5 billion, which on a year-over-year "
                      "comparison basis reflects negative cost pass-through and currency effects"],
    rev_guide_usd_b=[11.2, 11.5], rev_note="'reflects negative cost pass-through and currency effects'", eps_guide=[5.60, 5.70],
    eps_guide_note="excluding potential restructuring and pension settlement costs", q_eps_guide={"quarter": "Q3 2012", "range": [1.35, 1.40]})
rel("Q3 2012", 2012, ["For the fourth quarter of 2012, Praxair expects diluted earnings per share to be in the range of $1.35 to $1.40",
                      AREA(2012, "$11.2 billion, which on a year-over-year comparison basis reflects negative currency effects and cost "
                                 "pass-through"),
                      "For the full year of 2012, the company expects adjusted diluted earnings per share to be in the range of $5.54 to $5.59"],
    rev_guide_usd_b=[11.2, 11.2], rev_note="'reflects negative currency effects and cost pass-through'", eps_guide=[5.54, 5.59],
    eps_guide_note="excluding the third quarter's cost reduction charges, pension settlement charge and income tax benefit",
    q_eps_guide={"quarter": "Q4 2012", "range": [1.35, 1.40]})
rel("Q4 2012", 2013, [AREA(2013, "$12 billion"), E("$5.85", "$6.10"), NQ("first", 2013, "$1.35", "$1.40")],
    rev_guide_usd_b=[12.0, 12.0], eps_guide=[5.85, 6.10], eps_guide_note=AS, q_eps_guide={"quarter": "Q1 2013", "range": [1.35, 1.40]})
VEN13 = "excluding the first quarter's Venezuela currency devaluation charge"
rel("Q1 2013", 2013, [NQ("second", 2013, "$1.45", "$1.50"), AREA(2013, "$12 billion"), E("$5.90", "$6.05", "adjusted ")],
    rev_guide_usd_b=[12.0, 12.0], eps_guide=[5.90, 6.05], eps_guide_note=VEN13, q_eps_guide={"quarter": "Q2 2013", "range": [1.45, 1.50]})
rel("Q2 2013", 2013, [NQ("third", 2013, "$1.48", "$1.53"),
                      "For the full year of 2013, the company expects adjusted diluted earnings per share to be in the range of $5.90 to $6.00",
                      "They also exclude an expected pension settlement charge in the third quarter of about $9 million",
                      "Praxair expects full-year sales in the area of $12 billion"],
    rev_guide_usd_b=[12.0, 12.0], eps_guide=[5.90, 6.00], eps_guide_note=VEN13 + " and an expected pension settlement charge",
    q_eps_guide={"quarter": "Q3 2013", "range": [1.48, 1.53]})
rel("Q3 2013", 2013, [NQ("fourth", 2013, "$1.52", "$1.57"),
                      "For the full year of 2013, the company expects diluted earnings per share to be in the range of $5.80 to $5.85 and adjusted "
                      "diluted earnings per share to be in the range of $5.90 to $5.95",
                      "Praxair expects full-year sales in the area of $12 billion"],
    rev_guide_usd_b=[12.0, 12.0], eps_guide=[5.90, 5.95],
    eps_guide_note="excluding the Venezuela currency devaluation charge and the third quarter's pension settlement charge",
    q_eps_guide={"quarter": "Q4 2013", "range": [1.52, 1.57]})
# read and not encoded: the 8-Ks of 2010-12-15 and 2013-03-01 leave the quarter's guide where it was
quote(path("0000950123-10-113696", "EX-99*.rows.txt"), "reaffirms its previous fourth-quarter diluted earnings per share guidance of $1.18 to $1.23")
quote(path("0001157523-13-001178", "EX-99.1*.rows.txt"), "the company expects its first-quarter guidance to remain in the range of $1.35 to $1.40")

# ── the price series against the company's own price tables ──
QEND = {"First": "03-31", "Second": "06-30", "Third": "09-30", "Fourth": "12-31"}
checked = 0
for y, p in K.items():
    for yy in (y, y - 1):
        for k, end in QEND.items():
            v, _ = row(p, f"{k} Quarter", 4, r"Market Price \| TradingHigh", rf"(?<!\d){yy}(?!\d)")
            day = max(d for d in TDAYS if d <= f"{yy}-{end}")
            assert abs(CLOSE[day] - v[2]) < 0.006, (yy, k, CLOSE[day], v[2])
            checked += 1

f["_doc"] = old["_doc"].replace("2008-2009 retrospective", "2008-2013 retrospective").replace(
    "retro/generators/lin/gen_lin.py from", "retro/generators/lin/gen_lin.py and gen_lin_2010.py from")
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
for k, v in old.items():                            # every earlier fact unchanged, in its place
    if k == "_doc":
        assert f[k] != v
    elif isinstance(v, dict):
        assert {x: f[k][x] for x in v} == v and (k == "sources" or f[k] == v), k
    elif isinstance(v, list):
        assert f[k][:len(v)] == v, k
    else:
        assert f[k] == v, k
assert set(f) == set(old) and all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "LIN.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_lin_2010.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; {checked} quarter-end closes "
      f"equal the company's; checklist {sum(len(set(v)) for v in CHECK.values())} strings -> {ck}")
for q in new:
    x = P[q]
    print(f"  {q} {x['published']} sales {x['sales_pct']:+.1f} lc {x['lc_pct']} eps {x['eps_pct']:+.1f} bp {x['op_margin_bp']:+.0f} roc {x['roc_bp']:+.0f}")
