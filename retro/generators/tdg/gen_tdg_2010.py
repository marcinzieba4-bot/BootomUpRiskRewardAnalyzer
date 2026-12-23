#!/usr/bin/env python3
"""
Extend retro/facts/TDG.json to 2010-2013 (TransDigm Group Incorporated, NYSE: TDG, CIK 1260221; retro/README.md, "TDG 2010-2013").

    python3 retro/tools/edgar.py index 1260221 DIR
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2006-03-01 --to 2009-12-31 --forms 8-K 8-K/A 10-K 10-Q 10-Q/A 424B4
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 -I retro/generators/tdg/gen_tdg_2010.py DIR       # -> retro/facts/TDG.json, DIR/checklist_tdg.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_tdg.json

It runs gen_tdg.py (2008-2009) into DIR first and asserts that every fact of that sheet stands unchanged in the extended one; then it adds
the filings of 2010-2013 with the same helpers: each figure from its own labelled row, each guide from its own bullet, each quotation
asserted word for word. It asserts that a year-ago quarter equals that quarter's own release except where a later release recasts it (the
two-class restatement of February 2010; the businesses in discontinued operations from May 2011), and names each such case; that the
quarters add to the year; that the Q4 release agrees with the 10-K; that each guide's 'previously' range is the one before it, with one named
exception; the one-off test of each year and of each guide; that the 10-Ks name no cloud computing; and the 10-Ks' quarterly prices.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "gen_tdg.py")
src = open(BASE, encoding="utf-8").read()
assert src.rstrip().endswith("\nmain()")
G = {"__file__": BASE, "__name__": "gen_tdg_base"}
_argv, sys.argv = sys.argv, [sys.argv[0], sys.argv[1]]
exec(compile(src.rstrip()[:-len("main()")], BASE, "exec"), G)
OUT, DIR = G["OUT"], G["DIR"]
G["OUT"] = os.path.join(DIR, "tdg_2008_2009.json")
G["main"]()                                                    # the 2008-2009 sheet, regenerated from its filings
sys.argv = _argv                                               # only now: main() has a --check of its own
facts = json.load(open(G["OUT"], encoding="utf-8"))
early = json.loads(json.dumps(facts))
need, row, load, norm, num, published, release_time = (G[k] for k in ("need", "row", "load", "norm", "num", "published", "release_time"))
pct, share, usd, SRC, ROWS, TXT, QUARTERS, PX, DAYS, CHECK = (G[k] for k in ("pct", "share", "usd", "SRC", "ROWS", "TXT", "QUARTERS", "PX", "DAYS", "CHECK"))
R, K, Q, M = "EX-99*", "10-K__*", "10-Q__*", "8-K__*"
SRC.update({
    "TD24": ("0001193125-10-026533", "eightk", R, "Q1 FY10 results and restatement of EPS (8-K)", "the Q1 FY10 print, the FY2010 guide and the restated EPS of FY2008 and FY2009"),
    "TD25": ("0001193125-10-026710", "tenk", "10-K_A__*", "FY2009 Form 10-K/A", "the FY2009 history restated to the two-class method"),
    "TD26": ("0001193125-10-113746", "eightk", R, "Q2 FY10 results (8-K)", "the Q2 FY10 print and the FY2010 guide"),
    "TD27": ("0001193125-10-181681", "eightk", R, "Semco Instruments agreement (8-K)", "the purchase of Semco Instruments"),
    "TD28": ("0001193125-10-184108", "eightk", R, "Q3 FY10 results (8-K)", "the Q3 FY10 print and the FY2010 guide"),
    "TD29": ("0001193125-10-216935", "eightk", R, "McKechnie Aerospace agreement (8-K)", "the purchase of McKechnie Aerospace"),
    "TD30": ("0001193125-10-260808", "eightk", R, "Q4 and full-year FY10 results (8-K)", "the Q4 FY10 print and the FY2010 figures"),
    "TD31": ("0001193125-10-260837", "tenk", K, "FY2010 Form 10-K", "the FY2010 history vintage; the business and risk sentences"),
    "TD32": ("0001193125-10-269651", "eightk", R, "Teleflex actuation business agreement (8-K)", "the purchase of the actuation business of Teleflex"),
    "TD33": ("0001193125-10-278830", "eightk", R, "FY2011 guidance (8-K)", "the FY2011 guide"),
    "TD34": ("0001193125-10-280307", "eightk", "EX-99.1*", "Notes offering completed (8-K)", "the $1.55 billion of notes and the tender for the older notes"),
    "TD35": ("0001193125-11-018134", "eightk", R, "Fastener business sale agreement (8-K)", "the sale of the fastener business"),
    "TD36": ("0001193125-11-025099", "eightk", R, "Q1 FY11 results (8-K)", "the Q1 FY11 print and the FY2011 guide"),
    "TD37": ("0001193125-11-060317", "eightk", R, "Fastener business sale completed (8-K)", "the completed sale of the fastener business"),
    "TD38": ("0001193125-11-091873", "eightk", R, "Aero Quality Sales sold (8-K)", "the sale of the distribution business"),
    "TD39": ("0001193125-11-133276", "eightk", R, "Q2 FY11 results (8-K)", "the Q2 FY11 print and the FY2011 guide"),
    "TD40": ("0001193125-11-212246", "eightk", R, "Schneller agreement (8-K)", "the purchase of Schneller"),
    "TD41": ("0001193125-11-215271", "eightk", R, "Q3 FY11 results (8-K)", "the Q3 FY11 print and the FY2011 guide"),
    "TD42": ("0001193125-11-229256", "eightk", R, "Share repurchase program (8-K)", "the $100 million repurchase program"),
    "TD43": ("0001193125-11-301030", "eightk", R, "Harco Laboratories agreement (8-K)", "the purchase of Harco Laboratories"),
    "TD44": ("0001193125-11-314981", "eightk", R, "Q4 and full-year FY11 results (8-K)", "the Q4 FY11 print, the FY2011 figures and the FY2012 guide"),
    "TD45": ("0001193125-11-316657", "tenk", K, "FY2011 Form 10-K", "the FY2011 history vintage; the business and risk sentences"),
    "TD46": ("0001193125-12-020476", "eightk", R, "AmSafe agreement (8-K)", "the purchase of AmSafe"),
    "TD47": ("0001193125-12-042432", "eightk", R, "Q1 FY12 results (8-K)", "the Q1 FY12 print and the FY2012 guide"),
    "TD48": ("0001193125-12-216607", "eightk", R, "Q2 FY12 results (8-K)", "the Q2 FY12 print and the FY2012 guide"),
    "TD49": ("0001193125-12-339260", "eightk", R, "Q3 FY12 results (8-K)", "the Q3 FY12 print and the FY2012 guide"),
    "TD50": ("0001193125-12-393214", "eightk", R, "Aero-Instruments purchase (8-K)", "the purchase of Aero-Instruments"),
    "TD51": ("0001193125-12-413265", "eightk", R, "Special dividend considered (8-K)", "the special dividend under consideration; the FY2012 sales and EBITDA guides reaffirmed"),
    "TD52": ("0001193125-12-423550", "eightk", R, "Special dividend declared (8-K)", "the special dividend of $12.85"),
    "TD53": ("0001193125-12-435318", "eightk", R, "Goodrich pump business agreement (8-K)", "the agreement to buy Goodrich's pump and engine control business"),
    "TD54": ("0001193125-12-471615", "eightk", R, "Q4 and full-year FY12 results (8-K)", "the Q4 FY12 print, the FY2012 figures and the FY2013 guide"),
    "TD55": ("0001193125-12-473908", "tenk", K, "FY2012 Form 10-K", "the FY2012 history vintage; the business and risk sentences"),
    "TD56": ("0001193125-12-493882", "eightk", R, "Goodrich pump business agreement ended (8-K)", "the end of that agreement"),
    "TD57": ("0001193125-13-035495", "eightk", R, "Q1 FY13 results (8-K)", "the Q1 FY13 print and the FY2013 guide"),
    "TD58": ("0001193125-13-037994", "tenq", Q, "Q1 FY13 Form 10-Q", "the Q1 FY13 organic sales growth"),
    "TD59": ("0001193125-13-164118", "eightk", R, "Aerosonic agreement (8-K)", "the purchase of Aerosonic"),
    "TD60": ("0001193125-13-203013", "eightk", R, "Q2 FY13 results (8-K)", "the Q2 FY13 print and the FY2013 guide"),
    "TD61": ("0001193125-13-206855", "tenq", Q, "Q2 FY13 Form 10-Q", "the Q2 FY13 organic sales growth"),
    "TD62": ("0001193125-13-220960", "eightk", R, "Arkwin agreement (8-K)", "the purchase of Arkwin Industries"),
    "TD63": ("0001193125-13-262223", "eightk", M, "Second special dividend considered (8-K)", "the special dividend under consideration"),
    "TD64": ("0001193125-13-266587", "eightk", R, "GE electromechanical actuation agreement (8-K)", "the purchase of GE Aviation's electromechanical actuation business"),
    "TD65": ("0001193125-13-282480", "eightk", R, "Special dividend declared (8-K)", "the special dividend of $22.00"),
    "TD66": ("0001193125-13-320270", "eightk", R, "Q3 FY13 results (8-K)", "the Q3 FY13 print and the FY2013 guide"),
    "TD67": ("0001193125-13-414943", "eightk", M, "Repurchase program increased (8-K)", "the repurchase program raised to $200 million"),
    "TD68": ("0001193125-13-441137", "eightk", R, "Q4 and full-year FY13 results (8-K)", "the Q4 FY13 print, the FY2013 figures and the FY2014 guide"),
    "TD69": ("0001193125-13-443394", "tenk", K, "FY2013 Form 10-K", "the FY2013 history vintage; the business and risk sentences"),
    "TD70": ("0001193125-13-458539", "eightk", R, "Airborne Systems agreement (8-K)", "the purchase of Airborne Systems"),
})

# ── prints: source, quarter, fiscal year, quarter number, the organic sentence and its figure, the outlook quote, the next print ──
PRINTS = [
    ("TD24", "Q1 FY10", 2010, 1, "more than offset the 7.3% decline in organic net sales.", -7.3,
     "we believe we are starting to see indications of commercial aftermarket improvement", "Q2 FY10 print (May 2010)"),
    ("TD26", "Q2 FY10", 2010, 2, "more than offset the 3.4% decline in organic net sales.", -3.4,
     "In the second quarter, our commercial aftermarket sales showed significant sequential improvement, while commercial transport OEM sales were about flat with the prior year.",
     "Q3 FY10 print (August 2010)"),
    ("TD28", "Q3 FY10", 2010, 3, "Organic net sales growth was approximately 2%.", 2, "The third quarter results began to reflect a long awaited upturn in global air traffic.",
     "Q4 FY10 print (November 2010)"),
    ("TD30", "Q4 FY10", 2010, 4, "Organic net sales growth was approximately 4.6%.", 4.6,
     "Despite the uncertain global economy, our fiscal year results ended strong, reflecting the apparent beginning of a long awaited upturn in global air traffic.",
     "Q1 FY11 print (February 2011)"),
    ("TD36", "Q1 FY11", 2011, 1, "Organic net sales growth was approximately 10.6%.", 10.6,
     "We see continuing signs of an improving commercial market as commercial aftermarket sales rose sequentially and were up significantly versus the prior year.",
     "Q2 FY11 print (May 2011)"),
    ("TD39", "Q2 FY11", 2011, 2, "Organic net sales growth was approximately 11.7% driven by improvement in both commercial aftermarket and OEM markets.", 11.7,
     "We remain cautious about the defense market but the commercial markets now appear to be recovering nicely.", "Q3 FY11 print (August 2011)"),
    ("TD41", "Q3 FY11", 2011, 3, "Organic net sales growth was approximately 13.2%", 13.2,
     "The defense revenues, on the other hand, continue to be soft.", "Q4 FY11 print (November 2011)"),
    ("TD44", "Q4 FY11", 2011, 4, "Organic net sales growth was approximately 13.7%", 13.7,
     "there is considerable uncertainty regarding the overall economy and even further uncertainty regarding the United States Defense Budget", "Q1 FY12 print (February 2012)"),
    ("TD47", "Q1 FY12", 2012, 1, "Organic net sales growth of approximately 18.4%", 18.4,
     "Organically, our total commercial aerospace revenues were up over 20% and defense revenues were up in the mid-single-digit percentage range.", "Q2 FY12 print (May 2012)"),
    ("TD48", "Q2 FY12", 2012, 2, "Organic net sales grew approximately 14.9%, of which two-thirds was attributable to strong commercial OEM sales.", 14.9,
     "Our commercial aerospace businesses continue to grow nicely, though the OEM is growing faster than the aftermarket.", "Q3 FY12 print (August 2012)"),
    ("TD49", "Q3 FY12", 2012, 3, "Organic net sales grew approximately 9.5%.", 9.5,
     "Despite a somewhat unsettled market and economic environment, we experienced sales growth in both the commercial OEM and aftermarket, as well as the defense markets.",
     "Q4 FY12 print (November 2012)"),
    ("TD54", "Q4 FY12", 2012, 4, "Organic net sales grew approximately 6.7%.", 6.7, "In the commercial aftermarket, we are assuming revenue growth to be in the 5-10% range.",
     "Q1 FY13 print (February 2013)"),
    ("TD57", "Q1 FY13", 2013, 1, "Organic net sales growth was up slightly.", None,
     "our commercial OEM, commercial aftermarket and defense revenues all experienced modest growth in the quarter", "Q2 FY13 print (May 2013)"),
    ("TD60", "Q2 FY13", 2013, 2, "Organic net sales growth was up slightly.", None, "In spite of our commercial aftermarket revenues continuing softer than anticipated",
     "Q3 FY13 print (August 2013)"),
    ("TD66", "Q3 FY13", 2013, 3, "Organic net sales growth of 4.5% was driven by an increase in sales over the prior year in commercial OEM and defense sales.", 4.5,
     "Our sales and bookings results in the quarter may have begun to indicate an inflection point for recovery in the commercial aftermarket.", "Q4 FY13 print (November 2013)"),
    ("TD68", "Q4 FY13", 2013, 4, "Organic net sales growth of 5.6% was driven by an increase in commercial OEM and defense sales over the prior year.", 5.6,
     "The commercial aftermarket appears to be recovering. However, both the rate of recovery as well as the status of defense funding is still unclear", "Q1 FY14 print (February 2014)"),
]
# the release only says 'up slightly': the organic row of the quarter's 10-Q, a source of its own date
ORGANIC_10Q = {"Q1 FY13": ("TD58", "Organic sales | 357.4 | 352.5 | 4.9 | 1.4%", 1.4), "Q2 FY13": ("TD61", "Organic sales | 425.9 | 418.6 | 7.3 | 1.7%", 1.7)}
CONT = r"Net earnings (\(loss\) )?per share from continuing operations ?[-—–] ?basic and diluted"
LABELS = (("sales_k", r"NET SALES"), ("gp_k", r"GROSS PROFIT"), ("int_k", r"INTEREST EXPENSE ?[-—–] ?Net"), ("ebitda_k", r"EBITDA As Defined"),
          ("ni_k", r"NET (\(LOSS\) )?INCOME( \(LOSS\))?"))
loss = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"


def eps_rows(sid, n):
    """The diluted EPS row (from continuing operations where the release prints that line) and the two-class share count."""
    load(sid)
    cont = any(re.match(CONT + r"\*? \|", l, re.I) for l in ROWS[sid])
    if cont:
        v, line = row(sid, CONT, n)
    else:
        v, line = next((v, l) for i in range(8) for v, l in [row(sid, r"Basic and diluted( \(loss\))?( earnings( \(loss\))? per share)?", n, i)] if max(map(abs, v)) < 100)
    s, sline = row(sid, r"Total shares for basic and diluted earnings per share", n)
    return cont, v, line, s, sline


def quarter_print(sid, q, fy, n, words, organic, quote, nxt):
    pub, _, t = published(sid)
    raw, rows = {}, {}
    for key, label in LABELS:
        (a, b), rows[key] = row(sid, label, 2)
        raw[key], raw[key.replace("_k", "_prior_k")] = a, b
    cont, (raw["eps_q"], raw["eps_q_prior"], *_), rows["eps"], (raw["dil_sh_k"], raw["dil_sh_prior_k"], *_), rows["shares"] = eps_rows(sid, 2)
    (raw["adj_eps_q"], raw["adj_eps_q_prior"]), rows["adj_eps"] = row(sid, r"Adjusted diluted earnings per share under the two-class method", 2)
    (cash, _), rows["cash"] = row(sid, r"Cash and cash equivalents", 2)
    (debt, _), rows["debt"] = row(sid, r"Long-Term Debt", 2)
    need(sid, words), need(sid, quote)
    s, s0 = raw["sales_k"], raw["sales_prior_k"]
    bp = lambda k: round((share(raw[f"{k}_k"], s) - share(raw[f"{k}_prior_k"], s0)) * 100, 1)
    note = f"{loss(raw['eps_q'])} GAAP diluted" + (" from continuing operations" if cont else "")
    if q in QUARTER_ITEMS:
        note += f" after {QUARTER_ITEMS[q][0]}"
        for w in QUARTER_ITEMS[q][1:]:
            need(sid, w)
    p = {"quarter": q, "fy": fy, "q": n, "published": pub, "source": sid, "release": f"{t:%Y-%m-%d}", "release_time": release_time(sid), "raw": raw, "rows": rows,
         "sales_m": round(s / 1000, 3), "sales_pct": pct(s0, s), "organic_pct": organic, "organic_quote": words, "ebitda_m": share(raw["ebitda_k"], s), "ebitda_bp": bp("ebitda"),
         "gm": share(raw["gp_k"], s), "gm_bp": bp("gp"), "int_share": share(raw["int_k"], s), "int_bp": bp("int"), "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"],
         "diluted_shares_m": round(raw["dil_sh_k"] / 1000, 3), "sales_note": f"net sales {usd(s)} against {usd(s0)}, organic: '{words}'",
         "margin_note": f"EBITDA As Defined {usd(raw['ebitda_k'])} and gross profit {usd(raw['gp_k'])}",
         "cash_note": f"cash {usd(cash)}, long-term debt {usd(debt)}",
         "eps_note": f"{note}; the company's adjusted ${raw['adj_eps_q']:.2f} also leaves out stock-based compensation (display only)",
         "outlook_quote": quote, "next_print": nxt}
    if q in ORGANIC_10Q:
        s10, line, v = ORGANIC_10Q[q]
        a, b = (float(x) for x in line.split(" | ")[1:3])
        assert round((a / b - 1) * 100, 1) == v, (q, "the 10-Q's organic growth")
        p["organic_later"] = {"published": published(s10)[0], "source": s10, "pct": v, "quote": need(s10, line)}
    if n == 4:
        p["fy_actual"] = year_actual(sid, fy)
    QUARTERS[(fy, n)] = raw
    return p


# listed one-off items inside a quarter's GAAP EPS, in the release's words
QUARTER_ITEMS = {
    "Q1 FY10": ("$0.57 a share of dividend equivalents to option holders", "($30.3 million, or $0.57 per share)"),
    "Q1 FY11": ("$0.89 a share of refinancing costs", "refinancing of the capital structure of $47.2 million, net of tax, or $0.89 per share"),
    "Q1 FY13": ("$0.70 a share of dividend equivalents to option holders", "Earnings per share were reduced by $0.70 per share representing dividend equivalent payments"),
    "Q2 FY13": ("$0.38 a share of refinancing costs", "of $20.5 million, net of tax, or $0.38 per share"),
    "Q3 FY13": ("$0.70 a share of dividend equivalents to option holders", "Earnings per share were reduced by $0.70 per share representing dividend equivalent payments"),
    "Q4 FY13": ("$1.67 a share of dividend equivalents to option holders", "Earnings per share were reduced by $1.67 per share representing dividend equivalent payments"),
}
# the one-off test of each year (the AAPL FY2002 test of method r2), per share, on the Q4 release's own words
ONE_OFFS = {
    2010: ("TD30", 2.52, {"dividend equivalents": (0.57, "Inclusion of the dividend equivalent payment | — | 0.57")}),
    2011: ("TD44", 2.80, {"refinancing costs": (0.90, "$48.1 million, net of tax, or $0.90 per share"), "dividend equivalents": (0.05, "reduced by $0.05 per share due to dividend equivalent payments")}),
    2012: ("TD54", 5.97, {"dividend equivalents": (0.06, None)}),
    2013: ("TD68", 2.39, {"dividend equivalents": (3.11, "Earnings per share were reduced by $3.11 per share representing dividend equivalent payments of $171.2 million."),
                          "refinancing costs": (0.37, "one-time costs of $20.4 million, net of tax, or $0.37 per share")}),
}
EX13 = ("$2.39 GAAP, distorted by $3.11 a share of dividend equivalents to option holders on two special dividends and $0.37 of refinancing costs, more than the "
        "figure itself; no filing to date gives its EPS without them alone")


def year_actual(sid, fy):
    y2 = f"FY{fy % 100:02d}"
    g = lambda label: row(sid, label, 4)[0][2:]
    (s, s0), (e, _) = g(r"NET SALES"), g(r"EBITDA As Defined")
    (pti, _), (tax, _) = g(r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES"), g(r"INCOME TAX PROVISION")
    cont, v, _, sh, _ = eps_rows(sid, 4)
    eps, shares = v[2], sh[2]
    src_, e1, items = ONE_OFFS[fy]
    assert (src_, e1) == (sid, eps), (fy, eps)
    for k, (x, w) in items.items():
        if w:
            need(sid, w)
    ratio = round(eps / (eps + sum(x for x, _ in items.values())), 3)
    facts.setdefault("one_off_tests", []).append({"fy": fy, "published": published(sid)[0], "source": sid, "eps": eps, "items": {k: x for k, (x, _) in items.items()},
                                                  "share_of_eps_without_them": ratio, "excluded": ratio < 0.5})
    assert (ratio < 0.5) == (fy == 2013), (fy, ratio)
    what = "; ".join(f"${x:.2f} a share of {k}" for k, (x, _) in items.items())
    total = need(sid, "Fiscal 2011 earnings per share of $3.17") and " ($3.17 with discontinued operations)" if fy == 2011 else ""
    out = {"fy": fy, "fy_label": y2, "eps_normalized": eps, "revenue_usd_b": round(s / 1e6, 6), "diluted_shares_m": round(shares / 1000, 3),
           "op_margin": share(e, s), "op_margin_note": f"{y2} EBITDA As Defined {usd(e)} on net sales {usd(s)}, from the Q4 release",
           "pretax_margin": share(pti, s), "pretax_margin_note": f"{y2} income before income taxes {usd(pti)} on net sales, from the Q4 release",
           "sales_growth": pct(s0, s), "tax_rate": round(tax / pti, 4), "tax_note": f"{y2} income tax provision over income before income taxes",
           "normalization_note": f"{y2} ${eps:.2f}, GAAP diluted{' from continuing operations' if cont else ''}{total}, after {what}, from the Q4 release"}
    if ratio < 0.5:
        out.update(eps_normalized=None, eps_as_reported=eps, excluded_note=EX13, normalization_note=f"{y2} is excluded: {EX13} (the Q4 release)")
    return out


# ── guides ──
NUM = r"\$([\d.,]+)( million)?"
VAL = lambda s: float(s.replace(",", "").rstrip("."))
PREV_EXCEPTIONS = {("TD41", "rev"): [1179, 1189], ("TD41", "ebitda"): [574, 580]}      # a range no filing gives before that release: not back-filled
PATS = (("rev", r"(Revenues|Net sales)( from continuing operations)? are anticipated"), ("ni", r"Net income is anticipated"),
        ("ebitda", r"EBITDA As Defined is anticipated"), ("eps", r"Earnings per share (under the “two-class method” )?are expected"),
        ("adj", r"Adjusted earnings per share (under the “two-class method” )?are expected"))


def guide(sid, fy, prev, doc, void=None):
    load(sid)
    out = {}
    for k, pat in PATS:
        line = next(l for l in ROWS[sid] if re.match(r"^([•–-] \| )?" + pat, l) and "in the range of" in l)
        m = re.search(r"in the range of " + NUM + " to " + NUM, line)
        out[k] = [VAL(m[1]), VAL(m[3])]
        need(sid, m[0])
        b = re.search(r"previously in the range of " + NUM + " to " + NUM, line)
        if b and prev:
            got = [VAL(b[1]), VAL(b[3])]
            assert got == PREV_EXCEPTIONS.get((sid, k), prev[k]), (sid, k, got, prev[k])
            assert (sid, k) not in PREV_EXCEPTIONS or got != prev[k]
        if k == "eps":
            quote = need(sid, re.search(r"Earnings per share .*?in the range of \$[\d.]+ to \$[\d.]+ per share", line)[0])
            w = re.search(r"weighted average shares outstanding of ([\d.]+) ?million", line)
    eps_mid, ni_mid = sum(out["eps"]) / 2, sum(out["ni"]) / 2
    sh = float(w[1]) if w else SHARES[fy]
    SHARES[fy] = sh
    ratio = round(eps_mid / (ni_mid / sh), 3)                 # the one-off test on the guide: EPS after dividend equivalents over net income a share
    assert (ratio < 0.5) == bool(void), (sid, ratio)
    y = f"fiscal {fy}"
    g = {"fy": fy, "published": published(sid)[0], "source": sid, "doc": doc, "quote": quote, "eps_guide": None if void else out["eps"], "eps_guide_note": "GAAP diluted",
         "rev_guide_usd_b": [round(x / 1000, 6) for x in out["rev"]],
         "display": (f"for {y} the {doc} also gives net income ${out['ni'][0]:g}-{out['ni'][1]:g}M, EBITDA As Defined ${out['ebitda'][0]:g}-{out['ebitda'][1]:g}M "
                     f"and the company's adjusted EPS ${out['adj'][0]:.2f}-{out['adj'][1]:.2f} (display only)"), "adj_eps_guide": out["adj"]}
    if void:
        g["eps_void"] = void
        g["eps_as_published"] = out["eps"]
    facts.setdefault("guide_tests", []).append({"fy": fy, "published": g["published"], "source": sid, "eps_mid": round(eps_mid, 4), "net_income_mid_m": ni_mid, "shares_m": sh,
                                                "eps_over_net_income_a_share": ratio, "void": bool(void)})
    return out, g


SHARES = {}
VOID13 = ("the range of $2.28 to $2.40 is after dividend equivalents to option holders on two special dividends: under half of the $5.44 a share that its own net income "
          "range gives, so it is read as no guide")
GUIDES = (("TD24", 2010, "Q1 FY10 release"), ("TD26", 2010, "Q2 FY10 release"), ("TD28", 2010, "Q3 FY10 release"), ("TD33", 2011, "guidance release of December 2010"),
          ("TD36", 2011, "Q1 FY11 release"), ("TD39", 2011, "Q2 FY11 release"), ("TD41", 2011, "Q3 FY11 release"), ("TD44", 2012, "Q4 FY11 release"),
          ("TD47", 2012, "Q1 FY12 release"), ("TD48", 2012, "Q2 FY12 release"), ("TD49", 2012, "Q3 FY12 release"), ("TD54", 2013, "Q4 FY12 release"),
          ("TD57", 2013, "Q1 FY13 release"), ("TD60", 2013, "Q2 FY13 release"), ("TD66", 2013, "Q3 FY13 release"), ("TD68", 2014, "Q4 FY13 release"))

# ── history vintages: aftermarket share, OEM share, defense share, other; the aftermarket sentence's percentage; debt and capitalization; later debt ──
CYC = "Our sales to manufacturers of aircraft are cyclical, and a downturn in sales to these manufacturers may adversely affect us."
NODIV = ("We do not anticipate declaring or paying regular cash dividends on our common stock in the near future.",
         "We do not anticipate declaring or paying regular quarterly or annual cash dividends on our common stock in the near future.")
VINT = {
    "TD31": (2010, (40, 23, 34, 3), 60, "$1,771.6 million", "approximately 74.9% of our total capitalization", NODIV[0],
             [("we expect that indebtedness would represent approximately 84% of our total capitalization as of September 30, 2010 on a pro forma basis",
               "; with the McKechnie purchase, '{}'")]),
    "TD45": (2011, (40, 28, 29, 3), 56, "$3,138.4 million", "approximately 79.5% of our total capitalization", NODIV[0], []),
    "TD55": (2012, (42, 29, 23, 6), 55, "$3,619.1 million", "approximately 74.8% of our total capitalization", NODIV[1],
             [("On October 15, 2012 the Company’s Board of Directors authorized and declared a special cash dividend of $12.85 on each outstanding share of common stock",
               "; '{}', paid with new debt")]),
    "TD69": (2013, (39, 30, 25, 6), 53, "$5,731.2 million", "approximately 106.2% of our total capitalization because of our recent dividends funded with indebtedness", NODIV[1], []),
}
FIRST06 = {"2006": "$0.51 GAAP under the two-class method, distorted by $48.6M of refinancing costs, more than its net income"}


def vintage(sid):
    fy, (am, oem, dfn, oth), afterpct, debt, cap, nodiv, later = VINT[sid]
    y2, doc = f"FY{fy % 100:02d}", f"the FY{fy} 10-K"
    after = f"We estimate that approximately {afterpct}% of our net sales in fiscal year {fy} were generated from aftermarket sales"
    debt = f"As of September 30, {fy}, our total indebtedness was approximately {debt}"
    for s in (G["LEAD"], G["HOURS"], nodiv, CYC, after, debt, cap, f"aftermarket, which accounts for approximately {am}% of total sales",
              f"regional and business jet manufacturers, which accounts for approximately {oem}% of total sales", f"the defense market, which accounts for approximately {dfn}% of total sales",
              f"Non-aerospace sales comprise approximately {oth}% of our total sales"):
        need(sid, s)
    assert am + oem + dfn + oth == 100
    first = lambda label: row(sid, label, 5, after=r"^ITEM 6\. \| SELECTED FINANCIAL DATA")[0]
    sales, sh, ebitda = first(r"Net Sales"), first(r"Total shares for basic and diluted earnings per share"), first(r"EBITDA As Defined ?\(\d\)")
    eps = first(r"Basic and diluted ?\(2\)") if fy == 2010 else first(CONT)
    pti, tax = row(sid, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", 3)[0], row(sid, r"INCOME TAX PROVISION", 3)[0]
    cfo, capex = first(r"Operating activities"), first(r"Capital expenditures")
    ys = [y for y in range(fy, fy - 5, -1) if y >= 2007]
    if fy == 2010:
        assert (sales[4], eps[4]) == (435164, 0.51), "FY2006"
    prev = VOUT[-1]                                           # a year the five-year table no longer holds keeps the 10-K before
    at = lambda v, k: {str(y): k(v[fy - y]) for y in sorted(ys)}
    old = lambda key, new: {**{y: x for y, x in prev[key].items() if y not in new}, **new}
    E, S, D = at(eps, lambda x: x), at(sales, lambda x: round(x / 1e6, 6)), at(sh, lambda x: round(x / 1000, 3))
    for key, new in (("eps_normalized", E), ("revenue_usd_b", S), ("diluted_shares_m", D)):
        for y in set(prev[key]) & set(new):
            assert prev[key][y] == new[y], (sid, key, y, "a year restated by the later 10-K")
    kept = [y for y in sorted(prev["eps_normalized"]) if y not in E]
    bits = [f"GAAP diluted EPS under the two-class method, {doc}"]
    if kept:
        bits.append(f"{', '.join('FY' + y[2:] for y in kept)} as the latest earlier 10-K to give {'it' if len(kept) == 1 else 'each'}")
    if fy >= 2011:
        need(sid, "| 0.37 |")
        bits.append("continuing operations, so FY2011 leaves out $0.37 of discontinued operations")
    bits.append("the history starts with FY2007: FY2006's $48.6M of refinancing costs exceed its $25.1M net income and no filing to date gives its EPS without them alone")
    ex = {}
    if fy == 2013:
        assert E["2013"] == 2.39
        E.pop("2013")
        ex = {"2013": EX13}
        bits.append(f"FY2013 is excluded: {EX13}")
    dt_ = f"debt high by design: '{debt}', '{cap}' ({doc})"
    for q, fmt in later:
        dt_ += fmt.format(need(sid, q))
    return {
        "fy_label": y2, "published": published(sid)[0], "filed": published(sid)[1], "sources": [sid], "company": "TransDigm Group Incorporated",
        "business_line": "proprietary aircraft components for commercial and military aircraft", "fiscal_year_ends": {str(y): f"{y}-09-30" for y in ys}, "pe_window_start": "2006-10-01",
        "eps_normalized": old("eps_normalized", E), "eps_first_excluded": FIRST06, "eps_excluded": ex, "revenue_usd_b": old("revenue_usd_b", S), "diluted_shares_m": old("diluted_shares_m", D),
        "normalization": "; ".join(bits), "shares_note": f"shares for diluted EPS under the two-class method, millions ({doc})",
        "prev_fy_op_margin": share(ebitda[0], sales[0]), "prev_fy_op_margin_note": f"{y2} EBITDA As Defined {usd(ebitda[0])} on net sales {usd(sales[0])}",
        "check_pretax_margin": share(pti[0], sales[0]), "check_pretax_note": f"{y2} income before income taxes {usd(pti[0])} on net sales",
        "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"{y2} income tax provision over income before income taxes", "prev_fy_sales_growth": pct(sales[1], sales[0]),
        "dividend_annual": 0.0, "dividend_note": f"no regular dividend: '{nodiv}' ({doc})", "fcf_m": round((cfo[0] - capex[0]) / 1000, 1), "fcf_label": y2,
        "fcf_note": "cash provided by operating activities less capital expenditures", "debt_text": dt_,
        "groups": [["Commercial aerospace", am + oem], ["Defense aerospace", dfn], ["Other industries", oth]], "groups_basis": f"{y2} approximate shares of net sales ({doc})",
        "margin_signal_name": "EBITDA As Defined margin", "kind": "CYCLICAL", "kind_text": "An indebted aircraft components maker",
        "why": f"{doc}: '{G['LEAD']}'; '{after}'; '{CYC}'; '{G['HOURS']}'", "aftermarket_pct": afterpct,
    }


def restated_2009():
    """The FY2009 10-K/A: EPS and shares of FY2007-FY2009 under the two-class method; every other figure and sentence is the FY2009 10-K's."""
    h = json.loads(json.dumps(facts["history_vintages"][-1]))
    assert h["fy_label"] == "FY09" and h["sources"] == ["TD22"]
    first = lambda label, i=0: row("TD25", label, 5, i, after=r"^ITEM 6\. \| SELECTED FINANCIAL DATA")[0]
    sales, eps, sh = first(r"Net Sales"), first(r"Diluted"), first(r"Total shares for basic and diluted earnings per share")
    assert (sales[3], eps[3], first(r"Net income")[3], first(r"Refinancing costs")[3]) == (435164, 0.51, 25117, 48617)
    assert {str(y): round(sales[2009 - y] / 1e6, 6) for y in (2007, 2008, 2009)} == h["revenue_usd_b"], "net sales are not restated"
    need("TD25", "We are filing this Amendment No. 1 to reflect restatements of our basic and diluted earnings per share and weighted average shares outstanding calculations")
    pub, filed, _ = published("TD25")
    h.update(published=pub, filed=filed, sources=["TD22", "TD25"], capital_from=h["published"], eps_first_excluded=FIRST06,
             eps_normalized={str(y): eps[2009 - y] for y in (2007, 2008, 2009)}, diluted_shares_m={str(y): round(sh[2009 - y] / 1000, 3) for y in (2007, 2008, 2009)},
             normalization=("GAAP diluted EPS restated to the two-class method, the FY2009 10-K/A; the history starts with FY2007: FY2006's $48.6M of refinancing costs exceed its "
                            "$25.1M net income and no filing to date gives its EPS without them alone"),
             shares_note="shares for diluted EPS under the two-class method, millions (the FY2009 10-K/A)")
    return h


CAPITAL = [
    ("TD27", "an agreement to buy Semco Instruments for about $73.5 million", "for approximately $73.5 million in cash"),
    ("TD29", "an agreement to buy McKechnie Aerospace for about $1.27 billion, bringing total debt to about $3 billion", "This will bring the total debt to approximately $3 billion"),
    ("TD32", "an agreement to buy the actuation business of Teleflex for about $94 million", "for approximately $94 million in cash"),
    ("TD34", "$1.55 billion of notes issued, with a tender for the $1 billion of older notes", "has successfully completed its previously announced offering of $1.55 billion"),
    ("TD35", "an agreement to sell the fastener business bought with McKechnie for about $240 million", "for approximately $240 million"),
    ("TD37", "that sale completed: 'revenues will be down slightly while EBITDA As Defined is estimated to be flat to modestly up' against the last guide",
     "revenues will be down slightly while EBITDA As Defined is estimated to be flat to modestly up"),
    ("TD38", "the distribution business Aero Quality Sales sold for about $30 million", "for approximately $30 million in cash"),
    ("TD40", "an agreement to buy Schneller (interior surfaces) for about $288.5 million", "for approximately $288.5 million in cash"),
    ("TD42", "a new repurchase program of up to $100 million", "authorized the repurchase of up to $100 million of the Company’s common stock"),
    ("TD43", "an agreement to buy Harco Laboratories for about $84 million", "for approximately $84 million in cash"),
    ("TD46", "an agreement to buy AmSafe (seatbelts and restraints) for about $750 million", "for a total purchase price of approximately $750 million in cash"),
    ("TD50", "Aero-Instruments bought for about $35 million", "for approximately $35 million in cash"),
    ("TD51", "a debt-funded special dividend of $400 million to $850 million under consideration", "is considering paying a cash dividend in the range of $400 million to $850 million"),
    ("TD52", "a special dividend of $12.85 a share declared (not a rate), funded with $700 million of new debt", "$12.85 per share special cash dividend"),
    ("TD53", "an agreement to buy the pump and engine control business of Goodrich for about $236 million", "for approximately $236 million in cash"),
    ("TD56", "the agreement to buy the pump and engine control business of Goodrich ended", "have mutually agreed to terminate the previously announced asset purchase agreement"),
    ("TD59", "an agreement to buy Aerosonic for about $39 million", "in a transaction valued at approximately $39 million on a fully-diluted basis"),
    ("TD62", "an agreement to buy Arkwin Industries for about $286 million", "for approximately $286 million in cash"),
    ("TD63", "a debt-funded special dividend of $1 billion to $1.8 billion under consideration", "a special dividend in the range of $1 billion to $1.8 billion"),
    ("TD64", "an agreement to buy the electromechanical actuation business of GE Aviation for about $150 million", "for approximately $150 million in cash"),
    ("TD65", "a special dividend of $22.00 a share declared (not a rate), funded with $1.4 billion of new debt", "Special Cash Dividend of $22 Per Share"),
    ("TD67", "the repurchase program raised from $100 million to $200 million", "authorized an increase from $100 million to $200 million to the common stock repurchase program"),
    ("TD70", "an agreement to buy Airborne Systems (parachutes) for about $250 million", "for approximately $250 million in cash"),
]

# ── prints, then the year-ago checks ──
new_prints = [quarter_print(*p) for p in PRINTS]
RECAST = {}
for (fy, n), r in sorted(QUARTERS.items()):
    q = QUARTERS.get((fy + 1, n))
    if q and fy >= 2009:
        d = {k: (r[k], q[f"{k[:-2]}_prior_k"]) for k in ("sales_k", "gp_k", "int_k", "ebitda_k", "ni_k") if q[f"{k[:-2]}_prior_k"] != r[k]}
        d.update({k: (r[k], q[p]) for k, p in (("eps_q", "eps_q_prior"), ("dil_sh_k", "dil_sh_prior_k"), ("adj_eps_q", "adj_eps_q_prior")) if q[p] != r[k]})
        if d:
            RECAST[f"Q{n} FY{fy % 100:02d}"] = {k: list(v) for k, v in d.items()}
assert set(RECAST) <= {f"Q{n} FY{y}" for n, y in ((1, "09"), (2, "09"), (3, "09"), (4, "09"), (1, 11), (2, 11), (3, 11))}, RECAST
for n, (as_rep, restated) in enumerate(((0.78, 0.75), (0.80, 0.77), (0.82, 0.79), (0.82, 0.79)), 1):
    d = RECAST[f"Q{n} FY09"]
    assert set(d) == {"eps_q", "dil_sh_k", "adj_eps_q"} and d["eps_q"] == [as_rep, restated], (n, d)
need("TD24", "As restated | 0.75 | 0.77 | 0.79 | 0.79 | 3.10"), need("TD24", "As restated | 0.52 | 0.62 | 0.69 | 0.72 | 2.56")
for fy in (2010, 2011, 2012, 2013):                             # the quarters add to the year (each as the next year's release shows it, where recast)
    qs = [QUARTERS[(fy + 1, n)]["sales_prior_k"] if (fy + 1, n) in QUARTERS else QUARTERS[(fy, n)]["sales_k"] for n in (1, 2, 3, 4)]
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    assert abs(sum(qs) - a["revenue_usd_b"] * 1e6) < 2.5, (fy, qs, a["revenue_usd_b"])

# ── guides: the FY2010 one runs on from the Q4 FY09 release (its EPS on the older share basis) ──
g0 = facts["guides"][-1]
m = re.search(r"net income \$([\d.]+)-([\d.]+)M, EBITDA As Defined \$([\d.]+)-([\d.]+)M", g0["display"])
prev, last = {"rev": [round(x * 1000, 3) for x in g0["rev_guide_usd_b"]], "ni": [float(m[1]), float(m[2])], "ebitda": [float(m[3]), float(m[4])], "eps": g0["eps_guide"], "adj": g0["adj_eps_guide"]}, 2010
new_guides = []
for sid, fy, doc in GUIDES:
    prev, g = guide(sid, fy, prev if fy == last else None, doc, VOID13 if sid == "TD66" else None)
    last = fy
    new_guides.append(g)
need("TD30", "fiscal 2011 guidance will be issued at a later date")

# ── vintages ──
VOUT = [restated_2009()]
for sid in ("TD31", "TD45", "TD55", "TD69"):
    VOUT.append(vintage(sid))
for v in VOUT[1:]:
    fy = 2000 + int(v["fy_label"][2:])
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    assert (v["eps_normalized"].get(str(fy)), v["revenue_usd_b"][str(fy)], v["diluted_shares_m"][str(fy)]) == (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]), fy
    assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["prev_fy_sales_growth"]) == (a["op_margin"], a["pretax_margin"], a["tax_rate"], a["sales_growth"]), fy

# ── CLOUD (live from 2012-10-30): the company's 10-Ks name no cloud computing ──
readings = []
for sid in ("TD45", "TD55", "TD69"):
    load(sid)
    assert not re.search(r"\bcloud\b", TXT[sid], re.I), (sid, "cloud")
    readings.append({"theme": "CLOUD", "published": published(sid)[0], "source": sid, "reading": "out of scope", "why": "the 10-K names no cloud computing, and the company sells aircraft components"})

# ── the 10-Ks' quarterly high and low prices against Yahoo's ──
import datetime as dt  # noqa: E402
n_px = 0
for sid in ("TD31", "TD45", "TD55", "TD69"):
    rows = [re.fullmatch(r"For Quarter ended (\w+ \d+, \d{4}) \| ([\d.]+) \| ([\d.]+)", l) for l in ROWS[sid]]
    ends = [(dt.datetime.strptime(x[1], "%B %d, %Y").date().isoformat(), float(x[2]), float(x[3]), x[0]) for x in rows if x]
    assert len(ends) == 8, (sid, len(ends))
    for (e0, *_), (e1, hi, lo, line) in zip(ends, ends[1:]):
        d = [x for x in DAYS if e0 < x <= e1]
        assert max(abs(max(PX[x][0] for x in d) / hi - 1), abs(min(PX[x][1] for x in d) / lo - 1)) < 0.03, (sid, e1, hi, max(PX[x][0] for x in d), lo, min(PX[x][1] for x in d))
        need(sid, line)
        n_px += 1

facts["sources"].update({sid: {"published": published(sid)[0], "filed": published(sid)[1], "title": f"TransDigm Group Incorporated, {SRC[sid][3]}",
                               "url": f"https://www.sec.gov/Archives/edgar/data/1260221/{SRC[sid][0].replace('-', '')}/{SRC[sid][0]}.txt", "supports": SRC[sid][4]}
                         for sid in SRC if sid not in facts["sources"]})
facts["prints"] += new_prints
facts["guides"] += new_guides
facts["history_vintages"] += VOUT
facts["capital"] += [{"published": published(s)[0], "filed": published(s)[1], "source": s, "text": t, "quote": need(s, q)} for s, t, q in CAPITAL]
facts["special_dividends"] = [{"published": published(s)[0], "source": s, "amount": a, "month": m} for s, a, m in
                              (("TD20", 7.65, "October 2009"), ("TD52", 12.85, "October 2012"), ("TD65", 22.0, "July 2013"))]
facts["theme_readings"] = readings
facts["recast_year_ago"] = [{"quarter": q, "source": next(p["source"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                             "published": next(p["published"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                             "own_release_and_recast": d} for q, d in RECAST.items()]
rt = facts.pop("rule_t")
facts["rule_t"] = rt
for k, v in early.items():                                      # every 2008-2009 fact stands unchanged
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
      f"events; {n_px} more quarterly price ranges agree with Yahoo's; {sum(map(len, CHECK.values()))} strings to check")
for q, d in RECAST.items():
    print("recast year-ago quarter", q, d)
for t in facts["one_off_tests"] + facts["guide_tests"]:
    print({k: v for k, v in t.items() if k not in ("source",)})
