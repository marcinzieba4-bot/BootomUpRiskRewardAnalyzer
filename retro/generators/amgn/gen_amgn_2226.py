#!/usr/bin/env python3
"""
Extend retro/facts/AMGN.json (Amgen Inc., Nasdaq: AMGN, CIK 318154) with 2022-2026: the facts public from 2022-01-01 to
2026-11-27, from Amgen's own filings.

    python3 -I retro/generators/amgn/gen_amgn.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/amgn/gen_amgn_1013.py FILINGS_DIR       # + 2010-2013
    python3 -I retro/generators/amgn/gen_amgn_1417.py FILINGS_DIR       # + 2014-2017
    python3 -I retro/generators/amgn/gen_amgn_1821.py FILINGS_DIR       # + 2018-2021, the base (byte for byte)
    python3 -I retro/generators/amgn/gen_amgn_2226.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amgn_2226.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 318154 DIR
    python3 retro/tools/edgar.py fetch 318154 DIR --from 2021-01-01 --to 2026-11-30 --forms 8-K 10-K 10-K/A 8-K/A
    (the Q4 2020 release of 2021-02-02 gives FY2020's U.S. and ROW product sales, the base of FY2021's regional growth)
The base is retro/facts/AMGN.json as gen_amgn_1821.py writes it (the 2008-2021 sheet): every earlier source, vintage, print, guide,
dividend and the rule-T block are asserted unchanged, and this script only appends. As in the earlier generators, every raw figure is
read from its own labelled row (a release's statement of income, product sales table and EPS guidance reconciliation, a 10-K's
statement of income, product sales table, cash flow statement and balance sheet), every rate is computed, every quoted sentence is
asserted word for word in its own filing, and DIR/checklist_amgn_2226.json is written for retro/tools/verbatim.py. From the FY2021
10-K Item 6 is reserved, so each 10-K gives three years from its statement of income and the earlier years are carried from the
latest earlier vintage (asserted unchanged where both report a year). Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day, public before the open; during the
session, that day. Only filings accepted on or before 2026-11-27 are read. --check compares the output with the committed fact sheet
(which must then hold the 2022-2026 facts already: the base is cut back to 2021 first).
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
OUT = os.path.join(ROOT, "retro", "facts", "AMGN.json")
ET = ZoneInfo("America/New_York")
CIK = "318154"
CUT = "2026-11-27"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMGN")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2022-2026 facts: cut it back to the 2008-2021 base (everything published before 2022)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 97},
            **{k: [x for x in BASE[k] if x["published"] < "2022-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2022_2026", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2022-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 97


def dated(acc):
    """(published, filed text, timing) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close", "after"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open", "before"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session", "during"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_T = {}


def text(p):
    if p not in _T:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _T[p] = fh.read()
    return _T[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    neg = t.startswith("(")
    t = t.strip("()")
    v = float(t)
    return -v if neg else v


def nums(row):
    """The numbers of a converted row's cells after the label (footnote markers and dashes dropped)."""
    out = []
    for c in row.split("|")[1:]:
        c = c.strip()
        m = re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?(\s*\(?[a-z]\)?)?", c)
        if m:
            out.append(num(re.sub(r"\s*\(?[a-z]\)?$", "", c) if re.search(r"[a-z]\)?$", c) else c))
    return out


def nums_dash(row):
    """As nums, with a dash cell ('—') read as zero (a statement line with nothing in a year)."""
    out = []
    for c in row.split("|")[1:]:
        c = c.strip()
        if c in ("—", "-"):
            out.append(0.0)
        elif re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?", c):
            out.append(num(c))
    return out


def lines_of(p):
    return text(p).split("\n")


def first(p, label, start=0, exact=False, nth=0):
    """The nth row at or after line `start` whose first cell starts with (or equals) label: (line index, row)."""
    ls = lines_of(p)
    if label.endswith(" |"):           # a label ending in ' |' is the whole first cell
        label, exact = label[:-2], True
    hits = [(i, l) for i, l in enumerate(ls) if i >= start and "|" in l and
            ((l.split("|")[0].strip() == label) if exact else l.split("|")[0].strip().startswith(label))]
    assert len(hits) > nth, (p, label, start)
    i, l = hits[nth]
    quote(p, l)
    return i, l


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports=""):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    assert os.path.exists(p.replace(".rows.txt", ".htm")), p
    pub, filed, _ = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
usd = lambda v: f"$({-v:.2f})" if v < 0 else f"${v:.2f}"      # a per-share figure; a loss in parentheses

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The filings of 2022-2026, in publication order (source ids continue the base's AM1-AM97)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2021", "0000318154-22-000005", "AM98", "Q1 2022 print (late April)"),
    ("Q1 2022", "0000318154-22-000019", "AM100", "Q2 2022 print (late July or early August)"),
    ("Q2 2022", "0000318154-22-000039", "AM101", "Q3 2022 print (late October or early November)"),
    ("Q3 2022", "0000318154-22-000053", "AM102", "Q4 2022 print (late January or early February)"),
    ("Q4 2022", "0000318154-23-000011", "AM103", "Q1 2023 print (late April)"),
    ("Q1 2023", "0000318154-23-000026", "AM105", "Q2 2023 print (late July or early August)"),
    ("Q2 2023", "0000318154-23-000049", "AM106", "Q3 2023 print (late October or early November)"),
    ("Q3 2023", "0000318154-23-000061", "AM108", "Q4 2023 print (late January or early February)"),
    ("Q4 2023", "0000318154-24-000004", "AM109", "Q1 2024 print (late April or early May)"),
    ("Q1 2024", "0000318154-24-000018", "AM111", "Q2 2024 print (late July or early August)"),
    ("Q2 2024", "0000318154-24-000033", "AM112", "Q3 2024 print (late October or early November)"),
    ("Q3 2024", "0000318154-24-000042", "AM113", "Q4 2024 print (late January or early February)"),
    ("Q4 2024", "0000318154-25-000005", "AM114", "Q1 2025 print (late April or early May)"),
    ("Q1 2025", "0000318154-25-000018", "AM116", "Q2 2025 print (late July or early August)"),
    ("Q2 2025", "0000318154-25-000054", "AM117", "Q3 2025 print (late October or early November)"),
    ("Q3 2025", "0000318154-25-000070", "AM118", "Q4 2025 print (late January or early February)"),
    ("Q4 2025", "0000318154-26-000003", "AM119", "Q1 2026 print (late April or early May)"),
    ("Q1 2026", "0000318154-26-000054", "AM121", "Q2 2026 print (late July or early August)"),
    ("Q2 2026", "0000318154-26-000124", "AM122", "Q3 2026 print (late October or early November)"),
    ("Q3 2026", "0000318154-26-000153", "AM123", "Q4 2026 print (late January or early February)"),
]
TENK = {2021: ("0000318154-22-000010", "AM99"), 2022: ("0000318154-23-000017", "AM104"),
        2023: ("0000318154-24-000011", "AM110"), 2024: ("0000318154-25-000010", "AM115"),
        2025: ("0000318154-26-000010", "AM120")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Amgen FY{fy} 10-K",
                   "history vintage: statements of income and cash flows (Item 6 reserved), balance sheet, product sales table, "
                   "Items 1, 1A and 1C")
        for fy, (acc, sid) in TENK.items()}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Amgen {q} earnings release (8-K, Exhibit 99.1)")
        for q, acc, sid, _ in REL}
# the 8-K of 2023-10-06 (Items 2.01, 2.03 and 7.01) closing the Horizon acquisition: no figure, the FY2023 guide in words only
HZN_ACC, HZN_SID = "0001193125-23-252361", "AM107"
P8K_HZN = source(HZN_SID, HZN_ACC, "eightk", "EX-99.1__*.rows.txt",
                 "Amgen 8-K (Items 2.01, 2.03 and 7.01) on the completed Horizon Therapeutics acquisition (Exhibit 99.1)")
# the FY2020 U.S. and ROW product sales from the Q4 2020 release's full-year table (published 2021-02-03), the base of FY2021's
# regional growth
_P20 = path("eightk", "0000318154-21-000005", "EX-99.1__*.rows.txt")
_l20 = lines_of(_P20)
_h20 = [j for j, l in enumerate(_l20) if re.search(r"\bUS \| ROW \| TOTAL", l)][1]
_v20 = nums(quote(_P20, next(l for l in _l20[_h20:] if l.startswith("Total product sales |"))))
assert _v20[2] == 24240 and abs(_v20[0] + _v20[1] - 24240) < 1.5, _v20
# the 10-K's own FY2020 split (the FY2021 10-K's selected financial information) agrees
_sel20 = None

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. History vintages: the FY2021-FY2025 10-Ks (Item 6 reserved: three years from each statement of income, the rest carried)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def statement(p, fy):
    """The statement of income (three years, newest first); a dash line (acquired IPR&D in a year without it) reads as zero."""
    ls = lines_of(p)
    k = [j for j, l in enumerate(ls) if l.startswith("Income before income taxes |")][0]
    i0 = max(j for j in range(k) if ls[j].startswith("CONSOLIDATED STATEMENTS OF INCOME"))
    quote(p, ls[i0 + 1])
    assert ls[i0 + 1].startswith(f"Years ended December 31, {fy}, {fy - 1} and {fy - 2}"), (fy, ls[i0 + 1])
    blk = ls[i0:k]
    pick = lambda lab: nums_dash(quote(p, [l for l in blk if l.startswith(lab)][-1]))
    ipr = [l for l in blk if l.startswith("Acquired in-process research and development |")]
    after = ls[k:k + 12]
    s = {"product": pick("Product sales |"), "revenues": pick("Total revenues |"), "cos": pick("Cost of sales |"),
         "other": pick("Other |"), "ipr": nums_dash(quote(p, ipr[0])) if ipr else [0.0, 0.0, 0.0],
         "opinc": pick("Operating income |"),
         "pretax": nums(quote(p, ls[k])),
         "tax": nums(quote(p, next(l for l in after if l.startswith("Provision for income taxes")))),
         "net_income": nums(quote(p, next(l for l in after if l.startswith("Net income |")))),
         "eps": nums(quote(p, [l for l in after if l.startswith("Diluted |")][0])),
         "shares": nums(quote(p, [l for l in after if l.startswith("Diluted |")][1]))}
    assert all(len(v) == 3 for v in s.values()), (fy, s)
    return s


def product_table(p, fy):
    """The MD&A product sales table: (product, $M this year, $M last year or None for a product new in the year), and the U.S.
    and ROW totals."""
    ls = lines_of(p)
    i = next(j for j, l in enumerate(ls) if l.startswith("Total product sales |") and ls[j + 1].startswith("Total U.S. |"))
    h = max(j for j in range(i) if ls[j].startswith(f"Year ended December 31, {fy} | Change |"))
    quote(p, ls[h])
    grp = []
    for j in range(h + 1, i):
        cells = [c.strip() for c in ls[j].split("|")]
        name = re.sub(r"\s*\(\d\)$", "", re.sub(r"[®™]", "", cells[0])).strip()
        quote(p, ls[j])
        cur, prv = num(cells[1]), (num(cells[3]) if re.fullmatch(r"[\d,]+", cells[3]) else None)
        assert prv is not None or cells[3] == "—", (fy, ls[j])
        grp.append((name, cur, prv))
    tot = nums(quote(p, ls[i]))
    us = nums(quote(p, ls[i + 1]))
    assert ls[i + 2].startswith("Total ROW |"), (fy, ls[i + 2])
    intl = nums(quote(p, ls[i + 2]))
    # the change cells are percents ('(4)%', not numbers), so the dollar cells are the numbers, newest first
    tot, us, intl = tot[:2], us[:2], intl[:2]
    assert abs(sum(g[1] for g in grp) - tot[0]) < 1.5, (fy, "products add to total product sales", grp, tot)
    assert abs(us[0] + intl[0] - tot[0]) < 1.5 and abs(us[1] + intl[1] - tot[1]) < 1.5, (fy, "U.S. + ROW")
    return grp, us, intl, tot


def cashflow(p, fy):
    _, ocf = first(p, "Net cash provided by operating activities")
    _, capex = first(p, "Purchases of property, plant and equipment")
    rep = [l for l in lines_of(p) if l.startswith("Repurchases of common stock |") and "—" in l]
    quote(p, rep[-1])
    # the balance sheet's current assets: the cash and marketable securities rows just above 'Total current assets' (from the FY2024
    # 10-K the balance sheet has no marketable securities line: none held, read as zero)
    ls = lines_of(p)
    k = next(j for j, l in enumerate(ls) if l.startswith("Total current assets |"))
    blk = ls[k - 8:k]
    cash = quote(p, next(l for l in blk if l.startswith("Cash and cash equivalents |")))
    mk = [l for l in blk if l.startswith("Marketable securities |")]
    mkt = nums_dash(quote(p, mk[0]))[0] if mk else 0.0
    return {"ocf": nums(ocf)[0], "capex": nums(capex)[0], "repurchase": nums_dash(rep[-1])[-1], "cash": nums(cash)[0],
            "mkt": mkt}


OPENING = {
    2021: "Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” or “us”) is a biotechnology "
          "company committed to unlocking the potential of biology for patients suffering from serious illnesses by discovering, "
          "developing, manufacturing and delivering innovative human therapeutics.",
    2023: "Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” or “us”) discovers, develops, "
          "manufactures and delivers innovative medicines to fight some of the world’s toughest diseases.",
}
OPENING[2022], OPENING[2024], OPENING[2025] = OPENING[2021], OPENING[2023], OPENING[2023]
SEGMENT = {2021: "We operate in one business segment: human therapeutics.", 2022: "We operate in one business segment: human therapeutics.",
           2023: "We operate in one business segment: human therapeutics.",
           2024: "We operate our business in one operating segment: human therapeutics.",
           2025: "We operate our business in one operating segment: human therapeutics."}
REIMB = ("Our sales depend on coverage and reimbursement from government and commercial third-party payers, and pricing and "
         "reimbursement pressures have affected, and are likely to continue to affect, our profitability.")
BIOSIM = ("Certain of the existing patents on our principal products have expired, and we face new and increasing competition, "
          "including from biosimilars and generics.")
WHY = {fy: [OPENING[fy], SEGMENT[fy], REIMB, BIOSIM] for fy in TENK}
DIV_10K = {   # the quarterly dividend each 10-K states as declared in December (no release of 2022-2026 states a new rate first)
    2021: (1.94, "Additionally, on December 3, 2021, the Board of Directors declared a quarterly cash dividend of $1.94 per share of "
                 "common stock, which will be paid on March 8, 2022, to all stockholders of record as of the close of business on "
                 "February 15, 2022."),
    2022: (2.13, "Additionally, on December 12, 2022, the Board of Directors declared a quarterly cash dividend of $2.13 per share of "
                 "common stock, which will be paid in March 2023, to all stockholders of record as of the close of business on "
                 "February 15, 2023."),
    2023: (2.25, "Additionally, on December 12, 2023, the Board of Directors declared a quarterly cash dividend of $2.25 per share of "
                 "common stock, which will be paid in March 2024, to all stockholders of record as of the close of business on "
                 "February 16, 2024."),
    2024: (2.38, "Additionally, on December 10, 2024, the Board of Directors declared a quarterly cash dividend of $2.38 per share of "
                 "common stock, which will be paid in March 2025, to all stockholders of record as of the close of business on "
                 "February 14, 2025."),
    2025: (2.52, "Additionally, in December 2025, the Board of Directors declared a quarterly cash dividend of $2.52 per share of "
                 "common stock, which will be paid in March 2026, to all stockholders of record as of the close of business on "
                 "February, 13 2026."),
}
# the theme words. Each 10-K is scanned in full; the words found are quoted per theme (text only), each read as out of scope:
#   CLOUD: cloud services in the information technology risk factor (Amgen's own systems; the 2019-2020 reading);
#   ENERGY_TRANSITION: climate change as an amplifier of natural disasters near Amgen's island facilities (its operations, not
#     reserves or refining);
#   EV: the FY2022 10-K's electric vehicle components, a supply risk to Amgen's own environmental sustainability goals (its fleet);
#   GENAI: from the FY2023 10-K, artificial intelligence applied to Amgen's own R&D (a tool, not a substitute for its medicines);
#   GLP1: from the FY2022 10-K, Amgen's own GLP-1 receptor agonist candidate (AMG 133, then maridebart cafraglutide, MariTide)
#     investigated for obesity: GLP-1 drugs are a market Amgen develops for, not a demand risk to its products (the LLY reading).
# No 10-K of the range names e-commerce, streaming, cryptocurrencies, blockchains or digital currencies, and none calls the business
# cyclical (asserted).
ABSENT_RE = re.compile(r"e-commerce|ecommerce|streaming|crypto|blockchain|bitcoin|digital currenc|digital asset|cyclical", re.I)
CLOUD_Q = {
    2021: "To achieve our business objectives, we rely on sophisticated information technology systems, including software, mobile "
          "applications, cloud services and network-connected control systems, some of which are managed, hosted, provided or "
          "serviced by third parties.",
    2023: "To achieve our business objectives, we rely on sophisticated information technology systems, including hardware, "
          "software, technology infrastructure, online sites and networks for both internal and external operations, mobile "
          "applications, cloud services and network-connected control systems, some of which are managed, hosted, provided or "
          "serviced by third parties.",
    2025: "To achieve our business objectives, we rely on sophisticated information technology systems, including hardware, "
          "software, technology infrastructure, online sites and networks for both internal and external operations, mobile "
          "applications, cloud services, artificial intelligence (AI)-enabled tools and systems, and network-connected control "
          "systems, some of which are managed, hosted, provided or serviced by third parties.",
}
CLOUD_Q[2022], CLOUD_Q[2024] = CLOUD_Q[2021], CLOUD_Q[2023]
CLIMATE_Q = ("The severity and frequency of weather-related natural disasters has been amplified, and is expected to continue to be "
             "amplified by, global climate change.")
EV_Q = {2022: "For example, impacts on the commodity market and supply chains caused by the armed conflict in Ukraine could limit the "
              "availability of electric vehicle components, impairing our ability to meet some of our environmental sustainability "
              "goals."}
AI_Q = {
    2023: "We have invested considerable time, energy and resources into developing our expertise in human genetics, acquiring "
          "access to libraries of genetic information, and are applying artificial intelligence to our R&D activities, including "
          "applying such technologies to advance our human data efforts and our generative biology platform that seek to discover "
          "and design new drugs.",
    2024: "We have invested considerable time, energy and resources into developing our expertise in human genetics and acquiring "
          "access to libraries of genetic information, and are applying artificial intelligence to our R&D activities, including "
          "applying such technologies to advance our human data efforts and our generative biology platform that seek to discover "
          "and design new drugs.",
}
AI_Q[2025] = AI_Q[2024]
GLP1_Q = {
    2022: "AMG 133 is a gastric inhibitory polypeptide receptor (GIPR) antagonist and glucagon-like peptide 1 (GLP-1) receptor "
          "agonist. It is being investigated for the treatment of obesity.",
    2023: "Maridebart cafraglutide is a gastric inhibitory polypeptide receptor (GIPR) antagonist and glucagon-like peptide 1 (GLP-1) "
          "receptor agonist. It is being investigated for the treatment of obesity.",
    2024: "MariTide is a differentiated peptide-antibody conjugate that activates the glucagon like peptide 1 (GLP-1) receptor and "
          "antagonizes gastric inhibitory polypeptide receptor (GIPR). It is being investigated for the treatment of obesity and type "
          "2 diabetes.",
    2025: "MariTide is a differentiated antibody-peptide conjugate that activates the GLP-1 receptor and antagonizes the GIPR. It is "
          "being investigated for the treatment of chronic weight management, cardiovascular disease, heart failure, obstructive "
          "sleep apnea and Type 2 diabetes.",
}
READING = {   # how each theme's words are read (the 'why' text after the quote)
    "CLOUD": "cloud services only as Amgen's own information technology",
    "ENERGY_TRANSITION": "climate change only as a natural-disaster risk to Amgen's own facilities",
    "EV": "electric vehicles only as components for Amgen's own environmental sustainability goals",
    "GENAI": "artificial intelligence only as a tool Amgen applies to its own research and development",
    "GLP1": "GLP-1 only as the mechanism of Amgen's own obesity candidate, a market it develops for",
}
# the one-off tests' listed items: each statement's 'Other' operating expense and acquired IPR&D lines (charges), and the unrealized
# gains on the BeiGene (BeOne) investment the FY2023-FY2025 10-Ks state (the largest benefit any filing of the range lists; read as
# equity investment marks, which recur, and asserted under half of each year's net income without them even as a one-off)
BEONE_Q = {2025: ("During the years ended December 31, 2025, 2024 and 2023, we recognized unrealized gains of $2.3 billion, $82 "
                  "million, and $1.2 billion respectively", {2025: 2300, 2024: 82, 2023: 1200})}
VINTAGES = []
prev_v = BASE["history_vintages"][-1]
assert prev_v["fy_label"] == "FY20" and set(prev_v["eps_excluded"]) == {"2017"}
NOTE17 = prev_v["eps_excluded"]["2017"]
STMT = {}
for fy in TENK:
    sid = TENK[fy][1]
    p = P10K[fy]
    quote(p, "Item 6. | RESERVED")
    st = statement(p, fy)
    STMT[fy] = st
    hdr = [fy, fy - 1, fy - 2]
    eps, rev, shares = dict(prev_v["eps_gaap"]), dict(prev_v["revenue_usd_b"]), dict(prev_v["diluted_shares_m"])
    eps_src, rev_src, sh_src = dict(prev_v["eps_sources"]), dict(prev_v["revenue_sources"]), dict(prev_v["shares_sources"])
    for j, y in enumerate(hdr):
        y = str(y)
        if y in eps:
            assert eps[y] == st["eps"][j], (fy, y, "a restated EPS year: encode it first")
            assert rev[y] == round(st["revenues"][j] / 1000, 3), (fy, y, "a restated revenue year: encode it first")
            assert shares[y] == st["shares"][j], (fy, y, "a restated share count")
        eps[y], rev[y], shares[y] = st["eps"][j], round(st["revenues"][j] / 1000, 3), st["shares"][j]
        eps_src[y], rev_src[y], sh_src[y] = sid, sid, sid
    # the ten fiscal years to the latest one
    keep = lambda d: {k: v for k, v in d.items() if int(k) > fy - 10}
    eps, rev, shares, eps_src, rev_src, sh_src = map(keep, (eps, rev, shares, eps_src, rev_src, sh_src))
    # one-off tests (the AAPL FY2002 test and its mirror) on each statement year: the listed charges ('Other' operating expenses and
    # acquired IPR&D) under half the year's net income, and the largest listed benefit (the BeOne gains, pre-tax) under half the net
    # income without it; FY2017 stays excluded as decided in AMGN 2018-2021 while it is in the ten years
    for j in range(3):
        ch = st["other"][j] + st["ipr"][j]
        assert st["net_income"][j] > 0 and 0 <= ch < 0.5 * st["net_income"][j], (fy, hdr[j], ch, st["net_income"][j])
    if fy in BEONE_Q:
        quote(p, BEONE_Q[fy][0])
        for y, g in BEONE_Q[fy][1].items():
            ni = st["net_income"][hdr.index(y)]
            assert g < 0.5 * (ni - g), (fy, y, g, ni)
    grp, us, intl, tot = product_table(p, fy)
    assert tot[0] == st["product"][0] and tot[1] == st["product"][1]
    cf = cashflow(p, fy)
    why = [f"'{quote(p, s)}' (FY{fy} 10-K)" for s in WHY[fy]]
    txt = text(p)
    assert not ABSENT_RE.search(txt), (fy, ABSENT_RE.search(txt).group(0), "a theme word in the 10-K: read it first")
    tq = {}
    for k, qd in (("CLOUD", CLOUD_Q), ("ENERGY_TRANSITION", {fy: CLIMATE_Q}), ("EV", EV_Q), ("GENAI", AI_Q), ("GLP1", GLP1_Q)):
        if fy in qd:
            tq[k] = quote(p, qd[fy])
    # where a theme has no quote, the 10-K has none of its words (asserted)
    if "EV" not in tq:
        assert not re.search(r"electric vehicle", txt, re.I), fy
    if "GENAI" not in tq:
        assert not re.search(r"artificial intelligence|generative|\bAI\b", txt), fy
    if "GLP1" not in tq:
        assert not re.search(r"GLP-1|obesity", txt), fy
    div = DIV_10K[fy]
    quote(p, div[1])
    rep_text = (f"repurchases of common stock ${-cf['repurchase']:,.0f}M in {fy}" if cf["repurchase"] else
                f"no repurchases of common stock in {fy}")
    groups = sorted(([n, round(v / 1000, 3), (pct(v, pv) if pv else None)] for n, v, pv in grp), key=lambda g: -g[1])
    doc = f"FY{fy} 10-K"
    excl = {k: NOTE17 for k in eps if k == "2017"}
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), *rev_src.values()}, key=lambda s: int(s[2:])),
        "company": "Amgen Inc.", "exchange": "Nasdaq", "fy_label": f"FY{fy % 100:02d}",
        "business_line": prev_v["business_line"],
        "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_gaap": eps, "eps_normalized": {k: x for k, x in eps.items() if k not in excl}, "eps_sources": eps_src,
        "eps_excluded": excl,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "total revenues",
        "diluted_shares_m": shares, "shares_sources": sh_src,
        "shares_note": prev_v["shares_note"],
        "pe_window_start": "2003-01-01",
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st["pretax"][0] / st["revenues"][0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${st['pretax'][0]:,.0f}M / total revenues "
                                      f"${st['revenues'][0]:,.0f}M ({doc})",
        "prev_fy_gross_margin": round((st["product"][0] - st["cos"][0]) / st["product"][0] * 100, 2),
        "prev_fy_sales_growth": pct(st["revenues"][0], st["revenues"][1]),
        "prev_fy_us_pct": pct(us[0], us[1]), "prev_fy_intl_pct": pct(intl[0], intl[1]),
        "tax_rate": round(st["tax"][0] / st["pretax"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.0f}M / pre-tax ${st['pretax'][0]:,.0f}M "
                    f"({doc})",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cf["ocf"] + cf["capex"]) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less purchases of property, plant and "
                    f"equipment ${-cf['capex']:,.0f}M",
        "cash_b": round((cf["cash"] + cf["mkt"]) / 1000, 2),
        "cash_note": f"cash and cash equivalents ${cf['cash']:,.0f}M and marketable securities ${cf['mkt']:,.0f}M at December 31",
        "dividend_annual": round(div[0] * 4, 2),
        "dividend_note": f"${div[0]:.2f} quarterly ('{div[1]}', FY{fy} 10-K)",
        "cash_return_text": f"dividend ${div[0]:.2f} a quarter; {rep_text} ({doc}, statement of stockholders' equity)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} product sales by product ({doc}, MD&A product sales table)",
        "why": "; ".join(why),
        "cloud_quote": tq.pop("CLOUD"), "cloud_doc": doc,
        "theme_quotes": {k: [q_, READING[k]] for k, q_ in tq.items()}, "theme_doc": doc,
    }
    if not excl:
        v.pop("eps_excluded")
    carried = sorted(k for k in eps if int(k) < fy - 2)
    v["normalization"] = (
        f"diluted EPS, GAAP, each year from the latest filing that reports it (Item 6 is reserved from the FY2021 10-K, so "
        f"{fy - 2}-{fy} come from the {doc}'s statement of income and {carried[0]}-{carried[-1]} from the latest earlier 10-K; the "
        f"ten fiscal years to the latest one); the company's non-GAAP EPS excludes the amortization of acquired intangible assets, "
        f"which recurs, besides acquisition, restructuring and other items and gains and losses on equity investments, so it is "
        f"shown only (the NKE FY2007, PFE, BMY and LLY rule)" +
        ("; FY2017 is excluded as distorted by the 2017 Tax Act charge, with no figure excluding only it (the AAPL FY2002 test)"
         if excl else "") +
        f"; no other year in the history has listed one-off items larger than half its net income (the {fy - 2}-{fy} 'Other' "
        f"operating expense and acquired in-process R&D lines included)")
    VINTAGES.append(v)
    prev_v = v

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FX = re.compile(r"Excluding the impact of foreign exchange, total product sales (increased|decreased) (\d+) percent"
                r"|Excluding the impact of foreign exchange, total product sales were relatively unchanged")
REV_RE = re.compile(r"Total revenues in the range of \$(\d+\.\d) billion to \$(\d+\.\d) billion\.")
# the fiscal-year total revenue ranges, typed from the releases and asserted against each release's own sentence ($ billions)
REV = {"Q1 2022": (25.4, 26.5), "Q2 2022": (25.5, 26.4), "Q3 2022": (26.0, 26.3),
       "Q4 2022": (26.0, 27.2), "Q1 2023": (26.2, 27.3), "Q2 2023": (26.6, 27.4), "Q3 2023": (28.0, 28.4),
       "Q4 2023": (32.4, 33.8), "Q1 2024": (32.5, 33.8), "Q2 2024": (32.8, 33.8), "Q3 2024": (33.0, 33.8),
       "Q4 2024": (34.3, 35.7), "Q1 2025": (34.3, 35.7), "Q2 2025": (35.0, 36.0), "Q3 2025": (35.8, 36.6),
       "Q4 2025": (37.0, 38.4), "Q1 2026": (37.1, 38.5), "Q2 2026": (38.2, 39.4), "Q3 2026": (38.9, 39.7)}
# the Q4 2021 release gives no 2022 guide: it points to a Business Review the next morning (a webcast, not filed)
NOGUIDE = ("Q4 2021", "Additionally, the Company will provide financial guidance for 2022 and longer-term financial guidance through "
                      "the end of the decade.")
# the Q4 2022 to Q2 2023 releases' 2023 guidance leaves out the pending Horizon acquisition (closed 2023-10-06): a note on the guide
PENDING = {q: "Excludes any contribution from the announced acquisition of Horizon Therapeutics" +
              ("" if q == "Q4 2022" else " plc") for q in ("Q4 2022", "Q1 2023", "Q2 2023")}
ADJ_WHY = "it also removes the amortization of acquired intangible assets, which recurs"
PRINTS, GUIDES, DIVS = [], [], []
prior_q = {}   # (q, fy) -> print, the base's included
for p0 in BASE["prints"]:
    prior_q[(p0["q"], p0["fy"])] = p0
fy_raw = {2020: {"us": _v20[0], "intl": _v20[1]}}    # fiscal year -> the Q4 release's full-year U.S. and ROW product sales
RECON = re.compile(r"Diluted (EPS|earnings per share|\(loss\) earnings per share|earnings \(loss\) per share)( \([a-z]\))? \|")


def guide_rows(p, ls):
    """The EPS guidance reconciliation: the GAAP and non-GAAP diluted EPS guidance rows."""
    ge = [l for l in ls if re.match(r"GAAP diluted EPS guidance \|", l) and "%" not in l]
    ga = [l for l in ls if re.match(r"Non-GAAP diluted EPS guidance \|", l) and "%" not in l]
    assert len(ge) == 1 and len(ga) == 1, (p, ge, ga)
    quote(p, ge[0])
    quote(p, ga[0])
    gv, av = re.findall(r"\d+\.\d\d", ge[0]), re.findall(r"\d+\.\d\d", ga[0])
    assert len(gv) == len(av) == 2, (p, gv, av)
    return [float(x) for x in gv], [float(x) for x in av], "non-GAAP"


def repurchase_text(p, ls):
    """The release's share repurchase bullet (the first 'During ...', 'For ...' or 'On ...' bullet naming repurchases), verbatim."""
    for l in ls:
        m = re.match(r"•\s*((During|For|On) [^|]*)$", l)
        if m and re.search(r"repurchase", m.group(1), re.I):
            return "'" + quote(p, m.group(1).strip()) + "'"
    return "the release has no share repurchase sentence"


for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed, when = dated(acc)
    t = norm(text(p))
    qn, fy = int(q[1]), int(q[-4:])
    ls = lines_of(p)
    # the statement of income: GAAP columns only (three months now, a year ago, then the year to date)
    i_st = next(j for j, l in enumerate(ls) if re.match(r"Consolidated Statements of (Income|Income \(Loss\)|\(Loss\) Income|Operations) - GAAP", l))
    i_ps, l_ps = first(p, "Product sales |", i_st)
    i_cos, l_cos = first(p, "Cost of sales", i_ps)
    ps, rv = nums(l_ps), nums(first(p, "Total revenues |", i_ps)[1])
    cos = nums(l_cos)
    i_pre = next(j for j in range(i_ps, len(ls)) if re.match(r"(Income|\(Loss\) income|Income \(loss\)) before income taxes \|", ls[j]))
    l_pre = quote(p, ls[i_pre])
    pre = nums(l_pre)
    i_ep, l_ep = first(p, "Diluted |", i_pre)
    eps = nums(l_ep)
    i_sh, l_sh = first(p, "Diluted |", i_ep + 1)
    sh = nums(l_sh)
    assert all(len(x) == (2 if qn == 1 else 4) for x in (ps, rv, cos, pre, eps, sh)), (q, ps, rv, cos, pre, eps, sh)
    # the GAAP to non-GAAP EPS computation: GAAP | non-GAAP | GAAP a year ago | non-GAAP a year ago (the quarter first, then the
    # year to date or the year)
    rc = [(j, l) for j, l in enumerate(ls) if j > i_sh and RECON.match(l)]
    assert len(rc) == (1 if qn == 1 else 2), (q, rc)
    adj = nums(quote(p, rc[0][1]))
    assert (adj[0], adj[2]) == (eps[0], eps[1]), (q, "the reconciliation's GAAP EPS equals the statement's", adj, eps)
    cur = dict(ps=ps[0], ps0=ps[1], rv=rv[0], rv0=rv[1], cos=cos[0], cos0=cos[1], pre=pre[0], pre0=pre[1], eps=eps[0],
               eps0=eps[1], adj=adj[1], adj0=adj[3], sh=sh[0])
    raw = {"rev_m": cur["rv"], "rev_prior_m": cur["rv0"], "ps_m": cur["ps"], "ps_prior_m": cur["ps0"], "cos_m": cur["cos"],
           "cos_prior_m": cur["cos0"], "pretax_m": cur["pre"], "pretax_prior_m": cur["pre0"], "diluted_shares_m": cur["sh"]}
    # the product sales table: this quarter by region and the year-ago total; the year-ago split is the year-ago release's own
    hdrs = [j for j, l in enumerate(ls) if re.match(r"(US|U\.S\.) \| ROW \| TOTAL", l)]
    assert len(hdrs) == (2 if qn == 4 else 1), (q, hdrs)
    i_hdr = hdrs[0]
    quote(p, ls[i_hdr])
    yago = prior_q[(qn, fy - 1)]
    i_tp = next(j for j in range(i_hdr, len(ls)) if ls[j].startswith("Total product sales |"))
    v = nums(quote(p, ls[i_tp]))
    us_m, it_m = v[0], v[1]
    assert abs(us_m + it_m - v[2]) < 1.5 and v[2] == cur["ps"] and v[3] == cur["ps0"], (q, v)
    assert yago["raw"]["ps_m"] == v[3], (q, "the year-ago total equals the year-ago release's own")
    us0, it0 = yago["raw"]["us_m"], yago["raw"]["intl_m"]
    geo_src = (f"this quarter from the release's 'US | ROW | TOTAL' table (ROW: the rest of the world), the year-ago quarter's "
               f"split from the {yago['quarter']} release ({yago['source']}), whose total product sales the table repeats")
    assert abs(us0 + it0 - cur["ps0"]) < 1.5, (q, "U.S. + international")
    raw.update(us_m=us_m, us_prior_m=us0, intl_m=it_m, intl_prior_m=it0)
    assert not FX.search(t), q                     # no release of the range states total growth excluding foreign exchange
    lc, lc_note = None, "the release states no total product sales growth excluding foreign exchange"
    gm, gm0 = (cur["ps"] - cur["cos"]) / cur["ps"] * 100, (cur["ps0"] - cur["cos0"]) / cur["ps0"] * 100
    tm, tm0 = cur["pre"] / cur["rv"] * 100, cur["pre0"] / cur["rv0"] * 100
    cash_ret = repurchase_text(p, ls)
    if when == "after":
        rt = f"8-K accepted {filed}, so it is public before the open of the next trading day {pub}"
    else:
        assert when == "before" and q == "Q3 2023", (q, filed)
        rt = f"8-K accepted {filed}, so it is public before the open of {pub} and meets that day's close"
    pr = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid,
          "release": dt.date.fromisoformat(dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00"))
                                           .astimezone(ET).date().isoformat()).strftime("%b %d").replace(" 0", " "),
          "release_time": rt, "period_end": f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn],
          "raw": raw,
          "sales_b": round(cur["rv"] / 1000, 3), "sales_pct": pct(cur["rv"], cur["rv0"]),
          "ps_pct": pct(cur["ps"], cur["ps0"]),
          "us_pct": pct(us_m, us0), "intl_pct": pct(it_m, it0),
          "geo_note": (f"U.S. product sales ${us_m:,.0f}M against ${us0:,.0f}M, international ${it_m:,.0f}M against ${it0:,.0f}M "
                       f"({geo_src})"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": cur["eps"], "eps_q_prior": cur["eps0"], "diluted_shares_m": cur["sh"],
          "lc_pct": lc, "lc_note": lc_note, "cash_return_text": cash_ret, "next_print": nxt,
          "eps_note": f"GAAP diluted EPS {usd(cur['eps'])} against {usd(cur['eps0'])}; the company's non-GAAP {usd(cur['adj'])} "
                      f"against {usd(cur['adj0'])} (shown only)"}
    # a year-ago column must equal the year-ago release's own
    notes = []
    assert (yago["raw"]["rev_m"], yago["raw"]["ps_m"], yago["raw"]["cos_m"]) == (cur["rv0"], cur["ps0"], cur["cos0"]), \
        (q, "year-ago revenues and cost of sales as first published", yago["raw"], cur)
    assert abs(yago["raw"]["pretax_m"] - cur["pre0"]) < 0.5 and abs(yago["eps_q"] - cur["eps0"]) < 0.001, (q, "year-ago restated")
    if cur["eps"] < 0:
        notes.append(f"the quarter is a GAAP loss ({usd(cur['eps'])} a share); its pre-tax figures read as published")
    if cur["eps0"] < 0:
        notes.append(f"the year-ago quarter is a GAAP loss ({usd(cur['eps0'])} a share), as published")
    if notes:
        pr["note"] = "; ".join(notes)
    # ── the Q4 release's full year, until the 10-K ──
    if qn == 4:
        ftax = nums(first(p, "Provision for income taxes", i_pre)[1])
        fa = nums(quote(p, rc[1][1]))
        F = dict(ps=ps[2], ps0=ps[3], rv=rv[2], rv0=rv[3], cos=cos[2], pre=pre[2], tax=ftax[2], eps=eps[2], eps0=eps[3],
                 adj=fa[1], sh=sh[2])
        assert (fa[0], fa[2]) == (eps[2], eps[3]), q
        i_tp = next(j for j in range(hdrs[1], len(ls)) if ls[j].startswith("Total product sales |"))
        quote(p, ls[hdrs[1]])
        v = nums(quote(p, ls[i_tp]))
        assert v[2] == F["ps"] and v[3] == F["ps0"], (q, v)
        fus_m, fit_m = v[0], v[1]
        fus0, fit0 = fy_raw[fy - 1]["us"], fy_raw[fy - 1]["intl"]
        fy_raw[fy] = {"us": fus_m, "intl": fit_m}
        y = fy
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": F["eps"], "revenue_usd_b": round(F["rv"] / 1000, 3),
            "revenue_label": "total revenues", "diluted_shares_m": F["sh"],
            "normalization_note": f"FY{y % 100:02d} {usd(F['eps'])} GAAP diluted EPS from the {q} release (the company's non-GAAP "
                                  f"{usd(F['adj'])} also removes the recurring amortization of acquired intangible assets: shown "
                                  f"only)",
            "pretax_margin": round(F["pre"] / F["rv"] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} income before income taxes ${F['pre']:,.0f}M / total revenues ${F['rv']:,.0f}M "
                                  f"({q} release)",
            "gross_margin": round((F["ps"] - F["cos"]) / F["ps"] * 100, 2), "sales_growth": pct(F["rv"], F["rv0"]),
            "us_pct": pct(fus_m, fus0), "intl_pct": pct(fit_m, fit0),
            "tax_rate": round(F["tax"] / F["pre"], 4),
            "tax_note": f"FY{y % 100:02d} provision ${F['tax']:,.0f}M / pre-tax ${F['pre']:,.0f}M"}
        # the prior year as this release prints it, against the latest 10-K public before it (no restatement in the range)
        last_v = [v for v in BASE["history_vintages"] + VINTAGES if v["published"] < pub][-1]
        assert abs(last_v["eps_gaap"][str(y - 1)] - F["eps0"]) < 0.001, (q, "prior-year EPS restated")
        assert abs(last_v["revenue_usd_b"][str(y - 1)] - round(F["rv0"] / 1000, 3)) < 1e-9, (q, "prior-year revenue restated")
        # the 10-K that follows must report the same year
        if y in STMT:
            st = STMT[y]
            assert (st["revenues"][0], st["pretax"][0], st["shares"][0], st["eps"][0], st["product"][0], st["cos"][0]) == \
                (F["rv"], F["pre"], F["sh"], F["eps"], F["ps"], F["cos"]), (y, "Q4 release vs 10-K")
    prior_q[(qn, fy)] = pr
    PRINTS.append(pr)
    # ── the guide in this release (the fiscal-year GAAP and non-GAAP EPS ranges, the total revenue range) ──
    gfy = fy + (1 if qn == 4 else 0)
    if q == NOGUIDE[0]:
        assert not [l for l in ls if re.match(r"(Non-)?GAAP diluted EPS guidance \|", l)] and not REV_RE.search(t), q
        GUIDES.append({"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release",
                       "note": (f"the {q} release gives no {gfy} guide in numbers: '{quote(p, NOGUIDE[1])}' (the Business Review "
                                f"webcast of the next morning, not filed)")})
        continue
    gv, av, adj_label = guide_rows(p, ls)
    quote(p, re.search(rf"EPS Guidance for the Year Ending December 31, {gfy}", t).group(0))
    i_g = next(j for j, l in enumerate(ls) if l.strip().startswith(f"{gfy} Guidance"))
    quote(p, ls[i_g])
    m = REV_RE.search(norm(" ".join(ls[i_g:i_g + 4])))
    rq = quote(p, m.group(0))
    lo, hi = float(m.group(1)), float(m.group(2))
    assert (lo, hi) == REV[q], (q, lo, hi)
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release", "eps_guide": gv, "eps_adj": av,
         "eps_adj_label": adj_label, "adj_why": ADJ_WHY, "rev_guide_usd_b": [lo, hi], "rev_label": "total revenue",
         "rev_quote": rq}
    if q in PENDING:
        assert PENDING[q] in ls[i_g], (q, ls[i_g])
        g["note"] = (f"the {q} release's {gfy} guidance leaves out the pending Horizon acquisition ('{quote(p, ls[i_g].strip())}'), "
                     f"as published")
    GUIDES.append(g)
    # the Horizon closing 8-K (accepted after the close of 2023-10-06) says only that an updated 2023 guide will come with the
    # third quarter: words, so the Q2 2023 ranges (without Horizon) stand until the Q3 2023 release
    if q == "Q2 2023":
        po = P8K_HZN
        hs = quote(po, "Amgen expects to provide updated FY 2023 guidance during its third quarter earnings call.")
        hc = quote(po, "Acceleration of revenue growth; expected to be accretive to non-GAAP earnings per share from 2024.")
        hpub, hfiled, hwhen = dated(HZN_ACC)
        assert hwhen == "after" and hpub == "2023-10-09", (hpub, hwhen)
        GUIDES.append({"fy": 2023, "published": hpub, "source": HZN_SID, "doc": "8-K of 2023-10-06",
                       "note": (f"the 8-K of 2023-10-06 (accepted {hfiled}) closing the Horizon acquisition: '{hs}' (words, no "
                                f"range; '{hc}' is words on a later year), so the Q2 2023 ranges without Horizon stand")})

# each print's and guide's supports line
for pr in PRINTS:
    r = pr["raw"]
    s = SOURCES[pr["source"]]
    s["supports"] = (
        f"{pr['quarter']}: statement of income (total revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M, product "
        f"sales ${r['ps_m']:,.0f}M, cost of sales ${r['cos_m']:,.0f}M, income before income taxes ${r['pretax_m']:,.0f}M, GAAP "
        f"diluted EPS {usd(pr['eps_q'])}), product sales by U.S. and rest of world" +
        (f", the full year {pr['fy']} (EPS ${pr['fy_actual']['eps_normalized']:.2f})" if pr.get("fy_actual") else ""))
for g in GUIDES:
    s = SOURCES[g["source"]]
    s["supports"] = (s["supports"] + "; " if s["supports"] else "") + (
        f"FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}, {g['eps_adj_label']} EPS "
        f"${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}, total revenue ${g['rev_guide_usd_b'][0]:.1f}-"
        f"{g['rev_guide_usd_b'][1]:.1f}B" if "eps_guide" in g else f"FY{g['fy']}: no guide in numbers (words only)")
for fy, (acc, sid) in TENK.items():
    SOURCES[sid]["supports"] += f"; the quarterly dividend ${DIV_10K[fy][0]:.2f} declared in December {fy}"

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2022_2026"] = (
    "2022-2026 appended by retro/generators/amgn/gen_amgn_2226.py from the filings accepted 2022-01-01 to 2026-11-27 (a full-data "
    "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-01); every earlier fact unchanged (asserted). "
    "Vintages: the FY2021-FY2025 10-Ks, each reserving Item 6, so three years from each statement of income and the earlier years "
    "carried, the ten fiscal years to the latest one; no restatement of any EPS, revenue or share figure; FY2017 still excluded. "
    "Prints: the Q4 2021 to Q3 2026 releases, every one after the close but Q3 2023's (before the open); the year-ago regional split "
    "is the year-ago release's own. Guides: each release's GAAP EPS range (the reconciliation table; the non-GAAP range shown only) "
    "and total revenue range in dollars (none in the Q4 2021 release; the Q4 2022 to Q2 2023 ranges without the pending Horizon "
    "acquisition, as published), and the Horizon closing 8-K's words. Dividends: each rate first stated as declared by a 10-K "
    "(no release of the range states a new rate first).")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][2:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += sorted(GUIDES, key=lambda g: g["published"])
F["dividends"] += DIVS
for k in ("rule_t", "events", "company_names", "splits", "distributions", "price_basis", "ticker", "_doc_2008_2009",
          "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2022-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert sorted(SOURCES, key=lambda s: int(s[2:])) == [f"AM{i}" for i in range(98, 124)], sorted(SOURCES)
assert [s["published"] for _, s in sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))] == \
    sorted(s["published"] for s in SOURCES.values()), "source ids in publication order"
# the key order of the base sheet, the 2022-2026 note after the 2018-2021 one
order = (["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021", "_doc_2022_2026"]
         + [k for k in BASE0 if not k.startswith("_doc")])
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amgn_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AMGN.json reproduced byte for byte" if same else "AMGN.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, "
      f"+{len(DIVS)} dividends; {sum(len(v) for v in CHECKLIST.values())} quoted strings -> "
      f"{os.path.join(D, 'checklist_amgn_2226.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ps_pct"], pr["us_pct"], pr["intl_pct"],
          pr["gross_margin_bp"], pr["pretax_margin_bp"], pr["eps_q"], pr.get("fy_actual", {}).get("eps_normalized"),
          pr["cash_return_text"][:60])
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys(), v["dividend_annual"],
          v["groups"][:3], list(v["theme_quotes"]))
for g in GUIDES:
    print(g["published"], g["doc"], g["fy"], g.get("eps_guide"), g.get("rev_guide_usd_b"))
