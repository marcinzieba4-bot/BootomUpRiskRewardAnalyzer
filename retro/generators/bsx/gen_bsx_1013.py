#!/usr/bin/env python3
"""
Extend retro/facts/BSX.json (Boston Scientific Corporation, NYSE: BSX, CIK 885725) with 2010-2013: the facts public from 2010-01-01
to 2013-12-31, from Boston Scientific's own filings.

    python3 -I retro/generators/bsx/gen_bsx.py FILINGS_DIR            # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/bsx/gen_bsx_1013.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_bsx_1013.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 885725 DIR
    python3 retro/tools/edgar.py fetch 885725 DIR --from 2009-12-01 --to 2014-02-28 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    (plus the three fetches gen_bsx.py names, for the base)
The base is retro/facts/BSX.json as gen_bsx.py writes it (the 2008-2009 sheet): every earlier source, vintage, print, guide and the
rule-T block are asserted unchanged, and this script only appends. As in gen_bsx.py, every raw figure is read from its own labelled
row (a release's three-month statement of operations and worldwide sales table, a 10-Q's statement of operations, a 10-K's five-year
selected data, statement of operations, net sales tables and cash flow statement), every rate is computed, every quoted sentence is
asserted word for word in its own filing, and DIR/checklist_bsx_1013.json is written for retro/tools/verbatim.py. Each source's date
comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET,
that day, public before the open; during the session, that day. Only filings accepted on or before 2013-12-31 are read (the Q4 2013
release of 2014-02-04 and the FY2013 10-K are left for the next range). --check compares the output with the committed fact sheet
(which must then hold the 2010-2013 facts already: the base is cut back to 2009 first). The later ranges append the same way
(gen_bsx_1417.py and on).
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
CUT = "2013-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("BSX")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2010-2013 facts: cut it back to the 2008-2009 base (everything published before 2010)
    BASE = {k: v for k, v in BASE.items() if k not in ("_doc_2010_2013", "buyback_programs")}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 31}
    for k in ("history_vintages", "prints", "guides"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2010-01-01"]
    BASE["adds_nothing"] = {k: v for k, v in BASE["adds_nothing"].items() if int(k[2:]) <= 31}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2010-01-01" for k in ("history_vintages", "prints", "guides") for x in BASE[k])
assert len(BASE["sources"]) == 31 and BASE["history_vintages"][-1]["fy_label"] == "FY08"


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


def nums(r):
    """The numbers of a converted row's cells after the label (a percent cell is skipped; stray HTML in a cell is dropped)."""
    out = []
    for c in r.split("|")[1:]:
        c = re.sub(r"<\s*/?\s*td>|&nb ?sp;", "", c).strip()
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?", c):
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


def pct_cells(r):
    """The percent cells of a worldwide sales row ('(5 | %)', '(12 | )%', '—%' rejoined): a list of floats."""
    s = r.replace("| %)", "%)").replace("| )%", ")%").replace("| ) %", ")%")
    out = []
    for c in s.split("|")[1:]:
        c = c.strip().replace(" ", "")
        m = re.fullmatch(r"\(?(\d+)\)?%", c) or re.fullmatch(r"\((\d+)%\)", c)
        if m:
            out.append(-float(m.group(1)) if "(" in c else float(m.group(1)))
        elif c in ("—%", "-%"):
            out.append(0.0)
    return out


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    doc = doc.replace(".rows.txt", ".htm") if doc.endswith(".rows.txt") and os.path.exists(p.replace(".rows.txt", ".htm")) else doc
    pub, filed, _ = dated(acc)
    assert int(sid[2:]) > 31 and sid not in BASE["sources"], sid
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
sent = lambda p, rx: quote(p, re.search(rx, norm(text(p))).group(0))      # a whole sentence found by its regex, quoted

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The 10-Ks: FY2009-FY2012 (the history vintages)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2009: ("0000950123-10-017254", "BX32"), 2010: ("0000950123-11-015112", "BX33"),
        2011: ("0000885725-12-000006", "BX34"), 2012: ("0000885725-13-000007", "BX35")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Boston Scientific FY{fy} 10-K",
                   "history vintage: five-year selected financial data, statement of operations, net sales by region and division, "
                   "cash flow statement, Items 1 and 5")
        for fy, (acc, sid) in TENK.items()}
TENK_ID = {fy: sid for fy, (_, sid) in TENK.items()}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases of Q4 2009 to Q3 2013 (8-K Item 2.02, exhibit 99.1)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id
    ("Q4 2009", "0001072613-10-000165", "BX36"), ("Q1 2010", "0001072613-10-000492", "BX37"),
    ("Q2 2010", "0001072613-10-000695", "BX38"), ("Q3 2010", "0001072613-10-000935", "BX39"),
    ("Q4 2010", "0000885725-11-000013", "BX40"), ("Q1 2011", "0000885725-11-000019", "BX41"),
    ("Q2 2011", "0000885725-11-000037", "BX42"), ("Q3 2011", "0000885725-11-000051", "BX43"),
    ("Q4 2011", "0000885725-12-000003", "BX44"), ("Q1 2012", "0000885725-12-000012", "BX45"),
    ("Q2 2012", "0000885725-12-000025", "BX46"), ("Q3 2012", "0000885725-12-000037", "BX47"),
    ("Q4 2012", "0000885725-13-000004", "BX48"), ("Q1 2013", "0000885725-13-000011", "BX49"),
    ("Q2 2013", "0000885725-13-000034", "BX50"), ("Q3 2013", "0000885725-13-000043", "BX51"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Boston Scientific {q} earnings release (8-K, Exhibit 99.1)",
                  "the quarter's statement of operations and worldwide sales table, the next quarter's and the fiscal year's guidance")
        for q, acc, sid in REL}
RID = {q: sid for q, _, sid in REL}
# the 10-Qs whose statement of operations differs from their release (each from its own date: the JPM and SCHW 'restated' encoding)
TENQ = {"Q1 2011": ("0000950123-11-045648", "BX52"), "Q2 2012": ("0000885725-12-000029", "BX53"),
        "Q3 2012": ("0000885725-12-000043", "BX54")}
P10Q = {q: source(sid, acc, "tenq", "10-Q__*.rows.txt", f"Boston Scientific {q} 10-Q",
                  "the quarter's statement of operations, which differs from the release's")
        for q, (acc, sid) in TENQ.items()}

# the base's quarterly net sales (the year-ago quarters of the 2010 guides), each from its own release
SALES_Q = {p["quarter"]: (p["raw"]["rev_m"], p["source"]) for p in BASE["prints"]}
QWORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def statement_q(p):
    """The release's three-month statement of operations: (current, year-ago) for net sales, cost of products sold, income
    before income taxes, diluted EPS and diluted shares ($ millions)."""
    g = lambda rx, big=None: first_row(p, rx, 2, None, big)[:2]
    sales = g(r"Net sales")
    cos = g(r"Cost of products sold")
    pre = g(r"(?:Income|\(Loss\) income|Loss|Income \(loss\)) before income taxes")
    eps = g(r"Net (?:income|\(loss\) income|loss|income \(loss\)) per common share\s*[-—]\s*assuming dilution")
    sh = g(r"Assuming dilution", 100)
    return sales, cos, pre, eps, sh


def regions(p, which=0):
    """The release's worldwide sales table (which=0 the quarter's, 1 the year's): U.S., international, divested businesses and
    worldwide net sales, and the worldwide rates as reported and on a constant currency basis. From the Q1 2013 release the table
    is by business unit only (no U.S. and international rows): None for those."""
    ls = text(p).split("\n")
    ks = [i for i, l in enumerate(ls) if l.strip() == "WORLDWIDE SALES"]
    if ks:
        blk = ls[ks[which]:ks[which] + 25]
        us_l = next(l for l in blk if re.match(r"United States \|", l))
        it_l = next(l for l in blk if re.match(r"In ?ternational \|", l))   # the Q4 2010 release: "In ternational"
        ww_l = next(l for l in blk if re.match(r"Worldwide \|", l))
        dv_l = next((l for l in blk if re.match(r"Divested [Bb]usinesses \|", l)), None)
        us, it, ww = nums(quote(p, us_l))[:2], nums(quote(p, it_l))[:2], nums(quote(p, ww_l))[:2]
        dv = nums(quote(p, dv_l))[:2] if dv_l else [0.0, 0.0]
        for j in range(2):
            assert abs(us[j] + it[j] + dv[j] - ww[j]) < 1.5, (p, us, it, dv, ww)
        cc = pct_cells(ww_l)
        assert len(cc) == 2, (p, ww_l)
        return us, it, dv, ww, cc, ww_l
    assert which == 0
    ww_l = next(l for l in ls if l.startswith("Worldwide Net Sales |") and len(pct_cells(l)) == 3)    # the 2013 layout
    ww = nums(quote(p, ww_l))[:2]
    cc = pct_cells(ww_l)
    return None, None, None, ww, [cc[0], cc[2]], ww_l


QNS = re.compile(r"The (?:Compa ?ny|company) estimates (?:net )?sales for the (first|second|third|fourth) quarter of (20\d\d),? "
                 r"(?:of between \$([\d.]+) billion and \$([\d.]+) billion|in a range of \$([\d.]+)(?: billion)? to \$([\d.]+) billion)"
                 r"[^.]*\.")
QEPS = re.compile(r"The (?:Compa ?ny|company) estimates (?:net income|earnings|results) on a GAAP basis (?:of between|in a range of)"
                  r"(?:[^.]|\.(?=\d))*?per share(?:[^.]|\.(?=\d))*\.")
FYNS = re.compile(r"The (?:Compa ?ny|company) (?:now )?estimates (?:net )?sales for the full year (20\d\d) (?:of between \$([\d.]+) billion "
                  r"and \$([\d.]+) billion|in a range of \$([\d.]+)(?: billion)? to \$([\d.]+) billion)[^.]*\.")
FYEPS = re.compile(r"The (?:Compa ?ny|company) (?:now )?estimates (?:(?:a )?net (?:income|loss)|earnings|losses|\(losses\) earnings) on a "
                   r"GAAP basis (?:of between|in a range of)(?:[^.]|\.(?=\d))*?per share(?:[^.]|\.(?=\d))*\.")
ADJ_FY = re.compile(r"Adjusted earnings, excluding (?:[^.]|\.(?=\d))*?(?:are estimated to range between|are estimated in a range of|"
                    r"to an estimated range of) \$([\d.]+) (?:and|to) \$([\d.]+) per share")


def eps_range(s):
    """A GAAP EPS range from its sentence, losses negative: '$0.37 and $0.49', 'a net loss ... of between $1.00 and $0.88',
    'losses ... $2.16 to $2.09', '($0.06) to $0.01', 'a loss of $0.03 and income of $0.02'."""
    s = s[:s.index("per share")]                 # the range itself (a comparison may follow: 'as compared to a net loss of $0.71')
    toks = re.findall(r"\(\$([\d.]+)\)|\$\(([\d.]+)\)|\$([\d.]+)", s)
    assert len(toks) == 2, s
    vals = []
    m = re.search(r"between a loss of \$([\d.]+) and income of \$([\d.]+)", s)
    if m:
        return [-float(m.group(1)), float(m.group(2))]
    loss = bool(re.search(r"net loss on a GAAP|estimates losses on a GAAP", s))
    for a, b, c in toks:
        vals.append(-float(a or b) if (a or b) else (-float(c) if loss else float(c)))
    assert vals[0] <= vals[1], s
    return vals


CALL = re.compile(r"conference call (?:today )?at (\d{1,2}:\d\d (?:a\.m\.|p\.m\.) \((?:ET|EDT)\)(?:,? \w+,? \w+ \d{1,2}| today)?)")
PRINTS, GUIDES, ADJ_TEXT = [], [], {}
for q, acc, sid in REL:
    p = PREL[q]
    pub, filed, when = dated(acc)
    t = norm(text(p))
    sales, cos, pre, eps, sh = statement_q(p)
    SALES_Q[q] = (sales[0], sid)
    us, it, dv, ww, cc, ww_l = regions(p)
    assert ww == sales, (q, ww, sales)
    # the next quarter's net sales and GAAP EPS guide
    mg = QNS.search(t)
    assert mg, q
    gq = f"Q{QWORD[mg.group(1)]} {mg.group(2)}"
    lo, hi = (mg.group(3), mg.group(4)) if mg.group(3) else (mg.group(5), mg.group(6))
    rest = t[mg.end():]
    me = QEPS.search(rest)
    nxt_fy = re.search(r"sales for the full year", rest)
    assert me and (nxt_fy is None or me.start() < nxt_fy.start()) and me.start() < 1500, q   # the quarter's GAAP EPS sentence follows its sales sentence
    qg = {"quarter": gq, "rev_usd_b": [float(lo), float(hi)], "eps_gaap": eps_range(me.group(0)),
          "quote": quote(p, mg.group(0)), "eps_quote": quote(p, me.group(0))}
    raw = {"rev_m": sales[0], "rev_prior_m": sales[1], "cos_m": cos[0], "cos_prior_m": cos[1], "pretax_m": pre[0],
           "pretax_prior_m": pre[1], "us_m": us and us[0], "us_prior_m": us and us[1], "intl_m": it and it[0],
           "intl_prior_m": it and it[1], "divested_m": dv and dv[0], "divested_prior_m": dv and dv[1], "diluted_shares_m": sh[0]}
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    call = CALL.search(t)
    assert call, q
    quote(p, call.group(0))
    rd = dt.date.fromisoformat(filed[:10])
    m_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": rd.strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; the release states its conference call at '{call.group(1)}', so it is public "
                          + (f"before the open of the next trading day {pub}" if when == "after" else f"before the open of {pub}"),
          "period_end": f"{q[-4:]}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[int(q[1])],
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct(sales[0], sales[1]),
          "us_pct": us and pct(us[0], us[1]), "intl_pct": it and pct(it[0], it[1]),
          "geo_note": (f"U.S. net sales ${us[0]:,.0f}M against ${us[1]:,.0f}M, international ${it[0]:,.0f}M against ${it[1]:,.0f}M"
                       + (f", divested businesses ${dv[0]:,.0f}M against ${dv[1]:,.0f}M outside both" if dv != [0.0, 0.0] else "")
                       + " (the release's worldwide sales table)") if us else
                      ("not reported: from the Q1 2013 release the worldwide sales table is by business unit (the company's global "
                       "business units from 2013-01-01), and no filing public on AS_OF splits the quarter's net sales into U.S. and "
                       "international (the U.S. and international tables cover CRM products and coronary stents only)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
          "lc_pct": cc[1], "lc_note": f"worldwide net sales {cc[0]:+.0f}% as reported, {cc[1]:+.0f}% on a constant currency basis "
                                      f"(the worldwide sales table: '{ww_l}')",
          "next_print": f"{gq} print", "q_guide": qg,
          "eps_note": f"GAAP diluted EPS {m_(eps[0])} against {m_(eps[1])}"}
    if eps[0] == 0 and "| (0.00) |" in next(l for l in text(p).split("\n") if "per common share - assuming dilution |" in l):
        pr["eps_q"] = 0.0          # printed '(0.00)' (the Q3 2013 release): a loss under half a cent
        pr["eps_note"] = f"GAAP diluted EPS $(0.00) against {m_(eps[1])} (printed '(0.00)': a loss under half a cent)"
    if us is None:
        quote(p, "Effective January 1, 2013, the company reorganized its business from geographic regions to fully operationalized "
                 "global business units.") if q == "Q1 2013" else None
    # the fiscal year's net sales and GAAP EPS guide (each release from Q4 2009 gives one)
    mf = FYNS.search(t)
    assert mf, q
    fy = int(mf.group(1))
    flo, fhi = (mf.group(2), mf.group(3)) if mf.group(2) else (mf.group(4), mf.group(5))
    fe = FYEPS.search(t, mf.end())                    # the year's GAAP EPS sentence follows its sales sentence, in its paragraph
    assert fe and fe.start() - mf.end() < 1200 and "quarter of" not in t[mf.end():fe.start()], q
    fa = ADJ_FY.search(t, mf.start())
    assert fa and fa.start() - mf.start() < 1500, q
    GUIDES.append({"fy": fy, "published": pub, "source": sid, "doc": f"{q} release",
                   "eps_guide": eps_range(fe.group(0)), "eps_adj": [float(fa.group(1)), float(fa.group(2))],
                   "rev_guide_usd_b": [float(flo), float(fhi)],
                   "quote": f"'{quote(p, mf.group(0))}'; '{quote(p, fe.group(0))}'"})
    PRINTS.append(pr)

# the year-ago quarter of every next-quarter guide, from its own release
for pr in PRINTS:
    g = pr["q_guide"]
    ya = f"Q{g['quarter'][1]} {int(g['quarter'][-4:]) - 1}"
    g["year_ago_m"], g["year_ago_source"] = SALES_Q[ya]

# ── 10-Q restatements of a print (from the 10-Q's own date) ──
for q, (acc, sid) in TENQ.items():
    pr = next(x for x in PRINTS if x["quarter"] == q)
    p = P10Q[q]
    s = first_row(p, r"Net sales", 2)[:2]
    pre_u = first_row(p, r"(?:Income|\(Loss\) income|Loss|Income \(loss\)) before income taxes", 2)[:2]
    eps_u = first_row(p, r"Net (?:income|\(loss\) income|loss|income \(loss\)) per common share\s*[-—]\s*assuming dilution", 2)[:2]
    assert s == [pr["raw"]["rev_m"], pr["raw"]["rev_prior_m"]] and pre_u[1] == pr["raw"]["pretax_prior_m"], q
    assert (pre_u[0], eps_u[0]) != (pr["raw"]["pretax_m"], pr["eps_q"]), q
    tm_u = pre_u[0] / pr["raw"]["rev_m"] * 100
    tm0 = pr["raw"]["pretax_prior_m"] / pr["raw"]["rev_prior_m"] * 100
    m_ = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
    e_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    pr["restated"] = [{"published": SOURCES[sid]["published"], "source": sid, "pretax_m": pre_u[0], "eps_q": eps_u[0],
                       "pretax_margin": round(tm_u, 2), "pretax_margin_bp": round((tm_u - tm0) * 100, 1),
                       "note": f"restated by the {q} 10-Q's statement of operations (income before income taxes {m_(pr['raw']['pretax_m'])} "
                               f"to {m_(pre_u[0])}, GAAP EPS {e_(pr['eps_q'])} to {e_(eps_u[0])}; net sales unchanged)"}]

# every other print of the range equals its 10-Q (Q1-Q3) or its 10-K's quarterly data (Q4) on net sales, pre-tax income and EPS
TENQ_SAME = {"Q1 2010": "0000950123-10-045592", "Q2 2010": "0000950123-10-073251", "Q3 2010": "0000950123-10-101570",
             "Q2 2011": "0000885725-11-000042", "Q3 2011": "0000885725-11-000055", "Q1 2012": "0000885725-12-000017",
             "Q1 2013": "0000885725-13-000013", "Q2 2013": "0000885725-13-000037", "Q3 2013": "0000885725-13-000045"}
for q, acc in TENQ_SAME.items():
    pr = next(x for x in PRINTS if x["quarter"] == q)
    p = path("tenq", acc, "10-Q__*.rows.txt")
    assert nums(next(l for l in text(p).split("\n") if l.startswith("Net sales |") and len(nums(l)) >= 2))[:2] == \
        [pr["raw"]["rev_m"], pr["raw"]["rev_prior_m"]], q
    pl = next(l for l in text(p).split("\n") if re.match(r"(Income|\(Loss\) income|Loss|Income \(loss\)) before income taxes \|", l))
    assert nums(pl)[0] == pr["raw"]["pretax_m"], q

# ── Q4 prints: the year's actuals ──
REC = {}      # FY2011's reconciliation lines (the one-off test)
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    p = PREL[pr["quarter"]]
    fy = pr["fy"]
    ls = text(p).split("\n")
    k = [i for i, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) >= 3][0]     # three and twelve months
    row = lambda rx: nums(quote(p, next(l for l in ls[k:k + 35] if re.match(rx, l))))[2:4]
    s12, c12 = nums(quote(p, ls[k]))[2:4], nums(quote(p, ls[k + 1]))[2:4]
    if len(s12) == 1:              # the Q4 2010 release's last cell carries stray HTML ('8,188< /td>'), dropped by nums
        s12 = [s12[0], nums(ls[k].replace("< /td>", ""))[3]]
    pre12 = row(r"(Loss|\(Loss\) income|Income|Income \(loss\)) before income taxes \|")
    e12 = row(r"Net (\(loss\) income|loss|income \(loss\)|income) per common share\s*[-—]\s*assuming dilution \|")
    sh12 = nums(quote(p, next(l for l in ls[k:k + 40] if l.startswith("Assuming dilution |"))))[2:4]
    tax12 = row(r"Income tax(es| expense| \(benefit\) expense| expense \(benefit\))? ?(\(benefit\))? ?\|")
    us12, it12, dv12, ww12, cc12, _ = regions(p, 1)
    assert ww12 == s12, (fy, ww12, s12)
    fa = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": e12[0],
          "revenue_usd_b": round(s12[0] / 1000, 3), "diluted_shares_m": sh12[0],
          "pretax_margin": round(pre12[0] / s12[0] * 100, 2),
          "pretax_margin_note": f"FY{fy % 100:02d} {'loss' if pre12[0] < 0 else 'income'} before income taxes ${pre12[0]:,.0f}M / net "
                                f"sales ${s12[0]:,.0f}M ({pr['source']})",
          "gross_margin": round((s12[0] - c12[0]) / s12[0] * 100, 2), "sales_growth": pct(s12[0], s12[1]),
          "tax_rate": round(tax12[0] / pre12[0], 4),
          "tax_note": f"FY{fy % 100:02d} income tax ${tax12[0]:,.0f}M on {'a pre-tax loss of ' if pre12[0] < 0 else 'pre-tax income of '}"
                      f"${abs(pre12[0]):,.0f}M (as reported)",
          "us_pct": pct(us12[0], us12[1]), "intl_pct": pct(it12[0], it12[1])}
    if e12[0] < 0:
        fa.update(eps_normalized=None,
                  normalization_note=f"FY{fy % 100:02d} is excluded (a loss: $({-e12[0]:.2f}) a diluted share in the {pr['quarter']} release).",
                  excluded_note=(f"a loss: $({-e12[0]:.2f}) a diluted share for the year in the {pr['quarter']} release ({pr['source']}); "
                                 "its adjusted figure also removes amortization expense, which recurs, so no filing publishes the year "
                                 "excluding only one-offs; a loss has no P/E, so the year is excluded as the latest year and then a gap "
                                 "(the NKE FY2018, BMY FY2015, MU and AMD rule)"))
    else:
        # the AAPL FY2002 test and its mirror on the year's listed one-offs, every line of the reconciliation summed but the
        # amortization expense, which recurs (the AMD FY2011 and NEM 'every line summed' reading)
        j = next(i for i, l in enumerate(ls) if l.startswith("GAAP net income (loss) |") and len(nums(l)) == 4)
        lines = []
        for l in ls[j + 2:j + 12]:
            if l.startswith("Adjusted net income |"):
                adj = nums(quote(p, l))
                break
            lines.append((l.split("|")[0].strip(), nums(quote(p, l))[0]))
        gaap = nums(quote(p, ls[j]))
        assert gaap[0] == round(e12[0] * 0 + gaap[0], 0) and gaap[1] == e12[0], (fy, gaap)
        items = [(n, v) for n, v in lines if n != "Amortization expense"]
        net_items = sum(v for _, v in items)
        assert abs(gaap[0] + sum(v for _, v in lines) - adj[0]) < 1.5, (fy, "the reconciliation adds up")
        ni = gaap[0]
        without = ni + net_items
        dep = net_items > ni                               # the AAPL FY2002 test: one-off charges larger than the year's net income
        mir = -net_items > without                         # its mirror: one-off benefits larger than the income without them
        assert not dep and not mir, (fy, "a distorted year: decide its encoding first")
        fa.update(eps_normalized=e12[0], eps_basis="GAAP",
                  normalization_note=(f"FY{fy % 100:02d} at GAAP ${e12[0]:.2f} (the {pr['quarter']} release): its listed one-offs, every "
                                      f"reconciliation line but the amortization expense, net ${net_items:,.0f}M against ${ni:,.0f}M of net "
                                      f"income, so it passes the AAPL FY2002 test and its mirror; the adjusted ${adj[1]:.2f} also removes "
                                      "amortization expense, which recurs."),
                  one_off_test={"net_income_m": ni, "items_m": dict(items), "net_items_m": net_items,
                                "amortization_m": dict(lines)["Amortization expense"], "adjusted": adj[1],
                                "charges_m": sum(v for _, v in items if v > 0), "benefits_m": -sum(v for _, v in items if v < 0),
                                "reading": ("summed: the one-off lines net to a charge smaller than the year's net income (kept); read on "
                                            "the charges alone they exceed it, so the year would be excluded (a sensitivity)")})
        REC[fy] = fa["one_off_test"]
    pr["fy_actual"] = fa

# ── text: the words that keep the last range, and the 8-Ks that add nothing to a guided number ──
WORDS_8K = {  # source id: (accession, title, sentence regex)
    "BX55": ("0001299933-10-001066", "8-K of 2010-03-15 (ICD and CRT-D ship hold)",
             r"Given the financial uncertainty involved, these actions could have a material impact on our previously issued guidance, "
             r"including revenue, operating profit and cash flows for the first quarter and full year of 2010\."),
    "BX56": ("0001072613-10-000456", "8-K of 2010-04-15 (FDA clearance of the manufacturing changes)",
             r"These recent actions may have a material impact on the Company's previously issued guidance, including revenue, operating "
             r"profit and cash flows for the first quarter and full year of 2010\."),
    "BX57": ("0000885725-11-000002", "8-K of 2011-01-03 (Neurovascular sale completed; notes prepaid)",
             r"Boston Scientific expects 2011 earnings per share, excluding the impact of the gain on the sale, to be diluted by "
             r"approximately four to six cents on both a GAAP and adjusted basis\."),
    "BX58": ("0000885725-11-000004", "8-K of 2011-01-10 (Item 2.02: the Medinol settlement gain)",
             r"Boston Scientific Corporation expects to record a pre-tax gain, not included in previous guidance, of approximately \$104 "
             r"million \(\$77 million after-tax, or \$0\. ?05 per share\) during the fourth quarter of 2010 associated with a settlement "
             r"agreement entered into with Medinol Ltd\."),
    "BX59": ("0000885725-11-000057", "8-K of 2011-11-23 (PROMUS Element Plus approval; an inventory charge)",
             r"This charge was not included in the Company's previously issued financial guidance for the fourth quarter\."),
    "BX60": ("0001072613-10-000895", "8-K of 2010-09-20 (the Asthmatx agreement)",
             r"Boston Scientific expects the transaction to be approximately two cents dilutive to GAAP earnings per share \(EPS\) in each "
             r"of 2011 and 2012 \(inclusive of approximately one cent per share of amortization expense\), break-even in 2013 and "
             r"accretive thereafter\."),
    "BX61": ("0001072613-10-000939", "8-K of 2010-10-28 (the Neurovascular sale agreement)",
             r"As a result of the divestiture, the Company expects 2011 earnings per share to be diluted by approximately four to six "
             r"cents on both a GAAP and adjusted basis\."),
    "BX62": ("0001072613-10-001014", "8-K of 2010-11-19 (the Sadra agreement)",
             r"Boston Scientific expects the transaction to be approximately one to two cents dilutive to GAAP and adjusted earnings per "
             r"share in 2011, 2012 and 2013, and accretive thereafter\."),
    "BX63": ("0000885725-11-000008", "8-K of 2011-01-19 (the Atritech agreement)",
             r"Boston Scientific expects the transact ?ion to be approximately one to two cents dilutive to earnings per share \(EPS\) on a "
             r"GAAP basis in 2011, 2012 and 2013, and accretive thereafter[^.]*\."),
    "BX64": ("0000885725-12-000010", "8-K of 2012-03-08 (the Cameron Health option exercise)",
             r"[^.]*\$0\.01 dilutive in 2012 and approximately break-even in 2013 to earnings per share on an adjusted basis and more "
             r"dilutive in both years on a GAAP basis[^.]*\."),
    "BX65": ("0000885725-12-000033", "8-K of 2012-10-09 (the Rhythmia agreement)",
             r"Boston Scientific currently expects the net impact of this transaction on adjusted earnings per share to be immaterial for "
             r"years 2013 and 2014 and break-even to accretive thereafter, and more dilutive on a GAAP basis[^.]*\."),
    "BX66": ("0000885725-13-000025", "8-K of 2013-06-28 (the Bard electrophysiology agreement)",
             r"Boston Scientific currently expects the net impact of this transaction on adjusted earnings per share to be immaterial for "
             r"2013 and approximately one cent accretive in 2014, and dilutive on a GAAP basis in both years[^.]*\."),
    "BX67": ("0000885725-12-000027", "8-K of 2012-07-26 (Item 2.06: the EMEA goodwill impairment)",
             r"The amount of the goodwill impairment charge is subject to finalization and is expected to be in a range of \$3\.1 billion "
             r"to \$3\.7 billion\."),
    "BX68": ("0000885725-13-000041", "8-K of 2013-10-23 (Item 2.05: the 2014 restructuring program)",
             r"The Company estimates that the implementation of the Program will result in total pre-tax charges of approximately \$175 "
             r"million to \$225 million[^.]*\."),
    "BX70": ("0000885725-13-000019", "8-K of 2013-05-29 (the FY2012 10-K's segment information recast)",
             r"This Current Report on Form 8-K does not reflect events or developments that occurred after February 22, 2013, and does "
             r"not modify or update the disclosures in any way other than as required to reflect the effect of the change in the "
             r"Company’s reportable segments described below\."),
}
NOTHING = {}
for sid, (acc, title, rx) in WORDS_8K.items():
    p = source(sid, acc, "eightk", "8-K__*.rows.txt" if sid in ("BX55", "BX58", "BX67", "BX68", "BX70") else "EX-99.1__*.rows.txt",
               f"Boston Scientific {title}", "words only: no guided number changes")
    m = re.search(rx, norm(text(p)))
    assert m, sid
    NOTHING[sid] = {"source": sid, "quote": quote(p, m.group(0))}
    if sid in ("BX55", "BX56"):      # words on the FY2010 guide, no number: the last numeric range stands (the builder quotes them)
        NOTHING[sid].update(guide_fy=2010, published=SOURCES[sid]["published"], doc=title.split(" (")[0])
# the share repurchase program of 2011-07-28 (exhibit 99.2 of the Q2 2011 release's 8-K)
p = source("BX69", "0000885725-11-000037", "eightk", "EX-99.2__*.rows.txt",
           "Boston Scientific share repurchase program (8-K of 2011-07-28, Exhibit 99.2)", "the $1.0 billion share repurchase program")
BUYBACK = [{"published": SOURCES["BX69"]["published"], "source": "BX69",
            "text": "the $1.0 billion share repurchase program of 2011-07-28 ('" + sent(p, r"Natick, MA \(July 28, 2011\) -- Boston "
                    r"Scientific Corporation's \(NYSE: BSX\) Board of Directors has approved a new program authorizing the repurchase of up "
                    r"to \$1\.0 billion of its common stock and re-approving the approximately 37 million shares remaining under an "
                    r"existing share repurchase program\.") + "')"}]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. History vintages: the FY2009-FY2012 10-Ks (each year from the latest 10-K that reports it, the ten fiscal years to the latest)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(fy):
    """Item 6: net sales, income before income taxes, diluted EPS (and diluted shares where printed), newest first."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.strip() == "FIVE-YEAR SELECTED FINANCIAL DATA")
    blk = ls[i:i + 40]
    hdr = next(l for l in blk if l.startswith("Year Ended December 31, |"))
    years = [int(x) for x in re.findall(r"20\d\d", hdr)]
    g = lambda rx: nums(quote(p, next(l for l in blk if re.match(rx, l))))
    out = {"years": years, "sales": g(r"Net sales \|"), "pretax": g(r"(\(Loss\) income|Loss|Income \(loss\)) before income taxes \|"),
           "eps": g(r"Assuming dilution \|")}
    sh = [l for l in blk if l.startswith("Weighted-average shares outstanding — assuming dilution |")]
    out["shares"] = nums(quote(p, sh[0])) if sh else None
    for k_, v in out.items():
        assert v is None or len(v) == 5, (fy, k_, v)
    return out


FIVE = {fy: five_year(fy) for fy in TENK}


def stmt(fy):
    """The statement of operations' three years: net sales, cost of products sold, income before income taxes, income tax,
    diluted shares ($ millions)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) == 3)
    sales, cos = nums(quote(p, ls[i])), nums(quote(p, ls[i + 1]))
    assert ls[i + 1].startswith("Cost of products sold |")
    pre = nums(quote(p, next(l for l in ls[i:i + 30] if re.match(r"(Income|\(Loss\) income|Loss|Income \(loss\)) before income taxes \|", l))))
    tax = nums(quote(p, next(l for l in ls[i:i + 30] if re.match(r"Income tax (\(benefit\) expense|expense \(benefit\)) \|", l))))
    sh = nums(quote(p, next(l for l in ls[i:i + 45] if l.startswith("Assuming dilution |") and nums(l)[0] > 100)))
    return {fy - j: (sales[j], cos[j], pre[j], tax[j], sh[j]) for j in range(3)}


STMT = {fy: stmt(fy) for fy in TENK}


def geo10k(fy):
    """The MD&A's net sales by region: U.S. and international, this year and the year before (the table after Item 6)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("United States |") and len(nums(l)) >= 3)
    blk = ls[i:i + 10]
    u = nums(quote(p, blk[0]))[:2]
    it = nums(quote(p, next(l for l in blk if l.startswith("International |"))))[:2]
    return u, it


def cash_flow(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    k = [j for j, l in enumerate(ls) if l.startswith("Cash provided by operating activities |")][-1]    # the cash flow statement
    ocf = nums(quote(p, ls[k]))
    capex = nums(quote(p, next(l for l in ls[k:k + 10] if re.match(r"Purchases( of property, plant and equipment)?(, net of proceeds)? \|", l))))
    cash = nums(quote(p, next(l for l in ls if re.match(r"Cash and cash equivalents at end of (year|period) \|", l))))
    return ocf[0], capex[0], cash[0]


DIV_ROWS = {   # the top-level rows of each 10-K's net sales by division table, which add to the worldwide figure
    2009: ("Cardiovascular Group", "Cardiac Rhythm Management Group", "Endosurgery Group", "Neurovascular", "Neuromodulation",
           "Divested businesses"),
    2010: ("Cardiovascular Group", "Cardiac Rhythm Management", "Endoscopy", "Urology/Women’s Health", "Neurovascular",
           "Neuromodulation", "Electrophysiology", "Divested Businesses"),
    2011: ("Interventional Cardiology", "Cardiac Rhythm Management", "Endoscopy", "Peripheral Interventions", "Urology/Women’s Health",
           "Neuromodulation", "Electrophysiology", "Divested Businesses"),
    2012: ("Interventional Cardiology", "Cardiac Rhythm Management", "Endoscopy", "Peripheral Interventions", "Urology/Women’s Health",
           "Neuromodulation", "Electrophysiology", "Divested Businesses")}


def divisions(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if re.match(r"Cardiac Rhythm Management \|", l) or re.match(r"Interventional Cardiology \|", l))
    blk = ls[i - 2:i + 16]
    out = []
    for name in DIV_ROWS[fy]:
        l = next(l for l in blk if l.startswith(name + " |"))
        v = nums(quote(p, l))
        out.append((name, v[0], v[1]))
    ww = nums(quote(p, next(l for l in blk if l.startswith("Worldwide |"))))
    assert abs(sum(v for _, v, _ in out) - ww[0]) < 1.5 and abs(sum(v for _, _, v in out) - ww[1]) < 1.5, (fy, out, ww)
    return out


WHY_PAT = (r"Boston Scientific Corporation is a worldwide developer, manufacturer and marketer of medical devices that are used in a "
           r"broad range of interventional medical specialties[^.]*\.")
DIV_PAT = {2009: r"We did not pay a cash dividend in 2009, 2008 or 2007\.", 2010: r"We did not pay a cash dividend in 2010 or 2009\.",
           2011: r"We currently do not intend to pay dividends, and intend to retain all of our earnings to invest in the continued growth "
                 r"of our business and return value to shareholders by buying back shares of our common stock pursuant to our share "
                 r"repurchase authorizations\.",
           2012: r"We currently do not intend to pay dividends, and intend to retain all of our earnings to invest in the continued growth "
                 r"of our business and return value to shareholders by buying back shares of our common stock pursuant to our share "
                 r"repurchase authorizations\."}
BUY_PAT = {2009: (r"We did not repurchase any of our common stock during 2009, 2008 or 2007\.",
                  r"We currently do not anticipate material repurchases in 2010\."),
           2010: (r"We did not repurchase any shares of our common stock during 2010, 2009 or 2008\.",
                  r"There are approximately 37 million shares remaining under previous share repurchase authorizations, which do not "
                  r"expire\."),
           2011: (r"During 2011, we repurchased 82 million shares of our common stock for approximately \$492 million, pursuant to our "
                  r"share repurchase authorizations\.",
                  r"As of December 31, 2011, we had \$508 million remaining authorization under our 2011 share repurchase program and 37 "
                  r"million shares authorized under our previous share repurchase programs\."),
           2012: (r"During 2012, we repurchased 105 million shares of our common stock for approximately \$600 million, pursuant to our "
                  r"share repurchase authorizations\.",
                  r"As of December 31, 2012, we had completed our share repurchase program authorized in 2011 and had remaining 21 million "
                  r"shares authorized under our previous share repurchase programs\.")}
V08 = BASE["history_vintages"][-1]
LOSS_NOTE = {
    2009: "a loss: $(0.68) a diluted share (the Q4 2009 release, then the FY2009 10-K, after $1,725M of litigation charges for the "
          "Johnson & Johnson settlement); the adjusted figure removes amortization expense, which recurs, so no filing publishes the "
          "year excluding only one-offs; a loss has no P/E, so the year is excluded as the latest year and then a gap",
    2010: "a loss: $(0.70) a diluted share (the Q4 2010 release, then the FY2010 10-K, after the $1,817M goodwill impairment charge); the "
          "adjusted figure removes amortization expense, which recurs, so no filing publishes the year excluding only one-offs; a loss "
          "has no P/E, so the year is excluded as the latest year and then a gap",
    2012: "a loss: $(2.89) a diluted share (the Q4 2012 release, then the FY2012 10-K, after $4,492M of goodwill and other intangible "
          "asset impairment charges); the adjusted figure removes amortization expense, which recurs, so no filing publishes the year "
          "excluding only one-offs; a loss has no P/E, so the year is excluded as the latest year and then a gap",
}
for y, s in (("2009", "Reported net loss for the full year 2009 was $1.025 billion, or $0.68 per share."),
             ("2010", "On a GAAP basis, net loss for the full year 2010 was $1.065 billion, or $0.70 per share, and was driven primarily by "
                      "a goodwill impairment charge recorded in the first quarter of 2010."),
             ("2012", "On a GAAP basis, net loss for the full year 2012 was $4.068 billion, or $2.89 per share.")):
    quote(PREL[{"2009": "Q4 2009", "2010": "Q4 2011", "2012": "Q4 2012"}[y]], s)
FY11 = next(p for p in PRINTS if p["quarter"] == "Q4 2011")["fy_actual"]


def vintage(fy):
    p = P10K[fy]
    prev = VINT[-1] if VINT else V08
    first = fy - 9                                       # the ten fiscal years to the latest one
    five = FIVE[fy]
    eps_g = {k: v for k, v in prev["eps_gaap"].items() if int(k) >= first}
    rev = {k: v for k, v in prev["revenue_usd_b"].items() if int(k) >= first}
    shares = {k: v for k, v in prev["diluted_shares_m"].items() if int(k) >= first}
    eps_src = {k: v for k, v in prev["eps_sources"].items() if int(k) >= first}
    rev_src = {k: v for k, v in prev["revenue_sources"].items() if int(k) >= first}
    sh_src = {k: v for k, v in prev["shares_sources"].items() if int(k) >= first}
    for j, y in enumerate(five["years"]):
        if y >= first:
            eps_g[str(y)], rev[str(y)] = five["eps"][j], round(five["sales"][j] / 1000, 3)
            rev_src[str(y)] = TENK_ID[fy]
            if str(y) not in prev["eps_normalized"]:
                eps_src[str(y)] = TENK_ID[fy]
            if five["shares"]:
                shares[str(y)], sh_src[str(y)] = five["shares"][j], TENK_ID[fy]
    if not five["shares"]:
        for y, r in STMT[fy].items():
            shares[str(y)], sh_src[str(y)] = r[4], TENK_ID[fy]
    for y, r in STMT[fy].items():                          # Item 6 and the statement agree
        assert round(r[0] / 1000, 3) == rev[str(y)], (fy, y)
    eps_n = {k: v for k, v in V08["eps_normalized"].items() if int(k) >= first}
    basis = {k: "excluding net special charges" for k in eps_n}
    if fy >= 2011:
        assert eps_g["2011"] == FY11["eps_normalized"]
        eps_n["2011"], basis["2011"] = eps_g["2011"], "GAAP"
        eps_src["2011"] = TENK_ID[2011]
    excl = {k: v for k, v in prev["eps_excluded"].items() if int(k) >= first}
    for y in (2009, 2010, 2012):
        if y <= fy:
            excl[str(y)] = LOSS_NOTE[y]
    for y in excl:
        assert eps_g[y] < 0, (fy, y)
    eps_pub = {k: v for k, v in V08["eps_published"].items() if int(k) >= first}
    if fy >= 2011:
        eps_pub["2011"] = SOURCES[TENK_ID[2011]]["published"]
    st = STMT[fy][fy]
    ocf, capex, cash = cash_flow(fy)
    grp = divisions(fy)
    u, it = geo10k(fy)
    why_m = re.search(WHY_PAT, norm(text(p)))
    assert why_m
    dv = re.search(DIV_PAT[fy], norm(text(p)))
    assert dv, fy
    assert not re.search(r"cyclical", text(p), re.I), (fy, "a 10-K that calls the business cyclical")
    assert not re.search(r"cloud", text(p), re.I), (fy, "a 10-K that names the cloud")
    b1, b2 = (sent(p, x) for x in BUY_PAT[fy])
    adj_text = "; ".join(f"{y} ${V08['eps_normalized'][y]:.2f}" for y in sorted(eps_n) if basis[y] != "GAAP")
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), *rev_src.values(), TENK_ID[fy]}, key=lambda s: int(s[2:])),
        "company": "Boston Scientific Corporation", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": V08["business_line"],
        "fiscal_year_ends": {y: f"{y}-12-31" for y in rev},
        "eps_gaap": eps_g, "eps_normalized": eps_n, "eps_basis": basis, "eps_sources": eps_src, "eps_published": eps_pub,
        "eps_excluded": excl,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "net sales",
        "diluted_shares_m": shares, "shares_sources": sh_src, "shares_note": V08["shares_note"],
        "pe_window_start": f"{first if fy >= 2012 else 2002}-01-01",
        **({"eps_first_excluded": V08["eps_first_excluded"]} if first <= 2002 else {}),
        "normalization": ("diluted EPS at the company's net income per share excluding net special charges for " +
                          ("2002" if first <= 2002 else "2003") + "-2005 (" + adj_text + "; the releases' special charges are one-offs, "
                          "the ACN and SYK rule), GAAP from 2006" + (", FY11 $0.29 kept (its listed one-offs, summed, are a net charge "
                          "smaller than its net income)" if fy >= 2011 else "") + "; " +
                          ("2001 is a loss with no figure excluding only one-offs, so the history and the P/E window start with 2002; "
                           if first <= 2002 else "the ten fiscal years to the latest one, so 2002 leaves the history; ") +
                          " ".join(f"FY{int(y) % 100:02d} is excluded (a loss with no figure excluding only one-offs)." for y in sorted(excl))),
        "adj_quotes": {k: x for k, x in V08["adj_quotes"].items() if int(k) >= first},
        "special_charges_quotes": V08["special_charges_quotes"],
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
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at December 31",
        "dividend_annual": 0.0,
        "dividend_note": f"no dividend ('{quote(p, dv.group(0))}', FY{fy} 10-K)",
        "cash_return_text": f"no dividend; '{b1}' '{b2}' (FY{fy} 10-K)",
        "groups": [[n, round(v_ / 1000, 3), pct(v_, v0)] for n, v_, v0 in sorted(grp, key=lambda x: -x[1])],
        "groups_basis": f"FY{fy % 100:02d} net sales by division (FY{fy} 10-K, MD&A)",
        "why": f"'{quote(p, why_m.group(0))}' (FY{fy} 10-K, Item 1); no Boston Scientific 10-K of FY2006-FY{fy} calls the business cyclical",
        "cloud_note": f"no Boston Scientific 10-K of FY2009-FY{fy} contains the word cloud (the FY{fy} 10-K read whole)",
    }
    assert len(rev) == len(shares) == 10 or fy < 2011, (fy, sorted(rev), sorted(shares))
    return v


VINT = []
for fy in TENK:
    VINT.append(vintage(fy))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Assemble: the base unchanged, the 2010-2013 facts appended
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
FACTS["_doc_2010_2013"] = ("2010-2013 appended by retro/generators/bsx/gen_bsx_1013.py from the FY2009-FY2012 10-Ks, the Q4 2009 to "
                           "Q3 2013 earnings releases, three 10-Qs that restate their release and the 8-Ks of the range (retro/README.md, "
                           "'BSX 2010-2013').")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINT
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["adds_nothing"] = {**BASE["adds_nothing"], **NOTHING}
FACTS["buyback_programs"] = BUYBACK
for k in ("history_vintages", "prints", "guides"):
    assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
assert all(FACTS[k] == BASE0[k] for k in BASE0 if k not in ("sources", "history_vintages", "prints", "guides", "adds_nothing"))
assert all(FACTS["sources"][k] == v for k, v in BASE0["sources"].items())

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_bsx_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("BSX.json reproduced byte for byte" if same else "BSX.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_bsx_1013.json')}")
