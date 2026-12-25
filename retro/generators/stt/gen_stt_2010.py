#!/usr/bin/env python3
"""Extend retro/facts/STT.json to 2010-2013 from State Street Corporation's own filings (edgar.py's converted rows).

gen_stt.py runs first, into a temporary file: every fact of 2008-2009 is asserted unchanged, and its readers are used here. Every raw figure
is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is asserted present in its own filing, and
a verbatim checklist of this range's strings is written. Only filings accepted on or before 2013-12-31 are read. Run (after gen_stt.py's downloads):

    edgar.py fetch 93751 <dir>/stt --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/stt/gen_stt_2010.py --filings <dir> [--out retro/facts/STT.json] [--checklist <dir>/checklist_stt_2010.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_stt_2010.json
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
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_stt_2010.json)")
B = _ap.parse_args()
OUT = B.out or os.path.join(REPO, "retro", "facts", "STT.json")

# ── 2008-2009, by its own generator ──────────────────────────────────────────────
tmp = tempfile.mkdtemp()
base_path = os.path.join(HERE, "gen_stt.py")
G0 = {"__name__": "gen_stt", "__file__": base_path}
sys.argv = [base_path, "--filings", B.filings, "--out", os.path.join(tmp, "STT.json"), "--checklist", os.path.join(tmp, "c.json")]
_real, sys.stdout = sys.stdout, open(os.devnull, "w")
exec(compile(open(base_path, encoding="utf-8").read(), base_path, "exec"), G0)
sys.stdout = _real
base = json.load(open(os.path.join(tmp, "STT.json"), encoding="utf-8"))
G0["CUT"] = "2013-12-31"
G0["CHECK"].clear()
lines, numbers, quote, row, first, doc, source, derived, cells = (G0[k] for k in ("lines", "numbers", "quote", "row", "first", "doc", "source", "derived", "cells"))
SRC, S, CHECK, TAB, ROWS, PUB, r1, r2, pct = (G0[k] for k in ("SRC", "S", "CHECK", "TAB", "ROWS", "PUB", "r1", "r2", "pct"))
SSC = "State Street Corporation"

# ── filings ─────────────────────────────────────────────────────────────────────
K = {2009: ("0001193125-10-036481", "10-K__"), 2010: ("0001193125-11-047982", "10-K__"), 2011: ("0001193125-12-079737", "10-K__"), 2012: ("0000093751-13-000040", "10-K__")}
F = {y: doc(*K[y]) for y in K}
REL = {"Q4 2009": "0001157523-10-000203", "Q1 2010": "0001157523-10-002126", "Q2 2010": "0001157523-10-004094", "Q3 2010": "0001157523-10-005865",
       "Q4 2010": "0001157523-11-000228", "Q1 2011": "0001157523-11-002087", "Q2 2011": "0001157523-11-004034", "Q3 2011": "0001157523-11-005750",
       "Q4 2011": "0001157523-12-000172", "Q1 2012": "0001157523-12-001840", "Q2 2012": "0001157523-12-003642", "Q3 2012": "0000093751-12-000100",
       "Q4 2012": "0000093751-13-000003", "Q1 2013": "0000093751-13-000079", "Q2 2013": "0000093751-13-000137", "Q3 2013": "0000093751-13-000170"}
TWO = ("Q3 2012", "Q4 2012", "Q1 2013", "Q2 2013", "Q3 2013")           # the tables stand in exhibit 99.2 from the Q3 2012 release on
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FTAB = {q: doc(a, "EX-99.2__") if q in TWO else FREL[q] for q, a in REL.items()}
TENQ = {"Q1 2010": "0001193125-10-112646", "Q2 2010": "0001193125-10-181294", "Q3 2010": "0001193125-10-249618", "Q1 2011": "0001193125-11-131166",
        "Q2 2011": "0001193125-11-212197", "Q3 2011": "0001193125-11-297261", "Q1 2012": "0000093751-12-000034", "Q2 2012": "0000093751-12-000079",
        "Q3 2012": "0000093751-12-000113", "Q1 2013": "0000093751-13-000084", "Q2 2013": "0000093751-13-000146", "Q3 2013": "0000093751-13-000175"}
FQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
OTH = {"settle": ("0001193125-10-021973", "8-K__"), "isp_done": ("0001193125-10-122198", "8-K__"), "lending": ("0001193125-10-154442", "EX-99.1__"),
       "program": ("0001193125-10-271478", "8-K__"), "reposition": ("0001193125-10-277134", "EX-99.1__"), "forum11": ("0001193125-11-030262", "EX-99.1__"),
       "forum12": ("0001193125-12-048052", "EX-99.1__"), "prudential": ("0001193125-12-048052", "8-K__"), "gsas": ("0001157523-12-003642", "8-K__"),
       "prefc": ("0001193125-12-362879", "8-K__"), "gsas_done": ("0000093751-12-000098", "8-K__"), "cuts13": ("0000093751-13-000003", "8-K__")}
FO = {k: doc(a, p) for k, (a, p) in OTH.items()}

QS = "statement of income, assets under custody, diluted EPS"
WHAT = {"Q4 2009": "; FY2009 actuals and EPS on the operating basis; the 2010 outlook in words", "Q1 2010": "; the 2010 outlook in words; an acquisition closed",
        "Q2 2010": "; the 2010 outlook in words", "Q3 2010": "; the 2010 outlook in words", "Q4 2010": "; FY2010 actuals", "Q1 2011": "; the dividend of $.18; a share purchase programme",
        "Q4 2011": "; FY2011 actuals", "Q1 2012": "; the dividend of $.24; a share purchase programme; a 2012 target in words", "Q4 2012": "; FY2012 actuals",
        "Q1 2013": "; the dividend of $.26; a share purchase programme"}
items = [(REL[q], FREL[q], q, f"{SSC} {q} earnings release (8-K exhibit{'s 99.1 and 99.2' if q in TWO else ' 99.1'})", f"{q} {QS}{WHAT.get(q, '')}") for q in REL]
KWHAT = {2009: "the statement of income (2007-2009): the FY09 history vintage", 2010: "the statement of income (2008-2010): the FY10 history vintage",
         2011: "the statement of income (2009-2011): the FY11 history vintage", 2012: "the statement of income (2010-2012): the FY12 history vintage"}
items += [(K[y][0], F[y], y, f"{SSC} FY{y} 10-K (annual report)", KWHAT[y] + "; the price table; the risk factors, the listing") for y in K]
OT = {"settle": ("8-K (Item 8.01): settlements with the SEC and Massachusetts", "the $313 million fair fund and the reserve that covers it"),
      "isp_done": ("8-K (Item 7.01): a securities services business bought", "the closing of the Intesa Sanpaolo transaction, EUR 1.28 billion in cash"),
      "lending": ("8-K of 2010-07-07 (exhibit 99.1): second-quarter results expected, a securities lending charge", "expected Q2 2010 revenue and EPS; the after-tax charge of $251 million"),
      "program": ("8-K (Item 2.05): a multi-year operations and technology programme", "the plan and the charge expected for the fourth quarter"),
      "reposition": ("8-K of 2010-12-09 (exhibit 99.1): the investment portfolio repositioned", "securities of about $11 billion sold at a loss of about $350 million"),
      "forum11": ("8-K of 2011-02-10 (exhibit 99.1): investor forum slides", "the 2011 outlook in words"),
      "forum12": ("8-K of 2012-02-09 (exhibit 99.1): investor forum slides", "the 2012 outlook in words"),
      "prudential": ("8-K of 2012-02-09 (Item 8.01): a court ruling", "the exposure on four lawsuits over active fixed-income strategies"),
      "gsas": ("8-K of 2012-07-17 (Item 8.01): an agreement to buy a hedge fund administrator", "the price of $550 million"),
      "prefc": ("8-K (Item 8.01): preferred stock sold", "20,000,000 depositary shares at $25"),
      "gsas_done": ("8-K (Item 8.01): a hedge fund administrator bought", "the closing of the Goldman Sachs Administration Services transaction"),
      "cuts13": ("8-K of 2013-01-18 (Item 2.05): staff reductions", "about 630 positions and their cost")}
items += [(OTH[k][0], FO[k], k, f"{SSC} {t}", s_) for k, (t, s_) in OT.items()]
items.sort(key=lambda x: (G0["FILINGS"][x[0]][1][1], str(x[2])))
n0 = len(base["sources"])
for i, (acc, path, key, title, sup) in enumerate(items, start=n0 + 1):
    S[key] = source(i, acc, path, title, sup)
    if key in K:
        PUB[key] = SRC[S[key]]["published"]
NEW = [f"STT{i}" for i in range(n0 + 1, n0 + 1 + len(items))]
assert [SRC[x]["published"] for x in NEW] == sorted(SRC[x]["published"] for x in NEW) and SRC[NEW[0]]["published"] > "2009-12-31"

# ── history vintages: the 10-Ks' statements of income, three years each ─────────────────────────
LAB = {"revenue": "Total revenue", "expense": "Total expenses", "pretax": "Income before income tax expense( and extraordinary loss)?", "tax": r"Income tax expense(\(\d\))*",
       "eps": "Diluted", "fees": "Servicing fees", "mgmt": "Management fees", "trading": "(Total trading services|Trading services)", "finance": "Securities finance",
       "nii": "Net interest revenue"}
PROV = {}


def three(f, label, a, b):
    """The first row in [a, b) with that label and three years' figures (dollar signs and a percentage change dropped)."""
    for i in range(a, b):
        m = re.match(label + r" \|", lines(f)[i])
        v = numbers(lines(f)[i][m.end():]) if m else []
        if len(v) >= 3:
            CHECK.setdefault(f, []).append(lines(f)[i])
            return lines(f)[i], v[:3]
    raise AssertionError((f, label, a, b))


for y, f in F.items():
    ys = [y, y - 1, y - 2]
    sel = first(f, r"^Total revenue \|(.*\d.*\|){4}")                    # the selected data, five years
    ov = [i for i in range(sel + 1, len(lines(f))) if re.match(r"Total revenue \|", lines(f)[i])      # the overview's statement, three years
          and any(re.match(r"Income tax expense", x) for x in lines(f)[i:i + 18])][0]
    fee = [i for i in range(ov, len(lines(f))) if re.match(r"Servicing fees \|", lines(f)[i])][0]
    for m, lab in LAB.items():
        a, b = (fee, fee + 20) if m in ("fees", "mgmt", "trading", "finance", "nii") else (ov, ov + 45)
        r_, v_ = three(f, lab, a, b)
        TAB[m][y], ROWS[m][y] = dict(zip(ys, v_)), [r_]
        if m in ("revenue", "expense", "nii"):                           # the selected data's row agrees
            r5, v5 = row(f, lab, 5, sel - 12, sel + 25)
            assert v5[:3] == v_, (y, m)
    j = [i for i in range(ov, ov + 45) if lines(f)[i].startswith("Average common shares outstanding")][0]
    r_, v_ = three(f, "Diluted", j, j + 4)
    TAB["shares"][y], ROWS["shares"][y] = {z: x / 1000 for z, x in zip(ys, v_)}, [r_]
    r_, v_ = three(f, "Provision for loan losses", ov, ov + 6)
    PROV[y] = dict(zip(ys, v_))
    for z in ys:
        assert TAB["revenue"][y][z] - TAB["expense"][y][z] - PROV[y][z] == TAB["pretax"][y][z], (y, z)
    assert not re.search(r"\bcyclical", " ".join(lines(f)), re.I), y      # the FY2012 10-K names a proposed "countercyclical capital buffer", a rule for banks, not its business

# the operating basis: FY2009's own release passes the one-off test; from 2010 the basis also leaves out the conduits' discount accretion
O09 = quote(FREL["Q4 2009"], "Operating-basis results for the full-year 2009 include earnings per share of $4.11 on revenue of $8.759 billion")
quote(FREL["Q4 2009"], "Diluted earnings per common share before extraordinary loss | 1.00 | (.01) | .99 | 3.46 | .65 | 4.11")
SEAM = quote(FREL["Q4 2009"], "going forward, we will report our operating-basis financial results excluding both merger and integration costs as well as the impact of conduit discount accretion")
quote(FREL["Q4 2009"], "operating-basis earnings per share would have been $3.32")
quote(FREL["Q4 2009"], "expects about $5.3 billion in total on a pre-tax basis to accrete into revenue over the life of the assets")
assert not re.search(r"\$ ?(4\.11|3\.32)\b", " ".join(lines(F[2009]))), "the FY2009 10-K prints EPS at GAAP only"
G0["COMPANY"][2009] = (4.11, "Q4 2009", "the added legal provision, the discount written off when the Treasury's investment was repaid, merger and integration costs and the revenue of the "
                                        "Federal Reserve's money market fund facility, before the extraordinary loss on the conduits")
COMPANY = G0["COMPANY"]

LEAD = {2009: "With $18.79 trillion of assets under custody and administration and $1.91 trillion of assets under management at year-end 2009, we are a leading specialist in meeting the "
              "needs of institutional investors worldwide.",
        2010: "With $21.53 trillion of assets under custody and administration and $2.01 trillion of assets under management at year-end 2010, we are a leading specialist in meeting the "
              "needs of institutional investors worldwide.",
        2011: "With $21.81 trillion of assets under custody and administration and $1.86 trillion of assets under management at year-end 2011, we are a leading specialist in meeting the "
              "needs of institutional investors worldwide.",
        2012: "With $24.37 trillion of assets under custody and administration and $2.09 trillion of assets under management as of December 31, 2012, we are a leading specialist in meeting "
              "the needs of institutional investors worldwide."}
FEE = {y: f"a 10% increase or decrease in worldwide equity {'valuations' if y == 2012 else 'values'} would result in a corresponding change in our total revenue of approximately 2%." for y in F}
CMP = {y: G0["CMP"] for y in (2009, 2010, 2011)}
CMP[2012] = "We operate in a highly competitive environment and face global competition in all areas of our business."
CLOUD = "We are currently creating a new technology platform, including transferring certain core software applications to a private cloud"
LST = "Our common stock is listed on the New York Stock Exchange under the ticker symbol STT."
for y, f in F.items():
    for x in (LEAD[y], FEE[y], CMP[y], LST):
        quote(f, x)
G0["LEAD"].update(LEAD)
G0["FEE"].update(FEE)
CLOUD_NOTE = {y: f"the FY{y} 10-K names the cloud only as technology the company itself adopts: '{CLOUD}'" for y in (2011, 2012)}
for y in CLOUD_NOTE:
    quote(F[y], CLOUD)


def norm_text(y):
    e = lambda z: TAB["eps"][G0["latest"]("eps", [z], PUB[y])][z]
    t = ("diluted EPS from continuing operations, each year from the latest 10-K that reports it, at the company's operating-basis figure where it leaves out one-off "
         "items alone: " + ", ".join(f"FY{z % 100:02d} ${COMPANY[z][0]:.2f} (GAAP ${e(z):.2f})" for z in sorted(COMPANY) if y - 9 <= z <= y))
    if y - 9 <= 2003:
        both = y - 9 <= 2002
        t += (f"; {'FY02 and FY03 keep the figures of their own 10-Ks' if both else 'FY03 keeps the figure of its own 10-K'}, because the next one also takes out the results of a "
              "business sold, which are no one-off")
    t += "; the 10-Ks since FY2007 print EPS at GAAP only, so FY07 and FY09 keep their Q4 releases' figures and FY08 the 8-K's of 2009-02-05"
    if y >= 2010:
        t += (f"; from 2010 the operating basis also leaves out the discount accretion on the former conduits' securities, a recurring item, so {'FY10 is' if y == 2010 else f'FY10-FY{y % 100:02d} are'} GAAP")
    return t


V = []
for y in F:
    G0["CMP"] = CMP[y]
    v = G0["vintage"](y)
    v["normalization"] = norm_text(y)
    pt, rv = TAB["pretax"][y][y], TAB["revenue"][y][y]
    label = "income before income taxes" + (" and the extraordinary loss" if y == 2009 else "")
    v["prev_fy_op_margin_note"] = v["prev_fy_pretax_margin_note"] = f"FY{y % 100:02d} {label} ${pt:,.0f}M / revenue ${rv:,.0f}M"
    if y in CLOUD_NOTE:
        v["cloud_note"] = CLOUD_NOTE[y]
    V.append(v)
G0["CMP"] = CMP[2009]
assert [v["eps_normalized"][str(y)] for y, v in zip(F, V)] == [4.11, 3.09, 3.79, 4.20]

# ── prints ──────────────────────────────────────────────────────────────────────
Q_END, PE = G0["Q_END"], G0["PE"]
MON = {1: "April", 2: "July", 3: "October", 4: "January"}
CUST = {"Q4 2009": "Includes assets under custody of $13,748 billion, $13,260 billion, and $12,041 billion, respectively", "Q1 2010": "Includes assets under custody of $14,058 billion, $13,748 billion, and $11,337 billion, respectively",
        "Q2 2010": "Includes assets under custody of $13,999 billion, $14,058 billion, and $12,337 billion, respectively", "Q3 2010": "Includes assets under custody of $14,860 billion, $13,999 billion, and $13,260 billion, respectively",
        "Q4 2010": "Includes assets under custody of $15,860 billion, $14,860 billion, and $13,748 billion, respectively", "Q1 2011": "Includes assets under custody of $16,692 billion, $15,860 billion, and $14,058 billion, respectively",
        "Q2 2011": "Includes assets under custody of $16,789 billion, $16,692 billion, and $13,999 billion, respectively", "Q3 2011": "Includes assets under custody of $15,714 billion, $16,789 billion, and $14,860 billion, respectively",
        "Q4 2011": "Includes assets under custody of $15.863 trillion, $15.714 trillion, and $15.860 trillion, respectively", "Q1 2012": "Includes assets under custody of $16.912 trillion, $15.863 trillion and $16.692 trillion, respectively",
        "Q2 2012": "Includes assets under custody of $16.387 trillion, $16.912 trillion, and $16.789 trillion, respectively"}
NOTES = {   # what the quarter's figures hold, with quotations from its own release
    "Q4 2009": ("net interest revenue includes the discount accretion on the consolidated conduit assets, as published; the year-ago quarter's expenses held $756 million of charges",
                ["a lower level of discount accretion ($230 million versus $279 million)", "Operating-basis earnings per common share in the fourth quarter of 2009 are $0.99 per share down 37.3% from $1.58 per share in the fourth quarter of 2008."]),
    "Q1 2010": ("as published, accretion in", ["First-quarter 2010 GAAP results included $212 million of discount accretion, as well as $13 million of merger and integration costs associated with acquisitions."]),
    "Q2 2010": ("expenses include the securities lending charge, as published; the year-ago EPS is before the extraordinary loss on the conduits",
                ["a pre-tax charge of $414 million, or $251 million after-tax, separately announced on July 7, 2010", "a one-time tax benefit of $180 million related to the restructuring of former non-U.S. conduit assets; and discount accretion of $172 million"]),
    "Q3 2010": ("the year-ago quarter is as the Q3 2009 10-Q restated it, with the legal provision of $250 million",
                ["discount accretion related to the former conduit assets of $189 million, or $0.23 per share, contributed to State Street’s capital strength"]),
    "Q4 2010": ("revenue includes the loss on the portfolio repositioning and expenses the restructuring charge, as published",
                ["These actions resulted in a loss of $0.67 per share resulting from a repositioning of the investment portfolio and a restructuring charge associated with a reduction in force and real estate consolidation of $0.21 per share.",
                 "GAAP results included discount accretion of $139 million, or $0.17 per share"]),
    "Q1 2011": ("as published, accretion in", ["First-quarter revenue for 2011 included $62 million, or $0.08 per share, of net interest revenue associated with discount accretion"]),
    "Q2 2011": ("the year-ago quarter's expenses held the securities lending charge of $414 million", ["Second-quarter 2011 revenue included $51 million, or $0.06 per share, of net interest revenue associated with discount accretion"]),
    "Q3 2011": ("as published, tax benefit and costs in", ["a discrete tax benefit of $91 million, or $0.18 per share, related to a restructuring of former non-U.S. conduit assets and $85 million, or $0.10 per share, attributable to acquisition and restructuring costs"]),
    "Q4 2011": ("the year-ago quarter's revenue held the loss on the portfolio repositioning", ["additional expense control measures designed to better calibrate the Company’s expenses to its outlook for its capital markets-facing businesses in 2012, which resulted in pre-tax charges of $120 million ($0.15 per share)."]),
    "Q1 2012": ("as published, costs in", ["State Street recorded $21 million ($0.03 per share) of pre-tax acquisition and restructuring costs and $15 million ($0.02 per share) for litigation-related settlements during the first quarter."]),
    "Q2 2012": ("revenue includes a loss on Greek securities sold, as published", []),
    "Q3 2012": ("total expenses are net of a recovery, as published", []),
    "Q4 2012": ("the quarter holds the hedge fund administrator bought on October 15, 2012, and staff reduction costs, as published",
                ["The acquired Goldman Sachs Administration Services (GSAS) business contributed $24 million to revenues"]),
    "Q1 2013": ("growth rates carry the acquisition of October 15, 2012, as published", []),
    "Q2 2013": ("growth rates carry the acquisition of October 15, 2012, as published", []),
    "Q3 2013": ("growth rates carry the acquisition of October 15, 2012, as published; the year-ago quarter's expenses held the recovery on claims against Lehman Brothers",
                ["The third quarter of 2012 included a net after-tax benefit of $166 million, the majority of which pertained to recoveries associated with the 2008 Lehman Brothers bankruptcy."]),
}
TQ = {"Q2 2012": (FREL, "loss from sale of Greek investment securities of $46 million"), "Q3 2012": (FTAB, "Reflected a benefit related to claims associated with the Lehman Brothers bankruptcy."),}


def table(f, q):
    """The statement of income of a release: every line for (quarter, prior quarter, year-ago), and the full year in a Q4 release."""
    three_col = q in TWO
    top = first(f, r"^Cash Dividends Declared Per")
    h = [i for i in range(max(0, top - 30), top) if re.match(r"Total Revenue \|", lines(f)[i], re.I) and len(numbers(lines(f)[i][13:])) >= 3][-1]
    head, rows, d, fy = numbers(lines(f)[h][13:])[:3], {"headline": lines(f)[h]}, {}, {}
    a = [i for i in range(top, len(lines(f))) if re.match(r"Servicing fees \|", lines(f)[i])][0]
    end = [i for i in range(a, len(lines(f))) if re.match(r"Diluted \|", lines(f)[i]) and numbers(lines(f)[i][7:])[0] > 1000][0] + 1

    def pick(m, rx, need=True):
        for i in range(a, end):
            k = re.match(rx + r" \|", lines(f)[i])
            v = numbers(lines(f)[i][k.end():]) if k else []
            if m == "shares" and v and v[0] < 1000:
                continue
            if v:
                rows[m] = lines(f)[i]
                d[m] = [v[0], v[2] if three_col else v[1]]
                if q.startswith("Q4"):                                    # the year and the year before: after the quarter's columns, growth rates between
                    fy[m] = v
                return
        assert not need, (q, m)
        d[m] = [0.0, 0.0]

    for m, rx, need in (("fees", "Servicing fees", True), ("mgmt", "Management fees", True), ("revenue", "Total revenue", True), ("provision", "Provision for loan losses", False),
                        ("expense", "Total expenses", True), ("pretax", "Income before income tax expense( and extraordinary loss)?", True), ("tax", r"Income tax expense( \(benefit\))?", True),
                        ("shares", "Diluted", True)):
        pick(m, rx, need)
    assert [head[0], head[2]] == d["revenue"], (q, head, d["revenue"])
    for k in (0, 1):
        assert abs(d["revenue"][k] - d["expense"][k] - d["provision"][k] - d["pretax"][k]) <= 1, (q, k, d)
    return d, head, rows, fy, h


def full_year(y, q, d, rows, fy, eps_gaap, src):
    """The year's actuals from the Q4 release's year columns."""
    want = {m: TAB[m][y] for m in ("revenue", "expense", "pretax", "tax")}
    got = {}
    for m in want:                                                       # the two year figures stand next to each other in the row
        v = fy[m]
        hit = [i for i in range(2, len(v) - 1) if v[i] > 400 and v[i + 1] > 400]
        got[m] = (v[hit[0]], v[hit[0] + 1])
    lab = f"FY{y % 100:02d}"
    (rev1, rev0), pt, tax = got["revenue"], got["pretax"][0], got["tax"][0]
    sh = [x for x in fy["shares"]][-2]
    m = r2(pt / rev1 * 100)
    mnote = f"{lab} income before income taxes{' and the extraordinary loss' if y == 2009 else ''} ${pt:,.0f}M / revenue ${rev1:,.0f}M ({src})"
    what = COMPANY.get(y)
    eps = what[0] if what else eps_gaap
    note = (f"{lab} ${eps:.2f}, the company's operating-basis figure in the {src}, without {what[2]} (GAAP ${eps_gaap:.2f})" if what else
            f"{lab} ${eps:.2f}, GAAP ({src}): the company's operating basis also leaves out the discount accretion on the former conduits' securities, a recurring item")
    if what is None:
        assert re.search("accretion", " ".join(lines(FREL[q]) + lines(FTAB[q])))
    return dict(fy=y, fy_label=lab, eps_normalized=eps, eps_gaap=eps_gaap, revenue_usd_b=round(rev1 / 1000, 3), diluted_shares_m=round(sh / 1000, 3), normalization_note=note,
                op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, sales_growth=r1(pct(rev0, rev1)), tax_rate=round(tax / pt, 4),
                tax_note=f"{lab} income taxes ${tax:,.0f}M on pre-tax ${pt:,.0f}M", rows=[rows[m_] for m_ in ("revenue", "expense", "pretax", "tax", "shares")])


prints = []
for q in REL:
    f, t, qn, fy_ = FREL[q], FTAB[q], int(q[1]), int(q[3:])
    d, head, rows, fyv, h = table(t, q)
    top = first(t, r"^Cash Dividends Declared Per")
    for i in range(h, top):
        if re.match(r"Diluted Earnings Per Common Share( Before Extraordinary Loss)? \|", lines(t)[i], re.I):
            rows["eps"], ve = lines(t)[i], numbers(lines(t)[i].split("|", 1)[1])[:3]
            break
    if q in CUST:
        rows["custody"] = quote(f, CUST[q])
        va = [float(x.replace(",", "")) for x in re.findall(r"\$([\d.,]+\d) (?:trillion|billion)", CUST[q])]
        va = [x / 1000 if x > 1000 else x for x in va]
    else:
        rows["custody"] = [x for x in lines(t) if x.startswith("Total Assets Under Custody |")][0]
        va = [x / 1000 for x in numbers(rows["custody"].split("|", 1)[1])]
    assert len(va) == 3
    rows["aum"], vm = cells(t, r"Assets Under Management (\(AUM\) )?\(in trillions\)", 3)
    raw = dict(revenue_m=head[0], revenue_m_prior=head[2], revenue_prev_q_m=head[1], custody_t=va[0], custody_t_prior=va[2], aum_t=vm[0])
    for m, k in (("expense", "expense_m"), ("fees", "fees_m"), ("mgmt", "mgmt_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
        raw[k], raw[k + "_prior"] = d[m]
    if q in FQ:                                                          # the 10-Q's own statement of income matches the release: no quarter is restated by it
        g = FQ[q]
        for lab, want in (("Servicing fees", d["fees"]), ("Total revenue", d["revenue"]), ("Total expenses", d["expense"]), ("Diluted( |$|\\|)", [ve[0], ve[2]])):
            assert any(re.match(lab, x) and "|" in x and numbers(x.split("|", 1)[1])[:2] == want for x in lines(g)), (q, lab, want)
    pub = SRC[S[q]]["published"]
    quote(f, f"{MON[qn]} {int(pub[8:])}, {pub[:4]}")                      # every release is dated the day its 8-K was accepted
    issued = f"{MON[qn][:3]} {int(pub[8:])}"
    assert "before the open" in SRC[S[q]]["filed"], q
    for x in rows.values():
        CHECK.setdefault(f if x == CUST.get(q) else t, []).append(x)
    p = dict(quarter=q, fy=fy_, q=qn, published=pub, source=S[q], raw=raw, **derived(raw), eps_q=ve[0], eps_q_prior=ve[2], diluted_shares_m=round(d["shares"][0] / 1000, 3), rows=rows,
             release=issued, period_end=f"{fy_}-{PE[qn]}", release_time=f"dated {issued}, {fy_ + (1 if qn == 4 else 0)}; filed with the 8-K {SRC[S[q]]['filed']}")
    p.update(G0["notes"](p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy_ + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(f, x)
    if q in TQ:
        qs = qs + [quote(TQ[q][0][q] if TQ[q][1] in " ".join(lines(TQ[q][0][q])) else t, TQ[q][1])]
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        ef = [numbers(x.split("|", 1)[1])[0] for x in lines(t)[top:top + 45] if re.match(r"Diluted Earnings Per Common Share( Before Extraordinary Loss)? \|", x, re.I)][0]
        p["fy_actual"] = full_year(fy_, q, d, rows, fyv, ef, f"{q} release")
        v = V[[2009, 2010, 2011, 2012].index(fy_)]                       # the 10-K that follows confirms every figure
        a = p["fy_actual"]
        assert (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"], a["pretax_margin"], a["tax_rate"]) == (
            v["eps_normalized"][str(fy_)], v["revenue_usd_b"][str(fy_)], v["diluted_shares_m"][str(fy_)], v["prev_fy_pretax_margin"], v["tax_rate"]), (q, a)
        assert ef == TAB["eps"][fy_][fy_]
    prints.append(p)

# ── goals: one quarter's revenue in numbers; everything else is words, or on a basis that leaves out a recurring item ───────────────────
G = []


def guide(key, fy, text, quotes, f=None, **kw):
    for x in quotes:
        quote(f or FREL.get(key) or FO[key], x)
    G.append(dict(published=SRC[S[key]]["published"], source=S[key], fy=fy, text=text, quotes=quotes, **kw))


SLIGHT = "words, on an operating basis that also leaves out the discount accretion, a recurring item"
guide("Q4 2009", 2010, "'Including discount accretion associated with the former conduit assets, we expect operating-basis earnings per share in 2010 to be modestly below the lower end of our 10 to 15 "
      "percent range' and, without the accretion, 'only slightly above the level of 2009' ($3.32): words, a one-sided bound, and from 2010 on an operating basis that also leaves out the accretion, a "
      "recurring item (Q4 2009 release)",
      ["Including discount accretion associated with the former conduit assets, we expect operating-basis earnings per share in 2010 to be modestly below the lower end of our 10 to 15 percent range",
       "We expect our 2010 operating-basis earnings per share, excluding merger and integration costs and conduit discount accretion, to be only slightly above the level of 2009"])
guide("Q1 2010", 2010, f"'slightly higher than the operating-basis $3.32 per share last year, excluding discount accretion': {SLIGHT} (Q1 2010 release)",
      ["our operating-basis earnings per share will be slightly higher than the operating-basis $3.32 per share last year, excluding discount accretion"])
q209 = [p for p in base["prints"] if p["quarter"] == "Q2 2009"][0]["raw"]["revenue_m"]
gr = r1(pct(q209, 2300))
guide("lending", 2010, f"revenue of $2.3 billion and earnings per share of $0.87 expected for the second quarter just ended, {gr:+g}% on Q2 2009's ${q209:,.0f} million; for the year only words, "
      "'slightly higher' than $3.32 on an operating basis that leaves out the discount accretion (8-K of 2010-07-07)",
      ["State Street expects to report revenue of $2.3 billion and earnings per share of $0.87 for the second quarter of 2010"],
      quarter="Q2 2010", revenue_m=2300.0, revenue_base_m=q209, rev_growth=[gr, gr], rev_mid=gr)
guide("Q2 2010", 2010, f"'slightly higher than the operating-basis $3.32 per share reported last year': {SLIGHT} (Q2 2010 release)",
      ["our operating-basis earnings per share, which exclude discount accretion, will be slightly higher than the operating-basis $3.32 per share reported last year"])
guide("Q3 2010", 2010, f"'slightly above the adjusted operating-basis $3.32 per share recorded last year': {SLIGHT} (Q3 2010 release)",
      ["our operating-basis earnings per share, which exclude discount accretion, will be slightly above the adjusted operating-basis $3.32 per share recorded last year"])
guide("reposition", 2010, f"'slightly above the adjusted operating-basis earnings per share recorded last year': {SLIGHT} (8-K of 2010-12-09)",
      ["The Company continues to expect full-year 2010 operating-basis earnings per share to be slightly above the adjusted operating-basis earnings per share recorded last year"])
guide("Q4 2010", 2011, "for 2011 'increased regulatory costs, as well as lower net interest revenue': words (Q4 2010 release)", ["we expect increased regulatory costs, as well as lower net interest revenue in 2011"])
guide("forum11", 2011, "'Continued strength in servicing fee revenue' and 'Modest improvement in management fee revenue' in 2011: words (forum slides of 2011-02-10)",
      ["Continued strength in servicing fee revenue", "Modest improvement in management fee revenue as investors begin to re-risk"])
guide("forum12", 2012, "'assuming modest revenue growth' in 2012: words (forum slides of 2012-02-09)", ["Reduce compensation-to-revenue ratio by about 100 basis points, assuming modest revenue growth"])
guide("Q1 2012", 2012, "'assuming a modest increase in 2012 operating-basis revenue': words (Q1 2012 release)", ["assuming a modest increase in 2012 operating-basis revenue"])
S["deck13"], FO["deck13"] = S["Q4 2012"], doc(REL["Q4 2012"], "EX-99.3__")
guide("deck13", 2013, "'Operating-basis net interest revenue to be constrained' and 'Achieve positive operating leverage on a full-year basis' in 2013: words (slides of 2013-01-18)",
      ["Operating-basis net interest revenue to be constrained", "Achieve positive operating leverage on a full-year basis"])
G.sort(key=lambda g: g["published"])

# ── dividends, tier 1 ratios, capital actions, notices (text) ─────────────────────────────────────
dividends = []
RATE = {"Q4 2009": .01, "Q1 2010": .01, "Q2 2010": .01, "Q3 2010": .01, "Q4 2010": .01, "Q1 2011": .18, "Q2 2011": .18, "Q3 2011": .18, "Q4 2011": .18, "Q1 2012": .24, "Q2 2012": .24, "Q3 2012": .24,
        "Q4 2012": .24, "Q1 2013": .26, "Q2 2013": .26, "Q3 2013": .26}
last = .01
for q, f in FTAB.items():
    r_, v_ = cells(f, r"Cash Dividends Declared Per Common Share", 3)
    assert v_[0] == RATE[q], (q, v_)
    if v_[0] != last:
        last = v_[0]
        dividends.append(dict(published=SRC[S[q]]["published"], quarterly=last, source=S[q], note=f"${last:.2f} a quarter ({q} release: cash dividends declared per share)", row=r_))
tier1 = []
for q, f in FTAB.items():
    r_, v_ = cells(f, r"Tier 1 risk-based capital(?= \|)", 3)
    end = f"{Q_END[int(q[1])]} {PE[int(q[1])][3:]}, {q[3:]}"
    tier1.append(dict(published=SRC[S[q]]["published"], source=S[q], ratio=v_[0], as_of=end, row=r_))
for y in F:
    r_, v_ = cells(F[y], r"Tier 1 risk-based capital(?= \|)", 5)
    tier1.append(dict(published=PUB[y], source=S[y], ratio=v_[0], as_of=f"December 31, {y}", row=r_))
tier1.sort(key=lambda x: x["published"])

CQ = {"Q1 2011": ["we increased our quarterly dividend to $0.18 per share and our Board authorized the purchase of up to $675 million of our common stock in 2011."],
      "Q1 2012": ["the Board of Directors approved a new common stock purchase program authorizing the purchase of up to $1.8 billion of our common stock through March 31, 2013."],
      "prefc": ["issued and sold 20,000,000 depositary shares", "(equivalent to $25 per Depositary Share)"],
      "Q1 2013": ["the Board of Directors approved a new common stock purchase program authorizing the purchase of up to $2.1 billion of our common stock through March 31, 2014"]}
capital = []
for k, qs in CQ.items():
    for x in qs:
        quote(FO.get(k) or FREL[k], x)
    d_ = SRC[S[k]]["published"]
    capital.append(dict(published=d_, source=S[k], text=" ".join(f"'{x}'" for x in qs) + (f" (8-K, {d_})" if k in FO else f" ({k} release)")))
CAL = {2009: "The California Attorney General asserts that the pricing of certain foreign exchange transactions for these pension plans was not consistent with the terms of the applicable custody contracts",
       2010: "The California Attorney General has asserted that the pricing of certain foreign exchange transactions for these pension plans was not consistent with the terms of the applicable custody contracts",
       2011: "The California Attorney General has asserted that the rates at which these plans executed indirect foreign exchange transactions were not consistent with the terms of the applicable custody contracts",
       2012: "The California Attorney General has asserted that the rates at which these plans executed indirect foreign exchange transactions were not consistent with the terms of the applicable custody contracts"}
NQ = {"settle": ["it has entered into settlements with the Securities and Exchange Commission (the “SEC”), the Massachusetts Attorney General and the Massachusetts Securities Division",
                 "State Street’s previously established legal reserve will fully cover the cost of the settlements."],
      2009: [CAL[2009]], "Q1 2010": ["We closed the Mourant International Finance Administration acquisition in early April"],
      "isp_done": ["State Street Corporation completed its previously announced acquisition of Intesa Sanpaolo’s Securities Services business (“ISPSS”) for €1.28 billion in cash"],
      "lending": ["after-tax charge of $251 million, or $0.50 per share, and a one-time tax benefit of $180 million, or $0.36 per share"],
      "program": ["State Street Corporation announced a planned global multi-year program designed to enhance service excellence and innovation",
                  "impacting approximately 1,400 employees or 5% of State Street’s workforce"],
      "reposition": ["selling investment securities of approximately $11 billion.", "The transaction will result in a pre-tax and after-tax loss of approximately $350 million"],
      "Q4 2010": ["In January 2011, we closed the acquisition of Bank of Ireland Asset Management (BIAM)"], 2010: [CAL[2010]],
      "Q4 2011": ["additional expense control measures designed to better calibrate the Company’s expenses to its outlook for its capital markets-facing businesses in 2012"],
      "prudential": ["State Street estimates that its exposure under the Prudential and three other lawsuits may be, in the aggregate, in a range from $0 to approximately $90 million."], 2011: [CAL[2011]],
      "gsas": ["it has agreed to acquire Goldman Sachs Administration Services, a leading hedge fund administrator, from The Goldman Sachs Group, Inc. in a cash transaction with a total purchase price of $550 million"],
      "gsas_done": ["On October 15, 2012, State Street Corporation completed its acquisition of Goldman Sachs Administration Services"],
      "cuts13": ["will involve the reduction of approximately 630 positions worldwide."], 2012: [CAL[2012]]}
notices = []
for k, qs in NQ.items():
    path = FO.get(k) or FREL.get(k) or F[k]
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
    j = [i for i, x in enumerate(lines(f)) if re.match(r"High \|", x) and len(numbers(x.split("|", 1)[1])) == 8][-1]
    for kind in ("High", "Low", "Close"):
        r_, v_ = row(f, kind, 8, j, j + 3) if any(lines(f)[i].startswith(kind + " |") for i in range(j, j + 3)) else (None, [])
        for i, w in enumerate(v_):
            G0["match"](f"FY{y} 10-K", y - i // 4, 4 - i % 4, kind.lower(), w)
for q, f in FTAB.items():
    G0["match"](f"{q} release", int(q[3:]), int(q[1]), "close", cells(f, r"Closing Price Per Share of Common Stock \(at quarter[- ]end\)", 3)[1][0])
assert not [x for x in odd if x[3] == "close"], odd

# ── the sheet: every earlier fact unchanged, this range's appended ─────────────────────────────────
facts = dict(base)
facts["_doc"] = base["_doc"].replace("generated by retro/generators/stt/gen_stt.py from", "generated by retro/generators/stt/gen_stt.py (2008-2009) and gen_stt_2010.py (2010-2013) from")
assert facts["_doc"] != base["_doc"]
facts["sources"] = SRC
for k, add in (("history_vintages", V), ("prints", prints), ("guides", G), ("dividends", dividends), ("tier1", tier1), ("capital", capital), ("notices", notices)):
    assert all(x["published"] > "2009-12-31" for x in add), k
    facts[k] = base[k] + add
facts["price_basis_2010"] = (f"{n_ok['before'] + n_ok['after'] + n_ok['closes']} printed prices of 2008-2013 match Yahoo's series within two cents; {len(odd)} quarterly highs or lows do not"
                             + (f" (the largest gap is {max(abs(x[4] - x[5]) for x in odd):.2f} dollars)" if odd else "") + ", and every close does.")
new = json.loads(json.dumps(facts, ensure_ascii=False))
for k, v in base.items():                                                # asserted: 2008-2009 is a prefix of the new sheet
    if k == "_doc":
        continue
    assert (new[k][:len(v)] == v) if isinstance(v, list) else ({x: new[k][x] for x in v} == v) if isinstance(v, dict) else new[k] == v, k
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(B.checklist or os.path.join(os.path.abspath(B.filings), "checklist_stt_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(OUT, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings; printed prices matched", n_ok, "not matched", odd)
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")),
          p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized"))
for g in G:
    print(g["published"], g["fy"], g.get("rev_growth"), g["text"][:90])
for x in dividends + capital + notices:
    print(x["published"], x.get("quarterly"), x.get("text", "")[:110])
print([(t["published"], t["ratio"]) for t in tier1])
for s_ in NEW:
    print(s_, SRC[s_]["published"], SRC[s_]["filed"], SRC[s_]["title"][26:])
