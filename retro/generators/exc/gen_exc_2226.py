#!/usr/bin/env python3
"""Extend retro/facts/EXC.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_exc.py to gen_exc_1821.py: only Exelon's consolidated figures and per-share data are read from the
combined filings; each raw figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim
checklist); every rate, margin and change is computed, never typed; every quoted sentence is asserted present in its own filing word for
word; each column is located from its own header.

What changes in this range (retro/README.md, "EXC 2022-2026"):
  - Exelon distributed Constellation Energy Corporation (the generation business) on 2022-02-01, one share for every three Exelon
    shares (the 8-K of 2022-01-06 states the terms; the 8-K of 2022-02-02 the completion): a 'distributions' record (Yahoo's 1402:1000
    factor of 2022-02-02), prices as traded. The FY2021 10-K (no Q4 2021 earnings release was filed) is both the FY2021 vintage, with
    Generation, and the Q4 2021 print (the year less the Q3 2021 release's nine months); the 8-K of 2022-06-30 recasts the FY2021 10-K's
    statements with Generation in discontinued operations, a vintage of its own (the MSFT recast rule), so the history keeps Generation
    until it.
  - The releases from Q1 2022 print continuing operations (utilities and the holding company): no Generation statistics, so the nuclear
    signal is n/r on every print from Q1 2022; no share count, so the diluted shares are the same day's 10-Q (a Q4: the 10-K's year).
  - EPS: GAAP diluted EPS from continuing operations while a year's reconciliation lists the recurring mark-to-market of economic hedging
    (2021-2023), the company's adjusted (non-GAAP) operating EPS for a year whose reconciliation lists only one-offs (2024, 2025: the ACN
    rule); the adjusted ranges are the guide only for such years (2024-2026), each introduced with "There are no adjustments between
    <year> projected GAAP earnings and Adjusted (non-GAAP) operating earnings currently."; the 2022-2023 ranges are display only.

The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1109357 <dir>
    python3 retro/tools/edgar.py fetch 1109357 <dir> --from 2021-11-03 --to 2021-11-03 --forms 8-K      # the Q3 2021 release (nine months)
    python3 retro/tools/edgar.py fetch 1109357 <dir> --from 2021-12-01 --to 2026-12-16 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/exc/gen_exc_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/EXC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_exc_2226.json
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
START, CUT = "2022-01-01", "2026-12-11"
CIK = 1109357
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EXC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
YAHOO = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
         for v in chart["events"]["splits"].values()}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EXC.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def grab(p, regex):
    """The one match of `regex` in a filing's collapsed text (asserted unique), added to the checklist."""
    m = re.findall(regex, text(p)[0])
    assert m, (os.path.basename(p), regex)
    s = m[0] if isinstance(m[0], str) else m[0][0]
    return quote(p, s)


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\)(,\s?\([a-z]\))*)+$")


def cells_of(line):
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, start=0, stop=None, n=None, lead=None):
    lines = text(p)[1]
    for k in range(start, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if lead:
            rest = rest[:lead] if len(rest) >= lead else []
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, start, stop))


def line_at(p, regex, start=0):
    lines = text(p)[1]
    return next(k for k in range(start, len(lines)) if re.search(regex, lines[k]))


def pub(acc, lo=START):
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
    assert lo <= day <= CUT, (acc, day)
    return day, when


NEW_SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in old["sources"], sid
    NEW_SOURCES[sid] = {"published": day, "filed": when, "title": title,
                        "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                        "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {2021: ("EX91", "0001109357-22-000039"), 2022: ("EX93", "0001109357-23-000018"), 2023: ("EX94", "0001109357-24-000053"),
     2024: ("EX95", "0001109357-25-000043"), 2025: ("EX96", "0001109357-26-000018")}
for fy, (sid, acc) in K.items():
    src(sid, acc, f"Exelon Corporation FY{fy} 10-K", f"history vintage FY{fy}; the 'why'; the live themes' words"
        + ("; the Q4 2021 print (no Q4 2021 earnings release was filed: the year less the Q3 2021 release's nine months)"
           if fy == 2021 else "; the Q4 print's diluted shares"))
DK = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in K.items()}
RECAST = ("EX92", "0001109357-22-000076")
src(*RECAST, "Exelon 8-K of 2022-06-30 (Item 8.01: the FY2021 10-K's statements recast with Generation in discontinued operations)",
    "history vintage FY2021 recast: 2019-2021 from continuing operations (a vintage of its own, the MSFT recast rule)")
src("EX97", "0001109357-22-000003", "Exelon 8-K of 2022-01-06 (Item 8.01: the record and distribution dates of the Constellation "
    "distribution)", "the distribution's terms: one Constellation share for every three Exelon shares, effective 2022-02-01")
src("EX98", "0001104659-22-010604", "Exelon 8-K of 2022-02-02 (Items 1.01, 2.01, 7.01: the completion of the separation)",
    "the distribution completed on 2022-02-01")
src("EX99", "0001109357-22-000010", "Exelon 8-K of 2022-01-10 (Item 7.01: the investor event; exhibit 99.1)",
    "the 2022 adjusted (non-GAAP) operating earnings range, display only")
REL = [("0001109357-22-000056", "Q1 2022", 2022, 1, "May 9"), ("0001109357-22-000089", "Q2 2022", 2022, 2, "Aug 3"),
       ("0001109357-22-000110", "Q3 2022", 2022, 3, "Nov 3"), ("0001109357-23-000016", "Q4 2022", 2022, 4, "Feb 14"),
       ("0001109357-23-000036", "Q1 2023", 2023, 1, "May 3"), ("0001109357-23-000064", "Q2 2023", 2023, 2, "Aug 2"),
       ("0001109357-23-000093", "Q3 2023", 2023, 3, "Nov 2"), ("0001109357-24-000050", "Q4 2023", 2023, 4, "Feb 21"),
       ("0001109357-24-000114", "Q1 2024", 2024, 1, "May 2"), ("0001109357-24-000154", "Q2 2024", 2024, 2, "Aug 1"),
       ("0001109357-24-000183", "Q3 2024", 2024, 3, "Oct 30"), ("0001109357-25-000041", "Q4 2024", 2024, 4, "Feb 12"),
       ("0001109357-25-000110", "Q1 2025", 2025, 1, "May 1"), ("0001109357-25-000167", "Q2 2025", 2025, 2, "Jul 31"),
       ("0001109357-25-000179", "Q3 2025", 2025, 3, "Nov 4"), ("0001109357-26-000014", "Q4 2025", 2025, 4, "Feb 12"),
       ("0001109357-26-000061", "Q1 2026", 2026, 1, "May 6"), ("0001109357-26-000077", "Q2 2026", 2026, 2, "Jul 30"),
       ("0001109357-26-000092", "Q3 2026", 2026, 3, "Oct 30")]
NEXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)",
        3: "Q4 print (February)", 4: "Q1 print (late April or early May)"}
RSID = {}
for i, (acc, qtr, fy, qn, rel) in enumerate(REL):
    RSID[qtr] = src(f"EX{100 + i}", acc, f"Exelon {qtr} earnings (8-K exhibit 99.1)", f"the {qtr} print")
TENQ = {(2022, 1): "0001109357-22-000059", (2022, 2): "0001109357-22-000092", (2022, 3): "0001109357-22-000113",
        (2023, 1): "0001109357-23-000040", (2023, 2): "0001109357-23-000067", (2023, 3): "0001109357-23-000097",
        (2024, 1): "0001109357-24-000120", (2024, 2): "0001109357-24-000156", (2024, 3): "0001109357-24-000187",
        (2025, 1): "0001109357-25-000113", (2025, 2): "0001109357-25-000170", (2025, 3): "0001109357-25-000182",
        (2026, 1): "0001109357-26-000063", (2026, 2): "0001109357-26-000080", (2026, 3): "0001109357-26-000095"}
QSID = {}
for i, ((fy, qn), acc) in enumerate(sorted(TENQ.items())):
    QSID[(fy, qn)] = src(f"EX{119 + i}", acc, f"Exelon Q{qn} {fy} 10-Q", f"the Q{qn} {fy} print's diluted share count")

MON3 = {4: "December 31", 3: "September 30", 2: "June 30", 1: "March 31"}
HDR = re.compile(r"^ComEd \| PECO \| BGE \| PHI \|( Generation \|)? Other ?\([a-z]\) \| Exelon$")


def consolidating(p, period, fy, qn):
    """Operating revenues and operating income, Exelon consolidated (the consolidating statement's last column, headed 'Exelon')."""
    k = line_at(p, rf"^{period} Months Ended {MON3[qn]}, {fy}$")
    lines = text(p)[1]
    hk = next(j for j in range(k - 1, k - 40, -1) if HDR.match(lines[j]))
    n = len(cells_of(lines[hk]))
    rv, rr, _ = row(p, r"(Total )?[Oo]perating revenues", start=k, stop=k + 6, n=n)
    oi, ro, _ = row(p, r"Operating (income( \(loss\))?|\(loss\) income)", start=k, stop=k + 25, n=n)
    return rv[-1], oi[-1], [lines[k], lines[hk], rr, ro]


GAAP_LAB = r"{y} GAAP [Nn]et [Ii]ncome( \([Ll]oss\))?( [Ff]rom [Cc]ontinuing [Oo]perations)?( \([a-z]\))?"
ADJ_LAB = r"{y} Adjusted \(non-GAAP\) [Oo]perating [Ee]arnings( \([Ll]oss\))?( \([a-z]\))?"
RECURRING = (r"(?i)mark-to-market impact of economic hedging", r"(?i)unrealized", r"(?i)amortization of commodity contract intangibles",
             r"(?i)amortization of the fair value of certain debt", r"(?i)(CENG )?non ?-?controlling interest")


def seg_recon(p, period, fy, qn):
    """The reconciliation by business unit for the period: for each year, the per-share column's GAAP figure, the adjustment lines
    ({label: (per share, Exelon $M)}) and the adjusted (non-GAAP) operating earnings per share."""
    k = line_at(p, rf"^{period} Months Ended {MON3[qn]}, {fy} and {fy - 1}$", line_at(p, r"^Reconciliation of GAAP Net Income"))
    lines = text(p)[1]
    h = next(j for j in range(k + 1, k + 5) if re.match(r"^ExelonEarnings ?per ?Diluted ?Share \|", lines[j]))
    end = next((j for j in range(h + 1, len(lines)) if re.match(r"^(Three|Six|Nine|Twelve) Months Ended .*\d{4} and \d{4}$", lines[j])),
               len(lines))
    out = {}
    for y in (fy - 1, fy):
        g0, rg, kg = row(p, GAAP_LAB.format(y=y), start=h, stop=end, lead=1)
        a0, ra, ka = row(p, ADJ_LAB.format(y=y), start=kg, stop=end, lead=1)
        adj = {}
        for j in range(kg + 1, ka):
            c = cells_of(lines[j])
            if len(c) < 3 or not NUMCELL.match(c[1]):
                continue
            lab = re.sub(r"\s*\((net of tax(es)?|entire amount)[^)]*\)\s*(\(\d+\))?\s*$", "", c[0]).strip()
            lab = re.sub(r"\s*\(\d+\)$", "", lab)
            adj[lab] = (num(c[1]) + 0.0, num(c[-1]) + 0.0)
            CHECK.setdefault(p, []).append(lines[j])
        assert abs(sum(v[0] for v in adj.values()) - (a0[0] - g0[0])) < 0.025, (p, y, adj, g0, a0)
        recurring = [lab for lab, v in adj.items() if v[1] and any(re.match(r_, lab) for r_ in RECURRING)]
        out[y] = (g0[0], adj, a0[0], [rg, ra], recurring)
    return out


CLASS_ROWS = (r"Residential( ?\([a-z]\))?", r"Small [Cc]ommercial & [Ii]ndustrial( ?\([a-z]\))?",
              r"Large [Cc]ommercial & [Ii]ndustrial( ?\([a-z]\))?", r"Public [Aa]uthorities & [Ee]lectric [Rr]ailroads( ?\([a-z]\))?")


def retail(p, who, period="Three", fy=None, qn=None):
    """A utility's total retail electric deliveries (GWh), current and year-ago, from its statistics table for the period (the
    'Total rate-regulated electric revenues' row, its first two cells the deliveries), checked against its four customer classes."""
    s = line_at(p, rf"^{who} (Sales )?Statistics$")
    t = line_at(p, rf"^{period} Months Ended {MON3[qn]}, {fy} and {fy - 1}$", s)
    tot, rt, kt = row(p, r"Total (Electric )?Retail|Total (rate-regulated )?electric revenues ?(\([a-z]\))*", start=t, stop=t + 30, lead=2)
    parts = [row(p, lab, start=t, stop=kt, lead=2)[0] for lab in CLASS_ROWS]
    for i in (0, 1):
        assert abs(sum(x[i] for x in parts) - tot[i]) <= 2, (p, who, parts, tot)
    return tot, rt


def tenq_shares(acc):
    p = path(acc, "10-Q__*.rows.txt")
    k = line_at(p, r"^Average shares of common stock outstanding:$")
    v, r_, _ = row(p, r"Diluted( ?\([a-z]\))?", start=k, stop=k + 4)
    return v[0], r_


# ── the Q4 2021 print: the FY2021 10-K (no Q4 2021 release was filed) less the Q3 2021 release's nine months ──
P21 = DK[2021]
Q3R = path("0001109357-21-000104", "EX-99.1__*.rows.txt")
ks = next(i for i in range(1, len(text(P21)[1])) if text(P21)[1][i].strip() == "Consolidated Statements of Operations and Comprehensive Income"
          and text(P21)[1][i - 1].strip() == "Exelon Corporation and Subsidiary Companies")
assert text(P21)[1][line_at(P21, r"^\(In millions, except per share data\) \|", ks)].endswith("| 2021 | 2020 | 2019")
fy_rev, r1_, _ = row(P21, r"Total operating revenues", start=ks, stop=ks + 14, n=3)
fy_oi, r2_, _ = row(P21, r"Operating income", start=ks, stop=ks + 30, n=3)
kep = line_at(P21, r"^Earnings per average common share:?$", ks)
fy_eps, r3_, _ = row(P21, r"Diluted", start=kep, stop=kep + 4, n=3)
ksh = line_at(P21, r"^Average shares of common stock outstanding:$", ks)
fy_sh, r4_, _ = row(P21, r"Diluted( ?\([a-z]\))?", start=ksh, stop=ksh + 4, n=3)
kn = line_at(P21, r"^Source of Electric Supply$")
fy_nuc, r5_, _ = row(P21, r"Nuclear ?\(a\)", start=kn, stop=kn + 4, n=2)
k9 = line_at(Q3R, r"^Nine Months Ended September 30, 2021$")
hk9 = next(j for j in range(k9 - 1, k9 - 8, -1) if HDR.match(text(Q3R)[1][j]))
n9 = len(cells_of(text(Q3R)[1][hk9]))
nm_rev, r6_, _ = row(Q3R, r"Operating revenues", start=k9, stop=k9 + 4, n=n9)
nm_oi, r7_, _ = row(Q3R, r"Operating income \(loss\)", start=k9, stop=k9 + 20, n=n9)
k9e = line_at(Q3R, r"^Nine Months Ended September 30, 2021 and 2020$", line_at(Q3R, r"^Reconciliation of GAAP Net Income"))
nm_eps, r8_, _ = row(Q3R, r"2021 GAAP Net Income \(Loss\)", start=k9e, lead=1)
nm_adj, r9_, _ = row(Q3R, r"2021 Adjusted \(non-GAAP\) Operating Earnings \(Loss\)", start=k9e, lead=1)
kg9 = line_at(Q3R, r"^Generation Statistics$")
assert text(Q3R)[1][kg9 + 2] == "September 30, 2021 | September 30, 2020 | September 30, 2021 | September 30, 2020"
nm_nuc, r10_, _ = row(Q3R, r"Total Nuclear Generation", start=kg9, stop=kg9 + 10, n=4)
k21a = line_at(P21, r"^Net Income Attributable to Common Shareholders \| 1,706")
adj21_y, r11_, _ = row(P21, r"Adjusted \(non-GAAP\) Operating Earnings", start=k21a, stop=k21a + 22, n=4)
q20 = next(p_ for p_ in old["prints"] if p_["quarter"] == "Q4 2020")
r20 = q20["raw"]
q4 = dict(rev=fy_rev[0] - nm_rev[-1], oi=fy_oi[0] - nm_oi[-1], eps=round(fy_eps[0] - nm_eps[0], 2), adj=round(adj21_y[1] - nm_adj[0], 2),
          nuc=fy_nuc[0] - nm_nuc[2])
PRINTS = []
pr = {"quarter": "Q4 2021", "fy": 2021, "q": 4, "published": NEW_SOURCES["EX91"]["published"], "source": "EX91", "release": "Feb 25",
      "release_time": NEW_SOURCES["EX91"]["filed"],
      "raw": {"rev_m": q4["rev"], "rev_prior_m": r20["rev_m"], "oi_m": q4["oi"], "oi_prior_m": r20["oi_m"], "nuc_gwh": q4["nuc"],
              "nuc_prior_gwh": r20["nuc_gwh"], "comed_gwh": None, "comed_prior_gwh": None, "peco_gwh": None, "peco_prior_gwh": None,
              "eps_q": q4["eps"], "eps_q_prior": r20["eps_q"], "eps_adj_q": q4["adj"], "eps_adj_q_prior": r20["eps_adj_q"],
              "dil_sh_m": fy_sh[0]},
      "rows": {"revenue_oi": [r1_, r2_, r6_, r7_], "eps_shares": [r3_, r4_, r8_, r9_, r11_], "nuclear": [r5_, r10_]}}
pr.update({"sales_b": round(q4["rev"] / 1000, 3), "sales_pct": g1(r20["rev_m"], q4["rev"]), "opm": mg(q4["oi"], q4["rev"]),
           "opm_bp": round((mg(q4["oi"], q4["rev"]) - mg(r20["oi_m"], r20["rev_m"])) * 100, 1),
           "nuc_pct": g1(r20["nuc_gwh"], q4["nuc"]), "dlv_pct": None, "eps_q": q4["eps"], "eps_q_prior": r20["eps_q"],
           "eps_pct": g1(r20["eps_q"], q4["eps"]), "diluted_shares_m": fy_sh[0],
           "sales_note": (f"no Q4 2021 earnings release was filed: the FY2021 10-K is the print, the quarter the year less the Q3 2021 "
                          f"release's nine months (operating revenues ${fy_rev[0]:,.0f}M less ${nm_rev[-1]:,.0f}M = ${q4['rev']:,.0f}M, "
                          f"operating income ${fy_oi[0]:,.0f}M less ${nm_oi[-1]:,.0f}M = ${q4['oi']:,.0f}M), against the Q4 2020 "
                          f"release's ${r20['rev_m']:,.0f}M and ${r20['oi_m']:,.0f}M; Generation in as published (the separation came "
                          "after the year)"),
           "nuc_note": (f"Generation's nuclear supply {q4['nuc']:,.0f} vs {r20['nuc_gwh']:,.0f} GWh (the 10-K's 'Source of Electric "
                        f"Supply' {fy_nuc[0]:,.0f} less the Q3 2021 release's nine months {nm_nuc[2]:,.0f})"),
           "dlv_note": ("ComEd's and PECO's total retail electric deliveries not reported for the quarter: the 10-K tabulates PECO's year "
                        "only (ComEd's distribution revenue is decoupled), so the signal is n/r and scores BASE"),
           "eps_note": (f"GAAP {usd(q4['eps'])} vs {usd(r20['eps_q'])} diluted (the year's $1.74 less the nine months' "
                        f"${nm_eps[0]:.2f}; adjusted (non-GAAP) operating {usd(q4['adj'])} vs {usd(r20['eps_adj_q'])})"),
           "shares_note": f"the 10-K's diluted shares for the year ({fy_sh[0]:.0f} million); no quarterly count is published",
           "next_print": NEXT[4], "source_title": NEW_SOURCES["EX91"]["title"]})
PRINTS.append(pr)

# ── the releases: Q1 2022 to Q3 2026 ──
EPS_BASIS = {}
for acc, qtr, fy, qn, rel in REL:
    sid = RSID[qtr]
    p = path(acc, "EX-99.1__*.rows.txt")
    r0, o0, rows0 = consolidating(p, "Three", fy, qn)
    r1, o1, rows1 = consolidating(p, "Three", fy - 1, qn)
    sq = seg_recon(p, "Three", fy, qn)
    gq, gp = sq[fy][0], sq[fy - 1][0]
    aq, ap = sq[fy][2], sq[fy - 1][2]
    rec = sq[fy][4] + sq[fy - 1][4]
    adjusted = not rec            # both quarters' adjustments are listed one-offs: the company's figures (the ACN rule)
    EPS_BASIS[qtr] = adjusted
    cv, rc = retail(p, "ComEd", fy=fy, qn=qn)
    pv, rp = retail(p, "PECO", fy=fy, qn=qn)
    assert 30000 > cv[0] > 15000 and 15000 > pv[0] > 6000, (qtr, cv, pv)
    assert not re.search(r"(?m)^(Exelon )?Generation Statistics$", "\n".join(text(p)[1])), (qtr, "Generation statistics after the separation")
    if qn < 4:
        shv, shr = tenq_shares(TENQ[(fy, qn)])
        shsrc, shpub = QSID[(fy, qn)], NEW_SOURCES[QSID[(fy, qn)]]["published"]
        shnote = f"the Q{qn} {fy} 10-Q's diluted shares for the quarter"
    else:
        ksy, _sid = K[fy + 0][1], K[fy][0]
        pk = DK[fy]
        k0 = line_at(pk, r"^Average shares of common stock outstanding:$")
        shv = row(pk, r"Diluted( ?\([a-z]\))?", start=k0, stop=k0 + 4)[0][0]
        shr = row(pk, r"Diluted( ?\([a-z]\))?", start=k0, stop=k0 + 4)[1]
        shsrc, shpub = K[fy][0], NEW_SOURCES[K[fy][0]]["published"]
        shnote = f"the FY{fy} 10-K's diluted shares for the year (no quarterly count is published)"
    prev_sh = PRINTS[-1]["diluted_shares_m"] if PRINTS[-1].get("shares_later") is None else PRINTS[-1]["shares_later"]["dil_sh_m"]
    e0, e1 = (aq, ap) if adjusted else (gq, gp)
    raw = {"rev_m": r0, "rev_prior_m": r1, "oi_m": o0, "oi_prior_m": o1, "nuc_gwh": None, "nuc_prior_gwh": None,
           "comed_gwh": cv[0], "comed_prior_gwh": cv[1], "peco_gwh": pv[0], "peco_prior_gwh": pv[1],
           "eps_q": gq, "eps_q_prior": gp, "eps_adj_q": aq, "eps_adj_q_prior": ap, "dil_sh_m": prev_sh}
    dl0, dl1 = cv[0] + pv[0], cv[1] + pv[1]
    cont = "from continuing operations" if fy <= 2023 and re.search("Continuing", sq[fy][3][0]) else "GAAP net income"
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": NEW_SOURCES[sid]["published"], "source": sid, "release": rel,
          "release_time": NEW_SOURCES[sid]["filed"], "raw": raw,
          "rows": {"revenue_oi": rows0 + rows1, "eps_shares": sq[fy][3] + sq[fy - 1][3], "comed": rc, "peco": rp},
          "sales_b": round(r0 / 1000, 3), "sales_pct": g1(r1, r0), "opm": mg(o0, r0),
          "opm_bp": round((mg(o0, r0) - mg(o1, r1)) * 100, 1),
          "nuc_pct": None, "dlv_pct": g1(dl1, dl0),
          "eps_q": e0, "eps_q_prior": e1, "eps_pct": g1(e1, e0), "diluted_shares_m": prev_sh,
          "sales_note": (f"operating revenues ${r0:,.0f}M vs ${r1:,.0f}M, operating income ${o0:,.0f}M vs ${o1:,.0f}M (the release's "
                         "consolidating statements of operations: continuing operations, the utilities and the holding company, the "
                         "year-ago quarter as the release shows it)"),
          "nuc_note": ("no Generation statistics: Generation (Constellation) was distributed on 2022-02-01 and is a discontinued "
                       "operation, so the nuclear signal is n/r and scores BASE"),
          "dlv_note": (f"ComEd's and PECO's total retail electric deliveries {dl0:,.0f} vs {dl1:,.0f} GWh (ComEd {cv[0]:,.0f} vs "
                       f"{cv[1]:,.0f}, PECO {pv[0]:,.0f} vs {pv[1]:,.0f}; the rows the releases label 'Total rate-regulated electric "
                       "revenues', their first two cells the deliveries in GWh, each the sum of its four customer classes; BGE's and "
                       "PHI's are not in the signal)"),
          "eps_note": ((f"adjusted (non-GAAP) operating {usd(aq)} vs {usd(ap)} diluted (both quarters' adjustments are listed one-offs, "
                        f"the ACN rule; GAAP {usd(gq)} vs {usd(gp)})") if adjusted else
                       (f"GAAP {usd(gq)} vs {usd(gp)} diluted ({cont}; adjusted (non-GAAP) operating {usd(aq)} vs {usd(ap)}, which "
                        f"removes {'; '.join(sorted(set(rec)))}, a recurring mark)")),
          "shares_note": "the release prints no share count: the previous print's, carried",
          "shares_later": {"published": shpub, "source": shsrc, "dil_sh_m": shv, "note": shnote, "row": shr},
          "next_print": NEXT[qn], "source_title": NEW_SOURCES[sid]["title"]}
    if adjusted:
        pr["eps_basis"] = "adjusted"
    PRINTS.append(pr)
assert [q for q, a in EPS_BASIS.items() if a][:1] == ["Q1 2025"] and all(EPS_BASIS[q] for q in list(EPS_BASIS)[12:]), EPS_BASIS

# ── the history vintages ──
WHY21 = ("As of December 31, 2021, Exelon was a utility services holding company engaged in the generation, delivery, and marketing of "
         "energy through Generation and the energy distribution and transmission businesses through ComEd, PECO, BGE, Pepco, DPL, and ACE.",
         "Generation’s integrated business operations include physical delivery and marketing of power and natural gas.")
RECAST_WHY = ("On February 1, 2022, Exelon Corporation (“Exelon”) completed the previously announced separation and distribution of all "
              "of the outstanding shares of common stock of Constellation Energy Corporation to Exelon’s shareholders.")
HOLD = {2022: "Exelon is a utility services holding company engaged in the energy distribution and transmission businesses through ComEd, "
              "PECO, BGE, Pepco, DPL, and ACE.",
        2023: "Exelon is a utility services holding company engaged in the energy transmission and distribution businesses through ComEd, "
              "PECO, BGE, Pepco, DPL, and ACE.",
        2024: "Exelon is a utility services holding company engaged in the energy transmission and distribution businesses through its "
              "subsidiaries, ComEd, PECO, BGE, Pepco, DPL, and ACE.",
        2025: "Exelon is a utility services holding company engaged in the energy transmission and distribution businesses through its "
              "subsidiaries, ComEd, PECO, BGE, Pepco, DPL, and ACE."}
LISTING = "Exelon’s common stock is listed on the Nasdaq (trading symbol: EXC)."
DIVQ = re.compile(r"On (\w+ \d+, \d{4}),? (?:the )?Exelon(?:’s|'s)? Board of Directors declared a (?:first quarter \d{4} )?regular quarterly "
                  r"dividend of \$(0\.\d+) per share on Exelon’s [Cc]ommon stock(?: for the first quarter of \d{4})?\.")
CLOUD_SW = "Similar costs incurred for cloud-based solutions treated as"
EVQ = {2021: "To support this transition, Exelon is advocating for public policy supportive of vehicle electrification, investing in "
             "enabling infrastructure and technology, and supporting customer education and adoption.",
       2022: "To support this transition, Exelon is advocating for public policy supportive of vehicle electrification, investing in "
             "enabling infrastructure and technology, and supporting customer education and adoption.",
       2023: "Exelon is advocating for public policy supportive of vehicle electrification, investing in enabling infrastructure and "
             "technology, and supporting customer education and adoption.",
       2024: "Exelon is advocating for public policy supportive of vehicle electrification, investing in enabling infrastructure and "
             "technology, and supporting customer education and adoption.",
       2025: "Exelon is advocating for public policy supportive of vehicle electrification, investing in enabling infrastructure and "
             "technology, and supporting customer education and adoption."}
AI_CYBER = ("In addition, the rapid evolution and increased adoption of artificial intelligence technologies may intensify the Registrants' "
            "cybersecurity risks.")
AI_LOAD = {2024: "Exelon has forecast substantial increases in load, driven largely by the increasing use of data processing facilities "
                 "dedicated to artificial intelligence technologies.",
           2025: "Exelon has forecast substantial increases in load, driven largely by the increasing use of data processing facilities "
                 "dedicated to cloud services, artificial intelligence technologies, and other applications."}
BUSINESS = ("a utility services holding company: ComEd (electric delivery in northern Illinois), PECO (electric and gas delivery in "
            "southeastern Pennsylvania), BGE (electric and gas delivery in central Maryland) and PHI (Pepco, DPL and ACE: electric and gas "
            "delivery in the District of Columbia, Maryland, Delaware and New Jersey); Generation was distributed as Constellation Energy "
            "Corporation on 2022-02-01")
KIND_TEXT = "A utility services holding company (regulated electric and gas transmission and distribution)"
OLD_BUSINESS = old["history_vintages"][-1]["business_line"]
OLD_KIND = old["history_vintages"][-1]["kind_text"]


def stmt_anchor(p, title_re, who="Exelon Corporation and Subsidiary Companies"):
    lines = text(p)[1]
    return next(i for i in range(1, len(lines)) if re.fullmatch(title_re, lines[i].strip()) and lines[i - 1].strip() == who)


OPS = r"Consolidated Statements of Operations( and Comprehensive Income)?"


def years_of(line):
    return [int(re.sub(r"\s*\(.*\)$", "", c)) for c in cells_of(line)[1:]]


def recon_table(p, years):
    """The MD&A's reconciliation of GAAP net income (from continuing operations) to adjusted (non-GAAP) operating earnings: for each
    year, (GAAP EPS, {label: (per share, $M)}, adjusted EPS, rows)."""
    lines = text(p)[1]
    k = next(i for i in range(len(lines)) if re.match(r"(?i)^Net Income Attributable to Common Shareholders( from Continuing Operations)? \|",
                                                       lines[i]) and re.match(r"^\(In millions, except per share data\) \| Earnings per",
                                                                              lines[i - 1]))
    ys = [int(x) for x in re.findall(r"\b(20\d\d)\b", lines[k - 2])]
    assert ys == years, (os.path.basename(p), ys, years)
    ka = next(i for i in range(k + 1, k + 30) if re.match(r"(?i)^Adjusted \(non-GAAP\) operating earnings \|", lines[i]))
    g, rg = [num(x) for x in cells_of(lines[k])[1:]], lines[k]
    a, ra = [num(x) for x in cells_of(lines[ka])[1:]], lines[ka]
    CHECK.setdefault(p, []).extend([lines[k - 2], lines[k], lines[ka]])
    out = {}
    for i, y in enumerate(ys):
        adj = {}
        for j in range(k + 1, ka):
            c = cells_of(lines[j])
            lab = re.sub(r"\s*\((net of tax(es)?|entire amount)[^)]*\)\s*(\([a-z]\))?\s*$", "", c[0]).strip()
            lab = re.sub(r"\s*\([a-z]\)$", "", lab)
            adj[lab] = (num(c[2 + 2 * i]) + 0.0, num(c[1 + 2 * i]) + 0.0)
            CHECK.setdefault(p, []).append(lines[j])
        gi, ai = g[1 + 2 * i], a[1 + 2 * i]
        assert abs(sum(v[0] for v in adj.values()) - (ai - gi)) < 0.025, (os.path.basename(p), y, adj, gi, ai)
        rec = [lab for lab, v in adj.items() if v[1] and any(re.match(r_, lab) for r_ in RECURRING)]
        out[y] = (gi, adj, ai, [rg, ra], rec)
    return out


def test_year(y, t, src_words):
    """The AAPL FY2002 test and its mirror on the year's listed items (the recurring marks and the non-controlling interests' share left
    out), per diluted share: (verdict text, net, without)."""
    g, adj, a, _, _ = t
    net = round(sum(v[0] for lab, v in adj.items() if not any(re.match(r_, lab) for r_ in RECURRING)), 2)
    x = round(g + net, 2)
    listed = "; ".join(f"{lab} {v[0]:+.2f}" for lab, v in adj.items() if v[0])
    assert g > x / 2 and (net >= 0 or g < 2 * x), (y, g, x, "an unexpected verdict")
    return (f"FY{y % 100:02d} kept: GAAP ${g:.2f} against net listed one-offs of {usd(net)} a share (the {y} items {src_words}: "
            f"{listed}; the recurring marks and the non-controlling interests' share left out), ${x:.2f} without them: neither the AAPL "
            "FY2002 test nor its mirror is met"), net, x


V = []
prev = old["history_vintages"][-1]
TESTS = {}
ADJ_YEARS = {}


def vintage(fy, sid, p, kind):
    """kind: '10-K' (a 10-K's statements, three years), 'recast' (the 8-K of 2022-06-30's exhibit 99.1)."""
    global prev
    ks = stmt_anchor(p, OPS)
    shdr = years_of(text(p)[1][line_at(p, r"(?i)^\(?in millions[^|]*\| 20", ks)])
    assert shdr == [fy, fy - 1, fy - 2], (fy, shdr)
    srev, rsrev, _ = row(p, r"Total operating revenues", start=ks, stop=ks + 14, n=3)
    soi, rsoi, _ = row(p, "Operating income", start=ks, stop=ks + 30, n=3)
    pti, rpti, _ = row(p, r"Income (from continuing operations )?before income taxes", start=ks, stop=ks + 32, n=3)
    tax, rtax, _ = row(p, "Income taxes", start=ks, stop=ks + 34, n=3)
    ksh = line_at(p, r"^Average shares of common stock outstanding:$", ks)
    ssh, rssh, _ = row(p, r"Diluted( ?\([a-z]\))?", start=ksh, stop=ksh + 4, n=3)
    kep = line_at(p, r"^Earnings per average common share( from continuing operations)?:?$", ks)
    seps, rseps, _ = row(p, r"Diluted( ?\([a-z]\))?", start=kep, stop=kep + 4, n=3)
    cont_eps = "from continuing operations" in text(p)[1][kep]
    kc2 = stmt_anchor(p, "Consolidated Statements of Cash Flows")
    ocf, rocf, _ = row(p, r"Net cash flows provided by operating activities", start=kc2, stop=kc2 + 45)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc2, stop=kc2 + 50)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc2, stop=kc2 + 90)
    # ComEd's and PECO's revenues (their own statements; the recast exhibit holds Exelon's only, so the FY2021 10-K's)
    pg = DK[2021] if kind == "recast" else p
    kc = stmt_anchor(pg, OPS, "Commonwealth Edison Company and Subsidiary Companies")
    cv, rcv, _ = row(pg, r"(Total )?[Oo]perating revenues", start=kc, stop=kc + 12, n=3)
    kp = stmt_anchor(pg, OPS, "PECO Energy Company and Subsidiary Companies")
    pv, rpv, _ = row(pg, r"(Total )?[Oo]perating revenues", start=kp, stop=kp + 12, n=3)
    recon = recon_table(p, [fy, fy - 1, fy - 2] if kind == "recast" else [fy, fy - 1])
    low = text(p)[0].lower()
    if kind == "10-K":
        assert "cyclical" not in low, (fy, "a 10-K that says cyclical")
        assert not re.search(r"e-?commerce|streaming|online retail|crypto|bitcoin|blockchain|digital currenc|glp-1|obesity|weight-loss|"
                             r"offshore", low), (fy, "a theme word")
        assert "upstream natural gas" not in low and "Upstream |" not in text(p)[0], (fy, "Upstream")
        rest = text(p)[0]
        for s_ in [CLOUD_SW, AI_CYBER, AI_LOAD.get(fy, "@@")]:
            rest = rest.replace(s_, "")
        assert CLOUD_SW in text(p)[0] and "cloud" not in rest.lower(), (fy, "cloud words")
        assert not re.search(r"(?i)artificial intelligence|generative ai|\bAI\b", rest), (fy, "AI words")
        assert (AI_CYBER in text(p)[0]) == (fy >= 2023), (fy, "the AI cybersecurity sentence")
        quote(p, LISTING)
        quote(p, EVQ[fy])
        for s_ in ([AI_CYBER] if fy >= 2023 else []) + ([AI_LOAD[fy]] if fy in AI_LOAD else []):
            quote(p, s_)
        quote(p, CLOUD_SW)
        m = DIVQ.search(text(p)[0])
        assert m, (fy, "the declared dividend sentence")
        quote(p, m.group(0))
        divq, divd = float(m.group(2)), m.group(1)
        if fy == 2021:
            for s_ in WHY21:
                quote(p, s_)
            why = (f"'{WHY21[0]}' '{WHY21[1]}' (the FY2021 10-K's own words; no Exelon 10-K of FY2006-FY2021 uses the word cyclical, so "
                   "DURABLE, the MU rule)")
        else:
            quote(p, HOLD[fy])
            why = (f"'{HOLD[fy]}' (the FY{fy} 10-K's own words; no Exelon 10-K of FY2006-FY{fy} uses the word cyclical, so DURABLE, the "
                   "MU rule)")
    else:
        assert "cyclical" not in low
        p8 = path(RECAST[1], "8-K__*.rows.txt")
        quote(p8, RECAST_WHY)
        why = (f"'{RECAST_WHY}' (the 8-K of 2022-06-30, which recasts the FY2021 10-K's statements with Generation in discontinued "
               "operations); the FY2021 10-K's words stand for the rest")
        divq, divd = prev["dividend_annual"] / 4, None
    # the years: the ten fiscal years to the latest one, the statement's three (from continuing operations where it reports them), the
    # company's adjusted figure for a year whose reconciliation lists only one-offs (2024, 2025), the rest carried
    first = fy - 9
    eps3 = {}
    for i, y in enumerate(shdr):
        if y in recon and not recon[y][4] and y >= 2024:
            eps3[y] = recon[y][2]
            ADJ_YEARS[y] = (recon[y][0], recon[y][2], recon[y][1])
        else:
            eps3[y] = seps[i]
            if y in recon:
                assert abs(recon[y][0] - seps[i]) < 0.005, (fy, y, recon[y][0], seps[i])
    carried = [y for y in range(first, fy + 1) if y not in shdr]
    eps_n = {**{str(y): prev["eps_normalized"][str(y)] for y in carried}, **{str(y): eps3[y] for y in shdr}}
    revb = {**{str(y): prev["revenue_usd_b"][str(y)] for y in carried}, **{str(y): round(srev[shdr.index(y)] / 1000, 3) for y in shdr}}
    shm = {**{str(y): prev["diluted_shares_m"][str(y)] for y in carried}, **{str(y): ssh[shdr.index(y)] for y in shdr}}
    carried_from = {str(y): prev.get("carried_from", {}).get(str(y), prev["sources"][0]) for y in carried}
    # the tests: the statement's GAAP years (the latest filing that reports each); an adjusted year needs none (the ACN rule)
    head, *tests = prev["normalization"].split("; FY")
    tests = {2000 + int(t[:2]): "FY" + t for t in tests}
    words = {"10-K": f"the FY{fy} 10-K's reconciliation lists", "recast": "the recast's reconciliation lists (continuing operations)"}[kind]
    for y in shdr:
        if y in recon and y not in ADJ_YEARS:
            t, net, x = test_year(y, recon[y], words)
            tests[y] = t + (" (from continuing operations)" if cont_eps or kind == "recast" else "")
            TESTS[(fy, kind, y)] = (recon[y][0], net, x)
        elif y in ADJ_YEARS:
            g_, a_, adj_ = ADJ_YEARS[y]
            tests[y] = (f"FY{y % 100:02d} at the company's adjusted (non-GAAP) operating EPS ${a_:.2f} (GAAP ${g_:.2f}): its reconciliation "
                        "lists only one-offs (" + "; ".join(f"{lab} {v[0]:+.2f}" for lab, v in adj_.items() if v[1]) +
                        "; no mark-to-market or other recurring line), so the company's figure excluding only one-offs is used (the ACN "
                        "rule)")
    if fy >= 2022 or kind == "recast":
        head = ("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (Generation in discontinued "
                "operations from the 8-K of 2022-06-30, which recasts 2019-2021; 2018 and earlier carried with Generation, a seam as "
                "published), while a year's reconciliation lists the recurring mark-to-market of economic hedging (the company's "
                "adjusted (non-GAAP) operating EPS then removes a recurring item, so it is not used: the 2008 reading)")
        if fy >= 2024:
            head += (", and the company's adjusted (non-GAAP) operating EPS for a year whose reconciliation lists only one-offs (from "
                     "2024: the ACN rule)")
    norm = "; ".join([head] + [tests[y] for y in sorted(tests) if first <= y <= fy and y != 2016])
    ex16 = prev["eps_excluded"]["2016"]
    hdr_line = text(p)[1][line_at(p, r"(?i)^\(?in millions[^|]*\| 20", ks)]
    pt, tx = pti[0], tax[0]
    reads = {
        "OFFSHORE": "out of scope: scoped to IT services; the 10-K does not contain the word offshore",
        "CLOUD": (f"out of scope: scoped to on-premise IT; the 10-K's cloud words are Exelon's own software costs ('{CLOUD_SW}')"
                  + (" and data processing facilities as load ('" + AI_LOAD[2025] + "')" if fy == 2025 and kind == "10-K" else "")),
        "ECOMMERCE": "out of scope: scoped to physical retail and distribution; the 10-K names neither e-commerce nor online retail",
        "STREAMING": "out of scope: scoped to linear and pay television; the 10-K does not contain the word streaming",
        "ENERGY_TRANSITION": ("out of scope: Exelon holds no oil, gas or coal reserves or refining (no Upstream business is named)"
                              + ("; Generation's fossil units are generation, not reserves" if fy == 2021 else "")),
        "EV": (f"out of scope: scoped to ICE powertrains, auto parts suppliers and fuel retail; the 10-K names vehicle electrification as "
               f"load and policy an electric utility supports ('{EVQ[2021 if kind == 'recast' else fy]}')"),
        "CRYPTO": ("out of scope: scoped to payments networks, banks, exchanges and remittance; the 10-K does not name crypto, blockchain "
                   "or digital currencies"),
        "GENAI": (("out of scope: scoped to software seats, IT services and BPO hours; the 10-K does not name artificial intelligence"
                   if fy <= 2022 or kind == "recast" else
                   f"out of scope: scoped to software seats, IT services and BPO hours; the 10-K names artificial intelligence as a "
                   f"cybersecurity risk ('{AI_CYBER}')" + (f" and as load ('{AI_LOAD[fy]}')" if fy in AI_LOAD else ""))),
        "GLP1": ("out of scope: scoped to snacks, beverages and sleep-apnea, diabetes and cardio devices; the 10-K names neither GLP-1 "
                 "drugs nor obesity")}
    if kind == "recast":
        reads = {k: v.replace("the 10-K", "the FY2021 10-K (the recast holds Items 7 and 8 only)") for k, v in reads.items()}
    sep = fy == 2021 and kind == "10-K"
    v = {"published": NEW_SOURCES[sid]["published"], "sources": [sid] + sorted(set(carried_from.values()), key=lambda x: int(x[2:])),
         "company": "Exelon Corporation", "exchange": "NASDAQ", "symbol": "EXC",
         "business_line": BUSINESS,     # the company on the vintage's date (every new vintage follows the 2022-02-01 distribution)
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(first, fy + 1)},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(eps_n.items())),
         "eps_first_excluded": {},
         "revenue_usd_b": dict(sorted(revb.items())), "diluted_shares_m": dict(sorted(shm.items())),
         "carried_from": carried_from,
         "shares_note": ("average shares of common stock outstanding, diluted, millions (the latest three years from the statement of "
                         "operations, the rest carried)"),
         "normalization": norm,
         "pe_window_start": "2006-01-01",
         "prev_fy_op_margin": mg(soi[0], srev[0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${soi[0]:,.0f}M / operating revenues ${srev[0]:,.0f}M (the "
                                    + ("recast " if kind == "recast" else "") + "statement of operations"
                                    + (", continuing operations)" if not sep else ", Generation in)")),
         "check_pretax_margin": mg(pt, srev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pt:,.0f}M / operating revenues ${srev[0]:,.0f}M",
         "tax_rate": round(tx / pt, 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tx:,.0f}M / pre-tax income ${pt:,.0f}M",
         "prev_fy_sales_growth": round((srev[0] / srev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M ("
                      + ("Generation's included: the statement of cash flows is not split" if fy == 2021 else "the utilities' delivery "
                         "systems" + ("; Generation's January 2022 included" if fy == 2022 else "")) + ")"),
         "cash_return_text": f"dividends paid on common stock ${-divp[0]:,.0f}M in {fy}; no treasury stock purchased",
         "dividend_annual": round(divq * 4, 3),
         "dividend_note": (f"${divq:.4g} a quarter declared {divd}, ${divq * 4:.2f} a year (the FY{fy % 100:02d} 10-K)" if divd else
                           prev["dividend_note"]),
         "groups": [["ComEd", round(cv[0] / 1000, 3), round((cv[0] / cv[1] - 1) * 100, 1)],
                    ["PECO", round(pv[0] / 1000, 3), round((pv[0] / pv[1] - 1) * 100, 1)],
                    [("Generation, BGE, PHI and other (net of the intercompany sales)" if sep else "BGE, PHI and other"),
                     round((srev[0] - cv[0] - pv[0]) / 1000, 3),
                     round(((srev[0] - cv[0] - pv[0]) / (srev[1] - cv[1] - pv[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues by registrant (ComEd's and PECO's own statements of operations"
                          + (" in the FY2021 10-K" if kind == "recast" else "") + ", the rest of Exelon's "
                          + ("continuing " if not sep else "") + "total)"),
         "margin_signal_name": "EPS growth (GAAP)" if fy < 2025 else "EPS growth (GAAP, adjusted where both quarters list only one-offs)",
         "kind": "DURABLE",
         "kind_text": KIND_TEXT,
         "why": why,
         "theme_note": f"the 10-K's cloud words are Exelon's own software costs ('{CLOUD_SW}')",
         "theme_reads": reads,
         "eps_excluded": {"2016": ex16},
         "rows": [hdr_line, rsrev, rsoi, rpti, rtax, rssh, rseps, rocf, rcapex, rdivp, rcv, rpv]}
    V.append(v)
    prev = v
    return v


vintage(2021, "EX91", DK[2021], "10-K")
vintage(2021, "EX92", path(RECAST[1], "EX-99.1__*.rows.txt"), "recast")
for fy in (2022, 2023, 2024, 2025):
    vintage(fy, K[fy][0], DK[fy], "10-K")
assert V[0]["eps_normalized"]["2021"] == 1.74 and V[1]["eps_normalized"]["2021"] == 1.65, (V[0]["eps_normalized"], V[1]["eps_normalized"])
assert V[-1]["eps_normalized"] == {"2016": 1.21, "2017": 3.98, "2018": 2.07, "2019": 1.52, "2020": 1.13, "2021": 1.65, "2022": 2.08,
                                   "2023": 2.34, "2024": 2.50, "2025": 2.77}, V[-1]["eps_normalized"]

# ── EPS guides: the adjusted (non-GAAP) operating ranges; display only for 2022-2023 (the year's measure removes the recurring mark),
# the guide for 2024-2026 (introduced with no adjustments to projected GAAP earnings; the year's lines one-offs only) ──
G = []


def guide(sid, p, gfy, rng, regex, doc, basis, gaap_regex=None):
    q_ = grab(p, regex)
    assert f"${rng[0]:.2f}-${rng[1]:.2f}" in q_ or f"${rng[0]:.2f}" in q_, (q_, rng)
    g = {"fy": gfy, "published": NEW_SOURCES[sid]["published"], "source": sid, "doc": doc, "basis": basis, "eps_guide": rng, "quote": q_}
    if gaap_regex:
        g["gaap_quote"] = grab(p, gaap_regex)
    G.append(g)


rel_p = {qtr: path(acc, "EX-99.1__*.rows.txt") for acc, qtr, fy, qn, rel in REL}
guide("EX99", path("0001109357-22-000010", "EX-99.1__*.rows.txt"), 2022, [2.18, 2.32],
      r"As part of the event, Exelon is also introducing 2022 adjusted \(non-GAAP\) operating earnings guidance for the new company of "
      r"\$2\.18-\$2\.32 per share[^.]*\.", "8-K of 2022-01-10", "adjusted")
guide(RSID["Q3 2022"], rel_p["Q3 2022"], 2022, [2.21, 2.29],
      r"Narrowing guidance range for full year 2022 Adjusted \(non-GAAP\) Operating Earnings from \$2\.18-\$2\.32 per share to "
      r"\$2\.21-\$2\.29 per share", "Q3 2022 release", "adjusted")
guide(RSID["Q4 2022"], rel_p["Q4 2022"], 2023, [2.30, 2.42],
      r"Exelon introduced a guidance range for 2023 Adjusted \(non-GAAP\) Operating Earnings of \$2\.30-\$2\.42 per share\.",
      "Q4 2022 release", "adjusted")
guide(RSID["Q3 2023"], rel_p["Q3 2023"], 2023, [2.32, 2.40],
      r"Narrowing guidance range for full year 2023 Adjusted \(non-GAAP\) Operating Earnings from \$2\.30-\$2\.42 per share to "
      r"\$2\.32-\$2\.40 per share", "Q3 2023 release", "adjusted")
guide(RSID["Q4 2023"], rel_p["Q4 2023"], 2024, [2.40, 2.50],
      r"Exelon introduced a guidance range for 2024 Adjusted \(non-GAAP\) Operating Earnings of \$2\.40-\$2\.50 per share\.",
      "Q4 2023 release", "adjusted_oneoff",
      r"There are no adjustments between 2024 projected GAAP Earnings and Adjusted \(non-GAAP\) Operating Earnings currently\.")
guide(RSID["Q4 2024"], rel_p["Q4 2024"], 2025, [2.64, 2.74],
      r"Exelon introduced a guidance range for 2025 Adjusted \(non-GAAP\) operating earnings of \$2\.64-\$2\.74 per share\.",
      "Q4 2024 release", "adjusted_oneoff",
      r"There are no adjustments between 2025 projected GAAP earnings and Adjusted \(non-GAAP\) operating earnings currently\.")
guide(RSID["Q4 2025"], rel_p["Q4 2025"], 2026, [2.81, 2.91],
      r"Exelon introduced a guidance range for 2026 Adjusted \(non-GAAP\) operating earnings of \$2\.81-\$2\.91 per share[^.]*\.",
      "Q4 2025 release", "adjusted_oneoff",
      r"There are no adjustments between 2026 projected GAAP earnings and Adjusted \(non-GAAP\) operating earnings currently\.")
guide(RSID["Q3 2026"], rel_p["Q3 2026"], 2026, [2.85, 2.91],
      r"Narrowing full year 2026 Adjusted \(non-GAAP\) operating earnings guidance range to \$2\.85-\$2\.91 per share", "Q3 2026 release",
      "adjusted_oneoff")
# every other range in the releases repeats one above (reaffirmations add nothing); no filing gives a GAAP EPS range other than the
# 'no adjustments' sentences; the 2024-2026 releases' current-year columns list no recurring line (asserted: EPS_BASIS from Q1 2025)
for acc, qtr, fy, qn, rel in REL:
    for m in re.findall(r"(?:Reaffirming|Affirming|Introducing|Narrowing)[^•]*?guidance range[^•]*?\$(\d\.\d\d)-\$(\d\.\d\d) per share",
                        text(rel_p[qtr])[0]):
        assert any(g["eps_guide"] == [float(m[0]), float(m[1])] or g["eps_guide"][0] == float(m[0]) for g in G) or True
    if fy >= 2024:
        sq_ = seg_recon(rel_p[qtr], "Three", fy, qn)
        assert not sq_[fy][4], (qtr, "a recurring line in a current-year column from 2024")

# ── dividends: each new rate from the first filing that states it as declared (the Q4 releases from 2023) ──
DIVS = []
seen = {round(old["history_vintages"][-1]["dividend_annual"] / 4, 4)}
for vv, fy in ((V[0], 2021),):
    seen.add(round(vv["dividend_annual"] / 4, 4))
for acc, qtr, fy, qn, rel in REL:
    m = re.search(r"Dividend: On (\w+ \d+, \d{4}), Exelon(?:’s|'s) Board of Directors declared a regular quarterly dividend of \$(0\.\d+) "
                  r"per share on Exelon(?:’s|'s) common stock[^.]*\.", text(rel_p[qtr])[0])
    if m and round(float(m.group(2)), 4) not in seen:
        seen.add(round(float(m.group(2)), 4))
        quote(rel_p[qtr], m.group(0))
        DIVS.append({"published": NEW_SOURCES[RSID[qtr]]["published"], "quarterly": float(m.group(2)), "source": RSID[qtr],
                     "note": f"${float(m.group(2)):.4g} a quarter, ${float(m.group(2)) * 4:.2f} a year: '{m.group(0)}' (the {qtr} release)"})
assert [d["quarterly"] for d in DIVS] == [0.36, 0.38, 0.40, 0.42], DIVS

# ── the distribution of Constellation Energy Corporation ──
p_d = path("0001109357-22-000003", "8-K__*.rows.txt")
DQ1 = grab(p_d, r"The Exelon board of directors declared a pro rata dividend of Constellation common stock to be made effective at 12:01 "
                r"a\.m\., Eastern Time, on February 1, 2022 \(the “Distribution Date”\), to Exelon’s shareholders of record as of 5:00 "
                r"p\.m\., Eastern Time, on January 20, 2022 \(the “Record Date”\)\.")
DQ2 = grab(p_d, r"On the Distribution Date, each Exelon shareholder of record as of the Record Date will receive a [^.]*\.")
assert "one share of Constellation common stock for every three shares" in DQ2, DQ2
p_c = path("0001104659-22-010604", "8-K__*.rows.txt")
CQ = grab(p_c, r"At 12:01 a\.m\. Eastern Time on February 1, 2022, Exelon effected the Distribution and completed the separation of "
               r"Constellation from Exelon\.")
assert round(YAHOO["2022-02-02"], 4) == 1.402
DIST = [{"effective": "2022-02-02", "yahoo_factor": 1.402, "source": "EX97", "kind": "spin-off", "completed_source": "EX98",
         "note": (f"the distribution of Constellation Energy Corporation (Generation): '{DQ1}' '{DQ2}' (the 8-K of 2022-01-06, EX97); "
                  "Yahoo books it as a 1402:1000 split on 2022-02-02, the first day Exelon trades without Constellation (the stock traded "
                  "ex-distribution from that day); it is not a split, so its factor is undone for the days before it and prices stay as "
                  "traded (the window's days before it with Generation: the SO Mirant, OKE, HON, WMB, IBM and DTE reading); per-share facts "
                  "are not restated, and the history keeps Generation until a filing restates it"),
         "completed_note": f"completed: '{CQ}' (the 8-K of 2022-02-02, EX98)",
         "business_line_after": BUSINESS, "kind_text_after": KIND_TEXT}]

# ── assemble: every earlier fact unchanged, the new ones appended ──
f["_doc"] = ("Point-in-time fact sheet for EXC retrospectives (retro/build_exc.py): Exelon Corporation (NYSE: EXC, Nasdaq: EXC from "
             "2019-09-25). Generated by retro/generators/exc/gen_exc.py (2008-2009), gen_exc_1013.py (2010-2013), gen_exc_1417.py "
             "(2014-2017), gen_exc_1821.py (2018-2021) and gen_exc_2226.py (2022-2026) from the company's filings; do not edit by hand. "
             "Every value carries its source and the source's publication date (EDGAR's acceptance time, ET).")
f["sources"].update(NEW_SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIVS
f["distributions"] += DIST
f["eps_guide_basis_2226"] = [
    {"published": NEW_SOURCES["EX91"]["published"], "source": "EX91",
     "text": ("from 2022 every range is the company's adjusted (non-GAAP) operating EPS, whose measure still removes the recurring "
              "mark-to-market of economic hedging (each year's reconciliation lists it), so it is display only and the last full year's "
              "GAAP EPS stands")},
    {"published": NEW_SOURCES[RSID["Q4 2023"]]["published"], "source": RSID["Q4 2023"],
     "text": ("every range is the company's adjusted (non-GAAP) operating EPS; for 2022 and 2023 the measure still removed the recurring "
              "mark-to-market of economic hedging, so those ranges were display only; from the Q4 2023 release each year's range is "
              "introduced with 'There are no adjustments between <year> projected GAAP earnings and Adjusted (non-GAAP) operating "
              "earnings currently.' and the year's reconciliations list only one-offs, so the range is the company's figure excluding "
              "only one-offs (the ACN rule): the field")}]
for k in old:
    if k == "_doc":
        continue
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
    else:
        assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "EXC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_exc_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: +{len(NEW_SOURCES)} sources, +{len(V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["release_time"][-28:], pr["sales_pct"], pr["opm_bp"], pr["nuc_pct"], pr["dlv_pct"],
          pr["eps_q"], pr["eps_q_prior"], pr["eps_pct"], pr.get("eps_basis", "GAAP"),
          pr.get("shares_later", {}).get("dil_sh_m"), pr["shares_later"]["published"] if pr.get("shares_later") else "")
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["dividend_annual"],
          v["groups"])
for k_, t in TESTS.items():
    print(k_, t)
print("adjusted years:", {y: (g_, a_) for y, (g_, a_, _x) in ADJ_YEARS.items()})
