#!/usr/bin/env python3
"""Extend retro/facts/AEP.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_aep.py, gen_aep_1013.py, gen_aep_1417.py and gen_aep_1821.py: only the parent's consolidated figures
and per-share data are read from the combined filings (each table asserted directly under the "AMERICAN ELECTRIC POWER COMPANY, INC. AND
SUBSIDIARY COMPANIES" heading); each raw figure is read from its own labelled row (the row text is kept in the fact and written to the
verbatim checklist); every rate, margin and change is computed, never typed; every quoted sentence is asserted present in its own filing
word for word; every column is located from its own header row. Only filings accepted on or before 2026-12-11 are read (and the Q3 2021
10-Q, a 2018-2021 source, for the Q4 2021 quarter's nine months). The downloads (outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 4904 <dir>
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 2021-12-01 --to 2026-12-16 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 2021-10-28 --to 2021-10-28 --forms 10-Q

    python3 -I retro/generators/aep/gen_aep_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/AEP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_aep_2226.json

--facts-in is the 2008-2021 sheet gen_aep_1821.py writes (default: retro/facts/AEP.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "AEP 2022-2026". In short: every release's reconciliation still carries the
mark-to-market impact of commodity hedging activities, a recurring item, so the history stays GAAP basic EPS from continuing operations
and every operating guide is display only ('unused'), the 8-K of 2023-04-17's reaffirmation included; FY2021-FY2025 face both one-off
tests on each Q4 release's listed items ('one_off_tests'); every Q4 release came the same day as its 10-K, so no Q4 print extends a
vintage; the FY2021-FY2025 10-Ks reserve Item 6 and print no quarterly data, so each vintage takes its statement of income's three years
and carries the rest, and each Q4 quarter is the year less the Q3 10-Q's nine months; the quarter's dividend is the 10-Q's statement of
changes in equity footnote; GENAI (2022-11-30) and GLP1 (2023-08-08) join the theme readings, every theme out of scope, and
ENERGY_TRANSITION stays on the watch list while a 10-K says SWEPCo owns and operates a lignite mining operation (FY2021, FY2022), out of
scope from the FY2023 10-K, whose mining operator "previously sold" its lignite. Nothing later is appended: this is AEP's last range.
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
CIK = 4904
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AEP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AEP.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
AEPHEAD = "AMERICAN ELECTRIC POWER COMPANY, INC. AND SUBSIDIARY COMPANIES"


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        raw = open(p, encoding="utf-8", errors="replace").read().replace(" ", " ")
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


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)%?\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$|^[a-e]$")


def cells_of(line):
    line = line.replace(" | )%", ")%")      # a percent cell split by the converter: "(5.9 | )%"
    line = re.sub(r"(?<=\| )([—–-])%", r"\1", line)   # a nil change printed "—%" (the Q4 2018 release)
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


def aep_anchor(p, heading):
    """The line index of the first `heading` directly under the parent's own heading (the combined filing's AEP section)."""
    lines = text(p)[1]
    for k in range(1, len(lines)):
        if re.search(heading, lines[k]) and lines[k - 1].strip() == AEPHEAD:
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


SOURCES = {}
_n = [max(int(k[2:]) for k in old["sources"])]


def src(acc, title, supports):
    _n[0] += 1
    sid = f"AE{_n[0]}"
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
# ── the filings ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2021: "0000004904-22-000024", 2022: "0000004904-23-000011", 2023: "0000004904-24-000020", 2024: "0000004904-25-000027",
        2025: "0000004904-26-000013"}
TENQ = {(2022, 1): "0000004904-22-000053", (2022, 2): "0000004904-22-000074", (2022, 3): "0000004904-22-000093",
        (2023, 1): "0000004904-23-000072", (2023, 2): "0000004904-23-000104", (2023, 3): "0000004904-23-000121",
        (2024, 1): "0000004904-24-000046", (2024, 2): "0000004904-24-000081", (2024, 3): "0000004904-24-000100",
        (2025, 1): "0000004904-25-000061", (2025, 2): "0000004904-25-000141", (2025, 3): "0000004904-25-000171",
        (2026, 1): "0000004904-26-000034", (2026, 2): "0000004904-26-000059", (2026, 3): "0000004904-26-000072"}
Q3_2021 = ("0000004904-21-000069", "AE132")    # the Q3 2021 10-Q (a 2018-2021 source): the nine months of the Q4 2021 quarter
NX = {4: "Q1 print (late April or early May)", 1: "Q2 print (late July)", 2: "Q3 print (late October or early November)",
      3: "Q4 print (February)"}
REL = [(acc, fy, q, rel, NX[q]) for acc, fy, q, rel in [
       ("0000004904-22-000022", 2021, 4, "Feb 24"), ("0000004904-22-000052", 2022, 1, "Apr 28"),
       ("0000004904-22-000073", 2022, 2, "Jul 27"), ("0000004904-22-000091", 2022, 3, "Oct 27"),
       ("0000004904-23-000009", 2022, 4, "Feb 23"), ("0000004904-23-000071", 2023, 1, "May 4"),
       ("0000004904-23-000103", 2023, 2, "Jul 27"), ("0000004904-23-000119", 2023, 3, "Nov 2"),
       ("0000004904-24-000019", 2023, 4, "Feb 26"), ("0000004904-24-000045", 2024, 1, "Apr 30"),
       ("0000004904-24-000080", 2024, 2, "Jul 30"), ("0000004904-24-000099", 2024, 3, "Nov 6"),
       ("0000004904-25-000025", 2024, 4, "Feb 13"), ("0000004904-25-000059", 2025, 1, "May 6"),
       ("0000004904-25-000139", 2025, 2, "Jul 30"), ("0000004904-25-000169", 2025, 3, "Oct 29"),
       ("0000004904-26-000011", 2025, 4, "Feb 12"), ("0000004904-26-000031", 2026, 1, "May 5"),
       ("0000004904-26-000055", 2026, 2, "Jul 30"), ("0000004904-26-000069", 2026, 3, "Oct 28")]]
GUIDE8K = "0000004904-23-000051"     # the 8-K of 2023-04-17 (Items 1.01, 1.02, 7.01): the Kentucky sale ended, the 2023 range reaffirmed

# sources, in publication order within each kind (ids continue from the 2008-2021 sheet's AE133)
KSID = {fy: src(acc, f"American Electric Power FY{fy} 10-K (Items 1, 1A, 5, 7 and 8)",
                f"history vintage FY{fy}; the Q4 {fy} quarter (the year's statement of income less the Q3 {fy} 10-Q's nine months); "
                "the 'why' and the theme readings")
        for fy, acc in TENK.items()}
RSID = {}
for acc, fy, q, *_ in REL:
    RSID[acc] = src(acc, f"AEP Q{q} {fy} earnings (8-K exhibit 99)", f"the Q{q} {fy} print and its earnings guidance")
QSID = {k: src(acc, f"American Electric Power Q{k[1]} {k[0]} 10-Q (condensed consolidated statements of income and of changes in equity)",
               f"the Q{k[1]} {k[0]} quarter's revenues, operating income and dividend") for k, acc in TENQ.items()}
GSID = src(GUIDE8K, "American Electric Power 8-K (Items 1.01, 1.02 and 7.01; exhibit 99.1)",
           "the 2023 operating earnings guidance range reaffirmed after the Kentucky sale agreement's termination")
assert old["sources"][Q3_2021[1]]["url"].endswith(Q3_2021[0] + ".txt")
for s_ in SOURCES.values():
    assert s_["published"] >= START


# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────
def cols(header, fy):
    """(current, prior) column indexes in a release header row: '2018 | 2017 | Variance ...' or '1Q 18 | 1Q 17 | ...' (a leading
    label cell dropped)."""
    cells = [c for c in cells_of(header) if c]
    if not re.search(r"\d", cells[0]) or cells[0] in ("GAAP Earnings", "Operating Earnings", "Operating Earnings (non-GAAP)", "ENERGY & DELIVERY SUMMARY"):
        cells = cells[1:]
    yy = [re.search(r"(\d{2,4}),?$", c) for c in cells[:2]]
    ys = [int(m.group(1)) % 100 for m in yy]
    assert sorted(ys) == [(fy - 1) % 100, fy % 100], (header, fy)
    return ys.index(fy % 100), ys.index((fy - 1) % 100)


SHARE_PAT = re.compile(r"(\d+) ?(?:mm|million)(?: weighted)?(?: shares)?(?: in)? (Q\d \d{4}|\dQ \d{4}|\d+ mo\. \d{4}|YTD \d{4})")
# (from Q1 2026) "(a) EPS is calculated using the weighted average basic common shares outstanding of" + "533 million and 542 million for
# the quarters ended March 31, 2025 and 2026, respectively" on the next line
SHARE_FOOT = re.compile(r"^\(a\) EPS is calculated using the weighted average basic common shares outstanding of (\d+) million and "
                        r"(\d+) million for the quarters ended \w+ \d+, (\d{4}) and (\d{4}), respectively$")


def shares(line, fy, q):
    got = {}
    for n, lab in SHARE_PAT.findall(re.sub(r"\s+", " ", line)):
        m = re.match(r"(\d)Q (\d{4})", lab)
        got[f"Q{m.group(1)} {m.group(2)}" if m else lab] = float(n)
    m = SHARE_FOOT.match(re.sub(r"\s+", " ", line))
    if m:
        got = {f"Q{q} {m.group(3)}": float(m.group(1)), f"Q{q} {m.group(4)}": float(m.group(2))}
    qq = got[f"Q{q} {fy}"]
    yr = got.get(f"12 mo. {fy}", got.get(f"YTD {fy}")) if q == 4 else None
    return qq, yr


MTM = re.compile(r"Mark-to-Market ?[Ii]mpact of (Economic|Commodity|commodity) ?[Hh]edging ?Activities")
DASH = {"-", "—", "–", "$ -", "$ —"}


def release(acc, fy, q):
    p = path(acc, "EX-99*__*.rows.txt")      # exhibit 99.1 to Q3 2023, exhibit 99 from Q4 2023
    L = text(p)[1]
    kh = next(k for k, l in enumerate(L) if re.match(r"^20\d\d \| 20\d\d \| (Variance|Change)", l))
    ci, pi = cols(L[kh], fy)
    rv, rrv, _ = row(p, r"Revenue \(\$ ?in (billions|millions)\):?", start=kh)
    if "millions" in rrv.split("|")[0]:          # (from Q4 2024) revenue in millions: carried in billions, unrounded
        rv = [round(x / 1000, 6) for x in rv]
    ke = next(k for k in range(kh, len(L)) if L[k].startswith("EPS ($)"))
    eg, reg, _ = row(p, "GAAP", start=ke)
    eo, reo, _ = row(p, r"Operating( \(non-GAAP\))?", start=ke)
    sh_line = next((l for l in L[ke:] if l.startswith("EPS based on")), None)
    if sh_line is None:
        kf = next(k for k in range(ke, ke + 8) if L[k].startswith("(a) EPS is calculated using"))
        sh_line = L[kf] if L[kf].endswith("respectively") else L[kf] + " " + L[kf + 1]     # one line or two (Q1 2026)
    CHECK.setdefault(p, []).append(sh_line)
    qsh, ysh = shares(sh_line, fy, q)
    kseg = next(k for k, l in enumerate(L) if re.match(r"^Operating Earnings( \(non-GAAP\))? \| ", l))
    sci, spi = cols(L[kseg], fy)
    kt = next(k for k, l in enumerate(L) if re.match(r"^Three Months End(ing|ed)", l, re.I))
    kkh = next(k for k in range(kt, kt + 4) if L[k].startswith("ENERGY & DELIVERY SUMMARY"))
    kci, kpi = cols(L[kkh], fy)
    # the regulated utilities are two segments, Vertically Integrated Utilities and Transmission & Distribution Utilities (the 2014
    # reading): the Utility signal is their sum, each print's own two columns; retail KWH the two segments' retail totals
    va, rva, _ = row(p, r"Vertically Integrated Utilities( \([a-z]\))?", start=kseg, stop=kseg + 4)
    vb, rvb, _ = row(p, r"Transmission & Distribution Utilities( \([a-z]\))?", start=kseg, stop=kseg + 4)
    ka, rka, ia = row(p, r"Total Retail( ?\([a-z]\))*", start=kkh, stop=kkh + 12)     # footnote markers from Q1 2019
    kb, rkb, ib = row(p, r"Total Retail( ?\([a-z]\))+", start=ia + 1, stop=ia + 14)    # T&D's: "energy delivered to distribution customers"
    assert re.search(r"^Vertically Integrated Utilities$", "\n".join(L[kkh:ia]), re.M), "the first retail total is VIU's"
    assert re.search(r"^Transmission & Distribution Utilities$", "\n".join(L[ia:ib]), re.M), "the second retail total is T&D's"
    out = {"p": p, "rev": (rv[ci], rv[pi]), "eg": (eg[ci], eg[pi]), "eo": (eo[ci], eo[pi]), "qsh": qsh,
           "rows": {"revenue": rrv, "eps_gaap": reg, "eps_operating": reo, "shares": sh_line}, "header": L[kh],
           "util": (round(va[sci] + vb[sci], 3), round(va[spi] + vb[spi], 3)), "util_parts": ((va[sci], vb[sci]), (va[spi], vb[spi])),
           "kwh": (ka[kci] + kb[kci], ka[kpi] + kb[kpi])}
    out["rows"].update(utility=rva, utility_td=rvb, kwh=rka, kwh_td=rkb)
    # the mark-to-market line of every reconciliation table: never in the two utility segments' columns (asserted)
    mt = [l for l in L if MTM.match(cells_of(l)[0]) and len(cells_of(l)) >= 8]
    assert mt, (acc, "a reconciliation with no mark-to-market line")
    # from Q3 2022 the line also carries amounts in Vertically Integrated Utilities' column (never Transmission & Distribution's): the
    # frozen Utility signal stays the two segments' operating earnings, which leave them out (recorded in the print's note)
    out["viu_mtm"] = False
    for l in mt:
        cs = [c for c in cells_of(l)[1:] if c and not NOTE.match(c) and c not in ("a", "(a)")]
        assert cs[1] in DASH, (acc, "a mark-to-market amount in Transmission & Distribution Utilities' column", l)
        out["viu_mtm"] |= cs[0] not in DASH
    out["mtm_row"] = mt[0]
    CHECK.setdefault(p, []).append(mt[0])
    if q == 4:
        out["fy_rev"] = (rv[3 + ci], rv[3 + pi])
        out["fy_eo"] = (eo[3 + ci], eo[3 + pi])
        out["fy_eg"] = (eg[3 + ci], eg[3 + pi])
        out["fy_sh"] = ysh
    return out


OILAB = r"OPERATING INCOME( \(LOSS\))?"


def q_dividend(p, fy, q):
    """The quarter's cash dividends declared per share: the 10-Q's statement of income row (2018), else the statement of changes in
    equity's last 'Common Stock Dividends' row before the quarter-end total, its per-share figure in its label or its footnote."""
    L = text(p)[1]
    ks = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
    try:
        dv, rd, _ = row(p, r"CASH DIVIDENDS (PAID|DECLARED) PER SHARE", start=ks, stop=ks + 60)
        return dv[0], rd, f"the statement of income's '{cells_of(rd)[0].lower()}'"
    except (AssertionError, StopIteration):
        pass
    ke = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF CHANGES IN EQUITY")
    end = {1: "MARCH 31", 2: "JUNE 30", 3: "SEPTEMBER 30"}[q]
    kt = next(k for k in range(ke, ke + 80) if re.match(rf"^TOTAL EQUITY [–-] {end}, {fy} \|", L[k]))
    kd = max(k for k in range(ke, kt) if L[k].startswith("Common Stock Dividends"))
    CHECK.setdefault(p, []).append(L[kd])
    m = re.search(r"\(\$(\d\.\d\d) per share\)", L[kd])
    if m:
        return float(m.group(1)), L[kd], "the statement of changes in equity's common stock dividends row"
    mk = re.search(r"\| \(([a-z])\) \|", L[kd])
    fl = next(l for l in L[kt:kt + 20] if re.match(rf"^\({mk.group(1)}\)( \| | )?(Cash|Common Stock) dividends declared per AEP common "
                                                   r"share were \$", l))
    CHECK.setdefault(p, []).append(fl)
    m2 = re.search(r"were \$(\d\.\d\d)(?: and \$(\d\.\d\d) (?:for the three months ended \w+ \d+, |in )(\d{4}) and (\d{4})(?:, respectively)?)?\.", fl)
    assert m2.group(2) is None or (int(m2.group(3)), int(m2.group(4))) == (fy, fy - 1), fl
    return float(m2.group(1)), fl, "the statement of changes in equity's footnote on the common stock dividends row"


def statement(fy, q):
    """The quarter's revenues and operating income (current, year-ago) and, from a 10-Q, the quarter's dividend per share."""
    if q != 4:
        p = path(TENQ[(fy, q)], "10-Q__*.rows.txt")
        ks = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
        rv, rr, _ = row(p, "TOTAL REVENUES", start=ks)
        oi, ro, _ = row(p, OILAB, start=ks)
        dv, rd, dlab = q_dividend(p, fy, q)
        return ({"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "rows": [rr, ro, rd]}, dv, dlab,
                QSID[(fy, q)], f"the Q{q} {fy} 10-Q")
    # FY2021-FY2025: the 10-K reserves Item 6 and prints no quarterly data, so the quarter is the year's statement of income less the
    # Q3 10-Q's nine months, for both years (the 2020 reading, the NEM and PCG year-less-nine-months rule)
    p = K10[fy]
    ks = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF INCOME")
    yr, ryr, _ = row(p, "TOTAL REVENUES", start=ks)
    yo, ryo, _ = row(p, OILAB, start=ks)
    q3 = path(TENQ[(fy, 3)] if fy > 2021 else Q3_2021[0], "10-Q__*.rows.txt")
    k3 = aep_anchor(q3, r"^CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
    assert re.search(r"Nine Months Ended", "\n".join(text(q3)[1][k3:k3 + 6])), "the Q3 10-Q prints nine months"
    nr, rnr, _ = row(q3, "TOTAL REVENUES", start=k3)
    no, rno, _ = row(q3, OILAB, start=k3)
    assert len(nr) == 4 and len(yr) == 3
    cur = (round(yr[0] - nr[2], 1), round(yo[0] - no[2], 1))
    pri = (round(yr[1] - nr[3], 1), round(yo[1] - no[3], 1))
    return ({"rev_m": cur[0], "rev_prior_m": pri[0], "oi_m": cur[1], "oi_prior_m": pri[1], "rows": [ryr, ryo, rnr, rno]}, None, None,
            KSID[fy], f"the FY{fy} 10-K's statement of income less the Q3 {fy} 10-Q's nine months (no quarterly data in the 10-K)")


K10 = {fy: path(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
EXH = dict(K10)                        # each 10-K carries its financial statements in the document itself (no exhibit 13)

PRINTS, DIV, RELD = [], [], {}
for acc, fy, q, rel, nxt in REL:
    r_ = release(acc, fy, q)
    RELD[(fy, q)] = r_
    st, dv, dlab, qsid, qdoc = statement(fy, q)
    sid = RSID[acc]
    raw = {"rev_b_release": r_["rev"][0], "rev_b_release_prior": r_["rev"][1], "util_m": r_["util"][0], "util_prior_m": r_["util"][1],
           "kwh_m": r_["kwh"][0], "kwh_prior_m": r_["kwh"][1], "eps_q": r_["eo"][0], "eps_q_prior": r_["eo"][1],
           "eps_gaap_q": r_["eg"][0], "eps_gaap_q_prior": r_["eg"][1], "dil_sh_m": r_["qsh"]}
    uo, ku, eq = r_["util"], r_["kwh"], r_["eg"]
    (a0, b0), (a1, b1) = r_["util_parts"]
    unote = (f"regulated utilities' operating earnings ${uo[0]:,.1f}M vs ${uo[1]:,.1f}M (Vertically Integrated Utilities ${a0:,.1f}M vs "
             f"${a1:,.1f}M plus Transmission & Distribution Utilities ${b0:,.1f}M vs ${b1:,.1f}M, both columns as this release shows them; "
             + ("Vertically Integrated Utilities' operating earnings also leave out its mark-to-market amounts, which this release's "
                "reconciliation shows in its column)" if r_["viu_mtm"] else
                "their special items are one-offs, the mark-to-market line falling in Generation & Marketing)"))
    knote = f"total retail sales {ku[0]:,.0f} vs {ku[1]:,.0f} million KWH (the two utility segments' retail totals)"
    enote = (f"GAAP {usd(r_['eg'][0])} vs {usd(r_['eg'][1])} (operating {usd(r_['eo'][0])} vs {usd(r_['eo'][1])}: the operating "
             "measure also removes the mark-to-market impact of commodity hedging activities, a recurring item)")
    pr = {
        "quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": r_["rows"],
        "sales_b": r_["rev"][0], "sales_pct": g1(r_["rev"][1], r_["rev"][0]), "util_pct": g1(uo[1], uo[0]),
        "kwh_pct": g1(ku[1], ku[0]), "eps_q": eq[0], "eps_q_prior": eq[1], "eps_pct": g1(eq[1], eq[0]),
        "diluted_shares_m": r_["qsh"],
        "sales_note": (f"revenue ${r_['rev'][0]:.1f}B vs ${r_['rev'][1]:.1f}B a year earlier (the release, to $0.1 billion)"
                       if "billions" in r_["rows"]["revenue"].split("|")[0] else
                       f"revenue ${r_['rev'][0] * 1000:,.1f}M vs ${r_['rev'][1] * 1000:,.1f}M a year earlier (the release, in millions)"),
        "util_note": unote, "kwh_note": knote, "eps_note": enote,
        "next_print": nxt, "source_title": SOURCES[sid]["title"],
        "stmt": {"published": SOURCES[qsid]["published"], "source": qsid, **st,
                 "sales_pct": g1(st["rev_prior_m"], st["rev_m"]), "opm": mg(st["oi_m"], st["rev_m"]),
                 "opm_bp": round((mg(st["oi_m"], st["rev_m"]) - mg(st["oi_prior_m"], st["rev_prior_m"])) * 100, 1),
                 "note": (f"revenues ${st['rev_m']:,.1f}M vs ${st['rev_prior_m']:,.1f}M, operating income ${st['oi_m']:,.1f}M vs "
                          f"${st['oi_prior_m']:,.1f}M ({qdoc})")},
        "eps_basis": "GAAP"}
    assert pr["stmt"]["published"] >= pr["published"], (pr["quarter"], "the statements follow the release")
    PRINTS.append(pr)
    if dv is not None:
        DIV.append({"published": SOURCES[qsid]["published"], "quarterly": dv, "source": qsid,
                    "note": f"${dv:.2f} a quarter, ${dv * 4:.2f} a year: the Q{q} {fy} 10-Q's cash dividends declared per share for the "
                            f"quarter ({dlab})"})

# the one-off tests on FY2017-FY2020 (the AAPL FY2002 test and its mirror): each Q4 release's year-to-date special items other than
# the mark-to-market line, summed, against the year's GAAP earnings; none is met, so each year is GAAP basic EPS from continuing
# operations (the 2014-2017 reading)
ONE_OFF = {}
for fy in (2021, 2022, 2023, 2024, 2025):
    p_ = RELD[(fy, 4)]["p"]
    L_ = text(p_)[1]
    k_ = next(k for k, l in enumerate(L_) if l.startswith(f"Financial Results for Year-to-Date {fy}"))
    g_, _, i_ = row(p_, r"GAAP Earnings( \(Loss\))?", start=k_)
    o_, _, j_ = row(p_, r"Operating Earnings( \(non-GAAP\))?( \(Loss\))?( \(non-GAAP\))?", start=i_)
    items = []
    for k in range(i_ + 1, j_):
        cs = cells_of(L_[k])
        if re.fullmatch(r"(Total )?(Special Items|Adjustments to GAAP Earnings|Adjustments)( \([a-z]\))?", cs[0]) or not cs[0]:
            continue
        vals = [c for c in cs[1:] if c and not NOTE.match(c) and not re.fullmatch(r"\(?[a-z]\)?", c)]
        assert len(vals) >= 2, (fy, L_[k])
        items.append((cs[0], num(vals[-2]), L_[k]))
        CHECK.setdefault(p_, []).append(L_[k])
    # the marks are recurring: the commodity hedging line and, in 2022, the "Mark-to-Market Impact of Certain Investments" (the NEE and
    # PEP 2008 core rule), both left out of the tests and summed apart
    rec = lambda n: MTM.match(n) or re.match(r"Mark-to-Market Impact of Certain (Equity )?Investments", n)
    one = [(n, m) for n, m, _ in items if not rec(n)]
    mtm = [m for n, m, _ in items if rec(n)]
    ni, net = g_[-2], round(sum(m for _, m in one), 1)
    assert round(ni + net + sum(mtm), 1) == o_[-2], (fy, ni, net, mtm, o_)
    without = round(ni + net, 1)
    assert net <= ni and -net <= without, (fy, "a one-off test is met")
    ONE_OFF[str(fy)] = (f"FY{fy % 100:02d} kept: the Q4 {fy} release's listed special items other than the mark-to-market line ("
                        + ", ".join((f"{n} ${m:,.1f}M" if m >= 0 else f"{n} (a ${-m:,.1f}M benefit)") for n, m in one)
                        + f") net ${abs(net):,.1f}M " + ("of charges" if net >= 0 else "of benefits")
                        + f" against ${ni:,.1f}M of GAAP earnings (${without:,.1f}M without them): neither the AAPL FY2002 test nor its "
                        "mirror is met")

# a Q4 release that came before its 10-K would extend the vintage until then; every Q4 release of 2022-2026 came the same day as its
# 10-K (the Q4 2023 release and 10-K both after the close on 2024-02-26), so the 10-K's vintage is public on the print's own date
for (fy, q), r_ in RELD.items():
    if q != 4:
        continue
    acc = [a for a, y, qq, *_ in REL if (y, qq) == (fy, 4)][0]
    rp, kp_ = SOURCES[RSID[acc]]["published"], SOURCES[KSID[fy]]["published"]
    assert rp == kp_, (fy, "the release and the 10-K the same day")

# ── the history vintages: the FY2021-FY2025 10-Ks' statements (Item 6 reserved) ──────────────────────────────────────────────────────
v_old = old["history_vintages"][-1]
EXCL16 = v_old["eps_excluded"]["2016"]
HOLD_A = ("It is a public utility holding company that owns, directly or indirectly, all of the outstanding common stock of its "
          "public utility subsidiaries and varying percentages of other subsidiaries.")
WHY_HOLD = {2021: HOLD_A, 2022: HOLD_A, 2023: HOLD_A, 2024: HOLD_A,
            2025: ("It is a public utility holding company that directly owns all of the outstanding common stock of the public utility "
                   "subsidiaries identified below.")}
SEASON_B = ("The consumption and delivery of electric power is generally seasonal which impacts the results of operations of AEP’s "
            "reportable segments.")
WHY_SEASON = {2021: "The consumption of electric power is generally seasonal.", 2022: "The consumption of electric power is generally seasonal.",
              2023: SEASON_B, 2024: SEASON_B, 2025: SEASON_B}
LISTING = {fy: "AEP common stock is principally traded using the trading symbol “AEP” on the NASDAQ Stock Market." for fy in TENK}
# ENERGY_TRANSITION: the FY2021 and FY2022 10-Ks still say SWEPCo owns and operates a lignite mining operation (the watch list, as from
# 2015); from the FY2023 10-K that sentence is gone and the mining operator "previously sold" its lignite (out of scope, the LYB 2022-2026
# business-exit reading)
MINE = {2021: "SWEPCo also owns and operates a lignite coal-mining operation.", 2022: "SWEPCo also owns and operates a lignite coal-mining operation."}
MINE_EXIT = ("DHLC is a mining operator which previously sold 50% of the lignite produced to SWEPCo and 50% to CLECO.")
CO2 = {2021: ("Costs of compliance with the environmental regulation of CO2 emissions, if any, could reduce future net income and negatively "
              "impact financial condition and/or could cause AEP to retire generating capacity prior to the end of its estimated useful life."),
       2022: ("Any future limits on greenhouse gas emissions could create substantial additional costs in the form of taxes or emissions "
              "allowances, require significant capital investment in carbon capture and storage technology, fuel switching, or the replacement "
              "of high-emitting generation facilities with lower-emitting generation facilities and/or could cause AEP to retire generating "
              "capacity prior to the end of its estimated useful life.")}
CO2_HEAD = {2021: ("Regulation of CO2 emissions could materially increase costs to AEP and its customers or cause some electric generating "
                   "units to be uneconomical to operate or maintain."),
            2022: ("Regulation of greenhouse gas emissions could materially increase costs to AEP and its customers or cause some electric "
                   "generating units to be uneconomical to operate or maintain."),
            2023: ("Regulation of greenhouse gas emissions and/or voluntary climate goals could materially increase costs to AEP and its "
                   "customers or cause some electric generating units to be uneconomical to operate or maintain."),
            2024: ("Regulation of greenhouse gas emissions could materially increase costs to AEP and its customers or cause some electric "
                   "generating units to be uneconomical to operate or maintain."),
            2025: ("Regulation of GHG emissions could materially increase costs to AEP and its customers or cause some electric generating "
                   "units to be uneconomical to operate or maintain.")}
CRYPTO_LOAD = "Primarily includes data centers and cryptocurrency operations."
CLOUD_IT = {2023: ("Our information technology systems are dependent upon global communications and cloud service providers, as well as "
                   "their respective vendors, many of whom have at some point experienced significant system failures and outages in the "
                   "past and may experience such failures and outages in the future.")}
CLOUD_IT[2024] = CLOUD_IT[2023]
CLOUD_IT[2025] = CLOUD_IT[2023].replace("Our information technology systems", "AEP’s information technology systems")
AI_WORDS = {2024: ("Information technology failure, including failure of artificial intelligence technology, that impairs AEP’s "
                   "information technology infrastructure or disrupts normal business operations."),
            2025: ("Advancements in artificial intelligence and other emerging technologies may require significant changes to the size, "
                   "skills, and composition of AEP’s workforce, and the inability to adapt to these evolving talent needs could exacerbate "
                   "existing workforce challenges and adversely affect AEP’s operations and financial performance.")}
SEGS = ["Vertically Integrated Utilities", "Transmission and Distribution Utilities", "AEP Transmission Holdco", "Generation & Marketing"]


def business(fy, k):
    """The vintage's business line in its own 10-K's segment names (each asserted in the 10-K)."""
    t = text(k)[0]
    for s_ in SEGS:
        assert s_ in t, (fy, s_)
    return ("an electric utility holding company: rate-regulated utilities (the Vertically Integrated Utilities and Transmission and "
            "Distribution Utilities segments: AEP Ohio, AEP Texas, Appalachian Power, Indiana Michigan Power, Kentucky Power, Public "
            "Service Company of Oklahoma, Southwestern Electric Power), the transmission-only companies (AEP Transmission Holdco) and "
            "competitive generation and marketing (Generation & Marketing)")


def theme_reads(fy, k, p):
    """Each live theme's reading on the vintage's own words (as 2018-2021, with GENAI from 2022-11-30 and GLP1 from 2023-08-08 read on
    every vintage of the range), every word asserted."""
    t = text(k)[0].lower()
    for w in ("e-commerce", "ecommerce", "streaming", "offshore", "electric vehicle", "blockchain", "bitcoin", "digital currenc",
              "generative", "glp-1", "glp1", "obesity", "weight-loss", "weight loss"):
        assert w not in t, (fy, w)
    n_crypto, n_cloud, n_ai = t.count("crypto"), t.count("cloud"), t.count("artificial intelligence")
    if n_crypto:         # the only crypto words: cryptocurrency operations as commercial load (asserted sentence by sentence)
        quote(k, CRYPTO_LOAD)
        for m in re.finditer("crypto", t):
            assert "cryptocurrency operations" in t[m.start() - 30: m.end() + 30], (fy, "a crypto word outside the load sentence")
    if n_cloud:          # the only cloud words: AEP's own IT depends on cloud service providers
        assert n_cloud == 1, (fy, n_cloud)
        quote(k, CLOUD_IT[fy])
    if n_ai:             # the AI words: a technology AEP and its vendors adopt, an IT and workforce risk
        quote(k, AI_WORDS[fy])
        for m in re.finditer("artificial intelligence", t):
            ctx = t[max(0, m.start() - 400): m.end() + 400]
            assert "information technology" in ctx or "workforce" in ctx or "ai | artificial intelligence." in ctx or "adoption, and use" in ctx, (fy, ctx[300:520])
    k10 = f"the FY{fy} 10-K"
    return {"OFFSHORE": f"out of scope: its scope is IT services; {k10} does not contain the word offshore",
            "CLOUD": ("out of scope: its scope is on-premise IT; " + (f"{k10} names the cloud only as a provider of AEP's own information "
                      f"technology ('{CLOUD_IT[fy]}'; text only)" if n_cloud else f"{k10} does not contain the word cloud")),
            "ECOMMERCE": f"out of scope: its scope is physical retail; {k10} does not contain e-commerce",
            "STREAMING": f"out of scope: its scope is linear TV; {k10} does not contain streaming",
            "ENERGY_TRANSITION": ("in scope: its scope names coal reserves, and the 10-K says SWEPCo owns and operates a lignite "
                                  "mine; with its greenhouse gas risk factor, company-acknowledged, no market read (the SO encoding)"
                                  if fy in MINE else
                                  "out of scope: its scope names coal reserves, and " + k10 + " no longer says SWEPCo owns and operates a "
                                  f"lignite mining operation, and of its mining subsidiary it says '{MINE_EXIT}' (the LYB business-exit reading; text only)"),
            "EV": (f"out of scope: its scope is ICE powertrains, auto parts suppliers and fuel retail, none of them AEP's business; {k10} "
                   "does not contain the words electric vehicle"),
            "CRYPTO": ("out of scope: its scope is payments networks, banks, exchanges and remittance; " + (
                       f"{k10} names cryptocurrency operations only as commercial load AEP serves ('{CRYPTO_LOAD}', a table note; text only)"
                       if n_crypto else f"{k10} does not contain crypto, blockchain, bitcoin or digital currency")),
            "GENAI": ("out of scope: its scope is software seats, IT services and BPO hours, none of them AEP's business; " + (
                      f"{k10} names artificial intelligence only as a technology AEP and its vendors adopt and a risk to its own systems and "
                      f"workforce ('{AI_WORDS[fy]}'; text only)" if n_ai else f"{k10} does not contain artificial intelligence or generative")),
            "GLP1": (f"out of scope: its scope is snacks, beverages and medical devices, none of them AEP's business; {k10} does not "
                     "contain GLP-1, obesity or weight-loss")}


def vintage(fy, ong, carried):
    """One 10-K vintage: the parent's statement of income's three years (FY2021-FY2025, Item 6 reserved), its statements of income and cash flows, and Item 1's words. `ong` maps each year to (its EPS, the source id, the row);
    the history keeps the ten fiscal years to the latest one, years a vintage no longer prints carried from the latest earlier one."""
    p, k = EXH[fy], K10[fy]
    sid = KSID[fy]
    ks = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF INCOME")
    L = text(p)[1]
    if True:              # FY2021-FY2025: Item 6 reserved, the statement of income's three years (the FY2020 reading)
        assert re.search(r"^ITEM 6\. RESERVED$", "\n".join(text(k)[1]), re.M), (fy, "Item 6 reserved")
        rev, rrev, _ = row(p, "TOTAL REVENUES", start=ks)
        oi5, roi5, _ = row(p, OILAB, start=ks)
        cont, rcont, _ = row(p, r"TOTAL BASIC EARNINGS PER SHARE ATTRIBUTABLE TO AEP COMMON SHAREHOLDERS", start=ks)
        shu, rsh, _ = row(p, r"WEIGHTED AVERAGE NUMBER OF BASIC AEP COMMON SHARES OUTSTANDING", start=ks)
        kx = next(i for i in range(ks, len(L)) if L[i].startswith("CONSOLIDATED STATEMENTS OF COMPREHENSIVE"))
        assert "DISCONTINUED" not in "\n".join(L[ks:kx]).upper(), "no discontinued operations: total basic EPS is from continuing operations"
        sh = [round(x / 1e6, 1) for x in shu]
        rdps = next(l for l in L if l.startswith("(a) Cash dividends declared per AEP common share were $"))
        CHECK.setdefault(p, []).append(rdps)
        mm = re.search(r"were \$(\d\.\d\d), \$(\d\.\d\d) and \$(\d\.\d\d) for the years ended December 31, (\d{4}), (\d{4}) and (\d{4})", rdps)
        assert [int(mm.group(i)) for i in (4, 5, 6)] == [fy, fy - 1, fy - 2]
        dps = [float(mm.group(i)) for i in (1, 2, 3)]
        dlab, dnote = "declared", f"the FY{fy % 100:02d} 10-K's statement of changes in equity"
        assert len(rev) == len(oi5) == len(cont) == len(sh) == 3
    kt = next(i for i in range(ks, len(L)) if L[i].startswith("TOTAL REVENUES"))
    kr = next(i for i in range(ks, kt) if L[i].strip() == "REVENUES")
    lines_ = []
    for i in range(kr + 1, kt):
        vv, rl, _ = row(p, re.escape(cells_of(L[i])[0]), start=i, stop=i + 1)
        lines_.append((cells_of(L[i])[0], vv, rl))
    trev, rtrev, _ = row(p, "TOTAL REVENUES", start=ks)
    assert abs(sum(v[0] for _, v, _ in lines_) - trev[0]) < 0.2, (fy, "the revenue lines sum to the total")
    oi3, _, _ = row(p, OILAB, start=ks)
    pti, rpti, _ = row(p, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAX EXPENSE( \((CREDIT|BENEFIT)\))? AND EQUITY EARNINGS", start=ks)
    tax, rtax, _ = row(p, r"Income Tax Expense( \((Credit|Benefit)\))?", start=ks)
    kc = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Flows from Operating Activities", start=kc)
    capex, rcapex, _ = row(p, "Construction Expenditures", start=kc)
    divp, rdivp, _ = row(p, "Dividends Paid on Common Stock", start=kc)
    assert trev[0] == rev[0] and oi3[0] == oi5[0], (fy, "the statement's revenue and operating income equal the selected data's")
    for s_ in (WHY_HOLD[fy], WHY_SEASON[fy], CO2_HEAD[fy], LISTING[fy]) + ((MINE[fy], CO2[fy]) if fy in MINE else (MINE_EXIT,)):
        quote(k, s_)
    if fy not in MINE:
        assert "owns and operates a lignite" not in text(k)[0], (fy, "the mine sentence")
    for t_ in {text(k)[0], text(p)[0]}:
        assert "cyclical" not in t_.lower(), (fy, "a 10-K that says cyclical")
    reads = theme_reads(fy, k, p)
    n = len(rev)
    yrs = list(range(fy, fy - n, -1))
    gaap, revs, shs, rsrc = (dict(carried[x]) for x in ("eps_gaap", "revenue", "shares", "revenue_sources"))
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 4)
        shs[str(y)] = sh[i]
        rsrc[str(y)] = sid
        if y >= 2014 and y != 2016:      # GAAP basic EPS from continuing operations from 2014 (the vintage's own); FY2016 excluded
            ong[y] = (cont[i], sid, rcont)
    excluded = {"2016": EXCL16} if fy - 10 < 2016 else {}
    keep = [str(y) for y in sorted(set(ong) | {int(x) for x in excluded}) if y > fy - 10]
    keep_n = [y for y in keep if y not in excluded]
    eps_n = {y: ong[int(y)][0] for y in keep_n}
    eps_s = {y: ong[int(y)][1] for y in keep_n}
    for y in keep:
        assert y in gaap and y in revs and y in shs, (fy, y, "a year with no carried figure")
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({s_ for s_ in list(eps_s.values()) + [rsrc[y] for y in keep] if s_ != sid},
                                   key=lambda x: int(x[2:])),
         "company": "American Electric Power Company, Inc.", "exchange": "NASDAQ" if fy >= 2020 else "NYSE", "symbol": "AEP",
         "business_line": business(fy, k),
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s,
         "eps_first_excluded": {},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: rsrc[y] for y in keep},
         "shares_note": (v_old["shares_note"].split("; the FY2020")[0] + f"; the FY{fy} 10-K's statement of income for {fy - 2}-{fy} "
                         "(basic shares, as before), in shares, divided by a million; earlier years carried"),
         "normalization": ("the company's operating EPS to 2013 (GAAP earnings excluding the special items each Q4 release lists, every "
                           "one a one-off; each year from the latest release that prints it, the ACN rule); GAAP basic EPS from continuing "
                           "operations from 2014, as the operating measure from the Q1 2014 release also removes the mark-to-market impact "
                           "of commodity hedging activities, a recurring item (a seam); FY2017-FY" + str(fy) + " each pass both one-off "
                           "tests on its Q4 release's listed special items; the ten fiscal years to the latest one; the FY" + str(fy)
                           + f" 10-K reserves Item 6, so {fy - 2}-{fy} from its statement of income and the earlier years carried from "
                           "the latest earlier vintage" + ("; whole millions in the FY2025 10-K, the rounded figures replacing the "
                                                           "earlier exact ones" if fy >= 2025 else "")),
         "pe_window_start": v_old["pe_window_start"],
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${oi5[0]:,.1f}M / total revenues ${rev[0]:,.1f}M ("
                                    + "the statement of income)"),
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income tax expense and equity earnings ${pti[0]:,.1f}M / revenues "
                               f"${trev[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.1f}M / pre-tax income ${pti[0]:,.1f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows from operating activities ${ocf[0]:,.1f}M less construction expenditures ${-capex[0]:,.1f}M "
                      "(the utilities' generation, transmission and distribution build-out)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.1f}M in {fy} (${dps[0]:.2f} a share {dlab}); no "
                              "repurchase program in the statement of cash flows"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share {dlab} in {fy} ({dnote})",
         "groups": [[nm, round(vv[0] / 1000, 3), round((vv[0] / vv[1] - 1) * 100, 1)] for nm, vv, _ in lines_],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of income's revenue lines)",
         "margin_signal_name": "EPS growth (GAAP)",
         "kind": "DURABLE",
         "kind_text": v_old["kind_text"],
         "why": (f"'{WHY_HOLD[fy]}' '{WHY_SEASON[fy]}' (the FY{fy} 10-K's own words; no AEP 10-K of FY2006-FY{fy} uses the word cyclical, "
                 "so DURABLE, the MU rule)"),
         "theme_reads": reads,
         "rows": [rrev, roi5, rcont, rsh, rdps, rtrev, rpti, rtax, rocf, rcapex, rdivp] + [r for _, _, r in lines_]}
    if fy in MINE:          # ENERGY_TRANSITION on the watch list while the 10-K says SWEPCo owns and operates a lignite mine
        v.update(reserves_quote=MINE[fy], transition_quote=CO2[fy])
    if excluded:
        v["eps_excluded"] = excluded
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rsrc}


ONG = {int(y): (e, v_old["eps_sources"][y], None) for y, e in v_old["eps_normalized"].items()}
V = []
carry = {"eps_gaap": dict(v_old["eps_gaap"]), "revenue": dict(v_old["revenue_usd_b"]), "shares": dict(v_old["diluted_shares_m"]),
         "revenue_sources": dict(v_old["revenue_sources"])}
for fy in (2021, 2022, 2023, 2024, 2025):
    v, carry = vintage(fy, ONG, carry)
    assert all(SOURCES.get(x, old["sources"].get(x))["published"] <= v["published"] for x in v["sources"]), (fy, "a vintage cites a later source")
    V.append(v)
for v_ in V:
    for d_ in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources"):
        v_[d_] = dict(sorted(v_[d_].items()))
# the 8-K of 2023-05-26 recasts the FY2022 10-K's balance sheets (the Kentucky operations no longer held for sale): every figure the
# models read from the FY2022 10-K is unchanged in it (asserted), so it is no vintage (the MSFT recast rule needs a figure that moves)
RECAST = "0000004904-23-000081"
pr_, pk_ = path(RECAST, "EX-99.1__*.rows.txt"), K10[2022]
for lab in ("TOTAL REVENUES", OILAB, r"TOTAL BASIC EARNINGS PER SHARE ATTRIBUTABLE TO AEP COMMON SHAREHOLDERS",
            r"WEIGHTED AVERAGE NUMBER OF BASIC AEP COMMON SHARES OUTSTANDING",
            r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAX EXPENSE( \((CREDIT|BENEFIT)\))? AND EQUITY EARNINGS"):
    a_ = row(pr_, lab, start=aep_anchor(pr_, r"^CONSOLIDATED STATEMENTS OF INCOME"))[0]
    b_ = row(pk_, lab, start=aep_anchor(pk_, r"^CONSOLIDATED STATEMENTS OF INCOME"))[0]
    assert a_ == b_, (lab, a_, b_)
for lab in (r"Net Cash Flows from Operating Activities", "Construction Expenditures", "Dividends Paid on Common Stock"):
    assert row(pr_, lab, start=aep_anchor(pr_, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"))[0] == \
        row(pk_, lab, start=aep_anchor(pk_, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"))[0], lab
pq_ = path(RECAST, "8-K__*.rows.txt")
RECAST_Q = quote(pq_, "AEP has recast the following portions of the 2022 Form 10-K to reflect the presentation of the assets and liabilities "
                      "no longer classified as Held for Sale on the balance sheets of AEP and AEPTCo:")

# each Q4 print's GAAP year equals the 10-K's basic EPS (asserted): the 10-K is public the same day, so no print extends a vintage
for p in PRINTS:
    if p["q"] == 4:
        v_ = [x for x in V if x["fy_label"] == f"FY{p['fy'] % 100:02d}"][0]
        assert v_["eps_gaap"][str(p["fy"])] == RELD[(p["fy"], 4)]["fy_eg"][0], (p["quarter"], "the release's year and the 10-K's")

# ── EPS guides: the operating EPS ranges (the company gives no GAAP equivalent; its 'estimated earnings per share on a GAAP basis'
# reflect only the items recorded to date, not a GAAP forecast of the year): every one display only ───────────────────────────────
G = []
UNUSED = ("display only: the operating measure also removes the mark-to-market impact of commodity hedging activities, a recurring item, "
          "and AEP gives no GAAP forecast of the year")
RG = {(2021, 4): [(2022, [4.87, 5.07], "AEP management raised its 2022 operating earnings guidance range to $4.87 to $5.07 per share.")],
      (2022, 1): [(2022, [4.87, 5.07], "AEP management reaffirmed the 2022 operating earnings guidance range of $4.87 to $5.07 per share.")],
      (2022, 2): [(2022, [4.87, 5.07], "AEP management reaffirmed the 2022 operating earnings guidance range of $4.87 to $5.07 per share.")],
      (2022, 3): [(2022, [4.97, 5.07], "AEP management reaffirmed its narrowed 2022 operating earnings guidance range of $4.97 to $5.07 per "
                                       "share.")],
      (2022, 4): [(2023, [5.19, 5.39], "AEP management reaffirms its 2023 operating earnings guidance range of $5.19 to $5.39 per share.")],
      (2023, 1): [(2023, [5.19, 5.39], "AEP management reaffirmed its 2023 operating earnings guidance range of $5.19 to $5.39 per share.")],
      (2023, 2): [(2023, [5.19, 5.39], "AEP management reaffirmed its 2023 operating earnings guidance range of $5.19 to $5.39 per share.")],
      (2023, 3): [(2023, [5.24, 5.34], "AEP management narrowed its 2023 operating earnings guidance range to $5.24 to $5.34 per share.")],
      (2023, 4): [(2024, [5.53, 5.73], "AEP management reaffirms its 2024 operating earnings guidance range of $5.53 to $5.73 per share.")],
      (2024, 1): [(2024, [5.53, 5.73], "AEP management reaffirms its 2024 operating earnings guidance range to $5.53 to $5.73 per share.")],
      (2024, 2): [(2024, [5.53, 5.73], "AEP management reaffirms its 2024 operating earnings guidance range of $5.53 to $5.73 per share.")],
      (2024, 3): [(2024, [5.58, 5.68], "AEP narrowed its 2024 operating earnings guidance range to $5.58 to $5.68 per share."),
                  (2025, [5.75, 5.95], "Announces new long-term growth rate of 6% to 8% based off of 2025 operating earnings guidance of $5.75 "
                                       "to $5.95 per share")],
      (2024, 4): [(2025, [5.75, 5.95], "AEP management reaffirms its 2025 operating earnings guidance range of $5.75 to $5.95 per share.")],
      (2025, 1): [(2025, [5.75, 5.95], "AEP confirmed its 2025 operating earnings guidance range of $5.75 to $5.95 per share and long-term "
                                       "growth rate of 6% to 8%.")],
      (2025, 2): [(2025, [5.75, 5.95], "AEP confirmed its 2025 operating earnings guidance range of $5.75 to $5.95 per share and long-term "
                                       "growth rate of 6% to 8%.")],
      (2025, 3): [(2025, [5.75, 5.95], "AEP confirmed its 2025 operating earnings guidance range of $5.75 to $5.95 per share, guiding to "
                                       "the upper half of the range."),
                  (2026, [6.15, 6.45], "The rapidly accelerating load growth also supports AEP’s 2026 operating earnings guidance of $6.15 to "
                                       "$6.45 per share.")],
      (2025, 4): [(2026, [6.15, 6.45], "AEP management reaffirms its 2026 operating earnings guidance range of $6.15 to $6.45 per share.")],
      (2026, 1): [(2026, [6.15, 6.45], "AEP management reaffirms its 2026 operating earnings guidance range of $6.15 to $6.45 per share.")],
      (2026, 2): [(2026, [6.25, 6.55], "AEP management raised its 2026 operating earnings guidance range to $6.25 to $6.55 per share.")],
      (2026, 3): [(2026, [6.25, 6.55], "Given the strong year-to-date performance, AEP expects full-year 2026 operating earnings to be at or "
                                       "above the high end of the guidance range of $6.25-$6.55 per share and introduced operating earnings "
                                       "guidance ranges of $6.75 to $7.05 per share for 2027 and $7.40 to $7.70 per share for 2028."),
                  (2027, [6.75, 7.05], None), (2028, [7.40, 7.70], None)]}
GQ_RE = re.compile(r"Reflecting (special|certain) items recorded through the (first|second|third) quarter, the estimated earnings per share "
                   r"on a GAAP basis would be \$\d\.\d\d to \$\d\.\d\d per share\.")
for acc, fy, q, *_ in REL:
    p_ = RELD[(fy, q)]["p"]
    assert re.search(r"AEP is not able to provide a corresponding GAAP equivalent for ", text(p_)[0]), (fy, q)
    gm = GQ_RE.search(text(p_)[0])
    assert (gm is None) == (q == 4), (fy, q, "a GAAP figure to date in every Q1-Q3 release, none in a Q4 release")
    prev = None
    for gfy, rng, q_ in RG[(fy, q)]:
        q_ = q_ or prev
        prev = q_
        lo, hi = rng
        assert re.search(rf"\${lo:.2f} ?(to|-) ?\${hi:.2f}", q_), (fy, q, gfy)
        g = {"fy": gfy, "published": SOURCES[RSID[acc]]["published"], "source": RSID[acc], "doc": f"Q{q} {fy} release", "eps_guide": rng,
             "quote": quote(p_, q_), "measure": "operating", "unused": UNUSED}
        if gm and gfy == fy:
            g["gaap_quote"] = quote(p_, gm.group(0))
        G.append(g)
# the 8-K of 2023-04-17 (Item 7.01, the Kentucky sale agreement ended): the 2023 range reaffirmed, an operating range, display only
pg = path(GUIDE8K, "EX-99.1__*.rows.txt")
G.append({"fy": 2023, "published": SOURCES[GSID]["published"], "source": GSID, "doc": f"8-K of {SOURCES[GSID]['published']}",
          "eps_guide": [5.19, 5.39], "measure": "operating", "unused": UNUSED,
          "quote": quote(pg, "AEP’s 2023 operating earnings (non-GAAP) guidance range reaffirmed at $5.19 to $5.39 per share with long-term "
                             "growth rate of 6% to 7%; equity financing forecast remains unchanged")})

f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PRINTS
f["eps_guides"] = old["eps_guides"] + sorted(G, key=lambda g: (g["published"], int(g["source"][2:]), g["fy"]))
f["dividends"] = old["dividends"] + DIV
f["one_off_tests"] = {**old.get("one_off_tests", {}), **ONE_OFF}
f["_doc"] = old["_doc"].replace("and gen_aep_1821.py (2018-2021)", "and gen_aep_1821.py (2018-2021) and gen_aep_2226.py (2022-2026)")
assert f["_doc"] != old["_doc"]
for k in ("guides", "events", "company_names", "rule_t", "price_basis", "splits", "distributions", "eps_guide_basis", "listings",
          "eps_guide_withdrawals", "eps_guide_words"):
    assert f[k] == old[k]
for k, v in old.items():          # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif isinstance(v, dict) and k != "_doc":
        assert all(f[k][kk] == vv for kk, vv in v.items()), k
out = A.out or os.path.join(REPO, "retro", "facts", "AEP.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_aep_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["util_pct"], p["kwh_pct"], p["eps_q"], p["eps_q_prior"], p["stmt"]["published"],
          p["stmt"]["sales_pct"], p["stmt"]["opm_bp"], p.get("fy_actual", {}).get("eps_normalized"))
for d in DIV:
    print("div", d["published"], d["quarterly"])
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys())
for g in G:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], "unused" if "unused" in g else "FIELD")
for y, t in ONE_OFF.items():
    print(t)
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
