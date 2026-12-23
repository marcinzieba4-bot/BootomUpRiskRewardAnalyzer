#!/usr/bin/env python3
"""
Extend retro/facts/KMB.json with 2022-2026 from Kimberly-Clark Corporation's own SEC filings (CIK 55785).

    python3 -I retro/generators/kmb/gen_kmb_2022.py --filings <dir> [--sheet retro/facts/KMB.json] [--check]

<dir> is the edgar.py download folder with the 8-Ks, 10-Qs and 10-Ks of 2022-01-01 to 2026-12-22 (retro/README.md, "KMB 2022-2026", lists the
commands). The sibling of gen_kmb_2018.py: every fact published before 2022-01-01 is asserted unchanged (BASE_SHA), the facts of 2022-2026
are appended in date order. Every figure is read from its own labelled row (kept in the fact), every rate and margin is computed here and
again by the builder, every quotation is asserted verbatim and written to <dir>/checklist_kmb_2022.json for retro/tools/verbatim.py.
--check compares with the sheet on disk and writes nothing.

New in these years (retro/README.md, "KMB 2022-2026"): the 10-Ks give no five-year table, so each supplies its income statement's three years; EPS
guided as growth (2023) and only in words (2024 on); a guided step of the operating margin (2023); three recasts (new segments, 2024-12-11; the
international tissue and professional business as discontinued operations, 2025-07-25 and 2025-12-04), each a vintage of its own; that business's
exit into a joint venture, from whose first filing (2026-08-04) the EPS from 2022 are from continuing operations; the listing's move to Nasdaq;
the Kenvue agreement and its completion, text only.
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_kmb import CHECK, M, URL, Filing, g1, mg, nums  # noqa: E402

START = "2022-01-01"
BASE_SHA = "f4dccec8c74790db737ef58666e396847147b908e0481e987e42fd1d33bfcbb5"      # the 2008-2021 facts (everything but _doc)
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings", "distributions", "spin_off_updates",
         "deal_updates")


def base_of(facts):
    """The sheet's facts published before START, and their hash (a list that is new in this range is left out of it)."""
    f = json.loads(json.dumps(facts))
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in LISTS:
        f[k] = [x for x in f.get(k, []) if x["published"] < START]
    h = {k: v for k, v in f.items() if k not in ("_doc", "deal_updates")}
    assert not f["deal_updates"]
    return f, hashlib.sha256(json.dumps(h, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


A_, B_, C_ = "0000055785-", "0001628280-", "0001104659-"
REL = {"Q4 2021": (A_ + "22-000006", "2022-01-26", "08:07"), "Q1 2022": (A_ + "22-000032", "2022-04-22", "08:22"),
       "Q2 2022": (A_ + "22-000053", "2022-07-26", "08:19"), "Q3 2022": (A_ + "22-000073", "2022-10-25", "07:56"),
       "Q4 2022": (A_ + "23-000005", "2023-01-25", "08:24"), "Q1 2023": (A_ + "23-000027", "2023-04-25", "08:02"),
       "Q2 2023": (A_ + "23-000053", "2023-07-25", "07:51"), "Q3 2023": (A_ + "23-000061", "2023-10-24", "07:53"),
       "Q4 2023": (A_ + "24-000006", "2024-01-24", "07:05"), "Q1 2024": (A_ + "24-000053", "2024-04-23", "07:05"),
       "Q2 2024": (A_ + "24-000081", "2024-07-23", "06:32"), "Q3 2024": (A_ + "24-000091", "2024-10-22", "06:37"),
       "Q4 2024": (A_ + "25-000005", "2025-01-28", "06:40"), "Q1 2025": (A_ + "25-000034", "2025-04-22", "07:04"),
       "Q2 2025": (A_ + "25-000076", "2025-08-01", "06:34"), "Q3 2025": (B_ + "25-047278", "2025-10-30", "06:32"),
       "Q4 2025": (B_ + "26-003514", "2026-01-27", "06:37"), "Q1 2026": (B_ + "26-027718", "2026-04-28", "06:33"),
       "Q2 2026": (B_ + "26-052113", "2026-08-04", "06:33"), "Q3 2026": (B_ + "26-070514", "2026-11-05", "06:33")}
# (accession, date it counts from, time, and the filing day where that is earlier)
KS = {"2021": (A_ + "22-000010", "2022-02-11", "16:44", "2022-02-10"), "2022": (A_ + "23-000012", "2023-02-09", "10:51"),
      "2023": (A_ + "24-000018", "2024-02-08", "14:51"), "2024": (A_ + "25-000013", "2025-02-13", "14:18"),
      "2025": (B_ + "26-007567", "2026-02-12", "13:06")}
# (accession, date, time, filing day where earlier or None, title, what it supports)
EK = {"segments": (A_ + "24-000107", "2024-12-11", "16:10", "2024-12-10", "Kimberly-Clark 8-K of 2024-12-10 (Item 8.01)",
                   "2021-2023 segment net sales under the segments of the fourth quarter of 2024"),
      "nasdaq": (A_ + "25-000051", "2025-05-19", "09:09", None, "Kimberly-Clark 8-K of 2025-05-19 (Item 3.01)",
                 "the transfer of the listing from the NYSE to Nasdaq on 2025-05-30"),
      "ifp": (C_ + "25-056662", "2025-06-05", "07:06", None, "Kimberly-Clark 8-K of 2025-06-05 (Items 7.01, 8.01)",
              "the joint venture agreement for the international tissue and professional business"),
      "recast": (A_ + "25-000071", "2025-07-25", "09:07", None, "Kimberly-Clark 8-K of 2025-07-25 (Item 7.01)",
                 "2023 and 2024 with the international tissue and professional business as discontinued operations"),
      "kenvue": (C_ + "25-105220", "2025-11-03", "07:04", None, "Kimberly-Clark 8-K of 2025-11-03 (Item 1.01)", "the merger agreement with Kenvue Inc."),
      "recast10k": (B_ + "25-055209", "2025-12-04", "06:06", None, "Kimberly-Clark 8-K of 2025-12-04 (Item 8.01)",
                    "the FY2024 10-K's statements for 2022-2024 with the same business as discontinued operations"),
      "ifp_done": (B_ + "26-052348", "2026-08-04", "13:24", None, "Kimberly-Clark 10-Q for the quarter ended 2026-06-30",
                   "the completion of the joint venture transaction on 2026-07-01"),
      "kenvue_done": (C_ + "26-120990", "2026-11-02", "09:10", None, "Kimberly-Clark 8-K of 2026-11-02 (Item 2.01)", "the completion of the Kenvue acquisition")}
ORG = {"Q4 2021": "organic sales growth of 3 percent", "Q1 2022": "organic sales growth of 10 percent", "Q2 2022": "organic sales growth of 9 percent",
       "Q3 2022": "organic sales growth of 5 percent", "Q4 2022": "organic sales growth of 5 percent", "Q1 2023": "organic sales growth of 5 percent",
       "Q2 2023": "organic sales growth of 5 percent", "Q3 2023": "organic sales growth of 5 percent", "Q4 2023": "organic sales growth of 3 percent",
       "Q1 2024": "organic sales growth of 6 percent", "Q2 2024": "organic sales growth of 4 percent", "Q3 2024": "organic sales growth of 1 percent",
       "Q4 2024": "organic sales growth of 2.3 percent", "Q1 2025": "an organic sales decline of 1.6 percent", "Q2 2025": "organic sales growth of 3.9 percent",
       "Q3 2025": "organic sales growth of 2.5 percent", "Q4 2025": "organic sales growth of 2.1 percent", "Q1 2026": "organic sales growth of 2.5 percent",
       "Q2 2026": "organic sales growth broadly in line with the prior year", "Q3 2026": "organic sales declined 1.3 percent"}
MONTHS = {1: "January - March", 2: "April - June", 3: "July - September", 4: "October - December"}
END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
NS, GP, OP = r"Net [Ss]ales \|", r"Gross [Pp]rofit \|", r"Operating [Pp]rofit \|"
EPSALL = r"Diluted [Ee]arnings [Pp]er [Ss]hare(\(a\))? \|"
STMT = r"^(CONDENSED )?CONSOLIDATED (INCOME STATEMENT|STATEMENTS OF INCOME)"
PRETAX = r"Income (from Continuing Operations )?Before Income Taxes and Equity Interests \|"
SEG = ("Personal Care", "Consumer Tissue", "K-C Professional")
NSEG = {"NA": "North America", "IPC": "International Personal Care", "IFP": "International Family Care and Professional"}
W3 = r"[\d,]+ \| [\d,]+ \| [\d,]+$"
CAUSES = (("ex", r"Acquisition|Exited|Divestitures"), ("vol", "Volume"), ("price", r"Net ?Price|Price"), ("mix", "Mix"), ("cur", "Currency"),
          ("tot", "Total"), ("org", "Organic"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(HERE, "..", "..", "facts", "KMB.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    disk = open(a.sheet, encoding="utf-8").read()
    facts, sha = base_of(json.loads(disk))
    assert sha == BASE_SHA, ("a fact of 2008-2021 changed", sha)
    assert len(facts["sources"]) == 88
    v0 = facts["history_vintages"][-1]
    src_no = [len(facts["sources"])]

    def src(published, filed, title, acc, supports):
        src_no[0] += 1
        n = f"KC{src_no[0]}"
        facts["sources"][n] = {"published": published, "filed": filed, "title": title, "url": URL.format(nodash=acc.replace("-", ""), acc=acc),
                               "supports": supports}
        return n

    P, PS, K, S, E, ES, when = {}, {}, {}, {}, {}, {}, {}
    for kind, key, x in sorted([("rel", q, x) for q, x in REL.items()] + [("10-K", y, x) for y, x in KS.items()]
                               + [("other", k, x) for k, x in EK.items()], key=lambda z: (z[2][1], z[2][2])):
        acc, pub, t = x[:3]
        filed = x[3] if len(x) > 3 else None
        acc_txt = (f"accepted {filed} {t} ET, after the close: counts from {pub}" if filed else
                   f"accepted {pub} {t} ET, " + ("before the open" if t < "09:30" else "during the session"))
        assert bool(filed) == (t >= "16:00")
        if kind == "rel":
            assert t < "09:30"
            P[key] = Filing(a.filings, acc, "EX-99.1__*rows.txt")
            when[key] = (acc_txt, "public before that day's open")
            PS[key] = src(pub, acc_txt, f"Kimberly-Clark {key} earnings release (8-K)", acc,
                          "the income statement, the changes in sales by cause, the adjusted figures, the outlook")
        elif kind == "10-K":
            K[key] = Filing(a.filings, acc, "10-K__*rows.txt")
            S[key] = src(pub, acc_txt, f"Kimberly-Clark FY{key} 10-K", acc, "three years of statements, the segments, the risk factors")
        else:
            pat = {"recast": "EX-99.1__*rows.txt", "recast10k": "EX-99.1__*rows.txt", "ifp_done": "10-Q__*rows.txt"}.get(key, "8-K__*rows.txt")
            E[key], ES[key] = Filing(a.filings, acc, pat), src(pub, acc_txt, x[4], acc, x[5])

    # ── the 10-Ks' income statements: {10-K: {year: value}}, EPS as reported attributable to Kimberly-Clark ──
    SEL, ROWS, SH = {}, {}, {}

    def three(f, key, n, label):
        SEL[label] = {}
        for k, rx in (("sales", r"Net Sales \| " + W3), ("gross", r"Gross Profit \| " + W3), ("op", r"Operating Profit \| " + W3),
                      ("eps", r"(Diluted|Diluted Earnings per Share) \| \d\.\d\d \| \d\.\d\d \| \d\.\d\d$")):
            i = f.at(r"^(CONSOLIDATED|Consolidated) (INCOME STATEMENT|STATEMENTS? OF INCOME|Statements? of Income|Income Statement)")
            ln, v = f.row(rx, i)
            SEL[label][k], ROWS[label, k] = {n - j: x for j, x in enumerate(v)}, ln
        ln, v = f.row(r"Diluted \| [34]\d\d\.\d")
        assert len(v) == 3
        for j, x in enumerate(v):
            SH[n - j, label] = (x, ln)
    for fy, f in K.items():
        assert re.search(r"^ITEM 6\. (SELECTED FINANCIAL DATA|\[RESERVED\])$", f.text, re.M) and (fy > "2023" or "Intentionally Omitted" in f.text), (fy, "Item 6")
        three(f, fy, int(fy), fy)
    three(E["recast10k"], None, 2024, "recast10k")
    for fy in ("2022", "2023", "2024"):                       # a later 10-K repeats the earlier ones' figures until the recast
        for k in ("sales", "gross", "op", "eps"):
            for y in (int(fy) - 1, int(fy) - 2):
                if str(y) in SEL:
                    assert SEL[fy][k][y] == SEL[str(y)][k][y], (fy, k, y)
    for y in (2024, 2023):
        assert SEL["2025"]["sales"][y] == SEL["recast10k"]["sales"][y] and SEL["2025"]["eps"][y] == SEL["2024"]["eps"][y] == SEL["recast10k"]["eps"][y]

    # ── the recast 8-K of 2025-07-25: 2023, 2024 and the quarters without the international tissue and professional business ──
    R1 = E["recast"]
    iq = R1.at(r"^March 31 \| December 31")
    (r_s, rs), (r_e, re_), (r_t, rt), (r_q, rq) = (R1.row(NS), R1.row(PRETAX), R1.row(r"Provision for income taxes \|"), R1.row(NS, iq))
    r_ao, rao = R1.row(r"Adjusted Operating Profit \|")
    assert rs == [SEL["recast10k"]["sales"][y] for y in (2024, 2023)]
    seg = R1.at(r"^Segment Reporting")
    RG = {k: R1.row(k + r" \|", seg) for k in ("NA", "IPC")}
    RCO = R1.row(r"Corporate & Other\(b\) \|", seg)

    # ── adjusted figures of a release for this quarter (0) and the year-ago one (1), or the year (2) and the one before (3) ──
    def table(q, head):
        """A release's table for one period (to Q3 2024), None where it has none (nothing was adjusted)."""
        f = P[q]
        i0 = f.at(r"^NON-GAAP RECONCILIATIONS")
        hit = [i for i, ln in enumerate(f.lines[i0:], i0) if ln.strip().lower() == head.lower() and re.search(r"As ?Adjusted", f.lines[i + 1])]
        if not hit:
            return None
        i = hit[0]
        e = next(j for j in range(i + 2, i + 40) if re.match(r"(\w+ [Mm]onths [Ee]nded|Non-GAAP financial|Unaudited|\(a\))", f.lines[j]))
        out = {"rows": []}
        for k, rx in (("gross", GP), ("op", OP), ("eps", EPSALL)):
            if any(re.match(rx, ln) for ln in f.lines[i:e]):
                r, v = f.row(rx, i, e)
                out[k], out[k + "_r"] = v[-1], v[0]
                out["rows"].append(r)
            else:                                              # the items adjusted leave this line alone
                assert k != "eps", (q, head)
                out[k] = out[k + "_r"] = None
        return out

    def adjusted(q, col, eps_rx):
        """The same from the rows of a release from Q4 2024 on."""
        f, out = P[q], {"rows": []}
        for k, rx, rep in (("gross", r"Adjusted Gross Profit \|", GP), ("op", r"Adjusted Operating Profit \|", OP), ("eps", *eps_rx)):
            i = next(j for j, ln in enumerate(f.lines) if re.match(rx, ln))
            r, v = f.row(rx)
            j = max(j for j in range(i) if re.match(rep, f.lines[j]))
            r0, v0_ = f.row(rep, j, j + 1)
            out[k], out[k + "_r"] = v[col], v0_[col]
            out["rows"].append(r)
        return out
    ATT = (r"Adjusted Earnings per Share( Attributable to Kimberly-Clark)?(\(a\))? \|", r"Diluted Earnings per Share( Attributable to Kimberly-Clark)? \|")
    CON = (r"Adjusted Earnings per Share( from Continuing Operations)?(\(a\))? \|", r"Diluted Earnings per Share( from Continuing Operations)? \|")
    new = lambda q: (int(q[3:]), int(q[1])) >= (2024, 4)
    AFTER = ("Q2 2026", "Q3 2026")                             # the prints from the joint venture's first filing on: EPS from continuing operations

    # ── the years' adjusted figures, each from its own Q4 release; the next release or 10-K prints the same ──
    AD = {y: table(f"Q4 {y}", f"Twelve Months Ended December 31, {y}") if y < 2024 else adjusted(f"Q4 {y}", 2, ATT) for y in range(2021, 2026)}
    assert {y: x["eps"] for y, x in AD.items()} == {2021: 6.18, 2022: 5.63, 2023: 6.57, 2024: 7.30, 2025: 7.53}
    assert {y: x["op"] for y, x in AD.items()} == {2021: 2836, 2022: 2617, 2023: 2958, 2024: 3237, 2025: 2731}
    for y in range(2022, 2026):
        p = table(f"Q4 {y}", f"Twelve Months Ended December 31, {y - 1}") if y < 2024 else adjusted(f"Q4 {y}", 3, ATT)
        assert p["eps"] == AD[y - 1]["eps"], y
    for y in range(2021, 2024):
        assert K[str(y)].row(EPSALL, 0, None, 1)[1][-1] == AD[y]["eps"] and AD[y]["eps_r"] == SEL[str(y)]["eps"][y]
    assert K["2024"].row(r"Adjusted Earnings per Share\(a\) \|")[1][:2] == [7.30, 6.57]
    # adjusted and as reported from continuing operations, without the business that left for the joint venture
    x10 = E["recast10k"]
    r_ca, ca = x10.row(r"Adjusted Earnings per Share\(a\) \| \d\.\d\d \| \d\.\d\d \| \d\.\d\d$")
    r_cr, cr = x10.row(r"Continuing operations \| 6\.41 \|")
    r_c5, c5 = P["Q4 2025"].row(CON[0])
    r_k5, k5 = K["2025"].row(r"Diluted Earnings per Share from Continuing Operations \|")
    assert (ca, cr, c5[2:], k5[:2]) == ([6.16, 5.67, 4.81], [6.41, 4.31, 4.89], [6.12, 6.16], [4.86, 6.41])
    assert R1.row(r"Adjusted Earnings per Share \|")[1][:2] == [6.16, 5.67]
    P["Q4 2021"].quote("Charges for the restructuring program were completed at the end of 2021.")
    K["2024"].quote("The 2024 Transformation Initiative is expected to be completed by the end of 2026.")
    K["2024"].quote("with total costs anticipated to be approximately $1.5 billion pre-tax")

    # ── history vintages ──
    C12 = ("2012 the company's adjusted earnings per share, excluding the pulp and tissue restructuring and the strategic changes in Western and "
           "Central Europe ($5.25), with the health care business, as no filing to date prints it adjusted and without that business (as reported "
           "from continuing operations: $3.91)")
    n0 = re.split(r"; (?=(?:20\d\d|every year) )", v0["normalization"])
    C13_20 = {y: next(t for t in n0 if t.startswith(f"{y} ")) for y in range(2013, 2021)}
    C13_20[2018] = C13_20[2018].replace("in 2021, first the end of 2020", "the end of 2021, first the end of 2020")
    assert "the end of 2021, first the end of 2020" in C13_20[2018] and C13_20[2014].startswith("2014 the same measure")
    # a figure's first mention defines the measure: when 2013 leaves the ten years the next one does
    ADJ, HC = "the company's adjusted earnings per share", "the company's adjusted earnings per share from continuing operations, the health care business out,"
    assert HC in C13_20[2013] and all(re.search(r"\(\$\d\.\d\d; as reported \$\d\.\d\d\)$", t) for t in C13_20.values())
    C = {**C13_20, 2012: C12,
         2021: "2021 the same measure, excluding the 2018 program ($6.18; as reported $5.35)",
         2022: "2022 the same measure, excluding the net benefit of acquiring control of Thinx and pension settlement charges ($5.63; as reported $5.72)",
         2023: "2023 the same measure, excluding the impairment of intangible assets, the net benefit of selling the Brazilian tissue and professional "
               "business and pension settlement charges ($6.57; as reported $5.21)",
         2024: "2024 the same measure, excluding the 2024 Transformation Initiative (a plan with a stated cost and a stated end, the end of 2026), the "
               "gain on the sale of the protective equipment business, the impairment of intangible assets, a legal expense and the release of a tax "
               "reserve ($7.30; as reported $7.55)",
         2025: "2025 the same measure, excluding that initiative, costs of the pending Kenvue acquisition, tax charges of the 2025 U.S. tax law and "
               "costs and taxes of the pending joint venture ($7.53; as reported $6.07)"}

    def norm_text(n, tail=""):
        t = [C[y] for y in range(n - 9, n + 1)]
        if n == 2023:
            t[0] = t[0].replace("the same measure, excluding also", HC.rstrip(",") + ", excluding", 1)
        if n >= 2024:
            t[0] = t[0].replace("the same measure", ADJ, 1)
        return f"diluted EPS, FY{n - 9}-FY{n}: {'; '.join(t)}{tail}"
    assert C[2014].count("excluding also") == 1
    CONT = ("; from 2022 on from continuing operations, without the international tissue and professional business, which left for a joint venture on "
            "2026-07-01: 2022 $4.81, 2023 $5.67, 2024 $6.16, 2025 $6.12 (as reported $4.89, $4.31, $6.41, $4.86); 2016-2021 with it, as no filing to "
            "date prints one of them without it")
    OWN = {"2021": "a global company focused on delivering products and solutions that provide better care for a better world",
           "2025": "a global company focused on delivering essential products and solutions that solve unmet consumer needs and provide Better Care for a Better World"}
    for y in ("2022", "2023", "2024"):
        OWN[y] = OWN["2021"]
    RISK = ("We operate in highly competitive domestic and international markets against well-known, branded products and low-cost or private "
            "label products.")
    COST = ("Significant increases in prices for raw materials, energy, transportation or other necessary supplies or services, without "
            "corresponding increases in our selling prices, could adversely affect our financial results.")
    CH1, CH2 = "as well as through other distributors and e-commerce", "a growing e-commerce marketplace"
    CH3 = "E-commerce potentially intensifies competition by simplifying distribution and lowering barriers to entry."
    EN = "Our manufacturing operations utilize electricity, natural gas and petroleum-based fuels."
    AI = ("including advancements such as artificial intelligence, machine learnings and augmented reality, which may become critical in "
          "understanding consumer preferences in the future")

    def reads(fy):
        """The reading of the themes live from 2015 on the 10-K's own words (THEMES_READ in the builder)."""
        f = K[fy]
        for t in (CH1, CH2, CH3, EN):
            f.quote(t)
        assert not re.search(r"\bstreaming\b|\bcloud\b|electric vehicle|electric car|crypto|bitcoin|blockchain|\bGLP|semaglutide|obesity|weight.loss|generative",
                             f.text, re.I), (fy, "a theme word")
        ai = bool(re.search("artificial intelligence", f.text, re.I))
        assert ai == (fy in ("2024", "2025"))
        if ai:
            f.quote(AI)
        return {
            "ECOMMERCE": f"out of scope, a sales channel for goods Kimberly-Clark makes, not a shop, mall or distributor it runs: household products "
                         f"are sold to retailers '{CH1}', and '{CH2}' is named among the uncertainties of its competitive strategy ('{CH3}') (the FY{fy} 10-K)",
            "STREAMING": f"out of scope: the FY{fy} 10-K does not use the word",
            "ENERGY_TRANSITION": f"out of scope, a buyer of energy with no oil, gas or coal reserves: '{EN}' (the FY{fy} 10-K)",
            "EV": f"out of scope, no maker of vehicles, car parts or fuel: the FY{fy} 10-K does not mention electric vehicles",
            "CRYPTO": f"out of scope, no payments, banking or exchange business: the FY{fy} 10-K does not mention cryptocurrency or blockchain",
            "GENAI": "out of scope, a maker of diapers and paper goods, not of software, services or content: the FY" + fy + " 10-K "
                     + (f"names artificial intelligence only as a tool ('{AI}') and as a risk to security and patents" if ai else
                        "does not mention artificial intelligence"),
            "GLP1": f"out of scope, no food, beverage or medical device business: the FY{fy} 10-K does not mention these drugs or obesity"}

    def vintage(pub, n, sources, **kw):
        ys = range(n - 9, n + 1)
        prev = facts["history_vintages"][-1]
        v = {"published": pub, "sources": sources, "company": "Kimberly-Clark Corporation", "exchange": "NYSE" if pub < "2025-05-30" else "Nasdaq",
             "symbol": "KMB", **kw}
        for k in ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"):
            v[k] = {str(y): v[k][y] if y in v[k] else prev[k][str(y)] for y in ys}
        v["rows"] = dict(v["rows"], **{k: {str(y): v["rows"][k][y] if y in v["rows"][k] else prev["rows"][k][str(y)] for y in ys}
                                       for k in ("eps", "sales", "shares")})
        v["fiscal_year_ends"] = {str(y): f"{y}-12-31" for y in ys}
        v["sources"] = list(dict.fromkeys(sources + list(v["revenue_sources"].values()) + list(v["shares_sources"].values())
                                          + list(v["eps_sources"].values())))
        v.update(pe_window_start=f"{n - 9}-01-01", shares_note=v0["shares_note"], margin_signal_name=v0["margin_signal_name"], kind="DURABLE",
                 kind_text=v0["kind_text"])
        facts["history_vintages"].append(v)

    def groups_of(rows, sales, oth):
        gs = [[nm, round(c / 1000, 4), g1(p, c)] for nm, c, p in rows]
        assert abs(sum(g[1] for g in gs) + (oth - sales) / 1000) < 0.0011, (gs, oth, sales)
        return gs
    BL = "health and hygiene products: "

    def base_kw(fy):
        """The part of a vintage that a recast keeps from the year's 10-K."""
        f, n, yy = K[fy], int(fy), fy[2:]
        for t in (OWN[fy], RISK, COST):
            f.quote(t)
        assert not re.search("cyclical", f.text, re.I), (fy, "cyclical")
        lnc, cfo = f.row(r"Cash Provided by Operations \| " + W3)
        lnx, cap = f.row(r"Capital spending \| \(")
        lnb, bb = f.row(r"(Acquisitions? of common stock for the treasury|Repurchases of common stock) \| \(")
        q4 = PS[f"Q4 {fy}"]
        assert facts["sources"][q4]["published"] < KS[fy][1]
        return dict(
            fy_label=f"FY{yy}", op_margins={fy: mg(AD[n]["op"], SEL[fy]["sales"][n])}, normalization=norm_text(n),
            why=f"'{OWN[fy]}' '{RISK}' '{COST}' (the FY{fy} 10-K, which does not use 'cyclical', so DURABLE, label only)", theme_reads=reads(fy),
            fcf_b=round((cfo[0] + cap[0]) / 1000, 3), fcf_label=f"FY{yy}",
            fcf_note=f"cash provided by operations {M(cfo[0])} less capital spending {M(-cap[0])} (the FY{fy} 10-K"
                     + ("; discontinued operations in" if fy == "2025" else "") + ")",
            cash_return_text=f"acquisitions of common stock for the treasury {M(-bb[0])} in FY{yy}",
            prev_fy_op_margin_note=f"FY{yy} adjusted operating profit {M(AD[n]['op'])} / net sales {M(SEL[fy]['sales'][n])} (the Q4 {fy} release)"), \
            {"op": AD[n]["rows"][-2] if n != 2021 else AD[n]["rows"][1], "cfo": lnc, "capex": lnx, "buyback": lnb}

    def check_kw(yy, ebt, tax, sales, doc):
        return dict(check_pretax_margin=mg(ebt, sales), tax_rate=round(-tax / ebt, 4),
                    check_pretax_note=f"FY{yy} income before income taxes and equity interests {M(ebt)} / net sales {M(sales)} ({doc})",
                    tax_note=f"FY{yy} provision for income taxes {M(-tax)} / income before income taxes {M(ebt)} ({doc})")

    def tenk(fy):
        f, n, yy, pub = K[fy], int(fy), fy[2:], KS[fy][1]
        common, rows = base_kw(fy)
        doc, sales, own = f"the FY{fy} 10-K", SEL[fy]["sales"][n], range(n - 2, n + 1)
        assert AD[n]["op_r"] == SEL[fy]["op"][n] and AD[n]["eps_r"] == SEL[fy]["eps"][n]
        i = f.at(r"^(CONSOLIDATED|Consolidated) (INCOME STATEMENT|STATEMENTS? OF INCOME|Statements? of Income|Income Statement)")
        lnp, ebt = f.row(PRETAX, i)
        lnt, tax = f.row(r"Provision for income taxes \|", i)
        gr, grows = [], []
        if n < 2024:
            j = f.at(r"^Personal Care \| " + W3)
            for nm in SEG:
                ln, v = f.row(re.escape(nm).replace(r"K\-C", "K[-‑]C") + r" \| " + W3, j, j + 6)
                gr.append((nm, v[0], v[1]))
                grows.append(ln)
            lno, oth = f.row(r"Corporate & Other \|", j, j + 6)
            grows.append(lno)
        else:                                                  # each segment's own table in the discussion of results
            tot = r"Net Sales \| [\d,]+ \| [\d,]+ \| " + (r"[\d,]+ \| " if n == 2024 else r"")
            j = next(k for k, ln in enumerate(f.lines) if re.match(tot + r"\(?\d+\.\d", ln) and nums(ln)[0] < sales)
            for k, nm in enumerate([*NSEG][:3 if n == 2024 else 2]):
                ln, v = f.row(tot, j, None, k)
                gr.append((NSEG[nm], v[0], v[1]))
                grows.append(ln)
            oth = [sales - sum(g[1] for g in gr)]
            assert oth[0] == 0, (fy, oth)                      # no sales outside the segments in the year
        names = [g[0] for g in gr]
        vintage(pub, n, [S[fy], PS[f"Q4 {fy}"]],
                eps_normalized={n: AD[n]["eps"]}, eps_gaap={y: SEL[fy]["eps"][y] for y in own}, eps_sources={n: PS[f"Q4 {fy}"]},
                revenue_usd_b={y: round(SEL[fy]["sales"][y] / 1000, 4) for y in own}, revenue_sources={y: S[fy] for y in own},
                diluted_shares_m={y: SH[y, fy][0] for y in own}, shares_sources={y: S[fy] for y in own},
                prev_fy_sales_growth=g1(SEL[fy]["sales"][n - 1], sales), groups=groups_of(gr, sales, oth[0]), group_rows=grows,
                groups_basis=f"FY{yy} segment net sales ({doc})", business_line=BL + ", ".join(names),
                rows={**rows, "ebt": lnp, "tax": lnt, "eps": {n: AD[n]["rows"][-1]}, "sales": {y: ROWS[fy, "sales"] for y in own},
                      "shares": {y: SH[y, fy][1] for y in own}}, **check_kw(yy, ebt[0], tax[0], sales, doc), **common)
        return common, rows

    def again(pub, n, sources, kw, rows, doc, revenue=None, eps=None, **more):
        """A recast as a vintage: the last vintage's figures but those the filing gives anew."""
        prev = facts["history_vintages"][-1]
        eps = eps or {}
        keep = {k: prev[k] for k in ("check_pretax_margin", "tax_rate", "check_pretax_note", "tax_note", "prev_fy_sales_growth", "groups", "group_rows",
                                     "groups_basis", "business_line")}
        rev = revenue or {}
        vintage(pub, n, sources, **{**kw, **keep, **more}, eps_normalized={y: e[0] for y, e in eps.items()}, eps_gaap={y: e[1] for y, e in eps.items()},
                eps_sources={y: e[2] for y, e in eps.items()}, revenue_usd_b={y: round(x / 1000, 4) for y, (x, _) in rev.items()},
                revenue_sources={y: sources[0] for y in rev}, diluted_shares_m={}, shares_sources={},
                rows={**prev["rows"], **rows, "eps": {y: e[3] for y, e in eps.items()}, "sales": {y: r for y, (_, r) in rev.items()}, "shares": {}})
    tenk("2021")
    tenk("2022")
    kw23, rows23 = tenk("2023")
    # the 8-K of 2024-12-10: the new segments, no consolidated figure moves
    f = E["segments"]
    i = f.at(r"^For the Nine Months Ended September 30 \| For the Years Ended December 31")
    sr = {k: f.row(k + r" \|", i) for k in NSEG}
    r_tot, tot = f.row(r"Total Net Sales \|", i)
    assert tot[1:4] == [SEL["2023"]["sales"][y] for y in (2023, 2022, 2021)]
    again(EK["segments"][1], 2023, [ES["segments"], S["2023"], PS["Q4 2023"]], kw23, rows23, "",
          groups=groups_of([(NSEG[k], v[1], v[2]) for k, (_, v) in sr.items()], tot[1], 0.0), group_rows=[r for r, _ in sr.values()],
          groups_basis="FY23 segment net sales under the segments of the fourth quarter of 2024 (the 8-K of 2024-12-10)", business_line=BL + ", ".join(NSEG.values()))
    kw24, rows24 = tenk("2024")
    # the 8-K of 2025-07-25: 2023 and 2024 without the business of the joint venture; EPS keeps it, as the company's own figure and outlook do
    d1 = "the 8-K of 2025-07-25, the international tissue and professional business out"
    m24 = dict(op_margins={"2024": mg(rao[0], rs[0])},
               prev_fy_op_margin_note=f"FY24 adjusted operating profit {M(rao[0])} / net sales {M(rs[0])} ({d1})")
    g24 = dict(groups=groups_of([(NSEG[k], v[0], v[1]) for k, (_, v) in RG.items()], rs[0], RCO[1][0]), group_rows=[r for r, _ in RG.values()] + [RCO[0]],
               business_line=BL + "North America, International Personal Care", prev_fy_sales_growth=g1(rs[1], rs[0]))
    INCL = "; every year with the international tissue and professional business, which the sales from {} leave out"
    again(EK["recast"][1], 2024, [ES["recast"], S["2024"], PS["Q4 2024"]], {**kw24, **m24, "normalization": norm_text(2024, INCL.format(2023))},
          {**rows24, "op": r_ao, "ebt": r_e, "tax": r_t}, "", revenue={2024: (rs[0], r_s), 2023: (rs[1], r_s)},
          groups_basis="FY24 segment net sales as recast (the 8-K of 2025-07-25)", **g24, **check_kw("24", re_[0], rt[0], rs[0], d1))
    # the 8-K of 2025-12-04: the same for 2022 too, in the FY2024 10-K's statements
    r_s2, s2 = ROWS["recast10k", "sales"], SEL["recast10k"]["sales"]
    r_o2, o2 = x10.row(r"Adjusted Operating Profit\(a\) \|")
    assert o2[0] == rao[0] and s2[2024] == rs[0]
    d2 = d1.replace("2025-07-25", "2025-12-04")
    again(EK["recast10k"][1], 2024, [ES["recast10k"], ES["recast"], S["2024"], PS["Q4 2024"]],
          {**kw24, "op_margins": m24["op_margins"], "prev_fy_op_margin_note": m24["prev_fy_op_margin_note"].replace(d1, d2),
           "normalization": norm_text(2024, INCL.format(2022))},
          {**rows24, "op": r_o2, "ebt": r_e, "tax": r_t}, "", revenue={y: (s2[y], r_s2) for y in (2022, 2023, 2024)},
          groups_basis="FY24 segment net sales as recast (the 8-K of 2025-07-25)", **g24, **check_kw("24", re_[0], rt[0], rs[0], d1))
    kw25, rows25 = tenk("2025")
    v25 = facts["history_vintages"][-1]
    v25["normalization"] = kw25["normalization"] = norm_text(2025, INCL.format(2022).replace("which", "whose move to a joint venture is pending and which"))
    # 2026-08-04, the first filings after the joint venture took the business: EPS from continuing operations where a filing prints them adjusted
    EPSC = {2022: (ca[2], cr[2], ES["recast10k"], r_ca), 2023: (ca[1], cr[1], ES["recast10k"], r_ca), 2024: (ca[0], cr[0], ES["recast10k"], r_ca),
            2025: (c5[2], k5[0], PS["Q4 2025"], r_c5)}
    n25 = norm_text(2025).replace(C[2025], C[2025].replace("costs of the pending Kenvue acquisition", "costs of the Kenvue acquisition")
                                  .replace("the pending joint venture", "the joint venture"))
    again("2026-08-04", 2025, [ES["ifp_done"], PS["Q2 2026"], S["2025"], ES["recast10k"], PS["Q4 2025"]], {**kw25, "normalization": n25 + CONT}, rows25, "", eps=EPSC)

    # ── quarterly prints ──
    for q, (acc, pub, t) in REL.items():
        f, qn, y = P[q], int(q[1]), int(q[3:])
        i0 = f.at(STMT)
        (rs_, s), (rg, g), (ro, o) = f.row(NS, i0), f.row(GP, i0), f.row(OP, i0)
        if y == 2025 and qn > 1:
            assert s[1] == rq[5 - qn], (q, "the year-ago quarter as the 8-K of 2025-07-25 recasts it")
        if y == 2022 or q == "Q4 2021":
            j = f.at(r"^PERCENTAGE CHANGE IN NET SALES VERSUS PRIOR YEAR")
            assert f.lines[j + 1].strip() == f"Three Months Ended {END[qn]}, {y}", (q, f.lines[j + 1])
            head, (ccol, c) = f.lines[j + 2], f.row(r"TOTAL CONSOLIDATED \|", j)
            heads = head.split(" | ")
        else:
            j = f.at(r"^Change vs year ago" if q == "Q1 2023" else rf"^Q{qn} changes? vs\.? year ago \(%\) \|")
            head, (ccol, c) = f.lines[j], f.row(r"Consolidated \|", j)
            heads = head.split(" | ")[1:]
        col = {}
        for h, x in zip(heads, c):
            k = next(k for k, rx in CAUSES if re.match(rx, h.strip()))
            assert k not in col, (q, head)
            col[k] = x
        assert len(heads) == len(c) and set(col) >= {k for k, _ in CAUSES} - {"ex"}, (q, head, c)
        whole = not new(q)                                     # whole points to Q3 2024, one decimal from Q4 2024
        sp = g1(s[1], s[0]) + 0.0                              # net sales growth is computed; the table's total is only asserted
        tot_, vol, price, mix, ex, cur, orgcol = (col.get(k, 0.0) for k in ("tot", "vol", "price", "mix", "ex", "cur", "org"))
        assert abs(tot_ - sp) <= (0.5 if whole else 0.05) + 1e-9 and abs(vol + price + mix + ex + cur - tot_) <= (1.01 if whole else 0.31), (q, ccol, sp)
        org = round(sp - cur - ex + 0.0, 1)
        assert abs(orgcol - org) < (1.01 if whole else 0.11), (q, ccol, org)
        cont = q in AFTER
        if whole:
            ca_, pa = table(q, f"Three Months Ended {END[qn]}, {y}"), table(q, f"Three Months Ended {END[qn]}, {y - 1}")
            assert (ca_ is None) == (q == "Q1 2023") and (pa is None) == (q == "Q1 2024"), (q, "adjusted tables")
        else:
            ca_, pa = (adjusted(q, k, CON if cont else ATT) for k in (0, 1))
        if cont:                                               # the statement's second pair of continuing lines is the diluted one
            rh, h = f.row(r"Continuing operations \|", f.at(r"^Diluted:?$", i0))
        else:
            rh, h = f.row(r"(Diluted|Diluted Earnings per Share) \| \d\.\d\d \|", i0)
        for tb, k in ((ca_, 0), (pa, 1)):
            assert tb is None or (tb["gross_r"] in (None, g[k]) and tb["op_r"] in (None, o[k]) and tb["eps_r"] == h[k]), (q, k, tb)
        pick = lambda tb, key, rep: rep if tb is None or tb[key] is None else tb[key]
        gr, grp, op, opp = pick(ca_, "gross", g[0]), pick(pa, "gross", g[1]), pick(ca_, "op", o[0]), pick(pa, "op", o[1])
        eps, epsp = pick(ca_, "eps", h[0]), pick(pa, "eps", h[1])
        mi = f.at(r"^Average [Dd]iluted")
        rd, d = f.row(r"Average diluted shares for three months ended \|", mi, mi + 3)
        raw = {"sales_m": s[0], "sales_prior_m": s[1], "gross_m": gr, "gross_prior_m": grp, "op_m": op, "op_prior_m": opp, "op_reported_m": o[0],
               "table_total": sp, "volume": vol, "price": price, "mix": mix, "currency": cur, "eps_q": eps, "eps_q_prior": epsp, "dil_sh_m": d[0],
               "acq_exit": ex, "gross_reported_m": g[0]}
        gm, gmp, opm, opmp = mg(gr, s[0]), mg(grp, s[1]), mg(op, s[0]), mg(opp, s[1])
        less = f"{cur:+g} points of currency" + (f" and {ex:+g} of acquired, sold or exited businesses" if ex else "")
        aop, pop = ca_ is not None and ca_["op"] is not None, pa is not None and pa["op"] is not None
        base = "the adjusted year-ago quarter" if pop else "the year-ago quarter, in which the release adjusts nothing here"
        disc = y > 2025 or (y == 2025 and qn > 1)
        kind = " from continuing operations" if cont else (", attributable to Kimberly-Clark, discontinued operations in" if disc else "")
        opw = f"adjusted operating profit {M(op)}" if aop else f"operating profit {M(op)}, nothing adjusted,"
        pr = {"quarter": q, "fy": y, "q": qn, "published": pub, "source": PS[q], "release": pub, "period": f"{MONTHS[qn]} {y}",
              "release_time": f"8-K {when[q][0]}: {when[q][1]}", "raw": raw,
              "rows": {"sales": rs_, "gross": rg, "op": ro, "adjusted": " // ".join(r for tb in (ca_, pa) if tb for r in tb["rows"]), "eps": rh, "change": ccol,
                       "shares": rd},
              "sales_b": round(s[0] / 1000, 4), "sales_pct": sp, "org_pct": org, "vol_pct": vol, "price_pct": price,
              "gm": gm, "gm_bp": round((gm - gmp) * 100, 1), "opm": opm, "opm_bp": round((opm - opmp) * 100, 1),
              "eps_q": eps, "eps_q_prior": epsp, "diluted_shares_m": d[0], "next_print": f"Q{qn % 4 + 1} {y + (qn == 4)} print",
              "sales_note": f"net sales {M(s[0])} vs {M(s[1])} a year earlier ({sp:+.1f}%)"
                            + ("; continuing operations, the international tissue and professional business out" if disc else ""),
              "org_note": f"organic sales {org:+.1f}% (net sales growth less {less}, the release's table{' in whole points' if whole else ''}: volume {vol:+g}, "
                          f"price {price:+g}, mix and other {mix:+g} points; in the release's words '{f.quote(ORG[q])}')",
              "margin_note": f"{'adjusted ' if ca_ and ca_['gross'] is not None else ''}gross margin {gm:.2f}% ({round((gm - gmp) * 100):+d}bp; as reported {M(g[0])}), {opw} "
                             f"a {opm:.2f}% margin ({round((opm - opmp) * 100):+d}bp on {base}; as reported {M(o[0])})",
              "eps_note": (f"adjusted ${eps:.2f}{kind} (${h[0]:.2f} as reported)" if ca_ else f"${eps:.2f} as reported, nothing adjusted,") + " vs "
                          + (f"adjusted ${epsp:.2f}" if pa else f"${epsp:.2f} as reported")}
        pr["margin_note"] = pr["margin_note"].replace(f"profit {M(op)} a ", f"profit {M(op)}, a ")
        if ex == 0:
            assert raw.pop("acq_exit") == 0
        if qn == 4:
            i1 = f.at(r"^Twelve Months( Ended ?December 31)?$", f.at(STMT, i0 + 1))
            (r1, s1), (r3, o3) = f.row(NS, i1), f.row(OP, i1)
            r4, e4 = f.row(PRETAX, i1)
            r5, t5 = f.row(r"Provision for income taxes", i1)
            r6, d6 = f.row(r"Average diluted shares for twelve months ended \|", mi)
            ys_, ad, yy = str(y), AD[y], str(y)[2:]
            assert s1[0] == SEL[ys_]["sales"][y] and d6[0] == SH[y, ys_][0] and o3[0] == SEL[ys_]["op"][y] and ad["op_r"] == o3[0]
            pr["fy_actual"] = {
                "fy": y, "fy_label": f"FY{yy}", "eps": ad["eps"], "eps_gaap": ad["eps_r"], "revenue_usd_b": round(s1[0] / 1000, 4),
                "diluted_shares_m": d6[0], "margin": mg(ad["op"], s1[0]),
                "margin_note": f"FY{yy} adjusted operating profit {M(ad['op'])} / net sales {M(s1[0])} (the {q} release)",
                "pretax_margin": mg(e4[0], s1[0]),
                "pretax_note": f"FY{yy} income before income taxes and equity interests {M(e4[0])} / net sales {M(s1[0])} (the {q} release)",
                "tax_rate": round(-t5[0] / e4[0], 4),
                "tax_note": f"FY{yy} provision for income taxes {M(-t5[0])} / income before income taxes {M(e4[0])} (the {q} release)",
                "sales_growth": g1(s1[1], s1[0]),
                "note": f"the company's adjusted ${ad['eps']:.2f}{kind} (${ad['eps_r']:.2f} as reported), net sales {M(s1[0])}, {d6[0]}M diluted shares, until the 10-K",
                "rows": [r1, r3, r4, r5, r6, *ad["rows"][-2:]]}
        facts["prints"].append(pr)

    # ── guides ──
    def G(kind, q, fy, quote, **kw):
        g = {"kind": kind, "fy": fy, "published": REL[q][1], "source": PS[q], "doc": f"{q} release", "quote": P[q].quote(quote), **kw}
        facts["guides"].append(g)
        for v in kw.get("eps_guide", []) if "eps_growth" not in kw else []:
            assert f"{v:.2f}" in quote, (q, quote)
        for v in kw.get("org_pct", []) + kw.get("sales_pct", []) + kw.get("eps_growth", []) + kw.get("margin_step_bp", []):
            assert v >= 0 and re.search(rf"\b{v}\b", quote), (q, quote)
    eps_ = lambda q, quote, lo, hi, basis="adjusted", **kw: G("eps", q, 2022, quote, eps_guide=[lo, hi], basis=basis, **kw)

    def grow(q, quote, lo, hi):
        b = AD[2022]["eps"]
        G("eps", q, 2023, quote, eps_guide=[round(b * (1 + x / 100), 4) for x in (lo, hi)], basis="adjusted", eps_growth=[lo, hi], growth_base=b)
    org_ = lambda q, fy, quote, lo, hi: G("fy_org", q, fy, quote, org_pct=[lo, hi])
    orgw = lambda q, fy, quote, why="words: no figure for the year's growth": G("fy_org_words", q, fy, quote, why=why)
    sal_ = lambda q, fy, quote, lo, hi: G("fy_sales", q, fy, quote, sales_pct=[lo, hi])
    opw_ = lambda q, fy, quote: G("op_words", q, fy, quote, why="growth in dollars, no margin stated: shown only")
    epsw = lambda q, fy, quote: G("eps_words", q, fy, quote, why="words, before currency effects: no range in numbers")
    step = lambda q, quote, bp: G("fy_margin", q, 2023, quote, margin_step_bp=[bp, bp])
    sal_("Q4 2021", 2022, "Net sales increase 1 to 2 percent.", 1, 2)
    org_("Q4 2021", 2022, "Organic sales increase 3 to 4 percent.", 3, 4)
    opw_("Q4 2021", 2022, "Operating profit down low to mid-single digits percent compared to adjusted operating profit in 2021.")
    eps_("Q4 2021", "Earnings per share of $5.60 to $6.00.", 5.60, 6.00, "reported")
    sal_("Q1 2022", 2022, "Net sales increase 2 to 4 percent (prior assumption 1 to 2 percent).", 2, 4)
    org_("Q1 2022", 2022, "Organic sales increase 4 to 6 percent (prior 3 to 4 percent).", 4, 6)
    opw_("Q1 2022", 2022, "Adjusted operating profit down low to mid-single digits percent.")
    eps_("Q1 2022", "Adjusted earnings per share of $5.60 to $6.00. This outlook is in line with previous unadjusted earnings per share guidance and excludes the net "
         "benefit from the acquisition of controlling interest in Thinx recognized in the first quarter.", 5.60, 6.00)
    sal_("Q2 2022", 2022, "Net sales increase 2 to 4 percent (no change).", 2, 4)
    org_("Q2 2022", 2022, "Organic sales increase 5 to 7 percent (prior target 4 to 6 percent).", 5, 7)
    opw_("Q2 2022", 2022, "Adjusted operating profit down mid-single digit percent (prior estimate down low to mid-single digit).")
    eps_("Q2 2022", "Adjusted earnings per share remains $5.60 to $6.00.", 5.60, 6.00,
         note=P["Q2 2022"].quote("Given the current cost outlook, expect to be at the lower end of the range."))
    t = "Net sales increase 2 to 4 percent with organic sales growth of 5 to 7 percent (no change)."
    sal_("Q3 2022", 2022, t, 2, 4)
    org_("Q3 2022", 2022, t, 5, 7)
    eps_("Q3 2022", "Adjusted earnings per share outlook remains at the lower end of $5.60 to $6.00 range (no change).", 5.60, 6.00)
    sal_("Q4 2022", 2023, "Net sales increase 0 to 2 percent.", 0, 2)
    org_("Q4 2022", 2023, "Organic sales growth of 2 to 4 percent.", 2, 4)
    opw_("Q4 2022", 2023, "Operating profit up mid-to-high single digits versus adjusted operating profit in 2022.")
    grow("Q4 2022", "Earnings per share increase 2 to 6 percent versus adjusted earnings per share in 2022.", 2, 6)
    sal_("Q1 2023", 2023, "Net sales | 0% - 2% | 0% - 2%", 0, 2)
    org_("Q1 2023", 2023, "Organic sales | 2% - 4% | 2% - 4%", 2, 4)
    t = ("Raised 2023 outlook for adjusted earnings per share growth of 6 to 10 percent, with operating profit up low double digits on a percent basis "
         "versus adjusted results last year.")
    opw_("Q1 2023", 2023, t)
    grow("Q1 2023", t, 6, 10)
    t = ("Raised 2023 outlook for organic growth to {}% - 5%, and for adjusted earnings per share growth of {}% - {}%, with adjusted operating margin up {} "
         "basis points at the midpoint versus last year.")
    for q, lo, e0, e1, bp, s0, s1 in (("Q2 2023", 3, 10, 14, 150, "Net sales | 0% - 2% | 0% - 2%", 0), ("Q3 2023", 4, 15, 17, 170, "Net sales growth | 0% - 2% | 1% - 2%", 1)):
        w = t.format(lo, e0, e1, bp)
        sal_(q, 2023, s0, s1, 2)
        org_(q, 2023, w, lo, 5)
        step(q, w, bp)
        grow(q, w, e0, e1)
    orgw("Q4 2023", 2024, "The company currently expects to deliver a low-to-mid single digit percentage increase in 2024 Organic Net Sales versus the prior year period, with "
         "growth in reported Net Sales forecast to reflect negative impacts of approximately 300 basis points from currency translation and 60 basis points from "
         "the Brazil Tissue divestiture.")
    t = ("Adjusted Operating Profit is expected to grow at a high single-digit to low double-digit rate on a constant-currency basis and Adjusted Earnings Per share are "
         "expected to grow at a high single-digit rate on a constant-currency basis versus the prior year period.")
    opw_("Q4 2023", 2024, t)
    epsw("Q4 2023", 2024, t)
    orgw("Q1 2024", 2024, "Organic Net Sales is now expected to grow mid-single digits versus the company’s previous expectation of low-to mid-single-digit growth.")
    opw_("Q1 2024", 2024, "Adjusted Operating Profit is now expected to grow at a low-teens percentage rate on a constant-currency basis.")
    epsw("Q1 2024", 2024, "Adjusted Earnings Per Share is now expected to grow at a low-teens percentage rate on a constant-currency basis, an increase from previous "
         "expectations of high-single-digit growth.")
    orgw("Q2 2024", 2024, "Organic Net Sales are still expected to grow at mid-single digit rate while Reported Net Sales are still expected to be negatively impacted by "
         "400 basis points of currency translation and 120 basis points from divestitures.")
    opw_("Q2 2024", 2024, "Adjusted Operating Profit is now expected to grow at a mid-to-high teens percentage rate on a constant-currency basis.")
    epsw("Q2 2024", 2024, "Adjusted Earnings Per Share is now expected to grow at a mid-to-high teens percentage rate on a constant-currency basis, an increase from "
         "previous expectations of low-teens growth.")
    org_("Q3 2024", 2024, "Organic Net Sales are expected to grow between 3%-4% versus a mid-single digit rate previously, primarily reflecting discrete headwinds from "
         "changes in retail inventory levels.", 3, 4)
    t = "Adjusted Operating Profit and Adjusted Earnings Per Share are still expected to grow at a mid-to-high teens percentage rate on a constant-currency basis."
    opw_("Q3 2024", 2024, t)
    epsw("Q3 2024", 2024, t)
    BM = "words set against category growth: no figure for the year's growth"
    orgw("Q4 2024", 2025, "it currently expects 2025 Organic Sales Growth to outpace the weighted average growth in the categories and countries it competes, which are "
         "currently growing at approximately two percent.", BM)
    opw_("Q4 2024", 2025, "Adjusted Operating Profit is expected to grow at a high single-digit rate on a constant-currency basis")
    epsw("Q4 2024", 2025, "Adjusted Earnings Per share are expected to grow at a mid-to-high single-digit rate on a constant-currency basis")
    orgw("Q1 2025", 2025, "2025 Organic Sales Growth is expected to outpace the weighted average growth in the categories and countries it competes, which are currently "
         "growing in the range of one and a half to two percent, compared to approximately two percent at the start of the year.", BM)
    opw_("Q1 2025", 2025, "the company now expects its 2025 Adjusted Operating Profit to be flat to positive on a constant-currency basis versus the prior year")
    epsw("Q1 2025", 2025, "Adjusted Earnings Per share are now expected to be flat to positive on a constant-currency basis")
    orgw("Q2 2025", 2025, "2025 Organic Sales Growth is expected to outpace the weighted average growth in the categories and countries it competes, which are currently "
         "growing at approximately two percent.", BM)
    opw_("Q2 2025", 2025, "The company expects its 2025 Adjusted Operating Profit to grow at a low-to-mid single digit rate on a constant-currency basis versus the prior year.")
    t = "Adjusted Earnings per Share Attributable to Kimberly-Clark are expected to grow at a low-to-mid single digit rate on a constant-currency basis"
    epsw("Q2 2025", 2025, t)
    orgw("Q3 2025", 2025, "2025 Organic Sales Growth is expected to be broadly in line with the weighted average growth in the categories and countries it competes, which "
         "are currently growing at approximately two percent.", BM)
    opw_("Q3 2025", 2025, "The company expects its 2025 Adjusted Operating Profit to grow at a low single digit rate on a constant-currency basis versus the prior year.")
    epsw("Q3 2025", 2025, t)
    orgw("Q4 2025", 2026, "it currently expects 2026 Organic Sales Growth to grow in line to ahead of the weighted average growth in the categories and countries it competes, "
         "which for the latest year grew at approximately two percent.", BM)
    t = "Adjusted Operating Profit is expected to grow at a mid-to-high single-digit rate on a constant-currency basis."
    opw_("Q4 2025", 2026, t)
    epsw("Q4 2025", 2026, "Adjusted Earnings Per Share attributable to Kimberly-Clark are expected to be flat on a constant-currency basis reflecting a reduction in Income from "
         "Discontinued Operations in line with the expected close of the IFP transaction in mid-2026")
    P["Q1 2026"].quote("latest twelve months grew at approximately two-and-a-half percent.")
    orgw("Q1 2026", 2026, "it continues to expect 2026 Organic Sales Growth to grow in line to ahead of the weighted average growth in the categories and countries it "
         "competes", BM)
    opw_("Q1 2026", 2026, t)
    epsw("Q1 2026", 2026, "Adjusted Earnings Per Share Attributable to Kimberly-Clark are expected to be flat on a constant-currency basis reflecting a reduction in Income from "
         "Discontinued Operations in line with the expected close of the IFP transaction in mid-2026")
    orgw("Q2 2026", 2026, "The Company now expects 2026 Organic Sales Growth to be approximately 100 basis points below its weighted average category growth in the categories "
         "and countries it competes, currently 2% on a trailing twelve-month basis.", BM)
    opw_("Q2 2026", 2026, "Adjusted Operating Profit is now expected to grow mid-single digits on a constant-currency basis.")
    epsw("Q2 2026", 2026, "Adjusted Earnings Per Share from Continuing Operations are expected to grow high single digits on a constant-currency basis")
    orgw("Q3 2026", 2026, "The company continues to expect 2026 Organic Sales Growth to be approximately 100 basis points below its weighted average category growth in the "
         "categories and countries it competes, which is approximately 1.7 percent on a trailing twelve-month basis.", BM)
    opw_("Q3 2026", 2026, "Adjusted Operating Profit is expected to grow mid-single digits on a constant-currency basis.")
    epsw("Q3 2026", 2026, "Adjusted Earnings Per Share from Continuing Operations are expected to grow high single digits on a constant-currency basis.")

    # ── dividends: each year's rate from the first filing read that states it (the Q4 release to 2023, the Q1 release's income statement from 2024) ──
    for q, r, t in (("Q4 2021", 1.16, "The quarterly dividend will increase to $1.16 per share, up from $1.14 per share in 2021."),
                    ("Q4 2022", 1.18, "The Board of Directors approved to increase the dividend by 1.7 percent to $1.18 per share, up from $1.16 per share in 2022."),
                    ("Q1 2024", 1.22, None), ("Q1 2025", 1.26, None), ("Q1 2026", 1.28, None)):
        if t is None:
            t, v = P[q].row(r"Cash Dividends Declared \|")
            assert v[:2] == [r, facts["dividends"][-1]["quarterly"]], (q, t)
        facts["dividends"].append({"published": REL[q][1], "quarterly": r, "source": PS[q], "note": f"${r:.2f} a quarter, ${r * 4:.2f} a year: '{P[q].quote(t)}'"})

    # ── the listing's move ──
    t = E["nasdaq"].quote("trading will begin on Nasdaq at market open on May 30, 2025")
    facts["listings"].append({"symbol": "KMB", "exchange": "Nasdaq", "published": "2025-05-19", "effective": "2025-05-30", "source": ES["nasdaq"],
                              "note": f"Kimberly-Clark Corporation (Nasdaq: KMB): '{t}' (8-K of 2025-05-19)"})

    # ── deals: the filings' own statements, text only ──
    def deal(name, status, pub, s_, doc, text, f, quote):
        facts["deal_updates"].append({"deal": name, "status": status, "published": pub, "source": s_, "doc": doc, "text": f"{text}: '{f.quote(quote)}'"})
    JV = "the move of the international tissue and professional business to a joint venture with Suzano is pending"
    deal("joint venture", "pending", "2025-06-05", ES["ifp"], "8-K of 2025-06-05", JV + ", and no figure used here leaves it out", E["ifp"],
         "The joint venture will be comprised of substantially all of Kimberly-Clark’s International Family Care and Professional (“IFP”) business.")
    recast_doc = Filing(a.filings, EK["recast"][0], "8-K__*rows.txt")
    deal("joint venture", "pending", "2025-07-25", ES["recast"], "8-K of 2025-07-25",
         JV + "; the sales of 2023 and 2024 used here leave it out, the earnings per share and the latest quarter do not", recast_doc,
         "effective in the second quarter of fiscal 2025, the results of the IFP Business are reported as discontinued operations")
    deal("joint venture", "pending", "2025-08-01", PS["Q2 2025"], "Q2 2025 release", JV + "; sales and margins used here leave it out, the earnings per share do not",
         P["Q2 2025"], "Its outlook for Adjusted Earnings per Share Attributable to Kimberly-Clark and Adjusted Free Cash Flow will continue to include the IFP business until "
         "the close of the joint venture transaction with Suzano, anticipated to occur mid-year 2026.")
    deal("joint venture", "completed", "2026-08-04", ES["ifp_done"], "10-Q of 2026-08-04",
         "the international tissue and professional business has left for a joint venture, and the earnings per share from 2022 on leave it out too", E["ifp_done"],
         "On July 1, 2026, subsequent to the quarter ended June 30, 2026, all consultation requirements and customary closing conditions set forth in the Purchase Agreement "
         "were satisfied and the IFP Transaction was completed.")
    deal("Kenvue", "pending", "2025-11-03", ES["kenvue"], "8-K of 2025-11-03", "the acquisition of Kenvue Inc. for stock and cash is agreed and pending, and no figure used here "
         "includes it", E["kenvue"], "On November 2, 2025, Kimberly-Clark Corporation, a Delaware corporation (“K-C”), entered into an Agreement and Plan of Merger (the “Merger Agreement”) "
         "with Kenvue Inc.")
    deal("Kenvue", "completed", "2026-11-02", ES["kenvue_done"], "8-K of 2026-11-02", "the acquisition of Kenvue Inc. is complete, and neither its sales and earnings nor the "
         "shares issued for it (0.14625 for each Kenvue share, with $3.50 in cash) are in any figure used here", E["kenvue_done"],
         "completed its previously announced acquisition of Kenvue Inc.")
    for t in ("0.14625 shares", "$3.50 in cash"):
        E["kenvue_done"].quote(t)
    facts["deal_updates"].sort(key=lambda x: x["published"])

    facts["_doc"] = ("Point-in-time fact sheet for KMB retrospectives (retro/build_kmb.py): Kimberly-Clark Corporation (NYSE: KMB; Nasdaq from 2025-05-30). Generated by "
                     "retro/generators/kmb/gen_kmb.py (2008-2009), gen_kmb_2010.py (2010-2013), gen_kmb_2014.py (2014-2017), gen_kmb_2018.py "
                     "(2018-2021) and gen_kmb_2022.py (2022-2026) from the company's SEC filings; do not edit by hand.")
    for k in LISTS:
        ds = [x["published"] for x in facts[k]]
        assert ds == sorted(ds), (k, "out of date order")
    assert base_of(facts)[1] == BASE_SHA
    txt = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
    if a.check:
        print("sheet on disk identical:", disk == txt)
        raise SystemExit(0 if disk == txt else 1)
    with open(a.sheet, "w", encoding="utf-8") as fh:
        fh.write(txt)
    with open(os.path.join(a.filings, "checklist_kmb_2022.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print({k: len(facts[k]) for k in ("prints", "history_vintages", "guides", "sources", "dividends", "deal_updates")}, sum(map(len, CHECK.values())), "strings")
    for p in facts["prints"][-20:]:
        print(p["quarter"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm"], p["gm_bp"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
    for v in facts["history_vintages"][-9:]:
        print(v["published"], v["fy_label"], v["eps_normalized"], v["eps_gaap"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"],
              v["check_pretax_margin"], v["op_margins"], v["prev_fy_sales_growth"], v["cash_return_text"])


if __name__ == "__main__":
    main()
