#!/usr/bin/env python3
"""Extend retro/facts/PCG.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_pcg.py, gen_pcg_1013.py, gen_pcg_1417.py and gen_pcg_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin, change and
one-off test is computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before
2026-12-11 are read (and the Q3 2021 release, PC86, for the nine months the Q4 2021 print subtracts). The investor presentation of
2023-11-28 (Item 7.01) is slide images with a text layer: its guidance figures are read from that text by label and number, each matched
span asserted word for word. The downloads (keep them outside the repo, e.g. the session scratchpad), beside the ones the earlier
generators list:

    python3 retro/tools/edgar.py index 1004980 <dir>
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 2021-10-01 --to 2021-12-31 --forms 8-K 10-K
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 2022-01-01 --to 2026-12-15 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/pcg/gen_pcg_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/PCG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pcg_2226.json

--facts-in is the 2008-2021 sheet gen_pcg_1821.py writes (default: retro/facts/PCG.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "PCG 2022-2026", the series' last range.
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
CIK = 1004980
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PCG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PCG.json"), encoding="utf-8"))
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
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("~", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]{1,2}$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def anchor_at(p, pat, follow, within=3, start=0):
    """The line index of the first line matching `pat` followed within `within` lines by a line matching `follow` (a statement's own
    heading, not a table of contents entry)."""
    ls = lines(p)
    for k in range(start, len(ls)):
        if re.search(pat, ls[k]) and any(re.search(follow, x) for x in ls[k + 1:k + 1 + within]):
            return k
    raise AssertionError((os.path.basename(p), pat, follow))


def row(p, label, anchor=None, after=None, n=None, start=0, drop=("~",), stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (the '~' cells of the guidance tables left out); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, stop or len(ls)):
        cells = [c for c in cells_of(ls[k]) if c not in drop]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


TOK = r"(?:\$ )?(?:\(?\d[\d,]*(?:\.\d+)?\)?|—)"


def trow(p, label, n, after=None):
    """The text layer of a slide-image release: the first match of `label` (at or after `after`) followed by `n` numbers (a '$ ' before
    a number left out, '—' read as zero); returns (numbers, the matched span). The span goes to the checklist."""
    t = joined(p)
    i = t.index(after) if after else 0
    m = re.compile(label + r" ((?:" + TOK + r" ){" + str(n - 1) + "}" + TOK + r")(?=\s|$)").search(t, i)
    assert m, (os.path.basename(p), label)
    vals = [num(x) for x in re.findall(r"\(?\d[\d,]*(?:\.\d+)?\)?|—", m.group(1))]
    assert len(vals) == n, (label, vals)
    CHECK.setdefault(p, []).append(m.group(0))
    return vals, m.group(0)


def pub(acc, lo=START):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert lo <= day <= CUT, (acc, day)
    return day, when


def pub(acc, lo=START):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert lo <= day <= CUT, (acc, day)
    return day, when


SOURCES = f["sources"]
assert max(int(s[2:]) for s in SOURCES) == 86, "the 2008-2021 sheet ends with PC86"
NEXT_ID = [87]


def src(acc, title, supports):
    sid = f"PC{NEXT_ID[0]}"
    NEXT_ID[0] += 1
    assert sid not in SOURCES
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── the releases and 10-Ks of the range, in date order: (accession, quarter, fy, q) ──────────────────────────────────────────────────
REL0 = [("0001004980-22-000008", "Q4 2021", 2021, 4), ("0001004980-22-000069", "Q1 2022", 2022, 1),
        ("0001004980-22-000111", "Q2 2022", 2022, 2), ("0001004980-22-000132", "Q3 2022", 2022, 3),
        ("0001004980-23-000028", "Q4 2022", 2022, 4), ("0001004980-23-000088", "Q1 2023", 2023, 1),
        ("0001004980-23-000134", "Q2 2023", 2023, 2), ("0001004980-23-000148", "Q3 2023", 2023, 3),
        ("0001004980-24-000013", "Q4 2023", 2023, 4), ("0001004980-24-000055", "Q1 2024", 2024, 1),
        ("0001004980-24-000104", "Q2 2024", 2024, 2), ("0001004980-24-000119", "Q3 2024", 2024, 3),
        ("0001004980-25-000008", "Q4 2024", 2024, 4), ("0001004980-25-000085", "Q1 2025", 2025, 1),
        ("0001004980-25-000131", "Q2 2025", 2025, 2), ("0001004980-25-000147", "Q3 2025", 2025, 3),
        ("0001004980-26-000008", "Q4 2025", 2025, 4), ("0001004980-26-000032", "Q1 2026", 2026, 1),
        ("0001004980-26-000047", "Q2 2026", 2026, 2), ("0001004980-26-000056", "Q3 2026", 2026, 3)]
TENK0 = {2021: ("0001004980-22-000009", "10-K__pcg-20211231.rows.txt"), 2022: ("0001004980-23-000029", "10-K__pcg-20221231.rows.txt"),
         2023: ("0001004980-24-000014", "10-K__pcg-20231231.rows.txt"), 2024: ("0001004980-25-000010", "10-K__pcg-20241231.rows.txt"),
         2025: ("0001004980-26-000009", "10-K__pcg-20251231.rows.txt")}
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 print (February)", 4: "Q1 print (late April or early May)"}
rel_path = lambda acc: sorted(glob.glob(os.path.join(SP, "*", acc, "EX-99.*1_*.rows.txt")))[0]
REL, TENK = [], {}
for acc, qtr, fy, qn in REL0:
    sid = src(acc, f"PG&E Corporation {qtr} results (8-K exhibit 99.1)",
              f"the {qtr} print, its EPS guidance and its non-core items")
    dl = lines(rel_path(acc))[2]
    mm = re.fullmatch(r"([A-Z][a-z]+) (\d+), (20\d\d)", dl)
    assert mm, (qtr, dl)
    REL.append((sid, acc, qtr, fy, qn, f"{mm.group(1)[:3]} {int(mm.group(2))}", NEXT[qn], "GAAP"))
    if qn == 4:
        tacc, tf = TENK0[fy]
        TENK[fy] = (src(tacc, f"PG&E Corporation FY{fy} 10-K (combined with Pacific Gas and Electric Company)", f"history vintage FY{fy}; the 'why'"),
                    tacc, tf)
P_INV = "0001839882-23-031517"
SID_INV = src(P_INV, "PG&E Corporation investor presentation of 2023-11-28 (8-K Item 7.01, exhibit 99.1, slide images with a text layer)",
              "the 2023 GAAP EPS range narrowed and the 2024 range initiated")
P_DIV = "0001193125-24-268378"
SID_DIV = src(P_DIV, "PG&E Corporation 8-K of 2024-12-02 (Item 7.01: dividend declaration)", "the $0.025 quarterly common dividend")
# releases before the open (2022) or after the close (from Q4 2022: each counts from the next trading day, a Thursday, so its weekly
# date is the Friday); a Q4 release's 10-K is public by the first weekly date after it (the same morning or evening), so no Q4 print
# extends a vintage
for sid, acc, qtr, fy, qn, rel, nxt, basis in REL:
    fl = SOURCES[sid]["filed"]
    assert "before the open" in fl or "after the close" in fl, (qtr, fl)
    assert dt.date.fromisoformat(SOURCES[sid]["published"]).weekday() in (3, 4) or "before the open" in fl, (qtr, fl)
    if qn == 4:
        nxt_day = min(d for d in TDAYS if d > SOURCES[sid]["published"])
        assert SOURCES[TENK[fy][0]]["published"] <= nxt_day, (qtr, "a Q4 print ahead of its 10-K: encode fy_actual")
RP = {sid: rel_path(acc) for sid, acc, *_ in REL}
RP["PC86"] = rel_path("0001004980-21-000038")
ST = r"(?i)^(PG&E CORPORATION )?(Condensed )?Consolidated Statements of Income( \| \(Unaudited\))?$"
GAAP_C = r"PG&E Corporation(’|')s (GAAP earnings/EPS, diluted|(Earnings|earnings|Earnings \(Loss\))(/EPS)? on a GAAP basis)( \(\d+\))?"
CORE_C = r"PG&E Corporation(’|')s (Non-GAAP|non-GAAP) (Core Earnings|core earnings)(/EPS)?( \(\d+\))?"
REC_C = r"^Reconciliation of PG&E Corporation"
REC_U = r"^Reconciliation of Pacific Gas and Electric Company"
AMORT = r"(?i)amortization of wildfire fund contribution"

# ── the basis stays GAAP: every release of the range lists the amortization of the Wildfire Fund contribution, an expense of every year
# of the fund's life, among its non-core items (asserted on each reconciliation and each guidance table), so the non-GAAP core figures
# remove more than one-offs (the 2020 reading, the EIX 2019 reading) ──
Q_AMORT = quote(RP["PC87"], "Amortization of Wildfire Fund contribution (2)")
Q_NO_GAAP = ("PG&E Corporation is unable to provide GAAP guidance or present a quantitative reconciliation of forward-looking non-GAAP "
             "core earnings, non-GAAP core EPS, or non-GAAP core EPS growth without unreasonable effort because specific line items, which "
             "may be significant, are not estimable.")


# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
NINE, YEAR, ITEMS, YITEMS = {}, {}, {}, {}


def stmt(p, ncols=None):
    k0 = anchor_at(p, ST, r"\(in millions|\(Unaudited\)|^Year ended|^Three Months", 4)
    el, rel_, _ = row(p, "Electric", start=k0, n=ncols)
    rev, rrev, _ = row(p, "Total operating revenues", start=k0, n=ncols)
    oi, roi, _ = row(p, r"Operating (Income|Loss|Income \(Loss\))", start=k0, n=ncols)
    pti, rpti, _ = row(p, r"(Income|Loss|Income \(Loss\)) Before Income Taxes", start=k0, n=ncols)
    tx, rtx, _ = row(p, r"Income tax .*", start=k0, n=ncols)
    eg, reg, ke = row(p, r"Net (Earnings|Income|Loss|Earnings \(Loss\)|Income \(Loss\)) Per Common Share, Diluted", start=k0, n=ncols)
    sh, rsh, _ = row(p, "Weighted Average Common Shares Outstanding, Diluted", start=k0, n=ncols)
    ia, ria, _ = row(p, r"(Income|Loss|Earnings|Income \(Loss\)) (Available for|Attributable to) Common Shareholders", start=k0, n=ncols)
    assert not any(re.match(r"Dividends Declared Per Common Share", x) for x in lines(p)[k0:ke + 3]), (p, "a dividend row: read it")
    return (el, rev, oi, pti, None, eg, sh, tx, ia), (rel_, rrev, roi, rpti, None, reg, rsh, rtx, ria)


def recon(p, qn):
    """PG&E Corporation's GAAP row (the diluted one where a basic row precedes it), its non-GAAP core row and the non-core items between
    them (labels and values; a label split over two lines is joined)."""
    k = next(i for i, ln in enumerate(lines(p)) if re.search(REC_C, ln))
    ga, rga, kg = row(p, GAAP_C, start=k)
    ce, rce, ke = row(p, CORE_C, start=k)
    assert 0 < ke - kg < 25, (p, ke, kg)
    lab, lab_y, items = [], [], {}
    ls = lines(p)
    for i in range(kg + 1, ke):
        cs = cells_of(ls[i])
        vals = [c for c in cs[1:] if c]
        if len(vals) != len(ce) or not all(NUMCELL.match(c) for c in vals):
            continue
        name = cs[0]
        if name[:1].islower():
            name = cells_of(ls[i - 1])[0] + " " + name
        name = re.sub(r"\s*\(\d+\)", "", name).strip()
        v = [num(c) for c in vals]
        if v[0]:
            lab.append(name)
        if qn == 4:
            items[name] = v[4]
            if v[4]:
                lab_y.append(name)
    assert not any(re.search(REC_U, ln) for ln in ls), (p, "a Utility reconciliation: read it")
    if qn == 4:          # the items sum from GAAP to core earnings in the year's column (whole millions; rounding allowed)
        assert abs(ga[4] + sum(items.values()) - ce[4]) <= 3, (p, ga[4], items, ce[4])
    return ce, rce, ga, rga, lab, lab_y, items


v86, r86 = stmt(RP["PC86"])
NINE[2021] = {"el": v86[0][2:4], "rev": v86[1][2:4], "oi": v86[2][2:4], "pti": v86[3][2:4], "sid": "PC86", "q": "Q3 2021"}
assert NINE[2021]["rev"][0] > 14000, NINE[2021]
PRINTS = []
for sid, acc, qtr, fy, qn, rel, nxt, basis in REL:
    p = RP[sid]
    (el, rev, oi, pti, dv, eg, sh, tx, ia), (rel_, rrev, roi, rpti, rdv, reg, rsh, rtx, ria) = stmt(p, 3 if qn == 4 else None)
    ce, rce, ga, rga, lab, lab_y, items = recon(p, qn)
    ITEMS[sid] = lab
    assert any(re.search(AMORT, x) for x in lab + lab_y), (qtr, "the Wildfire Fund amortization among the non-core items", lab)
    fig = None
    if qn == 3:      # the nine months, for the next Q4
        NINE[fy] = {"el": el[2:4], "rev": rev[2:4], "oi": oi[2:4], "pti": pti[2:4], "sid": sid, "q": qtr}
    if qn == 4:
        YITEMS[fy] = (items, ga[4], ce[4], sid, rga, rce)
        assert ga[6] == eg[0] and ga[7] == eg[1], (qtr, "the reconciliation's year equals the statement's diluted EPS")
        YEAR[fy] = {"el": el, "rev": rev, "oi": oi, "pti": pti, "eg": eg, "sh": sh, "tx": tx, "ia": ia, "sid": sid}
        n9 = NINE[fy]
        q = lambda yv, nv: [yv[0] - nv[0], yv[1] - nv[1]]
        el, rev, oi, pti = q(el, n9["el"]), q(rev, n9["rev"]), q(oi, n9["oi"]), q(pti, n9["pti"])
        fig = f"the fourth quarter is the year less the {n9['q']} release's nine months"
        sh_basis = "diluted, the year's (the release prints no fourth-quarter count)"
    else:
        sh_basis = "diluted"
    e_q, e_q0 = ga[2], ga[3]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "elec_m": el[0], "elec_prior_m": el[1], "oi_m": oi[0], "oi_prior_m": oi[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "util_m": None, "util_prior_m": None, "eps_q": e_q, "eps_q_prior": e_q0,
           "eps_gaap_q": None if qn == 4 else eg[0], "eps_gaap_q_prior": None if qn == 4 else eg[1], "dil_sh_m": sh[0],
           "dividend_q": None}
    if qn != 4:
        assert (eg[0], eg[1]) == (e_q, e_q0), (qtr, "the statement's diluted EPS equals the reconciliation's GAAP row")
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    items_txt = "; non-core items excluded from non-GAAP core earnings: " + ", ".join(lab) if lab else "; no non-core item"
    eps_note = (f"GAAP net {usd(e_q)} vs {usd(e_q0)} (non-GAAP core earnings {usd(ce[2])} vs {usd(ce[3])}, which exclude the "
                "amortization of the Wildfire Fund contribution, a recurring expense, so GAAP is used)" + items_txt)
    div_note = ("the release's statement of income prints no dividend row (" +
                ("dividends suspended from the fourth quarter of 2017)" if SOURCES[sid]["published"] < "2024-02-22" else
                 "the quarterly common dividend, reinstated from the fourth quarter of 2023, is in the dividend line)"))
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"],
        "raw": raw, "rows": {"electric": rel_, "revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": None,
                             "eps_gaap": reg, "eps_from_operations": rce, "eps_gaap_reconciliation": rga, "utility_from_operations": None},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": None, "elec_pct": g1(el[1], el[0]),
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e_q, "eps_q_prior": e_q0, "eps_pct": g1(e_q0, e_q), "diluted_shares_m": sh[0], "shares_note": sh_basis,
        "eps_basis": basis,
        "sales_note": f"total operating revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": ("Pacific Gas and Electric Company earnings from operations not reported (the release reconciles PG&E Corporation's "
                      "only, from Q1 2013): n/r"),
        "elec_note": f"electric operating revenues {m(el[0])} vs {m(el[1])}",
        "margin_note": f"operating {'loss' if oi[0] < 0 else 'income'} {m(oi[0])}, " + ("loss" if pti[0] < 0 else "income")
                       + f" before income taxes {m(pti[0])}",
        "eps_note": eps_note,
        "div_note": div_note,
        "next_print": nxt, "source_title": f"PG&E Corporation {qtr} results (8-K exhibit 99.1)"}
    if fig:
        pr["figures_source"] = fig
        pr["figures_sources"] = [NINE[fy]["sid"]]
    PRINTS.append(pr)
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["release"], p_["eps_q"], p_["eps_q_prior"], p_["sales_pct"], p_["elec_pct"], p_["opm_bp"],
          p_["diluted_shares_m"], ITEMS[p_["source"]])

# ── the one-off tests (the AAPL FY2002 test and its mirror, method r2) on each Q4 release's non-core items of the year less the recurring
# Wildfire Fund amortization, all lines summed (charges positive, benefits negative, as the reconciliation adds them back), against
# income available for common shareholders on a GAAP basis (the EIX 2022-2026 reading). FY2021 is a GAAP loss and needs none ──
TESTS = {}
for fy, (items, ga_y, ce_y, sid, rga, rce) in sorted(YITEMS.items()):
    if fy == 2021:
        continue
    one = {k: v for k, v in items.items() if not re.search(AMORT, k)}
    n = sum(one.values())
    aapl = n > ga_y                       # charges larger than the year's income: reported EPS under half the year's without them
    mirror = -n > ga_y + n                # benefits larger than the year's income without them
    TESTS[fy] = {"items_m": one, "net_m": round(n, 1), "income_m": ga_y, "without_m": round(ga_y + n, 1), "distorted": aapl or mirror,
                 "source": sid,
                 "text": (f"FY{fy}: the {sid} Q4 release's non-core items of the year less the Wildfire Fund amortization, all lines summed, "
                          f"are {m(n)} net ({', '.join(f'{k} {m(v)}' for k, v in one.items() if v)}) against {m(ga_y)} of income "
                          f"available for common shareholders ({m(ga_y + n)} without them): "
                          + ("distorted" if aapl or mirror else "neither the AAPL FY2002 test nor its mirror is met, so the year is kept"))}
    print("test", fy, TESTS[fy]["net_m"], ga_y, TESTS[fy]["distorted"])
assert not any(t["distorted"] for t in TESTS.values()), TESTS

# ── the history vintages FY2021-FY2025: the ten fiscal years to the latest one; 2012-2019 keep the company's earnings from operations
# (non-GAAP core earnings for 2019) as before; FY2020 and FY2021 are GAAP losses, excluded (FY2021 as the latest year and then a gap,
# the MU, NEM and EIX encoding); FY2022 on GAAP diluted EPS, each year from the latest 10-K that reports it, kept by the one-off tests;
# the 10-Ks print no selected financial data (FY2021 "Not applicable.", FY2022 on "[RESERVED]"), so each vintage takes its statement of
# income's three years and carries the earlier ones ──
v20 = old["history_vintages"][-1]
assert v20["fy_label"] == "FY20" and list(v20["eps_excluded"]) == ["2020"]
STMT = r"^CONSOLIDATED STATEMENTS OF INCOME$"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
RISK = r"^Risks Related to"
H = {int(y): (v20["eps_normalized"][y], v20["eps_sources"][y], v20["eps_rows"][y], v20["eps_basis"][y]) for y in v20["eps_normalized"]}
EXCLUDED = {2020: v20["eps_excluded"]["2020"]}
EXCL_SRC = {2020: "PC82"}
CARRY = {"eps_gaap": dict(v20["eps_gaap"]), "revenue": dict(v20["revenue_usd_b"]), "shares": dict(v20["diluted_shares_m"]),
         "revenue_sources": dict(v20["revenue_sources"]), "shares_sources": dict(v20["shares_sources"])}
NO_RESERVES = r"proved reserves|oil and gas reserves|oil and natural gas reserves|natural gas reserves|coal reserves|refinery|refineries"
V = []


def sentence(k, pat):
    """The first sentence of a filing (whitespace collapsed) matching `pat`."""
    s = next(x for x in re.split(r"(?<=[.”])\s+(?=[A-Z(“])", joined(k)) if re.search(pat, x))
    return s.strip()


def vintage(fy, hist, carried):
    sid, acc, tenk = TENK[fy]
    k = path(acc, tenk)
    yrs3 = [fy, fy - 1, fy - 2]
    assert quote(k, "ITEM 6. SELECTED FINANCIAL DATA Not applicable." if fy == 2021 else "ITEM 6. [RESERVED]")
    kst = anchor_at(k, STMT, r"^\(in millions, except per share amounts\)", 3, start=200)
    assert re.search(r"(?i)PG&E Corporation", " ".join(lines(k)[kst - 3:kst])), (fy, "PG&E Corporation's own statement")
    el, rel, _ = row(k, "Electric", start=kst)
    ga, rga, _ = row(k, "Natural gas", start=kst)
    trev, rtrev, _ = row(k, "Total operating revenues", start=kst)
    oi, roi, _ = row(k, r"Operating Income( \(Loss\))?", start=kst)
    pti, rpti, _ = row(k, r"(Income|Income \(Loss\)) Before Income Taxes", start=kst)
    tax, rtax, _ = row(k, r"Income tax (provision|benefit|provision \(benefit\))", start=kst)
    eps3, reps3, _ = row(k, r"Net (Income|Loss|Income \(Loss\)) Per Common Share, Diluted", start=kst)
    sh, rsh, _ = row(k, r"Weighted Average Common Shares Outstanding, Diluted", start=kst)
    assert len(eps3) == len(trev) == len(sh) == 3, (fy, eps3)
    kcf = anchor_at(k, CFS, r"^\(in millions\)", 3, start=kst)
    ocf, rocf, _ = row(k, r"Net cash provided by( \(used in\))? operating activities", start=kcf)
    capex, rcapex, _ = row(k, "Capital expenditures", start=kcf)
    kfin = next(i for i in range(kcf, len(lines(k))) if lines(k)[i].startswith("Net cash provided by financing activities"))
    try:             # no common dividend paid in 2021-2023 (reinstated with the dividend paid in January 2024)
        divp, rdivp, _ = row(k, r"Common stock dividends paid( \(\d\))?", start=kcf, stop=kfin)
    except AssertionError:
        assert fy <= 2023, fy
        divp, rdivp = [0.0], None
    try:
        iss, riss, _ = row(k, "Common stock issued", start=kcf, stop=kfin)
    except AssertionError:
        iss, riss = [0.0], None
    assert not [ln for ln in lines(k)[kcf:kfin] if ln.startswith("Common stock repurchased")], (fy, "a repurchase row: encode it")
    hold = quote(k, re.search(r"PG&E Corporation, incorporated in California in 1995, is a holding company[^.]*\.", joined(k)).group(0))
    kr = [i for i, ln in enumerate(lines(k)) if re.search(RISK, ln)][0]
    first_risk = quote(k, re.split(r"(?<=\.)\s+(?=[A-Z(])", lines(k)[kr + 1].strip())[0])
    listing = quote(k, re.search(r"PG&E Corporation common stock is listed on [^.]*\.", joined(k)).group(0))
    text = joined(k).lower()
    assert "cyclical" not in text, (fy, "a 10-K that says cyclical")
    for w in ("e-commerce", "ecommerce", "streaming", "crypto", "blockchain", "cloud", "glp-1", "obesity", "weight-loss", "weight loss"):
        assert w not in text, (fy, w, "read the theme on its words")
    assert not re.search(NO_RESERVES, text), (fy, "reserves or a refinery: read ENERGY_TRANSITION on its words")
    ev = quote(k, sentence(k, r"electric vehicle"))
    if "artificial intelligence" in text:      # the FY2024-FY2025 10-Ks: AI as a cybersecurity threat and a tool, data centers as load
        ai = quote(k, sentence(k, r"artificial intelligence, including generative artificial intelligence"))
        dc = quote(k, sentence(k, r"[Dd]ata center.*drive load growth|drive load growth.*data center"))
        genai = (f"the FY{fy} 10-K names artificial intelligence among cybersecurity risks ('{ai}') and data centers as new load "
                 f"('{dc}'): generative AI substitutes for no part of an electric and gas utility's service, so it is out of scope")
    else:
        assert "generative" not in text, fy
        genai = f"the FY{fy} 10-K does not contain the words artificial intelligence or generative"
    reads = {"CLOUD": f"the FY{fy} 10-K does not contain the word cloud",
             "ECOMMERCE": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "STREAMING": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "ENERGY_TRANSITION": (f"PG&E Corporation holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names none): it buys "
                                   "the natural gas and electricity it delivers through regulated rates"),
             "EV": (f"the FY{fy} 10-K names electric vehicles as load the Utility serves ('{ev}'): battery-electric vehicles add to an "
                    "electric utility's sales rather than displace it"),
             "CRYPTO": f"the FY{fy} 10-K does not contain the words crypto or blockchain",
             "GENAI": genai,
             "GLP1": f"the FY{fy} 10-K does not contain the words GLP-1, obesity or weight-loss"}
    gaap = dict(carried["eps_gaap"])
    revs = dict(carried["revenue"])
    shs = dict(carried["shares"])
    rev_s = dict(carried["revenue_sources"])
    sh_s = dict(carried["shares_sources"])
    for i, y in enumerate(yrs3):
        gaap[str(y)] = eps3[i]
        revs[str(y)] = round(trev[i] / 1000, 4)
        rev_s[str(y)] = sid
        shs[str(y)] = sh[i]
        sh_s[str(y)] = sid
        if y >= 2022:                            # GAAP years: each from the latest 10-K that reports it
            assert eps3[i] > 0 and not TESTS[y]["distorted"], (fy, y)
            hist[y] = (eps3[i], sid, reps3, "GAAP")
    if fy == 2021:
        assert eps3[0] < 0, eps3
        EXCLUDED[2021] = (f"GAAP diluted EPS {usd(eps3[0])} (the FY2021 10-K; its non-GAAP core earnings of $1.08, the {REL[0][0]} Q4 2021 "
                          "release, also exclude the amortization of the Wildfire Fund contribution, a recurring expense): a loss, excluded "
                          "as the latest year")
        EXCL_SRC[2021] = sid
    for y in (2020, 2021):                       # as later 10-Ks print them: still losses
        if str(y) in gaap:
            assert gaap[str(y)] < 0, (fy, y)
    keep = [str(y) for y in range(fy - 9, fy + 1)]            # the ten fiscal years to the latest one
    kept = [y for y in keep if int(y) in hist]
    excl = {y: EXCLUDED[int(y)] for y in keep if int(y) in EXCLUDED}
    assert sorted(kept + list(excl)) == keep, (fy, kept, excl)
    eps_n = {y: hist[int(y)][0] for y in kept}
    eps_s = {y: hist[int(y)][1] for y in kept}
    basis = {y: hist[int(y)][3] for y in kept}
    srcs = {sid} | set(eps_s.values()) | {rev_s[y] for y in keep} | {sh_s[y] for y in keep} | {EXCL_SRC[int(y)] for y in excl}
    tests = "; ".join(TESTS[int(y)]["text"] for y in kept if int(y) in TESTS)
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted(srcs, key=lambda x: int(x[2:])),
         "company": "PG&E Corporation", "exchange": "NYSE", "symbol": "PCG",
         "business_line": v20["business_line"],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s, "eps_basis": basis,
         "eps_rows": {y: hist[int(y)][2] for y in kept},
         "eps_first_excluded": {},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rev_s[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: sh_s[y] for y in keep},
         "shares_note": v20["shares_note"],
         "normalization": ("diluted EPS (PG&E Corporation's measure), at the company's earnings from operations per share (named non-GAAP "
                           "core earnings from the Q4 2019 release) where every item impacting comparability (non-core item) of the year is "
                           "a one-off, to FY2019, each year from the latest filing that prints it (the ACN rule); the ten fiscal years to the "
                           "latest one; GAAP from FY2020, as the non-GAAP core earnings also exclude the amortization of the Wildfire Fund "
                           "contribution, a recurring expense (the EIX 2019 reading): FY2020 and FY2021 GAAP losses, excluded (the MU, NEM "
                           "and EIX rule), their own days out of the P/E window"
                           + ("; FY2022 on GAAP diluted EPS from the latest 10-K that reports each year, each kept by the one-off tests (" + tests + ")"
                              if tests else "")),
         "pe_window_start": "2001-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / total operating revenues ${trev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${trev[0]:,.0f}M",
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": (f"FY{fy % 100:02d} income tax " + ("benefit" if tax[0] < 0 else "provision")
                      + f" ${abs(tax[0]):,.0f}M / pre-tax income ${pti[0]:,.0f}M"),
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash {'provided by' if ocf[0] >= 0 else 'used in'} operating activities ${abs(ocf[0]):,.0f}M " + ("less" if ocf[0] >= 0 else "and") + " capital "
                      f"expenditures ${-capex[0]:,.0f}M (consolidated: the Utility's investment in its rate base above all)"),
         "cash_return_text": ((f"common stock dividends paid ${-divp[0]:,.0f}M in {fy}" if divp[0] else
                               f"no common stock dividends paid in {fy} (suspended from the fourth quarter of 2017)")
                              + (f"; common stock issued ${iss[0]:,.0f}M" if iss[0] else "; no common stock issued")
                              + ", none repurchased (the statement of cash flows)"),
         "groups": [["Electric", round(el[0] / 1000, 3), round((el[0] / el[1] - 1) * 100, 1)],
                    ["Natural gas", round(ga[0] / 1000, 3), round((ga[0] / ga[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (from operations)",
         "kind": "DURABLE",
         "kind_text": "A regulated electric and natural gas utility holding company",
         "why": (f"'{hold}' '{first_risk}' (the FY{fy} 10-K's own words, its first risk factor; no PG&E Corporation 10-K of FY2006-FY{fy} "
                 "uses the word cyclical, so DURABLE, the MU, SO, NEE and EIX rule)"),
         "theme_quotes": {"CLOUD_absent": reads["CLOUD"]},
         "theme_reads": reads,
         "listing_quote": listing,
         "rows": [rel, rga, rtrev, roi, rpti, rtax, reps3, rsh, rocf, rcapex] + ([rdivp] if rdivp else []) + ([riss] if riss else [])}
    if excl:
        v["eps_excluded"] = excl
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rev_s, "shares_sources": sh_s}


carry = CARRY
for fy in (2021, 2022, 2023, 2024, 2025):
    v, carry = vintage(fy, H, carry)
    V.append(v)
    print("vintage", fy, v["eps_normalized"], v.get("eps_excluded", {}).keys(), v["revenue_usd_b"], v["diluted_shares_m"])
f["history_vintages"] = old["history_vintages"] + V

# ── EPS guides: each release to Q2 2025 gives a guidance table with the GAAP range for the year, which includes the estimated non-core
# items (the year's guide: 'gaap_guides', as decided in 2020), and the non-GAAP core range, shown only ('core_guides': it excludes the
# recurring Wildfire Fund amortization); the investor presentation of 2023-11-28 narrows the 2023 ranges and gives the 2024 ones (its
# text layer); from the Q3 2025 release the releases give the core range only, with "PG&E Corporation is unable to provide GAAP
# guidance", recorded as `guide_words` for each year guided, and no GAAP range is given again, so the last GAAP range of 2025 (the Q2
# 2025 release's) stands for 2025 (the UNH 2016 and MMM 2022 reading of an adjusted-only guide) and FY2026 has none ──
GG, CG, NG = [], [], []
SPLIT = r"(?<=\.)\s+(?=[A-Z(])"
for sid, acc, qtr, fy0, qn, rel, nxt, basis in REL:
    p = RP[sid]
    doc = f"{qtr} release"
    paras = [s_.strip() for ln in lines(p) if "|" not in ln and not ln.startswith("•") for s_ in re.split(SPLIT, ln)]
    hdr = [k for k, ln in enumerate(lines(p)) if re.search(r"^PG&E Corporation(’s|'s) (20\d\d)( and 20\d\d)? Earnings Guidance$", ln)]
    if not hdr:
        hd = [ln for ln in lines(p) if re.fullmatch(r"20\d\d( and 20\d\d)? Guidance", ln)]
        assert len(hd) == 1 and qtr >= "Q3 2025" or qtr[-4:] == "2026", (qtr, hd)
        t = joined(p)
        mm = re.search(r"(20\d\d) and (20\d\d) non-GAAP core earnings guidance range of \$(\d\.\d\d) to \$(\d\.\d\d) per share and \$(\d\.\d\d) "
                       r"to \$(\d\.\d\d) per share, respectively", t)
        pairs = []
        if mm:      # two years in one sentence (the Q3 2026 release)
            pairs += [(int(mm.group(1)), float(mm.group(3)), float(mm.group(4))), (int(mm.group(2)), float(mm.group(5)), float(mm.group(6)))]
            t = t.replace(mm.group(0), "")
        pairs += [(int(a), float(b), float(c)) for a, b, c in
                  re.findall(r"(20\d\d) non-GAAP core earnings guidance (?:to the range of|in the range of|range of) \$(\d\.\d\d) to \$(\d\.\d\d)", t)]
        assert len({y for y, *_ in pairs}) == len(pairs), (qtr, pairs)
        assert pairs, qtr
        words = quote(p, Q_NO_GAAP)
        for gy, lo, hi in pairs:
            cq = next(s_ for s_ in paras if str(gy) in s_ and "non-GAAP core earnings guidance" in s_ and f"${lo:.2f} to ${hi:.2f}" in s_)
            CG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": [lo, hi],
                       "quote": quote(p, cq),
                       "basis_note": ("non-GAAP core EPS, which also excludes the amortization of the Wildfire Fund contribution (a recurring "
                                      "expense of each year of the fund's life)")})
            NG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quote": words})
        continue
    a = hdr[0]
    years = [int(y) for y in re.findall(r"20\d\d", lines(p)[a + 1])]
    gv, rg, k1 = row(p, r"Estimated (Earnings|Loss|Earnings \(Loss\)|EPS) on a GAAP basis", start=a)
    cv, rc, k2 = row(p, r"Estimated EPS on a non-GAAP (Core Earnings|core earnings) basis", start=a)
    assert len(gv) == len(cv) == 2 * len(years), (qtr, gv, cv, years)
    names = [re.sub(r"\s*\(\d+\)", "", cells_of(x)[0]).strip() for x in lines(p)[k1 + 1:k2]]
    names = [x for x in names if x and not x.startswith("Estimated Non-Core")]
    assert any(re.search(AMORT, x) for x in names), (qtr, names)
    for j, gy in enumerate(years):
        lo, hi = gv[2 * j], gv[2 * j + 1]
        clo, chi = cv[2 * j], cv[2 * j + 1]
        gq = next(s_ for s_ in paras if re.search(rf"{gy} GAAP earnings guidance", s_) and "PG&E" in s_)
        cq = next(s_ for s_ in paras if re.search(rf"{gy} (non-GAAP )?core earnings", s_) and "$" in s_)
        GG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": [lo, hi],
                   "quote": quote(p, gq),
                   "why": ("GAAP diluted EPS, which includes the year's estimated non-core items (" + ", ".join(names) + "); the company's "
                           "non-GAAP core range also excludes the amortization of the Wildfire Fund contribution, a recurring expense")})
        CG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": [clo, chi],
                   "quote": quote(p, cq),
                   "basis_note": ("non-GAAP core EPS, which also excludes the amortization of the Wildfire Fund contribution (a recurring "
                                  "expense of each year of the fund's life)")})
# the investor presentation of 2023-11-28 (before the open): its Appendix 3 table, high then low, 2024 then 2023, and the core ranges
P_I = path(P_INV, "EX-99.1__ex99-1.rows.txt")
ti = joined(P_I)
mi = re.search(r"Appendix 3: PG&E Corporation's Earnings Guidance 2024 2023 High Low High Low EPS Guidance \$ (\d\.\d\d) ~ \$ (\d\.\d\d) ~ "
               r"\$ (\d\.\d\d) ~ \$ (\d\.\d\d) ~ Estimated EPS on a GAAP basis Estimated Non - Core Items: \(1\) [\d.]+ ~ [\d.]+ ~ [\d.]+ ~ "
               r"[\d.]+ ~ Amortization of Wildfire Fund contribution", ti)
mc = re.search(r"EPS \$0 \$(\d\.\d\d) - \$(\d\.\d\d) Up at least 10% 2023 Lift \$0 \$(\d\.\d\d) - \$(\d\.\d\d) Up at least 10% 2024 Intro "
               r"NON - GAAP CORE EPS", ti)
assert mi and mc
qi, qc = quote(P_I, mi.group(0)), quote(P_I, mc.group(0))
q8k = quote(path(P_INV, "8-K__pcg_8k-11282023.rows.txt"), "On November 28, 2023, PG&E Corporation made available a presentation (the "
            "“Presentation”) narrowing its 2023 non-GAAP core earnings per share guidance range and initiating its 2024 guidance range.")
for gy, lo, hi, clo, chi in ((2023, float(mi.group(4)), float(mi.group(3)), float(mc.group(1)), float(mc.group(2))),
                             (2024, float(mi.group(2)), float(mi.group(1)), float(mc.group(3)), float(mc.group(4)))):
    doc = "investor presentation of 2023-11-28 (8-K Item 7.01)"
    GG.append({"fy": gy, "published": SOURCES[SID_INV]["published"], "source": SID_INV, "doc": doc, "eps_guide": [lo, hi], "quote": qi,
               "why": ("GAAP diluted EPS, which includes the year's estimated non-core items, the amortization of the Wildfire Fund "
                       "contribution first among them; the company's non-GAAP core range also excludes that amortization, a recurring expense")})
    CG.append({"fy": gy, "published": SOURCES[SID_INV]["published"], "source": SID_INV, "doc": doc, "eps_guide": [clo, chi], "quote": qc,
               "basis_note": ("non-GAAP core EPS, which also excludes the amortization of the Wildfire Fund contribution (a recurring "
                              "expense of each year of the fund's life)")})
order = lambda g: (g["published"], g["fy"])
GG.sort(key=order)
CG.sort(key=order)
for g_ in GG:
    print("gaap", g_["fy"], g_["published"], g_["eps_guide"], g_["quote"][:110])
for g_ in CG:
    print("core", g_["fy"], g_["published"], g_["eps_guide"])
for g_ in NG:
    print("words", g_["fy"], g_["published"])
f["gaap_guides"] = old["gaap_guides"] + GG
f["core_guides"] = old["core_guides"] + CG
f["guide_words"] = old["guide_words"] + NG

# ── dividends: none declared to the fourth quarter of 2023 (the releases' statements print no dividend row); the common dividend is
# reinstated at $0.01 a quarter (first stated in a filing by the FY2023 10-K), raised to $0.025 (the 8-K of 2024-12-02) and to $0.05 (the
# FY2025 10-K's dividend table, the declaration of 2025-12-11); the 10-Qs, which may state a declaration first, are not read ──
k23 = path(TENK[2023][1], TENK[2023][2])
d1 = quote(k23, "On November 27, 2023, the Board of Directors of PG&E Corporation declared a quarterly common stock dividend of $0.01 per "
           "share, totaling $21 million, which was paid by January 16, 2024, to holders of record as of December 29, 2023.")
d2 = quote(path(P_DIV, "8-K__d861932d8k.rows.txt"), "On November 29, 2024, PG&E Corporation declared its fourth-quarter 2024 regular cash "
           "dividend of $0.025 per share on PG&E Corporation’s common stock")
k25 = path(TENK[2025][1], TENK[2025][2])
dhdr = quote(k25, "The following table summarizes the dividends on common stock paid or declared by PG&E Corporation and the Utility in 2025:")
d3 = quote(k25, "0.05 | 110 | December 11, 2025 | December 31, 2025 | January 15, 2026")
DIVS = [{"published": SOURCES[TENK[2023][0]]["published"], "quarterly": 0.01, "source": TENK[2023][0],
         "note": f"$0.01 a quarter, $0.04 a year: the FY2023 10-K: '{d1}'"},
        {"published": SOURCES[SID_DIV]["published"], "quarterly": 0.025, "source": SID_DIV,
         "note": f"$0.025 a quarter, $0.10 a year: the 8-K of 2024-12-02: '{d2}'"},
        {"published": SOURCES[TENK[2025][0]]["published"], "quarterly": 0.05, "source": TENK[2025][0],
         "note": f"$0.05 a quarter, $0.20 a year: the FY2025 10-K: '{dhdr}' the row '{d3}' (amount per share, millions, declared, record, paid)"}]
assert old["dividends"][-1]["quarterly"] == 0.0
f["dividends"] = old["dividends"] + DIVS
f["prints"] = old["prints"] + PRINTS
f["eps_notes"] = dict(old["eps_notes"], wildfire_fund_amortization_2022=Q_AMORT, no_gaap_guide_2025=quote(RP[REL[15][0]], Q_NO_GAAP),
                      one_off_tests_2022_2025="; ".join(t["text"] for t in TESTS.values()), presentation_2023=q8k)
f["_doc"] = old["_doc"].replace("and gen_pcg_1821.py (2018-2021)", "gen_pcg_1821.py (2018-2021) and gen_pcg_2226.py (2022-2026)")
assert "gen_pcg_2226.py" in f["_doc"], f["_doc"]

# every earlier fact unchanged
for k_, v_ in old.items():
    if isinstance(v_, list):
        assert f[k_][:len(v_)] == v_, k_
    elif isinstance(v_, dict) and k_ not in ("eps_notes",):
        assert all(f[k_][x] == y for x, y in v_.items()), k_
assert all(f["eps_notes"][x] == y for x, y in old["eps_notes"].items())
for s_ in f["sources"].values():
    assert s_["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "PCG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pcg_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['gaap_guides'])} GAAP guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
