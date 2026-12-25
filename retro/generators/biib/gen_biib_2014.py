#!/usr/bin/env python3
"""
Extend retro/facts/BIIB.json (Biogen Idec Inc., from 2015-03-27 Biogen Inc., Nasdaq: BIIB, CIK 875045) with 2014-2017: the facts public from
2014-01-01 to 2017-12-31, from the company's own filings.

    python3 -I retro/generators/biib/gen_biib.py BIIB_DIR                 # the 2008-2009 sheet
    python3 -I retro/generators/biib/gen_biib_2010.py BIIB_DIR            # 2010-2013 appended: the base (byte for byte)
    python3 -I retro/generators/biib/gen_biib_2014.py BIIB_DIR [--check]
    python3 -I retro/tools/verbatim.py BIIB_DIR/checklist_biib_2014.json

BIIB_DIR is the edgar.py download directory of the two earlier scripts (session scratchpad, never committed), which also needs
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 2014-04-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
Every earlier source, vintage, print, guide and record is asserted unchanged and this script only appends. The reading helpers are gen_biib.py's
own, executed from its text. Only filings public on or before 2017-12-31 enter the sheet. Figures are kept in $ thousands inside this script: the
releases print thousands to Q3 2015 and $ millions with one decimal after it, the 10-Ks to FY2014 and from FY2015. --check compares the output
with the committed sheet, cut back to the base first. Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_biib.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_biib.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

LAST_BASE = 47                                      # BI1-BI47 are the sheet's sources to 2013
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "company_actions")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:                                          # cut the committed sheet back to the base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < "2014-01-01"] for k in LISTS},
            "one_off_tests": {k: v for k, v in BASE["one_off_tests"].items() if int(k) <= 2012},
            "theme_readings": {k: v for k, v in BASE["theme_readings"].items() if k == "CLOUD"}}
    for k in ("_doc_2014_2017", "distributions"):
        BASE.pop(k, None)
assert all(x["published"] < "2014-01-01" for k in LISTS for x in BASE[k]) and "distributions" not in BASE, "start from gen_biib_2010.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE and [len(BASE[k]) for k in ("prints", "history_vintages", "guides", "company_actions")] == [25, 7, 24, 5]
BASE0 = copy.deepcopy(BASE)
CUTOFF = "2017-12-31"
usd = lambda x: f"${x / 1000:,.1f}M"
RENAMED = "2015-03-30"                              # the change of name counts from this day (section 5)
co = lambda pub: "Biogen Inc." if pub >= RENAMED else "Biogen Idec Inc."

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2013: ("0000875045-14-000004", "BI48"), 2014: ("0000875045-15-000005", "BI49"), 2015: ("0000875045-16-000042", "BI50"),
        2016: ("0000875045-17-000009", "BI51")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"{co(dated(acc)[0])} FY{fy} 10-K",
                   "statements of income, selected financial data, cash flows, product revenues, risk factors") for fy, (acc, sid) in TENK.items()}
REL = [  # quarter, accession, source id, next print
    ("Q4 2013", "0000875045-14-000002", "BI52", "Q1 2014 print (late April)"),
    ("Q1 2014", "0000875045-14-000009", "BI53", "Q2 2014 print (late July)"),
    ("Q2 2014", "0000875045-14-000014", "BI54", "Q3 2014 print (late October)"),
    ("Q3 2014", "0000875045-14-000020", "BI55", "Q4 2014 print (late January)"),
    ("Q4 2014", "0000875045-15-000002", "BI56", "Q1 2015 print (late April)"),
    ("Q1 2015", "0000875045-15-000012", "BI57", "Q2 2015 print (late July)"),
    ("Q2 2015", "0000875045-15-000022", "BI58", "Q3 2015 print (late October)"),
    ("Q3 2015", "0000875045-15-000032", "BI59", "Q4 2015 print (late January)"),
    ("Q4 2015", "0000875045-16-000039", "BI60", "Q1 2016 print (late April)"),
    ("Q1 2016", "0000875045-16-000047", "BI61", "Q2 2016 print (late July)"),
    ("Q2 2016", "0000875045-16-000063", "BI62", "Q3 2016 print (late October)"),
    ("Q3 2016", "0000875045-16-000069", "BI63", "Q4 2016 print (late January)"),
    ("Q4 2016", "0000875045-17-000003", "BI64", "Q1 2017 print (late April)"),
    ("Q1 2017", "0000875045-17-000014", "BI65", "Q2 2017 print (late July)"),
    ("Q2 2017", "0000875045-17-000022", "BI66", "Q3 2017 print (late October)"),
    ("Q3 2017", "0000875045-17-000026", "BI67", "Q4 2017 print (late January)"),
]
UNGUIDED = ("Q1 2015", "Q1 2016", "Q3 2016", "Q1 2017", "Q3 2017")     # releases that print no guide (asserted below)
PREL = {q: source(sid, acc, "eightk", "EX-99*.rows.txt", f"{co(dated(acc)[0])} {q} earnings release (8-K Item 2.02, exhibit 99)",
                  "statement of income, non-GAAP reconciliation, product revenues" + ("" if q in UNGUIDED else ", guidance")) for q, acc, sid, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
PNAME = source("BI68", "0000875045-15-000008", "eightk", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2015-03-27 (Item 5.03: the change of name)", "the company's new name; the symbol is unchanged")
PREST = source("BI69", "0000875045-15-000032", "eightk", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2015-10-21 (Item 2.05: the restructuring)", "the workforce reduction, its cost and its savings")
PSPIN = source("BI70", "0000875045-16-000056", "eightk", "EX-99.1__*.rows.txt", "Biogen Inc. 8-K of 2016-05-03 (Item 7.01, exhibit 99.1: the intended spin-off of the hemophilia business)",
               "the plan, its timing and the business's revenues")
PFWP = source("BI71", "0000950157-17-000082", "eightk", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2017-01-17 (Items 1.01 and 8.01: the agreement with Forward Pharma)", "the settlement, its cash fee and possible royalties")
PSEP = source("BI72", "0000875045-17-000007", "eightk", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2017-02-02 (Items 1.01, 2.01 and 8.01: Bioverativ separated)", "the distribution, its ratio and its date")
PSEPX = path("eightk", "0000875045-17-000007", "EX-99.1__*.rows.txt")


def unit(p, heading, nth=0):
    """$ thousands per printed unit of the table under the heading: its own caption says thousands or millions"""
    i = line_index(p, heading, nth)
    for l in text(p).split("\n")[i:i + 5]:
        if re.search(r"(?i)\(.*in (thousands|millions)", l):
            return 1 if "thousands" in l.lower() else 1000
    raise AssertionError((p, heading, "no unit"))


# ══════════════════════════════════════════════════════════════════
# 2. The one-off test (method r2) on 2013-2016, from each Q4 release's own reconciliation table
# ══════════════════════════════════════════════════════════════════
RECON = r"(?i)itemized reconciliation between net income attributable to Biogen( Idec)? Inc\. on a GAAP (basis )?and"
ONE_OFF = (r"\(Gain\) loss on (fair value remeasurement of contingent consideration|deconsolidation of variable interest entities)|R&D: Restructuring and other|2010 Restructuring initiatives|"
           r"Weston [Ee]xit [Cc]osts|Donation to Biogen( Idec)? Foundation|Restructuring chargesB?|TECFIDERA litigation settlement and license chargesA|Hemophilia business separation costs|"
           r"Cambridge manufacturing facility rationalization costsC")
RECUR = r"(R&D|SG&A): Stock option expense|Amortization of acquired intangible assets"


def one_offs(p, col, n, nth=0):
    """(net income, the listed one-off items' sum, recurring items, tax effect, items), $ millions, of column col of the nth table after RECON"""
    i = line_index(p, r"^GAAP net income attributable to", nth, line_index(p, RECON))
    tot, rec, tax, items, ni = 0.0, 0.0, None, [], None
    for l in text(p).split("\n")[i:i + 20]:
        lab = l.split("|")[0].strip()
        if "|" not in l:
            continue
        v = cells(l)
        if len(v) == 1 and n == 2 and "deconsolidation" in lab:                 # the prior year's cell is blank
            v = v + [0.0]
        assert len(v) == n, (p, l)
        quote(p, l)
        if re.match(r"GAAP net income", lab):
            ni = v[col]
        elif re.match(r"Non-GAAP net income", lab):
            assert abs(ni + tot + rec + tax - v[col]) < 0.95, (p, ni, tot, rec, tax, v[col])       # the table adds up (rounded lines)
            return ni, round(tot, 1), round(rec, 1), tax, items
        elif re.match(r"Income tax effect", lab):
            tax = v[col]
        elif re.fullmatch(RECUR, lab):
            rec += v[col]
        else:
            assert re.fullmatch(ONE_OFF, lab), (p, "an item not read as one-off or recurring", lab)
            tot += v[col]
            if v[col]:
                items.append([re.sub(r"(charges|costs)[ABC]$", r"\1", lab), v[col]])
    raise AssertionError(p)


SHOW = {}
for y in (2013, 2014, 2015, 2016):
    ni, off, rec, tax, items = one_offs(PREL[f"Q4 {y}"], *((2, 4) if y < 2016 else (0, 2, 1)))
    after = off * (1 + tax / (off + rec))
    assert off < ni and after < ni and off > -0.5 * ni, (y, "the one-off test and its mirror", ni, off, after)          # no year of the range is distorted
    SHOW[y] = {"net_income_m": ni, "one_offs_m": off, "one_offs_after_tax_m": round(after, 1), "reported_over_without": round(ni / (ni + after), 3),
               "items": items, "distorted": False}

# ══════════════════════════════════════════════════════════════════
# 3. The earnings releases
# ══════════════════════════════════════════════════════════════════
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
CD20 = r"Revenues from anti-CD20 therapeutic programs"


def products(p, lo, want, w):
    """The product table's rows from line lo to its total: {label: [current, year-ago]} in $ thousands. Up to 2015 the cells are periods; from Q1
    2016 each period has U.S., rest of world and total, and the quarter's table shows the previous quarter in the middle."""
    k = line_index(p, r"^(TECFIDERA|AVONEX)[®TM]* \|", 0, lo)
    out = {}
    while True:
        l = text(p).split("\n")[k]
        k += 1
        if "|" not in l:
            assert re.search(r":$", l.strip()), (p, l)
            continue
        lab, v = re.sub(r"\s*(®|™|TM|\*)\s*$", "", l.split("|")[0].strip()).upper(), [x * w for x in cells(l)]
        cols = {2: (0, 1), 4: (0, 1), 9: (2, 8), 6: (2, 5)}[len(v)]
        quote(p, l)
        got = [round(v[c], 3) for c in cols]
        full = [round(x, 3) for x in v]
        if lab.startswith("TOTAL PRODUCT REVENUES"):
            assert all(abs(a - b) <= 101 for a, b in zip(got, want)), (p, got, want)
            assert all(abs(sum(x[c] for x in out.values()) - got[c]) <= 350 for c in (0, 1)), (p, out, got)
            return out, k, full
        out[lab] = got


def release(q):
    """The release's figures ($ thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"(?i)condensed consolidated statements? of income$")
    w = unit(p, r"(?i)condensed consolidated statements? of income$")
    assert w == (1 if (q[3:], q[1]) < ("2015", "4") else 1000), (q, w)
    new = (q[3:], q[1]) >= ("2016", "1")                    # from Q1 2016: two lines in place of the joint business, royalty and corporate partner lines
    out = {}
    lines = [("product", r"Product, net"), ("jv", CD20 if new else r"Unconsolidated joint business")]
    lines += [("roy", r"Other")] if new else [("roy", r"Royalty"), ("corp", r"Corporate partner")]
    for k, rx in lines + [("total", r"Total revenues"), ("cos", r"Cost of sales, excluding amortization of acquired intangible assets"), ("pretax", r"Income before income tax expense.*"),
                          ("taxes", r"Income tax expense"), ("ni", r"Net income attributable to Biogen( Idec)? Inc\.")]:
        out[k], i = row(p, rx, 0, i)
        out[k] = [round(x * w, 3) for x in out[k]]
    hits = rows_in(p, i, i + 12, r"Diluted earnings per share attributable to Biogen( Idec)? Inc\.")
    assert len(hits) == 2, (q, hits)                      # the EPS, then the share count
    for k, (_, l) in zip(("eps", "shares"), hits):
        quote(p, l)
        out[k] = cells(l)
    out["shares"] = [round(x * w, 3) for x in out["shares"]]
    n = len(out["product"])
    out.setdefault("corp", [0.0] * n)
    assert n == (2 if q[1] == "1" else 4) and all(len(v) == n for v in out.values()), (q, out)
    for c in range(n):
        assert abs(out["product"][c] + out["jv"][c] + out["roy"][c] + out["corp"][c] - out["total"][c]) <= 160, (q, c)
        assert abs(out["ni"][c] / out["shares"][c] - out["eps"][c]) < 0.013, (q, c)
    out["nongaap"] = [row(p, r"Non-GAAP earnings per share - Diluted", 0, i)[0][0]]
    if q[1] == "4":
        v = row(p, r"Non-GAAP earnings per share - Diluted", 1 if q == "Q4 2016" else 0, i)[0]
        out["nongaap"].append(v[0] if q == "Q4 2016" else v[2])
    j = line_index(p, r"^TABLE 4", 0, i)
    wp = unit(p, r"^TABLE 4")
    out["products"], k, _ = products(p, j, out["product"][:2], wp)
    if q[1] == "4":
        if q in ("Q4 2013", "Q4 2016"):                    # the year in a table of its own
            out["products_fy"], _, _ = products(p, k, out["product"][2:], wp)
        else:                                              # the year in the third and fourth cells
            j2, fy_ = line_index(p, r"^(TECFIDERA|AVONEX)[®TM]* \|", 0, j), {}
            for l in text(p).split("\n")[j2:k]:
                if "|" in l and not l.startswith("Total product"):
                    fy_[l.split("|")[0].strip().upper()] = [round(x * wp, 3) for x in cells(l)[2:]]
            assert all(abs(sum(v[c] for v in fy_.values()) - out["product"][2 + c]) <= 350 for c in (0, 1)), q
            out["products_fy"] = fy_
    return out


R = {q: release(q) for q, *_ in REL}
IFN = lambda d: d["INTERFERON"] if "INTERFERON" in d else [sum(x) for x in zip(d["AVONEX"], d.get("PLEGRIDY", [0.0, 0.0]))]
HEMO = lambda d: [sum(d.get(k, [0.0, 0.0])[c] for k in ("ALPROLIX", "ELOCTATE")) for c in (0, 1)]
grow = lambda v: "new" if v[1] == 0 else f"{pct(*v):+.1f}%"


def groups_of(d, product, jv, total, fy, spun=False):
    """the segment bridge's lines ($ thousands, year and prior year); the other products are the rest of the product line. A line whose prior year is
    nil has no growth."""
    ifn, hem = IFN(d), HEMO(d)
    rest = [product[c] - d["TECFIDERA"][c] - ifn[c] - d["TYSABRI"][c] - hem[c] for c in (0, 1)]
    other = [total[c] - product[c] - jv[c] for c in (0, 1)]
    g = [["TECFIDERA", *d["TECFIDERA"]], ["AVONEX" if fy == 2013 else "AVONEX and PLEGRIDY", *ifn], ["TYSABRI", *d["TYSABRI"]],
         ["RITUXAN joint business" if fy < 2016 else "Anti-CD20 programs", *jv], ["Royalties, corporate partner" if fy < 2016 else "Other revenues", *other],
         ["FUMADERM, FAMPYRA, other" if fy < 2016 else "BENEPALI, FAMPYRA, other", *rest]]
    if hem[0]:
        g.append(["Hemophilia (spun off)" if spun else "ALPROLIX and ELOCTATE", *hem])
    assert all(x[1] > 0 for x in g) and abs(sum(x[1] for x in g) - total[0]) < 3
    return sorted(([n, BN(a), pct(a, b) if b else None] for n, a, b in g), key=lambda x: -x[1])


SAID = {  # one to three sentences of the release: new medicines, and what moved the quarter's revenues or margin
    "Q4 2013": [r"The Company estimates that approximately \$42 million of U\.S\. TECFIDERA revenues represented incremental inventory in the channel\.",
                r"Global in-market sales for TYSABRI for the fourth quarter decreased 1% compared to the fourth quarter of 2012\."],
    "Q1 2014": [r"Global in-market sales for TYSABRI for the first quarter of 2014 decreased 3% compared to the first quarter of 2013\.", r"On March 28, 2014, the FDA approved ALPROLIX\."],
    "Q2 2014": [r"TYSABRI sales outside the U\.S\. included \$54 million of previously deferred revenue from February 2013 through March 31, 2014, which was recognized during the quarter "
                r"following an agreement with AIFA\."],
    "Q3 2014": [r"In August 2014, the U\.S\. Food and Drug Administration approved PLEGRIDY as a new treatment for people with relapsing forms of multiple sclerosis\."],
    "Q4 2014": [r"TECFIDERA U\.S\. sales include 14 shipping weeks in the fourth quarter versus 13 in the third quarter of 2014\."],
    "Q1 2015": [r"TECFIDERA revenues in the first quarter of 2015 decreased 10% versus the fourth quarter of 2014\. This decline was partially impacted by one fewer shipping week in the U\.S\. "
                r"versus the prior quarter, increased discounts and allowances specific to the first quarter of 2015 and updated pricing assumptions in Germany\."],
    "Q2 2015": [r"Royalty revenues were \$9 million compared to \$40 million in the same quarter last year\. The decrease is primarily due to the cessation of ANGIOMAX® royalty payments following "
                r"the expiration of applicable U\.S\. patent rights in December 2014\."],
    "Q3 2015": [r"In the U\.S\., TECFIDERA revenues increased 5% versus the second quarter of 2015, partially due to an increase of inventory in the specialty pharmacy channel\."],
    "Q4 2015": [r"TECFIDERA revenues in the fourth quarter of 2015 increased 6% versus the third quarter of 2015, including a 4% increase in U\.S\. revenues, which benefitted by approximately "
                r"\$30 million due to an increase of inventory in the wholesale channel\."],
    "Q1 2016": [r"Growth was driven by a 15% increase in worldwide TECFIDERA® revenues as well as increased revenues from ELOCTATE® and ALPROLIX®\. Revenues were partially offset by a decrease in "
                r"worldwide interferon sales\."],
    "Q2 2016": [r"Growth was driven by increases in worldwide revenues from the Company’s multiple sclerosis \(MS\) and hemophilia businesses\."],
    "Q3 2016": [r"In the U\.S\., Biogen estimates that TECFIDERA benefited by approximately \$40 million to \$50 million versus prior quarter due to inventory build in the channel\."],
    "Q4 2016": [r"Biogen booked a GAAP-only pre-tax charge in Q4 2016 of \$455 million related to the recent settlement and license agreement with Forward Pharma\."],
    "Q1 2017": [r"Total Q1 2017 revenues include hemophilia revenues only for the month of January\. The 8% increase in total revenues excludes all hemophilia revenues from Q1 2016 and January 2017\.",
                r"Biogen also recorded GAAP-only pre-tax charges in Q1 2017 of \$354 million related to the settlement and license agreement with Forward Pharma including consideration of the USPTO "
                r"ruling in favor of Biogen in the interference proceeding\. These charges are included in amortization of acquired intangible assets and exceed the amounts anticipated in Biogen’s "
                r"previously announced 2017 full year GAAP financial guidance"],
    "Q2 2017": [r"The 15% increase in total revenues excludes all hemophilia revenues from Q2 2016\.", r"U\.S\. SPINRAZA revenues included approximately \$30 million related to an inventory build "
                r"reflecting strong demand\."],
    "Q3 2017": [r"The 13% increase in total revenues excludes all hemophilia revenues from Q3 2016\.", r"Revenue growth was driven by the launch of SPINRAZA®, which contributed \$271 million in "
                r"global revenues\."],
}
BUY = {
    "Q2 2015": r"In May 2015, Biogen announced that its Board of Directors authorized a program to repurchase up to \$5 billion of the Company’s common stock\.",
    "Q3 2015": r"As of September 30, 2015, Biogen purchased approximately 9\.7 million shares of its common stock for a cost of approximately \$3 billion in the open market under the Company’s previously "
               r"authorized \$5\.0 billion share repurchase program\.",
    "Q4 2015": r"In 2015, Biogen purchased approximately 16\.8 million shares of its common stock, completing its previously authorized \$5\.0 billion share repurchase program\.",
    "Q2 2016": r"Biogen announced that its Board of Directors authorized a program to repurchase up to \$5 billion of the Company’s common stock\.",
    "Q3 2016": r"During the third quarter of 2016, Biogen repurchased 1\.1 million shares of the Company’s common stock for a total value of \$349 million\.",
    "Q4 2016": r"During the fourth quarter of 2016, Biogen repurchased 2\.2 million shares of the Company’s common stock for a total value of \$651 million\.",
    "Q1 2017": r"During the first quarter of 2017, Biogen repurchased approximately 2 million shares of the Company’s common stock for a total value of \$584 million\.",
    "Q2 2017": r"During the second quarter of 2017, Biogen repurchased approximately 2\.9 million shares of the Company’s common stock for a total value of \$782 million\."}
FX = {  # the quarter's currency effect on total revenues, as the release states it ($ millions, hedging in it)
    "Q2 2015": (-79.0, r"Foreign exchange, offset by hedging, weakened total revenues by approximately \$79 million compared to the second quarter of 2014\."),
    "Q3 2015": (-63.0, r"Foreign exchange, offset by hedging, weakened total revenues by approximately \$63 million compared to the third quarter of 2014\."),
    "Q4 2015": (-35.0, r"Foreign exchange, offset by \$40 million in net hedging gains, weakened total revenues by approximately \$35 million compared to the same quarter last year\."),
    "Q1 2016": (-50.0, r"Foreign exchange, including a \$26 million reduction in hedging gains, negatively impacted total revenues by approximately \$50 million compared to the first quarter of 2015\."),
    "Q2 2016": (-44.0, r"Foreign exchange negatively impacted total revenues by approximately \$44 million compared to the second quarter of 2015, driven by changes in hedge results\."),
    "Q3 2016": (-54.0, r"Foreign exchange negatively impacted total revenues by approximately \$54 million compared with the third quarter of 2015, driven by changes in hedge results\.")}
EARLIER = {p["quarter"]: p["raw"] for p in BASE["prints"]}
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert ("after the close" in filed) == (q == "Q4 2014") and ("before the open" in filed) != (q == "Q4 2014") and pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    body = norm(text(p))
    assert (q in BUY) or not re.search(r"(?i)(re)?purchased? .{0,60}shares of (its|the Company’s) common stock|authorized a program to repurchase", body), (q, "a repurchase sentence")
    m = re.findall(r"Foreign exchange[^•◦]{0,120}total revenues by approximately \$(\d+) million", body)
    assert (q in FX) == bool(m) or q == "Q4 2016", (q, "a stated currency effect", m)      # Q4 2016 states the year's only
    t, t0 = r["total"][:2]
    fx = FX[q][0] if q in FX else None
    lc = pct(t - (fx or 0.0) * 1000, t0)
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    d = r["products"]
    note = " ".join("'" + sentence(p, x) + "'" for x in SAID[q])
    last = EARLIER.get(f"Q{qn} {fy - 1}")                  # the year-ago column against the release that first printed the quarter
    for k, c in (("rev_m", "total"), ("product_m", "product"), ("jv_m", "jv"), ("cos_m", "cos"), ("pretax_m", "pretax")):
        assert abs(last[k] - M(r[c][1])) <= 0.051, (q, "a restated year-ago column", k, last[k], M(r[c][1]))
    hem, new_line = HEMO(d), (fy, qn) >= (2016, 1)
    ifn_name = "INTERFERON" in d or "PLEGRIDY" in d
    mix = [f"TECFIDERA {usd(d['TECFIDERA'][0])} {grow(d['TECFIDERA'])}", f"{'AVONEX and PLEGRIDY' if ifn_name else 'AVONEX'} {usd(IFN(d)[0])} {grow(IFN(d))}",
           f"TYSABRI {usd(d['TYSABRI'][0])} {grow(d['TYSABRI'])}"]
    if "ALPROLIX" in d:
        nm = "ALPROLIX and ELOCTATE" if "ELOCTATE" in d else "ALPROLIX"
        mix.append(f"{nm} {usd(hem[0])} {grow(hem)}" if hem[0] else f"{nm} nil against {usd(hem[1])}")
    if "SPINRAZA" in d:
        mix.append(f"SPINRAZA {usd(d['SPINRAZA'][0])} {grow(d['SPINRAZA'])}")
    removes = ("the amortization of acquired intangible assets and stock option expense, which recur" if re.search(r"Stock option expense \| [\d.]", body[body.index("itemized reconciliation"):]) and fy < 2015
               else "the amortization of acquired intangible assets, which recurs")
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}" + ("" if "before the open" in filed else f"; public before the open of {pub}"), "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "jv_m": M(r["jv"][0]), "jv_prior_m": M(r["jv"][1]), "fx_m": fx, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": pct(t, t0), "product_pct": pct(*r["product"][:2]), "jv_pct": pct(*r["jv"][:2]),
           "mix_note": (f"product revenues {usd(r['product'][0])} {pct(*r['product'][:2]):+.1f}% ({', '.join(mix)}), "
                        + ("revenues from anti-CD20 therapeutic programs, RITUXAN the largest, " if new_line else "revenues from the unconsolidated joint business on RITUXAN ")
                        + f"{usd(r['jv'][0])} {pct(*r['jv'][:2]):+.1f}%"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": lc, "lc_stated": fx is not None,
           "lc_note": (f"total revenues {pct(t, t0):+.1f}% as reported, {lc:+.1f}% without the stated currency effect ('{sentence(p, FX[q][1])}')" if fx is not None else
                       f"total revenues {pct(t, t0):+.1f}% as reported (the release states no currency effect on the quarter in figures)"),
           "cash_return_text": ("no cash dividend; '" + sentence(p, BUY[q]) + "'") if q in BUY else "no cash dividend; the release states no repurchase of the quarter",
           "next_print": nxt,
           "eps_note": f"GAAP diluted EPS ${r['eps'][0]:.2f} against ${r['eps'][1]:.2f}; the company's non-GAAP ${r['nongaap'][0]:.2f} is shown only (it removes {removes})",
           "note": note}
    if new_line:
        rec["jv_name"] = "Anti-CD20 programs"                # the reporting line's new name, from the first print that uses it
    if qn == 4:
        c = {k: v[2:] for k, v in r.items() if not k.startswith("products") and k != "nongaap"}
        y, f_, s = f"FY{fy % 100:02d}", r["products_fy"], SHOW[fy]
        share = s["one_offs_m"] / s["net_income_m"]
        said = (f"a net gain of ${-s['one_offs_m']:.1f}M before tax, are a fraction" if share < 0 else
                f"${s['one_offs_m']:.1f}M net before tax, are {'under a tenth' if share < 0.1 else 'under a fifth'}")
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes {usd(c['pretax'][0])} / total revenues {usd(c['total'][0])} ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "product_pct": pct(*c["product"]), "jv_pct": pct(*c["jv"]),
            "groups": groups_of(f_, c["product"], c["jv"], c["total"], fy),
            "groups_basis": f"{y} revenues by product and source ({q} release)",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4), "tax_note": f"{y} income taxes {usd(c['taxes'][0])} / pre-tax {usd(c['pretax'][0])}",
            "one_off_test": s,
            "normalization_note": (f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (its listed one-off items, {said} of net income: kept; the company's non-GAAP "
                                   f"${r['nongaap'][1]:.2f} also removes {removes}: shown only)")}
        assert abs(share) < 0.2 and abs(s["net_income_m"] - c["ni"][0] / 1000) < 0.06, (q, s)
    PRINTS.append(rec)
    EARLIER[q] = rec["raw"]

# ══════════════════════════════════════════════════════════════════
# 4. The guides: every one a GAAP EPS range, with revenue growth in percent to 2015 and revenues in dollars from 2016
# ══════════════════════════════════════════════════════════════════
GUIDES = []
END = r"(?:[^.]|\.(?=\d))*\."                            # to the end of the sentence, decimals inside
D_ = lambda x: r"\$" + f"{x:.2f}".replace(".", r"\.")
for q in UNGUIDED:
    assert not re.search(r"20\d\d Financial Guidance|EPS is expected to be between|[Rr]evenue( growth)? is expected to be approximately", norm(text(PREL[q]))), (q, "an outlook")
FYREV = {fy: R[f"Q4 {fy}"]["total"][2] for fy in (2015, 2016)}
for q, fy, eps, ng, rev, scope in (
        ("Q4 2013", 2014, [9.74, 9.94], [11.00, 11.20], [22, 25], None),
        ("Q1 2014", 2014, [9.85, 9.95], [11.35, 11.45], [26, 28], None),
        ("Q2 2014", 2014, [11.26, 11.46], [12.90, 13.10], [38, 41], None),
        ("Q3 2014", 2014, [12.00, 12.10], [13.45, 13.55], [38, 41], None),
        ("Q4 2014", 2015, [15.45, 15.85], [16.60, 17.00], [14, 16], None),
        ("Q2 2015", 2015, [14.25, 14.70], [15.50, 15.95], [6, 8], None),
        ("Q3 2015", 2015, [14.65, 14.95], [16.20, 16.50], [8, 9], None),
        ("Q4 2015", 2016, [16.85, 17.15], [18.30, 18.60], (11.1, 11.3), None),
        ("Q2 2016", 2016, [18.10, 18.40], [19.70, 20.00], (11.2, 11.4), r"This guidance includes contribution from our hemophilia business through the end of the year, as we now anticipate the spin-off to "
         r"complete in early 2017\."),
        ("Q4 2016", 2017, [18.00, 18.80], [20.45, 21.25], (11.1, 11.4), r"Includes one month of sales for our hemophilia products, ELOCTATE and ALPROLIX, as the spin-off of Bioverativ is expected to complete "
         r"on February 1, 2017\."),
        ("Q2 2017", 2017, [17.05, 17.65], [20.80, 21.40], (11.5, 11.8), r"This guidance continues to reflect a decrease, effective July 1, 2017, to 37\.5% in Biogen’s share of RITUXAN annual pre-tax "
         r"co-promotion profits in the U\.S\.")):
    sid, p = SID[q], PREL[q]
    say = lambda x: rf"between {D_(x[0])} and {D_(x[1])}" + END
    if isinstance(rev, tuple):
        v = sentence(p, rf"Revenue is expected to be approximately \${rev[0]} to \${rev[1]} billion\.".replace(f"{rev[0]}", f"{rev[0]}".replace(".", r"\.")).replace(f"${rev[1]}", f"${rev[1]}".replace(".", r"\.")))
    else:
        v = sentence(p, rf"Revenue growth is expected to be approximately {rev[0]}% to {rev[1]}%" + END)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release", "eps_quote": sentence(p, r"(?<!Non-)GAAP diluted EPS is expected to be " + say(eps)),
         "rev_quote": v, "nongaap_quote": sentence(p, r"Non-GAAP diluted EPS is expected to be " + say(ng)), "eps_guide": eps}
    if isinstance(rev, tuple):                            # dollars, read as growth on the last full year's reported total revenues
        g.update(rev_guide_usd_b=list(rev), prior_fy=fy - 1, prior_revenue_m=M(FYREV[fy - 1]), prior_source=SID[f"Q4 {fy - 1}"])
    else:
        g["rev_growth_guide"] = rev
    if scope:
        g["scope_quote"] = sentence(p, scope)
    if fy == 2017:                                        # the spun business: in the base year, out of the guide from February
        g["basis_note"] = "FY16's revenues hold twelve months of the hemophilia business and the guide one, so the growth is as reported, not like for like"
    GUIDES.append(g)
assert [g["published"] for g in GUIDES] == sorted(g["published"] for g in GUIDES)

# ══════════════════════════════════════════════════════════════════
# 5. The change of name, the company actions between two 10-Ks (text only) and the distribution of Bioverativ
# ══════════════════════════════════════════════════════════════════
assert SOURCES["BI68"]["published"] == RENAMED
NAMES = [{"published": RENAMED, "source": "BI68", "company": "Biogen Inc.", "quote": sentence(PNAME, r"On March 23, 2015, we filed a Certificate of Amendment to Article I of the Amended and Restated Certificate "
          r"of Incorporation of Biogen Idec Inc\. \(the “Corporation”\) to change our name from Biogen Idec Inc\. to Biogen Inc\."),
          "note": sentence(PNAME, r"Our common stock will continue to trade on the Nasdaq Global Select Market under the symbol “BIIB”, and our CUSIP number will not change\.")}]
act = lambda sid, name, words, **kw: {"published": SOURCES[sid]["published"], "source": sid, "name": name, "text": words, **kw}
q_ = lambda p, rx: "'" + sentence(p, rx) + "'"
ACTIONS = [
    act("BI69", "restructuring_2015", "the restructuring (8-K of 2015-10-21): " + q_(PREST, r"On October 21, 2015, we announced a corporate restructuring, which includes the termination of a number of pipeline "
        r"programs and an 11% reduction in workforce\. These changes are expected to reduce the current annual run rate of operating expenses by approximately \$250 million\.")),
    act("BI70", "hemophilia_2016", "the intended spin-off of the hemophilia business (8-K of 2016-05-03): " + q_(PSPIN, r"it intends to spin off its hemophilia business as an independent, publicly traded company\.")
        + " and " + q_(PSPIN, r"ELOCTATE and ALPROLIX generated combined revenues of \$640 million during the twelve-month period ended March 31, 2016\.")
        + "; the reported quarters and years here include the business"),
    act("BI71", "forward_pharma_2017", "the agreement with Forward Pharma (8-K of 2017-01-17): " + q_(PFWP, r"Upon the execution and delivery of the License Agreement, Biogen will pay Forward Pharma a non-refundable cash "
        r"fee of \$1\.25 billion, which will not affect Biogen’s 2016 Non-GAAP financial results\.")),
]
DISTS = [{"effective": "2017-02-02", "published": SOURCES["BI72"]["published"], "source": "BI72", "name": "Bioverativ",
          "quote": sentence(PSEP, r"In the Separation, Biogen stockholders received one share of Bioverativ common stock for every two shares of Biogen common stock held at the close of business on January 17, 2017\."),
          "trading_quote": quote(PSEPX, "Bioverativ common stock will begin “regular way” trading on Thursday, February 2, 2017"),
          "note": ("completed on 2017-02-01; the first trading day without it is 2017-02-02. Yahoo books no factor and no dividend for it, so nothing is undone: every close is the price as traded and "
                   "the drop stays in the series. No filing read here moves the business to discontinued operations or restates an earlier year")}]
assert DISTS[0]["effective"] in DAYS and DISTS[0]["published"] == "2017-02-02"
_y = {dt.datetime.fromtimestamp(v["date"] + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for kind in _c.get("events", {}).values() for v in kind.values()}
assert not any("2016-12-01" <= x <= "2017-03-31" for x in _y), "Yahoo now lists an event near the distribution"

# ══════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2013-FY2016 10-Ks): the history still starts with 2007
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    """{year: product, joint business, total revenues, cost of sales, income before taxes, taxes, EPS, shares} of the statement of income ($ thousands)"""
    p = P10K[fy]
    i, w = line_index(p, r"^CONSOLIDATED STATEMENTS OF INCOME$"), unit(p, r"^CONSOLIDATED STATEMENTS OF INCOME$")
    assert w == (1 if fy <= 2014 else 1000), fy
    out = {}
    dil = r"Diluted earnings per share attributable to Biogen( Idec)? Inc\."
    for k, rx in (("product", r"Product, net"), ("jv", r"Unconsolidated joint business|" + CD20), ("other", r"Other"), ("total", r"Total revenues"),
                  ("cos", r"Cost of sales.*"), ("pretax", r"Income before income tax expense.*"), ("taxes", r"Income tax expense"), ("eps", dil), ("shares", dil)):
        out[k], i = row(p, rx, 0, i + 1)
        assert len(out[k]) == 3, (fy, k, out[k])
        if k != "eps":
            out[k] = [round(x * w, 3) for x in out[k]]
    assert all(abs(a + b + c - t) <= 101 * (w > 1) for a, b, c, t in zip(out["product"], out["jv"], out["other"], out["total"])), fy
    return {y: {k: v[n] for k, v in out.items()} for n, y in enumerate((fy, fy - 1, fy - 2))}


ST = {fy: statement(fy) for fy in TENK}
for fy in ST:                                             # the 10-Ks restate no earlier year's line (rounding aside), and each equals its Q4 release
    for y in ST[fy]:
        for g in ST:
            for k in ST[fy][y]:
                assert y not in ST[g] or abs(ST[fy][y][k] - ST[g][y][k]) <= 51 * (k != "eps"), (fy, g, y, k)
    a, r = ST[fy][fy], R[f"Q4 {fy}"]
    assert all(a[k] == r[k][2] for k in ("product", "jv", "total", "cos", "pretax", "taxes", "eps", "shares")), (fy, a)
OPEN = {2013: r"Biogen Idec is a global biotechnology company focused on discovering, developing, manufacturing and marketing therapies for the treatment of multiple sclerosis \(MS\) and other autoimmune disorders, "
              r"neurodegenerative diseases and hemophilia\.",
        2014: r"Biogen Idec is a global biopharmaceutical company focused on discovering, developing, manufacturing and delivering therapies for neurological, autoimmune and hematologic disorders\.",
        2015: r"Biogen is a global biopharmaceutical company focused on discovering, developing, manufacturing and delivering therapies to patients for the treatment of neurodegenerative diseases, hematologic conditions "
              r"and autoimmune disorders\.",
        2016: r"Biogen is a global biopharmaceutical company focused on discovering, developing, manufacturing and delivering therapies to people living with serious neurological, rare and autoimmune diseases\."}
RISK1 = {2013: r"Our current and future revenues depend upon continued sales of our four principal products, AVONEX, TYSABRI, TECFIDERA and RITUXAN\.",
         2014: r"Our current revenues depend upon continued sales of our principal products, TECFIDERA, AVONEX, TYSABRI, and RITUXAN\.",
         2015: r"We may be substantially dependent on sales from our principal products for many years, including an increasing reliance on sales and growth of TECFIDERA as we further expand into additional markets\.",
         2016: r"Further, following the completion of the spin-off of our hemophilia business, our revenues will be further reliant and concentrated on sales of our MS products in an increasingly competitive market, and revenue "
               r"from sales of our product for spinal muscular atrophy\."}
_pay = r"Sales of our products depend, to a significant extent, on adequate coverage, pricing and reimbursement from third.party payors, which are subject to increasing and intense pressure from political, social, competitive and other sources\."
RISK2 = {2013: r"We depend, to a significant extent, on reimbursement from third party payors and a reduction in the extent of reimbursement could reduce our product sales and revenue\.", 2014: _pay, 2015: _pay, 2016: _pay}
TAIL = {2013: ("Its revenues depend on four principal products, AVONEX, TYSABRI, TECFIDERA and RITUXAN, by the\n"
               "  company's own risk factors; the bear needs one of them to lose its place in treatment."),
        2014: ("Its revenues depend on its principal products, TECFIDERA, AVONEX, TYSABRI and RITUXAN, by the\n"
               "  company's own risk factors; the bear needs one of them to lose its place in treatment."),
        2015: ("Its revenues depend on its principal products, TECFIDERA more than any, by the company's own\n"
               "  risk factors; the bear needs one of them to lose its place in treatment."),
        2016: ("Its revenues depend on its principal products, those for multiple sclerosis above all, by the\n"
               "  company's own risk factors; the bear needs one of them to lose its place in treatment.")}
MARGIN_TAIL = {2013: "where research and development, selling expense and amortization, the TYSABRI rights in it, land",
               2014: "where research and development, selling expense and amortization, the TYSABRI rights in it, land",
               2015: "where research and development, selling expense, amortization and the 2015 restructuring land",
               2016: "where research and development, amortization and the TECFIDERA litigation settlement and license charges land"}
LINE = {2013: "biotechnology (AVONEX, TYSABRI and TECFIDERA for multiple sclerosis, a share of RITUXAN's U.S. co-promotion profits with Genentech)",
        2014: "biotechnology (TECFIDERA, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, ALPROLIX and ELOCTATE for hemophilia, a share of RITUXAN's U.S. co-promotion profits with Genentech)",
        2015: "biotechnology (TECFIDERA, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, ELOCTATE and ALPROLIX for hemophilia, a share of RITUXAN's U.S. co-promotion profits with Genentech)",
        2016: "biotechnology (TECFIDERA, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, SPINRAZA for spinal muscular atrophy, a share of RITUXAN's U.S. co-promotion profits with Genentech)"}
WHY_OUT = BASE["history_vintages"][-1]["eps_first_excluded"]
OUT_SRC = {"2003": ["BI8"], "2004": ["BI11"], "2005": ["BI11"], "2006": ["BI12"]}


def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED FINANCIAL DATA")
    five = lambda rx: next(cells(quote(p, l)) for _, l in rows_in(p, i, i + 50, rx) if len(cells(l)) == 5)
    return {k: dict(zip(range(fy, fy - 5, -1), five(rx))) for k, rx in (
        ("total", r"Total revenues"), ("eps", r"Diluted earnings per share attributable to Biogen( Idec)? Inc\."),
        ("shares", r"Weighted-average shares used in calculating diluted earnings per share attributable to Biogen( Idec)? Inc\."),
        ("cash", r"Cash, cash equivalents and marketable securities"))}


SEL = {fy: selected(fy) for fy in TENK}


def table(fy):
    """The year's product revenues and the year before's in the 10-K's product table ($ thousands), each matched to the Q4 release"""
    p, want, out = P10K[fy], R[f"Q4 {fy}"]["products_fy"], {}
    for lab in want:
        rx = re.escape(lab) + r"\*?" if lab != "INTERFERON" else r"Interferon\*"
        for _, l in rows_in(p, 0, 10 ** 9, rx):
            v = cells(l)
            two = [v[c] * 1000 for c in ((2, 5) if len(v) == 9 else (0, 1))] if len(v) >= 2 else None
            if two and all(abs(a - b) < 100 for a, b in zip(two, want[lab])):
                quote(p, l)
                out[lab] = [round(x) for x in two]
                break
        else:
            assert lab in ("FUMADERM", "FAMPYRA", "ZINBRYTA", "SPINRAZA", "BENEPALI", "FLIXABI"), (p, lab)       # in the bridge these are the rest of the line
    return out


def vintage(fy, prev):
    p, s = P10K[fy], ST[fy]
    y, c, c0, sid = f"FY{fy % 100:02d}", s[fy], s[fy - 1], TENK[fy][1]
    first = max(2007, fy - 9)
    eps, esrc, rev, sh = ({k: v for k, v in prev[n].items() if int(k) >= first} for n in ("eps_normalized", "eps_sources", "revenue_usd_b", "diluted_shares_m"))
    for yy in range(fy - 4, fy + 1):                      # each year from the latest 10-K that reports it: the statement of income, else selected data (to a decimal: unchanged)
        k = str(yy)
        if yy in s:
            assert k not in eps or (eps[k] == s[yy]["eps"] and abs(rev[k] * 1e6 - s[yy]["total"]) <= 51 and abs(sh[k] * 1000 - s[yy]["shares"]) <= 51), (fy, k)
            eps[k], rev[k], sh[k] = s[yy]["eps"], BN(s[yy]["total"]), M(s[yy]["shares"])
        esrc[k] = sid
        assert SEL[fy]["eps"][yy] == eps[k] and abs(SEL[fy]["total"][yy] - rev[k] * 1000) < 0.06 and abs(SEL[fy]["shares"][yy] - sh[k]) < 0.06, (fy, k)
    out_y = {k: v for k, v in WHY_OUT.items() if int(k) >= fy - 9}
    w = 1 if fy <= 2014 else 1000
    get3 = lambda rx: next(cells(quote(p, l)) for _, l in rows_in(p, line_index(p, r"^CONSOLIDATED STATEMENTS OF INCOME$"), 10 ** 9, rx) if len(cells(l)) == 3)[0] * w
    ocf, capex, buy = get3(r"Net cash flows provided by operating activities"), get3(r"Purchases of property, plant and equipment"), get3(r"Purchases? of treasury stock")
    cash = SEL[fy]["cash"][fy] * 1000
    opening, r1, r2 = sentence(p, OPEN[fy]), sentence(p, RISK1[fy]), sentence(p, RISK2[fy])
    t = text(p).lower()
    assert "cyclical" not in t and "discontinued operation" not in t, fy
    assert [len(re.findall(r"cloud", t)), len(re.findall(r"cloud computing arrangement", t))] in ([0, 0], [len(re.findall(r"cloud", t))] * 2), (fy, "cloud beyond an accounting standard's title")
    assert not re.search(r"e-?commerce|streaming|climate change", t), fy
    sentence(p, r"We have not paid cash dividends since our inception\.")
    day = SOURCES[sid]["published"]
    older = sorted({x for k, x in esrc.items() if x != sid}, key=lambda x: int(x[2:]))
    out = {"published": day, "sources": [sid] + older + list(dict.fromkeys(x for k in out_y for x in OUT_SRC[k])), "company": co(day), "exchange": "Nasdaq",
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
           "groups": groups_of(table(fy), [c["product"], c0["product"]], [c["jv"], c0["jv"]], [c["total"], c0["total"]], fy, spun=day >= DISTS[0]["effective"]),
           "groups_basis": f"{y} revenues by product and source (FY{fy} 10-K)",
           "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2.rstrip('.')}'; the 10-K nowhere calls the business cyclical",
           "key_tail": TAIL[fy], "margin_tail": MARGIN_TAIL[fy], "pe_window_start": "2007-01-01", "eps_first_excluded": out_y,
           "normalization": "GAAP diluted EPS; the company's non-GAAP EPS also removes the amortization of acquired intangible assets" + (" and stock option expense, which recur" if fy <= 2014 else ", which recurs")
           + ", so it is shown only; " + ", ".join(f"FY{k[2:]} ${v:.2f}" for k, v in sorted(eps.items())) + f" (FY{fy} 10-K; FY07{'' if fy == 2013 else f'-FY{(fy - 5) % 100:02d}'} from earlier 10-Ks)"}
    return out


VINTAGES, _p = [], BASE["history_vintages"][-1]
for fy in TENK:
    _p = vintage(fy, _p)
    VINTAGES.append(_p)
# the 10-Ks public on each theme's day (BASE's FY2009-FY2012 texts are read again here)
OLD10K = {2009: "0000950123-10-010528", 2010: "0000950123-11-009300", 2011: "0001193125-12-039072", 2012: "0000875045-13-000006"}
for fy, acc in OLD10K.items():
    assert not re.search(r"(?i)e-?commerce|streaming|climate change", text(path("tenk", acc, "10-K__*.rows.txt"))), fy
READINGS = {**BASE["theme_readings"],
            "ECOMMERCE": "names no biotechnology business in its scope, and no Biogen Idec 10-K of FY2009-FY2013 contains the word 'e-commerce'",
            "STREAMING": "names no biotechnology business in its scope, and no Biogen Idec 10-K of FY2009-FY2014 contains the word 'streaming'",
            "ENERGY_TRANSITION": "names no biotechnology business in its scope, and no Biogen Idec 10-K of FY2009-FY2014 contains the words 'climate change'"}

# ══════════════════════════════════════════════════════════════════
# 7. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS["_doc_2014_2017"] = (
    "Biogen Idec Inc. (Biogen Inc. from March 2015) 2014-2017, appended by retro/generators/biib/gen_biib_2014.py (retro/README.md, 'BIIB 2014-2017'). The rules of 2008-2013 unchanged: "
    "GAAP diluted EPS from 2007, the guided GAAP range's midpoint. A revenue guide in dollars is growth on the last full year's reported revenues. The Bioverativ distribution is a 'distributions' record.")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["company_names"] = BASE["company_names"] + NAMES
FACTS["one_off_tests"] = {**BASE["one_off_tests"], **{str(y): v for y, v in SHOW.items()}}
FACTS["company_actions"] = BASE["company_actions"] + ACTIONS
FACTS["distributions"] = DISTS
FACTS["theme_readings"] = READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "ticker", "sources", "history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions",
         "company_actions", "theme_readings", "one_off_tests", "rule_t", "price_basis"]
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
with open(os.path.join(D, "checklist_biib_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
