#!/usr/bin/env python3
"""Append 2022-2026 to retro/facts/NOW.json from ServiceNow, Inc.'s own filings (edgar.py's converted documents). Every earlier fact is
asserted unchanged; nothing published after 2026-12-18 is read.

    python3 retro/tools/edgar.py index 1373715 <dir>
    python3 retro/tools/edgar.py fetch 1373715 <dir> --from 2022-01-01 --to 2026-12-19 --forms 10-K 10-Q 8-K 8-K/A
    python3 -I retro/generators/now/gen_now_2022.py --filings <dir>          # after gen_now.py and gen_now_2018.py
    python3 -I retro/tools/verbatim.py <dir>/checklist_now_2022.json

Raw figures come from labelled rows of named tables; rates, margins and tests are computed. What is new against 2018-2021:
  - every release states the next quarter's and the fiscal year's subscription revenue ranges and their growth in constant currency (its
    financial outlook tables); the GAAP operating margins are in the reconciliation of the guidance;
  - one-off tests on every line of the reconciliation's net income block that does not recur (2023: the mirror test excludes it);
  - the history holds ten fiscal years, so fiscal 2011 leaves with 2021; each year keeps the filing it comes from (eps_sources,
    shares_sources, excluded_sources), whose date sets its share basis;
  - the 5-for-1 split effective 2025-12-18 ('splits'): figures stay as each filing prints them, the builder puts them on one basis;
  - the repurchase programme ('buybacks'), each statement from its own filing;
  - the 10-K words on AI rivals ('events', GENAI).
"""
import argparse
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
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "NOW.json"))
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
FIRST, CUT = "2022-01-01", "2026-12-18"
CIK = 1373715
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NOW")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
_f = lambda t: retro_tool.split_factor(chart, dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat())      # back to the price as traded that day
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h * _f(t), l * _f(t), c * _f(t))
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
PXC = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}     # one share basis, for ratios
TDAYS = sorted(PX)
CHECK = {}
TEXT = {}

with open(A.sheet, encoding="utf-8") as fh:
    F = json.load(fh)
for k in ("prints", "guides", "history_vintages", "events", "splits"):          # a sheet already extended is cut back to 2012-2021 first
    F[k] = [x for x in F[k] if x["published"] < FIRST]
F["sources"] = {k: v for k, v in F["sources"].items() if v["published"] < FIRST}
F.pop("buybacks", None)
OLD = json.dumps(F, ensure_ascii=False)
assert (len(F["sources"]), len(F["prints"]), len(F["guides"]), len(F["history_vintages"])) == (48, 40, 36, 10)


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def find(p, pattern):
    """The first match of a regex in a filing's text (whitespace collapsed); the match goes to the checklist."""
    m = re.search(pattern, text(p)[0])
    assert m, (os.path.basename(p), pattern)
    CHECK.setdefault(p, []).append(m.group(0))
    return m


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (n of them, if given); returns (numbers, the row's text). The row goes
    to the checklist."""
    lines = text(p)[1]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        cells = [c for c in cells if c not in ("$", "")] if len(cells) > 1 else cells
        # a negative figure split over two cells by the converter ("($ | 0.08)") is joined back
        joined = []
        for c in cells[1:]:
            if joined and joined[-1] in ("(", "($") and c.endswith(")"):
                joined[-1] = "(" + c
            else:
                joined.append(c)
        if re.fullmatch(label, cells[0]) and joined and all(NUMCELL.match(c) for c in joined):
            vals = [num(c) for c in joined]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the 16:00 ET close)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert day <= CUT, acc
    return day, when


SOURCES = F["sources"]


def source(acc, title, supports, doc=None):
    sid = f"NW{len(SOURCES) + 1}"
    day, when = pub(acc)
    url = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc or ROWS[acc][4]}"
    SOURCES[sid] = {"published": day, "filed": when, "title": title, "url": url, "supports": supports}
    return sid


def pct(a, b):
    return (b / a - 1) * 100


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)


def derived(r):
    """A print's growth rates, margins and gaps from its raw published figures ($ thousands); the same function as build_now.py's."""
    gm, gm0 = (r["sales_k"] - r["cost_k"]) / r["sales_k"] * 100, (r["sales_prior_k"] - r["cost_prior_k"]) / r["sales_prior_k"] * 100
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    ox, ox0 = r["rd_k"] + r["sm_k"] + r["ga_k"], r["rd_prior_k"] + r["sm_prior_k"] + r["ga_prior_k"]
    return dict(sales_b=round(r["sales_k"] / 1e6, 6), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), sub_pct=r1(pct(r["sub_prior_k"], r["sub_k"])),
                deferred_pct=r1(pct(r["deferred_prior_k"], r["deferred_k"])) if r["deferred_prior_k"] is not None else None,
                gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
                opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])))


def money_m(x):
    x /= 1000                                   # $ thousands in the filings
    return f"${x:,.1f}M" if x >= 0 else f"$({-x:,.1f})M"


def eps_s(x):
    return f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


def groups(sub, sub0, ps, ps0):
    return [["Subscription", round(sub / 1e6, 6), r1(pct(sub0, sub))], ["Professional services and other", round(ps / 1e6, 6), r1(pct(ps0, ps))]]


def year_block(tag, rev, rev0, cor, oi, pti, tax, src_words):
    return {"prev_fy_op_margin": r2(oi / rev * 100), "prev_fy_op_margin_note": f"{tag} income (loss) from operations {money_m(oi)} / revenue {money_m(rev)}{src_words}",
            "prev_fy_pretax_margin": r2(pti / rev * 100),
            "prev_fy_pretax_margin_note": f"{tag} income (loss) before income taxes {money_m(pti)} / revenue {money_m(rev)}{src_words}",
            "prev_fy_gross_margin": r2((rev - cor) / rev * 100), "prev_fy_sales_growth": r1(pct(rev0, rev)),
            "tax_rate": round(tax / pti, 4), "tax_note": f"{tag} provision {money_m(tax)} on pre-tax {money_m(pti)}{src_words}"}


def pcts(s):
    """'31% - 32%', '27%' or '28% -29%' as [low, high]."""
    v = [float(x) for x in re.findall(r"([\d.]+) ?%", s)]
    assert 1 <= len(v) <= 2, s
    return [v[0], v[-1]]


def rng(s):
    """'$525 - $530 million' in $ thousands."""
    v = [float(x.replace(",", "")) * 1000 for x in re.findall(r"\$([\d,]+)", s)]
    assert len(v) == 2 and v[0] < v[1], s
    return v

# ═══════════════════════════ the earnings releases ═══════════════════════════
REL = [("0001373715-22-000006", 2021, 4), ("0001373715-22-000132", 2022, 1), ("0001373715-22-000239", 2022, 2), ("0001373715-22-000329", 2022, 3),
       ("0001373715-23-000016", 2022, 4), ("0001373715-23-000162", 2023, 1), ("0001373715-23-000323", 2023, 2), ("0001373715-23-000417", 2023, 3),
       ("0001373715-24-000009", 2023, 4), ("0001373715-24-000163", 2024, 1), ("0001373715-24-000269", 2024, 2), ("0001373715-24-000342", 2024, 3),
       ("0001373715-25-000007", 2024, 4), ("0001373715-25-000124", 2025, 1), ("0001373715-25-000274", 2025, 2), ("0001373715-25-000305", 2025, 3),
       ("0001373715-26-000005", 2025, 4), ("0001373715-26-000054", 2026, 1), ("0001373715-26-000072", 2026, 2), ("0001373715-26-000092", 2026, 3)]
PEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
NEXT = {1: "Q2 {y} print (the quarter ends in June)", 2: "Q3 {y} print (the quarter ends in September)",
        3: "Q4 {y} print (the quarter ends in December)", 4: "Q1 {y1} print (the quarter ends in March)"}
STMT, BAL = r"^Condensed Consolidated Statements of Operations$", r"^Condensed Consolidated Balance Sheets$"
REC, OUTL = r"^GAAP to Non-GAAP Reconciliation$", r"^Reconciliation of Non-GAAP Financial Guidance$"
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FN = r"(?: ?\(\d\))*"                                                                      # footnote marks after a label
PT = r"(?:Provision for|Provision for \(benefit from\)|\(Benefit from\) provision for)"
# the lines of the net income reconciliation that recur every year (kept in GAAP EPS, never a one-off)
RECUR = r"GAAP net income|Stock-based compensation|Amortization of purchased intangibles|Amortization of debt discount and issuance costs|" \
        r"Income tax expense effects related to the above adjustments|Income tax effects and adjustments" + FN + r"|Non-GAAP net income" + FN
WORD = {"Business combination and other related costs": "business combination and other related costs", "Other": "a loss on the 2022 Notes",
        "Release of a valuation allowance on deferred tax assets": "income tax benefit from the release of a valuation allowance",
        "Discrete income tax benefit from the release of a valuation allowance on deferred tax assets": "income tax benefit from the release of a valuation allowance",
        "Legal settlements": "legal settlements", "Impairment of assets": "impairment of assets", "Severance costs": "severance costs",
        "Contract termination costs": "contract termination costs", "(Gains)/losses on strategic investments, net": "gains on strategic investments"}
VA = "income tax benefit from the release of a valuation allowance"
PRE_SPLIT = "2025-12-18"
seen = {(p["fy"], p["q"]): p for p in F["prints"]}
guides, prints, restated = F["guides"], F["prints"], []
BUY = []
kept_tests = [("FY20", "$52.8M of charges against $118.5M of net income")]
t20 = seen[(2020, 4)]["fy_actual"]["one_off_test"]
assert (money_m(t20["charges_k"]), money_m(t20["net_income_k"])) == ("$52.8M", "$118.5M")


def norm_text(tests):
    return ("GAAP diluted EPS. Every year in the history passes both one-off tests, its listed one-off items being smaller than its net income: " +
            "; ".join(f"{a} {b}" for a, b in tests) + "; so each stays as published")


def blocks(lines):
    """The reconciliation's net income block: {label: numbers} and the rows."""
    k0 = next(i for i, l in enumerate(lines) if re.search(REC, l))
    k = next(i for i in range(k0, len(lines)) if lines[i] == "Net income:")
    out = []
    for l in lines[k + 1:k + 16]:
        cells = [c.strip() for c in l.split("|")]
        if len(cells) > 1:
            out.append((re.sub(FN + "$", "", cells[0]).strip(), [num(c) for c in cells[1:]], l))
        if re.match(r"Non-GAAP net income", l):
            return out
    raise AssertionError("no end of the net income block")


REP = {  # the repurchase sentence of each release (word for word), and what the programme is
    (2023, 3): "During the quarter, ServiceNow repurchased 500 thousand shares of its common stock for $282 million as part of its first-ever share repurchase program",
    (2023, 4): "During the quarter, ServiceNow repurchased 400,000 shares of its common stock for $256 million as part of its share repurchase program",
    (2024, 1): "During the quarter, the company repurchased 225,000 shares of its common stock for $175 million as part of its share repurchase program",
    (2024, 3): "ServiceNow repurchased approximately 272,000 shares of its common stock for $225 million as part of its share repurchase program",
    (2024, 4): "ServiceNow’s Board of Directors authorizes additional repurchases of up to $3 billion of common stock under share repurchase program",
    (2025, 1): "ServiceNow repurchased approximately 316,000 shares of its common stock for $298 million as part of its share repurchase program",
    (2025, 2): "ServiceNow repurchased approximately 381,000 shares of its common stock for $361 million as part of its share repurchase program",
    (2025, 3): "In Q3, ServiceNow repurchased approximately 644,000 shares of its common stock for $584 million as part of its share repurchase program",
    (2025, 4): "ServiceNow Board authorizes additional $5 billion under share repurchase program with the primary objective of managing the impact of dilution; "
               "ServiceNow plans imminent $2 billion accelerated share repurchase",
    (2026, 1): "ServiceNow repurchased approximately 20.1 million shares of common stock during Q1, with the primary objective of managing the impact of dilution, "
               "including 18.5 million shares through its previously announced $2B accelerated share repurchase",
}
EXTRA = {  # other words of a release that bear on the guide or the share count
    (2025, 3): [("the board approved a stock split, subject to the shareholders' vote on December 5, 2025",
                 "ServiceNow today announced that its Board of Directors approved a five-for-one split of the Company’s common stock.")],
    (2025, 4): [("the Q1 2026 and full-year 2026 subscription guides each include about 1 point of growth from Moveworks, bought on December 15, 2025",
                 "full-year 2026 subscription revenue growth guidance each include approximately 100bps of contribution from Moveworks")],
    (2026, 1): [("the Q2 2026 and full-year 2026 subscription guides each include about 1.25 points of growth from Armis, bought on April 20, 2026, which the release "
                 "expects to cost the year's operating margin about 0.75 points",
                 "FY 2026 subscription revenues growth guidance each include approximately 125 basis points of contribution from Armis"),
                (None, "ServiceNow closed its acquisition of Armis on April 20, 2026"),
                (None, "approximately 75 basis points to FY 2026 operating margin")],
}

for acc, fy, q in REL:
    quarter = f"Q{q} {fy}"
    p = path(acc, "EX-99.1__*.rows.txt")
    lines = text(p)[1]
    sid = source(acc, f"ServiceNow {quarter} earnings release (8-K, exhibit 99.1)",
                 f"the {quarter} statements of operations and balance sheet, the GAAP to non-GAAP reconciliation, the financial outlook and its reconciliation to GAAP",
                 doc=os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm"))
    day, when = pub(acc)
    cols = 4 if q > 1 else 2
    U = 1000                                                                                # statement cells ($ millions) to $ thousands
    k0 = next(i for i, l in enumerate(lines) if re.search(STMT, l))
    assert lines[k0 + 1] == "(in millions, except per share data)", quarter
    CHECK.setdefault(p, []).append(lines[k0 + 1])
    qd = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}[q]
    assert any(l.startswith(f"{qd}, {fy} | {qd}, {fy - 1}") for l in lines[k0:k0 + 6]), quarter
    g = lambda lab, a=STMT, n=cols: (lambda r: ([x * U for x in r[0]], r[1]))(row(p, lab, a, n=n))
    r = {"sub": g(r"Subscription"), "ps": g(r"Professional services and other"), "rev": g(r"Total revenues"), "cor": g(r"Total cost of revenues"),
         "sm": g(r"Sales and marketing"), "rd": g(r"Research and development"), "ga": g(r"General and administrative"), "opx": g(r"Total operating expenses"),
         "oi": g(r"Income from operations"), "pti": g(r"Income before income taxes"), "tax": g(PT + r" income taxes"), "ni": g(r"Net income")}
    eps = row(p, r"Net income per share - diluted" + FN, STMT, n=cols)
    shr = row(p, r"Weighted-average shares used to compute net income per share - diluted" + FN, STMT, n=cols)
    shares = shr[0]
    lo_, hi_ = (1000, 1060) if day >= PRE_SPLIT else (195, 215)
    assert all(lo_ < x < hi_ for x in shares), (quarter, shares)
    tol = 2 * U
    for j in range(cols):
        assert abs(r["sub"][0][j] + r["ps"][0][j] - r["rev"][0][j]) <= tol, quarter
        assert abs(r["sm"][0][j] + r["rd"][0][j] + r["ga"][0][j] - r["opx"][0][j]) <= tol, (quarter, j)
        assert abs(r["rev"][0][j] - r["cor"][0][j] - r["opx"][0][j] - r["oi"][0][j]) <= tol, (quarter, j)
        assert abs(r["pti"][0][j] - r["tax"][0][j] - r["ni"][0][j]) <= tol, (quarter, j)
        assert abs(r["ni"][0][j] / U / shares[j] - eps[0][j]) < 0.0201, (quarter, j, r["ni"][0][j] / U / shares[j], eps[0][j])
    gb = lambda lab: g(lab, BAL, 2)
    cur, lt = gb(r"Current portion of deferred revenue"), gb(r"Deferred revenue, less current portion")
    msec = (fy, q) >= (2025, 3)
    cash, inv = gb(r"Cash and cash equivalents"), ([gb(r"Marketable securities"), gb(r"Long-term marketable securities")] if msec else
                                                    [gb(r"Short-term investments"), gb(r"Long-term investments")])
    debt = gb(r"Long-term debt, net")
    std = next((gb(x) for x in (r"Current debt, net", r"Short-term debt, net") if any(re.match(x + r" \|", l) for l in lines)), None)
    debt_note = f"long-term debt {money_m(debt[0][0])}" + (f" and {money_m(std[0][0])} due within a year" if std and std[0][0] else "")
    prev, ago = prints[-1], seen[(fy - 1, q)]
    dprior = ago["raw"]["deferred_k"]
    if q == 4:
        assert cur[0][1] + lt[0][1] == dprior or abs(cur[0][1] + lt[0][1] - dprior) <= 1000, (quarter, cur, lt, dprior)
    raw = {"sales_k": r["rev"][0][0], "sales_prior_k": r["rev"][0][1], "sales_prev_q_k": prev["raw"]["sales_k"], "sub_k": r["sub"][0][0], "sub_prior_k": r["sub"][0][1],
           "cost_k": r["cor"][0][0], "cost_prior_k": r["cor"][0][1], "rd_k": r["rd"][0][0], "rd_prior_k": r["rd"][0][1], "sm_k": r["sm"][0][0],
           "sm_prior_k": r["sm"][0][1], "ga_k": r["ga"][0][0], "ga_prior_k": r["ga"][0][1], "op_income_k": r["oi"][0][0], "op_income_prior_k": r["oi"][0][1],
           "deferred_k": cur[0][0] + lt[0][0], "deferred_prior_k": dprior}
    for a_, b_ in (("sales_prior_k", "sales_k"), ("sub_prior_k", "sub_k"), ("cost_prior_k", "cost_k"), ("rd_prior_k", "rd_k"), ("sm_prior_k", "sm_k"),
                   ("ga_prior_k", "ga_k"), ("op_income_prior_k", "op_income_k")):
        if abs(raw[a_] - ago["raw"][b_]) > 1000:
            restated.append((quarter, a_, raw[a_], ago["raw"][b_]))
    k_ = 5 if day >= PRE_SPLIT > ago["published"] else 1                   # the release's own year-ago EPS after the split
    assert abs(eps[0][1] - ago["eps_q"] / k_) < 0.0051, (quarter, eps[0], ago["eps_q"])
    if k_ == 5:
        quote(p, "Prior period results have been retroactively adjusted to reflect the effects of the five-for-one stock split, which was effective December 17, 2025")
    rec = blocks(lines)
    assert rec[0][0] == "GAAP net income" and rec[0][1] == [x / U for x in r["ni"][0]], quarter
    odd = [(lab, v, l) for lab, v, l in rec if not re.fullmatch(RECUR, lab)]
    notes, notes0 = [], []
    for lab, v, l in odd:
        w = WORD[lab]
        CHECK[p].append(l)
        if lab == "Business combination and other related costs" or not (v[0] or v[1]):
            continue
        kind = "net income" if w == VA else "pre-tax income"
        for x, bag in ((v[0], notes), (v[1], notes0)):
            if x:
                art = "a " if w == VA else ""
                ww = w.replace("gains on", "losses on") if w.startswith("gains") and x > 0 else w
                bag.append(f"{kind} includes {art}{money_m(abs(x) * U)} {ww if w == VA or w.startswith('a loss') else 'of ' + ww}".replace("M a loss on", "M loss on").replace(
                    "includes $" if w.startswith("a loss") else "\0", "includes a $"))
    notes = notes + [f"a year earlier {n}" for n in notes0]
    for w, s in EXTRA.get((fy, q), []):
        quote(p, s)
        if w:
            notes.append(w)
    if msec and (fy, q) == (2025, 3):
        notes.append("the balance sheet now lists strategic investments on their own line, outside cash and marketable securities")
    cl = next(l for l in lines if re.match(r"Total revenues \| \$?[\d,]+ \| [\d.]+% \| \$?[\d,]+ \| [\d.]+%$", l))
    CHECK[p].append(cl)
    cc_ = num(cl.split("|")[4])
    assert abs(num(cl.split("|")[1]) - r["rev"][0][0] / U) <= 1, quarter
    mday = f"{MON[int(ROWS[acc][0][5:7]) - 1]} {int(ROWS[acc][0][8:10])}"
    pp = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": mday,
          "release_time": f"after the close on {mday}: 8-K {when}; public before the open of the next trading day",
          "period_end": f"{fy}-{PEND[q]}", "raw": raw,
          "rows": {**{k: v[1] for k, v in r.items()}, "eps": eps[1], "shares": shr[1], "def_current": cur[1], "def_long": lt[1], "cash": cash[1],
                   "notes": debt[1], "cc": cl, "one_offs": [l for _, _, l in odd], "other": [x[1] for x in ([std] if std else []) + inv]}, **derived(raw)}
    pp.update(eps_q=eps[0][0], eps_q_prior=eps[0][1], eps_note=f"GAAP diluted EPS {eps_s(eps[0][0])} vs {eps_s(eps[0][1])}",
              diluted_shares_m=float(shares[0]), shares_note=f"weighted diluted shares {shares[0]:,.1f}M",
              deferred_note=f"deferred revenue {money_m(raw['deferred_k'])} vs {money_m(dprior)} a year earlier (the {ago['quarter']} balance)",
              cash_b=round((cash[0][0] + sum(v[0][0] for v in inv)) / 1e6, 6), cash_label="Cash and marketable securities" if msec else "Cash and investments", debt_note=debt_note,
              next_print=NEXT[q].format(y=fy, y1=fy + 1), cash_return_text=None, note="; ".join(notes) or None, cc_sales_pct=cc_,
              sales_note=(f"revenue {money_m(raw['sales_k'])} vs {money_m(raw['sales_prior_k'])} a year earlier, {money_m(raw['sales_prev_q_k'])} the quarter before; "
                          f"subscription {money_m(raw['sub_k'])} vs {money_m(raw['sub_prior_k'])}"))
    if (fy, q) in REP:
        BUY.append({"published": day, "source": sid, "text": f"no dividend; '{quote(p, REP[(fy, q)])}' (the {quarter} release)"})
    if q == 4:                            # the full year extends the history until the 10-K
        a = {k: v[0][2] for k, v in r.items()}
        a0 = {k: v[0][3] for k, v in r.items()}
        eY, tag = eps[0][2], f"FY{fy % 100:02d}"
        act = {"fy": fy, "fy_label": tag, "eps_gaap": eY, "revenue_usd_b": round(a["rev"] / 1e6, 6), "diluted_shares_m": float(shares[2]),
               "groups": groups(a["sub"], a0["sub"], a["ps"], a0["ps"]), "groups_basis": f"{tag} revenue lines (the {quarter} release)", "shares_comparable": True,
               "sub_k": a["sub"], **year_block(tag, a["rev"], a0["rev"], a["cor"], a["oi"], a["pti"], a["tax"], " (the release)")}
        items = {}                        # the AAPL FY2002 test and its mirror, on every line of the reconciliation that does not recur
        for lab, v, l in odd:
            if v[2]:
                items[WORD[lab]] = [-v[2] * U, l]
        ben, cha = sum(v[0] for v in items.values() if v[0] > 0), -sum(v[0] for v in items.values() if v[0] < 0)
        t = {"items_k": {k: v[0] for k, v in items.items()}, "rows": [v[1] for v in items.values()], "net_income_k": a["ni"], "benefits_k": ben, "charges_k": cha,
             "without_benefits_k": a["ni"] - ben, "mirror_fails": ben > a["ni"] - ben, "charges_fail": cha > a["ni"]}
        act["one_off_test"] = t
        assert (t["mirror_fails"], t["charges_fail"]) == ((True, False) if fy == 2023 else (False, False)), t
        if t["mirror_fails"]:
            assert t["items_k"][VA] == ben
            ng = row(p, r"Non-GAAP net income per share - diluted", REC, n=4)
            pp["rows"]["non_gaap_eps"] = ng[1]
            act["excluded_note"] = (f"distorted by a one-off benefit: the GAAP {eps_s(eY)} a share includes a {money_m(ben)} income tax benefit from the release of a valuation "
                                    f"allowance, more than the {money_m(a['ni'] - ben)} of net income without it; the company's non-GAAP {eps_s(ng[0][2])} also removes "
                                    "stock-based compensation, which recurs")
        else:
            kept_tests.append((tag, f"{money_m(cha)} of charges against {money_m(a['ni'])} of net income"))
            act["normalization"] = norm_text(kept_tests)
        pp["fy_actual"] = act
    # ── the outlook: the next quarter's and the fiscal year's subscription revenue ranges, growth as stated, and the GAAP margins of the reconciliation ──
    nq, ny = q % 4 + 1, fy + (1 if q == 4 else 0)
    kq = next(i for i, l in enumerate(lines) if l.startswith(f"The following table summarizes our guidance for the {ORD[nq]} quarter {ny}"))
    ky = next(i for i in range(kq, len(lines)) if lines[i].startswith(f"The following table summarizes our guidance for the full-year {ny}"))
    ko = next(i for i, l in enumerate(lines) if re.search(OUTL, l))
    kt = next(i for i in range(ko, len(lines)) if lines[i].startswith("Twelve Months End"))
    assert kq < ky < ko < kt
    gd = {"published": day, "source": sid, "quarter": f"Q{nq} {ny}", "fy": ny, "q": nq, "line": "subscription revenues"}
    for pre, lo, hi, ro, rh, ago_sub in (("", kq, ky, ko, kt, seen[(ny - 1, nq)]["raw"]["sub_k"] if (ny - 1, nq) in seen else r["sub"][0][0]),
                                         ("fy_", ky, ky + 12, kt, len(lines), None)):
        CHECK[p].append(lines[lo])
        sr = next(l for l in lines[lo:hi] if l.startswith("Subscription revenues | $"))
        CHECK[p].append(sr)
        c_ = [x.strip() for x in sr.split("|")]
        gd[pre + "sub_k"] = rng(c_[1])
        if pre:                                # the year before: its own Q4 release, or this one
            ago_sub = r["sub"][0][2] if q == 4 else seen[(ny - 1, 4)]["fy_actual"]["sub_k"]
        gd[pre + "year_ago_sub_k"] = ago_sub
        gd[pre + "stated_growth_pct"] = pcts(c_[2])
        sp = [pct(ago_sub, x) for x in gd[pre + "sub_k"]]
        assert abs(sp[0] - gd[pre + "stated_growth_pct"][0]) < 0.76 and abs(sp[1] - gd[pre + "stated_growth_pct"][1]) < 0.76, (quarter, sp, sr)
        gd[pre + "row"], gd[pre + "cc_growth_pct"], gd[pre + "cc_basis"], gd[pre + "cc_row"] = sr, pcts(c_[3]), "stated", sr
        mr = next(l for l in lines[ro:rh] if re.match(r"GAAP operating margin \|", l))
        gd[pre + "gaap_margin_pct" if pre else "q_gaap_margin_pct"] = [num(mr.split("|")[1].replace("%", "").replace(" ", ""))]
        CHECK[p].append(mr)
    assert any(re.match(rf"{ {1: 'March 31', 2: 'June 30', 3: 'September 30', 4: 'December 31'}[nq] }, {ny}", l) for l in lines[ko:kt]), quarter
    assert any(l.startswith(f"December 31, {ny}") for l in lines[kt:kt + 3]), quarter
    guides.append(gd)
    prints.append(pp)
    seen[(fy, q)] = pp

# ═══════════════════════════ the 10-Ks ═══════════════════════════
K = [("0001373715-22-000024", 2021), ("0001373715-23-000035", 2022), ("0001373715-24-000030", 2023), ("0001373715-25-000010", 2024), ("0001373715-26-000007", 2025)]
FEES = ("Subscription revenues are primarily comprised of fees that give customers access to the ordered subscription service for both self-hosted offerings and "
        "cloud-based subscription offerings, and related standard and enhanced support and updates, if any, to the subscription service during the subscription term.")
BARR = "The markets for our enterprise cloud solutions are rapidly evolving and highly competitive, with relatively low barriers to entry."
HELP = ("We help global enterprises across industries, universities and governments to digitize their workflows—the individual tasks that need to be executed to get a "
        "job done.")
WORDS = {
    2021: (HELP, BARR), 2022: (HELP, BARR),
    2023: ("We are the end-to-end intelligent workflow automation platform for digital businesses.", BARR),
    2024: ("Our intelligent platform—the Now Platform—is a cloud-based solution that helps enterprises and organizations across public and private sectors digitize "
           "workflows, in line with our purpose of making the world work better for everyone.",
           "Our business is highly competitive, rapidly evolving and fragmented, and subject to disruptive technologies with low barriers to entry, to shifting customer "
           "needs and to frequent introductions of new products and services."),
    2025: ("ServiceNow delivers solutions that help public and private organizations govern, secure and manage artificial intelligence and digitalize and streamline "
           "workflows to drive collaboration, productivity and better experiences across the enterprise.",
           "We operate in a highly competitive and rapidly evolving market characterized by fragmentation, low barriers to entry, shifting customer needs and frequent "
           "introductions of new products and services."),
}
# the 10-K's own words on AI while it names no AI rival (the reading of GENAI before the FY2024 10-K)
AI_WORDS = {
    2021: "For example, our larger acquisitions in 2021 focused on bringing development and operations observability and additional AI capabilities to the Now Platform and "
          "across our suite of products.",
    2022: "keep pace with rapidly changing technological developments, such as AI, that may disrupt the enterprise software marketplace",
    2023: "keep pace with rapidly changing technological developments, such as AI, which may disrupt talent needs and the enterprise software marketplace",
}
AI_READ = {2021: "names AI only in its own products and in the rules on its use", 2022: "names AI as a development ServiceNow must keep pace with, and no AI rival",
           2023: "names AI in its own products and as a development ServiceNow must keep pace with, and no AI rival"}
HEAD24 = "A failure to innovate in response to rapidly evolving technological changes and in the midst of an intensely competitive market may harm our competitive position and business prospects."
HEAD25 = ("A failure to innovate and adapt how we offer our products in response to rapidly evolving technological changes and in the midst of an intensely competitive market "
          "may harm our competitive position and business prospects.")
RIVAL = {
    2024: (HEAD24, "Competition from cloud-based vendors may increase as they build business applications or AI powered automation solutions that compete with our products and services.",
           "With our recent software releases, we have combined the power of the Now Platform with new GenAI and agentic AI features, offered through Now Assist, to provide "
           "intelligent workflows throughout our customers’ businesses."),
    2025: (HEAD25, "Cloud-based and AI native vendors may build more business applications or AI powered automation solutions that compete with our products and services.",
           "We offer an innovative suite of products, including AI-powered applications, and services designed to automate workflows, integrate systems and empower "
           "employees, regardless of existing systems, cloud environments or collaboration tools."),
}
RIVAL_RE = r"(?i)(?:AI|artificial intelligence)[^.]{0,80}solutions that compete with|AI native vendors|AI companies"
DIVW = ("Our board of directors currently intends to retain any future earnings to support operations and to finance the growth and development of our business, and "
        "therefore does not intend to pay cash dividends on our common stock for the foreseeable future.")
THEME_RE = (r"\bcyclical\b|e-commerce|cord-cutting|\bstreaming\b|greenhouse|\boff-?shore\b|electric vehicle|cryptocurrenc|blockchain|bitcoin|GLP-1|obesity")
HITS = {2021: {"greenhouse"}, 2022: set(), 2023: set(), 2024: set(), 2025: {"streaming"}}
VINT, EVENTS = F["history_vintages"], F["events"]
price_checks = 0
yr_close = lambda y: PXC[max(d for d in TDAYS if d <= f"{y}-12-31")]
TEN = lambda d, fy: {y: v for y, v in d.items() if int(y) > fy - 10}


def purchases(p, year):
    """Average prices of the monthly repurchases a filing lists: each lies in that month's range of the price as traded, on the filing's share basis."""
    global price_checks
    lines, n = text(p)[1], 0
    k = next((i for i, l in enumerate(lines) if re.search(r"Average ?Price ?Paid ?Per ?Share", l) and l.startswith("Period")), None)
    if k is None:
        return 0
    day = pub(os.path.basename(os.path.dirname(p)))[0]
    for l in lines[k + 1:k + 4]:
        m = re.match(r"(January|February|March|April|May|June|July|August|September|October|November|December) 1 ?- ?\d+ \| ([\d,]+) \| ([\d,.]+) \|", l)
        if m:
            mm = "January February March April May June July August September October November December".split().index(m.group(1)) + 1
            ds = [d for d in TDAYS if d.startswith(f"{year}-{mm:02d}")]
            f_ = lambda d: 5 if d < PRE_SPLIT <= day else 1
            lo, hi = min(PX[d][1] / f_(d) for d in ds), max(PX[d][0] / f_(d) for d in ds)
            assert lo - 0.01 <= float(m.group(3).replace(",", "")) <= hi + 0.01, (p, l, lo, hi)
            CHECK.setdefault(p, []).append(l)
            n += 1
    price_checks += n
    return n


for acc, fy in K:
    p = path(acc, "10-K__*.rows.txt")
    lines = text(p)[1]
    sid = source(acc, f"ServiceNow FY{fy} 10-K", "the statements of operations, the business description, competition, seasonality, the listing and the dividend policy" + (
        ", the repurchase program" if fy >= 2023 else "") + (", the stock split" if fy == 2025 else ""))
    day = SOURCES[sid]["published"]
    # the statement of operations: from its line of years on, rows of three amounts (the discussion's tables carry growth rates)
    i0 = next(i for i, l in enumerate(lines) if l == f"{fy} | {fy - 1} | {fy - 2}" and lines[i + 1] == "Revenues:")

    def srow(lab, start=i0):
        for l in lines[start:]:
            m = l.split("|")
            if len(m) == 4 and "%" not in l and re.fullmatch(lab, m[0].strip()) and all(NUMCELL.match(c.strip()) for c in m[1:]):
                CHECK.setdefault(p, []).append(l)
                return [num(c) for c in m[1:]], l
        raise AssertionError((fy, lab))
    kk = {k: srow(lab) for k, lab in [("sub", r"Subscription"), ("ps", r"Professional services and other"), ("rev", r"Total revenues"), ("cor", r"Total cost of revenues"),
          ("oi", r"Income from operations"), ("pti", r"Income before income taxes"), ("tax", PT + r" income taxes"), ("ni", r"Net income")]}
    kk = {k: ([x * 1000 for x in v], l) for k, (v, l) in kk.items()}
    for j in range(3):
        assert abs(kk["sub"][0][j] + kk["ps"][0][j] - kk["rev"][0][j]) <= 1000, (fy, j)
        assert abs(kk["pti"][0][j] - kk["tax"][0][j] - kk["ni"][0][j]) <= 1000, (fy, j)
    ek = srow(r"Net income per share - diluted")
    sk = srow(r"Weighted-average shares used to compute net income per share - diluted")
    sh = [round(x / 1e3, 3) for x in sk[0]]
    act = seen[(fy, 4)]["fy_actual"]
    assert (act["eps_gaap"], act["revenue_usd_b"], act["sub_k"]) == (ek[0][0], round(kk["rev"][0][0] / 1e6, 6), kk["sub"][0][0]) and abs(act["diluted_shares_m"] - sh[0]) < 0.51, fy
    d1, d3 = (quote(p, w) for w in WORDS[fy])
    d2 = quote(p, FEES)
    div = quote(p, DIVW)
    seas = quote(p, "We have historically experienced seasonality in terms of when we enter into customer agreements" + (" for our services." if fy == 2021 else "."))
    lq = quote(p, "Our common stock is listed on the New York Stock Exchange under the symbol “NOW.”")
    T = text(p)[0]
    hits = {x.lower() for x in re.findall(THEME_RE, T, re.I)}
    assert hits == HITS[fy], (fy, hits)
    if fy == 2025:
        quote(p, "structured or unstructured, streaming or static")                       # a kind of data, no rival
    if fy == 2021:
        quote(p, "we announced our goal to achieve net-zero greenhouse gas emissions by 2030")   # its own emissions
    assert ("share repurchase program" in T.lower()) == (fy >= 2023), fy
    assert bool(re.search(RIVAL_RE, T)) == (fy >= 2024), (fy, re.findall(RIVAL_RE, T)[:3])
    if fy == 2023:                    # the one-off test again on the 10-K's own figure
        quote(p, "The decrease in the 2023 valuation allowance of $1.03 billion was primarily attributable to the $1.05 billion release of certain U.S. federal and state valuation allowance")
        assert 1050e3 > kk["ni"][0][0] - 1050e3
    op = srow(r"Net cash provided by operating activities")
    pg = next(l for l in lines if re.match(r"ServiceNow, Inc\. \| 100\.00 \|", l))
    CHECK[p].append(pg)
    for i, v in enumerate([float(x) for x in pg.split("|")[2:]], 1):
        assert abs(yr_close(fy - 5 + i) / yr_close(fy - 5) * 100 - v) < 0.02, (fy, i, v)
        price_checks += 1
    purchases(p, fy)
    old = VINT[-1]
    ys = [str(fy - i) for i in range(3)]
    e3 = dict(zip(ys, ek[0]))
    split = day >= PRE_SPLIT
    kept = {**{y: v for y, v in old["eps_normalized"].items()}, **{y: e3[y] for y in ys if y in old["eps_normalized"]}}
    esrc = {**{y: s for y, s in old["eps_sources"].items() if y in kept}, **{y: sid for y in ys if y in old["eps_normalized"]}}
    excl, xsrc = dict(old["eps_excluded"]), dict(old.get("excluded_sources", {y: old["revenue_sources"][y] for y in old["eps_excluded"]}))
    if "excluded_note" in act:
        excl[str(fy)], xsrc[str(fy)] = act["excluded_note"], sid
    else:
        kept[str(fy)], esrc[str(fy)] = ek[0][0], sid
    if fy == 2025:                    # the 10-K prints 2023 on the new share basis
        assert e3["2023"] == 1.68
        excl["2023"] = excl["2023"].replace("the GAAP $8.42 a share", "the GAAP $1.68 a share").replace("the company's non-GAAP $10.78 also removes", "the company's non-GAAP figure also removes")
        assert "$1.68" in excl["2023"] and "10.78" not in excl["2023"]
        xsrc["2023"] = sid
    kept, esrc, excl, xsrc = (dict(sorted(TEN(x, fy).items())) for x in (kept, esrc, excl, xsrc))
    assert not set(kept) & set(excl) and sorted(set(kept) | set(excl)) == [str(y) for y in range(fy - 9, fy + 1)], (fy, sorted(set(kept) | set(excl)))
    for y in ys:
        assert abs(e3[y] * (5 if split and int(y) < 2025 else 1) - seen[(int(y), 4)]["fy_actual"]["eps_gaap"]) < 0.026, (fy, y)
    rev_h = dict(sorted(TEN({**old["revenue_usd_b"], **{y: round(v / 1e6, 6) for y, v in zip(ys, kk["rev"][0])}}, fy).items()))
    shs = dict(sorted(TEN({**old["diluted_shares_m"], **dict(zip(ys, sh))}, fy).items()))
    ssrc = dict(sorted(TEN({**{y: old.get("shares_sources", old["revenue_sources"])[y] for y in old["diluted_shares_m"]}, **{y: sid for y in ys}}, fy).items()))
    c, c0 = {k: v[0][0] for k, v in kk.items()}, {k: v[0][1] for k, v in kk.items()}
    tag = f"FY{fy % 100:02d}"
    norm = norm_text([t for t in kept_tests if int(t[0][2:]) + 2000 <= fy])
    VINT.append({
        **{k: old[k] for k in ("kind", "margin_signal_name", "company", "exchange", "listed_symbol", "pe_window_start", "dividend_annual", "business_line")},
        "normalization": norm, "published": day, "sources": list(dict.fromkeys([sid] + [s for x in (esrc, xsrc, ssrc) for y, s in sorted(x.items(), reverse=True)] +
                                                                                 [s for s in old["sources"] if s in {**old["revenue_sources"]}.values() and int(s[2:]) != 25 and int(s[2:]) != 27])),
        "fy_label": tag, "doc": f"FY{fy} 10-K",
        "why": f"'{d1}' '{d2}' '{d3}' The FY{fy} 10-K names a season, not a cycle, in when customers sign: '{seas}'",
        "eps_normalized": kept, "eps_sources": esrc, "eps_excluded": excl, "excluded_sources": xsrc, "eps_first_excluded": {}, "revenue_usd_b": rev_h,
        "revenue_sources": dict(sorted(TEN({**old["revenue_sources"], **{y: sid for y in ys}}, fy).items())),
        "revenue_note": "as adjusted for Topic 606" + ("" if fy == 2025 else " from 2016, as first published for 2015 and earlier"),
        "diluted_shares_m": shs, "shares_sources": ssrc,
        "shares_note": ("2012's 73.9M are a weighted average that holds the pre-offering common stock for half the year, and are left out as not comparable; " if fy == 2021 else "") + (
            "a loss year's count is the basic one"),
        **year_block(tag, c["rev"], c0["rev"], c["cor"], c["oi"], c["pti"], c["tax"], ""),
        "cfo_b": round(op[0][0] / 1e3, 6), "cfo_label": tag,
        "dividend_note": f"no dividend: '{div}'", "cash_return_text": f"no dividend ('{div}') and no share repurchase program",
        "groups": groups(c["sub"], c0["sub"], c["ps"], c0["ps"]), "groups_basis": f"{tag} revenue lines", "sub_k": c["sub"], "listing_quote": lq,
        **({"ai_words": quote(p, AI_WORDS[fy]), "ai_read": AI_READ[fy]} if fy in AI_WORDS else {}),
        "rows": [v[1] for v in kk.values()] + [ek[1], sk[1], op[1]]})
    if fy in RIVAL:
        hd, rq, of = (quote(p, x) for x in RIVAL[fy])
        EVENTS.append({"published": day, "source": sid, "theme": "GENAI", "kind": "genai_company_acknowledged", "doc": f"FY{fy} 10-K", "heading": hd, "risk_quote": rq, "offering": of})

# the 10-Qs: only their monthly repurchase tables, as a test of the prices
for d in sorted(glob.glob(os.path.join(SP, "tenq", "0001373715-2[3-6]-*", "10-Q__*.rows.txt"))):
    purchases(d, 2000 + int(os.path.basename(os.path.dirname(d))[11:13]))

# ═══════════════════════════ the repurchase programme's first filing and the split ═══════════════════════════
B8 = "0001373715-23-000220"
p = path(B8, "8-K__*.rows.txt")
sid = source(B8, "ServiceNow 8-K on its first share repurchase program", "the authorization of up to $1.5 billion")
BUY.append({"published": SOURCES[sid]["published"], "source": sid, "text": "no dividend; '" + quote(
    p, "The ServiceNow Board has authorized a program to repurchase up to $1.5 billion of the Company’s common stock.") + "' (the 8-K of May 16, 2023)"})
F["buybacks"] = sorted(BUY, key=lambda x: x["published"])
S8 = "0001373715-25-000321"
p = path(S8, "8-K__*.rows.txt")
sid = source(S8, "ServiceNow 8-K on the shareholders' approval of a stock split", "the 5-for-1 split, its record date and the first day of trading on the new basis")
F["splits"].append({"published": SOURCES[sid]["published"], "source": sid, "effective": "2025-12-18", "ratio": 5, "label": "5-for-1",
                    "quote": quote(p, "Trading is expected to begin on a split-adjusted basis on or about December 18, 2025."),
                    "approved": quote(p, "approved an Amended and Restated Certificate of Incorporation of the Company (the “Amended and Restated Charter”) to effect a 5-for-1 stock split")})
booked = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}
assert booked == {"2025-12-18": 5.0}, booked

# ═══════════════════════════ nothing earlier changed ═══════════════════════════
O = json.loads(OLD)
for k, v in O.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k == "sources":
        assert {x: F[k][x] for x in v} == v
    elif k != "_doc":
        assert F[k] == v, k
if "gen_now_2022.py" not in O["_doc"]:
    F["_doc"] = O["_doc"].replace("(to 2017) and gen_now_2018.py (2018-2021) from", "(to 2017), gen_now_2018.py (2018-2021) and gen_now_2022.py (2022-2026) from")
assert "gen_now_2022.py" in F["_doc"]
assert all(v["published"] <= CUT for v in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "NOW.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(F, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_now_2022.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(SOURCES)} sources, {len(prints)} prints, {len(VINT)} vintages, {len(guides)} guides, {len(BUY)} repurchase facts; checklist {ck} "
      f"({sum(len(v) for v in CHECK.values())} strings); {price_checks} year-end ratios and monthly average prices match")
print("year-ago cells that differ from that quarter's own release:", restated)
for g_ in guides[36:]:
    print(g_["published"], g_["quarter"], g_["sub_k"], g_["year_ago_sub_k"], g_["cc_growth_pct"], g_["fy_sub_k"], g_["fy_cc_growth_pct"], g_["q_gaap_margin_pct"], g_["fy_gaap_margin_pct"])
for v in VINT[10:]:
    print(v["published"], v["fy_label"], v["eps_normalized"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["sources"], {y: t[:70] for y, t in v["eps_excluded"].items() if y > "2018"})
for x in prints[40:]:
    print(x["published"], x["quarter"], x["sales_pct"], x["cc_sales_pct"], x["sub_pct"], x["deferred_pct"], x["gross_margin_bp"], x["opex_gap_pp"], x["op_margin_bp"], x["eps_q"], x["eps_q_prior"], x["cash_b"], x["debt_note"], "|", x["note"])
for y in range(2021, 2026):
    print(y, {k: v for k, v in seen[(y, 4)]["fy_actual"]["one_off_test"].items() if k != "rows"})
