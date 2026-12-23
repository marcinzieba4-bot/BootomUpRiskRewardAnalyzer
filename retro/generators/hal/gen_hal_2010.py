#!/usr/bin/env python3
"""
Extend retro/facts/HAL.json (Halliburton Company, NYSE: HAL, CIK 45012) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "HAL 2010-2013"). The readers (sec(), row(), need(), num(), prices()) are gen_hal.py's own, taken from its source.

    python3 retro/tools/edgar.py index 45012 DIR              # and gen_hal.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 45012 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/hal/gen_hal_2010.py DIR       # -> retro/facts/HAL.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_hal.py writes. To rebuild from
nothing, run gen_hal.py, then this file. Every figure is read from its own row by label. Asserted: the segments add to revenue and, with corporate
costs, to operating income; the regions add to revenue and, in the tables without items, to the segments; each year-ago quarter equals that quarter's
own release; the items a release takes out equal the difference between its two operating incomes; the quarters add to the year; each full year
agrees between the release and the 10-K; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2013-12-31 are read.

Figures without items. EPS: the release's own figure where its headline or reconciliation gives one for the quarter (the year-ago quarter's too, if
the same release prints it); else as reported. Margins: the release's own table of segment operating income without items, for the quarter and for the
year-ago quarter where the table has that column; corporate costs as reported unless the table or a reconciliation restates them.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_hal.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_hal.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "6ab291fbb5498267b411e5e20648344e031f473c7ef876545fa1502bd9b90498"
Q8 = "results (8-K)"
SRC = {
    "HL24": ("0000045012-10-000055", "eightk", f"Q4 and full-year 2009 {Q8}", "the Q4 2009 print and the 2009 figures"),
    "HL25": ("0000045012-10-000085", "tenk", "FY2009 Form 10-K", "the FY2009 history vintage: 2005-2009; the business and demand sentences"),
    "HL26": ("0000045012-10-000158", "eightk", f"Q1 2010 {Q8}", "the Q1 2010 print"),
    "HL27": ("0000045012-10-000223", "eightk", f"Q2 2010 {Q8}", "the Q2 2010 print"),
    "HL28": ("0000045012-10-000342", "eightk", f"Q3 2010 {Q8}", "the Q3 2010 print"),
    "HL29": ("0000045012-11-000053", "eightk", f"Q4 and full-year 2010 {Q8}", "the Q4 2010 print and the 2010 figures"),
    "HL30": ("0000045012-11-000087", "tenk", "FY2010 Form 10-K", "the FY2010 history vintage: 2006-2010; the business and demand sentences"),
    "HL31": ("0000045012-11-000185", "eightk", f"Q1 2011 {Q8}", "the Q1 2011 print"),
    "HL32": ("0000045012-11-000262", "eightk", f"Q2 2011 {Q8}", "the Q2 2011 print"),
    "HL33": ("0000045012-11-000352", "eightk", f"Q3 2011 {Q8}", "the Q3 2011 print"),
    "HL34": ("0000045012-12-000054", "eightk", f"Q4 and full-year 2011 {Q8}", "the Q4 2011 print and the 2011 figures"),
    "HL35": ("0000045012-12-000075", "tenk", "FY2011 Form 10-K", "the FY2011 history vintage: 2007-2011; the business and demand sentences"),
    "HL36": ("0000045012-12-000141", "eightk", f"Q1 2012 {Q8}", "the Q1 2012 print"),
    "HL37": ("0000045012-12-000201", "eightk", f"Q2 2012 {Q8}", "the Q2 2012 print"),
    "HL38": ("0000045012-12-000275", "eightk", f"Q3 2012 {Q8}", "the Q3 2012 print"),
    "HL39": ("0000045012-13-000065", "eightk", f"Q4 and full-year 2012 {Q8}", "the Q4 2012 print and the 2012 figures"),
    "HL40": ("0000045012-13-000086", "tenk", "FY2012 Form 10-K", "the FY2012 history vintage: 2008-2012; the business and demand sentences"),
    "HL41": ("0000045012-13-000153", "eightk", f"Q1 2013 {Q8}", "the Q1 2013 print and the $0.125 quarterly dividend"),
    "HL42": ("0000045012-13-000225", "eightk", f"Q2 2013 {Q8}", "the Q2 2013 print"),
    "HL43": ("0000045012-13-000353", "eightk", f"Q3 2013 {Q8}", "the Q3 2013 print"),
}
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_hal.py (readers)", "exec"))
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_hal.py's sheet"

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
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Halliburton Company, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/45012/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── prints ──
STM, ENDS = r"^Condensed Consolidated Statements of Operations", r"^Condensed Consolidated (?:Balance|Statements)"
AREAS4 = ("North America", "Latin America", "Europe/Africa/CIS", "Middle East/Asia")
ADJ = r"^Adjusted operating income by geographic region"
# quarter, source, issue date, operating-income table without items (N none; C this quarter's column only; Y the year-ago one too; T op only, a reconciliation),
# EPS (None: as reported), year-ago EPS (None: as reported), sentence on markets, items
PRINTS = [
    ("Q4 2009", "HL24", "On January 25, 2010", "C", 0.28, None,
     "“We believe 2010 will be a transition year as the industry seeks to balance supply growth with recovering hydrocarbon demand.",
     "EPS and margins as the company states them before the settlement of a customer receivable in Venezuela ($10M after tax; $15M in operating income); the year-ago quarter held a $35M patent settlement gain",
     ["$257 million, or $0.28 per diluted share, excluding a $10 million net of tax, or $0.01 per diluted share, charge related to the settlement of a customer receivable in Venezuela"]),
    ("Q1 2010", "HL26", "On April 19, 2010", "N", 0.28, None,
     "We believe a sustainable recovery will only occur with an increase in natural gas demand.",
     "EPS as the company states it before the devaluation in Venezuela (a $31M currency loss and $10M of tax, none of it in operating income); the year-ago quarter held $28M of separation costs",
     ["The Venezuela devaluation resulted in a $31 million, or $0.04 per diluted share, non-tax deductible, foreign currency loss and $10 million, or $0.01 per diluted share, of additional income tax expense"]),
    ("Q2 2010", "HL27", "On July 19, 2010", "N", None, None,
     "“Going forward, we believe North America land rig count growth may moderate as activity in the dry gas basins may slow due to weak natural gas fundamentals, which should be partially offset by the continued growth of oil- and liquids- rich reservoirs.",
     "the release names none in the quarter; deepwater drilling in the Gulf of Mexico was suspended after the well incident there; the year-ago quarter held $17M of separation costs",
     ["“The tragic incident that occurred in the Gulf of Mexico and the subsequent suspension of deepwater drilling, we believe, will usher in a new regulatory climate"]),
    ("Q3 2010", "HL28", "On October 18, 2010", "Y", None, None,
     "“Going forward we expect steady, incremental increases in activity internationally will generate volume-led margin improvements as we move into 2011.",
     "margins as the company states them before a $50M impairment of an oil and gas property, and the year-ago ones before $28M of separation costs; EPS holds the impairment ($0.04) and $11M of tax ($0.01)",
     ["unfavorably impacted by a non-cash impairment charge for an oil and gas property of $32 million, after-tax, or $0.04 per diluted share, and higher tax expense of $11 million, or $0.01 per diluted share"]),
    ("Q4 2010", "HL29", "On January 24, 2011", "Y", None, None,
     "However, the improving oil consumption demand levels combined with the industry’s declining spare capacity provides a more favorable outlook for oil services and technologies in 2011 and beyond.",
     "none in the quarter's income from continuing operations; the year-ago margins are before the $15M receivable settlement in Venezuela", []),
    ("Q1 2011", "HL31", "On April 18, 2011", "Y", 0.61, None,
     "Going forward, we believe this structural shift will continue through 2011, further increasing demand for our services.",
     "EPS and margins as the company states them before a $59M reserve on assets in Libya ($46M after tax); the year-ago quarter held $41M after tax of devaluation in Venezuela",
     ["$557 million, or $0.61 per diluted share, excluding the Libya charge of $46 million, after-tax, or $0.05 per diluted share", "Libya reserve (a) | 59"]),
    ("Q2 2011", "HL32", "On July 18, 2011", "Y", 0.81, None,
     "We anticipate that the execution of our strategy and our focus on the high growth segments of deepwater, unconventional resources, and mature fields will result in margin expansion in both our North America and international business",
     "EPS and margins as the company states them before $11M of employee separation costs ($8M after tax)",
     ["$747 million, or $0.81 per diluted share, excluding employee separation costs of $8 million, after-tax, or $0.01 per diluted share"]),
    ("Q3 2011", "HL33", "On October 17, 2011", "Y", 0.94, None,
     "“Globally, as field development becomes increasingly complex, we expect the demand for oil services will continue to grow.",
     "EPS and margins as the company states them before a $25M impairment of an asset held for sale ($19M after tax); the year-ago margins are before the $50M impairment of an oil and gas property",
     ["$867 million, or $0.94 per diluted share, excluding a $19 million, after-tax, or $0.02 per diluted share, impairment charge on an asset held for sale"]),
    ("Q4 2011", "HL34", "On January 23, 2012", "Y", 1.00, None,
     "We believe strongly that we will not experience a collapse of margins in North America and, as a result, we expect revenue and operating income will increase in 2012 in North America.",
     "EPS as the company states it before a $15M after-tax charge for an environmental matter, whose pretax amount the release does not give, so the operating margin includes it",
     ["$921 million, or $1.00 per diluted share, excluding a $15 million charge, after-tax, or $0.02 per diluted share, for an environmental-related matter included in Corporate and other"]),
    ("Q1 2012", "HL36", "On April 18, 2012", "Y", 0.89, 0.61,
     "We expect the transient impact of some additional natural gas rig dislocation, further cost inflation, continued pricing pressure, and the impact of spring breakup in Canada to negatively impact our North America margins by 200 to 250 basis points in the second quarter of 2012.",
     "EPS and margins as the company states them before a $300M estimated loss contingency on the Macondo well incident ($191M after tax), booked in corporate costs, and the year-ago ones before the $59M reserve on assets in Libya",
     ["$826 million, or $0.89 per diluted share, excluding $300 million ($191 million, after-tax, or $0.20 per diluted share), for an estimated loss contingency related to the Macondo well incident",
      "$558 million, or $0.61 per diluted share, excluding a charge of $46 million, after-tax, or $0.05 per diluted share"]),
    ("Q2 2012", "HL37", "On July 23, 2012", "Y", None, None,
     "We expect the guar cost and equipment relocation issues to subside as we enter 2013.",
     "$20M after tax of strategic initiative costs ($0.02 a share) are in the quarter; the year-ago margins are before $11M of employee separation costs",
     ["Results include $20 million, after-tax, or $0.02 per diluted share, in strategic initiative costs"]),
    ("Q3 2012", "HL38", "On October 17, 2012", "Y", 0.67, None,
     "“Overall, our outlook for the international market has not changed, and we expect a gradual progression in margins as we ramp up activity on recent wins and new projects, introduce new technologies, increase pricing on select contracts, and continue to improve results in those markets where we have made strategic investments.",
     "EPS and margins as the company states them before a $48M acquisition-related charge ($30M after tax) and a $20M gain on a patent case ($13M after tax), and the year-ago margins before the $25M asset impairment; $21M after tax of strategic initiative costs stay in",
     ["$625 million, or $0.67 per diluted share, excluding a $30 million after-tax ($0.03 per diluted share) acquisition-related charge and a $13 million after-tax ($0.01 per diluted share) gain from the settlement of a patent infringement case",
      "$21 million, after-tax, or $0.02 per diluted share, in strategic initiative costs"]),
    ("Q4 2012", "HL39", "On January 25, 2013", "Y", None, None,
     "“In 2013, we anticipate the North America rig count will improve from fourth quarter levels but will be down slightly compared to 2012.",
     "the release takes none out of the quarter; the year-ago operating margin is before a $24M environmental charge", ["Environmental charge | (24) | (0.02) | — | —"]),
    ("Q1 2013", "HL41", "On April 22, 2013", "T", 0.67, 0.89,
     "For these reasons, we expect margins to continue to expand over the course of the year, and we believe we may see modest pricing increases as customers adopt new technology to improve well production.",
     "EPS and the operating margin as the company states them before a $1,000M charge to raise the reserve on the Macondo litigation ($637M after tax), booked in corporate costs, and the year-ago ones before the $300M one",
     ["$624 million, or $0.67 per diluted share, excluding a $637 million charge, after-tax, or $0.68 per diluted share, to increase a reserve related to the Macondo litigation", "$826 million, or $0.89 per diluted share, excluding a $191 million charge",
      "Macondo-related charge (a) | 1,000 | 300"]),
    ("Q2 2013", "HL42", "On July 22, 2013", "N", None, None,
     "“For the third quarter, we anticipate the U.S. land rig count to be flat.", "the release names none in the quarter", []),
    ("Q3 2013", "HL43", "On October 21, 2013", "Y", 0.83, None,
     "“Consistent with prior years, we expect the fourth quarter in the Eastern Hemisphere to be our strongest quarter of the year, due to seasonal year-end software and equipment sales, with margins in the high teens.",
     "EPS and margins as the company states them before $54M of restructuring charges ($38M after tax), and the year-ago margins before the $48M acquisition-related charge and the $20M gain on a patent case",
     ["$745 million, or $0.83 per diluted share, excluding restructuring charges of $38 million, after-tax, or $0.04 per diluted share"]),
]
TARGET = {"HL41": "“For the full year, we continue to expect total international revenue growth in the low teens relative to 2012, and expect full year international margins to average in the upper teens.",
          "HL42": "“We believe that the Eastern Hemisphere will continue to improve, year-over-year, with full year revenue growth in the mid-teens."}
BUY = {"HL28": "During the third quarter of 2010, Halliburton purchased 3.5 million shares of common stock at a cost of $114 million.",
       "HL41": "Furthermore, Halliburton repurchased 1.2 million shares of common stock during the first quarter at a total cost of approximately $50 million.",
       "HL42": "Halliburton repurchased 23 million shares of common stock during the second quarter at a total cost of approximately $1.0 billion.",
       "HL43": "Also during the third quarter, Halliburton repurchased approximately 68 million shares of its common stock at an aggregate cost of $3.3 billion pursuant to a modified Dutch auction cash tender offer."}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PERIOD = {2: "the first six months of", 3: "the first nine months of"}
IC = r"Income (?:\(loss\) )?from continuing operations"
DIL = r"^Diluted income (?:\(loss\) )?per share"
by = {p["quarter"]: p for p in sheet["prints"]}
out = []


def seg_rows(s, n=2):
    return row(s, "(?:Revenue: )?Completion and Production", n), row(s, "Drilling and Evaluation", n)


def adjusted(sid, seg, corp):
    """The table of operating income without items: [this quarter, year-ago] segments' total and corporate costs (as reported if it prints none), columns as headed."""
    s = sec(sid, ADJ, -1)
    head = norm(ROWS[sid][s[1]])
    c_, d_ = row(s, "Total", 2, r"^Completion and Production:"), row(s, "Total", 2, r"^Drilling and Evaluation:")
    for part, tot in (("^Completion and Production:", c_), ("^Drilling and Evaluation:", d_)):        # the regions add to each segment
        v = [row(s, n, 2, part) for n in AREAS4]
        assert [sum(x[i] for x in v) for i in (0, 1)] == tot, (sid, part, v, tot)
    k = [i for i in range(s[1], min(s[1] + 30, len(ROWS[sid]))) if norm(ROWS[sid][i]).startswith("Corporate and other |")]
    cp = row(s, "Corporate and other", 2) if k else corp
    tl = [l for l in ROWS[sid][s[1]:s[1] + 30] if re.match(r"(?:Total adjusted consolidated operating income|Adjusted total operating income|Total operating income|Total) \|", norm(l))]
    if k:                                                                                           # the printed total, after corporate costs
        v = [num(norm(c)) for c in tl[-1].split(" | ")[1:3]]
        need(sid, tl[-1])
        assert v == [c_[i] + d_[i] + cp[i] for i in (0, 1)], (sid, "total without items", v)
    return head, [c_[0] + d_[0], c_[1] + d_[1]], cp


for qn, sid, issued, mode, eps_co, eps_ago, outlook, items, quotes in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, STM, 0, ENDS)
    rev, op, corp = row(s, "Total revenue", 2), row(s, r"Total operating income(?: \(loss\))?", 2), row(s, r"Corporate and other(?: \(\w\))?", 2)
    r2, o2 = seg_rows(s), (row(s, "Completion and Production", 2, "^Operating income"), row(s, "Drilling and Evaluation", 2, "^Operating income"))
    seg = [op[i] - corp[i] for i in (0, 1)]
    assert all(r2[0][i] + r2[1][i] == rev[i] and o2[0][i] + o2[1][i] == seg[i] for i in (0, 1)), (sid, "segments")
    pt = row(s, IC + " before income taxes", 2)
    ge = row(s, IC, 2, DIL)
    sh = row(s, r"Diluted weighted average common shares outstanding(?: \(\w\))?", 1)[0]
    g = sec(sid, r"^Total (?:by )?revenue by region:", 0)
    ar = {n: row(g, n, 2) for n in AREAS4}
    na = ar["North America"]
    assert all(sum(v[i] for v in ar.values()) == rev[i] for i in (0, 1)), (sid, "regions")
    seg_a, op_a = list(seg), list(op)
    if mode in "CY":
        head, sa, cp = adjusted(sid, seg, corp)
        assert (mode == "Y") == (str(fy - 1) in head.split(" | ")[2]) if mode == "Y" else True, (sid, head)
        for i in (0, 1) if mode == "Y" else (0,):
            seg_a[i], op_a[i] = sa[i], sa[i] + cp[i]
        if mode == "C":
            need(sid, "Total | 15 | 28")
            assert seg_a[0] - seg[0] == 15 and cp == corp
    elif mode == "T":
        op_a = row(sec(sid, "^Reconciliation of As Reported Operating Income to Adjusted Operating Income"), r"Adjusted operating income(?: \(a\))?", 2)
        assert op_a == [op[0] + 1000, op[1] + 300]
    else:
        assert not [l for l in ROWS[sid] if re.search(ADJ, norm(l))] or qn == "Q1 2010", (sid, "a table without items")
    e = eps_co if eps_co is not None else ge[0]
    e0 = eps_ago if eps_ago is not None else ge[1]
    if eps_co is not None:
        t_ = next(l for l in ROWS[sid] if re.match(r"Adjusted (?:income from continuing operations|net income) per diluted share", norm(l)))
        need(sid, t_)
        v = [num(norm(c)) for c in t_.split(" | ")[1:] if is_num(norm(c))]
        assert v[0] == eps_co and (eps_ago is None or v[1] == eps_ago), (qn, v)
        assert eps_ago is not None or len(v) == 1 or qn in ("Q3 2011", "Q4 2011", "Q3 2013"), (qn, "a year-ago figure?", v)     # those second columns are the quarter before
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "na_m": na[0], "na_prior_m": na[1], "seg_m": seg[0], "seg_prior_m": seg[1], "seg_adj_m": seg_a[0], "op_m": op[0], "op_prior_m": op[1], "op_adj_m": op_a[0],
           "pt_m": pt[0], "pt_prior_m": pt[1]}
    ci = [(op_a[i] - op[i]) - (seg_a[i] - seg[i]) for i in (0, 1)]
    if seg_a[1] != seg[1] or op_a[1] != op[1]:
        raw.update(seg_prior_adj_m=seg_a[1], op_prior_adj_m=op_a[1])
    raw.update({k: v for k, v in (("corp_items_m", ci[0]), ("corp_items_prior_m", ci[1])) if v})
    m = lambda x, r: x / r * 100
    b = sec(sid, r"^Condensed Consolidated Balance Sheets", 0, r"^Condensed Consolidated Statements")
    has = lambda lab: any(norm(l).startswith(lab + " |") for l in ROWS[sid][b[1]:b[2]])
    cash = row(b, "Cash and equivalents", 1)[0] + (row(b, "Investments in marketable securities", 1)[0] if has("Investments in marketable securities") else 0)
    debt = row(b, "Long-term debt", 1)[0] + (row(b, "Current maturities of long-term debt", 1)[0] if has("Current maturities of long-term debt") else 0)
    assert not has("Short-term borrowings") and not has("Short-term notes payable"), sid
    cx = row(sec(sid, r"^Condensed Consolidated Statements of Cash Flows"), "Capital expenditures", 2)
    per = f"{PERIOD[q]} {fy}" if q in PERIOD else f"{fy}" if q == 4 else qn
    for k in quotes + [outlook, issued] + [d[sid] for d in (TARGET, BUY) if sid in d]:
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid),
         "release_time": f"8-K {SOURCES[sid]['filed']}; the release was issued {issued[0].lower() + issued[1:]}", "raw": raw,
         "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(na[1], na[0]), "intl_pct": pct(rev[1] - na[1], rev[0] - na[0]),
         "seg_margin": round(m(seg_a[0], rev[0]), 2), "seg_margin_bp": round((m(seg_a[0], rev[0]) - m(seg_a[1], rev[1])) * 100 + 0.0, 1),
         "op_margin": round(m(op_a[0], rev[0]), 2), "op_margin_bp": round((m(op_a[0], rev[0]) - m(op_a[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "areas_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in ar.items() if n != "North America"),
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{QEND[q]}, {fy}",
         "capex_note": f"${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "outlook": outlook, "buyback_quote": BUY.get(sid, ""),
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if sid in TARGET:
        p["target_quote"] = TARGET[sid]
    ago = by[f"Q{q} {fy - 1}"]                 # each year-ago quarter is that quarter's own release (2008's EPS and income under the standards adopted since)
    assert ago["raw"]["rev_m"] == rev[1] and ago["raw"]["na_m"] == na[1] and ago["raw"]["op_m"] == op[1] and ago["raw"]["seg_m"] == seg[1], (qn, "year-ago")
    assert qn == "Q4 2009" or ago["eps_gaap"] == ge[1], (qn, ago["eps_gaap"], ge)
    if seg_a[1] != seg[1] or op_a[1] != op[1]:                                # and so is its figure without items, but for items that release did not size
        known = {"Q4 2012": 24}
        assert op_a[1] - ago["raw"]["op_adj_m"] == known.get(qn, 0) and seg_a[1] == ago["raw"]["seg_adj_m"], (qn, op_a[1], ago["raw"]["op_adj_m"])
    if q == 4:
        y = sec(sid, STM, 1, ENDS)
        yr, yp, yt = row(y, "Total revenue", 2), row(y, IC + " before income taxes", 2), row(y, r"Provision for income taxes(?: \(\w\))?", 2)
        ye, ys = row(y, IC, 2, DIL), row(y, r"Diluted weighted average common shares outstanding(?: \(\w\))?", 2)
        g1, g2 = seg_rows(y)
        ytd = [by[f"Q{i} {fy}"] for i in (1, 2, 3)]
        assert sum(x["raw"]["rev_m"] for x in ytd) + rev[0] == yr[0] and sum(x["raw"]["op_m"] for x in ytd) + op[0] == row(y, "Total operating income", 1)[0], (qn, "the quarters and the year")
        assert g1[0] + g2[0] == yr[0]
        need(sid, f"{ye[0]:.2f} per diluted share")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
                          "pretax_margin": round(yp[0] / yr[0] * 100, 2), "pretax_margin_note": f"income from continuing operations before income taxes, ${yp[0]:,.0f}M on ${yr[0]:,.0f}M of revenue",
                          "tax_rate": r4(-yt[0] / yp[0]), "tax_note": f"${-yt[0]:,.0f}M on the same income",
                          "groups": [["Completion and Production", g1[0], pct(g1[1], g1[0])], ["Drilling and Evaluation", g2[0], pct(g2[1], g2[0])]],
                          "groups_basis": f"FY{fy % 100:02d} revenue by segment, $M ({sid})"}
    by[qn] = p
    out.append(p)
sheet["prints"] += out

# ── dividends: $0.09 a quarter to 2012 ──
sheet["dividends"].append({"published": pub("HL41"), "source": "HL41", "quarterly": 0.125,
                           "quote": need("HL41", "In February, Halliburton's Board of Directors approved an increase in the quarterly dividend from $0.09 to $0.125 per share."),
                           "note": "$0.125 a quarter, raised from $0.09 in February 2013"})

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before ──
DEMAND = "Demand for our services and products is particularly sensitive to the level of exploration, development, and production activity of, and the corresponding capital spending by, oil and natural gas companies, including national oil companies."
WORLD = "We are one of the world’s largest diversified energy services companies."
COMP = "Our services and products are sold in highly competitive markets throughout the world."
ITEM = {   # the largest items each 10-K or Q4 release names, against income from continuing operations attributable to the company (the AAPL FY2002 test and its mirror)
    "2009": ("HL22", -19, 1154, "employee separation costs of the third quarter, after tax", None),
    "2010": ("HL28", -32, 1795, "the impairment of an oil and gas property, after tax", None),
    "2011": ("HL31", -46, 3005, "the reserve on assets in Libya, after tax", None),
    "2012": ("HL36", -191, 2577, "the estimated loss contingency on the Macondo well incident, after tax", None)}
for sid, y in (("HL25", 2009), ("HL30", 2010), ("HL35", 2011), ("HL40", 2012)):
    s = sec(sid, r"Selected Financial Data\s*\(", -1, r"Quarterly Data and Market Price")
    rev, pt = row(s, "Total revenue", 5), row(s, IC + " before income taxes", 5)
    tx = row(s, r"(?:Provision|\(Provision\) benefit) for income taxes", 5)
    eps = row(s, r"(?:Income from c|C)ontinuing operations", 5, r"^Diluted income per share")
    inc = row(s, r"(?:Income from c|C)ontinuing operations", 5, r"^Amounts attributable to company shareholders")
    sh = row(s, r"outstanding|Diluted weighted average common shares outstanding", 5, r"^(?:Diluted weighted average common shares$|Basic weighted average common shares outstanding)")
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    for i in range(5):
        k = str(y - i)
        H["eps_normalized"][k], H["revenue_usd_b"][k], H["diluted_shares_m"][k] = eps[i], r4(rev[i] / 1000), sh[i]
        H["eps_detail"][k] = {"printed": eps[i], "source": sid, "divided_by": 1, "gaap": eps[i], "gaap_source": sid, "basis": "GAAP"}
        H["shares_detail"][k] = {"printed_m": sh[i], "source": sid, "times": 1}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep} for k, v in H.items()}
    a = next(p for p in out if p["quarter"] == f"Q4 {y}")["fy_actual"]
    for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):          # the full year of a Q4 release is the 10-K's that follows
        assert H[k][str(y)] == a[k], (sid, k, H[k][str(y)], a[k])
    assert round(pt[0] / rev[0] * 100, 2) == a["pretax_margin"] and r4(-tx[0] / pt[0]) == a["tax_rate"]
    g = sec(sid, r"^REVENUE", 0)
    c_, e_ = row(g, "Completion and Production", 2), row(g, "Drilling and Evaluation", 2)
    grp = [["Completion and Production", c_[0], pct(c_[1], c_[0])], ["Drilling and Evaluation", e_[0], pct(e_[1], e_[0])]]
    assert c_[0] + e_[0] == rev[0] and c_[1] + e_[1] == rev[1] and grp == a["groups"], (sid, grp)
    assert not re.search(r"\bcyclical", TXT[load(sid)], re.I), (sid, "the word cyclical")
    test = {k: v for k, v in v0["one_off_test"].items() if k in keep and k != "2008"}      # 2008's item, the loss on convertible notes, left its income with the standards of 2009
    for k, x in ITEM.items():
        if int(k) <= y:
            test[k] = {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]}
            if int(k) > y - 5:
                assert inc[y - int(k)] == x[2] and 0.5 < x[2] / (x[2] - x[1]) < 2, (sid, k, inc)
    if y == 2009:                                                              # 2005 again, on the income this 10-K reports
        assert inc[4] == 2095 and 0.5 < inc[4] / (inc[4] - 805) < 2
        test["2005"] = {**test["2005"], "income_m": inc[4], "income_source": sid}
    ws = [need(sid, x) for x in (WORLD, DEMAND, COMP)]
    srcs = [sid] + sorted({d["source"] for D in ("eps_detail", "shares_detail") for d in H[D].values()} | {d["gaap_source"] for d in H["eps_detail"].values()} - {sid}, key=lambda x: int(x[2:]), reverse=True)
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": list(dict.fromkeys(srcs)), "fy_label": f"FY{y % 100:02d}", "company": "Halliburton Company", "exchange": "NYSE", "symbol": "HAL",
           "business_line": "oilfield services (Completion and Production; Drilling and Evaluation)", **{k: H[k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")},
           "normalization": "GAAP diluted EPS from continuing operations"
                            + (", but 2002 is the company's own figure without the items it listed ($0.445; $(0.42) with them)" if y < 2012 else "")
                            + "; figures printed before the 2-for-1 split of 2006-07-17 are halved",
           "pe_window_start": None, "one_off_test": dict(sorted(test.items())),
           "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"${-tx[0]:,.0f}M on the same income ({sid})", "groups": grp, "groups_basis": f"FY{y % 100:02d} revenue by segment, $M ({sid})",
           "why": "CYCLICAL, on the 10-K's own words: '" + ws[1].rstrip(".") + "'. The business: '" + ws[0].rstrip(".") + "'; '" + ws[2].rstrip(".") + "'"}
    if y >= 2011:                                    # CLOUD goes live on 2012-10-30: its reading rests on the 10-K then current
        assert not re.search(r"(?i)\bclouds?\b", TXT[sid]), (sid, "cloud")
        vin["theme_reads"] = {"CLOUD": f"does not apply: the {SRC[sid][2].replace(' Form', '')} does not contain the word 'cloud', and Halliburton sells none of the products in that scope"}
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the 10-Ks' quarterly highs and lows against Yahoo's ──
Q_ = [("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]
pc, off_ = 0, []
for sid, years in (("HL30", (2010, 2009)), ("HL40", (2012, 2011))):
    sx = sec(sid, r"Quarterly Data and Market Price", -1)
    for y in years:
        hi, lo = row(sx, "High", 5, rf"^{y}$"), row(sx, "Low", 5, rf"^{y}$")
        for i, (a, b) in enumerate(Q_):
            ds_ = [d for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"]
            for v, w in ((hi[i], max(PX[d][0] for d in ds_)), (lo[i], min(PX[d][1] for d in ds_))):
                pc += 1
                if abs(v / w - 1) > 0.012:
                    off_.append((y, i + 1, v, round(w, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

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
