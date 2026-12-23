#!/usr/bin/env python3
"""
Extend retro/facts/SLB.json (Schlumberger Limited, NYSE: SLB, CIK 87347) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "SLB 2010-2013"). The readers (row(), need(), num(), prices()) are gen_slb.py's own, taken from its source.

    python3 retro/tools/edgar.py index 87347 DIR              # and gen_slb.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 87347 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/slb/gen_slb_2010.py DIR       # -> retro/facts/SLB.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_slb.py writes. To rebuild from
nothing, run gen_slb.py, then this file. Every figure is read from its own row by label. Asserted: income before charges and its EPS stand in the
reconciliation whose reported income and EPS are the statement's; each year-ago quarter equals that quarter's own release unless a business has
since moved to discontinued operations; the growth the release states for Oilfield Services equals the growth derived; the quarters add to the year;
each full year agrees between the release and the 10-K; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2013-12-31 are read.

Segments. To Q4 2010 Oilfield Services is the segment of that name before Smith International (the four areas and Other), as in 2008-2009.
From Q1 2011 it is the three product groups, with WesternGeco, M-I SWACO, Smith Oilfield and Geoservices in it and Distribution outside it. The
year-ago figures of 2011 on that basis are the year-ago release's segments added up (total revenue less Distribution). Year-ago areas: no release
of Q1 to Q3 2011 prints them. The company's pro forma table (8-K of 2011-01-21) stands from the release to the 10-Q, and the 10-Q's own
year-ago column after it ('area_update'). From Q4 2011 to Q4 2012 they come from the release that first printed the quarter, and from Q1 2013
from the release itself.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_slb.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_slb.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "ef9ddc97506cf11505764959bbeefdca48f92f8ec5f847381a8c4eeced11ff18"

SRC = {
    "SL26": ("0001193125-10-010154", "eightk", "Q4 and full-year 2009 results (8-K, exhibits 99.1 and 99.2)", "the Q4 2009 print and the 2009 figures"),
    "SL27": ("0001193125-10-023041", "tenk", "FY2009 Form 10-K", "the FY2009 history vintage: 2005-2009; the business and risk sentences"),
    "SL28": ("0001193125-10-035707", "eightk", "Schlumberger and Smith International announce a merger agreement (8-K, exhibit 99.1)", "the merger agreement, in words"),
    "SL29": ("0001193125-10-090649", "eightk", "Q1 2010 results (8-K, exhibits 99.1 and 99.2)", "the Q1 2010 print"),
    "SL30": ("0001193125-10-137240", "eightk", "Schlumberger Updates Activity Outlook (8-K, exhibit 99.1)", "the drilling moratorium in the US Gulf of Mexico, in words"),
    "SL31": ("0001193125-10-164361", "eightk", "Q2 2010 results (8-K, exhibits 99.1 and 99.2)", "the Q2 2010 print"),
    "SL32": ("0001193125-10-199617", "eightk", "Schlumberger and Smith complete the merger (8-K)", "the completion of the merger, in words"),
    "SL33": ("0001193125-10-210290", "eightk", "Presentation at the Barclays Capital CEO Energy-Power Conference 2010 (8-K, exhibit 99.1)", "the merger's effect on earnings, in words"),
    "SL34": ("0001193125-10-234061", "eightk", "Q3 2010 results (8-K, exhibits 99.1 and 99.2)", "the Q3 2010 print"),
    "SL35": ("0000950123-11-004288", "eightk", "Q4 and full-year 2010 results (8-K, exhibits 99.1 and 99.2)", "the Q4 2010 print, the 2010 figures and the $0.25 dividend"),
    "SL36": ("0000950123-11-004430", "eightk", "Unaudited pro forma historical information by product group and area (8-K, exhibit 99.1)", "the 2010 quarters by area as if Smith and Geoservices had been owned"),
    "SL37": ("0000950123-11-009144", "tenk", "FY2010 Form 10-K", "the FY2010 history vintage: 2006-2010; the business and risk sentences"),
    "SL38": ("0000950123-11-029495", "eightk", "Presentation at the 39th Annual Howard Weil Energy Conference (8-K, exhibit 99)", "the first quarter's disruptions, in words"),
    "SL39": ("0000950123-11-037518", "eightk", "Q1 2011 results (8-K, exhibits 99.1 and 99.2)", "the Q1 2011 print; Q4 2010 by area and product group"),
    "SL40": ("0000950123-11-039827", "tenq", "Q1 2011 Form 10-Q", "Q1 2010 by area as reported"),
    "SL41": ("0000950123-11-067339", "eightk", "Q2 2011 results (8-K, exhibits 99.1 and 99.2)", "the Q2 2011 print"),
    "SL42": ("0000950123-11-068781", "tenq", "Q2 2011 Form 10-Q", "Q2 2010 by area as reported"),
    "SL43": ("0000950123-11-091100", "eightk", "Q3 2011 results (8-K, exhibits 99.1 and 99.2)", "the Q3 2011 print"),
    "SL44": ("0000950123-11-092021", "tenq", "Q3 2011 Form 10-Q", "Q3 2010 by area as reported"),
    "SL45": ("0001193125-12-017658", "eightk", "Q4 and full-year 2011 results (8-K, exhibits 99.1 and 99.2)", "the Q4 2011 print, the 2011 figures and the $0.275 dividend"),
    "SL46": ("0001193125-12-034426", "tenk", "FY2011 Form 10-K", "the FY2011 history vintage: 2007-2011; the business and risk sentences"),
    "SL47": ("0001193125-12-171748", "eightk", "Q1 2012 results (8-K, exhibits 99.1 and 99.2)", "the Q1 2012 print"),
    "SL48": ("0001193125-12-308062", "eightk", "Q2 2012 results (8-K, exhibits 99.1 and 99.2)", "the Q2 2012 print"),
    "SL49": ("0001193125-12-427824", "eightk", "Q3 2012 results (8-K, exhibits 99.1 and 99.2)", "the Q3 2012 print"),
    "SL50": ("0001193125-12-502774", "eightk", "Fourth-Quarter 2012 Operational Update (8-K, exhibit 99.1)", "the fourth quarter's shortfall, in words"),
    "SL51": ("0001193125-13-016649", "eightk", "Q4 and full-year 2012 results (8-K, exhibits 99.1 and 99.2)", "the Q4 2012 print, the 2012 figures, 2011 without Distribution and the $0.3125 dividend"),
    "SL52": ("0001193125-13-031766", "tenk", "FY2012 Form 10-K", "the FY2012 history vintage: 2008-2012; the business and risk sentences"),
    "SL53": ("0001193125-13-111304", "eightk", "Presentation at the 41st Annual Howard Weil Energy Conference (8-K, exhibit 99)", "the 2013 earnings goal, in words"),
    "SL54": ("0001193125-13-161570", "eightk", "Q1 2013 results (8-K, exhibits 99.1 and 99.2)", "the Q1 2013 print"),
    "SL55": ("0001193125-13-294854", "eightk", "Q2 2013 results (8-K, exhibits 99.1 and 99.2)", "the Q2 2013 print"),
    "SL56": ("0001193125-13-403094", "eightk", "Q3 2013 results (8-K, exhibits 99.1 and 99.2)", "the Q3 2013 print"),
}
# the 10-Qs that follow the releases of 2010 and 2012 (a check only: none is a source)
TENQ = {"SL29": "0001193125-10-096102", "SL31": "0001193125-10-170695", "SL34": "0001193125-10-240873", "SL47": "0001193125-12-180984", "SL48": "0001193125-12-313818"}
_readers = _part("FILE, TXT, ROWS, CHECK", "PX = prices()")
_readers = _readers.replace('"eightk": "EX-99.1__*" if doc == "main"', '"eightk": "EX-99*__*" if sid in ONE_EXHIBIT else "8-K__*" if doc == "8k" else "EX-99.1__*" if doc == "main"')
ONE_EXHIBIT = {"SL38", "SL53"}                       # their only exhibit is 99, without a number after the point
exec(compile(_readers, "gen_slb.py (readers)", "exec"))
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_slb.py's sheet"

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Schlumberger Limited, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/87347/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
whole = lambda v: float(math.floor(v + 0.5))

# ── prints ──
PD = r"^(?:For )?Periods Ended"
WORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
BEFORE = r"(?i)(?:Schlumberger )?(?:Net Income|Income from Continuing Operations)(?: attributable to Schlumberger)?, (?:before|excluding) charges(?: ?(?:&|and) credits)?"
REPORTED = r"(?i)(?:Schlumberger )?(?:Net Income|Income from Continuing Operations)(?: attributable to Schlumberger)?(?:, as reported)?"
AREAS = ("Latin America", "Europe/CIS/Africa", "Middle East & Asia")
E0, EC = "Diluted earnings-per-share from continuing operations", "excluding charges and credits"
# quarter: source, EPS sentence, items in the quarter, items a year before, outlook sentence
PRINTS = [
    ("Q4 2009", "SL26", E0 + " attributable to Schlumberger was $0.67 versus $0.65 in the previous quarter, and $1.03 excluding $0.08 of charges in the fourth quarter of 2008.",
     "", "Q4 2008 before $116M of pretax charges (a workforce reduction, a provision for doubtful accounts and other items)",
     "Our outlook for 2010 remains largely dependent on the prospects for the general economy."),
    ("Q1 2010", "SL29", E0 + " attributable to Schlumberger, excluding $0.06 of charges in the first quarter of 2010, was $0.62 versus $0.67 in the previous quarter, and $0.78 in the first quarter of 2009.",
     "before $35M of pretax merger costs and a $40M tax charge on the Medicare Part D subsidy", "",
     "Our outlook for the remainder of 2010 confirms the optimism we expressed at the beginning of the year."),
    ("Q2 2010", "SL31", E0 + " attributable to Schlumberger excluding charges was $0.68 versus $0.62 in the previous quarter, and $0.68 in the second quarter of 2009.",
     "", "Q2 2009 before $238M of pretax charges (a workforce reduction and a postretirement benefits curtailment)",
     "Looking forward to the remainder of the year, we see a continued slow build of activity in the second half in most parts of the world."),
    ("Q3 2010", "SL34", "Diluted earnings-per-share, excluding charges and credits, was $0.70 versus $0.68 in the previous quarter, and $0.65 in the third quarter of 2009.",
     "before a $1,270M pretax gain on the investment in M-I SWACO and $434M of restructuring and merger-related charges", "",
     "This and the recent strength in oil prices give us some optimism that the rate of recovery overseas will accelerate slightly."),
    ("Q4 2010", "SL35", E0 + ", " + EC + ", was $0.85 versus $0.70 in the previous quarter, and $0.67 in the fourth quarter of 2009.",
     "before $180M of pretax charges (merger costs, inventory fair value adjustments and a repurchase of bonds)", "",
     "These factors, coupled with increases in development activity and production enhancement in many other areas, promise stronger growth rates as the year unfolds."),
    ("Q1 2011", "SL39", "Diluted earnings-per-share, excluding charges, was $0.71 versus $0.85 in the previous quarter, and $0.62 in the first quarter of 2010.",
     "before $34M of pretax merger and integration costs", "Q1 2010 before $35M of pretax merger costs and a $40M tax charge",
     "These activities will progressively mobilize over the next six months and the projected increases will reach levels where resources will become constrained."),
    ("Q2 2011", "SL41", E0 + ", excluding charges, was $0.87 versus $0.71 in the previous quarter, and $0.68 in the second quarter of 2010.",
     "before $82M of pretax charges (merger and integration costs and a donation to the Schlumberger Foundation)", "",
     "Schlumberger, through size, geographical coverage, multinational workforce, comprehensive product and service portfolio and technology capability is uniquely placed to help our customers meet these challenges worldwide."),
    ("Q3 2011", "SL43", E0 + ", " + EC + ", was $0.98 versus $0.87 in the previous quarter, and $0.70 in the third quarter of 2010.",
     "before $27M of pretax merger and integration costs", "Q3 2010 before the $1,270M gain on M-I SWACO and $434M of charges",
     "The current financial turmoil has already resulted in a lower outlook for oil demand growth in 2012, although demand growth is still expected to exceed that of 2011."),
    ("Q4 2011", "SL45", E0 + ", " + EC + ", was $1.11 versus $0.98 in the previous quarter, and $0.85 in the fourth quarter of 2010.",
     "before $82M of pretax charges (merger and integration costs and a write-off)", "Q4 2010 before $180M of pretax charges",
     "Against this backdrop we are planning for growth in 2012, while building the required flexibility into our resource plans."),
    ("Q1 2012", "SL47", "Diluted earnings-per-share, " + EC + ", was $0.98 versus $1.11 in the previous quarter, and $0.71 in the first quarter of 2011.",
     "before $15M of pretax merger and integration costs", "Q1 2011 before $34M of them",
     "We maintain our positive view on the international markets and expect the rig count to grow by more than 10% in 2012 through strength in exploration and deepwater activity as well as in key land markets."),
    ("Q2 2012", "SL48", E0 + ", " + EC + ", was $1.05 versus $0.96 in the previous quarter, and $0.86 in the second quarter of 2011.",
     "before $22M of pretax merger and integration costs", "Q2 2011 before $82M of pretax charges, both quarters without Distribution (discontinued)",
     "In the midst of such uncertainty, we are maintaining focus on what we can control, which is the planning and execution of our work."),
    ("Q3 2012", "SL49", E0 + ", " + EC + ", was $1.08 versus $1.05 in the previous quarter, and $0.96 in the third quarter of 2011.",
     "before $32M of pretax merger and integration costs", "Q3 2011 before $26M of them, both quarters without Distribution",
     "We still expect our international activity to grow in excess of 10% in 2012."),
    ("Q4 2012", "SL51", E0 + ", " + EC + ", was $1.08, the same as in the previous quarter, and $1.10 in the fourth quarter of 2011.",
     "before $93M of pretax charges (merger and integration costs and a workforce reduction)", "Q4 2011 before $82M of pretax charges, both quarters without Distribution",
     "With international E&P spending forecast to increase by around 10% in the coming year, and a strong activity outlook for the US Gulf of Mexico, Schlumberger is well positioned for growth with a balanced business portfolio, wide geographical footprint and strong executional capability."),
    ("Q1 2013", "SL54", E0 + ", " + EC + ", was $1.01 versus $1.08 in the previous quarter, and $0.96 in the first quarter of 2012.",
     "before a $92M pretax currency devaluation loss in Venezuela", "Q1 2012 before $15M of pretax merger and integration costs, without Distribution",
     "As a result, we continue to see strong and consistent growth in line with our expectations in key regions that include Sub-Sahara Africa, Russia, the Middle East, China and Australia."),
    ("Q2 2013", "SL55", E0 + ", " + EC + ", was $1.15 versus $0.97 in the previous quarter, and $1.01 in the second quarter of 2012.",
     "before a $1,028M pretax gain on the formation of OneSubsea and $364M of impairments of equity method investments", "Q2 2012 before $22M of pretax merger and integration costs, both quarters without the operations in Iran (discontinued)",
     "As a result, we continue to see consistent growth as spending plans are confirmed by rig count outlooks and customer activity."),
    ("Q3 2013", "SL56", E0 + ", " + EC + ", was $1.29 versus $1.15 in the previous quarter, and $1.04 in the third quarter of 2012.",
     "", "Q3 2012 before $32M of pretax merger and integration costs, without the operations in Iran",
     "Within this landscape, we remain positive on the outlook for the industry."),
]
DEAL = {"SL29": "On February 21, 2010, Schlumberger Limited and Smith International, Inc. jointly announced that they had entered into a definitive merger agreement in which the companies would combine in a stock-for-stock transaction.",
        "SL31": "On April 23, 2010, Schlumberger completed the acquisition of Geoservices, a privately-owned French oilfield services company specialized in mud logging, slickline and production surveillance operations.",
        "SL34": "The third-quarter 2010 results reflect one month of activity from the acquired Smith businesses which contributed revenue of $810 million and pretax operating income of $84 million.",
        "SL35": "The fourth-quarter 2010 results reflect a full quarter of activity from the acquired Smith businesses, which contributed revenue of $2.49 billion and pretax operating income of $275 million.",
        "SL48": "Following Schlumberger’s previously announced sale of both the Wilson distribution business and its equity ownership interest in CE Franklin Ltd. (CE Franklin), the Distribution segment has been reclassified to discontinued operations. All prior periods have been restated accordingly.",
        "SL55": "Accordingly, the historical results of this business have been reclassified to discontinued operations and all prior periods have been restated."}
YEAR_AGO = {"Q3 2010": ["SL25"], "Q4 2010": ["SL26"], "Q1 2011": ["SL29", "SL36"], "Q2 2011": ["SL31", "SL36"], "Q3 2011": ["SL34", "SL36"], "Q4 2011": ["SL39"],
            "Q1 2012": ["SL39"], "Q2 2012": ["SL41"], "Q3 2012": ["SL43"], "Q4 2012": ["SL45"]}      # earlier filings the year-ago segments and areas come from
AREA_10Q = {"SL39": "SL40", "SL41": "SL42", "SL43": "SL44"}
RECAST = {"Q2 2012", "Q3 2012", "Q4 2012", "Q1 2013", "Q2 2013", "Q3 2013"}      # the year-ago column no longer holds a business its own release held


def allrows(sid, label, n, doc="main"):
    """Every converted row whose label matches, with its first n numbers (nothing goes on the checklist)."""
    res = []
    for i, line in enumerate(ROWS[load(sid, doc)]):
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0]):
            v = [num(c) for c in r[1:] if is_num(c)]
            if len(v) >= n:
                res.append((i, line, v[:n]))
    return res


def before(sid, reported, eps):
    """The reconciliation whose reported pretax income is the statement's and whose EPS before charges is the sentence's: pretax, tax, EPS."""
    rep = allrows(sid, REPORTED, 5)
    for i, line, v in allrows(sid, BEFORE, 5):
        p = [x for x in rep if x[0] < i]
        if v[4] == eps and p and abs(p[-1][2][0] - reported) <= 1.01:
            need(sid, line), need(sid, p[-1][1])
            return v[0], v[1], v[4], p[-1][2][4]
    raise SystemExit((sid, reported, eps, "no reconciliation"))


def area(sid, name):
    """An area's revenue and stated year-on-year growth in a release of 2009-2010."""
    k = load(sid)
    i = next(i for i, l in enumerate(ROWS[k]) if l.strip() == name)
    s = ROWS[k][i + 1].split(". Pretax")[0]
    need(sid, s)
    m = re.match(r"(?:First|Second|Third|Fourth)[- ]quarter revenue of \$([\d.]+) (billion|million)", s)
    v = float(m[1]) * (1000 if m[2] == "billion" else 1)
    if re.search(r"flat (?:with|compared to) the prior year", s):
        return v, 0, s
    g = re.search(r"(\d+)% (?:higher |lower )?year-on-year", s)
    w = re.findall(r"\b(higher|lower|increased|decreased|up|down)\b", s[:g.end()])[-1]
    return v, int(g[1]) * (1 if w in ("higher", "increased", "up") else -1), s


AREA_ROWS = ("North America",) + AREAS + ("Eliminations (?:&|and) other",)


def block(sid, col, labels, after):
    """Column col (0 this quarter, 1 the next period shown, ...) of the area or product-group table: [revenue, pretax income] by row."""
    return [row(sid, l, 2 * col + 2, after)[2 * col:2 * col + 2] for l in labels]


GROUP_ROWS = ("Reservoir Characterization", r"Drilling(?: ?\(1\))?", r"(?:Reservoir )?Production(?: ?\(1\))?", "Eliminations & other")
by = {p["quarter"]: p for p in sheet["prints"]}
out = []
for qn, sid, eq, now, ago, outlook in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    old = pub(sid) < "2011-04-01"
    ST = PD if qn != "Q4 2009" else "^For Periods Ended"
    rev, cg = row(sid, "Revenue", 2, ST), row(sid, r"Cost of revenue ?(?:\(\d\))*", 2, ST)
    pt = row(sid, r"(?i)Income(?: from Continuing Operations)? before taxes", 2, ST)
    m = re.search(r"was \$([\d.]+)(?:,| versus)", need(sid, eq))
    e, e0 = float(m[1]), float(re.findall(r"\$([\d.]+)", eq)[2 if "same as" not in eq else 1])
    if qn == "Q1 2010":
        e0 = 0.78
    if qn == "Q4 2009":
        e0 = 1.03
    ptx = [before(sid, pt[0], e)[0] if now else pt[0], before(sid, pt[1], e0)[0] if ago else pt[1]]
    ge = [v for _, _, v in allrows(sid, r"(?i)Diluted earnings per share of Schlumberger ?(?:\(2\))?", 2)] or \
         [row(sid, r"(?i)Income from continuing operations(?: ?\(\d\))?", 2, r"(?i)^Diluted earnings per share of Schlumberger")]
    ge = ge[0]
    need(sid, next(l for l in ROWS[load(sid)] if re.match(r"(?i)diluted earnings per share of Schlumberger", l)))
    assert (bool(now) or ge[0] == e) and (bool(ago) or ge[1] == e0), (qn, ge, e, e0)
    if now:
        assert before(sid, pt[0], e)[3] == ge[0], (qn, "reported EPS")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cg[0], "cogs_prior_m": cg[1], "ptx_m": ptx[0], "ptx_prior_m": ptx[1], "pt_gaap_m": pt[0], "pt_gaap_prior_m": pt[1]}
    seg_note, upd, basis = "", None, ""
    if old:
        na, nag, naq = area(sid, "North America")
        areas_note = ", ".join(f"{n} {area(sid, n)[1]:+d}%" for n in AREAS)
        if qn in ("Q4 2009", "Q1 2010", "Q2 2010"):
            ofs, wg = row(sid, "Revenue", 2, "^Oilfield Services$"), row(sid, "Revenue", 2, "^WesternGeco$")
            ofi, wgi = row(sid, "Pretax Operating Income", 2, "^Oilfield Services$"), row(sid, "Pretax Operating Income", 2, "^WesternGeco$")
        else:                                        # the tables of Q3 and Q4 2010 set the quarter beside the one before it
            t = [row(sid, l, 2, "^Oilfield Services$") for l in ("North America",) + AREAS + ("Other",)]
            w = row(sid, "WesternGeco", 2, "^Oilfield Services$")
            y = by[f"Q{q} {fy - 1}"]["raw"]
            ofs, ofi = [sum(x[0] for x in t), y["ofs_m"]], [sum(x[1] for x in t), y["ofs_inc_m"]]
            wg, wgi = [w[0], y["wg_m"]], [w[1], y["wg_inc_m"]]
            sm = {n: row(sid, n, 2, "^Oilfield Services$") for n in ("M-I SWACO", "Smith Oilfield", "Distribution")}
            seg_note = "outside Oilfield Services, from the merger with Smith: " + ", ".join(f"{n} ${v[0]:,.0f}M (pretax income ${v[1]:,.0f}M)" for n, v in sm.items())
            smith = {n: v[0] for n, v in sm.items()}
            corp = row(sid, "Corporate & Other", 2, "^Distribution")[0]
            assert abs(ofs[0] + wg[0] + sum(smith.values()) + corp - rev[0]) < 1.01, (qn, "segments")
        raw.update({"ofs_m": ofs[0], "ofs_prior_m": ofs[1], "wg_m": wg[0], "wg_prior_m": wg[1], "ofs_inc_m": ofi[0], "ofs_inc_prior_m": ofi[1],
                    "wg_inc_m": wgi[0], "wg_inc_prior_m": wgi[1], "na_m": na, "na_yoy_pct": nag})
        nap = float(nag)
        intl = ((ofs[0] - na) / (ofs[1] - na / (1 + nag / 100)) - 1) * 100
        if sid in TENQ:                              # exact figures of the 10-Q that follows (a check only)
            v = row(TENQ[sid], "North America", 4, None)
            CHECK.pop(FILE[(TENQ[sid], "main")], None)
            assert abs(v[0] - na) <= 5.01 and round((v[0] / v[2] - 1) * 100) == nag, (qn, v, na, nag)
            assert abs(((ofs[0] - v[0]) / (ofs[1] - v[2]) - 1) * 100 - intl) < 0.75, (qn, "outside North America")
    else:
        ga, gg = "^Geographic Areas$", "^Product Groups$"
        a_, g_ = block(sid, 0, AREA_ROWS, ga), block(sid, 0, GROUP_ROWS, gg)
        ofs = [sum(x[0] for x in g_), None]
        ofi = [sum(x[1] for x in g_), None]
        assert abs(sum(x[0] for x in a_) - ofs[0]) < 1.01 and abs(sum(x[1] for x in a_) - ofi[0]) < 1.01, (qn, "areas and groups")
        na, naq = a_[0][0], ""
        yq = by[f"Q{q} {fy - 1}"]
        if fy == 2011:                               # the year-ago release: total revenue less Distribution, and the segments' pretax income
            y = yq["raw"]
            if q < 4:
                ofs[1] = y["rev_m"] - yq.get("_smith", {}).get("Distribution", 0)
                ofi[1] = y["ofs_inc_m"] + y["wg_inc_m"] + yq.get("_smith_inc", 0)
                pf = [row("SL36", l, 8, "^2010 BY GEOGRAPHIC AREA$")[2 * (q - 1)] for l in ("North America",) + ("Latin America", r"Europe/CIS/W\.Africa", "Middle East & Asia", "Eliminations & Other")]
                nap_, inp_ = pf[0], sum(pf) - pf[0]
                basis = "the year-ago areas are the company's pro forma figures with Smith and Geoservices (8-K of 2011-01-21): no release or 10-Q gives them as reported"
                k = AREA_10Q[sid]
                pats = ("North America", "Latin America", "Europe/CIS/Africa", "Middle East & Asia", "Eliminations & other")
                v = [[x for x in allrows(k, p, 4) if x[2][0] == a_[i][0]][-1] for i, p in enumerate(pats)]
                for x in v:
                    need(k, x[1])
                tot = sum(x[2][2] for x in v)
                assert abs(tot - ofs[1]) < 1.01, (qn, "the 10-Q's areas and the year-ago release", tot, ofs[1])
                assert abs(sum(x[2][3] for x in v) - ofi[1]) < 3.01, (qn, "the 10-Q's income by area", ofi[1])
                upd = {"published": pub(k), "source": k, "na_prior_m": v[0][2][2], "intl_prior_m": round(tot - v[0][2][2], 1)}
            else:
                b0 = block("SL39", 1, AREA_ROWS, ga)
                nap_, ofs[1], ofi[1] = b0[0][0], sum(x[0] for x in b0), sum(x[1] for x in b0)
                inp_ = ofs[1] - nap_
        elif fy == 2012:                             # the release that first printed the year-ago quarter
            y = yq["raw"]
            nap_, ofs[1], ofi[1] = y["na_m"], y["ofs_m"], y["ofs_inc_m"]
            inp_ = ofs[1] - nap_
        else:                                        # from Q1 2013 the release prints the year-ago quarter itself
            b0 = block(sid, 2, AREA_ROWS, ga)
            nap_, ofs[1], ofi[1] = b0[0][0], sum(x[0] for x in b0), sum(x[1] for x in b0)
            inp_ = ofs[1] - nap_
        head = next(l for l in ROWS[load(sid)] if l.startswith("Oilfield Services revenue of $"))
        need(sid, head)
        s1, s2 = head.split("retax", 1)
        for s, (x, z) in ((s1, ofs), (s2, ofi)):     # the growth the release states for the whole of Oilfield Services
            g = re.search(r"(\d+)% year-on-year", s)
            w = int(g[1]) * (-1 if re.search(r"decreased \d+% year-on-year", s) else 1) if g else 0
            assert g or "flat year-on-year" in s, (qn, s)
            assert abs((x / z - 1) * 100 - w) <= 1.01, (qn, "stated growth", x, z, w)
        if sid in TENQ:
            v = [x for x in allrows(TENQ[sid], "North America", 4) if x[2][0] == na and x[2][2] == nap_]
            assert v, (qn, "the 10-Q's year-ago North America", nap_)
        raw.update({"ofs_m": ofs[0], "ofs_prior_m": ofs[1], "ofs_inc_m": ofi[0], "ofs_inc_prior_m": ofi[1], "na_m": na, "na_prior_m": nap_, "intl_prior_m": round(inp_, 1)})
        nap, intl = whole((na / nap_ - 1) * 100), ((ofs[0] - na) / inp_ - 1) * 100
        areas_note = ", ".join(f"{n} ${x[0]:,.0f}M" for n, x in zip(AREAS, a_[1:]))
        seg_note = ", ".join(f"{n} ${x[0]:,.0f}M" for n, x in zip(("Reservoir Characterization", "Reservoir Production" if fy == 2011 else "Production", "Drilling"), (g_[0], g_[2], g_[1])))
        if pub(sid) < "2012-07-01":
            ds = row(sid, "Distribution", 2, gg)
            seg_note += f"; outside Oilfield Services, Distribution ${ds[0]:,.0f}M (pretax income ${ds[1]:,.0f}M)"
    gm = lambda r_, c_: (r_ - c_) / r_ * 100
    ndl = next(l for l in ROWS[load(sid)] if re.match(rf"Net Debt, (?:March 31|June 30|Sept\w*\.? 30|December 31), {fy} \|", l))
    need(sid, ndl)
    nd = num(ndl.split(" | ")[1])
    capex = next(l for l in ROWS[load(sid, "qa")] if re.search(r"^(?:Oilfield Services|Schlumberger) capex is |^9\) \| What is the capex guidance for 2011\? Schlumberger capex", l)).strip()
    capex = need(sid, re.sub(r"^9\) \| What is the capex guidance for 2011\? ", "", capex), "qa")
    need(sid, outlook)
    buy = next((norm(l).lstrip("• |") for l in ROWS[load(sid)] if "Schlumberger repurchased" in l and "shares of its common stock" in l), "")
    buy = need(sid, re.match(r".*? for a total (?:purchase price )?of \$[\d.,]+ (?:million|billion)", buy)[0]) if buy else ""
    deal = need(sid, DEAL[sid]) if sid in DEAL else ""
    assert re.search(r"9:00 ?a\.?m\.?", TXT[load(sid)]) or qn == "Q1 2011", (qn, "the call")
    d_ = dt.date.fromisoformat(pub(sid))
    need(sid, f"{d_:%B} {d_.day}, {d_.year}")
    assert "before the open" in SOURCES[sid]["filed"]
    sh = row(sid, "Average shares outstanding assuming dilution", 1, ST)[0]
    notes = [x for x in (now, ago) if x]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SOURCES[sid]["filed"],
         "raw": raw, "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "na_pct": nap, "intl_pct": whole(intl),
         "gross_margin": round(gm(rev[0], cg[0]), 2), "gross_margin_bp": round((gm(rev[0], cg[0]) - gm(rev[1], cg[1])) * 100 + 0.0, 1),
         "pretax_margin": round(ptx[0] / rev[0] * 100, 2), "pretax_margin_bp": round((ptx[0] / rev[0] - ptx[1] / rev[1]) * 1e4 + 0.0, 1),
         "ofs_margin": round(ofi[0] / ofs[0] * 100, 2), "ofs_margin_bp": round((ofi[0] / ofs[0] - ofi[1] / ofs[1]) * 1e4 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "charges_note": "; ".join(notes) or "no charges or credits in either quarter",
         "na_quote": naq, "areas_note": areas_note, "diluted_shares_m": sh, "net_debt_m": -nd, "net_debt_date": ndl.split(",", 1)[1].split(" | ")[0].strip(),
         "capex_quote": capex, "outlook": outlook, "buyback_quote": buy, "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    for k, v in (("segments_note", seg_note), ("deal_note", deal), ("areas_basis", basis), ("area_update", upd),
                 ("year_ago_sources", YEAR_AGO.get(qn))):
        if v:
            p[k] = v
    if qn in ("Q3 2010", "Q4 2010"):
        p["_smith"], p["_smith_inc"] = smith, sm["M-I SWACO"][1] + sm["Smith Oilfield"][1]
    y = by[f"Q{q} {fy - 1}"]
    if qn not in RECAST:                             # each year-ago quarter is that quarter's own release
        assert abs(y["raw"]["rev_m"] - rev[1]) <= 1.01 and abs(y["raw"]["ptx_m"] - ptx[1]) <= 1.51 and y["eps_q"] == e0, (qn, y["raw"]["ptx_m"], ptx[1], y["eps_q"], e0)
    if q == 4:
        y1, y0 = row(sid, "Revenue", 4, ST)[2:]
        gy = row(sid, r"(?i)Income(?: from Continuing Operations)? before taxes", 4, ST)[2:]
        eg = row(sid, r"(?i)Income from continuing operations(?: ?\(\d\))?", 4, r"(?i)^Diluted earnings per share of Schlumberger")[2:]
        yq_ = {2009: "representing diluted earnings-per-share of $2.78 versus $4.50 in 2008.", 2010: "representing diluted earnings-per-share of $2.86 versus $2.78 in 2009.",
               2011: "representing diluted earnings-per-share of $3.66 versus $2.86 in 2010.", 2012: "representing diluted earnings-per-share of $4.17 versus $3.61 in 2011."}[fy]
        en, ep = [float(x) for x in re.findall(r"\$([\d.]+)", need(sid, yq_))]
        bp, bt, be, br = before(sid, gy[0], en)
        assert (be, br) == (en, eg[0]), (qn, be, br, eg)
        csh = row(sid, "Average shares outstanding assuming dilution", 4, ST)[2]
        ytd = [x for x in list(by.values()) + [p] if x["fy"] == fy]
        if fy != 2012:                               # 2012's first quarter was printed with Distribution in it
            assert len(ytd) == 4 and abs(sum(x["raw"]["rev_m"] for x in ytd) - y1) <= 2.01 and abs(sum(x["raw"]["ptx_m"] for x in ytd) - bp) <= 2.01, (qn, "quarters")
        if fy == 2009:
            s4 = [(n, row(sid, "Revenue", 6, f"^{n}$")[3:5]) for n in ("Oilfield Services", "WesternGeco")]
            grp = [[n, s[0], pct(s[1], s[0])] for n, s in s4]
            gb = f"FY09 revenue by segment, $M ({sid})"
        elif fy == 2010:
            sm_ = lambda k: sum(x["raw"][k] for x in ytd)
            prev = {n: v for n, v, _ in out[0]["fy_actual"]["groups"]}
            grp = [["Oilfield Services", sm_("ofs_m"), pct(prev["Oilfield Services"], sm_("ofs_m"))], ["WesternGeco", sm_("wg_m"), pct(prev["WesternGeco"], sm_("wg_m"))]]
            grp += [[n, by["Q3 2010"]["_smith"][n] + smith[n], None] for n in smith]
            gb = f"FY10 revenue by segment, $M (the quarters of SL29, SL31, SL34 and {sid})"
        else:                                        # the full-year table by product group is the release's second one
            i2 = [i for i, l in enumerate(ROWS[load(sid)]) if l.strip() == "Product Groups"][1]
            gl = [("Reservoir Characterization", "Reservoir Characterization"), ("Drilling", "Drilling"), ("Reservoir Production" if fy == 2011 else "Production",) * 2] + ([("Distribution",) * 2] if fy == 2011 else [])
            grp = []
            for n, l in gl:
                i, line, v = next(x for x in allrows(sid, l, 4) if x[0] > i2)
                need(sid, line)
                grp.append([n, v[0], pct(v[2], v[0])])
            gb = f"FY{fy % 100} revenue by product group{' and Distribution' if fy == 2011 else ''}, $M ({sid})"
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en, "eps_gaap": eg[0], "revenue_usd_b": r4(y1 / 1000), "diluted_shares_m": round(csh),
                          "sales_growth": pct(y0, y1), "pretax_margin": round(bp / y1 * 100, 2),
                          "pretax_margin_note": f"income from continuing operations before taxes, charges and credits, ${bp:,.1f}M on ${y1:,.1f}M of revenue",
                          "tax_rate": r4(bt / bp), "tax_note": f"${bt:,.1f}M on the same income", "groups": grp, "groups_basis": gb}
        if fy == 2012:                               # the release restates 2011 without Distribution
            b11 = before(sid, gy[1], ep)
            assert (ep, eg[1]) == (3.61, 3.47) and b11[2] == ep and b11[3] == eg[1]
            p["fy_actual"]["restates"] = {"2011": {"eps_normalized": ep, "eps_gaap": eg[1], "revenue_usd_b": r4(y0 / 1000),
                                                   "note": "2011 restated without Distribution: $3.61 before charges and credits, $3.47 with them"}}
    by[qn] = p
    out.append(p)
for p in out:
    p.pop("_smith", None), p.pop("_smith_inc", None)
sheet["prints"] += out

# ── dividends ──
for sid, qv, s, note in (
        ("SL35", 0.25, "On January 20, 2011, the Board of Directors approved a 19% increase in the quarterly dividend. The next quarterly dividend, which will increase to $0.25 per share of outstanding common stock, is payable on April 1, 2011 to stockholders of record on February 16, 2011.", "$0.25 a quarter, approved in January 2011"),
        ("SL45", 0.275, "On January 19, 2012, the Board of Directors approved a 10% increase in the quarterly dividend. The next quarterly dividend, which will increase to $0.275 per share of outstanding common stock, is payable on April 13, 2012 to stockholders of record on February 22, 2012.", "$0.275 a quarter, approved in January 2012"),
        ("SL51", 0.3125, "On January 17, 2013, the Board of Directors approved a 13.6% increase in the quarterly dividend. The next quarterly dividend, which will increase to $0.3125 per share of outstanding common stock, is payable on April 12, 2013 to stockholders of record on February 20, 2013.", "$0.3125 a quarter, approved in January 2013")):
    sheet["dividends"].append({"published": pub(sid), "source": sid, "quarterly": qv, "quote": need(sid, s), "note": note})
for sid, last, d4 in (("SL27", 2009, 0.21), ("SL37", 2010, 0.21), ("SL46", 2011, 0.25), ("SL52", 2012, 0.275)):
    for n in ("First", "Second", "Third", "Fourth"):
        assert row(sid, n, 3, r"Price Range|Dividends")[2] == d4, (sid, n, "the declared dividend")

# ── statements between two releases, display only ──
for fy, sid, doc, disp, dd in (
        (2010, "SL28", "8-K of 2010-02-22", "Under the terms of the agreement, Smith shareholders will receive 0.6966 shares of Schlumberger in exchange for each Smith share.", "main"),
        (2010, "SL30", "8-K of 2010-06-10", "Schlumberger Oilfield Services revenue attributable to the US Gulf of Mexico represented approximately 3.5% of consolidated Schlumberger revenue for the year ended December 31, 2009.", "main"),
        (2010, "SL32", "8-K of 2010-08-27", "On August 27, 2010, Schlumberger Limited (“Schlumberger”) completed its previously announced merger with Smith International, Inc. (“Smith”).", "8k"),
        (2010, "SL33", "8-K of 2010-09-15", "we believe the merger, while initially dilutive, will be breakeven on an earnings per share standpoint by the fourth quarter of 2011", "main"),
        (2011, "SL38", "8-K of 2011-03-28", "The total after-tax effect of these events on the quarter is expected to be in the range of 8 to 10 cents.", "main"),
        (2012, "SL50", "8-K of 2012-12-14", "The combined earnings per share impact of the above is estimated to be in the range of $0.05 to $0.07 per share.", "main"),
        (2013, "SL53", "8-K of 2013-03-18", "Overall, we maintain our stated goal of double-digit growth in earnings per share for 2013, provided North America land activity and pricing levels fall in line with our stated expectations for the year, and that we reach a solution in Venezuela.", "main")):
    sheet["guides"].append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "display": need(sid, disp, dd).rstrip(".")})

# ── history vintages: each year from the latest filing that reports it ──
DOWN = "The oil and gas industry has historically experienced periodic downturns, which have been characterized by diminished demand for oilfield services and downward pressure on the prices we charge."
DEMAND = "Demand for the majority of our services is substantially dependent on the levels of expenditures by the oil and gas industry."
LEAD = "Founded in 1926, Schlumberger is the world’s leading supplier of technology, integrated project management and information solutions to the international oil and gas exploration and production industry."
COMP = "Technological innovation, quality of service{} and price differentiation are the principal methods of competition"
GHG = "may significantly curtail {} fossil fuels such as oil and gas in areas of the world where our customers operate"
K = {"SL27": dict(year=2009, rel="SL26", prev="Our non-United States operations accounted for approximately 84% of our consolidated revenue in 2009", line="Oilfield Services (four geographic areas) and WesternGeco (seismic)",
                  down="The significant decline in oil and natural gas prices reduced many of our customers’ activities and spending on our services and products in 2009", comp=",", ghg=None),
     "SL37": dict(year=2010, rel="SL35", prev="Our non-United States operations accounted for approximately 76% of our consolidated revenue in 2010", line="Oilfield Services (four geographic areas), WesternGeco (seismic) and the former Smith businesses (M-I SWACO, Smith Oilfield, Distribution)",
                  down=DOWN, comp=",", ghg="These developments may curtail production and demand for fossil fuels such as oil and gas in areas of the world where our customers operate"),
     "SL46": dict(year=2011, rel="SL45", prev="Our non-United States operations accounted for approximately 68% of our consolidated revenue in 2011", line="Oilfield Services (Reservoir Characterization, Drilling and Reservoir Production) and Distribution",
                  down=DOWN, comp="", ghg=GHG.format("production and demand for")),
     "SL52": dict(year=2012, rel="SL51", prev="Our non-United States operations accounted for approximately 72% of our consolidated revenue in 2012", line="Oilfield Services (Reservoir Characterization, Drilling and Production)",
                  down=DOWN, comp="", ghg=GHG.format("demand for and production of"))}
fya = {p["fy"]: p["fy_actual"] for p in sheet["prints"] if "fy_actual" in p}
REL = {2009: "SL26", 2010: "SL35", 2011: "SL45", 2012: "SL51"}
ADJ, NO_CO = "before charges and credits, as the company published it", "GAAP: no figure before charges published on this basis of continuing operations"
for sid, c in K.items():
    y, v0 = c["year"], sheet["history_vintages"][-1]
    five = [y - i for i in range(5)]
    SO = "SUMMARY OF OPERATIONS" if y == 2009 else r"^Item 6\. \| Selected Financial Data\.$"
    rv = dict(zip(five, row(sid, "Total revenue" if y == 2009 else "Revenue", 5, SO)))
    ge = dict(zip(five, row(sid, "Income from Continuing Operations", 5, "^Diluted earnings per share of Schlumberger") if y == 2009 else
                  row(sid, r"(?i)Diluted earnings per share from continuing operations", 5, SO)))
    shr = dict(zip(five if y == 2009 else five[:3], row(sid, "Assuming dilution", 5, "SUMMARY OF FINANCIAL DATA") if y == 2009 else
                   row(sid, "Assuming dilution", 3, r"CONSOLIDATED STATEMENT OF INCOME$")))
    de, ds, eps, rev, sh = {}, {}, {}, {}, {}
    for x in range(y - 9, y + 1):
        s = str(x)
        de[s] = dict(v0["eps_detail"][s]) if s in v0["eps_detail"] else {}
        rev[s] = r4(rv[x] / 1000) if x in rv else v0["revenue_usd_b"][s]
        ds[s] = {"printed_m": shr[x], "source": sid, "times": 1} if x in shr else v0["shares_detail"][s]
        sh[s] = ds[s]["printed_m"] * ds[s]["times"]
        if x in REL:                                 # the latest release that publishes the year before charges and credits
            r_ = "SL51" if (x, y) == (2011, 2012) else REL[x]
            val, gv = (3.61, 3.47) if (x, y) == (2011, 2012) else (fya[x]["eps_normalized"], fya[x]["eps_gaap"])
            de[s] = {"printed": val, "source": r_, "divided_by": 1, "gaap": ge[x], "gaap_source": sid, "basis": ADJ}
            # 2010 in the FY2012 10-K is $3.37 without Distribution against the $3.38 beside the company's $2.86: one cent, and no later figure is published
            assert abs(gv - ge[x]) < 0.0051 or (x, y, gv, ge[x]) == (2010, 2012, 3.38, 3.37), (x, y, gv, ge[x])
        elif x in ge:
            assert abs(de[s]["gaap"] - ge[x]) < 0.0051, (sid, x, ge[x])
            de[s].update(gaap=ge[x], gaap_source=sid)
        eps[s] = r4(de[s]["printed"] / de[s]["divided_by"])
    a = fya[y]
    assert abs(rev[str(y)] - a["revenue_usd_b"]) < 0.0011 and eps[str(y)] == a["eps_normalized"] and sh[str(y)] == a["diluted_shares_m"], (sid, "the release and the 10-K")
    grp = []
    if y == 2010:
        i0 = next(i for i, l in enumerate(ROWS[load(sid)]) if l.startswith("Financial information for the years ended December 31, 2010"))
        t = {n: next(x for x in allrows(sid, n.upper(), 5) if x[0] > i0) for n in ("WesternGeco", "M-I SWACO", "Smith Oilfield", "Distribution")}
        assert need(sid, next(l for l in ROWS[load(sid)][i0:] if l.startswith("22,079 |"))) and a["groups"][0][1] == 22079, a["groups"]
        for n, g0 in ((g[0], g) for g in a["groups"]):
            if n in t:
                need(sid, t[n][1])
                assert abs(t[n][2][0] - g0[1]) <= 1.01, (n, t[n], g0)
            grp.append([n, t[n][2][0] if n in t else g0[1], g0[2]])
    else:
        for n, x, g in a["groups"]:
            v = next(z for z in allrows(sid, n + r"(?: ?\(1\))?", 4) if z[2][0] == x)
            need(sid, v[1])
            grp.append([n, x, g])
    q = [need(sid, s) for s in (LEAD, c["down"], DEMAND, COMP.format(c["comp"]), c["prev"])] + ([need(sid, c["ghg"])] if c["ghg"] else [])
    why = ("CYCLICAL, on the 10-K's own words: '" + q[1].rstrip(".") + "'; '" + q[2].rstrip(".") + "'. The business: '" + q[0].rstrip(".") + "'; '" + q[3] + "'; '" + q[4] + "'"
           + (". On greenhouse gas rules: '" + q[5] + "'" if c["ghg"] else ""))
    gaap = [k for k in eps if de[k]["basis"] == NO_CO]
    srcs = [sid] + sorted({x["source"] for x in list(de.values()) + list(ds.values())} | {x["gaap_source"] for x in de.values()} | {c["rel"]}, key=lambda s: int(s[2:]), reverse=True)
    srcs = list(dict.fromkeys(srcs))
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": f"FY{y % 100:02d}", "company": "Schlumberger Limited", "exchange": "NYSE", "symbol": "SLB",
           "business_line": c["line"], "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
           "normalization": (f"diluted EPS from continuing operations: before charges and credits as the company published it for {min(set(eps) - set(gaap))}-{y}"
                             + (f", GAAP for {gaap[0]}{'-' + gaap[-1] if len(gaap) > 1 else ''} (none published on that basis)" if gaap else "")
                             + "; figures printed before the 2-for-1 split of 2006-04-10 are halved"
                             + ("; 2011 and 2012 are without Distribution, 2010 is the company's figure with it ($3.38 with charges and credits, against $3.37 in this 10-K)" if y == 2012 else "")),
           "pe_window_start": None, "one_off_test": {k: v for k, v in v0["one_off_test"].items() if k in eps},
           "prev_fy_sales_growth": pct(rv[y - 1], rv[y]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"{a['tax_note']} ({c['rel']})", "groups": grp, "groups_basis": re.sub(r"\(.*\)$", f"({sid})", a["groups_basis"]), "why": why}
    if y >= 2011:                                    # CLOUD goes live on 2012-10-30: its reading rests on the 10-K then current
        n = len(re.findall(r"(?i)\bclouds?\b", TXT[load(sid)]))
        assert n == 0, (sid, "cloud", n)
        vin["theme_reads"] = {"CLOUD": f"does not apply: the {SRC[sid][2].replace(' Form', '')} does not contain the word 'cloud', and Schlumberger sells none of the products in that scope"}
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the 10-Ks' quarterly highs and lows against Yahoo's ──
Q_ = {"First": ("01-01", "03-31"), "Second": ("04-01", "06-30"), "Third": ("07-01", "09-30"), "Fourth": ("10-01", "12-31")}
pc, off_ = 0, []
for sid, years in (("SL37", (2010, 2009)), ("SL52", (2012, 2011))):
    for i_, y in enumerate(years):
        for qn, (a, b) in Q_.items():
            v = row(sid, qn, 3, r"Price Range", skip=i_)
            for want, got in ((v[0], max(PX[d][0] for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}")), (v[1], min(PX[d][1] for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"))):
                pc += 1
                if abs(got / want - 1) > 0.012:
                    off_.append((y, qn, want, round(got, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

CHECK = {f: s for f, s in CHECK.items() if s}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
