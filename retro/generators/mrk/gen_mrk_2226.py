#!/usr/bin/env python3
"""
Extend retro/facts/MRK.json (Merck & Co., Inc., NYSE: MRK; the successor registrant CIK 310158 since the 2009-11-03 merger) with
2022-2026: the facts public from 2022-01-01 to 2026-12-18, from Merck's own filings.

    python3 -I retro/generators/mrk/gen_mrk_1821.py MRK_DIR SGP_DIR         # appends 2018-2021 (the base of this script)
    python3 -I retro/generators/mrk/gen_mrk_2226.py MRK_DIR SGP_DIR [--check]
    python3 -I retro/tools/verbatim.py SGP_DIR/checklist_mrk_2226.json

SGP_DIR (CIK 310158) also needs
    python3 retro/tools/edgar.py fetch 310158 SGP_DIR --from 2022-01-01 --to 2026-12-21 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/MRK.json as gen_mrk_1821.py writes it (2008-2021): every earlier source, vintage, print, guide and record is
asserted unchanged, and this script only appends. As before every raw figure is read from its own labelled row, every rate is
computed, every quoted sentence is asserted word for word in its own filing, and SGP_DIR/checklist_mrk_2226.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next
trading day; before 09:30 ET, that day, before the open; during the session, that day. Only filings accepted on or before 2026-12-18
are read. --check compares the output with the committed fact sheet (the base is cut back first).
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MRK.json")
ET = ZoneInfo("America/New_York")
CUT = "2026-12-18"
D1, D = sys.argv[1], sys.argv[2]          # the base's MRK_DIR (unused here), SGP_DIR (CIK 310158)
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MRK")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2022-2026 facts: cut it back to the 2008-2021 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 87},
            **{k: [x for x in BASE[k] if x.get("published", x.get("effective")) < "2022-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends", "distributions", "pending_deals")}}
    BASE.pop("_doc_2022_2026", None)
assert all(x["published"] < "2022-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 87 and len(BASE["distributions"]) == 1
BASE0 = copy.deepcopy(BASE)


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "").replace("−", "-").replace("–", "-").rstrip("%")
    if t in ("—", "-", "–", ""):
        return 0.0
    neg = t.startswith("(") or t.startswith("-")
    t = t.strip("()-")
    v = float(t)
    return -v if neg else v


NUMCELL = r"\$?\s*[(\-−–]?\s*\$?\s*[\d,]+(\.\d+)?\s*\)?%?|—|-"


def cells(r):
    """The cells of a converted row after its label, as tokens: numbers parsed, '*' and percent cells kept as markers."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if c in ("*", "—"):
            out.append(c)
        elif c.endswith("%") and re.fullmatch(NUMCELL, c):
            out.append(("%", num(c)))
        elif re.fullmatch(NUMCELL, c):
            out.append(num(c))
    return out


def nums(r):
    return [0.0 if c == "—" else c for c in cells(r) if isinstance(c, float) or c == "—"]


def find_row(p, regex, lo=0, hi=None, nth=0):
    lines = text(p).split("\n")
    hits = [(i, l) for i, l in enumerate(lines[lo:hi if hi is not None else len(lines)], lo)
            if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]
    assert len(hits) > nth, (p, regex, lo, nth)
    i, l = hits[nth]
    quote(p, l)
    return l, i


def line_index(p, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(p).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (p, regex, nth)
    return hits[nth]


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/310158/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
def statement(p):
    lines = text(p).split("\n")
    h = next(i for i, l in enumerate(lines) if re.match(r"[1-4]Q\d\d \| [1-4]Q\d\d\b", l)    # the statement (its first row is Sales),
             and lines[i + 1].startswith("Sales |"))                                         # not a reconciliation
    lo, hi = h, h + 40
    hi = next((i for i in range(h + 2, h + 40) if re.match(r"[1-4]Q\d\d \| |GAAP TO NON-GAAP", lines[i])), hi)   # this table only
    cont = any(re.match(r"(\(Loss\) )?Income( \(Loss\))? from Continuing Operations Before Taxes \|", l) for l in lines[lo:hi])
    spec = [("sales", r"Sales"), ("cos", r"(Materials and production|Cost of sales)( ?\(\d\))*"),
            ("pretax", r"(\(Loss\) )?Income( \(Loss\))?( from Continuing Operations)? (B|b)efore Taxes ?(\(\d\))?"),
            ("taxes", r"(Taxes on Income|Income Tax (\(Benefit\) )?Provision( \(Benefit\))?) ?(\(\d\))?"),
            ("shares", r"Average Shares Outstanding Assuming Dilution ?(\(\d\))?")]
    out = {}
    for k, rx in spec + ([] if cont else [("eps", r"(\(Loss\) )?Earnings( \(Loss\))? per Common Share Assuming Dilution ?(\(\d\))?")]):
        out[k] = vals(find_row(p, rx, lo, hi)[0], p, k)
    if cont:     # the diluted EPS from continuing operations: the first such row after the 'Assuming Dilution' heading
        d0 = next(i for i in range(lo, hi) if re.match(r"Earnings( \(Loss\))? per Common Share Assuming Dilution Attributable", lines[i]))
        out["eps"] = vals(find_row(p, r"(\(Loss\) )?Income( \(Loss\))? from Continuing Operations", d0, d0 + 2)[0], p, "eps")
    out["continuing"] = cont
    return out


def vals(l, p, k):
    c = cells(l)
    f = lambda x: 0.0 if x == "—" else x
    if len(c) in (2, 4):
        v = [f(x) for x in c]
    elif len(c) == 3:
        v = [f(c[0]), f(c[1])]
    elif len(c) == 6:
        v = [f(c[0]), f(c[1]), f(c[3]), f(c[4])]
    elif len(c) == 5 and isinstance(c[2], tuple):     # (2022-2026) a full-year change printed as a dash, not a cell
        v = [f(c[0]), f(c[1]), f(c[3]), f(c[4])]
    else:
        v = []
    assert all(isinstance(x, float) for x in v) and len(v) in (2, 4), (p, k, l, c)
    return v


def by_quarter(q):
    """The sales tables' (exhibit 99.1 or 99.2) quarterly 'TOTAL SALES' row: (the quarter's stated nominal %, its stated ex-exchange %, the quoted row)."""
    for p in (PREL[q], PEX2[q]):
        L = text(p).split("\n")
        j = next((j for j, l in enumerate(L) if l.startswith("TOTAL SALES (1) |") and "Ex-Exch" in L[j - 1] and "Nom" in L[j - 1]), None)
        if j is not None:
            break
    assert j is not None, q
    n = L[j - 1].count("Ex-Exch")
    quote(p, L[j - 1])
    quote(p, L[j])
    c = [x.strip() for x in L[j].split("|")[1:]]
    pc = [0.0 if x in ("-", "—") else num(x) for x in c[-2 * n:]]
    return pc[0], pc[1], f"{L[j - 1]} / {L[j]}"


def table3(q):
    """The release's 'TOTAL SALES' row by geography: Global, U.S. and International, each (now, prior, stated % change)."""
    for p in (PREL[q], PEX2[q]):
        L = text(p).split("\n")
        for j, l in enumerate(L):
            if re.match(r"TOTAL SALES \(1\) \|", l) and len(nums(l)) in (8, 9) and re.match(r"[1-4]Q ?\d{2,4} \| [1-4]Q ?\d{2,4} \| % Change \| [1-4]Q", L[j - 1]):
                quote(p, l)
                c = nums(l)
                assert len(c) == 9, (q, c)
                return c, p
    raise AssertionError(q)



RECURRING_RX = (r"(Acquisition-related costs|Acquisition- and divestiture-related costs|Acquisition-related intangible asset impairment "
                r"charges|Other acquisition- and divestiture-related costs)")
clean = lambda lab: re.sub(r"\s*(\(\d\)|\d(,\d)*)$", "", lab)


def recon_items(p, lo, hi, col):
    lines = text(p).split("\n")
    items, after = {}, {}
    total = tax = dni = None
    for i in range(lo, hi):
        l = lines[i]
        if "|" not in l:
            continue
        lab = l.split("|")[0].strip()
        v = nums(l)
        if not v:
            continue
        x = v[col] if len(v) > col else None
        quote(p, l)
        if lab.startswith("Total acquisition- and divestiture-related costs"):
            continue
        if lab.startswith("Net decrease (increase) in income before taxes"):
            total = x
        elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
            tax = x
        elif lab.startswith("Decrease (increase) in net income"):
            dni = x
        elif total is None:
            items[clean(lab)] = x
        elif tax is not None and dni is None:
            after[clean(lab)] = x
    assert total is not None and tax is not None and dni is not None, (p, lo)
    assert abs(sum(items.values()) - total) <= 1.5, (p, items, total)
    assert abs(total + tax + sum(after.values()) - dni) <= 1.5, (p, total, tax, after, dni)
    return items, total, tax, after, dni


def one_off(items, total, tax, after):
    """(one-off items after tax, the recurring acquisition-related costs before tax, the one-off items before tax)"""
    rec = sum(v for k, v in items.items() if re.match(RECURRING_RX, k))
    one = total - rec
    return round(one * (1 + tax / total) + sum(v for k, v in after.items() if not re.match(RECURRING_RX, k)), 1), rec, one


def verdict(ni, one_at):
    e0 = ni + one_at
    if one_at > 0 and ni < e0 / 2:
        return "AAPL"
    if one_at < 0 and ni > 2 * e0:
        return "mirror"
    return None




pct = lambda a, b: round((a / b - 1) * 100, 1)
BASE_V = {v["fy_label"]: v for v in BASE["history_vintages"]}
V20 = BASE_V["FY20"]
sm = lambda x: f"${x:.2f}" if x >= 0 else f"-${-x:.2f}"
em = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ══════════════════════════════════════════════════════════════════════════════════
# 0. Sources, in date order: the Q4 2021-Q3 2026 earnings releases (8-K Item 2.02, exhibit 99.1 the release, exhibit 99.2 the
#    sales tables) and the FY2021-FY2025 10-Ks (Item 6 reserved: each statement of income's three years). Every other 8-K of the range
#    was listed by its items (note offerings, officers, meeting votes, by-laws, the Item 2.02/8.01 8-K of 2022-04-20 recasting 2021
#    and 2020 non-GAAP figures for the 2022 change of non-GAAP treatment; none gives an EPS or revenue guide); the 10-K/A of
#    2024-04-11 refiles certifications only (no vintage)
# ══════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2021", "0001104659-22-011130", "MK88", "Q1 2022 print (late April)"),
    ("Q1 2022", "0001104659-22-051588", "MK90", "Q2 2022 print (late July)"),
    ("Q2 2022", "0001104659-22-083410", "MK91", "Q3 2022 print (late October)"),
    ("Q3 2022", "0001104659-22-111729", "MK92", "Q4 2022 print (early February)"),
    ("Q4 2022", "0001104659-23-009552", "MK93", "Q1 2023 print (late April)"),
    ("Q1 2023", "0001104659-23-050654", "MK95", "Q2 2023 print (late July)"),
    ("Q2 2023", "0001104659-23-086030", "MK96", "Q3 2023 print (late October)"),
    ("Q3 2023", "0001104659-23-111585", "MK97", "Q4 2023 print (early February)"),
    ("Q4 2023", "0001104659-24-009109", "MK98", "Q1 2024 print (late April)"),
    ("Q1 2024", "0001104659-24-051517", "MK100", "Q2 2024 print (late July)"),
    ("Q2 2024", "0001104659-24-083722", "MK101", "Q3 2024 print (late October)"),
    ("Q3 2024", "0001104659-24-112841", "MK102", "Q4 2024 print (early February)"),
    ("Q4 2024", "0001104659-25-008863", "MK103", "Q1 2025 print (late April)"),
    ("Q1 2025", "0001104659-25-038301", "MK105", "Q2 2025 print (late July)"),
    ("Q2 2025", "0001104659-25-071380", "MK106", "Q3 2025 print (late October)"),
    ("Q3 2025", "0001104659-25-103974", "MK107", "Q4 2025 print (early February)"),
    ("Q4 2025", "0001104659-26-009495", "MK108", "Q1 2026 print (late April)"),
    ("Q1 2026", "0001104659-26-052081", "MK110", "Q2 2026 print (late July)"),
    ("Q2 2026", "0001104659-26-090045", "MK111", "Q3 2026 print (late October)"),
    ("Q3 2026", "0001104659-26-119825", "MK112", "Q4 2026 print (early February)"),
]
GAAP_GUIDED = ("Q4 2021", "Q1 2022", "Q2 2022", "Q3 2022", "Q4 2022", "Q1 2023")    # the releases that state a GAAP EPS range
TENK = {2021: "0000310158-22-000003", 2022: "0001628280-23-005061", 2023: "0001628280-24-006850", 2024: "0001628280-25-007732",
        2025: "0000310158-26-000063"}
TENK_ID = {2021: "MK89", 2022: "MK94", 2023: "MK99", 2024: "MK104", 2025: "MK109"}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Merck & Co., Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1; "
                  "exhibit 99.2, the sales tables)",
                  "the consolidated statement of income for the quarter (and year), sales by geography, the GAAP to non-GAAP "
                  "reconciliations, " + ("the GAAP and non-GAAP EPS outlook" if q in GAAP_GUIDED else "the non-GAAP EPS outlook")
                  + " and the revenue outlook")
        for q, acc, sid, _ in REL}
PEX2 = {q: path("eightk", acc, "EX-99.2__*.rows.txt") for q, acc, _, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Merck & Co., Inc. FY{fy} 10-K",
                   "the consolidated statement of income's three years (Item 6 reserved) and the earnings per share note's diluted "
                   "shares, geographic and segment sales, cash flow, balance sheet, Item 1 and risk factors, the dividend declared")
        for fy, acc in TENK.items()}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}

# ══════════════════════════════════════════════════════════════════════════════════
# 1. The FY2021-FY2025 10-Ks: Item 6 is reserved, so each statement of income's three years (diluted shares from the earnings per
#    share note); the earlier years carried from the latest earlier vintage on their own sources. The FY2021 10-K restates 2019-2021 on
#    continuing operations (Organon & Co. discontinued from 2021-06-02); 2018 and earlier keep Organon as first published (a seam, as
#    published: the IBM Kyndryl and DTE DT Midstream reading). Each later 10-K repeats the earlier years (asserted)
# ══════════════════════════════════════════════════════════════════════════════════
STMT10K = {"sales": r"Sales", "cos": r"Cost of sales",
           "pretax": r"Income (from Continuing Operations )?Before Taxes",
           "taxes": r"Taxes on Income( from Continuing Operations)?",
           "ni": r"Net Income (from Continuing Operations )?Attributable to Merck & Co\., Inc\."}


def selected(fy):
    p = P10K[fy]
    r0 = line_index(p, r"^Sales \| [\d,]+ \| [\d,]+ \| [\d,]+$")
    L = text(p).split("\n")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", " ".join(L[r0 - 3:r0]))][-3:]
    assert years == list(range(fy, fy - 3, -1)), (fy, years)
    out = {k: nums(find_row(p, v, r0, r0 + 30)[0]) for k, v in STMT10K.items()}
    d0 = next(i for i in range(r0, r0 + 30) if L[i].startswith("Earnings per Common Share Assuming Dilution Attributable"))
    if len(nums(L[d0])) == 3:          # (FY2024-FY2025 10-Ks) one row
        out["eps"] = nums(find_row(p, r"Earnings per Common Share Assuming Dilution Attributable to Merck & Co\., Inc\. Common "
                                      r"Shareholders", d0, d0 + 1)[0])
    else:                              # (FY2021-FY2023 10-Ks) the continuing-operations row under the heading
        out["eps"] = nums(find_row(p, r"Income from Continuing Operations", d0, d0 + 2)[0])
    out["shares"] = nums(find_row(p, r"Average common shares outstanding assuming dilution")[0])
    for k, v in out.items():
        assert len(v) == 3, (fy, k, v)
    return {y: {k: out[k][j] for k in out} for j, y in enumerate(years)}


SEL = {fy: selected(fy) for fy in TENK}
for fy in TENK:
    for y in SEL[fy]:
        prev = SEL.get(fy - 1, {}).get(y)
        if prev:
            for k in ("sales", "cos", "pretax", "eps", "shares", "ni", "taxes"):
                assert abs(SEL[fy][y][k] - prev[k]) <= 0.5, (fy, y, k)
assert (SEL[2021][2020]["eps"], SEL[2021][2019]["eps"], SEL[2021][2021]["eps"]) == (1.78, 2.21, 4.86)
assert SEL[2021][2020]["ni"] == 4519 and V20["eps_gaap"]["2020"] == 2.78       # Organon in the FY2020 vintage, out of the FY2021 10-K


def geo(fy):
    """The geographic note: {year: (United States, total)} ($ millions)."""
    p = P10K[fy]
    i = line_index(p, r"Consolidated (revenues|sales) by geographic area where derived")
    L = text(p).split("\n")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", L[i + 1])]
    us = nums(find_row(p, r"United States", i, i + 3)[0])
    j = next(k for k in range(i + 2, i + 16) if re.fullmatch(r"\$? ?[\d,]+( \| \$? ?[\d,]+){2}", L[k].strip()))
    tot = [num(c) for c in L[j].split("|")]
    quote(p, L[j])
    assert len(us) == len(tot) == len(years) == 3, (fy, us, tot)
    for y, t in zip(years, tot):
        assert abs(t - SEL[fy][y]["sales"]) <= 0.5, (fy, y, t)
    return {y: (u, t) for y, u, t in zip(years, us, tot)}


GEO = {fy: geo(fy) for fy in TENK}


def segments(fy):
    """FY sales by segment (each segment's total column, this year and last), the rest as other revenues."""
    p = P10K[fy]
    sales = [SEL[fy][fy]["sales"], SEL[fy][fy - 1]["sales"]]
    ph = nums(find_row(p, r"Total Pharmaceutical segment sales")[0])
    ah = nums(find_row(p, r"Total Animal Health segment sales")[0])
    assert len(ph) == len(ah) == 9, (fy, ph, ah)
    parts = [("Pharmaceutical segment", (ph[2], ph[5])), ("Animal Health segment", (ah[2], ah[5]))]
    L = text(p).split("\n")
    if any(re.match(r"Other segment sales ?\(\d\) \|", l) for l in L):
        oth = nums(find_row(p, r"Other segment sales ?\(\d\)")[0])
        assert len(oth) == 9, (fy, oth)
        if oth[2] or oth[5]:
            parts.append(("Other segments (as the 10-K's segment note names them)", (oth[2], oth[5])))
    seg = sum(a for _, (a, _) in parts), sum(b for _, (_, b) in parts)
    parts.append(("Other revenues", (sales[0] - seg[0], sales[1] - seg[1])))
    return [[n, round(a / 1000, 3), round((a / b - 1) * 100, 1) if b > 0 else None] for n, (a, b) in parts]


OPENING_RX = (r"Merck & Co\., Inc\. \(Merck or the Company\) is a global health care company that delivers innovative health solutions "
              r"through its prescription medicines, (vaccines, biologic therapies and animal health products|including biologic "
              r"therapies, vaccines and animal health products)\.")
PATENT_RX = (r"If one or more important products lose patent protection in profitable markets, sales of those products are likely to "
             r"decline significantly as a result of generic (or biosimilar )?versions of those products becoming available")
GENERIC_RX = r"In general, the Company faces increasing competition from lower-cost generic (and biosimilar )?products\."
DIV_RX = {2021: (r"In January 2022, the Board of Directors declared a quarterly dividend of \$0\.69 per share[^.]*\.", 0.69),
          2022: (r"In January 2023, the Board of Directors declared a quarterly dividend of \$0\.73 per share[^.]*\.", 0.73),
          2023: (r"In January 2024, the Board of Directors declared a quarterly dividend of \$0\.77 per share[^.]*\.", 0.77),
          2024: (r"In January 2025, the Board of Directors declared a quarterly dividend of \$0\.81 per share[^.]*\.", 0.81),
          2025: (r"In January 2026, the Board of Directors declared a quarterly dividend of \$0\.85 per share[^.]*\.", 0.85)}
for fy in TENK:                  # no 10-K of the range calls the business cyclical (asserted)
    assert "cyclical" not in text(P10K[fy]).lower(), fy

# the live themes, read on each 10-K's own words (CLOUD 2012-10-30, ECOMMERCE 2015-01-01, STREAMING 2015-08-04, ENERGY_TRANSITION
# 2015-12-12, EV 2020-01-01, CRYPTO 2020-10-21, GENAI 2022-11-30, GLP1 2023-08-08); each vintage reads all eight
CLIMATE_RX = r"(Merck|The Company) believes that climate change could present risks to its business[^.]*\."
WB = lambda w, low: re.search(rf"\b{w}", low) is not None


def theme_reads(fy):
    p = P10K[fy]
    low = text(p).lower()
    for w in ("e-commerce", "ecommerce", "streaming", "electric vehicle", "cryptocurrenc", "crypto ", "blockchain", "bitcoin",
              "oil and gas", "obesity", "weight loss", "weight-loss"):
        assert w not in low, (fy, w)
    T = norm(text(p))
    m = re.search(r"[A-Z][^.]{0,400}\bcloud[^.]{0,300}\.", T)
    cq = quote(p, m.group(0).strip()) if m else None
    cl = (f"read as out of scope: its registered scope names no pharmaceutical business, and the FY{fy} 10-K's cloud words are "
          f"Merck's own information systems and an accounting standard, the first: '{cq}'") if cq else \
         f"read as out of scope: its registered scope names no pharmaceutical business, and the FY{fy} 10-K does not contain the word cloud"
    ai = re.search(r"The Company is increasing its use of artificial intelligence \(AI\) systems to automate processes, analyze data, "
                   r"and support decision-making,? which poses inherent risks\.", T)
    gq = quote(p, ai.group(0)) if ai else None
    genai = ("read as out of scope: its registered scope names software seats, IT services and BPO hours, professional information, "
             "search, education content and mobility, no drug maker; " +
             (f"the FY{fy} 10-K's AI words are Merck's own tools and their risks: '{gq}'" if gq else
              f"the FY{fy} 10-K contains no generative AI words" if "generative" not in low else ""))
    if "generative" in low:
        gen = sentence(p, r"Unauthorized use of open-source AI tools or generative AI platforms by employees or third parties could "
                          r"result in inadvertent disclosure of confidential information, intellectual property leakage, or regulatory "
                          r"violations\.")
        genai += f"; its generative AI words are a risk to its own information: '{gen}'"
    if "glp-1" in low:
        glq = sentence(p, r"Also in December 2024, Merck closed an exclusive global license to develop, manufacture and commercialize "
                          r"MK-4082 \(HS-10535\), an investigational preclinical oral small molecule GLP-1 receptor agonist from Hansoh"
                          r"( Pharma \(Hansoh\))?\.")
        glp = ("read as out of scope: its registered scope names snacks, beverages and sleep-apnea, diabetes and cardiovascular devices, "
               f"no drug maker; the FY{fy} 10-K's GLP-1 words are Merck's own licensed candidate, its own market (the LLY and AMGN "
               f"reading): '{glq}'")
    else:
        glp = ("read as out of scope: its registered scope names snacks, beverages and sleep-apnea, diabetes and cardiovascular devices, "
               f"no drug maker, and the FY{fy} 10-K contains no GLP-1 or obesity words")
    cs = re.search(CLIMATE_RX, T)
    return {"CLOUD": cl,
            "ECOMMERCE": (f"read as out of scope: its registered scope names physical retail, and the FY{fy} 10-K contains no e-commerce "
                          "words"),
            "STREAMING": f"read as out of scope: its registered scope names television, and the FY{fy} 10-K contains no streaming words",
            "ENERGY_TRANSITION": (f"read as out of scope: Merck holds no oil, gas or coal reserves and no refining; the FY{fy} 10-K names "
                                  f"climate change only as a risk to its own operations ('{quote(p, cs.group(0))}')"),
            "EV": (f"read as out of scope: its registered scope names vehicles, auto parts and fuel retail, and the FY{fy} 10-K contains "
                   "no electric-vehicle words"),
            "CRYPTO": (f"read as out of scope: its registered scope names payments networks, banks, exchanges and remittance, and the "
                       f"FY{fy} 10-K contains no cryptocurrency or blockchain words"),
            "GENAI": genai, "GLP1": glp}


THEMES = {fy: theme_reads(fy) for fy in TENK}


# ══════════════════════════════════════════════════════════════════════════════════
# 2. The prints: each release's first consolidated statement of income (to Q4 2022 of income from continuing operations, the
#    year-ago quarters as the release recasts them), its sales table by quarter (exhibit 99.2: the quarter's nominal and ex-exchange
#    change, as stated) and its sales table by geography (the change in whole percent, as stated)
# ══════════════════════════════════════════════════════════════════════════════════
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    st = statement(PREL[q])
    cont = st["continuing"]
    sales, sales0 = st["sales"][:2]
    g = pct(sales, sales0)
    g_nom, lc, bq = by_quarter(q)
    assert abs(g - g_nom) <= 0.55 or (g_nom == 0 and abs(g) < 0.5), (q, g, g_nom)
    tc, tp = table3(q)
    assert abs(tc[0] - sales) <= 1 and abs(tc[1] - sales0) <= 1 and abs(tc[3] + tc[6] - tc[0]) <= 1.5, (q, tc)
    raw = {"rev_m": sales, "rev_prior_m": sales0, "cos_m": st["cos"][0], "cos_prior_m": st["cos"][1],
           "pretax_m": st["pretax"][0], "pretax_prior_m": st["pretax"][1], "diluted_shares_m": st["shares"][0],
           "total_stated_pct": g_nom, "fx_points": None, "lc_stated_pct": lc,
           "us_m": tc[3], "intl_m": tc[6], "us_stated_pct": tc[5], "intl_stated_pct": tc[8]}
    scope = " from continuing operations (Organon discontinued; the year-ago quarter as the release recasts it)" if cont else ""
    geo_note = (f"U.S. sales ${tc[3]:,.0f}M {tc[5]:+.0f}%, international ${tc[6]:,.0f}M {tc[8]:+.0f}% (the release's sales table by "
                f"geography, as stated{', continuing operations' if cont else ''})")
    gm, gm0 = (sales - st["cos"][0]) / sales * 100, (sales0 - st["cos"][1]) / sales0 * 100
    tm, tm0 = st["pretax"][0] / sales * 100, st["pretax"][1] / sales0 * 100
    eq, eq0 = st["eps"][:2]
    lc_note = (f"sales {g:+.1f}%{scope} as the statement of income reports them; {lc:+.0f}% excluding exchange as the sales table "
               f"states it (acquisitions and divestitures in, as published) ('{bq}')")
    p = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
         "release_time": f"8-K accepted {filed}; public " + ("before the open of " + pub if "before the open" in filed else "from " + pub),
         "period_end": f"{fy}-{QEND[qn]}", "raw": raw,
         "sales_b": round(sales / 1000, 3), "sales_pct": g, "us_pct": tc[5], "intl_pct": tc[8], "geo_note": geo_note,
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
         "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": st["shares"][0],
         "lc_pct": lc, "lc_note": lc_note,
         "cash_return_text": "dividends as the latest 10-K states them; the release states no new dividend rate",
         "next_print": nxt,
         "eps_note": (f"GAAP diluted EPS{' from continuing operations' if cont else ''} {em(eq)} against {em(eq0)} (the company's "
                      "non-GAAP figure is shown only: it removes the amortization of acquired intangibles and the restructuring costs, "
                      "which recur)")}
    if qn == 4:
        y1, y0 = st["sales"][2], st["sales"][3]
        assert abs(y1 - SEL[fy][fy]["sales"]) <= 1, (q, "the year's sales equal the 10-K's")
        assert st["eps"][2] == SEL[fy][fy]["eps"], (q, "the year's EPS equals the 10-K's")
        c = None
        for pp in (PREL[q], PEX2[q]):
            L = text(pp).split("\n")
            for j, l in enumerate(L):
                if re.match(r"TOTAL SALES \(1\) \|", l) and len(nums(l)) == 9 and re.match(r"(Full ?Year )?20\d\d \| ", L[j - 1]) \
                        and abs(nums(l)[0] - y1) <= 1:
                    c = nums(l)
                    quote(pp, l)
                    break
            if c:
                break
        assert c, (q, "the full-year geography table")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": st["eps"][2], "revenue_usd_b": round(y1 / 1000, 4),
                          "revenue_label": "sales", "diluted_shares_m": st["shares"][2],
                          "pretax_margin": round(st["pretax"][2] / y1 * 100, 2),
                          "pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${st['pretax'][2]:,.1f}M / sales ${y1:,.1f}M ({q} release)",
                          "gross_margin": round((y1 - st["cos"][2]) / y1 * 100, 2), "sales_growth": pct(y1, y0),
                          "us_pct": c[5], "intl_pct": c[8],
                          "tax_rate": round(st["taxes"][2] / st["pretax"][2], 4),
                          "tax_note": f"FY{fy % 100:02d} taxes on income ${st['taxes'][2]:,.1f}M / pre-tax ${st['pretax'][2]:,.1f}M"}
        p["_st"] = st
    PRINTS.append(p)
PQ = {p["quarter"]: p for p in PRINTS}


# ══════════════════════════════════════════════════════════════════════════════════
# 3. The one-off tests (the AAPL FY2002 test and its mirror), on MRK's frozen encoding: per share and after tax, on the items each
#    Q4 reconciliation lists other than the recurring acquisition- and divestiture-related costs and the equity securities' marks
#    (decided in 2018-2021), the reconciliation's tax apportioned to them by amount. New: from 2022 Merck's non-GAAP results no longer
#    exclude upfront and milestone payments for collaborations and licences or charges for pre-approval assets bought as asset
#    acquisitions ("Beginning in 2022, Merck will no longer exclude ..."), so those charges, which MRK has read as listed one-offs since
#    2010 (Viralytics, Peloton, VelosBio, OncoImmune, Pandion: 'every item the filings list'), leave the reconciliation; the Q4 release
#    still lists them, after tax per share, in its headline ("GAAP and Non-GAAP EPS Include Charges of $6.21 per Share for Certain
#    Business Development Transactions"), so they are added to the one-off items at that figure times the year's diluted shares
#    (decided here, so that the company's change of presentation does not change the method's reading)
# ══════════════════════════════════════════════════════════════════════════════════
EQUITY2 = r"(\((Income|Gains)\) (loss|losses)|(Loss|Losses) \((income|gains)\)) (from|on) investments in equity securities"


def recon2(p, col):
    """The Q4 release's net income reconciliation: (pre-tax items, their total, the tax line, GAAP net income), column col."""
    L = text(p).split("\n")
    i = next(j for j, l in enumerate(L) if re.match(r"(Decrease \(Increase\) in Net Income Due to )?Excluded Items:$", l.strip()))
    ni = nums(find_row(p, r"GAAP net (\(loss\) )?income( \(loss\))?1", i - 6, i)[0])[col]
    items, total, tax, dni = {}, None, None, None
    for j in range(i + 1, i + 20):
        l = L[j]
        if "|" not in l:
            continue
        lab = l.split("|")[0].strip()
        v = nums(l)
        quote(p, l)
        if re.match(r"(Net decrease \(increase\) in income before taxes|(Increase to net loss/)?[Dd]ecrease to net income"
                    r"(/increase to net loss)? before taxes)", lab):
            total = v[col]
        elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
            tax = v[col]
        elif re.match(r"(Decrease \(increase\) in net income|(Increase to net loss/)?[Dd]ecrease to net income(/increase to net loss)?)$",
                      lab):
            dni = v[col]
            break
        else:
            items[clean(lab)] = v[col]
    assert None not in (total, tax, dni), (p, total, tax, dni)
    assert abs(sum(items.values()) - total) <= 1.5 and abs(total + tax - dni) <= 1.5, (p, items, total, tax, dni)
    return items, total, tax, ni


BD_RX = {2023: r"Full-Year 2023 GAAP EPS Was \$0\.14; Non-GAAP EPS Was \$1\.51; GAAP and Non-GAAP EPS Include Charges of \$(6\.21) per "
               r"Share for Certain Business Development Transactions",
         2024: r"Full-Year 2024 GAAP EPS Was \$6\.74; Non-GAAP EPS Was \$7\.65; GAAP and Non-GAAP EPS Include a Net Charge of \$(1\.28) "
               r"per Share Related to Certain Business Development Transactions",
         2025: r"Full-Year 2025 GAAP EPS Was \$7\.28; Non-GAAP EPS Was \$8\.98; GAAP and Non-GAAP EPS Include Charges of \$(0\.20) per "
               r"Share Related to Certain Business Development Transactions"}
NOBD22 = r"Full-Year 2022 GAAP EPS From Continuing Operations Was \$5\.71; Full-Year 2022 Non-GAAP EPS Was \$7\.48"


def test(y, q, col, ni_ps_shares):
    pr = PREL[q]
    items, total, tax, ni = recon2(pr, col)
    eq = sum(v for k, v in items.items() if re.match(EQUITY2, k))
    rec = sum(v for k, v in items.items() if re.match(RECURRING_RX, k))
    tot = total - eq
    one = tot - rec
    one_at = round(one * (1 + tax / tot), 1)
    bd_ps, bd_q = 0.0, None
    if y in BD_RX:
        m = re.search(BD_RX[y], norm(text(pr)))
        assert m, (y, "the headline's business development charges")
        bd_q = quote(pr, m.group(0))
        bd_ps = float(m.group(1))
    elif y == 2022:
        bd_q = sentence(pr, NOBD22)      # the 2022 headline lists no business development charge
    shares = ni_ps_shares
    bd_m = round(bd_ps * shares, 1)
    t = {"items": {k: v for k, v in items.items()}, "total": tot, "tax": tax, "ni": ni, "one_at": round(one_at + bd_m, 1),
         "rec": rec, "eq": eq, "one": one, "bd_ps": bd_ps, "bd_m": bd_m, "bd_q": bd_q, "shares": shares, "q": q}
    t["verdict"] = verdict(ni, t["one_at"])
    return t


TESTS = {}
for q in ("Q4 2021", "Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025"):
    y = int(q[3:])
    TESTS[y] = test(y, q, 2, PQ[q]["fy_actual"]["diluted_shares_m"])
    TESTS[y]["eps"] = PQ[q]["fy_actual"]["eps_gaap"]
# 2020, restated by the Q4 2021 release on continuing operations (its FY2020 column), re-tested on that basis (the ABT 2014, D 2014
# and WFC re-test): the reconciliation of 2018-2021 still lists the acquisition charges, so nothing is added
T20 = test(2020, "Q4 2021", 3, PQ["Q4 2021"]["_st"]["shares"][3])
T20["eps"] = PQ["Q4 2021"]["_st"]["eps"][3]
assert T20["eps"] == 1.78 and T20["ni"] == 4519 and T20["verdict"] == "AAPL", T20
assert [TESTS[y]["verdict"] for y in sorted(TESTS)] == [None, None, "AAPL", None, None], {y: t["verdict"] for y, t in TESTS.items()}


def items_text(t):
    s = ", ".join(f"{k} ${v:,.0f}M" for k, v in t["items"].items() if v and not re.match(RECURRING_RX, k) and not re.match(EQUITY2, k))
    return s or "none listed but the recurring lines"


def bd_text(t):
    if t["bd_ps"]:
        return f"; plus the headline's business development charges, {sm(t['bd_ps'])} a share after tax (${t['bd_m']:,.0f}M): '{t['bd_q']}'"
    return ""


def test_body(t):
    e0 = (t["ni"] + t["one_at"]) / t["shares"]
    return (f"its reconciliation's one-off items ({items_text(t)}; the recurring ${t['rec']:,.0f}M of acquisition- and "
            f"divestiture-related costs and the equity securities' {'gains' if t['eq'] < 0 else 'losses'} of ${abs(t['eq']):,.0f}M left "
            f"out) come to {'$' if t['one'] * (1 + t['tax'] / t['total']) >= 0 else '-$'}{abs(t['one'] * (1 + t['tax'] / t['total'])):,.0f}M "
            f"after tax (the reconciliation's tax apportioned by amount){bd_text(t)}: about {sm(t['one_at'] / t['shares'])} a share "
            f"against ${e0:.2f} without them")


def kept_text(t):
    return (f"${t['eps']:.2f} kept: {test_body(t)} (neither test is met; a negative figure is a net benefit)")


EXCL20 = (f"a distorted year on its restated basis: GAAP diluted EPS from continuing operations $1.78 (the {T20['q']} release, Organon "
          "discontinued; $2.78 with Organon in the FY2020 10-K, kept there); " + test_body(T20) + f" and net income from continuing "
          f"operations of ${T20['ni']:,.0f}M: reported EPS is under half the figure without them (the AAPL FY2002 test), re-tested on "
          "the basis the filing that restates it reports (the ABT 2014, D 2014 and WFC re-test), and no figure excluding only one-offs "
          "is published")
T23 = TESTS[2023]
EXCL23 = (f"a distorted year: GAAP diluted EPS $0.14 (the {T23['q']} release and the FY2023 10-K); " + test_body(T23) +
          f" and net income of ${T23['ni']:,.0f}M: its listed one-offs after tax exceed its net income, so reported EPS is under half "
          "the figure without them (the AAPL FY2002 test), and no figure excluding only one-offs is published (the company's non-GAAP "
          "$1.51 keeps the business development charges and removes the recurring acquisition-related costs); as the latest year it is "
          "excluded with its own days out of the P/E window (the NKE FY2018 rule, MRK's 2017)")

for q in ("Q4 2021", "Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025"):
    a = PQ[q]["fy_actual"]
    y = a["fy"]
    a["eps_normalized"] = a["eps_gaap"]
    if y == 2023:
        x23 = EXCL23.replace(" release and the FY2023 10-K)", " release)")       # the 10-K is not public yet
        a["excluded"] = x23
        a["normalization_note"] = "FY23 excluded: " + x23.split("; as the latest year")[0]
        continue
    a["normalization_note"] = (f"FY{y % 100:02d} ${a['eps_gaap']:.2f} GAAP diluted EPS{' from continuing operations' if y == 2021 else ''} "
                               f"from the {q} release ({kept_text(TESTS[y])}; the company's non-GAAP figure also removes the recurring "
                               "acquisition-related costs: shown only)")
r20 = PQ["Q4 2021"]["_st"]
PQ["Q4 2021"]["fy_actual"]["restates"] = {"2020": {
    "eps": 1.78, "excluded": EXCL20, "revenue_usd_b": round(r20["sales"][3] / 1000, 4), "diluted_shares_m": r20["shares"][3],
    "note": (f"the {T20['q']} release restates FY20 on continuing operations ($1.78; sales ${r20['sales'][3]:,.0f}M), re-tested on that "
             "basis: distorted")}}
for p in PRINTS:
    p.pop("_st", None)


# ══════════════════════════════════════════════════════════════════════════════════
# 4. Guides. The fiscal-year GAAP EPS range (Q4 2021 to Q1 2023 releases: its midpoint the current year's EPS unless the one-off test
#    on its own reconciliation, plus the charges its footnote says it includes, is met at the midpoint), the non-GAAP range beside it
#    shown only; from the Q2 2023 release the outlook gives non-GAAP EPS only ('has not provided a reconciliation of forward-looking
#    non-GAAP ... EPS to the most directly comparable GAAP measures'): no field (it removes the recurring acquisition-related costs), so
#    the last GAAP range in force stands for 2023 (the UNH, MMM and PCG reading) and from 2024, with no GAAP range, the
#    last full year's EPS (the rollover rule; the ABBV and DHR encoding). Revenue: the dollar range read as reported growth on the last
#    full year's sales, the year's stated sales growth winning where a release states it in numbers (2022, as decided in 2018-2021)
# ══════════════════════════════════════════════════════════════════════════════════
B = r"\$(\d\.\d\d)"
GUIDE_SPEC = [   # key, fy, the GAAP EPS sentence or None (non-GAAP only)
    ("Q4 2021", 2022, rf"Merck expects full-year 2022 GAAP EPS to be between {B} and {B}\."),
    ("Q1 2022", 2022, rf"Merck is raising and narrowing its full-year 2022 GAAP EPS range to be between {B} and {B}\."),
    ("Q2 2022", 2022, rf"Merck expects its estimated full-year 2022 GAAP EPS to be between {B} and {B}\."),
    ("Q3 2022", 2022, rf"Merck is lowering its expected full-year 2022 GAAP EPS to be between {B} and {B}\."),
    ("Q4 2022", 2023, rf"Merck expects full-year 2023 GAAP EPS to be between {B} and {B}\."),
    ("Q1 2023", 2023, rf"Merck is lowering and narrowing its full-year 2023 GAAP EPS range to be between {B} and {B}\."),
    ("Q2 2023", 2023, None), ("Q3 2023", 2023, None), ("Q4 2023", 2024, None), ("Q1 2024", 2024, None), ("Q2 2024", 2024, None),
    ("Q3 2024", 2024, None), ("Q4 2024", 2025, None), ("Q1 2025", 2025, None), ("Q2 2025", 2025, None), ("Q3 2025", 2025, None),
    ("Q4 2025", 2026, None), ("Q1 2026", 2026, None), ("Q2 2026", 2026, None), ("Q3 2026", 2026, None),
]
ADJ_RX = (r"(Merck|The Company) (now )?expects (its )?full-year (20\d\d )?non-GAAP EPS (range )?to be between \$(\d\.\d\d) and "
          r"\$(\d\.\d\d)")
NORECON_RX = (r"(Merck|The Company) has not provided a reconciliation of forward-looking non-GAAP[^.]*EPS[^.]*to the most directly "
              r"comparable GAAP measures?[^.]*\.")
REV_RX2 = (r"[^.]*full-year (?:(20\d\d) )?(?:sales|revenues?)(?: outlook)?[^.]{0,40}?(?:to be between|estimated to be between) "
           r"\$(\d\d\.\d) billion and \$(\d\d\.\d) billion(?:[^.]|\.\d)*\.")
GROWTH_RX2 = r"sales growth of (\d+)% to (\d+)% in 2022"
FOOT_RX = r"\*\*\*Includes \$(0\.5\d) of charges related to the Imago acquisition and upfront payment to Kelun-Biotech\."
GUIDES = []
for key, fy, grx in GUIDE_SPEC:
    p = PREL[key]
    doc = f"{key} release"
    T = norm(text(p))
    g = {"fy": fy, "published": dated(ACC[key])[0], "source": SID[key], "doc": doc}
    if grx:
        mg = re.search(grx, T)
        assert mg, (doc, grx[:60])
        quote(p, mg.group(0))
        lo, hi = float(mg.group(1)), float(mg.group(2))
        L = text(p).split("\n")
        r0 = next(i for i, l in enumerate(L) if re.fullmatch(rf"GAAP EPS \| \$? ?{lo:.2f} to \${hi:.2f}", l.strip()))
        assert re.match(rf"\$ in millions, except EPS amounts \| Full[- ]Year {fy}", L[r0 - 1]), (doc, L[r0 - 1])
        quote(p, L[r0])
        r1 = line_index(p, r"^Decrease \(increase\) in net income", 0, r0) + 1
        na = next(l for l in L[r0:r1] if l.startswith("Non-GAAP EPS that excludes items listed below"))
        quote(p, na)
        ma = re.search(r"\$? ?(\d\.\d\d) to \$ ?(\d\.\d\d)", na)
        alo, ahi = float(ma.group(1)), float(ma.group(2))
        items = {}
        total = tax = dni = eps_dif = None
        for i in range(r0 + 1, r1):
            l = L[i]
            if "|" not in l:
                continue
            lab = l.split("|")[0].strip()
            if lab.startswith("Non-GAAP"):
                continue
            quote(p, l)
            v = [num(x) for x in re.findall(r"\(?\$?[\d,]+(?:\.\d+)?\)?", l.split("|", 1)[1])]
            if lab.startswith("Difference"):
                eps_dif = v[0]
            elif lab.startswith("Net decrease (increase) in income before taxes"):
                total = v[0]
            elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
                tax = v[0]
            elif lab.startswith("Decrease (increase) in net income"):
                dni = v[0]
            else:
                assert len(v) == 1, (doc, l)
                items[clean(lab)] = v[0]
        assert None not in (total, tax, dni, eps_dif), (doc, items, total, tax, dni, eps_dif)
        assert abs(sum(items.values()) - total) <= 1.5 and abs(total + tax - dni) <= 1.5, (doc, items, total, tax, dni)
        assert abs((hi - lo) - (ahi - alo)) < 0.005 and abs(alo - lo - eps_dif) <= 0.011, (doc, lo, alo, eps_dif)
        eq = sum(v for k, v in items.items() if re.match(EQUITY2, k))
        rec = sum(v for k, v in items.items() if re.match(RECURRING_RX, k))
        one = total - eq - rec
        one_at = one * (1 + tax / (total - eq))
        shares = dni / eps_dif
        fn = re.search(FOOT_RX, T)
        foot_ps = float(fn.group(1)) if fn else 0.0
        if fn:
            quote(p, fn.group(0))
        one_ps = round(one_at / shares + foot_ps, 3)
        mid = (lo + hi) / 2
        ones = ", ".join(f"{k} {v:,.0f}" for k, v in items.items() if not re.match(RECURRING_RX, k) and not re.match(EQUITY2, k))
        g.update({"eps_guide": [lo, hi], "eps_quote": mg.group(0), "eps_adj": [alo, ahi], "eps_adj_quote": na.strip(),
                  "one_off_test": (f"its reconciliation's one-off items ({ones} before tax; the recurring acquisition- and "
                                   "divestiture-related costs and the equity securities' marks left out)"
                                   + (f" and the charges its footnote says it includes ('{fn.group(0)}')" if fn else "")
                                   + f" come to about {sm(one_ps)} a share after tax against the GAAP range (midpoint ${mid:.3f})")})
        if verdict(mid, one_ps):
            g["distorted"] = (f"its one-off items (about ${one_ps:.2f} a share after tax) meet the one-off test against the range's "
                              "midpoint, so it gives no field and the last full year's EPS stands")
        if fy == 2022:
            g["eps_basis_note"] = "continuing operations (Organon discontinued from 2021-06-02), as the release reports"
    else:
        ma = re.search(ADJ_RX, T)
        assert ma, (doc, "non-GAAP EPS sentence")
        quote(p, ma.group(0))
        nr = re.search(NORECON_RX, T)
        assert nr, (doc, "the no-reconciliation sentence")
        g.update({"eps_adj": [float(ma.group(6)), float(ma.group(7))], "eps_adj_quote": ma.group(0),
                  "adj_only": (f"the outlook gives non-GAAP EPS only, which removes the recurring acquisition- and divestiture-related "
                               f"costs and the restructuring costs, and no GAAP range: '{quote(p, nr.group(0))}'; so no field (the "
                               "ABBV and DHR encoding)")})
    mr = re.search(REV_RX2, T)
    assert mr and int(mr.group(1) or fy) == fy, (doc, "revenue range")
    quote(p, mr.group(0).strip())
    g["rev_quote"] = mr.group(0).strip()
    g["rev_guide_usd_b"] = [float(mr.group(2)), float(mr.group(3))]
    g["rev_basis_note"] = ("as reported, its stated exchange effect and the acquisitions and divestitures in it as published (the FY2010 "
                           "dollar-range reading)")
    mgr = re.search(GROWTH_RX2, mr.group(0))
    if mgr:
        g["rev_growth_stated"] = [float(mgr.group(1)), float(mgr.group(2))]
        g["rev_growth_note"] = "the year's sales growth as the release states it, as reported (its exchange effect in it), continuing operations"
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], g["source"]))


# ══════════════════════════════════════════════════════════════════════════════════
# 5. The history vintages (FY2021-FY2025 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that
#    reports it; 2017 excluded (decided in 2018-2021); 2020 on continuing operations distorted (from the FY2021 10-K); 2023 distorted
#    (from the FY2023 10-K); the builder starts the history after a distorted year once a kept year follows it
# ══════════════════════════════════════════════════════════════════════════════════
NORM_HEAD = ("diluted EPS attributable to Merck & Co., Inc. common shareholders, GAAP, from continuing operations where reported, each "
             "year from the latest filing that reports it (the statement of income's three years; Item 6 reserved); the company's "
             "non-GAAP EPS also removes the amortization of acquired intangibles, purchase accounting adjustments and intangible "
             "impairments ('acquisition- and divestiture-related costs') and the restructuring costs, which recur, so it is shown only; "
             "one-off tests: ")


def vintage(fy):
    p = P10K[fy]
    prev = VINTAGES[-1] if VINTAGES else V20
    eps, es, rev, sh, rs = {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        f = max((f for f in SEL if f <= fy and y in SEL[f]), default=None)
        if f is not None:
            x = SEL[f][y]
            eps[str(y)], rev[str(y)], sh[str(y)], es[str(y)] = x["eps"], round(x["sales"] / 1000, 4), x["shares"], TENK_ID[f]
        else:     # the years the new 10-Ks no longer print: the latest earlier vintage's, on their own sources
            eps[str(y)], es[str(y)] = prev["eps_gaap"][str(y)], prev["eps_sources"][str(y)]
            rev[str(y)], sh[str(y)] = prev["revenue_usd_b"][str(y)], prev["diluted_shares_m"][str(y)]
    x, x0 = SEL[fy][fy], SEL[fy][fy - 1]
    g = GEO[fy]
    us, us0 = g[fy][0], g[fy - 1][0]
    ocf = nums(find_row(p, r"Net Cash Provided by Operating Activities( of Continuing Operations)?")[0])[0]
    capex = abs(nums(find_row(p, r"Capital expenditures", line_index(p, r"^Net Cash Provided by Operating Activities"))[0])[0])
    cash = nums(find_row(p, r"Cash and cash equivalents")[0])[0]
    L = text(p).split("\n")
    sti = nums(find_row(p, r"Short-term investments")[0])[0] if any(l.startswith("Short-term investments |") for l in L) else 0.0
    buy = abs(nums(find_row(p, r"Purchases of treasury stock")[0])[0])
    opening, patent, generic = sentence(p, OPENING_RX), sentence(p, PATENT_RX), sentence(p, GENERIC_RX)
    divs, rate = DIV_RX[fy]
    dsent = sentence(p, divs)
    excl = {"2017": V20["eps_excluded"]["2017"], "2020": EXCL20}
    if fy >= 2023:
        excl["2023"] = EXCL23
    notes = ["2012 to 2016: kept as the FY2016 vintage tested them", "2017: excluded as the FY2017-FY2020 vintages tested it",
             "2018: kept as the FY2018 vintage tested it, with Organon (as first published)",
             "2019: $2.21 from continuing operations, not re-tested (before 2020, which takes the years before it)",
             "2020: " + EXCL20]
    for y in range(2021, fy + 1):
        if y == 2023:
            notes.append("2023: " + EXCL23.split("; as the latest year")[0])
        else:
            notes.append(f"{y}: {kept_text({**TESTS[y], 'ni': TESTS[y]['ni'], 'eps': eps[str(y)]})}")
    yrs = [str(y) for y in range(fy - 9, fy + 1)]
    v = {"published": SOURCES[TENK_ID[fy]]["published"], "sources": sorted(set(es.values()) | {TENK_ID[fy]}, key=lambda z: int(z[2:])),
         "company": "Merck & Co., Inc.", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
         "business_line": "prescription medicines, vaccines, biologic therapies and animal health products",
         "eps_gaap": dict(eps), "eps_normalized": {k: v for k, v in eps.items() if k not in excl},
         "eps_excluded": excl, "eps_sources": es,
         "revenue_usd_b": {k: rev[k] for k in yrs}, "revenue_sources": {k: es[k] for k in yrs}, "revenue_label": "sales",
         "diluted_shares_m": {k: sh[k] for k in yrs}, "shares_sources": {k: es[k] for k in yrs},
         "shares_note": ("average common shares outstanding assuming dilution, millions (the earnings per share note; 2019 on from "
                         "continuing operations, 2018 and before with Organon, as first published)"),
         "margin_signal_name": "Pre-tax margin change",
         "prev_fy_pretax_margin": round(x["pretax"] / x["sales"] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${x['pretax']:,.1f}M / sales ${x['sales']:,.1f}M (FY{fy} 10-K)",
         "prev_fy_gross_margin": round((x["sales"] - x["cos"]) / x["sales"] * 100, 2),
         "prev_fy_sales_growth": pct(x["sales"], x0["sales"]),
         "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(g[fy][1] - us, g[fy - 1][1] - us0),
         "tax_rate": round(x["taxes"] / x["pretax"], 4),
         "tax_note": f"FY{fy % 100:02d} taxes on income ${x['taxes']:,.1f}M / pre-tax ${x['pretax']:,.1f}M (FY{fy} 10-K)",
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf - capex) / 1000, 2),
         "fcf_note": f"net cash provided by operating activities ${ocf:,.1f}M less capital expenditures ${capex:,.1f}M",
         "cash_b": round((cash + sti) / 1000, 2),
         "cash_note": f"cash and cash equivalents ${cash:,.1f}M and short-term investments ${sti:,.1f}M at December 31",
         "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.2f} quarterly: '{dsent}' (FY{fy} 10-K)",
         "cash_return_text": (f"dividends ${rate:.2f} a quarter; purchases of treasury stock ${buy:,.1f}M in {fy} (FY{fy} 10-K, statement "
                              "of cash flows)"),
         "groups": segments(fy), "groups_basis": f"FY{fy % 100:02d} sales by segment, the rest as other revenues (FY{fy} 10-K)",
         "why": (f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{patent}' and '{generic}'; no 10-K of FY2009 to FY{fy} calls the "
                 "business cyclical"),
         "pe_window_start": "2011-01-01", "eps_first_excluded": copy.deepcopy(V20["eps_first_excluded"]),
         "note_sources": V20["note_sources"] + [SID[TESTS[y]["q"]] for y in range(2021, fy + 1)],
         "theme_reads": THEMES[fy],
         "normalization": NORM_HEAD + "; ".join(notes)}
    return v


VINTAGES = []
for fy in TENK:
    VINTAGES.append(vintage(fy))

# ══════════════════════════════════════════════════════════════════════════════════
# 6. Write: the base, unchanged, then the 2022-2026 facts appended
# ══════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
for k, x in BASE0.items():
    assert FACTS[k] == x, k
FACTS["_doc_2022_2026"] = ("Merck & Co., Inc. (NYSE: MRK) 2022-2026, appended by retro/generators/mrk/gen_mrk_2226.py from the filings of "
                           "the registrant CIK 310158 (retro/README.md, 'MRK 2022-2026'). Method r2.")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021", "_doc_2022_2026", "ticker", "sources",
         "history_vintages", "prints", "guides", "dividends", "events", "company_names", "successor_issuers", "pending_deals", "splits",
         "distributions", "theme_readings", "rule_t", "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("MRK.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(GUIDES)} guides, {len(VINTAGES)} vintages, {len(SOURCES)} sources added")
for y, t in sorted({2020: T20, **TESTS}.items()):
    print(f"  FY{y}: NI {t['ni']:,.0f}, one-offs {t['one']:,.0f} pre-tax, {t['one_at']:,.0f} after tax (bd {t['bd_m']:,.0f}), "
          f"recurring {t['rec']:,.0f}, equity {t['eq']:,.0f}: {t['verdict']}")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_mrk_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
