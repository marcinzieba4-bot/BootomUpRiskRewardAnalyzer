#!/usr/bin/env python3
"""Extend retro/facts/STT.json to 2014-2017 from State Street Corporation's own filings (edgar.py's converted rows).

gen_stt_2010.py runs first (and gen_stt.py inside it), into a temporary file: every fact of 2008-2013 is asserted unchanged, and their readers
are used here. Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is asserted
present in its own filing, and a verbatim checklist of this range's strings is written. Only filings accepted on or before 2017-12-31 are read.
Run (after the downloads of the two earlier generators):

    edgar.py fetch 93751 <dir>/stt --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/stt/gen_stt_2014.py --filings <dir> [--out retro/facts/STT.json] [--checklist <dir>/checklist_stt_2014.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_stt_2014.json
"""
import argparse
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
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_stt_2014.json)")
C = _ap.parse_args()
OUT = C.out or os.path.join(REPO, "retro", "facts", "STT.json")

# ── 2008-2013, by their own generators ───────────────────────────────────────────
tmp = tempfile.mkdtemp()
base_path = os.path.join(HERE, "gen_stt_2010.py")
G1 = {"__name__": "gen_stt_2010", "__file__": base_path}
sys.argv = [base_path, "--filings", C.filings, "--out", os.path.join(tmp, "STT.json"), "--checklist", os.path.join(tmp, "c.json")]
_real, sys.stdout = sys.stdout, open(os.devnull, "w")
exec(compile(open(base_path, encoding="utf-8").read(), base_path, "exec"), G1)
sys.stdout = _real
base = json.load(open(os.path.join(tmp, "STT.json"), encoding="utf-8"))
G0 = G1["G0"]
G0["CUT"] = "2017-12-31"
G0["CHECK"].clear()
lines, numbers, quote, first, doc, source, derived = (G0[k] for k in ("lines", "numbers", "quote", "first", "doc", "source", "derived"))
SRC, S, CHECK, TAB, ROWS, PUB, r1, r2, pct = (G0[k] for k in ("SRC", "S", "CHECK", "TAB", "ROWS", "PUB", "r1", "r2", "pct"))
COMPANY = G0["COMPANY"]
SSC = "State Street Corporation"

# ── filings ─────────────────────────────────────────────────────────────────────
A = lambda n: "0000093751-" + n
K = {2013: (A("14-000040"), "10-K__"), 2014: (A("15-000042"), "10-K__"), 2015: (A("16-000446"), "10-K__"), 2016: (A("17-000249"), "10-K__")}
F = {y: doc(*K[y]) for y in K}
REL = {"Q4 2013": A("14-000003"), "Q1 2014": A("14-000077"), "Q2 2014": A("14-000132"), "Q3 2014": A("14-000152"), "Q4 2014": A("15-000002"), "Q1 2015": A("15-000101"),
       "Q2 2015": A("15-000176"), "Q3 2015": A("15-000217"), "Q4 2015": A("16-000271"), "Q1 2016": A("16-000577"), "Q2 2016": A("16-000645"), "Q3 2016": A("16-000694"),
       "Q4 2016": A("17-000018"), "Q1 2017": A("17-000333"), "Q2 2017": A("17-000426"), "Q3 2017": A("17-000471")}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FTAB = {q: doc(a, "EX-99.2__") for q, a in REL.items()}
FDECK = {q: doc(REL[q], "EX-99.3__") for q in REL}
TENQ = {"Q1 2014": A("14-000086"), "Q2 2014": A("14-000137"), "Q3 2014": A("14-000165"), "Q1 2015": A("15-000110"), "Q2 2015": A("15-000183"), "Q3 2015": A("15-000225"),
        "Q1 2016": A("16-000581"), "Q2 2016": A("16-000653"), "Q3 2016": A("16-000697"), "Q1 2017": A("17-000338"), "Q2 2017": A("17-000435"), "Q3 2017": A("17-000473")}
FQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
OTH = {"day14": (A("14-000070"), "EX-99.1__"), "prefd": ("0001193125-14-081718", "8-K__"), "may14": (A("14-000123"), "EX-99.1__"), "sep14": (A("14-000146"), "EX-99.1__"),
       "prefe": ("0001193125-14-424354", "8-K__"), "accrual": (A("15-000040"), "EX-99.2__"), "ccar15": (A("15-000091"), "8-K__"),
       "preff": ("0001193125-15-196645", "8-K__"), "wells15": (A("15-000165"), "8-K__"), "invoice": (A("15-000248"), "8-K__"), "ohio": (A("16-000266"), "8-K__"),
       "geam": (A("16-000568"), "8-K__"), "prefg": ("0001193125-16-536969", "8-K__"), "ccar16": (A("16-000633"), "EX-99.1__"), "doj": (A("17-000008"), "8-K__"),
       "dst": (A("17-000326"), "8-K__"), "ccar17": (A("17-000412"), "EX-99.1__")}
FO = {k: doc(a, p) for k, (a, p) in OTH.items()}
FO["accrual text"] = doc(OTH["accrual"][0], "EX-99.1__")

QS = "statement of income, assets under custody, diluted EPS"
WHAT = {"Q4 2013": "; FY2013 actuals; the 2014 goal for revenue growth (exhibit 99.3)", "Q1 2014": "; a share purchase programme; severance costs", "Q3 2014": "; the 2014 goal for revenue growth (exhibit 99.3)",
        "Q4 2014": "; FY2014 actuals; the 2015 outlook for fee revenue", "Q2 2015": "; the dividend of $.34", "Q3 2015": "; the 2015 outlook in words; staff reductions",
        "Q4 2015": "; FY2015 actuals; 2014 and the quarters of 2015 revised", "Q2 2016": "; the 2016 outlook in words; an acquisition closed", "Q3 2016": "; the dividend of $.38; the 2016 outlook in words",
        "Q4 2016": "; FY2016 actuals; the 2017 outlook for fee revenue and net interest revenue", "Q1 2017": "; the operating basis changed; the 2017 outlook",
        "Q2 2017": "; the dividend of $.42 (exhibit 99.3); the 2017 outlook", "Q3 2017": "; the 2017 outlook"}
items = [(REL[q], FREL[q], q, f"{SSC} {q} earnings release (8-K exhibits 99.1 to 99.3)", f"{q} {QS}{WHAT.get(q, '')}") for q in REL]
KWHAT = {2013: "the statement of income (2011-2013): the FY13 history vintage", 2014: "the statement of income (2012-2014): the FY14 history vintage",
         2015: "the statement of income (2013-2015) and the selected data (2011-2015), revised: the FY15 history vintage", 2016: "the statement of income (2014-2016): the FY16 history vintage"}
items += [(K[y][0], F[y], y, f"{SSC} FY{y} 10-K (annual report)", KWHAT[y] + "; the price table; the risk factors, the listing") for y in K]
OT = {"day14": ("8-K of 2014-02-27 (exhibit 99.1): investor day slides", "the 2014 goal for revenue growth"), "prefd": ("8-K (Item 8.01): preferred stock sold", "30,000,000 depositary shares at $25"),
      "may14": ("8-K of 2014-05-28 (exhibit 99.1): conference slides", "the dividend of $.30; the 2014 goal for revenue growth"), "sep14": ("8-K of 2014-09-09 (exhibit 99.1): conference slides", "the 2014 goal for revenue growth"),
      "prefe": ("8-K (Item 8.01): preferred stock sold", "30,000,000 depositary shares at $25"),
      "accrual": ("8-K of 2015-02-20 (exhibits 99.1 and 99.2): the fourth-quarter 2014 legal accrual increased", "Q4 2014 and FY2014 after a further $65 million of legal accrual"),
      "ccar15": ("8-K (Item 8.01): the 2015 capital plan", "a share purchase programme"), "preff": ("8-K (Item 8.01): preferred stock sold", "750,000 depositary shares at $1,000"),
      "wells15": ("8-K (Item 8.01): a notice from the SEC staff", "the notice on the solicitation of public retirement plans"),
      "invoice": ("8-K (Item 7.01): a review of expenses invoiced to clients", "the first public estimate of the amounts incorrectly invoiced"),
      "ohio": ("8-K (Item 7.01): a settlement with the SEC", "$12 million over the solicitation of public retirement plans"), "geam": ("8-K (Item 8.01): an agreement to buy an asset manager", "the price of $435 million"),
      "prefg": ("8-K (Item 8.01): preferred stock sold", "20,000,000 depositary shares at $25"), "ccar16": ("8-K of 2016-06-29 (exhibit 99.1): the 2016 capital plan", "a share purchase programme"),
      "doj": ("8-K (Items 1.01 and 8.01): a settlement with the Department of Justice", "the deferred prosecution agreement and the penalty"),
      "dst": ("8-K (Item 7.01): interests in two joint ventures sold", "the terms and the expected gain"), "ccar17": ("8-K of 2017-06-28 (exhibit 99.1): the 2017 capital plan", "a share purchase programme")}
items += [(OTH[k][0], FO[k], k, f"{SSC} {t}", s_) for k, (t, s_) in OT.items()]
items.sort(key=lambda x: (G0["FILINGS"][x[0]][1][1], str(x[2])))
n0 = len(base["sources"])
for i, (acc, path, key, title, sup) in enumerate(items, start=n0 + 1):
    S[key] = source(i, acc, path, title, sup)
    if key in K:
        PUB[key] = SRC[S[key]]["published"]
NEW = [f"STT{i}" for i in range(n0 + 1, n0 + 1 + len(items))]
assert [SRC[x]["published"] for x in NEW] == sorted(SRC[x]["published"] for x in NEW) and SRC[NEW[0]]["published"] > "2013-12-31"

# ── history vintages: the 10-Ks' statements of income (three years) and selected data (five years) ─────────────────────────
MARK = r"(\(\d\))*"                                                      # footnote marks after a label
LAB = {"revenue": "Total revenue", "expense": "Total expenses", "pretax": "Income before income tax expense( and extraordinary loss)?", "tax": r"Income tax expense( \(benefit\))?",
       "eps": "Diluted", "fees": "Servicing fees", "mgmt": "Management fees", "trading": "Total trading services", "finance": "Securities finance", "nii": "Net interest revenue"}


def find(f, label, a, b, n):
    """The first row in [a, b) with that label and at least n figures."""
    for i in range(a, b):
        m = re.match(label + MARK + r" \|", lines(f)[i])
        v = numbers(lines(f)[i][m.end():]) if m else []
        if len(v) >= n:
            CHECK.setdefault(f, []).append(lines(f)[i])
            return lines(f)[i], v[:n]
    raise AssertionError((f, label, a, b))


for y, f in F.items():
    ys, ys5 = [y, y - 1, y - 2], list(range(y, y - 5, -1))
    sel = first(f, r"^Total revenue(\(\d\))* \|(.*\d.*\|){4}")           # the selected data, five years
    ov = [i for i in range(sel + 1, len(lines(f))) if re.match(r"Total revenue(\(\d\))* \|", lines(f)[i])      # the overview's statement, three years
          and any(re.match(r"Income tax expense", x) for x in lines(f)[i:i + 18])][0]
    fee = [i for i in range(ov, len(lines(f))) if re.match(r"Servicing fees(\(\d\))* \|", lines(f)[i])][0]
    for m, lab in LAB.items():
        a, b = (fee, fee + 20) if m in ("fees", "mgmt", "trading", "finance", "nii") else (ov, ov + 45)
        r_, v_ = find(f, lab, a, b, 3)
        TAB[m][y], ROWS[m][y] = dict(zip(ys, v_)), [r_]
        if m in ("revenue", "expense", "pretax", "tax", "nii", "eps"):   # the selected data's row agrees, and gives the two older years
            r5, v5 = find(f, lab, sel - 12, sel + 32, 5)
            assert v5[:3] == v_, (y, m, v5, v_)
            TAB[m][y].update(zip(ys5[3:], v5[3:]))
            ROWS[m][y].append(r5)
    j = [i for i in range(ov, ov + 45) if lines(f)[i].startswith("Average common shares outstanding")][0]
    r_, v_ = find(f, "Diluted", j, j + 4, 3)
    TAB["shares"][y], ROWS["shares"][y] = {z: x / 1000 for z, x in zip(ys, v_)}, [r_]
    r_, v_ = find(f, "Provision for loan losses", ov, ov + 6, 3)
    for z, p_ in zip(ys, v_):
        assert TAB["revenue"][y][z] - TAB["expense"][y][z] - p_ == TAB["pretax"][y][z], (y, z)
    text = " ".join(lines(f))
    assert not re.search(r"\bcyclical", text, re.I), y                    # only the regulators' "countercyclical capital buffer"
    assert not re.search(r"(earnings per|per diluted|per common) share[^.]{0,60}\$ ?(4\.54|5\.09|5\.05|4\.89|5\.27)\b|\$ ?(5\.09|5\.05|4\.89|5\.27)\b", text), (y, "an operating-basis EPS")
OLD = {2011: 3.79, 2012: 4.20, 2013: 4.62, 2014: 4.57}                    # as first reported; the FY2015 10-K revises all four
for y, want in OLD.items():
    assert TAB["eps"][y][y] == want
assert [TAB["eps"][2015][z] for z in range(2011, 2016)] == [3.77, 4.17, 4.43, 4.53, 4.47] and TAB["eps"][2016][2016] == 4.97
assert all(TAB[m][y][z] == TAB[m][y - 1][z] for m in ("revenue", "eps", "pretax") for y in (2013, 2014, 2016) for z in range(y - 4 if y != 2013 else y - 2, y)
           if z in TAB[m][y - 1]), "no other 10-K revises an earlier year"

LEAD = {y: f"With ${a} trillion of assets under custody and administration and ${b} trillion of assets under management as of December 31, {y}, we are a leading specialist in meeting the "
           "needs of institutional investors worldwide." for y, a, b in ((2013, "27.43", "2.35"), (2014, "28.19", "2.45"))}
LEAD.update({y: f"provide a broad range of financial products and services to institutional investors worldwide, with ${a} trillion of AUCA and ${b} trillion of AUM as of December 31, {y}."
             for y, a, b in ((2015, "27.51", "2.25"), (2016, "28.77", "2.47"))})
FEE = {2013: "in worldwide equity valuations would result in a corresponding change in our total revenue of approximately 2%",
       2014: "a 10% increase or decrease in worldwide equity valuations, over the relevant periods on which our servicing and management fees are calculated, would result in a corresponding change in our "
             "total revenue of approximately 2%",
       2015: "A 10% increase or decrease in worldwide equity valuations, over the relevant periods for which our servicing and management fees are calculated, would result in a corresponding change in our "
             "total revenue of approximately 2%",
       2016: "A 10% increase or decrease in worldwide equity valuations, on a weighted average basis, over the relevant periods for which our servicing and management fees are calculated, would result in a "
             "corresponding change in our total servicing and management fee revenues of approximately 3%"}
CMP = "We operate in a highly competitive environment and face global competition in all areas of our business."
LST = "Our common stock is listed on the New York Stock Exchange under the ticker symbol STT."
for y, f in F.items():
    for x in (LEAD[y], FEE[y], CMP, LST):
        quote(f, x)
G0["LEAD"].update(LEAD)
G0["FEE"].update({y: x + ("" if x.endswith(".") else " ...") for y, x in FEE.items()})
G0["FEE"][2013] = "a 10% increase or decrease ... " + G0["FEE"][2013]
quote(F[2013], "(1) a 10% increase or decrease, over the relevant periods on and for which our servicing and management fees are calculated, in worldwide equity valuations")
G0["CMP"] = CMP

# the live themes, each read on the 10-K in force (the USB encoding, 'theme_text'); a vintage carries the readings of the themes live while it is in force
CL = {2013: "We transferred the majority of our core software applications to a private cloud in 2013",
      2014: "We created a new technology platform, including transferring certain core software applications to a private cloud",
      2015: "accounting for fees paid by a customer in a cloud computing arrangement"}
for y, x in CL.items():
    quote(F[y], x)
own = "the FY{y} 10-K names the cloud only as technology the company itself adopts: '{q}'"
CLOUD_NOTE = {2013: own.format(y=2013, q=CL[2013]), 2014: own.format(y=2014, q=CL[2014]),
              2015: f"the FY2015 10-K names the cloud only in an accounting standard ('{CL[2015]}')", 2016: "the FY2016 10-K does not name the cloud"}
assert not re.search(r"\bcloud\b", " ".join(lines(F[2016])), re.I)
RET = "for retail and institutional fund assets"
THEMES = {y: {"ECOMMERCE": f"the FY{y} 10-K names no electronic commerce, and no retailer among the company's risks: its business serves institutional investors ('{RET}' is its one use of the word for clients)"}
          for y in F}
ALT = {2014: "increased our investments in alternative energy projects", 2015: "increased our investments in alternative energy projects", 2016: "an increase in alternative energy investments"}
for y, f in F.items():
    text = " ".join(lines(f))
    quote(f, RET)
    assert not re.search(r"e-commerce|electronic commerce|online retail|retailer|television|streaming|cord-cutting|coal\b|decarbon|greenhouse|climate change", text, re.I), y
    if y in ALT:
        THEMES[y]["STREAMING"] = f"the FY{y} 10-K names neither streaming nor television"
        THEMES[y]["ENERGY_TRANSITION"] = f"the FY{y} 10-K names energy only as tax-advantaged investments of the company's own ('{quote(f, ALT[y])}')"


def norm_text(y):
    e = lambda z: TAB["eps"][G0["latest"]("eps", [z], PUB[y])][z]
    t = ("diluted EPS from continuing operations, each year from the latest 10-K that reports it, at the company's operating-basis figure where it leaves out one-off "
         "items alone: " + ", ".join(f"FY{z % 100:02d} ${COMPANY[z][0]:.2f} (GAAP ${e(z):.2f})" for z in sorted(COMPANY) if y - 9 <= z <= y))
    t += "; the 10-Ks since FY2007 print EPS at GAAP only, so FY07 and FY09 keep their Q4 releases' figures and FY08 the 8-K's of 2009-02-05"
    t += f"; from 2010 the operating basis also leaves out the discount accretion on the former conduits' securities, a recurring item, so FY10-FY{y % 100:02d} are GAAP"
    if y >= 2015:
        t += "; FY11-FY14 are as the FY2015 10-K revises them for expenses incorrectly invoiced to clients (" + ", ".join(f"FY{z % 100:02d} ${x:.2f} before" for z, x in OLD.items()) + ")"
    return t


if True:                                                                 # the wording of the revision, from the FY2015 10-K and its release
    REVISED = quote(FTAB["Q4 2015"], "Prior periods, including Q1 through Q3 of 2015 and all quarters and full year for 2014 have been revised to reflect the impact on those periods of our previously "
                                     "disclosed review of amounts we invoiced clients for certain expenses during an 18 year period.")
V = []
for y in F:
    v = G0["vintage"](y)
    v["normalization"] = norm_text(y)
    pt, rv = TAB["pretax"][y][y], TAB["revenue"][y][y]
    v["prev_fy_op_margin_note"] = v["prev_fy_pretax_margin_note"] = f"FY{y % 100:02d} income before income taxes ${pt:,.0f}M / revenue ${rv:,.0f}M"
    if TAB["tax"][y][y] < 0:
        v["tax_note"] = f"FY{y % 100:02d} income tax benefit ${-TAB['tax'][y][y]:,.0f}M on pre-tax ${pt:,.0f}M"
    v["cloud_note"], v["theme_text"] = CLOUD_NOTE[y], THEMES[y]
    V.append(v)
assert [v["eps_normalized"][str(y)] for y, v in zip(F, V)] == [4.62, 4.57, 4.47, 4.97]
assert V[2]["eps_normalized"]["2013"] == 4.43 and V[1]["eps_normalized"]["2013"] == 4.62

# ── prints ──────────────────────────────────────────────────────────────────────
Q_END, PE = G0["Q_END"], G0["PE"]
MON = {1: "April", 2: "July", 3: "October", 4: "January"}
MNAME = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def value(c):
    """One cell: a figure, a dash (zero), or None ('NA', 'nm')."""
    v = numbers("| " + c)
    return v[0] if v else None


def split(r):
    """A row's cells after its label; a cell holding only the tail of the one before (')%', 'bps', '%') is dropped."""
    return [c.strip() for c in r.split("|")[1:] if c.strip() not in (")%", ")", "%", "bps", "")]


def columns(f, i):
    """The quarters a table's header row names, in order: 'December 31, 2013' or '4Q15'."""
    out = []
    for c in split(lines(f)[i]):
        m = re.fullmatch(r"([A-Z][a-z]+) \d+, (\d{4})", c)
        n = re.fullmatch(r"(\d)Q(\d\d)", c)
        if m:
            out.append(f"Q{MNAME.index(m.group(1)) // 3} {m.group(2)}")
        elif n:
            out.append(f"Q{n.group(1)} 20{n.group(2)}")
        else:
            break
    return out


SUF = r"(\d(, ?\d)?|\(\d\)(, ?\(\d\))?)?"                                 # footnote marks: 'expense1', 'capital1,2', 'expense(2)'
TLAB = {"fees": "Servicing fees", "mgmt": "Management fees", "revenue": "Total revenue", "provision": "Provision for loan losses", "expense": "Total expenses",
        "pretax": "Income before income tax expense", "tax": r"Income tax expense( \(benefit\))?", "eps": "Diluted earnings per common share",
        "shares": r"Average diluted common shares outstanding \(in thousands\)", "dividend": "Cash dividends declared per common share",
        "close": r"Closing price per share of common stock \((at|as of) quarter[- ]end\)", "tier1": "Tier 1 risk-based capital",
        "aum": r"Assets? under management \(in trillions\)"}


HEAD = r"\(Dollars in (millions|thousands)"                                 # the Q1 2016 addendum prints "thousands" over figures in millions


def tables(f):
    """The consolidated highlights and the statement of income of a release's addendum: ({measure: {quarter: figure}}, {measure: row}, {measure: year figures})."""
    heads = [i for i, x in enumerate(lines(f)) if re.match(HEAD, x) and len(columns(f, i)) >= 3][:3]
    d, rows, fy = {}, {}, {}
    for h in heads:
        cols = columns(f, h)
        for i in range(h + 1, min(h + 60, len(lines(f)))):
            if re.match(HEAD, lines(f)[i]):
                break
            for m, lab in TLAB.items():
                if re.match(lab + SUF + r" \|", lines(f)[i], re.I):
                    v = [value(c) for c in split(lines(f)[i])]
                    assert len(v) >= len(cols), (f, lines(f)[i])
                    got = dict(zip(cols, v))
                    assert d.get(m, got) == got, (f, m, d.get(m), got)   # the highlights and the statement agree
                    if m not in d:
                        d[m], rows[m] = got, lines(f)[i]
                    if len(v) > len(cols) + 2:
                        fy[m] = v[len(cols) + 2:]
    return d, rows, fy


def custody(f, cols):
    """Assets under custody, from the note under the highlights that lists one figure for each quarter of the table."""
    x = [x for x in lines(f) if re.match(r"(\(\d\)|\d) Included assets under custody of", x)][0]
    CHECK.setdefault(f, []).append(x)
    v = [float(a) for a in re.findall(r"\$([\d.]+) trillion", x)]
    assert len(v) == len(cols), (f, x)
    return dict(zip(cols, v)), x


def back(q, n):
    k = int(q[3:]) * 4 + int(q[1]) - 1 - n
    return f"Q{k % 4 + 1} {k // 4}"


def raw_of(d, cu, q):
    """The raw figures of quarter q from a release's tables."""
    p, y = back(q, 1), back(q, 4)
    g = {k: d[k] for k in ("revenue", "expense", "fees", "mgmt", "pretax", "provision")}
    raw = dict(revenue_m=g["revenue"][q], revenue_m_prior=g["revenue"][y], revenue_prev_q_m=g["revenue"][p], custody_t=cu[q], custody_t_prior=cu[y], aum_t=d["aum"][q])
    for m in ("expense", "fees", "mgmt", "pretax", "provision"):
        raw[f"{m}_m"], raw[f"{m}_m_prior"] = g[m][q], g[m][y]
    for k in (q, y):
        assert abs(g["revenue"][k] - g["expense"][k] - g["provision"][k] - g["pretax"][k]) <= 1, (q, k)
    return raw


ACC = "a recurring item"
NOTES = {   # what the quarter's figures hold, with quotations from its own release
    "Q4 2013": ("growth rates still carry the hedge fund administrator bought on October 15, 2012, for two weeks, as published",
                ["EPS for the fourth quarter of 2013 reflected the impact of an out-of-period income tax benefit of $71 million, or $0.16 per share",
                 "pre-tax provisions of $45 million, or $0.06 per share, associated with previously disclosed litigation and non-U.S. regulatory matters"]),
    "Q1 2014": ("as published, severance costs in", ["First-quarter 2014 results included pre-tax severance costs of $72 million, or $0.11 per share"]),
    "Q2 2014": ("as published", []),
    "Q3 2014": ("as published, a legal charge in", ["Third-quarter 2014 results include a net after-tax charge of $53 million, or $0.12 per share, reflecting our intention to seek to resolve some, but not all, of the "
                                                 "outstanding and potential claims arising out of our indirect FX client activities."]),
    "Q4 2014": ("as published, a legal charge and restructuring in", ["Fourth-quarter 2014 results include a net after-tax charge of $40 million, or $0.10 per share, to increase our legal accrual associated with "
                                                                    "indirect foreign exchange matters."]),
    "Q1 2015": ("as published, a legal charge in", ["First-quarter 2015 and fourth-quarter 2014 results include net after-tax charges of $150 million and $92 million, or $0.36 and $0.22 per share, respectively, to "
                                                 "increase our legal accrual associated with indirect foreign exchange matters."]),
    "Q2 2015": ("as published, a legal charge in", ["Second and first-quarter 2015 results include net after-tax charges of $156 million and $150 million, or $0.37 and $0.36 per share, respectively, to increase our "
                                                 "legal accrual associated with indirect foreign exchange matters."]),
    "Q3 2015": ("as published, severance costs and a gain in", ["$75 million of pre-tax severance costs, or $47 million after-tax, related to targeted staff reductions.",
                                                             "$83 million pre-tax gain, or $49 million after-tax, related to the sale of commercial real estate acquired as a result of the Lehman Brothers bankruptcy."]),
    "Q4 2015": ("as published; the earlier quarters and 2014 are the release's own revised figures",
                ["$81.5 million pre-tax gain, or $49 million after-tax, related to the final payoff of a commercial real estate loan acquired as a result of the Lehman Brothers bankruptcy.",
                 "Amounts for 4Q14 and 3Q15 have been revised to reflect adjustments related to certain expenses billed to our asset servicing clients"]),
    "Q1 2016": ("as published, restructuring in; the year-ago quarter's expenses held the legal charge of 2015", []),
    "Q2 2016": ("as published, a cut in revenue for invoiced expenses and a gain in; the year-ago quarter's expenses held a legal charge",
                ["A net pre-tax charge of approximately $58 million that reflects an increase in our previously established reserve related to our review of amounts we invoiced clients for certain expenses, "
                 "including a $43 million reduction to total revenue and $15 million within total expense.", "resulting in a pre-tax gain of approximately $53 million."]),
    "Q3 2016": ("the first quarter with the asset manager bought on July 1, 2016: growth rates carry it, as published",
                ["A pre-tax charge of approximately $42 million to establish a legal reserve related to previously disclosed investigations by U.S. governmental agencies concerning our U.K. transition management "
                 "business in 2010 and 2011."]),
    "Q4 2016": ("growth rates carry the acquisition of July 1, 2016; expenses hold an accelerated compensation charge and the EPS tax benefits, as published",
                ["A pre-tax charge of $249 million ($161 million after-tax, or $0.41 per share) associated with an amendment of the terms of outstanding deferred cash-settled incentive compensation awards",
                 "A $145 million ($0.37 per share) tax benefit from the designation of certain of our foreign earnings as indefinitely invested overseas"]),
    "Q1 2017": ("growth rates carry the acquisition of July 1, 2016; revenue holds a gain on two joint ventures sold and a loss on securities, as published",
                ["a loss of $0.08 per share reflecting a modest repositioning of the investment portfolio for the current interest rate environment"]),
    "Q2 2017": ("growth rates carry the acquisition of July 1, 2016, as published; the year-ago quarter's revenue held the cut for invoiced expenses", []),
    "Q3 2017": ("as published, restructuring in", []),
}


def full_year(q, d, rows, fy, src, eps=None):
    """The year's actuals from the Q4 release's year columns (two years)."""
    y = int(q[3:])
    three = "Q4 2013" == q or y == 2014                                   # one highlights table for the quarters, a second for the years
    f = FTAB[q] if src.endswith("release") else FO["accrual"]
    got = {}
    if three:                                                            # the years stand in a second highlights table: label | year | year before | change
        h = [i for i, x in enumerate(lines(f)) if re.match(HEAD, x) and re.search(rf"December 31, {y} \| December 31, {y - 1}", x) and len(columns(f, i)) == 2][0]
        for m, lab in TLAB.items():
            for i in range(h, h + 30):
                if re.match(lab + SUF + r" \|", lines(f)[i], re.I):
                    got[m] = [value(c) for c in split(lines(f)[i])][:2]
                    rows = {**rows, m: lines(f)[i]}
                    CHECK.setdefault(f, []).append(lines(f)[i])
                    break
    else:
        got = {m: v[:2][::-1] for m, v in fy.items()}                    # year before | year | change
    (rev1, rev0), pt, tax = got["revenue"], got["pretax"][0], got["tax"][0]
    lab, e, m_ = f"FY{y % 100:02d}", got["eps"][0], r2(got["pretax"][0] / got["revenue"][0] * 100)
    mnote = f"{lab} income before income taxes ${pt:,.0f}M / revenue ${rev1:,.0f}M ({src})"
    text = " ".join(lines(FTAB[q]))
    assert re.search(r"Discount accretion (related to|associated with) former conduit securities \| \(\.\d", text), (q, "the operating basis no longer leaves the accretion out: test it")
    a = dict(fy=y, fy_label=lab, eps_normalized=e, eps_gaap=e, revenue_usd_b=round(rev1 / 1000, 3), diluted_shares_m=round(got["shares"][0] / 1000, 3),
             normalization_note=f"{lab} ${e:.2f}, GAAP ({src}): the company's operating basis also leaves out the discount accretion on the former conduits' securities, {ACC}",
             op_margin=m_, op_margin_note=mnote, pretax_margin=m_, pretax_margin_note=mnote, sales_growth=r1(pct(rev0, rev1)), tax_rate=round(tax / pt, 4),
             tax_note=f"{lab} income tax{'es' if tax >= 0 else ' benefit'} ${abs(tax):,.0f}M on pre-tax ${pt:,.0f}M", rows=[rows[k] for k in ("revenue", "expense", "pretax", "tax", "shares", "eps")])
    return a, got


ALLT = {}
prints = []
for q in REL:
    f, t, qn, fy_ = FREL[q], FTAB[q], int(q[1]), int(q[3:])
    d, rows, fyv = tables(t)
    cu, rows["custody"] = custody(t, list(d["revenue"]))
    ALLT[q] = d, cu, rows
    raw = raw_of(d, cu, q)
    ve = d["eps"][q], d["eps"][back(q, 4)]
    if q in FQ:                                                          # the 10-Q's own statement of income matches the release: no quarter is restated by it
        g = FQ[q]
        for lab, want in (("Servicing fees", [raw["fees_m"], raw["fees_m_prior"]]), ("Total revenue", [raw["revenue_m"], raw["revenue_m_prior"]]),
                          ("Total expenses", [raw["expense_m"], raw["expense_m_prior"]]), ("Diluted", list(ve))):
            assert any(re.match(lab + r"(\(\d\))*( \||$)", x) and "|" in x and numbers(x.split("|", 1)[1])[:2] == want for x in lines(g)), (q, lab, want)
    pub = SRC[S[q]]["published"]
    quote(f, f"{MON[qn]} {int(pub[8:])}, {pub[:4]}")                      # every release is dated the day its 8-K was accepted
    issued = f"{MON[qn][:3]} {int(pub[8:])}"
    assert "before the open" in SRC[S[q]]["filed"], q
    for x in rows.values():
        CHECK.setdefault(t, []).append(x)
    p = dict(quarter=q, fy=fy_, q=qn, published=pub, source=S[q], raw=raw, **derived(raw), eps_q=ve[0], eps_q_prior=ve[1], diluted_shares_m=round(d["shares"][q] / 1000, 3), rows=rows,
             release=issued, period_end=f"{fy_}-{PE[qn]}", release_time=f"dated {issued}, {fy_ + (1 if qn == 4 else 0)}; filed with the 8-K {SRC[S[q]]['filed']}")
    p.update(G0["notes"](p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy_ + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(f, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        p["fy_actual"], got = full_year(q, d, rows, fyv, f"{q} release")
        if q == "Q4 2014":                                               # the 8-K of 2015-02-20 prints the quarter and the year again with $65 million more of legal accrual
            g = FO["accrual"]
            d2, rows2, _ = tables(g)
            cu2, rows2["custody"] = custody(g, list(d2["revenue"]))
            raw2 = raw_of(d2, cu2, q)
            assert raw2["expense_m"] == raw["expense_m"] + 65 and raw2["revenue_m"] == raw["revenue_m"] and raw2["fees_m"] == raw["fees_m"]
            for x in rows2.values():
                CHECK.setdefault(g, []).append(x)
            rs = dict(published=SRC[S["accrual"]]["published"], source=S["accrual"], raw=raw2, **derived(raw2), eps_q=d2["eps"][q], eps_q_prior=d2["eps"][back(q, 4)], rows=rows2)
            rs.update(G0["notes"]({**p, **rs}))
            t1 = quote(FO["accrual text"], "an increase from $50 million to $115 million of its fourth-quarter 2014 legal accrual associated with indirect foreign exchange matters")
            rs["note"] = f"as the 8-K of 2015-02-20 prints the quarter, with '{t1}'"
            rs["fy_actual"], _ = full_year(q, d2, rows2, {}, "8-K of 2015-02-20")
            assert (p["fy_actual"]["eps_gaap"], rs["fy_actual"]["eps_gaap"], rs["eps_q"]) == (4.69, 4.57, 1.12)
            p["restated"] = [rs]
        if q == "Q4 2015":                                               # the release revises 2014 before the 10-K does
            p["fy_actual"]["revised"] = {"2014": dict(eps_normalized=got["eps"][1], revenue_usd_b=round(got["revenue"][1] / 1000, 3))}
            p["fy_actual"]["revised_note"] = (f"FY14 ${got['eps'][1]:.2f} (before: $4.57) and revenue of ${got['revenue'][1]:,.0f}M as this release revises them: '{REVISED}'")
            assert got["eps"][1] == TAB["eps"][2015][2014] == 4.53 and got["revenue"][1] == TAB["revenue"][2015][2014]
        a, v = (p["restated"][0] if q == "Q4 2014" else p)["fy_actual"], V[[2013, 2014, 2015, 2016].index(fy_)]         # the 10-K that follows confirms the figures
        same = [(k, a[k], w) for k, w in (("eps_normalized", v["eps_normalized"][str(fy_)]), ("revenue_usd_b", v["revenue_usd_b"][str(fy_)]), ("diluted_shares_m", v["diluted_shares_m"][str(fy_)]),
                                          ("pretax_margin", v["prev_fy_pretax_margin"]), ("tax_rate", v["tax_rate"])) if a[k] != w]
        if same:
            print("10-K differs from the release:", q, same)
    prints.append(p)

# the Q4 2015 release revises the quarters before it: Q3 2015 is read on later dates as the quarter before the latest
i = [p["quarter"] for p in prints].index("Q3 2015")
d, cu, rows = ALLT["Q4 2015"]
raw2 = raw_of(d, cu, "Q3 2015")
rs = dict(published=SRC[S["Q4 2015"]]["published"], source=S["Q4 2015"], raw=raw2, **derived(raw2), eps_q=d["eps"]["Q3 2015"], eps_q_prior=d["eps"]["Q3 2014"], rows=rows)
rs.update(G0["notes"]({**prints[i], **rs}))
rs["note"] = f"as the Q4 2015 release revises the quarter: '{REVISED}'"
prints[i]["restated"] = [rs]
SEEN = {}                                                                # which later releases revise a quarter first printed otherwise
for q, (d, cu, _) in ALLT.items():
    for m in ("revenue", "expense", "fees", "eps"):
        for z, x in d[m].items():
            if (m, z) in SEEN and SEEN[m, z][-1][1] != x:
                SEEN[m, z].append((q, x))
            SEEN.setdefault((m, z), [(q, x)])
REVISIONS = {k: v for k, v in SEEN.items() if len(v) > 1}

# ── goals: the 2014 revenue growth range in numbers; no EPS goal in any year; components and words from 2015 ───────────────────
G = []


def guide(key, fy, text, quotes, f, src=None, **kw):
    for x in quotes:
        quote(f, x)
    G.append(dict(published=SRC[S[key]]["published"], source=S[key], fy=fy, text=text, quotes=quotes, **kw))


r35 = dict(rev_growth=[3.0, 5.0], rev_mid=4.0)
guide("Q4 2013", 2014, "'Full-year 2014 revenue growth of 3-5% compared to 2013', on the operating basis; no EPS figure (slides of the Q4 2013 release)", ["Full-year 2014 revenue growth of 3-5% compared to 2013"], FDECK["Q4 2013"], **r35)
guide("day14", 2014, "'Full-year 2014 operating-basis revenue growth of 3-5% compared to 2013'; no EPS figure (investor day slides of 2014-02-27)", ["Full-year 2014 operating-basis revenue growth of 3-5% compared to 2013"], FO["day14"], **r35)
guide("may14", 2014, "'3-5% operating-basis revenue growth compared to 2013'; no EPS figure (slides of 2014-05-28)", ["3-5% operating-basis1 revenue growth compared to 2013"], FO["may14"], **r35)
guide("sep14", 2014, "'3-5% operating-basis revenue growth compared to 2013'; no EPS figure (slides of 2014-09-09)", ["3-5% operating-basis1 revenue growth compared to 2013"], FO["sep14"], **r35)
guide("Q3 2014", 2014, "'Remain well positioned to achieve full-year 2014 operating basis revenue growth target of 3-5%'; no EPS figure (slides of the Q3 2014 release)",
      ["Remain well positioned to achieve full-year 2014 operating basis1 revenue growth target of 3-5%"], FDECK["Q3 2014"], **r35)
COMP = "a component of revenue, no goal for the total, so no guide is derived"
guide("Q4 2014", 2015, f"total fee revenue growth of 4-7% on the operating basis, with net interest revenue 'likely to decline in 2015 from 2014': {COMP} (slides of the Q4 2014 release)",
      ["Assumes that 4-7% operating basis1 total fee revenue growth objective is achieved", "likely to decline in 2015 from 2014"], FDECK["Q4 2014"], components=True)
guide("Q3 2015", 2015, f"fee revenue growth 'now likely lower than the previously communicated 4%-7%': {COMP} (slides of the Q3 2015 release)",
      ["Operating-basis fee revenue growth outlook for 2015 compared to 2014 now likely lower than the previously communicated 4%-7%"], FDECK["Q3 2015"], components=True)
guide("Q4 2015", 2016, f"'Expect to generate positive fee operating leverage' and net interest revenue of $2,025-2,125 or $2,100-2,200 million by the path of interest rates: {COMP} (slides of the Q4 2015 release)",
      ["Expect to generate positive fee operating leverage", "Approximately $2,025 - $2,125M assuming market rates to remain at current levels", "Approximately $2,100 - $2,200M"], FDECK["Q4 2015"], components=True)
guide("Q2 2016", 2016, f"'Expect modest operating-basis fee revenue growth' without the asset manager bought: words, and {COMP} (slides of the Q2 2016 release)",
      ["Expect modest operating-basis fee revenue growth for full year 2016 compared to full year 2015"], FDECK["Q2 2016"], components=True)
guide("Q3 2016", 2016, f"'Expect approximately flat operating-basis fee revenue growth' without the asset manager bought: {COMP} (slides of the Q3 2016 release)",
      ["Expect approximately flat operating-basis fee revenue growth for full year 2016 compared to full year 2015"], FDECK["Q3 2016"], components=True)
guide("Q4 2016", 2017, f"total fee revenue growth of 4-6%, and net interest revenue up 1-3% or 4-6% by the path of interest rates: components of revenue, no goal for the total, so no guide is derived (slides of the Q4 2016 release)",
      ["Static: $2.2B - $2.23B or up 1-3%", "Rising: $2.27B - $2.3B or up 4-6%"], FDECK["Q4 2016"], components=True)
guide("Q1 2017", 2017, "total fee revenue growth of 4-6% and net interest income of '$2.27B - $2.3B or up 4-6%': components of revenue, no goal for the total, so no guide is derived (slides of the Q1 2017 release)",
      ["$2.27B - $2.3B or up 4-6%"], FDECK["Q1 2017"], components=True)
guide("Q2 2017", 2017, "total fee revenue growth of 6-7% and net interest income of '$2.43B - $2.45B or up 12 - 13%': components of revenue, no goal for the total, so no guide is derived (slides of the Q2 2017 release)",
      ["$2.43B - $2.45B or up 12 - 13%"], FDECK["Q2 2017"], components=True)
guide("Q3 2017", 2017, "total fee revenue growth and net interest income each at the 'High end of range' of 6-7% and 12-13%: components of revenue, no goal for the total, so no guide is derived (slides of the Q3 2017 release)",
      ["6 - 7%1 (High end of range)", "12 - 13%2 (High end of range)"], FDECK["Q3 2017"], components=True)
for q in ("Q4 2016", "Q1 2017", "Q2 2017"):                               # the fee range stands in its own bullet after the label
    assert re.search(r"total fee revenue growth: • " + ("4-6%" if q != "Q2 2017" else "6 - 7%"), re.sub(r"\s+", " ", " ".join(lines(FDECK[q])))), q
G.sort(key=lambda g: g["published"])

BASIS = quote(FTAB["Q1 2017"], "Beginning with the first quarter of 2017, we are simplifying our operating-basis presentation of our financial results and will no longer exclude, as part of the non-ordinary "
                               "course adjustment, the effects of gains/losses on sales of businesses or the discount accretion associated with former conduit securities.")
basis = [dict(published=SRC[S["Q1 2017"]]["published"], source=S["Q1 2017"], fy=2017, quote=BASIS,
              text="from the Q1 2017 release the company's operating basis keeps the discount accretion in; it prints no earlier year on that basis")]
assert "such results have not been revised" in " ".join(lines(FREL["Q1 2017"]))

# ── dividends, tier 1 ratios, capital actions, notices (text) ─────────────────────────────────────
RATE = {"Q4 2013": .26, "Q1 2014": .26, **{q: .30 for q in ("Q2 2014", "Q3 2014", "Q4 2014", "Q1 2015")}, **{q: .34 for q in ("Q2 2015", "Q3 2015", "Q4 2015", "Q1 2016", "Q2 2016")},
        **{q: .38 for q in ("Q3 2016", "Q4 2016", "Q1 2017", "Q2 2017")}, "Q3 2017": .42}
for q in REL:
    assert ALLT[q][0]["dividend"][q] == RATE[q], (q, ALLT[q][0]["dividend"])
D30 = quote(FO["may14"], "Board approved new common stock repurchase program of up to $1.7 billion through March 31, 2015 and a $0.30 per share quarterly common stock dividend")
D42 = quote(FDECK["Q2 2017"], "Declared 3Q17 common stock dividends per share of $0.42")
row_ = lambda q: ALLT[q][2]["dividend"]
div = lambda k, x, how, **kw: dict(published=SRC[S[k]]["published"], quarterly=x, source=S[k], note=f"${x:.2f} a quarter ({how})", **kw)
dividends = [div("may14", .30, f"slides of 2014-05-28: '{D30}'"), div("Q2 2015", .34, "Q2 2015 release: cash dividends declared per share", row=row_("Q2 2015")),
             div("Q3 2016", .38, "Q3 2016 release: cash dividends declared per share", row=row_("Q3 2016")), div("Q2 2017", .42, f"slides of the Q2 2017 release: '{D42}'")]
tier1 = []
for q in REL:
    d, _, rows = ALLT[q]
    tier1.append(dict(published=SRC[S[q]]["published"], source=S[q], ratio=d["tier1"][q], as_of=f"{Q_END[int(q[1])]} {PE[int(q[1])][3:]}, {q[3:]}", row=rows["tier1"]))
for y, f in F.items():
    r_, v_ = find(f, r"Tier 1 (risk-based capital|capital ratio)", 0, len(lines(f)), 5)
    tier1.append(dict(published=PUB[y], source=S[y], ratio=v_[0], as_of=f"December 31, {y}", row=r_))
tier1.sort(key=lambda x: x["published"])

pref = lambda n, each: [f"issued and sold {n} depositary shares", f"(equivalent to ${each} per Depositary Share)"]
CQ = {"prefd": pref("30,000,000", "25"), "Q1 2014": ["authorizing the purchase of up to $1.7 billion of our common stock through March 31, 2015."], "prefe": pref("30,000,000", "25"),
      "ccar15": ["its Board has approved a new common stock purchase program authorizing the purchase of up to $1.8 billion of its common stock.", "The program will be effective April 1, 2015 and extend through June 30, 2016."],
      "preff": pref("750,000", "1,000"), "prefg": pref("20,000,000", "25"),
      "ccar16": ["a new common stock purchase program authorizing the purchase of up to $1.4 billion of its common stock.", "The program will be effective July 1, 2016 and extend through June 30, 2017."],
      "ccar17": ["a new common stock purchase program authorizing the purchase of up to $1.4 billion of its common stock that was included in the capital plan.",
                 "The program will be effective July 1, 2017 and extend through June 30, 2018."]}
capital = []
for k, qs in CQ.items():
    for x in qs:
        quote(FO.get(k) or FREL[k], x)
    d_ = SRC[S[k]]["published"]
    capital.append(dict(published=d_, source=S[k], text=" ".join(f"'{x}'" for x in qs) + (f" (8-K, {d_})" if k in FO else f" ({k} release)")))
capital.sort(key=lambda x: x["published"])
CAL = "The California Attorney General asserts that the pricing of certain foreign exchange transactions for these pension plans was governed by the custody contracts for these plans and that our pricing was not consistent with the terms of those contracts"
DOL = "have requested information or issued subpoenas in connection with inquiries into the pricing of our indirect foreign exchange trading."
NQ = {2013: [CAL], "Q1 2014": ["pre-tax severance costs of $72 million, or $0.11 per share, related to staff reductions to realign our cost base"], 2014: [CAL],
      "accrual": ["results in a current total legal accrual of $185 million regarding these matters."],
      "wells15": ["the enforcement staff of the U.S. Securities and Exchange Commission has provided it with a “Wells” notice."],
      "Q3 2015": ["will involve the gross and net worldwide reduction of approximately 600 and 200 positions, respectively."],
      "invoice": ["over the 18-year period for which it has accessible records, approximately $200 million or more of expenses may have been incorrectly invoiced."],
      "ohio": ["we have agreed to pay an aggregate of $12 million in disgorgement and penalty."],
      "Q4 2015": ["the cumulative amount to be reimbursed over the review period, totaling approximately $240 million, has been reflected as a liability in our consolidated balance sheet"], 2015: [DOL],
      "geam": ["it has entered into an agreement to acquire GE Asset Management, a leading asset manager, from General Electric Company in a cash transaction with a purchase price of $435 million, subject to adjustments, "
               "with up to an additional $50 million tied to incremental opportunities with GE."],
      "Q2 2016": ["We completed our acquisition of GE Asset Management."],
      "doj": ["State Street will, among other actions, pay a penalty of $32.3 million and enter into a deferred prosecution agreement."],
      2016: ["we had entered into settlement agreements with the DOJ, the Department of Labor and the Massachusetts Attorney General and the plaintiffs in three putative class action lawsuits",
             "our determination that we had incorrectly invoiced clients for certain expenses."],
      "dst": ["State Street anticipates these dispositions will result in a one-time after-tax gain, in the aggregate, of approximately $45 million."]}
notices = []
for k, qs in NQ.items():
    path = FO["accrual text"] if k == "accrual" else FO.get(k) or FREL.get(k) or F[k]
    for x in qs:
        quote(path, x)
    d_ = SRC[S[k]]["published"]
    where = f"(FY{k} 10-K, risk factors and legal proceedings)" if k in F else f"({k} release)" if k in FREL else f"(8-K, {d_})"
    notices.append(dict(published=d_, source=S[k], text=" ".join(f"'{x}'" for x in qs) + " " + where))
notices.sort(key=lambda x: x["published"])

# ── the priced share against the prices the releases and annual reports print (asserted) ─────────
n_ok, odd = G0["n_ok"], G0["odd"]
for k in n_ok:
    n_ok[k] = 0
odd.clear()
for y, f in F.items():
    for x in lines(f):
        m = re.match(r"(First|Second|Third|Fourth) [Qq]uarter \|", x)
        v = numbers(x.split("|", 1)[1]) if m else []
        if m and len(v) in (6, 8) and v[0] > 20 and v[1] > 20:
            print("price row", y, x)
    j = [i for i, x in enumerate(lines(f)) if re.match(r"High \|", x) and len(numbers(x.split("|", 1)[1])) == 8]
    for kind in ("High", "Low", "Close") if j else ():
        for i in range(j[-1], j[-1] + 3):
            if lines(f)[i].startswith(kind + " |"):
                v_ = numbers(lines(f)[i].split("|", 1)[1])
                CHECK.setdefault(f, []).append(lines(f)[i])
                for k_, w in enumerate(v_):
                    G0["match"](f"FY{y} 10-K", y - k_ // 4, 4 - k_ % 4, kind.lower(), w)
for q in REL:
    for z, w in ALLT[q][0]["close"].items():
        G0["match"](f"{q} release", int(z[3:]), int(z[1]), "close", w)
assert not [x for x in odd if x[3] == "close"], odd

# ── the sheet: every earlier fact unchanged, this range's appended ─────────────────────────────────
facts = dict(base)
facts["_doc"] = base["_doc"].replace("and gen_stt_2010.py (2010-2013) from", ", gen_stt_2010.py (2010-2013) and gen_stt_2014.py (2014-2017) from").replace("(2008-2009) ,", "(2008-2009),")
assert facts["_doc"] != base["_doc"]
facts["sources"] = SRC
for k, add in (("history_vintages", V), ("prints", prints), ("guides", G), ("dividends", dividends), ("tier1", tier1), ("capital", capital), ("notices", notices)):
    assert all(x["published"] > "2013-12-31" for x in add) and [x["published"] for x in add] == sorted(x["published"] for x in add), k
    facts[k] = base[k] + add
facts["operating_basis"] = basis
facts["price_basis_2014"] = (f"{n_ok['before'] + n_ok['after'] + n_ok['closes']} printed prices of 2012-2017 match Yahoo's series within two cents; {len(odd)} quarterly highs or lows do not"
                             + (f" (the largest gap is {max(abs(x[4] - x[5]) for x in odd):.2f} dollars)" if odd else "") + ", and every close does.")
new = json.loads(json.dumps(facts, ensure_ascii=False))
for k, v in base.items():                                                # asserted: 2008-2013 is a prefix of the new sheet
    if k == "_doc":
        continue
    assert (new[k][:len(v)] == v) if isinstance(v, list) else ({x: new[k][x] for x in v} == v) if isinstance(v, dict) else new[k] == v, k
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(C.checklist or os.path.join(os.path.abspath(C.filings), "checklist_stt_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(OUT, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings; printed prices matched", n_ok, "not matched", odd)
print("revised by a later release:", REVISIONS)
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    for x in [p] + p.get("restated", []):
        print(p["quarter"], x["published"], *(x[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")),
              p["diluted_shares_m"], {k: v for k, v in x.get("fy_actual", {}).items() if k in ("eps_normalized", "revenue_usd_b", "tax_rate", "sales_growth", "revised", "pretax_margin")})
for g in G:
    print(g["published"], g["fy"], g.get("rev_growth"), g["text"][:110])
for x in dividends + capital + notices:
    print(x["published"], x.get("quarterly"), x.get("text", "")[:110])
print([(t["published"], t["ratio"]) for t in tier1])
for s_ in NEW:
    print(s_, SRC[s_]["published"], SRC[s_]["filed"], SRC[s_]["title"][26:])
