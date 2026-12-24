#!/usr/bin/env python3
"""
Extend retro/facts/TDG.json to 2014-2017 (TransDigm Group Incorporated, NYSE: TDG, CIK 1260221; retro/README.md, "TDG 2014-2017").

    python3 retro/tools/edgar.py index 1260221 DIR
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2006-03-01 --to 2009-12-31 --forms 8-K 8-K/A 10-K 10-Q 10-Q/A 424B4
    python3 retro/tools/edgar.py fetch 1260221 DIR --from 2010-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 -I retro/generators/tdg/gen_tdg_2014.py DIR       # -> retro/facts/TDG.json, DIR/checklist_tdg.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_tdg.json

It runs gen_tdg_2010.py (and so gen_tdg.py) into DIR first and asserts that every fact of 2008-2013 stands unchanged in the extended sheet; then it
adds the filings of 2014-2017 with the same helpers. It asserts that a year-ago quarter equals that quarter's own release except where a later
release recasts it (the first three quarters of FY2016, for ASU 2016-09), that the quarters add to the year (FY2017 less the net sales of the
business that its Q4 release moves to discontinued operations), that each Q4 release agrees with its 10-K, that each guide's 'previously' range is
the one before it, the one-off test of each year and of each guide, that the 10-Ks name none of the themes read, and the 10-Ks' quarterly prices.
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "gen_tdg_2010.py")
src = open(BASE, encoding="utf-8").read()
LINE = 'OUT, DIR = G["OUT"], G["DIR"]\n'
assert src.count(LINE) == 1
N = {"__file__": BASE, "__name__": "gen_tdg_2010_base"}
_argv, sys.argv = sys.argv, [sys.argv[0], sys.argv[1]]
exec(compile(src.replace(LINE, 'OUT, DIR = os.path.join(G["DIR"], "tdg_2008_2013.json"), G["DIR"]\n'), BASE, "exec"), N)     # the 2008-2013 sheet, regenerated
sys.argv = _argv
G, DIR = N["G"], N["DIR"]
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TDG.json")
facts = N["facts"] = json.load(open(N["OUT"], encoding="utf-8"))
early = json.loads(json.dumps(facts))
need, row, load, published, pct, share, usd = (G[k] for k in ("need", "row", "load", "published", "pct", "share", "usd"))
SRC, ROWS, TXT, QUARTERS, PX, DAYS, CHECK = (G[k] for k in ("SRC", "ROWS", "TXT", "QUARTERS", "PX", "DAYS", "CHECK"))
quarter_print, eps_rows, loss, VAL, NUM = (N[k] for k in ("quarter_print", "eps_rows", "loss", "VAL", "NUM"))
R, K, Q, M = "EX-99*", "10-K__*", "10-Q__*", "8-K__*"
CONT = N["CONT"] = r"Net earnings (\(loss\) )?per share from continuing operations ?[-—–]{1,2} ?basic and diluted"

# from Q1 FY16 the balance sheet prints long-term debt net of issuance costs (and discount): the same row, renamed
_row = N["row"]
N["row"] = lambda sid, label, *a, **k: _row(sid, r"Long-Term Debt(, net of debt issuance costs( and OID)?)?" if label == r"Long-Term Debt" else label, *a, **k)

SRC.update({
    "TD71": ("0001193125-14-033914", "eightk", R, "Q1 FY14 results (8-K)", "the Q1 FY14 print and the FY2014 guide"),
    "TD72": ("0001193125-14-086745", "eightk", R, "Elektro-Metall Export purchase (8-K)", "the purchase of Elektro-Metall Export"),
    "TD73": ("0001193125-14-183645", "eightk", R, "Q2 FY14 results (8-K)", "the Q2 FY14 print and the FY2014 guide"),
    "TD74": ("0001193125-14-196250", "eightk", M, "Tender offer and special dividend considered (8-K)", "the special dividend under consideration"),
    "TD75": ("0001193125-14-228611", "eightk", "EX-99*", "Special dividend declared (8-K)", "the special dividend of $25.00"),
    "TD76": ("0001193125-14-294533", "eightk", R, "Q3 FY14 results (8-K)", "the Q3 FY14 print and the FY2014 guide"),
    "TD77": ("0001193125-14-385017", "eightk", M, "Repurchase program (8-K)", "the repurchase program of October 2014"),
    "TD78": ("0001193125-14-410282", "eightk", R, "Q4 and full-year FY14 results (8-K)", "the Q4 FY14 print, the FY2014 figures and the FY2015 guide"),
    "TD79": ("0001193125-14-412880", "tenk", K, "FY2014 Form 10-K", "the FY2014 history vintage; the business and risk sentences"),
    "TD80": ("0001193125-15-021016", "eightk", R, "Q1 FY15 results (8-K)", "the Q1 FY15 print and the FY2015 guide"),
    "TD81": ("0001193125-15-057193", "eightk", R, "Telair Cargo Group agreement (8-K)", "the purchase of the Telair Cargo Group"),
    "TD82": ("0001193125-15-115235", "eightk", R, "Franke Aquarotter aerospace purchase (8-K)", "the purchase of the aerospace business of Franke Aquarotter"),
    "TD83": ("0001193125-15-163302", "eightk", R, "Pexco Aerospace agreement (8-K)", "the purchase of Pexco Aerospace"),
    "TD84": ("0001193125-15-170171", "eightk", R, "Q2 FY15 results (8-K)", "the Q2 FY15 print and the FY2015 guide"),
    "TD85": ("0001193125-15-172341", "tenq", Q, "Q2 FY15 Form 10-Q", "the Q2 FY15 organic sales growth"),
    "TD86": ("0001193125-15-187676", "eightk", M, "Notes, term loan and Pexco purchase completed (8-K)", "the notes and term loan of May 2015"),
    "TD87": ("0001193125-15-266322", "eightk", R, "PneuDraulics agreement (8-K)", "the purchase of PneuDraulics"),
    "TD88": ("0001193125-15-275694", "eightk", R, "Q3 FY15 results (8-K)", "the Q3 FY15 print and the FY2015 guide"),
    "TD89": ("0001260221-15-000010", "eightk", R, "Q4 and full-year FY15 results (8-K)", "the Q4 FY15 print, the FY2015 figures and the FY2016 guide"),
    "TD90": ("0001260221-15-000013", "tenk", K, "FY2015 Form 10-K", "the FY2015 history vintage; the business and risk sentences"),
    "TD91": ("0001260221-15-000021", "eightk", M, "Breeze-Eastern agreement (8-K)", "the purchase of Breeze-Eastern"),
    "TD92": ("0001260221-16-000041", "eightk", R, "Q1 FY16 results (8-K)", "the Q1 FY16 print, the FY2016 guide and the repurchase program of January 2016"),
    "TD93": ("0001260221-16-000051", "eightk", R, "Q2 FY16 results (8-K)", "the Q2 FY16 print and the FY2016 guide"),
    "TD94": ("0001260221-16-000057", "eightk", R, "Data Device Corporation agreement (8-K)", "the purchase of Data Device Corporation"),
    "TD95": ("0001193125-16-617953", "eightk", M, "Notes and term loan completed (8-K)", "the notes and term loan of June 2016"),
    "TD96": ("0001260221-16-000074", "eightk", R, "Q3 FY16 results (8-K)", "the Q3 FY16 print and the FY2016 guide"),
    "TD97": ("0001260221-16-000081", "eightk", M, "Young & Franklin agreement (8-K)", "the purchase of Young & Franklin"),
    "TD98": ("0001260221-16-000087", "eightk", R, "Special dividend considered (8-K)", "the special dividend under consideration; the FY2016 guide in words"),
    "TD99": ("0001260221-16-000096", "eightk", R, "Special dividend declared (8-K)", "the special dividend of $24.00"),
    "TD100": ("0001260221-16-000099", "eightk", R, "Q4 and full-year FY16 results (8-K)", "the Q4 FY16 print, the FY2016 figures and the FY2017 guide"),
    "TD101": ("0001260221-16-000107", "tenk", K, "FY2016 Form 10-K", "the FY2016 history vintage; the business and risk sentences"),
    "TD102": ("0001260221-17-000007", "eightk", R, "Q1 FY17 results (8-K)", "the Q1 FY17 print and the FY2017 guide"),
    "TD103": ("0001260221-17-000011", "eightk", R, "SCHROTH purchase (8-K)", "the purchase of SCHROTH Safety Products"),
    "TD104": ("0001193125-17-074698", "eightk", M, "Repurchase program (8-K)", "the repurchase program of March 2017"),
    "TD105": ("0001260221-17-000032", "eightk", R, "Q2 FY17 results (8-K)", "the Q2 FY17 print and the FY2017 guide"),
    "TD106": ("0001260221-17-000040", "eightk", R, "Three product lines purchased (8-K)", "the purchase of three product lines"),
    "TD107": ("0001260221-17-000043", "eightk", R, "Q3 FY17 results (8-K)", "the Q3 FY17 print, the FY2017 guide and the special dividend under consideration"),
    "TD108": ("0001193125-17-266115", "eightk", R, "Special dividend declared (8-K)", "the special dividend of $22.00 of August 2017"),
    "TD109": ("0001260221-17-000057", "eightk", R, "Q4 and full-year FY17 results (8-K)", "the Q4 FY17 print, the FY2017 figures and the FY2018 guide"),
    "TD110": ("0001260221-17-000060", "tenk", K, "FY2017 Form 10-K", "the FY2017 history vintage; the business and risk sentences"),
    "TD111": ("0001260221-17-000062", "eightk", R, "SCHROTH sale agreement (8-K)", "the agreed sale of SCHROTH Safety Products"),
})

# ── prints: source, quarter, fiscal year, quarter number, the organic sentence, its figure (or how the release's own figures give it), the outlook
#    quote, the next print. ('usd', x): the acquisitions' $x million of the change; ('share', x): their share of the increase; None: words only ──
PRINTS = [
    ("TD71", "Q1 FY14", 2014, 1, "Organic net sales grew approximately 9.1%.", 9.1,
     "we see continuing signs of an improving commercial aftermarket as commercial aftermarket sales rose both sequentially and versus the prior year", "Q2 FY14 print (May 2014)"),
    ("TD73", "Q2 FY14", 2014, 2, "Organic net sales grew approximately 6.1%.", 6.1,
     "Underlying trends supporting our commercial aerospace markets continue to be positive with ongoing recovery in the commercial aftermarket and continued growth in commercial OEM.",
     "Q3 FY14 print (August 2014)"),
    ("TD76", "Q3 FY14", 2014, 3, "Organic net sales grew approximately 6.9%.", 6.9,
     "We are decreasing EPS and adjusted EPS guidance to reflect the impact of the recent dividend and refinancing.", "Q4 FY14 print (November 2014)"),
    ("TD78", "Q4 FY14", 2014, 4, "Organic net sales grew approximately 10.1%, of which approximately two-thirds was attributable to strong commercial aftermarket sales.", 10.1,
     "The commercial aftermarket recovered nicely in the second half of our fiscal year, and perhaps even ran a little ahead of itself in the fourth quarter.",
     "Q1 FY15 print (January 2015)"),
    ("TD80", "Q1 FY15", 2015, 1, "accounted for approximately 75% of the increase in net sales. Organic net sales growth accounted for the balance of the sales increase.", ("share", 75),
     "our market assumptions still look about the same as originally communicated", "Q2 FY15 print (May 2015)"),
    ("TD84", "Q2 FY15", 2015, 2, "Organic net sales grew in the low-single digits", None,
     "softness in the business jet and helicopter aftermarket pulled the overall quarterly commercial aftermarket increase down to about 7%", "Q3 FY15 print (August 2015)"),
    ("TD88", "Q3 FY15", 2015, 3, "contributed approximately 80% of the increase in net sales. Organic net sales growth accounted for the balance of the sales increase.", ("share", 80),
     "Our fiscal third quarter operating results were right in-line with our previous guidance in spite of some softness in the commercial aerospace business.",
     "Q4 FY15 print (November 2015)"),
    ("TD89", "Q4 FY15", 2015, 4, "contributed approximately $139.1 million of the increase in net sales. Organic net sales growth accounted for the balance of the sales increase.", ("usd", 139.1),
     "We are a bit cautious as we head into fiscal 2016.", "Q1 FY16 print (February 2016)"),
    ("TD92", "Q1 FY16", 2016, 1, "contributed approximately $121.4 million of the increase in net sales, partially offset by a slight decrease in organic net sales.", ("usd", 121.4),
     "We saw modest increases in commercial transport OEM and aftermarket revenues offset by declines in business jet and helicopter revenue.", "Q2 FY16 print (May 2016)"),
    ("TD93", "Q2 FY16", 2016, 2, "Organic net sales growth was approximately 4.4%.", 4.4,
     "commercial aftermarket as second quarter sales rose sharply versus the prior year", "Q3 FY16 print (August 2016)"),
    ("TD96", "Q3 FY16", 2016, 3, "Organic net sales growth was 8.3%.", 8.3, "We are encouraged to see continuing improvement in the commercial aftermarket.",
     "Q4 FY16 print (November 2016)"),
    ("TD100", "Q4 FY16", 2016, 4, "contributed $88.6 million of the increase, partially offset by a slight decrease in organic sales.", ("usd", 88.6),
     "We remain cautious on the duration of the commercial transport OEM cycle", "Q1 FY17 print (February 2017)"),
    ("TD102", "Q1 FY17", 2017, 1, "Organic net sales growth was 3.5%.", 3.5,
     "Bookings, or incoming orders were particularly strong in the commercial aftermarket, while the much smaller business jet and helicopter markets remained weak.",
     "Q2 FY17 print (May 2017)"),
    ("TD105", "Q2 FY17", 2017, 2, "Organic net sales growth was up approximately 1%.", 1,
     "Commercial aftermarket revenues for the current fiscal second quarter compared slightly unfavorably to a very difficult comparison in the prior year quarter.",
     "Q3 FY17 print (August 2017)"),
    ("TD107", "Q3 FY17", 2017, 3, "Organic net sales growth was up approximately 3%.", 3,
     "This was partially offset by continuing weakness in our business jet and helicopter aftermarket revenues.", "Q4 FY17 print (November 2017)"),
    ("TD109", "Q4 FY17", 2017, 4, "Organic net sales growth was 2.7%.", 2.7,
     "Our fiscal 2018 guidance assumes that our commercial aftermarket and OEM revenues will grow in mid single-digit percentage range", "Q1 FY18 print (February 2018)"),
]
N["ORGANIC_10Q"]["Q2 FY15"] = ("TD85", "Organic sales | 610.6 | 590.8 | 19.8 | 3.4%", 3.4)
N["QUARTER_ITEMS"].update({
    "Q3 FY14": ("$1.94 a share of dividend equivalents to option holders and $1.55 of refinancing costs", "of $88.6 million, net of tax, or $1.55 per share",
                "Earnings per share were reduced in both 2014 and 2013 by $1.94 per share and $0.70 per share respectively, representing dividend equivalent payments"),
    "Q1 FY17": ("$1.70 a share of dividend equivalents to option holders and $0.39 of refinancing costs", "Refinancing costs | 0.39 | —",
                "Earnings per share were reduced in both 2017 and 2016 by $1.70 per share and $0.05 per share, respectively, representing dividend equivalent payments"),
    "Q4 FY17": ("$1.15 a share of dividend equivalents to option holders", "Earnings per share were reduced in the quarter by $1.15 per share representing dividend equivalent payments"),
})

# ── the one-off test of each year (the AAPL FY2002 test of method r2), per share, on the Q4 release's own words: the items FY2013 was tested on ──
ONE_OFFS = {
    2014: ("TD78", 3.16, {"dividend equivalents": (2.22, "Earnings per share were reduced in both fiscal 2014 and 2013 by $2.22 per share and $3.11 per share respectively"),
                          "refinancing costs": (1.58, "of $90.0 million, net of tax, or $1.58 per share")}),
    2015: ("TD89", 7.84, {"dividend equivalents": (0.06, "Earnings per share were reduced in both fiscal 2015 and 2014 by $0.06 per share and $2.22 per share respectively"),
                          "refinancing costs": (0.23, "refinancing costs of $12.9 million, net of tax, or $0.23 per share")}),
    2016: ("TD100", 10.39, {"dividend equivalents": (0.05, "Inclusion of the dividend equivalent payments | — | — | 0.05 | 0.06"),
                            "refinancing costs": (0.20, "Refinancing costs | — | — | 0.20 | 0.23")}),
    2017: ("TD109", 8.45, {"dividend equivalents": (2.87, "Earnings per share were reduced in both 2017 and 2016 by $2.87 per share and $0.05 per share"),
                           "refinancing costs": (0.50, "Refinancing costs | 0.05 | — | 0.50 | 0.20")}),
}
EX13 = N["EX13"]
EX14 = ("$3.16 GAAP, distorted by $2.22 a share of dividend equivalents to option holders on a special dividend and $1.58 of refinancing costs, together more than the "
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
    for x, w in items.values():
        need(sid, w)
    ratio = round(eps / (eps + sum(x for x, _ in items.values())), 3)
    facts["one_off_tests"].append({"fy": fy, "published": published(sid)[0], "source": sid, "eps": eps, "items": {k: x for k, (x, _) in items.items()},
                                   "share_of_eps_without_them": ratio, "excluded": ratio < 0.5})
    assert (ratio < 0.5) == (fy == 2014), (fy, ratio)
    what = "; ".join(f"${x:.2f} a share of {k}" for k, (x, _) in items.items())
    total = ""
    if fy == 2017:
        need(sid, "Net loss per share from discontinued operations--basic and diluted | (0.56) | — | (0.57) | —")
        total = " ($7.88 with discontinued operations)"
    out = {"fy": fy, "fy_label": y2, "eps_normalized": eps, "revenue_usd_b": round(s / 1e6, 6), "diluted_shares_m": round(shares / 1000, 3),
           "op_margin": share(e, s), "op_margin_note": f"{y2} EBITDA As Defined {usd(e)} on net sales {usd(s)}, from the Q4 release",
           "pretax_margin": share(pti, s), "pretax_margin_note": f"{y2} income before income taxes {usd(pti)} on net sales, from the Q4 release",
           "sales_growth": pct(s0, s), "tax_rate": round(tax / pti, 4), "tax_note": f"{y2} income tax provision over income before income taxes",
           "normalization_note": f"{y2} ${eps:.2f}, GAAP diluted{' from continuing operations' if cont else ''}{total}, after {what}, from the Q4 release"}
    if ratio < 0.5:
        out.update(eps_normalized=None, eps_as_reported=eps, excluded_note=EX14, normalization_note=f"{y2} is excluded: {EX14} (the Q4 release)")
    return out


N["year_actual"] = year_actual


def derived_organic(sid, how):
    """Organic growth from the release's own figures (the rule-T formula): the change less what the acquisitions contributed, over the year-ago sales."""
    (s, s0), _ = row(sid, r"NET SALES", 2)
    kind, x = how
    acquired = x * 1000 if kind == "usd" else (s - s0) * x / 100
    return round((s - s0 - acquired) / s0 * 100 + 0.0, 1)


def make_print(p):
    sid, q, fy, n, words, organic, quote, nxt = p
    v = derived_organic(sid, organic) if isinstance(organic, tuple) else organic
    out = quarter_print(sid, q, fy, n, words, v, quote, nxt)
    if isinstance(organic, tuple):
        out["sales_note"] += f" ({v:+.1f}% organic on the release's figures)"
    return out


# ── guides ──
PATS = (("rev", r"Net sales are anticipated"), ("ni", r"Net income (from continuing operations )?is anticipated"), ("ebitda", r"EBITDA As Defined is anticipated"),
        ("eps", r"Earnings per share (from continuing operations )?are expected"), ("adj", r"Adjusted earnings per share are expected"))
GUIDES = (("TD71", 2014, 1, "Q1 FY14 release"), ("TD73", 2014, 2, "Q2 FY14 release"), ("TD76", 2014, 3, "Q3 FY14 release"), ("TD78", 2015, 0, "Q4 FY14 release"),
          ("TD80", 2015, 1, "Q1 FY15 release"), ("TD84", 2015, 2, "Q2 FY15 release"), ("TD88", 2015, 3, "Q3 FY15 release"), ("TD89", 2016, 0, "Q4 FY15 release"),
          ("TD92", 2016, 1, "Q1 FY16 release"), ("TD93", 2016, 2, "Q2 FY16 release"), ("TD96", 2016, 3, "Q3 FY16 release"), ("TD100", 2017, 0, "Q4 FY16 release"),
          ("TD102", 2017, 1, "Q1 FY17 release"), ("TD105", 2017, 2, "Q2 FY17 release"), ("TD107", 2017, 3, "Q3 FY17 release"), ("TD109", 2018, 0, "Q4 FY17 release"))
SHARES = N["SHARES"]
VOID14 = ("the range of $2.96 to $3.06 is after dividend equivalents to option holders on the special dividend of June 2014 and $1.55 a share of refinancing costs booked "
          "to date: under half of the $6.72 a share that its own net income range gives without those costs, so it is read as no guide")


def refinancing(sid, n):
    """Refinancing costs a share of the fiscal year to date, after tax, from the release's reconciliation (none before the year's first quarter)."""
    if n == 0:
        return 0.0
    load(sid)
    rows = [l for l in ROWS[sid] if re.match(r"Refinancing costs \| (—|\d\.\d\d)( \| (—|\d\.\d\d))+$", l)]
    if not rows:
        return 0.0
    c = [G["num"](x) for x in need(sid, rows[0]).split(" | ")[1:]]
    assert len(c) == (2 if n == 1 else 4), (sid, rows)
    return c[0 if n == 1 else 2]


def guide(sid, fy, n, prev, doc, void=None):
    load(sid)
    out = {}
    for k, pat in PATS:
        line = next(l for l in ROWS[sid] if re.match(r"^([•–-] \| )?" + pat, l) and "in the range of" in l)
        m = re.search(r"in the range of " + NUM + " to " + NUM, line)
        out[k] = [VAL(m[1]), VAL(m[3])]
        need(sid, m[0])
        b = re.search(r"previously in the range of " + NUM + " to " + NUM, line)
        if b:
            assert prev and [VAL(b[1]), VAL(b[3])] == prev[k], (sid, k, b[0], prev)
        if k == "eps":
            quote = need(sid, re.search(r"Earnings per share .*?in the range of \$[\d.]+ to \$[\d.]+ per share", line)[0])
            w = re.search(r"weighted average shares outstanding of ([\d.]+)", line)
            cont = " from continuing operations" if "from continuing operations" in m.string[:m.start()] else ""
    eps_mid, ni_mid = sum(out["eps"]) / 2, sum(out["ni"]) / 2
    SHARES[fy] = sh = float(w[1]) if w else SHARES[fy]
    refi = refinancing(sid, n)
    ratio = round(eps_mid / (ni_mid / sh + refi), 3)          # the one-off test: EPS over net income a share without the refinancing costs booked
    assert (ratio < 0.5) == bool(void), (sid, ratio)
    if void:
        assert (refi, round(ni_mid / sh + refi, 2)) == (1.55, 6.72), (refi, ni_mid / sh + refi)
    g = {"fy": fy, "published": published(sid)[0], "source": sid, "doc": doc, "quote": quote, "eps_guide": None if void else out["eps"], "eps_guide_note": "GAAP diluted" + cont,
         "rev_guide_usd_b": [round(x / 1000, 6) for x in out["rev"]],
         "display": (f"for fiscal {fy} the {doc} also gives net income{cont} ${out['ni'][0]:g}-{out['ni'][1]:g}M, EBITDA As Defined ${out['ebitda'][0]:g}-{out['ebitda'][1]:g}M "
                     f"and the company's adjusted EPS ${out['adj'][0]:.2f}-{out['adj'][1]:.2f} (display only)"), "adj_eps_guide": out["adj"]}
    if void:
        g["eps_void"] = void
        g["eps_as_published"] = out["eps"]
    facts["guide_tests"].append({"fy": fy, "published": g["published"], "source": sid, "eps_mid": round(eps_mid, 4), "net_income_mid_m": ni_mid, "shares_m": sh,
                                 "refinancing_a_share_to_date": refi, "eps_over_net_income_a_share": ratio, "void": bool(void)})
    return out, g


# the refinancing costs added to the test change no decision of 2010-2013 (each release's own figure for the year to date)
for sid, refi in (("TD36", 0.89), ("TD39", 0.90), ("TD41", 0.90), ("TD60", 0.38), ("TD66", 0.38)):
    t = next(t for t in facts["guide_tests"] if t["source"] == sid)
    assert (t["eps_mid"] / (t["net_income_mid_m"] / t["shares_m"] + refi) < 0.5) == t["void"], (sid, "the test with refinancing costs")

# ── history vintages: aftermarket, OEM, defense and other shares; the aftermarket sentence's percentage; debt; capitalization; later debt ──
CYC, LEAD = N["CYC"], G["LEAD"]
HOURS = {"TD79": G["HOURS"], "TD90": G["HOURS"], "TD101": "Our commercial b" + G["HOURS"][len("Our b"):], "TD110": "Our commercial b" + G["HOURS"][len("Our b"):]}
NODIV = {"TD79": N["NODIV"][1], "TD90": N["NODIV"][1], "TD101": "We do not anticipate declaring regular quarterly or annual cash dividends on our common stock in the near future.",
         "TD110": "We do not anticipate declaring regular quarterly or annual cash dividends on our common stock in the near future."}
VINT = {
    "TD79": (2014, (37, 28, 30, 5), 55, "our total indebtedness was approximately $7,473.1 million",
             "approximately 126.3% of our total capitalization because of our recent dividends funded with indebtedness", None),
    "TD90": (2015, (37, 29, 29, 5), 54, "our total indebtedness was approximately $8,427.3 million",
             "approximately 114.1% of our total book capitalization because of our prior year dividends being funded with indebtedness", None),
    "TD101": (2016, (37, 29, 30, 4), 54, "our total indebtedness, excluding approximately $17 million of outstanding letters of credit, was approximately $10.2 billion",
              "106.8% of our total book capitalization as a result of our prior year dividends being funded with indebtedness",
              "On October 14, 2016, TD Group’s Board of Directors authorized and declared a special cash dividend of $24.00 on each outstanding share of common stock"),
    "TD110": (2017, (35, 26, 34, 5), 55, "our total indebtedness, excluding approximately $16 million of letters of credit outstanding, was approximately $11.8 billion",
              "133.5% of our total book capitalization as a result of our dividends being funded, in part, with indebtedness", None),
}


def vintage(sid, prev):
    fy, (am, oem, dfn, oth), afterpct, debt, cap, later = VINT[sid]
    y2, doc = f"FY{fy % 100:02d}", f"the FY{fy} 10-K"
    after = f"We estimate that approximately {afterpct}% of our net sales in fiscal year {fy} were generated from aftermarket sales"
    debt = f"As of September 30, {fy}, {debt}"
    for s in (LEAD, HOURS[sid], NODIV[sid], CYC, after, debt, cap, f"aftermarket, which accounts for approximately {am}% of total sales",
              f"which accounts for approximately {oem}% of total sales", f"the defense market, which accounts for approximately {dfn}% of total sales",
              f"Non-aerospace sales comprise approximately {oth}% of our total sales"):
        need(sid, s)
    assert am + oem + dfn + oth == 100
    first = lambda label: row(sid, label, 5, after=r"^ITEM 6\.( \|)? SELECTED FINANCIAL DATA$")[0]
    sales, sh, ebitda = first(r"Net Sales"), first(r"Total shares for basic and diluted earnings per share"), first(r"EBITDA As Defined ?(\(\d\))?")
    eps = first(rf"{CONT}|Net earnings per share ?(\(\d\))?")
    pti, tax = row(sid, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", 3)[0], row(sid, r"INCOME TAX PROVISION", 3)[0]
    cfo, capex = first(r"Operating activities"), first(r"Capital expenditures")
    ys = list(range(fy, fy - 5, -1))
    at = lambda v, k: {str(y): k(v[fy - y]) for y in sorted(ys)}
    keep = lambda d: {y: x for y, x in d.items() if int(y) > fy - 10}          # the ten fiscal years to the latest one
    ex = {y: t for y, t in (("2013", EX13), ("2014", EX14))}
    E, S, D = at(eps, lambda x: x), at(sales, lambda x: round(x / 1e6, 6)), at(sh, lambda x: round(x / 1000, 3))
    assert (E["2013"], E["2014"]) == (2.39, 3.16)
    E = {y: x for y, x in E.items() if y not in ex}
    for key, new in (("eps_normalized", E), ("revenue_usd_b", S), ("diluted_shares_m", D)):
        for y in set(prev[key]) & set(new):
            assert prev[key][y] == new[y], (sid, key, y, "a year restated by the later 10-K")
    old = lambda key, new: keep({**{y: x for y, x in prev[key].items() if y not in new}, **new})
    e_all = old("eps_normalized", E)
    kept = [y for y in sorted(e_all) if y not in E]
    bits = [f"GAAP diluted EPS under the two-class method, {doc}",
            f"{', '.join('FY' + y[2:] for y in kept)} as the latest earlier 10-K to give each",
            "continuing operations, so FY2011 leaves out $0.37 of discontinued operations" + (" and FY2017 a loss of $0.57" if fy == 2017 else "")]
    if fy == 2017:
        need(sid, "| (0.57) | — | — | — | —")
        bits.append("the ten fiscal years FY2008 to FY2017")
    else:
        bits.append("the history starts with FY2007: FY2006's $48.6M of refinancing costs exceed its $25.1M net income and no filing to date gives its EPS without them alone")
    bits += [f"FY{y} is excluded: {t}" for y, t in ex.items()]
    dt_ = f"debt high by design: '{debt}', '{cap}' ({doc})" + (f"; '{need(sid, later)}'" if later else "")
    return {
        "fy_label": y2, "published": published(sid)[0], "filed": published(sid)[1], "sources": [sid], "company": "TransDigm Group Incorporated",
        "business_line": "proprietary aircraft components for commercial and military aircraft", "fiscal_year_ends": {str(y): f"{y}-09-30" for y in ys}, "pe_window_start": "2006-10-01",
        "eps_normalized": e_all, "eps_first_excluded": N["FIRST06"] if fy < 2017 else {}, "eps_excluded": ex, "revenue_usd_b": old("revenue_usd_b", S),
        "diluted_shares_m": old("diluted_shares_m", D), "normalization": "; ".join(bits), "shares_note": f"shares for diluted EPS under the two-class method, millions ({doc})",
        "prev_fy_op_margin": share(ebitda[0], sales[0]), "prev_fy_op_margin_note": f"{y2} EBITDA As Defined {usd(ebitda[0])} on net sales {usd(sales[0])}",
        "check_pretax_margin": share(pti[0], sales[0]), "check_pretax_note": f"{y2} income before income taxes {usd(pti[0])} on net sales",
        "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"{y2} income tax provision over income before income taxes", "prev_fy_sales_growth": pct(sales[1], sales[0]),
        "dividend_annual": 0.0, "dividend_note": f"no regular dividend: '{NODIV[sid]}' ({doc})", "fcf_m": round((cfo[0] - capex[0]) / 1000, 1), "fcf_label": y2,
        "fcf_note": "cash provided by operating activities less capital expenditures", "debt_text": dt_,
        "groups": [["Commercial aerospace", am + oem], ["Defense aerospace", dfn], ["Other industries", oth]], "groups_basis": f"{y2} approximate shares of net sales ({doc})",
        "margin_signal_name": "EBITDA As Defined margin", "kind": "CYCLICAL", "kind_text": "An indebted aircraft components maker",
        "why": f"{doc}: '{LEAD}'; '{after}'; '{CYC}'; '{HOURS[sid]}'", "aftermarket_pct": afterpct,
    }


CAPITAL = [
    ("TD72", "Elektro-Metall Export (harnesses and components) bought for about $47 million", "for approximately $47.4 million made up of $40.3 million in cash plus the assumption"),
    ("TD74", "a debt-funded special dividend of $900 million to $1.5 billion under consideration, with a tender for $1.6 billion of older notes",
     "a special dividend in the range of $900 million to $1.5 billion"),
    ("TD75", "a special dividend of $25.00 a share declared (not a rate), funded with new notes and term loans", "a special cash dividend of $25.00 on each outstanding share of common stock"),
    ("TD77", "a new repurchase program of up to $250 million", "authorizes the Company to repurchase up to $250 million of the Company’s common stock"),
    ("TD81", "an agreement to buy the Telair Cargo Group (cargo loading) for about $725 million", "for a total purchase price of approximately $725 million in cash"),
    ("TD82", "the aerospace business of Franke Aquarotter bought for about $75 million", "for approximately $75 million in cash"),
    ("TD83", "an agreement to buy Pexco Aerospace (interior plastics) for about $496 million", "for approximately $496 million in cash"),
    ("TD86", "$450 million of notes issued and a $1.04 billion term loan drawn", "an additional incremental term loan of $1.04 billion"),
    ("TD87", "an agreement to buy PneuDraulics (hydraulic and pneumatic controls) for about $325 million", "for approximately $325 million in cash"),
    ("TD91", "an agreement to buy Breeze-Eastern (hoists and winches) for about $206 million", "in a transaction valued at approximately $206 million"),
    ("TD92", "a new repurchase program of up to $450 million", "not to exceed $450 million"),
    ("TD94", "an agreement to buy Data Device Corporation (data bus and power controls) for about $1.0 billion", "for a total purchase price of $1.0 billion in cash"),
    ("TD95", "$950 million of notes issued and a $500 million term loan drawn", "the previously announced private offering of $950 million aggregate principal amount"),
    ("TD97", "an agreement to buy Young & Franklin (valves and actuators) for about $260 million", "The cash purchase price of $260 million"),
    ("TD98", "a debt-funded special dividend of $1.1 billion to $1.5 billion under consideration; fiscal 2016 EBITDA As Defined expected 'at or modestly above the midpoint' of the guided "
             "range and net sales 'at or slightly below the low end'", "net sales to be at or slightly below the low end of the guidance range"),
    ("TD99", "a special dividend of $24.00 a share declared (not a rate), funded with $650 million of new term loans and cash", "a special cash dividend of $24.00 on each outstanding share of common stock"),
    ("TD103", "SCHROTH Safety Products (restraint systems) bought for about $90 million", "for approximately $90 million in cash"),
    ("TD104", "a new repurchase program of up to $600 million", "not to exceed $600 million in the aggregate"),
    ("TD106", "three aerospace product lines bought for about $100 million", "for a total purchase price of approximately $100M"),
    ("TD107", "a new $1.8 billion term loan planned, to repay $1.2 billion and fund a special dividend of $1.0 billion to $1.25 billion",
     "to fund a potential special dividend in the range of $1.0 billion to $1.25 billion"),
    ("TD108", "a special dividend of $22.00 a share declared (not a rate), funded with new term loans", "a special cash dividend of $22.00 on each outstanding share of common stock"),
    ("TD111", "an agreement to sell SCHROTH Safety Products after a Department of Justice inquiry", "the Company has agreed to sell SCHROTH Safety Products in a management buyout (MBO)"),
]

# ── prints, then the year-ago checks ──
new_prints = [make_print(p) for p in PRINTS]
RECAST = {}
for (fy, n), r in sorted(QUARTERS.items()):
    q = QUARTERS.get((fy + 1, n))
    if q and fy >= 2013:
        d = {k: (r[k], q[f"{k[:-2]}_prior_k"]) for k in ("sales_k", "gp_k", "int_k", "ebitda_k", "ni_k") if q[f"{k[:-2]}_prior_k"] != r[k]}
        d.update({k: (r[k], q[p]) for k, p in (("eps_q", "eps_q_prior"), ("dil_sh_k", "dil_sh_prior_k"), ("adj_eps_q", "adj_eps_q_prior")) if q[p] != r[k]})
        if d:
            RECAST[f"Q{n} FY{fy % 100:02d}"] = {k: list(v) for k, v in d.items()}
print("recast", RECAST)
assert set(RECAST) == {"Q1 FY16", "Q2 FY16", "Q3 FY16"}, RECAST          # ASU 2016-09, adopted with the Q4 FY16 release as of the start of FY2016
for q, (a, b) in {"Q1 FY16": (1.97, 2.23), "Q2 FY16": (2.47, 2.52), "Q3 FY16": (2.52, 2.88)}.items():
    assert set(RECAST[q]) == {"ni_k", "eps_q"} and RECAST[q]["eps_q"] == [a, b], (q, RECAST[q])
for fy in (2014, 2015, 2016, 2017):
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    gap = sum(QUARTERS[(fy, n)]["sales_k"] for n in (1, 2, 3, 4)) - a["revenue_usd_b"] * 1e6
    if fy == 2017:        # $24.6 million of the year and $10.1 million of its fourth quarter are in discontinued operations
        need("TD109", "which excludes $24.6 million from discontinued operations"), need("TD109", "which excludes $10.1 million of net sales from discontinued operations")
        gap -= (24.6 - 10.1) * 1000
        assert abs(gap) < 100, gap
    else:
        assert abs(gap) < 2.5, (fy, gap)

# ── guides: the FY2014 one runs on from the Q4 FY13 release ──
g0 = facts["guides"][-1]
m = re.search(r"net income \$([\d.]+)-([\d.]+)M, EBITDA As Defined \$([\d.]+)-([\d.]+)M", g0["display"])
prev, last = {"rev": [round(x * 1000, 3) for x in g0["rev_guide_usd_b"]], "ni": [float(m[1]), float(m[2])], "ebitda": [float(m[3]), float(m[4])], "eps": g0["eps_guide"], "adj": g0["adj_eps_guide"]}, 2014
new_guides = []
for sid, fy, n, doc in GUIDES:
    prev, g = guide(sid, fy, n, prev if fy == last else None, doc, VOID14 if sid == "TD76" else None)
    last = fy
    new_guides.append(g)
need("TD80", "the Company reaffirms its previously provided fiscal 2015 financial performance guidance")

# ── vintages ──
VOUT = [facts["history_vintages"][-1]]
for sid in ("TD79", "TD90", "TD101", "TD110"):
    VOUT.append(vintage(sid, VOUT[-1]))
for v in VOUT[1:]:
    fy = 2000 + int(v["fy_label"][2:])
    a = next(p["fy_actual"] for p in new_prints if p.get("fy_actual", {}).get("fy") == fy)
    assert (v["eps_normalized"].get(str(fy)), v["revenue_usd_b"][str(fy)], v["diluted_shares_m"][str(fy)]) == (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]), fy
    assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["prev_fy_sales_growth"]) == (a["op_margin"], a["pretax_margin"], a["tax_rate"], a["sales_growth"]), fy

# ── themes: each reading on the 10-Ks' own words; a theme is read from the latest 10-K public on the day it goes live ──
THEMES = {
    "CLOUD": (("TD79", "TD90", "TD101", "TD110"), r"\bcloud\b", "the 10-K names no cloud computing, and the company sells aircraft components"),
    "ECOMMERCE": (("TD79", "TD90", "TD101", "TD110"), r"e-?commerce|electronic commerce|\bonline\b|\bretail(ers?)?\b",
                  "the 10-K names no e-commerce, and the company sells aircraft components to aircraft makers, airlines, distributors and governments, not through shops"),
    "STREAMING": (("TD79", "TD90", "TD101", "TD110"), r"\bstreaming\b|cable television|pay-TV", "the 10-K names no television or streaming, and the company sells aircraft components"),
    "ENERGY_TRANSITION": (("TD90", "TD101", "TD110"), r"climate change|greenhouse|carbon dioxide|\bemissions?\b|renewable|fossil|\bcoal\b",
                          "the 10-K names no climate rule, emission limit or renewable energy as a risk, and the company holds no oil, gas or coal; its one mention of fuel is that higher fuel "
                          "prices have hurt airlines"),
}
readings = []
for theme, (sids, pat, why) in THEMES.items():
    for sid in sids:
        load(sid)
        hit = [x[0] for x in re.finditer(r".{0,60}(" + pat + r").{0,60}", TXT[sid], re.I)]
        assert not hit, (theme, sid, hit[:5])
        if theme == "ENERGY_TRANSITION":
            need(sid, "higher fuel prices")
        readings.append({"theme": theme, "published": published(sid)[0], "source": sid, "reading": "out of scope", "why": why})
readings.sort(key=lambda r: r["published"])

# ── the 10-Ks' quarterly high and low prices against Yahoo's ──
n_px = 0
for sid in ("TD79", "TD90", "TD101", "TD110"):
    rows = [re.fullmatch(r"For Quarter ended (\w+ \d+, \d{4}) \| ([\d.]+) \| ([\d.]+)", l) for l in ROWS[sid]]
    ends = [(dt.datetime.strptime(x[1], "%B %d, %Y").date().isoformat(), float(x[2]), float(x[3]), x[0]) for x in rows if x]
    assert len(ends) == 8, (sid, len(ends))
    for (e0, *_), (e1, hi, lo, line) in zip(ends, ends[1:]):
        d = [x for x in DAYS if e0 < x <= e1]
        got = max(PX[x][0] for x in d), min(PX[x][1] for x in d)
        if max(abs(got[0] / hi - 1), abs(got[1] / lo - 1)) >= 0.03:
            print("PRICE RANGE DIFFERS", sid, e1, "10-K", hi, lo, "Yahoo", got)
            continue
        need(sid, line)
        n_px += 1

facts["sources"].update({sid: {"published": published(sid)[0], "filed": published(sid)[1], "title": f"TransDigm Group Incorporated, {SRC[sid][3]}",
                               "url": f"https://www.sec.gov/Archives/edgar/data/1260221/{SRC[sid][0].replace('-', '')}/{SRC[sid][0]}.txt", "supports": SRC[sid][4]}
                         for sid in SRC if sid not in facts["sources"]})
facts["prints"] += new_prints
facts["guides"] += new_guides
facts["history_vintages"] += VOUT[1:]
facts["capital"] += [{"published": published(s)[0], "filed": published(s)[1], "source": s, "text": t, "quote": need(s, q)} for s, t, q in CAPITAL]
facts["special_dividends"] += [{"published": published(s)[0], "source": s, "amount": a, "month": m} for s, a, m in
                               (("TD75", 25.0, "June 2014"), ("TD99", 24.0, "October 2016"), ("TD108", 22.0, "August 2017"))]
facts["theme_readings"] += readings
facts["recast_year_ago"] += [{"quarter": q, "source": next(p["source"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                              "published": next(p["published"] for p in new_prints if p["quarter"] == f"{q[:2]} FY{int(q[-2:]) + 1:02d}"),
                              "own_release_and_recast": d} for q, d in RECAST.items()]
for k, v in early.items():                                      # every fact of 2008-2013 stands unchanged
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
for t in [t for t in facts["one_off_tests"] + facts["guide_tests"] if t["published"] >= "2014-01-01"]:
    print({k: v for k, v in t.items() if k not in ("source",)})
