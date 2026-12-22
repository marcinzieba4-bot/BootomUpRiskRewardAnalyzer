#!/usr/bin/env python3
"""
Extend retro/facts/BSX.json (Boston Scientific Corporation, NYSE: BSX, CIK 885725) with 2018-2021: the facts public from 2018-01-01
to 2021-12-31, from Boston Scientific's own filings.

    python3 -I retro/generators/bsx/gen_bsx_1417.py FILINGS_DIR --check     # the 2008-2017 sheet, the base (byte for byte)
    python3 -I retro/generators/bsx/gen_bsx_1821.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_bsx_1821.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 885725 DIR
    python3 retro/tools/edgar.py fetch 885725 DIR --from 2017-12-01 --to 2022-02-28 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    (plus the fetches gen_bsx.py, gen_bsx_1013.py and gen_bsx_1417.py name, for the base)
The base is retro/facts/BSX.json as gen_bsx_1417.py writes it (the 2008-2017 sheet): every earlier source, vintage, print, guide,
the rule-T block and the repurchase program are asserted unchanged, and this script only appends. As before, every raw figure is
read from its own labelled row (a release's three-month statement of operations, worldwide and regional sales tables and
reconciliation; a 10-Q's statement of operations; a 10-K's five-year selected data, statement of operations, net sales by business
and by region, quarterly results and cash flow statement), every rate is computed, every quoted sentence is asserted word for word in
its own filing, and DIR/checklist_bsx_1821.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's
acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day, public before
the open; during the session, that day. Only filings accepted on or before 2021-12-31 are read (the Q4 2021 release of 2022-02-02 and
the FY2021 10-K are left for the next range). --check compares the output with the committed fact sheet (which must then hold the
2018-2021 facts already: the base is cut back to 2017 first). The later ranges append the same way (gen_bsx_2226.py).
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
CUT = "2021-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
NEW_KEYS = ("_doc_2018_2021", "q_updates")
LAST_BASE_ID = 102

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("BSX")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or "_doc_2018_2021" in BASE:      # the sheet holds the 2018-2021 facts: cut it back to the 2008-2017 base (before 2018)
    BASE = {k: v for k, v in BASE.items() if k not in NEW_KEYS}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE_ID}
    for k in ("history_vintages", "prints", "guides", "buyback_programs"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2018-01-01"]
    BASE["adds_nothing"] = {k: v for k, v in BASE["adds_nothing"].items() if int(k[2:]) <= LAST_BASE_ID}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2018-01-01" for k in ("history_vintages", "prints", "guides") for x in BASE[k])
assert len(BASE["sources"]) == LAST_BASE_ID and BASE["history_vintages"][-1]["fy_label"] == "FY16" \
    and BASE["prints"][-1]["quarter"] == "Q3 2017"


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


def text(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:160])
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
sent = lambda p, rx: quote(p, re.search(rx, norm(text(p))).group(0))      # a whole sentence found by its regex, quoted
m_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The 10-Ks: FY2017-FY2020 (the history vintages)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2017: "0000885725-18-000010", 2018: "0000885725-19-000011", 2019: "0000885725-20-000012", 2020: "0000885725-21-000008"}
P10K, TENK_ID = {}, {}
for fy, acc in TENK.items():
    TENK_ID[fy], P10K[fy] = source(acc, "tenk", "10-K__*.rows.txt", f"Boston Scientific FY{fy} 10-K",
                                   "history vintage: five-year selected financial data, statement of operations, net sales by "
                                   "business and by region, quarterly results, cash flow statement, Items 1 and 5")

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases of Q4 2017 to Q3 2021 (8-K Item 2.02, exhibit 99.1)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession
    ("Q4 2017", "0000885725-18-000006"), ("Q1 2018", "0000885725-18-000019"), ("Q2 2018", "0000885725-18-000030"),
    ("Q3 2018", "0000885725-18-000042"), ("Q4 2018", "0000885725-19-000009"), ("Q1 2019", "0000885725-19-000021"),
    ("Q2 2019", "0000885725-19-000038"), ("Q3 2019", "0000885725-19-000043"), ("Q4 2019", "0000885725-20-000009"),
    ("Q1 2020", "0000885725-20-000019"), ("Q2 2020", "0000885725-20-000031"), ("Q3 2020", "0000885725-20-000041"),
    ("Q4 2020", "0000885725-21-000006"), ("Q1 2021", "0000885725-21-000012"), ("Q2 2021", "0000885725-21-000028"),
    ("Q3 2021", "0000885725-21-000049"),
]
PREL, RID = {}, {}
for q, acc in REL:
    RID[q], PREL[q] = source(acc, "eightk", "EX-99.1__*.rows.txt", f"Boston Scientific {q} earnings release (8-K, Exhibit 99.1)",
                             "the quarter's statement of operations, worldwide and regional sales tables, the next quarter's and the "
                             "fiscal year's guidance")
# each Q1-Q3 print's 10-Q (compared with its release: net sales, income before income taxes, diluted EPS)
TENQ = {"Q1 2018": "0000885725-18-000021", "Q2 2018": "0000885725-18-000032", "Q3 2018": "0000885725-18-000045",
        "Q1 2019": "0000885725-19-000024", "Q2 2019": "0000885725-19-000040", "Q3 2019": "0000885725-19-000045",
        "Q1 2020": "0000885725-20-000022", "Q2 2020": "0000885725-20-000036", "Q3 2020": "0000885725-20-000044",
        "Q1 2021": "0000885725-21-000014", "Q2 2021": "0000885725-21-000036", "Q3 2021": "0000885725-21-000052"}

# the base's quarterly net sales (the year-ago quarters of the 2018 guides), each from its own release
SALES_Q = {p["quarter"]: (p["raw"]["rev_m"], p["source"]) for p in BASE["prints"]}
QWORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}
PRE_RX = r"(?:Income|\(Loss\) income|Loss|Income \(loss\)) before income taxes"
EPS_RX = r"Net (?:income|\(loss\) income|loss|income \(loss\)) per common share\s*[-—]\s*assuming dilution"


def statement_q(p):
    """The three-month statement of operations: (current, year-ago) for net sales, cost of products sold, income before income
    taxes, diluted EPS and diluted shares ($ millions)."""
    g = lambda rx, big=None: first_row(p, rx, 2, None, big)[:2]
    return g(r"Net sales"), g(r"Cost of products sold"), g(PRE_RX), g(EPS_RX), g(r"Assuming dilution", 100)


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


REG_HDR = r"Three Months Ended ?(March|June|September|December) ?\d\d,"


def regional(q, p, sales):
    """(From Q1 2018) the release's regional table for the quarter, in dollars: U.S. and the year before, the other regions (EMEA,
    APAC, Latin America and Canada), and the business the release prints outside the regional Medical Devices total ('BTG Acquisition
    (Worldwide)' in Q3 2019, Specialty Pharmaceuticals from Q4 2019).
    International is net sales less U.S. less Specialty Pharmaceuticals (the regions summed, asserted within rounding)."""
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("U.S. |") and len(nums(l)) >= 2)
    blk = []
    for l in ls[i:i + 10]:
        blk.append(l)
        if re.match(WW_RX, l):
            break
    assert nums(blk[-1])[:2] == sales, (q, blk[-1])
    u = nums(quote(p, blk[0]))[:2]
    regs = [l for l in blk if re.match(r"(EMEA|APAC|Latin America and Canada)", l)]
    assert len(regs) == 3, (q, blk)
    sp = next((l for l in blk if l.startswith(("Specialty Pharmaceuticals", "BTG Acquisition"))), None)
    spv = cells(quote(p, sp))[:2] if sp else [0.0, 0.0]
    for l in regs + [blk[-1]]:
        quote(p, l)
    rs = [sum(nums(l)[j] for l in regs) for j in (0, 1)]
    intl = [sales[j] - u[j] - spv[j] for j in (0, 1)]
    assert all(abs(rs[j] - intl[j]) <= 3 for j in (0, 1)), (q, rs, intl)
    return u, intl, spv, blk


def geo_stated(q, p):
    """(Q4 2017) The quarter's U.S. net sales growth as reported, from the release's regional table (the 2014-2017 encoding)."""
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if re.match(rf"{q} Regional (?:Net Sales|Revenue Growth) as compared to", l))
    quote(p, ls[i])
    hdr = ls[i + 1]
    assert hdr.startswith("U.S. | Europe | AMEA |"), (q, hdr)
    l = next(l for l in ls[i:i + 4] if re.match(r"Percentage change in (?:net sales|revenue),? as reported \|", l))
    return pcts(quote(p, l))[0], f"{ls[i]}: {quote(p, hdr)} / {l}"


# next-quarter guides: in dollars (the 2018 releases) or as growth stated on a reported basis (from the Q4 2018 release)
QNS = re.compile(r"The (?:Compa ?ny|company) estimates sales for the (first|second|third|fourth) quarter of (20\d\d),? (?:to be )?in a "
                 r"range of \$([\d.]+) to \$([\d.]+) billion[^.]*\.")
QGR = re.compile(r"The company estimates (?:revenue|net sales) growth for the (first|second|third|fourth) quarter of (20\d\d), versus the "
                 r"prior year period, to be in a range of approximately (\(?\d+(?:\.\d+)?\)?) to (\d+(?:\.\d+)?) percent on (?:a reported "
                 r"basis|both a reported and organic basis)(?:[^.]|\.(?=\d))*\.")
QLC = re.compile(r"growth(?: range)? of approximately (\d+)(?: percent)? to (\d+) percent on (?:an|both a reported basis and on an) "
                 r"operational basis")
QEPS = re.compile(r"The (?:Compa ?ny|company) estimates (?:net income|earnings|results|EPS) on a GAAP basis (?:of between|in a range of)"
                  r"(?:[^.]|\.(?=\d))*?\.(?=\s|$)")
FYNS = re.compile(r"The (?:Compa ?ny|company) (?:now |continues to )?estimates? revenue for the full year (20\d\d) to be in a range of "
                  r"\$([\d.]+) to \$([\d.]+) billion(?:[^.]|\.(?=\d))*\.")
FYGR = re.compile(r"The company (?:now )?estimates (?:revenue|net sales) growth for the full year (20\d\d), versus the prior year period, "
                  r"to be (?:in a range of )?approximately (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) percent on a reported basis"
                  r"(?:[^.]|\.(?=\d))*\.")
FYEPS = re.compile(r"The (?:Compa ?ny|company) (?:now )?estimates (?:income|earnings|EPS) on a GAAP basis in a range of "
                   r"(?:[^.]|\.(?=\d))*?\.(?=\s|$)")
ADJ_FY = re.compile(r"adjusted (?:earnings|EPS),? excluding (?:[^.]|\.(?=\d))*?(?:in a range )?of \$([\d.]+) to \$([\d.]+)")


def eps_range(s):
    """A GAAP EPS range from its sentence: '$0.36 to $0.41' (no loss range in 2018-2021), the first two dollar figures."""
    s = re.split(r" and (?:estimates )?adjusted", s)[0]
    toks = re.findall(r"\$([\d.]+)", s)
    toks = [t.rstrip(".") for t in toks]
    assert len(toks) in (2, 4) and "(" not in re.sub(r"\(compared to[^)]*\)", "", s), s     # 4: '(compared to prior guidance ...)'
    vals = [float(x) for x in toks[:2]]
    assert vals[0] <= vals[1], s
    return vals


CALL = re.compile(r"conference call (?:today )?at (\d{1,2}:\d\d (?:a\.m\.|p\.m\.) \(?(?:ET|EDT|EST)\)?)")
PRINTS, GUIDES = [], []
for q, acc in REL:
    p, sid = PREL[q], RID[q]
    pub, filed, when = dated(acc)
    assert when == "before", (q, filed)            # every release of the range came before the open
    t = norm(text(p))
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
    if q == "Q4 2017":       # the release states U.S. growth only (the 2014-2017 encoding)
        us_s, us_q = geo_stated(q, p)
        geo = {"us_pct": us_s, "intl_pct": None}
        geo_note = ("not reported in dollars: the worldwide sales table is by business unit (from 2013) and no filing public on "
                    f"AS_OF splits the quarter's net sales into U.S. and international; the release states U.S. {us_s:+g}% as "
                    f"reported ('{us_q}'), used as the signal; the other is n/r")
        geo_stated_d = {"us_pct": us_s, "intl_pct": None}
    else:                    # (from Q1 2018) the regional table in dollars: the 2008 signal definition again
        u, it, spv, blk = regional(q, p, sales)
        raw.update(us_m=u[0], us_prior_m=u[1], intl_m=it[0], intl_prior_m=it[1], divested_m=spv[0], divested_prior_m=spv[1])
        geo = {"us_pct": pct(u[0], u[1]), "intl_pct": pct(it[0], it[1])}
        geo_stated_d = None
        geo_note = (f"U.S. ${u[0]:,.0f}M against ${u[1]:,.0f}M, international (EMEA, APAC and Latin America and Canada) "
                    f"${it[0]:,.0f}M against ${it[1]:,.0f}M, from the release's regional table in dollars ('{blk[0]}')"
                    + (f"; {re.sub(r'[†*0-9]+', '', blk[[l.startswith(('Specialty', 'BTG')) for l in blk].index(True)].split(' |')[0]).strip()} "
                       f"(${spv[0]:,.0f}M against ${spv[1]:,.0f}M) outside the regional Medical Devices total and outside both"
                       if any(spv) else ""))
    # the next quarter's net sales guide and GAAP EPS guide (none from the Q1 2020 release to the Q3 2020 release)
    mg, mr = QNS.search(t), QGR.search(t)
    qg = None
    if mg or mr:
        m = mg or mr
        gq = f"Q{QWORD[m.group(1)]} {m.group(2)}"
        rest = t[m.end():]
        me = QEPS.search(rest)
        assert me and me.start() < 900, q   # the quarter's GAAP EPS sentence follows its sales sentence
        qg = {"quarter": gq, "eps_gaap": eps_range(me.group(0)), "quote": quote(p, m.group(0)), "eps_quote": quote(p, me.group(0))}
        if mg:
            qg["rev_usd_b"] = [float(mg.group(3)), float(mg.group(4))]
            ml = QLC.search(mg.group(0))
            assert not ml, q                # no 2018 guide states an operational range (organic ranges unused, as from 2016)
        else:    # (from the Q4 2018 release) the guide stated as growth on a reported basis against the prior year period
            lo = num(mr.group(3))
            qg.update(rep_range=[lo, float(mr.group(4))],
                      rep_quote=re.search(r"to be in a range of approximately [^,]*? percent on (?:a reported basis|both a reported "
                                          r"and organic basis)", mr.group(0)).group(0))
    else:
        none_q = re.search(r"The company (?:did not provide|had not provided) [^.]*guidance[^.]*\.|On March 30, 2020, the company withdrew "
                           r"its Q1 2020 sales and EPS guidance[^.]*\.", t)
        assert none_q and q in ("Q1 2020", "Q2 2020", "Q3 2020"), q
    gross_m, gross0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": rd.strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; the release states its conference call at '{call.group(1)}', so it is public "
                          f"before the open of {pub}",
          "period_end": f"{q[-4:]}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[int(q[1])],
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct(sales[0], sales[1]),
          "us_pct": geo["us_pct"], "intl_pct": geo["intl_pct"]}
    if geo_stated_d:
        pr["geo_stated"] = geo_stated_d
    pr.update({"geo_note": geo_note,
               "gross_margin": round(gross_m, 2), "gross_margin_bp": round((gross_m - gross0) * 100, 1),
               "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
               "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
               "lc_pct": cc, "lc_note": f"worldwide net sales {rep:+g}% as reported, {cc:+g}% on an operational (constant currency) "
                                        f"basis (the worldwide sales table: '{ww_l}')",
               "next_print": f"Q{int(q[1]) % 4 + 1} {int(q[-4:]) + (1 if q[1] == '4' else 0)} print", "q_guide": qg,
               "eps_note": f"GAAP diluted EPS {m_(eps[0])} against {m_(eps[1])}"})
    if qg is None:
        pr["q_guide_none"] = quote(p, none_q.group(0))
    epl = next(l for l in text(p).split("\n") if re.match(EPS_RX + r" \|", l))
    zero = [epl.split("|")[1 + k].strip() == "(0.00)" for k in (0, 1)]
    assert not any(zero), q
    if "available to common stockholders" in t and re.search(r"Net income \(loss\) available to common stockholders \|", text(p)):
        pr["eps_note"] += " (net income available to common stockholders, after the mandatory convertible preferred stock's dividends)"
    # the fiscal year's revenue and GAAP EPS guide (none from the Q1 2020 release to the Q3 2020 release)
    mf, mfg = FYNS.search(t), FYGR.search(t)
    if mf or mfg:
        m = mf or mfg
        fy = int(m.group(1))
        fe = FYEPS.search(t, m.end())
        assert fe and fe.start() - m.end() < 900, q
        fa = ADJ_FY.search(t, fe.start())
        assert fa and fa.start() - fe.start() < 600, q
        g = {"fy": fy, "published": pub, "source": sid, "doc": f"{q} release",
             "eps_guide": eps_range(fe.group(0)), "eps_adj": [float(fa.group(1)), float(fa.group(2).rstrip("."))]}
        if mf:
            g["rev_guide_usd_b"] = [float(mf.group(2)), float(mf.group(3))]
        else:     # (from the Q4 2018 release) the fiscal year's revenue guide stated as growth on a reported basis: the segment bridge
            g["rev_guide_pct"] = [float(mfg.group(2)), float(mfg.group(3))]
        g["quote"] = f"'{quote(p, m.group(0))}'; '{quote(p, fe.group(0))}'"
        GUIDES.append(g)
    else:
        assert q in ("Q1 2020", "Q2 2020", "Q3 2020"), q
    PRINTS.append(pr)

# the year-ago quarter of every dollar next-quarter guide, from its own release
for pr in PRINTS:
    g = pr["q_guide"]
    if g:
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

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Q4 prints: the year's actuals (the AAPL FY2002 test and its mirror on a positive year)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REC = {}


def year_recon(p, fy, e12):
    """The release's twelve-month reconciliation of GAAP to adjusted net income: each line's after-tax amount (the 'After-Tax'
    column to the Q4 2017 release, the 'Net Income (Loss)' column from the Q4 2018 release)."""
    ls = text(p).split("\n")
    js = [i for i, l in enumerate(ls) if re.match(r"(GAAP net income \(loss\)|Reported) \|", l) and cells(l)[-1] == e12
          and re.match(rf"(Year|Twelve Months) Ended December 31, {fy}", ls[i - 2])]
    assert len(js) == 1, (fy, js)
    j = js[0]
    hdr = [x.strip() for x in ls[j - 1].split("|")[1:]]
    col = next(k for k, h in enumerate(hdr) if h in ("After-Tax", "Net Income (Loss)"))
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


for pr in PRINTS:
    if pr["q"] != 4:
        continue
    p = PREL[pr["quarter"]]
    fy = pr["fy"]
    ls = text(p).split("\n")
    k = [i for i, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) >= 4][0]     # three and twelve months
    row = lambda rx: nums(quote(p, next(l for l in ls[k:k + 35] if re.match(rx, l))))[2:4]
    s12, c12 = nums(quote(p, ls[k]))[2:4], nums(quote(p, ls[k + 1]))[2:4]
    assert ls[k + 1].startswith("Cost of products sold |")
    pre12 = row(PRE_RX + r" \|")
    e12 = row(EPS_RX + r" \|")
    sh12 = nums(quote(p, next(l for l in ls[k:k + 40] if l.startswith("Assuming dilution |"))))[2:4]
    tax12 = row(r"Income tax (?:expense \(benefit\)|\(benefit\) expense) \|")
    lsy = ls
    fa = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": e12[0],
          "revenue_usd_b": round(s12[0] / 1000, 3), "diluted_shares_m": sh12[0],
          "pretax_margin": round(pre12[0] / s12[0] * 100, 2),
          "pretax_margin_note": f"FY{fy % 100:02d} {'loss' if pre12[0] < 0 else 'income'} before income taxes ${pre12[0]:,.0f}M / net "
                                f"sales ${s12[0]:,.0f}M ({pr['source']})",
          "gross_margin": round((s12[0] - c12[0]) / s12[0] * 100, 2), "sales_growth": pct(s12[0], s12[1]),
          "tax_rate": round(tax12[0] / pre12[0], 4),
          "tax_note": f"FY{fy % 100:02d} income tax ${tax12[0]:,.0f}M on {'a pre-tax loss of ' if pre12[0] < 0 else 'pre-tax income of '}"
                      f"${abs(pre12[0]):,.0f}M (as reported)",
          "us_pct": None, "intl_pct": None}
    if fy >= 2018:       # (from the Q4 2018 release) the twelve-month regional table in dollars
        yu = next(i for i, l in enumerate(lsy) if l.startswith("U.S. |") and len(nums(l)) >= 2 and
                  any(re.search(r"(Year|Twelve Months) Ended December 31", x) for x in lsy[max(0, i - 4):i]))
        blk = []
        for l in lsy[yu:yu + 10]:
            blk.append(l)
            if re.match(WW_RX, l):
                break
        assert nums(blk[-1])[:2] == s12, (fy, blk[-1])
        u12 = nums(quote(p, blk[0]))[:2]
        sp = next((l for l in blk if l.startswith("Specialty Pharmaceuticals")), None)
        spv = cells(quote(p, sp))[:2] if sp else [0.0, 0.0]
        it12 = [s12[j] - u12[j] - spv[j] for j in (0, 1)]
        fa.update(us_pct=pct(u12[0], u12[1]), intl_pct=pct(it12[0], it12[1]))
    if e12[0] < 0:
        fa.update(eps_normalized=None,
                  normalization_note=f"FY{fy % 100:02d} is excluded (a loss: $({-e12[0]:.2f}) a diluted share in the {pr['quarter']} release).",
                  excluded_note=(f"a loss: $({-e12[0]:.2f}) a diluted share for the year in the {pr['quarter']} release ({pr['source']}); "
                                 "its adjusted figure also removes amortization expense, which recurs, so no filing publishes the year "
                                 "excluding only one-offs; a loss has no P/E, so the year is excluded as the latest year and then a gap "
                                 "(the NKE FY2018, BMY FY2015, MU and AMD rule)"))
    else:
        # the AAPL FY2002 test and its mirror on the year's listed one-offs, every line of the twelve-month reconciliation summed but
        # the amortization expense, which recurs (as decided for FY2011 in BSX 2010-2013); after-tax column
        ni, lines, adj_eps, hdr_line = year_recon(p, fy, e12[0])
        items = [(n, v) for n, v in lines if n != "Amortization expense"]
        assert len(items) == len(lines) - 1, fy
        net_items = sum(v for _, v in items)
        without = ni + net_items
        dep = net_items > ni                               # the AAPL FY2002 test: one-off charges larger than the year's net income
        mir = -net_items > without                         # its mirror: one-off benefits larger than the income without them
        amort = dict(lines)["Amortization expense"]
        rec = {"net_income_m": ni, "items_m": dict(items), "net_items_m": net_items, "amortization_m": amort, "adjusted": adj_eps}
        if dep:
            rec["reading"] = ("summed: the one-off lines (every reconciliation line but the amortization expense, after tax) net to a "
                              "charge larger than the year's net income, so reported EPS is under half the year's EPS without them (the "
                              "AAPL FY2002 test): distorted, and no filing publishes the year excluding only them")
            why_d = (f"its listed one-offs (every reconciliation line but the amortization expense, which recurs) net ${net_items:,.0f}M "
                     f"after tax against ${ni:,.0f}M of net income (the AAPL FY2002 test)")
        elif mir:
            rec["reading"] = ("summed: the one-off lines (every reconciliation line but the amortization expense, after tax) net to a "
                              f"benefit (${-net_items:,.0f}M) larger than the year's net income without them (${without:,.0f}M), so "
                              "reported EPS is over twice the year's EPS without them (the mirror of the AAPL FY2002 test): distorted, "
                              "and no filing publishes the year excluding only them")
            why_d = (f"its listed one-offs (every reconciliation line but the amortization expense, which recurs) net a ${-net_items:,.0f}M "
                     f"benefit after tax against ${without:,.0f}M of net income without them (the mirror of the AAPL FY2002 test)")
        else:
            rec["reading"] = ("summed: the one-off lines (every reconciliation line but the amortization expense, after tax) net to "
                              + (f"a ${net_items:,.0f}M charge, under the year's ${ni:,.0f}M net income" if net_items >= 0 else
                                 f"a ${-net_items:,.0f}M benefit, under the year's ${without:,.0f}M net income without them")
                              + ": neither the AAPL FY2002 test nor its mirror is met, so the year is kept at GAAP")
        if dep or mir:
            fa.update(eps_normalized=None, one_off_test=rec,
                      normalization_note=(f"FY{fy % 100:02d} is excluded (distorted: GAAP ${e12[0]:.2f} in the {pr['quarter']} release, "
                                          f"{why_d})."),
                      excluded_note=(f"distorted: GAAP ${e12[0]:.2f} a diluted share for the year in the {pr['quarter']} release "
                                     f"({pr['source']}), {why_d}; the adjusted ${adj_eps:.2f} also removes amortization expense, so no "
                                     "filing publishes the year excluding only one-offs; it is excluded as the latest year and then a gap "
                                     "(the NKE FY2018 and BSX rule)"))
        else:
            fa.update(eps_normalized=e12[0], eps_basis="GAAP", one_off_test=rec,
                      normalization_note=(f"FY{fy % 100:02d} is GAAP ${e12[0]:.2f} (the {pr['quarter']} release; its listed one-offs, "
                                          f"summed, net a ${-net_items:,.0f}M benefit against ${without:,.0f}M of net income without "
                                          "them: kept)."))
        REC[fy] = rec
    pr["fy_actual"] = fa

# ── each Q4 print against its 10-K's quarterly results (the FY2020 10-K restates Q4 2020; the others equal, asserted) ──
Q10K = {}
for fy in TENK:
    pq = P10K[fy]
    lsk = text(pq).split("\n")
    qi = next(i for i, l in enumerate(lsk) if l.strip() == "QUARTERLY RESULTS OF OPERATIONS")
    qb = lsk[qi:qi + 16]
    yi = next(i for i, l in enumerate(qb) if l.strip() == str(fy))
    qs = nums(quote(pq, next(l for l in qb[yi:] if l.startswith("Net sales |"))))
    qe = nums(quote(pq, next(l for l in qb[yi:] if re.match(EPS_RX + r" \|", l))))
    Q10K[fy] = (qs, qe)
    pr = next(x for x in PRINTS if x["quarter"] == f"Q4 {fy}")
    assert qs[3] == pr["raw"]["rev_m"], fy
    for qq in range(1, 4):               # the 10-K's Q1-Q3 equal the releases' (or the 10-Qs')
        p3 = next(x for x in PRINTS if x["quarter"] == f"Q{qq} {fy}") if fy >= 2018 else None
        if p3:
            assert qs[qq - 1] == p3["raw"]["rev_m"], (fy, qq)
            assert qe[qq - 1] == (TENQ_DIFF[p3["quarter"]][3] if p3["quarter"] in TENQ_DIFF else p3["eps_q"]), (fy, qq, qe)
    if fy != 2020:
        assert qe[3] == pr["eps_q"], (fy, qe, pr["eps_q"])
    else:
        assert qe[3] != pr["eps_q"], fy

# the FY2020 10-K restates the Q4 2020 print (no explanation in either filing): pre-tax income is the 10-K's year less the release's
# nine months, EPS the 10-K's quarterly results; the year stays a loss
q4p = next(x for x in PRINTS if x["quarter"] == "Q4 2020")
st20 = first_row(P10K[2020], PRE_RX, 3)                 # the FY2020 10-K's statement of operations: the year
nine = round(q4p["fy_actual"]["pretax_margin"] / 100 * q4p["fy_actual"]["revenue_usd_b"] * 1000 - q4p["raw"]["pretax_m"])
pre_u = st20[0] - nine
tm_u = pre_u / q4p["raw"]["rev_m"] * 100
tm0 = q4p["raw"]["pretax_prior_m"] / q4p["raw"]["rev_prior_m"] * 100
q4p["restated"] = [{"published": SOURCES[TENK_ID[2020]]["published"], "source": TENK_ID[2020], "pretax_m": pre_u, "eps_q": Q10K[2020][1][3],
                    "pretax_margin": round(tm_u, 2), "pretax_margin_bp": round((tm_u - tm0) * 100, 1),
                    "note": f"restated by the FY2020 10-K: income before income taxes ${q4p['raw']['pretax_m']:,.0f}M to ${pre_u:,.0f}M (the "
                            f"year's $({-st20[0]:,.0f})M less the release's nine months), GAAP EPS {m_(q4p['eps_q'])} to "
                            f"{m_(Q10K[2020][1][3])} (the 10-K's quarterly results); net sales unchanged; neither filing explains the change"}]

# ── 10-Q restatements (the 2010-2013 encoding): a 10-Q whose pre-tax income or EPS differs from its release ──
for q, (acc, p, pl0, el0) in TENQ_DIFF.items():
    pr = next(x for x in PRINTS if x["quarter"] == q)
    sid, _ = source(acc, "tenq", "10-Q__*.rows.txt", f"Boston Scientific {q} 10-Q",
                    "the quarter's statement of operations, which differs from the release (pre-tax income and EPS)")
    tmq = pl0 / pr["raw"]["rev_m"] * 100
    tmq0 = pr["raw"]["pretax_prior_m"] / pr["raw"]["rev_prior_m"] * 100
    pr["restated"] = [{"published": SOURCES[sid]["published"], "source": sid, "pretax_m": pl0, "eps_q": el0,
                       "pretax_margin": round(tmq, 2), "pretax_margin_bp": round((tmq - tmq0) * 100, 1),
                       "note": f"restated by the {q} 10-Q: income before income taxes ${pr['raw']['pretax_m']:,.0f}M to ${pl0:,.0f}M, "
                               f"GAAP EPS {m_(pr['eps_q'])} to {m_(el0)}; net sales unchanged; neither filing explains the change"}]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. The quarter just ended and its guide: preliminary sales 8-Ks (Item 2.02) and the 2020 withdrawal (the TMO and AMD rule)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
Q_UPDATES = []
PRELIM = [  # accession, quarter, sentence regex, kind
    ("0000885725-18-000003", "Q4 2017", r"Boston Scientific Corporation \(NYSE: BSX\) generated sales, based upon preliminary unaudited "
                                        r"financial information, of approximately \$2\.41 billion during the fourth quarter ended December "
                                        r"31, 2017\. This represents growth of approximately 9\.9 percent on a reported basis, approximately "
                                        r"8\.1 percent on an operational basis(?:[^.]|\.(?=\d))*\."),
    ("0000885725-19-000003", "Q4 2018", r"Boston Scientific Corporation \(NYSE: BSX\) generated sales, based upon preliminary unaudited "
                                        r"financial information, of approximately \$2\.56 billion during the fourth quarter of 2018\. This "
                                        r"represents growth of approximately 6\.3 percent on a reported basis, approximately 8\.2 percent on "
                                        r"an operational1 basis(?:[^.]|\.(?=\d))*\."),
    ("0000885725-20-000003", "Q4 2019", r"Boston Scientific Corporation \(NYSE: BSX\) generated sales, based upon preliminary unaudited "
                                        r"financial information, of approximately \$2\.90 billion during the fourth quarter of 2019\. This "
                                        r"represents growth of approximately 13\.4 percent on a reported basis, compared to the company's "
                                        r"guidance range of 13 to 15 percent; approximately 14\.1 percent on an operational1 basis(?:[^.]|\.(?=\d))*\."),
    ("0000885725-21-000002", "Q4 2020", r"Boston Scientific Corporation \(NYSE: BSX\) generated net sales, based upon preliminary unaudited "
                                        r"financial information, of approximately \$2\.71 billion during the fourth quarter of 2020\. This "
                                        r"represents a decline of approximately \(6\.8\) percent on a reported basis, approximately \(8\.3\) "
                                        r"percent on an operational1 basis(?:[^.]|\.(?=\d))*\."),
]
for acc, q, rx in PRELIM:
    sid, p = source(acc, "eightk", "EX-99.1__*.rows.txt", f"Boston Scientific 8-K of {ALLROWS[acc][0]} (Item 2.02: preliminary "
                    f"unaudited {q} sales)", f"an estimate of {q} net sales and their growth, the quarter just ended")
    pub, filed, when = dated(acc)
    assert when == "before", (acc, filed)
    s = sent(p, rx)
    m = re.search(r"approximately (\(?[\d.]+\)?) percent on an operational1? basis", s)
    op = num(m.group(1))
    Q_UPDATES.append({"published": pub, "source": sid, "quarter": q, "kind": "estimate", "lc_point": op,
                      "doc": f"8-K of {ALLROWS[acc][0]}", "quote": s,
                      "basis": "stated as growth on an operational basis (excludes the impact of changes in foreign currency exchange "
                               "rates)"})
# the 8-K of 2020-03-30 withdraws the Q1 and full year 2020 guidance; the 8-K of 2020-04-02 estimates Q1 2020 revenue growth
sid_w, pw = source("0000885725-20-000014", "eightk", "8-K__*.rows.txt", "Boston Scientific 8-K of 2020-03-30 (Item 2.02: guidance "
                   "withdrawn)", "the first quarter and full year 2020 guidance withdrawn (COVID-19)")
wq = sent(pw, r"Boston Scientific Corporation \(the “Company”\) is withdrawing its guidance for the first quarter and full year 2020 "
              r"previously issued on February 5, 2020\.")
Q_UPDATES.append({"published": SOURCES[sid_w]["published"], "source": sid_w, "quarter": "Q1 2020", "kind": "withdrawn",
                  "doc": "8-K of 2020-03-30", "quote": wq})
GUIDES.append({"fy": 2020, "published": SOURCES[sid_w]["published"], "source": sid_w, "doc": "8-K of 2020-03-30", "withdrawn": True,
               "quote": f"'{wq}'"})
sid_a, pa = source("0000885725-20-000017", "eightk", "EX-99.1__*.rows.txt", "Boston Scientific 8-K of 2020-04-02 (Items 2.02 and 7.01: "
                   "COVID-19 update)", "a preliminary estimate of Q1 2020 revenue growth, the quarter just ended")
aq = sent(pa, r"Subsequently, the company now expects first quarter 2020 revenue growth on a GAAP basis to be approximately flat to up "
              r"slightly versus the prior year period, and an organic\* revenue decline of approximately two to three percent\.")
Q_UPDATES.append({"published": SOURCES[sid_a]["published"], "source": sid_a, "quarter": "Q1 2020", "kind": "estimate", "rep_point": 0.0,
                  "doc": "8-K of 2020-04-02", "quote": aq,
                  "basis": "stated on a GAAP (reported) basis as 'approximately flat to up slightly': flat is 0 (the 'up slightly' words "
                           "give no number); no operational figure is stated, the organic decline unused"})
assert all("before the open" in SOURCES[x["source"]]["filed"] for x in Q_UPDATES)
GUIDES.sort(key=lambda g: g["published"])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. The 8-Ks that add nothing to a guided number (words only), and the 2020 repurchase program
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
WORDS_8K = [  # (accession, document, title, sentence regex, guide year whose words they are, or None)
    ("0000885725-18-000017", "EX-99.1", "8-K of 2018-03-22 (the NxThera agreement)",
     r"The acquisition of NxThera is expected to be immaterial to Boston Scientific adjusted earnings per share \(EPS\) through 2020 and "
     r"accretive thereafter\.", None),
    ("0000885725-18-000023", "8-K", "8-K of 2018-05-31 (the IRS transfer pricing settlement final)",
     r"On May 24, 2018, the final condition contained in the Stipulations of Settled Issues was satisfied[^.]*\.", None),
    ("0000885725-18-000038", "EX-99.1", "8-K of 2018-09-11 (the Augmenix agreement)",
     r"The transaction is expected to be immaterial to adjusted earnings per share in 2018 and 2019, accretive in 2020 and increasingly "
     r"accretive thereafter\.", None),
    ("0001104659-18-074790", "EX-99.1", "8-K of 2018-12-27 (the Millipede option exercised)",
     r"On an adjusted basis, the transaction is expected to be dilutive to earnings per share \(EPS\) for each of the next several years; "
     r"however, all dilutive impact is expected to be absorbed via internal trade-offs, resulting in no net adjusted EPS impact\.", None),
    ("0000885725-19-000019", "8-K", "8-K of 2019-04-17 (Item 7.01: the FDA order on transvaginal mesh)",
     r"As a result, Boston Scientific anticipates an approximate \$25 million negative impact globally to 2019 full year revenue\.", 2019),
    ("0000885725-19-000026", "8-K", "8-K of 2019-05-09 (the Vertiflex agreement)",
     r"The transaction is expected to be immaterial to adjusted earnings per share in 2019 and 2020, and accretive thereafter\.", None),
    ("0000947871-19-000602", "EX-99.2", "8-K of 2019-08-19 (the BTG acquisition completed)",
     r"The transaction is expected to be immaterial to adjusted earnings per share in 2019 as a result of the BTG transaction closing "
     r"later than originally anticipated[^.]*\.", None),
    ("0000947871-19-000866", "8-K", "8-K of 2019-11-26 (the royalty sale to OMERS)",
     r"Additionally, the transaction does not impact Boston Scientific’s financial guidance for 2019 as the royalty business was deemed "
     r"a passive business and accounted for as an asset on Boston Scientific’s balance sheet\.", 2019),
    ("0000885725-20-000046", "8-K", "8-K of 2020-11-18 (Item 2.05: the LOTUS platform retired)",
     r"The Company estimates the decision will result in total pre-tax charges of approximately \$225 million to \$300 million[^.]*\.",
     None),
    ("0000885725-20-000051", "8-K", "8-K of 2020-12-01 (Item 2.05: the specialty pharmaceuticals sale)",
     r"Boston Scientific Corporation \(the “Company”\) expects to record an estimated \$200 million pre-tax GAAP loss during the fourth "
     r"quarter of 2020\.", None),
    ("0000885725-21-000004", "EX-99.1", "8-K of 2021-01-21 (the Preventice agreement)",
     r"The acquisition is projected to close by mid-2021, subject to customary closing conditions, and to be immaterial to adjusted "
     r"earnings per share in 2021, accretive by at least one cent in 2022, and increasingly accretive thereafter\.", None),
    ("0001104659-21-031097", "EX-99.1", "8-K of 2021-03-03 (the Lumenis surgical business agreement)",
     r"The impact to adjusted earnings per share is expected to be immaterial in 2021, approximately two cents accretive in 2022 and "
     r"increasingly accretive thereafter\.", None),
    ("0000885725-21-000024", "EX-99.1", "8-K of 2021-06-24 (the Farapulse option exercised)",
     r"On an adjusted basis, the transaction is expected to be slightly dilutive to adjusted earnings per share \(EPS\) in 2021 and 2022, "
     r"which Boston Scientific expects to offset via internal cost efficiencies and trade-offs\.", None),
    ("0000885725-21-000043", "EX-99.1", "8-K of 2021-09-21 (the Devoro Medical agreement)",
     r"On an adjusted basis, the transaction is expected to be slightly dilutive to earnings per share \(EPS\) in 2021, which Boston "
     r"Scientific expects to offset via internal cost efficiencies and trade-offs\.", None),
    ("0000885725-21-000045", "8-K", "8-K of 2021-10-06 (the Baylis Medical agreement)",
     r"On an adjusted basis, the transaction is expected to be approximately one cent accretive to adjusted earnings per share \(EPS\) in "
     r"2022 and increasingly accretive thereafter\.", None),
]
NOTHING = {}
for acc, doc, title, rx, gfy in WORDS_8K:
    sid, p = source(acc, "eightk", f"{doc}__*.rows.txt", f"Boston Scientific {title}", "words only: no guided number changes")
    m = re.search(rx, norm(text(p)))
    assert m, sid
    NOTHING[sid] = {"source": sid, "quote": quote(p, m.group(0))}
    if gfy:     # words on the year's guide, no number: the last numeric range stands (the builder quotes them)
        NOTHING[sid].update(guide_fy=gfy, published=SOURCES[sid]["published"], doc=title.split(" (")[0])

sid_b, pb = source("0000885725-20-000053", "eightk", "8-K__*.rows.txt", "Boston Scientific 8-K of 2020-12-14 (Item 8.01: the stock "
                   "repurchase program)", "the $1.0 billion share repurchase program (text only)")
bq = sent(pb, r"On December 14, 2020, the Board of Directors of Boston Scientific Corporation \(the “Company”\) approved a new stock "
              r"repurchase program authorizing the Company to repurchase up to \$1\.0 billion of Common Stock, par value \$0\.01 per "
              r"share \(“Common Stock”\)\.")
BUYBACK = [{"published": SOURCES[sid_b]["published"], "source": sid_b,
            "text": f"the $1.0 billion share repurchase program of 2020-12-14 ('{bq}')"}]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. History vintages: the FY2017-FY2020 10-Ks (each year from the latest 10-K that reports it, the ten fiscal years to the latest)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(fy):
    """Item 6: net sales, income before income taxes, diluted EPS, newest first (no share count in Item 6)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.strip() == "FIVE-YEAR SELECTED FINANCIAL DATA")
    blk = ls[i:i + 40]
    hdr = next(l for l in blk if l.startswith("Year Ended December 31, |"))
    years = [int(x) for x in re.findall(r"20\d\d", hdr)]
    g = lambda rx: nums(quote(p, next(l for l in blk if re.match(rx, l))))
    out = {"years": years, "sales": g(r"Net sales \|"), "pretax": g(PRE_RX + r" \|"), "eps": g(r"Assuming dilution \|")}
    for k_, v in out.items():
        assert len(v) == 5, (fy, k_, v)
    assert years[0] == fy
    return out


FIVE = {fy: five_year(fy) for fy in TENK}


def stmt(fy):
    """The statement of operations' three years: net sales, cost of products sold, income before income taxes, income tax,
    diluted shares ($ millions)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) == 3 and ls[j + 1].startswith("Cost of products sold |"))
    sales, cos = nums(quote(p, ls[i])), nums(quote(p, ls[i + 1]))
    pre = nums(quote(p, next(l for l in ls[i:i + 30] if re.match(PRE_RX + r" \|", l))))
    tax = nums(quote(p, next(l for l in ls[i:i + 30] if re.match(r"Income tax (\(benefit\) expense|expense \(benefit\)) \|", l))))
    sh = nums(quote(p, next(l for l in ls[i:i + 45] if l.startswith("Assuming dilution |") and nums(l)[0] > 100)))
    return {fy - j: (sales[j], cos[j], pre[j], tax[j], sh[j]) for j in range(3)}


STMT = {fy: stmt(fy) for fy in TENK}


def geo10k(fy):
    """The segment note's net sales by geography: U.S. and the rest (this year and the year before). FY2017: United States, Japan and
    other countries; from FY2018: U.S., EMEA, APAC and LACA (Medical Devices), Specialty Pharmaceuticals outside both."""
    p = P10K[fy]
    ls = text(p).split("\n")
    if fy == 2017:
        i = next(j for j, l in enumerate(ls) if l.startswith("United States |") and len(nums(l)) == 3 and ls[j + 1].startswith("Japan |"))
        u = nums(quote(p, ls[i]))[:2]
        ja, ot = nums(quote(p, ls[i + 1]))[:2], nums(quote(p, ls[i + 2]))[:2]
        assert ls[i + 2].startswith("Other countries |")
        return u, [ja[0] + ot[0], ja[1] + ot[1]]
    i = next(j for j, l in enumerate(ls) if l.startswith("U.S. |") and len(nums(l)) == 3 and ls[j + 1].startswith("EMEA"))
    u = nums(quote(p, ls[i]))[:2]
    regs = [nums(quote(p, ls[i + k]))[:2] for k in (1, 2, 3)]
    assert ls[i + 2].startswith("APAC") and re.match(r"(LACA|Latin America)", ls[i + 3]), fy
    return u, [sum(r[j] for r in regs) for j in (0, 1)]


def cash_flow(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    k = [j for j, l in enumerate(ls) if re.match(r"Cash provided by (\(used for\) )?operating activities \|", l)][-1]    # the statement
    ocf = nums(quote(p, ls[k]))
    capex = nums(quote(p, next(l for l in ls[k:k + 10] if re.match(r"Purchases( of property, plant and equipment)?(, net of proceeds)? \|", l))))
    # (from the FY2017 10-K the cash flow statement ends with restricted cash included) Item 6's cash, cash equivalents and
    # marketable securities, the figure the MD&A's overview names as cash and cash equivalents
    cash = nums(quote(p, next(l for l in ls if l.startswith("Cash, cash equivalents and marketable securities |"))))
    return ocf[0], capex[0], cash[0]


DIV_ROWS = ("Endoscopy", "Urology and Pelvic Health", "Cardiac Rhythm Management", "Electrophysiology", "Neuromodulation",
            "Interventional Cardiology", "Peripheral Interventions", "Specialty Pharmaceuticals")


def divisions(fy):
    """The MD&A's net sales by business table (the first one with three years): the businesses that add to net sales."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if re.match(r"Interventional Cardiology \|", l) and len(nums(l)) >= 3)
    blk = ls[max(0, i - 12):i + 12]
    out = []
    for name in DIV_ROWS:
        l = next((l for l in blk if re.match(name + r" \|", l)), None)
        if l is None:
            continue
        v = cells(quote(p, l))
        out.append((l.split(" |")[0], v[0], v[1]))
    ww = nums(quote(p, next(l for l in blk if re.match(r"(Worldwide|Net Sales|Net sales) \|", l))))
    assert abs(sum(v for _, v, _ in out) - ww[0]) < 4 and abs(sum(v for _, _, v in out) - ww[1]) < 4, (fy, out, ww)   # rounding
    return [(n, a, b) for n, a, b in out if a > 0]


WHY_PAT = (r"Boston Scientific Corporation is a global developer, manufacturer and marketer of medical devices that are used in a "
           r"broad range of interventional medical specialties\.")
DIV_PAT = {2017: r"We did not pay a cash dividend in 2017, 2016 or 2015 and currently we do not intend to pay cash dividends\.",
           2018: r"We did not pay a cash dividend in 2018, 2017 or 2016 and currently we do not intend to pay cash dividends\.",
           2019: r"We did not pay a cash dividend in 2019, 2018 or 2017 and currently we do not intend to pay cash dividends\.",
           2020: r"We did not pay a cash dividend in 2020, 2019 or 2018 on our common stock and currently we do not intend to pay cash "
                 r"dividends on our common stock\."}
BUY_PAT = {2017: (r"We did not repurchase any shares of our common stock during 2017, 2016 or 2015\.",
                  r"As of December 31, 2017, we had approximately \$535 million remaining available under the 2013 share repurchase "
                  r"program\."),
           2018: (r"We did not repurchase any shares of our common stock during 2018, 2017 or 2016\.",
                  r"As of December 31, 2018, we had approximately \$535 million remaining available under the 2013 share repurchase "
                  r"program\."),
           2019: (r"We did not repurchase any shares of our common stock during 2019, 2018 or 2017\.",
                  r"We made no share repurchases in 2019, 2018 or 2017 and as of December 31, 2019, we had approximately \$535 million "
                  r"remaining available under the 2013 share repurchase program \."),
           2020: (r"During the fourth quarter of 2020, we repurchased approximately \$535 million of our common stock under the 2013 share "
                  r"repurchase program, which represented the full amount remaining under that authorization\.",
                  r"As of December 31, 2020, we had the full amount remaining available under the 2020 share repurchase program\.")}
CLOUD_PAT = (r"In August 2018, the FASB issued ASC Update No\. 2018-15, Intangibles – Goodwill and Other – Internal-Use Software \(Subtopic "
             r"350-40\): Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service "
             r"Contract\.")
VPREV = BASE["history_vintages"][-1]


def excl_note(y, fy):
    """The vintage's reason for an excluded year of 2017-2020."""
    r = next(p for p in PRINTS if p["quarter"] == f"Q4 {y}")
    e = FIVE[fy]["eps"][FIVE[fy]["years"].index(y)]
    if e < 0:
        return (f"a loss: $({-e:.2f}) a diluted share (the Q4 {y} release" + (f" printed $({-r['fy_actual']['eps_gaap']:.2f})"
                if r["fy_actual"]["eps_gaap"] != e else "") + f", then the FY{fy} 10-K); the adjusted figure removes amortization "
                "expense, which recurs, so no filing publishes the year excluding only one-offs; a loss has no P/E, so the year is "
                "excluded as the latest year and then a gap")
    t = r["fy_actual"]["one_off_test"]
    assert e == r["fy_actual"]["eps_gaap"], (y, fy)
    if t["net_items_m"] > 0:
        what = (f"its listed one-offs (every reconciliation line but the amortization expense, which recurs) net ${t['net_items_m']:,.0f}M "
                f"after tax against ${t['net_income_m']:,.0f}M of net income (the AAPL FY2002 test)")
    else:
        what = (f"its listed one-offs (every reconciliation line but the amortization expense, which recurs) net a "
                f"${-t['net_items_m']:,.0f}M benefit after tax against ${t['net_income_m'] + t['net_items_m']:,.0f}M of net income without "
                "them (the mirror of the AAPL FY2002 test)")
    return (f"distorted: GAAP ${e:.2f} a diluted share (the Q4 {y} release, then the FY{fy} 10-K), {what}; the adjusted "
            f"${t['adjusted']:.2f} also removes amortization expense, so no filing publishes the year excluding only one-offs; excluded "
            "as the latest year and then a gap")


for y, q, s in ((2017, "Q4 2017", r"The company reported GAAP earnings of \$0\.08 per share, compared to \$0\.25 in the prior year period "
                                  r"and delivered full year adjusted earnings per share of \$1\.26, compared to \$1\.11 in 2016\."),
                (2019, "Q4 2019", r"Reported GAAP earnings include net litigation charges of \$169 million, or \$0\.12 per share, primarily "
                                  r"related to the previously disclosed Channel Medsystems, Inc\. matter, and a net income tax benefit of "
                                  r"\$4\.102 billion, or \$2\.90 per share, explained in the Use of Non-GAAP Financial Measures section "
                                  r"below\.")):
    sent(PREL[q], s)
EXCLUDED_Y = (2017, 2019, 2020)
KEPT_Y = (2018,)


def theme_reads(fy, p):
    """Each live theme of 2018-2021 read on the 10-K's own words (text only: none is in scope for a medical device maker)."""
    t = norm(text(p))
    find = lambda rx: re.findall(r"[^.]*" + rx + r"[^.]*\.", t, re.I)
    ec, st = find(r"\be-?commerce\b"), find(r"\bstreaming\b")
    cl = find(r"\b(?:climate change|greenhouse gas)")
    ev = find(r"\belectric(?:al)? vehicles?\b")
    cr = find(r"\b(?:crypto(?:currenc(?:y|ies))?|bitcoin|blockchain|digital currenc(?:y|ies))\b")
    assert not ec and not st and not ev and not cr, (fy, ec[:1], st[:1], ev[:1], cr[:1])
    cg = re.findall(r"[^.]*\bcrypto\w*[^.]*\.", t, re.I)
    return {"ECOMMERCE": "no e-commerce words", "STREAMING": "no streaming words",
            "ENERGY_TRANSITION": ("no oil, gas or coal reserves or refining of its own; " +
                                  ("no climate change or greenhouse gas words" if not cl else
                                   f"'{quote(p, cl[0].strip())}' (the company's own operations, not reserves)")),
            "EV": "no electric vehicle words: a medical device maker makes no powertrains, auto parts or fuel",
            "CRYPTO": ("no crypto, digital currency or blockchain words" +
                       (" (its only word beginning 'crypto' is 'cryptogenic', a stroke of unknown cause, in a product description)"
                        if cg else ""))}


def vintage(fy):
    p = P10K[fy]
    prev = VINT[-1] if VINT else VPREV
    first = fy - 9                                       # the ten fiscal years to the latest one
    five = FIVE[fy]
    keep = lambda d: {k: v for k, v in d.items() if int(k) >= first}
    eps_g, rev, shares = keep(prev["eps_gaap"]), keep(prev["revenue_usd_b"]), keep(prev["diluted_shares_m"])
    eps_src, rev_src, sh_src = keep(prev["eps_sources"]), keep(prev["revenue_sources"]), keep(prev["shares_sources"])
    for j, y in enumerate(five["years"]):
        eps_g[str(y)], rev[str(y)] = five["eps"][j], round(five["sales"][j] / 1000, 3)
        rev_src[str(y)] = TENK_ID[fy]
        if str(y) not in prev["eps_normalized"]:
            eps_src[str(y)] = TENK_ID[fy]
        assert str(y) not in prev["eps_gaap"] or prev["eps_gaap"][str(y)] == five["eps"][j], (fy, y, "a restated EPS")
        assert str(y) not in prev["revenue_usd_b"] or prev["revenue_usd_b"][str(y)] == round(five["sales"][j] / 1000, 3), (fy, y)
    for y, r in STMT[fy].items():
        shares[str(y)], sh_src[str(y)] = r[4], TENK_ID[fy]
        assert round(r[0] / 1000, 3) == rev[str(y)] and abs(r[2] - five["pretax"][five["years"].index(y)]) < 0.5, (fy, y)
    eps_n, basis = keep(prev["eps_normalized"]), keep(prev["eps_basis"])
    eps_pub = keep(prev["eps_published"])
    for y in KEPT_Y:
        if y <= fy:
            e = five["eps"][five["years"].index(y)]
            assert e == next(p_ for p_ in PRINTS if p_["quarter"] == f"Q4 {y}")["fy_actual"]["eps_normalized"], (fy, y)
            eps_n[str(y)], basis[str(y)] = e, "GAAP"
            eps_pub.setdefault(str(y), next(p_ for p_ in PRINTS if p_["quarter"] == f"Q4 {y}")["published"])
            eps_src[str(y)] = TENK_ID[fy]
    excl = keep(prev["eps_excluded"])
    for y in EXCLUDED_Y:
        if y <= fy:
            excl[str(y)] = excl_note(y, fy)
    for y in excl:
        assert str(y) not in eps_n, (fy, y)
    st = STMT[fy][fy]
    ocf, capex, cash = cash_flow(fy)
    grp = divisions(fy)
    u, it = geo10k(fy)
    why_m = re.search(WHY_PAT, norm(text(p)))
    assert why_m
    dv = re.search(DIV_PAT[fy], norm(text(p)))
    assert dv, fy
    assert not re.search(r"cyclical", text(p), re.I), (fy, "a 10-K that calls the business cyclical")
    clouds = re.findall(r"[^.]*\bcloud[^.]*", norm(text(p)), re.I)
    if not clouds:
        cloud_note = f"the FY{fy} 10-K contains no cloud words"
    else:          # the word only in an accounting standard's title (implementation costs in a cloud computing arrangement)
        assert all("cloud computing arrangement" in c.lower() for c in clouds), (fy, clouds)
        cq = sent(p, CLOUD_PAT)
        cloud_note = (f"the FY{fy} 10-K's only cloud words are an accounting standard's title ('{cq.strip()}'), the accounting for "
                      "a customer's implementation costs in a cloud computing arrangement: no Boston Scientific 10-K names cloud "
                      "computing as its market or a competitor")
    b1, b2 = (sent(p, x) for x in BUY_PAT[fy])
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
        "shares_note": "weighted average shares outstanding assuming dilution, millions (the statement of operations; Item 6 prints none)",
        "pe_window_start": f"{first}-01-01",
        "normalization": (f"diluted EPS GAAP from 2006, {kept} kept (each year's listed one-offs, summed, under the AAPL FY2002 test and "
                          f"its mirror); the ten fiscal years to the latest one, so {first - 1} leaves the history; "
                          + " ".join(f"FY{int(y) % 100:02d} is excluded (" + ("distorted by its listed one-offs, with no figure "
                                     "excluding only them)." if excl[y].startswith("distorted") else "a loss with no figure excluding "
                                     "only one-offs).") for y in sorted(excl))),
        "adj_quotes": keep(VPREV["adj_quotes"]),
        "special_charges_quotes": VPREV["special_charges_quotes"],
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st[2] / st[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} {'loss' if st[2] < 0 else 'income'} before income taxes ${st[2]:,.0f}M / net "
                                      f"sales ${st[0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_gross_margin": round((st[0] - st[1]) / st[0] * 100, 2),
        "prev_fy_sales_growth": pct(st[0], STMT[fy][fy - 1][0]),
        "prev_fy_us_pct": pct(u[0], u[1]), "prev_fy_intl_pct": pct(it[0], it[1]),
        "tax_rate": round(st[3] / st[2], 4),
        "tax_note": f"FY{fy % 100:02d} income tax ${st[3]:,.0f}M on {'a pre-tax loss of ' if st[2] < 0 else 'pre-tax income of '}"
                    f"${abs(st[2]):,.0f}M (FY{fy} 10-K, as reported)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"cash provided by operating activities ${ocf:,.0f}M less purchases of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash, cash equivalents and marketable securities ${cash:,.0f}M at December 31 (Item 6)",
        "dividend_annual": 0.0,
        "dividend_note": f"no dividend on the common stock ('{quote(p, dv.group(0))}', FY{fy} 10-K)",
        "cash_return_text": f"no dividend; '{b1}' '{b2}' (FY{fy} 10-K)",
        "groups": [[n, round(v_ / 1000, 3), pct(v_, v0) if v0 else None] for n, v_, v0 in sorted(grp, key=lambda x: -x[1])],
        "groups_basis": f"FY{fy % 100:02d} net sales by business (FY{fy} 10-K, MD&A)",
        "geo_basis": ("U.S. and the rest of net sales from the segment note's net sales by geography" if fy == 2017 else
                      "U.S. and EMEA, APAC and Latin America and Canada from the net sales by region" +
                      (" (Specialty Pharmaceuticals outside both)" if fy >= 2019 else "")),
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
# 7. Assemble: the base unchanged, the 2018-2021 facts appended
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
FACTS["_doc_2018_2021"] = ("2018-2021 appended by retro/generators/bsx/gen_bsx_1821.py from the FY2017-FY2020 10-Ks, the Q4 2017 to "
                           "Q3 2021 earnings releases, the preliminary sales 8-Ks, the 2020 withdrawal, the 8-Ks of the range and the "
                           "FY2020 10-K's restatement of the Q4 2020 print (retro/README.md, 'BSX 2018-2021').")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINT
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["adds_nothing"] = {**BASE["adds_nothing"], **NOTHING}
FACTS["buyback_programs"] = BASE["buyback_programs"] + BUYBACK
FACTS["q_updates"] = Q_UPDATES
for k in ("history_vintages", "prints", "guides", "buyback_programs"):
    assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
assert all(FACTS[k] == BASE0[k] for k in BASE0 if k not in ("sources", "history_vintages", "prints", "guides", "adds_nothing",
                                                             "buyback_programs"))
assert all(FACTS["sources"][k] == v for k, v in BASE0["sources"].items())

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_bsx_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("BSX.json reproduced byte for byte" if same else "BSX.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_bsx_1821.json')}")
