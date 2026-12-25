#!/usr/bin/env python3
"""
Extend retro/facts/BIIB.json (Biogen Inc., Nasdaq: BIIB, CIK 875045) with 2018-2021: the facts public from 2018-01-01 to 2021-12-31, from the
company's own filings.

    python3 -I retro/generators/biib/gen_biib.py BIIB_DIR                 # the 2008-2009 sheet
    python3 -I retro/generators/biib/gen_biib_2010.py BIIB_DIR            # 2010-2013 appended
    python3 -I retro/generators/biib/gen_biib_2014.py BIIB_DIR            # 2014-2017 appended: the base (byte for byte)
    python3 -I retro/generators/biib/gen_biib_2018.py BIIB_DIR [--check]
    python3 -I retro/tools/verbatim.py BIIB_DIR/checklist_biib_2018.json

BIIB_DIR is the edgar.py download directory of the earlier scripts (session scratchpad, never committed), which also needs
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
Every earlier source, vintage, print, guide and record is asserted unchanged and this script only appends. The reading helpers are gen_biib.py's
own, executed from its text. Only filings public on or before 2021-12-31 enter the sheet. Figures are kept in $ thousands inside this script; every
filing of the range prints $ millions with one decimal. --check compares the output with the committed sheet, cut back to the base first. Later
ranges append to this sheet: keep it byte-stable.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_biib.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_biib.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

LAST_BASE = 72                                      # BI1-BI72 are the sheet's sources to 2017
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "company_actions", "distributions")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:                                          # cut the committed sheet back to the base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < "2018-01-01"] for k in LISTS},
            "one_off_tests": {k: v for k, v in BASE["one_off_tests"].items() if int(k) <= 2016},
            "theme_readings": {k: v for k, v in BASE["theme_readings"].items() if k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}}
    BASE.pop("_doc_2018_2021", None)
assert all(x["published"] < "2018-01-01" for k in LISTS for x in BASE[k]) and "_doc_2018_2021" not in BASE, "start from gen_biib_2014.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE and [len(BASE[k]) for k in ("prints", "history_vintages", "guides", "company_actions")] == [41, 11, 35, 8]
BASE0 = copy.deepcopy(BASE)
CUTOFF = "2021-12-31"
usd = lambda x: f"${x / 1000:,.1f}M"
eps_ = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"          # a loss in parentheses

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2017: ("0000875045-18-000005", "BI73"), 2018: ("0000875045-19-000006", "BI74"), 2019: ("0000875045-20-000005", "BI75"),
        2020: ("0000875045-21-000010", "BI76")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Biogen Inc. FY{fy} 10-K",
                   "statements of income, selected financial data, cash flows, product revenues, risk factors") for fy, (acc, sid) in TENK.items()}
REL = [  # quarter, accession, source id, next print
    ("Q4 2017", "0000875045-18-000002", "BI77", "Q1 2018 print (late April)"),
    ("Q1 2018", "0000875045-18-000007", "BI78", "Q2 2018 print (late July)"),
    ("Q2 2018", "0000875045-18-000017", "BI79", "Q3 2018 print (late October)"),
    ("Q3 2018", "0000875045-18-000029", "BI80", "Q4 2018 print (late January)"),
    ("Q4 2018", "0000875045-19-000002", "BI81", "Q1 2019 print (late April)"),
    ("Q1 2019", "0000875045-19-000014", "BI82", "Q2 2019 print (late July)"),
    ("Q2 2019", "0000875045-19-000027", "BI83", "Q3 2019 print (late October)"),
    ("Q3 2019", "0000875045-19-000038", "BI84", "Q4 2019 print (late January)"),
    ("Q4 2019", "0000875045-20-000002", "BI85", "Q1 2020 print (late April)"),
    ("Q1 2020", "0000875045-20-000008", "BI86", "Q2 2020 print (late July)"),
    ("Q2 2020", "0000875045-20-000018", "BI87", "Q3 2020 print (late October)"),
    ("Q3 2020", "0000875045-20-000032", "BI88", "Q4 2020 print (late January)"),
    ("Q4 2020", "0000875045-21-000005", "BI89", "Q1 2021 print (late April)"),
    ("Q1 2021", "0000875045-21-000025", "BI90", "Q2 2021 print (late July)"),
    ("Q2 2021", "0000875045-21-000041", "BI91", "Q3 2021 print (late October)"),
    ("Q3 2021", "0000875045-21-000049", "BI92", "Q4 2021 print (late January)"),
]
UNGUIDED = ("Q1 2018", "Q3 2018", "Q1 2019", "Q3 2019", "Q1 2020")     # releases that print no guide (asserted below)
PREL = {q: source(sid, acc, "eightk", "EX-99*.rows.txt", f"Biogen Inc. {q} earnings release (8-K Item 2.02, exhibit 99)",
                  "statement of income, non-GAAP reconciliation, product revenues" + ("" if q in UNGUIDED else ", guidance")) for q, acc, sid, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
P10Q = source("BI93", "0000875045-19-000041", "tenq", "10-Q__*.rows.txt", "Biogen Inc. Q3 2019 10-Q", "the plan to file for approval of aducanumab after the trials were stopped")
PPAT = source("BI94", "0000875045-20-000015", "eightk", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2020-06-18 (Item 8.01: the TECFIDERA patent decision)", "the court's decision on the patent and the intended appeal")
PEMA = source("BI95", "0001193125-21-334519", "eightk", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2021-11-19 (Item 8.01: the European committee's opinion on TECFIDERA)",
              "the opinion in a case on a generic application of TECFIDERA")


def in_millions(p, heading):
    i = line_index(p, heading)
    assert any(re.search(r"(?i)\(.*in millions", l) for l in text(p).split("\n")[i:i + 5]), (p, heading, "the table's unit")
    return i


# ══════════════════════════════════════════════════════════════════
# 2. The one-off test (method r2) on 2017-2020, from each Q4 release's own reconciliation table
# ══════════════════════════════════════════════════════════════════
RECON = r"(?i)itemized reconciliation between net income attributable to Biogen Inc\. on a GAAP and"
ONE_OFF = (r"Acquired in-process research and development|Research and [Dd]evelopment|\(Gain\) loss on (fair value remeasurement of contingent consideration|equity security investments|"
           r"divestiture of Hillerød, Denmark manufacturing operations)|Loss \(gain\) on fair value remeasurement of contingent consideration|Loss on divestiture of Hillerød, Denmark manufacturing operations|"
           r"Net distribution to noncontrolling interests|Hemophilia business separation costs|2017 corporate strategy implementation|Restructuring charges|Other cost saving initiatives|"
           r"(TECFIDERA litigation settlement charge)|Gain on deconsolidation of variable interest entities|Cambridge manufacturing facility rationalization costs|"
           r"Premium paid on (purchase of Ionis common stock|early debt redemption)|Stock option expense( related to acquisition of Nightstar Therapeutics plc)?|"
           r"Acquisition-related transaction and integration costs|Accelerated share-based compensation expense|(Sangamo|Denali|Sage) upfront payment and premium paid on the purchase of (Sangamo|Denali|Sage) common stock")
TAX_ITEM = r"((U\.S\. |Swiss )?[Tt]ax reform|Elimination of deferred tax asset|Valuation allowance associated with deferred tax assets)"      # after tax as printed
RECUR = r"Amortization (and impairment )?of acquired intangible assets"
EQUITY = r"Amortization included in [Ee]quity in loss of investee, net of tax"                                                              # recurring, after tax as printed


def label(l):
    """a reconciliation row's label without its footnote letters"""
    s = l.split("|")[0].strip()
    s = re.sub(r"(,? ?\b[A-K])+$", "", s)                 # ' A, B' after a space
    return re.sub(r"(?<=[a-z])[A-K](, [A-K])*$", "", s).strip()


def one_offs(p, nth, n):
    """The fiscal year's column (the first) of the nth table after RECON, $ millions."""
    i = line_index(p, r"^GAAP net income attributable to", nth, line_index(p, RECON))
    tot, taxi, rec, eq, tax, items, ni = 0.0, 0.0, 0.0, 0.0, None, [], None
    for l in text(p).split("\n")[i:i + 40]:
        lab = label(l)
        if "|" not in l or lab.startswith("Subtotal"):
            continue
        v = cells(l)
        assert len(v) == n or (len(v) == 1 and lab.startswith("Sage")), (p, l)          # the prior year's cell of the Sage row is blank
        quote(p, l)
        if lab.startswith("GAAP net income"):
            ni = v[0]
        elif lab.startswith("Non-GAAP net income"):
            assert abs(ni + tot + taxi + rec + eq + tax - v[0]) < 0.35, (p, ni, tot, taxi, rec, eq, tax, v[0])       # the table adds up (rounded lines)
            return dict(ni=ni, off=round(tot, 1), taxi=round(taxi, 1), rec=round(rec, 1), eq=round(eq, 1), tax=tax, items=items)
        elif lab == "Income tax effect related to reconciling items":
            tax = v[0]
        elif re.fullmatch(RECUR, lab):
            rec += v[0]
        elif re.fullmatch(EQUITY, lab):
            eq += v[0]
        else:
            t = re.fullmatch(TAX_ITEM, lab)
            assert t or re.fullmatch(ONE_OFF, lab), (p, "an item not read as one-off or recurring", lab)
            taxi, tot = (taxi + v[0], tot) if t else (taxi, tot + v[0])
            if v[0]:
                items.append([lab, v[0]])
    raise AssertionError(p)


SHOW = {}
for y in (2017, 2018, 2019, 2020):
    o = one_offs(PREL[f"Q4 {y}"], 1, 2)
    after = o["off"] * (1 + o["tax"] / (o["off"] + o["rec"])) + o["taxi"]          # the pre-tax items at the table's own tax rate, the tax items as printed
    assert after < o["ni"] and after > -0.5 * o["ni"], (y, "the one-off test and its mirror", o, after)          # no year of the range is distorted
    SHOW[y] = {"net_income_m": o["ni"], "one_offs_m": o["off"], "tax_items_m": o["taxi"], "one_offs_after_tax_m": round(after, 1), "reported_over_without": round(o["ni"] / (o["ni"] + after), 3),
               "items": o["items"], "distorted": False}
# FY2017 with the Forward Pharma license charges ($444.2M) and the ZINBRYTA intangible's impairment ($31.2M) as one-offs too: they sit in the amortization line
quote(PREL["Q4 2017"], "includes $30.8 million and $444.2 million, respectively, of impairment and amortization charges related to the intangible asset associated with our U.S. and rest of world licenses to Forward Pharma’s intellectual property")
quote(PREL["Q4 2017"], "includes a $31.2 million pre-tax impairment charge related to our acquired and in-licensed rights and patents intangible asset due to the European Medicines Agency Article 20 Procedure of ZINBRYTA")
_o = one_offs(PREL["Q4 2017"], 1, 2)
_w = (_o["off"] + 444.2 + 31.2) * (1 + _o["tax"] / (_o["off"] + _o["rec"])) + _o["taxi"]
assert _w < _o["ni"], _w
SHOW[2017].update(wider_after_tax_m=round(_w, 1), wider_reported_over_without=round(_o["ni"] / (_o["ni"] + _w), 3),
                  wider_note="with the Forward Pharma license charges of $444.2M and the ZINBRYTA impairment of $31.2M, both inside the amortization line, read as one-offs too")

# ══════════════════════════════════════════════════════════════════
# 3. The earnings releases
# ══════════════════════════════════════════════════════════════════
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
CD20 = r"Revenues? from anti-CD20 therapeutic programs"
SUB = {"TOTAL FUMARATE": ("TECFIDERA", "VUMERITY"), "TOTAL INTERFERON": ("AVONEX", "PLEGRIDY")}       # a total printed under its own lines (from Q4 2020)


def products(p, lo, want):
    """The product table's rows from line lo to its total: {label: [current, year-ago]} in $ thousands. Each period has U.S., rest of world and total;
    the periods' order varies (the previous quarter in the middle or last), so the year-ago column is the one whose total is the year-ago line."""
    ls, out = text(p).split("\n"), {}
    k0 = line_index(p, r"^(TECFIDERA|Fumarates?)[®TM*]* \|", 0, lo)
    k1 = next(k for k in range(k0, k0 + 40) if re.match(r"Total product revenue", ls[k]))
    tot = [x * 1000 for x in cells(ls[k1])]
    quote(p, ls[k1])
    assert len(tot) in (6, 9) and abs(tot[2] - want[0]) < 1, (p, tot, want)
    col = [c for c in range(5, len(tot), 3) if abs(tot[c] - want[1]) < 1]
    assert len(col) == 1, (p, tot, want)
    for l in ls[k0:k1]:
        if "|" not in l:
            assert re.search(r"(:|\))$", l.strip()), (p, l)
            continue
        lab = re.sub(r"\s*(®|™|TM|\*)+\s*$", "", l.split("|")[0].strip()).upper()
        v = [x * 1000 for x in cells(l)]
        assert len(v) == len(tot) or (len(v) == 3 and lab == "VUMERITY"), (p, l)           # VUMERITY's first quarter prints no earlier period
        quote(p, l)
        got = [round(v[2]), round(v[col[0]]) if len(v) > 3 else 0]
        if lab in SUB:
            assert all(abs(sum(out[s][c] for s in SUB[lab]) - got[c]) <= 101 for c in (0, 1)), (p, lab)
            for s in SUB[lab]:
                out.pop(s)
            lab = lab.split()[1]
        out["FUMARATE" if lab == "FUMARATES" else lab] = got       # 'Fumarates' in the Q1 2020 release
    if "VUMERITY" in out:                                 # Q4 2019: two lines, one FUMARATE line in every later table
        out["FUMARATE"] = [a + b for a, b in zip(out.pop("TECFIDERA"), out.pop("VUMERITY"))]
    assert all(abs(sum(x[c] for x in out.values()) - want[c]) <= 350 for c in (0, 1)), (p, out, want)
    return out, k1


def release(q):
    """The release's figures ($ thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p, out = PREL[q], {}
    i = in_millions(p, r"(?i)condensed consolidated statements? of income$")
    for k, rx in (("product", r"Product, net"), ("jv", CD20), ("roy", r"Other"), ("total", r"Total revenues?"),
                  ("cos", r"Cost of sales, excluding amortization( and impairment)? of acquired intangible assets"), ("pretax", r"Income before income tax expense.*"),
                  ("taxes", r"Income tax (\(benefit\) )?expense"), ("ni", r"Net income attributable to Biogen Inc\.")):
        out[k], i = row(p, rx, 0, i)
        out[k] = [round(x * 1000) for x in out[k]]
    hits = rows_in(p, i, i + 12, r"Diluted earnings per share attributable to Biogen Inc\.")
    assert len(hits) == 2, (q, hits)                      # the EPS, then the share count
    for k, (_, l) in zip(("eps", "shares"), hits):
        quote(p, l)
        out[k] = cells(l)
    out["shares"] = [round(x * 1000) for x in out["shares"]]
    n = len(out["product"])
    assert n == (2 if q[1] == "1" else 4) and all(len(v) == n for v in out.values()), (q, out)
    for c in (0, 1) if q[1] != "4" else range(n):         # the Q2 2020 release misprints 2019's six-month total revenues; no year-to-date column is used
        assert abs(out["product"][c] + out["jv"][c] + out["roy"][c] - out["total"][c]) <= 160, (q, c)
        assert abs(out["ni"][c] / out["shares"][c] - out["eps"][c]) < 0.015, (q, c, out["ni"][c] / out["shares"][c], out["eps"][c])
    out["nongaap"] = [row(p, r"Non-GAAP earnings per share - Diluted|Total diluted earnings per share, Non-GAAP", 0, i)[0][0]]
    if q[1] == "4":
        out["nongaap"].append(row(p, r"Non-GAAP earnings per share - Diluted", 0, i)[0][2] if q == "Q4 2020" else row(p, r"Non-GAAP earnings per share - Diluted", 1, i)[0][0])
    j = next(k for k, l in enumerate(text(p).split("\n")) if k > i and re.match(r"PRODUCT REVENUE", l))
    out["products"], k = products(p, j, out["product"][:2])
    if q[1] == "4":
        out["products_fy"], _ = products(p, k + 1, out["product"][2:])
    # the anti-CD20 line's two parts: whole millions in the highlights table to Q3 2020, a decimal in the revenue table from Q4 2020
    oc, _ = row(p, r"OCREVUS [Rr]oyalties", 0)
    rg, _ = row(p, r"RITUXAN(®/GAZYVA®|/GAZYVA®) [Rr]evenues?", 0)
    out["ocrevus"], out["rituxan"] = oc[0] * 1000, rg[0] * 1000
    assert abs(oc[0] * 1000 + rg[0] * 1000 - out["jv"][0]) <= 1600, (q, oc[0], rg[0], out["jv"][0])
    out["split_fmt"] = "{:,.1f}" if q in ("Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021") else "{:,.0f}"
    return out


R = {q: release(q) for q, *_ in REL}
IFN = lambda d: d["INTERFERON"]
FUM = lambda d: d["FUMARATE"] if "FUMARATE" in d else d["TECFIDERA"]
HEMO = lambda d: [sum(d.get(k, [0, 0])[c] for k in ("ALPROLIX", "ELOCTATE")) for c in (0, 1)]
BIOS = lambda d: [sum(d.get(k, [0, 0])[c] for k in ("BENEPALI", "FLIXABI", "IMRALDI")) for c in (0, 1)]
grow = lambda v: "new" if v[1] == 0 else f"{pct(*v):+.1f}%"


def groups_of(d, product, jv, total, fy):
    """the segment bridge's lines ($ thousands, year and prior year); the other products are the rest of the product line"""
    named = [["TECFIDERA" if "FUMARATE" not in d else "TECFIDERA and VUMERITY", *FUM(d)], ["AVONEX and PLEGRIDY", *IFN(d)], ["TYSABRI", *d["TYSABRI"]], ["SPINRAZA", *d["SPINRAZA"]],
             ["Biosimilars", *BIOS(d)]]
    if HEMO(d)[0]:
        named.append(["Hemophilia (spun off)", *HEMO(d)])
    rest = [product[c] - sum(x[1 + c] for x in named) - (HEMO(d)[c] if not HEMO(d)[0] else 0) for c in (0, 1)]
    g = named + [["FAMPYRA, FUMADERM, other", *rest], ["Anti-CD20 programs", *jv], ["Other revenues", *[total[c] - product[c] - jv[c] for c in (0, 1)]]]
    assert all(x[1] > 0 and x[2] > 0 for x in g) and abs(sum(x[1] for x in g) - total[0]) < 3, g
    return sorted(([n, BN(a), pct(a, b)] for n, a, b in g), key=lambda x: -x[1])


END = r"(?:[^.]|\.(?=\d)|\.(?=[A-Z]\.)|(?<=U\.S)\.(?! [A-Z]))*\."      # to the end of the sentence, decimals and 'U.S.' inside
SAID = {  # one to three sentences of the release: what moved the quarter's revenues, earnings or margin
    "Q4 2017": [r"GAAP net income and EPS were negatively impacted by \$1\.2 billion and \$5\.51, respectively, due to the transition toll tax and re-measurement of our net deferred tax assets related to the U\.S\. "
                r"corporate tax reform legislation\.", r"Q4 2017 total revenues grew 26% versus Q4 2016 excluding hemophilia\."],
    "Q1 2018": [r"The 15% increase in total revenues excludes all hemophilia revenues in January 2017\.",
                r"U\.S\. MS revenues in the first quarter of 2018 were negatively impacted by approximately \$180 million due to the difference between the channel inventory level changes during the first quarter of 2018 and "
                r"the fourth quarter of 2017 for TECFIDERA, AVONEX and PLEGRIDY\."],
    "Q2 2018": [r"In the second quarter of 2018 GAAP net income and diluted EPS were impacted by \$589 million and \$2\.84, net of tax, respectively, related to the new collaboration agreement with Ionis Pharmaceuticals, "
                r"Inc\. \(Ionis\), the acquisition of BIIB104 from Pfizer Inc\., the option payment to Neurimmune SubOne AG \(Neurimmune\) to further reduce royalty payments on potential commercial sales of aducanumab and the "
                r"option agreement with TMS Co\., Ltd\. \(TMS\)\."],
    "Q3 2018": [r"This includes a gain of approximately \$141 million related to changes in the fair value of certain equity investments, including shares of Ionis Pharmaceuticals, Inc\., as of September 30, 2018\."],
    "Q4 2018": [r"In the fourth quarter of 2018 Biogen booked a GAAP-only tax charge of \$136 million related to the initial recognition of deferred taxes on the global intangible low-taxed income \(GILTI\) tax of "
                r"international earnings, a component of the U\.S\. corporate tax reform legislation\."],
    "Q1 2019": [r"Other revenues in the first quarter increased to \$292 million compared to \$164 million in the first quarter of 2018, primarily due to the sale of most of the remaining hemophilia inventory on hand to "
                r"Bioverativ Inc\.", r"For the first quarter of 2019 pre-tax GAAP other income was \$357 million, including \$376 million in net gains on investments, principally driven by an increase in the fair value of our "
                r"equity investment in Ionis Pharmaceuticals, Inc\."],
    "Q2 2019": [r"During the second quarter of 2019 Biogen’s tax rates benefitted from a change to the Company’s tax profile\. This benefit is not expected to recur post 2019\."],
    "Q3 2019": [r"In the third quarter of 2019 Biogen recognized a GAAP-only impairment charge of approximately \$216 million and a GAAP-only gain of \$61 million on fair value remeasurement of contingent consideration, both "
                r"related to the discontinuation of BG00011\."],
    "Q4 2019": [r"The difference between 2019 GAAP and Non-GAAP other income \(expense\) was primarily due to GAAP-only gains on strategic investments recognized in 2019\."],
    "Q1 2020": [r"Biogen estimates that its first quarter product revenues benefitted by approximately \$100 million attributed to accelerated sales due to the COVID-19 pandemic, primarily in Europe\.",
                r"Other revenues decreased 63% versus the prior year to \$109 million primarily due to the sale of approximately \$200 million of hemophilia inventory to Bioverativ Inc\. in the first quarter of 2019\."],
    "Q2 2020": [r"Other revenues increased 155% versus the prior year to \$408 million primarily due to approximately \$330 million in revenues related to the license of certain manufacturing-related intellectual property to "
                r"one of our corporate partners\."],
    "Q3 2020": [r"GAAP R&D expenses in the third quarter of 2020 included a \$601 million charge related to Biogen’s collaboration with Denali Therapeutics Inc\. \(Denali\), which Biogen entered into in the third quarter of "
                r"2020 \(\$560 million upfront and a \$41 million premium paid on Denali common stock purchased\)\."],
    "Q4 2020": [r"GAAP R&D expense in the fourth quarter of 2020 included a \$1,084 million charge related to Biogen’s collaboration with Sage Therapeutics, Inc\. \(Sage\), comprising an \$875 million upfront payment and a "
                r"\$209 million premium paid on Sage common stock purchased\."],
    "Q1 2021": [r"First quarter 2021 GAAP other expense was \$507 million, primarily driven by unrealized losses on our strategic equity investments of \$442 million\."],
    "Q2 2021": [r"ADUHELM™ revenue was \$2 million\.", r"Second quarter 2021 GAAP amortization and impairment of acquired intangible assets was \$604 million, including an impairment charge of approximately \$350 million related "
                r"to BIIB111 \(timrepigene emparvovec\) in choroideremia and a \$192 million impairment charge related to BIIB112 \(cotoretigene toliparvovec\) in X-linked retinitis pigmentosa, both of which were based on "
                r"recent data readouts\."],
    "Q3 2021": [r"The potential uptake of ADUHELM in the U\.S\. is delayed, but we continue to believe in its long-term potential\.", r"ADUHELM™ revenue was \$0\.3 million\.",
                r"Third quarter 2021 GAAP other expense was \$503 million, primarily driven by unrealized losses on our strategic equity investments of \$424 million\."],
}
_b = lambda head, sh, val: rf"{head} Biogen repurchased approximately {re.escape(sh)} million shares of the Company’s common stock for a total value of {re.escape(val)}\."
BUY = {
    "Q4 2017": _b("Throughout 2017", "4.9", "$1.4 billion"), "Q1 2018": _b("In the first quarter of 2018", "0.9", "$250 million"), "Q2 2018": _b("In the second quarter of 2018", "9.6", "$2.75 billion"),
    "Q3 2018": r"In the third quarter of 2018 Biogen’s board of directors authorized a program to repurchase up to \$3\.5 billion of the Company’s common stock\.",
    "Q4 2018": r"Throughout 2018 Biogen repurchased approximately 14\.8 million shares of the Company’s common stock for a total value of approximately \$4\.4 billion, including approximately 4\.3 million shares repurchased in "
               r"the fourth quarter of 2018 for a total value of approximately \$1\.4 billion\.",
    "Q1 2019": _b("In the first quarter of 2019", "2.4", "approximately $656 million"), "Q2 2019": _b("In the second quarter of 2019", "10.4", "approximately $2.4 billion"),
    "Q3 2019": _b("In the third quarter of 2019", "3.1", "approximately $718 million"),
    "Q4 2019": r"Throughout 2019 Biogen repurchased approximately 23\.6 million shares of the Company’s common stock for a total value of \$5,868 million, including approximately 7\.7 million shares repurchased in the fourth "
               r"quarter of 2019 for a total value of \$2,093 million\.",
    "Q1 2020": _b("In the first quarter of 2020", "7.3", "approximately $2,220 million"), "Q2 2020": _b("In the second quarter of 2020", "9.0", "approximately $2,809 million"),
    "Q3 2020": _b("In the third quarter of 2020", "4.5", "approximately $1,250 million"), "Q4 2020": _b("In the fourth quarter of 2020", "1.6", "$400 million"),
    "Q1 2021": _b("In the first quarter of 2021", "2.2", "$600 million"), "Q2 2021": _b("In the second quarter of 2021", "1.6", "$450 million"),
    "Q3 2021": _b("In the third quarter of 2021", "2.2", "$750 million")}
FX = {  # the quarter's currency effect on total revenues in dollars, as the release states it ($ millions, hedging in it)
    "Q1 2018": (54.0, r"Total revenues benefitted by approximately \$54 million versus the prior year due to changes in foreign exchange rates, offset by hedging losses\."),
    "Q2 2018": (50.0, r"Changes in foreign exchange rates, net of hedging, benefitted total revenues in the second quarter of 2018 by approximately \$50 million versus the prior year and by approximately \$1 million versus the "
                      r"prior quarter\.")}
CC = {  # total revenue growth at constant currency as the release's own reconciliation states it (percent, hedging in it)
    "Q4 2020": (-22.3, r"Fourth quarter total revenues were \$2,853 million, a 22% decrease versus the prior year at both actual and constant currency"),
    "Q1 2021": (-24.8, r"First quarter total revenue of \$2,694 million decreased 24% versus the prior year at actual currency and decreased 25% at constant currency"),
    "Q2 2021": (-26.0, r"Second quarter total revenue of \$2,775 million decreased 25% versus the prior year at actual currency and decreased 26% at constant currency"),
    "Q3 2021": (-18.2, r"Third quarter total revenue of \$2,779 million decreased 18% versus the prior year at both actual currency and constant currency")}
WORDS = {"Q3 2020": r"Third quarter total revenues were \$3,376 million, a 6% decrease versus the third quarter of 2019, inclusive of a 1% unfavorable currency impact\."}
EARLIER = {p["quarter"]: p["raw"] for p in BASE["prints"]}
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "before the open" in filed and pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    body = norm(text(p))
    said_fx = bool(re.search(r"(?i)total revenues?[^•◦|]{0,160}(foreign exchange|constant currency|currency impact)|foreign exchange rates[^•◦|]{0,60}total revenues", body[:body.index("TABLE 1")]))
    assert said_fx == (q in FX or q in CC or q in WORDS), (q, "a stated currency effect", said_fx)
    t, t0 = r["total"][:2]
    fx = FX[q][0] if q in FX else None
    if q in CC:
        v, _ = row(p, r"Revenue growth at constant currency\^?", 0)
        k = next(l for l in text(p).split("\n") if re.match(r"Revenue growth at constant currency\^? \|", l))
        assert re.search(rf"\({-CC[q][0]:.1f}\)%", k), (q, k)
        lc = CC[q][0]
    else:
        lc = pct(t - (fx or 0.0) * 1000, t0)
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    d = r["products"]
    note = " ".join("'" + sentence(p, x) + "'" for x in SAID[q])
    last = EARLIER.get(f"Q{qn} {fy - 1}")                  # the year-ago column against the release that first printed the quarter
    for k, c in (("rev_m", "total"), ("product_m", "product"), ("jv_m", "jv"), ("cos_m", "cos"), ("pretax_m", "pretax")):
        assert abs(last[k] - M(r[c][1])) <= 0.051, (q, "a restated year-ago column", k, last[k], M(r[c][1]))
    hem = HEMO(d)
    mix = [f"{'TECFIDERA and VUMERITY' if 'FUMARATE' in d else 'TECFIDERA'} {usd(FUM(d)[0])} {grow(FUM(d))}", f"AVONEX and PLEGRIDY {usd(IFN(d)[0])} {grow(IFN(d))}",
           f"TYSABRI {usd(d['TYSABRI'][0])} {grow(d['TYSABRI'])}", f"SPINRAZA {usd(d['SPINRAZA'][0])} {grow(d['SPINRAZA'])}", f"biosimilars {usd(BIOS(d)[0])} {grow(BIOS(d))}"]
    if "ALPROLIX" in d:
        assert hem[0] == 0
        mix.append(f"ALPROLIX and ELOCTATE nil against {usd(hem[1])}")
    f_ = r["split_fmt"].format
    lc_note = (f"total revenues {pct(t, t0):+.1f}% as reported, {lc:+.1f}% without the stated currency effect ('{sentence(p, FX[q][1])}')" if fx is not None else
               f"total revenues {pct(t, t0):+.1f}% as reported, {lc:+.1f}% at constant currency ('{sentence(p, CC[q][1])}')" if q in CC else
               f"total revenues {pct(t, t0):+.1f}% as reported ('{sentence(p, WORDS[q])}': no figure is taken from it)" if q in WORDS else
               f"total revenues {pct(t, t0):+.1f}% as reported (the release states no currency effect on the quarter in figures)")
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "jv_m": M(r["jv"][0]), "jv_prior_m": M(r["jv"][1]), "fx_m": fx, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": pct(t, t0), "product_pct": pct(*r["product"][:2]), "jv_pct": pct(*r["jv"][:2]),
           "mix_note": (f"product revenues {usd(r['product'][0])} {pct(*r['product'][:2]):+.1f}% ({', '.join(mix)}), revenues from anti-CD20 therapeutic programs "
                        f"{usd(r['jv'][0])} {pct(*r['jv'][:2]):+.1f}% (RITUXAN and GAZYVA ${f_(r['rituxan'] / 1000)}M, OCREVUS royalties ${f_(r['ocrevus'] / 1000)}M)"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": lc, "lc_stated": fx is not None or q in CC, "lc_note": lc_note,
           "cash_return_text": "no cash dividend; '" + sentence(p, BUY[q]) + "'", "next_print": nxt,
           "eps_note": f"GAAP diluted EPS {eps_(r['eps'][0])} against {eps_(r['eps'][1])}; the company's non-GAAP ${r['nongaap'][0]:.2f} is shown only (it removes the amortization of acquired intangible assets, which recurs)",
           "note": note, "jv_name": "Anti-CD20 programs"}
    if q in CC:
        rec["raw"]["cc_pct"] = lc
    if qn == 4:
        c = {k: v[2:] for k, v in r.items() if isinstance(v, list) and len(v) == 4}
        y, s = f"FY{fy % 100:02d}", SHOW[fy]
        share = s["one_offs_after_tax_m"] / s["net_income_m"]
        said = (f"a net gain of ${-s['one_offs_after_tax_m']:.1f}M after tax against net income of ${s['net_income_m']:,.1f}M" if share < 0 else
                f"${s['one_offs_after_tax_m']:,.1f}M net after tax against net income of ${s['net_income_m']:,.1f}M")
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes {usd(c['pretax'][0])} / total revenues {usd(c['total'][0])} ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "product_pct": pct(*c["product"]), "jv_pct": pct(*c["jv"]),
            "groups": groups_of(r["products_fy"], c["product"], c["jv"], c["total"], fy),
            "groups_basis": f"{y} revenues by product and source ({q} release)",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4), "tax_note": f"{y} income taxes {usd(c['taxes'][0])} / pre-tax {usd(c['pretax'][0])}",
            "one_off_test": s,
            "normalization_note": (f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (its listed one-off items are {said}, below the one-off test's line: kept; the company's non-GAAP "
                                   f"${r['nongaap'][1]:.2f} also removes the amortization of acquired intangible assets, which recurs: shown only)")}
        assert abs(s["net_income_m"] - c["ni"][0] / 1000) < 0.06, (q, s)
    PRINTS.append(rec)
    EARLIER[q] = rec["raw"]

# ══════════════════════════════════════════════════════════════════
# 4. The guides: a GAAP EPS range and revenues in dollars to October 2020; revenues and a non-GAAP EPS range only for 2021
# ══════════════════════════════════════════════════════════════════
GUIDES = []
D_ = lambda x: r"\$" + f"{x:.2f}".replace(".", r"\.")
B_ = lambda x: r"\$" + f"{x:.1f}".replace(".", r"\.")
for q in UNGUIDED:
    assert not re.search(r"20\d\d (Full Year )?Financial Guidance|EPS is expected to be between|EPS to be between|[Rr]evenue is expected to be", norm(text(PREL[q]))), (q, "an outlook")
FYREV = {int(k[3:]): v["total"][2] for k, v in R.items() if k[1] == "4"}
NOGAAP = r"Biogen does not provide guidance for GAAP reported financial measures \(other than revenue\)"
NOACQ = r"This guidance does not include any impact from potential acquisitions or large business development transactions, as both are hard to predict\."
for q, fy, eps, ng, rev, scope in (
        ("Q4 2017", 2018, [22.20, 23.20], [24.20, 25.20], [12.7, 13.0], NOACQ),
        ("Q2 2018", 2018, [21.80, 22.40], [24.90, 25.50], [13.0, 13.2], NOACQ.replace("This guidance", "This financial guidance")),
        ("Q4 2018", 2019, [26.65, 27.65], [28.00, 29.00], [13.6, 13.8], NOACQ),
        ("Q2 2019", 2019, [29.60, 30.40], [31.50, 32.30], [14.0, 14.2], NOACQ.replace("This guidance", "This financial guidance")),
        ("Q4 2019", 2020, [29.50, 31.50], [31.50, 33.50], [14.0, 14.3], r"This financial guidance assumes no generic competition in the U\.S\. for TECFIDERA in 2020 and no change to foreign exchange rates\."),
        ("Q2 2020", 2020, [32.00, 34.00], [34.00, 36.00], [13.8, 14.2], r"This financial guidance does not include any operational impact from the potential entry of generic versions of TECFIDERA in the U\.S\. in 2020\."),
        ("Q3 2020", 2020, [25.50, 26.50], [32.50, 33.50], [13.2, 13.4], r"During the third quarter of 2020, the Company began to experience the impact of multiple TECFIDERA generic entrants in the U\.S\., and this financial "
         r"guidance assumes significant erosion of TECFIDERA in the fourth quarter of 2020, the pace of which is difficult to predict\."),
        ("Q4 2020", 2021, None, [17.00, 18.50], [10.45, 10.75], r"This financial guidance assumes aducanumab, an investigational treatment for Alzheimer’s disease, will be approved in the U\.S\. by June 7, 2021, although uncertainty remains on the U\.S\. Food and Drug Administration’s \(FDA\) decision\. If aducanumab is approved in the U\.S\., Biogen expects an immediate launch with "
         r"only modest revenue in 2021, ramping thereafter\. This financial guidance further assumes there will be a sharp decline of TECFIDERA in the U\.S\. during the first half of 2021\."),
        ("Q1 2021", 2021, None, [17.50, 19.00], [10.45, 10.75], r"This financial guidance continues to assume that aducanumab, an investigational treatment for Alzheimer’s disease, will be approved in the U\.S\. by June 7, 2021, although uncertainty remains on the U\.S\. Food and Drug Administration’s \(FDA\) decision\. If aducanumab is approved in the U\.S\., Biogen expects an immediate launch with "
         r"only modest revenue in 2021, ramping thereafter\. This guidance also continues to assume rapid erosion of TECFIDERA® in the U\.S\. as well as "
         r"significant erosion of RITUXAN® in the U\.S\."),
        ("Q2 2021", 2021, None, [17.50, 19.00], [10.65, 10.85], r"This financial guidance continues to assume modest ADUHELM revenue in 2021, ramping thereafter\."),
        ("Q3 2021", 2021, None, [18.85, 19.35], [10.8, 10.9], r"This financial guidance assumes minimal ADUHELM revenue in 2021, ramping thereafter\.")):
    sid, p = SID[q], PREL[q]
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release"}
    if q == "Q3 2020":
        say = lambda k, x: rf"2020 Full Year {k} diluted EPS to be between {D_(x[0])} and {D_(x[1])}, compared to the prior guidance range of \$\d\d\.\d\d to \$\d\d\.\d\d\."
        g.update(eps_quote=sentence(p, say("GAAP", eps)), rev_quote=sentence(p, rf"2020 Full Year Revenue to be approximately {B_(rev[0])} billion to {B_(rev[1])} billion, compared to the prior guidance range of \$13\.8 "
                 r"billion to \$14\.2 billion\."), nongaap_quote=sentence(p, say("Non-GAAP", ng)), eps_guide=eps)
    elif eps:
        say = lambda x: rf"between {D_(x[0])} and {D_(x[1])}(?:,? (?:compared to|an increase from|representing)[^.]*(?:\.\d\d[^.]*)*)?\."
        g.update(eps_quote=sentence(p, r"(?<!Non-)GAAP diluted EPS is expected to be " + say(eps)),
                 rev_quote=sentence(p, rf"Revenue is expected to be approximately {B_(rev[0])} billion to {B_(rev[1])} billion(?:, (?:compared to|an increase from)[^.]*(?:\.\d[^.]*)*)?\."),
                 nongaap_quote=sentence(p, r"Non-GAAP diluted EPS is expected to be " + say(ng)), eps_guide=eps)
    else:                                                 # 2021: no GAAP range is published, so the guide sets no EPS (the rollover rule)
        assert not re.search(r"(?<!Non-)GAAP diluted EPS[^.]{0,40}between", norm(text(p))), (q, "a GAAP range")
        if q == "Q4 2020":
            rq = sentence(p, r"Biogen expects full year 2021 revenue to be between \$10\.45 billion and \$10\.75 billion")
            nq = sentence(p, r"Non-GAAP diluted EPS to be between \$17\.00 and \$18\.50")
        else:                                             # a table: prior guidance | updated guidance; the updated cell is quoted
            two = lambda x: f"{x:.2f}" if round(x * 10, 6) % 1 else f"{x:.1f}"
            rq, nq = f"${two(rev[0])} to ${two(rev[1])} billion", f"${ng[0]:.2f} to ${ng[1]:.2f}"
            for lab, cell in (("Total revenue", rq), ("Non-GAAP diluted EPS", nq)):
                l = next(l for l in text(p).split("\n") if l.startswith(lab + " | $"))
                assert l.split("|")[-1].strip() == cell and "Prior Guidance | Updated Guidance" in text(p), (q, l, cell)
                quote(p, l)
                quote(p, cell)
        g.update(eps_quote=sentence(p, NOGAAP), rev_quote=rq, nongaap_quote=nq, eps_nongaap_only=ng)
    g.update(rev_guide_usd_b=rev, prior_fy=fy - 1, prior_revenue_m=M(FYREV[fy - 1]), prior_source=SID[f"Q4 {fy - 1}"], scope_quote=sentence(p, scope))
    if fy == 2018:                                        # one month of the spun business in the base year
        hm = HEMO(R["Q4 2017"]["products_fy"])[0]
        g["basis_note"] = f"FY17's revenues hold one month of the hemophilia business ({usd(hm)} of product revenues) and the guide none, so the growth is as reported, not like for like"
    GUIDES.append(g)
assert [g["published"] for g in GUIDES] == sorted(g["published"] for g in GUIDES)

# ══════════════════════════════════════════════════════════════════
# 5. The company actions between two 10-Ks (text only)
# ══════════════════════════════════════════════════════════════════
act = lambda sid, name, words, **kw: {"published": SOURCES[sid]["published"], "source": sid, "name": name, "text": words, **kw}
q_ = lambda p, rx: "'" + sentence(p, rx).rstrip(".") + "'"
ACTIONS = [
    act("BI82", "aducanumab_2019", "the end of the aducanumab trials (Q1 2019 release): " + q_(PREL["Q1 2019"], r"In March 2019 Biogen and Eisai Co\., Ltd\. announced the decision to discontinue the global Phase 3 studies, "
        r"ENGAGE and EMERGE, designed to evaluate the efficacy and safety of aducanumab in patients with mild cognitive impairment due to Alzheimer’s disease and mild Alzheimer’s disease dementia\.")
        + ", after " + q_(PREL["Q1 2019"], r"a futility analysis conducted by an independent data monitoring committee")),
    act("BI82", "nightstar_2019", "the purchase of Nightstar Therapeutics, agreed and not closed (Q1 2019 release): " + q_(PREL["Q1 2019"], r"This offer represents a total transaction value of approximately \$800 million on a "
        r"fully diluted basis, after taking into account expected transaction expenses and anticipated cash acquired at closing\.")),
    act("BI83", "nightstar_2019", "the purchase of Nightstar Therapeutics (Q2 2019 release): 'Company completed acquisition of Nightstar Therapeutics'"),
    act("BI93", "aducanumab_2019", "aducanumab, whose trials were stopped in March 2019 (Q3 2019 10-Q): " + q_(P10Q, r"On October 22, 2019, we and Eisai Co\., Ltd\. \(Eisai\) announced that we plan to pursue regulatory approval "
        r"for aducanumab in the U\.S\. and that the Phase 3 EMERGE study met its primary endpoint showing a significant reduction in clinical decline\.") + "; "
        + q_(P10Q, r"The decision to file is based on a new analysis, conducted by Biogen in close consultation with the FDA, of a larger dataset from the Phase 3 EMERGE and ENGAGE trials that were discontinued in March 2019 "
             r"following a futility analysis\.")),
    act("BI94", "tecfidera_2020", "the TECFIDERA patent decision (8-K of 2020-06-18): " + q_(PPAT, r"On June 18, 2020, the U\.S\. District Court for the Northern District of West Virginia issued a decision finding the asserted "
        r"claims of the Company’s U\.S\. patent No\. 8,399,514, which claims the TECFIDERA® \(dimethyl fumarate\) daily dosing regimen of 480 mg/day of dimethyl fumarate to treat multiple sclerosis to be invalid\. Biogen "
        r"intends to appeal this decision\.")),
    act("BI88", "aducanumab_2020", "the aducanumab application (Q3 2020 release): 'FDA accepted Biologics License Application for aducanumab with Priority Review'"),
    act("BI91", "aduhelm_2021", "ADUHELM (Q2 2021 release): " + q_(PREL["Q2 2021"], r"In the second quarter of 2021 Biogen announced that the FDA granted accelerated approval for ADUHELM as the first and only Alzheimer’s disease "
        r"treatment to address a defining pathology of the disease by reducing amyloid beta plaques in the brain\.")),
    act("BI95", "tecfidera_2021", "the European committee's opinion in a case on a generic application of TECFIDERA (8-K of 2021-11-19): " + q_(PEMA, r"the CHMP concludes that the totality of the available data cannot establish "
        r"that MEF exerts a clinically relevant therapeutic contribution within Fumaderm\.")),
]
quote(PREL["Q2 2019"], "Company completed acquisition of Nightstar Therapeutics")
quote(PREL["Q3 2020"], "FDA accepted Biologics License Application for aducanumab with Priority Review")
assert [c["published"] for c in ACTIONS] == sorted(c["published"] for c in ACTIONS)

# ══════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2017-FY2020 10-Ks): the ten years to each 10-K's year
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    """{year: product, anti-CD20 programs, total revenues, cost of sales, income before taxes, taxes, EPS, shares} of the statement of income ($ thousands)"""
    p, out = P10K[fy], {}
    i = in_millions(p, r"^CONSOLIDATED STATEMENTS OF INCOME$")
    dil = r"Diluted earnings per share attributable to Biogen Inc\."
    for k, rx in (("product", r"Product, net"), ("jv", CD20), ("other", r"Other"), ("total", r"Total revenues"), ("cos", r"Cost of sales.*"), ("pretax", r"Income before income tax expense.*"),
                  ("taxes", r"Income tax expense"), ("eps", dil), ("shares", dil)):
        out[k], i = row(p, rx, 0, i + 1)
        assert len(out[k]) == 3, (fy, k, out[k])
        if k != "eps":
            out[k] = [round(x * 1000) for x in out[k]]
    assert all(abs(a + b + c - t) <= 101 for a, b, c, t in zip(out["product"], out["jv"], out["other"], out["total"])), fy
    return {y: {k: v[n] for k, v in out.items()} for n, y in enumerate((fy, fy - 1, fy - 2))}


ST = {fy: statement(fy) for fy in TENK}
for fy in ST:                                             # the 10-Ks restate no earlier year's line, and each equals its Q4 release
    for y in ST[fy]:
        for g in ST:
            assert y not in ST[g] or ST[fy][y] == {**ST[g][y]}, (fy, g, y)
    a, r = ST[fy][fy], R[f"Q4 {fy}"]
    assert all(a[k] == r[k][2] for k in ("product", "jv", "total", "cos", "pretax", "taxes", "eps", "shares")), (fy, a)
OPEN = {2017: r"Biogen is a global biopharmaceutical company focused on discovering, developing and delivering worldwide innovative therapies for people living with serious neurological and neurodegenerative diseases, including in our "
              r"core growth areas of multiple sclerosis \(MS\) and neuroimmunology, Alzheimer’s disease \(AD\) and dementia, movement disorders and neuromuscular disorders, including spinal muscular atrophy \(SMA\) and amyotrophic "
              r"lateral sclerosis \(ALS\)\.",
        2018: r"Biogen is a global biopharmaceutical company focused on discovering, developing and delivering worldwide innovative therapies for people living with serious neurological and neurodegenerative diseases, including in our "
              r"core growth areas of multiple sclerosis \(MS\) and neuroimmunology, Alzheimer’s disease \(AD\) and dementia, movement disorders, including Parkinson's disease, and neuromuscular disorders, including spinal muscular "
              r"atrophy \(SMA\) and amyotrophic lateral sclerosis \(ALS\)\."}
OPEN[2019] = OPEN[2020] = (r"Biogen is a global biopharmaceutical company focused on discovering, developing and delivering worldwide innovative therapies for people living with serious neurological and neurodegenerative diseases as well "
                           r"as related therapeutic adjacencies\.")
RISK1 = {2017: r"Further, following the completion of the spin-off of our hemophilia business, our revenues are further reliant and concentrated on sales of our MS products in an increasingly competitive market, and revenues from "
               r"sales of our product for SMA\.",
         2018: r"Further, following the completion of the spin-off of our hemophilia business on February 1, 2017, our revenues are further reliant and concentrated on sales of our MS products in an increasingly competitive market, "
               r"revenues from sales of our product for SMA and our financial rights in our anti-CD20 therapeutic programs\.",
         2019: r"Additionally, a significant portion of our revenues are concentrated on sales of our products in increasingly competitive markets\.",
         2020: r"A significant portion of our revenues are concentrated on sales of our products in increasingly competitive markets and in markets affected directly and indirectly by the COVID-19 pandemic\."}
RISK2 = (r"Sales of our products depend, to a significant extent, on adequate coverage, pricing and reimbursement from third.party payors, which are subject to increasing and intense pressure from political, social, competitive and "
         r"other sources\.")
_t = "Its revenues depend on its products for multiple sclerosis, SPINRAZA and its share of the\n  anti-CD20 programs, by the company's own risk factors; the bear needs one of them to lose its place in treatment."
TAIL = {2017: ("Its revenues depend on its principal products, those for multiple sclerosis above all, by the\n"
               "  company's own risk factors; the bear needs one of them to lose its place in treatment."), 2018: _t, 2019: _t, 2020: _t}
MARGIN_TAIL = {2017: "where research and development and the charges on the TECFIDERA license rights land",
               2018: "where research and development, payments to collaboration partners, impairments and gains or losses on equity investments land",
               2019: "where research and development, payments to collaboration partners, impairments and gains or losses on equity investments land",
               2020: "where research and development, upfront payments to collaboration partners, impairments and gains or losses on equity investments land"}
LINE = {2017: "biotechnology (TECFIDERA, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, SPINRAZA for spinal muscular atrophy, biosimilars in Europe, financial rights in anti-CD20 therapeutic programs)",
        2018: "biotechnology (TECFIDERA, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, SPINRAZA for spinal muscular atrophy, biosimilars in Europe, financial rights in anti-CD20 therapeutic programs)",
        2019: "biotechnology (TECFIDERA, VUMERITY, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, SPINRAZA for spinal muscular atrophy, biosimilars in Europe, financial rights in anti-CD20 therapeutic programs)",
        2020: "biotechnology (TECFIDERA, VUMERITY, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, SPINRAZA for spinal muscular atrophy, biosimilars in Europe, financial rights in anti-CD20 therapeutic programs)"}


def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED FINANCIAL DATA")
    five = lambda rx: next(cells(quote(p, l)) for _, l in rows_in(p, i, i + 50, rx) if len(cells(l)) == 5)
    return {k: dict(zip(range(fy, fy - 5, -1), five(rx))) for k, rx in (
        ("total", r"Total revenues"), ("eps", r"Diluted earnings per share attributable to Biogen Inc\."),
        ("shares", r"Weighted-average shares used in calculating diluted earnings per share attributable to Biogen Inc\."), ("cash", r"Cash, cash equivalents and marketable securities"))}


SEL = {fy: selected(fy) for fy in TENK}


def table(fy):
    """The year's product revenues and the year before's in the 10-K's product table ($ thousands), each matched to the Q4 release"""
    p, want, out = P10K[fy], R[f"Q4 {fy}"]["products_fy"], {}

    def find(lab, target=None):
        for _, l in rows_in(p, 0, 10 ** 9, lab + r"\*{0,2}"):
            v = cells(l)
            if len(v) == 9 and (target is None or abs(v[2] * 1000 - target[0]) < 151 and abs(v[5] * 1000 - target[1]) < 151):
                quote(p, l)
                return [round(v[2] * 1000), round(v[5] * 1000)]
        return None
    for lab, w in want.items():
        got = find({"INTERFERON": "Interferon", "FUMARATE": "Fumarate"}.get(lab, re.escape(lab)), w)
        if got is None and lab in ("FUMARATE", "INTERFERON"):          # the FY2019 and FY2017 10-Ks print the two lines instead
            got = [a + b for a, b in zip(*map(find, SUB["TOTAL " + lab]))]
        assert got and all(abs(a - b) < 151 for a, b in zip(got, w)), (p, lab, got, w)
        out[lab] = got
    return out


def vintage(fy, prev):
    p, s = P10K[fy], ST[fy]
    y, c, c0, sid = f"FY{fy % 100:02d}", s[fy], s[fy - 1], TENK[fy][1]
    first = fy - 9
    eps, esrc, rev, sh = ({k: v for k, v in prev[n].items() if int(k) >= first} for n in ("eps_normalized", "eps_sources", "revenue_usd_b", "diluted_shares_m"))
    for yy in range(fy - 4, fy + 1):                      # each year from the latest 10-K that reports it: the statement of income, else selected data (unchanged)
        k = str(yy)
        if yy in s:
            assert k not in eps or (eps[k] == s[yy]["eps"] and abs(rev[k] * 1e6 - s[yy]["total"]) <= 51 and abs(sh[k] * 1000 - s[yy]["shares"]) <= 51), (fy, k)
            eps[k], rev[k], sh[k] = s[yy]["eps"], BN(s[yy]["total"]), M(s[yy]["shares"])
        esrc[k] = sid
        assert SEL[fy]["eps"][yy] == eps[k] and abs(SEL[fy]["total"][yy] - rev[k] * 1000) < 0.06 and abs(SEL[fy]["shares"][yy] - sh[k]) < 0.06, (fy, k)
    assert sorted(map(int, eps)) == list(range(first, fy + 1)) == sorted(map(int, rev)) == sorted(map(int, sh)), fy
    get3 = lambda rx: next(cells(quote(p, l)) for _, l in rows_in(p, line_index(p, r"^CONSOLIDATED STATEMENTS OF INCOME$"), 10 ** 9, rx) if len(cells(l)) == 3)[0] * 1000
    ocf, capex, buy = get3(r"Net cash flows provided by operating activities"), get3(r"Purchases of property, plant and equipment"), get3(r"Purchases? of treasury stock")
    cash = SEL[fy]["cash"][fy] * 1000
    opening, r1, r2 = sentence(p, OPEN[fy]), sentence(p, RISK1[fy]), sentence(p, RISK2)
    t = text(p).lower()
    assert "cyclical" not in t, fy
    assert len(re.findall("discontinued operation", t)) == len(re.findall("did not meet the criteria to be classified as discontinued operations", t)), fy
    assert not re.search(r"e-?commerce|streaming|climate change|electric vehicle|cryptocurrenc|bitcoin|blockchain|digital currenc", t), fy
    assert bool(re.search("cloud", t)) == (fy >= 2019), (fy, "cloud")       # FY2019 and FY2020: the company's own use of cloud technologies, a security risk
    sentence(p, r"We have not paid cash dividends since our inception\.")
    day = SOURCES[sid]["published"]
    older = sorted({x for x in esrc.values() if x != sid}, key=lambda x: int(x[2:]))
    return {"published": day, "sources": [sid] + older, "company": "Biogen Inc.", "exchange": "Nasdaq",
            "fy_label": y, "business_line": LINE[fy],
            "eps_gaap": {str(k): v for k, v in sorted(SEL[fy]["eps"].items())}, "eps_normalized": dict(sorted(eps.items())), "eps_published": {k: day for k in sorted(eps)},
            "eps_sources": dict(sorted(esrc.items())), "revenue_usd_b": dict(sorted(rev.items())), "revenue_label": "total revenues", "diluted_shares_m": dict(sorted(sh.items())),
            "shares_published": {k: day for k in sorted(sh)}, "shares_note": prev["shares_note"], "margin_signal_name": "Pre-tax margin change",
            "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2), "prev_fy_pretax_margin_note": f"{y} income before taxes {usd(c['pretax'])} / total revenues {usd(c['total'])} (FY{fy} 10-K)",
            "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
            "prev_fy_product_pct": pct(c["product"], c0["product"]), "prev_fy_jv_pct": pct(c["jv"], c0["jv"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
            "tax_note": f"{y} income taxes {usd(c['taxes'])} / pre-tax {usd(c['pretax'])} (FY{fy} 10-K)", "fcf_label": y, "fcf_b": round((ocf + capex) / 1e6, 2),
            "fcf_note": f"net cash flows provided by operating activities {usd(ocf)} less purchases of property, plant and equipment {usd(-capex)}",
            "cash_b": round(cash / 1e6, 2), "cash_note": f"cash, cash equivalents and marketable securities {usd(cash)} at year-end", "dividend_annual": 0.0,
            "dividend_note": f"'We have not paid cash dividends since our inception.' (FY{fy} 10-K)",
            "cash_return_text": f"no cash dividend; purchases of treasury stock {usd(-buy)} in {fy} (FY{fy} 10-K, statement of cash flows)",
            "groups": groups_of(table(fy), [c["product"], c0["product"]], [c["jv"], c0["jv"]], [c["total"], c0["total"]], fy),
            "groups_basis": f"{y} revenues by product and source (FY{fy} 10-K)",
            "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2.rstrip('.')}'; the 10-K nowhere calls the business cyclical",
            "key_tail": TAIL[fy], "margin_tail": MARGIN_TAIL[fy], "pe_window_start": "2007-01-01", "eps_first_excluded": {},
            "normalization": "GAAP diluted EPS; the company's non-GAAP EPS also removes the amortization of acquired intangible assets, which recurs, so it is shown only; "
            + ", ".join(f"FY{k[2:]} ${v:.2f}" for k, v in sorted(eps.items())) + f" (FY{fy} 10-K; FY{first % 100:02d}-FY{(fy - 5) % 100:02d} from earlier 10-Ks)"}


VINTAGES, _p = [], BASE["history_vintages"][-1]
for fy in TENK:
    _p = vintage(fy, _p)
    VINTAGES.append(_p)
# the 10-Ks public on each new theme's day: EV (2020-01-01, FY2018 the latest) and CRYPTO (2020-10-21, FY2019 the latest)
OLD10K = {2009: "0000950123-10-010528", 2010: "0000950123-11-009300", 2011: "0001193125-12-039072", 2012: "0000875045-13-000006", 2013: "0000875045-14-000004", 2014: "0000875045-15-000005",
          2015: "0000875045-16-000042", 2016: "0000875045-17-000009"}
for fy, acc in OLD10K.items():
    assert not re.search(r"(?i)electric vehicle|cryptocurrenc|bitcoin|blockchain", text(path("tenk", acc, "10-K__*.rows.txt"))), fy
READINGS = {**BASE["theme_readings"],
            "EV": "names no biotechnology business in its scope, and no Biogen 10-K of FY2009-FY2018 contains the words 'electric vehicle'",
            "CRYPTO": "names no biotechnology business in its scope, and no Biogen 10-K of FY2009-FY2019 contains the words 'cryptocurrency', 'bitcoin' or 'blockchain'"}

# ══════════════════════════════════════════════════════════════════
# 7. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS["_doc_2018_2021"] = (
    "Biogen Inc. 2018-2021, appended by retro/generators/biib/gen_biib_2018.py (retro/README.md, 'BIIB 2018-2021'). The rules of 2008-2017 unchanged: GAAP diluted EPS, the guided GAAP range's midpoint, "
    "a revenue guide in dollars as growth on the last full year's reported revenues. For 2021 the company guides non-GAAP EPS only ('eps_nongaap_only', shown), so FY2020's GAAP EPS stands.")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["one_off_tests"] = {**BASE["one_off_tests"], **{str(y): v for y, v in SHOW.items()}}
FACTS["company_actions"] = BASE["company_actions"] + ACTIONS
FACTS["theme_readings"] = READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021", "ticker", "sources", "history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits",
         "distributions", "company_actions", "theme_readings", "one_off_tests", "rule_t", "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
for k in BASE0:                                       # every earlier fact unchanged
    if isinstance(BASE0[k], list):
        assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
    elif k in ("sources", "one_off_tests", "theme_readings"):
        assert all(FACTS[k][s] == v for s, v in BASE0[k].items()), k
    else:
        assert FACTS[k] == BASE0[k], k
assert all(s["published"] <= CUTOFF for s in FACTS["sources"].values())
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("BIIB.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: +{len(PRINTS)} prints, +{len(VINTAGES)} vintages, +{len(GUIDES)} guides, +{len(ACTIONS)} actions, {len(FACTS['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_biib_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
