#!/usr/bin/env python3
"""Extend retro/facts/PCG.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pcg.py, gen_pcg_1013.py and gen_pcg_1417.py: each raw figure is read from its own labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every
quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read (and the Q3 2017
release, PC63, for the nine months the Q4 2017 print subtracts). The Q3 2019 release is slide images with a text layer (no table rows):
its figures are read from that text by label and number (`trow`), each matched span asserted word for word. The downloads (keep them
outside the repo, e.g. the session scratchpad), beside the ones the earlier generators list:

    python3 retro/tools/edgar.py index 1004980 <dir>
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 2017-10-30 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/pcg/gen_pcg_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/PCG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pcg_1821.json

--facts-in is the 2008-2017 sheet gen_pcg_1417.py writes (default: retro/facts/PCG.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "PCG 2018-2021". Later ranges append the same way (a gen_pcg_2226.py reading this
sheet), keeping every source id and fact written here.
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 1004980
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PCG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PCG.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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


SOURCES = f["sources"]


def src(sid, acc, title, supports):
    assert sid not in SOURCES
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── the releases and 10-Ks of the range, in date order ──────────────────────────────────────────────────────────────────────────────
# (sid, accession, quarter, fy, q, release day, next print, the EPS measure of the release's reconciliation)
REL = [("PC67", "0001193125-18-037140", "Q4 2017", 2017, 4, "Feb 9", "Q1 print (early May)", "EFO"),
       ("PC69", "0001193125-18-149659", "Q1 2018", 2018, 1, "May 3", "Q2 print (late July or early August)", "EFO"),
       ("PC70", "0001193125-18-226854", "Q2 2018", 2018, 2, "Jul 26", "Q3 print (late October or early November)", "EFO"),
       ("PC71", "0001193125-18-317853", "Q3 2018", 2018, 3, "Nov 5", "Q4 print (mid February)", "EFO"),
       ("PC72", "0001193125-19-055751", "Q4 2018", 2018, 4, "Feb 28", "Q1 print (early May)", "EFO"),
       ("PC74", "0001193125-19-133942", "Q1 2019", 2019, 1, "May 2", "Q2 print (late July or early August)", "EFO"),
       ("PC75", "0001193125-19-217519", "Q2 2019", 2019, 2, "Aug 9", "Q3 print (late October or early November)", "EFO"),
       ("PC76", "0001004980-19-000045", "Q3 2019", 2019, 3, "Nov 7", "Q4 print (February)", "EFO"),
       ("PC77", "0001004980-20-000008", "Q4 2019", 2019, 4, "Feb 18", "Q1 print (early May)", "CORE"),
       ("PC79", "0001004980-20-000025", "Q1 2020", 2020, 1, "May 1", "Q2 print (late July or early August)", "CORE"),
       ("PC80", "0001004980-20-000047", "Q2 2020", 2020, 2, "Jul 30", "Q3 print (late October or early November)", "GAAP"),
       ("PC81", "0001004980-20-000057", "Q3 2020", 2020, 3, "Oct 29", "Q4 print (February)", "GAAP"),
       ("PC82", "0001004980-21-000005", "Q4 2020", 2020, 4, "Feb 25", "Q1 print (late April or early May)", "GAAP"),
       ("PC84", "0001004980-21-000011", "Q1 2021", 2021, 1, "Apr 29", "Q2 print (late July)", "GAAP"),
       ("PC85", "0001004980-21-000030", "Q2 2021", 2021, 2, "Jul 29", "Q3 print (late October or early November)", "GAAP"),
       ("PC86", "0001004980-21-000038", "Q3 2021", 2021, 3, "Nov 1", "Q4 print (February)", "GAAP")]
TENK = {2017: ("PC68", "0001004980-18-000003", "10-K__form10k.rows.txt"),
        2018: ("PC73", "0001004980-19-000004", "10-K__pge-123118x10k.rows.txt"),
        2019: ("PC78", "0001004980-20-000009", "10-K__pcg-20191231.rows.txt"),
        2020: ("PC83", "0001004980-21-000007", "10-K__pcg-20201231.rows.txt")}
for sid, acc, qtr, fy, qn, rel, nxt, basis in REL:
    src(sid, acc, f"PG&E Corporation {qtr} results (8-K exhibit 99.1)",
        f"the {qtr} print, its EPS guidance or no-guidance words and its items impacting comparability (non-core items)")
    if qn == 4:
        tsid, tacc, _ = TENK[fy]
        src(tsid, tacc, f"PG&E Corporation FY{fy} 10-K (combined with Pacific Gas and Electric Company)", f"history vintage FY{fy}; the 'why'")
# every release came before the open; a Q4 release's 10-K is public by the first weekly date after it, so no Q4 print extends a vintage
for sid, acc, qtr, fy, qn, rel, nxt, basis in REL:
    assert "before the open" in SOURCES[sid]["filed"], (qtr, SOURCES[sid]["filed"])
    if qn == 4:
        nxt_day = min(d for d in TDAYS if d > SOURCES[sid]["published"])
        assert SOURCES[TENK[fy][0]]["published"] <= nxt_day, (qtr, "a Q4 print ahead of its 10-K: encode fy_actual")
rel_path = lambda acc: sorted(glob.glob(os.path.join(SP, "*", acc, "EX-99.*1_*.rows.txt")))[0]
RP = {sid: rel_path(acc) for sid, acc, *_ in REL}
RP["PC63"] = rel_path("0001193125-17-330329")
TEXT_LAYER = {"PC76"}     # the Q3 2019 release: slide images with a text layer
ST = r"(?i)^(PG&E CORPORATION )?(\(DEBTOR-IN-POSSESSION\) )?(Condensed )?Consolidated Statements of Income( \| \(Unaudited\))?$"
CO = r"(PG&E Corporation(’s|'s)? )?"
EFO_C = CO + r"(Non- ?GAAP )?(Earnings ?from ?Operations|Core Earnings) \(\d+\)"
GAAP_C = CO + r"(Earnings|Loss|Earnings \(Loss\)) on a GAAP basis"
REC_C = r"^Reconciliation of PG&E Corporation"
REC_U = r"^Reconciliation of Pacific Gas and Electric Company"

# ── why the company's earnings from operations (non-GAAP core earnings from Q4 2019) stand to 2019, and GAAP from the Q2 2020 release:
# every item impacting comparability of 2017-2019 is a one-off the company lists, read as decided in 2008-2017: the 2017 and 2018 wildfires'
# third-party claims, clean-up, legal and insurance items (the Butte fire's and the San Bruno accident's reading), the 2015 Butte fire, the
# pipeline rights-of-way work and the natural gas matters, fines and penalties, the Diablo Canyon disallowance, the GT&S revenue timing and
# capital disallowances, the derivative litigation settlement, the Tax Cuts and Jobs Act's transition charge, prior years' insurance premium
# recoveries, the enhanced and accelerated electric asset inspections (incremental work after the Camp fire, as 2009's accelerated gas system
# work was read), the Locate and Mark fine, the wildfire OII settlement, the PSPS customer bill credit and the Chapter 11 costs (as the
# 2001-2004 bankruptcy costs were read); from the Q2 2020 release the non-core items also hold the amortization of the Wildfire Fund
# contribution, an expense of every year of the fund's life, which recurs (the EIX 2019 reading), so from that release GAAP stands ──
Q_EFO17 = quote(RP["PC67"], "PG&E Corporation discloses historical financial results based on “earnings from operations,” which is a non-GAAP "
                "financial measure, in order to provide a measure that allows investors to compare the underlying financial performance of the "
                "business from one period to another, exclusive of items impacting comparability.")
Q_CORE = quote(RP["PC77"], "Beginning with the quarter and full year periods ended December 31, 2019, PG&E Corporation and the Utility changed "
               "the name of their principal non-GAAP earnings metric from \"non-GAAP earnings from operations\" to \"non-GAAP core earnings\" in "
               "order to align more closely with the terminology used by their industry peers.")
Q_INSPECT = quote(RP["PC77"], "for incremental operating expenses related to enhanced and accelerated inspections of electric transmission and "
                  "distribution assets, and resulting repairs that are not probable of recovery.")
Q_WF_AMORT = quote(RP["PC82"], "Amortization of wildfire fund contribution (2)")
Q_WF_GUIDE = quote(RP["PC80"], "PG&E is updating 2020 non-core items guidance of approximately $3.3 billion for after-tax for bankruptcy and legal "
                   "costs, the amortization of wildfire insurance fund contributions, Kincade fire-related costs, investigation remedies and "
                   "delayed cost recovery, partially offset by the 2011 GT&S capital audit.")
Q_NO_GUIDE_20 = quote(RP["PC77"], "PG&E Corporation is not providing guidance for 2020 GAAP earnings and non-GAAP core earnings.")
# the Q1 2020 8-K/A: the original release's statement had two extraneous columns (the third and fourth); the first two are read and equal
# the revised statement's
P_Q1A = rel_path("0000950157-20-000567")
Q_Q1A = quote(path("0000950157-20-000567", "8-K_A__form8k-a.rows.txt"),
              "This Current Report on Form 8-K/A is being filed for the purpose of amending Item 9.01 of the Original Form 8-K to attach a "
              "revised press release which removes these extraneous third and fourth columns from the Condensed Consolidated Statements of "
              "Income.")

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
NINE, YEAR, ITEMS = {}, {}, {}


def stmt(p, ncols=None):
    k0 = anchor_at(p, ST, r"\(in millions|\(Unaudited\)|^Year ended|^Three Months", 4)
    el, rel_, _ = row(p, "Electric", start=k0, n=ncols)
    rev, rrev, _ = row(p, "Total operating revenues", start=k0, n=ncols)
    oi, roi, _ = row(p, r"Operating (Income|Loss|Income \(Loss\))", start=k0, n=ncols)
    pti, rpti, _ = row(p, r"(Income|Loss|Income \(Loss\)) Before Income Taxes", start=k0, n=ncols)
    tx, rtx, _ = row(p, r"Income tax .*", start=k0, n=ncols)
    eg, reg, ke = row(p, r"Net (Earnings|Income|Loss|Earnings \(Loss\)|Income \(Loss\)) Per Common Share, Diluted", start=k0, n=ncols)
    sh, rsh, _ = row(p, "Weighted Average Common Shares Outstanding, Diluted", start=k0, n=ncols)
    try:            # most statements of the range print no dividend row
        dv, rdv, kd = row(p, "Dividends Declared Per Common Share", start=k0, stop=ke + 3)
    except AssertionError:
        dv, rdv = None, None
    return (el, rev, oi, pti, dv, eg, sh, tx), (rel_, rrev, roi, rpti, rdv, reg, rsh, rtx)


def stmt_text(p):
    """The Q3 2019 release's statement of income, from its text layer (three months 2019, 2018; nine months 2019, 2018)."""
    a = "CONDENSED CONSOLIDATED STATEMENTS OF INCOME"
    el, rel_ = trow(p, r"Electric", 4, after=a)
    rev, rrev = trow(p, r"Total operating revenues", 4, after=a)
    oi, roi = trow(p, r"Operating Income \(Loss\)", 4, after=a)
    pti, rpti = trow(p, r"Income \(Loss\) Before Income Taxes", 4, after=a)
    tx, rtx = trow(p, r"Income tax provision \(benefit\)", 4, after=a)
    eg, reg = trow(p, r"Net Income \(Loss\) Per Common Share, Diluted", 4, after=a)
    sh, rsh = trow(p, r"Weighted Average Common Shares Outstanding, Diluted", 4, after=a)
    return (el, rev, oi, pti, None, eg, sh, tx), (rel_, rrev, roi, rpti, None, reg, rsh, rtx)


def recon(p, qn):
    """PG&E Corporation's earnings from operations (core earnings) row, its GAAP row and the items of the period (labels of the rows
    between them whose cells are as many as theirs; a label split over two lines is joined)."""
    k = next(i for i, ln in enumerate(lines(p)) if re.search(REC_C, ln))
    ce, rce, ke = row(p, EFO_C, start=k)
    ga, rga, kg = row(p, GAAP_C, start=k)
    assert abs(ke - kg) < 25, (p, ke, kg)
    lab, lab_y = [], []
    ls = lines(p)
    for i in range(min(ke, kg) + 1, max(ke, kg)):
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
        if qn == 4 and v[4]:
            lab_y.append(name)
    assert not any(re.search(REC_U, ln) for ln in ls), (p, "a Utility reconciliation: read it")
    return ce, rce, ga, rga, lab, lab_y


def recon_text(p):
    """The Q3 2019 release's reconciliation, from its text layer."""
    a = "Reconciliation of PG&E Corporation"
    ga, rga = trow(p, r"PG&E Corporation’s Earnings \(Loss\) on a GAAP basis", 8, after=a)
    ce, rce = trow(p, r"PG&E Corporation’s Non-GAAP Earnings from Operations \(11\)", 8, after=a)
    t = joined(p)
    seg = t[t.index("Items Impacting Comparability: (1)", t.index(a)):t.index(rce)]
    lab = []
    for mm in re.finditer(r"([A-Z0-9][A-Za-z0-9&,\-’ ]*?) \((\d+)\) ((?:" + TOK + r" ){7}" + TOK + r")", seg):
        v = [num(x) for x in re.findall(r"\(?\d[\d,]*(?:\.\d+)?\)?|—", mm.group(3))]
        if v[0]:
            lab.append(mm.group(1).strip())
    assert not re.search(r"Reconciliation of Pacific Gas and Electric Company", t), (p, "a Utility reconciliation: read it")
    return ce, rce, ga, rga, lab, []


v63, r63 = stmt(RP["PC63"])
NINE[2017] = {"el": v63[0][2:4], "rev": v63[1][2:4], "oi": v63[2][2:4], "pti": v63[3][2:4], "dv": v63[4][2:4] if v63[4] else None,
              "sid": "PC63"}
assert NINE[2017]["rev"][0] > 12000, NINE[2017]
PRINTS = []
BASIS_NAME = {"EFO": "earnings from operations", "CORE": "non-GAAP core earnings", "GAAP": "GAAP"}
for sid, acc, qtr, fy, qn, rel, nxt, basis in REL:
    p = RP[sid]
    if sid in TEXT_LAYER:
        (el, rev, oi, pti, dv, eg, sh, tx), (rel_, rrev, roi, rpti, rdv, reg, rsh, rtx) = stmt_text(p)
        ce, rce, ga, rga, lab, lab_y = recon_text(p)
    else:
        nc = 4 if qtr == "Q1 2020" else None
        (el, rev, oi, pti, dv, eg, sh, tx), (rel_, rrev, roi, rpti, rdv, reg, rsh, rtx) = stmt(p, nc)
        ce, rce, ga, rga, lab, lab_y = recon(p, qn)
    if qtr == "Q1 2020":       # the 8-K/A's revised statement: the first two columns, unchanged
        (el2, rev2, oi2, pti2, _, eg2, sh2, _), _ = stmt(P_Q1A)
        assert (el2, rev2, oi2, pti2, eg2, sh2) == (el[:2], rev[:2], oi[:2], pti[:2], eg[:2], sh[:2]), "the Q1 2020 8-K/A's statement"
    ITEMS[sid], ITEMS[sid + "y"] = lab, lab_y
    assert (basis == "GAAP") == any(re.search(r"(?i)amortization of wildfire fund contribution", x) for x in lab + lab_y), (qtr, basis, lab)
    fig = None
    if qn == 3:      # the nine months, for the next Q4
        NINE[fy] = {"el": el[2:4], "rev": rev[2:4], "oi": oi[2:4], "pti": pti[2:4], "dv": dv[2:4] if dv else None, "sid": sid}
    if qn == 4:
        YEAR[fy] = {"el": el, "rev": rev, "oi": oi, "pti": pti, "eg": eg, "sh": sh, "tx": tx, "sid": sid,
                    "rows": [rel_, rrev, roi, rpti, reg, rsh, rtx]}
        n9 = NINE[fy]
        q = lambda yv, nv: [yv[0] - nv[0], yv[1] - nv[1]]
        el, rev, oi, pti = q(el, n9["el"]), q(rev, n9["rev"]), q(oi, n9["oi"]), q(pti, n9["pti"])
        dv = None if (dv is None or n9["dv"] is None) else q(dv, n9["dv"])
        nine_q = next((r_[2] for r_ in REL if r_[0] == n9["sid"]), "Q3 2017")
        fig = f"the fourth quarter is the year less the {nine_q} release's nine months"
        sh_basis = "diluted, the year's (the release prints no fourth-quarter count)"
    else:
        sh_basis = "diluted"
    # the quarter's EPS: the reconciliation's earnings from operations (core earnings) per share where every item of the quarter is a
    # one-off; from the Q2 2020 release the GAAP row (its non-core items hold the recurring Wildfire Fund amortization)
    src_row, rows_e = (ga, rga) if basis == "GAAP" else (ce, rce)
    e_q, e_q0 = src_row[2], src_row[3]
    dq = None if dv is None else round(dv[0], 3)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "elec_m": el[0], "elec_prior_m": el[1], "oi_m": oi[0], "oi_prior_m": oi[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "util_m": None, "util_prior_m": None, "eps_q": e_q, "eps_q_prior": e_q0,
           "eps_gaap_q": None if qn == 4 else eg[0], "eps_gaap_q_prior": None if qn == 4 else eg[1], "dil_sh_m": sh[0],
           "dividend_q": dq}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    word = "non-core items" if basis != "EFO" else "items impacting comparability"
    items_txt = (f"; {word} excluded from {'non-GAAP core earnings' if basis != 'EFO' else 'earnings from operations'}: " + ", ".join(lab)
                 if lab else f"; no {word[:-1]}")
    if basis == "GAAP":
        eps_note = (f"GAAP net {usd(e_q)} vs {usd(e_q0)} (non-GAAP core earnings {usd(ce[2])} vs {usd(ce[3])}, which exclude the "
                    "amortization of the Wildfire Fund contribution, a recurring expense, so GAAP is used)" + items_txt)
    else:
        eps_note = (f"{'from operations' if basis == 'EFO' else 'non-GAAP core earnings'} {usd(e_q)} vs {usd(e_q0)}"
                    + (f" (GAAP net {usd(eg[0])} vs {usd(eg[1])})" if qn != 4 else f" (the year's GAAP net {usd(eg[0])} vs {usd(eg[1])})")
                    + items_txt)
    div_note = ("the release's statement of income prints no dividend row (dividends suspended from the fourth quarter of 2017)" if dq is None
                else f"dividends declared {usd(dq)} a share in the quarter (suspended from the fourth quarter of 2017)")
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"],
        "raw": raw, "rows": {"electric": rel_, "revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv,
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
        "next_print": nxt, "source_title": f"PG&E Corporation {qtr} results (8-K exhibit 99.1"
                                           + (", slide images with a text layer)" if sid in TEXT_LAYER else ")")}
    if fig:
        pr["figures_source"] = fig
        pr["figures_sources"] = [NINE[fy]["sid"]]
    PRINTS.append(pr)
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["eps_basis"], p_["eps_q"], p_["eps_q_prior"], p_["sales_pct"], p_["elec_pct"], p_["opm_bp"],
          p_["diluted_shares_m"], p_["raw"]["dividend_q"], ITEMS[p_["source"]])

# ── the history vintages FY2017-FY2020: the ten fiscal years to the latest one, at the company's earnings from operations (non-GAAP core
# earnings for 2019) from the latest Q4 release that prints it; FY2020 GAAP, a loss, excluded as the latest year (the MU, NEM and EIX
# encoding); GAAP EPS and revenue from each 10-K's five-year selected data (FY2020: no Item 6, its statement's three years), diluted shares
# from its three-year statement of income, earlier years carried ──
v16 = old["history_vintages"][-1]
assert v16["fy_label"] == "FY16"
SEL = r"^ITEM 6\. SELECTED FINANCIAL DATA$"
STMT = r"^CONSOLIDATED STATEMENTS OF INCOME$"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
RISK = r"^Risks Related to"
H = {int(y): (v16["eps_normalized"][y], v16["eps_sources"][y], v16["eps_rows"][y], v16["eps_basis"][y]) for y in v16["eps_normalized"]}
CARRY = {"eps_gaap": dict(v16["eps_gaap"]), "revenue": dict(v16["revenue_usd_b"]), "shares": dict(v16["diluted_shares_m"]),
         "revenue_sources": dict(v16["revenue_sources"]), "shares_sources": dict(v16["shares_sources"])}
V = []
NO_RESERVES = r"proved reserves|oil and gas reserves|oil and natural gas reserves|natural gas reserves|coal reserves|refinery|refineries"
EXCLUDED = {}


def vintage(fy, hist, carried):
    sid, acc, tenk = TENK[fy]
    k = path(acc, tenk)
    yrs5 = list(range(fy, fy - 5, -1))
    if fy < 2020:
        ksel = anchor_at(k, SEL, r"^\(in millions, except per share amounts\)", 2, start=200)
        rev5, rrev, _ = row(k, "Operating revenues", start=ksel)
        cont5, rcont, _ = row(k, r"Net earnings( \(loss\))? per common share, diluted", start=ksel)
        assert len(rev5) == len(cont5) == 5, (fy, rev5, cont5)
    kst = anchor_at(k, STMT, r"^\(in millions, except per share amounts\)", 3, start=200)
    el, rel, _ = row(k, "Electric", start=kst)
    ga, rga, _ = row(k, "Natural gas", start=kst)
    trev, rtrev, _ = row(k, "Total operating revenues", start=kst)
    oi, roi, _ = row(k, r"Operating Income( \(Loss\))?", start=kst)
    pti, rpti, _ = row(k, r"(Income|Income \(Loss\)|Loss) Before Income Taxes", start=kst)
    tax, rtax, _ = row(k, r"Income tax (\(benefit\) )?provision( \(benefit\))?", start=kst)
    eps3, reps3, _ = row(k, r"Net (Earnings|Earnings \(Loss\)|Income \(Loss\)|Loss) Per Common Share, Diluted", start=kst)
    sh, rsh, _ = row(k, r"Weighted Average Common Shares Outstanding, Diluted", start=kst)
    assert re.search(r"(?i)PG&E Corporation", " ".join(lines(k)[kst - 3:kst])), (fy, "PG&E Corporation's own statement")
    kcf = anchor_at(k, CFS, r"^\(in millions\)", 3, start=kst)
    ocf, rocf, _ = row(k, r"Net cash provided by( \(used in\))? operating activities", start=kcf)
    capex, rcapex, _ = row(k, "Capital expenditures", start=kcf)
    kfin = next(i for i in range(kcf, len(lines(k))) if lines(k)[i].startswith("Net cash provided by financing activities"))
    try:             # the FY2020 statement prints no dividend row (none paid in 2018-2020)
        divp, rdivp, _ = row(k, r"Common stock dividends paid( \(\d\))?", start=kcf, stop=kfin)
    except AssertionError:
        assert fy == 2020, fy
        divp, rdivp = [0.0], None
    iss, riss, _ = row(k, "Common stock issued", start=kcf)
    kcf_end = kcf + 80
    assert not [ln for ln in lines(k)[kcf:kcf_end] if ln.startswith("Common stock repurchased")], (fy, "a repurchase row: encode it")
    if fy < 2020:
        assert trev[0] == rev5[0], (fy, "the statement's revenue equals the selected data's")
        assert eps3[0] == cont5[0], (fy, "the statement's diluted EPS equals the selected data's")
    else:
        assert quote(k, "ITEM 6. SELECTED FINANCIAL DATA Not applicable.")
    hold = quote(k, next(mm.group(0) for mm in [re.search(r"PG&E Corporation, incorporated in California in 1995, is a holding company[^.]*\.",
                                                           joined(k))]))
    kr = [i for i, ln in enumerate(lines(k)) if re.search(RISK, ln)][0]
    first_risk = quote(k, re.split(r"(?<=\.)\s+(?=[A-Z(])", lines(k)[kr + 1].strip())[0])
    listing = quote(k, next(mm.group(0) for mm in [re.search(r"PG&E Corporation common stock is listed on [^.]*\.", joined(k))]))
    text = joined(k).lower()
    assert "cyclical" not in text, (fy, "a 10-K that says cyclical")
    for w in ("e-commerce", "ecommerce", "streaming", "crypto", "blockchain"):
        assert w not in text, (fy, w, "read the theme on its words")
    assert not re.search(NO_RESERVES, text), (fy, "reserves or a refinery: read ENERGY_TRANSITION on its words")
    cloud = re.findall(r"[^.]*cloud[^.]*", joined(k), flags=re.I)
    if cloud:        # the FY2018-FY2020 10-Ks: the accounting standard on cloud computing arrangements only
        std = quote(k, next(mm.group(0) for mm in [re.search(r"Customer(’|')s Accounting for Implementation Costs Incurred in a Cloud "
                                                             r"Computing Arrangement that is a Service Contract", joined(k))]))
        assert all("Cloud Computing Arrangement" in c for c in cloud), (fy, cloud)
        cloud_read = (f"the FY{fy} 10-K names the cloud only in an accounting standard ('{std}'), a cost PG&E Corporation accounts for, "
                      "not a market it serves")
    else:
        cloud_read = f"the FY{fy} 10-K does not contain the word cloud"
    ev = quote(k, ("The CPUC also authorized development of two new, five-year programs aimed at accelerating widespread electric vehicle "
                   "adoption and combating climate change.") if fy >= 2018 else
               "the development of a state-wide electric vehicle charging infrastructure")
    reads = {"CLOUD": cloud_read,
             "ECOMMERCE": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "STREAMING": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "ENERGY_TRANSITION": (f"PG&E Corporation holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names none): it buys "
                                   "the natural gas and electricity it delivers through regulated rates"),
             "EV": (f"the FY{fy} 10-K names electric vehicles as load the Utility serves and charging it builds ('{ev}'): battery-electric "
                    "vehicles add to an electric utility's sales rather than displace it"),
             "CRYPTO": f"the FY{fy} 10-K does not contain the words crypto or blockchain"}
    gaap = dict(carried["eps_gaap"])
    revs = dict(carried["revenue"])
    shs = dict(carried["shares"])
    rev_s = dict(carried["revenue_sources"])
    sh_s = dict(carried["shares_sources"])
    if fy < 2020:
        for i, y in enumerate(yrs5):
            gaap[str(y)] = cont5[i]
            revs[str(y)] = round(rev5[i] / 1000, 4)
            rev_s[str(y)] = sid
    else:            # no Item 6: the statement of income's three years
        for i, y in enumerate(yrs5[:3]):
            gaap[str(y)] = eps3[i]
            revs[str(y)] = round(trev[i] / 1000, 4)
            rev_s[str(y)] = sid
    for i, y in enumerate(yrs5[:3]):
        shs[str(y)] = sh[i]
        sh_s[str(y)] = sid
    keep = [str(y) for y in range(fy - 9, fy + 1)]            # the ten fiscal years to the latest one
    kept = [y for y in keep if int(y) in hist]
    excl = {y: EXCLUDED[int(y)] for y in keep if int(y) in EXCLUDED}
    assert sorted(kept + list(excl)) == keep, (fy, kept, excl)
    eps_n = {y: hist[int(y)][0] for y in kept}
    eps_s = {y: hist[int(y)][1] for y in kept}
    basis = {y: hist[int(y)][3] for y in kept}
    assert set(basis.values()) <= {"EFO", "CORE"}, (fy, basis)
    srcs = {sid} | set(eps_s.values()) | {rev_s[y] for y in keep} | {sh_s[y] for y in keep} | {EXCL_SRC[int(y)] for y in excl}
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted(srcs, key=lambda x: int(x[2:])),
         "company": "PG&E Corporation", "exchange": "NYSE", "symbol": "PCG",
         "business_line": v16["business_line"],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s, "eps_basis": basis,
         "eps_rows": {y: hist[int(y)][2] for y in kept},
         "eps_first_excluded": {},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rev_s[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: sh_s[y] for y in keep},
         "shares_note": v16["shares_note"],
         "normalization": ("diluted EPS (PG&E Corporation's measure), at the company's earnings from operations per share"
                           + (" (named non-GAAP core earnings from the Q4 2019 release)" if fy >= 2019 else "")
                           + " where every item impacting comparability" + (" (non-core item)" if fy >= 2019 else "")
                           + " of the year is a one-off, each year from the latest filing that prints it (the ACN rule); the ten fiscal "
                           "years to the latest one"
                           + ("; FY2020 GAAP, as its non-GAAP core earnings also exclude the amortization of the Wildfire Fund contribution, a "
                              "recurring expense (the EIX 2019 reading): a loss, excluded as the latest year (the MU, NEM and EIX rule), its "
                              "own days out of the P/E window" if excl else "")),
         "pe_window_start": "2001-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating {'loss' if oi[0] < 0 else 'income'} ${abs(oi[0]):,.0f}M / total operating "
                                    f"revenues ${trev[0]:,.0f}M (the statement of income)").replace("$-", "$"),
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} {'loss' if pti[0] < 0 else 'income'} before income taxes ${abs(pti[0]):,.0f}M / revenues "
                               f"${trev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": (f"FY{fy % 100:02d} income tax " + ("benefit" if tax[0] < 0 else "provision")
                      + f" ${abs(tax[0]):,.0f}M / pre-tax {'loss' if pti[0] < 0 else 'income'} ${abs(pti[0]):,.0f}M"),
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash {'provided by' if ocf[0] >= 0 else 'used in'} operating activities ${abs(ocf[0]):,.0f}M " + ("less" if ocf[0] >= 0 else "and") + " capital "
                      f"expenditures ${-capex[0]:,.0f}M (consolidated: the Utility's investment in its rate base above all"
                      + ("; 2020's operating cash flow holds the wildfire claims paid under the Plan of Reorganization)" if fy == 2020 else ")")),
         "cash_return_text": ((f"common stock dividends paid ${-divp[0]:,.0f}M" if divp[0] else "no common stock dividends paid") + f" in {fy} (suspended from the fourth quarter of 2017); common stock "
                              f"issued ${iss[0]:,.0f}M, none repurchased (the statement of cash flows)"),
         "groups": [["Electric", round(el[0] / 1000, 3), round((el[0] / el[1] - 1) * 100, 1)],
                    ["Natural gas", round(ga[0] / 1000, 3), round((ga[0] / ga[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (from operations)",
         "kind": "DURABLE",
         "kind_text": "A regulated electric and natural gas utility holding company",
         "why": (f"'{hold}' '{first_risk}' (the FY{fy} 10-K's own words, its first risk factor; no PG&E Corporation 10-K of FY2006-FY{fy} "
                 "uses the word cyclical, so DURABLE, the MU, SO, NEE and EIX rule)"),
         "theme_quotes": {"CLOUD_absent": cloud_read},
         "theme_reads": reads,
         "listing_quote": listing,
         "rows": ([rrev, rcont] if fy < 2020 else []) + [rel, rga, rtrev, roi, rpti, rtax, reps3, rsh, rocf, rcapex] + ([rdivp] if rdivp else []) + [riss]}
    if excl:
        v["eps_excluded"] = excl
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rev_s, "shares_sources": sh_s}


EXCL_SRC = {}
carry = CARRY
for fy in (2017, 2018, 2019, 2020):
    rsid = next(r_[0] for r_ in REL if r_[3] == fy and r_[4] == 4)
    basis = next(r_[7] for r_ in REL if r_[3] == fy and r_[4] == 4)
    p = RP[rsid]
    k = next(i for i, ln in enumerate(lines(p)) if re.search(REC_C, ln))
    ce, rce, _ = row(p, EFO_C, start=k)
    ga, rga, _ = row(p, GAAP_C, start=k)
    assert H[fy - 1][0] == ce[7], (fy, "the prior year's earnings from operations (core earnings) as the earlier release printed it")
    if basis == "GAAP":      # FY2020: GAAP, a loss: excluded
        assert ga[6] < 0, (fy, ga)
        EXCLUDED[fy] = (f"GAAP diluted EPS {usd(ga[6])} (the {rsid} Q4 {fy} release; its non-GAAP core earnings of {usd(ce[6])} also exclude "
                        "the amortization of the Wildfire Fund contribution, a recurring expense): a loss, excluded as the latest year")
        EXCL_SRC[fy] = rsid
    else:
        H[fy] = (ce[6], rsid, rce, basis)
    v, carry = vintage(fy, H, carry)
    V.append(v)
    print("vintage", fy, v["eps_normalized"], v.get("eps_excluded"), v["eps_gaap"], v["revenue_usd_b"], v["diluted_shares_m"])
assert {y: V[-1]["eps_normalized"][y] for y in ("2017", "2018", "2019")} == {"2017": 3.68, "2018": 4.00, "2019": 3.93}
assert list(V[-1]["eps_excluded"]) == ["2020"]
f["history_vintages"] = old["history_vintages"] + V

# ── EPS guides: no range for 2018, 2019 or 2020 until the Q2 2020 release (the releases say so in words, recorded as `guide_words`);
# from the Q2 2020 release each release's guidance table gives the GAAP range for the year, which includes the non-core items (a full-year
# estimate, used as the year's guide: the SPGI 2017, SYK and UNH rule where the company's adjusted range removes recurring items; a range
# whose midpoint is a loss has no P/E, the LLY 2008 rule), and the non-GAAP core range, shown only (it excludes the recurring Wildfire Fund
# amortization) ──
NG, GG, CG = [], [], []
for sid, acc, qtr, fy0, qn, rel, nxt, basis in REL:
    p = RP[sid]
    t = joined(p)
    nog = re.findall(r"(?:At this time, )?PG&E Corporation is not providing (?:at this time )?guidance for (20\d\d) GAAP earnings (?:and|or) "
                     r"non- ?GAAP (?:earnings from operations|core earnings)[^.]*\.", t)
    if nog:
        mm = re.search(r"(?:At this time, )?PG&E Corporation is not providing (?:at this time )?guidance for (20\d\d) GAAP earnings (?:and|or) "
                       r"non- ?GAAP (?:earnings from operations|core earnings)[^.]*\.", t)
        NG.append({"fy": int(mm.group(1)), "published": SOURCES[sid]["published"], "source": sid, "doc": f"{qtr} release",
                   "quote": quote(p, mm.group(0))})
        continue
    hdr = [k for k, ln in enumerate(lines(p)) if re.search(r"^PG&E Corporation(’s|'s) (20\d\d)( and 20\d\d)? Earnings Guidance$", ln)]
    assert hdr, (qtr, "a release with neither no-guidance words nor a guidance table")
    a = hdr[0]
    years = [int(y) for y in re.findall(r"20\d\d", lines(p)[a + 1])]
    gv, rg, k1 = row(p, r"Estimated (Earnings|Loss|Earnings \(Loss\)) on a GAAP basis", start=a)
    cv, rc, k2 = row(p, r"Estimated EPS on a non-GAAP Core Earnings basis", start=a)
    assert len(gv) == len(cv) == 2 * len(years), (qtr, gv, cv, years)
    names = [re.sub(r"\s*\(\d+\)", "", cells_of(x)[0]).strip() for x in lines(p)[k1 + 1:k2]]
    names = [x for x in names if x and not x.startswith("Estimated Non-Core")]
    assert any(re.search(r"(?i)amortization of wildfire fund contribution", x) for x in names), (qtr, names)
    paras = [ln for ln in lines(p) if "|" not in ln]
    for j, gy in enumerate(years):
        lo, hi = gv[2 * j], gv[2 * j + 1]
        clo, chi = cv[2 * j], cv[2 * j + 1]
        gq = next(s_ for ln in paras for s_ in re.split(r"(?<=\.)\s+(?=[A-Z(])", ln)
                  if re.search(rf"{gy} (guidance for consolidated GAAP|GAAP (earnings|loss) guidance)", s_) and "PG&E" in s_)
        cq = next(s_ for ln in paras for s_ in re.split(r"(?<=\.)\s+(?=[A-Z(])", ln)
                  if re.search(rf"guidance range for projected {gy} (non-GAAP )?core earnings", s_))
        doc = f"{qtr} release"
        GG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": [lo, hi],
                   "quote": quote(p, gq.strip()),
                   "why": ("GAAP diluted EPS, which includes the year's estimated non-core items (" + ", ".join(names) + "); the company's "
                           "non-GAAP core range also excludes the amortization of the Wildfire Fund contribution, a recurring expense")})
        CG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": [clo, chi],
                   "quote": quote(p, cq.strip()),
                   "basis_note": ("non-GAAP core EPS, which also excludes the amortization of the Wildfire Fund contribution (a recurring "
                                  "expense of each year of the fund's life)")})
for g_ in NG:
    print("words", g_["fy"], g_["published"], g_["quote"][:160])
for g_ in GG:
    print("gaap", g_["fy"], g_["published"], g_["eps_guide"], g_["quote"][:150])
for g_ in CG:
    print("core", g_["fy"], g_["published"], g_["eps_guide"])
assert [(g_["fy"], g_["source"]) for g_ in NG] == [(2018, "PC67"), (2018, "PC69"), (2018, "PC70"), (2018, "PC71"), (2019, "PC72"),
                                                   (2019, "PC74"), (2019, "PC75"), (2019, "PC76"), (2020, "PC77"), (2020, "PC79")], NG
assert [(g_["fy"], g_["eps_guide"]) for g_ in GG] == [(2020, [-1.05, -0.99]), (2021, [0.17, 0.29]), (2020, [-1.06, -1.00]),
                                                      (2021, [0.14, 0.26]), (2021, [-0.52, -0.38]), (2021, [0.07, 0.21]),
                                                      (2021, [0.01, 0.15]), (2021, [-0.12, 0.07])], GG
assert {tuple(g_["eps_guide"]) for g_ in CG} == {(1.60, 1.63), (0.95, 1.05)}, CG
f["guide_words"] = old["guide_words"] + NG
f["gaap_guides"] = GG
f["core_guides"] = CG

# ── dividends: none declared in the range (suspended by the 8-K of 2017-12-20; every statement that prints the row shows none) ──
for p_ in PRINTS:
    d_ = p_["raw"]["dividend_q"]
    assert d_ in (None, 0.0), (p_["quarter"], d_)
assert old["dividends"][-1]["quarterly"] == 0.0
f["prints"] = old["prints"] + PRINTS
f["eps_notes"] = dict(old["eps_notes"], efo_definition_2017=Q_EFO17, core_rename_2019=Q_CORE, inspections_2019=Q_INSPECT,
                      wildfire_fund_amortization_2020=Q_WF_AMORT, wildfire_fund_guide_2020=Q_WF_GUIDE, no_guide_2020=Q_NO_GUIDE_20,
                      q1_2020_8ka=Q_Q1A)
f["_doc"] = old["_doc"].replace("and gen_pcg_1417.py (2014-2017)", "gen_pcg_1417.py (2014-2017) and gen_pcg_1821.py (2018-2021)")
assert "gen_pcg_1821.py" in f["_doc"], f["_doc"]

# every earlier fact unchanged
for k_, v_ in old.items():
    if isinstance(v_, list):
        assert f[k_][:len(v_)] == v_, k_
    elif isinstance(v_, dict) and k_ not in ("eps_notes",):
        assert all(f[k_][x] == y for x, y in v_.items()), k_
for s_ in f["sources"].values():
    assert s_["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "PCG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pcg_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['gaap_guides'])} GAAP guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
