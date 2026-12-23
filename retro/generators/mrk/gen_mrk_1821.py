#!/usr/bin/env python3
"""
Extend retro/facts/MRK.json (Merck & Co., Inc., NYSE: MRK; the successor registrant CIK 310158 since the 2009-11-03 merger) with
2018-2021: the facts public from 2018-01-01 to 2021-12-31, from Merck's own filings.

    python3 -I retro/generators/mrk/gen_mrk.py MRK_DIR SGP_DIR              # the 2008-2009 sheet
    python3 -I retro/generators/mrk/gen_mrk_1013.py MRK_DIR SGP_DIR         # appends 2010-2013
    python3 -I retro/generators/mrk/gen_mrk_1417.py MRK_DIR SGP_DIR         # appends 2014-2017 (the base of this script)
    python3 -I retro/generators/mrk/gen_mrk_1821.py MRK_DIR SGP_DIR [--check]
    python3 -I retro/tools/verbatim.py SGP_DIR/checklist_mrk_1821.json

SGP_DIR (CIK 310158) also needs
    python3 retro/tools/edgar.py fetch 310158 SGP_DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/MRK.json as gen_mrk_1417.py writes it (2008-2017): every earlier source, vintage, print, guide and record is
asserted unchanged, and this script only appends. As in gen_mrk_1417.py every raw figure is read from its own labelled row, every rate
is computed, every quoted sentence is asserted word for word in its own filing, and SGP_DIR/checklist_mrk_1821.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next
trading day; before 09:30 ET, that day, before the open; during the session, that day. Only filings accepted on or before 2021-12-31
are read. --check compares the output with the committed fact sheet (the base is cut back first). Later ranges append (gen_mrk_2226.py),
so keep it byte-stable.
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
CUT = "2021-12-31"
D1, D = sys.argv[1], sys.argv[2]          # the base's MRK_DIR (unused here but for the base's 10-Ks), SGP_DIR (CIK 310158)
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
if CHECK:      # the committed sheet holds the 2018-2021 facts: cut it back to the 2008-2017 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 64},
            **{k: [x for x in BASE[k] if x.get("published", x.get("effective")) < "2018-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends", "distributions", "pending_deals")}}
    BASE.pop("_doc_2018_2021", None)
assert all(x["published"] < "2018-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 64 and BASE["distributions"] == []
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


pct = lambda a, b: round((a / b - 1) * 100, 1)
BASE_V = {v["fy_label"]: v for v in BASE["history_vintages"]}
V16 = BASE_V["FY16"]

# ══════════════════════════════════════════════════════════════════════════════════
# 0. Sources, in date order: the Q4 2017-Q3 2021 earnings releases (8-K Item 2.02, exhibit 99.1 the release, exhibit 99.2 the
#    sales tables), the FY2017-FY2020 10-Ks, the 8-K of 2021-06-03 (Item 2.01, the Organon & Co. distribution completed) and the
#    Item 7.01 8-K of 2021-06-21 (an unaudited continuing-operations recast, furnished "for informational purposes only": text only)
# ══════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2017", "0001104659-18-006007", "MK65", "Q1 2018 print (early May)"),
    ("Q1 2018", "0001104659-18-028825", "MK67", "Q2 2018 print (late July)"),
    ("Q2 2018", "0001104659-18-047535", "MK68", "Q3 2018 print (late October)"),
    ("Q3 2018", "0001104659-18-063797", "MK69", "Q4 2018 print (early February)"),
    ("Q4 2018", "0001104659-19-004932", "MK70", "Q1 2019 print (late April)"),
    ("Q1 2019", "0001104659-19-024842", "MK72", "Q2 2019 print (late July)"),
    ("Q2 2019", "0001104659-19-042471", "MK73", "Q3 2019 print (late October)"),
    ("Q3 2019", "0001104659-19-057074", "MK74", "Q4 2019 print (early February)"),
    ("Q4 2019", "0001104659-20-010958", "MK75", "Q1 2020 print (late April)"),
    ("Q1 2020", "0001104659-20-051922", "MK77", "Q2 2020 print (late July)"),
    ("Q2 2020", "0001104659-20-088675", "MK78", "Q3 2020 print (late October)"),
    ("Q3 2020", "0001104659-20-118364", "MK79", "Q4 2020 print (early February)"),
    ("Q4 2020", "0001104659-21-011912", "MK80", "Q1 2021 print (late April)"),
    ("Q1 2021", "0001104659-21-056877", "MK82", "Q2 2021 print (late July)"),
    ("Q2 2021", "0001104659-21-097239", "MK85", "Q3 2021 print (late October)"),
    ("Q3 2021", "0001104659-21-130675", "MK86", "Q4 2021 print (early February)"),
]
TENK = {2017: "0000310158-18-000005", 2018: "0000310158-19-000014", 2019: "0000310158-20-000005", 2020: "0000310158-21-000004"}
TENK_ID = {2017: "MK66", 2018: "MK71", 2019: "MK76", 2020: "MK81"}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Merck & Co., Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1; "
                  "exhibit 99.2, the sales tables)",
                  "the consolidated statement of " + ("income from continuing operations" if q in ("Q2 2021", "Q3 2021") else "income")
                  + " for the quarter (and year), sales by geography, the GAAP to non-GAAP reconciliations, the GAAP and non-GAAP EPS "
                  "ranges and the revenue outlook")
        for q, acc, sid, _ in REL}
PEX2 = {q: path("eightk", acc, "EX-99.2__*.rows.txt") for q, acc, _, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Merck & Co., Inc. FY{fy} 10-K",
                   ("selected financial data (sales, materials and production costs, income before taxes, taxes, diluted EPS, diluted "
                    "shares)" if fy < 2020 else "the consolidated statement of income's three years (Item 6 prints no selected data)")
                   + ", geographic and segment sales, cash flow, balance sheet, Item 1 and risk factors, the dividend declared")
        for fy, acc in TENK.items()}
SPIN_ACC, RECAST_ACC = "0001193125-21-180657", "0001104659-21-083528"
PSPIN = source("MK83", SPIN_ACC, "eightk", "8-K__*.rows.txt", "Merck & Co., Inc. 8-K of 2021-06-03 (Item 2.01, Completion of "
               "Acquisition or Disposition of Assets: the separation of Organon & Co.)",
               "the distribution of one-tenth of a share of Organon common stock for each Merck share, completed on 2021-06-02")
PRECAST = source("MK84", RECAST_ACC, "eightk", "8-K__*.rows.txt", "Merck & Co., Inc. 8-K of 2021-06-21 (Item 7.01: recast statements "
                 "of income on a continuing operations basis, furnished)",
                 "text only: unaudited recast quarters of 2020 and the first quarter of 2021 without Organon, 'for informational "
                 "purposes only' (no vintage)")
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
CONT = ("Q2 2021", "Q3 2021")     # the releases after the distribution report continuing operations (Organon discontinued)

# ══════════════════════════════════════════════════════════════════════════════════
# 1. The FY2017-FY2020 10-Ks: Item 6's five years (FY2017-FY2019); the FY2020 10-K prints no selected data, so its statement of
#    income's three years, the earlier years carried from the FY2019 vintage on their own sources (the ACN FY21, UNH and LLY rule).
#    Each 10-K repeats the earlier years as the one before printed them (asserted) but for two published revisions: the FY2017 10-K's
#    2017 (EPS $0.87 against the Q4 2017 release's $0.93) and the FY2018 10-K's cost of sales for 2014-2017 (ASU 2017-07, the pension
#    costs moved to other income; income before taxes unchanged)
# ══════════════════════════════════════════════════════════════════════════════════
ITEM6 = {"sales": r"Sales", "cos": r"(Materials and production|Cost of sales)", "pretax": r"Income before taxes",
         "taxes": r"Taxes on income", "shares": r"Average common shares outstanding assuming dilution \(millions\)",
         "ni": r"Net income attributable to Merck & Co\., Inc\.",
         "eps": r"Earnings per common share assuming dilution attributable to Merck & Co\., Inc\. common shareholders"}
STMT10K = {"sales": r"Sales", "cos": r"Cost of sales", "pretax": r"Income Before Taxes", "taxes": r"Taxes on Income",
           "ni": r"Net Income Attributable to Merck & Co\., Inc\.",
           "eps": r"Earnings per Common Share Assuming Dilution Attributable to Merck & Co\., Inc\. Common Shareholders"}


def selected(fy):
    p = P10K[fy]
    if fy < 2020:
        r0 = line_index(p, r"^Results for Year")
        years = [int(y) for y in re.findall(r"\b(20\d\d)\b", text(p).split("\n")[r0 - 1])]
        n, lo, hi, rx = 5, r0, r0 + 30, ITEM6
    else:     # the statement of income (the first row block that prints Sales with three years and the diluted EPS)
        r0 = line_index(p, r"^Sales \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        years = [int(y) for y in re.findall(r"\b(20\d\d)\b", " ".join(text(p).split("\n")[r0 - 3:r0]))][-3:]
        n, lo, hi, rx = 3, r0, r0 + 40, STMT10K
    assert years == list(range(fy, fy - n, -1)), (fy, years)
    out = {k: nums(find_row(p, v, lo, hi)[0]) for k, v in rx.items()}
    if fy == 2020:     # the diluted share count from the earnings per share note
        out["shares"] = nums(find_row(p, r"Average common shares outstanding assuming dilution")[0])
    for k, v in out.items():
        assert len(v) == n, (fy, k, v)
    return {y: {k: out[k][j] for k in out} for j, y in enumerate(years)}


SEL = {fy: selected(fy) for fy in TENK}
REVISED = {(2017, 2017, "eps"), (2017, 2017, "pretax"), (2017, 2017, "ni")}   # the FY2017 10-K against the Q4 2017 release (below)
for fy in TENK:
    for y in SEL[fy]:
        prev = SEL.get(fy - 1, {}).get(y)
        if prev:
            for k in ("sales", "pretax", "eps", "shares", "ni", "taxes"):
                assert abs(SEL[fy][y][k] - prev[k]) <= 0.5, (fy, y, k)
            if fy != 2018:     # the FY2018 10-K recasts cost of sales (ASU 2017-07); the others repeat it
                assert abs(SEL[fy][y]["cos"] - prev["cos"]) <= 0.5, (fy, y, "cos")
        elif y <= 2016:      # the FY2016 vintage (the base) as it stored them
            assert SEL[fy][y]["eps"] == V16["eps_gaap"][str(y)], (fy, y)
            assert abs(SEL[fy][y]["sales"] / 1000 - V16["revenue_usd_b"][str(y)]) < 0.0006, (fy, y)
            assert SEL[fy][y]["shares"] == V16["diluted_shares_m"][str(y)], (fy, y)


def geo(fy):
    """The geographic note: {year: (United States, total)} ($ millions)."""
    p = P10K[fy]
    i = line_index(p, r"Consolidated (revenues|sales) by geographic area where derived")
    L = text(p).split("\n")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", L[i + 1])]
    us = nums(find_row(p, r"United States", i, i + 3)[0])
    j = next(k for k in range(i + 2, i + 14) if re.fullmatch(r"[\d,]+( \| [\d,]+){2}", L[k].strip()))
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
    tot = nums(find_row(p, r"Total segment sales")[0])
    oth = nums(find_row(p, r"Other segment sales ?\(\d\)")[0])
    if fy == 2017:      # the FY2016 10-K's layout: the Pharmaceutical segment and the other segments (Animal Health in them)
        assert len(oth) == len(tot) == 9, (fy, oth, tot)
        parts = [("Pharmaceutical segment", (tot[2] - oth[2], tot[5] - oth[5])),
                 ("Other segments (as the 10-K's segment note names them)", (oth[2], oth[5]))]
    else:               # from the FY2018 10-K: Pharmaceutical, Animal Health and other segments, each U.S. | international | total
        ph = nums(find_row(p, r"Total Pharmaceutical segment sales")[0])
        ah = nums(find_row(p, r"Total Animal Health segment sales")[0])
        assert len(ph) == len(ah) == len(oth) == len(tot) == 9, (fy, ph, ah, oth, tot)
        assert abs(ph[2] + ah[2] + oth[2] - tot[2]) <= 1.5, fy
        parts = [("Pharmaceutical segment", (ph[2], ph[5])), ("Animal Health segment", (ah[2], ah[5])),
                 ("Other segments (as the 10-K's segment note names them)", (oth[2], oth[5]))]
    parts.append(("Other revenues", (sales[0] - tot[2], sales[1] - tot[5])))
    return [[n, round(a / 1000, 3), round((a / b - 1) * 100, 1) if b > 0 else None] for n, (a, b) in parts]


OPENING_RX = (r"Merck & Co\., Inc\. \(Merck or the Company\) is a global health care company that delivers innovative health solutions "
              r"through its prescription medicines, vaccines, biologic therapies and animal health products\.")
PATENT_RX = (r"If one or more important products lose patent protection in profitable markets, sales of those products are likely to "
             r"decline significantly as a result of generic versions of those products becoming available")
GENERIC_RX = r"In general, the Company faces increasing competition from lower-cost generic products\."
DIV_RX = {2017: (r"In November 2017, the Board of Directors declared a quarterly dividend of \$0\.48 per share on the Company’s common "
                 r"stock that was paid in January 2018", 0.48),
          2018: (r"In October 2018, Merck announced that its Board of Directors approved a 15% increase to the Company’s quarterly dividend, "
                 r"raising it to \$0\.55 per share from \$0\.48 per share on the Company’s outstanding common stock", 0.55),
          2019: (r"In November 2019, Merck’s Board of Directors declared a quarterly dividend of \$0\.61 per share on the Company’s "
                 r"outstanding common stock that was paid in January 2020", 0.61),
          2020: (r"In November 2020, Merck’s Board of Directors declared a quarterly dividend of \$0\.65 per share on the Company’s "
                 r"outstanding common stock that was paid in January 2021", 0.65)}
for fy in TENK:                  # no 10-K of the range calls the business cyclical (asserted)
    assert "cyclical" not in text(P10K[fy]).lower(), fy

# the live themes, read on each 10-K's own words (CLOUD from 2012-10-30, ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04,
# ENERGY_TRANSITION from 2015-12-12, EV from 2020-01-01, CRYPTO from 2020-10-21; the builder prints the readings of the themes live
# on AS_OF); each vintage reads all six, whichever are live while it is in force
CLIMATE_RX = r"Merck believes that climate change could present risks to its business\."


def theme_reads(fy):
    p = P10K[fy]
    low = text(p).lower()
    for w in ("e-commerce", "ecommerce", "streaming", "electric vehicle", "crypto", "blockchain", "bitcoin", "oil and gas"):
        assert w not in low, (fy, w)
    T = norm(text(p))
    m = re.search(r"[A-Z][^.]{0,400}\bcloud[^.]{0,300}\.", T)
    if m:
        cq = quote(p, m.group(0).strip())
        cl = (f"read as out of scope: its registered scope names no pharmaceutical business, and the FY{fy} 10-K's cloud words are "
              f"Merck's own information systems and an accounting standard, the first: '{cq}'")
    else:
        cl = f"read as out of scope: its registered scope names no pharmaceutical business, and the FY{fy} 10-K does not contain the word cloud"
    return {"CLOUD": cl,
            "ECOMMERCE": (f"read as out of scope: its registered scope names physical retail, and the FY{fy} 10-K contains no e-commerce "
                          "words"),
            "STREAMING": f"read as out of scope: its registered scope names television, and the FY{fy} 10-K contains no streaming words",
            "ENERGY_TRANSITION": (f"read as out of scope: Merck holds no oil, gas or coal reserves and no refining; the FY{fy} 10-K names "
                                  f"climate change only as a risk to its own operations ('{sentence(p, CLIMATE_RX)}')"),
            "EV": (f"read as out of scope: its registered scope names vehicles, auto parts and fuel retail, and the FY{fy} 10-K contains "
                   "no electric-vehicle words"),
            "CRYPTO": (f"read as out of scope: its registered scope names payments networks, banks, exchanges and remittance, and the "
                       f"FY{fy} 10-K contains no crypto or blockchain words")}


THEMES = {fy: theme_reads(fy) for fy in TENK}


# ══════════════════════════════════════════════════════════════════════════════════
# 2. The prints: each release's first consolidated statement of income (from Q2 2021, of income from continuing operations: Organon
#    discontinued, the year-ago quarter recast by the release itself), its sales table by quarter (exhibit 99.2: the quarter's nominal
#    and ex-exchange change, as stated) and its sales table by geography (GAAP against GAAP throughout, the change in whole percent)
# ══════════════════════════════════════════════════════════════════════════════════
def statement(p):
    lines = text(p).split("\n")
    h = next(i for i, l in enumerate(lines) if re.match(r"[1-4]Q\d\d \| [1-4]Q\d\d\b", l)    # the statement (its first row is Sales),
             and lines[i + 1].startswith("Sales |"))                                         # not a reconciliation
    lo, hi = h, h + 40
    hi = next((i for i in range(h + 2, h + 40) if re.match(r"[1-4]Q\d\d \| |GAAP TO NON-GAAP", lines[i])), hi)   # this table only
    cont = any(re.match(r"Income from Continuing Operations Before Taxes \|", l) for l in lines[lo:hi])
    spec = [("sales", r"Sales"), ("cos", r"(Materials and production|Cost of sales)( ?\(\d\))*"),
            ("pretax", r"(\(Loss\) )?Income( \(Loss\))?( from Continuing Operations)? (B|b)efore Taxes ?(\(\d\))?"),
            ("taxes", r"(Taxes on Income|Income Tax (\(Benefit\) )?Provision( \(Benefit\))?) ?(\(\d\))?"),
            ("shares", r"Average Shares Outstanding Assuming Dilution ?(\(\d\))?")]
    out = {}
    for k, rx in spec + ([] if cont else [("eps", r"(\(Loss\) )?Earnings( \(Loss\))? per Common Share Assuming Dilution ?(\(\d\))?")]):
        out[k] = vals(find_row(p, rx, lo, hi)[0], p, k)
    if cont:     # the diluted EPS from continuing operations: the first such row after the 'Assuming Dilution' heading
        d0 = next(i for i in range(lo, hi) if lines[i].startswith("Earnings per Common Share Assuming Dilution Attributable"))
        out["eps"] = vals(find_row(p, r"Income from Continuing Operations", d0, d0 + 2)[0], p, "eps")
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


def interim_10k(fy, q):
    """The 10-K's condensed interim financial data for a quarter: {income before taxes, diluted EPS} (the FY2017 10-K)."""
    p = P10K[fy]
    i = line_index(p, r"^Condensed Interim Financial Data \(Unaudited\)")
    L = text(p).split("\n")
    assert re.match(r"\(\$ in millions except per share amounts\) \| 4th Q", L[i + 1]) and L[i + 2].startswith(str(fy)), fy
    col = {4: 0, 3: 1, 2: 2, 1: 3}[q]
    pre = nums(find_row(p, r"Income before taxes", i, i + 12)[0])[col]
    eps = nums(find_row(p, r"\(Loss\) earnings per common share assuming dilution attributable to Merck & Co\., Inc\. common "
                           r"shareholders", i, i + 14)[0])[col]
    return pre, eps


PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    st = statement(PREL[q])
    assert st["continuing"] == (q in CONT), q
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
    scope = " from continuing operations (Organon discontinued; the year-ago quarter as the release recasts it)" if q in CONT else ""
    geo_note = (f"U.S. sales ${tc[3]:,.0f}M {tc[5]:+.0f}%, international ${tc[6]:,.0f}M {tc[8]:+.0f}% (the release's sales table by "
                f"geography, as stated{', continuing operations' if q in CONT else ''})")
    gm, gm0 = (sales - st["cos"][0]) / sales * 100, (sales0 - st["cos"][1]) / sales0 * 100
    tm, tm0 = st["pretax"][0] / sales * 100, st["pretax"][1] / sales0 * 100
    eq, eq0 = st["eps"][:2]
    lc_note = (f"sales {g:+.1f}%{scope} as the statement of income reports them; {lc:+.0f}% excluding exchange as exhibit 99.2's sales "
               f"table states it (acquisitions and divestitures in, as published) ('{bq}')")
    em = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    p = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
         "release_time": f"8-K accepted {filed}; public " + ("before the open of " + pub if "before the open" in filed else "from " + pub),
         "period_end": f"{fy}-{QEND[qn]}", "raw": raw,
         "sales_b": round(sales / 1000, 3), "sales_pct": g, "us_pct": tc[5], "intl_pct": tc[8], "geo_note": geo_note,
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
         "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": st["shares"][0],
         "lc_pct": lc, "lc_note": lc_note,
         "cash_return_text": "dividends as the latest 10-K states them; the release states no new dividend rate",
         "next_print": nxt,
         "eps_note": (f"GAAP diluted EPS{' from continuing operations' if q in CONT else ''} {em(eq)} against {em(eq0)} (the company's "
                      "non-GAAP figure is shown only: it removes the amortization of acquired intangibles and the restructuring costs, "
                      "which recur)")}
    if qn == 4:
        y1, y0 = st["sales"][2], st["sales"][3]
        assert abs(y1 - SEL[fy][fy]["sales"]) <= 1, (q, "the year's sales equal the 10-K's")
        c = None
        for pp in (PREL[q], PEX2[q]):
            L = text(pp).split("\n")
            for j, l in enumerate(L):
                if re.match(r"TOTAL SALES \(1\) \|", l) and len(nums(l)) == 9 and re.match(r"(Full Year )?20\d\d \| ", L[j - 1]) \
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
    PRINTS.append(p)
PQ = {p["quarter"]: p for p in PRINTS}


# ══════════════════════════════════════════════════════════════════════════════════
# 3. The one-off tests (the AAPL FY2002 test and its mirror), as decided in 2010-2013: per share and after tax, on the items each
#    reconciliation lists other than 'Acquisition-related costs' / 'Acquisition- and divestiture-related costs' (the amortization of
#    acquired intangibles and purchase accounting adjustments to inventories, with intangible impairments: recurring) and their
#    after-tax share attributable to noncontrolling interests; restructuring, legal charges, gains on divestitures, the debt
#    extinguishment loss, the Venezuela exchange losses, the additional health care reform fee and the AstraZeneca collaboration
#    charge are listed one-offs; the reconciliation's income tax on its items is apportioned to the one-off items by their share of
#    the pre-tax items (MRK's frozen encoding)
# ══════════════════════════════════════════════════════════════════════════════════
# (MRK 2018-2021) from the Q4 2020 release the line is split into 'Acquisition-related intangible asset impairment charges' and
# 'Other acquisition- and divestiture-related costs' with a 'Total' row (skipped: its parts are summed)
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


TESTS = {}
for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020"):
    y = int(q[3:])
    pr = PREL[q]
    lo = line_index(pr, r"^Acquisition(- and divestiture)?-related (intangible asset impairment charges|costs).*\| \$?[\d,]+ \| \$?[\d,]+ \| \$?[\d,]+ \| \$?[\d,]+$")
    hi = line_index(pr, r"^Decrease \(increase\) in net income", 0, lo) + 1
    items, total, tax, after, dni = recon_items(pr, lo, hi, 2)
    nil = find_row(pr, r"GAAP net (\(loss\) )?income ?(\(loss\))? ?\(?\d?\)?", lo - 10, lo)[0]
    ni = nums(nil)[2]
    one_at, rec, one = one_off(items, total, tax, after)
    TESTS[y] = {"items": items, "total": total, "tax": tax, "ni": ni, "one_at": one_at, "rec": rec, "one": one,
                "verdict": verdict(ni, one_at), "eps": PQ[q]["fy_actual"]["eps_gaap"], "shares": PQ[q]["fy_actual"]["diluted_shares_m"],
                "q": q}


# ══════════════════════════════════════════════════════════════════════════════════
# 4. Guides: the fiscal-year GAAP EPS range (its midpoint the current year's EPS unless the one-off test on its own reconciliation is
#    met at the midpoint), the non-GAAP range beside it (shown only), and the revenue range in dollars (read as reported growth on the
#    last full year's sales, as the FY2010 and 2014-2017 ranges were), and, new for MRK, the year's sales growth where the release
#    states it in numbers (2021: '8% to 12%', then from continuing operations '12% to 14%' and '14% to 15%'), which wins over the
#    dollar range (the TMO stated-growth reading): after the Organon distribution the dollar range is continuing operations while the
#    history's FY2020 sales hold Organon, and the stated growth is the company's own figure on one basis. The 2018-2021 reconciliations
#    of the guide print one figure per item (2014-2017: two); '(Income) loss from investments in equity securities' (from 2021) is
#    read as a recurring mark, left out of the one-off items like the acquisition-related costs (decided here; no verdict moves)
# ══════════════════════════════════════════════════════════════════════════════════
B = r"\$(\d\.\d\d)"
sm = lambda x: f"${x:.2f}" if x >= 0 else f"-${-x:.2f}"
GUIDE_SPEC = [   # key, fy, the GAAP EPS sentence (its two figures)
    ("Q4 2017", 2018, rf"Merck expects its full-year 2018 GAAP EPS to be between {B} and {B}"),
    ("Q1 2018", 2018, rf"Merck has lowered its full-year 2018 GAAP EPS range to be between {B} and {B}"),
    ("Q2 2018", 2018, rf"Merck narrowed and raised its full-year 2018 GAAP EPS range to be between {B} and {B}"),
    ("Q3 2018", 2018, rf"Merck narrowed and lowered its full-year 2018 GAAP EPS range to be between {B} and {B}"),
    ("Q4 2018", 2019, rf"Merck expects its full-year 2019 GAAP EPS to be between {B} and {B}"),
    ("Q1 2019", 2019, rf"Merck narrowed and raised its full-year 2019 GAAP EPS range to be between {B} and {B}"),
    ("Q2 2019", 2019, rf"Merck narrowed and reduced its full-year 2019 GAAP EPS range to be between {B} and {B}"),
    ("Q3 2019", 2019, rf"Merck narrowed and reduced its full-year 2019 GAAP EPS range to be between {B} and {B}"),
    ("Q4 2019", 2020, rf"Merck expects full-year 2020 GAAP EPS to be between {B} and {B}"),
    ("Q1 2020", 2020, rf"Merck lowered its full-year 2020 GAAP EPS to be between {B} and {B}"),
    ("Q2 2020", 2020, rf"Merck narrowed and raised its full-year 2020 GAAP EPS to be between {B} and {B}"),
    ("Q3 2020", 2020, rf"Merck narrowed and lowered its full-year 2020 GAAP EPS range to be between {B} and {B}"),
    ("Q4 2020", 2021, rf"Merck expects full-year 2021 GAAP EPS to be between {B} and {B}"),
    ("Q1 2021", 2021, rf"Merck now expects full-year 2021 GAAP EPS to be between {B} and {B}"),
    ("Q2 2021", 2021, rf"Merck expects full-year 2021 GAAP EPS to be between {B} and {B}"),
    ("Q3 2021", 2021, rf"Merck is raising and narrowing its full-year 2021 GAAP EPS range to be between {B} and {B}"),
]
REV_RX = (r"[^.]*full-year (20\d\d) revenues? (?:range )?(?:estimated )?to be between \$(\d\d\.\d) billion and \$(\d\d\.\d) billion"
          r"(?:[^.]|\.\d)*\.")
GROWTH_RX = r"sales growth of (\d+)% to (\d+)% in 2021"
EQUITY_RX = r"\((Income|Gains)\) (loss|losses) (from|on) investments in equity securities"
CONT_HEAD = {q: sentence(PREL[q], r"Financial information presented in this release reflects Merck’s results on a continuing "
                                  r"operations basis[^.]*\.") for q in CONT}
GUIDES = []
for key, fy, grx in GUIDE_SPEC:
    p = PREL[key]
    doc = f"{key} release"
    mg = re.search(grx, norm(text(p)))
    assert mg, (doc, grx[:60])
    quote(p, mg.group(0))
    lo, hi = float(mg.group(1)), float(mg.group(2))
    L = text(p).split("\n")
    r0 = next(i for i, l in enumerate(L) if re.fullmatch(rf"GAAP EPS \| \$? ?{lo:.2f} to \${hi:.2f}", l.strip()))
    assert re.match(rf"\$ in millions, except EPS amounts \| Full-Year {fy}", L[r0 - 1]), (doc, L[r0 - 1])
    quote(p, L[r0])
    r1 = line_index(p, r"^Decrease \(increase\) in net income", 0, r0) + 1
    na = next(l for l in L[r0:r1] if l.startswith("Non-GAAP EPS that excludes items listed below"))
    quote(p, na)
    ma = re.search(r"\$? ?(\d\.\d\d) to \$ ?(\d\.\d\d)", na)
    assert ma, (doc, na)
    alo, ahi = float(ma.group(1)), float(ma.group(2))
    items, after = {}, {}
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
        elif lab == "Restructuring costs Charge for the acquisition of Peloton":   # (Q3 2019) two labels and two figures in one row
            items["Restructuring costs"], items["Charge for the acquisition of Peloton"] = v
        elif lab.startswith("Net decrease (increase) in income before taxes"):
            total = v[0]
        elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
            tax = v[0]
            if total is None:     # (Q4 2018) one item, no subtotal row
                assert len(items) == 1, (doc, items)
                total = sum(items.values())
        elif lab.startswith("Decrease (increase) in net income"):
            dni = v[0]
        elif total is None:
            assert len(v) == 1, (doc, l)
            items[clean(lab)] = v[0]
        elif tax is not None and dni is None:
            after[clean(lab)] = v[0]
    assert None not in (total, tax, dni, eps_dif), (doc, items, total, tax, dni, eps_dif)
    assert abs(sum(items.values()) - total) <= 1.5 and abs(total + tax + sum(after.values()) - dni) <= 1.5, (doc, items, total, tax, dni)
    assert abs((hi - lo) - (ahi - alo)) < 0.005 and abs(alo - lo - eps_dif) <= 0.011, (doc, lo, alo, eps_dif)
    eq = sum(v for k, v in items.items() if re.match(EQUITY_RX, k))
    one_at, rec, one = one_off({k: v for k, v in items.items() if not re.match(EQUITY_RX, k)}, total - eq, tax, after)
    shares = dni / eps_dif
    one_ps = round(one_at / shares, 3)
    mid = (lo + hi) / 2
    ones = ", ".join(f"{k} {v:,.0f}" for k, v in items.items() if not re.match(RECURRING_RX, k) and not re.match(EQUITY_RX, k))
    g = {"fy": fy, "published": dated(ACC[key])[0], "source": SID[key], "doc": doc, "eps_guide": [lo, hi], "eps_quote": mg.group(0),
         "eps_adj": [alo, ahi], "eps_adj_quote": na.strip(),
         "one_off_test": (f"its reconciliation's one-off items ({ones} before tax, the recurring acquisition- and divestiture-related costs"
                          + (" and the equity securities' marks" if eq else "") + f" left out) come to about {sm(one_ps)} a share after "
                          f"tax against the GAAP range (midpoint ${mid:.3f}; a negative figure is a net benefit)")}
    if verdict(mid, one_ps):
        g["distorted"] = (f"its own reconciliation's one-off items (about ${one_ps:.2f} a share after tax, the recurring acquisition-related "
                          "costs left out) meet the one-off test against the range's midpoint, so it gives no field and the last full "
                          "year's EPS stands")
    if key in CONT:
        g["eps_basis_note"] = f"continuing operations (Organon discontinued from 2021-06-02): '{CONT_HEAD[key]}'"
    mr = re.search(REV_RX, norm(text(p)))
    assert mr and int(mr.group(1)) == fy, (doc, "revenue range")
    quote(p, mr.group(0).strip())
    g["rev_quote"] = mr.group(0).strip()
    g["rev_guide_usd_b"] = [float(mr.group(2)), float(mr.group(3))]
    g["rev_basis_note"] = ("as reported, its stated exchange effect and the acquisitions and divestitures in it as published (the FY2010 "
                           "dollar-range reading)")
    mgr = re.search(GROWTH_RX, mr.group(0))
    if mgr:
        g["rev_growth_stated"] = [float(mgr.group(1)), float(mgr.group(2))]
        g["rev_growth_note"] = ("the year's sales growth as the release states it, as reported (its exchange effect in it)"
                                + (", from continuing operations against 2020's continuing sales (the dollar range is continuing "
                                   "operations, the history's FY2020 holds Organon)" if key in CONT else ", Organon in it"))
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], g["source"]))


# ══════════════════════════════════════════════════════════════════════════════════
# 5. The Q4 prints' years and their tests: 2017 distorted (the AAPL FY2002 test), 2018-2020 kept; the FY2017 10-K revises Q4 2017
#    (the $226 million verubecestat impairment recorded in 2017, inside the recurring acquisition-related costs)
# ══════════════════════════════════════════════════════════════════════════════════
def items_text(t):
    return ", ".join(f"{k} ${v:,.0f}M" for k, v in t["items"].items() if v and not re.match(RECURRING_RX, k))


def kept_text(y, t=None):
    t = t or TESTS[y]
    e0 = (t["ni"] + t["one_at"]) / t["shares"]
    return (f"${t['eps']:.2f} kept: its reconciliation's one-off items ({items_text(t)}; the recurring ${t['rec']:,.0f}M of "
            f"acquisition-related costs left out) come to "
            f"{'$' if t['one_at'] >= 0 else '-$'}{abs(t['one_at']):,.0f}M after tax (the reconciliation's tax apportioned by amount), "
            f"about {sm(t['one_at'] / t['shares'])} a share against ${e0:.2f} without them (neither test is met; a negative figure is a "
            "net benefit)")


T17 = TESTS[2017]
TAX17 = sentence(PREL["Q4 2017"], r"amounts for fourth-quarter and full-year 2017 include a \$2\.6 billion provisional charge related to "
                                  r"U\.S\. tax legislation")
# the tax charge sits inside the reconciliation's tax line: read whole as an after-tax one-off, with only the rest apportioned, the
# one-offs are larger still (the verdict does not move)
ALT17 = round(T17["one"] * (1 + (T17["tax"] - 2600) / T17["total"]) + 2600, 1)
assert T17["verdict"] == "AAPL" and verdict(SEL[2017][2017]["ni"], T17["one_at"]) == "AAPL" and verdict(T17["ni"], ALT17) == "AAPL"
EXCL17 = (f"a distorted year: GAAP diluted EPS $0.93 (Q4 2017 release; $0.87 in the FY2017 10-K, the verubecestat impairment added); "
          f"the items its reconciliation lists ({items_text(T17)}; the recurring ${T17['rec']:,.0f}M of acquisition- and "
          f"divestiture-related costs left out) leave ${T17['one']:,.0f}M before tax, ${T17['one_at']:,.0f}M after the table's tax "
          f"apportioned by amount (its tax line includes '{TAX17}'; read whole, ${ALT17:,.0f}M): its listed one-off charges after tax "
          f"exceed its net income of ${T17['ni']:,.0f}M (${SEL[2017][2017]['ni']:,.0f}M in the 10-K): reported EPS is under half the "
          f"${(T17['ni'] + T17['one_at']) / T17['shares']:.2f} without them (the AAPL FY2002 test), and no figure excluding only one-offs "
          "is published (the company's non-GAAP EPS also removes the recurring acquisition-related costs and the restructuring costs); "
          "as the latest year it is excluded with its own days out of the P/E window (the NKE FY2018 rule, MRK's 2010)")
for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020"):
    a = PQ[q]["fy_actual"]
    y = a["fy"]
    if y == 2017:
        x17 = EXCL17.replace("(Q4 2017 release; $0.87 in the FY2017 10-K, the verubecestat impairment added)", "(the Q4 2017 release)")
        x17 = x17.replace(f" (${SEL[2017][2017]['ni']:,.0f}M in the 10-K)", "")     # the 10-K's figures are not public yet
        assert "10-K" not in x17
        a["excluded"] = x17
        a["normalization_note"] = "FY17 excluded: " + x17.split("; as the latest year")[0]
        a["eps_normalized"] = a["eps_gaap"]      # unused: the excluded branch wins (as for 2007, 2009 and 2010)
        continue
    assert TESTS[y]["verdict"] is None
    a["normalization_note"] = (f"FY{y % 100:02d} ${a['eps_gaap']:.2f} GAAP diluted EPS from the {q} release ({kept_text(y)}; the company's "
                               "non-GAAP figure also removes the recurring acquisition-related costs: shown only)")
    a["eps_normalized"] = a["eps_gaap"]

PRE17, EPS17 = interim_10k(2017, 4)
assert (PRE17, EPS17) == (1879.0, -0.39) and SEL[2017][2017]["eps"] == 0.87
VERU = sentence(P10K[2017], r"The IPR&D impairment charges in 2017 also include a charge of \$226 million to write-off the intangible asset "
                            r"related to verubecestat[^.]*\.")
r17 = PQ["Q4 2017"]["raw"]
tm17 = PRE17 / r17["rev_m"] * 100
PQ["Q4 2017"]["restated"] = [{
    "published": SOURCES["MK66"]["published"], "source": "MK66",
    "note": (f"revised by the FY2017 10-K's condensed interim financial data (income before taxes ${PRE17:,.0f}M, diluted EPS $(0.39)): "
             f"'{VERU}' (an impairment of an acquired intangible, inside the recurring acquisition-related costs)"),
    "raw": {"pretax_m": PRE17}, "eps_q": EPS17, "pretax_margin": round(tm17, 2),
    "pretax_margin_bp": round((tm17 - r17["pretax_prior_m"] / r17["rev_prior_m"] * 100) * 100, 1)}]


# ══════════════════════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2017-FY2020 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that
#    reports it; 2017 excluded as distorted (from the Q4 2018 print, once 2018 is kept, it takes the years before it: the builder's
#    rule, MRK's 2007 and 2010); the history keeps Organon (no 10-K of the range restates it)
# ══════════════════════════════════════════════════════════════════════════════════
NORM_HEAD = ("diluted EPS attributable to Merck & Co., Inc. common shareholders, GAAP, each year from the latest filing that reports it "
             "(Item 6; the FY2020 10-K's statement of income); the company's non-GAAP EPS also removes the amortization of acquired "
             "intangibles, purchase accounting adjustments and intangible impairments ('acquisition- and divestiture-related costs') and "
             "the restructuring costs, which recur, so it is shown only; one-off tests: ")
EXCL17_V = lambda fy: EXCL17.replace("$0.93 (Q4 2017 release; $0.87 in the FY2017 10-K, the verubecestat impairment added)",
                                     f"$0.87 (the FY{fy} 10-K; $0.93 in the Q4 2017 release, before the verubecestat impairment)")


def vintage(fy):
    p = P10K[fy]
    eps, es, rev, sh = {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        f = max((f for f in SEL if f <= fy and y in SEL[f]), default=None)
        if f is not None:
            x = SEL[f][y]
            eps[str(y)], rev[str(y)], sh[str(y)], es[str(y)] = x["eps"], round(x["sales"] / 1000, 4), x["shares"], TENK_ID[f]
        else:     # the years the new 10-Ks no longer print: the FY2016 vintage's, on their own sources
            eps[str(y)], es[str(y)] = V16["eps_gaap"][str(y)], V16["eps_sources"][str(y)]
            if str(y) in V16["revenue_usd_b"]:
                rev[str(y)], sh[str(y)] = V16["revenue_usd_b"][str(y)], V16["diluted_shares_m"][str(y)]
    x, x0 = SEL[fy][fy], SEL[fy][fy - 1]
    g = GEO[fy]
    us, us0 = g[fy][0], g[fy - 1][0]
    ocf = nums(find_row(p, r"Net Cash Provided by Operating Activities")[0])[0]
    capex = abs(nums(find_row(p, r"Capital expenditures", line_index(p, r"^Net Cash Provided by Operating Activities"))[0])[0])
    cash = nums(find_row(p, r"Cash and cash equivalents")[0])[0]
    sti = nums(find_row(p, r"Short-term investments")[0])[0]
    buy = abs(nums(find_row(p, r"Purchases of treasury stock")[0])[0])
    opening, patent, generic = sentence(p, OPENING_RX), sentence(p, PATENT_RX), sentence(p, GENERIC_RX)
    divs, rate = DIV_RX[fy]
    dsent = sentence(p, divs)
    keep = lambda d: {k: v for k, v in d.items() if int(k) >= 2011}
    kept = [f"{y}: {kept_text(y, {**TESTS[y], 'ni': SEL[fy][y]['ni'], 'eps': SEL[fy][y]['eps']})}" for y in range(2018, fy + 1)]
    norm_eps = {k: v for k, v in keep(eps).items() if k != "2017"}
    v = {"published": SOURCES[TENK_ID[fy]]["published"], "sources": sorted(set(es.values()) | {TENK_ID[fy]}, key=lambda z: int(z[2:])),
         "company": "Merck & Co., Inc.", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
         "business_line": "prescription medicines, vaccines, biologic therapies and animal health products",
         "eps_gaap": dict(eps), "eps_normalized": norm_eps, "eps_excluded": {"2017": EXCL17_V(fy)}, "eps_sources": es,
         "revenue_usd_b": keep(rev), "revenue_sources": {k: es[k] for k in keep(rev)}, "revenue_label": "sales",
         "diluted_shares_m": keep(sh), "shares_sources": {k: es[k] for k in keep(sh)},
         "shares_note": ("average common shares outstanding assuming dilution, millions (selected financial data" +
                         ("; FY2018-FY2020 from the FY2020 10-K's earnings per share note)" if fy == 2020 else ")")),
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
         "pe_window_start": "2011-01-01", "eps_first_excluded": copy.deepcopy(V16["eps_first_excluded"]),
         "note_sources": V16["note_sources"] + [SID[TESTS[y]["q"]] for y in range(2017, fy + 1)],
         "theme_reads": THEMES[fy],
         "normalization": (NORM_HEAD if fy == 2020 else NORM_HEAD.replace("; the FY2020 10-K's statement of income", ""))
                          + "; ".join(["2011 to 2016: kept as the FY2016 vintage tested them",
                                                 "2017: " + EXCL17_V(fy).split("; as the latest year")[0]] + kept)}
    return v


VINTAGES = [vintage(fy) for fy in TENK]


# ══════════════════════════════════════════════════════════════════════════════════
# 7. The Organon & Co. spin-off: announced in the 8-K of 2020-02-05 (Item 8.01, exhibit 99.3: text while pending), completed on
#    2021-06-02 (the 8-K of 2021-06-03, before the open); Yahoo books it as a 1048:1000 split on 2021-06-03, the first day MRK
#    traded without Organon: a distribution, so from that date its factor is undone for the days before it and prices stay as
#    traded (the SO Mirant, OKE, HON, WMB, IBM, DTE and DHR reading); per-share facts are not restated, and the history keeps
#    Organon until a 10-K restates it (none by 2021-12-31; the 8-K of 2021-06-21's unaudited recast is furnished, not a vintage)
# ══════════════════════════════════════════════════════════════════════════════════
PANN = source("MK87", "0001104659-20-010958", "eightk", "EX-99.3__*.rows.txt", "Merck & Co., Inc. press release of 2020-02-05 on the "
              "planned spin-off (8-K Item 8.01, exhibit 99.3)", "the intention to spin off the Women's Health, Legacy Brands and "
              "Biosimilars businesses into a new company (text while pending)")
ANN = sentence(PANN, r"Merck \(NYSE: MRK\), known as MSD outside the United States and Canada, today announced its intention to spin-off "
                     r"products from its Women’s Health, trusted Legacy Brands, and Biosimilars businesses into a new, yet-to-be-named, "
                     r"independent, publicly traded company\.")
SPIN = sentence(PSPIN, r"On June 2, 2021, Merck & Co\., Inc\. \(the “Company”\) completed the separation of Organon & Co\.[^.]*\.")
DIST = sentence(PSPIN, r"Each Company shareholder was entitled to receive one-tenth of a share of Organon common stock for each share "
                       r"of Company common stock[^.]*\.")
REC = sentence(PRECAST, r"The recast consolidated statements of income on a continuing operations basis and the financial information "
                        r"contained herein are for informational purposes only\.")
assert SOURCES["MK83"]["published"] == "2021-06-03"
DISTRIBUTIONS = [{
    "effective": "2021-06-03", "yahoo_factor": 1.048, "source": "MK83", "kind": "spin-off", "completed_source": "MK83",
    "note": (f"the spin-off of Organon & Co.: '{DIST}' (8-K accepted {SOURCES['MK83']['filed']}, MK83); Yahoo books it as a 1048:1000 "
             "split on 2021-06-03, the first day MRK traded without Organon; it is not a split, so from that date its factor is undone for "
             "the days before it and prices stay as traded (the window's days before it with Organon, the SO Mirant, OKE ONE Gas, HON, "
             "WMB, IBM, DTE and DHR reading); per-share facts are not restated, and the history keeps Organon until a 10-K restates it"),
    "completed_note": f"completed: '{SPIN}' (MK83)",
    "later_notes": [{"published": SOURCES["MK84"]["published"], "source": "MK84",
                     "note": f"the 8-K of 2021-06-21's continuing-operations recast is furnished, not a vintage: '{REC}'"}]}]
PENDING = [{"published": SOURCES["MK87"]["published"], "source": "MK87", "quote": ANN, "closed_by_distribution": True,
            "note": "the Organon & Co. spin-off, text until the filing that states it completed (the distribution record's source)"}]

# ══════════════════════════════════════════════════════════════════════════════════
# 8. Write: the base, unchanged, then the 2018-2021 facts appended
# ══════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
for k, x in BASE0.items():
    assert FACTS[k] == x, k
FACTS["_doc_2018_2021"] = ("Merck & Co., Inc. (NYSE: MRK) 2018-2021, appended by retro/generators/mrk/gen_mrk_1821.py from the filings of "
                           "the registrant CIK 310158 (retro/README.md, 'MRK 2018-2021'). Method r2.")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["distributions"] = BASE["distributions"] + DISTRIBUTIONS
FACTS["pending_deals"] = BASE["pending_deals"] + PENDING
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021", "ticker", "sources", "history_vintages", "prints",
         "guides", "dividends", "events", "company_names", "successor_issuers", "pending_deals", "splits", "distributions",
         "theme_readings", "rule_t", "price_basis"]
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
for y, t in sorted(TESTS.items()):
    print(f"  FY{y}: NI {t['ni']:,.0f}, one-offs {t['one']:,.0f} pre-tax, {t['one_at']:,.0f} after tax, recurring {t['rec']:,.0f}: {t['verdict']}")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_mrk_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
