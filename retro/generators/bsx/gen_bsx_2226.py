#!/usr/bin/env python3
"""
Extend retro/facts/BSX.json (Boston Scientific Corporation, NYSE: BSX, CIK 885725) with 2022-2026: the facts public from 2022-01-01
to 2026-12-18, from Boston Scientific's own filings.

    python3 -I retro/generators/bsx/gen_bsx_1821.py FILINGS_DIR --check     # the 2008-2021 sheet, the base (byte for byte)
    python3 -I retro/generators/bsx/gen_bsx_2226.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_bsx_2226.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 885725 DIR
    python3 retro/tools/edgar.py fetch 885725 DIR --from 2017-12-01 --to 2026-12-22 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
The base is retro/facts/BSX.json as gen_bsx_1821.py writes it (the 2008-2021 sheet): every earlier source, vintage, print, guide,
update, the rule-T block and the repurchase programs are asserted unchanged, and this script only appends. As before, every raw
figure is read from its own labelled row (a release's three-month statement of operations, worldwide and regional sales tables and
twelve-month reconciliation; a 10-Q's statement of operations; a 10-K's statement of operations, net sales by business and by region,
balance sheet and cash flow statement: the FY2021-FY2025 10-Ks reserve Item 6, so each vintage takes its statement's three years and
carries the rest), every rate is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_bsx_2226.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day, public before the open; during the
session, that day. Only filings accepted on or before 2026-12-18 are read. --check compares the output with the committed fact sheet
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
OUT = os.path.join(ROOT, "retro", "facts", "BSX.json")
ET = ZoneInfo("America/New_York")
CIK = "885725"
CUT = "2026-12-18"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
NEW_KEYS = ("_doc_2022_2026",)
LAST_BASE_ID = 144
START = "2022-01-01"

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("BSX")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or "_doc_2022_2026" in BASE:      # the sheet holds the 2022-2026 facts: cut it back to the 2008-2021 base (before 2022)
    BASE = {k: v for k, v in BASE.items() if k not in NEW_KEYS}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE_ID}
    for k in ("history_vintages", "prints", "guides", "buyback_programs", "q_updates"):
        BASE[k] = [x for x in BASE[k] if x["published"] < START]
    BASE["adds_nothing"] = {k: v for k, v in BASE["adds_nothing"].items() if int(k[2:]) <= LAST_BASE_ID}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < START for k in ("history_vintages", "prints", "guides", "q_updates") for x in BASE[k])
assert len(BASE["sources"]) == LAST_BASE_ID and BASE["history_vintages"][-1]["fy_label"] == "FY20" \
    and BASE["prints"][-1]["quarter"] == "Q3 2021"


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


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)
_NORM = {}


def ntext(p):
    if p not in _NORM:
        _NORM[p] = norm(text(p))
    return _NORM[p]


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in ntext(p), (p, s[:160])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    neg = t.startswith("(")
    t = t.strip("()")
    v = float(t)
    return -v if neg else v


NUM_RX = r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?"


def nums(r):
    """The numbers of a converted row's cells after the label (a percent cell is skipped; stray HTML in a cell is dropped)."""
    out = []
    for c in r.split("|")[1:]:
        c = re.sub(r"<\s*/?\s*td>|&nb ?sp;", "", c).strip()
        if re.fullmatch(NUM_RX, c):
            out.append(num(c))
    return out


def cells(r):
    """A reconciliation row's cells by position after the label, a dash ('—') or 'n/a' as 0, a note marker ('*') dropped."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if c in ("—", "-", "$ —", "n/a"):
            out.append(0.0)
        elif re.fullmatch(NUM_RX, c):
            out.append(num(c))
    return out


def first_row(p, regex, nmin=2, after=None, big=None):
    """The first converted row of p whose first cell matches regex and that has at least nmin numbers (the first above `big` if
    given); quoted, numbers returned."""
    ls = text(p).split("\n")
    start = 0 if after is None else next(i for i, l in enumerate(ls) if re.search(after, l))
    for l in ls[start:]:
        if "|" in l and re.fullmatch(regex, l.split("|")[0].strip()) and len(nums(l)) >= nmin \
                and (big is None or abs(nums(l)[0]) > big):
            quote(p, l)
            return nums(l)
    raise AssertionError((p, regex))


def pcts(r):
    """The percent cells of a row ('(5 | %)', '(8 | )%', '—%', '5.6%' rejoined), as floats ('n/a' skipped)."""
    s = r.replace("| %)", "%)").replace("| )%", ")%").replace("| ) %", ")%")
    out = []
    for c in s.split("|")[1:]:
        c = c.strip().replace(" ", "")
        m = re.fullmatch(r"\(?(\d+(?:\.\d+)?)\)?%", c) or re.fullmatch(r"\((\d+(?:\.\d+)?)%\)", c)
        if m:
            out.append(-float(m.group(1)) if "(" in c else float(m.group(1)))
        elif c in ("—%", "-%"):
            out.append(0.0)
    return out


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}
_next_id = [LAST_BASE_ID]


def source(acc, sub, pat, title, supports, sid=None):
    """A new source: the next BX id (in order of definition)."""
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    doc = doc.replace(".rows.txt", ".htm") if doc.endswith(".rows.txt") and os.path.exists(p.replace(".rows.txt", ".htm")) else doc
    pub, filed, _ = dated(acc)
    if sid is None:
        _next_id[0] += 1
        sid = f"BX{_next_id[0]}"
    assert int(sid[2:]) > LAST_BASE_ID and sid not in BASE["sources"] and sid not in SOURCES, sid
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return sid, p


pct = lambda a, b: round((a / b - 1) * 100, 1)
sent = lambda p, rx: quote(p, re.search(rx, ntext(p)).group(0))      # a whole sentence found by its regex, quoted
m_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The 10-Ks: FY2021-FY2025 (the history vintages; Item 6 reserved in each)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2021: "0000885725-22-000006", 2022: "0000885725-23-000008", 2023: "0000885725-24-000017", 2024: "0000885725-25-000011",
        2025: "0000885725-26-000010"}
P10K, TENK_ID = {}, {}
for fy, acc in TENK.items():
    TENK_ID[fy], P10K[fy] = source(acc, "tenk", "10-K__*.rows.txt", f"Boston Scientific FY{fy} 10-K",
                                   "history vintage: statement of operations (Item 6 reserved: three years), net sales by business "
                                   "and by region, balance sheet, cash flow statement, Items 1 and 5")
    assert re.search(r"ITEM 6\. \| RESERVED", text(P10K[fy])), fy
# the 10-K/A of 2024-02-21 (amendment No. 1 to the FY2023 10-K): the auditor's consent and certifications only, no figure the models
# read (asserted: it holds no statement of operations), so no vintage
P10KA = path("tenk", "0000885725-24-000020", "10-K_A__*.rows.txt")
assert not re.search(r"^Net sales \|", text(P10KA), re.M)
TENKA_WHY = sent(P10KA, r"Boston Scientific Corporation \(the “Company”\) is filing this Amendment No\. 1 \(“Form 10-K/A”\) to its "
                        r"Annual Report on Form 10-K for the fiscal year ended December 31, 2023 \(“Form 10-K”\) filed with the Securities "
                        r"and Exchange Commission on February 20, 2024, solely to amend Exhibit 23, the Consent of Independent Registered "
                        r"Public Accounting Firm\.")

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases of Q4 2021 to Q3 2026 (8-K Item 2.02, exhibit 99.1)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession
    ("Q4 2021", "0000885725-22-000002"), ("Q1 2022", "0000885725-22-000011"), ("Q2 2022", "0000885725-22-000020"),
    ("Q3 2022", "0000885725-22-000026"), ("Q4 2022", "0000885725-23-000004"), ("Q1 2023", "0000885725-23-000024"),
    ("Q2 2023", "0000885725-23-000041"), ("Q3 2023", "0000885725-23-000045"), ("Q4 2023", "0000885725-24-000011"),
    ("Q1 2024", "0000885725-24-000040"), ("Q2 2024", "0000885725-24-000060"), ("Q3 2024", "0000885725-24-000070"),
    ("Q4 2024", "0000885725-25-000007"), ("Q1 2025", "0000885725-25-000023"), ("Q2 2025", "0000885725-25-000039"),
    ("Q3 2025", "0000885725-25-000046"), ("Q4 2025", "0000885725-26-000006"), ("Q1 2026", "0000885725-26-000031"),
    ("Q2 2026", "0000885725-26-000051"), ("Q3 2026", "0000885725-26-000066"),
]
PREL, RID = {}, {}
for q, acc in REL:
    RID[q], PREL[q] = source(acc, "eightk", "EX-99.1__*.rows.txt", f"Boston Scientific {q} earnings release (8-K, Exhibit 99.1)",
                             "the quarter's statement of operations, worldwide and regional sales tables, the next quarter's and the "
                             "fiscal year's guidance")
# each Q1-Q3 print's 10-Q (compared with its release: net sales, income before income taxes, diluted EPS)
TENQ = {"Q1 2022": "0000885725-22-000013", "Q2 2022": "0000885725-22-000023", "Q3 2022": "0000885725-22-000028",
        "Q1 2023": "0000885725-23-000026", "Q2 2023": "0000885725-23-000043", "Q3 2023": "0000885725-23-000048",
        "Q1 2024": "0000885725-24-000046", "Q2 2024": "0000885725-24-000068", "Q3 2024": "0000885725-24-000073",
        "Q1 2025": "0000885725-25-000026", "Q2 2025": "0000885725-25-000041", "Q3 2025": "0000885725-25-000050",
        "Q1 2026": "0000885725-26-000033", "Q2 2026": "0000885725-26-000053", "Q3 2026": "0000885725-26-000070"}

# the base's quarterly net sales (the year-ago quarters of the 2022 guides), each from its own release
SALES_Q = {p["quarter"]: (p["raw"]["rev_m"], p["source"]) for p in BASE["prints"]}
QWORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}
PRE_RX = r"(?:Income|\(Loss\) income|Loss|Income \(loss\)) before income taxes"
EPS_RX = r"Net (?:income|\(loss\) income|loss|income \(loss\)) per common share\s*[-—]\s*(?:assuming dilution|diluted)"
SH_RX = r"(?:Assuming dilution|Diluted)"
COS_RX = r"Cost of products sold(?: \(excluding amortization (?:of intangibles|expense)\))?"


def statement_q(p):
    """The three-month statement of operations: (current, year-ago) for net sales, cost of products sold, income before income
    taxes, diluted EPS and diluted shares ($ millions)."""
    g = lambda rx, big=None: first_row(p, rx, 2, None, big)[:2]
    return g(r"Net sales"), g(COS_RX), g(PRE_RX), g(EPS_RX), g(SH_RX, 100)


WW_RX = r"(?:Worldwide Net Sales|Net Sales) \|"


def worldwide(p, sales):
    """The release's worldwide net sales row whose two figures are the given net sales, in the business table (the first such row):
    the figures and the rates as reported and on an operational (constant currency) basis, the header naming each column."""
    ls = text(p).split("\n")
    i = next(i for i, l in enumerate(ls) if re.match(WW_RX, l) and nums(l)[:2] == sales and len(pcts(l)) >= 2)
    c = pcts(quote(p, ls[i]))
    hdr = next(l for l in reversed(ls[max(0, i - 25):i]) if "Operational Basis" in l or "Operational" in l)
    cols = [x.strip() for x in hdr.split("|")]
    k = next(j for j, x in enumerate([x for x in cols if "Basis" in x or "Impact" in x or "As Reported" in x]) if "Operational" in x)
    return c[0], c[k], ls[i]


REGS = r"(EMEA|APAC|Latin America and Canada|LACA)"


def regional(q, p, sales):
    """The release's regional table for the quarter, in dollars: U.S. and the year before, the other regions (EMEA, APAC, Latin
    America and Canada, named LACA from 2023), and Specialty Pharmaceuticals (to Q4 2021, outside the regional Medical Devices
    total) or Other (from Q4 2022: the Italian government payback sales reserves, not allocated to the regions, and the year-ago
    Specialty Pharmaceuticals). International is net sales less U.S. less that business (the regions summed, asserted within
    rounding): the 2018-2021 encoding, the business outside the regional total in neither."""
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("U.S. |") and len(nums(l)) >= 2)
    blk = []
    for l in ls[i:i + 10]:
        blk.append(l)
        if re.match(WW_RX, l):
            break
    assert nums(blk[-1])[:2] == sales, (q, blk[-1])
    u = nums(quote(p, blk[0]))[:2]
    regs = [l for l in blk if re.match(REGS, l)]
    assert len(regs) == 3, (q, blk)
    sp = next((l for l in blk if l.startswith(("Specialty Pharmaceuticals", "Other"))), None)
    spv = cells(quote(p, sp))[:2] if sp else [0.0, 0.0]
    for l in regs + [blk[-1]]:
        quote(p, l)
    rs = [sum(nums(l)[j] for l in regs) for j in (0, 1)]
    intl = [sales[j] - u[j] - spv[j] for j in (0, 1)]
    assert all(abs(rs[j] - intl[j]) <= 3 for j in (0, 1)), (q, rs, intl)
    return u, intl, spv, blk


# next-quarter guides: growth stated on a reported basis against the prior year period (a decline from the Q3 2026 release)
QGR = re.compile(r"The company estimates (?:revenue|net sales) growth for the (first|second|third|fourth) quarter of (20\d\d),? versus the "
                 r"prior year period, to be (?:in a range of )?approximately ([\d.]+) to ([\d.]+) percent on (?:both )?a reported"
                 r"(?:[^.]|\.(?=\d))*\.")
QDEC = re.compile(r"The company estimates net sales to decline in the (first|second|third|fourth) quarter of (20\d\d), versus the prior "
                  r"year period, by approximately \(([\d.]+)\) to \(([\d.]+)\) percent on a reported(?:[^.]|\.(?=\d))*\.")
QEPS = re.compile(r"The (?:Compa ?ny|company) estimates (?:net income|earnings|results|EPS) on a GAAP basis (?:of between|in a range of)"
                  r"(?:[^.]|\.(?=\d))*?\.(?=\s|$)")
QADJ = re.compile(r"The company estimates adjusted EPS, excluding certain charges \(credits\),? of \$([\d.]+) to \$([\d.]+)\.")
FYGR = re.compile(r"The company (?:now )?estimates net sales growth for the full year (20\d\d), versus the prior year period, to be "
                  r"(?:in (?:a )?range of )?approximately ([\d.]+)(?: to ([\d.]+))? percent on (?:both )?a reported(?:[^.]|\.(?=\d))*\.")
FYEPS = re.compile(r"The (?:Compa ?ny|company) (?:now )?estimates (?:income|earnings|EPS) on a GAAP basis in a range of "
                   r"(?:[^.]|\.(?=\d))*?\.(?=\s|$)")
ADJ_FY = re.compile(r"adjusted (?:earnings|EPS),? excluding (?:[^.]|\.(?=\d))*?(?:in a range )?of \$([\d.]+) to \$([\d.]+)")
FYADJ_ONLY = re.compile(r"The company (?:now )?estimates adjusted EPS, excluding certain charges \(credits\),? of \$([\d.]+) to "
                        r"\$([\d.]+)\.")


def eps_range(s):
    """A GAAP EPS range from its sentence: '$0.36 to $0.41' (no loss range in 2022-2025), the first two dollar figures."""
    s = re.split(r" and (?:estimates )?adjusted", s)[0]
    toks = [t.rstrip(".") for t in re.findall(r"\$([\d.]+)", s)]
    assert len(toks) == 2 and "(" not in s.replace("(credits)", ""), s
    vals = [float(x) for x in toks]
    assert vals[0] <= vals[1], s
    return vals


CALL = re.compile(r"conference call (?:today )?at (\d{1,2}:\d\d (?:a\.m\.|p\.m\.) \(?(?:ET|EDT|EST)\)?)")
PRINTS, GUIDES = [], []
for q, acc in REL:
    p, sid = PREL[q], RID[q]
    pub, filed, when = dated(acc)
    assert when == "before", (q, filed)            # every release of the range came before the open
    t = ntext(p)
    sales, cos, pre, eps, sh = statement_q(p)
    SALES_Q[q] = (sales[0], sid)
    rep, cc, ww_l = worldwide(p, sales)
    call = CALL.search(t)
    assert call, q
    quote(p, call.group(0))
    rd = dt.date.fromisoformat(filed[:10])
    raw = {"rev_m": sales[0], "rev_prior_m": sales[1], "cos_m": cos[0], "cos_prior_m": cos[1], "pretax_m": pre[0],
           "pretax_prior_m": pre[1], "us_m": None, "us_prior_m": None, "intl_m": None, "intl_prior_m": None, "divested_m": None,
           "divested_prior_m": None, "diluted_shares_m": sh[0]}
    u, it, spv, blk = regional(q, p, sales)
    raw.update(us_m=u[0], us_prior_m=u[1], intl_m=it[0], intl_prior_m=it[1], divested_m=spv[0], divested_prior_m=spv[1])
    geo = {"us_pct": pct(u[0], u[1]), "intl_pct": pct(it[0], it[1])}
    regnames = " and ".join([", ".join(re.match(REGS, l).group(1) for l in blk if re.match(REGS, l))]).replace(", L", " and L")
    geo_note = (f"U.S. ${u[0]:,.0f}M against ${u[1]:,.0f}M, international ({regnames}) ${it[0]:,.0f}M against ${it[1]:,.0f}M, from "
                f"the release's regional table in dollars ('{blk[0]}')"
                + (f"; {re.sub(r'[0-9]+$', '', blk[[l.startswith(('Specialty', 'Other')) for l in blk].index(True)].split(' |')[0]).strip()} "
                   f"(${spv[0]:,.0f}M against ${spv[1]:,.0f}M) outside the regional total and outside both" if any(spv) else ""))
    # the next quarter's net sales guide (growth on a reported basis) and its GAAP EPS guide (none from the Q4 2025 release: adjusted only)
    mr, md = QGR.search(t), QDEC.search(t)
    m = mr or md
    assert m, q
    gq = f"Q{QWORD[m.group(1)]} {m.group(2)}"
    rest = t[m.end():m.end() + 900]
    me, ma = QEPS.search(rest), QADJ.search(rest)
    if mr:
        lo, hi = float(mr.group(3)), float(mr.group(4))
        rq = re.search(r"to be (?:in a range of )?approximately [^,]*? percent on (?:both )?a reported(?: basis| and organic basis)?",
                       mr.group(0)).group(0)
    else:    # (the Q3 2026 release) a decline stated in parentheses: '(3.0) to (1.0) percent'
        lo, hi = -float(md.group(3)), -float(md.group(4))
        rq = re.search(r"by approximately \([\d.]+\) to \([\d.]+\) percent on a reported(?: and organic)? basis", md.group(0)).group(0)
    qg = {"quarter": gq, "quote": quote(p, m.group(0)), "rep_range": [lo, hi], "rep_quote": rq}
    if me:
        qg.update(eps_gaap=eps_range(me.group(0)), eps_quote=quote(p, me.group(0)))
    else:     # (from the Q4 2025 release) the quarter's EPS guide is adjusted only: no GAAP figure
        assert ma and pub >= "2026-02-01", q
        qg.update(eps_gaap=None, eps_adj=[float(ma.group(1)), float(ma.group(2))], eps_quote=quote(p, ma.group(0)))
    gross_m, gross0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": rd.strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; the release states its conference call at '{call.group(1)}', so it is public "
                          f"before the open of {pub}",
          "period_end": f"{q[-4:]}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[int(q[1])],
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct(sales[0], sales[1]),
          "us_pct": geo["us_pct"], "intl_pct": geo["intl_pct"],
          "geo_note": geo_note,
          "gross_margin": round(gross_m, 2), "gross_margin_bp": round((gross_m - gross0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
          "lc_pct": cc, "lc_note": f"worldwide net sales {rep:+g}% as reported, {cc:+g}% on an operational (constant currency) "
                                   f"basis (the worldwide sales table: '{ww_l}')",
          "next_print": f"Q{int(q[1]) % 4 + 1} {int(q[-4:]) + (1 if q[1] == '4' else 0)} print", "q_guide": qg,
          "eps_note": f"GAAP diluted EPS {m_(eps[0])} against {m_(eps[1])}"}
    epl = next(l for l in text(p).split("\n") if re.match(EPS_RX + r" \|", l))
    assert not any(epl.split("|")[1 + k].strip() == "(0.00)" for k in (0, 1)), q
    if re.search(r"Net income \(loss\) available to common stockholders \|", text(p)):
        pr["eps_note"] += " (net income available to common stockholders, after the mandatory convertible preferred stock's dividends)"
    elif re.search(r"Net income \(loss\) attributable to Boston Scientific common stockholders \|", text(p)):
        pr["eps_note"] += " (net income attributable to Boston Scientific common stockholders)"
    # the fiscal year's revenue guide (growth on a reported basis: the segment bridge) and GAAP EPS guide (adjusted only for 2026)
    mfg = FYGR.search(t)
    if mfg:
        fy = int(mfg.group(1))
        fe = FYEPS.search(t, mfg.end())
        fe = fe if fe and fe.start() - mfg.end() < 900 else None
        g = {"fy": fy, "published": pub, "source": sid, "doc": f"{q} release",
             "rev_guide_pct": [float(mfg.group(2)), float(mfg.group(3) or mfg.group(2))]}
        if fe:
            fa = ADJ_FY.search(t, fe.start())
            assert fa and fa.start() - fe.start() < 600, q
            g.update(eps_guide=eps_range(fe.group(0)), eps_adj=[float(fa.group(1)), float(fa.group(2).rstrip("."))])
            g["quote"] = f"'{quote(p, mfg.group(0))}'; '{quote(p, fe.group(0))}'"
        else:     # (the 2026 guides) adjusted EPS only: it removes amortization expense, which recurs, so no GAAP field
            fo = FYADJ_ONLY.search(t, mfg.end())
            assert fo and fo.start() - mfg.end() < 900 and fy == 2026, q
            g.update(eps_adj=[float(fo.group(1)), float(fo.group(2))], adj_only=True)
            g["quote"] = f"'{quote(p, mfg.group(0))}'; '{quote(p, fo.group(0))}'"
        GUIDES.append(g)
    else:
        assert q[:2] != "Q4", q
        assert re.search(r"Guidance for (?:Full Year and )?(?:First|Second|Third|Fourth) Quarter", t), q
    PRINTS.append(pr)

# the year-ago quarter of every next-quarter guide, from its own release
for pr in PRINTS:
    g = pr["q_guide"]
    ya = f"Q{g['quarter'][1]} {int(g['quarter'][-4:]) - 1}"
    g["year_ago_m"], g["year_ago_source"] = SALES_Q[ya]

# ── each Q1-Q3 print against its 10-Q: net sales, income before income taxes and EPS ──
TENQ_DIFF = {}
for q, acc in TENQ.items():
    pr = next(x for x in PRINTS if x["quarter"] == q)
    p = path("tenq", acc, "10-Q__*.rows.txt")
    ls = text(p).split("\n")
    s = nums(next(l for l in ls if l.startswith("Net sales |") and len(nums(l)) >= 2))[:2]
    pl = nums(next(l for l in ls if re.match(PRE_RX + r" \|", l)))
    el = nums(next(l for l in ls if re.match(EPS_RX + r" \|", l)))
    assert s == [pr["raw"]["rev_m"], pr["raw"]["rev_prior_m"]], (q, s)
    if not (pl[0] == pr["raw"]["pretax_m"] and el[0] == pr["eps_q"]):
        TENQ_DIFF[q] = (acc, p, pl[0], el[0])
print("10-Qs that differ from their release:", {q: v[2:] for q, v in TENQ_DIFF.items()})
assert not TENQ_DIFF

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Q4 prints: the year's actuals (the AAPL FY2002 test and its mirror on a positive year)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REC = {}


def year_recon(p, fy, e12):
    """The release's twelve-month reconciliation of GAAP to adjusted net income: each line's after-tax amount (the 'Net Income
    (Loss)' column, before preferred dividends and noncontrolling interests, as in 2018-2021)."""
    ls = text(p).split("\n")
    js = [i for i, l in enumerate(ls) if re.match(r"(GAAP net income \(loss\)|Reported) \|", l) and cells(l)[-1] == e12
          and re.match(rf"(Year|Twelve Months) Ended December 31, {fy}", ls[i - 2])]
    assert len(js) == 1, (fy, js)
    j = js[0]
    hdr = [x.strip() for x in ls[j - 1].split("|")[1:]]
    col = next(k for k, h in enumerate(hdr) if h == "Net Income (Loss)")
    gaap = cells(quote(p, ls[j]))
    lines = []
    for l in ls[j + 1:j + 16]:
        if re.match(r"Adjusted( net income)? \|", l):
            adj = cells(quote(p, l))
            break
        if "|" in l and l.split("|")[0].strip():
            lines.append((l.split("|")[0].strip(), cells(quote(p, l))[col]))
    ni = gaap[col]
    assert abs(ni + sum(v for _, v in lines) - adj[col]) < 1.5, (fy, "the reconciliation adds up")
    return ni, lines, adj[-1], ls[j - 2]


Y12 = {}
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    p = PREL[pr["quarter"]]
    fy = pr["fy"]
    ls = text(p).split("\n")
    k = [i for i, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) >= 4][0]     # three and twelve months
    row = lambda rx: nums(quote(p, next(l for l in ls[k:k + 35] if re.match(rx, l))))[2:4]
    s12, c12 = nums(quote(p, ls[k]))[2:4], nums(quote(p, ls[k + 1]))[2:4]
    assert re.match(COS_RX + r" \|", ls[k + 1])
    pre12 = row(PRE_RX + r" \|")
    e12 = row(EPS_RX + r" \|")
    sh12 = nums(quote(p, next(l for l in ls[k:k + 40] if re.match(SH_RX + r" \|", l) and nums(l)[0] > 100)))[2:4]
    tax12 = row(r"Income tax (?:expense \(benefit\)|\(benefit\) expense) \|")
    Y12[fy] = (s12[0], pre12[0], e12[0], sh12[0])
    fa = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": e12[0],
          "revenue_usd_b": round(s12[0] / 1000, 3), "diluted_shares_m": sh12[0],
          "pretax_margin": round(pre12[0] / s12[0] * 100, 2),
          "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pre12[0]:,.0f}M / net sales ${s12[0]:,.0f}M ({pr['source']})",
          "gross_margin": round((s12[0] - c12[0]) / s12[0] * 100, 2), "sales_growth": pct(s12[0], s12[1]),
          "tax_rate": round(tax12[0] / pre12[0], 4),
          "tax_note": f"FY{fy % 100:02d} income tax ${tax12[0]:,.0f}M on pre-tax income of ${pre12[0]:,.0f}M (as reported)"}
    # the twelve-month regional table in dollars
    yu = next(i for i, l in enumerate(ls) if l.startswith("U.S. |") and len(nums(l)) >= 2 and
              any(re.search(r"(Year|Twelve Months) Ended ?December 31", x) for x in ls[max(0, i - 4):i]))
    blk = []
    for l in ls[yu:yu + 10]:
        blk.append(l)
        if re.match(WW_RX, l):
            break
    assert nums(blk[-1])[:2] == s12, (fy, blk[-1])
    u12 = nums(quote(p, blk[0]))[:2]
    sp = next((l for l in blk if l.startswith(("Specialty Pharmaceuticals", "Other"))), None)
    spv = cells(quote(p, sp))[:2] if sp else [0.0, 0.0]
    it12 = [s12[j] - u12[j] - spv[j] for j in (0, 1)]
    fa.update(us_pct=pct(u12[0], u12[1]), intl_pct=pct(it12[0], it12[1]))
    assert e12[0] > 0, fy
    # the AAPL FY2002 test and its mirror on the year's listed one-offs, every line of the twelve-month reconciliation summed but the
    # amortization expense, which recurs (as decided for FY2011 in BSX 2010-2013); after-tax column
    ni, lines, adj_eps, hdr_line = year_recon(p, fy, e12[0])
    items = [(n, v) for n, v in lines if n != "Amortization expense"]
    assert len(items) == len(lines) - 1, fy
    net_items = sum(v for _, v in items)
    without = ni + net_items
    dep = net_items > ni                               # the AAPL FY2002 test: one-off charges larger than the year's net income
    mir = -net_items > without                         # its mirror: one-off benefits larger than the income without them
    amort = dict(lines)["Amortization expense"]
    rec = {"net_income_m": ni, "items_m": dict(items), "net_items_m": net_items, "amortization_m": amort, "adjusted": adj_eps}
    assert not mir, fy
    if dep:
        rec["reading"] = ("summed: the one-off lines (every reconciliation line but the amortization expense, after tax) net to a "
                          "charge larger than the year's net income, so reported EPS is under half the year's EPS without them (the "
                          "AAPL FY2002 test): distorted, and no filing publishes the year excluding only them")
        why_d = (f"its listed one-offs (every reconciliation line but the amortization expense, which recurs) net ${net_items:,.0f}M "
                 f"after tax against ${ni:,.0f}M of net income (the AAPL FY2002 test)")
        fa.update(eps_normalized=None, one_off_test=rec,
                  normalization_note=(f"FY{fy % 100:02d} is excluded (distorted: GAAP ${e12[0]:.2f} in the {pr['quarter']} release, "
                                      f"{why_d})."),
                  excluded_note=(f"distorted: GAAP ${e12[0]:.2f} a diluted share for the year in the {pr['quarter']} release "
                                 f"({pr['source']}), {why_d}; the adjusted ${adj_eps:.2f} also removes amortization expense, so no "
                                 "filing publishes the year excluding only one-offs; it is excluded as the latest year and then a gap "
                                 "(the NKE FY2018 and BSX rule)"))
    else:
        rec["reading"] = ("summed: the one-off lines (every reconciliation line but the amortization expense, after tax) net to "
                          f"a ${net_items:,.0f}M charge, under the year's ${ni:,.0f}M net income: neither the AAPL FY2002 test nor its "
                          "mirror is met, so the year is kept at GAAP")
        fa.update(eps_normalized=e12[0], eps_basis="GAAP", one_off_test=rec,
                  normalization_note=(f"FY{fy % 100:02d} is GAAP ${e12[0]:.2f} (the {pr['quarter']} release; its listed one-offs, "
                                      f"summed, net a ${net_items:,.0f}M charge against ${ni:,.0f}M of net income: kept)."))
    REC[fy] = rec
    pr["fy_actual"] = fa

# ── each Q4 print's year against its 10-K's statement of operations (no 10-K of the range prints quarterly results: Item 8's
#    supplementary quarterly data was no longer required from the FY2021 10-K; the year's figures equal the release's, asserted) ──


def stmt(fy):
    """The 10-K's statement of operations' three years: net sales, cost of products sold, income before income taxes, income tax,
    diluted EPS, diluted shares ($ millions)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) == 3 and re.match(COS_RX + r" \|", ls[j + 1]))
    sales, cos = nums(quote(p, ls[i])), nums(quote(p, ls[i + 1]))
    pre = nums(quote(p, next(l for l in ls[i:i + 30] if re.match(PRE_RX + r" \|", l))))
    tax = nums(quote(p, next(l for l in ls[i:i + 30] if re.match(r"Income tax (\(benefit\) expense|expense \(benefit\)) \|", l))))
    eps = nums(quote(p, next(l for l in ls[i:i + 40] if re.match(EPS_RX + r" \|", l))))
    sh = nums(quote(p, next(l for l in ls[i:i + 45] if re.match(SH_RX + r" \|", l) and nums(l)[0] > 100)))
    return {fy - j: (sales[j], cos[j], pre[j], tax[j], eps[j], sh[j]) for j in range(3)}


STMT = {fy: stmt(fy) for fy in TENK}
for fy in TENK:
    s, c, pre, tax, e, sh = STMT[fy][fy]
    assert Y12[fy] == (s, pre, e, sh), (fy, Y12[fy], (s, pre, e, sh))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Guides withdrawn or not reaffirmed (the 2025 GAAP EPS guide; the Q3 and full year 2026 guidance after the cybersecurity incident)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
Q_UPDATES = []
sid_n, pn = source("0000885725-25-000033", "eightk", "8-K__*.rows.txt", "Boston Scientific 8-K of 2025-05-28 (Item 8.01: the "
                   "ACURATE discontinuation)", "the second quarter and full year 2025 GAAP EPS guidance not reaffirmed (sales and adjusted "
                   "EPS guidance reaffirmed)")
assert "before the open" in SOURCES[sid_n]["filed"]
nq = sent(pn, r"The Company is not reaffirming its second quarter and full year 2025 GAAP EPS guidance issued on April 23, 2025 at this "
              r"time and expects to provide more information during the Company’s second quarter 2025 earnings[^.]*\.")
nq0 = sent(pn, r"Based on the information known today and despite the anticipated financial impacts from the discontinuation of ACURATE, "
               r"the Company expects to achieve its second quarter and full year 2025 reported and organic sales and adjusted earnings "
               r"per share guidance issued on April 23, 2025\.")
GUIDES.append({"fy": 2025, "published": SOURCES[sid_n]["published"], "source": sid_n, "doc": "8-K of 2025-05-28", "withdrawn": True,
               "scope": "eps", "quote": f"'{nq0}' '{nq}'"})
sid_c, pc = source("0000885725-26-000059", "eightk", "8-K__*.rows.txt", "Boston Scientific 8-K of 2026-09-08 (Item 1.05: the "
                   "cybersecurity incident)", "the third quarter and full year 2026 net sales growth and adjusted EPS guidance not "
                   "expected to be met (no new figure)")
assert "before the open" in SOURCES[sid_c]["filed"]
cq = sent(pc, r"As a result, the Company believes that it is unlikely to meet the net sales growth and adjusted EPS guidance ranges for the "
              r"third quarter and full year 2026 that the Company previously provided on July 29, 2026\.")
cq2 = sent(pc, r"The Company intends to provide an update on its operational and financial outlook for the remainder of fiscal year 2026, "
               r"incorporating the anticipated impact of the incident, during its planned conference call[^.]*\.")
Q_UPDATES.append({"published": SOURCES[sid_c]["published"], "source": sid_c, "quarter": "Q3 2026", "kind": "withdrawn",
                  "doc": "8-K of 2026-09-08", "quote": cq,
                  "basis": "the company 'unlikely to meet' the guide it gave, with no new figure: the guide no longer stands (read as "
                           "withdrawn, the 2020 encoding)"})
GUIDES.append({"fy": 2026, "published": SOURCES[sid_c]["published"], "source": sid_c, "doc": "8-K of 2026-09-08", "withdrawn": True,
               "quote": f"'{cq}' '{cq2}'"})
GUIDES.sort(key=lambda g: g["published"])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. The 8-Ks that add nothing to a guided number (words only), and the repurchase programs
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
WORDS_8K = [  # (accession, document, title, sentence regex, guide year whose words they are, or None)
    ("0000885725-22-000004", "8-K", "8-K of 2022-02-15 (the Baylis Medical acquisition completed)",
     r"The transaction price consisted of an upfront payment of \$1\.75 billion and is expected to be approximately one cent accretive "
     r"to adjusted ear[^.]*\.", None),
    ("0001104659-22-035047", "8-K", "8-K of 2022-03-17 (the tender offer and notes issuance)",
     r"On a GAAP basis, the Transactions are expected to be dilutive, due to one-time debt extinguishment charges of[^.]*\.", 2022),
    ("0000885725-24-000003", "8-K", "8-K of 2024-01-08 (the Axonics agreement)",
     r"On January 8, 2024, Boston Scientific Corporation \(the “Company”\) issued a press release \(the “Press Release”\) announcing "
     r"that the Company and Axonics, Inc\. \(“Axonics”\) have executed a definitive agreement[^.]*\.", None),
    ("0000885725-24-000078", "8-K", "8-K of 2024-11-15 (the Axonics acquisition completed)",
     r"On November 15, 2024, Boston Scientific Corporation \(the “Company”\) completed its acquisition of Axonics, Inc\.[^.]*\.", None),
    ("0000947871-26-000034", "8-K", "8-K of 2026-01-15 (the Penumbra agreement)",
     r"On January 15, 2026, Boston Scientific Corporation \(the “Company”\) and Penumbra, Inc\., a Delaware corporation \(“Penumbra”\), "
     r"issued a joint press release[^.]*\.", None),
    ("0000885725-26-000041", "EX-99.1", "8-K of 2026-05-18 (the MiRus investment)",
     r"The investment in MiRus is expected to be immaterial to adjusted earnings per share for Boston Scientific in 2026\.", None),
    ("0000885725-26-000049", "8-K", "8-K of 2026-07-27 (Item 2.05: the 2026 Restructuring Plan)",
     r"The implementation of the 2026 Restructuring Plan is estimated to result in total pre-tax charges of approximately \$700 million "
     r"to \$800 million[^.]*\.", None),
    ("0000885725-26-000056", "8-K", "8-K of 2026-08-26 (Item 8.01: the cybersecurity incident)",
     r"Accordingly, the Company has not yet determined whether the incident is reasonably likely to have a material impact on the "
     r"Company\.", 2026),
    ("0000885725-26-000081", "8-K", "8-K of 2026-12-07 (the embolization coils sale agreement)",
     r"The sale of the peripheral embolization coils portfolio will result in a pre-tax cash payment of \$750 million to the Company and "
     r"is expected to close in early 2027[^.]*\.", None),
]
NOTHING = {}
for acc, doc, title, rx, gfy in WORDS_8K:
    sid, p = source(acc, "eightk", f"{doc}__*.rows.txt", f"Boston Scientific {title}", "words only: no guided number changes")
    m = re.search(rx, ntext(p))
    assert m, sid
    NOTHING[sid] = {"source": sid, "quote": quote(p, m.group(0))}
    if gfy:     # words on the year's guide, no number: the last numeric range stands (the builder quotes them)
        NOTHING[sid].update(guide_fy=gfy, published=SOURCES[sid]["published"], doc=title.split(" (")[0])

BUYBACK = []
for acc, rx, what in (
        ("0000885725-26-000013", r"On February 18, 2026, the Board approved an increase to the Company’s existing authorization to "
                                 r"repurchase up to \$1\.0 billion of the Company’s common stock, par value \$0\.01 per share \(“Common "
                                 r"Stock”\), by an additional \$4\.0 billion\.", "the $5.0 billion share repurchase authorization of 2026-02-18"),
        ("0000885725-26-000042", r"On May 18, 2026, Boston Scientific Corporation \(the “Company”\) issued a press release announcing that "
                                 r"the Company has entered into an accelerated share repurchase \(“ASR”\) agreement with JPMorgan Chase "
                                 r"Bank, National Association for \$2 billion[^.]*\.", "the $2 billion accelerated share repurchase of 2026-05-18")):
    sid, p = source(acc, "eightk", "8-K__*.rows.txt", f"Boston Scientific 8-K of {ALLROWS[acc][0]} (Item 8.01: {what[4:]})",
                    f"{what} (text only)")
    BUYBACK.append({"published": SOURCES[sid]["published"], "source": sid, "text": f"{what} ('{sent(p, rx)}')"})

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. History vintages: the FY2021-FY2025 10-Ks (three statement years each, the rest carried; the ten fiscal years to the latest)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def geo10k(fy):
    """The segment note's net sales by region: U.S. and the rest (this year and the year before)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("U.S. |") and len(nums(l)) == 3 and ls[j + 1].startswith(("EMEA", "Europe")))
    u = nums(quote(p, ls[i]))[:2]
    regs = [nums(quote(p, ls[i + k]))[:2] for k in (1, 2, 3)]
    assert ls[i + 2].startswith(("APAC", "Asia-Pacific")) and re.match(r"(LACA|Latin America)", ls[i + 3]), fy
    return u, [sum(r[j] for r in regs) for j in (0, 1)]


def cash_flow(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    k = [j for j, l in enumerate(ls) if re.match(r"Cash provided by (\(used for\) )?operating activities \|", l)][-1]    # the statement
    ocf = nums(quote(p, ls[k]))
    capex = nums(quote(p, next(l for l in ls[k:k + 10] if re.match(r"Purchases of property, plant and equipment(?: and internal use "
                                                                    r"software)? \|", l))))
    # (Item 6 reserved) the balance sheet's cash and cash equivalents
    cash = nums(quote(p, next(l for l in ls if l.startswith("Cash and cash equivalents |") and len(nums(l)) == 2)))
    return ocf[0], capex[0], cash[0]


DIV_ROWS = ("Endoscopy", "Urology and Pelvic Health", "Urology", "Cardiac Rhythm Management", "Electrophysiology", "Neuromodulation",
            "Interventional Cardiology", "Cardiology", "Peripheral Interventions", "Specialty Pharmaceuticals", "Other")


def divisions(fy):
    """The MD&A's net sales by business table (the first one with this year and the last): the businesses that add to net sales
    (from the FY2025 10-K Cardiovascular is one business, the legacy Cardiology and Peripheral Interventions combined)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if re.match(r"Endoscopy \|", l) and len(nums(l)) >= 2)
    blk = ls[i:i + 14]
    names = DIV_ROWS + (("Cardiovascular",) if fy >= 2025 else ())
    out = []
    for l in blk:
        nm = re.sub(r"\(\d\)$", "", l.split(" |")[0]).strip()
        if nm in names and not (nm == "Urology" and any(x.startswith("Urology and Pelvic Health") for x in blk)):
            v = cells(quote(p, l))
            out.append((nm, v[0], v[1]))
        if re.match(r"Net Sales \|", l):
            ww = nums(quote(p, l))
            break
    assert abs(sum(v for _, v, _ in out) - ww[0]) < 4 and abs(sum(v for _, _, v in out) - ww[1]) < 4, (fy, out, ww)   # rounding
    return [(n, a, b) for n, a, b in out if a > 0]


WHY_PAT = (r"Boston Scientific Corporation is a global (?:developer, manufacturer and marketer|medical technology leader)[^.]*\.")
DIV_PAT = r"We did not pay a cash dividend in {y}, {y1} or {y2} on our common stock and currently we do not intend to pay cash dividends on our common stock\."
BUY_PAT = {2021: r"We did not repurchase any shares of our common stock during 2021 and as of December 31, 2021, we had the full amount "
                 r"remaining available under the 2020 share repurchase program\.",
           2022: r"We made no share repurchases in 2022 or 2021 and, as of December 31, 2022, had the full \$1\.000 billion remaining "
                 r"available under the 2020 Share Repurchase Program\.",
           2023: r"We made no share repurchases in 2023 or 2022 and, as of December 31, 2023, had the full \$1\.000 billion remaining "
                 r"available under the 2020 Share Repurchase Program\.",
           2024: r"We made no share repurchases in 2024 or 2023 and, as of December 31, 2024, had the full \$1\.000 billion remaining "
                 r"available under the 2020 Share Repurchase Program\.",
           2025: r"We made no share repurchases in 2025 or 2024 and, as of December 31, 2025, had the full \$1\.000 billion remaining "
                 r"available under the 2020 Share Repurchase Program\."}
VPREV = BASE["history_vintages"][-1]
EXCLUDED_Y = tuple(fy for fy, r in REC.items() if r["net_items_m"] > r["net_income_m"])
KEPT_Y = tuple(fy for fy in REC if fy not in EXCLUDED_Y)
print("excluded:", EXCLUDED_Y, "kept:", KEPT_Y)


def excl_note(y, fy):
    """The vintage's reason for an excluded year of 2022-2025 (2017, 2019 and 2020 keep the base vintages' notes)."""
    r = next(p for p in PRINTS if p["quarter"] == f"Q4 {y}")
    t = r["fy_actual"]["one_off_test"]
    e = STMT[fy][y][4]
    assert e == r["fy_actual"]["eps_gaap"], (y, fy)
    what = (f"its listed one-offs (every reconciliation line but the amortization expense, which recurs) net ${t['net_items_m']:,.0f}M "
            f"after tax against ${t['net_income_m']:,.0f}M of net income (the AAPL FY2002 test)")
    return (f"distorted: GAAP ${e:.2f} a diluted share (the Q4 {y} release, then the FY{fy} 10-K), {what}; the adjusted "
            f"${t['adjusted']:.2f} also removes amortization expense, so no filing publishes the year excluding only one-offs; excluded "
            "as the latest year and then a gap")


AI_RX = r"\b(?:artificial intelligence|generative AI)\b"


def SENTS(p):
    """The document's sentences (whitespace collapsed; split after a full stop), each a verbatim substring."""
    return [x.strip() for x in re.split(r"(?<=\.)\s", ntext(p)) if x.strip()]


def theme_reads(fy, p):
    """Each live theme of 2022-2026 read on the 10-K's own words (text only: none is in scope with evidence for a medical device
    maker; GLP1 is in scope by its registered words, cardio devices, but no 10-K names GLP-1 or other weight-loss drugs)."""
    sents = SENTS(p)
    find = lambda rx: [x for x in sents if re.search(rx, x, re.I)]
    ec, st = find(r"\be-?commerce\b"), find(r"\bstreaming\b")
    ev = find(r"\belectric(?:al)? vehicles?\b")
    cr = find(r"\b(?:crypto(?:currenc(?:y|ies))?|bitcoin|blockchain|digital currenc(?:y|ies))\b")
    glp = find(r"\b(?:GLP-1|semaglutide|tirzepatide|anti-obesity|weight[- ]loss (?:drug|medication)s?)\b")
    assert not ec and not st and not ev and not cr and not glp, (fy, ec[:1], st[:1], ev[:1], cr[:1], glp[:1])
    cl = sorted((x for x in find(r"\b(?:climate change|greenhouse gas)") if x[:1].isupper()), key=len)   # the shortest whole sentence
    ob = sorted((x for x in find(r"\bobesity\b") if x[:1].isupper() and "Apollo" not in x[:10]), key=len) or find(r"\bobesity\b")
    ai = [x for x in sents if re.search(AI_RX, x)]
    out = {"ECOMMERCE": "no e-commerce words", "STREAMING": "no streaming words",
           "ENERGY_TRANSITION": ("no oil, gas or coal reserves or refining of its own; " +
                                 ("no climate change or greenhouse gas words" if not cl else
                                  f"'{quote(p, cl[0].strip())}' (the company's own operations and supply chain, not reserves)")),
           "EV": "no electric vehicle words: a medical device maker makes no powertrains, auto parts or fuel",
           "CRYPTO": "no crypto, digital currency or blockchain words",
           "GENAI": ("no artificial intelligence words" if not ai else
                     f"'{quote(p, ai[0])}' (AI in Boston Scientific's own business and products, and a cyber risk: it substitutes no "
                     "software seat, IT service or information product of the company's)"),
           "GLP1": ("no GLP-1 or other weight-loss drug words" + (f"; its obesity words are its own endobariatric devices ('{quote(p, ob[0].strip())}')"
                                                                   if ob else ""))}
    return out


def vintage(fy):
    p = P10K[fy]
    prev = VINT[-1] if VINT else VPREV
    first = fy - 9                                       # the ten fiscal years to the latest one
    keep = lambda d: {k: v for k, v in d.items() if int(k) >= first}
    eps_g, rev, shares = keep(prev["eps_gaap"]), keep(prev["revenue_usd_b"]), keep(prev["diluted_shares_m"])
    eps_src, rev_src, sh_src = keep(prev["eps_sources"]), keep(prev["revenue_sources"]), keep(prev["shares_sources"])
    for y, r in STMT[fy].items():                        # the statement's three years (Item 6 reserved); earlier years carried
        e, s = r[4], round(r[0] / 1000, 3)
        assert str(y) not in prev["eps_gaap"] or prev["eps_gaap"][str(y)] == e, (fy, y, "a restated EPS")
        assert str(y) not in prev["revenue_usd_b"] or prev["revenue_usd_b"][str(y)] == s, (fy, y, "restated net sales")
        assert str(y) not in prev["diluted_shares_m"] or prev["diluted_shares_m"][str(y)] == r[5], (fy, y, "restated shares")
        eps_g[str(y)], rev[str(y)], shares[str(y)] = e, s, r[5]
        rev_src[str(y)], sh_src[str(y)] = TENK_ID[fy], TENK_ID[fy]
        if str(y) not in prev["eps_normalized"] and str(y) not in prev.get("eps_excluded", {}):
            eps_src[str(y)] = TENK_ID[fy]
    eps_n, basis = keep(prev["eps_normalized"]), keep(prev["eps_basis"])
    eps_pub = keep(prev["eps_published"])
    for y in KEPT_Y:
        if y <= fy:
            e = STMT[fy][y][4] if y in STMT[fy] else eps_g[str(y)]
            pq = next(p_ for p_ in PRINTS if p_["quarter"] == f"Q4 {y}")
            assert e == pq["fy_actual"]["eps_normalized"], (fy, y)
            eps_n[str(y)], basis[str(y)] = e, "GAAP"
            eps_pub.setdefault(str(y), pq["published"])
            if y in STMT[fy]:
                eps_src[str(y)] = TENK_ID[fy]
    excl = keep(prev["eps_excluded"])
    for y in EXCLUDED_Y:
        if y <= fy and y in STMT[fy]:      # a year the 10-K no longer prints keeps the earlier vintage's note (carried)
            excl[str(y)] = excl_note(y, fy)
        elif y <= fy:
            assert str(y) in excl, (fy, y)
    for y in excl:
        assert str(y) not in eps_n, (fy, y)
    st = STMT[fy][fy]
    ocf, capex, cash = cash_flow(fy)
    grp = divisions(fy)
    u, it = geo10k(fy)
    why_m = re.search(WHY_PAT, ntext(p))
    assert why_m, fy
    dv = re.search(DIV_PAT.format(y=fy, y1=fy - 1, y2=fy - 2), ntext(p))
    assert dv, fy
    assert not re.search(r"cyclical", text(p), re.I), (fy, "a 10-K that calls the business cyclical")
    clouds = [x for x in SENTS(p) if re.search(r"\bcloud", x, re.I)]
    cloud_note = (f"the FY{fy} 10-K contains no cloud words" if not clouds else
                  f"the FY{fy} 10-K's cloud words are its own systems ('{quote(p, clouds[0].strip())}'): no Boston Scientific 10-K names "
                  "cloud computing as its market or a competitor")
    b1 = sent(p, BUY_PAT[fy])
    adj = [y for y in sorted(eps_n) if basis[y] != "GAAP"]
    assert not adj, (fy, adj)
    kept = ", ".join(f"FY{int(y) % 100:02d} ${eps_n[y]:.2f}" for y in sorted(eps_n))
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), *rev_src.values(), TENK_ID[fy]}, key=lambda s: int(s[2:])),
        "company": "Boston Scientific Corporation", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": VPREV["business_line"],
        "fiscal_year_ends": {y: f"{y}-12-31" for y in rev},
        "eps_gaap": eps_g, "eps_normalized": eps_n, "eps_basis": basis, "eps_sources": eps_src, "eps_published": eps_pub,
        "eps_excluded": excl,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "net sales",
        "diluted_shares_m": shares, "shares_sources": sh_src,
        "shares_note": ("weighted average shares outstanding assuming dilution, millions (the statement of operations; Item 6 reserved, "
                        "so its three years, the earlier years carried)"),
        "pe_window_start": f"{first}-01-01",
        "normalization": (f"diluted EPS GAAP from 2006, {kept} kept (each year's listed one-offs, summed, under the AAPL FY2002 test and "
                          f"its mirror); the ten fiscal years to the latest one, so {first - 1} leaves the history; Item 6 is reserved, so "
                          f"{fy - 2}-{fy} come from the FY{fy} 10-K's statement of operations and the earlier years are carried; "
                          + " ".join(f"FY{int(y) % 100:02d} is excluded (" + ("distorted by its listed one-offs, with no figure "
                                     "excluding only them)." if excl[y].startswith("distorted") else "a loss with no figure excluding "
                                     "only one-offs).") for y in sorted(excl))),
        "adj_quotes": keep(VPREV["adj_quotes"]),
        "special_charges_quotes": VPREV["special_charges_quotes"],
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st[2] / st[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${st[2]:,.0f}M / net sales ${st[0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_gross_margin": round((st[0] - st[1]) / st[0] * 100, 2),
        "prev_fy_sales_growth": pct(st[0], STMT[fy][fy - 1][0]),
        "prev_fy_us_pct": pct(u[0], u[1]), "prev_fy_intl_pct": pct(it[0], it[1]),
        "tax_rate": round(st[3] / st[2], 4),
        "tax_note": f"FY{fy % 100:02d} income tax ${st[3]:,.0f}M on pre-tax income of ${st[2]:,.0f}M (FY{fy} 10-K, as reported)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"cash provided by operating activities ${ocf:,.0f}M less purchases of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at December 31 (balance sheet; Item 6 reserved)",
        "dividend_annual": 0.0,
        "dividend_note": f"no dividend on the common stock ('{quote(p, dv.group(0))}', FY{fy} 10-K)",
        "cash_return_text": f"no dividend; '{b1}' (FY{fy} 10-K)",
        "groups": [[n, round(v_ / 1000, 3), pct(v_, v0) if v0 else None] for n, v_, v0 in sorted(grp, key=lambda x: -x[1])],
        "groups_basis": f"FY{fy % 100:02d} net sales by business (FY{fy} 10-K, MD&A)",
        "geo_basis": "U.S. and EMEA, APAC and Latin America and Canada from the net sales by region",
        "why": f"'{quote(p, why_m.group(0))}' (FY{fy} 10-K, Item 1); no Boston Scientific 10-K of FY2006-FY{fy} calls the business cyclical",
        "cloud_note": cloud_note,
    }
    v["theme_reads"] = theme_reads(fy, p)
    assert len(rev) == len(shares) == 10, (fy, sorted(rev), sorted(shares))
    return v


VINT = []
for fy in TENK:
    VINT.append(vintage(fy))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 7. Assemble: the base unchanged, the 2022-2026 facts appended
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
FACTS["_doc_2022_2026"] = ("2022-2026 appended by retro/generators/bsx/gen_bsx_2226.py from the FY2021-FY2025 10-Ks, the Q4 2021 to "
                           "Q3 2026 earnings releases, the 8-K of 2025-05-28 (the 2025 GAAP EPS guidance not reaffirmed), the 8-K of "
                           "2026-09-08 (the 2026 guidance not expected to be met), the 8-Ks of the range and the repurchase programs "
                           f"(retro/README.md, 'BSX 2022-2026'); the 10-K/A of 2024-02-21 is no vintage ('{TENKA_WHY}').")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINT
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["adds_nothing"] = {**BASE["adds_nothing"], **NOTHING}
FACTS["buyback_programs"] = BASE["buyback_programs"] + BUYBACK
FACTS["q_updates"] = BASE["q_updates"] + Q_UPDATES
for k in ("history_vintages", "prints", "guides", "buyback_programs", "q_updates"):
    assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
assert all(FACTS[k] == BASE0[k] for k in BASE0 if k not in ("sources", "history_vintages", "prints", "guides", "adds_nothing",
                                                             "buyback_programs", "q_updates"))
assert all(FACTS["sources"][k] == v for k, v in BASE0["sources"].items())
for k, s in FACTS["sources"].items():
    if int(k[2:]) > LAST_BASE_ID:
        assert START <= s["published"] <= CUT, (k, s["published"])

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_bsx_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("BSX.json reproduced byte for byte" if same else "BSX.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_bsx_2226.json')}")
