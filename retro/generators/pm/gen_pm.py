#!/usr/bin/env python3
"""Generate retro/facts/PM.json (Philip Morris International Inc., CIK 1413329, NYSE: PM) for 2008-2009 from the filings.

The discipline of gen_pypl.py (retro/README.md, "PM"): each figure from its own row by label under an anchored heading, each quoted
sentence asserted present in its own filing, every derived figure (growth rate, margin, currency-neutral growth, one-off test, rule-T
value) computed here, never typed, and a verbatim checklist written. Philip Morris International listed on 2008-03-31 ("regular way"
on the NYSE) when Altria Group, Inc. distributed it, so the sheet holds no fact before its Form 10: the Form 10/A No. 3 and its
information statement (the first vintage: 2003-2007, net earnings over the shares Altria used for its own diluted EPS, the company's
"Adjusted Diluted EPS", the history before the distribution), the 8-K of 2008-03-11 (the 2008 outlook, stated as growth on a pro forma
base), the seven earnings releases from Q1 2008 to Q3 2009 with their guides (Q2 2008 revised by the 8-K of 2008-07-31), the Q4 2008
release's full year, the 8-K of 2009-02-09 (the audited 2006-2008 statements, a vintage of its own) and the FY2008 10-K (2004-2008),
the filings' own words for the durability call, and the rule-T values of the filings public on the first buildable date
(2008-04-04: the Form 10's selected data, 2003-2007). Run:

    python3 retro/tools/edgar.py index 1413329 <dir>
    python3 retro/tools/edgar.py fetch 1413329 <dir> --from 2007-09-01 --to 2010-02-28 --forms 10-12B 10-12B/A 8-K 10-Q 10-K
    python3 -I retro/generators/pm/gen_pm.py --filings <dir> [--out retro/facts/PM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pm.json

Later ranges (2010-2013 on) append with their own gen_pm_<range>.py, asserting this sheet's facts unchanged (the PYPL, FANG and TRGP
pattern): the sheet's lists are ordered by date and every key a later batch needs is already present (empty where unused).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, eightk/, other/); outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PM.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pm.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1413329
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    """The numeric cells of a row (the first cell, the label, left out); percentages, and the ')%' tails of split negative
    percentages, are not numbers here."""
    out = []
    parts = x.split("|")[1:]
    for k, c in enumerate(parts):
        c = c.strip()
        nxt = parts[k + 1].strip() if k + 1 < len(parts) else ""
        if not c or c.endswith("%") or c.startswith(")") or nxt.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def anchor(ls, after):
    """The first line containing `after` (case-insensitive); an all-capitals `after` is a heading, matched as the whole line."""
    if not after:
        return 0
    if after.isupper():
        return next(i for i, x in enumerate(ls) if x == after)
    return next(i for i, x in enumerate(ls) if after.lower() in x.lower())


def row(p, labels, after=None, n=None, start=None):
    """The first row whose first cell is one of `labels`, from the first line containing `after` (or line `start`), as numbers;
    the row goes on the checklist."""
    labels = (labels,) if isinstance(labels, str) else labels
    ls = lines(p)
    i0 = start if start is not None else anchor(ls, after)
    for i in range(i0, len(ls)):
        x = ls[i]
        if x.split("|")[0].strip() in labels:
            v = cells(x)
            assert n is None or len(v) >= n, (p, labels, v)
            CHECK.setdefault(p, []).append(x)
            return v
    raise AssertionError((p, labels, after))


def raw_row(p, start_text, after=None):
    """A whole row starting with `start_text`, quoted (for sparse rows whose columns are read by the years the filing states)."""
    ls = lines(p)
    for x in ls[anchor(ls, after):]:
        if x.startswith(start_text):
            return quote(p, x)
    raise AssertionError((p, start_text))


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SOURCES = {}


def source(sid, acc, doc, title):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return day


def one_off(fy, ni_m, eps, charges, benefits, items, src):
    """The AAPL FY2002 test and its mirror on the items the filings list for the year (after tax where the filing states it,
    pre-tax otherwise, which overstates them): distorted when the listed charges exceed its net earnings (reported EPS under half
    the EPS without them) or the listed benefits exceed the earnings without them."""
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    return {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items,
            "eps_gaap": eps, "loss": loss, "distorted": distorted, "kept": not loss and not distorted, "source": src}


# ── the Form 10 (Amendment No. 3, the information statement): the first vintage ───────────────────────────────────────────────
F10_ACC = "0001193125-08-047095"
F10 = path(F10_ACC, "EX-99.1__*.rows.txt")
f10_day = source("PM1", F10_ACC, F10, "Philip Morris International Inc. Form 10, Amendment No. 3, exhibit 99.1 (information statement)")
SEL = "SELECTED HISTORICAL CONSOLIDATED FINANCIAL AND OPERATING DATA"
Y5 = [2003, 2004, 2005, 2006, 2007]
s = {k: row(F10, lab, SEL, 5) for k, lab in (("nr", "Net revenues"), ("cos", "Cost of sales"), ("ex", "Excise taxes on products"),
                                              ("gp", "Gross profit"), ("mar", "Marketing, administration and research costs"),
                                              ("oi", "Operating income"), ("pti", "Earnings before income taxes and minority interest"),
                                              ("tax", "Provision for income taxes"), ("ni", "Net earnings"),
                                              ("ocf", "Operating activities"), ("capex", "Capital expenditures"),
                                              ("vol", "Volume (in billions of units)"))}
_i_sel = anchor(lines(F10), SEL)
_i_adj = next(i for i in range(_i_sel, len(lines(F10))) if lines(F10)[i] == "Adjusted Earnings Per Share Data (3):")
_i_shc = next(i for i in range(_i_adj, len(lines(F10))) if lines(F10)[i] == "Shares used in computing:")
s["eps"] = row(F10, "Diluted earnings per share", None, 5, start=_i_adj)
s["alt_sh"] = row(F10, "Diluted earnings per share", None, 5, start=_i_shc)
assert s["eps"] == [1.95, 2.22, 2.69, 2.92, 2.85] and s["alt_sh"] == [2038, 2063, 2090, 2105, 2116], (s["eps"], s["alt_sh"])
assert all(abs(s["nr"][k] - s["cos"][k] - s["ex"][k] - s["gp"][k]) < 0.5 for k in range(5))
y5 = lambda k: dict(zip(Y5, s[k]))
nrx = {y: s["nr"][k] - s["ex"][k] for k, y in enumerate(Y5)}   # net revenues excluding excise taxes (the releases' headline)
# the sparse rows: their columns read by the years the information statement states for each item (MD&A, notes)
r_ita = raw_row(F10, "Italian antitrust charge | 61", SEL)
r_ec = raw_row(F10, "E.C. agreement | 250", SEL)
r_aie = raw_row(F10, "Asset impairment and exit costs | 44 | 90 | 126 | 208", SEL)
r_gain = raw_row(F10, "Gain on sale of business | (488) | (52)", SEL)
q_ita = quote(F10, "During the first quarter of 2006, we recorded a $61 million charge related to an Italian antitrust action.")
q_gain = quote(F10, "During 2006, operating companies income of the Latin America segment included a pre-tax gain of $488 million")
q_tax = quote(F10, "In 2005, our tax provision included a $344 million tax benefit related to dividend repatriation under the American "
                   "Jobs Creation Act. Our 2006 tax provision reflects a reimbursement from Altria in cash for unrequired federal tax "
                   "reserves of $450 million and net state tax reversals of $35 million. Our 2006 tax provision also included the reversal "
                   "of $105 million of tax reserves that were no longer required due to foreign tax events that were resolved in 2006.")
q_tax07 = quote(F10, "In 2007, we recorded tax benefits")
assert "of $27 million related to the reduction of deferred tax liabilities" in " ".join(lines(F10))
quote(F10, "Our 2007 tax provision also included the reversal of tax accruals of $41 million no longer required.")
q_aie = quote(F10, "During 2007, we recorded pre-tax asset impairment and exit costs of $208 million ($152 million after-tax).")
quote(F10, "During 2006, we recorded pre-tax asset impairment and exit costs of $126 million ($86 million after-tax).")
q_ec_year = "the E.C. agreement's $250 million in the 2004 column (the FY2008 10-K: an initial payment of $250 million, which was recorded as a pre-tax charge against our earnings in 2004)"
# items by year (after tax where stated; the 2003-2005 operating items pre-tax, which overstates them)
items = {2003: {}, 2004: {"E.C. agreement (pre-tax)": 250, "asset impairment and exit costs (pre-tax)": 44},
         2005: {"asset impairment and exit costs (pre-tax)": 90, "AJCA dividend repatriation tax benefit": -344},
         2006: {"Italian antitrust charge (pre-tax)": 61, "asset impairment and exit costs (after tax)": 86,
                "gain on the Dominican Republic beer business exchange (after tax)": -317,
                "Altria IRS audit reimbursement and state tax reversals": -485, "foreign tax reserve reversals": -105},
         2007: {"asset impairment and exit costs (after tax)": 152, "gain on sale of the leasing business (after tax)": -14,
                "German tax rate and tax accrual reversals": -68}}
F10_TESTS = {y: one_off(y, y5("ni")[y], y5("eps")[y], sum(v for v in items[y].values() if v > 0),
                        -sum(v for v in items[y].values() if v < 0), items[y], "PM1") for y in Y5}
assert all(t["kept"] for t in F10_TESTS.values())
adj_eps_note = quote(F10, "In order to present our historical diluted earnings per share on a basis consistent with our anticipated capital "
                          "structure following the Distribution, we have shown Adjusted EPS, which represents our net earnings divided by "
                          "the number of shares used by Altria in its calculation of diluted earnings per share for the period presented.")
eps150 = quote(F10, "Currently our diluted and basic earnings per share as reported in our financial statements are based upon 150 shares of "
                    "our stock issued to Altria.")
pf_eps = row(F10, "Diluted earnings per share", "Pro forma earnings per share (g):", 2)
assert pf_eps == [2.85, 2.75]
# segments (MD&A, 2005-2007): net revenues less excise taxes by segment
SEGS = ["European Union", "Eastern Europe, Middle East and Africa", "Asia", "Latin America"]
seg_nr = {g: row(F10, g, "Net Revenues", 3, start=anchor(lines(F10), "Our volume, net revenues and operating companies income by segment")) for g in SEGS}
seg_ex = {g: row(F10, g, None, 3, start=anchor(lines(F10), "Excise Taxes on Products")) for g in SEGS}
i_ex = next(i for i, x in enumerate(lines(F10)) if x == "Excise Taxes on Products")
seg_ex = {g: row(F10, g, None, 3, start=i_ex) for g in SEGS}
i_nr = next(i for i, x in enumerate(lines(F10)) if x == "Net Revenues" and i > i_ex - 20)
seg_nr = {g: row(F10, g, None, 3, start=i_nr) for g in SEGS}
assert sum(seg_nr[g][2] - seg_ex[g][2] for g in SEGS) == nrx[2007]
vol3 = row(F10, "Total cigarette volume", "Cigarette Volume", 3)
assert vol3 == [804.5, 831.4, 850.0]
v0 = {"published": f10_day, "source": "PM1", "kind": "Form 10", "fy_label": "Form 10 (information statement)",
      "periods": {str(y): {"issuer": "PMI (a wholly owned subsidiary of Altria Group, Inc.)", "start": f"{y}-01-01", "end": f"{y}-12-31",
                           "months": 12, "revenue_m": nrx[y], "net_income_m": y5("ni")[y], "eps_diluted": y5("eps")[y],
                           "eps_basis": "Adjusted Diluted EPS: net earnings over the shares Altria used for its diluted EPS",
                           "eps_pro_forma": 2.75 if y == 2007 else None} for y in Y5},
      "eps_basis": adj_eps_note, "eps_150_shares_quote": eps150,
      "eps_normalized": {str(y): y5("eps")[y] for y in Y5}, "eps_excluded": {},
      "one_off_tests": {str(y): t for y, t in F10_TESTS.items()},
      "revenue_usd_b": {str(y): round(nrx[y] / 1000, 4) for y in Y5},
      "diluted_shares_m": {},
      "op_margin": {str(y): round(y5("oi")[y] / nrx[y] * 100, 2) for y in Y5},
      "prev_fy_op_margin": round(y5("oi")[2007] / nrx[2007] * 100, 2),
      "check_pretax_margin": round(y5("pti")[2007] / nrx[2007] * 100, 2), "check_year": 2007,
      "tax_rate": round(y5("tax")[2007] / y5("pti")[2007], 4),
      "prev_fy_sales_growth": pct(nrx[2006], nrx[2007]),
      "fcf_b": round((y5("ocf")[2007] + y5("capex")[2007]) / 1000, 3), "fcf_label": "FY07",
      "groups": [[g if g != "Latin America" else "Latin America", seg_nr[g][2] - seg_ex[g][2],
                  pct(seg_nr[g][1] - seg_ex[g][1], seg_nr[g][2] - seg_ex[g][2])] for g in SEGS],
      "groups_basis": "2007 net revenues excluding excise taxes by segment (the Form 10's MD&A)",
      "normalization": ("the Form 10's Adjusted Diluted EPS: net earnings over the shares Altria used for its own diluted EPS (the company's "
                        "historical EPS on the basis of the distribution, not pro forma); every year kept by the one-off tests"),
      "revenue_note": "net revenues excluding excise taxes, the Form 10's selected data (PMI as a subsidiary of Altria, as published)",
      "shares_note": ("no PMI share count: the Form 10's share counts are Altria's (\"Assumes PMI shares outstanding were equivalent to "
                      "Altria shares outstanding in each period.\"), so no net buyback"),
      "business_quote": quote(F10, "Our products are sold in approximately 160 countries and, in many of these countries, they hold the number one "
                                   "or number two market share position."),
      "competition_quote": quote(F10, "We face intense competition and our failure to compete effectively could have a material adverse "
                                      "effect on our profitability and results of operations."),
      "challenge_quote": quote(F10, "Our business is subject to competitive challenges, including changing consumer preferences and low price "
                                    "competitors."),
      "regulation_quote": quote(F10, "Our business faces significant governmental action aimed at increasing regulatory requirements with the "
                                     "goal of preventing the use of tobacco products."),
      "altria_share_quote": quote(F10, "Assumes PMI shares outstanding were equivalent to Altria shares outstanding in each period."),
      "one_off_quotes": [r_ita, r_ec, r_aie, r_gain, q_ita, q_gain, q_tax, q_aie, q_ec_year]}
assert "cyclical" not in " ".join(lines(F10)).lower()

# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────
Q_TOTAL = "Total PMI"


def statement(p, start_line, ncol=2):
    """A condensed statement of earnings from line `start_line` (each row: current, prior, ...)."""
    g = lambda lab: row(p, lab, None, ncol, start=start_line)
    nr, ex, gp = g("Net revenues"), g(("Excise taxes on products (*)", "Excise taxes on products (1)", "Excise taxes on products (2)", "Excise taxes on products")), g("Gross profit")
    cos = g("Cost of sales")
    mar = g("Marketing, administration and research costs")
    corp = g("General corporate expenses")
    oi = g("Operating income")
    pti = g(("Earnings before income taxes and minority interest", "Earnings before income taxes"))
    tax = g("Provision for income taxes")
    ni = g(("Net earnings attributable to PMI", "Net earnings")) if any(
        x.startswith("Net earnings attributable to PMI") for x in lines(p)[start_line:start_line + 40]) else g("Net earnings")
    eps = g("Diluted earnings per share")
    for k in range(ncol):
        assert abs(nr[k] - cos[k] - ex[k] - gp[k]) < 0.5, (p, k)
    return dict(nr=nr, ex=ex, gp=gp, cos=cos, opex=[mar[k] + corp[k] for k in range(ncol)], oi=oi, pti=pti, tax=tax, ni=ni, eps=eps)


def sched(p, n):
    ls = lines(p)
    return next(i for i, x in enumerate(ls) if x == f"Schedule {n}")


def derive(st, vol, fx_m, c=0, pcol=1):
    """The print's signal values from its statement (columns c and pcol), its volume row and the currency effect on net revenues
    excluding excise taxes."""
    x = lambda k, i: st[k][i]
    nrx_c, nrx_p = x("nr", c) - x("ex", c), x("nr", pcol) - x("ex", pcol)
    gm = lambda i: (x("nr", i) - x("ex", i) - x("cos", i)) / (x("nr", i) - x("ex", i)) * 100
    om = lambda i: x("oi", i) / (x("nr", i) - x("ex", i)) * 100
    return {"sales_b": round(nrx_c / 1000, 4), "sales_pct": pct(nrx_p, nrx_c), "sales_xc_pct": pct(nrx_p, nrx_c - fx_m),
            "vol_pct": pct(vol[1], vol[0]), "gross_margin": round(gm(c), 2), "gross_margin_bp": round((gm(c) - gm(pcol)) * 100, 1),
            "opex_gap_pp": round(round((x("opex", c) / x("opex", pcol) - 1) * 100, 2) - round((nrx_c / nrx_p - 1) * 100, 2), 1),
            "op_margin": round(om(c), 2), "op_margin_bp": round((om(c) - om(pcol)) * 100, 1)}


def rawd(st, vol, fx_m, sh, c=0, pcol=1):
    return {"nr_m": st["nr"][c], "nr_prior_m": st["nr"][pcol], "ex_m": st["ex"][c], "ex_prior_m": st["ex"][pcol],
            "cos_m": st["cos"][c], "cos_prior_m": st["cos"][pcol], "opex_m": st["opex"][c], "opex_prior_m": st["opex"][pcol],
            "oi_m": st["oi"][c], "oi_prior_m": st["oi"][pcol], "pti_m": st["pti"][c], "pti_prior_m": st["pti"][pcol],
            "ni_m": st["ni"][c], "eps_q": st["eps"][c], "eps_q_prior": st["eps"][pcol], "dil_sh_m": sh,
            "vol_m": vol[0], "vol_prior_m": vol[1], "fx_m": fx_m}


def vol_row(p, heading_after):
    ls = lines(p)
    i0 = next(i for i, x in enumerate(ls) if x.startswith("PMI Cigarette Shipment Volume by Segment"))
    return row(p, Q_TOTAL, None, 2, start=i0)


def fx_2008(p, n_sched):
    """The currency effect on net revenues excluding excise taxes, 2008 layout: the schedule's 'Currency' row on net revenues less
    the currency effect it states on excise taxes (Total column)."""
    i0 = sched(p, n_sched)
    cur = row(p, "Currency", None, 5, start=i0)[-1]
    ls = lines(p)
    k = next(i for i in range(i0, len(ls)) if re.match(r"2008 Currency \(?(increased|decreased)\)? excise taxes", ls[i]))
    x = ls[k]
    CHECK.setdefault(p, []).append(x)
    exc = cells(x)[-1]   # the sign is the figure's own: "(decreased)" rows print negative amounts
    return cur - exc


def fx_2009(p, n_sched):
    i0 = sched(p, n_sched)
    ls = lines(p)
    k = next(i for i in range(i0, len(ls)) if ls[i].startswith("Variance | Currency"))
    CHECK.setdefault(p, []).append(ls[k])
    return cells(ls[k].replace("Variance | Currency", "Variance"))[-1]


RELEASES = [("PM10", "0001193125-08-087416", "Q1 2008"), ("PM11", "0001193125-08-155788", "Q2 2008"),
            ("PM13", "0001193125-08-213977", "Q3 2008"), ("PM14", "0001193125-09-018540", "Q4 2008"),
            ("PM20", "0001193125-09-085238", "Q1 2009"), ("PM21", "0001193125-09-153645", "Q2 2009"),
            ("PM22", "0001193125-09-211597", "Q3 2009")]
STATED_XC = {"Q1 2008": ("Excluding currency, net revenues in the first quarter increased by 5.4%.", 5.4),
             "Q2 2008": ("Excluding currency of $638 million, net revenues in the second quarter increased by 4.0%.", 4.0),
             "Q4 2008": ("Net revenues increased by 8.5% for the quarter, excluding unfavorable currency of $288 million.", 8.5),
             "Q1 2009": ("Excluding currency, net revenues increased by 6.3%", 6.3),
             "Q2 2009": ("Excluding currency, net revenues increased by 8.8%", 8.8),
             "Q3 2009": ("Excluding currency, net revenues increased by 6.9%", 6.9)}
rng = lambda a, b: [float(a), float(b)]


def guide(p, quarter):
    """The release's fiscal-year EPS guide (numbers only; words keep the last range)."""
    t = " ".join(lines(p))
    fy = int(quarter[-4:]) + (1 if quarter.startswith("Q4") else 0)
    pats = [(r"PMI increases its forecast for diluted earnings per share, reflecting favorable currency, business momentum and increased "
             r"reinvestment in the business, to a range of \$([\d.]+) to \$([\d.]+) for the full-year 2008", "diluted"),
            (r"PMI raises its forecast for adjusted diluted earnings per share, reflecting strong business momentum and favorable currency, to "
             r"a range of \$([\d.]+) to \$([\d.]+) for the full-year 2008", "adjusted"),
            (r"PMI reaffirms its forecast for adjusted diluted earnings per share, reflecting strong business momentum, to a range of "
             r"\$([\d.]+) to \$([\d.]+) for the full-year 2008", "adjusted"),
            (r"PMI forecasts 2009 full-year diluted earnings per share to a range of \$([\d.]+) to \$([\d.]+), at current exchange rates", "reported"),
            (r"PMI reaffirms its forecast for 2009 full-year diluted earnings per share of \$([\d.]+) to \$([\d.]+)\.", "reported"),
            (r"PMI increases its forecast for 2009 full-year reported diluted earnings per share to a range of \$([\d.]+) to \$([\d.]+), from", "reported")]
    for pat, basis in pats:
        m = re.search(pat, t)
        if m:
            sent = next(x for x in lines(p) if re.search(pat, x))
            sent = sent[sent.index(m.group(0)[:30]):] if m.group(0)[:30] in sent else sent
            return {"fy": fy, "eps": rng(m.group(1), m.group(2)), "basis": basis, "quotes": [quote(p, m.group(0))]}
    raise AssertionError((quarter, "no fiscal-year EPS guide found"))


prints = []
# the first "print": the Form 10's FY2007 (the latest reported period public on the first date: PMI filed no earnings release before its
# Q1 2008 results) with the 2008 outlook of the 8-K of 2008-03-11 (12% to 14% growth on the pro forma adjusted 2007 base of $2.78)
G08_ACC = "0001193125-08-052358"
G08 = path(G08_ACC, "EX-99.2__*.rows.txt")
g08_day = source("PM2", G08_ACC, G08, "Philip Morris International Inc. 8-K of 2008-03-11 (Item 7.01), exhibits 99.2 and 99.3 (investor day remarks)")
g08_q = quote(G08, "PMI forecasts full-year 2008 diluted earnings per share from continuing operations will grow approximately 12% to 14% at "
                   "prevailing January exchange rates, from a 2007 pro-forma adjusted base of $2.78.")
G08b = path(G08_ACC, "EX-99.3__*.rows.txt")
quote(G08b, "Longer term, we target net revenue growth, net of excise taxes, of 4 to 6% a year on average with organic cigarette shipment volume "
            "increasing 1 to 2% a year; operating income growth of 6 to 8% a year on average; and EPS growth in the range of 10 to 12% a year on average.")
lt_target = "Longer term, we target net revenue growth, net of excise taxes, of 4 to 6% a year on average"
div_intent = quote(G08b, "Our dividend policy anticipates a pay-out ratio of 65%. The initial quarterly dividend rate has been set at $0.46 per share.")
fx07 = 1200.0   # "favorable currency ($1.2 billion)", the MD&A's 2007 net revenues excluding excise taxes
q_fx07 = quote(F10, "Excluding excise taxes, net revenues increased $2.0 billion or 9.6% to $22.8 billion. This increase was due primarily to "
                    "favorable currency ($1.2 billion), price increases ($896 million) and the impact of acquisitions ($169 million).")
st07 = {"nr": [y5("nr")[2007], y5("nr")[2006]], "ex": [y5("ex")[2007], y5("ex")[2006]], "gp": [y5("gp")[2007], y5("gp")[2006]],
        "cos": [y5("cos")[2007], y5("cos")[2006]], "opex": [y5("mar")[2007], y5("mar")[2006]], "oi": [y5("oi")[2007], y5("oi")[2006]],
        "pti": [y5("pti")[2007], y5("pti")[2006]], "ni": [y5("ni")[2007], y5("ni")[2006]], "eps": [y5("eps")[2007], y5("eps")[2006]]}
vol07 = [vol3[2] * 1000, vol3[1] * 1000]
p07 = {"quarter": "FY2007", "fy": 2007, "q": 4, "published": g08_day, "source": "PM2", "figures_source": "PM1", "release": g08_day,
       "release_time": SOURCES["PM2"]["filed"] + "; the year's figures from the Form 10 (" + SOURCES["PM1"]["filed"] + ")",
       "period_note": ("PMI had filed no earnings release of its own: the latest reported period public is the Form 10's 2007, "
                       "each signal the year against 2006"),
       "raw": rawd(st07, vol07, fx07, y5("alt_sh")[2007]), **derive(st07, vol07, fx07),
       "xc_note": ("excluding currency, derived: the 2007 increase in net revenues excluding excise taxes less the 'favorable currency "
                   "($1.2 billion)' the MD&A states (" + f"{pct(nrx[2006], nrx[2007] - fx07):+.1f}%; reported {pct(nrx[2006], nrx[2007]):+.1f}%)"),
       "shares_note": "the Form 10's share basis for Adjusted Diluted EPS (Altria's diluted shares; display only)",
       "next_print": "Q1 2008 results (the release date was not yet public)",
       "guide": {"fy": 2008, "eps": None, "eps_growth": [12.0, 14.0], "eps_base": ["2007 pro forma adjusted", 2.78], "basis": "growth",
                 "quotes": [g08_q], "long_term_quote": lt_target}}
p07["guide"]["eps"] = [round(2.78 * 1.12, 4), round(2.78 * 1.14, 4)]
prints.append(p07)

restated = {}
for sid, acc, quarter in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    day = source(sid, acc, p, f"Philip Morris International Inc. {quarter} earnings release (8-K, exhibit 99.1)")
    fy, q = int(quarter[-4:]), int(quarter[1])
    i1 = sched(p, 1)
    st = statement(p, i1, 2)
    vol = vol_row(p, None)
    if q == 4:   # the Q4 2008 release's quarter columns are the volume table's last two
        vol = row(p, Q_TOTAL, None, 4, start=next(i for i, x in enumerate(lines(p)) if x.startswith("PMI Cigarette Shipment Volume by Segment")))
        vol_y, vol = vol[:2], vol[2:4]
    fx = fx_2008(p, 2) if fy == 2008 else fx_2009(p, 2)
    if fy == 2008:
        sh = row(p, "- Diluted (**)" if q < 4 else "- Diluted (3)", None, 2, start=i1)[0]
    elif q == 1:
        sh = None   # the Q1 2009 release prints no share count: the previous print's is carried (display only)
    else:
        sh = row(p, "Weighted average shares for diluted EPS", None, 2, start=sched(p, 4))[0]
    d = derive(st, vol, fx)
    if quarter in STATED_XC:
        quote(p, STATED_XC[quarter][0])
        assert d["sales_xc_pct"] == STATED_XC[quarter][1], (quarter, d["sales_xc_pct"])
    if quarter == "Q3 2008":   # stated only excluding currency and acquisitions: the currency effect is the release's $590 million
        quote(p, "Excluding currency of $590 million and acquisitions, net revenues in the third quarter increased by 7.2%.")
        assert fx == 590
    if fy == 2008 and q < 4:   # the 2008 schedule's net revenues excluding excise taxes must match the release's own table
        assert st["nr"][0] - st["ex"][0] == row(p, Q_TOTAL, None, 2, start=0)[0], quarter
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + ("; the conference call at 1:00 p.m. Eastern Time" if q == 4 and fy == 2008 else
                                                   "; the conference call at 9:00 a.m. Eastern Time"),
          "raw": rawd(st, vol, fx, sh), **d,
          "xc_note": (f"excluding currency as the release states it ({d['sales_xc_pct']:+.1f}%)" if quarter in STATED_XC else
                      f"excluding currency, derived from the release's own currency effect of $590 million ({d['sales_xc_pct']:+.1f}%; "
                      "the release states 7.2% excluding currency and acquisitions)"),
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": guide(p, quarter)}
    if sh is None:
        pr["shares_note"] = "the Q1 2009 release prints no share count: the Q4 2008 print's diluted count is carried (display only)"
    if q == 4:
        i4 = sched(p, 4)
        sty = statement(p, i4, 2)
        shy = row(p, "- Diluted (4)", None, 2, start=i4)
        i8 = sched(p, 8)
        it = lambda lab: row(p, lab, None, 2, start=i8)[0]
        c08 = {"asset impairment and exit costs": -it("2008 Asset impairment and exit costs"),
               "equity loss from RBH legal settlement": -it("2008 Equity loss from RBH legal settlement"),
               "tax items": -it("2008 Tax items")}
        c07 = {"asset impairment and exit costs": it("2007 Asset impairment and exit costs"), "tax items": it("2007 Tax items"),
               "gain on sale of business": it("2007 Gain on sale of business")}
        assert c08 == {"asset impairment and exit costs": 54, "equity loss from RBH legal settlement": 124, "tax items": -175}, c08
        tst = lambda fy_, ni, eps, cc: one_off(fy_, ni, eps, sum(v for v in cc.values() if v > 0), -sum(v for v in cc.values() if v < 0), cc, sid)
        adj08 = quote(p, "Adjusted 2008 full-year diluted earnings per share of $3.32, up 18.6% from the 2007 pro-forma adjusted earnings per share "
                         "of $2.80.")
        nrxy = [sty["nr"][k] - sty["ex"][k] for k in range(2)]
        assert nrxy == [25705, 22810] and vol_y == [869757, 848638]
        ocf_note = "the release prints no cash flow statement"
        pr["fy_actual"] = {"fy": fy, "eps_gaap": sty["eps"][0], "eps_adjusted_quote": adj08, "revenue_m": nrxy[0], "revenue_prior_m": nrxy[1],
                           "diluted_shares_m": shy[0], "pretax_m": sty["pti"][0], "net_income_m": sty["ni"][0], "op_m": sty["oi"][0],
                           "revenue_usd_b": round(nrxy[0] / 1000, 4), "pretax_margin": round(sty["pti"][0] / nrxy[0] * 100, 2),
                           "op_margin": round(sty["oi"][0] / nrxy[0] * 100, 2), "sales_growth": pct(nrxy[1], nrxy[0]),
                           "tax_rate": round(sty["tax"][0] / sty["pti"][0], 4), "fcf_note": ocf_note,
                           "one_off_test": tst(fy, sty["ni"][0], sty["eps"][0], c08),
                           "prior_year": {"fy": fy - 1, "eps_gaap": sty["eps"][1], "revenue_m": nrxy[1], "net_income_m": sty["ni"][1],
                                          "diluted_shares_m": shy[1], "one_off_test": tst(fy - 1, sty["ni"][1], sty["eps"][1], c07)}}
        assert pr["fy_actual"]["one_off_test"]["kept"] and pr["fy_actual"]["prior_year"]["one_off_test"]["kept"]
        assert sty["eps"] == [3.32, 2.86] and shy == [2078, 2109]
        # the year's segment net revenues excluding excise taxes (Schedule 5), the 10-K vintages' bridge groups
        i5 = sched(p, 5)
        segn = row(p, "2008", None, 5, start=i5)
        segp = row(p, "2007", None, 5, start=i5)
        exy = row(p, "2008", None, 5, start=next(i for i in range(i5, len(lines(p))) if "detail of excise taxes" in lines(p)[i]))
        exp_ = row(p, "2007", None, 5, start=next(i for i in range(i5, len(lines(p))) if "detail of excise taxes" in lines(p)[i]))
        assert sum(segn[:4]) == segn[4] and segn[4] - exy[4] == 25705 and segp[4] - exp_[4] == 22810
        GROUPS08 = [[n, segn[k] - exy[k], pct(segp[k] - exp_[k], segn[k] - exy[k])]
                    for k, n in enumerate(["European Union", "Eastern Europe, Middle East and Africa", "Asia", "Latin America & Canada"])]
    if quarter == "Q2 2008":   # revised by the 8-K of 2008-07-31: the RBH settlement's $124 million after-tax charge
        racc = "0001193125-08-162261"
        rp = path(racc, "EX-99.1__*.rows.txt")
        rday = source("PM12", racc, rp, "Philip Morris International Inc. 8-K of 2008-07-31 (Items 1.01, 2.02, 8.01), exhibit 99.1: "
                                         "Q2 2008 results revised")
        rst = statement(rp, sched(rp, 1), 2)
        rsh = row(rp, "- Diluted (**)", None, 2, start=sched(rp, 1))[0]
        rq = quote(rp, "Second quarter 2008 diluted and basic earnings per share revised from $0.86 to $0.80 and from $0.87 to $0.81, "
                       "respectively, as per attached schedules")
        assert rst["nr"] == st["nr"] and rst["ex"] == st["ex"] and rst["eps"] == [0.80, 0.70]
        pr["restated"] = [{"published": rday, "source": "PM12", "quote": rq, "raw": rawd(rst, vol, fx, rsh), **derive(rst, vol, fx)}]
        pr["guide_words"] = [{"published": rday, "source": "PM12",
                              "quote": quote(rp, "Consequently, PMI reaffirms its forecast for 2008 adjusted full-year diluted earnings per "
                                                 "share, previously announced on July 23, projecting growth of approximately 19% to 21% to a "
                                                 "range of $3.32 to $3.38 from a 2007 pro-forma adjusted base of $2.79.")}]
    prints.append(pr)

# the 2008 adjusted guide's items (the releases' Schedule reconciliations: asset impairment and exit costs, the RBH equity loss, tax items);
# the 2009 guides exclude 'asset impairment and exit cost charges, and any unusual events' (the Q1 2009 release) and from Q2 2009 include
# the Colombian Investment and Cooperation Agreement charge, as published (no range without it is given)
q109 = path("0001193125-09-085238", "EX-99.1__*.rows.txt")
quote(q109, "This guidance excludes the impact of any potential future acquisitions, asset impairment and exit cost charges, and any unusual "
            "events.")
q209 = path("0001193125-09-153645", "EX-99.1__*.rows.txt")
col_q = quote(q209, "This guidance includes a pre-tax charge of $135 million ($93 million after-tax), equivalent to $0.04 per share")
for pr in prints:
    if pr["quarter"] in ("Q2 2009", "Q3 2009"):
        pr["guide"]["note"] = ("includes the Colombian Investment and Cooperation Agreement charge ($0.04 a share), as published: no range "
                               "without it is given")
    if pr["quarter"] == "Q2 2008":
        pr["guide"]["note"] = ("adjusted: excluding the special items the release lists (asset impairment and exit costs), one-offs "
                               "(the ACN rule)")
    if pr["quarter"] == "Q3 2008":
        pr["guide"]["note"] = ("adjusted: excluding the special items the release lists (asset impairment and exit costs, tax items, the "
                               "equity loss from the RBH legal settlement), one-offs (the ACN rule)")
q108 = path("0001193125-08-087416", "EX-99.1__*.rows.txt")
quote(q108, "This compares to a previously disclosed range of $3.11 to $3.17 for the full-year 2008.")
quote(q108, "Following the completion of the spin-off, historical basic and diluted earnings per share amounts have been recalculated based on "
            "the actual number of shares issued by Altria Group, Inc. on the Distribution Date.")
r07 = row(q108, "Diluted earnings per share", None, 2, start=next(i for i, x in enumerate(lines(q108)) if x == "For the Year Ended December 31, 2007"))
assert r07 == [2.86, 2.79], r07
# the Q1 2008 release recalculates 2007 on the distributed shares: FY2007 $2.86 (2,109 million shares) from its date
restatements = [{"published": SOURCES["PM10"]["published"], "source": "PM10", "fy": 2007, "eps_diluted": 2.86,
                 "quote": "Following the completion of the spin-off, historical basic and diluted earnings per share amounts have been "
                          "recalculated based on the actual number of shares issued by Altria Group, Inc. on the Distribution Date.",
                 "why": "the Form 10's $2.85 (on Altria's 2,116 million diluted shares) recalculated on the 2,109 million shares distributed"}]

# guides in words or reaffirmations without new numbers (the last numeric range stands; display only)
guide_words = []
for acc, sid, title, q_text in [
        ("0001193125-08-238343", "PM15", "Philip Morris International Inc. 8-K of 2008-11-18 (Item 7.01, the Morgan Stanley conference), exhibit 99.3",
         "As indicated in conjunction with the announcement of its third-quarter results, PMI expects to meet the low end of its forecast for "
         "2008 adjusted full-year diluted earnings per share of $3.32 to $3.38 from a 2007 pro-forma adjusted base of $2.79"),
        ("0001193125-09-030993", "PM16", "Philip Morris International Inc. 8-K of 2009-02-17 (Item 7.01, CAGNY), exhibit 99.1",
         "The strength of our business is reflected in our forecast 2009 EPS growth rate of 10% to 14% on a currency neutral basis."),
        ("0001193125-09-238190", "PM23", "Philip Morris International Inc. 8-K of 2009-11-19 (Items 7.01 and 8.01, the Morgan Stanley conference), exhibit 99.3",
         "The company reaffirmed its forecast for 2009 reported full-year diluted earnings per share of $3.20 to $3.25, stated in its third-quarter "
         "results on October 22, 2009, and announced it expects to be at the high end of the range.")]:
    docs = sorted(glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")))
    p = next(d for d in docs if norm(q_text) in norm(" ".join(lines(d))))
    day = source(sid, acc, p, title)
    guide_words.append({"published": day, "source": sid, "fy": 2008 if day < "2009-01-01" else 2009, "quote": quote(p, q_text)})

# ── the 10-K vintages: the 8-K of 2009-02-09 (audited 2006-2008 statements) and the FY2008 10-K (2004-2008) ──────────────────────
def vintage_8k():
    acc = "0001193125-09-021937"
    p = path(acc, "EX-99.1__*.rows.txt")
    day = source("PM17", acc, p, "Philip Morris International Inc. 8-K of 2009-02-09 (Item 8.01): the audited consolidated financial "
                                 "statements for 2006-2008, exhibit 99.1")
    return p, day, "CONSOLIDATED STATEMENTS OF EARNINGS", 3


def vintage_10k():
    acc = "0001193125-09-038765"
    p = path(acc, "EX-13__*.rows.txt")
    day = source("PM18", acc, p, "Philip Morris International Inc. Form 10-K for fiscal 2008, exhibit 13 (2008 Annual Report: Selected "
                                 "Financial Data, Five-Year Review)")
    return p, day, "Selected Financial Data–Five-Year Review", 5


def vintage(kind):
    p, day, head, n = vintage_8k() if kind == "8-K" else vintage_10k()
    ys = [2008 - k for k in range(n)]
    g = lambda lab: dict(zip(ys, row(p, lab, head, n)))
    nr, ex, cos, oi, pti, tax, ni = (g(x) for x in ("Net revenues", "Excise taxes on products", "Cost of sales", "Operating income",
                                                    "Earnings before income taxes and minority interest", "Provision for income taxes",
                                                    "Net earnings"))
    eps = g("Diluted earnings per share")
    if kind == "8-K":
        sh = dict(zip(ys, row(p, "Weighted average shares for diluted EPS", "Basic and diluted earnings per share", 3)))
        mar = g("Marketing, administration and research costs")
        ocf = row(p, "Net cash provided by operating activities", "CONSOLIDATED STATEMENTS OF CASH FLOWS", 3)[0]
        capex = row(p, "Capital expenditures", "CONSOLIDATED STATEMENTS OF CASH FLOWS", 3)[0]
        dist_q = quote(p, "Basic and diluted earnings per share for 2007 and 2006 are calculated based on the number of shares distributed by "
                          "Altria on the Distribution Date.") if "Basic and diluted earnings per share for 2007 and 2006 are calculated" in " ".join(lines(p)) else None
    else:
        sh = dict(zip(ys, row(p, "Weighted average shares (millions) — Diluted(1)", head, 5)))
        ocf = row(p, "Net cash provided by operating activities", "Consolidated Statements of Cash Flows", 3)[0]
        capex = -row(p, "Capital expenditures", head, 5)[0]
        dist_q = quote(p, "For the years ended 2007, 2006, 2005 and 2004, share amounts are based on the number of shares distributed by "
                          "Altria on the Distribution Date.")
    nrx_ = {y: nr[y] - ex[y] for y in ys}
    keep = {y: v for y, v in v0["periods"].items() if int(y) < min(ys)}   # earlier years carried from the Form 10 vintage
    periods = {**keep, **{str(y): {"issuer": "Philip Morris International Inc." if y >= 2008 else "PMI (a wholly owned subsidiary of Altria Group, Inc.)",
                                   "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": nrx_[y], "net_income_m": ni[y],
                                   "eps_diluted": eps[y], "eps_basis": "GAAP diluted EPS (before 2008 on the shares distributed by Altria)",
                                   "eps_pro_forma": None} for y in ys}}
    tests = {**{y: v0["one_off_tests"][y] for y in keep},
             **{str(y): (prints[4]["fy_actual"]["one_off_test"] if y == 2008 else prints[4]["fy_actual"]["prior_year"]["one_off_test"]
                         if y == 2007 else {**v0["one_off_tests"][str(y)], "eps_gaap": eps[y], "net_income_m": ni[y]}) for y in ys}}
    for t in tests.values():
        assert t["kept"]
    return {"published": day, "source": "PM17" if kind == "8-K" else "PM18", "kind": "8-K recast" if kind == "8-K" else "10-K",
            "fy_label": "FY08", "periods": periods, "eps_basis": dist_q or "GAAP diluted EPS",
            "carried_from": {y: "PM1" for y in keep},
            "eps_normalized": {k: p_["eps_diluted"] for k, p_ in periods.items()}, "eps_excluded": {},
            "one_off_tests": tests,
            "revenue_usd_b": {k: round(p_["revenue_m"] / 1000, 4) for k, p_ in periods.items()},
            "diluted_shares_m": {"2008": sh[2008]},
            "distributed_shares_m": {str(y): sh[y] for y in ys if y < 2008},
            "op_margin": {**{k: v0["op_margin"][k] for k in keep}, **{str(y): round(oi[y] / nrx_[y] * 100, 2) for y in ys}},
            "prev_fy_op_margin": round(oi[2008] / nrx_[2008] * 100, 2),
            "check_pretax_margin": round(pti[2008] / nrx_[2008] * 100, 2), "check_year": 2008,
            "tax_rate": round(tax[2008] / pti[2008], 4), "prev_fy_sales_growth": pct(nrx_[2007], nrx_[2008]),
            "fcf_b": round((ocf - abs(capex)) / 1000, 3), "fcf_label": "FY08",
            "groups": GROUPS08, "groups_basis": "2008 net revenues excluding excise taxes by segment (the Q4 2008 release, Schedule 5)",
            "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it (before 2008 on the shares Altria distributed; "
                              + ", ".join(f"{y}" for y in sorted(keep)) + " from the Form 10's Adjusted Diluted EPS); every year kept by the "
                              "one-off tests; the company's adjusted 2008 EPS equals GAAP ($3.32), its 2007 adjusted figure is pro forma, unused"),
            "revenue_note": (f"net revenues excluding excise taxes, the {'8-K of 2009-02-09' if kind == '8-K' else 'FY2008 10-K'} for "
                             f"{min(ys)}-2008 (revised for the December 31 closing date), earlier years carried from the Form 10"),
            "shares_note": ("diluted weighted shares from 2008 (the years before carry the 2,109 million shares Altria distributed, not a "
                            "count, so no net buyback until a second year)"),
            "business_quote": v0["business_quote"], "competition_quote": v0["competition_quote"],
            "challenge_quote": v0["challenge_quote"], "regulation_quote": v0["regulation_quote"]}


v1 = vintage("8-K")
v2 = vintage("10-K")
K08 = path("0001193125-09-038765", "10-K__*.rows.txt")
v2["business_quote"] = quote(K08, "Our subsidiaries and affiliates and their licensees are engaged in the manufacture and sale of cigarettes and "
                                  "other tobacco products in markets outside of the United States of America.")
v2["competition_quote"] = quote(K08, "We face intense competition and our failure to compete effectively could have a material adverse effect on "
                                     "our profitability and results of operations.")
assert "cyclical" not in " ".join(lines(K08)).lower()
assert v2["periods"]["2004"]["eps_diluted"] == 2.18 and v2["periods"]["2003"]["eps_diluted"] == 1.95
assert v1["periods"]["2006"]["eps_diluted"] == 2.91 and v1["periods"]["2005"]["eps_diluted"] == 2.69

# ── dividends: each rate from the first filing that states it as declared (the intention of March 2008 is unused) ────────────
dividends = []
for sid, q_text, qr, note in [
        ("PM11", "Declared its inaugural regular quarterly dividend of $0.46 during the quarter", 0.46, "the inaugural rate, declared during the quarter (the Q2 2008 release)"),
        ("PM13", "Increased its regular quarterly dividend during the quarter to $0.54, up 17.4% from its inaugural regular quarterly dividend of $0.46",
         0.54, "an annualized rate of $2.16"),
        ("PM22", "Increased its regular quarterly dividend during the quarter to $0.58 per common share, up by 7.4% from $0.54", 0.58,
         "an annualized rate of $2.32")]:
    acc = next(a for s_, a, _ in RELEASES if s_ == sid)
    p = path(acc, "EX-99.1__*.rows.txt")
    dividends.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": qr, "annual": round(qr * 4, 2),
                      "quote": quote(p, q_text), "note": note})
no_dividend = [{"published": SOURCES["PM2"]["published"], "source": "PM2", "quote": div_intent,
                "note": "an intention: no dividend had been declared"}]

# ── non-earnings 8-Ks that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────
adds_nothing = []
for acc, why in [("0001193125-08-071267", "the distribution's completion: agreements with Altria, officers' and directors' arrangements, the "
                  "amended articles and by-laws (Items 1.01, 5.02, 5.03)"),
                 ("0001193125-08-117259", "the May 2008 notes offering (Item 8.01)"),
                 ("0001157523-08-004897", "a PDF re-presentation (Intelligent Financial Statement) of the Q1 2008 release's figures (Item 8.01)"),
                 ("0001157523-08-007334", "a PDF re-presentation of the Q2 2008 release's figures (Item 8.01)"),
                 ("0001193125-08-191957", "the September 2008 notes offering (Item 8.01)"),
                 ("0000950123-08-011894", "the Rothmans tender offer's take-up (Item 8.01): Rothmans is in the figures from its acquisition, as published"),
                 ("0001193125-08-225664", "an officer's appointment (Item 5.02)"),
                 ("0001193125-08-237675", "the November 2008 notes offering (Item 8.01)"),
                 ("0001193125-09-003843", "XBRL test exhibits of the Q3 2008 10-Q (Item 8.01)"),
                 ("0001193125-09-024183", "officers' compensation (Item 5.02)"),
                 ("0000950123-09-004988", "a debt offering (Item 2.03)"),
                 ("0000950123-09-005584", "a debt offering (Item 2.03)"),
                 ("0001193125-09-133979", "the investment and cooperation agreement with the Republic of Colombia (Item 8.01): no guided number in it"),
                 ("0001193125-09-138421", "Item 7.01 remarks of 2009-06-26: 'I will not be discussing today the subject of our 2009 earnings guidance.'"),
                 ("0001193125-09-147265", "the agreement to acquire Protabaco (Item 8.01): a pending deal is text until it closes"),
                 ("0001193125-09-194024", "directors' and officers' indemnification agreements (Item 1.01)")]:
    day, filed = published(acc)
    adds_nothing.append({"accession": acc, "published": day, "filed": filed, "why": why})
quote(path("0001193125-09-138421", "EX-99.1__*.rows.txt"), "I will not be discussing today the subject of our 2009 earnings guidance.")

# ── rule T: the annual values of the filings public on the first buildable date (the Form 10's selected data, 2003-2007) ──────
chg = lambda d, f: {str(y): f(d[y - 1], d[y]) for y in sorted(d) if y - 1 in d}
gr = lambda a, b: round((b / a - 1) * 100, 2)
bp = lambda a, b: round((b - a) * 100, 1)
gm_y = {y: y5("gp")[y] / nrx[y] * 100 for y in Y5}
om_y = {y: y5("oi")[y] / nrx[y] * 100 for y in Y5}
opex_gap = {str(y): round(gr(y5("mar")[y - 1], y5("mar")[y]) - gr(nrx[y - 1], nrx[y]), 2) for y in Y5[1:]}
RT = {"volume": (chg(y5("vol"), gr), 1, False, "cigarette volume, billions of units (the Form 10's selected data, 2003-2007)"),
      "gross_margin": (chg(gm_y, bp), 10, False, "gross profit on net revenues excluding excise taxes (the Form 10's selected data)"),
      "revenue": (chg(nrx, gr), 1, False, "net revenues excluding excise taxes (the Form 10's selected data)"),
      "opex_gap": (opex_gap, 1, True, "marketing, administration and research costs growth less net revenues (excluding excise taxes) "
                                      "growth (the Form 10's selected data)"),
      "op_margin": (chg(om_y, bp), 10, False, "operating income on net revenues excluding excise taxes (the Form 10's selected data)")}
rule_t = {}
for k, (vals, unit, lower, basis) in RT.items():
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[k] = {"values": vals, "unit": unit, "lower_is_better": lower, "basis": basis,
                 "thresholds": dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))}

listing_q = quote(q108, "PMI shares began regular way trading on the New York Stock Exchange (NYSE) under the symbol “PM”, as well as the NYSE "
                        "Euronext Paris and SWX Swiss exchanges, on March 31, 2008.")
dist_q = quote(q108, "On March 28, 2008, 100% of the shares of PMI were distributed to Altria shareholders of record as of 5:00 p.m. New York City "
                     "Time on March 19, 2008 (the “record date”).")
facts = {
    "_doc": ("Philip Morris International Inc. (NYSE: PM, CIK 1413329): the dated fact sheet for 2008-2009, generated by "
             "retro/generators/pm/gen_pm.py from the filings (retro/README.md, \"PM\"). Every value cites a source with its 'published' "
             "date (EDGAR acceptance, after 16:00 ET the next trading day). Nothing before the Form 10 exists: PMI was a wholly owned "
             "subsidiary of Altria Group, Inc., and Altria's history and prices are never substituted."),
    "ticker": "PM", "company": "Philip Morris International Inc.",
    "price_basis": "Yahoo's PM close as traded (no split or distribution recorded to the last date); the when-issued days from 2008-03-17 "
                   "to 2008-03-28 are not read",
    "series_start": "2008-03-17",
    "listing": {"first_trading_day": "2008-03-31", "exchange": "NYSE", "symbol": "PM", "source": "PM10",
                "published": SOURCES["PM10"]["published"], "quote": listing_q, "distribution_quote": dist_q,
                "when_issued_from": "2008-03-17"},
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: (kv[1]["published"], kv[0]))),
    "history_vintages": [v0, v1, v2],
    "restatements": restatements,
    "prints": prints,
    "guide_words": guide_words,
    "dividends": dividends, "no_dividend": no_dividend,
    "events": [], "splits": [], "distributions": [], "company_names": [],
    "adds_nothing": adds_nothing,
    "rule_t": rule_t,
}
out = A.out or os.path.join(REPO, "retro", "facts", "PM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pm.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(prints)} prints, {len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"])
for p in prints:
    print(p["quarter"], p["published"], {k: p[k] for k in ("sales_pct", "sales_xc_pct", "vol_pct", "gross_margin_bp", "opex_gap_pp",
                                                           "op_margin_bp")}, p["guide"]["eps"], p["guide"]["basis"])
