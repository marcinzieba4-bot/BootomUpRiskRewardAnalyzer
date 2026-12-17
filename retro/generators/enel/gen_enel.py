#!/usr/bin/env python3
"""
Generate retro/facts/ENEL.json (Enel S.p.A., Borsa Italiana: ENEL, Yahoo ENEL.MI) for the 2008-2009 range, from
Enel's own publications and its last SEC filings, and write the verbatim checklist (retro/README.md, "ENEL").

    python3 -I retro/generators/enel/gen_enel.py PDFDIR SECDIR        # -> retro/facts/ENEL.json, PDFDIR/checklist.json
    python3 -I retro/tools/verbatim.py PDFDIR/checklist.json

PDFDIR holds the press-release PDFs Enel's own press-release archive lists (www.enel.com, 'search-press-releases', read
2026-12-17: its JSON search with dateStart/dateEnd lists each release with its date and PDF), each converted to text beside it
with retro/tools/pdf2text.py (the file names are the PDFs' own, e.g. 1594939-1_PDF-1.txt). SECDIR is the edgar.py fetch folder
for CIK 1096200 (Enel's 20-F for FY2006 and its 2007 6-Ks: Enel delisted its ADSs from the NYSE in December 2007).

Every figure is read from its own row by label and asserted; the quarters Enel does not print (Q2, Q4) are the period less
the earlier one (half year less the first quarter, the year less the nine months), each from the releases as each one prints
its own year-ago column. A release dated D carries no time of day: it counts from the next Borsa Italiana trading day (the days
Yahoo's ENEL.MI series has a close), the BMW reading. Nothing here reads a price, an outcome or a later analysis.
"""
import json
import os
import re
import sys
import datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, RETRO)
import retro_tool  # noqa: E402   (trading days only: the dates Yahoo's ENEL.MI series has a close)

PDFDIR, SECDIR = sys.argv[1], sys.argv[2]
OUT = os.path.join(RETRO, "facts", "ENEL.json")
LIST_PAGE = "https://www.enel.com/media/explore/search-press-releases"
PDF_BASE = "https://www.enel.com/content/dam/enel-com/pressrelease/porting_pressrelease/"
F20 = os.path.join(SECDIR, "other", "0001156973-07-001060", "20-F__u53008e20vf.rows.txt")
CHECK = {}

closes, _ = retro_tool.fetch_prices("ENEL.MI", as_traded=True)
TDAYS = sorted(closes)


def next_tday(d):
    return min(x for x in TDAYS if x > d)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def nums(s):
    """Every figure on a row: 1,234 -> 1234; (73) -> -73; 0,43 (a decimal comma) -> 0.43; 13.4% -> 13.4."""
    out = []
    for m in re.finditer(r"\(?-?\d[\d,.]*\)?%?", s):
        t = m.group(0)
        neg = t.startswith("(") and t.rstrip("%").endswith(")")
        t = t.strip("()%")
        if re.fullmatch(r"\d,\d\d", t):
            t = t.replace(",", ".")
        t = t.replace(",", "")
        try:
            v = float(t)
        except ValueError:
            continue
        out.append(-v if neg else v)
    return out


class Doc:
    def __init__(self, path):
        self.path = path
        with open(path, encoding="utf-8", errors="replace") as fh:
            self.lines = fh.read().splitlines()

    def row(self, pattern, after=None, nth=0, strip=None):
        """The numbers on the nth line matching pattern (after the first line matching `after`); the line goes in the checklist."""
        start = 0
        if after:
            start = next(i for i, l in enumerate(self.lines) if re.search(after, l))
        hits = [l for l in self.lines[start:] if re.search(pattern, l)]
        assert len(hits) > nth, (self.path, pattern, after)
        line = hits[nth]
        CHECK.setdefault(self.path, []).append(norm(line))
        strip = (not re.search(r"\d", pattern)) if strip is None else strip
        return nums(re.sub(pattern, " ", line, count=1)) if strip else nums(line)

    def quote(self, text):
        assert norm(text) in norm("\n".join(self.lines)), (self.path, text)
        CHECK.setdefault(self.path, []).append(norm(text))
        return norm(text)


# ── the release list (Enel's own press-release archive), each with the date its text gives ───────────────────────────────
REL = {   # id: (pdf file, release date, title as listed)
    "EN1": ("1595016-1_PDF-1", "2007-05-09", "ENEL: BOARD OF DIRECTORS APPROVES RESULTS AS OF 31 MARCH 2007"),
    "EN2": ("1594982-1_PDF-1", "2007-09-06", "Enel: the Board approves results for first half of 2007"),
    "EN3": ("1594971-1_PDF-1", "2007-11-08", "Enel Board approves results at 30 September 2007"),
    "EN4": ("1594955-1_PDF-1", "2007-12-24", "ENEL: CALENDAR OF COMPANY EVENTS FOR 2008"),
    "EN5": ("1594948-1_PDF-1", "2008-01-31", "ENEL ANNOUNCES PRELIMINARY CONSOLIDATED RESULTS FOR 2007"),
    "EN6": ("1594939-1_PDF-1", "2008-03-13", "Enel: the Board of Directors approves 2007 results"),
    "EN7": ("1594924-1_PDF-1", "2008-05-14", "ENEL: BOARD OF DIRECTORS APPROVES Q1 2008 RESULTS"),
    "EN8": ("1594905-1_PDF-1", "2008-08-01", "Enel: Board of Directors approves first half 2008 results"),
    "EN9": ("1594901-1_PDF-1", "2008-09-11", "ENEL: BOARD OF DIRECTORS APPROVES INTERIM DIVIDEND FOR 2008 OF 0.20 EUROS PER SHARE, PAYABLE AS FROM 27 NOVEMBER"),
    "EN10": ("1594885-1_PDF-1", "2008-11-11", "Enel: Board of Directors approves the results at 30 September 2008"),
    "EN11": ("1594874-1_PDF-1", "2008-12-22", "ENEL: CALENDAR OF COMPANY EVENTS FOR 2009"),
    "EN12": ("1597687-1_PDF-1", "2009-02-03", "ENEL ANNOUNCES PRELIMINARY CONSOLIDATED RESULTS FOR 2008"),
    "EN13": ("1602636-3_PDF-1", "2009-03-12", "Enel: Board of Directors approves 2008 results. Improvement in all key financials and net income"),
    "EN14": ("1611468-3_PDF-1", "2009-05-12", "ENEL: BOARD OF DIRECTORS APPROVES RESULTS AT 31 MARCH 2009"),
    "EN15": ("1613388-1_PDF-1", "2009-05-27", "ENEL: CONSOB APPROVES THE ITALIAN PROSPECTUS FOR ENEL'S RIGHTS OFFERING; CALENDAR FOR THE OFFERING FIXED."),
    "EN16": ("1618239-1_PDF-1", "2009-05-28", "ENEL: BOARD OF DIRECTORS SETS THE TERMS OF THE COMPANY'S RIGHTS OFFERING."),
    "EN17": ("1617096-1_PDF-1", "2009-07-08", "ENEL'S RIGHTS OFFERING IS CLOSED, WITH ALL NEW SHARES HAVING BEEN SUBSCRIBED"),
    "EN18": ("1618806-1_PDF-1", "2009-07-31", "Enel: Board of Directors approves first half 2009 results and approves programme of bond issuance for up to 10 billion euros"),
    "EN19": ("1622733-1_PDF-1", "2009-10-01", "ENEL: BOARD OF DIRECTORS APPROVES INTERIM DIVIDEND FOR 2009 OF 0.10 EUROS PER SHARE, PAYABLE AS FROM NOVEMBER 26"),
    "EN20": ("1624234-1_PDF-1", "2009-10-21", "ENEL: APPROVAL OF INTERIM FINANCIAL REPORT AT 30th SEPTEMBER 2009 BROUGHT FORWARD"),
    "EN21": ("1625215-1_PDF-1", "2009-11-04", "Enel: Board of Directors approves results at September 30th, 2009, and resolves new bond issue of up to 4 billion euros"),
    "EN22": ("1628744-1_PDF-1", "2009-12-24", "ENEL: CALENDAR OF CORPORATE EVENTS FOR 2010"),
}
D = {k: Doc(os.path.join(PDFDIR, v[0] + ".txt")) for k, v in REL.items()}
S20 = Doc(F20)

sources = {"SE1": {
    "published": "2007-06-29", "released": "2007-06-28",
    "release_time": ("accepted by EDGAR 2007-06-28 21:37:20 UTC (23:37 in Rome, after the Borsa Italiana close), so it counts from the "
                     "next Borsa Italiana trading day, 2007-06-29"),
    "title": "Enel S.p.A. Annual Report on Form 20-F for the fiscal year ended December 31, 2006",
    "url": "https://www.sec.gov/Archives/edgar/data/1096200/000115697307001060/u53008e20vf.htm",
    "listed_on": "https://data.sec.gov/submissions/CIK0001096200.json",
    "supports": ("the history vintage (IFRS-EU 2004-2006: operating revenues, income before taxes, EPS from continuing operations, "
                 "average shares, the segments' gross operating margin), rule T, the 2006 dividend, the business description"),
}}
for k, (fn, rel, title) in REL.items():
    D[k].quote(re.sub(r"\s+", " ", D[k].lines[0]).strip()[:30])     # the release's own first line
    sources[k] = {"published": next_tday(rel), "released": rel,
                  "release_time": (f"Enel's press release dated {rel}; it states no time of day, so it counts from the next Borsa "
                                   f"Italiana trading day, {next_tday(rel)}"),
                  "title": f"Enel press release: {title}", "url": PDF_BASE + fn + ".pdf",
                  "listed_on": LIST_PAGE, "supports": ""}

# ── the FY2006 20-F: the first history vintage (IFRS-EU 2004-2006) ─────────────────────────────────────────────────────
rev = S20.row(r"^Operating revenues \| 31,027")[:3]
pti = S20.row(r"^Income before taxes \| 5,018")[:3]
tax = S20.row(r"^Income taxes \| 2,116")[:3]
oi = S20.row(r"^Operating income \| 5,870")[:3]
eps_c = S20.row(r"^Diluted earnings from continuing operations per share \(euro\)")
assert eps_c[:3] == [0.50, 0.46, 0.48], eps_c          # 2006, 2005, 2004 (the statement's column order)
S20.quote("Calculated on the basis of the average number of ordinary shares in the year (6,169,511,965 in 2006, 6,142,108,113 in 2005, 6,083,948,691 in 2004)")
gom = {2006: S20.row(r"^Gross operating margin \| 175 \| 3,149")[7], 2005: S20.row(r"^Gross operating margin \| 152 \| 3,407")[7],
       2004: S20.row(r"^Gross operating margin \| 386 \| 3,615")[7]}
assert gom == {2006: 8019, 2005: 7745, 2004: 8071}, gom
seg06 = S20.row(r"^Total revenues \| 21,108")
assert seg06 == [21108, 15661, 5707, 3068, 1178, 1161, -9370, 38513, 38513], seg06
Y = [2004, 2005, 2006]
REV = dict(zip(Y, rev)); PTI = dict(zip(Y, pti)); OI = dict(zip(Y, oi))
assert REV == {2004: 31027, 2005: 33787, 2006: 38513} and PTI == {2004: 5018, 2005: 4794, 2006: 5168} and OI == {2004: 5870, 2005: 5538, 2006: 5819}
business = S20.quote("We are the principal electricity operator in Italy, with the leading position in the generation, distribution and sale of electricity.")
div06 = S20.quote("Enel’s shareholders resolved to pay an aggregate dividend of approximately €3.0 billion, or €0.49 per ordinary share, in respect of the fiscal year that ended December 31, 2006")
pct = lambda a, b: round(round((b / a - 1) * 100, 4), 2)
mbp = lambda n1, d1, n0, d0: round(round((n1 / d1 - n0 / d0) * 10000, 4), 2)
v06 = {
    "published": "2007-06-29", "source": "SE1", "kind": "annual report (Form 20-F)", "fy_label": "FY06",
    "eps_normalized": {"2004": 0.48, "2005": 0.46, "2006": 0.50}, "eps_excluded": {},
    "eps_basis": ("diluted earnings from continuing operations per share as the IFRS-EU statement of income prints it (Enel computes it "
                  "on the consolidated net income, minority interests included: 2006 €3,101 million over 6,169.5 million shares)"),
    "revenue_eur_b": {str(y): REV[y] / 1000 for y in Y},
    "diluted_shares_m": {"2004": 6083.948691, "2005": 6142.108113, "2006": 6169.511965},
    "normalization": ("IFRS-EU diluted EPS from continuing operations, 2004-2006 (the first IFRS years; 2002-2003 are printed in US GAAP "
                      "only, another basis, and unused); no year's listed items meet the one-off tests (2006's €263 million Wind-Weather "
                      "equity exchange income against €3,101 million; the Terna and Wind gains of 2004-2005 are in discontinued operations)"),
    "revenue_note": "IFRS-EU operating revenues, 2004-2006, € bn (the 20-F's selected data)",
    "shares_note": "the average number of ordinary shares in the year (the EPS note), M; the options are the only issuance, no repurchases",
    "check_year": 2006, "check_pretax_margin": round(PTI[2006] / REV[2006] * 100, 2), "tax_rate": round(2067 / 5168, 4),
    "prev_fy_ebitda_margin": round(8019 / 38513 * 100, 2), "prev_fy_sales_growth": pct(REV[2005], REV[2006]),
    "groups": [["Domestic Sales", 21.108, None], ["Domestic Generation and Energy Management", 15.661, None],
               ["Infrastructure and Networks", 5.707, None], ["International", 3.068, None], ["Parent Company", 1.178, None],
               ["Services and Other Activities", 1.161, None], ["Eliminations and adjustments", -9.370, None]],
    "groups_basis": "2006 division revenues (the 20-F's segment note, before intersegment eliminations), € bn",
    "dividend": {"annual": 0.49, "year": 2006, "note": "the total dividend for 2006 the shareholders resolved (€0.20 interim and €0.29 balance)"},
    "business_quote": business,
    "cyclical_note": "the FY2006 20-F does not call Enel's business cyclical (no 'cyclical' in it)",
}
seg05 = S20.row(r"^Total revenues \| 19,487")[:7]
assert seg05 == [19487, 12995, 5532, 1858, 1118, 1741, -8944], seg05
v06["groups"] = [[n, r, pct(p5, r * 1000)] for (n, r, _), p5 in zip(v06["groups"], seg05)]

# ── the prints: each release's period figures (revenues, EBITDA, EBIT, income before taxes, Group net income) ────────────
def hl(k, after=None, nth=0):
    d = D[k]
    a = after or r"(?i)highlights"
    out = {}
    for lab, key in (("Revenues", "rev"), ("EBITDA", "ebitda"), ("EBIT", "ebit"), ("Group net income", "ni")):
        v = d.row(rf"^\s*{lab}\s+(?=\(?[\d,]+\)?\s)", after=a, nth=nth)
        out[key], out[key + "_prior"] = v[0], v[1]
    return out


def pti_row(k, pat=r"(?i)income before taxes", nth=0):
    return D[k].row(pat, nth=nth)


P = {}
P["Q1 2007"] = dict(hl("EN1"), pti=1584, pti_prior=1452)
assert pti_row("EN1")[:2] == [1584, 1452]
P["H1 2007"] = dict(hl("EN2", after=r"Consolidated financial highlights"))
p = pti_row("EN2"); P["H1 2007"].update(pti=p[0], pti_prior=p[1])
P["9M 2007"] = dict(hl("EN3", after=r"Consolidated financial highlights"))
P["Q3 2007"] = dict(hl("EN3", after=r"Consolidated Results for the Third Quarter of 2007"))
p = pti_row("EN3", r"INCOME BEFORE TAXES")
P["Q3 2007"].update(pti=p[0], pti_prior=p[1]); P["9M 2007"].update(pti=p[4], pti_prior=p[5])
P["FY 2007"] = dict(hl("EN6", after=r"Consolidated financial highlights"))
p = pti_row("EN6"); P["FY 2007"].update(pti=p[0], pti_prior=p[1])
P["Q1 2008"] = dict(hl("EN7", after=r"Consolidated financial highlights"))
p = pti_row("EN7", r"INCOME BEFORE TAXES"); P["Q1 2008"].update(pti=p[0], pti_prior=p[1])
P["H1 2008"] = dict(hl("EN8", after=r"Group net income: 2,851|^Revenues\s+29,316"))
p = pti_row("EN8"); P["H1 2008"].update(pti=p[0], pti_prior=p[1])
P["9M 2008"] = dict(hl("EN10", after=r"Consolidated financial highlights"))
P["Q3 2008"] = dict(hl("EN10", after=r"Consolidated results for the third quarter of 2008"))
p = pti_row("EN10", r"INCOME BEFORE TAXES")
P["Q3 2008"].update(pti=p[0], pti_prior=p[1]); P["9M 2008"].update(pti=p[4], pti_prior=p[5])
P["FY 2008"] = dict(hl("EN13", after=r"Consolidated financial highlights"))
p = pti_row("EN13"); P["FY 2008"].update(pti=p[0], pti_prior=p[1])
P["Q1 2009"] = dict(hl("EN14", after=r"Consolidated financial highlights"))
p = pti_row("EN14", r"INCOME BEFORE TAXES"); P["Q1 2009"].update(pti=p[0], pti_prior=p[1])
P["H1 2009"] = dict(hl("EN18", after=r"Consolidated financial highlights|^Revenues\s+28,457"))
p = pti_row("EN18"); P["H1 2009"].update(pti=p[0], pti_prior=p[1])
P["9M 2009"] = dict(hl("EN21", after=r"^Revenues\s+45,687"))
P["Q3 2009"] = dict(hl("EN21", after=r"Consolidated financial highlights for the third quarter of 2009"))
p = pti_row("EN21", r"INCOME BEFORE TAXES")
P["Q3 2009"].update(pti=p[0], pti_prior=p[1]); P["9M 2009"].update(pti=p[4], pti_prior=p[5])
WANT = {   # the figures as each release prints them (asserted: a layout change fails loudly)
    "Q1 2007": (9728, 10251, 2332, 2107, 1709, 1583, 943, 842, 1584, 1452),
    "H1 2007": (18857, 19065, 4462, 4361, 3134, 3565, 1982, 1978, 3222, 3276),
    "9M 2007": (28760, 28621, 6711, 6264, 4751, 4885, 2678, 2640, 4427, 4394),
    "Q3 2007": (9903, 9556, 2249, 1903, 1617, 1320, 696, 662, 1205, 1118),
    "FY 2007": (43673, 38513, 10023, 8019, 6990, 5819, 3977, 3036, 6088, 5168),
    "Q1 2008": (15082, 9728, 3445, 2332, 2337, 1709, 1004, 943, 1612, 1584),
    "H1 2008": (29316, 18857, 7405, 4462, 5285, 3134, 2851, 1982, 3866, 3222),
    "9M 2008": (45302, 28760, 11312, 6711, 8184, 4751, 4982, 2678, 5956, 4427),
    "Q3 2008": (15986, 9903, 3907, 2249, 2899, 1617, 2131, 696, 2090, 1205),
    "FY 2008": (61184, 43688, 14318, 9840, 9541, 6781, 5293, 3916, 6379, 5908),
    "Q1 2009": (14863, 15082, 3850, 3374, 2740, 2180, 1908, 947, 3065, 1463),
    "H1 2009": (28457, 29324, 7939, 7322, 5579, 5027, 3524, 2739, 5391, 3624),
    "9M 2009": (45687, 45314, 12486, 11228, 8823, 7838, 4711, 4813, 7847, 5632),
    "Q3 2009": (17230, 15990, 4547, 3906, 3244, 2811, 1187, 2074, 2456, 2008),
}
KEYS = ("rev", "rev_prior", "ebitda", "ebitda_prior", "ebit", "ebit_prior", "ni", "ni_prior", "pti", "pti_prior")
for k, w in WANT.items():
    assert tuple(P[k][x] for x in KEYS) == w, (k, [P[k][x] for x in KEYS], w)


def minus(a, b):
    return {x: P[a][x] - P[b][x] for x in KEYS}


Q = {"Q1 2007": P["Q1 2007"], "Q2 2007": minus("H1 2007", "Q1 2007"), "Q3 2007": P["Q3 2007"], "Q4 2007": minus("FY 2007", "9M 2007"),
     "Q1 2008": P["Q1 2008"], "Q2 2008": minus("H1 2008", "Q1 2008"), "Q3 2008": P["Q3 2008"], "Q4 2008": minus("FY 2008", "9M 2008"),
     "Q1 2009": P["Q1 2009"], "Q2 2009": minus("H1 2009", "Q1 2009"), "Q3 2009": P["Q3 2009"]}
DERIVED = {"Q2 2007": "the half year less the first quarter (the H1 2007 and Q1 2007 releases)",
           "Q4 2007": "the year less the nine months (the 2007 results and the 30 September 2007 releases)",
           "Q2 2008": "the half year less the first quarter (the H1 2008 and Q1 2008 releases)",
           "Q4 2008": "the year less the nine months (the 2008 results and the 30 September 2008 releases, each year-ago column as each prints it)",
           "Q2 2009": "the half year less the first quarter (the H1 2009 and Q1 2009 releases, the 2008 columns restated as each prints them)"}
SRC = {"Q1 2007": "EN1", "Q2 2007": "EN2", "Q3 2007": "EN3", "Q4 2007": "EN6", "Q1 2008": "EN7", "Q2 2008": "EN8", "Q3 2008": "EN10",
       "Q4 2008": "EN13", "Q1 2009": "EN14", "Q2 2009": "EN18", "Q3 2009": "EN21"}
ALSO = {"Q2 2007": ["EN1"], "Q4 2007": ["EN3"], "Q2 2008": ["EN7"], "Q4 2008": ["EN10"], "Q2 2009": ["EN14"]}

# the financial calendars (the boards' scheduled dates) and their updates, for the 'next print' line
calendars = [
    {"published": sources["EN4"]["published"], "source": "EN4", "entries": [
        ["2008-01-31", D["EN4"].quote("January 31, 2008: preliminary consolidated data for the year ended December 31, 2007.")],
        ["2008-03-12", "March 12, 2008: consolidated financial statements of the Enel Group (the 2007 results)"],
        ["2008-05-13", D["EN4"].quote("May 13, 2008: report on the first quarter 2008.")],
        ["2008-07-31", D["EN4"].quote("July 31, 2008: half-year report as of June 30, 2008.")],
        ["2008-11-11", D["EN4"].quote("November 11, 2008: report on the third quarter 2008.")]]},
    {"published": sources["EN11"]["published"], "source": "EN11", "entries": [
        ["2009-02-03", D["EN11"].quote("February 3, 2009: preliminary consolidated data for the year ended December 31, 2008.")],
        ["2009-03-11", "March 11, 2009: consolidated financial statements of the Enel Group (the 2008 results)"],
        ["2009-05-12", D["EN11"].quote("May 12, 2009: interim financial report at March 31, 2009.")],
        ["2009-07-30", D["EN11"].quote("July 30, 2009: half-year financial report at June 30, 2009.")],
        ["2009-11-12", D["EN11"].quote("November 12, 2009: interim financial report at September 30, 2009.")]]},
    {"published": sources["EN20"]["published"], "source": "EN20", "entries": [
        ["2009-11-04", "November 4, 2009: the interim financial report at 30 September 2009, brought forward"]]},
    {"published": sources["EN22"]["published"], "source": "EN22", "entries": []},
]
D["EN4"].quote("March 12, 2008: consolidated financial statements of the Enel Group, proposed")
D["EN11"].quote("March 11, 2009: consolidated financial statements of the Enel Group, proposed")
D["EN22"].quote("February 4th,2010: preliminary consolidated data for the year ended December31st,")
D["EN22"].quote("March 17th, 2010: consolidated financial statements of the Enel Group, proposed")
calendars[3]["entries"] = [["2010-02-04", "February 4th, 2010: preliminary consolidated data for the year ended December 31st, 2009"],
                           ["2010-03-17", "March 17th, 2010: consolidated financial statements of the Enel Group (the 2009 results)"]]
D["EN20"].quote("has been brought forward to 4th November 2009 from 12th November 2009.")

# ── the full years the Q4 releases print (the history between 20-F vintages: no later annual report is reachable) ───────
eps07 = D["EN6"].row(r"^Diluted earnings from continuing operations per share\(1\)")
assert eps07[1:3] == [0.65, 0.50], eps07
D["EN6"].quote("Calculated on the basis of the average number of ordinary shares in the year (6,182,314,371 in 2007 and 6,169,511,965 in")
tax07 = D["EN6"].row(r"^Income taxes\s+2,002")
assert tax07[:2] == [2002, 2067]
eps08 = D["EN13"].row(r"^\s*Diluted earnings from continuing operations per share\s+0.95")
assert eps08[:3] == [0.95, 0.63, 0.65], eps08
D["EN13"].quote("Calculated on the basis of the average number of ordinary shares in the year (6,185,730,695 in 2008 and 6,182,314,371 in 2007)")
tax08 = D["EN13"].row(r"^\s*Income taxes\s+585")
assert tax08[:3] == [585, 1956, 2002]
pti08 = D["EN13"].row(r"^\s*Income before taxes\s+6,379")
assert pti08[:3] == [6379, 5908, 6088]
div07 = D["EN6"].quote("Total proposed dividend for 2007: 0.49 euros per share (of which 0.20 euros per share paid as an interim dividend in November 2007)")
div08 = D["EN13"].quote("Total proposed dividend for 2008: 0.49 euros per share (of which 0.20 euros per share paid as an interim dividend in November 2008)")
realign = D["EN13"].quote("the positive impact (1,858 million euros) of the adjustment to deferred taxation following the realignment of the differences between the statutory and tax values of certain items of property, plant and equipment")
ires = D["EN13"].quote("the negative impact (290 million euros) of the increase in the corporate income tax rate (IRES) established by Decree Law 112/08")
eqx = D["EN6"].quote("Excluding income generated from the Wind-Weather equity exchange (263")
plan07 = D["EN6"].quote("Earnings per share in 2012 should exceed 0.83 euros")
plan08 = D["EN13"].quote("Net ordinary income to reach 4 billion euros in 2010 and 5 billion euros in 2013")
ebitda08w = D["EN10"].quote("EBITDA of over 14 billion euros")
endesa07 = D["EN6"].quote("As of October 2007, Enel, through its subsidiary Enel Energy Europe S.r.l., has acquired control of the Spanish company Endesa SA (in which, as of that date, it holds 67.05% of the share capital) jointly with its partner Acciona SA")
endesa09 = D["EN18"].quote(D["EN18"].lines[[i for i, l in enumerate(D["EN18"].lines) if "Endesa" in l][0]].strip())
seg07 = {"Domestic Sales": D["EN6"].row(r"^\s*Revenues\s+22,271")[0], "Domestic Generation and Energy Management": D["EN6"].row(r"^\s*Revenues\s+18,207")[0],
         "Infrastructure and Networks": D["EN6"].row(r"^\s*Revenues\s+5,762")[0], "International": D["EN6"].row(r"^\s*Revenues\s+7,654")[0],
         "Parent Company": D["EN6"].row(r"^\s*Revenues\s+1,079")[0], "Services and Other Activities": D["EN6"].row(r"^\s*Revenues\s+1,147")[0]}
seg07_prior = {"Domestic Sales": 21360, "Domestic Generation and Energy Management": 15657, "Infrastructure and Networks": 5707,
               "International": 3068, "Parent Company": 1186, "Services and Other Activities": 1161}
seg08 = [("Sales", r"22,609", 22179), ("Generation and Energy Management", r"22,143", 17062), ("Engineering and Innovation", r"1,005", 930),
         ("Infrastructure and Networks", r"6,537", 5457), ("Iberia and Latin America", r"15,805", 4517), ("International", r"4,708", 2794),
         ("Renewable Energy", r"1,852", 1536), ("Parent Company", r"734", 1068)]
g08 = []
for n, rx, prior in seg08:
    v = D["EN13"].row(rf"^\s*Revenues\s+{rx}\s")
    assert v[1] == prior, (n, v)
    g08.append([n, v[0] / 1000, pct(prior, v[0])])
e08, e08p = 61184 - sum(x[1] * 1000 for x in g08), 43688 - sum(p for _, _, p in seg08)
g08.append(["Eliminations and adjustments", round(e08 / 1000, 3), pct(e08p, e08)])
g07 = [[n, v / 1000, pct(seg07_prior[n], v)] for n, v in seg07.items()]
e07, e07p = 43673 - sum(seg07.values()), 38513 - sum(seg07_prior.values())
g07.append(["Eliminations and adjustments", round(e07 / 1000, 3), pct(e07p, e07)])


def fy_actual(fy):
    if fy == 2007:
        return {"fy": 2007, "eps": 0.65, "revenue_eur_b": 43.673, "shares_m": 6182.314371, "pti_m": 6088.0, "tax_m": 2002.0,
                "ebitda_m": 10023.0, "groups": g07, "groups_basis": "2007 division revenues (the 2007 results release, before intersegment eliminations), € bn",
                "dividend": {"annual": 0.49, "year": 2007, "note": "the total dividend for 2007 the Board proposed: '" + div07 + "'"},
                "eps_basis": "the release's diluted earnings from continuing operations per share (2006 at €0.50 as the 20-F)",
                "one_off_test": (f"no item of 2007 is listed as a one-off; kept"),
                "restates": {}}
    return {"fy": 2008, "eps": 0.95, "revenue_eur_b": 61.184, "shares_m": 6185.730695, "pti_m": 6379.0, "tax_m": 585.0,
            "ebitda_m": 14318.0, "groups": g08, "groups_basis": "2008 division revenues (the 2008 results release, before intersegment eliminations), € bn",
            "dividend": {"annual": 0.49, "year": 2008, "note": "the total dividend for 2008 the Board proposed: '" + div08 + "'"},
            "eps_basis": ("the release's diluted earnings from continuing operations per share; it restates 2007 to €0.63 (the completed "
                          "Endesa purchase price allocation and the assets sold to E.On as discontinued operations)"),
            "one_off_test": ("the release lists '" + realign + "', net of '" + ires + "': €1,568 million of net one-off benefits against "
                             "€4,226 million of income from continuing operations without them (€5,794 million less €1,568 million), under "
                             "the mirror of the AAPL FY2002 test, so 2008 is kept at €0.95"),
            "restates": {"2007": {"eps": 0.63, "revenue_eur_b": 43.688,
                                  "why": "the 2008 results release's '2007 restated' column (diluted EPS from continuing operations €0.63, revenues €43,688 million)"}}}


prints = []
for qn, q in Q.items():
    fy, qq = int(qn[3:]), int(qn[1])
    src = SRC[qn]
    p = {"quarter": qn, "fy": fy, "q": qq, "published": sources[src]["published"], "source": src, "release": REL[src][1],
         "raw": {"rev_m": q["rev"], "rev_prior_m": q["rev_prior"], "ebitda_m": q["ebitda"], "ebitda_prior_m": q["ebitda_prior"],
                 "ebit_m": q["ebit"], "ebit_prior_m": q["ebit_prior"], "pti_m": q["pti"], "pti_prior_m": q["pti_prior"],
                 "ni_m": q["ni"], "ni_prior_m": q["ni_prior"]},
         "sales_b": round(q["rev"] / 1000, 4), "sales_pct": round(pct(q["rev_prior"], q["rev"]), 1),
         "ebitda_pct": round(pct(q["ebitda_prior"], q["ebitda"]), 1), "ebit_pct": round(pct(q["ebit_prior"], q["ebit"]), 1),
         "ebitda_margin": round(q["ebitda"] / q["rev"] * 100, 2),
         "ebitda_margin_bp": round(mbp(q["ebitda"], q["rev"], q["ebitda_prior"], q["rev_prior"]), 1),
         "pretax_margin": round(q["pti"] / q["rev"] * 100, 2),
         "pretax_margin_bp": round(mbp(q["pti"], q["rev"], q["pti_prior"], q["rev_prior"]), 1)}
    p["raw"]["nfd_m"] = D[src].row(r"^\s*Net financial debt(?: at 31 December)?\s+(?=[\d,]+)", strip=True)[0]
    if qn in DERIVED:
        p["derived"] = DERIVED[qn]
        p["sources_also"] = ALSO[qn]
    if qq == 4:
        p["fy_actual"] = fy_actual(fy)
    prints.append(p)

# the interim dividends the Board approved (display only: the annual rate is the year's total the Board proposes)
notes = {
    "Q2 2008": "the Board to approve an interim dividend for 2008 of €0.20 a share (" + D["EN8"].quote("for 2008 of 0.20 euros per share to be paid on 27 November.") + ")",
    "Q3 2008": "an interim dividend for 2008 of €0.20 a share was approved on 11 September 2008",
    "Q4 2008": ("the 2009-2013 plan: a rights issue of up to €8 billion, a new dividend policy from 2009 (60% of consolidated net ordinary "
                "income) and 2010 targets ('" + plan08 + "'), no 2009 EPS figure"),
    "Q3 2009": "an interim dividend for 2009 of €0.10 a share was approved on 1 October 2009 (the 60% payout policy)",
}
D["EN9"].quote("dividend for 2008 of 0.20 euros per share")
D["EN19"].quote(D["EN19"].lines[0].strip())
for p in prints:
    if p["quarter"] in notes:
        p["note"] = notes[p["quarter"]]

# the rights offering: its bonus element is a split by the existing rule (retro/README.md, "ENEL"), effective on the first
# ex-rights day; the factor is the theoretical ex-rights price over the last cum-rights close (13 new shares for 25 at €2.48)
terms = D["EN16"].quote("The subscription price has been set at 2.48 euros per share, while the option ratio has been set such that rights to subscribe for 13 new shares will be granted in respect of every 25 existing shares.")
trade = D["EN15"].quote("the offered rights may be exercised from June 1 to June 19, 2009 (the “offer period”) and will be traded on the Exchange from June 1 to June 12, 2009.")
closed = D["EN17"].quote("The new share capital of Enel is equal to 9,403,357,795 euros, divided into the same number of ordinary shares, with a par value of 1 euro each.")
cum = 4.18      # the last cum-rights close (Borsa Italiana, 2009-05-29), Yahoo's 3.5984 x 158.84/136.74 (see the split note)
terp = (25 * cum + 13 * 2.48) / 38
splits = [{"published": sources["EN16"]["published"], "source": "EN16", "sources_also": ["EN15", "EN17"], "effective": "2009-06-01",
           "ratio": round(cum / terp, 10), "ratio_num": round(25 * cum * 38 / 25, 4), "ratio_den": round(25 * cum + 13 * 2.48, 4),
           "kind": "rights offering (its bonus element)",
           "terms": terms, "trading": trade, "closed": closed,
           "note": ("13 new shares for every 25 at €2.48; the first ex-rights day is 2009-06-01 (the rights traded from June 1); the bonus "
                    "factor is the theoretical ex-rights price (25 x €4.18 + 13 x €2.48) / 38 = €3.5984 over the last cum-rights close, "
                    "€4.18 on 2009-05-29: 0.860866, so per-share facts published before 2009-06-01 are multiplied by it (divided by the "
                    "ratio 1.161620) and share counts divided by it from that day; Yahoo's ENEL.MI series applies the same factor to every "
                    "close and dividend before 2009-06-01 without recording an event (retro/yahoo_unrecorded_factors.json)")}]
assert abs(splits[0]["ratio"] - 158.84 / 136.74) < 1e-9

rule_t = {"_doc": ("rule T over the annual changes the first built date's annual filing prints (the FY2006 20-F, IFRS-EU 2004-2006: two "
                   "changes each, the bounds rule's minimum): XBULL the best, BULL the median, BASE the worst, BEAR one median-to-worst "
                   "step beyond the worst, rounded half up to whole percent and to 10 bp")}
vals = {"revenue": {"2005": pct(REV[2004], REV[2005]), "2006": pct(REV[2005], REV[2006])},
        "ebitda": {"2005": pct(gom[2004], gom[2005]), "2006": pct(gom[2005], gom[2006])},
        "ebit": {"2005": pct(OI[2004], OI[2005]), "2006": pct(OI[2005], OI[2006])},
        "ebitda_margin": {"2005": mbp(gom[2005], REV[2005], gom[2004], REV[2004]), "2006": mbp(gom[2006], REV[2006], gom[2005], REV[2005])},
        "pretax_margin": {"2005": mbp(PTI[2005], REV[2005], PTI[2004], REV[2004]), "2006": mbp(PTI[2006], REV[2006], PTI[2005], REV[2005])}}
import math
for k, v in vals.items():
    unit = 10 if "margin" in k else 1
    s = sorted(v.values()); med = (s[0] + s[1]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[k] = {"unit": unit, "lower_is_better": False, "values": v,
                 "thresholds": {"BEAR": r(s[0] + (s[0] - med)), "BASE": r(s[0]), "BULL": r(med), "XBULL": r(s[1])}}

# ── the preliminary results releases (EN5, EN12): no print (the WM and WFC rule: no income statement, no EPS); each states the year's
# revenues, so the year less the nine months is an estimate for the quarter just ended, read as that quarter's guide (the TMO, AMD and
# SBUX rule), against the year-ago quarter: the prior year as the release states it less the year-ago nine months as the nine-months
# release printed them. The revenues are rounded (43.6 and 61 billion euros), so each estimate is approximate; decided here ──────────
pre07 = D["EN5"].quote("Revenues amounted to 43.6 billion euros, up 13.2% compared to 38.5 billion euros in")
pre08 = D["EN12"].quote("Revenues were 61 billion euros, a 40% increase versus 43.7 billion euros in 2007.")
div07w = D["EN5"].quote("We forecast a total dividend for 2007 not lower than 49 euro cents per")
ebitda07w = D["EN5"].quote("EBITDA: over 10 billion euros (8 billion euros in 2006, +25%)")
ebitda08w2 = D["EN12"].quote("EBITDA: over 14.2 billion euros (9.8 billion euros in 2007, +45%)")
guides = []
for src, fy, q, fy_m, prior_m, nine, nine_prior, nine_src, quote, words in (
        ("EN5", 2007, "Q4 2007", 43600.0, 38500.0, 28760.0, 28621.0, "EN3", pre07,
         "'" + ebitda07w + "' (a bound) and the CEO's '" + div07w + " share' (a bound): text, no field"),
        ("EN12", 2008, "Q4 2008", 61000.0, 43700.0, 45302.0, 28760.0, "EN10", pre08,
         "'" + ebitda08w2 + "' (a bound): text, no field")):
    assert P["9M %d" % fy]["rev"] == nine and P["9M %d" % fy]["rev_prior"] == nine_prior
    est, est_prior = fy_m - nine, prior_m - nine_prior
    guides.append({"published": sources[src]["published"], "source": src, "kind": "prelim_quarter_revenue", "fy": fy, "q": 4,
                   "quarter": q, "doc": "preliminary results release of " + REL[src][1], "quote": quote,
                   "fy_revenue_m": fy_m, "prior_fy_revenue_m": prior_m, "nine_m": nine, "nine_prior_m": nine_prior,
                   "nine_source": nine_src, "est_m": est, "est_prior_m": est_prior, "growth_pct": round(pct(est_prior, est), 1),
                   "words": words,
                   "note": ("the release's %s revenues (rounded to %s) less the nine months' EUR %s million (%s): an estimate for the quarter "
                            "just ended, read as its guide (the TMO, AMD and SBUX rule); the release is no print (no income statement or EPS)"
                            % (fy, "EUR 0.1 billion" if fy == 2007 else "the billion", f"{nine:,.0f}", nine_src))})
assert [g["growth_pct"] for g in guides] == [50.2, 5.1], [g["growth_pct"] for g in guides]

listing_q = S20.quote("Enel’s ordinary shares are quoted in euros on Mercato Telematico Azionario (“Telematico”), the Italian automated screen-based trading market managed by Borsa Italiana S.p")
adr_q = S20.quote("are listed on the New York Stock Exchange, where they are traded under the symbol “EN.”")
listings = [{"published": "2007-06-29", "source": "SE1", "effective": "1999-11-02", "exchange": "Borsa Italiana", "symbol": "ENEL",
             "quote": listing_q,
             "note": ("the ordinary shares on Borsa Italiana's Mercato Telematico Azionario, in euros (Yahoo's ENEL.MI series from 1999-11-02); "
                      "the NYSE ADSs (symbol EN, five shares each) were delisted in December 2007 and are never priced")}]
kind_reading = ("no Enel document read for these dates calls its business cyclical (no 'cyclical' in the FY2006 20-F or in the 2007-2009 "
                "releases)")
for k in D:
    assert "cyclical" not in "\n".join(D[k].lines).lower(), k

facts = {
    "_doc": ("Point-in-time fact sheet for ENEL (Enel S.p.A., ordinary shares, Borsa Italiana: ENEL), generated by "
             "retro/generators/enel/gen_enel.py from Enel's own press releases (its press-release archive on www.enel.com) and its "
             "FY2006 Form 20-F (EDGAR, CIK 1096200; Enel delisted its ADSs from the NYSE in December 2007). Every value carries its "
             "source and the date it was public; a release states no time of day, so it counts from the next Borsa Italiana trading day."),
    "ticker": "ENEL", "yahoo_symbol": "ENEL.MI", "listed_symbol": "ENEL", "exchange": "Borsa Italiana", "company": "Enel S.p.A.",
    "currency": "EUR",
    "price_basis": ("Yahoo's ENEL.MI series is Enel's ordinary shares on Borsa Italiana in euros; it scales every close and dividend before "
                    "2009-06-01 by the rights offering's factor (0.860866) without recording an event, so "
                    "retro/yahoo_unrecorded_factors.json records it and retro_tool undoes it: the close is the price as traded"),
    "sources": sources, "history_vintages": [v06], "prints": prints, "guides": guides, "events": [], "dividends": [],
    "splits": splits, "distributions": [], "listings": listings, "kind_reading": kind_reading, "business_quote": business, "adr_quote": adr_q, "company_names": [], "calendars": calendars, "rule_t": rule_t,
    "guide_words": [
        {"published": sources["EN6"]["published"], "source": "EN6", "fy": 2008,
         "text": ("the 2008-2012 plan gives cumulative EBITDA, cash flow and debt targets and 'Earnings per share in 2012 should exceed 0.83 "
                  "euros' (a bound for 2012, not the current year): no field"), "quote": plan07},
        {"published": sources["EN10"]["published"], "source": "EN10", "fy": 2008,
         "text": "the CEO's words on 2008: '" + ebitda08w + "' (an EBITDA bound, no revenue, margin or EPS field)", "quote": ebitda08w},
        {"published": sources["EN13"]["published"], "source": "EN13", "fy": 2009,
         "text": ("the 2009-2013 plan's targets are for 2010 and 2013 ('" + plan08 + "'); no 2009 EPS, revenue or margin figure: no field"),
         "quote": plan08}],
    "theme_readings": {"OFFSHORE": [{"published": "2007-06-29", "source": "SE1",
                                      "reading": ("scoped to IT services and consulting; the FY2006 20-F's one 'offshore' is a Chilean "
                                                  "securities register and Enel's internal audit is 'not outsourced': no IT-services "
                                                  "business, out of scope")}]},
    "consolidation": [
        {"published": sources["EN6"]["published"], "source": "EN6", "text": endesa07,
         "reading": "Endesa (67.05%) is consolidated from October 2007 as the releases state it, in every figure as published"},
    ],
    "eqx_quote": eqx,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(PDFDIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{OUT}: {len(sources)} sources, {len(prints)} prints, 1 vintage; checklist {sum(len(v) for v in CHECK.values())} strings")
