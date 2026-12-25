#!/usr/bin/env python3
"""Extend retro/facts/STT.json to 2018-2021 from State Street Corporation's own filings (edgar.py's converted rows).

gen_stt_2014.py runs first (and the two earlier generators inside it), into a temporary file: every fact of 2008-2017 is asserted unchanged, and
their readers are used here. Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is
asserted present in its own filing, and a verbatim checklist of this range's strings is written. Only filings accepted on or before 2021-12-31 are
read. Run (after the downloads of the three earlier generators):

    edgar.py fetch 93751 <dir>/stt --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/stt/gen_stt_2018.py --filings <dir> [--out retro/facts/STT.json] [--checklist <dir>/checklist_stt_2018.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_stt_2018.json
"""
import argparse
import copy
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder holding stt/ as edgar.py wrote it; keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/STT.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_stt_2018.json)")
E = _ap.parse_args()
OUT = E.out or os.path.join(REPO, "retro", "facts", "STT.json")

# ── 2008-2017, by their own generators ───────────────────────────────────────────
tmp = tempfile.mkdtemp()
base_path = os.path.join(HERE, "gen_stt_2014.py")
G2 = {"__name__": "gen_stt_2014", "__file__": base_path}
sys.argv = [base_path, "--filings", E.filings, "--out", os.path.join(tmp, "STT.json"), "--checklist", os.path.join(tmp, "c.json")]
_real, sys.stdout = sys.stdout, open(os.devnull, "w")
exec(compile(open(base_path, encoding="utf-8").read(), base_path, "exec"), G2)
sys.stdout = _real
base = json.load(open(os.path.join(tmp, "STT.json"), encoding="utf-8"))
G0 = G2["G0"]
G0["CUT"] = "2021-12-31"
G0["CHECK"].clear()
lines, numbers, quote, first, doc, source, derived = (G0[k] for k in ("lines", "numbers", "quote", "first", "doc", "source", "derived"))
SRC, S, CHECK, TAB, ROWS, PUB, r1, r2, pct = (G0[k] for k in ("SRC", "S", "CHECK", "TAB", "ROWS", "PUB", "r1", "r2", "pct"))
COMPANY = G0["COMPANY"]
SSC = "State Street Corporation"

# ── filings ─────────────────────────────────────────────────────────────────────
A = lambda n: "0000093751-" + n
B_ = lambda n: "0001193125-" + n
K = {2017: (A("18-000308"), "10-K__"), 2018: (A("19-000336"), "10-K__"), 2019: (A("20-000684"), "10-K__"), 2020: (A("21-000476"), "10-K__")}
F = {y: doc(*K[y]) for y in K}
REL = {"Q4 2017": A("18-000006"), "Q1 2018": A("18-000362"), "Q2 2018": A("18-000432"), "Q3 2018": A("18-000471"), "Q4 2018": A("19-000005"), "Q1 2019": A("19-000383"),
       "Q2 2019": A("19-000501"), "Q3 2019": A("19-000588"), "Q4 2019": A("20-000006"), "Q1 2020": A("20-000757"), "Q2 2020": A("20-000902"), "Q3 2020": A("20-000973"),
       "Q4 2020": A("21-000015"), "Q1 2021": A("21-000534"), "Q2 2021": A("21-000631"), "Q3 2021": A("21-000688")}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FTAB = {q: doc(a, "EX-99.2__") for q, a in REL.items()}
FDECK = {q: doc(REL[q], "EX-99.3__") for q in REL}
TENQ = {"Q1 2018": A("18-000364"), "Q2 2018": A("18-000439"), "Q3 2018": A("18-000477"), "Q1 2019": A("19-000387"), "Q2 2019": A("19-000506"), "Q3 2019": A("19-000595"),
        "Q1 2020": A("20-000760"), "Q2 2020": A("20-000906"), "Q3 2020": A("20-000978"), "Q1 2021": A("21-000540"), "Q2 2021": A("21-000635"), "Q3 2021": A("21-000691")}
FQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
OTH = {"feb18": (A("18-000015"), "EX-99.1__"), "ccar18": (A("18-000425"), "EX-99.1__"), "crd": (A("18-000430"), "8-K__"), "shares18": (B_("18-232863"), "8-K__"),
       "prefh": (B_("18-285705"), "8-K__"), "closed": (A("18-000468"), "8-K__"), "method": (A("19-000371"), "8-K__"), "recast": (A("19-000390"), "EX-99.2__"),
       "ccar19": (A("19-000478"), "8-K__"), "redeeme": (A("19-000604"), "8-K__"), "redeemc": (A("20-000334"), "8-K__"), "accrual20": (A("20-000682"), "EX-99.1__"),
       "covid": (A("20-000740"), "8-K__"), "redeemf": (A("21-000012"), "8-K__"), "dpa": (A("21-000546"), "8-K__"), "deal21": (A("21-000665"), "8-K__"),
       "shares21": (B_("21-271551"), "8-K__")}
FO = {k: doc(a, p) for k, (a, p) in OTH.items()}
FO["accrual20 text"] = doc(OTH["accrual20"][0], "8-K__")
FO["recast text"] = doc(OTH["recast"][0], "8-K__")

QS = "statement of income, assets under custody, diluted EPS"
WHAT = {"Q4 2017": "; FY2017 actuals at GAAP and on the operating basis; the 2018 outlook (exhibit 99.3)", "Q1 2018": "; the new revenue standard", "Q2 2018": "; the dividend of $.47; the 2018 outlook",
        "Q4 2018": "; FY2018 actuals at GAAP and excluding notable items; FY2017 excluding notable items", "Q1 2019": "; 2015-2018 after a change in accounting", "Q3 2019": "; the dividend of $.52; the fourth-quarter outlook",
        "Q4 2019": "; FY2019 actuals at GAAP and excluding notable items; the 2020 outlook", "Q1 2020": "; repurchases suspended", "Q4 2020": "; FY2020 actuals at GAAP and excluding notable items; the 2021 outlook",
        "Q2 2021": "; the dividend of $.57; a share purchase programme"}
items = [(REL[q], FREL[q], q, f"{SSC} {q} earnings release (8-K exhibits 99.1 to 99.3)", f"{q} {QS}{WHAT.get(q, '')}") for q in REL]
items += [(K[y][0], F[y], y, f"{SSC} FY{y} 10-K (annual report)", f"the statement of income ({y - 2}-{y}): the FY{y % 100} history vintage; the risk factors, the listing") for y in K]
OT = {"feb18": ("8-K of 2018-02-13 (exhibit 99.1): transition of the non-GAAP presentation", "the 2018 outlook again; FY2017 on both bases"),
      "ccar18": ("8-K of 2018-06-28 (exhibit 99.1): the 2018 capital plan", "a share purchase programme"),
      "crd": ("8-K of 2018-07-20 (Items 7.01 and 8.01): an agreement to buy a software company", "the price of $2.6 billion and its financing"),
      "shares18": ("8-K (Item 8.01): common stock sold", "13,244,271 shares"), "prefh": ("8-K (Item 8.01): preferred stock sold", "500,000 depositary shares at $1,000"),
      "closed": ("8-K (Item 8.01): the acquisition of the software company completed", "the closing date"),
      "method": ("8-K (Item 7.01): a change in accounting for tax credit investments", "the change and its retrospective application"),
      "recast": ("8-K of 2019-05-02 (exhibits 99.1 and 99.2): the FY2018 10-K's financial statements after a change in accounting", "the revised statement of income (2016-2018), selected data (2014-2018) and quarters"),
      "ccar19": ("8-K (Item 8.01): the 2019 capital plan", "a share purchase programme"), "redeeme": ("8-K (Item 8.01): preferred stock to be redeemed", "Series E"), "redeemc": ("8-K (Item 8.01): preferred stock to be redeemed", "Series C"),
      "accrual20": ("8-K of 2020-02-20 (exhibits 99.1 and 99.2): the fourth-quarter 2019 legal accrual increased", "Q4 2019 and FY2019 after a further $140 million of legal accrual"),
      "covid": ("8-K (Item 8.01): a risk factor on the pandemic", "the risk factor"), "redeemf": ("8-K (Item 8.01): preferred stock to be redeemed", "Series F"),
      "dpa": ("8-K (Item 8.01): a deferred prosecution agreement on the invoiced expenses", "the penalty of $115 million and the term"),
      "deal21": ("8-K of 2021-09-07 (Items 7.01 and 8.01): an agreement to buy a servicing business", "the price of $3.5 billion, its financing and the target date"),
      "shares21": ("8-K (Item 8.01): common stock sold", "21,724,217 shares at $87.60")}
items += [(OTH[k][0], FO[k], k, f"{SSC} {t}", s_) for k, (t, s_) in OT.items()]
items.sort(key=lambda x: (G0["FILINGS"][x[0]][1][1], str(x[2])))
n0 = len(base["sources"])
for i, (acc, path, key, title, sup) in enumerate(items, start=n0 + 1):
    S[key] = source(i, acc, path, title, sup)
    if key in K:
        PUB[key] = SRC[S[key]]["published"]
NEW = [f"STT{i}" for i in range(n0 + 1, n0 + 1 + len(items))]
assert [SRC[x]["published"] for x in NEW] == sorted(SRC[x]["published"] for x in NEW) and SRC[NEW[0]]["published"] > "2017-12-31"
pub = lambda key: SRC[S[key]]["published"]

# ── history vintages: the 10-Ks' statements of income (three years) and selected data (five years) ─────────────────────────
find = G2["find"]
G2["LAB"].update(pretax="Income before income tax expense", trading="(Total trading services|Foreign exchange trading services)", nii="Net interest income")


def statement(f, y):
    """The statement of income of a 10-K, or of the 8-K that prints it again, into TAB[m][y] and ROWS[m][y]."""
    ys, ys5 = [y, y - 1, y - 2], list(range(y, y - 5, -1))
    sel = first(f, r"^Total revenue(\(\d\))* \|(.*\d.*\|){4}")
    ov = [i for i in range(sel + 1, len(lines(f))) if re.match(r"Total revenue(\(\d\))* \|", lines(f)[i])
          and any(re.match(r"Income tax expense", x) for x in lines(f)[i:i + 18])][0]
    fee = [i for i in range(ov, len(lines(f))) if re.match(r"Servicing fees(\(\d\))* \|", lines(f)[i])][0]
    for m, lab in G2["LAB"].items():
        a, b = (fee, fee + 20) if m in ("fees", "mgmt", "trading", "finance", "nii") else (ov, ov + 45)
        r_, v_ = find(f, lab, a, b, 3)
        TAB[m][y], ROWS[m][y] = dict(zip(ys, v_)), [r_]
        if m in ("revenue", "expense", "pretax", "tax", "nii", "eps"):
            r5, v5 = find(f, lab, max(sel - 12, 0), sel + 32, 5)
            assert v5[:3] == v_, (y, m, v5, v_)
            TAB[m][y].update(zip(ys5[3:], v5[3:]))
            ROWS[m][y].append(r5)
    j = [i for i in range(ov, ov + 45) if lines(f)[i].startswith("Average common shares outstanding")][0]
    r_, v_ = find(f, "Diluted", j, j + 4, 3)
    TAB["shares"][y], ROWS["shares"][y] = {z: x / 1000 for z, x in zip(ys, v_)}, [r_]
    r_, v_ = find(f, "Provision for (loan|credit) losses", ov, ov + 6, 3)
    for z, p_ in zip(ys, v_):
        assert abs(TAB["revenue"][y][z] - TAB["expense"][y][z] - p_ - TAB["pretax"][y][z]) <= 1, (y, z)


for y, f in F.items():
    statement(f, y)
    text = " ".join(lines(f))
    assert not re.search(r"(?<!counter)(?<!counter-)(?<!counter- )cyclical", text, re.I), y       # only the regulators' "countercyclical capital buffer"
    assert not re.search(r"\$? ?\b(6\.41|6\.26|7\.22|7\.21|6\.17|6\.70)\b(?!%)[^|]{0,40}(per|EPS)|(per|EPS)[^|]{0,60}\$ ?(6\.41|6\.26|7\.22|7\.21|6\.17|6\.70)\b", text), (y, "an EPS without one-offs")
assert [TAB["eps"][y][y] for y in F] == [5.24, 6.40, 5.38, 6.32]
RC = "recast"                                                            # the FY2018 statements as the 8-K of 2019-05-02 prints them again
OLD18 = {m: dict(TAB[m][2018]) for m in TAB if 2018 in TAB[m]}
OLDR18 = {m: list(ROWS[m][2018]) for m in ROWS if 2018 in ROWS[m]}
statement(FO[RC], 2018)
NEW18 = {m: dict(TAB[m][2018]) for m in OLD18}
NEWR18 = {m: list(ROWS[m][2018]) for m in OLDR18}
assert [NEW18["eps"][z] for z in range(2014, 2019)] == [4.50, 4.45, 4.96, 5.19, 6.39] and [OLD18["eps"][z] for z in range(2014, 2019)] == [4.53, 4.47, 4.97, 5.24, 6.40]
assert all(NEW18[m] == OLD18[m] for m in ("fees", "mgmt", "trading", "finance", "nii", "shares"))
for a, b in ((2019, 2018), (2020, 2019)):                                # no later 10-K revises an earlier year of the three measures the rules use
    assert all(TAB[m][a][z] == TAB[m][b][z] for m in ("revenue", "eps", "pretax") for z in TAB[m][b] if z in TAB[m][a]), (a, b)
assert all(TAB[m][2017][z] == TAB[m][2016][z] for m in ("revenue", "eps", "pretax") for z in TAB[m][2016] if z in TAB[m][2017])
assert all(OLD18[m][z] == TAB[m][2017][z] for m in ("revenue", "eps", "pretax") for z in TAB[m][2017] if z in OLD18[m])

LEAD = {y: f"we provide a broad range of financial products and services to institutional investors worldwide, with ${a} trillion of {w} and ${b} trillion of AUM as of December 31, {y}."
        for y, a, w, b in ((2017, "33.12", "AUCA", "2.78"), (2018, "31.62", "AUC/A", "2.51"), (2019, "34.36", "AUC/A", "3.12"), (2020, "38.79", "AUC/A", "3.47"))}
FEE = {2017: "A 10% increase or decrease in worldwide equity valuations, on a weighted average basis, over the relevant periods for which our servicing and management fees are calculated, would result in a "
             "corresponding change in our total servicing and management fee revenues of approximately 3%"}
FEE.update({y: "A 10% increase or decrease in worldwide equity valuations, on a weighted average basis, over the relevant periods for which our servicing fees are calculated, would result in a corresponding change in "
               "our total servicing fee revenues, on average and over time, of approximately 3%" for y in (2018, 2019)})
FEE[2020] = ("A 10% increase or decrease in worldwide equity valuations, on a weighted average basis, over the relevant periods for which our management fees are calculated, would result in a corresponding change in "
             "our total management fee revenues, on average and over multiple quarters, of approximately 5%")
CMP = {2017: "We operate in a highly competitive environment and face global competition in all areas of our business."}
CMP.update({y: "We operate in a highly competitive environment in all areas of our business globally." for y in (2018, 2019, 2020)})
LST = "Our common stock is listed on the New York Stock Exchange under the ticker symbol STT."
for y, f in F.items():
    for x in (LEAD[y], FEE[y], CMP[y], LST):
        quote(f, x)
G0["LEAD"].update({y: "... " + x for y, x in LEAD.items()})
G0["FEE"].update({y: x + " ..." for y, x in FEE.items()})

# the live themes, each read on the 10-K in force (the USB encoding, 'theme_text')
CL = {2018: "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement", 2019: "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement",
      2020: "Customer's Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement"}
CLOUD_NOTE = {2017: "the FY2017 10-K does not name the cloud"}
assert not re.search(r"\bcloud\b", " ".join(lines(F[2017])), re.I)
for y, x in CL.items():
    CLOUD_NOTE[y] = f"the FY{y} 10-K names the cloud only in an accounting standard ('{quote(F[y], x)}')"
ALT = quote(F[2017], "an increase in alternative energy investments")
WEATHER = quote(F[2020], "Climate change may increase the frequency and severity of major weather events and could adversely affect our business operations.")
CHAIN = {2019: "financial institutions are investing significantly in evaluating new technologies, such as distributed ledger technology (“Blockchain\"), and developing potentially industry-changing new products, "
               "services and industry standards.",
         2020: "financial institutions are investing significantly in evaluating new technologies, such as distributed ledger technology (“Blockchain\"), and developing potentially industry-changing products, "
               "services and standards."}
THEMES = {}
for y, f in F.items():
    text = " ".join(lines(f))
    assert not re.search(r"e-commerce|electronic commerce|online retail|retailer|television|\bstreaming|cord-cutting|coal\b|decarbon|greenhouse|fossil|electric vehicle|cryptocurrenc|digital asset|digital currenc", text, re.I), y
    assert bool(re.search("climate change", text, re.I)) == (y == 2020) and re.search("Blockchain", text), y
    THEMES[y] = {"ECOMMERCE": f"the FY{y} 10-K names no electronic commerce, and no retailer among the company's risks: its business serves institutional investors",
                 "STREAMING": f"the FY{y} 10-K names neither streaming nor television",
                 "ENERGY_TRANSITION": (f"the FY2017 10-K names energy only as tax-advantaged investments of the company's own ('{ALT}')" if y == 2017 else
                                       f"the FY2020 10-K names climate change as weather and rules that could reach the company and its clients ('{WEATHER}'), not as a risk to energy reserves" if y == 2020 else
                                       f"the FY{y} 10-K names neither energy producers nor climate change among the company's risks")}
    if y >= 2018:
        THEMES[y]["EV"] = f"the FY{y} 10-K names no electric vehicle; vehicles stand only behind securities it holds"


def norm_text(y, recast=False):
    e = lambda z: TAB["eps"][G0["latest"]("eps", [z], PUB[y])][z]
    old = [z for z in sorted(COMPANY) if y - 9 <= z <= min(y, 2009)]
    new = [z for z in sorted(COMPANY) if max(y - 9, 2017) <= z <= y]
    one = lambda zs: ", ".join(f"FY{z % 100:02d} ${COMPANY[z][0]:.2f} (GAAP ${e(z):.2f})" for z in zs)
    t = "diluted EPS from continuing operations, each year from the latest filing that reports it, at the company's own figure where that leaves out one-off items alone: "
    t += "; ".join(([f"on its operating basis {one(old)}"] if old else []) + [("on its operating basis " if y == 2017 else "excluding notable items ") + one(new)])
    t += "; the 10-Ks print EPS at GAAP only, so these years keep the releases' figures"
    if y - 9 <= 2016:
        lo = max(y - 9, 2010)
        t += (f"; FY{lo % 100:02d}-FY16 are GAAP, because the operating basis of those years also left out the discount accretion on the former conduits' securities, a recurring item")
    if y >= 2018 and recast is not None:
        t += f"; FY{max(y - 9, 2014) % 100:02d}-FY18 GAAP figures and revenue are as revised for the change in accounting for tax credit investments" if recast or y > 2018 else ""
    return t


OB = "restructuring and acquisition costs and the one-time cost of the 2017 tax law"
N17 = "acquisition and restructuring costs, gains on businesses sold and the one-time cost of the 2017 tax law"
N18 = "repositioning, acquisition and legal costs and the cost of a business exit"
N19 = "repositioning, acquisition and legal costs, a gain on its own debt and the cost of redeeming preferred stock"
N20 = "repositioning and acquisition costs, a release of legal costs and the cost of redeeming preferred stock"
KNOWN = {2017: {2017: (6.41, "Q4 2017", OB)}, 2018: {2017: (6.26, "Q4 2018", N17), 2018: (7.22, "Q4 2018", N18)},
         2019: {2017: (6.26, "Q4 2018", N17), 2018: (7.21, "Q4 2019", N18), 2019: (6.17, "accrual20", N19)},
         2020: {2017: (6.26, "Q4 2018", N17), 2018: (7.21, "Q4 2019", N18), 2019: (6.17, "Q4 2020", N19), 2020: (6.70, "Q4 2020", N20)}}


def make(y, recast=False):
    for z in range(2017, 2021):
        COMPANY.pop(z, None)
    COMPANY.update(KNOWN[y])
    G0["CMP"] = CMP[y]
    v = G0["vintage"](y)
    v["normalization"] = norm_text(y, recast)
    for z in KNOWN[y]:
        e_, k_, what = KNOWN[y][z]
        g_ = TAB["eps"][G0["latest"]("eps", [z], PUB[y])][z]
        v["eps_company"][str(z)] = f"${e_:.2f} {'on the company' + chr(39) + 's operating basis, without' if y == 2017 else 'as the company prints it excluding notable items:'} {what} (GAAP ${g_:.2f})"
    pt, rv = TAB["pretax"][y][y], TAB["revenue"][y][y]
    v["prev_fy_op_margin_note"] = v["prev_fy_pretax_margin_note"] = f"FY{y % 100:02d} income before income taxes ${pt:,.0f}M / revenue ${rv:,.0f}M"
    ren = {"Net interest revenue": "Net interest income"}
    if y >= 2018:
        ren["Trading services"] = "Foreign exchange trading services"
    if y >= 2019:
        ren["Processing fees, gains and other"] = "Software and processing fees, gains and other"
    v["groups"] = [[ren.get(n, n), b, g_] for n, b, g_ in v["groups"]]
    v["cloud_note"], v["theme_text"] = CLOUD_NOTE[y], THEMES[y]
    if y in CHAIN:
        v["crypto_quote"] = quote(F[y], CHAIN[y])
    return v


def use18(tab, rows, key, date):
    for m in tab:
        TAB[m][2018], ROWS[m][2018] = dict(tab[m]), list(rows[m])
    S[2018], PUB[2018] = key, date


K18, P18 = S[2018], PUB[2018]
V = [make(2017)]
use18(OLD18, OLDR18, K18, P18)
V.append(make(2018))

# the Q1 2019 release prints 2015-2018 after the change in accounting (2014 is first printed again by the 8-K of 2019-05-02)
f = FTAB["Q1 2019"]
h_ = [i for i, x in enumerate(lines(f)) if re.search(r"\| 2015 \| 2016 \| 2017 \| 2018$", x)][0]
ANN = {}
for m, lab in (("revenue", "Total revenue"), ("expense", "Total expenses"), ("pretax", "Income before income tax expense"), ("tax", "Income tax expense"), ("eps", "Diluted earnings per common share"),
               ("shares", r"Average diluted common shares outstanding \(in thousands\)"), ("nii", "Net interest income")):
    r_, v_ = find(f, lab, h_, h_ + 25, 4)
    ANN[m] = dict(zip(range(2015, 2019), v_)), r_
MID, MIDR = copy.deepcopy(OLD18), copy.deepcopy(OLDR18)
for m, (got, r_) in ANN.items():
    k_ = 1000 if m == "shares" else 1
    for z, x in got.items():
        if z in MID[m]:
            assert abs(x / k_ - NEW18[m][z]) < 1e-9, (m, z)                 # the 8-K of 2019-05-02 confirms every figure
            MID[m][z] = x / k_
    MIDR[m] = [r_]
METHOD = quote(FO["method"], "Prior periods will be revised to reflect this change in accounting.")
RCQ = quote(FO["recast text"], "This change in accounting method has been applied retrospectively to all prior periods presented herein.")
for tab, rows, key, what in ((MID, MIDR, "Q1 2019", "2015-2018 as the Q1 2019 release prints them after the change in accounting for tax credit investments"),
                             (NEW18, NEWR18, RC, "2014-2018 as the 8-K of 2019-05-02 prints them after the change in accounting for tax credit investments")):
    use18(tab, rows, S[key], pub(key))
    v = make(2018, True)
    v["sources"] = [S[key], K18] + [x for x in v["sources"] if x not in (S[key], K18)]
    v["notices_from"] = P18                                              # the 10-K's notices stay in scope: this is no new annual report
    v["recast_note"] = what
    v["normalization"] = v["normalization"].replace("FY14-FY18 GAAP", "FY15-FY18 GAAP") if key == "Q1 2019" else v["normalization"]
    V.append(v)
V += [make(2019), make(2020)]
S["FY2018 10-K"] = K18
YV = [2017, 2018, 2018, 2018, 2019, 2020]
assert [v["published"] for v in V] == ["2018-02-26", "2019-02-22", "2019-04-23", "2019-05-02", "2020-02-21", "2021-02-19"]
assert [v["eps_normalized"][str(y)] for y, v in zip(YV, V)] == [6.41, 7.22, 7.22, 7.22, 6.17, 6.70]
assert [v["eps_normalized"]["2014"] for v in V] == [4.53, 4.53, 4.53, 4.50, 4.50, 4.50] and [v["eps_normalized"].get("2016") for v in V] == [4.97, 4.97, 4.96, 4.96, 4.96, 4.96]

# ── prints ──────────────────────────────────────────────────────────────────────
Q_END, PE, MON, back = G0["Q_END"], G0["PE"], G2["MON"], G2["back"]
split, columns, HEAD = G2["split"], G2["columns"], G2["HEAD"]
G2["SUF"] = r"(\(\d\)|\d)*"
G2["TLAB"].update(provision="Provision for (loan|credit) losses", tier1="Tier 1 capital ratio", aum=r"Assets under management \(in billions\)",
                  shares=r"Average diluted common shares outstanding \(in thousands\)")
TL17 = {**G2["TLAB"], "tier1": "Tier 1 risk-based capital|Tier 1 capital ratio", "aum": r"Assets? under management \(in trillions\)"}
TL18 = dict(G2["TLAB"])


def tables(f, q):
    G2["TLAB"].clear()
    G2["TLAB"].update(TL17 if q == "Q4 2017" else TL18)
    if q == "Q4 2017":
        G2["TLAB"]["tier1"] = "(Tier 1 risk-based capital|Tier 1 capital ratio)"
    d, rows, fy = G2["tables"](f)
    n = len(d["revenue"])
    for m, lab in (("eps", r"Diluted( earnings)? \|"), ("shares", r"Diluted \|")):        # the Q4 releases since 2019 print the years' EPS and shares in the statement alone
        if q.startswith("Q4") and m not in fy:
            for x in lines(f):
                if re.match(lab, x):
                    v = [G2["value"](c) for c in split(x)]
                    if v[:n] == list(d[m].values()) and len(v) == n + 5:
                        fy[m], rows[m] = v[n + 2:], x
                        break
    if q != "Q4 2017":
        d["aum"] = {k: x / 1000 for k, x in d["aum"].items()}            # billions from the Q1 2018 release on
    return d, rows, fy


def custody(f, cols, q):
    if q == "Q4 2017":
        return G2["custody"](f, cols)
    rr = [x for x in lines(f) if x.startswith("Total Assets Under Custody |")]
    assert len(rr) == 2, (f, rr)                                         # by product and by asset class, the same total
    v = [numbers("| " + c)[0] / 1000 for c in split(rr[0])[:len(cols)]]
    assert v == [numbers("| " + c)[0] / 1000 for c in split(rr[1])[:len(cols)]]
    CHECK.setdefault(f, []).append(rr[0])
    return dict(zip(cols, v)), rr[0]


NOTES = {
    "Q4 2017": ("as published, the one-time cost of the 2017 tax law and restructuring in", ["INCLUDES ONE-TIME NET COST OF $270 MILLION OR -$0.72 PER SHARE RELATED TO TAX REFORM"]),
    "Q1 2018": ("as published; the new revenue standard lifts revenue and expenses alike", ["The newly effective revenue recognition standard increased 1Q18 total fee revenue and total expenses by approximately $65 million each."]),
    "Q2 2018": ("as published; the new revenue standard lifts revenue and expenses alike, and expenses hold a repositioning charge",
                ["The newly effective revenue recognition standard increased 2Q18 total fee revenue and total expenses by approximately $70 million each.",
                 "2Q18 RESULTS INCLUDE A $77 MILLION, OR $0.17 PER SHARE, REPOSITIONING CHARGE RELATED TO ORGANIZATIONAL REALIGNMENT"]),
    "Q3 2018": ("as published; the new revenue standard lifts revenue and expenses alike", ["The newly effective revenue recognition standard increased 3Q18 total fee revenue and total expenses by $70 million each.",
                                                                                      "Prior year fee revenue included a $26 million gain related to the sale of an equity trading platform."]),
    "Q4 2018": ("the first quarter with the software company bought on October 1, 2018: growth rates carry it and the new revenue standard, and expenses hold repositioning, exit and legal costs, as published",
                ["CRD contributed $121 million to fee revenue", "The impact of the new revenue recognition standard contributed $67 million to fee revenue relative to 4Q17"]),
    "Q1 2019": ("growth rates carry the software company bought on October 1, 2018, as published; the earlier quarters are the release's own revised figures", ["In 1Q19, CRD contributed $95 million of revenue"]),
    "Q2 2019": ("growth rates carry the software company bought on October 1, 2018, as published", ["In 2Q19, CRD contributed $86 million of revenue."]),
    "Q3 2019": ("growth rates carry the software company bought on October 1, 2018, as published", ["On a consolidated basis, CRD contributed $81 million"]),
    "Q4 2019": ("as published, a repositioning charge and a gain on the company's own debt in", ["4Q19 repositioning charge of $110 million to further drive process automation, information technology optimization and organization "
                                                                                          "rationalization in 2020."]),
    "Q1 2020": ("as published, the first quarter of the pandemic", ["market valuations and client flows impacted servicing and management fees, offset by significant client activity, with heightened volatility levels driving strong "
                                                                "fee revenue growth in our foreign exchange trading services business"]),
    "Q2 2020": ("as published", ["Net interest income (NII) decreased (9)%, primarily due to the impact of lower market rates"]),
    "Q3 2020": ("as published", ["Though persistent low rates depressed n"]),
    "Q4 2020": ("as published, a repositioning charge in", ["$133 million of repositioning charges in 4Q20 expected to drive savings of approximately $150 million in 2021"]),
    "Q1 2021": ("as published; fees waived on money market funds lower management fees", ["higher money market fee waivers"]),
    "Q2 2021": ("as published, a gain on a business sold in; fees waived on money market funds lower management fees",
                ["$53 million in 2Q21, included in Other income, reflecting a gain on sale of a majority interest in our Wealth Manager Services business."]),
    "Q3 2021": ("as published; fees waived on money market funds lower management fees", ["partially offset by a previously reported idiosyncratic institutional client asset reallocation and money market fee waivers"]),
}
_r = " ".join(lines(FREL["Q3 2020"]))
NOTES["Q3 2020"][1][0] = re.search(r"Though persistent low rates depressed n[^.]*\.", _r).group(0)
EXN = {q: x for q, x in (("Q4 2018", 1.68), ("Q1 2019", 1.24), ("Q2 2019", 1.45), ("Q3 2019", 1.51), ("Q4 2019", 1.98), ("Q1 2020", 1.67), ("Q2 2020", 1.88), ("Q4 2020", 1.69), ("Q1 2021", 1.47),
                         ("Q2 2021", 1.97), ("Q3 2021", 2.00))}


def company_eps(f, y):
    """The company's own EPS for the year and the year before, from the release's reconciliation: (row, year, year before)."""
    lab = "Diluted earnings per common share, operating-basis" if y == 2017 else "Diluted earnings per share, excluding notable items"
    x = [x for x in lines(f) if x.startswith(lab + " |")]
    assert len(x) == 1, (f, x)
    v = [float(c.replace("$", "")) for c in split(x[0]) if re.fullmatch(r"\$?\d*\.\d\d", c)]
    CHECK.setdefault(f, []).append(x[0])
    return x[0], v[-1], v[-2]


def full_year(q, rows, fy, f, src, what):
    y = int(q[3:])
    got = {m: v[:2][::-1] for m, v in fy.items()}
    (rev1, rev0), pt, tax = got["revenue"], got["pretax"][0], got["tax"][0]
    lab, g_, m_ = f"FY{y % 100:02d}", got["eps"][0], r2(got["pretax"][0] / got["revenue"][0] * 100)
    r_, e_, e0 = company_eps(f, y)
    mnote = f"{lab} income before income taxes ${pt:,.0f}M / revenue ${rev1:,.0f}M ({src})"
    basis_ = f"on the company's operating basis, without {what}" if y == 2017 else f"as the company prints it excluding notable items: {what}"
    a = dict(fy=y, fy_label=lab, eps_normalized=e_, eps_gaap=g_, revenue_usd_b=round(rev1 / 1000, 3), diluted_shares_m=round(got["shares"][0] / 1000, 3),
             normalization_note=f"{lab} ${e_:.2f} {basis_} (GAAP ${g_:.2f}; {src})", op_margin=m_, op_margin_note=mnote, pretax_margin=m_, pretax_margin_note=mnote, sales_growth=r1(pct(rev0, rev1)),
             tax_rate=round(tax / pt, 4), tax_note=f"{lab} income taxes ${tax:,.0f}M on pre-tax ${pt:,.0f}M", rows=[rows[k] for k in ("revenue", "expense", "pretax", "tax", "shares", "eps")] + [r_])
    return a, got, e0


ALLT, prints = {}, []
for q in REL:
    f, t, qn, fy_ = FREL[q], FTAB[q], int(q[1]), int(q[3:])
    d, rows, fyv = tables(t, q)
    cu, rows["custody"] = custody(t, list(d["revenue"]), q)
    ALLT[q] = d, cu, rows
    raw = G2["raw_of"](d, cu, q)
    ve = d["eps"][q], d["eps"][back(q, 4)]
    if q in FQ:                                                          # the 10-Q's own statement of income matches the release: no quarter is restated by it
        g = FQ[q]
        for lab, want in (("Servicing fees", [raw["fees_m"], raw["fees_m_prior"]]), ("Total revenue", [raw["revenue_m"], raw["revenue_m_prior"]]),
                          ("Total expenses", [raw["expense_m"], raw["expense_m_prior"]]), ("Diluted", list(ve))):
            assert any(re.match(lab + r"(\(\d\))*( \||$)", x) and "|" in x and numbers(x.split("|", 1)[1])[:2] == want for x in lines(g)), (q, lab, want)
    p_ = pub(q)
    quote(f, f"{MON[qn]} {int(p_[8:])}, {p_[:4]}")
    issued = f"{MON[qn][:3]} {int(p_[8:])}"
    assert "before the open" in SRC[S[q]]["filed"] or q == "Q4 2018" and "during market hours" in SRC[S[q]]["filed"], q
    for x in rows.values():
        CHECK.setdefault(t, []).append(x)
    p = dict(quarter=q, fy=fy_, q=qn, published=p_, source=S[q], raw=raw, **derived(raw), eps_q=ve[0], eps_q_prior=ve[1], diluted_shares_m=round(d["shares"][q] / 1000, 3), rows=rows,
             release=issued, period_end=f"{fy_}-{PE[qn]}", release_time=f"dated {issued}, {fy_ + (1 if qn == 4 else 0)}; filed with the 8-K {SRC[S[q]]['filed']}")
    p.update(G0["notes"](p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy_ + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(f, x)
    p["note"] = note + " (" + " ".join(f"'{x}'" for x in qs) + ")"
    if q in EXN:
        r_ = [x for x in lines(t) if x.startswith("Diluted earnings per share, excluding notable items |")][0]
        assert f"{EXN[q]:.2f}" in r_ and re.search(rf"\${EXN[q]:.2f}( PER SHARE)?\s*EXCLUDING NOTABLE ITEMS|EPS \${EXN[q]:.2f}\s*EXCLUDING NOTABLE ITEMS|\| {EXN[q]:.2f}", " ".join(lines(f)) + r_), q
        CHECK.setdefault(t, []).append(r_)
        p["note"] += f"; the company's EPS excluding notable items is ${EXN[q]:.2f}"
    if qn == 4:
        what = {2017: OB, 2018: N18, 2019: N19, 2020: N20}[fy_]
        p["fy_actual"], got, e0 = full_year(q, rows, fyv, t, f"{q} release", what)
        a = p["fy_actual"]
        if q == "Q4 2018":                                               # the release prints 2017 excluding notable items, gains on businesses sold among them
            assert e0 == 6.26
            a["revised"] = {"2017": dict(eps_normalized=e0, revenue_usd_b=round(got["revenue"][1] / 1000, 3))}
            a["revised_note"] = f"FY17 ${e0:.2f} (before: $6.41) as this release prints it excluding notable items: {N17}"
        if q == "Q4 2019":
            assert e0 == 7.21
            a["revised"] = {"2018": dict(eps_normalized=e0, revenue_usd_b=round(got["revenue"][1] / 1000, 3))}
            a["revised_note"] = f"FY18 ${e0:.2f} (before: $7.22) as this release prints it excluding notable items, after the change in accounting for tax credit investments"
            g = FO["accrual20"]                                          # the 8-K of 2020-02-20 prints the quarter and the year again with $140 million more of legal accrual
            d2, rows2, fy2 = tables(g, q)
            cu2, rows2["custody"] = custody(g, list(d2["revenue"]), q)
            raw2 = G2["raw_of"](d2, cu2, q)
            assert raw2["expense_m"] == raw["expense_m"] + 140 and raw2["revenue_m"] == raw["revenue_m"] and raw2["fees_m"] == raw["fees_m"]
            for x in rows2.values():
                CHECK.setdefault(g, []).append(x)
            rs = dict(published=pub("accrual20"), source=S["accrual20"], raw=raw2, **derived(raw2), eps_q=d2["eps"][q], eps_q_prior=d2["eps"][back(q, 4)], rows=rows2)
            rs.update(G0["notes"]({**p, **rs}))
            t1 = quote(FO["accrual20 text"], "an increase of $140 million to the fourth-quarter 2019 legal accrual associated with the invoicing matter first reported in December 2015")
            rs["note"] = f"as the 8-K of 2020-02-20 prints the quarter, with '{t1}'; the company's EPS excluding notable items is unchanged at $1.98"
            rs["fy_actual"], _, e2 = full_year(q, rows2, fy2, g, "8-K of 2020-02-20", what)
            rs["fy_actual"].update(revised=a["revised"], revised_note=a["revised_note"])
            assert (a["eps_gaap"], rs["fy_actual"]["eps_gaap"], rs["eps_q"], a["eps_normalized"], rs["fy_actual"]["eps_normalized"], e2) == (5.75, 5.38, 1.35, 6.17, 6.17, 7.21)
            p["restated"] = [rs]
        if q == "Q4 2020":
            assert e0 == 6.17
        a, v = (p["restated"][0] if q == "Q4 2019" else p)["fy_actual"], V[{2017: 0, 2018: 1, 2019: 4, 2020: 5}[fy_]]          # the 10-K that follows confirms the figures
        same = [(k, a[k], w) for k, w in (("eps_normalized", v["eps_normalized"][str(fy_)]), ("revenue_usd_b", v["revenue_usd_b"][str(fy_)]), ("diluted_shares_m", v["diluted_shares_m"][str(fy_)]),
                                          ("pretax_margin", v["prev_fy_pretax_margin"]), ("tax_rate", v["tax_rate"])) if a[k] != w]
        if same:
            print("10-K differs from the release:", q, same)
    prints.append(p)

# the 8-K of 2019-05-02 prints the quarters of 2017 and 2018 again: Q4 2018 is read on later dates as the quarter before the latest
f = FO[RC]
h_ = [i for i, x in enumerate(lines(f)) if re.search(r"\| 4Q18 \| 3Q18 \| 2Q18 \| 1Q18 \| 4Q17 \| 3Q17 \| 2Q17 \| 1Q17$", x)][0]
QR, qrows = {}, {}
for m, lab in (("revenue_m", "Total revenue"), ("expense_m", "Total expenses"), ("pretax_m", "Income before income tax expense"), ("provision_m", "Provision for loan losses"), ("eps", "Diluted")):
    qrows[m], QR[m] = find(f, lab, h_, h_ + 24, 8)
i = [p["quarter"] for p in prints].index("Q4 2018")
raw2 = dict(prints[i]["raw"], revenue_m=QR["revenue_m"][0], revenue_m_prior=QR["revenue_m"][4], revenue_prev_q_m=QR["revenue_m"][1])
for m in ("expense_m", "pretax_m", "provision_m"):
    raw2[m], raw2[m + "_prior"] = QR[m][0], QR[m][4]
assert raw2["revenue_m"] == ALLT["Q1 2019"][0]["revenue"]["Q4 2018"] and raw2["expense_m"] == ALLT["Q1 2019"][0]["expense"]["Q4 2018"]
rs = dict(published=pub(RC), source=S[RC], raw=raw2, **derived(raw2), eps_q=QR["eps"][0], eps_q_prior=QR["eps"][4], rows=qrows)
rs.update(G0["notes"]({**prints[i], **rs}))
rs["note"] = f"as the 8-K of 2019-05-02 prints the quarter: '{RCQ}'"
prints[i]["restated"] = [rs]
SEEN = {}
for q, (d, cu, _) in ALLT.items():
    for m in ("revenue", "expense", "fees", "mgmt", "eps"):
        for z, x in d[m].items():
            if (m, z) in SEEN and SEEN[m, z][-1][1] != x:
                SEEN[m, z].append((q, x))
            SEEN.setdefault((m, z), [(q, x)])
REVISIONS = {k: v for k, v in SEEN.items() if len(v) > 1}

# ── outlooks: no goal for total revenue or EPS of the current year in any filing ─────────────────────────────────────────────
G = []


def guide(key, fy, text, quotes, f, **kw):
    for x in quotes:
        quote(f, x)
    G.append(dict(published=pub(key), source=S[key], fy=fy, text=text, quotes=quotes, **kw))


COMP = "components of revenue, no goal for the total, so no guide is derived"
O18 = ["Fee revenue growth (ex gain on sales) A : • 4 - 5% • 7 - 8%", "NII: • 9 - 12% • 10 - 13%"]
guide("Q4 2017", 2018, f"fee revenue growth of 7-8% and net interest income up 10-13% at GAAP: {COMP} (slides of the Q4 2017 release)", O18, FDECK["Q4 2017"], components=True)
guide("feb18", 2018, f"fee revenue growth of 7-8% and net interest income up 10-13% at GAAP: {COMP} (slides of 2018-02-13)", O18, FO["feb18"], components=True)
guide("Q2 2018", 2018, f"'reconfirming our full year outlook', which is fee revenue growth of 7-8% and net interest income up 10-13%: {COMP} (slides of the Q2 2018 release)", ["reconfirming our full year outlook"],
      FDECK["Q2 2018"], components=True)
LT = "goals for later years, no goal for the current one"
T3 = "Financial targets to be met within a three-year time horizon ending 2021."
LONG = lambda f: [quote(f, x) for x in ("4–5% with CRD", "EPS growth 10–15%")]
guide("Q4 2018", 2019, f"an expense target for 2019, and medium-term targets for revenue and EPS growth ('{T3}'): {LT} (slides of the Q4 2018 release)", [T3], FDECK["Q4 2018"])
for q in ("Q1 2019", "Q2 2019"):
    LONG(FDECK[q])
    guide(q, 2019, f"medium-term targets of revenue growth of 4-5% and EPS growth of 10-15% a year ('{T3}'): {LT} (slides of the {q} release)", [T3], FDECK[q])
guide("Q3 2019", 2019, f"for the fourth quarter 'Expect fee revenue to be up 1-2% sequentially' and 'Expect NII to be down (3)-(5)% sequentially' without the third quarter's episodic benefits: {COMP} (slides of the Q3 2019 release)",
      ["Expect fee revenue to be up 1-2% sequentially", "Expect NII to be down (3)-(5)% sequentially"], FDECK["Q3 2019"], components=True)
guide("Q4 2019", 2020, f"'Fee revenue: Up 1-3% YoY' and 'NII: Down (5-7)% YoY': {COMP} (slides of the Q4 2019 release)", ["Fee revenue: Up 1-3% YoY", "NII: Down (5-7)% YoY"], FDECK["Q4 2019"], components=True)
guide("Q4 2020", 2021, f"fee revenue 'Flat to up 2% YoY' and net interest income 'Down (14-17)%': {COMP} (slides of the Q4 2020 release)", ["Flat to up 2% YoY", "Down (14-17)%"], FDECK["Q4 2020"], components=True)
G.sort(key=lambda g: g["published"])
for q in REL:                                                            # no release or deck gives a figure for the current year's total revenue or EPS
    for f in (FREL[q], FDECK[q]):
        for x in re.findall(r"[^.•]{0,80}(?:expect|outlook|guidance|target)[^.•]{0,60}(?:total revenue|EPS|earnings per share)[^.•]{0,80}", " ".join(lines(f)), re.I):
            if re.search(r"\d ?%|\$\d", x) and not re.search(r"medium|three-year|accretion|EPS accretive", x, re.I):
                print("look at:", q, x[:220])

BQ = quote(FDECK["Q4 2017"], "Financial performance reported on a GAAP-basis beginning in 1Q18, with identified exceptions")
NQ18 = quote(FREL["Q4 2018"], "Results excluding notable items are a non-GAAP presentation.")
basis = [dict(published=pub("Q4 2017"), source=S["Q4 2017"], fy=2018, quote=BQ, text="the Q4 2017 release prints FY17 on the operating basis that keeps the discount accretion in, and announces results at GAAP from the "
              "first quarter of 2018, with notable items named each quarter"),
         dict(published=pub("Q4 2018"), source=S["Q4 2018"], fy=2019, quote=NQ18, text="the company reports at GAAP and prints a year's EPS excluding notable items once the year is over")]

# ── dividends, tier 1 ratios, capital actions, notices (text) ─────────────────────────────────────
RATE = {**{q: .42 for q in ("Q4 2017", "Q1 2018", "Q2 2018")}, **{q: .47 for q in ("Q3 2018", "Q4 2018", "Q1 2019", "Q2 2019")}, **{q: .52 for q in ("Q3 2019", "Q4 2019", "Q1 2020", "Q2 2020", "Q3 2020", "Q4 2020", "Q1 2021",
        "Q2 2021")}, "Q3 2021": .57}
for q in REL:
    assert ALLT[q][0]["dividend"][q] == RATE[q], (q, ALLT[q][0]["dividend"])
D47 = quote(FREL["Q2 2018"], "on July 19, 2018, declared a 3Q18 dividend of $0.47 per share")
D52 = quote(FREL["Q3 2019"], "Declared 3Q19 quarterly common share dividend of $0.52 per share")
D57 = quote(FREL["Q2 2021"], "In July 2021, State Street announced a 10% increase to 3Q21 quarterly common stock dividend to $0.57 per share")
div = lambda k, x, how, **kw: dict(published=pub(k), quarterly=x, source=S[k], note=f"${x:.2f} a quarter ({how})", **kw)
dividends = [div("Q2 2018", .47, f"Q2 2018 release: '{D47}'"), div("Q3 2019", .52, f"Q3 2019 release: '{D52}'", row=ALLT["Q3 2019"][2]["dividend"]), div("Q2 2021", .57, f"Q2 2021 release: '{D57}'")]
tier1 = []
for q in REL:
    d, _, rows = ALLT[q]
    tier1.append(dict(published=pub(q), source=S[q], ratio=d["tier1"][q], as_of=f"{Q_END[int(q[1])]} {PE[int(q[1])][3:]}, {q[3:]}", row=rows["tier1"]))
for y, f in F.items():
    r_, v_ = find(f, "Tier 1 capital ratio", 0, len(lines(f)), 5)
    s_ = K18 if y == 2018 else S[y]
    tier1.append(dict(published=SRC[s_]["published"], source=s_, ratio=v_[0], as_of=f"December 31, {y}", row=r_))
tier1.sort(key=lambda x: x["published"])

CQ = {"ccar18": ["a new common stock purchase program authorizing the purchase of up to $1.2 billion of its common stock."],
      "Q2 2018": ["do not anticipate repurchasing any common stock for the remainder of the year."],
      "shares18": ["issued and sold 13,244,271 shares of its common stock"], "prefh": ["issued and sold 500,000 depositary shares"],
      "Q4 2018": ["The Company intends to resume common stock repurchases in January and intends to repurchase up to $600 million"],
      "ccar19": ["a new common stock purchase program, authorizing the purchase of up to $2.0 billion of its common stock that was included in the capital plan.",
                 "The program will be effective July 1, 2019 and extend through June 30, 2020."],
      "redeeme": ["it will redeem all 7,500 of its outstanding shares of non-cumulative perpetual preferred stock, Series E"],
      "Q4 2019": ["Returned $686 million to shareholders in 4Q19, consisting of $500 million in common share repurchases and approximately $186 million in common share dividends."],
      "redeemc": ["all 5,000 of its outstanding shares of its non-cumulative perpetual preferred stock, Series C"],
      "Q1 2020": ["In March 2020, State Street suspended its common stock purchase program as part of the decision by all Financial Services Forum members to suspend repurchases in light of the COVID-19 pandemic."],
      "Q3 2020": ["Consistent with the restrictions imposed on large banks by the Federal Reserve, we made no common share repurchases in 3Q20."],
      "redeemf": ["it will redeem 5,000 of the 7,500 outstanding shares of its non-cumulative perpetual preferred stock, Series F"],
      "Q4 2020": ["In January 2021, State Street's Board authorized common share repurchases up to $475 million"],
      "Q2 2021": ["a common stock repurchase program of up to $3 billion through year end 2022"],
      "deal21": ["the suspension of common share repurchases before resuming in the second quarter of 2022"],
      "shares21": ["State Street agreed to issue and sell 21,724,217 shares of its common stock", "The public offering price of the Shares is $87.60 per share"]}
where = lambda k: f"(FY{k} 10-K, risk factors and legal proceedings)" if k in F else f"({k} release)" if k in FREL else f"(8-K, {pub(k)})"
capital = []
for k, qs in CQ.items():
    for x in qs:
        quote(FO.get(k) or FREL[k], x)
    capital.append(dict(published=pub(k), source=S[k], text=" ".join(f"'{x}'" for x in qs) + " " + where(k)))
capital.sort(key=lambda x: x["published"])
INV = "We are subject to various legal proceedings relating to the manner in which we have invoiced certain expenses, and the outcome of such proceedings could materially adversely affect our results of operations"
NQ = {2017: [INV], "Q2 2018": ["2Q18 RESULTS INCLUDE A $77 MILLION, OR $0.17 PER SHARE, REPOSITIONING CHARGE RELATED TO ORGANIZATIONAL REALIGNMENT"],
      "crd": ["State Street will purchase Charles River Development in an all cash transaction for $2.6 billion.", "is expected to be completed in the fourth quarter of 2018."],
      "closed": ["On October 1, 2018, State Street Corporation completed its acquisition of Charles River Systems, Inc. (Charles River Development), a provider of investment management front-office tools and solutions."],
      "Q4 2018": ["State Street expects to realize $350 million in underlying expense savings in 2019."],
      2018: [INV], "method": [METHOD], "Q4 2019": ["4Q19 repositioning charge of $110 million to further drive process automation, information technology optimization and organization rationalization in 2020."],
      "accrual20": ["In late January 2020, the Department of Justice outlined a framework for a possible resolution of their review of this matter"],
      "covid": ["The COVID-19 Pandemic Creates Significant Risks and Uncertainties for Our Business."],
      "Q4 2020": ["$133 million of repositioning charges in 4Q20 expected to drive savings of approximately $150 million in 2021"],
      2019: [INV], 2020: [INV, "The COVID-19 Pandemic Continues to Create Significant Risks and Uncertainties for Our Business."], "Q1 2021": ["higher money market fee waivers"],
      "dpa": ["entering into a Deferred Prosecution Agreement (the “DPA”) and paying $115 million in penalty.", "The term of the DPA is two years from date of entry"],
      "deal21": ["they have entered into a definitive agreement for State Street to acquire BBH’s Investor Services business, including its custody, accounting, fund administration, global markets and technology "
                 "services, for $3.5 billion in cash.", "The parties are targeting year-end 2021 to complete the acquisition, subject to regulatory approvals and customary closing conditions."]}
notices = []
for k, qs in NQ.items():
    path = FO["accrual20 text"] if k == "accrual20" else FO.get(k) or FREL.get(k) or F[k]
    for x in qs:
        quote(path, x)
    s_ = K18 if k == 2018 else S[k]
    notices.append(dict(published=SRC[s_]["published"], source=s_, text=" ".join(f"'{x}'" for x in qs) + " " + where(k)) if k != 2018 else
                   dict(published=P18, source=K18, text=" ".join(f"'{x}'" for x in qs) + " (FY2018 10-K, risk factors and legal proceedings)"))
notices.sort(key=lambda x: x["published"])

# ── the priced share against the prices the releases and annual reports print (asserted) ─────────
n_ok, odd = G0["n_ok"], G0["odd"]
for k in n_ok:
    n_ok[k] = 0
odd.clear()
for y, f in F.items():
    r_, v_ = find(f, r"Closing market price \(at year end\)", 0, len(lines(f)), 5)
    for k_, w in enumerate(v_):
        G0["match"](f"FY{y} 10-K", y - k_, 4, "close", w)
for q in REL:
    for z, w in ALLT[q][0]["close"].items():
        G0["match"](f"{q} release", int(z[3:]), int(z[1]), "close", w)
assert not odd, odd

# ── the sheet: every earlier fact unchanged, this range's appended ─────────────────────────────────
facts = dict(base)
facts["_doc"] = base["_doc"].replace("and gen_stt_2014.py (2014-2017) from", "gen_stt_2014.py (2014-2017) and gen_stt_2018.py (2018-2021) from").replace("(2010-2013) gen", "(2010-2013), gen")
assert facts["_doc"] != base["_doc"]
facts["sources"] = SRC
for k, add in (("history_vintages", V), ("prints", prints), ("guides", G), ("dividends", dividends), ("tier1", tier1), ("capital", capital), ("notices", notices), ("operating_basis", basis)):
    assert all(x["published"] > "2017-12-31" for x in add) and [x["published"] for x in add] == sorted(x["published"] for x in add), k
    facts[k] = base[k] + add
facts["price_basis_2018"] = f"{sum(n_ok.values())} printed closing prices of 2013-2021 match Yahoo's series within two cents: every one."
new = json.loads(json.dumps(facts, ensure_ascii=False))
for k, v in base.items():                                                # asserted: 2008-2017 is a prefix of the new sheet
    if k == "_doc":
        continue
    assert (new[k][:len(v)] == v) if isinstance(v, list) else ({x: new[k][x] for x in v} == v) if isinstance(v, dict) else new[k] == v, k
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(E.checklist or os.path.join(os.path.abspath(E.filings), "checklist_stt_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(OUT, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings; printed prices matched", n_ok, "not matched", odd)
print("revised by a later release:", REVISIONS)
for v in V:
    print(v["fy_label"], v["published"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
    print("   ", v["normalization"])
for p in prints:
    for x in [p] + p.get("restated", []):
        print(p["quarter"], x["published"], *(x[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")),
              p["diluted_shares_m"], {k: v for k, v in x.get("fy_actual", {}).items() if k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "tax_rate", "sales_growth", "revised", "pretax_margin")})
for g in G:
    print(g["published"], g["fy"], g["text"][:150])
for x in dividends + capital + notices:
    print(x["published"], x.get("quarterly"), x.get("text", "")[:170])
print([(t["published"], t["ratio"]) for t in tier1])
for s_ in NEW:
    print(s_, SRC[s_]["published"], SRC[s_]["filed"], SRC[s_]["title"][24:])
