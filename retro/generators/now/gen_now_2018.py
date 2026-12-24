#!/usr/bin/env python3
"""Append 2018-2021 to retro/facts/NOW.json from ServiceNow, Inc.'s own filings (edgar.py's converted documents). Every earlier fact is
asserted unchanged; nothing published after 2021-12-31 is read.

    python3 retro/tools/edgar.py index 1373715 <dir>
    python3 retro/tools/edgar.py fetch 1373715 <dir> --from 2018-01-01 --to 2022-01-01 --forms 10-K 10-Q 8-K
    python3 -I retro/generators/now/gen_now_2018.py --filings <dir>          # after gen_now.py (any sheet that starts with its facts)
    python3 -I retro/tools/verbatim.py <dir>/checklist_now_2018.json

Raw figures come from labelled rows of named tables; rates, margins and tests are computed. What is new against 2012-2017:
  - guides: from the Q4 2017 release only subscription revenue is guided. Each guide holds that range, the year-ago figure and the growth in
    constant currency as the release's reconciliation states it (from the Q2 2021 release: computed from the currency effect it states);
  - the releases of 2021-01-27 and 2021-04-28 give no outlook in figures: the print then carries total revenue growth in constant currency;
  - Topic 606: each 2018 release restates its own year-ago column. A quarter-end deferred revenue balance of 2017 is restated for December only;
  - one-off tests of the profitable years (2019: the mirror test excludes it; 2020 passes both tests);
  - statements in thousands of dollars, from the Q1 2021 release in millions.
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
FIRST, CUT = "2018-01-01", "2021-12-31"
CIK = 1373715
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NOW")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
_basis = retro_tool.split_factor(chart, "2012-06-29")      # Yahoo's series back to the price as traded
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h * _basis, l * _basis, c * _basis)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK = {}
TEXT = {}

with open(A.sheet, encoding="utf-8") as fh:
    F = json.load(fh)
for k in ("prints", "guides", "history_vintages"):          # a sheet already extended is cut back to 2012-2017 first
    F[k] = [x for x in F[k] if x["published"] < FIRST]
F["sources"] = {k: v for k, v in F["sources"].items() if v["published"] < FIRST}
OLD = json.dumps(F, ensure_ascii=False)
assert (len(F["sources"]), len(F["prints"]), len(F["guides"]), len(F["history_vintages"])) == (28, 24, 22, 6)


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
REL = [("0001157523-18-000166", 2017, 4), ("0001157523-18-000805", 2018, 1), ("0001373715-18-000153", 2018, 2), ("0001373715-18-000191", 2018, 3),
       ("0001373715-19-000006", 2018, 4), ("0001373715-19-000105", 2019, 1), ("0001373715-19-000200", 2019, 2), ("0001373715-19-000265", 2019, 3),
       ("0001373715-20-000008", 2019, 4), ("0001373715-20-000098", 2020, 1), ("0001373715-20-000189", 2020, 2), ("0001373715-20-000255", 2020, 3),
       ("0001373715-21-000008", 2020, 4), ("0001373715-21-000111", 2021, 1), ("0001373715-21-000200", 2021, 2), ("0001373715-21-000288", 2021, 3)]
NO_OUTLOOK = {(2020, 4), (2021, 1)}
PEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
NEXT = {1: "Q2 {y} print (the quarter ends in June)", 2: "Q3 {y} print (the quarter ends in September)",
        3: "Q4 {y} print (the quarter ends in December)", 4: "Q1 {y1} print (the quarter ends in March)"}
STMT, BAL = r"^Condensed Consolidated Statements of Operations$", r"^Condensed Consolidated Balance Sheets$"
REC, OUTL = r"^GAAP to Non-GAAP Reconciliation$", r"^Reconciliation of Non-GAAP Financial Guidance$"
ORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
PT, IL = r"(?:Provision for|Benefit from|Provision for \(benefit from\)|\(Benefit from\) provision for)", r"(?:Loss|Income|Income \(loss\))"
NIL = r"[Nn]et (?:loss|income|income \(loss\))"
seen = {(p["fy"], p["q"]): p for p in F["prints"]}
restated, guides, prints = [], F["guides"], F["prints"]
NI_BLOCK = r"^Net income(?: \(loss\))?:$"             # the reconciliation's net income block
VA_WORDS = r"Income tax benefit from the release of a valuation allowance on the deferred tax assets(?: \(3\))?"

for acc, fy, q in REL:
    quarter = f"Q{q} {fy}"
    p = path(acc, "EX-99.1__*.rows.txt")
    lines = text(p)[1]
    sid = source(acc, f"ServiceNow {quarter} earnings release (8-K, exhibit 99.1)",
                 f"the {quarter} statements of operations and balance sheet, the GAAP to non-GAAP reconciliation" +
                 ("" if (fy, q) in NO_OUTLOOK else ", the financial outlook and its reconciliation to GAAP"),
                 doc=os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm"))
    day, when = pub(acc)
    cols = 4 if q > 1 else 2
    unit = next(l for l in lines if l.startswith("(in "))
    U = 1000 if unit.startswith("(in millions") else 1                                    # statement cells to $ thousands
    SU = 1e6 if "except share and per share" in unit else 1e3 if U == 1 else 1             # share cells to millions
    assert U == (1000 if (fy, q) >= (2021, 1) else 1)
    CHECK.setdefault(p, []).append(unit)
    g = lambda lab, a=STMT, n=cols: (lambda r: ([x * U for x in r[0]], r[1]))(row(p, lab, a, n=n))
    r = {"sub": g(r"Subscription"), "ps": g(r"Professional services and other"), "rev": g(r"Total revenues"), "cor": g(r"Total cost of revenues"),
         "sm": g(r"Sales and marketing"), "rd": g(r"Research and development"), "ga": g(r"General and administrative"), "opx": g(r"Total operating expenses"),
         "oi": g(IL + r" from operations"), "pti": g(IL + r" before income taxes"), "tax": g(PT + r" income taxes"), "ni": g(NIL)}
    eps = row(p, NIL + r" per share - (?:basic and )?diluted", STMT, n=cols)
    shr = row(p, r"Weighted-average shares used to compute " + NIL + r" per share - (?:basic and )?diluted", STMT, n=cols)
    shares = [x / SU for x in shr[0]]
    assert all(abs(x) < 5 for x in eps[0]) and all(160 < x < 210 for x in shares), (quarter, eps, shares)
    tol = 2 * U
    for j in range(cols):
        assert abs(r["sub"][0][j] + r["ps"][0][j] - r["rev"][0][j]) <= tol, quarter
        assert (fy, q) == (2017, 4) or abs(r["sm"][0][j] + r["rd"][0][j] + r["ga"][0][j] - r["opx"][0][j]) <= tol, (quarter, j)
        assert abs(r["rev"][0][j] - r["cor"][0][j] - r["opx"][0][j] - r["oi"][0][j]) <= tol, (quarter, j)
        assert abs(r["pti"][0][j] - r["tax"][0][j] - r["ni"][0][j]) <= tol, (quarter, j)
        assert abs(r["ni"][0][j] / 1000 / shares[j] - eps[0][j]) < 0.0101 + 0.6 * U / 1000 / shares[j], (quarter, j)
    gb = lambda lab: g(lab, BAL, 2)
    cur, lt = gb(r"Current portion of deferred revenue"), gb(r"Deferred revenue, less current portion")
    cash, inv = gb(r"Cash and cash equivalents"), [gb(r"Short-term investments"), gb(r"Long-term investments")]
    debt = cvc = None
    if (fy, q) >= (2020, 3):
        debt = gb(r"Long-term debt(?:, net)?")
        debt_note = f"long-term debt {money_m(debt[0][0])}"
    else:
        debt = gb(r"Convertible senior notes, net")
        if (fy, q) < (2018, 4):
            cvc = gb(r"Current portion of convertible senior notes, net")
        debt_note = f"convertible senior notes {money_m(debt[0][0])}" + (f" and {money_m(cvc[0][0])} current" if cvc else "") + " net"
    prev, ago = prints[-1], seen[(fy - 1, q)]
    # the year-ago deferred revenue: that quarter's own release; for Q4 2018 the release's own December 31, 2017 column on Topic 606
    dprior, dsrc = ago["raw"]["deferred_k"], f"the {ago['quarter']} balance"
    if q == 4:
        col0 = cur[0][1] + lt[0][1]
        if fy == 2018:
            assert col0 != dprior
            dprior, dsrc = col0, "December 31, 2017, as adjusted for Topic 606 in the release"
        else:
            assert col0 == dprior, quarter
    elif fy == 2018:
        dsrc = f"the {ago['quarter']} balance as first published, before Topic 606"
    raw = {"sales_k": r["rev"][0][0], "sales_prior_k": r["rev"][0][1], "sales_prev_q_k": prev["raw"]["sales_k"], "sub_k": r["sub"][0][0], "sub_prior_k": r["sub"][0][1],
           "cost_k": r["cor"][0][0], "cost_prior_k": r["cor"][0][1], "rd_k": r["rd"][0][0], "rd_prior_k": r["rd"][0][1], "sm_k": r["sm"][0][0],
           "sm_prior_k": r["sm"][0][1], "ga_k": r["ga"][0][0], "ga_prior_k": r["ga"][0][1], "op_income_k": r["oi"][0][0], "op_income_prior_k": r["oi"][0][1],
           "deferred_k": cur[0][0] + lt[0][0], "deferred_prior_k": dprior}
    for a_, b_ in (("sales_prior_k", "sales_k"), ("sub_prior_k", "sub_k"), ("cost_prior_k", "cost_k"), ("rd_prior_k", "rd_k"), ("sm_prior_k", "sm_k"),
                   ("ga_prior_k", "ga_k"), ("op_income_prior_k", "op_income_k")):
        if abs(raw[a_] - ago["raw"][b_]) > (1000 if U == 1000 else 0):
            restated.append((quarter, a_, raw[a_], ago["raw"][b_]))
            assert fy == 2018, restated[-1]                                # only Topic 606 restates a year-ago column
    notes = []
    if fy == 2018:
        quote(p, "As adjusted to reflect the impact of the full retrospective adoption of Topic 606.")
        notes.append("the year-ago column is as adjusted for the new revenue standard (Topic 606)" + (
            ", the quarter before is as first published" if q == 1 else ""))
    extra = {}
    if fy == 2019 and q == 4:
        va = row(p, VA_WORDS, REC, n=4)
        assert va[0] == [-574150, 0, -574150, 0]
        extra["valuation_allowance"] = va[1]
        notes.append(f"net income includes a $574M one-time income tax benefit from the release of a valuation allowance")
    if (fy, q) in ((2020, 3), (2020, 4)):
        ex = row(p, r"Loss on extinguishment of 2022 Notes", REC, n=4)
        extra["extinguishment"] = ex[1]
        notes.append(f"pre-tax income includes a {money_m(ex[0][0])} loss on extinguishment of the 2022 Notes" + (
            "; the year-ago EPS includes the one-time income tax benefit" if q == 4 else ""))
    cc = row(p, r"Non-GAAP adjusted total revenues ?\(1\)", REC, n=4 if q > 1 else 2)
    mday = f"{MON[int(ROWS[acc][0][5:7]) - 1]} {int(ROWS[acc][0][8:10])}"
    ssrc = "a loss quarter's count is the basic one" if eps[0][0] < 0 else None
    pp = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": mday,
          "release_time": f"after the close on {mday}: 8-K {when}; public before the open of the next trading day",
          "period_end": f"{fy}-{PEND[q]}", "raw": raw,
          "rows": {**{k: v[1] for k, v in r.items()}, "eps": eps[1], "shares": shr[1], "def_current": cur[1], "def_long": lt[1], "cash": cash[1],
                   "notes": debt[1], "cc": cc[1], **extra, "other": [x[1] for x in ([cvc] if cvc else []) + inv]}, **derived(raw)}
    pp.update(eps_q=eps[0][0], eps_q_prior=eps[0][1], eps_note=f"GAAP diluted EPS {eps_s(eps[0][0])} vs {eps_s(eps[0][1])}",
              diluted_shares_m=round(shares[0], 3), shares_note=f"weighted diluted shares {shares[0]:.1f}M" + (f" ({ssrc})" if ssrc else ""),
              deferred_note=f"deferred revenue {money_m(raw['deferred_k'])} vs {money_m(dprior)} a year earlier ({dsrc})",
              cash_b=round((cash[0][0] + sum(v[0][0] for v in inv)) / 1e6, 6), cash_label="Cash and investments", debt_note=debt_note,
              next_print=NEXT[q].format(y=fy, y1=fy + 1), cash_return_text=None, note="; ".join(notes) or None,
              cc_sales_pct=cc[0][1],
              sales_note=(f"revenue {money_m(raw['sales_k'])} vs {money_m(raw['sales_prior_k'])} a year earlier, {money_m(raw['sales_prev_q_k'])} the quarter before; "
                          f"subscription {money_m(raw['sub_k'])} vs {money_m(raw['sub_prior_k'])}"))
    if fy == 2017:
        rep = row(p, r"Repurchases and retirement of common stock from stockholders", n=4)
        assert rep[0][2] == -55000 and rep[0][0] == 0
        pp["rows"]["repurchase"] = rep[1]
        pp["cash_return_text"] = f"no dividend; {money_m(55000)} of common stock repurchased in Q2 2017 with the convertible notes; no repurchase program"
    elif any(re.match(r"Repurchases? .*common stock.*\|", l) for l in lines):
        rep = row(p, r"Repurchases and retirement of common stock", n=cols)
        assert fy == 2018 and rep[0][0] == 0 and (cols == 2 or rep[0][2] == 0), (quarter, rep)
    if q == 4:                            # the full year extends the history until the 10-K
        a = {k: v[0][2] for k, v in r.items()}
        a0 = {k: v[0][3] for k, v in r.items()}
        eY, tag = eps[0][2], f"FY{fy % 100:02d}"
        act = {"fy": fy, "fy_label": tag, "eps_gaap": eY, "revenue_usd_b": round(a["rev"] / 1e6, 6), "diluted_shares_m": round(shares[2], 3),
               "groups": groups(a["sub"], a0["sub"], a["ps"], a0["ps"]), "groups_basis": f"{tag} revenue lines (the {quarter} release)", "shares_comparable": True,
               "sub_k": a["sub"], **year_block(tag, a["rev"], a0["rev"], a["cor"], a["oi"], a["pti"], a["tax"], " (the release)")}
        if eY < 0:
            act["excluded_note"] = f"a GAAP loss of {eps_s(eY)} a share, which has no P/E; the company's non-GAAP figures also remove stock-based compensation, which recurs"
        else:                             # the AAPL FY2002 test and its mirror, on the items the release's reconciliation lists
            ben, cha, items = 0, 0, {}
            bc = row(p, r"Business combination and other related costs", REC, NI_BLOCK, n=4)
            items["business combination and other related costs"] = [-bc[0][2], bc[1]]
            for lab, nm in ((VA_WORDS, "income tax benefit from the release of a valuation allowance"), (r"Loss on extinguishment of 2022 Notes", "loss on extinguishment of the 2022 Notes")):
                try:
                    x = row(p, lab, REC, NI_BLOCK, n=4)
                except AssertionError:
                    continue
                if x[0][2]:
                    items[nm] = [-x[0][2], x[1]]
            ben, cha = sum(v[0] for v in items.values() if v[0] > 0), -sum(v[0] for v in items.values() if v[0] < 0)
            t = {"items_k": {k: v[0] for k, v in items.items()}, "rows": [v[1] for v in items.values()], "net_income_k": a["ni"], "benefits_k": ben, "charges_k": cha,
                 "without_benefits_k": a["ni"] - ben, "mirror_fails": ben > a["ni"] - ben, "charges_fail": cha > a["ni"]}
            act["one_off_test"] = t
            assert (t["mirror_fails"], t["charges_fail"]) == ((True, False) if fy == 2019 else (False, False)), t
            if t["mirror_fails"]:
                quote(p, "Full-year 2019 GAAP net income was impacted by a $574 million one-time income tax benefit from the release of a valuation allowance on our deferred tax assets.")
                ng = row(p, r"Non-GAAP net income per share - diluted", REC, n=4)
                pp["rows"]["non_gaap_eps"] = ng[1]
                act["excluded_note"] = (f"distorted by a one-off benefit: the GAAP {eps_s(eY)} a share includes a $574M income tax benefit from the release of a valuation "
                                        f"allowance, more than the {money_m(a['ni'] - ben)} of net income without it; the company's non-GAAP {eps_s(ng[0][2])} also removes "
                                        "stock-based compensation, which recurs")
            else:
                act["normalization"] = ("GAAP diluted EPS. Fiscal 2011 is the year to June 30, 2011, with the revenue accounting change of July 1, 2010 left in as published; "
                                        f"{tag} is the calendar year, whose listed one-off items ({money_m(cha)} of pre-tax charges: the loss on extinguishment of the 2022 Notes "
                                        f"and business combination costs) are less than its {money_m(a['ni'])} of net income, so it stays as published")
        if fy == 2018:                    # the release restates 2017 on Topic 606
            act["restates"] = {"fy": 2017, "revenue_usd_b": round(a0["rev"] / 1e6, 6), "eps_gaap": eps[0][3],
                               "excluded_note": f"a GAAP loss of {eps_s(eps[0][3])} a share (as adjusted for Topic 606), which has no P/E; the company's non-GAAP figures also "
                                                "remove stock-based compensation, which recurs",
                               "revenue_note": "2011 is the calendar year (unaudited) that the FY2012 and FY2013 10-Ks set beside 2012; 2017 is as adjusted for Topic 606 in "
                                               f"the {quarter} release, 2016 and earlier as first published"}
        pp["fy_actual"] = act
    # ── the outlook: subscription revenue, the next quarter's range and the fiscal year's, with the GAAP margins of the reconciliation ──
    nq, ny = q % 4 + 1, fy + (1 if q == 4 else 0)
    if (fy, q) in NO_OUTLOOK:
        assert not any(re.search(OUTL, l) or l.startswith("Subscription revenues | $1,") and " - $" in l for l in lines), quarter
        pp["no_outlook_quote"] = quote(p, "ServiceNow will provide forward-looking guidance in connection with this quarterly announcement on its earnings conference call and webcast")
    else:
        k0 = next(i for i, l in enumerate(lines) if re.search(OUTL, l))
        ky = next(i for i in range(k0, len(lines)) if lines[i].startswith("Twelve Months Ended"))
        assert not any("total revenues |" in l and "$" in l and not l.startswith(("Non-GAAP", "GAAP net", "Purchases")) for l in lines[k0:]), quarter     # no total revenue range
        gd = {"published": day, "source": sid, "quarter": f"Q{nq} {ny}", "fy": ny, "q": nq, "line": "subscription revenues"}
        for pre, lo, hi in (("", k0, ky), ("fy_", ky, len(lines))):
            blk = lines[lo:hi]
            sr = next(l for l in blk if re.match(r"GAAP subscription revenues(?:\(1\))? \|", l))
            c_ = [x.strip() for x in sr.split("|")]
            gd[pre + "sub_k"], gd[pre + "year_ago_sub_k"] = rng(c_[1]), float(re.sub(r"[^\d.]", "", c_[2])) * 1000
            stated = pcts(c_[3])
            sp = [pct(gd[pre + "year_ago_sub_k"], x) for x in gd[pre + "sub_k"]]
            assert abs(sp[0] - stated[0]) < 1.01 and abs(sp[1] - stated[1]) < 1.01, (quarter, sp, stated)
            gd[pre + "stated_growth_pct"] = stated
            i_ = blk.index(sr)
            gd[pre + "row"] = sr
            CHECK[p].append(sr)
            adj = [l for l in blk if re.match(r"Non-GAAP adjusted subscription revenues ?\(1\) \|", l)]
            if adj:
                gd[pre + "cc_growth_pct"], gd[pre + "cc_basis"], gd[pre + "cc_row"] = pcts(adj[0].split("|")[-1]), "stated", adj[0]
                ar = [pct(gd[pre + "year_ago_sub_k"], x) for x in rng(adj[0].split("|")[1])]
                assert abs(ar[0] - gd[pre + "cc_growth_pct"][0]) < 1.01 and abs(ar[1] - gd[pre + "cc_growth_pct"][1]) < 1.01, (quarter, ar)
            else:
                fx = blk[i_ + 1]
                m = re.fullmatch(r"Note: Includes (foreign currency benefit|negative impact of foreign currency) of \$(\d+) million", fx)
                assert m and fy == 2021, (quarter, fx)
                e = float(m.group(2)) * (1000 if "benefit" in m.group(1) else -1000)
                gd[pre + "cc_growth_pct"] = [round(pct(gd[pre + "year_ago_sub_k"], x - e), 2) for x in gd[pre + "sub_k"]]
                gd[pre + "cc_basis"], gd[pre + "cc_row"], gd[pre + "fx_k"] = "computed from the currency effect the release states", fx, e
            CHECK[p].append(gd[pre + "cc_row"])
            mr = next(l for l in blk if re.match(r"GAAP operating margin \|", l))
            gd[pre + "gaap_margin_pct" if pre else "q_gaap_margin_pct"] = [num(mr.split("|")[1].replace("%", "").replace(" ", ""))]
            CHECK[p].append(mr)
        want = f"{ORD[nq]} Quarter {ny}"
        assert want in text(p)[0], (quarter, want)
        per = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}[nq]
        assert re.search(rf"{per}, {ny} \| {per}, {ny - 1}", "\n".join(lines[k0:ky])) and re.search(rf"December 31, {ny} \| December 31, {ny - 1}", "\n".join(lines[ky:])), quarter
        guides.append(gd)
    prints.append(pp)
    seen[(fy, q)] = pp

# the Q1 2021 release prints a "(51)" of Q1 2020 on the valuation allowance row. The Q1 2020 release has the same $51.6M as the tax effect of the adjustments, and so has the
# Q2 2021 release (its six months of 2020: 91 = 51.6 + 39.5): a misplaced row, no one-off. Read as a benefit, FY2020 would still pass.
row(path("0001373715-21-000111", "EX-99.1__*.rows.txt"), VA_WORDS, REC, n=2)
T2020 = seen[(2020, 4)]["fy_actual"]["one_off_test"]
q1 = row(path("0001373715-20-000098", "EX-99.1__*.rows.txt"), r"Income tax expense effects related to the above adjustments", REC, n=2)
q2 = row(path("0001373715-21-000200", "EX-99.1__*.rows.txt"), r"Income tax expense effects related to the above adjustments", REC, n=4)
assert q1[0][0] == -51568 and q2[0][3] == -91 and 51568 < T2020["net_income_k"] - 51568

# ═══════════════════════════ the 10-Ks ═══════════════════════════
K = [("0001373715-18-000058", 2017), ("0001373715-19-000070", 2018), ("0001373715-20-000072", 2019), ("0001373715-21-000061", 2020)]
WORDS = {
    2017: ("ServiceNow is a leading provider of enterprise cloud computing solutions that define, structure, manage and automate services for global enterprises.",
           "We generally offer our services on an annual subscription fee basis",
           "The markets for our solutions generally are rapidly evolving and highly competitive, with relatively low barriers to entry."),
    2018: ("ServiceNow, the company that makes work, work better for people, is a leading provider of enterprise cloud computing services that define, structure, manage and "
           "automate digital workflows for global enterprises.", "We generally offer our services on an annual subscription fee basis",
           "The markets for our solutions generally are rapidly evolving and highly competitive, with relatively low barriers to entry."),
    2019: ("We believe that people should work the way they want to, so we build applications that help automate existing processes and create efficient, digitized workflows.",
           "We generally offer our services on an annual subscription fee basis",
           "The markets for our enterprise cloud solutions are rapidly evolving and highly competitive, with relatively low barriers to entry."),
    2020: ("ServiceNow delivers digital workflows on a single enterprise cloud platform called the Now Platform®.",
           "We generally offer our services on an annual subscription fee basis",
           "We compete in markets that are rapidly evolving and highly competitive, with relatively low barriers to entry."),
}
NEVER = "We have never declared or paid any cash dividends on our common stock."
THEME_RE = r"\bcyclical\b|e-commerce|cord-cutting|\bstreaming\b|greenhouse|\boff-?shore\b|electric vehicle|cryptocurrenc|blockchain|bitcoin"
VINT = F["history_vintages"]
price_checks = 0
yr_close = lambda y: PX[max(d for d in TDAYS if d <= f"{y}-12-31")][2]
for acc, fy in K:
    p = path(acc, "10-K__*.rows.txt")
    lines = text(p)[1]
    sid = source(acc, f"ServiceNow FY{fy} 10-K", "the statements of operations and selected data, the business description, competition, seasonality, the "
                 "listing and the dividend policy")
    want = 5 if fy <= 2018 else 3
    kk = {k: row(p, lab, n=want) for k, lab in
          [("sub", r"Subscription"), ("ps", r"Professional services and other"), ("rev", r"Total revenues"), ("cor", r"Total cost of revenues"), ("oi", IL + r" from operations"),
           ("pti", IL + r" before income taxes"), ("tax", PT + r" income taxes"), ("ni", NIL)]}
    if fy <= 2018:
        rev5 = kk["rev"]
        ek, sk = row(p, NIL + r" per share - basic and diluted", n=5), row(p, r"Weighted-average shares used to compute net loss per share - basic and diluted", n=5)
        sh = [x / 1e6 for x in sk[0]]
    else:
        rev5 = row(p, r"Total revenues \(1\)", n=5)
        ek = row(p, r"Net income \(loss\) per share - diluted \(1\) \(2\) \(3\)", n=5)
        sk = row(p, r"Weighted-average shares used to compute net income \(loss\) per share - diluted", n=5)
        sh = [x / 1e3 for x in sk[0]]
        assert rev5[0][:3] == kk["rev"][0] and row(p, r"Net income \(loss\) per share - diluted", n=3)[0] == ek[0][:3]
    act = seen[(fy, 4)]["fy_actual"]
    assert (act["eps_gaap"], act["revenue_usd_b"]) == (ek[0][0], round(rev5[0][0] / 1e6, 6)) and abs(act["diluted_shares_m"] - sh[0]) < 0.002, fy
    d1, d2, d3 = (quote(p, w) for w in WORDS[fy])
    div = quote(p, NEVER)
    seas = quote(p, "We have historically experienced seasonality in terms of when we enter into customer agreements for our services.")
    lq = quote(p, "Our common stock is listed on the New York Stock Exchange under the symbol “NOW.”")
    T = text(p)[0]
    hits = {x.lower() for x in re.findall(THEME_RE, T, re.I)}
    assert hits == ({"streaming"} if fy == 2020 else set()), (fy, hits)
    if fy == 2020:
        quote(p, "whether it be the need for a streaming service to quickly and efficiently initiate and support new customer accounts")      # a customer, not a rival
        for w in ("Loss on extinguishment of 2022 Notes | 46,611 | — | —",):
            assert w in T
            CHECK[p].append(w)
    if fy == 2019:
        quote(p, "income tax benefit of $574")
    assert "repurchase program" not in T.lower(), fy
    op = row(p, r"Net cash provided by operating activities")
    # prices: the FY2017 10-K's quarterly ranges, then each performance graph's year-end values, against Yahoo's series as traded
    if fy == 2017:
        h0 = max(i for i, l in enumerate(lines) if l.startswith("High | Low"))
        blk = [[float(x) for x in re.findall(r"[\d.]+", l.split("|", 1)[1])] for l in lines[h0:h0 + 12] if re.match(r"(First|Second|Third|Fourth) Quarter \|", l)]
        assert len(blk) == 8
        for i, (hi, lo) in enumerate(blk):
            y_, qn = fy - i // 4, i % 4
            days = [d for d in TDAYS if d[:4] == str(y_) and (int(d[5:7]) - 1) // 3 == qn]
            assert abs(max(PX[d][0] for d in days) - hi) < 0.006 and abs(min(PX[d][1] for d in days) - lo) < 0.006, (y_, qn, hi, lo)
            price_checks += 1
    pg = next(l for l in lines if re.match(r"ServiceNow, Inc\. \| 100\.00 \|", l))
    CHECK[p].append(pg)
    vals = [float(x) for x in pg.split("|")[1:]]
    for i, v in enumerate(vals[1:], 1):
        assert abs(yr_close(fy - 5 + i) / yr_close(fy - 5) * 100 - v) < 0.02, (fy, i, v)
        price_checks += 1
    old = VINT[-1]
    ys = [str(fy - i) for i in range(5)]
    rev_h = {**old["revenue_usd_b"], **{y: round(v / 1e6, 6) for y, v in zip(ys, rev5[0])}}
    rev_h = dict(sorted(rev_h.items()))
    assert len(rev_h) <= 10
    shs = dict(sorted({**old["diluted_shares_m"], **{y: round(v, 3) for y, v in zip(ys, sh)}}.items()))
    e5 = dict(zip(ys, ek[0]))
    excl = dict(old["eps_excluded"])
    for y in ys:                          # each year at the EPS of the latest 10-K that reports it
        if int(y) == fy and act["eps_gaap"] > 0 and "excluded_note" not in act:
            continue
        if int(y) == fy:
            excl[y] = act["excluded_note"]
        elif e5[y] < 0:
            excl[y] = re.sub(r"\$\([\d.]+\) a share", eps_s(e5[y]) + " a share", excl[y])
        assert e5[y] < 0 or y in ("2019", "2020")
    if fy >= 2018:
        for y in ("2016", "2017"):
            excl[y] = excl[y].replace(" (as adjusted for Topic 606)", "").replace(" a share", " a share (as adjusted for Topic 606)", 1)
    kept = {**old["eps_normalized"]}
    if fy == 2020:
        kept["2020"] = ek[0][0]
    c = {k: v[0][0] for k, v in kk.items()}
    c0 = {k: v[0][1] for k, v in kk.items()}
    tag = f"FY{fy % 100:02d}"
    VINT.append({
        **{k: old[k] for k in ("kind", "normalization", "margin_signal_name", "company", "exchange", "listed_symbol", "pe_window_start", "dividend_annual")},
        **({"normalization": act["normalization"]} if fy == 2020 else {}),
        "business_line": old["business_line"] if fy <= 2017 else "cloud software subscriptions for digital workflows across the enterprise; professional services",
        "published": SOURCES[sid]["published"], "sources": list(dict.fromkeys([sid] + old["sources"])), "fy_label": tag, "doc": f"FY{fy} 10-K",
        "why": f"'{d1}' '{d2}' '{d3}' The FY{fy} 10-K names a season, not a cycle, in when customers sign: '{seas}'",
        "eps_normalized": kept, "eps_sources": {**old["eps_sources"], **({"2020": sid} if fy == 2020 else {})}, "eps_excluded": dict(sorted(excl.items())),
        "eps_first_excluded": old["eps_first_excluded"], "revenue_usd_b": rev_h, "revenue_sources": dict(sorted({**old["revenue_sources"], **{y: sid for y in ys}}.items())),
        "revenue_note": "2011 is the calendar year (unaudited) that the FY2012 and FY2013 10-Ks set beside 2012" + (
            "; from 2016 as adjusted for Topic 606, 2015 and earlier as first published" if fy >= 2018 else ""),
        "diluted_shares_m": shs, "shares_note": old["shares_note"] + ("; a loss year's count is the basic one" if fy == 2019 else ""),
        **year_block(tag, c["rev"], c0["rev"], c["cor"], c["oi"], c["pti"], c["tax"], ""),
        "cfo_b": round(op[0][0] / 1e6, 6), "cfo_label": tag,
        "dividend_note": f"no dividend: '{div}'", "cash_return_text": f"no dividend ('{div}') and no share repurchase program",
        "groups": groups(c["sub"], c0["sub"], c["ps"], c0["ps"]), "groups_basis": f"{tag} revenue lines", "sub_k": c["sub"], "listing_quote": lq,
        "rows": [v[1] for v in kk.values()] + [ek[1], sk[1], op[1], rev5[1]]})

# ═══════════════════════════ nothing earlier changed ═══════════════════════════
O = json.loads(OLD)
for k, v in O.items():
    if isinstance(v, list) and k in ("prints", "guides", "history_vintages"):
        assert F[k][:len(v)] == v, k
    elif k == "sources":
        assert {x: F[k][x] for x in v} == v
    elif k != "_doc":
        assert F[k] == v, k
F["_doc"] = O["_doc"].replace("generated by retro/generators/now/gen_now.py from", "generated by retro/generators/now/gen_now.py (to 2017) and gen_now_2018.py (2018-2021) from")
assert all(v["published"] <= CUT for v in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "NOW.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(F, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_now_2018.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(SOURCES)} sources, {len(prints)} prints, {len(VINT)} vintages, {len(guides)} guides; checklist {ck} "
      f"({sum(len(v) for v in CHECK.values())} strings); {price_checks} price ranges and year-end ratios match")
print("year-ago cells restated in 2018:", len(restated), "of", 28)
for g_ in guides[22:]:
    print(g_["published"], g_["quarter"], g_["sub_k"], g_["year_ago_sub_k"], g_["cc_growth_pct"], g_["cc_basis"][:8], g_["fy_sub_k"], g_["q_gaap_margin_pct"], g_["fy_gaap_margin_pct"])
for v in VINT[6:]:
    print(v["published"], v["fy_label"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], {y: t[:60] for y, t in v["eps_excluded"].items()})
for x in prints[24:]:
    print(x["published"], x["quarter"], x["sales_pct"], x["cc_sales_pct"], x["sub_pct"], x["deferred_pct"], x["gross_margin_bp"], x["opex_gap_pp"], x["op_margin_bp"], x["eps_q"], x["eps_q_prior"], x["note"])
print({k: v for k, v in seen[(2019, 4)]["fy_actual"]["one_off_test"].items() if k != "rows"}, {k: v for k, v in T2020.items() if k != "rows"})
