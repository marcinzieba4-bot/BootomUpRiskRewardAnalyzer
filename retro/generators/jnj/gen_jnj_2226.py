#!/usr/bin/env python3
"""
Extend retro/facts/JNJ.json (Johnson & Johnson, NYSE: JNJ, CIK 200406) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from Johnson & Johnson's own filings.

    python3 -I retro/generators/jnj/gen_jnj_2226.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_jnj_2226.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 200406 DIR
    python3 retro/tools/edgar.py fetch 200406 DIR --from 2022-01-01 --to 2026-12-21 --forms 8-K 10-Q 10-K 10-K/A 8-K/A
The base is the committed retro/facts/JNJ.json as gen_jnj.py, gen_jnj_1013.py, gen_jnj_1417.py and gen_jnj_1821.py wrote it (the
2008-2021 sheet): every earlier source, vintage, print, guide, dividend, fiscal year end and the rule-T block are asserted unchanged,
and this script only appends (JJ101-JJ131, numbered in order of publication), apart from one new top-level list:
'history_restatements' (the 8-K of 2023-08-30 recasting FY2022 for continuing operations, read from its date). As in the earlier
generators every raw figure is read from its own labelled row (a release's condensed consolidated statement of earnings,
reconciliation of net earnings to adjusted net earnings and supplementary sales data; a 10-K's statement of earnings, statement of
cash flows, balance sheet and segment note: the FY2021-FY2025 10-Ks reserve Item 6, so three statement years each), every rate is
computed, every quoted sentence is asserted word for word in its own filing, and DIR/checklist_jnj_2226.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET,
the next trading day; before 09:30 ET, that day, before the open; during the session, that day. Only filings accepted on or before
2026-12-18 are read. --check compares the output with the committed fact sheet.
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
OUT = os.path.join(ROOT, "retro", "facts", "JNJ.json")
ET = ZoneInfo("America/New_York")
CIK = "200406"
CUT = "2026-12-18"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("JNJ")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
CLOSE = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): c
         for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None}
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2022-2026 facts: cut it back to the 2008-2021 base (everything published before 2022)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 100},
            **{k: [x for x in BASE[k] if x["published"] < "2022-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2022_2026", None)
    BASE.pop("history_restatements", None)
    cal = BASE["fiscal_calendar"]
    keep = [y for y in cal["fy_ends"] if int(cal["fy_end_sources"][y][2:]) <= 100]
    BASE["fiscal_calendar"] = {**cal, "fy_ends": {y: cal["fy_ends"][y] for y in keep},
                               "fy_end_sources": {y: cal["fy_end_sources"][y] for y in keep}}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2022-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert list(BASE["sources"]) == [f"JJ{i}" for i in range(1, 101)], "the 2008-2021 base holds JJ1-JJ100"
assert max(BASE["fiscal_calendar"]["fy_ends"]) == "2020"
assert "_doc_2018_2021" in BASE and "history_restatements" not in BASE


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


def tok(c):
    """One cell as a number (None for a dash); '$', '%' and thousands commas dropped, parentheses negative."""
    c = c.strip().replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("-", "—", "–", ""):
        return None
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


FOOT = re.compile(r"^\(\d\)$")          # a footnote marker such as (1): not a figure


def cells(line):
    """A converted row's cells after the label, as numbers in place (None for a dash), footnote markers and text dropped."""
    line = re.sub(r"\(([\d.,]+) \| \) ?%", r"(\1)%", line)
    out = []
    for c in line.split("|")[1:]:
        c = c.strip()
        if FOOT.match(c.replace(" ", "")):
            continue
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?\s*%?", c) or c in ("-", "—", "–"):
            out.append(tok(c))
    return out


def rows(p, label):
    return [(l, cells(l)) for l in text(p).split("\n") if "|" in l and l.split("|")[0].strip() == label]


def row(p, label, nth=0):
    rs = rows(p, label)
    assert len(rs) > nth, (p, label, nth)
    quote(p, rs[nth][0])
    return rs[nth][1]


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports=""):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
MONTH = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september",
                                           "october", "november", "december"])}


# ════════════════════════════════════════════════════════════════════════
# 0. The sources of 2022-2026, numbered in order of publication (JJ101-JJ131)
# ════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (source id, accession, main document); each reserves Item 6: the statements' three years
    2021: ("JJ102", "0000200406-22-000022", "10-K__jnj-20220102.rows.txt"),
    2022: ("JJ108", "0000200406-23-000016", "10-K__jnj-20230101.rows.txt"),
    2023: ("JJ115", "0000200406-24-000013", "10-K__jnj-20231231.rows.txt"),
    2024: ("JJ121", "0000200406-25-000038", "10-K__jnj-20241229.rows.txt"),
    2025: ("JJ126", "0000200406-26-000016", "10-K__jnj-20251228.rows.txt")}
CONT_10K = (2023, 2024, 2025)          # the 10-Ks that present Consumer Health (Kenvue) as discontinued operations
NXT = {1: "Q2 {y} print (mid-July)", 2: "Q3 {y} print (mid-October)", 3: "Q4 {y} print (late January)",
       4: "Q1 {y} print (mid-April)"}
REL = [  # quarter, accession, source id
    ("Q4 2021", "0000200406-22-000012", "JJ101"), ("Q1 2022", "0000200406-22-000038", "JJ103"),
    ("Q2 2022", "0000200406-22-000063", "JJ105"), ("Q3 2022", "0000200406-22-000081", "JJ106"),
    ("Q4 2022", "0000200406-23-000005", "JJ107"), ("Q1 2023", "0000200406-23-000043", "JJ109"),
    ("Q2 2023", "0000200406-23-000073", "JJ110"), ("Q3 2023", "0000200406-23-000094", "JJ112"),
    ("Q4 2023", "0000200406-24-000004", "JJ114"), ("Q1 2024", "0000200406-24-000031", "JJ116"),
    ("Q2 2024", "0000200406-24-000071", "JJ118"), ("Q3 2024", "0000200406-24-000088", "JJ119"),
    ("Q4 2024", "0000200406-25-000003", "JJ120"), ("Q1 2025", "0000200406-25-000110", "JJ122"),
    ("Q2 2025", "0000200406-25-000170", "JJ123"), ("Q3 2025", "0000200406-25-000201", "JJ124"),
    ("Q4 2025", "0000200406-26-000002", "JJ125"), ("Q1 2026", "0000200406-26-000076", "JJ127"),
    ("Q2 2026", "0000200406-26-000146", "JJ128"), ("Q3 2026", "0000200406-26-000189", "JJ130")]
DIV_10Q = ("JJ104", "0000200406-22-000048", 1.13)   # the April 2022 rate: first stated in the Q1 2022 10-Q (the release states none)
DIV_REL = {"Q1 2023": (1.13, 1.19), "Q1 2024": (1.19, 1.24), "Q1 2025": (1.24, 1.30), "Q1 2026": (1.30, 1.34)}
RECAST = ("JJ111", "0000200406-23-000091")          # the 8-K of 2023-08-30: updated financials after the Kenvue separation
REVISION = ("JJ117", "0000200406-24-000048", "Q1 2024")   # the 8-K of 2024-05-01: the Q1 2024 schedules amended (talc plan)
GUIDE_8K = [  # the guidance 8-Ks besides the releases: (source id, accession, title)
    ("JJ113", "0000200406-23-000112", "Johnson & Johnson 8-K (Item 8.01: the Enterprise Business Review of 2023-12-05, Exhibit 99.1)"),
    ("JJ129", "0000200406-26-000163", "Johnson & Johnson 8-K (Item 7.01: the Firefly Bio acquisition and the Sail Biomedicines "
                                      "agreements; full-year 2026 guidance updated)"),
    ("JJ131", "0000200406-26-000201", "Johnson & Johnson 8-K (Item 7.01: the pending Ollin Biosciences acquisition; full-year 2026 "
                                      "guidance updated)")]

# ════════════════════════════════════════════════════════════════════════
# 1. The fiscal calendar: each 10-K's cover states its own year's end
# ════════════════════════════════════════════════════════════════════════
P10K, FY_ENDS, FY_END_SRC = {}, {}, {}
for fy, (sid, acc, main) in TENK.items():
    P10K[fy] = source(sid, acc, "tenk", main, f"Johnson & Johnson FY{fy} 10-K (Item 6 reserved; Item 8, the financial statements)",
                      "cover (fiscal year end), Item 1 (General, segments, largest products); statements of earnings and cash "
                      "flows, balance sheet, segment note, dividend declaration")
    t = norm(text(P10K[fy]))
    m = re.search(r"(?i)for the fiscal year ended ([A-Za-z]+) (\d{1,2}), ?(\d{4})", t)
    assert m, (fy, "cover")
    quote(P10K[fy], m.group(0))
    end = dt.date(int(m.group(3)), MONTH[m.group(1).lower()], int(m.group(2)))
    assert abs((end - dt.date(fy, 12, 31)).days) <= 6 and end.weekday() == 6, (fy, end, "the Sunday nearest December 31")
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = end.isoformat(), sid
    assert re.search(r"Item 6\. ?\[?Reserved\]?", t), (fy, "Item 6 reserved")

# ════════════════════════════════════════════════════════════════════════
# 2. Each 10-K's three statement years (the statement of earnings and the segment note's WORLDWIDE rows)
# ════════════════════════════════════════════════════════════════════════


def statements(fy):
    p = P10K[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Sales to customers" and len(cells(l)) == 3)
    blk = lines[i:i + 30]
    get = lambda lab: cells(quote(p, next(l for l in blk if l.split("|")[0].strip().startswith(lab))))
    cont = fy in CONT_10K
    out = {"total": get("Sales to customers"), "cos": get("Cost of products sold"),
           "iprd": get("In-process research and development"), "restr": get("Restructuring"),
           "pretax": get("Earnings before provision for taxes on income"), "tax": get("Provision for taxes on income"),
           "net": get("Net earnings from continuing operations" if cont else "Net earnings")}
    if cont:
        out["eps"] = get("Continuing operations - diluted")
    else:
        e = next(j for j, l in enumerate(blk) if l.startswith("Net earnings per share (Notes"))
        out["eps"] = cells(quote(p, next(l for l in blk[e:e + 3] if l.startswith("Diluted |"))))
    s = next(j for j, l in enumerate(blk) if l.startswith("Average shares outstanding (Notes"))
    out["diluted"] = cells(quote(p, next(l for l in blk[s:s + 3] if l.startswith("Diluted |"))))
    w = next(j for j, l in enumerate(lines) if l.strip() == "WORLDWIDE")
    assert lines[w + 1].startswith("U.S. |") and lines[w + 2].startswith("International |") and lines[w + 3].startswith("Worldwide |")
    out["us"] = cells(quote(p, lines[w + 1]))[:3]
    out["intl"] = cells(quote(p, lines[w + 2]))[:3]
    assert cells(quote(p, lines[w + 3]))[:3] == out["total"]
    for k, v in out.items():
        assert len(v) == 3 and None not in v, (fy, k, v)
    for j in range(3):
        assert abs(out["us"][j] + out["intl"][j] - out["total"][j]) < 1.5, (fy, j)
        assert abs(out["pretax"][j] - out["tax"][j] - out["net"][j]) < 1.5, (fy, j)
    return [fy, fy - 1, fy - 2], out


ST = {fy: statements(fy) for fy in TENK}
for a in TENK:              # the years two 10-Ks on the same basis share agree
    for b in TENK:
        if a < b and (a in CONT_10K) == (b in CONT_10K):
            ha, va = ST[a]
            hb, vb = ST[b]
            for y in set(ha) & set(hb):
                for key in ("total", "pretax", "eps", "diluted", "net"):
                    assert va[key][ha.index(y)] == vb[key][hb.index(y)], (key, y, a, b)
B20 = BASE["history_vintages"][-1]          # the FY2020 vintage: the FY2021 10-K's 2019 and 2020 equal it
for j, y in enumerate(ST[2021][0]):
    if str(y) in B20["eps_normalized"]:
        v = ST[2021][1]
        assert (v["eps"][j], round(v["total"][j] / 1000, 3), v["diluted"][j]) == \
               (B20["eps_normalized"][str(y)], B20["revenue_usd_b"][str(y)], B20["diluted_shares_m"][str(y)]), y
for fy in TENK:             # Yahoo's close is the price as traded (no split after 2001; the 2023 Kenvue exchange offer books none)
    last = max(d for d in CLOSE if d <= FY_ENDS[str(fy)])
    assert last <= FY_ENDS[str(fy)]

# ════════════════════════════════════════════════════════════════════════
# 3. History vintages: the FY2021-FY2025 10-Ks (the ten fiscal years to the latest one, each from the latest filing)
# ════════════════════════════════════════════════════════════════════════


def cf3(fy, lab):
    lines = text(P10K[fy]).split("\n")
    i0 = next(j for j, l in enumerate(lines) if l.split("|")[0].strip().startswith("Net cash flows from operating activities")
              and len(cells(l)) >= 3)
    r = next(l for l in lines[i0:] if l.split("|")[0].strip().startswith(lab) and len(cells(l)) >= 3)
    quote(P10K[fy], r)
    return cells(r)[:3]


SEG_HEADS = {2021: [("TOTAL CONSUMER HEALTH", "Consumer Health"), ("TOTAL PHARMACEUTICAL", "Pharmaceutical"),
                    ("TOTAL MEDICAL DEVICES", "Medical Devices")],
             2022: [("TOTAL CONSUMER HEALTH", "Consumer Health"), ("TOTAL PHARMACEUTICAL", "Pharmaceutical"),
                    ("TOTAL MEDTECH", "MedTech")]}
for _fy in CONT_10K:
    SEG_HEADS[_fy] = [("TOTAL INNOVATIVE MEDICINE", "Innovative Medicine"), ("TOTAL MEDTECH", "MedTech")]


def segments(fy):
    p = P10K[fy]
    lines = text(p).split("\n")
    out = []
    for head, name in SEG_HEADS[fy]:
        k = next(j for j, l in enumerate(lines) if l.strip() == head)
        assert lines[k + 3].startswith("Worldwide |"), (fy, head)
        out.append((name, cells(quote(p, lines[k + 3]))[:3]))
    w = next(j for j, l in enumerate(lines) if l.strip() == "WORLDWIDE")
    wt = cells(quote(p, lines[w + 3]))[:3]
    for j in range(2):
        assert abs(sum(v[j] for _, v in out) - wt[j]) < 1.5, (fy, "segments add to the worldwide total")
    return out, wt


EMP = r"Johnson & Johnson and its subsidiaries \(the Company\) have approximately [\d,]+ employees worldwide engaged in the " \
      r"research and development, manufacture and sale of a broad range of products in the healthcare field\."
WHY = {
    2021: [EMP, r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer Health, "
                r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, STELARA® \(ustekinumab\), accounted for approximately 9\.7% of the Company's "
           r"total revenues for fiscal 2021\.",
           r"Sales of the Company’s second largest product, collectively DARZALEX® \(daratumumab\) and DARZALEX FASPRO® "
           r"\(daratumumab and hyaluronidase-fihj\), accounted for approximately 6\.4% of the Company's total revenues for fiscal "
           r"2021\."],
    2022: [EMP, r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer Health, "
                r"Pharmaceutical and MedTech \(previously referred to as Medical Devices\)\.",
           r"Sales of the Company’s largest product, STELARA \(ustekinumab\), accounted for approximately 10\.2% of the Company's "
           r"total revenues for fiscal 2022\.",
           r"Sales of the Company’s second largest product, collectively DARZALEX \(daratumumab\) and DARZALEX FASPRO "
           r"\(daratumumab and hyaluronidase-fihj\), accounted for approximately 8\.4% of the Company's total revenues for fiscal "
           r"2022\."],
    2023: [EMP, r"This Committee oversees and coordinates the activities of the Company's two business segments: Innovative "
                r"Medicine \(previously referred to as Pharmaceutical\) and MedTech\.",
           r"Sales of the Company’s largest product, STELARA \(ustekinumab\) accounted for approximately 12\.8% of the Company's "
           r"total revenues for fiscal 2023\.",
           r"Sales of the Company’s second largest product, collectively DARZALEX \(daratumumab\) and DARZALEX FASPRO "
           r"\(daratumumab and hyaluronidase-fihj\), accounted for approximately 11\.4% of the Company's total revenues for fiscal "
           r"2023\."],
    2024: [EMP, r"The Company is organized into two business segments: Innovative Medicine and MedTech\.",
           r"Sales of the Company’s largest product, collectively DARZALEX \(daratumumab\) and DARZALEX FASPRO \(daratumumab and "
           r"hyaluronidase-fihj\), accounted for approximately 13\.1% of the Company's total revenues for fiscal 2024\.",
           r"Sales of the Company’s second largest product, STELARA \(ustekinumab\) accounted for approximately 11\.7% of the "
           r"Company's total revenues for fiscal 2024\."],
    2025: [EMP, r"The Company is organized into two business segments: Innovative Medicine and MedTech\.",
           r"Sales of the Company’s largest product, collectively DARZALEX \(daratumumab\) and DARZALEX FASPRO \(daratumumab and "
           r"hyaluronidase-fihj\), accounted for approximately 15\.0% of the Company's total revenues for fiscal 2025\.",
           r"Sales of the Company’s second largest product, STELARA \(ustekinumab\) accounted for approximately 6\.5% of the "
           r"Company's total revenues for fiscal 2025\."]}
DIV_10K = {fy: rf"On January \d, {fy + 1}, the Board of Directors declared a regular cash dividend of \$(\d\.\d\d) per share"
           for fy in TENK}
NORM_ITEMS = ("the after-tax intangible amortization expense (every year), in-process research and development charges and "
              "impairments and the litigation items (in every year from 2008), besides restructuring and other items")
KENVUE = ("the Consumer Health business (Kenvue Inc.) is a discontinued operation from the Q3 2023 release, after the exchange "
          "offer completed on 2023-08-23; from the FY2023 10-K, 2021-2023 are from continuing operations and 2020 and earlier keep "
          "Consumer Health as first reported (a seam, as published: the IBM Kyndryl and DTE DT Midstream reading)")
THEME_WORDS = ("cloud", "e-commerce", "ecommerce", "online", "streaming", "greenhouse", "climate change", "fossil", "oil and gas",
               "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc", "artificial intelligence", "generative",
               "glp-1", "obesity", "weight loss", "bariatric")
THEME_SEEN = {2021: ("ecommerce", "online", "greenhouse", "climate change", "generative"),
              2022: ("ecommerce", "online", "greenhouse", "climate change", "generative"),
              2023: ("greenhouse", "climate change", "artificial intelligence", "generative"),
              2024: ("greenhouse", "climate change", "artificial intelligence", "generative"),
              2025: ("greenhouse", "climate change", "artificial intelligence", "generative")}


def theme_reads(fy):
    """Each live theme read on the vintage 10-K's own words (the words present and absent asserted): CLOUD, ECOMMERCE, STREAMING,
    ENERGY_TRANSITION, EV and CRYPTO as in 2010-2021, GENAI (live 2022-11-30) and GLP1 (live 2023-08-08)."""
    p = P10K[fy]
    low = norm(text(p)).lower()
    what = f"the FY{fy} 10-K"
    for w in THEME_WORDS:
        assert (w in low) == (w in THEME_SEEN[fy]), (fy, w)
    if fy in (2021, 2022):
        eq = quote(p, "These products are marketed to the general public and sold online (eCommerce) and to retail outlets and "
                      "distributors throughout the world.")
        ec = f"; its 'eCommerce' is Johnson & Johnson's own channel: '{eq}' (Item 1, the Consumer Health segment)"
    else:
        ec = (f"; {what}, the Consumer Health business separated, does not contain the words 'e-commerce', 'eCommerce' or "
              "'online'")
    gq = quote(p, "Climate change resulting from increased concentrations of carbon dioxide and other greenhouse gases in the "
                  "atmosphere could present risks to our operations")
    if fy >= 2023:
        aitxt = quote(p, "as a result of the broad scale release and availability of Artificial Intelligence (AI) technologies such "
                         "as generative AI, a global trend towards more comprehensive and nuanced regulation")
        genai = (f"out of scope: its scope (software seats, IT services and BPO hours, professional information, search, education "
                 f"content) names no health care products business; {what}'s AI words are a regulatory and technology risk the "
                 f"company bears, not a substitute for its products: '{aitxt}' (Item 1A)")
    else:
        assert "generative ai" not in low and "neurodegenerative" in low
        genai = (f"out of scope: its scope (software seats, IT services and BPO hours, professional information, search, education "
                 f"content) names no health care products business, and {what} does not contain 'artificial intelligence' or "
                 "'generative AI' (its one 'generative' is in 'neurodegenerative')")
    return {
        "CLOUD": {"in_scope": False, "acknowledged": False,
                  "reading": ("out of scope: its scope (on-premise hardware, storage, legacy databases and data-center "
                              f"outsourcing) names no health care products business, and {what} does not contain the word "
                              "'cloud'")},
        "ECOMMERCE": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (physical retail, malls, grocery, distribution) names the retailers "
                                  "and distributors a maker of health care products sells through, not the maker (the PG "
                                  f"channel reading){ec}")},
        "STREAMING": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (linear TV networks and pay-TV bundles) names no health care "
                                  f"products business, and {what} does not contain the word 'streaming'")},
        "ENERGY_TRANSITION": {"in_scope": False, "acknowledged": False,
                              "reading": ("out of scope: its scope (oil, gas and coal reserves and refining) names no health "
                                          "care products business, which holds no reserves or refinery; its climate words are "
                                          f"a risk to the business itself: '{gq}' (Item 1A)")},
        "EV": {"in_scope": False, "acknowledged": False,
               "reading": ("out of scope: its scope (ICE powertrains, auto parts suppliers and fuel retail) names no health care "
                           f"products business, and {what} does not contain the words 'electric vehicle'")},
        "CRYPTO": {"in_scope": False, "acknowledged": False,
                   "reading": ("out of scope: its scope (payments networks, banks, exchanges, remittance) names no health care "
                               f"products business, and {what} does not contain 'crypto', 'blockchain', 'bitcoin' or 'digital "
                               "currency'")},
        "GENAI": {"in_scope": False, "acknowledged": False, "reading": genai},
        "GLP1": {"in_scope": True, "acknowledged": False,
                 "reading": ("in scope (its scope names cardio devices, and the MedTech segment sells cardiovascular devices), "
                             f"but off the watch list: {what} does not contain 'GLP-1', 'obesity', 'weight loss' or 'bariatric', "
                             "so no company filing acknowledges it (the PEP, MNST, ABT and BSX GLP1 rule)")}}


VINTAGES = []


def vintage(fy, divs_before):
    p = P10K[fy]
    sid = TENK[fy][0]
    prev = VINTAGES[-1] if VINTAGES else BASE["history_vintages"][-1]
    h, v = ST[fy]
    eps, rev, shares, src = {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):          # each year from the latest filing public by then (ten years to the latest)
        if y in h:
            j = h.index(y)
            e, r, s, sr = v["eps"][j], round(v["total"][j] / 1000, 3), v["diluted"][j], sid
        else:                                  # carried from the latest earlier vintage that reports it
            e = prev["eps_normalized"].get(str(y), prev["eps_gaap"].get(str(y)))
            r, s, sr = prev["revenue_usd_b"][str(y)], prev["diluted_shares_m"][str(y)], prev["eps_sources"][str(y)]
        eps[str(y)], rev[str(y)], shares[str(y)], src[str(y)] = e, r, s, sr
    excl = {k: x for k, x in prev.get("eps_excluded", {}).items() if k in eps}
    for k in excl:
        eps.pop(k)
    eps_gaap = {**eps, **{k: prev["eps_gaap"][k] for k in excl}}
    eps_gaap = {k: eps_gaap[k] for k in sorted(eps_gaap)}
    for j, y in enumerate(h):          # no year meets the test on the items its statement lists
        assert v["iprd"][j] + v["restr"][j] < 0.5 * v["net"][j], (fy, y)
    sales, cos = v["total"][0], v["cos"][0]
    pre, tax = v["pretax"][0], v["tax"][0]
    us, intl = v["us"], v["intl"]
    ocf = cf3(fy, "Net cash flows from operating activities")[0]
    capex = cf3(fy, "Additions to property, plant and equipment")[0]
    rep = cf3(fy, "Repurchase of common stock")[0]
    lines = text(p).split("\n")
    cash = cells(quote(p, next(l for l in lines if re.match(r"Cash and cash equivalents \(Notes? 1", l))))[0]
    mkt = cells(quote(p, next(l for l in lines if re.match(r"Marketable securities \(Notes? 1", l))))[0]
    segs, wt = segments(fy)
    assert wt[0] == sales, (fy, "segment total equals total sales")
    t = norm(text(p))
    why = []
    for pat in WHY[fy]:
        m = re.search(pat, t)
        assert m, (fy, pat[:60])
        why.append(f"'{quote(p, m.group(0))}' (FY{fy} 10-K)")
    dm = re.search(DIV_10K[fy], t)
    assert dm, fy
    quote(p, dm.group(0))
    qdiv = float(dm.group(1))
    dnote = f"${qdiv:.3f} a quarter: '{dm.group(0)}' (FY{fy} 10-K)"
    groups = sorted(([n, round(s[0] / 1000, 3), pct(s[0], s[1])] for n, s in segs), key=lambda g: -g[1])
    ends = {**BASE["fiscal_calendar"]["fy_ends"], **FY_ENDS}
    cont = fy in CONT_10K
    basis = (f"the statements of earnings of the FY{fy} 10-K, which reserves Item 6 ({fy - 2}-{fy}" +
             (", from continuing operations" if cont else "") + "), the earlier years carried from the latest earlier vintage")
    out = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(src.values()) | {sid}, key=lambda s: int(s[2:])),
        "company": "Johnson & Johnson", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": ("health care products: consumer health, pharmaceutical, and medical devices and diagnostics (three "
                          "business segments)" if not cont else
                          "health care products: innovative medicine (pharmaceuticals) and MedTech (medical devices) (two business "
                          "segments)"),
        "fiscal_year_ends": {y: ends[y] for y in rev if y in ends},
        "eps_gaap": eps_gaap, "eps_normalized": dict(eps), "eps_sources": dict(src),
        "revenue_usd_b": rev, "revenue_sources": dict(src), "revenue_label": "sales to customers",
        "diluted_shares_m": shares, "shares_sources": dict(src),
        "shares_note": "average shares outstanding, diluted, millions (each statement of earnings; the earlier years carried)",
        "pe_window_start": None,
        "normalization": (f"diluted net earnings per share, GAAP" + (" from continuing operations" if cont else "") +
                          f", each year from the latest filing that reports it ({basis}); the company's EPS 'excluding "
                          f"special items' (adjusted) removes {NORM_ITEMS}, so it is not a figure excluding only one-offs and is "
                          "shown only (the 2008 reading: the NKE FY2007, PFE, BMY, LLY and AMGN rule)" +
                          (f"; {KENVUE}" if cont else "") +
                          "; no year's listed items in the history reach its net earnings (the AAPL FY2002 test)"),
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / sales * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings before provision for taxes on income ${pre:,.0f}M / sales "
                                      f"${sales:,.0f}M (FY{fy} 10-K)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2),
        "prev_fy_sales_growth": pct(sales, v["total"][1]),
        "prev_fy_us_pct": pct(us[0], us[1]), "prev_fy_intl_pct": pct(intl[0], intl[1]),
        "tax_rate": round(tax / pre, 4),
        "tax_note": f"FY{fy % 100:02d} provision for taxes on income ${tax:,.0f}M / pre-tax ${pre:,.0f}M (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"net cash flows from operating activities ${ocf:,.0f}M less additions to property, plant and equipment "
                    f"${-capex:,.0f}M",
        "cash_b": round((cash + mkt) / 1000, 2),
        "cash_note": f"cash and cash equivalents ${cash:,.0f}M and current marketable securities ${mkt:,.0f}M at fiscal year end",
        "dividend_annual": round(qdiv * 4, 3),
        "dividend_note": dnote,
        "cash_return_text": f"repurchase of common stock ${-rep:,.0f}M in FY{fy % 100:02d} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} sales to customers by segment (FY{fy} 10-K, segment note)",
        "why": "; ".join(why),
    }
    if excl:
        out["eps_excluded"] = excl
    out["theme_reads"] = theme_reads(fy)
    return out

# ════════════════════════════════════════════════════════════════════════
# 4. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════
PTXT, PTAB = {}, {}
for q, acc, sid in REL:
    PTXT[q] = source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Johnson & Johnson {q} earnings release (8-K, Exhibits 99.1 and "
                     "99.2)")
    PTAB[q] = path("eightk", acc, "EX-99.2__*.rows.txt")

EPS_LABELS = ("Net earnings per share (Diluted)", "Net earnings/(Loss) per share (Basic/Diluted)*",
              "Net earnings per share (Diluted) from Continuing Operations",
              "Net earnings (loss) per share (Diluted/Basic) from Continuing Operations",
              "Net Earnings (loss) per Share (Diluted) from Continuing Operations",
              "Net Earnings per Share (Diluted) from Continuing Operations")
SH_LABELS = ("Average shares outstanding (Diluted)", "Average shares outstanding (Basic/Diluted)*",
             "Average shares outstanding (Diluted/Basic)")
PRE_LABELS = ("Earnings before provision for taxes on income", "Earnings/(Loss) before provision for taxes on income",
              "Earnings/(loss) before provision for taxes on income")


def block(p, b):
    lines = text(p).split("\n")
    starts = [j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Sales to customers"] + [len(lines)]
    return lines[starts[b]:starts[b + 1]]


def brow(p, b, labels, nth=0, need=True):
    labels = (labels,) if isinstance(labels, str) else labels
    rs = [l for l in block(p, b) if "|" in l and l.split("|")[0].strip() in labels]
    if len(rs) <= nth:
        assert not need, (p, labels, b, nth)
        return None
    return cells(quote(p, rs[nth]))


OPS = re.compile(r"[Oo]perational (growth|decline|increase) of ([\d.]+)%")
NOGAAP = re.compile(r"Johnson & Johnson does not provide GAAP financial measures on a forward-looking basis because the [Cc]ompany "
                    r"is unable to predict with reasonable certainty the ultimate outcome of legal proceedings")
USD = re.compile(r"\$(\d+\.\d)B\s*(?:to|-|–)\s*\$?(\d+\.\d)B.*?(\(?\d+\.\d%\)?)\s*[-–]\s*(\(?\d+\.\d%\)?)")
EPSR = re.compile(r"\$(\d+\.\d\d)\s*(?:to|-|–)\s*\$(\d+\.\d\d)")
signed = lambda s: -float(s.strip("()%")) if s.startswith("(") else float(s.strip("%"))
VX = "the table excludes COVID-19 Vaccine sales ('5 Excludes COVID-19 Vaccine', the table's footnote)"


def table_guide(pt, col=0, eps_col=0, label=None):
    """The fiscal-year guidance table: the operational sales row's operational growth ('rev_lc_pct', method r2's local-currency
    guide), the estimated reported sales row's dollar range ('rev_guide_usd_b', the bridge) and adjusted EPS (shown only), read in
    the column of the filing's own month (the first)."""
    lines = text(pt).split("\n")
    g = next(j for j, l in enumerate(lines) if re.match(r"(?i)(updated )?full[- ]year (20\d\d) guidance:?$", l.strip()))
    gfy = int(re.search(r"(20\d\d)", lines[g]).group(1))
    hdr_i = next(j for j in range(g, g + 24) if lines[j].startswith("($ in Billions"))
    hdr = [c.strip() for c in lines[hdr_i].split("|")[1:] if c.strip()]
    rowof = lambda *labs: next(l for l in lines[hdr_i:hdr_i + 14] if any(l.startswith(x) for x in labs))
    ops = [c.strip() for c in quote(pt, rowof("Operational Sales")).split("|")[1:]]
    rep = [c.strip() for c in quote(pt, rowof("Estimated Reported Sales", "Reported Sales")).split("|")[1:]]
    eps = [c.strip() for c in quote(pt, rowof("Adjusted EPS (Diluted)")).split("|")[1:]]
    mo, mr, me = USD.search(ops[col]), USD.search(rep[col]), EPSR.search(eps[eps_col])
    assert mo and mr and me, (pt, ops[col], rep[col], eps[eps_col])
    if label:
        assert hdr[col] == label, (pt, hdr, label)
    ng = NOGAAP.search(norm(text(pt)))
    assert ng, pt
    vx = "5 Excludes COVID-19 Vaccine" in norm(text(pt)).replace("5Excludes", "5 Excludes")
    return {"fy": gfy, "eps_adj": [float(me.group(1)), float(me.group(2))],
            "adj_quote": (f"Adjusted EPS (Diluted) {eps[eps_col]} ({hdr[eps_col]}; the guidance table, which excludes "
                          f"intangible amortization expense and special items); '{quote(pt, ng.group(0))}'"),
            "rev_guide_usd_b": [float(mr.group(1)), float(mr.group(2))], "rev_label": "estimated reported sales",
            "rev_lc_pct": [signed(mo.group(3)), signed(mo.group(4))],
            "rev_quote": f"Operational Sales {ops[col]}; Estimated Reported Sales {rep[col]} ({hdr[col]}, the guidance table)",
            "_vx": vx, "_hdr": hdr}


def release_print(q, pt, pb, b=0, ci=(0, 1), sales_ci=(0, 2), wsel=None):
    """One quarter's figures from a release-style table exhibit: the statement of earnings (block b) and the supplementary sales
    data's U.S., international and worldwide rows."""
    sales = brow(pb, b, "Sales to customers")
    cos = brow(pb, b, "Cost of products sold")
    pre = brow(pb, b, PRE_LABELS)
    eps = brow(pb, b, EPS_LABELS)
    eps_adj = brow(pb, b, EPS_LABELS + ("Net earnings per share (Diluted) from continuing operations",), 1, need=False)
    sh = brow(pb, b, SH_LABELS)
    s0, s1 = sales_ci
    raw = {"rev_m": sales[s0], "rev_prior_m": sales[s1], "ps_m": sales[s0], "ps_prior_m": sales[s1], "cos_m": cos[s0],
           "cos_prior_m": cos[s1], "pretax_m": pre[s0], "pretax_prior_m": pre[s1], "diluted_shares_m": sh[ci[0]]}
    lines = text(pb).split("\n")
    w = wsel if wsel is not None else [j for j, l in enumerate(lines) if l.startswith("Worldwide |")][0]
    u = max(j for j in range(w) if lines[j].startswith("U.S. |"))
    i_ = max(j for j in range(w) if lines[j].startswith("International |"))
    usr, itr, wwr = (cells(quote(pb, lines[j])) for j in (u, i_, w))
    assert usr[4] is None and wwr[0] == sales[s0] and wwr[1] == sales[s1], (q, usr, wwr, sales)
    assert abs(usr[0] + itr[0] - wwr[0]) < 1.5 and abs(usr[1] + itr[1] - wwr[1]) < 1.5, (q, "U.S. + international")
    raw.update(us_m=usr[0], us_prior_m=usr[1], intl_m=itr[0], intl_prior_m=itr[1])
    gm, gm0 = (sales[s0] - cos[s0]) / sales[s0] * 100, (sales[s1] - cos[s1]) / sales[s1] * 100
    tm, tm0 = pre[s0] / sales[s0] * 100, pre[s1] / sales[s1] * 100
    ops = wwr[3]
    t = norm(text(pt))
    oms = [m for m in OPS.finditer(t) if float(m.group(2)) * (-1 if "decline" in m.group(1) else 1) == ops]
    if oms:
        quote(pt, oms[0].group(0))
        lc_note = f"'{oms[0].group(0)}' (the supplementary sales data's worldwide operations column: {ops:+.1f}%)"
    else:
        lc_note = (f"the supplementary sales data's worldwide operations column: {ops:+.1f}% (the release's text states it in "
                   "other words)")
    e0, e1 = eps[ci[0]], eps[ci[1]]
    return {"raw": raw, "sales_b": round(sales[s0] / 1000, 3), "sales_pct": pct(sales[s0], sales[s1]),
            "us_pct": pct(usr[0], usr[1]), "intl_pct": pct(itr[0], itr[1]),
            "geo_note": (f"U.S. sales ${usr[0]:,.0f}M against ${usr[1]:,.0f}M ({usr[2]:+.1f}% as stated), international "
                         f"${itr[0]:,.0f}M against ${itr[1]:,.0f}M ({itr[2]:+.1f}% as stated: {itr[3]:+.1f}% operational, "
                         f"{itr[4]:+.1f}% currency; the supplementary sales data)"),
            "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
            "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
            "eps_q": e0, "eps_q_prior": e1, "diluted_shares_m": sh[ci[0]], "lc_pct": ops, "lc_note": lc_note,
            "_eps_adj": eps_adj, "_tm0": tm0}


def eps_note(f, cont, adj=True):
    e0, e1 = f["eps_q"], f["eps_q_prior"]
    what = "GAAP diluted EPS" + (" from continuing operations" if cont else "")
    s = (f"{what} ${e0:.2f} against ${e1:.2f}; " if e0 >= 0 and e1 >= 0 else
         f"{what} {e0:+.2f} against {e1:+.2f} (a loss quarter on basic shares, as published); ")
    a = f["_eps_adj"]
    return s + (f"the company's adjusted EPS ${a[0]:.2f} against ${a[1]:.2f} (shown only)" if a and adj else
                "the release's adjusted EPS shown in its own reconciliation (shown only)")


PRINTS, GUIDES = [], []
YA = {}            # the quarter as last published (first-published, or as recast or revised): for the year-ago checks
for p in BASE["prints"]:
    if p["fy"] == 2021 or p["quarter"] == "Q4 2020":
        YA[p["quarter"]] = (p["raw"]["rev_m"], p.get("restated", [{}])[-1].get("raw", {}).get("pretax_m", p["raw"]["pretax_m"]),
                            p.get("restated", [{}])[-1].get("eps_q", p["eps_q"]), p["raw"]["us_m"], p["raw"]["intl_m"])
SPECIAL = {}       # the AAPL FY2002 test and its mirror on each Q4 release's listed items
CONT_Q = lambda q: (int(q[-4:]), int(q[1])) >= (2023, 3)       # from the Q3 2023 release, continuing operations


def year_ago(q, f):
    y0 = f"Q{q[1]} {int(q[-4:]) - 1}"
    if y0 in YA:
        r = f["raw"]
        assert YA[y0] == (r["rev_prior_m"], r["pretax_prior_m"], f["eps_q_prior"], r["us_prior_m"], r["intl_prior_m"]), \
            (q, "year-ago quarter", YA[y0], r)


def special_items(q, pb, net):
    """The reconciliation of net earnings to adjusted net earnings, twelve months (the Q4 release's second block): every pre-tax
    item besides the recurring intangible amortization, summed, against the year's GAAP net earnings."""
    rl = text(pb).split("\n")
    i0 = [j for j, l in enumerate(rl) if l.startswith("Pre-tax Adjustments")][1]
    i1 = next(j for j in range(i0, len(rl)) if rl[j].startswith("Tax Adjustments"))
    head = rl[i0 - 1]
    assert "as reported" in head and cells(head)[0] == net, (q, head, net)
    items = [(rl[j].split("|")[0].strip(), cells(quote(pb, rl[j]))[0] or 0.0) for j in range(i0 + 1, i1)]
    one = [(k, x) for k, x in items if not k.startswith("Intangible Asset Amortization")]
    assert len(one) == len(items) - 1
    charges = sum(x for _, x in one if x > 0)
    benefits = -sum(x for _, x in one if x < 0)
    assert charges < net, (q, "the AAPL FY2002 test: the listed charges stay under the year's net earnings")
    assert benefits < net, (q, "the mirror: the listed benefits stay under the year's net earnings without them")
    return items, one, charges, benefits


# the 8-K of 2023-08-30 (Item 2.02, before the open): updated financials after the Kenvue separation, recast for continuing
# operations: the Q2 2023 print restated from its date (with its year-ago Q2 2022), the 2022 quarters recast (the year-ago columns
# of the Q3 2023 to Q2 2024 releases), FY2022 restated for the history ('history_restatements') and the updated FY2023 guide
rsid, racc = RECAST
rp1 = source(rsid, racc, "eightk", "EX-99.1__*.rows.txt", "Johnson & Johnson 8-K (Item 2.02: updated financials and 2023 guidance "
             "following completion of the Kenvue separation, Exhibits 99.1 and 99.2)")
rp2 = path("eightk", racc, "EX-99.2__*.rows.txt")
rpub, _ = dated(racc)
r8 = path("eightk", racc, "8-K__*.rows.txt")
m1 = re.search(r"Johnson & Johnson completed an exchange offer to finalize the separation of Kenvue Inc\. \(the \"Kenvue "
               r"Separation\"\)\.", norm(text(r8)))
assert m1
recast_q = quote(r8, m1.group(0))
m2 = re.search(r"Unless otherwise noted, the financial results and earnings guidance included below have been recast to reflect "
               r"the continuing operations of Johnson & Johnson\.", norm(text(rp1)))
assert m2
recast_basis = quote(rp1, m2.group(0))
rl = text(rp2).split("\n")
wsel = [j for j, l in enumerate(rl) if l.startswith("Worldwide |")]
# the supplementary blocks: Q1 2023, Q2 2023, six months 2023, then Q1-Q4 2022 and twelve months 2022 (against 2021)
s23, c23 = brow(rp2, 0, "Sales to customers"), brow(rp2, 0, "Cost of products sold")
p23, e23, h23 = brow(rp2, 0, PRE_LABELS), brow(rp2, 0, EPS_LABELS), brow(rp2, 0, SH_LABELS)
s22, c22 = brow(rp2, 1, "Sales to customers"), brow(rp2, 1, "Cost of products sold")
p22, e22, h22 = brow(rp2, 1, PRE_LABELS), brow(rp2, 1, EPS_LABELS), brow(rp2, 1, SH_LABELS)
s22b, p22b, e22b = brow(rp2, 2, "Sales to customers"), brow(rp2, 2, PRE_LABELS), brow(rp2, 2, EPS_LABELS)
h22b, c22b = brow(rp2, 2, SH_LABELS), brow(rp2, 2, "Cost of products sold")
t22b, n22b = brow(rp2, 2, ("Provision for taxes on income",)), brow(rp2, 2, "Net earnings from Continuing Operations")
geo = {}
for j in wsel:
    u = max(k for k in range(j) if rl[k].startswith("U.S. |"))
    i_ = max(k for k in range(j) if rl[k].startswith("International |"))
    hd = next(rl[k] for k in range(j, 0, -1) if rl[k].startswith("(Unaudited; Dollars in Millions) |"))
    yrs = next(rl[k] for k in range(j, 0, -1) if re.match(r"20\d\d \| 20\d\d \| Total", rl[k]))
    geo[(hd.split("|")[1].strip(), yrs[:4])] = tuple(cells(quote(rp2, rl[k])) for k in (u, i_, j))
YA_RC = {}
QN = {"FIRST QUARTER": 1, "SECOND QUARTER": 2, "THIRD QUARTER": 3, "FOURTH QUARTER": 4}
for (hd, yr), (us_, in_, ww_) in geo.items():
    if hd in QN:
        k = QN[hd]
        if yr == "2023":
            sv, pv, ev, idx = s23, p23, e23, {1: 0, 2: 2}[k]
            eidx = k - 1
        else:
            sv, pv, ev = (s22, p22, e22) if k <= 2 else (s22b, p22b, e22b)
            idx, eidx = {1: 0, 2: 2, 3: 0, 4: 2}[k], {1: 0, 2: 1, 3: 0, 4: 1}[k]
        assert ww_[0] == sv[idx], (hd, yr)
        YA_RC[f"Q{k} {yr}"] = (sv[idx], pv[idx], ev[eidx], us_[0], in_[0])
assert YA_RC["Q3 2022"][:3] == (19996.0, 5172.0, 1.62)

vsid, vacc, vq = REVISION
vp = source(vsid, vacc, "eightk", "EX-99.1__*.rows.txt", "Johnson & Johnson 8-K (Items 2.02 and 7.01: the Q1 2024 earnings "
            "schedules amended, Exhibits 99.1 and 99.2)")
vpub, _ = dated(vacc)
vs, vpre, veps = brow(vp, 0, "Sales to customers"), brow(vp, 0, PRE_LABELS), brow(vp, 0, EPS_LABELS)
vsh, vcos = brow(vp, 0, SH_LABELS), brow(vp, 0, "Cost of products sold")

for q, acc, sid in REL:
    pt, pb = PTXT[q], PTAB[q]
    pub, filed = dated(acc)
    if pub > vpub and "Q1 2024" in YA:
        YA["Q1 2024"] = (YA["Q1 2024"][0], vpre[0], veps[0]) + YA["Q1 2024"][3:]
    if pub > rpub:
        YA.update(YA_RC)
    y, qn = int(q[-4:]), int(q[1])
    q4 = qn == 4
    f = release_print(q, pt, pb)
    cont = any("Continuing" in l.split("|")[0] for l in block(pb, 0) if "per share" in l.lower())
    assert cont == (CONT_Q(q) and y < 2025), q
    year_ago(q, f)
    pr = {"quarter": q, "fy": y, "q": qn, "published": pub, "source": sid,
          "release": dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET).strftime("%b %d")
          .replace(" 0", " "),
          "release_time": f"8-K accepted {filed}",
          **{k: v for k, v in f.items() if not k.startswith("_")},
          "cash_return_text": "the release reports no share repurchases",
          "next_print": NXT[qn].format(y=y + (1 if q4 else 0)),
          "eps_note": eps_note(f, cont)}
    notes = []
    if q in ("Q3 2023", "Q4 2023", "Q1 2024", "Q2 2024"):
        notes.append("the year-ago quarter is from continuing operations, as the 8-K of 2023-08-30 recast it (Consumer Health, "
                     "Kenvue, discontinued)")
    if q == "Q3 2023":
        notes.append("from this release Consumer Health (Kenvue Inc.) is a discontinued operation, after the exchange offer "
                     "completed on 2023-08-23; the quarter's figures are continuing operations, as published")
    if q == "Q2 2023":
        kq = quote(pt, "Johnson & Johnson intends to \"split off\" Kenvue shares through an exchange offer as the form of its next "
                       "step in the separation, subject to market conditions")
        notes.append(f"Consumer Health still consolidated, as published; the release: '{kq}' (pending, text only)")
    if notes:
        pr["note"] = "; ".join(notes)
    YA[q] = (f["raw"]["rev_m"], f["raw"]["pretax_m"], f["eps_q"], f["raw"]["us_m"], f["raw"]["intl_m"])
    if q4:          # the release's twelve-month columns extend the history until the 10-K
        ys, yc = brow(pb, 1, "Sales to customers"), brow(pb, 1, "Cost of products sold")
        yp, ytax = brow(pb, 1, PRE_LABELS), brow(pb, 1, ("Provision for taxes on income",))
        yeps = brow(pb, 1, EPS_LABELS)
        ysh = brow(pb, 1, SH_LABELS)
        lines = text(pb).split("\n")
        ws = [j for j, l in enumerate(lines) if l.startswith("Worldwide |")]
        w2 = next(j for j in ws if cells(lines[j])[0] == ys[0])
        w = max(j for j in ws if j < w2)
        uy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("U.S. |"))]))
        iy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("International |"))]))
        wy = cells(quote(pb, lines[w2]))
        assert wy[0] == ys[0] and abs(uy[0] + iy[0] - ys[0]) < 1.5, (q, uy, iy, wy, ys)
        ynet = brow(pb, 1, ("Net earnings from Continuing Operations", "Net earnings"))
        assert abs(yp[0] - ytax[0] - ynet[0]) < 1.5, q
        h, v = ST[y]           # the 10-K that follows reports the same year
        assert (v["total"][0], v["pretax"][0], v["diluted"][0], v["eps"][0], v["net"][0]) == \
               (ys[0], yp[0], ysh[0], yeps[0], ynet[0]), (y, "10-K")
        items, one, ch, be = special_items(q, pb, ynet[0])
        share = ch / ynet[0] * 100
        SPECIAL[y] = (ch, be, ynet[0])
        listed = "; ".join(f"{k.rstrip(' 0123456789¹')} {x:,.0f}" for k, x in one if x)
        test = (f"the release's reconciliation lists, before tax, besides the recurring intangible amortization: {listed} "
                f"($M); the charges, ${ch:,.0f}M, are {share:.0f}% of the year's GAAP net earnings" +
                (" from continuing operations" if cont else "") + f" of ${ynet[0]:,.0f}M, under them, so the year is not "
                "distorted (the AAPL FY2002 test)" +
                (f"; the benefits, ${be:,.0f}M, are under half of them, so the mirror test is not met either" if be else ""))
        what = "GAAP diluted EPS" + (" from continuing operations" if cont else "")
        fa = {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": yeps[0], "revenue_usd_b": round(ys[0] / 1000, 3),
              "revenue_label": "sales to customers", "diluted_shares_m": ysh[0],
              "normalization_note": f"FY{y % 100:02d} ${yeps[0]:.2f} {what} from the {q} release (the company's adjusted EPS "
                                    f"also removes {NORM_ITEMS}: not only one-offs, so shown only); {test}",
              "pretax_margin": round(yp[0] / ys[0] * 100, 2),
              "pretax_margin_note": f"FY{y % 100:02d} earnings before provision for taxes on income ${yp[0]:,.0f}M / sales "
                                    f"${ys[0]:,.0f}M ({q} release)",
              "gross_margin": round((ys[0] - yc[0]) / ys[0] * 100, 2), "sales_growth": pct(ys[0], ys[2]),
              "us_pct": pct(uy[0], uy[1]), "intl_pct": pct(iy[0], iy[1]),
              "tax_rate": round(ytax[0] / yp[0], 4),
              "tax_note": f"FY{y % 100:02d} provision for taxes on income ${ytax[0]:,.0f}M / pre-tax ${yp[0]:,.0f}M"}
        if q == "Q4 2023":    # the release prints FY2022 from continuing operations too (as the 8-K of 2023-08-30 did)
            e22c = brow(pb, 1, EPS_LABELS)[1]
            fa["restates_eps"] = {"2022": e22c}
            fa["restates_eps_note"] = (f"FY22 ${e22c:.2f} GAAP diluted EPS from continuing operations, as the {q} release prints "
                                       "it (Consumer Health discontinued)")
            fa["restates_revenue"] = {"2022": round(ys[2] / 1000, 3)}
            fa["restates_revenue_note"] = f"FY22 sales ${ys[2]:,.0f}M from continuing operations ({q} release)"
        pr["fy_actual"] = fa
    PRINTS.append(pr)
    # ── the fiscal-year guide in this release: adjusted EPS (shown only) and sales ──
    if q == "Q4 2021":
        g = table_guide(pt, col=2, eps_col=0, label="January 2022(incl. COVID Vx)")
        g["note"] = (f"the table gives the base business (ex. COVID Vx) and the COVID-19 vaccine beside the guide including the "
                     "vaccine (January 2022, incl. COVID Vx); the guide on the whole company's sales, the vaccine included, is "
                     "used, as in 2021, as the figures include it")
    elif q in ("Q2 2024", "Q3 2024"):
        g = table_guide(pt)
    else:
        g = table_guide(pt)
    gfy = y + (1 if q4 else 0)
    assert g["fy"] == gfy, (q, g["fy"])
    if g.pop("_vx") and q != "Q4 2021":
        g["note"] = (g.get("note", "") + "; " if g.get("note") else "") + (
            f"{VX}; the guide is used as published, the vaccine's sales left in the figures (decided here: from April 2022 the "
            "company 'suspended guidance on its COVID-19 Vaccine sales')")
    g.pop("_hdr")
    GUIDES.append({"fy": g.pop("fy"), "published": pub, "source": sid, "doc": f"{q} release", **g})

# the restated Q2 2023 print: Q2 2023 against Q2 2022, both from continuing operations
q2u, q2i, q2w = geo[("SECOND QUARTER", "2023")]
raw = {"rev_m": s23[2], "rev_prior_m": s22[2], "ps_m": s23[2], "ps_prior_m": s22[2], "cos_m": c23[2], "cos_prior_m": c22[2],
       "pretax_m": p23[2], "pretax_prior_m": p22[2], "diluted_shares_m": h23[1],
       "us_m": q2u[0], "us_prior_m": q2u[1], "intl_m": q2i[0], "intl_prior_m": q2i[1]}
assert (q2w[0], q2w[1]) == (s23[2], s22[2])
gm, gm0 = (s23[2] - c23[2]) / s23[2] * 100, (s22[2] - c22[2]) / s22[2] * 100
tm, tm0 = p23[2] / s23[2] * 100, p22[2] / s22[2] * 100
pq2 = next(x for x in PRINTS if x["quarter"] == "Q2 2023")
pq2["restated"] = [{
    "published": rpub, "source": rsid, "raw": raw,
    "sales_b": round(s23[2] / 1000, 3), "sales_pct": pct(s23[2], s22[2]), "us_pct": pct(q2u[0], q2u[1]),
    "intl_pct": pct(q2i[0], q2i[1]),
    "geo_note": (f"U.S. sales ${q2u[0]:,.0f}M against ${q2u[1]:,.0f}M ({q2u[2]:+.1f}% as stated), international ${q2i[0]:,.0f}M "
                 f"against ${q2i[1]:,.0f}M ({q2i[2]:+.1f}% as stated: {q2i[3]:+.1f}% operational, {q2i[4]:+.1f}% currency; the "
                 "8-K of 2023-08-30's recast supplementary sales data)"),
    "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
    "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
    "eps_q": e23[1], "eps_q_prior": e22[1], "diluted_shares_m": h23[1], "lc_pct": q2w[3],
    "lc_note": f"the recast supplementary sales data's worldwide operations column: {q2w[3]:+.1f}% (the 8-K of 2023-08-30)",
    "eps_note": (f"GAAP diluted EPS from continuing operations ${e23[1]:.2f} against ${e22[1]:.2f} (as recast); the company's "
                 "adjusted EPS shown in the recast reconciliation (shown only)"),
    "note": (f"recast by the 8-K of {rpub} (Item 2.02, before the open): '{recast_q}' '{recast_basis}' (Exhibit 99.1); the "
             "quarter and its year-ago quarter from continuing operations, Consumer Health discontinued")}]
YA["Q2 2023"] = (s23[2], p23[2], e23[1], q2u[0], q2i[0])
# FY2022 from continuing operations: the twelve months 2022 column (the third block's last), and its own year before
f22u, f22i, f22w = geo[("TWELVE MONTHS", "2022")]
assert f22w[0] == s22b[4] and (s22b[4], p22b[4], h22b[2], e22b[2]) == (79990.0, 19359.0, 2663.9, 6.14)
HIST_RESTATEMENTS = [{
    "published": rpub, "source": rsid,
    "eps_normalized": {"2022": e22b[2]}, "revenue_usd_b": {"2022": round(s22b[4] / 1000, 3)},
    "diluted_shares_m": {"2022": h22b[2]},
    "prev_fy": {"fy": 2022, "prev_fy_pretax_margin": round(p22b[4] / s22b[4] * 100, 2),
                "prev_fy_pretax_margin_note": (f"FY22 earnings before provision for taxes on income from continuing operations "
                                               f"${p22b[4]:,.0f}M / sales ${s22b[4]:,.0f}M (the 8-K of {rpub})"),
                "prev_fy_gross_margin": round((s22b[4] - c22b[4]) / s22b[4] * 100, 2),
                "prev_fy_sales_growth": pct(f22w[0], f22w[1]),
                "prev_fy_us_pct": pct(f22u[0], f22u[1]), "prev_fy_intl_pct": pct(f22i[0], f22i[1])},
    "note": (f"FY22 ${e22b[2]:.2f} GAAP diluted EPS from continuing operations, sales ${s22b[4]:,.0f}M, as the 8-K of {rpub} "
             f"recasts it ('{recast_basis}'), read from its date as the latest filing that reports the year (the AMGN "
             "'restates_eps' and the JNJ 2019 revision reading); 2021 and earlier keep Consumer Health until the FY2023 10-K")}]
SOURCES[rsid]["supports"] = (f"Q2 2023 recast for continuing operations (sales ${s23[2]:,.0f}M vs ${s22[2]:,.0f}M, GAAP diluted "
                             f"EPS ${e23[1]:.2f}); FY2022 from continuing operations: sales ${s22b[4]:,.0f}M, GAAP diluted EPS "
                             f"${e22b[2]:.2f}")
g = table_guide(rp1, label="August 2023(excl. Consumer Health)")
assert g.pop("fy") == 2023
vx = g.pop("_vx")
g.pop("_hdr")
g["note"] = ("the guide excludes Consumer Health ('August 2023(excl. Consumer Health)', the table's column), the business now "
             "discontinued" + (f"; {VX}" if vx else ""))
GUIDES.append({"fy": 2023, "published": rpub, "source": rsid, "doc": f"8-K of {rpub}", **g})

# the 8-K of 2024-05-01 (Items 2.02 and 7.01, before the open): the Q1 2024 schedules amended for the proposed talc plan
pr = next(x for x in PRINTS if x["quarter"] == vq)
r0 = pr["raw"]
assert (vs[0], vcos[0], vsh[0], vs[2], vpre[2], veps[1]) == (r0["rev_m"], r0["cos_m"], r0["diluted_shares_m"], r0["rev_prior_m"],
                                                             r0["pretax_prior_m"], pr["eps_q_prior"])
v8 = path("eightk", vacc, "8-K__*.rows.txt")
mv1 = re.search(r"On May 1, 2024, Johnson & Johnson issued the attached earnings schedules for the first quarter ended March 31, "
                r"2024\. These schedules have been amended to reflect the information referenced in Item 7\.01", norm(text(v8)))
assert mv1
tm1 = vpre[0] / vs[0] * 100
tm0 = r0["pretax_prior_m"] / r0["rev_prior_m"] * 100
pr["restated"] = [{"published": vpub, "source": vsid, "raw": {"pretax_m": vpre[0]},
                   "pretax_margin": round(tm1, 2), "pretax_margin_bp": round((tm1 - tm0) * 100, 1), "eps_q": veps[0],
                   "eps_note": (f"GAAP diluted EPS from continuing operations ${veps[0]:.2f} against {pr['eps_q_prior']:+.2f} (as "
                                "revised); the company's adjusted EPS unchanged by the revision (shown only)"),
                   "note": (f"revised by the 8-K of {vpub} (before the open): '{quote(v8, mv1.group(0))}' (the proposed plan of "
                            f"reorganization for the talc claims, Item 7.01); pre-tax earnings ${r0['pretax_m']:,.0f}M to "
                            f"${vpre[0]:,.0f}M and GAAP diluted EPS ${pr['eps_q']:.2f} to ${veps[0]:.2f}, sales and cost of "
                            "products sold unchanged")}]
SOURCES[vsid]["supports"] = (f"Q1 2024 revised: earnings before provision for taxes on income ${vpre[0]:,.0f}M, GAAP diluted EPS "
                             f"${veps[0]:.2f}")
q125 = next(x for x in PRINTS if x["quarter"] == "Q1 2025")
assert (q125["raw"]["pretax_prior_m"], q125["eps_q_prior"]) == (vpre[0], veps[0]), "the Q1 2025 release's year-ago = the revision"

# the guidance 8-Ks: the Enterprise Business Review (2024 operational sales growth, no dollar range) and the two 2026 updates
for gsid, gacc, title in GUIDE_8K:
    gp = source(gsid, gacc, "eightk", "EX-99.1__*.rows.txt" if gsid == "JJ113" else "8-K__*.rows.txt", title)
    gpub, _ = dated(gacc)
    t = norm(text(gp))
    if gsid == "JJ113":
        m = re.search(r"Company guides 2024 operational sales growth of (\d)-(\d)%5\*", t)
        me = re.search(r"the Company guides 2024 adjusted operational earnings per share \(EPS\) of \$(\d+\.\d\d)-\$(\d+\.\d\d)\*", t)
        assert m and me and "5 Excludes COVID-19 Vaccine" in t
        GUIDES.append({"fy": 2024, "published": gpub, "source": gsid, "doc": f"8-K of {gpub}",
                       "eps_adj": [float(me.group(1)), float(me.group(2))],
                       "adj_quote": (f"'{quote(gp, me.group(0))}' (adjusted operational EPS, which excludes intangible "
                                     "amortization expense, special items and currency)"),
                       "rev_lc_pct": [float(m.group(1)), float(m.group(2))], "rev_label": "operational sales growth",
                       "rev_quote": f"'{quote(gp, m.group(0))}' ('5 Excludes COVID-19 Vaccine', its footnote)",
                       "note": "the Enterprise Business Review states the operational growth alone, no dollar range: the bridge "
                               "applies it to the last full year's sales"})
        SOURCES[gsid]["supports"] = f"FY2024 guide: operational sales growth {m.group(1)}-{m.group(2)}%"
    else:
        rows_ = text(gp).split("\n")
        lab = lambda s: next(l for l in rows_ if l.lower().startswith(s.lower()))
        ops = quote(gp, lab("Operational sales2 / midpoint"))
        rep = quote(gp, lab("Estimated reported sales3 / midpoint"))
        eps = quote(gp, lab("Adjusted EPS (diluted)3,4 / midpoint"))
        adjop = quote(gp, lab("Adjusted operational sales1,2"))
        mo = re.search(r"\$(\d+\.\d)B\s*-\s*\$(\d+\.\d)B", ops)
        mr = re.search(r"\$(\d+\.\d)B\s*-\s*\$(\d+\.\d)B", rep)
        me = EPSR.search(eps.replace(" - ", " – "))
        prior = max((g_ for g_ in GUIDES if g_["fy"] == 2026 and g_["published"] < gpub), key=lambda g_: g_["published"])
        assert [float(mr.group(1)), float(mr.group(2))] == prior["rev_guide_usd_b"], (gsid, "sales maintained")
        assert "Maintain" in adjop
        GUIDES.append({"fy": 2026, "published": gpub, "source": gsid, "doc": f"8-K of {gpub}",
                       "eps_adj": [float(me.group(1)), float(me.group(2))],
                       "adj_quote": f"{eps.split('|')[0].strip()} {eps.split('|')[1].strip()} (the updated guidance table)",
                       "rev_guide_usd_b": [float(mr.group(1)), float(mr.group(2))], "rev_label": "estimated reported sales",
                       "rev_lc_pct": list(prior["rev_lc_pct"]),
                       "rev_quote": (f"Operational sales {ops.split('|')[1].strip()}; Estimated reported sales "
                                     f"{rep.split('|')[1].strip()} (the updated table; the sales guide maintained, its "
                                     f"operational growth {prior['rev_lc_pct'][0]:.1f}% to {prior['rev_lc_pct'][1]:.1f}% as "
                                     f"stated by the {prior['doc']})"),
                       "note": "the 8-K updates the adjusted EPS guide for an acquisition's in-process research and development "
                               "and maintains the sales guide"})
        assert [float(mo.group(1)), float(mo.group(2))] == [float(x) for x in re.findall(r"\$(\d+\.\d)B", prior["rev_quote"])[:2]]
        SOURCES[gsid]["supports"] = f"FY2026 guide: adjusted EPS ${me.group(1)}-{me.group(2)} (shown only), sales maintained"
GUIDES.sort(key=lambda g_: g_["published"])

# ════════════════════════════════════════════════════════════════════════
# 5. Dividends: each April increase from the first filing that states it
# ════════════════════════════════════════════════════════════════════════
DIVIDENDS = []
sid, acc, new = DIV_10Q
p = source(sid, acc, "tenq", "10-Q__*.rows.txt", "Johnson & Johnson Q1 2022 10-Q (the April dividend declaration)",
           f"the quarterly dividend rate ${new:.3f} (first stated here: the Q1 2022 release states none)")
m = re.search(r"On April 19, 2022, the Board of Directors declared a regular cash dividend of \$(\d\.\d\d) per share", norm(text(p)))
assert m and float(m.group(1)) == new
assert "dividend" not in norm(text(PTXT["Q1 2022"])).lower()
quote(p, m.group(0))
pub, _ = dated(acc)
DIVIDENDS.append({"published": pub, "source": sid, "quarterly": new,
                  "note": f"${new:.3f} a quarter: '{m.group(0)}' (Q1 2022 10-Q of {pub}, the first filing that states the rate)"})
for q, (old, new) in DIV_REL.items():
    acc = next(a for q_, a, _ in REL if q_ == q)
    hits = [p_ for p_ in sorted(glob.glob(os.path.join(D, "eightk", acc, "EX-99.*.rows.txt")))
            if re.search(r"increase in the quarterly dividend, from \$", norm(text(p_)))]
    assert len(hits) == 1, (q, hits)
    p = hits[0]
    m = re.search(r"increase in the quarterly dividend, from \$(\d\.\d\d) per share to \$(\d\.\d\d) per share", norm(text(p)))
    assert m and (float(m.group(1)), float(m.group(2))) == (old, new), (q, m)
    quote(p, m.group(0))
    pr = next(x for x in PRINTS if x["quarter"] == q)
    ex = os.path.basename(p).split("__")[0]
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "quarterly": new,
                      "note": f"${new:.3f} a quarter: '{m.group(0)}' ({q} release 8-K, {ex}, the first filing that states the "
                              "rate)"})
    SOURCES[pr["source"]].setdefault("_div", new)
DIVIDENDS.sort(key=lambda d: d["published"])

for fy in TENK:
    pub = SOURCES[TENK[fy][0]]["published"]
    VINTAGES.append(vintage(fy, [d for d in BASE["dividends"] + DIVIDENDS if d["published"] < pub]))

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: condensed consolidated statement of earnings (sales to customers ${r['rev_m']:,.0f}M vs "
        f"${r['rev_prior_m']:,.0f}M, cost of products sold ${r['cos_m']:,.0f}M, earnings before provision for taxes on income "
        f"${r['pretax_m']:,.0f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), supplementary sales data (U.S., international, "
        f"worldwide operational growth {pr['lc_pct']:+.1f}%)")
for g in GUIDES:
    if g["source"] in [x["source"] for x in PRINTS]:
        SOURCES[g["source"]]["supports"] += (
            f"; FY{g['fy']} guide: adjusted EPS ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}, {g['rev_label']} "
            f"${g['rev_guide_usd_b'][0]:.1f}-{g['rev_guide_usd_b'][1]:.1f} billion (operational growth "
            f"{g['rev_lc_pct'][0]:+.1f}% to {g['rev_lc_pct'][1]:+.1f}%)")
for s in SOURCES.values():
    if "_div" in s:
        s["supports"] += f"; the quarterly dividend rate ${s.pop('_div'):.3f} (the April increase, first stated here)"

# ════════════════════════════════════════════════════════════════════════
# 6. The extended fact sheet: the base, unchanged, and the 2022-2026 facts appended
# ════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"])
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
pubs = [F["sources"][k]["published"] for k in F["sources"] if int(k[2:]) >= 101]
assert pubs == sorted(pubs), "JJ101-JJ131 are numbered in order of publication"
assert sorted(SOURCES, key=lambda k: int(k[2:])) == [f"JJ{i}" for i in range(101, 132)]
assert max(pubs) <= CUT
cal = F["fiscal_calendar"]
F["fiscal_calendar"] = {**cal, "fy_ends": dict(sorted({**cal["fy_ends"], **FY_ENDS}.items())),
                        "fy_end_sources": dict(sorted({**cal["fy_end_sources"], **FY_END_SRC}.items()))}
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVIDENDS
F["history_restatements"] = HIST_RESTATEMENTS
DOC = ("2022-2026 (gen_jnj_2226.py, appended to the 2008-2021 sheet, every earlier fact unchanged): the FY2021-FY2025 10-Ks (JJ102, "
       "JJ108, JJ115, JJ121, JJ126; each reserves Item 6, so its three statement years, the earlier years carried), the twenty "
       "earnings releases of Q4 2021 to Q3 2026, the 8-K of 2023-08-30 recasting for continuing operations after the Kenvue "
       "separation ('restated' on the Q2 2023 print; FY2022 in 'history_restatements', read from its date), the 8-K of 2024-05-01 "
       "revising the Q1 2024 print, three guidance 8-Ks (2023-12-05, 2026-07-29, 2026-12-01) and the dividend increases (the Q1 2022 "
       "10-Q, the Q1 2023-2026 releases). EPS stays GAAP (from continuing operations once Consumer Health is discontinued, from the "
       "Q3 2023 release); the adjusted figures and every EPS guide remove the recurring after-tax intangible amortization expense, "
       "in-process research and development and litigation items: shown only. Every year passes the AAPL FY2002 test and its "
       "mirror on its Q4 release's listed items. The sales guides' operational growth is 'rev_lc_pct', the estimated reported sales "
       "'rev_guide_usd_b'. Each vintage's 'theme_reads' adds GENAI and GLP1.")
F = {"_doc": F["_doc"], "_doc_2010_2013": F["_doc_2010_2013"], "_doc_2014_2017": F["_doc_2014_2017"],
     "_doc_2018_2021": F["_doc_2018_2021"], "_doc_2022_2026": DOC,
     **{k: v for k, v in F.items() if k not in ("_doc", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021")}}
for k in ("rule_t", "splits", "distributions", "events", "company_names", "price_basis", "ticker"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
for k, v in BASE0["sources"].items():
    assert F["sources"][k] == v, k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_jnj_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
for y, (ch, be, net) in sorted(SPECIAL.items()):
    print(f"FY{y}: listed charges ${ch:,.0f}M ({ch / net * 100:.0f}% of net ${net:,.0f}M), benefits ${be:,.0f}M")
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("JNJ.json reproduced byte for byte" if same else "JNJ.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, "
      f"+{len(DIVIDENDS)} dividends; {sum(len(v) for v in CHECKLIST.values())} quoted strings -> "
      f"{os.path.join(D, 'checklist_jnj_2226.json')}")
