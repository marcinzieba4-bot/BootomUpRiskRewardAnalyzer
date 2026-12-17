#!/usr/bin/env python3
"""Extend retro/facts/PEG.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_peg.py, gen_peg_1013.py, gen_peg_1417.py and gen_peg_1821.py: only PSEG's consolidated figures and
per-share data are read from the combined filings (each statement asserted directly under the "PUBLIC SERVICE ENTERPRISE GROUP
INCORPORATED" heading); each raw figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim
checklist); every rate, margin and change is computed, never typed; every quoted sentence is asserted present in its own filing word for
word. The releases keep the 2018-2021 layout (the "Consolidated Operating Earnings (non-GAAP) Reconciliation" and the consolidating
statements of operations, read by their own header columns), but from the Q1 2022 release the merchant column is "Carbon-Free,
Infrastructure & Other (CFIO)", renamed "PSEG Power & Other" from the Q1 2023 release: the column that holds PSEG Power ("(a) Includes
activities at PSEG Power, Energy Holdings, PSEG Long Island and the Parent."), read for the frozen PSEG Power earnings signal. Every 10-K
of the range reserves Item 6, so each vintage takes the statement of operations' three years and carries the rest. FY2021 is a GAAP loss
($(1.29)), excluded as the latest year and then a gap. Only filings accepted on or before 2026-12-11 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 788784 <dir>
    python3 retro/tools/edgar.py fetch 788784 <dir> --from 2021-12-01 --to 2026-12-11 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/peg/gen_peg_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/PEG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_peg_2226.json

--facts-in is the 2008-2021 sheet gen_peg_1821.py writes (default: retro/facts/PEG.json, which must then hold 2008-2021 only). What the
batch reads and decides is in retro/README.md, "PEG 2022-2026". This is the series' last range.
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
CIK = 788784
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PEG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PEG.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
assert any(s["published"] >= "2021-01-01" for s in old["sources"].values()), "--facts-in must hold 2018-2021"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
HEAD = "PUBLIC SERVICE ENTERPRISE GROUP INCORPORATED"


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        raw = open(p, encoding="utf-8", errors="replace").read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([A-Za-z]\))+$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after `start` and the
    first line matching `anchor` (then `after`), whose other cells are numbers (footnote markers dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def peg_anchor(p, heading):
    """The line index of the first `heading` directly under PSEG's own heading (the combined filing's first set)."""
    lines = text(p)[1]
    for k in range(1, len(lines)):
        if re.search(heading, lines[k]) and lines[k - 1].strip() == HEAD:
            return k
    raise AssertionError((os.path.basename(p), heading))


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


def src(sid, acc, title, supports):
    assert sid not in f["sources"], sid
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
g1e = lambda a, b: None if a == 0 else g1(a, b)        # (PEG 2022-2026) EPS growth over a year-ago $0.00 is n/m (the F rule): None
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
musd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── sources (PG134 on; PG1-PG133 are the 2008-2021 sheet's, kept as they are) ──
K = [("PG134", "0001628280-22-003860", 2021, "10-K__pseg-20211231.rows.txt"),
     ("PG135", "0001628280-23-004411", 2022, "10-K__pseg-20221231.rows.txt"),
     ("PG136", "0001628280-24-006885", 2023, "10-K__pseg-20231231.rows.txt"),
     ("PG137", "0000950170-25-026874", 2024, "10-K__peg-20241231.rows.txt"),
     ("PG138", "0001193125-26-077446", 2025, "10-K__peg-20251231.rows.txt")]
for sid, acc, fy, _ in K:
    src(sid, acc, f"Public Service Enterprise Group FY{fy} 10-K",
        f"history vintage FY{fy} (statement of operations, of stockholders' equity and of cash flows, the segment note); "
        "the 'why' and the theme readings")
NXT = {4: "Q1 print (late April or early May)", 1: "Q2 print (late July or early August)",
       2: "Q3 print (late October or early November)", 3: "Q4 print (late February)"}
QE = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
_rel = [("0001193125-22-051232", 2021, 4, "Feb 24"), ("0001193125-22-137829", 2022, 1, "May 3"),
        ("0001193125-22-209564", 2022, 2, "Aug 2"), ("0001193125-22-273334", 2022, 3, "Oct 31"),
        ("0001193125-23-043043", 2022, 4, "Feb 21"), ("0001193125-23-131492", 2023, 1, "May 2"),
        ("0001193125-23-200002", 2023, 2, "Aug 1"), ("0001193125-23-266794", 2023, 3, "Oct 31"),
        ("0001193125-24-045482", 2023, 4, "Feb 26"), ("0001193125-24-123861", 2024, 1, "Apr 30"),
        ("0001193125-24-188316", 2024, 2, "Jul 30"), ("0001193125-24-250287", 2024, 3, "Nov 4"),
        ("0001193125-25-034436", 2024, 4, "Feb 25"), ("0001193125-25-105862", 2025, 1, "Apr 30"),
        ("0001193125-25-173127", 2025, 2, "Aug 5"), ("0001193125-25-261789", 2025, 3, "Nov 3"),
        ("0001193125-26-073678", 2025, 4, "Feb 26"), ("0001193125-26-205254", 2026, 1, "May 5"),
        ("0001193125-26-331660", 2026, 2, "Aug 4"), ("0001193125-26-442778", 2026, 3, "Nov 2")]
REL = [(f"PG{139 + i}", acc, f"Q{q} {fy}", fy, q, rel, NXT[q], QE[q]) for i, (acc, fy, q, rel) in enumerate(_rel)]
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"PSEG {qtr} earnings release (8-K exhibit 99)", f"the {qtr} print and its operating EPS guidance")
_tq = [("0001628280-22-012019", "Q1 2022"), ("0001628280-22-020260", "Q2 2022"), ("0001628280-22-027422", "Q3 2022"),
       ("0000788784-23-000002", "Q1 2023"), ("0000788784-23-000007", "Q2 2023"), ("0000788784-23-000008", "Q3 2023"),
       ("0001628280-24-019352", "Q1 2024"), ("0001628280-24-033496", "Q2 2024"), ("0000950170-24-120749", "Q3 2024"),
       ("0000950170-25-061108", "Q1 2025"), ("0000950170-25-103096", "Q2 2025"), ("0001193125-25-262643", "Q3 2025"),
       ("0001193125-26-206545", "Q1 2026"), ("0001193125-26-332943", "Q2 2026"), ("0001193125-26-443789", "Q3 2026")]
TENQ = [(f"PG{159 + i}", acc, q) for i, (acc, q) in enumerate(_tq)]
for sid, acc, q in TENQ:
    src(sid, acc, f"Public Service Enterprise Group {q} 10-Q (condensed consolidated statement of stockholders' equity)",
        f"the {q} quarter's dividends per share")
# the two Item 7.01 8-Ks of the range that state a year's operating EPS range before any release does (each Item 7.01 and 8.01 exhibit
# of the range was scanned for an EPS range; the others repeat a release's range for the same year)
G8K = [("PG174", "0001193125-22-283643", "8-K of 2022-11-14 (investor materials)", "EX-99__*.rows.txt"),
       ("PG175", "0001193125-23-298642", "8-K of 2023-12-19 (guidance initiation)", "EX-99__*.rows.txt")]
for sid, acc, title, _ in G8K:
    src(sid, acc, f"PSEG {title}, exhibit 99", "an operating EPS range (no field: the NDT/MTM basis)")

# ── the prints: the release's consolidating statements of operations and its operating earnings reconciliation ──
END = lambda end, y: re.compile(rf"(For the )?(Quarter|Three Months) [Ee]nded {end}, {y}")       # 'ended' in the Q1 2024 release
FYEND = lambda y: re.compile(rf"(For the )?(Twelve Months|Year)[ -][Ee]nded December 31, {y}")
BOUND = re.compile(r"^((For the )?(Quarter|Three Months|Six Months|Nine Months|Twelve Months|Year)[ -][Ee]nded .*\d{4}|Attachment \d+)$")
# the merchant column: 'PSEGPower' (Q4 2021), then 'Carbon-Free, Infrastructure & Other (CFIO)' / 'CFIO' (2022), then 'PSEG Power &
# Other' (from Q1 2023), each footnoted '(a) Includes activities at PSEG Power, Energy Holdings, PSEG Long Island and the Parent.'
MERCH = re.compile(r"POWER|CFIO", re.I)


def block(p, pat, start):
    """A consolidating statement block's PSEG, merchant (PSEG Power, CFIO or PSEG Power & Other) and PSE&G columns: revenues, operating
    income, operating earnings and net income. The header row (the line starting 'PSEG |' within four lines of the period label) names
    the columns."""
    lines = text(p)[1]
    k = next(i for i in range(start, len(lines)) if pat.fullmatch(lines[i].strip()))
    kh = next(i for i in range(k + 1, k + 5) if lines[i].startswith("PSEG |"))
    hdr = [c.strip() for c in lines[kh].split("|")]
    assert hdr[0] == "PSEG" and hdr.count("PSE&G") == 1 and sum(bool(MERCH.search(c)) for c in hdr[1:]) == 1, hdr
    ip, ig = next(i for i, c in enumerate(hdr) if i and MERCH.search(c)), hdr.index("PSE&G")
    kend = next((i for i in range(kh + 1, len(lines)) if BOUND.match(lines[i].strip())), len(lines))
    n = len(hdr)
    rv, rr, kr = row(p, "OPERATING REVENUES", start=kh + 1, n=n, stop=kend)
    oi, ro, _ = row(p, r"OPERATING INCOME( \(LOSS\))?", start=kr, n=n, stop=kend)
    oe, roe, _ = row(p, r"OPERATING EARNINGS( \(LOSS\))?( \(non-GAAP\))?", start=kr, n=n, stop=kend)
    assert not any("Discontinued" in lines[i] for i in range(kr, kend)), (os.path.basename(p), pat.pattern)
    ic, ri, _ = row(p, r"NET INCOME( \(LOSS\))?", start=kr, n=n, stop=kend)
    return {"rev": rv[0], "oi": oi[0], "cont": ic[0], "power": ic[ip], "pseg": ic[ig], "power_op": oe[ip], "pseg_op": oe[ig],
            "rows": [rr, ro, ri, roe], "k": kend, "header": lines[kh], "merch": hdr[ip]}


PRINTS, RECURRING, OFFS = [], {}, {}
for sid, acc, qtr, fy, qn, rel, nxt, end in REL:
    p = path(acc, "EX-99__*.rows.txt")
    lines = text(p)[1]
    assert not any("Discontinued Operations" in l for l in lines), (qtr, "discontinued operations: decide the continuing basis first")
    ka = next(k for k, l in enumerate(lines) if re.fullmatch(r"Consolidated Operating Earnings( \(non-GAAP\))? Reconciliation", l.strip()))
    kyr = next(k for k in range(ka, ka + 6) if re.fullmatch(r"(Reconciling Items \| )?\d{4}( \| \d{4})+", lines[k].strip()))
    ncol = len(re.findall(r"\d{4}", lines[kyr]))
    assert ncol in ((2, 3) if qn == 1 else (4,)), (qtr, lines[kyr])
    sh, rsh, ksh = row(p, r"(PSEG )?Fully Diluted Average Shares Outstanding \(in millions\)( ?\([a-z]\))?", start=ka, n=ncol)
    eg, reg, keg = row(p, r"Net Income( \(Loss\))?", start=ksh, n=ncol)
    eo, reo, keo = row(p, r"Operating Earnings \(non-GAAP\)", start=keg, n=ncol)
    cur = block(p, END(end, fy), 0)
    pri = block(p, END(end, fy - 1), cur["k"])
    # net income per share asserted to equal net income over the reconciliation's shares to a cent (a loss quarter or year: its own
    # basic-share denominator, as the release states; Q1 2022's net loss of $2 million is 'less than $0.01 per share', printed 0.00)
    assert abs(cur["cont"] / sh[0] - eg[0]) < 0.011 and abs(pri["cont"] / sh[1] - eg[1]) < 0.011, (qtr, "net income per share")
    excl = re.search(r"Operating Earnings exclude[^.]*\.", text(p)[0])
    assert excl and re.search(r"NDT|Nuclear Decommissioning Trust", excl.group(0)), (qtr, "the operating earnings definition")
    RECURRING[sid] = quote(p, excl.group(0))
    merch = re.sub(r"\s*\((a|b)\)$", "", cur["merch"])
    seg_name = "PSEG Power" if merch.upper().replace(" ", "") == "PSEGPOWER" else (
        "CFIO" if "CFIO" in merch else "PSEG Power & Other")
    # from Q1 2022 the merchant column's footnote names PSEG Power first among its activities (asserted and quoted)
    foot = None if seg_name == "PSEG Power" else quote(p, re.search(r"Includes activities at PSEG Power,[^.]*\.", text(p)[0]).group(0))
    raw = {"rev_m": cur["rev"], "rev_prior_m": pri["rev"], "oi_m": cur["oi"], "oi_prior_m": pri["oi"],
           "power_m": cur["power"], "power_prior_m": pri["power"], "pseg_m": cur["pseg"], "pseg_prior_m": pri["pseg"],
           "eps_op_q": eo[0], "eps_op_q_prior": eo[1], "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0]}
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": f["sources"][sid]["published"], "source": sid, "release": rel,
        "release_time": f["sources"][sid]["filed"], "raw": raw,
        "rows": {"revenue": cur["rows"][0], "revenue_prior": pri["rows"][0], "op_income": cur["rows"][1], "op_income_prior": pri["rows"][1],
                 "continuing": cur["rows"][2], "continuing_prior": pri["rows"][2], "sub_operating": cur["rows"][3],
                 "sub_operating_prior": pri["rows"][3], "eps_operating": reo, "eps_gaap": reg,
                 "shares": rsh, "power_operating": cur["rows"][3], "pseg_operating": pri["rows"][3]},
        "sales_b": round(cur["rev"] / 1000, 3), "sales_pct": g1(pri["rev"], cur["rev"]),
        "opm": mg(cur["oi"], cur["rev"]), "opm_bp": round((mg(cur["oi"], cur["rev"]) - mg(pri["oi"], pri["rev"])) * 100, 1),
        "power_pct": g1(pri["power"], cur["power"]), "pseg_pct": g1(pri["pseg"], cur["pseg"]),
        "eps_q": eg[0], "eps_q_prior": eg[1], "eps_pct": g1e(eg[1], eg[0]), "diluted_shares_m": sh[0], "eps_basis": "reported",
        "sales_note": (f"operating revenues ${cur['rev']:,.0f}M vs ${pri['rev']:,.0f}M, operating income ${cur['oi']:,.0f}M vs "
                       f"${pri['oi']:,.0f}M (the release's consolidating statement of operations)"),
        "seg_basis": "net income" if seg_name == "PSEG Power" else f"net income; the PSEG Power signal reads the {seg_name} column",
        "seg_note": (f"net income (GAAP): {seg_name} ${cur['power']:,.0f}M vs ${pri['power']:,.0f}M, PSE&G "
                     f"${cur['pseg']:,.0f}M vs ${pri['pseg']:,.0f}M (their operating earnings ${cur['power_op']:,.0f}M and "
                     f"${cur['pseg_op']:,.0f}M leave out the NDT fund's and MTM results)"
                     + ("" if seg_name == "PSEG Power" else
                        f"; the {seg_name} column ('{foot}', the release's footnote), each quarter against the year-ago column as "
                        "the release recasts it")),
        "eps_note": (f"GAAP {usd(eg[0])} vs {usd(eg[1])} (operating {usd(eo[0])} vs {usd(eo[1])}, which "
                     "also excludes the NDT fund's and MTM results, recurring marks)"
                     + ("; the year-ago EPS is $0.00, so the growth is n/m (the F rule) and the signal scores BASE" if eg[1] == 0 else "")),
        "next_print": nxt, "source_title": f["sources"][sid]["title"]}
    if qn == 4:      # the release's full year, until the 10-K: GAAP EPS (the 2009 basis)
        cy = block(p, FYEND(fy), pri["k"])
        py = block(p, FYEND(fy - 1), cy["k"])
        k12 = kyr + 1
        k12e = next(k for k in range(k12, len(lines)) if re.match(r"^(PSEG )?Fully Diluted Average Shares", lines[k]))
        first = next(cells_of(lines[k])[0] for k in range(k12 + 1, k12e) if len(cells_of(lines[k])) >= 5
                     and all(NUMCELL.match(x) for x in cells_of(lines[k])[1:] if x))
        assert first.startswith("Net Income"), (qtr, first)       # every table of the range runs from net income to operating earnings
        items = []
        for k in range(k12, k12e):
            c = cells_of(lines[k])
            vals = [x for x in c[1:] if x]
            if len(vals) in (4, 5) and all(NUMCELL.match(x) for x in vals) and not re.search(
                    r"^(Non-GAAP )?Operating Earnings|^Net Income|NDT|Nuclear Decommissioning|Fund Related|Mark-to-Market|MTM|^Income Taxes", c[0]):
                v_ = num(vals[2])
                if v_:              # the table adds each item back to net income: a charge is positive, its effect on net income negative
                    items.append((c[0], -v_, ", pre-tax" in c[0]))
                    CHECK.setdefault(p, []).append(lines[k])
        if cy["cont"] < 0:
            # a GAAP loss (FY2021: the PSEG Fossil sale's impairment): excluded as the latest year and then a gap (the MU, NEM, LYB and
            # MMM loss rule; no one-off test is needed, a loss has no P/E)
            excl_txt = (f"FY{fy % 100:02d} excluded: a GAAP net loss of {usd(eg[2])} a share ({musd(cy['cont'])}; the {qtr} release), "
                        "no year of EPS for a P/E (the loss rule), as the latest year and then a gap, its own days out of the P/E window")
        else:
            excl_txt = None
            ch_hi = -sum(v for _, v, _t in items if v < 0) - sum(v for _, v, t in items if v > 0 and not t)
            bn_hi = sum(v for _, v, _t in items if v > 0)
            assert not ch_hi > cy["cont"] and not bn_hi > cy["cont"] - bn_hi, (qtr, "a one-off test is met", items)
            OFFS[fy] = (items, ch_hi, bn_hi, cy["cont"])
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eg[2], "eps_gaap": eg[2],
                           "revenue_usd_b": round(cy["rev"] / 1000, 3), "diluted_shares_m": sh[2],
                           "sales_growth": round((cy["rev"] / py["rev"] - 1) * 100, 1),
                           "rows": cy["rows"][:1] + py["rows"][:1],
                           "normalization_note": (f"FY{fy % 100:02d} GAAP {usd(eg[2])} (operating "
                                                  f"{usd(eo[2])}, which also excludes the NDT fund's and MTM results), operating "
                                                  f"revenues ${cy['rev']:,.0f}M and {sh[2]:.0f} million diluted shares from the {qtr} "
                                                  "release until the 10-K")}
        if excl_txt:
            pr["fy_actual"]["excluded"] = excl_txt
    PRINTS.append(pr)
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if p["q"] == 4] == [-1.29, 2.06, 5.13, 3.54, 4.22], "the Q4 releases' GAAP years"

# ── dividends: each 10-Q's statement of stockholders' equity, 'Cash Dividends at $X per share on Common Stock' in its first block, the
# quarter's three months (asserted: the block runs to the quarter's own balance date) ──
QEND = {"Q1": "March 31", "Q2": "June 30", "Q3": "September 30"}
DIV = []
for sid, acc, q in TENQ:
    p = path(acc, "10-Q__*.rows.txt")
    lines = text(p)[1]
    ke = peg_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF STOCKHOLDERS. EQUITY")
    kd = next(k for k in range(ke, ke + 40) if re.match(r"^Cash Dividends at \$[\d.]+ per share on Common Stock \|", lines[k]))
    kb = next(k for k in range(kd, kd + 10) if lines[k].startswith("Balance as of"))
    assert lines[kb].startswith(f"Balance as of {QEND[q[:2]]}, {q[3:]} |"), (q, lines[kb][:60])
    kb0 = next(k for k in range(kd, ke, -1) if lines[k].startswith("Balance as of"))
    assert q[:2] == "Q1" or lines[kb0].startswith(f"Balance as of {QEND['Q' + str(int(q[1]) - 1)]}, {q[3:]} |"), (q, "a three-month block")
    rd_ = lines[kd]
    CHECK.setdefault(p, []).append(rd_)
    dq = float(re.match(r"^Cash Dividends at \$([\d.]+) per share", rd_).group(1))
    DIV.append({"published": f["sources"][sid]["published"], "quarterly": dq, "source": sid, "row": rd_,
                "note": (f"${dq:g} a quarter, ${dq * 4:g} a year: the {q} 10-Q's cash dividends per share for the quarter "
                         "(statement of stockholders' equity)")})

# ── the history vintages (FY2021-FY2025 10-Ks): GAAP diluted EPS from 2009, each year from the latest 10-K that reports it (the 2010-2013
# rule); 2003-2008 keep the company's operating figures and 1997-2002 their GAAP figures (the seam); every 10-K of the range reserves
# Item 6 ('ITEM 6. [RESERVED]'), so each vintage takes the statement of operations' three years and carries the rest from the latest
# earlier vintage (the ACN FY21 rule, as for FY2020); the ten fiscal years to the latest one; FY2021, a GAAP loss, is excluded (a gap,
# 'eps_excluded') while it is among them ──
WHY0 = re.compile(r"We are (an energy company|a public utility holding company)[^.]*\.")
WHY1 = "As a holding company, our profitability depends on our subsidiaries’ operating results."
NORM = ("GAAP diluted EPS from continuing operations before extraordinary items and cumulative effects for 1997-2002 (each from the "
        "latest 10-K that reports it; 2002 at GAAP, as the company's ongoing figure also removes the Argentine businesses' own results); "
        "the company's operating earnings per share for 2003-2008 (income from continuing operations excluding only the one-offs each Q4 "
        "release lists, each year from the latest release that prints it on that basis: the ACN rule); GAAP diluted EPS from 2009, each "
        "from the latest 10-K that reports it, as the company's operating earnings from the Q1 2009 release also exclude the NDT fund's and "
        "mark-to-market results, recurring marks, so no figure excluding only one-offs is published (a seam, as published); every 10-K from "
        "FY2020 omits or reserves Item 6, so its three statement years are read and the earlier years carried")
prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY20" and prev["eps_normalized"]["2020"] == 3.76 and prev["eps_normalized"]["2016"] == 1.75
WORDS = {"cloud": r"\bcloud", "ev": r"electric vehicle|\bEVs?\b", "crypto": r"crypto|blockchain|bitcoin|digital currenc",
         "ecom": r"e-commerce|ecommerce|\bonline\b", "stream": r"streaming", "offshore": r"offshor",
         "ai": r"artificial intelligence|\bAI\b|generative|machine learning", "glp1": r"GLP-1|obesity|weight[- ]loss"}
EXCL21 = None


def sentence(p, pat, fy, most=300, flags=0):
    """The first sentence (or table cell) of a filing containing `pat` that names no year after `fy`, the filing's publication year, and
    reads as one sentence of at most `most` characters, asserted present word for word."""
    t = text(p)[0]
    for m in re.finditer(pat, t, flags):
        i = max([t.rfind(". ", 0, m.start()) + 2] + [t.rfind(c, 0, m.start()) + 1 for c in "|•"])
        j = min([x for x in (t.find(". ", m.end()), t.find("|", m.end())) if x >= 0] or [len(t)])
        j = j + 1 if t.startswith(". ", j) else j
        if all(int(y) <= fy for y in re.findall(r"\b(?:19|20)\d\d\b", t[i:j])) and len(t[i:j]) <= most and "Table of Contents" not in t[i:j] \
                and "•" not in t[i:j]:
            return quote(p, t[i:j].strip())
    raise AssertionError((os.path.basename(p), pat, "no sentence without a later year"))


def vintage(sid, fy, fname, prev):
    acc = next(a for s, a, *_ in K if s == sid)
    p = path(acc, fname)
    lines = text(p)[1]
    k6 = max(k for k, l in enumerate(lines) if re.match(r"^ITEM 6\.", l))
    assert lines[k6].strip() == "ITEM 6. [RESERVED]", lines[k6]
    ks = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF OPERATIONS")
    assert re.fullmatch(rf"{fy} \| {fy - 1} \| {fy - 2}", lines[ks + 3].strip()), (fy, lines[ks + 3])
    rv, rr, _ = row(p, "OPERATING REVENUES", start=ks, n=3)
    oi, ro, _ = row(p, r"OPERATING INCOME( \(LOSS\))?", start=ks, n=3)
    pti, rpti, _ = row(p, r"INCOME( \(LOSS\))? BEFORE INCOME TAXES", start=ks, n=3)
    tax, rtax, _ = row(p, r"Income Tax (Expense|\(Expense\) Benefit|Benefit \(Expense\))", start=ks, n=3)
    dil, rdil, kd = row(p, "DILUTED", start=ks, after=r"^WEIGHTED AVERAGE COMMON SHARES", n=3)
    wh = next(lines[k] for k in range(kd, ks, -1) if lines[k].startswith("WEIGHTED AVERAGE COMMON SHARES"))
    assert wh.strip() == "WEIGHTED AVERAGE COMMON SHARES OUTSTANDING:", wh
    eps3, reps3, _ = row(p, "DILUTED", start=kd + 1, after=r"^NET INCOME( \(LOSS\))? PER SHARE:?$", n=3)
    assert not any("DISCONTINUED" in lines[k].upper() for k in range(ks, kd)), (fy, "discontinued operations: decide the basis first")
    rev, rrev, cont, rcont = rv, rr, eps3, reps3
    ke = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF (COMMON )?STOCKHOLDERS. EQUITY")
    dk = [k for k in range(ke, ke + 60) if re.match(r"^Cash Dividends at \$[\d.]+ per share on Common Stock \|", lines[k])]
    assert len(dk) == 3, (fy, "three years of dividends in the statement of equity")
    rdps = lines[dk[-1]]
    kb = next(k for k in range(dk[-1], dk[-1] + 12) if lines[k].startswith("Balance as of"))
    assert lines[kb].startswith(f"Balance as of December 31, {fy} |"), lines[kb][:60]
    CHECK.setdefault(p, []).append(rdps)
    dps = [float(re.match(r"^Cash Dividends at \$([\d.]+) per share", rdps).group(1))]
    kc = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Provided By( \(Used In\))? Operating Activities", start=kc)
    capex, rcapex, _ = row(p, r"Additions to Property, Plant and Equipment", start=kc)
    divp, rdivp, _ = row(p, "Cash Dividends? Paid on Common Stock", start=kc)
    kseg = max(k for k, l in enumerate(lines) if re.fullmatch(r"Note \d+\. Financial Information by Business Segment", l.strip()))
    kh = next(k for k in range(kseg, len(lines)) if "PSE&G" in [c.strip() for c in lines[k].split("|")]
              and re.search(r"Consolidated ?Total\s*$", lines[k].rstrip()))
    hdr = [c.strip() for c in lines[kh].split("|")]
    jg, jt, nseg = hdr.index("PSE&G"), next(i for i, c in enumerate(hdr) if re.fullmatch(r"Consolidated ?Total", c)), len(hdr)
    ka = next(k for k in range(kh, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy}:?", lines[k].strip()))
    kb = next(k for k in range(ka + 1, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy - 1}:?", lines[k].strip()))
    sg, rsg, _ = row(p, r"(Total )?Operating Revenues", start=ka, n=nseg, stop=kb)
    sg0, rsg0, _ = row(p, r"(Total )?Operating Revenues", start=kb, n=nseg)
    sg, sg0 = [None, sg[jg], None, None, sg[jt]], [None, sg0[jg], None, None, sg0[jt]]
    assert sg[4] == rev[0], (fy, "the segment note's total equals the statement's")
    why0 = quote(p, WHY0.search(text(p)[0]).group(0))
    quote(p, WHY1)
    tl = text(p)[0]
    pub_y = int(f['sources'][sid]['published'][:4])
    hits = {k: len(re.findall(w, tl, re.I if k not in ("ev", "ai") else 0)) for k, w in WORDS.items()}
    assert "cyclical" not in tl.lower(), (fy, "a 10-K that says cyclical")
    assert hits["stream"] == hits["glp1"] == 0, (fy, hits, "streaming or GLP-1 words: read them first")
    # CRYPTO: the FY2024-FY2025 10-Ks' one crypto word is 'Post-Quantum Cryptography' (an encryption technology, asserted), no
    # cryptocurrency, blockchain, bitcoin or digital currency
    assert hits["crypto"] == len(re.findall(r"Post-Quantum Cryptography", tl)), (fy, "crypto words: read them first")
    crypto_read = (f"out of scope; the FY{fy} 10-K never uses the words crypto, blockchain, bitcoin or digital currency" if not hits["crypto"]
                   else f"out of scope; the FY{fy} 10-K's one crypto word is 'Post-Quantum Cryptography' (encryption, among the AI words), "
                        "never a cryptocurrency, blockchain or digital currency")
    # ECOMMERCE: the only 'online' (FY2024-FY2025) is generating units 'placed online' (asserted), no e-commerce words
    onl = re.findall(r"(\w+ \w+) online\b", tl)
    assert all(w.endswith(" placed") for w in onl) and not re.search(r"e-?commerce", tl, re.I), (fy, onl)
    ecom_read = (f"out of scope; the FY{fy} 10-K never uses the words e-commerce or online" if not onl else
                 f"out of scope; the FY{fy} 10-K's one 'online' is generating units 'placed online' (supply), never e-commerce: "
                 f"'{quote(p, re.search(r'inability of[^,]*(, or delay in,)? new generating units (to be|being) placed online', tl).group(0))}' "
                 "(a fragment of a long list of supply risks)")
    # OFFSHORE (scoped to IT services delivery): every offshore word is offshore wind or its transmission (PSEG's former Ocean Wind
    # interest, Garden State Offshore Energy, the state's solicitations), power generation
    offs = re.findall(r"offshor\w*( \w+)?", tl.replace("Garden State Offshore Energy", "GSOE")    # the lease venture's name
                      .replace("no offshore, solutions", "no offshore transmission solutions"), re.I)  # FY2022: PJM's offshore wind transmission awards
    assert all(w.strip().lower() in ("wind", "transmission", "network", "renewable") for w in offs), (fy, set(offs))
    if offs:
        oq = sentence(p, r"offshore wind", pub_y)
        off_read = (f"out of scope; every offshore word in the FY{fy} 10-K is offshore wind or its transmission (power generation, not "
                    f"IT services delivery): '{oq}'")
    else:
        off_read = f"out of scope; the FY{fy} 10-K never uses the word offshore"
    # CLOUD (scoped to data-center outsourcing): PSE&G's 'Energy Cloud' metering program, the CISO's 'Certificate of Cloud Security
    # Knowledge' (FY2023) and attacks enhanced through 'cloud-based infrastructure' (FY2024-FY2025), every cloud word one of the three
    cw = re.findall(r"(\S+ )?\bcloud(\S*)", tl, re.I)
    assert all("Energy" in (a or "") or b.lower() in ("-based",) or (a or "").strip() == "of" for a, b in cw), (fy, cw)
    cq = sentence(p, r"Energy Cloud", pub_y, 600)
    cloud_read = (f"out of scope; the FY{fy} 10-K's cloud words are PSE&G's Energy Cloud program (smart meters on its own network)"
                  + (", a security certificate its CISO holds" if "Cloud Security" in tl else "")
                  + (" and cyberattacks enhanced through AI 'and/or cloud-based infrastructure'" if "cloud-based" in tl else "")
                  + f": '{cq}'")
    if hits["ev"]:
        eq = sentence(p, r"[Ee]lectric [Vv]ehicle|\bEVs\b", pub_y, 600)
        ev_read = (f"out of scope; PSEG makes no powertrain, part or motor fuel: the FY{fy} 10-K's electric vehicle words are PSE&G's "
                   f"own charging infrastructure program and EV adoption as electric load a utility serves: '{eq}'")
    else:
        ev_read = f"out of scope; the FY{fy} 10-K never uses the words electric vehicle"
    if hits["ai"]:
        aq = sentence(p, r"Artificial Intelligence \(AI\)", pub_y, 600)
        ai_read = (f"out of scope; PSEG sells electricity and gas, no software seats, IT services, professional information or "
                   f"content: the FY{fy} 10-K's AI words are a cybersecurity risk, a technology it and its vendors adopt"
                   + (" and data centers as electric load" if "data center" in tl else "") + f": '{aq}'")
    else:
        ai_read = f"out of scope; the FY{fy} 10-K never uses the words artificial intelligence, AI, generative or machine learning"
    assert not re.search(r"(oil|gas|coal|proved|hydrocarbon) reserves|coal mine|\brefiner(y|ies) (we|it|power) own|owns? (a |an )?refiner",
                         tl, re.I), (fy, "reserves, a mine or a refinery of PSEG's own: read them first")
    cq2 = sentence(p, r"stranding natural gas assets|transition risks related to climate change", pub_y, 600)
    et_read = (f"out of scope; PSEG holds no oil, gas or coal reserves, mine or refinery of its own (its nuclear stations and gas "
               f"utility buy their fuel); the FY{fy} 10-K's climate words are a regulatory and demand risk to its gas utility and "
               f"generation: '{cq2}'")
    pubd = f["sources"][sid]["published"]
    gaap, gpub = dict(prev["eps_gaap"]), dict(prev["eps_gaap_published"])
    revs, rsrc = dict(prev["revenue_usd_b"]), dict(prev["revenue_sources"])
    shs, ssrc, spub = dict(prev["diluted_shares_m"]), dict(prev["shares_sources"]), dict(prev["shares_published"])
    eps_n, eps_s, eps_p = dict(prev["eps_normalized"]), dict(prev["eps_sources"]), dict(prev["eps_published"])
    exc = dict(prev.get("eps_excluded", {}))
    for i, y in enumerate(range(fy, fy - 3, -1)):
        gaap[str(y)], gpub[str(y)] = cont[i], pubd
        revs[str(y)], rsrc[str(y)] = round(rev[i] / 1000, 3), sid
        shs[str(y)], ssrc[str(y)], spub[str(y)] = round(dil[i], 3), sid, pubd
        if cont[i] < 0:     # a GAAP loss: no EPS for a P/E, a gap with its reason (FY2021)
            eps_n.pop(str(y), None)
            exc[str(y)] = (f"FY{y % 100:02d} excluded: a GAAP net loss of {usd(cont[i])} a share (the FY{fy} 10-K), as the latest year and "
                           "then a gap, its own days out of the P/E window (the loss rule)")
        else:
            eps_n[str(y)], eps_s[str(y)], eps_p[str(y)] = cont[i], sid, pubd
    keep = sorted(y for y in set(eps_n) | set(exc) if int(y) > fy - 10)
    cut = lambda d: {y: d[y] for y in keep if y in d}
    other = rev[0] - sg[1]
    v = {"published": pubd,
         "sources": [sid] + sorted({s_ for s_ in [eps_s[y] for y in keep if y in eps_s] + [rsrc[y] for y in keep] + [ssrc[y] for y in keep]
                                    if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Public Service Enterprise Group Incorporated", "exchange": "NYSE", "symbol": "PEG", "business_line": prev["business_line"],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": cut(eps_n), "eps_gaap": cut(gaap), "eps_gaap_published": cut(gpub),
         "eps_sources": cut(eps_s), "eps_published": cut(eps_p),
         "revenue_usd_b": cut(revs), "revenue_sources": cut(rsrc),
         "diluted_shares_m": cut(shs), "shares_sources": cut(ssrc), "shares_published": cut(spub),
         "shares_note": prev["shares_note"],
         "normalization": NORM,
         "pe_window_start": "1997-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (statement of operations)",
         "check_pretax_margin": mg(pti[0], rv[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${rv[0]:,.0f}M",
         "tax_rate": round(-tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax {'expense' if tax[0] < 0 else 'benefit'} ${abs(tax[0]):,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less additions to property, plant and equipment "
                      f"${-capex[0]:,.0f}M"),
         "cash_return_text": f"cash dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share declared)",
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share declared in {fy} (the FY{fy % 100:02d} 10-K's statement of stockholders' equity)",
         "groups": [["PSE&G (regulated electric and gas)", round(sg[1] / 1000, 3), round((sg[1] / sg0[1] - 1) * 100, 1)],
                    ["PSEG Power & Other and eliminations (net)", round(other / 1000, 3),
                     round((other / (sg0[4] - sg0[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues (the segment note: PSE&G's and the rest of PSEG's total, net of "
                          "intercompany sales)"),
         "margin_signal_name": "EPS growth (reported)",
         "kind": "DURABLE",
         "kind_text": prev["kind_text"],
         "why": (f"'{why0}' '{WHY1}' (the FY{fy} 10-K's own words; no PSEG 10-K of FY2006-FY{fy} uses the word cyclical, "
                 "so DURABLE, the MU rule)"),
         "theme_reads": {"OFFSHORE": off_read, "CLOUD": cloud_read, "ECOMMERCE": ecom_read,
                         "STREAMING": f"out of scope; the FY{fy} 10-K never uses the word streaming",
                         "ENERGY_TRANSITION": et_read, "EV": ev_read,
                         "CRYPTO": crypto_read,
                         "GENAI": ai_read,
                         "GLP1": f"out of scope; PSEG sells no snack, beverage or medical device, and the FY{fy} 10-K never uses the words GLP-1, obesity or weight loss"},
         "eps_basis_note": "2009 on GAAP, 2003-2008 the company's operating figures (a seam)",
         "rows": [x for x in [rrev, rcont, rr, ro, rpti, rtax, rdps, rdil, reps3, rocf, rcapex, rdivp, rsg, rsg0] if x]}
    if cut(exc):
        v["eps_excluded"] = cut(exc)
    return v


V = []
for sid, acc, fy, fname in K:
    v = vintage(sid, fy, fname, prev)
    V.append(v)
    prev = v
for v_ in V:
    for d_ in ("eps_normalized", "eps_gaap", "eps_gaap_published", "eps_sources", "eps_published", "revenue_usd_b", "diluted_shares_m",
               "revenue_sources", "shares_sources", "shares_published"):
        v_[d_] = dict(sorted(v_[d_].items()))
print(V[-1]["eps_normalized"], V[-1].get("eps_excluded"))
for fy, (items, ch_hi, bn_hi, inc) in OFFS.items():
    if not items:
        verdict = "no listed item besides the NDT fund's and MTM results, so neither the AAPL FY2002 test nor its mirror is met"
    else:
        verdict = (f"net charges at most {musd(ch_hi)} (each pre-tax charge at its stated amount, a pre-tax amount bounding its after-tax "
                   f"effect from above, and only after-tax benefits set against them) against ${inc:,.0f}M of net income: under the "
                   "year's income, so the AAPL FY2002 test is not met; " if ch_hi > 0 else "no net charges, so the AAPL FY2002 test is not met; ")
        verdict += (f"benefits at most {musd(bn_hi)} (every benefit at its stated amount, the charges at nil) against "
                    f"${inc - bn_hi:,.0f}M of income without them: under it, so its mirror is not met" if bn_hi > 0 else
                    "no listed benefit, so its mirror is not met")
    V[[v["fy_label"] for v in V].index(f"FY{fy % 100:02d}")]["one_off_test"] = (
        f"FY{fy % 100:02d}: the Q4 release's listed reconciling items other than the NDT fund's and MTM results (recurring), pre-tax "
        "(one income-tax line covers them)" + ("" if not items else " (" + "; ".join(f"{n} {musd(v_)}" for n, v_, _t in items) + ")")
        + f": {verdict}")

# ── EPS guides: every 2022-2026 range is non-GAAP operating EPS on the basis that also excludes the NDT fund's and MTM results
# (recurring), so none gives a field (the 2009 rule); transcribed for the guide line, with the two Item 7.01 8-Ks that state a year's
# range first ──
RG = {"PG139": (2022, [3.35, 3.55], "Narrows 2022 Guidance Range to non-GAAP Operating Earnings of $3.35 – $3.55 Per Share"),
      "PG140": (2022, [3.35, 3.55], "Re-Affirms 2022 Non-GAAP Operating Earnings Guidance of $3.35—$3.55 per Share"),
      "PG141": (2022, [3.35, 3.55], "Re-Affirms 2022 Non-GAAP Operating Earnings Guidance of $3.35—$3.55 per Share"),
      "PG142": (2022, [3.40, 3.50], "Narrows 2022 Non-GAAP Operating Earnings Guidance to $3.40 - $3.50 per Share"),
      "PG143": (2023, [3.40, 3.50], "Narrows Full-Year 2023 non-GAAP Operating Earnings Guidance Range to $3.40 - $3.50 Per Share"),
      "PG144": (2023, [3.40, 3.50], "Re-Affirms Full-Year 2023 Non-GAAP Operating EPS Guidance Range of $3.40 - $3.50"),
      "PG145": (2023, [3.40, 3.50], "Re-Affirms Full-Year 2023 Non-GAAP Operating EPS Guidance Range of $3.40 - $3.50"),
      "PG146": (2023, [3.40, 3.50], "Re-Affirms Full-Year 2023 Non-GAAP Operating EPS Guidance Range of $3.40 - $3.50"),
      "PG147": (2024, [3.60, 3.70], "Reaffirms 2024 Non-GAAP Operating Earnings Guidance of $3.60 - $3.70 Per Share"),
      "PG148": (2024, [3.60, 3.70], "Reaffirms 2024 Non-GAAP Operating Earnings Guidance of $3.60 - $3.70 Per Share"),
      "PG149": (2024, [3.60, 3.70], "enabling us to reaffirm our full-year 2024 non-GAAP Operating Earnings guidance range of $3.60 to $3.70 per share"),
      "PG150": (2024, [3.64, 3.68], "enabling us to narrow our original full-year 2024 non-GAAP Operating Earnings guidance from $3.60 to $3.70 "
                                    "per share to a range of $3.64 to $3.68 per share"),
      "PG151": (2025, [3.94, 4.06], "Initiates 2025 Non-GAAP Operating Earnings Guidance of $3.94 - $4.06 Per Share"),
      "PG152": (2025, [3.94, 4.06], "Maintains 2025 Non-GAAP Operating Earnings Guidance of $3.94 - $4.06 Per Share"),
      "PG153": (2025, [3.94, 4.06], "Maintains 2025 Non-GAAP Operating Earnings Guidance of $3.94 - $4.06 Per Share"),
      "PG154": (2025, [4.00, 4.06], "Our results through the first nine months enable us to narrow our 2025 non-GAAP Operating Earnings "
                                    "guidance to the upper half of the range at $4.00 to $4.06 per share, from $3.94 to $4.06 per share prior."),
      "PG155": (2026, [4.28, 4.40], "Initiates 2026 non-GAAP Operating Earnings Guidance of $4.28-$4.40 per share"),
      "PG156": (2026, [4.28, 4.40], "Maintains 2026 Non-GAAP Operating Earnings Guidance of $4.28 - $4.40 Per Share"),
      "PG157": (2026, [4.28, 4.40], "Maintains 2026 Non-GAAP Operating Earnings Guidance of $4.28 - $4.40 Per Share"),
      "PG158": (2026, [4.28, 4.40], "Maintains 2026 Non-GAAP Operating Earnings Guidance of $4.28—$4.40 Per Share")}
G = []
for sid, acc, qtr, *_ in REL:
    gfy, rng, q_ = RG[sid]
    pp = path(acc, "EX-99__*.rows.txt")
    G.append({"fy": gfy, "published": f["sources"][sid]["published"], "source": sid, "doc": f"{qtr} release", "eps_guide": rng,
              "quote": quote(pp, q_), "basis_recurring": RECURRING[sid]})
for sid, acc, title, pat in G8K:
    pp = path(acc, pat)
    excl8 = quote(pp, re.search(r"Non-GAAP Operating Earnings exclude[^.]*\.", text(pp)[0]).group(0))
    assert re.search(r"NDT|Nuclear Decommissioning Trust", excl8)
    if sid == "PG174":
        G.append({"fy": 2023, "published": f["sources"][sid]["published"], "source": sid, "doc": title, "eps_guide": [3.35, 3.55],
                  "quote": quote(pp, "Initiating 2023 Operating EPS Guidance of $3.35 – $3.55 per share"), "basis_recurring": excl8})
    else:
        q8 = re.search(r"Public Service Enterprise Group \(NYSE: PEG\) has initiated 2024 non-GAAP Operating Earnings guidance in the range "
                       r"of \$3\.60 to \$3\.70 per share\.", text(pp)[0]).group(0)
        G.append({"fy": 2024, "published": f["sources"][sid]["published"], "source": sid, "doc": title, "eps_guide": [3.60, 3.70],
                  "quote": quote(pp, q8), "basis_recurring": excl8})
G.sort(key=lambda g: (g["published"], g["fy"]))

f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIV
assert "gen_peg_1417.py (2014-2017) and gen_peg_1821.py (2018-2021)" in old["_doc"]
f["_doc"] = old["_doc"].replace("gen_peg_1417.py (2014-2017) and gen_peg_1821.py (2018-2021)",
                                "gen_peg_1417.py (2014-2017), gen_peg_1821.py (2018-2021) and gen_peg_2226.py (2022-2026)")
for k in old:
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
for k in ("guides", "events", "company_names", "splits", "distributions", "listings", "rule_t"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "PEG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_peg_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["opm_bp"], p["power_pct"], p["pseg_pct"], p["eps_q"], p["eps_pct"],
          p.get("fy_actual", {}).get("eps_normalized", ""), p["seg_basis"][:40])
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded"), v["groups"], v["dividend_annual"], v.get("one_off_test", ""))
for d in DIV:
    print(d["published"], d["quarterly"])
for g in G:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], g["quote"][:90])
print(f"wrote {out}: {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; checklist {ck} "
      f"({sum(len(s) for s in CHECK.values())} strings)")
