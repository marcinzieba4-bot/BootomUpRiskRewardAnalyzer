#!/usr/bin/env python3
"""Extend retro/facts/TMO.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_tmo.py, gen_tmo_1013.py, gen_tmo_1417.py and gen_tmo_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change
is computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are
read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 97745 <dir>
    python3 retro/tools/edgar.py fetch 97745 <dir> --from 2021-12-19 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/tmo/gen_tmo_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/TMO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tmo_2226.json

--facts-in is the 2008-2021 sheet gen_tmo_1821.py writes (default: retro/facts/TMO.json, which must then hold 2008-2021 only).
What the batch reads and decides is in retro/README.md, "TMO 2022-2026".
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
CIK = 97745
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("TMO")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "TMO.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
assert any(s["published"] >= "2021-01-01" for s in old["sources"].values()), "--facts-in must hold 2018-2021"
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


JOINED = {}


def joined(p):
    if p not in JOINED:
        JOINED[p] = norm(" ".join(lines(p)))
    return JOINED[p]


def sentences(p, rx):
    """(2022-2026) every distinct sentence of the filing (whitespace collapsed, split at '. ', '|' and bullets) that contains a match of
    the regex; found by keyword first, so no regex backtracks over a whole 10-K."""
    out = set()
    for s in re.split(r"(?<=\.) |\s?\|\s?|•", joined(p)):
        if re.search(rx, s):
            out.add(s.strip())
    return sorted(out)


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def find(p, pattern):
    """The one sentence of the filing matching a regex (whitespace collapsed), quoted."""
    hits = sorted(set(re.findall(pattern, joined(p))))
    assert len(hits) == 1, (os.path.basename(p), pattern, hits[:3])
    return quote(p, hits[0])


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [re.sub(r"^\$ ?", "", c.strip()) for c in line.split("|")]   # (2014-2017) some releases print "$ 3,918.8"


NUMCELL = re.compile(r"^\(?-?[\d,]*\.?\d+\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1, stop=None, start=0):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), before any line matching `stop`, whose other cells are numbers; returns (numbers, the row's text)."""
    ls = lines(p)
    i = start                          # (2022-2026) a line index to start from (the Q4 releases' second statement)
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        if stop and k > i and re.search(stop, ls[k]):
            break
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c and not c.endswith("%")]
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
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when

SOURCES = {}
_n = [max(int(k[2:]) for k in old["sources"])]


def src(acc, title, supports):
    _n[0] += 1
    sid = f"TF{_n[0]}"
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def pcts(p, start, label, stop=None):
    """A percentage row of an organic growth table ('Revenue growth | 19%', '(3)%' negative), at or after line `start`."""
    ls = lines(p)
    for k in range(start, min(start + 14, len(ls))):
        cs = [c.strip() for c in ls[k].split("|")]
        if re.fullmatch(label, cs[0]) and len(cs) == 2 and re.fullmatch(r"\(?-?\d+\)?%", cs[1]):
            CHECK.setdefault(p, []).append(ls[k])
            v = cs[1].rstrip("%")
            return (-float(v.strip("()")) if v.startswith("(") else float(v)) + 0.0, ls[k]
    raise AssertionError((os.path.basename(p), label, start))


def line_at(p, pattern, nth=1, after=0):
    """The index of the nth line at or after `after` matching a regex."""
    hits = [k for k, ln in enumerate(lines(p)) if k >= after and re.search(pattern, ln)]
    assert len(hits) >= nth, (os.path.basename(p), pattern, nth)
    return hits[nth - 1]


# ── sources: the five 10-Ks (FY2021-FY2025), the twenty releases (Q4 2021-Q3 2026) and the five Q1 10-Qs that first state each new
# dividend rate, numbered by publication. No 8-K of 2022-2026 other than the releases states a guided number (below) ──
TK = {2021: ("0000097745-22-000011", "10-K__tmo-20211231.rows.txt"), 2022: ("0000097745-23-000008", "10-K__tmo-20221231.rows.txt"),
      2023: ("0000097745-24-000007", "10-K__tmo-20231231.rows.txt"), 2024: ("0000097745-25-000010", "10-K__tmo-20241231.rows.txt"),
      2025: ("0000097745-26-000018", "10-K__tmo-20251231.rows.txt")}
REL = {"Q4 2021": "0000097745-22-000003", "Q1 2022": "0000097745-22-000022", "Q2 2022": "0000097745-22-000044",
       "Q3 2022": "0000097745-22-000053", "Q4 2022": "0000097745-23-000003", "Q1 2023": "0001628280-23-013041",
       "Q2 2023": "0000097745-23-000054", "Q3 2023": "0000097745-23-000065", "Q4 2023": "0000097745-24-000003",
       "Q1 2024": "0000097745-24-000019", "Q2 2024": "0000097745-24-000036", "Q3 2024": "0000097745-24-000043",
       "Q4 2024": "0000097745-25-000003", "Q1 2025": "0000097745-25-000034", "Q2 2025": "0000097745-25-000093",
       "Q3 2025": "0000097745-25-000150", "Q4 2025": "0000097745-26-000012", "Q1 2026": "0000097745-26-000086",
       "Q2 2026": "0000097745-26-000138", "Q3 2026": "0000097745-26-000173"}
TQ = {2022: "0000097745-22-000027", 2023: "0000097745-23-000033", 2024: "0000097745-24-000023", 2025: "0000097745-25-000041",
      2026: "0000097745-26-000092"}
D, SID, RP, RSRC, QP, QSRC = {}, {}, {}, {}, {}, {}
_order = sorted([(ROWS[a][1], "rel", q, a) for q, a in REL.items()] + [(ROWS[a][1], "10k", y, a) for y, (a, _) in TK.items()]
                + [(ROWS[a][1], "10q", y, a) for y, a in TQ.items()])
for _, kind, k, acc in _order:
    if kind == "rel":
        RP[k] = path(acc, "EX-99*.rows.txt")
        RSRC[k] = src(acc, f"Thermo Fisher Scientific {k} earnings release (8-K Item 2.02, exhibit 99.1)",
                      f"the {k} print: the statement of income, the revenue growth and its organic, currency and acquisition components, "
                      f"the outlook")
    elif kind == "10k":
        D[k] = path(acc, TK[k][1])
        SID[k] = src(acc, f"Thermo Fisher Scientific Inc. FY{k} 10-K", f"history vintage FY{k}")
    else:
        QP[k] = path(acc, "10-Q__*.rows.txt")
        QSRC[k] = src(acc, f"Thermo Fisher Scientific Inc. Q1 {k} 10-Q", "the quarter's dividend declared per share")
assert all(ROWS[a][2] == "8-K" and "2.02" in ROWS[a][5] for a in REL.values()) and all(ROWS[a][2] == "10-K" for a, _ in TK.values())
assert all(ROWS[a][2] == "10-Q" for a in TQ.values())

# the filings that add nothing a field takes (read by their items and exhibits): officers, directors and meetings (5.02, 5.04, 5.07,
# 8-K/A 5.02), the commercial paper program (8.01 of 2022-01-07), the notes' redemptions, underwriting agreements and offerings (7.01
# of 2022-01-21 and 2023-08-08; 1.01 and 8.01 of 2022-10-20, 2022-11-21, 2023-08-10, 2023-12-05, 2025-10-07, 2025-12-01 and
# 2026-02-12), and the acquisitions, each text until it closes and then in the figures as published: Olink (agreement 8.01 of
# 2023-10-17, tender result 8.01 of 2024-07-10), Solventum's purification and filtration business (agreement 8.01 of 2025-02-25,
# close 8.01 of 2025-09-02) and Clario (agreement 8.01 of 2025-10-29, close 8.01 of 2026-03-24); their EPS effects are adjusted EPS
NOTHING = {
    "0001104659-22-002262": ("8-K__*.rows.txt", r"On or about January 10, 2022, the Company intends to increase the size of its U\.S\. "
                                                r"commercial paper program"),
    "0001193125-22-014316": ("8-K__*.rows.txt", r"The Company intends to fund the aggregate redemption price using cash on hand\."),
    "0000950157-23-001058": ("EX-99.1*.rows.txt", r"In the first full year of ownership, the transaction is expected to be dilutive to "
                                                  r"adjusted EPS1? by \$0\.17\."),
    "0000950157-24-000978": ("8-K__*.rows.txt", r"On July 10, 2024, Thermo Fisher Scientific Inc\. \(“Thermo Fisher”\) issued a press "
                                                r"release announcing the expiration and results of the previously announced tender offer"),
    "0000097745-25-000016": ("8-K__*.rows.txt", r"Thermo Fisher agreed to acquire Solventum’s purification and filtration business for "
                                                r"approximately \$4\.1 billion in cash\."),
    "0000097745-25-000111": ("EX-99.1*.rows.txt", r"In the first year of ownership, the transaction is expected to be dilutive to adjusted "
                                                  r"earnings per share \(EPS\)2? by \$0\.06\."),
    "0000097745-25-000156": ("EX-99.1*.rows.txt", r"The acquisition is immediately accretive to Thermo Fisher’s adjusted operating margin "
                                                  r"and adds \$0\.45 of adjusted EPS1? in the first year after close\."),
    "0001140361-26-005014": ("8-K__*.rows.txt", r"The Company intends to use the net proceeds of the Offering to pay a portion of the cash "
                                                r"consideration payable for the previously announced acquisition of Clario Holdings, Inc\."),
    "0000097745-26-000066": ("EX-99.1*.rows.txt", r"Details on the positive impact on Thermo Fisher’s 2026 financials will be provided on "
                                                  r"the upcoming first quarter earnings call\."),
}
for acc, (pat, rx) in NOTHING.items():
    p = path(acc, pat)
    hits = sorted(set(re.findall(rx, joined(p))))
    assert len(hits) == 1, (acc, rx, hits)
    quote(p, hits[0])
    assert pub(acc)[0] <= CUT

# ── the history. Every 10-K of the range reserves Item 6 ("Item 6. Reserved"), so each vintage's three years come from its statement of
# income (the FY2020 encoding), the earlier years carried from the latest earlier vintage; whole millions as published ──
STI = r"^CONSOLIDATED STATEMENTS? OF INCOME$"
TAXL = r"(?i)(Provision for|Benefit from/\(provision for\)) income taxes"


def statement(p, last):
    rv, t1 = row(p, r"Total revenues", STI)
    oi, t2 = row(p, r"(?i)Operating income", STI)
    pt, _ = row(p, r"(?i)Income before income taxes", STI)
    tx, t3 = row(p, TAXL, STI)
    k0 = line_at(p, STI)
    k1 = next(k for k in range(k0, len(lines(p))) if re.match(r"^The accompanying notes", lines(p)[k]))
    assert not [ln for ln in lines(p)[k0:k1] if "iscontinued" in ln], last   # no discontinued operations: one EPS
    ep, t4 = row(p, r"Diluted", STI, after=r"^Earnings per share attributable to Thermo Fisher Scientific Inc\.")
    ni, t6 = row(p, r"Net income attributable to Thermo Fisher Scientific Inc\.", STI)
    sh, t5 = row(p, r"Diluted", STI, after=r"^Weighted average shares")
    rs, t7 = row(p, r"Restructuring and other costs( \(income\))?", STI)
    yrs = [last - i for i in range(3)]
    z = lambda v: dict(zip(yrs, v))
    return {"rev": z(rv), "oi": z(oi), "pt": z(pt), "tx": z(tx), "eps": z(ep), "ni": z(ni), "rs": z(rs),
            "sh": {y: round(x, 1) for y, x in z(sh).items()}, "rows": [t1, t2, t3, t4, t5, t6, t7]}


ST = {y: statement(D[y], y) for y in TK}
for y in TK:
    assert quote(D[y], "Item 6. Reserved") and not [ln for ln in lines(D[y]) if re.match(r"^Item 6\.( \|)? ?Selected Financial Data$", ln)]
assert {y: ST[y]["eps"][y] for y in TK} == {2021: 19.46, 2022: 17.63, 2023: 15.45, 2024: 16.53, 2025: 17.74}, ST
lv = old["history_vintages"][-1]
for y in (2019, 2020):                # the FY2021 10-K repeats the FY2020 10-K's years
    assert ST[2021]["eps"][y] == lv["eps_normalized"][str(y)] and abs(ST[2021]["rev"][y] / 1000 - lv["revenue_usd_b"][str(y)]) < 0.0006, y
    assert ST[2021]["sh"][y] == lv["diluted_shares_m"][str(y)], y
for y in TK:                          # each later 10-K repeats the earlier ones' years
    for yy in ST[y]["eps"]:
        for z in TK:
            if z > y and yy in ST[z]["eps"]:
                for k in ("eps", "rev", "sh", "ni"):
                    assert ST[z][k][yy] == ST[y][k][yy], (y, z, yy, k)

# the one-off test (the AAPL FY2002 test and its mirror) on the statement of income's "Restructuring and other costs" (Item 6 reserved:
# the FY2020 encoding) against the year's net income attributable to Thermo Fisher; every year is far under half. FY2021's $570
# million loss on the early extinguishment of debt (the Q4 2021 release's footnote) would not change it.
ITEMS = {}
for y in TK:
    r = ST[y]["rs"][y]
    ni = ST[y]["ni"][y]
    ITEMS[y] = {"charges_m": r, "gains_m": 0.0, "income_m": ni, "eps": ST[y]["eps"][y], "source": SID[y], "net_charges_m": r,
                "distorted": r > ni, "quote": ST[y]["rows"][6] + " (the statement of income; Item 6 reserved)"}
    assert not ITEMS[y]["distorted"] and r < ni / 2, (y, ITEMS[y])
assert [ITEMS[y]["net_charges_m"] for y in TK] == [197.0, 114.0, 459.0, 379.0, 362.0], ITEMS
TABLES = [(SOURCES[SID[y]]["published"], SID[y], y) for y in TK]
assert [t[0] for t in TABLES] == sorted(t[0] for t in TABLES)

# ── the prints: each release's statement of income (three months; the year-ago column as the release shows it) and its revenue growth
# with organic growth as the release states it (raw organic_stated) and its currency and acquisition components: the Q4 2021 release in
# its revenue paragraph, the later ones in their 'Organic (and Core organic) revenue growth' table (Core organic growth, which also
# leaves out COVID-19 testing revenue and adds PPD as though owned from January 1, 2021, is display only) ──
SI = r"^Condensed Consolidated Statements? of Income"
SIS = r"^Reconciliation of adjusted"
ORGT = r"^Organic (and Core organic )?revenue growth \| (Three months|Twelve months|Year) ended"
RG, AQ, FXL = r"Revenue growth", r"(Impact of )?[Aa]cquisitions(/divestitures)?", r"(Impact of )?[Cc]urrency translation"
ORL = r"Organic revenue growth(\*)?( \(non-GAAP measure\))?( \*)?"
CORL = r"Core organic revenue growth( \(non-GAAP measure\))?( \*)?"


def statement_q(p, start):
    rv, t_rv = row(p, r"Revenues", start=start, stop=SIS)
    oi, t_oi = row(p, r"(?i)Operating income", start=start, stop=SIS)
    pt, t_pt = row(p, r"(?i)Income before income taxes", start=start, stop=SIS)
    tx, t_tx = row(p, TAXL + r"( \([a-z]\))?", start=start, stop=SIS)
    k1 = next(k for k in range(start, len(lines(p))) if re.search(SIS, lines(p)[k]))
    assert not [ln for ln in lines(p)[start:k1] if "iscontinued" in ln], os.path.basename(p)
    ep, t_ep = row(p, r"Diluted", start=start, after=r"^Earnings per share attributable to Thermo Fisher Scientific Inc\.:", stop=SIS)
    sh, t_sh = row(p, r"Diluted", start=start, after=r"^Weighted average shares:", stop=SIS)
    return rv, oi, pt, tx, ep, sh, [t_rv, t_oi, t_pt, t_ep, t_sh, t_tx]


def organic_table(p, period):
    k = line_at(p, ORGT.replace(r"(Three months|Twelve months|Year)", period))
    tot, t1 = pcts(p, k, RG)
    acq, t2 = pcts(p, k, AQ)
    fx, t3 = pcts(p, k, FXL)
    org, t4 = pcts(p, k, ORL)
    try:
        core, t5 = pcts(p, k, CORL)
    except AssertionError:
        core, t5 = None, None
    assert abs(tot - acq - fx - org) <= 1.0, (os.path.basename(p), tot, acq, fx, org)
    return tot, fx, acq, org, core, [t for t in (t1, t2, t3, t4, t5) if t]


QS = list(REL)
SENT = {q: lines(RP[q])[line_at(RP[q], r"^Revenue for the (quarter|(first|second|third|fourth) quarter of 20\d\d)")] for q in QS}
SENT_FY = {q: lines(RP[q])[line_at(RP[q], r"^Revenue for the full year")] for q in QS if q.startswith("Q4")}
Q421 = quote(RP["Q4 2021"], "Revenue for the quarter grew 1% to $10.70 billion in 2021, versus $10.55 billion in 2020. Organic revenue "
                            "decreased 4%, acquisitions increased revenue by 6% and currency translation decreased revenue by 1%.")
Q421FY = quote(RP["Q4 2021"], "Revenue for the full year grew 22% to $39.21 billion in 2021, versus $32.22 billion in 2020. Organic revenue "
                              "growth was 17%, acquisitions increased revenue by 3%, and currency translation increased revenue by 2%.")
NOTE = {"Q4 2021": "; PPD from December 8, 2021 and the COVID-19 response revenue in, as published",
        "Q1 2022": "; PPD and the COVID-19 testing revenue in, as published", "Q2 2022": "; PPD in, as published",
        "Q3 2022": "; PPD in, as published", "Q4 2022": "; PPD in, as published",
        "Q1 2023": "; The Binding Site from January 2023 in, as published",
        "Q3 2023": "; CorEvitas from August 2023 in, as published",
        "Q3 2024": "; Olink from July 10, 2024 in, as published",
        "Q3 2025": "; the purification and filtration business acquired from Solventum on September 1, 2025 in, as published",
        "Q1 2026": "; Clario from March 24, 2026 in, as published",
        "Q2 2026": "; Clario in, as published", "Q3 2026": "; Clario in, as published"}
PRINTS = []
for i, q in enumerate(QS):
    p = RP[q]
    sid = RSRC[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = (QS[i + 1] if i + 1 < len(QS) else "Q4 2026") + " print"
    k0 = line_at(p, SI)
    rv, oi, pt, tx, ep, sh, rows_ = statement_q(p, k0)
    sent = quote(p, SENT[q])
    if q == "Q4 2021":
        tot, fx, acq, org_st, core, trows = 1.0, -1.0, 6.0, -4.0, None, []
        basis, said = "as reported, PPD from December 8, 2021", Q421
    else:
        tot, fx, acq, org_st, core, trows = organic_table(p, "Three months")
        basis = "as reported"
        said = sent
    assert abs(pct1(rv[1], rv[0]) - tot) <= 1.0, (q, pct1(rv[1], rv[0]), tot)
    m, m0 = round(oi[0] / rv[0] * 100, 2), round(oi[1] / rv[1] * 100, 2)
    t, t0 = round(pt[0] / rv[0] * 100, 2), round(pt[1] / rv[1] * 100, 2)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": ep[0], "eps_q_prior": ep[1], "dil_sh_m": sh[0], "growth_pct": tot, "fx_pct": fx, "acq_pct": acq,
           "organic_stated": org_st}
    core_txt = "" if core is None else f"; Core organic {core:+g}%, display only"
    tab = f"; the table: '{' / '.join(trows)}'" if trows else ""
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"], "raw": raw,
           "sales_b": round(rv[0] / 1000, 4), "sales_pct": pct1(rv[1], rv[0]), "organic_pct": org_st,
           "opm": m, "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1),
           "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": pct1(ep[1], ep[0]), "diluted_shares_m": sh[0],
           "rows": rows_[:5] + trows, "next_print": nxt,
           "organic_note": (f"organic {org_st:+g}% as the release states it ({basis}; currency {fx:+g}%, acquisitions {acq:+g}%"
                            f"{core_txt}) (the release: '{said}'{tab})"),
           "note": "GAAP figures as the release reports them (diluted EPS attributable to Thermo Fisher; no discontinued operations), "
                   "the year-ago quarter from its own column" + NOTE.get(q, "")}
    PRINTS.append(pr_)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["organic_pct"] for q in QS] == [-4, 3, 3, -1, -3, -8, -3, -3, -7, -4, -1, 0, 4, 1, 2, 3, 3, 1, 5, 6], \
    [P[q]["organic_pct"] for q in QS]
assert [P[q]["eps_q"] for q in QS] == [4.17, 5.61, 4.22, 3.79, 4.01, 3.32, 3.51, 4.42, 4.20, 3.46, 4.04, 4.25, 4.78, 3.98, 4.28, 4.27,
                                       5.21, 4.43, 4.68, 4.64], [P[q]["eps_q"] for q in QS]

# a Q4 print's full-year actuals (the release's twelve-month statement, the second statement of income): they extend the history until
# the 10-K (the rollover rule), with the year's organic growth as the release states it
for q in [q for q in QS if q.startswith("Q4")]:
    fy = int(q[3:])
    p = RP[q]
    k2 = line_at(p, SI, nth=2)
    rv, oi, pt, tx, ep, sh, rows_ = statement_q(p, k2)
    if q == "Q4 2021":
        tot, fx, acq, org_st, core, trows = 22.0, 2.0, 3.0, 17.0, None, []
        said = Q421FY
    else:
        tot, fx, acq, org_st, core, trows = organic_table(p, "(Twelve months|Year)")
        said = quote(p, SENT_FY[q])
    assert abs(pct1(rv[1], rv[0]) - tot) <= 1.0, (q, pct1(rv[1], rv[0]), tot)
    core_txt = "" if core is None else f"; Core organic {core:+g}%, display only"
    tab = f"; the table: '{' / '.join(trows)}'" if trows else ""
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ep[0], "revenue_usd_b": round(rv[0] / 1000, 4),
        "diluted_shares_m": sh[0], "op_margin": round(oi[0] / rv[0] * 100, 2), "pretax_margin": round(pt[0] / rv[0] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes on revenues, as reported ({P[q]['source']})",
        "tax_rate": round(-tx[0] / pt[0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(rv[1], rv[0]), "organic_growth": org_st,
        "organic_note": f"organic {org_st:+g}% as the release states it (as reported; currency {fx:+g}%, acquisitions {acq:+g}%"
                        f"{core_txt}): '{said}'{tab}",
        "sales_note": "acquisitions in, as published",
        "normalization_note": f"FY{fy % 100:02d} ${ep[0]:.2f}, the {q} release's twelve-month statement (GAAP)",
        "rows": [rows_[0], rows_[3], rows_[5]] + trows}
    assert tx[0] < 0, q
    assert ep[0] == ST[fy]["eps"][fy] and rv[0] == ST[fy]["rev"][fy] and sh[0] == ST[fy]["sh"][fy], (q, ep[0], rv[0], sh[0])   # the 10-K repeats it
assert [P[q]["fy_actual"]["eps_normalized"] for q in QS if q.startswith("Q4")] == [19.46, 17.63, 15.45, 16.53, 17.74]
assert [P[q]["fy_actual"]["organic_growth"] for q in QS if q.startswith("Q4")] == [17, 0, -5, 0, 2]

# ── the vintages ──
PUB = {sid: SOURCES[sid]["published"] for sid in SOURCES}
PUB.update({sid: old["sources"][sid]["published"] for sid in old["sources"]})
WHYQ, RFQ, RF2Q, CYCQ, ECOQ, PETQ, CLIMQ, ONLINEQ = {}, {}, {}, {}, {}, {}, {}, {}
CLOUDQ, AIQ, BATQ, BUYQ, ORGQ = {}, {}, {}, {}, {}
for y in TK:
    p = D[y]
    j = joined(p).lower()
    WHYQ[y] = quote(p, "Our Mission is to enable our customers to make the world healthier, cleaner and safer.")
    RFQ[y] = quote(p, "Demand for some of our products depends on capital spending policies of our customers and on government funding "
                      "policies.")
    RF2Q[y] = find(p, r"Many factors, including public policy spending priorities[^.]*product and economic cycles, have[^.]*capital "
                      r"spending policies of these entities\.")
    CYCQ[y] = (find(p, r"Our growth would (?:suffer|be impacted) if the markets into which we sell our products and services decline, do "
                       r"not grow as anticipated or experience cyclicality\."),
               quote(p, "Certain of our businesses operate in industries that may experience periodic, cyclical downturns."))
    assert len(re.findall(r"cyclical", j)) == 2, y
    for w in ("streaming", "internet", "greenhouse", "oil and gas", "reserves of oil", "fossil", "electric vehicle", "crypto",
              "blockchain", "digital currenc", "digital asset", "glp-1", "glp1", "obesity", "weight loss", "weight-loss", "semaglutide",
              "tirzepatide"):
        assert w not in j, (y, w)
    ECOQ[y] = find(p, r"The company’s references to strategic (?:growth )?investments generally refer to targeted spending for enhancing "
                      r"commercial capabilities, including expansion of geographic sales reach and e-commerce platforms[^.]*\.")
    assert len(re.findall(r"e-commerce", j)) == 1, y
    PETQ[y] = quote(p, "Our primary commodity exposures are for fuel, petroleum-based resins and steel.")
    ONLINEQ[y] = quote(p, "We provide multiple programs at all career levels, from online learning for all colleagues through Thermo "
                          "Fisher University, to focused trainings for managers at various experience levels, to our Global Leadership "
                          "Program for executives.")
    assert len(re.findall(r"\bonline\b", j)) == 1, y
    CLIMQ[y] = [quote(p, s) for s in sentences(p, r"climate change")]
    assert len(CLIMQ[y]) == {2021: 1, 2022: 2, 2023: 2, 2024: 1, 2025: 1}[y], (y, CLIMQ[y])
    clouds = sentences(p, r"\bcloud")
    assert len(clouds) == (0 if y < 2023 else 2), (y, clouds)
    CLOUDQ[y] = [quote(p, s) for s in clouds]
    ais = sentences(p, r"artificial intelligence|\bAI\b|machine learning")
    assert len(ais) == {2021: 0, 2022: 0, 2023: 1, 2024: 3, 2025: 14}[y], (y, len(ais), ais)
    AIQ[y] = [quote(p, s) for s in ais]
    bats = sentences(p, r"\bbatter")
    assert len(bats) == (0 if y < 2025 else 1), (y, bats)
    BATQ[y] = [quote(p, s) for s in bats]
    k = line_at(p, r"^Organic Revenue Growth$")
    tot, _ = pcts(p, k, r"Revenue growth")
    acq, _ = pcts(p, k, r"Impact of acquisitions")
    fx, _ = pcts(p, k, r"Impact of currency translation")
    org, t_org = pcts(p, k, ORL)
    ORGQ[y] = (org, t_org, f"revenue growth {tot:+g}%, acquisitions {acq:+g}%, currency {fx:+g}%")
assert [ORGQ[y][0] for y in TK] == [17, 0, -5, 0, 2], ORGQ
AI_KEY = {2023: "particularly with the advancement of artificial intelligence",
          2024: "Competitive factors include technological innovation, including the increased adoption and use of artificial intelligence",
          2025: "Failure to keep pace with rapid developments in AI technologies could adversely affect our competitive position"}
AI_TOOL = quote(D[2025], "For example, we are incorporating AI and machine learning technologies into our products, services and internal "
                         "processes.")
for y, s in AI_KEY.items():
    assert any(s in a for a in AIQ[y]), (y, s)
BUYQ = {2021: quote(D[2021], "On September 23, 2021, the Board of Directors authorized the repurchase of up to $3.00 billion of the company’s "
                             "common stock. Early in the first quarter of 2022, the company repurchased $2.00 billion of the company's common "
                             "stock. At February 24, 2022, $1.00 billion was available for future repurchases of the company’s common stock "
                             "under this authorization."),
        2022: quote(D[2022], "On November 10, 2022, the Board of Directors authorized the repurchase of up to $4.00 billion of the company’s "
                             "common stock. Early in the first quarter of 2023, the company repurchased $3.00 billion of the company’s common "
                             "stock (5.2 million shares). At February 23, 2023, $1.00 billion was available for future repurchases of the "
                             "company’s common stock under this authorization."),
        2023: quote(D[2023], "On November 14, 2023, the Board of Directors announced that it replaced the existing authorization to "
                             "repurchase the company’s common stock, of which $1.00 billion was remaining, with a new authorization to "
                             "repurchase up to $4.00 billion of the company’s common stock. Early in the first quarter of 2024, the company "
                             "repurchased $3.00 billion (5.5 million shares) of the company's common stock. At February 22, 2024, $1.00 "
                             "billion was available for future repurchases of the company’s common stock under this authorization."),
        2024: quote(D[2024], "On November 15, 2024, the Board of Directors announced that it replaced the existing authorization to "
                             "repurchase the company’s common stock, of which $1.00 billion was remaining, with a new authorization to "
                             "repurchase up to $4.00 billion of the company’s common stock. Early in the first quarter of 2025, the company "
                             "repurchased $2.00 billion of the company’s common stock (3.6 million shares). At February 20, 2025, $1.00 "
                             "billion was available for future repurchases of the company’s common stock under this authorization."),
        2025: quote(D[2025], "On November 6, 2025, the Board of Directors authorized the repurchase of up to $5.00 billion the company’s "
                             "common stock. Early in the first quarter of 2026, the company repurchased $3.00 billion (4.9 million shares). "
                             "At February 26, 2026, $2.00 billion was available for future repurchases of the company’s common stock under "
                             "this authorization.")}
SEGS = ("Life Sciences Solutions", "Analytical Instruments", "Specialty Diagnostics", "Laboratory Products and Biopharma Services")


def groups(p, y):
    out, tot = [], 0.0
    for name in SEGS:
        v, _ = row(p, re.escape(name), r"^(Results of Operations \(continued\)|Segment Results)$", n=2)
        out.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
        tot += v[0]
    el, _ = row(p, r"Eliminations", r"^(Results of Operations \(continued\)|Segment Results)$", n=2)
    cr, _ = row(p, r"Consolidated revenues", r"^(Results of Operations \(continued\)|Segment Results)$", n=2)
    assert abs(tot + el[0] - cr[0]) <= 1 and cr[0] == ST[y]["rev"][y], (y, tot, el, cr)   # (FY2024) whole millions, rounding
    return out


def theme_note(y):
    clim = " ".join(f"'{s}'" for s in CLIMQ[y])
    return (f"no Thermo Fisher 10-K of FY2013-FY{y} names streaming, internet competition or oil and gas; the FY{y} 10-K's climate change "
            f"words are {'an ESG disclosure matter' if y == 2021 else 'a natural disaster risk to its operations and an ESG disclosure matter' if y < 2024 else 'a natural disaster risk to its operations'} "
            f"({clim}), not the reserves or refining ENERGY_TRANSITION is scoped to (Thermo Fisher holds none; its petroleum is a commodity "
            f"it buys: '{PETQ[y]}'); its one e-commerce is its own sales channel ('{ECOQ[y]}'), not the displacement of physical retail "
            f"ECOMMERCE is scoped to; its one 'online' is its colleagues' training ('{ONLINEQ[y]}')")


def cloud_note(y):
    if not CLOUDQ[y]:
        return f"the FY{y} 10-K does not name cloud computing (the word 'cloud' does not occur in it)"
    return (f"the FY{y} 10-K names cloud only as services provided to Thermo Fisher, in its cybersecurity risk factor ("
            + " ".join(f"'{s}'" for s in CLOUDQ[y]) + "): a user of cloud services, not the on-premise hardware, storage or data-center "
            "business CLOUD is scoped to")


def ev_note(y):
    if not BATQ[y]:
        return (f"the FY{y} 10-K names no electric vehicle, battery or combustion-engine business (none of the words occurs in it), so EV, "
                f"scoped to vehicle powertrains, parts and fuel retail, names nothing Thermo Fisher sells")
    return (f"the FY{y} 10-K's one battery is a market its acquired filtration business serves ('{BATQ[y][0]}'), not a vehicle "
            f"powertrain, part or fuel retail business EV is scoped to; it names no electric vehicle")


def ai_note(y):
    base = ("GENAI is scoped to generative or autonomous AI substituting a core product (software seats, IT services and BPO hours, "
            "professional information, search, education content, mobility), which names no instrument, consumable, diagnostic or "
            "pharma and clinical research service Thermo Fisher sells")
    if not AIQ[y]:
        return f"the FY{y} 10-K names no artificial intelligence (none of the words occurs in it); {base}"
    key = next(a for a in AIQ[y] if AI_KEY[y] in a)
    extra = f" and the tool it adopts ('{AI_TOOL}')" if y == 2025 else ""
    return (f"the FY{y} 10-K names AI as {'a cyber threat' if y == 2023 else 'a competitive factor'} ('{key}'){extra}, not as a "
            f"substitute for what it sells; {base}")


def glp1_note(y):
    return (f"the FY{y} 10-K names no GLP-1 drug, obesity or weight loss (none of the words occurs in it), and GLP1 is scoped to snacks, "
            f"beverages and sleep-apnea, diabetes and cardio devices")


eps = {int(k): v for k, v in lv["eps_normalized"].items()}
eps_src = {int(k): v for k, v in lv["eps_sources"].items()}
rev = {int(k): v for k, v in lv["revenue_usd_b"].items()}
sh = {int(k): v for k, v in lv["diluted_shares_m"].items()}
sh_src = {}
for k in sh:                          # the earlier vintages' share sources, from their publication dates
    sh_src[k] = next(s for s in lv["sources"] if PUB[s] == lv["shares_published"][str(k)])
OOT = {**{int(k): v for k, v in old["one_off_tests"].items()}, **ITEMS}


def kept(k):
    t = OOT[k]
    if k <= 2020:
        return None
    return (f"FY{k % 100:02d} kept: its ${t['charges_m']:.1f}M of restructuring and other costs on the statement of income (Item 6 reserved) "
            f"are under its ${t['income_m']:,.1f}M net income")


old_norm = lv["normalization"]
VINT = []
for pubd, sid, y in TABLES:
    t = ST[y]
    p = D[y]
    for yy in t["eps"]:
        eps[yy], rev[yy], eps_src[yy] = t["eps"][yy], round(t["rev"][yy] / 1000, 4), sid
    for yy, v in t["sh"].items():
        sh[yy], sh_src[yy] = v, sid
    yrs = [yy for yy in sorted(eps) if yy > y - 10]
    ocf, _ = row(p, r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENTS? OF CASH FLOWS$")
    cap, _ = row(p, r"Purchases? of property, plant and equipment", r"^CONSOLIDATED STATEMENTS? OF CASH FLOWS$")
    srcs = sorted({eps_src[k] for k in yrs} | {sh_src[k] for k in yrs} - {sid}, key=lambda s: int(s[2:]))
    v = {"published": pubd, "sources": [sid] + [s for s in srcs if s != sid],
         "company": "Thermo Fisher Scientific Inc.", "exchange": "NYSE",
         "business_line": lv["business_line"],
         "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
         "eps_normalized": {str(k): eps[k] for k in yrs},
         "eps_published": {str(k): PUB[eps_src[k]] for k in yrs}, "eps_sources": {str(k): eps_src[k] for k in yrs},
         "eps_first_excluded": {},
         "normalization": "GAAP diluted EPS from continuing operations before the extraordinary item and the cumulative effect, each year "
                          "from the latest filing that reports it (the company's adjusted EPS also removes the recurring amortization of "
                          "acquisition-related intangible assets: the AVGO, PFE and V rule); "
                          + "; ".join(kept(k) for k in sorted(OOT) if k in yrs and k > 2020)
                          + f"; from the FY2021 10-K (Item 6 reserved, no discontinued operations) each 10-K's three years from its "
                            f"statement of income, the earlier years from the latest earlier vintage; FY21-FY22 with the COVID-19 "
                            f"response revenue and FY22 on with PPD in, as published (operating results, not listed items)",
         "revenue_usd_b": {str(k): rev[k] for k in yrs},
         "diluted_shares_m": {str(k): sh[k] for k in yrs}, "shares_published": {str(k): PUB[sh_src[k]] for k in yrs},
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": round(t["oi"][y] / t["rev"][y] * 100, 2),
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income on revenues, as reported",
         "prev_fy_pretax_margin": round(t["pt"][y] / t["rev"][y] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on revenues, as reported",
         "tax_rate": round(-t["tx"][y] / t["pt"][y], 4),
         "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(t["rev"][y - 1], t["rev"][y]), "sales_note": "acquisitions in, as published",
         "prev_fy_organic_growth": ORGQ[y][0],
         "prev_fy_organic_note": f"the FY{y} 10-K's organic revenue growth table ({ORGQ[y][2]}): '{ORGQ[y][1]}'",
         "dividend_annual": {2021: 1.04, 2022: 1.20, 2023: 1.40, 2024: 1.56, 2025: 1.72}[y],
         "dividend_note": "the rate in force is the latest dividend fact",
         "groups": groups(p, y),
         "groups_basis": f"{y} revenues by business segment",
         "kind": "CYCLICAL",
         "why": (f"'{WHYQ[y]}' The capital spending risk factor: '{RFQ[y]}' '{RF2Q[y]}'; the market risk factor: '{CYCQ[y][0]}' "
                 f"'{CYCQ[y][1]}' (CYCLICAL: the 10-K calls certain of its businesses' industries cyclical, the HON and UPS rule; label "
                 f"only)"),
         "cloud_note": cloud_note(y), "theme_note": theme_note(y), "ev_note": ev_note(y),
         "crypto_note": (f"the FY{y} 10-K names no cryptocurrency, blockchain or digital currency (none of the words occurs in it), and "
                         f"CRYPTO is scoped to payments networks, banks, exchanges and remittance"),
         "ai_note": ai_note(y), "glp1_note": glp1_note(y),
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUYQ[y].replace("’", "'"),
         "pe_window_start": "2000-01-02", "recast": False}
    assert v["sources"][0] == sid and len(set(v["sources"])) == len(v["sources"]), v["sources"]
    VINT.append(v)
assert list(VINT[0]["eps_normalized"]) == [str(k) for k in range(2012, 2022)]
assert VINT[-1]["eps_normalized"] == {"2016": 5.10, "2017": 5.60, "2018": 7.24, "2019": 9.17, "2020": 15.96, "2021": 19.46,
                                      "2022": 17.63, "2023": 15.45, "2024": 16.53, "2025": 17.74}, VINT[-1]["eps_normalized"]

# ── dividends: each new rate from the filing that first states it, the Q1 10-Q (the releases and 10-Ks state no rate earlier: the FY
# 10-Ks' equity statements give the year's total; the OKE rule, as 2018-2021) ──
DIVS = []
for y, rate in {2022: 0.30, 2023: 0.35, 2024: 0.39, 2025: 0.43, 2026: 0.47}.items():
    p = QP[y]
    hit = next(ln for ln in lines(p) if re.match(r"Dividends declared \(\$0\.\d\d per share\)", ln))
    assert hit.startswith(f"Dividends declared (${rate:.2f} per share)"), (y, hit)
    CHECK.setdefault(p, []).append(hit)
    DIVS.append({"published": SOURCES[QSRC[y]]["published"], "source": QSRC[y], "quarterly": rate, "annual": round(rate * 4, 2),
                 "quote": hit})
assert [d["annual"] for d in DIVS] == [1.2, 1.4, 1.56, 1.72, 1.88]

# ── guides. Every EPS guide is adjusted only, no field (as 2008-2021). Only the FY2023 and FY2024 guides are filed in numbers (the Q4
# 2022, Q2 and Q3 2023 releases; the Q4 2023 and Q1-Q3 2024 releases); each gives total revenues in dollars with no stated total
# growth, read as growth on the last full year's revenues (the 2014-2017 rule), and the FY2023 ones a Core organic growth figure that
# leaves out COVID-19 testing revenue (core_organic, display only: a component, the MSFT segment rule). The 2022, 2025 and 2026 guides
# and the 2023 update of the Q1 2023 release were given on the earnings calls, never filed, so unused (the MU rule): the 2022 weeks keep
# the 8-K of 2021-09-17's FY2022 point (filed in the 2018-2021 batch), the 2025 and 2026 weeks take the latest quarter's organic growth ──
G = []


def guide(fy, doc, p, sid, quotes, rev_usd_b=None, adj_eps=None, basis=None, core=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    g["rev_guide_usd_b"] = rev_usd_b
    g["rev_basis"] = basis
    g["eps_adj"] = adj_eps
    rng = f"${adj_eps[0]:.2f}" if adj_eps[0] == adj_eps[1] else f"${adj_eps[0]:.2f}-{adj_eps[1]:.2f}"
    g["adj_note"] = (f"adjusted EPS {rng} (excludes the amortization of acquisition-related intangible assets, which recurs): no field")
    g["adj_only_quote"] = find(p, r"Thermo Fisher(?: Scientific)? does not provide GAAP financial measures on a forward-looking "
                                  r"basis because[^.]*\.")
    if core is not None:
        g["core_organic"] = core
    G.append(g)


R = lambda q: (RP[q], RSRC[q])
B = "no total growth stated (dollars; the UNH, LLY and HON rule)"
guide(2023, "Q4 2022 release", *R("Q4 2022"), ["Thermo Fisher is initiating revenue and adjusted EPS guidance for the full year 2023. The "
      "company expects to achieve 2023 revenue of $45.3 billion and full year Core organic revenue growth of 7%. The company expects to "
      "achieve adjusted EPS of $23.70."], [45.3, 45.3], [23.70, 23.70], B, [7, 7])
guide(2023, "Q2 2023 release", *R("Q2 2023"), ["Given the macroeconomic environment, Thermo Fisher is revising revenue and adjusted EPS "
      "guidance for the full year. The company now expects 2023 revenue to be a range of $43.4 to $44.0 billion, with Core organic revenue "
      "growth of 2 to 4%, and adjusted EPS of $22.28 to $22.72."], [43.4, 44.0], [22.28, 22.72], B, [2, 4])
guide(2023, "Q3 2023 release", *R("Q3 2023"), ["Given the current macroeconomic environment, Thermo Fisher is revising revenue and adjusted "
      "EPS guidance for the full year. The company now expects 2023 revenue to be $42.7 billion, with Core organic revenue growth of 1%, "
      "and adjusted EPS of $21.50."], [42.7, 42.7], [21.50, 21.50], B, [1, 1])
guide(2024, "Q4 2023 release", *R("Q4 2023"), ["Thermo Fisher is initiating a guidance range for full year 2024 with revenue of $42.1 "
      "billion to $43.3 billion and adjusted EPS of $20.95 to $22.00."], [42.1, 43.3], [20.95, 22.00], B)
guide(2024, "Q1 2024 release", *R("Q1 2024"), ["Thermo Fisher is raising its full year revenue and adjusted EPS guidance to reflect stronger "
      "operational performance. The company is raising its revenue guidance to a new range of $42.3 to $43.3 billion versus its previous "
      "guidance of $42.1 to $43.3 billion. The company is raising its adjusted EPS guidance to a new range of $21.14 to $22.02 versus its "
      "previous guidance of $20.95 to $22.00."], [42.3, 43.3], [21.14, 22.02], B)
guide(2024, "Q2 2024 release", *R("Q2 2024"), ["Thermo Fisher is raising its full-year revenue and adjusted EPS guidance. The company is "
      "raising its revenue guidance to a new range of $42.4 to $43.3 billion versus its previous guidance of $42.3 to $43.3 billion. The "
      "company is raising its adjusted EPS guidance to a new range of $21.29 to $22.07 versus its previous guidance of $21.14 to $22.02."],
      [42.4, 43.3], [21.29, 22.07], B)
guide(2024, "Q3 2024 release", *R("Q3 2024"), ["Thermo Fisher is raising its full-year adjusted EPS guidance to a new range of $21.35 to "
      "$22.07 versus its previous guidance of $21.29 to $22.07. Revenue guidance continues to be in the range of $42.4 to $43.3 billion."],
      [42.4, 43.3], [21.35, 22.07], B)
CALLQ = {}
for q in ("Q4 2021", "Q1 2022", "Q2 2022", "Q3 2022", "Q1 2023", "Q4 2024", "Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025", "Q1 2026",
          "Q2 2026", "Q3 2026"):
    CALLQ[q] = find(RP[q], r"The company will provide (?:updated |updates on its )?20\d\d financial guidance during its earnings conference "
                           r"call this morning at \d+:\d\d a\.m\. Eastern (?:Daylight |Standard )?[Tt]ime\.")
for q in QS:
    k = line_at(RP[q], r"^Annual Guidance for 20\d\d$")
    nxt = lines(RP[q])[k + 1]
    assert (q in CALLQ) == ("conference call" in nxt), (q, nxt)
    quote(RP[q], "Thermo Fisher Scientific Inc. (NYSE: TMO)")
assert not [v for v in chart.get("events", {}).get("splits", {}).values()
            if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "1997-01-01"], "a split after 1996"

# ── assemble, asserting every earlier fact is unchanged ──
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["one_off_tests"].update({str(k): v for k, v in ITEMS.items()})
f["one_off_tests"]["2021"]["debt_note"] = ("the Q4 2021 release's footnote: 'Reported results in 2021 include $570 of losses on the early "
                                           "extinguishment of debt' (with the restructuring, $767M against $7,725M: kept)")
quote(RP["Q4 2021"], "Reported results in 2021 include $570 of losses on the early extinguishment of debt")
f["_doc"] = old["_doc"].replace("gen_tmo_1821.py (2018-2021)", "gen_tmo_1821.py (2018-2021) and gen_tmo_2226.py (2022-2026)").replace(
    "for the 2008-2021 retrospective", "for the 2008-2026 retrospective")
assert f["_doc"] != old["_doc"] and "2008-2026" in f["_doc"], f["_doc"][:300]
for k in old:
    if k in ("_doc",):
        continue
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][kk] == vv for kk, vv in old[k].items()), k
    else:
        assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "TMO.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_tmo_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {ck}")
for v in VINT:
    print(f"  vintage {v['published']} {v['sources'][0]}: EPS {v['eps_normalized']} shares {v['diluted_shares_m']} tax {v['tax_rate']} "
          f"opm {v['prev_fy_op_margin']} groups {v['groups']}")
for p in PRINTS:
    print(f"  {p['quarter']} {p['published']} {p['release_time'][-30:]}: rev {p['sales_pct']:+.1f}% org {p['organic_pct']:+g} "
          f"eps {p['eps_q']} ({p['eps_pct']:+.1f}%) opm {p['opm_bp']:+.0f}bp ptm {p['ptm_bp']:+.0f}bp sh {p['diluted_shares_m']}")
for g in G:
    print(f"  guide FY{g['fy']} {g['published']} {g['doc']}: {g.get('rev_guide_usd_b')} {g.get('core_organic')} {g['eps_adj']}")
