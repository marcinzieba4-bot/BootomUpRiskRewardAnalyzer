#!/usr/bin/env python3
"""
Extend retro/facts/TDG.json to 2018-2021 (TransDigm Group Incorporated, NYSE: TDG, CIK 1260221; retro/README.md, "TDG 2018-2021").

    python3 retro/tools/edgar.py index 1260221 DIR
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2006-03-01 --to 2009-12-31 --forms 8-K 8-K/A 10-K 10-Q 10-Q/A 424B4
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2010-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 -I retro/generators/tdg/gen_tdg_2018.py DIR       # -> retro/facts/TDG.json, DIR/checklist_tdg.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_tdg.json

It runs gen_tdg_2014.py (and so gen_tdg_2010.py and gen_tdg.py) into DIR first and asserts that every fact of 2008-2017 stands unchanged in the
extended sheet; then it adds the filings of 2018-2021 with the same helpers. From the Q1 FY20 release the company prints whole millions: the
figures are stored in thousands as before, and an older figure must equal the newer print to its rounding. It asserts that a year-ago quarter
equals that quarter's own release except where a later release recasts it (the first three quarters of FY2017 and the second and third of
FY2019, for the businesses in discontinued operations), that the quarters add to the year, that each Q4 release agrees with its 10-K, that each guide's prior range in the
release's own comparison table is the one before it, the one-off test of each year and of each guide (costs and benefits), and that the 10-Ks
name none of the themes read, with one named exception (climate rules, the FY2021 10-K).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "gen_tdg_2014.py")
src = open(BASE, encoding="utf-8").read()
LINE = 'OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TDG.json")\n'
assert src.count(LINE) == 1
P = {"__file__": BASE, "__name__": "gen_tdg_2014_base"}
_argv, sys.argv = sys.argv, [sys.argv[0], sys.argv[1]]
exec(compile(src.replace(LINE, 'OUT = os.path.join(DIR, "tdg_2008_2017.json")\n'), BASE, "exec"), P)     # the 2008-2017 sheet, regenerated
sys.argv = _argv
N, G, DIR = P["N"], P["G"], P["DIR"]
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TDG.json")
facts = N["facts"] = json.load(open(P["OUT"], encoding="utf-8"))
early = json.loads(json.dumps(facts))
need, load, published, pct, share = (G[k] for k in ("need", "load", "published", "pct", "share"))
SRC, ROWS, TXT, QUARTERS, CHECK, _row = (G[k] for k in ("SRC", "ROWS", "TXT", "QUARTERS", "CHECK", "row"))
quarter_print, eps_rows, VAL, NUM = (N[k] for k in ("quarter_print", "eps_rows", "VAL", "NUM"))
R, K, Q, M = "EX-99.1__*", "10-K__*", "10-Q__*", "8-K__*"
CONT = N["CONT"] = r"(Net )?(\(Loss\) )?earnings (\(loss\) )?per share from continuing operations ?[-—–]{1,2} ?basic and diluted"

SRC.update({
    "TD112": ("0001260221-18-000008", "eightk", M, "SCHROTH sale completed (8-K)", "the completed sale of SCHROTH Safety Products"),
    "TD113": ("0001260221-18-000012", "eightk", R, "Q1 FY18 results (8-K)", "the Q1 FY18 print and the FY2018 guide"),
    "TD114": ("0001260221-18-000014", "tenq", Q, "Q1 FY18 Form 10-Q", "the Q1 FY18 organic sales growth"),
    "TD115": ("0001260221-18-000016", "eightk", R, "Kirkhill purchase (8-K)", "the purchase of the Kirkhill elastomers business"),
    "TD116": ("0001260221-18-000018", "eightk", R, "Extant agreement (8-K)", "the purchase of Extant Components"),
    "TD117": ("0001260221-18-000029", "eightk", R, "Q2 FY18 results (8-K)", "the Q2 FY18 print, the FY2018 guide and the planned financing"),
    "TD118": ("0001260221-18-000041", "eightk", R, "Skandia purchase (8-K)", "the purchase of Skandia"),
    "TD119": ("0001260221-18-000048", "eightk", R, "Q3 FY18 results (8-K)", "the Q3 FY18 print, the FY2018 guide and the debt raised in the quarter"),
    "TD120": ("0001260221-18-000053", "eightk", R, "NavCom assets purchase (8-K)", "the purchase of assets of NavCom Defense Electronics"),
    "TD121": ("0001260221-18-000055", "eightk", R, "Esterline agreement (8-K)", "the agreed purchase of Esterline Technologies"),
    "TD122": ("0001260221-18-000068", "eightk", R, "Q4 and full-year FY18 results (8-K)", "the Q4 FY18 print, the FY2018 figures without the one-time tax benefit and the FY2019 guide"),
    "TD123": ("0001260221-18-000070", "tenk", K, "FY2018 Form 10-K", "the FY2018 history vintage; the business and risk sentences"),
    "TD124": ("0001193125-19-019743", "eightk", M, "Preliminary Q1 FY19 figures (8-K)", "preliminary sales and EBITDA As Defined of Q1 FY19"),
    "TD125": ("0001260221-19-000004", "eightk", R, "Q1 FY19 results (8-K)", "the Q1 FY19 print and the FY2019 guide"),
    "TD126": ("0001193125-19-038136", "eightk", M, "Notes for the Esterline purchase (8-K)", "the secured and subordinated notes of February 2019"),
    "TD127": ("0001260221-19-000011", "eightk", M, "Esterline purchase completed (8-K)", "the completed purchase of Esterline Technologies"),
    "TD128": ("0001260221-19-000013", "eightk", R, "Q2 FY19 results (8-K)", "the Q2 FY19 print and the FY2019 guide"),
    "TD129": ("0001260221-19-000022", "eightk", R, "Souriau-Sunbank offer (8-K)", "the agreed sale of Souriau-Sunbank"),
    "TD130": ("0001260221-19-000028", "eightk", R, "Q3 FY19 results and special dividend (8-K)", "the Q3 FY19 print, the FY2019 guide and the special dividend of $30.00"),
    "TD131": ("0001260221-19-000031", "eightk", R, "Esterline Interface Technologies agreement (8-K)", "the agreed sale of Esterline Interface Technologies"),
    "TD132": ("0001260221-19-000036", "eightk", M, "Esterline Interface Technologies sale completed (8-K)", "the completed sale of Esterline Interface Technologies"),
    "TD133": ("0001193125-19-277150", "eightk", M, "Preliminary Q4 FY19 figures (8-K)", "preliminary FY2019 figures from continuing operations"),
    "TD134": ("0001193125-19-291206", "eightk", M, "Subordinated notes (8-K)", "the subordinated notes of November 2019"),
    "TD135": ("0001260221-19-000040", "eightk", R, "Q4 and full-year FY19 results (8-K)", "the Q4 FY19 print, the FY2019 figures and the FY2020 guide"),
    "TD136": ("0001260221-19-000043", "tenk", K, "FY2019 Form 10-K", "the FY2019 history vintage; the business and risk sentences"),
    "TD137": ("0001260221-19-000045", "eightk", R, "Souriau-Sunbank sale completed and special dividend (8-K)", "the completed sale of Souriau-Sunbank and the special dividend of $32.50"),
    "TD138": ("0001260221-20-000002", "eightk", M, "Preliminary Q1 FY20 figures (8-K)", "preliminary sales and EBITDA As Defined of Q1 FY20"),
    "TD139": ("0001260221-20-000005", "eightk", R, "Q1 FY20 results (8-K)", "the Q1 FY20 print and the FY2020 guide"),
    "TD140": ("0001260221-20-000020", "eightk", M, "COVID-19 and notes (8-K)", "the company's words on the pandemic and the workforce reduction"),
    "TD141": ("0001260221-20-000026", "eightk", R, "Secured notes completed (8-K)", "the secured notes of April 2020"),
    "TD142": ("0001260221-20-000036", "eightk", R, "Additional secured notes completed (8-K)", "the additional secured notes of April 2020"),
    "TD143": ("0001260221-20-000044", "eightk", R, "Q2 FY20 results (8-K)", "the Q2 FY20 print and the withdrawal of the FY2020 guide"),
    "TD144": ("0001260221-20-000085", "eightk", R, "Q3 FY20 results (8-K)", "the Q3 FY20 print"),
    "TD145": ("0001260221-20-000095", "eightk", R, "Q4 and full-year FY20 results (8-K)", "the Q4 FY20 print and the FY2020 figures; no FY2021 guide"),
    "TD146": ("0001260221-20-000099", "tenk", K, "FY2020 Form 10-K", "the FY2020 history vintage; the business and risk sentences"),
    "TD147": ("0001260221-20-000103", "eightk", R, "Cobham Aero Connectivity agreement (8-K)", "the agreed purchase of Cobham Aero Connectivity"),
    "TD148": ("0001260221-21-000006", "eightk", R, "Cobham Aero Connectivity purchase completed (8-K)", "the completed purchase of Cobham Aero Connectivity"),
    "TD149": ("0001193125-21-012416", "eightk", M, "Subordinated notes (8-K)", "the subordinated notes of January 2021"),
    "TD150": ("0001260221-21-000024", "eightk", R, "Q1 FY21 results (8-K)", "the Q1 FY21 print"),
    "TD151": ("0001260221-21-000031", "eightk", R, "ScioTeq and TREALITY agreement (8-K)", "the agreed sale of ScioTeq and TREALITY"),
    "TD152": ("0001193125-21-124723", "eightk", M, "Subordinated notes (8-K)", "the subordinated notes of April 2021"),
    "TD153": ("0001260221-21-000057", "eightk", R, "Q2 FY21 results (8-K)", "the Q2 FY21 print"),
    "TD154": ("0001260221-21-000075", "eightk", R, "ScioTeq and TREALITY sale completed (8-K)", "the completed sale of ScioTeq and TREALITY"),
    "TD155": ("0001260221-21-000103", "eightk", R, "Q3 FY21 results (8-K)", "the Q3 FY21 print"),
    "TD156": ("0001260221-21-000115", "eightk", R, "Approach to Meggitt (8-K)", "the approach to Meggitt"),
    "TD157": ("0001260221-21-000125", "eightk", R, "No offer for Meggitt (8-K)", "the end of the approach to Meggitt"),
    "TD158": ("0001260221-21-000129", "eightk", R, "Q4 and full-year FY21 results (8-K)", "the Q4 FY21 print and the FY2021 figures; no full FY2022 guide"),
    "TD159": ("0001260221-21-000134", "tenk", K, "FY2021 Form 10-K", "the FY2021 history vintage; the business and risk sentences"),
})
MILL = {"TD139", "TD143", "TD144", "TD145", "TD146", "TD150", "TD153", "TD155", "TD158", "TD159"}          # filings that print whole millions
NCI = {"TD128", "TD130", "TD135"} | MILL                                                                 # net income attributable to TD Group is its own row
RENAMED = {"Long-Term Debt": r"Long-term debt(, net [^|]*)?", "Cash and cash equivalents": r"Cash and cash equivalents( \(\d\))?",
           r"Total shares for basic and diluted earnings per share": r"Total shares for basic and diluted (\(loss\) )?earnings (\(loss\) )?per share( \(\d\))?",
           r"INCOME TAX PROVISION": r"INCOME TAX (\(BENEFIT\) )?PROVISION( \(BENEFIT\))?",
           r"NET (\(LOSS\) )?INCOME( \(LOSS\))?": r"NET (\(LOSS\) )?INCOME( \(LOSS\))? ATTRIBUTABLE TO TD GROUP"}
PER_SHARE = {CONT, r"Adjusted diluted earnings per share under the two-class method"}


def row(sid, label, *a, **k):
    """The same rows under the newer releases' names, in thousands whatever the filing's unit (per-share rows as printed)."""
    new = RENAMED.get(label, label)
    if label.startswith("NET (") and sid not in NCI:
        new = label
    v, line = _row(sid, new, *a, **k)
    return ([round(x * 1000, 3) for x in v] if sid in MILL and label not in PER_SHARE else v), line


UNIT = {"mill": False}
usd = lambda v: f"${v / 1000:,.0f}M" if UNIT["mill"] else f"${v / 1000:,.1f}M"
N["row"], N["usd"] = row, usd

# ── prints: as in gen_tdg_2014.py. ('usd', x): the acquisitions' $x million of the change; None: no figure in the release ──
PRINTS = [
    ("TD113", "Q1 FY18", 2018, 1, "Net sales for the quarter rose 4.2%, or $33.9 million, to $848.0 million from $814.0 million in the comparable quarter a year ago.", None,
     "our commercial transport aftermarket revenues up low double-digit percent, offset slightly by lower growth in the business jet and helicopter aftermarket", "Q2 FY18 print (May 2018)"),
    ("TD117", "Q2 FY18", 2018, 2, "Organic sales growth was 6.6%.", 6.6, "The commercial aftermarket revenues were again quite encouraging.", "Q3 FY18 print (August 2018)"),
    ("TD119", "Q3 FY18", 2018, 3, "Organic sales growth was 4.4%.", 4.4,
     "Third quarter revenue in each of our major markets of commercial OEM, commercial aftermarket and defense grew sequentially and over the prior year.", "Q4 FY18 print (November 2018)"),
    ("TD122", "Q4 FY18", 2018, 4, "Organic sales growth was 7.7%.", 7.7,
     "Our commercial aftermarket and defense revenues were both stronger than originally anticipated, partially offset by slightly weaker commercial OEM revenues.",
     "Q1 FY19 print (February 2019)"),
    ("TD125", "Q1 FY19", 2019, 1, "Organic sales growth was 11.6%.", 11.6,
     "Total revenue ran ahead of our expectations and bookings, or incoming orders, outpaced revenue in all major market channels.", "Q2 FY19 print (May 2019)"),
    ("TD128", "Q2 FY19", 2019, 2, "Organic sales growth was 11.0%.", 11.0, "Organic revenue growth was 11% in the quarter driven by good growth across all major end markets.",
     "Q3 FY19 print (August 2019)"),
    ("TD130", "Q3 FY19", 2019, 3, "Organic sales growth was 11.8%.", 11.8, "Our legacy business continues to thrive driven by continued growth across all major end markets.",
     "Q4 FY19 print (November 2019)"),
    ("TD135", "Q4 FY19", 2019, 4, "Organic sales growth was 8.0%.", 8.0,
     "Our consolidated business performed exceptionally well in the fourth quarter with good growth in all major end markets.", "Q1 FY20 print (February 2020)"),
    ("TD139", "Q1 FY20", 2020, 1, "Organic sales growth was 8.7%.", 8.7,
     "Currently we do not anticipate a material impact to our consolidated financial results from the evolving 737 Max situation and other global concerns.", "Q2 FY20 print (May 2020)"),
    ("TD143", "Q2 FY20", 2020, 2, "Organic sales growth was 4.8%.", 4.8,
     "the Company currently expects the COVID-19 pandemic to have a significant adverse impact on its sales, EBITDA As Defined and net income for the remainder of fiscal 2020",
     "Q3 FY20 print (August 2020)"),
    ("TD144", "Q3 FY20", 2020, 3, "In the current quarter, all sales represent organic sales.", ("usd", 0),
     "Throughout our third fiscal quarter much of the global fleet was grounded and there was a substantial reduction in both passenger demand and air traffic", "Q4 FY20 print (November 2020)"),
    ("TD145", "Q4 FY20", 2020, 4, "In the current quarter, all sales represent organic sales.", ("usd", 0),
     "Throughout our fourth fiscal quarter, both passenger demand and air traffic remained depressed due to the COVID-19 pandemic.", "Q1 FY21 print (February 2021)"),
    ("TD150", "Q1 FY21", 2021, 1, "In the current quarter, all sales represent organic sales.", ("usd", 0), "the recovery is expected to continue to be slow and uneven",
     "Q2 FY21 print (May 2021)"),
    ("TD153", "Q2 FY21", 2021, 2, "Acquisition sales growth over the comparable quarter a year ago was $43 million, primarily attributable to Cobham Aero Connectivity.", ("usd", 43),
     "The commercial aerospace industry has continued to show signs of recovery in recent months", "Q3 FY21 print (August 2021)"),
    ("TD155", "Q3 FY21", 2021, 3, "Organic sales growth was 15.1%.", 15.1, "We also saw another quarter of sequential improvement in our commercial aftermarket revenues",
     "Q4 FY21 print (November 2021)"),
    ("TD158", "Q4 FY21", 2021, 4, "Organic sales growth was 10.0%.", 10.0, "The recovery remains primarily driven by domestic air travel", "Q1 FY22 print (February 2022)"),
]
N["ORGANIC_10Q"]["Q1 FY18"] = ("TD114", "Organic sales | 838.1 | 814.0 | 24.1 | 3.0%", 3.0)
DIVEQ = "$%s a share of dividend equivalents to option holders"
N["QUARTER_ITEMS"].update({
    "Q1 FY18": ("a one-time net benefit of $147.1 million from the tax act and " + DIVEQ % "1.01",
                "The current quarter included a provisional net tax benefit of $147.1 million to record the estimated impact of the U.S. Tax Cuts and Jobs Act (tax reform)",
                "Earnings per share were reduced in both 2018 and 2017 by $1.01 per share and $1.70 per share, respectively"),
    "Q1 FY19": (DIVEQ % "0.43", "Earnings per share were reduced in both 2019 and 2018 by $0.43 per share and $1.01 per share, respectively"),
    "Q4 FY19": (DIVEQ % "1.54", "GAAP earnings per share were reduced in the quarter by $1.54 per share, representing dividend equivalent payments"),
    "Q1 FY20": (DIVEQ % "3.22" + " and $0.30 of refinancing costs", "GAAP earnings per share were reduced in the first quarter of fiscal 2020 and 2019 by $3.22 per share and $0.43 per share",
                "Refinancing costs | 0.30 | 0.01"),
    "Q1 FY21": (DIVEQ % "1.32", "with the loss driven by $1.32 per share of dividend equivalent payments made during the quarter"),
    "Q2 FY21": ("$0.32 a share of refinancing costs", "Refinancing costs | 0.32 | 0.05 | 0.32 | 0.35"),
    "Q3 FY21": ("a net gain of about $68 million on businesses sold and the release of a tax allowance", "The net gain on sale recognized during the third quarter of fiscal 2021",
                "was positively impacted by the release of the valuation allowance applicable to the net interest deduction limitation carryforward"),
})

# ── the one-off test of each year, per share, on the Q4 release's own words (costs: the AAPL FY2002 test; benefits: the AVGO FY2018 mirror) ──
ONE_OFFS = {
    2018: ("TD122", 16.28, {"dividend equivalents": (1.01, "Inclusion of the dividend equivalent payments | — | 1.15 | 1.01 | 2.87"), "refinancing costs": (0.10, "Refinancing costs | 0.01 | 0.05 | 0.10 | 0.50")}),
    2019: ("TD135", 12.94, {"dividend equivalents": (1.97, "Inclusion of the dividend equivalent payments | 1.54 | — | 1.97 | 1.01"), "refinancing costs": (0.04, "Refinancing costs | — | 0.01 | 0.04 | 0.10")}),
    2020: ("TD145", 8.14, {"dividend equivalents": (3.22, "Inclusion of the dividend equivalent payments | — | 1.54 | 3.22 | 1.97"), "refinancing costs": (0.40, "Refinancing costs | 0.02 | — | 0.40 | 0.04")}),
    2021: ("TD158", 10.41, {"dividend equivalents": (1.24, "Inclusion of the dividend and dividend equivalent payments | — | — | 1.24 | 3.22"), "refinancing costs": (0.51, "Refinancing costs | 0.01 | 0.02 | 0.51 | 0.40")}),
}
DISC = {2018: (16.20, "Net earnings per share | 4.11 | 1.65 | 16.20 | 7.88"), 2019: (13.84, "Net earnings per share | 4.63 | 4.11 | 13.84 | 16.20"),
        2020: (8.96, "Earnings per share | 1.43 | 4.63 | 8.96 | 13.84")}
EPS18 = 13.65
TAX18 = "Excluding the one-time provisional tax benefit, fiscal 2018 earnings per share from continuing operations would be $13.65 per share."
EX13, EX14 = P["EX13"], P["EX14"]


def year_actual(sid, fy):
    y2 = f"FY{fy % 100:02d}"
    g = lambda label: row(sid, label, 4)[0][2:]
    (s, s0), (e, _) = g(r"NET SALES"), g(r"EBITDA As Defined")
    (pti, _), (tax, _) = g(r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES"), g(r"INCOME TAX PROVISION")
    cont, v, _, sh, _ = eps_rows(sid, 4)
    gaap, shares = v[2], sh[2]
    src_, e1, items = ONE_OFFS[fy]
    assert cont and (src_, e1) == (sid, gaap), (fy, gaap)
    for x, w in items.values():
        need(sid, w)
    eps, benefit = gaap, {}
    if fy == 2018:         # the company publishes the year without the one-time benefit alone: that figure is used (the ACN FY18 and UNP 2017 rule)
        need(sid, TAX18), need(sid, "Fiscal 2018 net income includes a one-time provisional benefit of $146.4 million, or $2.63 per share due to the enactment of tax reform.")
        eps, benefit = EPS18, {"one-time tax benefit": 2.63}
        assert round(gaap - 2.63, 2) == EPS18 and gaap < 2 * EPS18, "the benefit is under the year's income without it"
    ratio = round(eps / (eps + sum(x for x, _ in items.values())), 3)
    t = {"fy": fy, "published": published(sid)[0], "source": sid, "eps": eps, "items": {k: x for k, (x, _) in items.items()}, "share_of_eps_without_them": ratio, "excluded": ratio < 0.5}
    if benefit:
        t.update(eps_as_reported=gaap, benefits=benefit)
    facts["one_off_tests"].append(t)
    assert ratio >= 0.5, (fy, ratio)
    what = "; ".join(f"${x:.2f} a share of {k}" for k, (x, _) in items.items())
    total = ""
    if fy in DISC:
        need(sid, DISC[fy][1])
        total = f" (${DISC[fy][0]:.2f} with discontinued operations)" if fy != 2018 else ""
    words = (f"{y2} ${eps:.2f}, diluted from continuing operations without the one-time tax benefit of $2.63 a share, as the company gives it ($16.28 GAAP)" if fy == 2018
             else f"{y2} ${eps:.2f}, GAAP diluted from continuing operations{total}")
    return {"fy": fy, "fy_label": y2, "eps_normalized": eps, "revenue_usd_b": round(s / 1e6, 6), "diluted_shares_m": round(shares / 1000, 3),
            "op_margin": share(e, s), "op_margin_note": f"{y2} EBITDA As Defined {usd(e)} on net sales {usd(s)}, from the Q4 release",
            "pretax_margin": share(pti, s), "pretax_margin_note": f"{y2} income before income taxes {usd(pti)} on net sales, from the Q4 release",
            "sales_growth": pct(s0, s), "tax_rate": round(tax / pti, 4), "tax_note": f"{y2} income tax provision over income before income taxes",
            "normalization_note": f"{words}, after {what}, from the Q4 release"}


N["year_actual"] = year_actual


def make_print(p):
    sid, q, fy, n, words, organic, quote, nxt = p
    UNIT["mill"] = sid in MILL
    v = organic
    if isinstance(organic, tuple):         # the change less what the acquisitions contributed, over the year-ago sales (the rule-T formula)
        (s, s0), _ = row(sid, r"NET SALES", 2)
        v = round((s - s0 - organic[1] * 1000) / s0 * 100 + 0.0, 1)
    out = quarter_print(sid, q, fy, n, words, v, quote, nxt)
    if isinstance(organic, tuple):
        out["sales_note"] += f" ({v:+.1f}% organic on the release's figures)"
    if organic is None:
        out["sales_note"] = f"net sales {usd(out['raw']['sales_k'])} against {usd(out['raw']['sales_prior_k'])}, with no organic growth in the release"
    UNIT["mill"] = False
    return out


# ── guides: source, fiscal year, quarters booked, document, what the guide says about purchases and sales of businesses (its own words) ──
PATS = (("rev", r"Net sales are anticipated"), ("ni", r"Net income from continuing operations is anticipated"), ("ebitda", r"EBITDA As Defined is anticipated"),
        ("eps", r"Earnings per share from continuing operations (are|is) expected"), ("adj", r"Adjusted earnings per share (are|is) expected"))
GUIDES = (
    ("TD113", 2018, 1, "Q1 FY18 release", "it assumes no purchases and includes the one-time tax benefit booked in the quarter",
     ["Assuming no acquisitions and based upon current market conditions", "We have significantly increased our net income and earnings per share guidance to reflect the impact of tax reform."]),
    ("TD117", 2018, 2, "Q2 FY18 release", "it includes the Kirkhill and Extant purchases", ["We are updating our full year guidance to include the two recent acquisitions and our strong operating performance to date."]),
    ("TD119", 2018, 3, "Q3 FY18 release", "it assumes no further purchases", ["Assuming no additional acquisitions, TransDigm now expects fiscal 2018 financial guidance"]),
    ("TD122", 2019, 0, "Q4 FY18 release", "it excludes the pending Esterline purchase", ["Excluding any impact from the pending acquisition of Esterline, assuming no additional acquisitions"]),
    ("TD125", 2019, 1, "Q1 FY19 release", "it excludes the pending Esterline purchase and its financing",
     ["Excluding any impact from the pending acquisition of Esterline and recent financing activities, assuming no additional acquisitions"]),
    ("TD128", 2019, 2, "Q2 FY19 release", "it includes 6.5 months of Esterline", ["6.5 months of the lower margin Esterline acquisition"]),
    ("TD130", 2019, 3, "Q3 FY19 release", "it includes Esterline and Souriau-Sunbank, for which Eaton has made a binding offer", ["The guidance includes Souriau-Sunbank."]),
    ("TD135", 2020, 0, "Q4 FY19 release", "it has Esterline for the full year, without the businesses in discontinued operations",
     ["Assuming no additional acquisitions or divestitures, TransDigm expects fiscal 2020 financial guidance"]),
    ("TD139", 2020, 1, "Q1 FY20 release", "it keeps the sales range and lowers EPS for the dividend equivalents on the special dividend of December 2019",
     ["We are adjusting our GAAP earnings per share guidance to reflect the dividend equivalent payments related to the $32.50 special dividend declared in December."]),
)
SHARES = N["SHARES"]


def guide(sid, fy, n, doc, scope, words, prev):
    load(sid)
    out = {}
    for k, pat in PATS:
        line = next(l for l in ROWS[sid] if re.match(r"^([•–-] \| )?" + pat, l) and "in the range of" in l)
        m = re.search(r"in the range of " + NUM + " to " + NUM, line)
        out[k] = [VAL(m[1]), VAL(m[3])]
        need(sid, m[0])
        if k == "eps":
            quote = need(sid, re.search(r"Earnings per share .*?in the range of \$[\d.]+ to \$[\d.]+ per share", line)[0])
            sh = float(re.search(r"weighted average shares outstanding of ([\d.]+)", line)[1])
    if prev:                       # the release's own table: its range, then the prior one
        for k, lab in (("eps", "GAAP Earnings Per Share from Continuing Operations"), ("ebitda", "EBITDA As Defined"), ("adj", "Adjusted Earnings Per Share")):
            line = next(l for l in ROWS[sid] if re.match(re.escape(lab) + r" \| \$[\d.,]+ to \$[\d.,]+ \| \$[\d.,]+ to", l))
            got = [VAL(x) for x in re.findall(r"\$([\d.,]+)", line)][:4]
            assert got == out[k] + prev[k], (sid, k, got, prev[k])
            need(sid, line)
    for w in words:
        need(sid, w)
    eps_mid, ni_mid = sum(out["eps"]) / 2, sum(out["ni"]) / 2
    SHARES[fy] = sh
    refi = P["refinancing"](sid, n)
    ratio = round(eps_mid / (ni_mid / sh + refi), 3)
    assert ratio >= 0.5, (sid, ratio)
    t = {"fy": fy, "published": published(sid)[0], "source": sid, "eps_mid": round(eps_mid, 4), "net_income_mid_m": ni_mid, "shares_m": sh,
         "refinancing_a_share_to_date": refi, "eps_over_net_income_a_share": ratio, "void": False}
    if fy == 2018:                 # the mirror test: the one-time benefit booked, $147.1 million, against the guide without it
        t["one_time_tax_benefit_a_share"] = b = round(147.1 / sh, 2)
        t["eps_over_eps_without_benefit"] = round(eps_mid / (eps_mid - b), 3)
        assert b == 2.65 and t["eps_over_eps_without_benefit"] < 2, (sid, b)
    facts["guide_tests"].append(t)
    f2 = lambda r: f"${r[0]:.2f}-{r[1]:.2f}"
    return out, {"fy": fy, "published": published(sid)[0], "source": sid, "doc": doc, "quote": quote, "eps_guide": out["eps"], "eps_guide_note": "GAAP diluted from continuing operations" + (", the one-time tax benefit included" if fy == 2018 else ""),
                 "rev_guide_usd_b": [round(x / 1000, 6) for x in out["rev"]],
                 "display": (f"for fiscal {fy} the {doc} also gives net income from continuing operations ${out['ni'][0]:g}-{out['ni'][1]:g}M, EBITDA As Defined "
                             f"${out['ebitda'][0]:g}-{out['ebitda'][1]:g}M and the company's adjusted EPS {f2(out['adj'])} (display only); {scope}"), "adj_eps_guide": out["adj"]}


# ── history vintages: aftermarket, OEM, defense and other shares; the aftermarket sentence's percentage; debt; capitalization ──
CYC, LEAD = N["CYC"], G["LEAD"]
HOURS = "Our commercial b" + G["HOURS"][len("Our b"):]
NODIV = "We do not anticipate declaring regular quarterly or annual cash dividends on our common stock in the near future."
LEAD2 = ("is a leading global designer, producer and supplier of highly engineered aircraft components for use on nearly all commercial and military aircraft in service today.")
SH_NOW = ("aftermarket, which accounts for approximately {}% of total sales", "which accounts for approximately {}% of total sales", "the defense market, which accounts for approximately {}% of total sales",
          "Non-aerospace sales comprise approximately {}% of our total sales")
SH_20 = ("aftermarket, which accounted for approximately {}% of net sales for fiscal year 2020", "which accounted for approximately {}% of net sales for fiscal year 2020",
         "the defense market, which accounted for approximately {}% of net sales for fiscal year 2020", "Non-aerospace sales comprised approximately {}% of our net sales for fiscal year 2020")
SH_21 = ("aftermarket, which accounted for approximately {}% of our net sales for fiscal year 2021", "which accounted for approximately {}% of our net sales for fiscal year 2021",
         "the defense market, which accounted for approximately {}% of our net sales for fiscal year 2021", "Non-aerospace net sales comprised approximately {}% of our net sales for fiscal year 2021")
VINT = {
    "TD123": (2018, (36, 24, 35, 5), 60, SH_NOW, "our total indebtedness, excluding approximately $17.5 million of letters of credit outstanding, was approximately $12.9 billion",
              "116.3% of our total book capitalization as a result of our prior year special dividends being funded, in part, with indebtedness"),
    "TD136": (2019, (32, 26, 37, 5), 52, SH_NOW, "our total indebtedness, excluding approximately $41.5 million of letters of credit outstanding, was approximately $16.9 billion",
              "120.7% of our total book capitalization as a result of special dividends being funded, in part, with indebtedness and the addition of approximately $4.0 billion in net new incremental "
              "borrowings during fiscal 2019 in connection with the financing of the Esterline acquisition"),
    "TD146": (2020, (26, 26, 43, 5), 49, SH_20, "our total indebtedness, excluding approximately $39.4 million of letters of credit outstanding, was approximately $20.0 billion",
              "124.8% of our total book capitalization"),
    "TD159": (2021, (23, 20, 50, 7), 50, SH_21, "our total indebtedness, excluding approximately $31 million of letters of credit outstanding, was approximately $20 billion",
              "117.1% of our total book capitalization"),
}
# what each 10-K itself says happened after its year-end: a deal or debt that would otherwise leave the text with the older capital events
LATER = {2018: "On October 9, 2018, the Company entered into a merger agreement with Esterline Technologies Corporation (“Esterline”), under which the Company agreed to acquire Esterline",
         2019: "On October 29, 2019, the Company entered into a purchase agreement in connection with a private offering of $2.65 billion aggregate principal amount"}


def vintage(sid, prev):
    fy, (am, oem, dfn, oth), afterpct, forms, debt, cap = VINT[sid]
    y2, doc = f"FY{fy % 100:02d}", f"the FY{fy} 10-K"
    UNIT["mill"] = sid in MILL
    after = f"We estimate that approximately {afterpct}% of our net sales in fiscal year {fy} were generated from aftermarket {'net ' if fy == 2021 else ''}sales"
    debt = f"As of September 30, {fy}, {debt}"
    lead = LEAD if fy < 2020 else LEAD2
    for s in (lead, HOURS, NODIV, CYC, after, debt, cap, *(f.format(x) for f, x in zip(forms, (am, oem, dfn, oth)))):
        need(sid, s)
    assert am + oem + dfn + oth == 100
    EB = r"EBITDA As Defined ?(\(\d\))?"
    if fy < 2021:
        first = lambda label: row(sid, label, 5, after=r"^ITEM 6\. SELECTED FINANCIAL DATA$")[0]
        sales, ebitda = first(r"Net Sales"), first(EB)
        eps, sh = first(CONT), first(r"Total shares for basic and diluted earnings per share")
        cfo, capex = first(r"Operating activities"), first(r"Capital expenditures")
        assert [round(x, 2) for x in first(r"Net earnings per share ?(\(\d\))?" if fy < 2020 else r"Earnings per share ?(\(\d\))?")][:1] == [DISC[fy][0] * (1000 if sid in MILL else 1)]
    else:                      # Item 6 is reserved: the years of the income statement; earlier years keep the latest 10-K that reports them (the ACN FY21 rule)
        need(sid, "SELECTED FINANCIAL DATA [Reserved]")
        sales, eps = row(sid, r"NET SALES", 3, after=r"^CONSOLIDATED STATEMENTS OF INCOME$")[0], row(sid, CONT, 3, after=r"^NET SALES \|")[0]
        sh, ebitda = row(sid, r"Total shares for basic and diluted earnings per share", 3)[0], row(sid, r"EBITDA As Defined", 2, after=r"^The following table sets forth a reconciliation of income")[0]
        cfo, capex = row(sid, r"Net cash provided by operating activities", 3)[0], [-x for x in row(sid, r"Capital expenditures", 3, after=r"^OPERATING ACTIVITIES")[0]]
    pti, tax = row(sid, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", 3)[0], row(sid, r"INCOME TAX PROVISION", 3)[0]
    assert capex[0] > 0
    ys = list(range(fy, fy - len(sales), -1))
    at = lambda v, k: {str(y): k(v[fy - y]) for y in sorted(ys)}
    keep = lambda d: {y: x for y, x in d.items() if int(y) > fy - 10}          # the ten fiscal years to the latest one
    ex = {"2013": EX13, "2014": EX14}
    E, S, D = at(eps, lambda x: x), at(sales, lambda x: round(x / 1e6, 6)), at(sh, lambda x: round(x / 1000, 3))
    if "2018" in E:
        assert E["2018"] == 16.28
        E["2018"] = EPS18
    E = {y: x for y, x in E.items() if y not in ex}
    for key, new, tol in (("eps_normalized", E, 0), ("revenue_usd_b", S, 0.00055), ("diluted_shares_m", D, 0.1)):
        for y in set(prev[key]) & set(new):          # the same figure, to the rounding of a 10-K in millions
            assert abs(prev[key][y] - new[y]) <= (tol if sid in MILL else 0) + 1e-9, (sid, key, y, prev[key][y], new[y], "a year restated by the later 10-K")
    old = lambda key, new: keep({**{y: x for y, x in prev[key].items() if y not in new}, **new})
    e_all = old("eps_normalized", E)
    kept = [y for y in sorted(e_all) if y not in E]
    parts = (["FY2011 leaves out $0.37 of discontinued operations"] if "2011" in e_all else []) + ["FY2017 a loss of $0.57", "FY2018 a loss of $0.08"] + \
            (["FY2019 income of $0.90"] if fy >= 2019 else []) + (["FY2020 income of $0.82"] if fy >= 2020 else [])
    if "2011" not in e_all:
        parts[0] = "FY2017 leaves out a loss of $0.57"
    bits = [f"GAAP diluted EPS under the two-class method, {doc}", f"{', '.join('FY' + y[2:] for y in kept)} as the latest earlier 10-K to give each",
            "continuing operations, so " + ", ".join(parts[:-1]) + (" and " if len(parts) > 1 else "") + parts[-1] + " from discontinued operations",
            "FY2018 is $13.65, without the one-time tax benefit of $2.63 a share, as the company gives it in its Q4 release ($16.28 GAAP)",
            f"the ten fiscal years FY{fy - 9} to FY{fy}"]
    bits += [f"FY{y} is excluded: {t}" for y, t in ex.items()]
    dt_ = f"debt high by design: '{debt}', '{cap}' ({doc})" + (f"; '{need(sid, LATER[fy])}'" if fy in LATER else "")
    out = {
        "fy_label": y2, "published": published(sid)[0], "filed": published(sid)[1], "sources": [sid, "TD122"], "company": "TransDigm Group Incorporated",
        "business_line": "proprietary aircraft components for commercial and military aircraft", "fiscal_year_ends": {str(y): f"{y}-09-30" for y in ys}, "pe_window_start": "2006-10-01",
        "eps_normalized": dict(sorted(e_all.items())), "eps_first_excluded": {}, "eps_excluded": ex, "revenue_usd_b": dict(sorted(old("revenue_usd_b", S).items())),
        "diluted_shares_m": dict(sorted(old("diluted_shares_m", D).items())), "normalization": "; ".join(bits), "shares_note": f"shares for diluted EPS under the two-class method, millions ({doc})",
        "prev_fy_op_margin": share(ebitda[0], sales[0]), "prev_fy_op_margin_note": f"{y2} EBITDA As Defined {usd(ebitda[0])} on net sales {usd(sales[0])}",
        "check_pretax_margin": share(pti[0], sales[0]), "check_pretax_note": f"{y2} income before income taxes {usd(pti[0])} on net sales",
        "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"{y2} income tax provision over income before income taxes", "prev_fy_sales_growth": pct(sales[1], sales[0]),
        "dividend_annual": 0.0, "dividend_note": f"no regular dividend: '{NODIV}' ({doc})", "fcf_m": round((cfo[0] - capex[0]) / 1000, 1), "fcf_label": y2,
        "fcf_note": "cash provided by operating activities less capital expenditures", "debt_text": dt_,
        "groups": [["Commercial aerospace", am + oem], ["Defense aerospace", dfn], ["Other industries", oth]], "groups_basis": f"{y2} approximate shares of net sales ({doc})",
        "margin_signal_name": "EBITDA As Defined margin", "kind": "CYCLICAL", "kind_text": "An indebted aircraft components maker",
        "why": f"{doc}: '{lead}'; '{after}'; '{CYC}'; '{HOURS}'", "aftermarket_pct": afterpct,
    }
    UNIT["mill"] = False
    return out


CAPITAL = [
    ("TD112", "SCHROTH Safety Products sold in a management buyout for about $61 million", "for approximately $61.4 million, subject to a working capital adjustment"),
    ("TD115", "the Kirkhill elastomers business bought from Esterline Technologies for $50 million", "for a total purchase price of $50 million in cash"),
    ("TD116", "an agreement to buy Extant Components (licensed aftermarket parts) for about $525 million", "for approximately $525 million"),
    ("TD117", "a further $700 million of term loans and about $500 million of subordinated debt planned", "incur $700 million in additional tranche E term loans"),
    ("TD118", "Skandia (seating foam for business jets) bought for about $84 million", "for a total purchase price of approximately $84 million, including the assumption of debt"),
    ("TD119", "$1.2 billion of term loans and subordinated notes raised in the quarter", "TransDigm successfully raised $1.2 billion of incremental debt"),
    ("TD120", "assets of NavCom Defense Electronics bought for about $27 million", "for approximately $27 million"),
    ("TD121", "an agreement to buy Esterline Technologies (avionics, sensors, advanced materials) for about $4.0 billion with cash and new term loans",
     "for $122.50 per share in cash"),
    ("TD124", "preliminary first-quarter figures ahead of an offering: net sales of $993 million and EBITDA As Defined of $487 million", "Sales of $993 million"),
    ("TD126", "$4.0 billion of secured notes issued to pay for Esterline, and $550 million of subordinated notes", "$4.0 billion combined aggregate principal amount of 6.25% Senior Secured Notes due 2026"),
    ("TD127", "the Esterline purchase completed", "the Company completed its previously announced acquisition of Esterline"),
    ("TD129", "a binding offer from Eaton to buy Souriau-Sunbank (connectors, bought with Esterline) for about $920 million", "in a transaction valued at approximately $920 million"),
    ("TD130", "a special dividend of $30.00 a share declared (not a rate)", "a special cash dividend of $30.00 on each outstanding share of common stock"),
    ("TD131", "an agreement to sell Esterline Interface Technologies for about $190 million", "for approximately $190 million"),
    ("TD132", "the sale of Esterline Interface Technologies completed", "completed the divestiture of its Esterline Interface Technology group of businesses"),
    ("TD133", "preliminary fiscal 2019 figures without the two businesses being sold: net sales of $5,205 to $5,225 million and EBITDA As Defined of $2,405 to $2,415 million",
     "Net sales of $5,205 million to $5,225 million"),
    ("TD134", "$2.65 billion of subordinated notes issued", "issued $2.65 billion in aggregate principal amount of 5.50% Senior Subordinated Notes due 2027"),
    ("TD137", "the Souriau-Sunbank sale completed and a special dividend of $32.50 a share declared (not a rate)", "a special cash dividend of $32.50 on each outstanding share of common stock"),
    ("TD138", "preliminary first-quarter figures ahead of a refinancing: net sales of $1,465 million and EBITDA As Defined of $681 million", "Net sales from continuing operations of $1,465 million"),
    ("TD140", "on COVID-19 the company 'will reduce its workforce by up to 15%' and expects 'a significant adverse impact on its sales, EBITDA As Defined, and net income for the third quarter'; "
              "no figure given", "will reduce its workforce by up to 15%"),
    ("TD141", "$1.1 billion of secured notes issued", "private offering of $1.1 billion aggregate principal amount of 8.00% Senior Secured Notes due 2025"),
    ("TD142", "a further $400 million of secured notes issued", "private offering of an additional $400 million aggregate principal amount of 6.25% Senior Secured Notes due 2026"),
    ("TD147", "an agreement to buy Cobham Aero Connectivity (antennas and radios) for about $965 million in cash", "for approximately $965 million in cash, including tax benefits"),
    ("TD148", "substantially all of the Cobham Aero Connectivity purchase completed", "has completed substantially all of its acquisition of Cobham Aero Connectivity"),
    ("TD149", "$1.2 billion of subordinated notes issued to replace older ones", "issued $1,200 million in aggregate principal amount of 4.625% Senior Subordinated Notes due 2029"),
    ("TD151", "an agreement to sell ScioTeq and TREALITY (visual displays, bought with Esterline) for about $200 million", "in a transaction valued at approximately $200 million"),
    ("TD152", "$750 million of subordinated notes issued to replace older ones", "issued $750 million in aggregate principal amount of 4.875% Senior Subordinated Notes due 2029"),
    ("TD154", "the sale of ScioTeq and TREALITY completed", "announced today that it has completed the divestiture of its ScioTeq and TREALITY Simulation Visual Systems businesses"),
    ("TD156", "an approach to Meggitt about a possible cash offer", "TransDigm made an approach to Meggitt regarding a possible acquisition"),
    ("TD157", "the company does not intend to make an offer for Meggitt", "it does not intend to make a firm offer for Meggitt PLC"),
]
need("TD140", "a significant adverse impact on its sales, EBITDA As Defined, and net income for the third quarter")
load("TD140")
assert not re.search(r"guidance|withdr[ae]w", TXT["TD140"], re.I), "the April 2020 filing would withdraw the guide itself"

# ── prints, then the year-ago checks ──
new_prints = [make_print(p) for p in PRINTS]
RECAST = {}
tol = lambda k, new_mill: 0 if not new_mill else 50 if k == "dil_sh_k" else 500          # half a unit of a release in millions
for (fy, n), r in sorted(QUARTERS.items()):
    q = QUARTERS.get((fy + 1, n))
    if q and fy >= 2017:
        mill = fy + 1 >= 2020
        d = {k: (r[k], q[f"{k[:-2]}_prior_k"]) for k in ("sales_k", "gp_k", "int_k", "ebitda_k", "ni_k") if abs(q[f"{k[:-2]}_prior_k"] - r[k]) > tol(k, mill)}
        d.update({k: (r[k], q[p]) for k, p in (("eps_q", "eps_q_prior"), ("dil_sh_k", "dil_sh_prior_k"), ("adj_eps_q", "adj_eps_q_prior")) if abs(q[p] - r[k]) > tol(k, mill and k == "dil_sh_k")})
        if d:
            RECAST[f"Q{n} FY{fy % 100:02d}"] = {k: list(v) for k, v in d.items()}
print("recast", RECAST)
RECAST_NAMED = {"Q2 FY19", "Q3 FY19"}                             # Souriau-Sunbank and Esterline Interface Technologies, in discontinued operations
assert set(RECAST) == RECAST_NAMED | {"Q1 FY17", "Q2 FY17", "Q3 FY17"}, RECAST          # FY2017: SCHROTH, in discontinued operations
for q, (a, b) in {"Q2 FY19": (3.60, 3.56), "Q3 FY19": (2.57, 2.27)}.items():
    assert RECAST[q]["eps_q"] == [a, b], (q, RECAST[q])
for fy in (2018, 2019, 2020, 2021):
    qs = [QUARTERS[(fy + 1, n)]["sales_prior_k"] if f"Q{n} FY{fy % 100}" in RECAST_NAMED else QUARTERS[(fy, n)]["sales_k"] for n in (1, 2, 3, 4)]
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    assert abs(sum(qs) - a["revenue_usd_b"] * 1e6) < (2.5 if fy == 2018 else 2000), (fy, qs, a["revenue_usd_b"])

# ── guides: the FY2018 one runs on from the Q4 FY17 release ──
g0 = facts["guides"][-1]
m = re.search(r"EBITDA As Defined \$([\d.]+)-([\d.]+)M", g0["display"])
prev, last = {"ebitda": [float(m[1]), float(m[2])], "eps": g0["eps_guide"], "adj": g0["adj_eps_guide"]}, 2018
new_guides = []
for sid, fy, n, doc, scope, words in GUIDES:
    prev, g = guide(sid, fy, n, doc, scope, words, prev if fy == last else None)
    last = fy
    new_guides.append(g)
WD = "Fiscal 2020 financial guidance withdrawn due to COVID-19 pandemic."
new_guides.append({"fy": 2020, "published": published("TD143")[0], "source": "TD143", "doc": "Q2 FY20 release", "quote": need("TD143", WD), "eps_guide": None, "eps_guide_note": "withdrawn",
                   "rev_guide_usd_b": None, "display": f"the Q2 FY20 release: '{WD}'", "adj_eps_guide": None, "withdrawn": True})
need("TD143", "On April 2, 2020, the Company withdrew its previously provided financial guidance for the fiscal year ending September 30, 2020")
need("TD144", "Fiscal 2020 financial guidance remains suspended due to COVID-19 pandemic.")
need("TD145", "the Company will not provide fiscal year 2021 guidance at this time")
for s in ("TD150", "TD153", "TD155"):
    need(s, "the Company will not provide fiscal year 2021 guidance at this time")
need("TD158", "the Company will not provide full fiscal year 2022 guidance at this time")

# ── vintages ──
VOUT = [facts["history_vintages"][-1]]
for sid in VINT:
    VOUT.append(vintage(sid, VOUT[-1]))
for v in VOUT[1:]:
    fy = 2000 + int(v["fy_label"][2:])
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    assert (v["eps_normalized"].get(str(fy)), v["revenue_usd_b"][str(fy)], v["diluted_shares_m"][str(fy)]) == (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]), fy
    assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["prev_fy_sales_growth"]) == (a["op_margin"], a["pretax_margin"], a["tax_rate"], a["sales_growth"]), fy

# ── themes: each reading on the 10-Ks' own words; a theme is read from the latest 10-K public on the day it goes live ──
KS = ("TD123", "TD136", "TD146", "TD159")
THEMES = {k: (KS, pat, why) for k, (_, pat, why) in P["THEMES"].items()}
THEMES["EV"] = (("TD136", "TD146", "TD159"), r"electric vehicle|battery-electric|\bEVs?\b|\bautomobiles?\b|\bautomotive\b|combustion engine",
                "the 10-K names no electric vehicle and no car or engine maker as a customer; the company sells aircraft components")
THEMES["CRYPTO"] = (("TD136", "TD146", "TD159"), r"\bcrypto|bitcoin|blockchain|digital currenc", "the 10-K names no cryptocurrency, and the company sells aircraft components, not payments or finance")
CLIMATE = "Climate-related regulations designed to address climate change may result in additional compliance costs."
readings = []
for theme, (sids, pat, why) in THEMES.items():
    for sid in sids:
        load(sid)
        hit = [x[0] for x in re.finditer(r".{0,60}(" + pat + r").{0,60}", TXT[sid], re.I)]
        if theme == "ENERGY_TRANSITION":
            need(sid, "higher fuel prices")
            if sid == "TD159":            # the first 10-K to name climate rules: a compliance cost, not a loss of demand or reserves
                assert hit
                need(sid, "Accordingly, we do not anticipate any")
                why = (f"the 10-K names climate rules as a cost of compliance ('{need(sid, CLIMATE)}'), not as a threat to demand for its products, and the company holds no oil, gas or coal")
                hit = []
        assert not hit, (theme, sid, hit[:5])
        readings.append({"theme": theme, "published": published(sid)[0], "source": sid, "reading": "out of scope", "why": why})
readings.sort(key=lambda r: r["published"])

facts["sources"].update({sid: {"published": published(sid)[0], "filed": published(sid)[1], "title": f"TransDigm Group Incorporated, {SRC[sid][3]}",
                               "url": f"https://www.sec.gov/Archives/edgar/data/1260221/{SRC[sid][0].replace('-', '')}/{SRC[sid][0]}.txt", "supports": SRC[sid][4]}
                         for sid in SRC if sid not in facts["sources"]})
facts["prints"] += new_prints
facts["guides"] += new_guides
facts["history_vintages"] += VOUT[1:]
facts["capital"] += [{"published": published(s)[0], "filed": published(s)[1], "source": s, "text": t, "quote": need(s, q)} for s, t, q in CAPITAL]
facts["special_dividends"] += [{"published": published(s)[0], "source": s, "amount": a, "month": m} for s, a, m in (("TD130", 30.0, "August 2019"), ("TD137", 32.5, "December 2019"))]
facts["theme_readings"] += readings
facts["recast_year_ago"] += [{"quarter": q, "source": next(p["source"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                              "published": next(p["published"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                              "own_release_and_recast": d} for q, d in RECAST.items()]
for k, v in early.items():                                      # every fact of 2008-2017 stands unchanged
    if isinstance(v, list):
        assert facts[k][:len(v)] == v, k
    elif k == "sources":
        assert {s: facts[k][s] for s in v} == v, k
    else:
        assert facts[k] == v, k
for k in ("prints", "guides", "history_vintages", "capital"):
    assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_tdg.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("identical" if same else "DIFFERENT")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
print(f"{OUT}: {len(facts['sources'])} sources, {len(facts['prints'])} prints, {len(facts['guides'])} guides, {len(facts['history_vintages'])} vintages, {len(facts['capital'])} capital "
      f"events; {sum(map(len, CHECK.values()))} strings to check")
for t in [t for t in facts["one_off_tests"] + facts["guide_tests"] if t["published"] >= "2018-01-01"]:
    print({k: v for k, v in t.items() if k not in ("source",)})
for p in new_prints:
    print(p["quarter"], p["published"], p["sales_m"], p["sales_pct"], p["organic_pct"], p["ebitda_m"], p["ebitda_bp"], p["gm"], p["gm_bp"], p["int_share"], p["int_bp"], p["eps_q"], p["diluted_shares_m"], p["cash_note"])
