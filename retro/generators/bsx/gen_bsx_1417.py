#!/usr/bin/env python3
"""
Extend retro/facts/BSX.json (Boston Scientific Corporation, NYSE: BSX, CIK 885725) with 2014-2017: the facts public from 2014-01-01
to 2017-12-31, from Boston Scientific's own filings.

    python3 -I retro/generators/bsx/gen_bsx_1013.py FILINGS_DIR --check     # the 2008-2013 sheet, the base (byte for byte)
    python3 -I retro/generators/bsx/gen_bsx_1417.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_bsx_1417.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 885725 DIR
    python3 retro/tools/edgar.py fetch 885725 DIR --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    (plus the fetches gen_bsx.py and gen_bsx_1013.py name, for the base)
The base is retro/facts/BSX.json as gen_bsx_1013.py writes it (the 2008-2013 sheet): every earlier source, vintage, print, guide,
the rule-T block and the repurchase program are asserted unchanged, and this script only appends. As before, every raw figure is
read from its own labelled row (a release's three-month statement of operations, worldwide sales table, regional table and
reconciliation; a 10-Q's statement of operations; a 10-K's five-year selected data, statement of operations, net sales by division,
net sales by geography, quarterly results and cash flow statement), every rate is computed, every quoted sentence is asserted word
for word in its own filing, and DIR/checklist_bsx_1417.json is written for retro/tools/verbatim.py. Each source's date comes from
EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day,
public before the open; during the session, that day. Only filings accepted on or before 2017-12-31 are read (the 8-K of 2018-01-09,
the Q4 2017 release and the FY2017 10-K are left for the next range). --check compares the output with the committed fact sheet
(which must then hold the 2014-2017 facts already: the base is cut back to 2013 first). The later ranges append the same way
(gen_bsx_1821.py and on).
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
CUT = "2017-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
NEW_KEYS = ("_doc_2014_2017",)

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("BSX")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2014-2017 facts: cut it back to the 2008-2013 base (everything published before 2014)
    BASE = {k: v for k, v in BASE.items() if k not in NEW_KEYS}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 70}
    for k in ("history_vintages", "prints", "guides", "buyback_programs"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2014-01-01"]
    BASE["adds_nothing"] = {k: v for k, v in BASE["adds_nothing"].items() if int(k[2:]) <= 70}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2014-01-01" for k in ("history_vintages", "prints", "guides") for x in BASE[k])
assert len(BASE["sources"]) == 70 and BASE["history_vintages"][-1]["fy_label"] == "FY12" and BASE["prints"][-1]["quarter"] == "Q3 2013"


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


def cells(r):
    """A reconciliation row's numeric cells by position, a dash ('—') as 0 (Pre-Tax | Tax Impact | After-Tax | per share)."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if c in ("—", "-", "$ —"):
            out.append(0.0)
        elif re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?", c):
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
    """The percent cells of a row ('(5 | %)', '(8 | )%', '—%', '5.6%' rejoined), as floats."""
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


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    doc = doc.replace(".rows.txt", ".htm") if doc.endswith(".rows.txt") and os.path.exists(p.replace(".rows.txt", ".htm")) else doc
    pub, filed, _ = dated(acc)
    assert int(sid[2:]) > 70 and sid not in BASE["sources"], sid
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
sent = lambda p, rx: quote(p, re.search(rx, norm(text(p))).group(0))      # a whole sentence found by its regex, quoted
m_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The 10-Ks: FY2013-FY2016 (the history vintages)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2013: ("0000885725-14-000005", "BX71"), 2014: ("0000885725-15-000006", "BX72"),
        2015: ("0000885725-16-000028", "BX73"), 2016: ("0000885725-17-000006", "BX74")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Boston Scientific FY{fy} 10-K",
                   "history vintage: five-year selected financial data, statement of operations, net sales by division and by "
                   "geography, quarterly results, cash flow statement, Items 1 and 5")
        for fy, (acc, sid) in TENK.items()}
TENK_ID = {fy: sid for fy, (_, sid) in TENK.items()}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases of Q4 2013 to Q3 2017 (8-K Item 2.02, exhibit 99.1)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id
    ("Q4 2013", "0000885725-14-000002", "BX75"), ("Q1 2014", "0000885725-14-000008", "BX76"),
    ("Q2 2014", "0000885725-14-000019", "BX77"), ("Q3 2014", "0000885725-14-000028", "BX78"),
    ("Q4 2014", "0000885725-15-000002", "BX79"), ("Q1 2015", "0000885725-15-000010", "BX80"),
    ("Q2 2015", "0000885725-15-000018", "BX81"), ("Q3 2015", "0000885725-15-000022", "BX82"),
    ("Q4 2015", "0000885725-16-000026", "BX83"), ("Q1 2016", "0000885725-16-000033", "BX84"),
    ("Q2 2016", "0000885725-16-000043", "BX85"), ("Q3 2016", "0000885725-16-000051", "BX86"),
    ("Q4 2016", "0000885725-17-000002", "BX87"), ("Q1 2017", "0000885725-17-000016", "BX88"),
    ("Q2 2017", "0000885725-17-000026", "BX89"), ("Q3 2017", "0000885725-17-000033", "BX90"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Boston Scientific {q} earnings release (8-K, Exhibit 99.1)",
                  "the quarter's statement of operations, worldwide sales and regional tables, the next quarter's and the fiscal "
                  "year's guidance")
        for q, acc, sid in REL}
RID = {q: sid for q, _, sid in REL}
# each Q1-Q3 print's 10-Q (compared with its release: net sales, income before income taxes, diluted EPS)
TENQ = {"Q1 2014": "0000885725-14-000010", "Q2 2014": "0000885725-14-000022", "Q3 2014": "0000885725-14-000030",
        "Q1 2015": "0000885725-15-000012", "Q2 2015": "0000885725-15-000020", "Q3 2015": "0000885725-15-000024",
        "Q1 2016": "0000885725-16-000035", "Q2 2016": "0000885725-16-000045", "Q3 2016": "0000885725-16-000053",
        "Q1 2017": "0000885725-17-000019", "Q2 2017": "0000885725-17-000028", "Q3 2017": "0000885725-17-000037"}

# the base's quarterly net sales (the year-ago quarters of the 2014 guides), each from its own release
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
    """The release's worldwide (net) sales row whose two figures are the given net sales: the figures and the rates as reported and
    on a constant currency (operational) basis (the first and last percent cells)."""
    ls = text(p).split("\n")
    l = next(l for l in ls if re.match(WW_RX, l) and nums(l)[:2] == sales and len(pcts(l)) >= 2)
    c = pcts(quote(p, l))
    return c[0], c[-1], l


def geo_stated(q, p):
    """The quarter's U.S. or international net sales growth as reported, where the release's table states it: 'International Net
    Sales as compared' (Q1 2014-Q1 2015) or the regional table's U.S. column (from Q3 2015). None where neither is printed."""
    ls = text(p).split("\n")
    out = {"us": None, "intl": None, "quote": []}
    i = next((j for j, l in enumerate(ls) if re.match(rf"{q} International Net Sales as compared to", l)), None)
    if i is not None:
        quote(p, ls[i])
        l = next(l for l in ls[i:i + 8] if l.startswith("Percentage change in net sales |"))
        out["intl"] = pcts(quote(p, l))[0]
        out["quote"].append(f"{ls[i]}: {l}")
    i = next((j for j, l in enumerate(ls) if re.match(rf"{q} Regional (?:Net Sales|Revenue Growth) as compared to", l)), None)
    if i is not None:
        quote(p, ls[i])
        hdr = ls[i + 1]
        assert hdr.startswith("U.S. | Europe | AMEA |"), (q, hdr)
        l = next(l for l in ls[i:i + 4] if re.match(r"Percentage change in (?:net sales|revenue),? as reported \|", l))
        out["us"] = pcts(quote(p, l))[0]
        out["quote"].append(f"{ls[i]}: {quote(p, hdr)} / {l}")
    assert not (out["us"] is not None and out["intl"] is not None), q
    return out


QNS = re.compile(r"The (?:Compa ?ny|company) estimates (?:net )?sales for the (first|second|third|fourth) quarter of (20\d\d),? "
                 r"(?:to be )?(?:of between \$([\d.]+) billion and \$([\d.]+) billion|in a range of \$([\d.]+)(?: billion)? to "
                 r"\$([\d.]+) billion)[^.]*\.")
QLC = re.compile(r"growth(?: range)? of approximately (\d+)(?: percent)? to (\d+) percent on (?:an|both a reported basis and on an) "
                 r"operational basis")
QEPS = re.compile(r"The (?:Compa ?ny|company) estimates (?:net income|earnings|results) on a GAAP basis (?:of between|in a range of)"
                  r"(?:[^.]|\.(?=\d))*?per share(?:[^.]|\.(?=\d))*\.")
FYNS = re.compile(r"The (?:Compa ?ny|company) (?:now |continues to )?estimates? revenue for the full year (20\d\d) to be in a range of "
                  r"\$([\d.]+) to \$([\d.]+) billion(?:[^.]|\.(?=\d))*\.")
FYEPS = re.compile(r"The (?:Compa ?ny|company) (?:now )?estimates income on a GAAP basis in a range of (?:[^.]|\.(?=\d))*?per share"
                   r"(?:[^.]|\.(?=\d))*\.")
ADJ_FY = re.compile(r"adjusted earnings, excluding (?:[^.]|\.(?=\d))*?in a range of \$([\d.]+) to \$([\d.]+) per share")


def eps_range(s):
    """A GAAP EPS range from its sentence: '$0.36 to $0.41' (no loss range in 2014-2017)."""
    s = s[:s.index("per share")]
    toks = re.findall(r"\$([\d.]+)", s)
    assert len(toks) == 2 and "(" not in s, s
    vals = [float(x) for x in toks]
    assert vals[0] <= vals[1], s
    return vals


CALL = re.compile(r"conference call (?:today )?at (\d{1,2}:\d\d (?:a\.m\.|p\.m\.) \((?:ET|EDT)\)(?:,? \w+,? \w+ \d{1,2}| today)?)")
PRINTS, GUIDES = [], []
for q, acc, sid in REL:
    p = PREL[q]
    pub, filed, when = dated(acc)
    assert when == "before", (q, filed)            # every release of the range came before the open
    t = norm(text(p))
    sales, cos, pre, eps, sh = statement_q(p)
    SALES_Q[q] = (sales[0], sid)
    rep, cc, ww_l = worldwide(p, sales)
    geo = geo_stated(q, p)
    # the next quarter's net sales and GAAP EPS guide
    mg = QNS.search(t)
    assert mg, q
    gq = f"Q{QWORD[mg.group(1)]} {mg.group(2)}"
    lo, hi = (mg.group(3), mg.group(4)) if mg.group(3) else (mg.group(5), mg.group(6))
    rest = t[mg.end():]
    me = QEPS.search(rest)
    assert me and me.start() < 400, q   # the quarter's GAAP EPS sentence follows its sales sentence
    qg = {"quarter": gq, "rev_usd_b": [float(lo), float(hi)], "eps_gaap": eps_range(me.group(0)),
          "quote": quote(p, mg.group(0)), "eps_quote": quote(p, me.group(0))}
    ml = QLC.search(mg.group(0))
    if ml:          # (from the Q1 2016 release) the guide's growth stated on an operational basis: method r2's LC guide
        qg.update(lc_range=[int(ml.group(1)), int(ml.group(2))], lc_quote=ml.group(0),
                  lc_basis="stated as growth on an operational basis (constant currency, excluding divested businesses)")
    raw = {"rev_m": sales[0], "rev_prior_m": sales[1], "cos_m": cos[0], "cos_prior_m": cos[1], "pretax_m": pre[0],
           "pretax_prior_m": pre[1], "us_m": None, "us_prior_m": None, "intl_m": None, "intl_prior_m": None, "divested_m": None,
           "divested_prior_m": None, "diluted_shares_m": sh[0]}
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    call = CALL.search(t)
    assert call, q
    quote(p, call.group(0))
    rd = dt.date.fromisoformat(filed[:10])
    shown = [f"U.S. {geo['us']:+g}%" if geo["us"] is not None else None, f"international {geo['intl']:+g}%" if geo["intl"] is not None else None]
    geo_note = ("not reported in dollars: the worldwide sales table is by business unit (from 2013) and no filing public on AS_OF "
                "splits the quarter's net sales into U.S. and international; "
                + (f"the release states {' and '.join(s for s in shown if s)} as reported ('{'; '.join(geo['quote'])}'), used as "
                   "the signal; the other is n/r" if geo["quote"] else "nor does the release state either's growth (n/r)"))
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": rd.strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; the release states its conference call at '{call.group(1)}', so it is public "
                          f"before the open of {pub}",
          "period_end": f"{q[-4:]}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[int(q[1])],
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct(sales[0], sales[1]),
          "us_pct": geo["us"], "intl_pct": geo["intl"],
          "geo_stated": {"us_pct": geo["us"], "intl_pct": geo["intl"]},
          "geo_note": geo_note,
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
          "lc_pct": cc, "lc_note": f"worldwide net sales {rep:+g}% as reported, {cc:+g}% on a constant currency basis "
                                   f"(the worldwide sales table: '{ww_l}')",
          "next_print": f"{gq} print", "q_guide": qg,
          "eps_note": f"GAAP diluted EPS {m_(eps[0])} against {m_(eps[1])}"}
    epl = next(l for l in text(p).split("\n") if re.match(EPS_RX + r" \|", l))
    zero = [epl.split("|")[1 + k].strip() == "(0.00)" for k in (0, 1)]      # '(0.00)': a loss under half a cent, stored as 0.00
    pr["eps_q"], pr["eps_q_prior"] = (abs(pr["eps_q"]) if zero[0] else pr["eps_q"]), (abs(pr["eps_q_prior"]) if zero[1] else pr["eps_q_prior"])
    z = lambda v, k: "$(0.00)" if zero[k] else m_(v)
    pr["eps_note"] = (f"GAAP diluted EPS {z(pr['eps_q'], 0)} against {z(pr['eps_q_prior'], 1)}"
                      + (" (printed '(0.00)': a loss under half a cent)" if any(zero) else ""))
    # the fiscal year's revenue and GAAP EPS guide (every release of the range gives one)
    mf = FYNS.search(t)
    assert mf, q
    fy = int(mf.group(1))
    fe = FYEPS.search(t, mf.end())
    assert fe and fe.start() - mf.end() < 200, q
    fa = ADJ_FY.search(t, fe.start())
    assert fa and fa.start() - fe.start() < 400, q
    GUIDES.append({"fy": fy, "published": pub, "source": sid, "doc": f"{q} release",
                   "eps_guide": eps_range(fe.group(0)), "eps_adj": [float(fa.group(1)), float(fa.group(2))],
                   "rev_guide_usd_b": [float(mf.group(2)), float(mf.group(3))],
                   "quote": f"'{quote(p, mf.group(0))}'; '{quote(p, fe.group(0))}'"})
    PRINTS.append(pr)

# the year-ago quarter of every next-quarter guide, from its own release
for pr in PRINTS:
    g = pr["q_guide"]
    ya = f"Q{g['quarter'][1]} {int(g['quarter'][-4:]) - 1}"
    g["year_ago_m"], g["year_ago_source"] = SALES_Q[ya]

# ── each Q1-Q3 print against its 10-Q: net sales, income before income taxes and EPS equal (asserted; none differs) ──
for q, acc in TENQ.items():
    pr = next(x for x in PRINTS if x["quarter"] == q)
    p = path("tenq", acc, "10-Q__*.rows.txt")
    ls = text(p).split("\n")
    s = nums(next(l for l in ls if l.startswith("Net sales |") and len(nums(l)) >= 2))[:2]
    pl = nums(next(l for l in ls if re.match(PRE_RX + r" \|", l)))
    el = nums(next(l for l in ls if re.match(EPS_RX + r" \|", l)))
    assert s == [pr["raw"]["rev_m"], pr["raw"]["rev_prior_m"]], (q, s)
    assert pl[0] == pr["raw"]["pretax_m"] and abs(el[0]) == abs(pr["eps_q"]), (q, pl, el)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Q4 prints: the year's actuals (the AAPL FY2002 test and its mirror on a positive year)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REC = {}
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
    tax12 = row(r"Income tax expense \(benefit\) \|")
    yr_rep, yr_cc, yr_l = worldwide(p, s12)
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
        j = [i for i, l in enumerate(ls) if l.startswith("GAAP net income (loss) |") and cells(l)[-1] == e12[0]]
        assert len(j) == 1, (fy, j)
        j = j[0]
        gaap = cells(quote(p, ls[j]))
        lines = []
        for l in ls[j + 1:j + 14]:
            if l.startswith("Adjusted net income |"):
                adj = cells(quote(p, l))
                break
            if "|" in l and l.split("|")[0].strip():
                lines.append((l.split("|")[0].strip(), cells(quote(p, l))[2]))
        ni = gaap[2]
        assert abs(ni + sum(v for _, v in lines) - adj[2]) < 1.5, (fy, "the reconciliation adds up")
        items = [(n, v) for n, v in lines if n != "Amortization expense"]
        net_items = sum(v for _, v in items)
        without = ni + net_items
        dep = net_items > ni                               # the AAPL FY2002 test: one-off charges larger than the year's net income
        mir = -net_items > without                         # its mirror: one-off benefits larger than the income without them
        assert dep and not mir, (fy, "the range's two positive years are both distorted by their charges; decide another case first")
        rec = {"net_income_m": ni, "items_m": dict(items), "net_items_m": net_items,
               "amortization_m": dict(lines)["Amortization expense"], "adjusted": adj[3],
               "reading": ("summed: the one-off lines (every reconciliation line but the amortization expense, after tax) net to a "
                           "charge larger than the year's net income, so reported EPS is under half the year's EPS without them (the "
                           "AAPL FY2002 test): distorted, and no filing publishes the year excluding only them")}
        fa.update(eps_normalized=None, one_off_test=rec,
                  normalization_note=(f"FY{fy % 100:02d} is excluded (distorted: GAAP ${e12[0]:.2f} in the {pr['quarter']} release, its "
                                      f"listed one-offs net ${net_items:,.0f}M after tax against ${ni:,.0f}M of net income)."),
                  excluded_note=(f"distorted: GAAP ${e12[0]:.2f} a diluted share for the year in the {pr['quarter']} release "
                                 f"({pr['source']}), its listed one-offs (every reconciliation line but the amortization expense, which "
                                 f"recurs) net ${net_items:,.0f}M after tax against ${ni:,.0f}M of net income (the AAPL FY2002 test); the "
                                 f"adjusted ${adj[3]:.2f} also removes amortization expense, so no filing publishes the year excluding "
                                 "only one-offs; it is excluded as the latest year and then a gap (the NKE FY2018 and BSX rule)"))
        REC[fy] = rec
    pr["fy_actual"] = fa

# ── the FY2014 10-K restates the Q4 2014 print: the $600M Johnson & Johnson settlement charge, a recognized subsequent event ──
P8K_JJ = source("BX91", "0000885725-15-000004", "eightk", "EX-99.1__*.rows.txt",
                "Boston Scientific 8-K of 2015-02-17 (Items 1.01, 2.02, 8.01: the Johnson & Johnson settlement)",
                "the approximately $600 million pre-tax charge within the fourth quarter 2014 results (words: no per-share figure)")
JJ_Q = sent(P8K_JJ, r"Boston Scientific expects to record a pre-tax litigation-related charge of approximately \$600 million within its "
                    r"fourth quarter 2014 results as a recognized subsequent event\.")
pq = P10K[2014]
lsk = text(pq).split("\n")
qi = next(i for i, l in enumerate(lsk) if l.strip() == "QUARTERLY RESULTS OF OPERATIONS")
qb = lsk[qi:qi + 14]
assert qb[5].strip() == "2014"
qs = nums(quote(pq, next(l for l in qb if l.startswith("Net sales |"))))
qe = nums(quote(pq, next(l for l in qb if re.match(EPS_RX + r" \|", l))))
q4p = next(x for x in PRINTS if x["quarter"] == "Q4 2014")
assert qs[3] == q4p["raw"]["rev_m"] and qe[3] != q4p["eps_q"]
st14 = first_row(pq, PRE_RX, 3)                        # the FY2014 10-K's statement of operations: the year
nine = q4p["fy_actual"]["pretax_margin"] / 100 * q4p["fy_actual"]["revenue_usd_b"] * 1000 - q4p["raw"]["pretax_m"]   # the release's nine months
nine = round(nine)
pre_u = st14[0] - nine
assert pre_u == -554, pre_u                            # the Q4 2015 release prints the year-ago quarter at $(554)M
tm_u = pre_u / q4p["raw"]["rev_m"] * 100
tm0 = q4p["raw"]["pretax_prior_m"] / q4p["raw"]["rev_prior_m"] * 100
q4p["restated"] = [{"published": SOURCES["BX72"]["published"], "source": "BX72", "pretax_m": pre_u, "eps_q": qe[3],
                    "pretax_margin": round(tm_u, 2), "pretax_margin_bp": round((tm_u - tm0) * 100, 1),
                    "note": f"restated by the FY2014 10-K (the 8-K of 2015-02-17: '{JJ_Q}'): income before income taxes "
                            f"${q4p['raw']['pretax_m']:,.0f}M to $({-pre_u:,.0f})M (the year's $({-st14[0]:,.0f})M less the release's nine "
                            f"months), GAAP EPS {m_(q4p['eps_q'])} to {m_(qe[3])} (the 10-K's quarterly results); net sales unchanged"}]
# every other Q4 print equals its 10-K's quarterly results on net sales and EPS (asserted)
for fy in (2013, 2015, 2016):
    pq = P10K[fy]
    lsk = text(pq).split("\n")
    qi = next(i for i, l in enumerate(lsk) if l.strip() == "QUARTERLY RESULTS OF OPERATIONS")
    qb = lsk[qi:qi + 14]
    pr = next(x for x in PRINTS if x["quarter"] == f"Q4 {fy}")
    assert nums(next(l for l in qb if l.startswith("Net sales |")))[3] == pr["raw"]["rev_m"], fy
    assert nums(next(l for l in qb if re.match(EPS_RX + r" \|", l)))[3] == pr["eps_q"], fy

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Guides from 8-Ks, and the 8-Ks that add nothing to a guided number
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
P8K_RP = source("BX92", "0000885725-16-000037", "eightk", "8-K__*.rows.txt",
                "Boston Scientific 8-K of 2016-06-08 (Items 2.05 and 7.01: the 2016 restructuring program and updated GAAP guidance)",
                "the full year 2016 GAAP EPS guide, the revenue guide reaffirmed")
s1 = sent(P8K_RP, r"The Company reaffirms the full-year 2016 revenue guidance it provided on April 27, 2016 for estimated revenue to be "
                  r"in a range of \$8\.075 to \$8\.225 billion\.")
s2 = sent(P8K_RP, r"The Company now estimates full year income in accordance with generally accepted accounting principles in the United "
                  r"States \(GAAP\) to be in a range of \$0\.59 to \$0\.65 per share \(compared to prior guidance of \$0\.64 to \$0\.69\), "
                  r"and continues to estimate adjusted earnings, excluding [^.]*in a range of \$1\.06 to \$1\.10 per share\.")
GUIDES.append({"fy": 2016, "published": SOURCES["BX92"]["published"], "source": "BX92", "doc": "8-K of 2016-06-08",
               "eps_guide": [0.59, 0.65], "eps_adj": [1.06, 1.10], "rev_guide_usd_b": [8.075, 8.225], "quote": f"'{s1}'; '{s2}'"})
GUIDES.sort(key=lambda g: g["published"])

WORDS_8K = {  # source id: (accession, document, title, sentence regex)
    "BX93": ("0000885725-14-000012", "EX-99.1", "8-K of 2014-05-15 (the Bayer Interventional agreement)",
             r"The company currently expects the transaction to be immaterial to adjusted earnings per share in 2014, accretive by "
             r"approximately \$\.01 in 2015 and increasingly accretive thereafter\."),
    "BX94": ("0001104659-15-015457", "EX-99.1", "8-K of 2015-03-02 (the AMS urology portfolio agreement)",
             r"On an adjusted basis, the transaction is expected to be breakeven to adjusted earnings per share in 2015, accretive by at "
             r"least 3 cents in 2016, approximately 7 cents in 2017, and increasingly accretive thereafter\."),
    "BX95": ("0000885725-15-000014", "8-K_A", "8-K/A of 2015-05-06 (Item 7.01: the investor day slides corrected)",
             r"[^.]*contained an error on slides 22 and 143 related to organic revenue goals for 2017 and 2018-2019 and an error on slide "
             r"133 related to as reported revenue guidance for 2015\."),
    "BX96": ("0001104659-15-037235", "EX-99.1", "8-K of 2015-05-12 (Item 7.01: the debt redemption)",
             r"[^.]*\$0\.02 per share during the second quarter of 2015 associated with the redemption, which the company noted was not "
             r"included in the company’s previously announced GAAP earnings guidance\."),
    "BX97": ("0001104659-15-055638", "EX-99.1", "8-K of 2015-08-04 (the AMS acquisition completed)",
             r"On an adjusted basis, the transaction is expected to be breakeven to adjusted earnings per share in 2015, accretive by at "
             r"least 3 cents in 2016, approximately 7 cents in 2017 and increasingly accretive thereafter\."),
    "BX98": ("0000885725-16-000041", "8-K", "8-K of 2016-07-20 (the IRS transfer pricing settlement)",
             r"The Company does not expect to recognize any additional charges related to the resolution as the Company had previously "
             r"recorded sufficient reserves with respect to this controversy\."),
    "BX99": ("0001104659-16-146648", "EX-99.1", "8-K of 2016-09-27 (the EndoChoice agreement)",
             r"The acquisition is expected to be breakeven to Boston Scientific adjusted earnings per share in 2017, and accretive "
             r"thereafter\."),
    "BX100": ("0000885725-17-000010", "EX-99.1", "8-K of 2017-03-30 (the Symetis agreement)",
              r"On an adjusted basis, the transaction is expected to be immaterial in 2017, slightly accretive in 2018, and increasingly "
              r"accretive thereafter\."),
    "BX101": ("0000885725-17-000030", "EX-99.1", "8-K of 2017-10-11 (the Apama agreement)",
              r"On an adjusted basis, the transaction is expected to be immaterial to Boston Scientific adjusted earnings per share for "
              r"2017 and 2018\."),
    "BX102": ("0000885725-17-000043", "EX-99.1", "8-K of 2017-11-29 (the Lotus Edge delay)",
              r"Today's announcement is not expected to have a material financial impact to Boston Scientific fourth quarter or full "
              r"year 2017 guidance\."),
}
NOTHING = {"BX91": {"source": "BX91", "quote": JJ_Q}}
for sid, (acc, doc, title, rx) in WORDS_8K.items():
    p = source(sid, acc, "eightk", f"{doc}__*.rows.txt", f"Boston Scientific {title}", "words only: no guided number changes")
    m = re.search(rx, norm(text(p)))
    assert m, sid
    NOTHING[sid] = {"source": sid, "quote": quote(p, m.group(0))}
    if sid == "BX102":     # words on the FY2017 guide, no number: the last numeric range stands (the builder quotes them)
        NOTHING[sid].update(guide_fy=2017, published=SOURCES[sid]["published"], doc=title.split(" (")[0])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. History vintages: the FY2013-FY2016 10-Ks (each year from the latest 10-K that reports it, the ten fiscal years to the latest)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(fy):
    """Item 6: net sales, income before income taxes, diluted EPS, newest first (no share count in Item 6 from FY2013)."""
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
    """The segment note's net sales by geography: United States and the rest (Japan and other countries) of the core businesses'
    sales, this year and the year before (divested businesses outside both)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("United States |") and len(nums(l)) == 3 and ls[j + 1].startswith("Japan |"))
    u = nums(quote(p, ls[i]))[:2]
    ja = nums(quote(p, ls[i + 1]))[:2]
    ot = nums(quote(p, ls[i + 2]))[:2]
    assert ls[i + 2].startswith("Other countries |")
    tot = [num(x) for x in quote(p, ls[i + 3]).split("|")[:2]]          # the unlabelled total row: core businesses' net sales
    assert all(abs(u[j] + ja[j] + ot[j] - tot[j]) < 1.5 for j in range(2)), fy
    return u, [ja[0] + ot[0], ja[1] + ot[1]]


def cash_flow(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    k = [j for j, l in enumerate(ls) if l.startswith("Cash provided by operating activities |")][-1]    # the cash flow statement
    ocf = nums(quote(p, ls[k]))
    capex = nums(quote(p, next(l for l in ls[k:k + 10] if re.match(r"Purchases( of property, plant and equipment)?(, net of proceeds)? \|", l))))
    cash = nums(quote(p, next(l for l in ls if re.match(r"Cash and cash equivalents at end of (year|period) \|", l))))
    return ocf[0], capex[0], cash[0]


DIV_ROWS = ("Interventional Cardiology", "Peripheral Interventions", "Cardiac Rhythm Management", "Electrophysiology", "Endoscopy",
            "Urology and (?:Women’s|Pelvic) Health", "Neuromodulation", "Divested Businesses")


def divisions(fy):
    """The MD&A's net sales by global business table (the first one): the divisions that add to the worldwide figure."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if re.match(r"Interventional Cardiology \|", l) and len(nums(l)) >= 3)
    blk = ls[i:i + 16]
    out = []
    for name in DIV_ROWS:
        l = next(l for l in blk if re.match(name + r" \|", l))
        v = cells(quote(p, l))          # a dash is 0 (the divested businesses' later years)
        out.append((l.split(" |")[0], v[0], v[1]))
    ww = nums(quote(p, next(l for l in blk if re.match(r"(Worldwide|Net Sales) \|", l))))
    assert abs(sum(v for _, v, _ in out) - ww[0]) < 1.5 and abs(sum(v for _, _, v in out) - ww[1]) < 1.5, (fy, out, ww)
    return [(n, a, b) for n, a, b in out if a > 0]


WHY_PAT = (r"Boston Scientific Corporation is a worldwide developer, manufacturer and marketer of medical devices that are used in a "
           r"broad range of interventional medical specialties[^.]*\.")
DIV_PAT = {2013: r"We did not pay a cash dividend in 2013 or 2012, and currently do not intend to pay cash dividends\.",
           2014: r"We did not pay a cash dividend in 2014 or 2013, and currently do not intend to pay cash dividends\.",
           2015: r"We did not pay a cash dividend in 2015 or 2014, and currently we do not intend to pay cash dividends\.",
           2016: r"We did not pay a cash dividend in 2016 or 2015, and currently we do not intend to pay cash dividends\."}
BUY_PAT = {2013: (r"On January 25, 2013, our Board of Directors approved a new program authorizing the repurchase of up to \$1\.0 billion "
                  r"of our common stock\.",
                  r"As of December 31, 2013, we had approximately \$660 million remaining available under the 2013 share repurchase "
                  r"program\."),
           2014: (r"During 2014, we repurchased approximately 10 million shares of our common stock for \$125 million\.",
                  r"As of December 31, 2014, we had approximately \$535 million remaining available under the 2013 share repurchase "
                  r"program\."),
           2015: (r"We did not repurchases any shares of our common stock during 2015\.",
                  r"As of December 31, 2015, we had approximately \$535 million remaining available under the 2013 share repurchase "
                  r"program\."),
           2016: (r"We did not repurchase any shares of our common stock during 2016 or 2015\.",
                  r"As of December 31, 2016, we had approximately \$535 million remaining available under the 2013 share repurchase "
                  r"program\.")}
CLOUD_PAT = r"In April 2015, the FASB issued ASC Update No\. 2015-05, Intangibles ?- Goodwill and Other ?- Internal ?-Use Software"
V12 = BASE["history_vintages"][-1]
LOSS_Y = {2013: "Q4 2013", 2014: "Q4 2014", 2015: "Q4 2015"}
DIST_Y = {2016: "Q4 2016"}


def excl_note(y, fy):
    """The vintage's reason for an excluded year of 2013-2016."""
    r = next(p for p in PRINTS if p["quarter"] == f"Q4 {y}")
    e = FIVE[fy]["eps"][FIVE[fy]["years"].index(y)]
    if y == 2014:
        return (f"a loss: $({-e:.2f}) a diluted share in the FY{fy} 10-K, after the approximately $600 million Johnson & Johnson "
                "settlement charge recorded in the fourth quarter as a recognized subsequent event (the Q4 2014 release's GAAP $0.20 "
                f"was already distorted by its listed one-offs: {r['fy_actual']['normalization_note'][13:-2]}); the adjusted figure "
                "removes amortization expense, which recurs, so no filing publishes the year excluding only one-offs; excluded as the "
                "latest year and then a gap")
    if y in LOSS_Y:
        return (f"a loss: $({-e:.2f}) a diluted share (the {LOSS_Y[y]} release, then the FY{fy} 10-K); the adjusted figure removes "
                "amortization expense, which recurs, so no filing publishes the year excluding only one-offs; a loss has no P/E, so the "
                "year is excluded as the latest year and then a gap")
    t = r["fy_actual"]["one_off_test"]
    return (f"distorted: GAAP ${e:.2f} a diluted share (the Q4 {y} release, then the FY{fy} 10-K), its listed one-offs (every "
            f"reconciliation line but the amortization expense, which recurs) net ${t['net_items_m']:,.0f}M after tax against "
            f"${t['net_income_m']:,.0f}M of net income (the AAPL FY2002 test); the adjusted ${t['adjusted']:.2f} also removes amortization "
            "expense, so no filing publishes the year excluding only one-offs; excluded as the latest year and then a gap")


for y, q, s in ((2013, "Q4 2013", r"On a consolidated GAAP basis, net loss for the full year 2013 was \$121 million, or \(\$0\.09\) per share\."),
                (2014, "Q4 2014", r"On a consolidated GAAP basis, net income for the full year 2014 was \$267 million, or \$0\.20 per share\."),
                (2015, "Q4 2015", r"On a consolidated GAAP basis, net loss for the full year 2015 was \$239 million, or \$\(0\.18\) per share\."),
                (2016, "Q4 2016", r"On a consolidated GAAP basis, net income for the full year 2016 was \$347 million, or \$0\.25 per share\.")):
    sent(PREL[q], s)


def vintage(fy):
    p = P10K[fy]
    prev = VINT[-1] if VINT else V12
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
        assert y < 2011 or str(y) not in prev["eps_gaap"] or prev["eps_gaap"][str(y)] == five["eps"][j], (fy, y, "a restated EPS")
        assert str(y) not in prev["revenue_usd_b"] or prev["revenue_usd_b"][str(y)] == round(five["sales"][j] / 1000, 3) or y == fy - 1, (fy, y)
    for y, r in STMT[fy].items():
        shares[str(y)], sh_src[str(y)] = r[4], TENK_ID[fy]
        assert round(r[0] / 1000, 3) == rev[str(y)] and abs(r[2] - five["pretax"][five["years"].index(y)]) < 0.5, (fy, y)
    eps_n, basis = keep(prev["eps_normalized"]), keep(prev["eps_basis"])
    excl = keep(prev["eps_excluded"])
    for y in (2013, 2014, 2015, 2016):
        if y <= fy:
            excl[str(y)] = excl_note(y, fy)
    for y in excl:
        assert str(y) not in eps_n, (fy, y)
    eps_pub = keep(prev["eps_published"])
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
    if fy <= 2014:
        assert not clouds, (fy, "a 10-K that names the cloud")
        cloud_note = f"no Boston Scientific 10-K of FY2009-FY{fy} contains the word cloud (the FY{fy} 10-K read whole)"
    else:          # the FY2015 and FY2016 10-Ks: the word only in an accounting standard's title (fees paid in a cloud computing arrangement)
        assert all("cloud computing arrangement" in c.lower() for c in clouds), (fy, clouds)    # all of ASU 2015-05's paragraph
        cq = sent(p, CLOUD_PAT + r"[^.]*\.")
        cloud_note = (f"the FY{fy} 10-K's only cloud words are an accounting standard's title ('{cq}'), the accounting for fees a "
                      "customer pays in a cloud computing arrangement: no Boston Scientific 10-K names cloud computing as its market or "
                      "a competitor")
    b1, b2 = (sent(p, x) for x in BUY_PAT[fy])
    adj = [y for y in sorted(eps_n) if basis[y] != "GAAP"]
    adj_text = "; ".join(f"{y} ${eps_n[y]:.2f}" for y in adj)
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), *rev_src.values(), TENK_ID[fy]}, key=lambda s: int(s[2:])),
        "company": "Boston Scientific Corporation", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": V12["business_line"],
        "fiscal_year_ends": {y: f"{y}-12-31" for y in rev},
        "eps_gaap": eps_g, "eps_normalized": eps_n, "eps_basis": basis, "eps_sources": eps_src, "eps_published": eps_pub,
        "eps_excluded": excl,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "net sales",
        "diluted_shares_m": shares, "shares_sources": sh_src,
        "shares_note": "weighted average shares outstanding assuming dilution, millions (the statement of operations; Item 6 prints none)",
        "pe_window_start": f"{first}-01-01",
        "normalization": ("diluted EPS " + (f"at the company's net income per share excluding net special charges for {adj[0]}{'-' + adj[-1] if len(adj) > 1 else ''} ("
                                             + adj_text + "; the releases' special charges are one-offs, the ACN and SYK rule), " if adj else "")
                          + "GAAP from 2006, FY11 $0.29 kept (its listed one-offs, summed, are a net charge smaller than its net income); "
                          f"the ten fiscal years to the latest one, so {first - 1} leaves the history; "
                          + " ".join(f"FY{int(y) % 100:02d} is excluded (" + ("distorted by its listed one-offs, with no figure excluding "
                                     "only them)." if y == "2016" else "a loss with no figure excluding only one-offs).")
                                     for y in sorted(excl))),
        "adj_quotes": keep(V12["adj_quotes"]),
        "special_charges_quotes": V12["special_charges_quotes"],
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
        "groups": [[n, round(v_ / 1000, 3), pct(v_, v0) if v0 else None] for n, v_, v0 in sorted(grp, key=lambda x: -x[1])],
        "groups_basis": f"FY{fy % 100:02d} net sales by global business (FY{fy} 10-K, MD&A)",
        "geo_basis": "U.S. and the rest of the core businesses' net sales from the segment note's net sales by geography (divested "
                     "businesses outside both)",
        "why": f"'{quote(p, why_m.group(0))}' (FY{fy} 10-K, Item 1); no Boston Scientific 10-K of FY2006-FY{fy} calls the business cyclical",
        "cloud_note": cloud_note,
    }
    v["theme_reads"] = THEME_READS(fy, p)
    assert len(rev) == len(shares) == 10, (fy, sorted(rev), sorted(shares))
    return v


def THEME_READS(fy, p):
    """Each live theme of 2014-2017 read on the 10-K's own words (text only: none is in scope for a medical device maker)."""
    t = norm(text(p))
    out = {}
    ec = re.findall(r"[^.]*\be-?commerce\b[^.]*\.", t, re.I)
    st = re.findall(r"[^.]*\bstreaming\b[^.]*\.", t, re.I)
    cl = re.findall(r"[^.]*\b(?:climate change|greenhouse gas)[^.]*\.", t, re.I)
    out["ECOMMERCE"] = ("no e-commerce words" if not ec else f"{len(ec)} e-commerce sentence(s)")
    out["STREAMING"] = ("no streaming words" if not st else f"{len(st)} streaming sentence(s)")
    out["ENERGY_TRANSITION"] = (f"no oil, gas or coal reserves or refining of its own; " +
                                ("no climate change or greenhouse gas words" if not cl else
                                 f"'{quote(p, cl[0].strip())}' (the company's own operations, not reserves)"))
    assert not ec and not st, (fy, ec[:1], st[:1])
    return out


VINT = []
for fy in TENK:
    VINT.append(vintage(fy))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. Assemble: the base unchanged, the 2014-2017 facts appended
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
FACTS["_doc_2014_2017"] = ("2014-2017 appended by retro/generators/bsx/gen_bsx_1417.py from the FY2013-FY2016 10-Ks, the Q4 2013 to "
                           "Q3 2017 earnings releases, the 8-Ks of the range and the FY2014 10-K's restatement of the Q4 2014 print "
                           "(retro/README.md, 'BSX 2014-2017').")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINT
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["adds_nothing"] = {**BASE["adds_nothing"], **NOTHING}
for k in ("history_vintages", "prints", "guides"):
    assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
assert all(FACTS[k] == BASE0[k] for k in BASE0 if k not in ("sources", "history_vintages", "prints", "guides", "adds_nothing"))
assert all(FACTS["sources"][k] == v for k, v in BASE0["sources"].items())

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_bsx_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("BSX.json reproduced byte for byte" if same else "BSX.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_bsx_1417.json')}")
