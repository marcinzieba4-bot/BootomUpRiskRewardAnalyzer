#!/usr/bin/env python3
"""Extend retro/facts/LIN.json with 2018-2021 (Praxair, Inc.'s filings to its last 10-Q, 2018-11-09, and Linde plc's from the combination of
2018-10-31), asserting that every earlier fact is unchanged. Same discipline as gen_lin_2014.py: every raw figure is read from its own
filing by the label of its row, the matched text is kept in the fact and written to the verbatim checklist, every rate, margin and change
is computed, and every quoted sentence is asserted present word for word. The downloads (outside the repo):

    python3 retro/tools/edgar.py index 884905 <px>;  python3 retro/tools/edgar.py index 1707925 <lin>
    python3 retro/tools/edgar.py fetch 884905 <px> --from 2018-01-01 --to 2018-12-31 --forms 8-K 10-Q 10-K
    python3 retro/tools/edgar.py fetch 1707925 <lin> --from 2018-10-01 --to 2021-12-31 --forms 8-K 10-Q 10-K 8-K/A 8-K12B

    python3 -I retro/generators/lin/gen_lin_2018.py --filings <px> --linde <lin> [--facts-in <2008-2017 sheet>] [--out retro/facts/LIN.json]
    python3 -I retro/tools/verbatim.py <px>/checklist_lin_2018.json

--facts-in is the 2008-2017 sheet gen_lin_2014.py writes (default: retro/facts/LIN.json, which must then hold 2008-2017 only).
What the batch reads and decides is in retro/README.md, "LIN 2018-2021".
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
_ap.add_argument("--filings", required=True, help="Praxair, Inc.'s downloads (CIK 884905)")
_ap.add_argument("--linde", required=True, help="Linde plc's downloads (CIK 1707925)")
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = [os.path.abspath(A.filings), os.path.abspath(A.linde)]
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
ROWS, CIK = {}, {}
for d, cik in zip(SP, (884905, 1707925)):
    for r in json.load(open(os.path.join(d, "allrows.json"))):
        if START <= r[0] <= CUT and r[3] not in ROWS:
            ROWS[r[3]], CIK[r[3]] = r, cik
chart = retro_tool.chart("LIN")
off = chart["meta"]["gmtoffset"]
CLOSE = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c
         for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None}
TDAYS = sorted(CLOSE)
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "LIN.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


# ── the readers of gen_lin.py ──
def path(acc, pat):
    hits = [x for d in SP for x in glob.glob(os.path.join(d, "*", acc, pat))]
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
fig = lambda s: num(re.findall(NUM, s)[-1])         # the last figure of a quoted row

# ── the sources, numbered in the order they became public ──
REL = {"Q4 2017": "0001157523-18-000107", "Q1 2018": "0001157523-18-000813", "Q2 2018": "0001157523-18-001532",
       "Q3 2018": "0001193125-18-323401", "Q1 2019": "0001654954-19-005678", "Q2 2019": "0001654954-19-008830",
       "Q3 2019": "0001654954-19-012701", "Q4 2019": "0001654954-20-001414", "Q1 2020": "0001654954-20-004993",
       "Q2 2020": "0001654954-20-008149", "Q3 2020": "0001654954-20-011857", "Q4 2020": "0001654954-21-001193",
       "Q1 2021": "0001654954-21-005179", "Q2 2021": "0001654954-21-008345", "Q3 2021": "0001654954-21-011422"}
TK = {2017: "0000884905-18-000014", 2018: "0001628280-19-003050", 2019: "0001707925-20-000015", 2020: "0001628280-21-003574"}
TQ = {"Q1 2018": "0000884905-18-000030", "Q2 2018": "0000884905-18-000063", "Q3 2018": "0000884905-18-000090",
      "Q1 2019": "0001628280-19-006519", "Q3 2019": "0001707925-19-000076", "Q1 2020": "0001707925-20-000047",
      "Q2 2020": "0001628280-20-011079", "Q3 2020": "0001628280-20-015678", "Q1 2021": "0001628280-21-009226",
      "Q2 2021": "0001628280-21-015013", "Q3 2021": "0001628280-21-020801"}
DEAL = {"timing": "0001157523-18-000142", "phase two": "0001193125-18-048067", "Europe sale": "0001193125-18-215495",
        "conditions": "0001157523-18-002086", "close": "0001193125-18-313073", "acquirer": "0001707925-18-000033"}
DEAL_TITLE = {
    "timing": ("Praxair, Inc. 8-K of 2018-01-29 (Item 8.01, exhibit 99.1)", "the expected timing of the combination with Linde AG"),
    "phase two": ("Praxair, Inc. 8-K of 2018-02-16 (Item 8.01)", "the European Commission's Phase II review of the combination"),
    "Europe sale": ("Praxair, Inc. 8-K of 2018-07-10 (Item 1.01)", "the agreement to sell most of Praxair's European businesses"),
    "conditions": ("Praxair, Inc. 8-K of 2018-10-22 (Item 8.01, exhibit 99.1)", "the final closing conditions of the combination, satisfied"),
    "close": ("Linde plc 8-K of 2018-10-31 (Items 2.01, 3.01)", "the completed combination, the one-for-one exchange, the successor's listing"),
    "acquirer": ("Linde plc 10-Q for the third quarter of 2018", "Linde plc as Praxair's successor issuer; Praxair as the accounting acquirer")}
SOURCES, SID = {}, {}
items = [(ROWS[a][1], (k, q), a) for k, d in (("rel", REL), ("tk", TK), ("tq", TQ), ("deal", DEAL)) for q, a in d.items()]
n0 = max(int(k[2:]) for k in old["sources"])
for i, (_, key, acc) in enumerate(sorted(items)):
    sid, (kind, k) = f"PX{n0 + 1 + i}", key
    day, when = pub(acc)
    who = "Praxair" if CIK[acc] == 884905 else "Linde plc"
    inc = "Praxair, Inc." if CIK[acc] == 884905 else "Linde plc"
    title, sup = DEAL_TITLE[k] if kind == "deal" else {
        "rel": (f"{who} {k} earnings release (8-K Item 2.02, exhibit 99" + (")" if k == "Q2 2021" else ".1)"),
                f"the {k} print" + (": the text, the adjusted outlook (the tables are in the 10-Q)" if k == "Q3 2019" else
                                    ": the statement of income, the reconciliations")),
        "tk": (f"{inc} FY{k} 10-K", f"history vintage FY{k}" + ("; the fourth quarter of 2018, which no release prints" if k == 2018 else "")),
        "tq": (f"{inc} {k} 10-Q", "the currency effect on the quarter's sales, in whole percent" +
               ("; the pro forma statement of income" if k == "Q3 2019" else ""))}[kind]
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK[acc]}/{acc.replace('-', '')}/{acc}.txt", "supports": sup}
    SID[key] = sid
f["sources"].update(SOURCES)
PUB = lambda sid: f["sources"][sid]["published"]
RP = {q: path(a, "EX-99*.rows.txt") for q, a in REL.items()}
QP = {q: path(a, "10-Q__*.rows.txt") for q, a in TQ.items()}
K = {y: path(a, "10-K__*.rows.txt") for y, a in TK.items()}
DP = {k: path(a, {"timing": "EX-99.1*.rows.txt", "conditions": "EX-99.1*.rows.txt", "acquirer": "10-Q__*.rows.txt"}.get(k, "8-K__*.rows.txt"))
      for k, a in DEAL.items()}
# a 10-Q counts from its release's day, or from the next trading day (then the print has no currency figure until it is public)
LATER = {q: PUB(SID["tq", q]) for q in TQ if PUB(SID["tq", q]) > PUB(SID["rel", q])}
assert LATER == {"Q2 2020": "2020-07-31", "Q3 2021": "2021-10-29"}, LATER

# ── EPS ──
# Praxair's 2017: the Q4 release prints the year without the tax law's charge and the merger costs, one-offs both (the ACN rule)
EO, EE, SI = r"Reported operating profit \|", r"Reported diluted EPS \|", r"(?i)CONSOLIDATED STATEMENTS? OF INCOME"
adj_oi = lambda q, n: row(RP[q], r"Adjusted operating profit", n, EO)
adj_e = lambda q, n: row(RP[q], r"Adjusted diluted EPS", n, EE)
V16 = old["history_vintages"][-1]
assert V16["fy_label"] == "FY16"
EPS_CO = {}
for yy, words in re.findall(r"FY(\d\d) (\$.*?)(?=; FY\d\d \$|; the other years)", V16["normalization"]):
    EPS_CO[2000 + int(yy)] = (V16["eps_normalized"][f"20{yy}"], V16["eps_sources"][f"20{yy}"], words)
assert set(EPS_CO) == {2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016}
assert adj_e("Q4 2017", 1)[0][0] == 5.85
quote(RP["Q4 2017"], "Add: Tax reform | 1.36 | 1.36 | — |")
quote(RP["Q4 2017"], "Add: Transaction costs | 0.17 | 0.05 | 0.05 | 0.05 | 0.02")
quote(RP["Q4 2017"], "Reported diluted EPS | 4.32 | 0.11 | 1.45 | 1.41 | 1.35 | 5.21")
EPS_CO[2017] = (5.85, SID["rel", "Q4 2017"], "$5.85 excluding the fourth quarter's net income tax charge for the U.S. Tax Cuts and Jobs Act ($1.36) and "
                "the year's transaction costs ($0.17) (the Q4 2017 release; $4.32 with them)")
# Linde plc's adjusted figures also leave out the purchase accounting of Linde AG, whose amortization recurs, so no filing prints a figure
# excluding only one-offs: 2019 and 2020 stay as reported. 2018 is distorted by one-off benefits (the mirror of the AAPL FY2002 test)
for s in ("Add: Tax Act | (0.18) | 1.36", "Add: Transaction costs and other charges | 0.92 | 0.17", "(8.75) | —",
          "Less: Purchase accounting impacts - Linde AG | 1.35 | —", "Adjusted diluted earnings per share from continuing operations | 6.35 | 5.85"):
    quote(K[2018], s)
GAIN, TAX, EPS18 = 8.75, 0.18, 12.79
assert GAIN + TAX > EPS18 - GAIN - TAX > 0          # the listed one-off benefits exceed the year's EPS without them
# 2019 and 2020 meet neither test: their listed charges (and 2019's gain) are far under the year's income from continuing operations
for q, s, inc in (("Q4 2019", "Cost reduction programs and other charges | 212 | 235 | 567 | 309", 2183),
                  ("Q4 2020", "Cost reduction programs and other charges | 78 | 212 | 506 | 567", 2497)):
    assert [num(x) for x in re.findall(NUM, quote(RP[q], s))][2] < inc and f"{inc:,}" in text(RP[q]), q
EXCL18 = ("GAAP $12.79 from continuing operations holds one-off benefits of $8.93 a share (the net gain on sale of businesses $8.75, the tax "
          "law $0.18), more than the $3.86 without them; the company's $6.35 also leaves out the purchase accounting of Linde AG, whose "
          "amortization recurs, so no figure without only one-offs is published")

# ── the annual figures: each 10-K's five-year summary (the FY2020 10-K has none: its three-year statement of income) ──
TAB = {}
EPSROW = {2017: 4.32, 2018: 12.79, 2019: 4.00, 2020: 4.70}
for y, p in K.items():
    t, n = text(p), 5 if y < 2020 else 3
    if y < 2020:
        starts = [m.start() for m in re.finditer(r"FIVE-YEAR FINANCIAL SUMMARY \(Dollar", t)]
    else:
        assert not re.search(r"(?i)five-year financial summary", t)
        starts = [m.start() for m in re.finditer(r"CONSOLIDATED STATEMENTS OF INCOME LINDE PLC", t)]
    assert len(starts) == 1, (y, starts)
    a, g = starts[0], {}
    g["sales"], _ = row(p, "Sales", n, a)
    g["op"], _ = row(p, "Operating [Pp]rofit", n, a)
    g["eps"], _ = row(p, r"Diluted earnings per share(?: from continuing operations)?", n, a)
    g["sh"], _ = row(p, r"Diluted shares outstanding" if y < 2020 else r"Diluted shares outstanding(?: \(000[’']s\))?", n, a)
    TAB[y] = {k: {y - i: v[i] for i in range(n)} for k, v in g.items()}
    assert TAB[y]["eps"][y] == EPSROW[y], (y, TAB[y]["eps"])
by_pub = {}
for sid, s in old["sources"].items():
    by_pub.setdefault(s["published"], []).append(sid)


def hist(last):
    eps, es, rev, sh, ss = {}, {}, {}, {}, {}
    for y in range(last - 9, last + 1):
        fs = [k for k in TAB if k <= last and y in TAB[k]["sales"]]
        s = str(y)
        if fs:
            k = max(fs)
            sid = SID["tk", k]
            rev[y], sh[y], ss[y] = round(TAB[k]["sales"][y] / 1000, 3), round(TAB[k]["sh"][y] / 1000, 3), sid
            if y != 2018:                           # excluded: distorted by one-off benefits
                eps[y], es[y] = EPS_CO[y][:2] if y in EPS_CO else (TAB[k]["eps"][y], sid)
        else:                                       # no newer filing reports it
            rev[y], sh[y], eps[y], es[y] = V16["revenue_usd_b"][s], V16["diluted_shares_m"][s], V16["eps_normalized"][s], V16["eps_sources"][s]
            (ss[y],) = by_pub[V16["shares_published"][s]]
    return eps, es, rev, sh, ss


# ── the prints ──
# Praxair's adjusted columns: (figures in the row, this quarter's place, the year-ago quarter's place or None if as reported)
ADJ = {"Q4 2017": (5, 1, None), "Q1 2018": (6, 0, 5), "Q2 2018": (7, 1, 6), "Q3 2018": (7, 1, 6)}
BITS = {"Q4 2017": "excluding transaction costs of $17 million and the net income tax charge for the U.S. tax law ($1.41 a share together)",
        "Q1 2018": "excluding transaction costs of $19 million ($0.06 a share); the year-ago quarter excluding its transaction costs",
        "Q2 2018": "excluding transaction costs and other charges of $24 million ($0.07 a share); the year-ago quarter excluding its transaction costs",
        "Q3 2018": "excluding transaction costs, the Argentine peso's change to hyperinflation accounting ($31 million together) and a pension "
                   "settlement ($0.11 a share together); the year-ago quarter excluding its transaction costs"}
for q, s in (("Q4 2017", "Total adjustments | — | — | 17 | — | 408 | — | 1.41 | —"), ("Q1 2018", "Total adjustments | 19 | 52 | 17 | 14 | 15 | 6"),
             ("Q2 2018", "Total adjustments | 43 | 24 | 19 | 52 | 17 | 14 | 15 | 6"), ("Q3 2018", "Total adjustments | — | — | 31 | 14 | 32 | 14 | "
                                                                                                  "0.11 | 0.05")):
    quote(RP[q], s)
NOFX = {"Q4 2017": "After adjusting for positive currency translation and cost pass-through, sales grew 8%",
        "Q4 2020": "Compared to prior year, underlying sales increased 3% from 2% price attainment and 1% higher volumes"}
# 2019 against 2018: the release's (for Q3 2019 the 10-Q's) pro forma column, both quarters as if combined, before its non-GAAP adjustments
PF = {"Q1 2019": ("Pro forma adjustments | (30) | 3,958 | 59 | 46 | 96 | 47 | 0.18 | (0.67)", "Adjusted pro forma amounts | $6,914 | $6,941",
                  "Operating profit | 609 | (7) | 66 | 59 | 668", "Operating profit | 653 | 750 | (206) | (558) | 60 | 46 | 699",
                  "Diluted EPS from continuing operations | $0.79 | $0.18 | $0.97",
                  "Diluted EPS from continuing operations | $1.59 | $(0.67) | (g) | $(0.67) | $0.92"),
      "Q2 2019": ("Pro forma adjustments | (25) | 4,134 | 59 | 29 | 48 | 77 | 0.09 | (0.65)", "Adjusted pro forma amounts | $7,179 | $7,178",
                  "Operating profit | 669 | (6) | 65 | 59 | 728", "Operating profit | 689 | 732 | (214) | (558) | 69 | 29 | 718",
                  "Diluted EPS from continuing operations | $0.94 | $0.09 | $1.03",
                  "Diluted EPS from continuing operations | $1.65 | $(0.65)(h) | $1.00"),
      "Q3 2019": (None, "Sales | 7,000 | 3,008 | 133% | 6,993 | 6,942", "Operating profit | 1,000 | (2) | (143) | (145) | 855",
                  "Operating profit | 669 | 621 | (208) | (559) | 94 | (52) | 617",
                  "Diluted EPS from continuing operations | 1.34 | (0.09) | 1.25",
                  "Diluted EPS from continuing operations | 1.58 | (0.76) | (h) | 0.82"),
      "Q4 2019": ("Pro forma adjustments | (3) | 1,222 | 49 | (2,709) | 45 | (2,663) | 0.08 | (5.85)", "Adjusted pro forma amounts | $7,077 | $7,023",
                  "Operating profit | 655 | (1) | 50 | 49 | 704", "Operating profit | 3,236 | 164 | (114) | (186) | (2,573) | (2,709) | 527",
                  "Diluted EPS from continuing operations | $0.94 | $0.08 | $1.02",
                  "Diluted EPS from continuing operations | 6.22 | (5.85) | (h) | 0.37")}
# growth without currency as the release states it, where no 10-Q is public with the print
STATED = {"Q2 2019": (4, "Excluding unfavorable currency translation effects, sales increased 4%"),
          "Q4 2019": (3, "Pro forma sales were $7,077 million, up 3% versus prior year excluding negative currency")}
PRINTS = []
AFTER = r"(?:Reported \| Pro forma )?Factors Contributing to Changes(?: - Sales)?"


def common(q, sid, sales, dil, note, rows_, raw, extra):
    fy, qn = int(q[3:]), int(q[1])
    m1 = round(raw["oi_m"] / raw["rev_m"] * 100, 2)
    m0 = None if raw["oi_prior_m"] is None else round(raw["oi_prior_m"] / raw["rev_prior_m"] * 100, 2)
    g = lambda a, b: None if a is None else pct1(a, b)
    lc = (float(raw["lc_stated"]) if "lc_stated" in raw else round(pct1(raw["rev_prior_m"], raw["rev_m"]) - raw["fx_pct"], 1)
          if "fx_pct" in raw else None)
    return {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB(sid), "release_time": f["sources"][sid]["filed"],
            "release": PUB(sid), "raw": raw, "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": g(raw["rev_prior_m"], raw["rev_m"]),
            "lc_pct": lc, "op_margin": m1, "op_margin_bp": None if m0 is None else round((m1 - m0) * 100, 1), "eps_q": raw["eps_q"],
            "eps_q_prior": raw["eps_q_prior"], "eps_pct": g(raw["eps_q_prior"], raw["eps_q"]), "roc": raw["roc"],
            "roc_bp": None if raw["roc_prior"] is None else round((raw["roc"] - raw["roc_prior"]) * 100 + 0.0, 1),
            "diluted_shares_m": dil, "rows": rows_, "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} print", "note": note, **extra}


for q in list(REL)[:4] + ["Q4 2018"] + list(REL)[4:]:
    qn, fy = int(q[1]), int(q[3:])
    if q == "Q4 2018":                               # no release: the FY2018 10-K's quarterly data, with no year-ago quarter on its basis
        p, sid = K[2018], SID["tk", 2018]
        t0 = r"QUARTERLY DATA \(UNAUDITED\) \(Dollar"
        s_, a = row(p, "Sales", 5, t0)
        o_, b = row(p, "Operating profit", 5, t0)
        e_, c = row(p, r"Income from continuing operations \*", 5, t0, "Diluted Per Share Data")
        h_, d = row(p, r"Weighted average shares \(000[’']s\)", 5, t0, "Diluted Per Share Data")
        assert (s_[3], o_[3], e_[3]) == (5816, 3236, 6.22)
        note = ("as the FY2018 10-K's quarterly data report it: Praxair, with Linde AG from November, the $3,294 million net gain on sale of business "
                "and the purchase accounting in; the year-ago quarter there is Praxair alone, so no growth or change is read")
        PRINTS.append(common(q, sid, s_, round(h_[3] / 1000, 3), note, [a, b, c, d],
                             {"rev_m": s_[3], "rev_prior_m": None, "fx_m": None, "oi_m": o_[3], "oi_prior_m": None, "eps_q": e_[3], "eps_q_prior": None,
                              "oi_gaap_m": o_[3], "eps_gaap": e_[3], "dil_sh_m": round(h_[3] / 1000, 3), "roc": None, "roc_prior": None},
                             {"basis": "as reported"}))
        continue
    p, sid, extra = RP[q], SID["rel", q], {}
    st = QP[q] if q == "Q3 2019" else p              # this release's filing has no tables: the 10-Q's statement of income
    n = 2 if qn == 1 or q == "Q3 2019" else 4       # (that 10-Q tabulates the nine months apart)
    sales, t1 = row(st, r"(?:SALES|Sales)", n, SI)
    op, t2 = row(st, r"(?:OPERATING PROFIT|Operating Profit|Operating profit)", n, SI)
    lab = r"Diluted earnings per share" + (" from continuing operations" if fy >= 2019 else "")
    ep, t3 = row(st, lab, n, SI, r"(?i)PER SHARE DATA")
    sh, t4 = row(st, r"Diluted shares outstanding(?: \(000[’']s\))?", n, SI)
    rows_ = [t1, t2, t3, t4]
    dil = round(sh[0] / 1000, 3)
    rev1, rev0, oi, oi0, e1, e0 = sales[0], sales[1], op[0], op[1], ep[0], ep[1]
    if q in ADJ:
        k, a, b = ADJ[q]
        o, t6 = adj_oi(q, k)
        e, t7 = adj_e(q, k)
        rows_ += [t6, t7]
        oi, e1 = o[a], e[a]
        if b is not None:
            oi0, e0 = o[b], e[b]
        head = BITS[q] + f"; ${op[0]:,.0f}M and ${ep[0]:.2f} as reported"
    elif q in PF:
        adj, s_sales, o1, o0, x1, x0 = PF[q]
        for s in (adj, s_sales, o1, o0, x1, x0):
            if s:
                rows_.append(quote(st, s))
        rev1, rev0 = [num(x) for x in re.findall(NUM, s_sales)[-2:]]
        oi, oi0, e1, e0 = fig(o1), fig(o0), fig(x1), fig(x0)
        if adj:                                      # reported + the pro forma adjustments = the pro forma column
            v = [num(x) for x in re.findall(NUM, adj)]
            assert (sales[0] + v[0], sales[1] + v[1], op[0] + v[2], op[1] + v[3]) == (rev1, rev0, oi, oi0), (q, v)
            assert abs(ep[0] + v[6] - e1) < 0.006 and abs(ep[1] + v[7] - e0) < 0.006, (q, v)
        extra["basis"] = "pro forma"
        head = (f"on the company's pro forma basis, both quarters as if Praxair and Linde AG were combined and without the divestitures the merger "
                f"required, before its non-GAAP adjustments" + (f" (the quarter's 10-Q, {SID['tq', q]})" if q == "Q3 2019" else "") + f"; ${sales[0]:,.0f}M, ${op[0]:,.0f}M and ${ep[0]:.2f} as reported")
    else:
        extra["basis"] = "as reported"
        head = "as reported from continuing operations, with the amortization of the merger's purchase accounting in both quarters"
    raw = {"rev_m": rev1, "rev_prior_m": rev0}
    if q in STATED:
        c, s = STATED[q]
        rows_.append(quote(p, s))
        raw["lc_stated"] = c
        fxt = f"sales growth without currency as the release states it, {c}%"
    elif q in TQ:
        qs, _ = row(QP[q], r"(?:SALES|Sales)", 2, SI)
        assert qs == sales[:2], (q, "the 10-Q repeats the release's sales", qs, sales)
        two = q in ("Q1 2019", "Q3 2019")            # the 10-Q's table gives the reported change, then the pro forma one
        cs, t5 = row(QP[q], r"Currency", 2 if two else 1, r"Volume \|")
        c = int(cs[-1])
        raw["fx_pct"], extra["fx_source"] = c, SID["tq", q]
        rows_.append(t5)
        fxt = (f"currency {'added' if c > 0 else 'took'} {abs(c)}% {'to' if c > 0 else 'from'} {'pro forma ' if two else ''}sales" if c else
               "currency had no effect on sales in whole percent") + f" (the quarter's 10-Q, {SID['tq', q]})"
    else:
        raw["fx_m"] = None
        fxt = ("the release gives " + ("currency and cost pass-through together" if q == "Q4 2017" else "underlying growth only, without currency, cost "
               "pass-through and divestitures") + f" ('{quote(p, NOFX[q])}'), no currency effect alone")
    # the return on capital: Praxair's figure before the named items; Linde plc's as reported (its adjusted one leaves out the purchase accounting)
    roc = roc0 = None
    if q in ADJ:
        v, t8 = row(p, r"Adjusted after-tax ROC \(a\)", 5, SI)
        rows_.append(t8)
        roc, roc0 = v[0], v[4]                       # newest first: the fifth is a year earlier
    elif q == "Q4 2019" or fy >= 2020:
        nq = 1 + 4 * (fy - 2020) + qn if fy >= 2020 else 1    # quarters since Q4 2019, the first the company tabulates
        nq = min(nq, 5)
        v, t8 = row(p, r"After-tax ROC \(4 quarter reported NOPAT / 5-quarter average ending capital\)", nq)
        rows_.append(t8)
        roc = v[0]
        if nq == 5:
            roc0 = v[4]
        else:
            fxt += "; the release prints no year-ago return on capital"
    else:
        fxt += "; the release prints no return on capital"
    if roc is not None and q not in ADJ:
        fxt += "; the return on capital is on reported profit (the release's adjusted one also leaves out the purchase accounting)"
    raw.update(oi_m=oi, oi_prior_m=oi0, eps_q=e1, eps_q_prior=e0, oi_gaap_m=op[0], eps_gaap=ep[0], dil_sh_m=dil, roc=roc, roc_prior=roc0)
    if q == "Q3 2019":
        extra["tables_source"] = SID["tq", q]
    pr = common(q, sid, sales, dil, f"operating profit ${oi:,.0f}M and diluted EPS ${e1:.2f} {head}; {fxt}", rows_, raw, extra)
    if qn == 4:                                      # the full year, until the 10-K (the rollover rule)
        y2 = f"FY{fy % 100:02d}"
        IB = r"INCOME (?:FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES AND EQUITY INVESTMENTS"
        pt, _ = row(p, IB, 4, SI)
        tx, _ = row(p, r"Income taxes", 4, SI)
        opy = adj_oi(q, 1)[0][0] if q == "Q4 2017" else op[2]
        val = EPS_CO[fy][0] if fy in EPS_CO else ep[2]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": val, "revenue_usd_b": round(sales[2] / 1000, 3),
            "diluted_shares_m": round(sh[2] / 1000, 3), "op_margin": round(opy / sales[2] * 100, 2),
            "pretax_margin": round(pt[2] / sales[2] * 100, 2), "tax_rate": round(tx[2] / pt[2], 4), "sales_growth": pct1(sales[3], sales[2]),
            "lc_growth": None, "normalization_note": f"{y2} " + (EPS_CO[fy][2] if fy in EPS_CO else f"${val:.2f} from continuing operations as "
                                                                 "reported (the adjusted figure also leaves out the purchase accounting)")}
        if fy == 2019:                               # the reported growth compares with ten months of Praxair alone: the release's own growth
            quote(p, "Sales of $28.2 billion, up 4% ex-FX")
            pp = [num(x) for x in re.findall(NUM, quote(p, "Adjusted pro forma amounts | $28,163 | $28,084"))]
            pr["fy_actual"].update(sales_growth=pct1(pp[1], pp[0]), lc_growth=4.0, growth_basis="pro forma")
        assert abs(ep[2] - TAB[fy]["eps"][fy]) < 1e-9 and sales[2] == TAB[fy]["sales"][fy], (q, "the 10-K repeats the release")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in old["prints"] + PRINTS}
new = [p["quarter"] for p in PRINTS]
assert [P[q]["eps_q"] for q in new] == [1.52, 1.65, 1.72, 1.69, 6.22, 0.97, 1.03, 1.25, 1.02, 1.07, 0.87, 1.32, 1.45, 1.86, 1.60, 1.88]
assert [P[q]["eps_q_prior"] for q in new] == [1.41, 1.37, 1.46, 1.50, None, 0.92, 1.00, 0.82, 0.37, 0.79, 0.94, 1.34, 0.94, 1.07, 0.87, 1.32]
assert [P[q]["raw"].get("fx_pct") for q in new] == [None, 3, 0, -4, None, -5, None, -3, None, -3, -4, 0, None, 4, 6, 2]
assert [(P[q]["roc"], P[q]["raw"]["roc_prior"]) for q in new] == [
    (12.5, 12.0), (13.0, 12.0), (13.6, 12.1), (14.1, 12.3), (None, None), (None, None), (None, None), (None, None), (3.6, None), (3.9, None),
    (3.9, None), (3.9, None), (4.4, 3.6), (5.1, 3.9), (5.8, 3.9), (6.3, 3.9)]
# the year-ago column against the year-ago print on the same basis: Praxair's moved pension costs out of the 2017 operating profit
MOVED = {}
for q in new:
    x, z = P[f"{q[:3]}{int(q[3:]) - 1}"], P[q]
    if z["raw"]["rev_prior_m"] is None or (z.get("basis"), x.get("basis")) in (("pro forma", None), ("pro forma", "as reported"), ("as reported", "pro forma")):
        continue
    x, z = x["raw"], z["raw"]
    if (x["rev_m"], x["oi_m"], x["eps_q"]) != (z["rev_prior_m"], z["oi_prior_m"], z["eps_q_prior"]):
        MOVED[q] = ((x["rev_m"], x["oi_m"], x["eps_q"]), (z["rev_prior_m"], z["oi_prior_m"], z["eps_q_prior"]))
assert MOVED == {"Q1 2018": ((2728, 588, 1.37), (2728, 573, 1.37)), "Q2 2018": ((2834, 619, 1.46), (2834, 621, 1.46)),
                 "Q3 2018": ((2922, 642, 1.50), (2922, 646, 1.50))}, MOVED
for q in ("Q1 2020", "Q2 2020", "Q3 2020", "Q4 2020"):    # 2019 as reported then, not on 2019's pro forma basis
    x, z = P[f"{q[:3]}2019"]["raw"], P[q]["raw"]
    assert (x["oi_gaap_m"], x["eps_gaap"]) == (z["oi_prior_m"], z["eps_q_prior"]), q

# ── the history vintages ──
SEG = {2017: ["North America", "Europe", "South America", "Asia", "Surface Technologies"],
       2018: ["North America", "Europe", "South America", "Asia", "Surface Technologies", "Linde AG"],
       2019: ["Americas", "EMEA", "APAC", "Engineering", "Other"], 2020: ["Americas", "EMEA", "APAC", "Engineering", "Other"]}
WHY = {2017: "Praxair is a leading industrial gas company in North and South America and one of the largest worldwide.",
       2018: "Linde is the largest industrial gas company worldwide.",
       2019: "Linde is the largest industrial gas company worldwide and is a major technological innovator in the industrial gases industry."}
WHY[2020] = WHY[2019]
CYC = {2017: V16["why"].split("risk factors: '")[1].split("'")[0].replace("'", "’"),
       2018: "many of Linde’s customers are in businesses that are cyclical in nature, such as the chemicals, electronics, metals and energy industries.",
       2020: "many of Linde’s customers are in businesses that are cyclical in nature, such as the chemicals, metals and energy industries."}
CYC[2017] = "many of the company’s customers are in businesses that are cyclical in nature, such as the chemicals, electronics, metals and energy industries."
CYC[2019] = CYC[2018]
BUY = {2017: "on July 28, 2015, the Company's board of directors approved the repurchase of $1.5 billion of its common stock",
       2018: "On January 22, 2019 the company’s board of directors approved the repurchase of $6.0 billion of its ordinary shares",
       2020: "On January 25, 2021 the company's board of directors approved the repurchase of $5.0 billion of its ordinary shares"}
BUY[2019] = BUY[2018]
STMT = r"CONSOLIDATED STATEMENTS OF INCOME (?:PRAXAIR, INC\. AND SUBSIDIARIES|LINDE PLC AND SUBSIDIARIES)"
H2 = "Linde anticipates continued growth in its hydrogen business, as hydrogen is essential to refineries that use it to remove sulfur from transportation fuels"
HYD = {2017: H2.replace("Linde", "Praxair"), 2018: H2, 2019: H2,
       2020: "application of hydrogen which supports the transition to clean energy"}
COST = {2017: "such regulations are expected to raise the costs of energy, which is a significant cost for Praxair",
        2018: "such regulations are expected to raise the costs of energy, which is a significant cost for Linde",
        2019: "such regulations are expected to raise the cost of energy, which is a significant cost for Linde"}
COST[2020] = COST[2019]
ENERGY = {2017: 12, 2018: 11}
ABSENT = {"ECOMMERCE": r"(?i)e-commerce|electronic commerce|online retail", "STREAMING": r"(?i)\bstreaming|television|cord.cutting",
          "EV": r"(?i)electric (?:vehicle|car)|\bEVs?\b|automotive|automaker|internal combustion",
          "CRYPTO": r"(?i)crypto|bitcoin|blockchain|digital asset"}
OWN = r"(?i)proved reserves|(?:oil|gas|coal) reserves|crude oil|our refiner|coal mine|strand(?!ed tax)"
VINT = []
for y, p in K.items():
    sid, t = SID["tk", y], text(p)
    co = "Praxair" if y == 2017 else "Linde"
    eps, es, rev, sh, ss = hist(y)
    n = 3
    ocf, _ = row(p, r"(?:Total|Net cash) provided by operating activities", n)
    cap, _ = row(p, r"Capital expenditures", n, r"CONSOLIDATED STATEMENTS OF CASH FLOWS", r"OPERATIONS|Operations|Operating Activities")
    IB = r"(?i:Income (?:From Continuing Operations )?Before Income Taxes and Equity Investments)"
    pt, _ = row(p, IB, 3, STMT)
    tx, _ = row(p, r"Income taxes(?: on continuing operations)?", 3, STMT)
    groups, seen = [], 0
    for s in SEG[y]:
        v, _ = row(p, s, 2, r"(?:Year Ended December 31,|2016 vs\. 2015|2017 vs\. 2016|2018 vs\. 2017|Variance) \|? ?Sales (?=North America \||Americas \|)")
        groups.append([s, round(v[0] / 1000, 3), pct1(v[1], v[0]) if v[1] else None])
    assert abs(sum(g[1] for g in groups) - rev[y]) < 0.0025, (y, groups, rev[y])
    used = [k for k in sorted(eps) if k in EPS_CO]
    said = [t[m.start() - 60:m.end()] for m in re.finditer(r"(?i)cyclical", t)]
    assert said and all("customers are in businesses that are cyclical" in x for x in said), (y, said)
    gaap = [k for k in sorted(eps) if k >= 2019]
    oth = [k for k in sorted(eps) if k not in EPS_CO and k < 2019]
    v = {
        "published": PUB(sid), "sources": [sid] + sorted({s for d_ in (es, ss) for s in d_.values() if s != sid}, key=lambda s: int(s[2:])),
        "company": "Praxair, Inc." if y == 2017 else "Linde plc", "exchange": "NYSE",
        "business_line": V16["business_line"], "fiscal_year_ends": {str(k): f"{k}-12-31" for k in rev},
        "eps_normalized": {str(k): v for k, v in eps.items()}, "eps_published": {str(k): PUB(es[k]) for k in eps},
        "eps_sources": {str(k): v for k, v in es.items()},
        "normalization": "diluted EPS from continuing operations before the cumulative effects of accounting changes, at the company's figure excluding "
                         "only one-offs where a filing prints it: " + "; ".join(f"FY{k % 100:02d} {EPS_CO[k][2]}" for k in used) +
                         ("; the other years as reported" if oth or gaap else ""),
        "revenue_usd_b": {str(k): v for k, v in rev.items()},
        "diluted_shares_m": {str(k): v for k, v in sh.items()}, "shares_published": {str(k): PUB(ss[k]) for k in sh},
        "fy_label": f"FY{y % 100:02d}", "prev_fy_pretax_margin": round(pt[0] / (rev[y] * 1000) * 100, 2), "tax_rate": round(tx[0] / pt[0], 4),
        "groups": groups, "groups_basis": f"{y} sales by segment",
        "why": f"'{quote(p, WHY[y])}' The 10-K's risk factors: '{quote(p, CYC[y])}' It calls its customers' businesses cyclical, not its own",
        "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
        "fcf_label": f"FY{y % 100:02d}", "cash_return_text": quote(p, BUY[y]).replace("’", "'").replace("on July", "On July"),
        "pe_window_start": None}
    if y >= 2018:
        v["eps_excluded"] = {"2018": EXCL18}
    # the year's growth: Praxair's 2017 as reported; 2018 adds two months of Linde AG, so none is read; 2019 on the 10-K's pro forma basis
    a = P[f"Q4 {y}"].get("fy_actual")
    if y == 2018:
        v.update(prev_fy_op_margin=round(TAB[y]["op"][y] / TAB[y]["sales"][y] * 100, 2), prev_fy_sales_growth=None, prev_fy_lc_growth=None,
                 prev_fy_op_margin_note="FY18 operating profit on sales as reported, with the net gain on sale of business in")
    else:
        assert (v["prev_fy_pretax_margin"], v["tax_rate"]) == (a["pretax_margin"], a["tax_rate"]), (y, v["prev_fy_pretax_margin"], v["tax_rate"], a)
        cs, _ = row(p, r"Currency", 2 if y == 2019 else 1, r"Volume \|")
        c = int(cs[-1])
        assert c == {2017: 1, 2019: -4, 2020: -1}[y], (y, c)
        v.update(prev_fy_op_margin=a["op_margin"], prev_fy_sales_growth=a["sales_growth"], prev_fy_lc_growth=round(a["sales_growth"] - c, 1),
                 prev_fy_op_margin_note=f"FY{y % 100:02d} operating profit " +
                                        ("excluding the year's named items" if y == 2017 else "as reported") + " on sales")
        if "growth_basis" in a:
            v["growth_basis"] = a["growth_basis"]
    if y == 2017:
        dq = "On January 25, 2018, Praxair’s Board of Directors declared a dividend of $0.825 per share for the first quarter of 2018"
        v.update(dividend_annual=3.30, dividend_note=f"$0.825 a quarter: '{quote(p, dq)}' ({sid})")
    else:                                           # Linde plc's 10-Ks state no newly declared rate: the year's cash dividends per share
        lab = r"Cash dividends per share" if y < 2020 else r"Cash dividends per share|Cash dividends"
        if y < 2020:
            dv, td = row(p, lab, 1, r"FIVE-YEAR FINANCIAL SUMMARY \(Dollar")
        else:
            dv, td = [3.85], quote(RP["Q4 2020"], "Cash dividends | $0.963 | $0.875 | $3.85")
        v.update(dividend_annual={2018: 3.30, 2019: 3.50, 2020: 3.85}[y], dividend_note=f"{y}'s cash dividends per share ({sid})" if y < 2020 else
                 f"2020's cash dividends per share ({SID['rel', 'Q4 2020']})")
        assert dv[0] == v["dividend_annual"], (y, dv)
        if y == 2020:
            v["sources"].append(SID["rel", "Q4 2020"])
    assert not re.search(r"(?i)\bcloud", t), y
    v["cloud_note"] = f"the FY{y} 10-K ({sid}) never uses the word 'cloud'"
    for k, rx in ABSENT.items():                    # EV and CRYPTO go live in 2020, under the FY2018 and later 10-Ks
        assert (y == 2017 and k in ("EV", "CRYPTO")) or not re.search(rx, t), (y, k, re.search(rx, t).group(0))
    assert not re.search(OWN, t), (y, re.search(OWN, t).group(0))
    en = ""
    if y in ENERGY:
        (e_,), _ = row(p, "Energy", 1, r"(?i)Sales by End-?[ ]?Markets?")
        assert e_ == ENERGY[y], (y, e_)
        en = f" ({ENERGY[y]}% of {y} sales were to energy customers)"
    h2 = f"it says '{quote(p, HYD[y])}'" if y < 2020 else f"it describes the '{quote(p, HYD[y])}'"
    v["theme_reads"] = {
        "ECOMMERCE": f"ECOMMERCE is out of scope: the FY{y} 10-K names no e-commerce, and {co} serves '{quote(p, 'a diverse group of industries')}'",
        "STREAMING": f"STREAMING is out of scope: the FY{y} 10-K names no streaming or television",
        "ENERGY_TRANSITION": f"ENERGY_TRANSITION is read as out of scope: {co} supplies refiners and energy producers{en} and the FY{y} 10-K names no "
                             f"reserves or refinery of its own; {h2} and reads climate rules as a cost: '{quote(p, COST[y])}'",
        "EV": f"EV is out of scope: the FY{y} 10-K names no electric vehicle and no automotive business",
        "CRYPTO": f"CRYPTO is out of scope: the FY{y} 10-K names no crypto asset, and {co} runs no payments network, bank or exchange"}
    if y == 2017:
        del v["theme_reads"]["EV"], v["theme_reads"]["CRYPTO"]
    VINT.append(v)
assert [list(v["eps_normalized"].values()) for v in VINT] == [
    [4.20, 3.99, 4.74, 5.43, 5.57, 5.93, 6.27, 5.80, 5.48, 5.85], [3.99, 4.74, 5.43, 5.57, 5.93, 6.27, 5.80, 5.48, 5.85],
    [4.74, 5.43, 5.57, 5.93, 6.27, 5.80, 5.48, 5.85, 4.00], [5.43, 5.57, 5.93, 6.27, 5.80, 5.48, 5.85, 4.00, 4.70]]

# ── the dividends: Linde plc's first release at each new rate (its statement of income's cash dividends per share) ──
for q, rate, s in (("Q1 2019", 0.875, "Cash dividends | $0.875 | $0.825"), ("Q1 2020", 0.963, "Cash dividends | $0.963 | $0.875"),
                   ("Q1 2021", 1.06, "Cash dividends | $1.060 | $0.963")):
    if s not in text(RP[q]):
        s = re.search(r"Cash dividends \| \$?" + f"{rate:.2f}" + r"\d? \| \$?[\d.]+", text(RP[q])).group(0)
    f["dividends"].append({"published": PUB(SID["rel", q]), "source": SID["rel", q], "quarterly": rate, "quote": quote(RP[q], s)})

# ── the guides: no filing of the range gives a full-year EPS range on the history's basis, or a sales outlook ──
G = []


def guide(q, fy, quotes, **kw):
    sid, p, doc = (SID["rel", q], RP[q], f"{q} release") if isinstance(q, str) else (SID["tk", q], K[q], f"FY{q} 10-K")
    G.append({"fy": fy, "published": PUB(sid), "source": sid, "doc": doc, "quote": " ".join(quote(p, s) + "." for s in quotes), **kw})


guide("Q4 2017", 2018, ["For first-quarter 2018, Praxair expects diluted earnings per share in the range of $1.53 to $1.58, excluding transaction costs "
                        "related to the proposed merger"], q_eps_guide={"quarter": "Q1 2018", "range": [1.53, 1.58]})
guide("Q1 2018", 2018, ["For second quarter 2018, Praxair expects diluted earnings per share in the range of $1.67 to $1.72, excluding transaction costs "
                        "related to the proposed merger"], q_eps_guide={"quarter": "Q2 2018", "range": [1.67, 1.72]})
LEAD = "Excluding Linde AG purchase accounting impacts and other charges, adjusted "
for q, fy, a, b, s in (
        ("Q2 2019", 2019, 6.95, 7.18, "Linde expects adjusted pro forma diluted earnings per share to be in the range of $6.95 to $7.18"),
        ("Q3 2019", 2019, 7.25, 7.30, "Linde expects adjusted pro forma diluted earnings per share in the range of $7.25 to $7.30"),
        ("Q4 2019", 2020, 8.00, 8.25, "For full-year 2020, Linde expects adjusted diluted earnings per share in the range of $8.00 to $8.25"),
        ("Q2 2020", 2020, 7.60, 7.80, "the company expects adjusted diluted earnings per share to be in the range of $7.60 to $7.80"),
        ("Q3 2020", 2020, 8.05, 8.10, "the company expects adjusted diluted earnings per share to be in the range of $8.05 to $8.10"),
        ("Q4 2020", 2021, 9.10, 9.30, "the company expects adjusted diluted earnings per share to be in the range of $9.10 to $9.30"),
        ("Q1 2021", 2021, 9.60, 9.80, "the company expects adjusted diluted earnings per share to be in the range of $9.60 to $9.80"),
        ("Q2 2021", 2021, 10.10, 10.30, "the company has updated its adjusted diluted earnings per share guidance to be in the range of $10.10 to $10.30"),
        ("Q3 2021", 2021, 10.52, 10.62, "the company has updated its adjusted diluted earnings per share guidance to be in the range of $10.52 to $10.62")):
    guide(q, fy, [s], adj_eps_guide=[a, b])
    quote(RP[q], LEAD)
RANGE = re.compile(r"(?i)(?<!adjusted )(?<!adjusted pro forma )(?:diluted earnings per share|diluted EPS)(?! guidance)[^.|]{0,80}range")
SALES_OUT = re.compile(r"(?i)expects sales|sales are (?:forecasted|expected)|sales guidance|full-year sales in the")
for q in new:
    if q in RP:
        assert bool(RANGE.search(text(RP[q]))) == (q in ("Q4 2017", "Q1 2018")), q
        assert not SALES_OUT.search(text(RP[q])), q
    if q in QP:
        assert bool(RANGE.search(text(QP[q]))) == (q == "Q1 2018"), (q, "10-Q")
assert not re.search(r"(?i)guidance|outlook for", text(RP["Q1 2020"])), "the Q1 2020 release repeats no outlook"
for y in K:
    assert bool(RANGE.search(text(K[y]))) == (y == 2017), (y, "10-K")
quote(K[2017], "First-Quarter 2018 Outlook")

# ── the combination with Linde AG: text only while pending, each step from the first filing that makes it public; the text stops at the close ──
ONLY = "text only: no figure, guide or signal here includes it"
DEALS = []
for key, note in (
        (("rel", "Q4 2017"), "the agreed combination with Linde AG; '" + quote(RP["Q4 2017"], "In the second half of 2018, I look forward to the completion of "
                                                                               "the merger between Praxair and Linde") + "'"),
        (("deal", "timing"), "the agreed combination with Linde AG; '" + quote(DP["timing"], "Praxair and Linde anticipate that the transaction will close in "
                                                                               "the second half of 2018") + "'"),
        (("deal", "phase two"), "the agreed combination with Linde AG; '" + quote(DP["phase two"], "the European Commission has initiated a Phase II review of the "
                                                                                  "proposed business combination") + "'"),
        (("tk", 2017), "the agreed combination with Linde AG, for which '" + quote(K[2017], "the tender period for the exchange offer expired with approximately "
                                                                                   "92% of all Linde AG shares entitled to voting rights being tendered") +
         "'; it '" + quote(K[2017], "remains subject to approval by requisite governmental regulators and authorities") + "'"),
        (("deal", "Europe sale"), "the agreed combination with Linde AG; for its antitrust review Praxair '" +
         quote(DP["Europe sale"], "has agreed to sell the majority of its businesses in Europe") + "' to Taiyo Nippon Sanso Corporation, conditional on the combination"),
        (("deal", "conditions"), "the final closing conditions of the combination with Linde AG '" +
         quote(DP["conditions"], "were satisfied after the European Commission approved the buyer of Praxair’s divestment business in Europe and the Federal Trade "
                                 "Commission (FTC) provided merger clearance") + "'; '" +
         quote(DP["conditions"], "The parties expect the transaction to close on October 31, 2018") + "'")):
    sid = SID[key]
    DEALS.append({"published": PUB(sid), "source": sid, "note": f"pending ({sid}, {PUB(sid)}): {note}; {ONLY}"})
C = SID["deal", "close"]
quote(DP["close"], "was converted into the right to receive one ordinary share")
quote(DP["close"], "On October 31, 2018, Praxair, Inc., a Delaware corporation (“Praxair”), and Linde Aktiengesellschaft")
f["company_names"] = old["company_names"] + [{"published": PUB(C), "source": C, "name": "Linde plc"}]
f["listings"] = old["listings"] + [{"published": PUB(C), "effective": "2018-10-31", "source": C, "exchange": "NYSE", "symbol": "LIN",
                                 "quote": quote(DP["acquirer"], "The Linde plc Shares trade on the New York Stock Exchange (“NYSE”)")}]
quote(DP["conditions"], "The new Linde plc shares are expected to start trading on the New York Stock Exchange (NYSE) and the Frankfurt Stock Exchange under the "
                        "ticker symbol “LIN”")
quote(DP["conditions"], "Trading in shares of Praxair’s common stock is expected to be suspended on the NYSE as of close of business (New York time) on October 30, 2018")
# after the close and until Linde plc's first 10-K the history, the prints and the 10-K's words are Praxair's: the text says so
f["completed_deals"] = [
    {"published": PUB(C), "effective": "2018-10-31", "source": C,
     "note": f"completed ({C}): on October 31, 2018 Praxair and Linde AG combined under Linde plc, and each Praxair share '"
             + quote(DP["close"], "was converted into the right to receive one ordinary share, nominal value €0.001 per share, of Linde plc") +
             "'; the figures here are Praxair's own, before Linde AG"},
    {"published": PUB(SID["deal", "acquirer"]), "effective": "2018-10-31", "source": SID["deal", "acquirer"],
     "note": f"completed on October 31, 2018, one Linde plc share for each Praxair share; the acquisition is accounted for '"
             + quote(DP["acquirer"], "with Praxair representing the accounting acquirer") + f"' ({SID['deal', 'acquirer']}), so Praxair's history continues as "
             "Linde plc's; the figures here are Praxair's own, before Linde AG"}]

# ── the price series: Praxair's to 2018-10-30, Linde plc's from 2018-10-31, one for one ──
QEND = {"First": "03-31", "Second": "06-30", "Third": "09-30", "Fourth": "12-31"}
checked = 0
for yy in (2017, 2016):
    for k, end in QEND.items():
        v, _ = row(K[2017], f"{k} Quarter", 4, r"Market Price \| Trading ?High", rf"(?<!\d){yy}(?!\d)")
        day = max(d for d in TDAYS if d <= f"{yy}-{end}")
        assert abs(CLOSE[day] - v[2]) < 0.006, (yy, k, CLOSE[day], v[2])
        checked += 1
(px30,), _ = row(path("0001193125-18-342941", "EX-99.2*.rows.txt"), r"prior to the effective time of the Merger on October 31, 2018 of", 1)
assert abs(CLOSE["2018-10-30"] - px30) < 0.006, (CLOSE["2018-10-30"], px30)

f["_doc"] = old["_doc"].replace("2008-2017 retrospective", "2008-2021 retrospective").replace(
    "gen_lin_2010.py and gen_lin_2014.py from", "gen_lin_2010.py, gen_lin_2014.py and gen_lin_2018.py from")
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["pending_deals"] = old["pending_deals"] + DEALS
for k, v in old.items():                            # every earlier fact unchanged, in its place
    if k == "_doc":
        assert f[k] != v
    elif isinstance(v, dict):
        assert {x: f[k][x] for x in v} == v and (k == "sources" or f[k] == v), k
    elif isinstance(v, list):
        assert f[k][:len(v)] == v, k
    else:
        assert f[k] == v, k
assert set(f) == set(old) | {"completed_deals"} and all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "LIN.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP[0], "checklist_lin_2018.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DEALS)} pending-deal texts; "
      f"{checked} quarter-end closes and the last Praxair close equal the company's; checklist {sum(len(set(v)) for v in CHECK.values())} strings -> {ck}")
for q in new:
    x = P[q]
    print(f"  {q} {x['published']} sales {x['sales_pct']} lc {x['lc_pct']} eps {x['eps_pct']} margin {x['op_margin']} bp {x['op_margin_bp']} roc {x['roc_bp']}")
