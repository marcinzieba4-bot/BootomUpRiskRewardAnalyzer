#!/usr/bin/env python3
"""Extend retro/facts/INTC.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_intc.py: every raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, never typed, and every quoted sentence is
asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 50863 <dir>
    python3 retro/tools/edgar.py fetch 50863 <dir> --from 2021-10-01 --to 2026-11-27 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 50863 <dir> --from 2023-04-01 --to 2023-05-30 --forms 10-Q        # the Q1 2023 10-Q (dividend)

    python3 -I retro/generators/intc/gen_intc_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/INTC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_intc_2226.json

--facts-in is the 2008-2021 sheet gen_intc.py, gen_intc_1013.py, gen_intc_1417.py and gen_intc_1821.py write (default:
retro/facts/INTC.json, which must then hold 2008-2021 only). The year-ago quarters of the 2022 prints and guides (Q1-Q4 2021) and the years
the new vintages carry from earlier 10-Ks are read from that sheet's own facts (each with its source and row). Source ids IC109-IC136 are
this range's. What the batch reads and decides is in retro/README.md, "INTC 2022-2026".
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
START, CUT = "2022-01-01", "2026-11-27"
CIK = 50863
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("INTC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "INTC.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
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
    assert norm(s) in joined(p), (os.path.basename(p), s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]$")


def cells_of(line):
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None):
    """The first row whose first cell matches `label` (a regex), at or after the first line matching `anchor` (then `after`), whose
    other cells are numbers (n of them, if given); returns (numbers, the row's text), the row going to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k], re.I))
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0], re.I) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


def startrow(p, prefix):
    """A row found by the start of its text (the reconciliation rows whose cells carry footnote markers); returns (cells, text)."""
    ls = lines(p)
    k = next(k for k in range(len(ls)) if ls[k].startswith(prefix))
    CHECK.setdefault(p, []).append(ls[k])
    return cells_of(ls[k])[1:], ls[k]


def inv_total(p, anchor=r"^consolidated (summary balance sheet data|condensed balance sheets|balance sheets)$"):
    """The unlabelled total row under 'Finished goods' in a release's balance sheet (asserted to equal the three lines above it)."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k], re.I))
    k = next(k for k in range(i, len(ls)) if ls[k].startswith("Finished goods |"))
    parts = [[num(c) for c in cells_of(ls[j])[1:]] for j in (k - 2, k - 1, k)]
    assert [cells_of(ls[j])[0] for j in (k - 2, k - 1)] == ["Raw materials", "Work in process"], ls[k - 2:k]
    tot = [num(c) for c in cells_of(ls[k + 1])]
    assert tot == [sum(x) for x in zip(*parts)], (p, tot, parts)
    CHECK.setdefault(p, []).append(ls[k + 1])
    return tot, ls[k + 1]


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


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
money = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
d2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = "Intel {} results (8-K exhibit 99.1)"
SRC = [
    ("Q421", "IC109", "0000050863-22-000006", REL.format("fourth-quarter 2021"), "the Q4 2021 print, FY2021, the Q1 2022 outlook and the "
     "quarterly dividend the board declared"),
    ("F2021", "IC110", "0000050863-22-000007", "Intel FY2021 10-K", "history vintage FY2021 (statements of income: 2019-2021); the 'why'"),
    ("U0222", "IC111", "0001193125-22-045883", "Intel 8-K: 'Intel Highlights 2022 and Long-Term Growth Strategy at Investor Meeting' "
     "(Item 7.01, exhibit 99.1)", "the full-year 2022 outlook (GAAP EPS, gross margin, revenue)"),
    ("Q122", "IC112", "0000050863-22-000019", REL.format("first-quarter 2022"), "the Q1 2022 print, the Q2 2022 and full-year 2022 outlook"),
    ("Q222", "IC113", "0000050863-22-000029", REL.format("second-quarter 2022"), "the Q2 2022 print, the Q3 2022 and full-year 2022 outlook"),
    ("Q322", "IC114", "0000050863-22-000037", REL.format("third-quarter 2022"), "the Q3 2022 print, the Q4 2022 and full-year 2022 outlook"),
    ("Q422", "IC115", "0000050863-23-000005", REL.format("fourth-quarter 2022"), "the Q4 2022 print, FY2022 and the Q1 2023 outlook"),
    ("F2022", "IC116", "0000050863-23-000006", "Intel FY2022 10-K", "history vintage FY2022 (statements of income: 2020-2022); the 'why'"),
    ("Q123", "IC117", "0000050863-23-000027", REL.format("first-quarter 2023"), "the Q1 2023 print and the Q2 2023 outlook"),
    ("D0423", "IC118", "0000050863-23-000028", "Intel Q1 2023 10-Q", "the reduced quarterly dividend declared in Q1 2023 (the statement "
     "of stockholders' equity)"),
    ("Q223", "IC119", "0000050863-23-000068", REL.format("second-quarter 2023"), "the Q2 2023 print and the Q3 2023 outlook"),
    ("Q323", "IC120", "0000050863-23-000100", REL.format("third-quarter 2023"), "the Q3 2023 print and the Q4 2023 outlook"),
    ("Q423", "IC121", "0000050863-24-000008", REL.format("fourth-quarter 2023"), "the Q4 2023 print, FY2023 and the Q1 2024 outlook"),
    ("F2023", "IC122", "0000050863-24-000010", "Intel FY2023 10-K", "history vintage FY2023 (statements of income: 2021-2023); the 'why'"),
    ("Q124", "IC123", "0000050863-24-000074", REL.format("first-quarter 2024"), "the Q1 2024 print and the Q2 2024 outlook"),
    ("W0524", "IC124", "0000050863-24-000086", "Intel 8-K: export license revocation (Item 7.01)", "the Q2 2024 revenue expectation, in "
     "words"),
    ("Q224", "IC125", "0000050863-24-000122", REL.format("second-quarter 2024"), "the Q2 2024 print, the Q3 2024 outlook and the dividend "
     "suspension"),
    ("Q324", "IC126", "0000050863-24-000147", REL.format("third-quarter 2024"), "the Q3 2024 print and the Q4 2024 outlook"),
    ("Q424", "IC127", "0000050863-25-000004", REL.format("fourth-quarter 2024"), "the Q4 2024 print, FY2024 and the Q1 2025 outlook"),
    ("F2024", "IC128", "0000050863-25-000009", "Intel FY2024 10-K", "history vintage FY2024 (statements of operations: 2022-2024); the "
     "'why'"),
    ("Q125", "IC129", "0000050863-25-000070", REL.format("first-quarter 2025"), "the Q1 2025 print and the Q2 2025 outlook"),
    ("Q225", "IC130", "0000050863-25-000107", REL.format("second-quarter 2025"), "the Q2 2025 print and the Q3 2025 outlook"),
    ("Q325", "IC131", "0000050863-25-000169", REL.format("third-quarter 2025"), "the Q3 2025 print and the Q4 2025 outlook"),
    ("Q425", "IC132", "0000050863-26-000009", REL.format("fourth-quarter 2025"), "the Q4 2025 print, FY2025 and the Q1 2026 outlook"),
    ("F2025", "IC133", "0000050863-26-000011", "Intel FY2025 10-K", "history vintage FY2025 (statements of operations: 2023-2025); the "
     "'why'"),
    ("Q126", "IC134", "0000050863-26-000077", REL.format("first-quarter 2026"), "the Q1 2026 print and the Q2 2026 outlook"),
    ("Q226", "IC135", "0000050863-26-000155", REL.format("second-quarter 2026"), "the Q2 2026 print and the Q3 2026 outlook"),
    ("Q326", "IC136", "0000050863-26-000188", REL.format("third-quarter 2026"), "the Q3 2026 print and the Q4 2026 outlook"),
]
DOC = {}     # key -> (sid, path of the document read, acc)
for key, sid, acc, title, sup in SRC:
    src(sid, acc, title, sup)
    pat = ("10-K__*.rows.txt" if key.startswith("F") else "10-Q__*.rows.txt" if key.startswith("D") else
           "8-K__*.rows.txt" if key.startswith("W") else "EX-99.1_*.rows.txt")
    DOC[key] = (sid, path(acc, pat), acc)
pubs = [SOURCES[s[1]]["published"] for s in SRC]
assert pubs == sorted(pubs), "source ids follow publication"
P = lambda key: DOC[key][1]
OLDP = {p["quarter"]: p for p in old["prints"]}

# ── prints: each release's quarter against the year-ago quarter in the same release (located by the header's dates) ────────────────
PR = []
AN = (r"^consolidated (condensed )?statements of (income|operations) and other information$")
BS = r"^consolidated (condensed )?balance sheets$"
EPSLAB = r"Earnings( \(loss\))? per share( attributable to Intel)? ?[—-] ?diluted\d?"
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MABB = {m[:3]: i + 1 for i, m in enumerate(MON)}
DATE = re.compile(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? (\d{1,2}), ?(\d{4})")


def header_dates(p, anchor):
    """The dates of the first header row after `anchor` (a line with two or more dates), as ISO strings in column order."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k], re.I))
    for k in range(i, i + 8):
        ds = DATE.findall(ls[k])
        if len(ds) >= 2:
            CHECK.setdefault(p, []).append(ls[k])
            return [dt.date(int(y), MABB[m], int(d)).isoformat() for m, d, y in ds]
    raise AssertionError((p, anchor))


def accepted_et(acc):
    return dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)


def print_(key, quarter, fy, q, period_end, prior_end, inv_prior, prev_q, note=None):
    """A release's quarter: the column dated the quarter's end, against the column dated the year-ago quarter's end."""
    sid, p, acc = DOC[key]
    day, when = pub(acc)
    hd = header_dates(p, AN)
    n = len(hd)
    c0, ya = hd.index(period_end), hd.index(prior_end)
    assert (c0, ya) == (0, 1), (quarter, hd)
    rev, a = row(p, r"Net revenue", AN, n=n)
    gm, b = row(p, r"Gross (margin|profit)", AN, n=n)
    rd, c = row(p, r"Research and development", AN, n=n)
    sga, d = row(p, r"Marketing, general,? and administrative", AN, n=n)
    oi, e = row(p, r"Operating income( \(loss\))?", AN, n=n)
    eps, g = row(p, EPSLAB, AN, n=n)
    sh, h = row(p, r"Diluted", AN, n=n)
    inv, i = inv_total(p, BS)
    std, j = row(p, r"Short-term debt", BS)
    ltd, k = row(p, r"Debt", BS)
    ce, l_ = row(p, r"Cash and cash equivalents", BS)
    sti, m_ = row(p, r"Short-term investments", BS)
    hb = header_dates(p, BS)
    assert hb[0] == period_end, (quarter, hb)
    assert dt.date.fromisoformat(period_end).weekday() == 5, quarter
    raw = dict(sales_m=rev[c0], sales_prior_m=rev[ya], gross_profit_m=gm[c0], gross_profit_prior_m=gm[ya], rd_m=rd[c0], rd_prior_m=rd[ya],
               sga_m=sga[c0], sga_prior_m=sga[ya], op_income_m=oi[c0], op_income_prior_m=oi[ya], inventory_m=inv[0],
               inventory_prior_m=inv_prior[0], sales_prev_q_m=prev_q[0])
    rows = dict(sales=a, gp=b, rd=c, sga=d, op=e, eps=g, shares=h, inv=i, std=j, ltd=k, cash=l_, sti=m_)
    t = accepted_et(acc)
    release = f"{t:%b} {t.day}"
    nq, ny = (1, fy + 1) if q == 4 else (q + 1, fy)
    next_print = f"Q{nq} {ny} print ({MON[[3, 6, 9, 0][nq - 1]]})"
    pc = lambda a_, b_: (b_ / a_ - 1) * 100
    gmp, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox_, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw, "rows": rows,
          "inventory_prior_row": {"source": inv_prior[1], "row": inv_prior[2]},
          "sales_prev_q_row": {"source": prev_q[1], "row": prev_q[2]},
          "extra_sources": sorted({inv_prior[1], prev_q[1]} - {sid}, key=lambda s: int(s[2:])),
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1(pc(raw["sales_prior_m"], raw["sales_m"])),
          "seq_pct": r1(pc(raw["sales_prev_q_m"], raw["sales_m"])),
          "gross_margin": r2(gmp), "gross_margin_bp": r1((gmp - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pc(ox0, ox_)), "opex_gap_pp": r1(pc(ox0, ox_) - pc(raw["sales_prior_m"], raw["sales_m"])),
          "inventory_b": round(raw["inventory_m"] / 1000, 4), "inventory_pct": r1(pc(raw["inventory_prior_m"], raw["inventory_m"])),
          "inventory_gap_pp": r1(pc(raw["inventory_prior_m"], raw["inventory_m"]) - pc(raw["sales_prior_m"], raw["sales_m"])),
          "eps_q": eps[c0], "eps_q_prior": eps[ya], "diluted_shares_m": sh[c0], "cash_b": round((ce[0] + sti[0]) / 1000, 3),
          "ltd_b": round(ltd[0] / 1000, 3), "debt_note": f"short-term and long-term debt ${(std[0] + ltd[0]) / 1000:.3f}B",
          "sales_note": f"net revenue {money(raw['sales_m'])} vs {money(raw['sales_prior_m'])} a year earlier, "
                        f"{money(raw['sales_prev_q_m'])} the quarter before",
          "inventory_note": (f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year earlier "
                             "(the release's prior year-end column)" if inv_prior[1] == sid else
                             f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year "
                             "earlier (the year-ago quarter's release)"),
          "eps_note": (f"GAAP diluted EPS attributable to Intel ${eps[c0]:.2f} vs ${eps[ya]:.2f}" if "Intel" in g else
                       f"GAAP diluted EPS ${eps[c0]:.2f} vs ${eps[ya]:.2f}"),
          "shares_note": f"diluted shares {sh[c0]:,.0f}M",
          "next_print": next_print, "cash_return_text": None}
    if note:
        pr["note"] = note
    PR.append(pr)
    return pr


def inv_of(pr):
    return (pr["raw"]["inventory_m"], pr["source"], pr["rows"]["inv"])


def rev_of(pr):
    return (pr["raw"]["sales_m"], pr["source"], pr["rows"]["sales"])


def ye_inv(key):
    """A Q4 release's prior year-end inventories (its balance sheet's last column)."""
    sid, p, _ = DOC[key]
    v, line = inv_total(p, BS)
    return (v[-1], sid, line)


def RESTR(key):
    """The release's restructuring line, read from its own row (a separate operating-expense line, outside R&D plus MG&A)."""
    v, line = row(P(key), r"Restructuring and other charges", AN)
    return f"charges and benefits stay in, as published: '{line}' (a separate operating-expense line, outside R&D plus MG&A)"


NONGAAP = ("the release's non-GAAP figures exclude acquisition-related adjustments and share-based compensation, which recur, with "
           "restructuring and other charges, gains and losses on equity investments and divestitures, so the figures are GAAP (the AVGO "
           "and PFE rule)")
NAND21 = ("the NAND memory business in the GAAP figures as published (its first closing on 2021-12-29; the release's non-GAAP figures "
          "exclude it)")
NAND22 = "the NAND memory business deconsolidated in Q1 2022 (the first closing of 2021-12-29), the year-ago quarter with it, as published"
MOB = "Mobileye's IPO (2022-10-26) as published: EPS attributable to Intel, the non-controlling interests outside it"
ALT = ("Altera deconsolidated on 2025-09-12 (51% sold to Silver Lake, the 49% retained on the equity method), the year-ago quarter with "
       "it, as published")
WK53 = "fiscal 2022 is a 53-week year, the extra week in Q1 2022 (14 weeks against 13), as published"
Q421 = print_("Q421", "Q4 2021", 2021, 4, "2021-12-25", "2020-12-26", ye_inv("Q421"), rev_of(OLDP["Q3 2021"]),
              note=f"{NAND21}; " + RESTR("Q421") + f"; {NONGAAP}")
Q122 = print_("Q122", "Q1 2022", 2022, 1, "2022-04-02", "2021-03-27", inv_of(OLDP["Q1 2021"]), rev_of(Q421),
              note=f"{WK53}; {NAND22}; " + RESTR("Q122") + f" (the annulled EC fine's benefit among them); {NONGAAP}")
Q222 = print_("Q222", "Q2 2022", 2022, 2, "2022-07-02", "2021-06-26", inv_of(OLDP["Q2 2021"]), rev_of(Q122), note=f"{NAND22}; {NONGAAP}")
Q322 = print_("Q322", "Q3 2022", 2022, 3, "2022-10-01", "2021-09-25", inv_of(OLDP["Q3 2021"]), rev_of(Q222), note=f"{NAND22}; {NONGAAP}")
Q422 = print_("Q422", "Q4 2022", 2022, 4, "2022-12-31", "2021-12-25", ye_inv("Q422"), rev_of(Q322), note=f"{NAND22}; {MOB}; {NONGAAP}")
Q123 = print_("Q123", "Q1 2023", 2023, 1, "2023-04-01", "2022-04-02", inv_of(Q122), rev_of(Q422), note=f"{MOB}; {NONGAAP}")
Q223 = print_("Q223", "Q2 2023", 2023, 2, "2023-07-01", "2022-07-02", inv_of(Q222), rev_of(Q123), note=f"{MOB}; {NONGAAP}")
Q323 = print_("Q323", "Q3 2023", 2023, 3, "2023-09-30", "2022-10-01", inv_of(Q322), rev_of(Q223), note=f"{MOB}; {NONGAAP}")
Q423 = print_("Q423", "Q4 2023", 2023, 4, "2023-12-30", "2022-12-31", ye_inv("Q423"), rev_of(Q323),
              note=f"{MOB}; " + RESTR("Q423") + f"; {NONGAAP}")
Q124 = print_("Q124", "Q1 2024", 2024, 1, "2024-03-30", "2023-04-01", inv_of(Q123), rev_of(Q423), note=f"{MOB}; {NONGAAP}")
Q224 = print_("Q224", "Q2 2024", 2024, 2, "2024-06-29", "2023-07-01", inv_of(Q223), rev_of(Q124), note=f"{MOB}; {NONGAAP}")
Q324 = print_("Q324", "Q3 2024", 2024, 3, "2024-09-28", "2023-09-30", inv_of(Q323), rev_of(Q224),
              note=f"{MOB}; " + RESTR("Q324") + f"; {NONGAAP}")
Q424 = print_("Q424", "Q4 2024", 2024, 4, "2024-12-28", "2023-12-30", ye_inv("Q424"), rev_of(Q324), note=f"{MOB}; {NONGAAP}")
Q125 = print_("Q125", "Q1 2025", 2025, 1, "2025-03-29", "2024-03-30", inv_of(Q124), rev_of(Q424), note=f"{MOB}; {NONGAAP}")
Q225 = print_("Q225", "Q2 2025", 2025, 2, "2025-06-28", "2024-06-29", inv_of(Q224), rev_of(Q125),
              note=f"{MOB}; " + RESTR("Q225") + f"; {NONGAAP}")
Q325 = print_("Q325", "Q3 2025", 2025, 3, "2025-09-27", "2024-09-28", inv_of(Q324), rev_of(Q225), note=f"{ALT}; {MOB}; {NONGAAP}")
Q425 = print_("Q425", "Q4 2025", 2025, 4, "2025-12-27", "2024-12-28", ye_inv("Q425"), rev_of(Q325), note=f"{ALT}; {MOB}; {NONGAAP}")
Q126 = print_("Q126", "Q1 2026", 2026, 1, "2026-03-28", "2025-03-29", inv_of(Q125), rev_of(Q425), note=f"{ALT}; {MOB}; {NONGAAP}")
Q226 = print_("Q226", "Q2 2026", 2026, 2, "2026-06-27", "2025-06-28", inv_of(Q225), rev_of(Q126), note=f"{ALT}; {MOB}; {NONGAAP}")
Q326 = print_("Q326", "Q3 2026", 2026, 3, "2026-09-26", "2025-09-27", inv_of(Q325), rev_of(Q226), note=f"{ALT}; {MOB}; {NONGAAP}")
# each year-ago column equals the year-ago quarter's own release (revenue asserted; the other lines listed where a later release
# prints them differently, used as the later release prints them)
BYQ = {p["quarter"]: p for p in list(old["prints"]) + PR}
RECAST = {}
for p_ in PR:
    y0 = BYQ.get(f"Q{p_['q']} {p_['fy'] - 1}")
    assert p_["period_end"] > y0["period_end"]
    for k in ("sales", "gross_profit", "rd", "sga", "op_income"):
        if p_["raw"][f"{k}_prior_m"] != y0["raw"][f"{k}_m"]:
            RECAST[(p_["quarter"], k)] = (y0["raw"][f"{k}_m"], p_["raw"][f"{k}_prior_m"])
# every year-ago column of the range equals the year-ago quarter's own release (asserted): no recast in 2022-2026
assert RECAST == {}, RECAST

# ── the Q4 prints' full years (the release's twelve-month columns) extend the history until the 10-K; a loss year is reported but out of
# the EPS history (the MU loss rule) ──────────────────────────────────────────────────────────────────────────────────────────────────
NI_AN = r"^GAAP net income( \(loss\))?( attributable to Intel)?\d? \|"
ONE_OFF = [r"Restructuring and other charges", r"Patent settlement", r"Optane inventory impairment", r"\(Gains\) losses from divestiture",
           r"Interest received related to an annulled EC fine", r"Deferred tax assets valuation allowances",
           r"\(Gains\) losses on mark-to-market of Escrowed Shares"]
RECURRING = ["Acquisition-related adjustments", "Share-based compensation", "(Gains) losses on equity investments, net",
             "Ongoing mark-to-market on marketable equity securities",
             "NAND memory business", "Tax Reform", "Adjustments attributable to non-controlling interest", "Income tax effects"]
TESTS = {}


def one_off_test(key, fy):
    """The AAPL FY2002 test and its mirror on the lines the Q4 release's net-income reconciliation lists as one-offs (the AMD rule: each
    line's twelve-month figure, summed), against GAAP net income (attributable to Intel); the lines it lists as recurring are left
    out (amortization, share-based compensation, the equity investments' marks and sales, the NAND business's results, the 2022 tax
    law change, the tax effects)."""
    sid, p, _ = DOC[key]
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(NI_AN, ls[k]))
    ni = [num(c) for c in cells_of(ls[i])[1:]]
    CHECK.setdefault(p, []).append(ls[i])
    items, rows_ = [], [ls[i]]
    k = i + 1
    while not ls[k].startswith("Non-GAAP net income"):
        lab = cells_of(ls[k])[0]
        if any(re.fullmatch(x, lab) for x in ONE_OFF):
            v = num(cells_of(ls[k])[3])
            if v:
                items.append((lab, v))
            rows_.append(ls[k])
            CHECK[p].append(ls[k])
        else:
            assert lab in RECURRING, (key, lab)
        k += 1
    net = sum(v for _, v in items)
    n = ni[2]
    if n <= 0:
        verdict = "a loss"
    elif net > 0 and net > n:
        verdict = "distorted (AAPL FY2002 test)"
    elif net < 0 and -net > n + net:
        verdict = "distorted (the mirror test)"
    else:
        verdict = "kept"
    txt = (f"FY{fy}: the Q4 {fy} release's one-off lines " + (", ".join(f"{l} {money(v)}" for l, v in items) or "none") +
           f" (net {money(net)}) against net income {money(n)}: {verdict}")
    TESTS[fy] = (verdict, txt, rows_)
    return verdict, txt


for pr_, key, fy in ((Q421, "Q421", 2021), (Q422, "Q422", 2022), (Q423, "Q423", 2023), (Q424, "Q424", 2024), (Q425, "Q425", 2025)):
    sid, p, _ = DOC[key]
    hd = header_dates(p, AN)
    assert len(hd) == 4 and hd[2] == pr_["period_end"] and hd[3] < hd[2], (key, hd)
    rev, _a = row(p, r"Net revenue", AN, n=4)
    gm, _b = row(p, r"Gross (margin|profit)", AN, n=4)
    oi, _c = row(p, r"Operating income( \(loss\))?", AN, n=4)
    pti, _d = row(p, r"Income( \(loss\))? before taxes", AN, n=4)
    tax, _e = row(p, r"Provision for( \(benefit from\))? taxes", AN, n=4)
    eps, _f = row(p, EPSLAB, AN, n=4)
    sh, _g = row(p, r"Diluted", AN, n=4)
    verdict, test = one_off_test(key, fy)
    a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps[2] if verdict == "kept" else None,
         "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
         "normalization_note": (f"FY{fy % 100:02d} from the Q4 {fy} release (GAAP; {test})" if verdict == "kept" else
                                f"FY{fy % 100:02d} reported by the Q4 {fy} release, out of the EPS history ({test})"),
         "op_margin": r2(oi[2] / rev[2] * 100),
         "op_margin_note": f"FY{fy % 100:02d} operating income {money(oi[2])} / net revenue {money(rev[2])} (Q4 {fy} release)",
         "pretax_margin": r2(pti[2] / rev[2] * 100),
         "pretax_margin_note": f"FY{fy % 100:02d} income before taxes {money(pti[2])} / net revenue {money(rev[2])} (Q4 {fy} release)",
         "gross_margin": r2(gm[2] / rev[2] * 100), "sales_growth": r1(pct(rev[3], rev[2])),
         "tax_rate": round(tax[2] / pti[2], 4),
         "tax_note": f"FY{fy % 100:02d} provision for taxes {money(tax[2])} / income before taxes {money(pti[2])}",
         "rows": [_a, _b, _c, _d, _e, _f, _g]}
    if verdict != "kept":
        assert verdict == "a loss", (fy, verdict)
        a["excluded_note"] = (f"a loss per share ({d2(eps[2])} diluted, the Q4 {fy} release), excluded as the latest year and then a gap "
                              "(the MU loss rule)")
    pr_["fy_actual"] = a
assert [TESTS[y][0] for y in sorted(TESTS)] == ["kept", "kept", "kept", "a loss", "a loss"], TESTS

# ── history vintages: the FY2021-FY2025 10-Ks, ten fiscal years each, every year from the latest filing that reports it; Item 6 is
# reserved, so each 10-K gives three years (its statements of income or operations) and the earlier years are carried ─────────────
STMT = r"^consolidated statements of (income|operations)$"
CFS = r"^consolidated statements of cash flows$"
BUSQ = {"F2021": "Our product offerings provide end-to-end solutions, scaling from edge computing to 5G networks, the cloud, and the emerging "
                 "fields of AI and autonomous driving, to serve an increasingly smart and connected world.",
        "F2022": "Our product offerings provide end-to-end solutions, scaling from edge computing to 5G networks, the cloud, and the emerging "
                 "fields of AI and autonomous driving, to serve an increasingly smart and connected world.",
        "F2023": "Our product offerings provide end-to-end solutions, scaling from data center to network, PCs, edge computing, and the "
                 "emerging fields of AI and autonomous driving, to serve an increasingly smart and connected world.",
        "F2024": "Our product offerings provide end-to-end solutions, scaling from data center to network, PCs, edge computing, and the "
                 "emerging fields of AI and autonomous driving, to serve an increasingly smart and connected world.",
        "F2025": "We are a global leader in the design and manufacturing of CPUs and other semiconductor products."}
DEMQ = "Our products are used in different market segments, and demand for our products varies within or among them."
COMPQ = {"F2021": "We face intense competition across our product portfolio from companies offering platform products, such as AMD and "
                  "Qualcomm; accelerator products such as GPUs, including those offered by NVIDIA; other accelerator products such as ASICs, "
                  "application-specific standard products, and FPGAs; memory and storage products; connectivity and networking products; and "
                  "other semiconductor products.",
         "F2022": "We face intense competition across our product portfolio from companies offering platform products, such as AMD and "
                  "Qualcomm; accelerator products such as GPUs, including those offered by NVIDIA; other accelerator products such as ASICs, "
                  "application-specific standard products, and FPGAs; memory and storage products; connectivity and networking products; and "
                  "other semiconductor products.",
         "F2023": "Our competitors include companies offering platform products, such as AMD and Qualcomm; accelerator products such as GPUs, "
                  "including those offered by NVIDIA; other accelerator products such as ASICs, application-specific standard products, and "
                  "FPGAs; memory and storage products; connectivity and networking products; and other semiconductor products.",
         "F2024": "Our competitors include companies offering platform products, such as AMD and Qualcomm; accelerator products such as GPUs, "
                  "including those offered by NVIDIA; other accelerator products such as ASICs, application-specific standard products, and "
                  "FPGAs; memory and storage products; connectivity and networking products; and other semiconductor products.",
         "F2025": "Our competitors include companies offering platform products, such as AMD and Qualcomm; accelerator products such as GPUs, "
                  "including those offered by NVIDIA and AMD; other accelerator products such as ASICs, application-specific standard "
                  "products and FPGAs; memory and storage products; connectivity and networking products; and other semiconductor "
                  "products."}
# the word 'cyclical': each 10-K's sentences, asserted (a new use fails here); the FY2021 10-K's PC industry and the FY2022-FY2025 10-Ks'
# "The semiconductor industry is a cyclical business and our revenue ... fluctuate in accordance with this cycle" read as CYCLICAL (the
# TMO FY2019 rule; the FY2020 10-K's reading continued; label only)
PCQ = {"F2021": "however, the PC industry has been highly cyclical in the past, and these growth expectations may not materialize or we may "
                "fail to capitalize on them.",
       "F2022": "however, the PC industry has been highly cyclical in the past, and these growth expectations may not materialize, or we may "
                "fail to capitalize on them.",
       "F2023": "however, the PC industry has been highly cyclical in the past, and these growth expectations may not materialize, or we may "
                "fail to capitalize on them.",
       "F2024": "however, the PC industry has been highly cyclical in the past, and these growth expectations may not materialize, or we may "
                "fail to capitalize on them.",
       "F2025": "however, the PC industry has been highly cyclical in the past, and these growth expectations may not materialize, or we may "
                "fail to capitalize on them."}
SEMIQ = {"F2022": "The semiconductor industry is a cyclical business and our revenue, cash flows, and outlook often fluctuate in accordance "
                  "with this cycle, as well as prevailing macroeconomic conditions, our business strategy, and other risks described in these "
                  "risk factors.",
         "F2023": "The semiconductor industry is a cyclical business and our revenue, cash flows, and outlook often fluctuate in accordance "
                  "with this cycle, as well as prevailing macroeconomic conditions, our business strategy, and other risks described in these "
                  "risk factors.",
         "F2024": "The semiconductor industry is a cyclical business and our revenue, cash flows, and outlook often fluctuate in accordance "
                  "with this cycle, as well as prevailing macroeconomic conditions, our business strategy, and other risks described in these "
                  "risk factors.",
         "F2025": "The semiconductor industry is a cyclical business and our revenue, cash flows and outlook often fluctuate in accordance "
                  "with this cycle, as well as prevailing macroeconomic and geopolitical conditions, our business strategy, and other risks "
                  "described in these risk factors."}
INVQ = "inventory valuation is impacted by cyclical changes in market conditions and the associated pricing environment."
CYC_N = {"F2021": 2, "F2022": 3, "F2023": 3, "F2024": 3, "F2025": 4}
F25_MKT = "market and economic factors, including cyclical changes in market conditions, the introduction of new or alternative products"
CLOUDQ = {   # (the shift of workloads to the cloud, the cloud service providers among Intel's own customers)
    "F2021": ("The shift of data center workloads to the cloud has also adversely affected, and may continue to affect, sales to enterprise "
              "and government market segment customers when end users have elected to migrate workloads.",
              "Market segments include cloud service providers, enterprise and government, and communications service providers."),
    "F2022": ("The shift of data center workloads to the cloud has also adversely affected, and may continue to affect, sales to enterprise "
              "and government market segment customers when end users have elected to migrate workloads.",
              "Industry trends, such as the increasing shift of data center workloads to the public cloud, have increased the significance "
              "and purchasing power of certain customers, particularly cloud service providers, in some of our data center-focused "
              "businesses."),
    "F2023": ("The shift of data center workloads to the cloud has also adversely affected, and may continue to affect, sales to enterprise "
              "customers when end users have elected to migrate workloads from their own internal data center infrastructures to cloud "
              "service providers.",
              "Industry trends, such as the increasing shift of data center workloads to the public cloud, have increased the significance "
              "and purchasing power of certain customers, particularly hyperscalers, in some of our data center-focused businesses."),
    "F2024": ("The shift of data center workloads to the cloud has also adversely affected, and may continue to affect, sales to enterprise "
              "customers when end users have elected to migrate workloads from their own internal data center infrastructures to cloud "
              "service providers.",
              "Industry trends, such as the increasing shift of data center workloads to the public cloud, have increased the significance "
              "and purchasing power of certain customers, particularly hyperscalers, in some of our data center-focused businesses."),
    "F2025": ("Industry trends, such as the increase in AI workloads and shift of data center workloads to the public cloud, have increased "
              "the significance and purchasing power of certain customers, particularly hyperscalers, in some of our data center-focused "
              "businesses.",
              "Our direct customers include global CSP/hyperscalers and OEMs.")}
CLIMQ = {"F2021": "Regulations in response to climate change could result in increased manufacturing costs associated with air pollution "
                  "requirements.",
         "F2022": "Regulations in response to climate change could result in increased manufacturing costs associated with air pollution "
                  "requirements.",
         "F2023": "Regulations in response to climate change could result in increased manufacturing costs associated with air pollution "
                  "requirements.",
         "F2024": "Regulations in response to climate change could result in increased manufacturing costs associated with air pollution "
                  "requirements.",
         "F2025": "Beyond our operations, we focus on addressing climate impacts upstream and downstream in the value chain by improving the "
                  "energy efficiency of our products and leveraging Intel technologies to help other sectors reduce their climate and energy "
                  "footprints."}
MOBQ = {"F2021": "Mobileye is a global leader in driving assistance and self-driving solutions.",
        "F2022": "Mobileye is a global leader in driving assistance and self-driving solutions.",
        "F2023": "Mobileye is a leader in the development and deployment of ADAS and autonomous driving technologies and solutions.",
        "F2024": "Mobileye is a global leader in driving assistance and self-driving solutions, with a product portfolio designed to "
                 "encompass the entire stack required for assisted and autonomous driving",
        "F2025": "Mobileye, a publicly-traded company and a global leader in driving assistance and self-driving solutions"}
EVQ = {"F2021": "We unveiled the Mobileye Robotaxi, a production-grade self-driving electric vehicle, with mobility rider services and MaaS "
                "platform, as well as mobility intelligence, tele-operations and data services by Moovit."}
CRYQ = {"F2022": "To address new market opportunities and emerging workloads, we also develop solutions such as custom accelerators with "
                 "blockchain acceleration."}
STRQ = {"F2022": "the 13th Gen Intel® Core™ processor family with six new unlocked desktop processors for leading gaming, streaming, and "
                 "recording experiences.",
        "F2023": "We released our 14th Gen Intel Core desktop processor family, delivering improved single-threaded and multi-threaded "
                 "performance when gaming, streaming, and recording."}
GENQ = {"F2023": "Generative AI refers to deep-learning models that can generate high-quality text, images, and other content based on the "
                 "data they were trained on",
        "F2024": "Our OpenVINO™ toolkit is an open source toolkit that accelerates deep learning inference on our processors across various "
                 "use cases, such as generative AI, computer vision, audio, and language with industry standard models.",
        "F2025": "Organizations sought scalable, secure and energy-efficient solutions to manage rising complexity and performance needs, "
                 "prioritizing GPU systems offered by certain of our competitors to handle compute-heavy generative AI workloads, often at "
                 "the expense of CPU investment."}
EXCH = {k: "market on which Intel's common stock (symbol INTC) is traded is the Nasdaq Global Select Market." for k in
        ("F2021", "F2022", "F2023", "F2024")}
EXCH["F2025"] = "market on which our common stock (symbol INTC) is traded is the Nasdaq Global Select Market."
CAL = "We have a 52- or 53-week fiscal year that ends on the last Saturday in December."
DIVQ = {"F2023": ("In January 2024, our Board of Directors declared a quarterly dividend of $0.125 per share on the company's common stock, "
                  "which will be payable on March 1, 2024 to stockholders of record as of February 7, 2024.", 0.125)}
BUYQ = {"F2021": "During 2021, we repurchased $2.4 billion of common stock under our authorized common stock repurchase program, compared "
                 "to $14.2 billion in 2020.",
        "F2022": "No shares were repurchased during the year ending December 31, 2022.",
        "F2023": "Our last share repurchase under this authorization occurred in Q1 2021, and no shares were repurchased during the fiscal "
                 "year ending December 30, 2023.",
        "F2024": "Our most recent stock repurchase was in the first quarter of 2021 and we suspended the declaration of quarterly dividends "
                 "starting with the fourth quarter of 2024.",
        "F2025": "Our last share repurchase under this authorization occurred in Q1 2021, and no shares were repurchased during the fiscal "
                 "year ending December 27, 2025."}
BLINE = {"F2021": "computing platforms: microprocessors and chipsets (Client Computing Group, Data Center Group), Internet of Things (IOTG "
                  "and Mobileye), the Non-Volatile Memory Solutions Group (NAND, first closing of its sale on 2021-12-29) and the "
                  "Programmable Solutions Group (FPGAs)",
         "F2022": "CPUs and related products (Client Computing, Data Center and AI, Network and Edge), Accelerated Computing Systems and "
                  "Graphics, Mobileye (majority-owned, listed 2022-10-26) and Intel Foundry Services",
         "F2023": "CPUs and related products (Client Computing, Data Center and AI, Network and Edge), Mobileye (majority-owned) and Intel "
                  "Foundry Services",
         "F2024": "Intel Products (Client Computing Group, Data Center and AI, Network and Edge), Intel Foundry, and all other (Altera, "
                  "Mobileye)",
         "F2025": "Intel Products (Client Computing Group, Data Center and AI), Intel Foundry, and all other (Mobileye; Altera deconsolidated "
                  "on 2025-09-12)"}
NV = []


def segments(p, key, rev_total):
    """The segment note's net revenue by operating segment for the latest year, with growth on the year before: the FY2021-FY2023 10-Ks'
    table (a label line with no figures opens a group whose unlabelled line is its subtotal), the FY2024-FY2025 10-Ks' wide table (one
    block per year, its 'Revenue' row; intersegment eliminations a negative group). Subtotals and totals asserted."""
    ls = lines(p)
    if key in ("F2024", "F2025"):
        heads = [k for k in range(len(ls)) if ls[k].startswith("CCG | DCAI |")]
        blocks = []
        for k in heads[:2]:
            labs = cells_of(ls[k])
            r_ = next(j for j in range(k, k + 3) if ls[j].startswith("Revenue |"))
            vals = [num(x) for x in cells_of(ls[r_])[1:]]
            CHECK.setdefault(p, []).extend([ls[k], ls[r_]])
            blocks.append(dict(zip(labs, vals)))
        cur, prv = blocks
        assert cur["Total Consolidated"] == rev_total[0] and prv["Total Consolidated"] == rev_total[1], key
        keep = [x for x in cur if x not in ("Total Intel Products", "Corporate Unallocated", "Total Consolidated")]
        assert abs(sum(cur[x] for x in keep) - cur["Total Consolidated"]) < 0.5, key
        out = [[x, round(cur[x] / 1000, 4), r1((cur[x] / prv[x] - 1) * 100) if prv.get(x) and cur[x] > 0 and prv[x] > 0 else None]
               for x in keep]
        return sorted(out, key=lambda g: -g[1])
    if key == "F2022":
        start, end = "Operating segment revenue:", "Total operating segment revenue | "
    else:
        start, end = "Net revenue:", "Total net revenue | "
    want = end + " | ".join(f"{x:,.0f}" for x in rev_total) if key != "F2022" else None
    if key == "F2022":
        kt = next(k for k in range(len(ls)) if ls[k].startswith(end))
    else:
        kt = next(k for k in range(len(ls)) if ls[k].strip() == want)
    k0 = max(k for k in range(kt) if ls[k].strip() == start)
    groups, pend, subs = [], None, []
    for k in range(k0 + 1, kt):
        c = cells_of(ls[k])
        CHECK.setdefault(p, []).append(ls[k])
        if len(c) == 1:
            pend, subs = c[0], []
        elif NUMCELL.match(c[0]):               # an unlabelled subtotal
            v = [num(x) for x in c]
            assert pend and v == [sum(x) for x in zip(*subs)], (pend, v, subs)
            groups.append((pend, v))
            pend = None
        elif pend:
            subs.append([num(x) for x in c[1:]])
        else:
            groups.append((c[0], [num(x) for x in c[1:]]))
    CHECK[p].append(ls[kt])
    tot = [num(x) for x in cells_of(ls[kt])[1:]]
    assert [round(x, 3) for x in map(sum, zip(*[g[1] for g in groups]))] == [round(x, 3) for x in tot]
    if key == "F2022":      # less the intersegment revenue of Accelerated Computing Systems and Graphics, as the note prints it
        ki = next(k for k in range(kt, len(ls)) if ls[k].startswith("Less: Accelerated Computing Systems and Graphics intersegment revenue"))
        lv = [num(x) for x in cells_of(ls[ki])[1:]]
        kn = next(k for k in range(ki, ki + 3) if ls[k].startswith("Total net revenue | "))
        assert [a + b for a, b in zip(tot, lv)] == [num(x) for x in cells_of(ls[kn])[1:]] == rev_total, key
        CHECK[p].extend([ls[ki], ls[kn]])
        groups.append(("Less: intersegment revenue", lv))
    out = [[g[0], round(g[1][0] / 1000, 4), r1((g[1][0] / g[1][1] - 1) * 100) if g[1][1] and g[1][0] > 0 and g[1][1] > 0 else None]
           for g in groups]
    return sorted(out, key=lambda g: -g[1])


def fiscal_end(n):
    d = dt.date(n, 12, 31)
    return d - dt.timedelta((d.weekday() - 5) % 7)


THEMES_ABSENT = {   # the words each 10-K does not use (asserted)
    "e-commerce": r"(?i)e-?commerce", "GLP-1 or obesity": r"(?i)GLP-1|obesity|weight[- ]loss",
    "cryptocurrency or bitcoin": r"(?i)cryptocurrenc|bitcoin|digital currenc"}


def vintage(key, fy, prev):
    sid, p, _ = DOC[key]
    pubd = SOURCES[sid]["published"]
    hd = header_dates(p, STMT)
    assert hd[:3] == [fiscal_end(y).isoformat() for y in (fy, fy - 1, fy - 2)], (key, hd)
    got = {}
    for k, lab in [("rev_m", r"Net revenue"), ("gm_m", r"Gross (margin|profit)"), ("oi_m", r"Operating income( \(loss\))?"),
                   ("pti_m", r"Income( \(loss\))? before taxes"), ("tax_m", r"Provision for( \(benefit from\))? taxes"),
                   ("eps", EPSLAB), ("shares_m", r"Diluted"),
                   ("restr_m", r"Restructuring and other charges")]:
        got[k] = row(p, lab, STMT, n=3)
    stm = {}
    for y_i, y in enumerate((fy, fy - 1, fy - 2)):
        stm[y] = {k: v[0][y_i] for k, v in got.items()}
    ends = {str(y): fiscal_end(y).isoformat() for y in (fy, fy - 2, fy - 1)}
    years = list(range(fy - 9, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src, sh_pub, eps_rows, excl = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
    pexcl = prev.get("eps_excluded", {})
    for y in years:
        ys = str(y)
        if y in stm:
            d = stm[y]
            rev[ys], rev_src[ys] = round(d["rev_m"] / 1000, 6), sid
            sh[ys], sh_src[ys], sh_pub[ys] = d["shares_m"], sid, pubd
            verdict = TESTS[y][0] if y in TESTS else "kept"
            if verdict == "kept":
                eps[ys], eps_src[ys], eps_pub[ys], eps_rows[ys] = d["eps"], sid, pubd, [v[1] for v in got.values()]
            else:
                assert verdict == "a loss" and d["eps"] < 0, (key, y)
                excl[ys] = (f"a loss per share ({d2(d['eps'])} diluted, the FY{fy} 10-K), excluded as the latest year and then a gap (the "
                            "MU loss rule)")
            if ys in prev["eps_normalized"] or ys in pexcl:     # the filings agree where they overlap (revenue, shares and GAAP EPS)
                assert rev[ys] == prev["revenue_usd_b"][ys] and sh[ys] == prev["diluted_shares_m"][ys], (key, y)
                assert ys in pexcl or eps[ys] == prev["eps_normalized"][ys], (key, y)
        else:                                           # carried from the latest earlier filing that reports it
            if ys in pexcl:
                excl[ys] = pexcl[ys]
            else:
                eps[ys], eps_src[ys], eps_pub[ys], eps_rows[ys] = (prev["eps_normalized"][ys], prev["eps_sources"][ys],
                                                                   prev["eps_published"][ys], prev["eps_rows"][ys])
            rev[ys], rev_src[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], sh_src[ys], sh_pub[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys], prev["shares_published"][ys]
    # each Q4 release's year equals the 10-K that follows it (EPS, revenue and shares asserted)
    a = {2021: Q421, 2022: Q422, 2023: Q423, 2024: Q424, 2025: Q425}[fy]["fy_actual"]
    assert rev[str(fy)] == a["revenue_usd_b"] and sh[str(fy)] == a["diluted_shares_m"], key
    assert (eps.get(str(fy)) == a["eps_normalized"]) and ((str(fy) in excl) == (a["eps_normalized"] is None)), key
    J = joined(p)
    qs = [quote(p, BUSQ[key]), quote(p, DEMQ), quote(p, COMPQ[key])]
    quote(p, EXCH[key])
    quote(p, CAL)
    cq = [quote(p, x) for x in CLOUDQ[key]]
    clim = quote(p, CLIMQ[key])
    mob = quote(p, MOBQ[key])
    ev = quote(p, EVQ[key]) if key in EVQ else None
    cry = quote(p, CRYQ[key]) if key in CRYQ else None
    stq = quote(p, STRQ[key]) if key in STRQ else None
    gen = quote(p, GENQ[key]) if key in GENQ else None
    # the words the theme readings rest on (asserted, so a new reading fails here)
    for w, rx in THEMES_ABSENT.items():
        assert not re.search(rx, J), (key, w)
    assert len(re.findall(r"(?i)electric vehicle", J)) == (2 if key == "F2021" else 0), key
    assert ("blockchain" in J.lower()) == (key == "F2022"), key
    assert bool(re.search(r"(?i)\bstreaming\b", J)) == (key in STRQ), key
    assert bool(re.search(r"(?i)generative", J)) == (key in GENQ), key
    cyc = re.findall(r"(?i)\bcyclical\b", J)
    assert len(cyc) == CYC_N[key], (key, len(cyc))
    pcq = quote(p, PCQ[key])
    quote(p, INVQ)
    semi = quote(p, SEMIQ[key]) if key in SEMIQ else None
    if key == "F2025":
        quote(p, F25_MKT)
    cyc_text = (f"CYCLICAL: the FY{fy} 10-K says " + (f"'{semi}' and " if semi else "") +
                f"of the PC industry its largest business sells into, '{pcq}' (read as its own business's cycle, the TMO FY2019 rule and "
                f"the FY2020 10-K's reading continued; label only); its other 'cyclical' words are the market conditions behind its "
                "inventory valuation (the INTC FY2019 reading)")
    cf = lambda lab: row(p, lab, CFS, n=3)
    ocf, rf = cf(r"Net cash provided by( \(used for\))? operating activities")
    capex, rg = cf(r"Additions to property, plant,? and equipment")
    rev3 = [stm[y]["rev_m"] for y in (fy, fy - 1, fy - 2)]
    groups = segments(p, key, rev3)
    divq, rate = DIVQ.get(key, (None, None))
    if divq:
        quote(p, divq)
    buy = quote(p, BUYQ[key])
    srcs = sorted(set(eps_src.values()) | set(rev_src.values()) | set(sh_src.values()) | {sid}, key=lambda s: int(s[2:]))
    title = lambda s: (SOURCES.get(s) or old["sources"][s])["title"]
    d0 = stm[fy]
    why = (" ".join(f"'{x}'" for x in qs) + f" (FY{fy} 10-K); {cyc_text}")
    tests = "; ".join(TESTS[y][1] for y in sorted(TESTS) if fy - 9 <= y <= fy and y <= fy)
    v = {"published": pubd, "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "kind": "CYCLICAL", "why": why,
         "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub, "eps_excluded": excl,
         "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src,
         "shares_published": sh_pub, "eps_rows": eps_rows, "fiscal_year_ends": ends,
         "normalization": ("diluted EPS (from FY2022 attributable to Intel), each year from the latest filing that reports it: " +
                           ", ".join(f"FY{y % 100:02d} " + title(eps_src[str(y)]).replace("Intel ", "") for y in years
                                     if str(y) in eps_src) +
                           "; GAAP; Item 6 is reserved, so the 10-K's statements give three years and the earlier ones are carried; " +
                           ("FY2017 keeps the tax reform (the 2018-2021 reading: the AAPL FY2002 test not met, no figure without it); "
                            if fy - 9 <= 2017 else "") + tests +
                           "; the non-GAAP figures also remove acquisition-related amortization and share-based compensation, which "
                           "recur"),
         "eps_first_excluded": {}, "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": r2(d0["oi_m"] / d0["rev_m"] * 100),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income {money(d0['oi_m'])} / net revenue {money(d0['rev_m'])} (FY{fy} 10-K)",
         "prev_fy_pretax_margin": r2(d0["pti_m"] / d0["rev_m"] * 100),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before taxes {money(d0['pti_m'])} / net revenue {money(d0['rev_m'])} "
                                       f"(FY{fy} 10-K)",
         "prev_fy_gross_margin": r2(d0["gm_m"] / d0["rev_m"] * 100), "prev_fy_sales_growth": r1(pct(stm[fy - 1]["rev_m"], d0["rev_m"])),
         "tax_rate": round(d0["tax_m"] / d0["pti_m"], 4),
         "tax_note": f"FY{fy % 100:02d} provision for taxes {money(d0['tax_m'])} / income before taxes {money(d0['pti_m'])} (FY{fy} 10-K)",
         "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "fcf_note": f"net cash provided by operating activities {money(ocf[0])} less additions to property, plant and equipment "
                     f"{money(abs(capex[0]))}",
         "dividend_annual": round(rate * 4, 4) if rate else None,
         "dividend_note": f"${rate:g} quarterly ('{divq}', FY{fy} 10-K)" if rate else None,
         "cash_return_text": f"'{buy}' (FY{fy} 10-K)", "business_line": BLINE[key],
         "groups": groups, "groups_basis": f"FY{fy % 100:02d} operating segment net revenue (FY{fy} 10-K)",
         "company": "Intel Corporation", "exchange": "NASDAQ Global Select Market", "pe_window_start": None,
         "rows": [rf, rg], "cloud_quote": cq[0], "cloud_market": cq[1],
         "theme_reading": theme_reading(key, fy, cq, clim, mob, ev, cry, stq, gen)}
    return v


def theme_reading(key, fy, cq, clim, mob, ev, cry, stq, gen):
    """(INTC 2022-2026) each live theme read on the vintage's own words, out of scope; the builder names each theme live on the date with
    its scope and this reading (text only: the engine has no theme factor)."""
    fyv = f"the FY{fy} 10-K"
    return {
        "CLOUD": (f"{fyv} names the shift of workloads to the cloud ('{cq[0]}') and the cloud service providers among Intel's own "
                  f"customers ('{cq[1]}'): a shift between Intel's own customers, not a substitute for its products (the AVGO FY2012 and "
                  "NVDA FY2013 reading)"),
        "ECOMMERCE": f"{fyv} does not name e-commerce",
        "STREAMING": (f"{fyv}'s streaming words are a use of the PCs Intel's processors go into ('{stq}'), not a pay-TV business it holds"
                      if stq else f"{fyv} does not name streaming"),
        "ENERGY_TRANSITION": (f"{fyv}'s climate words are " + ("a regulatory cost of Intel's own manufacturing" if "Regulations" in clim else
                              "its own operations and products' energy efficiency") +
                              f" ('{clim}'), not reserves or refining it holds (the TRGP and WMB reading)"),
        "EV": ((f"{fyv}'s one electric vehicle is Mobileye's own robotaxi ('{ev}'), and its automotive words are Mobileye's driver "
                f"assistance and autonomous driving ('{mob}'), sold to automakers whatever the powertrain, not an ICE powertrain, parts or "
                "fuel business") if ev else
               (f"{fyv} does not name electric vehicles, and its automotive words are Mobileye's driver assistance and autonomous driving "
                f"('{mob}'), sold to automakers whatever the powertrain, not an ICE powertrain, parts or fuel business")),
        "CRYPTO": ((f"{fyv} names blockchain only as a workload for Intel's own accelerators ('{cry}'); Intel is no payments network, bank, "
                    "exchange or remittance business") if cry else
                   (f"{fyv} does not name cryptocurrency, bitcoin or blockchain (its 'crypto' words are a processor feature, "
                    "cryptographic acceleration), and Intel is no payments network, bank, exchange or remittance business")),
        "GENAI": ((f"{fyv} names generative AI " + ("only in its glossary" if key == "F2023" else
                   "as a workload its own products and software serve" if key == "F2024" else
                   "as compute-heavy workloads for which organizations prioritized competitors' GPU systems over CPU investment") +
                   f" ('{gen}'): AI is a market for Intel's own chips and a field of competition among chip makers (the NVDA and AVGO "
                   "reading), not AI substituting software seats, IT services, information, search, education or mobility") if gen else
                  (f"{fyv} does not name generative AI, and its AI words are a market for Intel's own products ('{BUSQ[key]}'; the NVDA "
                   "and AVGO reading)")),
        "GLP1": f"{fyv} does not name GLP-1 drugs or obesity, and Intel sells no snacks, beverages or medical devices"}


prev = old["history_vintages"][-1]
for key, fy in (("F2021", 2021), ("F2022", 2022), ("F2023", 2023), ("F2024", 2024), ("F2025", 2025)):
    v = vintage(key, fy, prev)
    NV.append(v)
    prev = v

# ── guides: the next quarter's revenue (the Business Outlook's GAAP column), a dollar level, read against the year-ago quarter from its
# own release (the NVDA level rule): 'Approximately' a point (the Q4 2021 and Q1 2022 releases), from the Q2 2022 release a range as
# stated; the 8-K of 2024-05-08's "below the midpoint" is words (the last numeric range stands) ────────────────────────────────────
G = []


def guide(key, quarter, fy, qtext, prior, prior_label, point=None, rng=None, display=(), doc=None):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    qq = quote(p, qtext)
    disp = "; ".join(f"'{quote(p, d)}'" for d in display)
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "quarter": quarter, "level_stated": True,
         "prior_label": prior_label, "prior_sales_m": prior[0], "prior_source": prior[1], "quote": qq, "display": disp or "none"}
    if point is not None:               # 'Approximately': a point
        lv = [float(point), float(point)]
        g.update(level_center_m=point, level_point=True)
    else:                               # a range as stated ('$15-16 billion')
        lv = [float(rng[0]), float(rng[1])]
        lo, hi = re.search(r"\$(\d+(?:\.\d+)?)(?: - \$|-)(\d+(?:\.\d+)?)", qtext).groups()
        assert (float(lo) * 1000, float(hi) * 1000) == (rng[0], rng[1]), qtext
    g.update(level_m=lv, yoy_pct=[r1((x / prior[0] - 1) * 100) for x in lv])
    G.append(g)
    return g


def words(key, quarter, fy, text, doc):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    G.append({"fy": fy, "published": day, "source": sid, "doc": doc, "quarter": quarter, "words": quote(p, text)})


R = lambda pr: (pr["raw"]["sales_m"], pr["source"])
APPROX = "Approximately | Approximately"
guide("Q421", "Q1 2022", 2022, "Revenue | $18.3 billion | $18.3 billion^", R(OLDP["Q1 2021"]), "Q1 2021", point=18300,
      display=[APPROX, "Our first-quarter business outlook includes an additional week in the first quarter due to 2022 being a 53-week year."],
      doc="Q4 2021 release")
guide("Q122", "Q2 2022", 2022, "Revenue | $18.0 billion | $18.0 billion^", R(OLDP["Q2 2021"]), "Q2 2021", point=18000, display=[APPROX],
      doc="Q1 2022 release")
guide("Q222", "Q3 2022", 2022, "Revenue | $15-16 billion | $15-16 billion^", R(OLDP["Q3 2021"]), "Q3 2021", rng=(15000, 16000),
      doc="Q2 2022 release")
guide("Q322", "Q4 2022", 2022, "Revenue | $14-15 billion | $14-15 billion^", R(Q421), "Q4 2021", rng=(14000, 15000), doc="Q3 2022 release")
guide("Q422", "Q1 2023", 2023, "Revenue | $10.5-11.5 billion | $10.5-11.5 billion^", R(Q122), "Q1 2022", rng=(10500, 11500),
      doc="Q4 2022 release")
guide("Q123", "Q2 2023", 2023, "Revenue | $11.5-12.5 billion | $11.5-12.5 billion^", R(Q222), "Q2 2022", rng=(11500, 12500),
      doc="Q1 2023 release")
guide("Q223", "Q3 2023", 2023, "Revenue | $12.9-13.9 billion | $12.9-13.9 billion^", R(Q322), "Q3 2022", rng=(12900, 13900),
      doc="Q2 2023 release")
guide("Q323", "Q4 2023", 2023, "Revenue | $14.6-15.6 billion | $14.6-15.6 billion^", R(Q422), "Q4 2022", rng=(14600, 15600),
      doc="Q3 2023 release")
guide("Q423", "Q1 2024", 2024, "Revenue | $12.2-13.2 billion | $12.2-13.2 billion^", R(Q123), "Q1 2023", rng=(12200, 13200),
      doc="Q4 2023 release")
guide("Q124", "Q2 2024", 2024, "Revenue | $12.5-13.5 billion", R(Q223), "Q2 2023", rng=(12500, 13500), doc="Q1 2024 release")
words("W0524", "Q2 2024", 2024, "As a result, the Company expects revenue for the second quarter of 2024 to remain in the original range of "
      "$12.5 billion to $13.5 billion, but below the midpoint.", "8-K of 2024-05-08")
guide("Q224", "Q3 2024", 2024, "Revenue | $12.5-13.5 billion", R(Q323), "Q3 2023", rng=(12500, 13500), doc="Q2 2024 release")
guide("Q324", "Q4 2024", 2024, "Revenue | $13.3-14.3 billion", R(Q423), "Q4 2023", rng=(13300, 14300), doc="Q3 2024 release")
guide("Q424", "Q1 2025", 2025, "Revenue | $11.7-12.7 billion", R(Q124), "Q1 2024", rng=(11700, 12700), doc="Q4 2024 release")
guide("Q125", "Q2 2025", 2025, "Revenue | $11.2-12.4 billion", R(Q224), "Q2 2024", rng=(11200, 12400), doc="Q1 2025 release")
guide("Q225", "Q3 2025", 2025, "Revenue | $12.6-13.6 billion", R(Q324), "Q3 2024", rng=(12600, 13600), doc="Q2 2025 release")
guide("Q325", "Q4 2025", 2025, "Revenue | $12.8-13.8 billion", R(Q424), "Q4 2024", rng=(12800, 13800),
      display=["As a result, fourth quarter guidance excludes the results of Altera."], doc="Q3 2025 release")
guide("Q425", "Q1 2026", 2026, "Revenue | $11.7-12.7 billion", R(Q125), "Q1 2025", rng=(11700, 12700), doc="Q4 2025 release")
guide("Q126", "Q2 2026", 2026, "Revenue | $13.8-14.8 billion", R(Q225), "Q2 2025", rng=(13800, 14800), doc="Q1 2026 release")
guide("Q226", "Q3 2026", 2026, "Revenue | $15.8-16.8 billion", R(Q325), "Q3 2025", rng=(15800, 16800), doc="Q2 2026 release")
guide("Q326", "Q4 2026", 2026, "Revenue ($B) | $15.0 - $16.0", R(Q425), "Q4 2025", rng=(15000, 16000), doc="Q3 2026 release")
for g in G:
    assert g["quarter"] == f"Q{g['quarter'][1]} {g['fy']}"
    if "words" not in g:
        assert g["prior_label"] == f"Q{g['quarter'][1]} {int(g['quarter'][3:]) - 1}", g["doc"]
G.sort(key=lambda g: g["published"])

# ── fiscal-year guides: only for 2022 (the Investor Meeting's outlook, then the Q1-Q3 2022 releases): the GAAP EPS 'Approximately' a
# point and a gross margin (display only: no step, the AAPL gross-margin rule); from the Q4 2022 release the outlook gives the next
# quarter only (asserted), so the last full year's EPS stands (the rollover rule) ───────────────────────────────────────────────────
FG = []
NG22 = ("the non-GAAP columns display only (they remove acquisition-related amortization and share-based compensation, which recur, with "
        "the gains on equity investments and on the NAND divestiture)")


def fy_guide(key, fy, eps_row, eps_center, rev_row, rev_m, rev_basis, gm_row, doc):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    FG.append({"fy": fy, "published": day, "source": sid, "doc": doc, "eps_center": eps_center, "eps_pm": None, "eps_pm_pct": None,
               "eps_point": True, "eps_range": [eps_center, eps_center], "eps_row": quote(p, eps_row), "revenue_m": rev_m,
               "revenue_row": quote(p, rev_row), "revenue_basis": rev_basis, "op_margin": None, "gross_margin_row": quote(p, gm_row),
               "nongaap_why": NG22})
    assert re.search(r"\| \$" + re.escape(f"{eps_center:.2f}") + r" \|", eps_row), eps_row


quote(P("U0222"), "Full-Year 2022Outlook Approximately")
fy_guide("U0222", 2022, "Earnings per share | $3.55 | $3.50", 3.55, "Revenue | $76.0 billion | $76.0 billion | ^", 76000, "a point",
         "Gross margin | 49.6% | 52%", "8-K of 2022-02-17")
fy_guide("Q122", 2022, "Earnings per share | $4.19 | $3.60", 4.19, "Revenue | $76.0 billion | $76.0 billion^", 76000, "a point",
         "Gross Margin | 49% | 52%", "Q1 2022 release")
fy_guide("Q222", 2022, "Earnings per share | $2.57 | $2.30", 2.57, "Revenue | $65-68 billion | $65-68 billion^", 66500,
         "the range's midpoint", "Gross Margin | 44.8% | 49.0%", "Q2 2022 release")
fy_guide("Q322", 2022, "Earnings per share | $2.00 | $1.95", 2.00, "Revenue | $63-64 billion | $63-64 billion^", 63500,
         "the range's midpoint", "Gross Margin | 43.1% | 47.5%", "Q3 2022 release")
# the Q4 2021 release guides the first quarter only (FY2022 has no guide until the Investor Meeting), and from the Q4 2022 release every
# outlook gives the next quarter only (asserted on the releases' words)
assert "Intel's guidance for the first quarter includes both GAAP and non-GAAP estimates." in joined(P("Q421"))
for key in ("Q422", "Q123", "Q223", "Q323", "Q423", "Q124", "Q224", "Q324", "Q424", "Q125", "Q225", "Q325", "Q425", "Q126", "Q226", "Q326"):
    J = joined(P(key))
    assert not re.search(r"Full-Year 20\d\d \| GAAP", J), key
    assert re.search(r"Intel's guidance for the (first|second|third|fourth) quarter (of 20\d\d )?includes both GAAP and non-GAAP", J), key

# ── dividends: the quarterly rate the board declared, from the filing that first states it ──────────────────────────────────────
DV = []
s_, p_, _ = DOC["Q421"]
DV.append({"published": SOURCES[s_]["published"], "source": s_, "quarterly": 0.365,
           "note": "$0.365 quarterly ('" + quote(p_, "The board declared a quarterly dividend of $0.365 per share on the company’s common "
                                                "stock") + f"', the Q4 2021 release of {SOURCES[s_]['published']})"})
# the Q1 2023 10-Q: the quarter's declared dividends, $0.49 a share, less the $0.365 the Q4 2022 release declared in January, is the
# reduced rate ($0.125), which the 10-Q's own words call reduced (derived, the first filing that states it; decided here)
s_, p_, _ = DOC["D0423"]
d49, r49 = row(p_, r"Cash dividends declared \(\$0\.49 per share\)", None)
red = quote(p_, "In Q1 2023, we declared a reduced quarterly dividend on our common stock.")
jan = quote(P("Q422"), "The company also announced that its board of directors has declared a quarterly dividend of $0.365 per share on the "
            "company’s common stock, which will be payable on March 1, 2023, to shareholders of record as of February 7, 2023.")
assert round(0.49 - 0.365, 3) == 0.125
DV.append({"published": SOURCES[s_]["published"], "source": s_, "quarterly": 0.125,
           "note": (f"$0.125 quarterly, derived: the Q1 2023 10-Q's '{r49}' less the $0.365 the Q4 2022 release declared ('{jan}'); "
                    f"'{red}' (the Q1 2023 10-Q of {SOURCES[s_]['published']})")})
s_, p_, _ = DOC["Q224"]
DV.append({"published": SOURCES[s_]["published"], "source": s_, "quarterly": 0.0,
           "note": ("suspended: '" + quote(p_, "Intel is taking the added step of suspending the dividend starting in the fourth quarter, "
                                         "recognizing the importance of prioritizing liquidity to support the investments needed to "
                                         "execute its strategy.") +
                    "' (the Q2 2024 release of " + SOURCES[s_]["published"] + "; the $0.125 it declared for September is the last; the "
                    "forward rate is $0)")})

# ── the sheet: the 2008-2021 facts unchanged, this range's appended ────────────────────────────────────────────────────────────────
f["sources"] = dict(sorted({**old["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + NV
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + G
f["fy_guides"] = old.get("fy_guides", []) + FG
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("gen_intc_1417.py (2014-2017) and gen_intc_1821.py (2018-2021)",
                                "gen_intc_1417.py (2014-2017), gen_intc_1821.py (2018-2021) and gen_intc_2226.py (2022-2026)")
assert f["_doc"] != old["_doc"]
for k in ("ticker", "events", "company_names", "listings", "splits", "rule_t", "fiscal_calendar", "price_basis"):
    assert f[k] == old[k], k
for k in old:   # every earlier fact unchanged (asserted)
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "INTC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_intc_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(NV)} vintages, +{len(PR)} prints, +{len(G)} guides, +{len(FG)} fiscal-year guides, +{len(DV)} dividends, "
      f"+{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p_ in PR:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["seq_pct"], p_["gross_margin_bp"], p_["opex_gap_pp"],
          p_["inventory_gap_pp"], p_["op_margin_bp"], p_["eps_q"], p_["eps_q_prior"])
for g in G:
    print(g["quarter"], g["published"], g.get("level_m"), g.get("yoy_pct"), g.get("words", "")[:40])
for g in FG:
    print(g["fy"], g["published"], g.get("eps_center"))
for v in NV:
    print(v["published"], v["kind"], v["eps_normalized"], v["eps_excluded"].keys(), v["prev_fy_op_margin"])
for y in sorted(TESTS):
    print(TESTS[y][1])
