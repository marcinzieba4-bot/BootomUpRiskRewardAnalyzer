#!/usr/bin/env python3
"""
Extend retro/facts/SLB.json (Schlumberger Limited, NYSE: SLB, CIK 87347) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "SLB 2014-2017"). The readers (row(), need(), num(), prices()) are gen_slb.py's own, taken from its source.

    python3 retro/tools/edgar.py index 87347 DIR
    python3 retro/tools/edgar.py fetch 87347 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 10-Q 10-K
    python3 -I retro/generators/slb/gen_slb_2014.py DIR       # -> retro/facts/SLB.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_slb_2010.py writes. To rebuild
from nothing, run gen_slb.py, gen_slb_2010.py, then this file. Every figure is read from its own row by label. Asserted: in each reconciliation
reported income plus the listed items is income before charges, and the reported side is the statement's; the charges named in a print's note add
to that difference; each year-ago quarter equals that quarter's own release unless a business has since moved to discontinued operations; the
groups and the areas add to revenue and to the pretax operating income the release states; the quarters add to the year; each full year agrees
between the release and the 10-K; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2017-12-31 are read.

Segments. Oilfield Services is the sum of the product groups, as from Q1 2011; from Q2 2016 the Cameron Group is the fourth. Year-ago areas: the
release prints them to Q1 2016 and from Q2 2017; from Q2 2016 to Q1 2017 they come from the release that first printed the quarter (as in 2012).
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_slb.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_slb.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "cfb907f8a33c9e0d615d984b10508911976dc0a92f4087bcc8d3a2edccd32915"

R1 = "results (8-K, exhibit 99.1)"
SRC = {
    "SL57": ("0001193125-14-013592", "eightk", "Q4 and full-year 2013 results (8-K, exhibits 99.1 and 99.2)", "the Q4 2013 print, the 2013 figures, 2012 without the operations in Iran and the $0.40 dividend"),
    "SL58": ("0001564590-14-000090", "tenk", "FY2013 Form 10-K", "the FY2013 history vintage: 2009-2013; the business and risk sentences"),
    "SL59": ("0001193125-14-146604", "eightk", "Q1 2014 results (8-K, exhibits 99.1 and 99.2)", "the Q1 2014 print"),
    "SL60": ("0001193125-14-271624", "eightk", f"Q2 2014 {R1}", "the Q2 2014 print"),
    "SL61": ("0001193125-14-305765", "eightk", "Schlumberger issues an update on its business in Russia (8-K, exhibit 99.1)", "the effect of the sanctions on the third quarter, in words"),
    "SL62": ("0001193125-14-373875", "eightk", f"Q3 2014 {R1}", "the Q3 2014 print"),
    "SL63": ("0001193125-14-430607", "eightk", "Material impairments (8-K)", "the restructuring of the marine seismic fleet, in words"),
    "SL64": ("0001193125-15-011936", "eightk", f"Q4 and full-year 2014 {R1}", "the Q4 2014 print, the 2014 figures and the $0.50 dividend"),
    "SL65": ("0001564590-15-000337", "tenk", "FY2014 Form 10-K", "the FY2014 history vintage: 2010-2014; the business and risk sentences"),
    "SL66": ("0001193125-15-105102", "eightk", "Resolution of the US Department of Justice investigation (8-K)", "the payment for past operations in Iran and Sudan, in words"),
    "SL67": ("0001193125-15-133323", "eightk", f"Q1 2015 {R1}", "the Q1 2015 print"),
    "SL68": ("0001193125-15-254888", "eightk", f"Q2 2015 {R1}", "the Q2 2015 print"),
    "SL69": ("0001193125-15-302267", "eightk", "Schlumberger announces an agreement to acquire Cameron (8-K, exhibit 99.1)", "the terms of the Cameron merger, in words"),
    "SL70": ("0001193125-15-344749", "eightk", f"Q3 2015 {R1}", "the Q3 2015 print"),
    "SL71": ("0001193125-15-391663", "eightk", "Costs associated with exit or disposal activities (8-K)", "the workforce reduction of the fourth quarter of 2015, in words"),
    "SL72": ("0001193125-16-434629", "eightk", f"Q4 and full-year 2015 {R1}", "the Q4 2015 print and the 2015 figures"),
    "SL73": ("0001564590-16-012009", "tenk", "FY2015 Form 10-K", "the FY2015 history vintage: 2011-2015; the business and risk sentences"),
    "SL74": ("0001193125-16-528742", "eightk", "Completion of the acquisition of Cameron (8-K, exhibit 99.1)", "the completion of the merger and the shares issued, in words"),
    "SL75": ("0001193125-16-538773", "eightk", "Schlumberger issues a Venezuela operations update (8-K, exhibit 99.1)", "the revenue guide for the first quarter of 2016"),
    "SL76": ("0001193125-16-550308", "eightk", f"Q1 2016 {R1}", "the Q1 2016 print"),
    "SL77": ("0001193125-16-653714", "eightk", f"Q2 2016 {R1}", "the Q2 2016 print"),
    "SL78": ("0001193125-16-742810", "eightk", f"Q3 2016 {R1}", "the Q3 2016 print"),
    "SL79": ("0001193125-17-013485", "eightk", f"Q4 and full-year 2016 {R1}", "the Q4 2016 print and the 2016 figures"),
    "SL80": ("0001564590-17-000589", "tenk", "FY2016 Form 10-K", "the FY2016 history vintage: 2012-2016; the business and risk sentences"),
    "SL81": ("0001193125-17-131333", "eightk", f"Q1 2017 {R1}", "the Q1 2017 print"),
    "SL82": ("0001193125-17-232373", "eightk", f"Q2 2017 {R1}", "the Q2 2017 print"),
    "SL83": ("0001193125-17-314639", "eightk", "Q3 2017 results (8-K, exhibit 99)", "the Q3 2017 print"),
}
_readers = _part("FILE, TXT, ROWS, CHECK", "PX = prices()")
_readers = _readers.replace('"eightk": "EX-99.1__*" if doc == "main"', '"eightk": "EX-99__*" if sid in ONE_EXHIBIT else "8-K__*" if doc == "8k" else "EX-99.1__*" if doc == "main"')
ONE_EXHIBIT = {"SL83"}                               # its only exhibit is 99, without a number after the point
exec(compile(_readers, "gen_slb.py (readers)", "exec"))
_num = num
num = lambda c: -_num(c.replace(")", "")) if ")" in c and "(" not in c else _num(c)      # '($ | 10)': the sign's cell is split from the number's
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_slb_2010.py's sheet"

ACCEPTED = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    ACCEPTED[sid] = t.date()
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


def sentence(sid, start, doc="main"):
    """The filing's sentence that begins with these words, to its full stop."""
    m = re.search(re.escape(start) + r".*?\.(?=[ ”]|$)", TXT[load(sid, doc)])
    assert m, (sid, start)
    return need(sid, m[0], doc)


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


WHO = r"(?i)(?:Schlumberger (?:(?:income|loss) from continuing operations|net (?:income|loss))|Net income attributable to Schlumberger)"
BEFORE = WHO + r", excluding charges & credits"
REPORTED = WHO + r"(?:, as reported| \(GAAP basis\))"


def before(sid, reported, eps):
    """The reconciliation whose reported pretax income is the statement's and whose EPS before charges is the sentence's: pretax, tax, EPS, reported
    EPS. The items between the two rows must add to their difference."""
    rep = allrows(sid, REPORTED, 5)
    for i, line, v in allrows(sid, BEFORE, 5):
        for j, rl, w in sorted(rep, key=lambda x: abs(x[0] - i)):
            if v[4] != eps or abs(w[0] - reported) > 1.01:
                continue
            items = [num(next(c for c in map(norm, l.split(" | ")[1:]) if is_num(c))) for l in ROWS[load(sid)][min(i, j) + 1:max(i, j)]
                     if len([c for c in l.split(" | ")[1:] if is_num(norm(c))]) >= 3]
            if abs((v[0] - w[0]) - sum(items) * (1 if j < i else -1)) <= 2.01:
                need(sid, line), need(sid, rl)
                return v[0], v[1], v[4], w[4]
    raise SystemExit((sid, reported, eps, "no reconciliation"))


# ── prints ──
PD = r"^Periods Ended"
REV, SHR = "Revenue", r"Average shares outstanding assuming dilution ?(?:\(\d\))?"
PTX = r"(?i)(?:Income|Income \(loss\)) before taxes"
AREAS = ("Latin America", "Europe/CIS/Africa", "Middle East & Asia")
AREA_ROWS = ("North America",) + AREAS + (r"(?:Eliminations (?:&|and) o|O)ther",)
GROUP_ROWS = ("Reservoir Characterization", "Drilling", "Production", r"Eliminations (?:&|and) other")
E0 = "Diluted earnings-per-share from continuing operations"
EPS_ROW = r"Diluted EPS(?: from continuing operations)?, excluding charges (?:and|&) credits\*|Diluted EPS(?: from continuing operations)?\*?"
MARINE = "$1,773M of pretax charges (the restructuring of the WesternGeco marine fleet, a currency devaluation loss in Venezuela, a workforce reduction and the impairment of a production management project)"
Q415 = "$2,136M of pretax charges (fixed asset impairments, a workforce reduction, inventory write-downs and other items)"
Q216 = "$2,908M of pretax charges (fixed asset impairments, a workforce reduction, inventory write-downs, merger and integration costs and other items)"
# quarter: source, EPS sentence ('' = the release's own table), items in the quarter, items a year before, the outlook sentence's first words
PRINTS = [
    ("Q4 2013", "SL57", E0 + ", excluding charges and credits, was $1.35 versus $1.29 in the previous quarter, and $1.04 in the fourth quarter of 2012.",
     "before a $152M pretax provision for accounts receivable", "Q4 2012 before $93M of pretax charges (merger and integration costs and a workforce reduction), without the operations in Iran (discontinued)",
     "With E&P spending expected to grow further in 2014"),
    ("Q1 2014", "SL59", E0 + ", excluding charges and credits, was $1.21 versus $1.35 in the previous quarter, and $0.97 in the first quarter of 2013.",
     "", "Q1 2013 before a $92M pretax currency devaluation loss in Venezuela, without the operations in Iran", "We therefore remain positive on the year to come"),
    ("Q2 2014", "SL60", E0 + ", excluding charges and credits, was $1.37 versus $1.21 in the previous quarter, and $1.15 in the second quarter of 2013.",
     "", "Q2 2013 before a $1,028M pretax gain on the formation of OneSubsea and $364M of impairments of equity method investments", "We believe that this outlook will be slow to change"),
    ("Q3 2014", "SL62", E0 + " was $1.49 versus $1.37 in the previous quarter, and $1.29 in the third quarter of 2013", "", "", "We therefore maintain the long-term hypothesis"),
    ("Q4 2014", "SL64", "", "before " + MARINE, "Q4 2013 before a $152M pretax provision for accounts receivable", "In this uncertain environment, we continue to focus on what we can control"),
    ("Q1 2015", "SL67", "", "before $439M of pretax charges (a workforce reduction and a currency devaluation loss in Venezuela)", "", "In this environment, we remain confident in our ability to grow market share"),
    ("Q2 2015", "SL68", "", "", "", "We remain very confident in our capacity to continue to weather the current downturn"),
    ("Q3 2015", "SL70", "", "", "", "However, for oilfield services, the market outlook for the coming quarters looks increasingly challenging"),
    ("Q4 2015", "SL72", "", "before " + Q415, "Q4 2014 before " + MARINE, "We remain constructive in our view of the market outlook in the medium term"),
    ("Q1 2016", "SL76", "", "", "Q1 2015 before $439M of pretax charges (a workforce reduction and a currency devaluation loss in Venezuela)", "In the midst of a deepening downturn"),
    ("Q2 2016", "SL77", "", "before " + Q216, "", "In the second quarter market conditions worsened further"),
    ("Q3 2016", "SL78", "", "before $237M of pretax merger and integration costs (Cameron)", "", "We maintain that a broad-based V-shaped recovery is unlikely"),
    ("Q4 2016", "SL79", "", "before $675M of pretax charges (a workforce reduction, facility closure costs, merger and integration costs and other items)", "Q4 2015 before " + Q415,
     "We expect the growth in investments to initially be led by land operators in North America"),
    ("Q1 2017", "SL81", "", "before $82M of pretax merger and integration costs (Cameron)", "", "As we continue to carefully navigate the current industry landscape"),
    ("Q2 2017", "SL82", "", "before $591M of pretax charges (the fair value adjustment of a promissory note and merger and integration costs)", "Q2 2016 before " + Q216,
     "Based on these, we continue to be optimistic about the future of Schlumberger"),
    ("Q3 2017", "SL83", "", "before $49M of pretax merger and integration costs (Cameron)", "Q3 2016 before $237M of pretax merger and integration costs",
     "And while there is still some level of uncertainty around the exact timing of this industry recovery"),
]
DEAL = {"SL59": "On March 13, 2014, Schlumberger announced that it had entered into an agreement to purchase the remaining shares of SES Holdings Limited (“Saxon”)",
        "SL60": "During the quarter, Schlumberger completed the purchase of the remaining shares of SES Holdings Limited (Saxon)",
        "SL72": "As the pending Cameron transaction progresses, pre-close integration plans are substantially complete",
        "SL77": "Total revenue excluding the effects of the Cameron acquisition, which closed on April 1, 2016, declined 14% sequentially and 38% year-on-year",
        "SL78": "Our third-quarter revenue decreased 2% sequentially, driven largely by the expected reduction in activity at Cameron",
        "SL79": "Full-year 2016 revenue of $27.8 billion decreased 22% year-on-year, despite three quarters of activity from the Cameron Group",
        "SL81": "First-quarter 2016 does not include Cameron, as the acquisition closed on April 1, 2016",
        "SL82": "We also remain on track to close the OneStim* joint venture transaction in the second half of this year"}
YEAR_AGO = {"Q2 2016": "SL68", "Q3 2016": "SL70", "Q4 2016": "SL72", "Q1 2017": "SL76"}      # the earlier release the year-ago areas come from
RECAST = {"Q4 2013", "Q1 2014"}                      # the year-ago column no longer holds the operations in Iran, which its own release held
amount = lambda s: sum(float(x.replace(",", "")) * (-1 if g else 1) for x, g in re.findall(r"\$([\d,]+)M( pretax gain)?", s))


def block(sid, col, labels, after):
    """Column col (0 this quarter, 1 the next period shown, ...) of the area or product-group table: [revenue, pretax income] by row."""
    return [row(sid, l, 2 * col + 2, after)[2 * col:2 * col + 2] for l in labels]


by = {p["quarter"]: p for p in sheet["prints"]}
out = []
for qn, sid, eq, now, ago, outlook in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    cameron = pub(sid) > "2016-07-01"
    rev, cg = row(sid, REV, 2, PD), row(sid, r"Cost of revenue ?(?:\(\d\))*", 2, PD)
    pt = row(sid, PTX, 2, PD)
    if eq:
        need(sid, eq)
        e, _, e0 = [float(x) for x in re.findall(r"\$([\d.]+)", eq)]
    else:
        e, _, e0 = row(sid, EPS_ROW, 3, r"^Three Months Ended")[:3]
    ge = [v for v in allrows(sid, r"(?i)Diluted earnings (?:\(loss\) )?per share of Schlumberger ?(?:\(\d\))?", 2)]
    if ge:
        need(sid, ge[0][1])
        ge = ge[0][2]
    else:
        ge = row(sid, r"(?i)Income (?:\(loss\) )?from continuing operations ?(?:\(\d\))?", 2, r"(?i)^Diluted earnings (?:\(loss\) )?per share of Schlumberger")
    ptx = [pt[0], pt[1]]
    for i, (note, x) in enumerate(((now, e), (ago, e0))):
        if not note:
            assert ge[i] == x, (qn, i, ge, x, "no charges noted, and the reported EPS differs")
            continue
        try:
            b = before(sid, pt[i], x)
        except SystemExit:                           # a release that does not repeat the year-ago reconciliation: that quarter's own
            y = by[f"Q{q} {fy - 1}"]
            assert i == 1 and qn not in RECAST and (y["eps_q"], y["eps_gaap"]) == (x, ge[1]) and abs(y["raw"]["pt_gaap_m"] - pt[1]) <= 1.01, (qn, "no reconciliation")
            print(qn, "the year-ago quarter before charges is its own release's")
            b = (y["raw"]["ptx_m"], None, x, ge[1])
        assert b[3] == ge[i], (qn, i, "reported EPS", b, ge)
        assert abs((b[0] - pt[i]) - amount(note)) <= 1.51, (qn, "the note's charges", b[0] - pt[i], amount(note))
        ptx[i] = b[0]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cg[0], "cogs_prior_m": cg[1], "ptx_m": ptx[0], "ptx_prior_m": ptx[1], "pt_gaap_m": pt[0], "pt_gaap_prior_m": pt[1]}
    labels = GROUP_ROWS[:3] + (("Cameron",) if cameron else ()) + GROUP_ROWS[3:]
    g_, g0 = block(sid, 0, labels, "^Product Groups"), block(sid, 2, labels, "^Product Groups")
    ofs, ofi = [[sum(x[c] for x in t) for t in (g_, g0)] for c in (0, 1)]
    if sid not in ("SL57", "SL59"):                  # the release's own total
        po = row(sid, "Pretax operating income", 3, "^Product Groups")
        assert abs(po[0] - ofi[0]) < 2.01 and abs(po[2] - ofi[1]) < 2.01, (qn, "pretax operating income", po, ofi)
    assert abs(ofs[0] - rev[0]) < 2.01 and abs(ofs[1] - rev[1]) < 2.01, (qn, "the groups and revenue", ofs, rev)
    if pub(sid) < "2016-07-01":
        a_, a0 = block(sid, 0, AREA_ROWS, "^Geographic Areas"), block(sid, 2, AREA_ROWS, "^Geographic Areas")
        assert abs(sum(x[1] for x in a_) - ofi[0]) < 2.01 and abs(sum(x[1] for x in a0) - ofi[1]) < 2.01, (qn, "areas and groups")
        a_, a0 = [x[0] for x in a_], [x[0] for x in a0]
    else:
        t = [row(sid, l, 3 if qn in ("Q2 2017", "Q3 2017") else 2, r"^(?:Geographic Revenue|Consolidated Revenue by Geography)") for l in AREA_ROWS]
        a_ = [x[0] for x in t]
        a0 = [x[2] for x in t] if qn not in YEAR_AGO else [by[f"Q{q} {fy - 1}"]["_areas"][i] for i in range(5)]
    assert abs(sum(a_) - rev[0]) < 2.01 and abs(sum(a0) - rev[1]) < 2.01, (qn, "the areas and revenue", a_, a0, rev)
    na, nap_, inp_ = a_[0], a0[0], ofs[1] - a0[0]
    y = by[f"Q{q} {fy - 1}"]
    if qn not in RECAST:                             # each year-ago quarter is that quarter's own release
        assert abs(y["raw"]["rev_m"] - rev[1]) <= 1.01 and abs(y["raw"]["ptx_m"] - ptx[1]) <= 1.51 and y["eps_q"] == e0, (qn, y["raw"]["ptx_m"], ptx[1], y["eps_q"], e0)
        if abs(y["raw"]["na_m"] - nap_) > 1.01 or abs(y["raw"]["ofs_inc_m"] - ofi[1]) > 2.01:
            print(qn, "year-ago North America or operating income differs from its own release:", y["raw"]["na_m"], nap_, y["raw"]["ofs_inc_m"], ofi[1])
    raw.update({"ofs_m": ofs[0], "ofs_prior_m": ofs[1], "ofs_inc_m": ofi[0], "ofs_inc_prior_m": ofi[1], "na_m": na, "na_prior_m": nap_, "intl_prior_m": round(inp_, 1)})
    nap, intl = whole((na / nap_ - 1) * 100), ((ofs[0] - na) / inp_ - 1) * 100
    areas_note = ", ".join(f"{n} ${x:,.0f}M" for n, x in zip(AREAS, a_[1:]))
    seg_note = ", ".join(f"{n} ${x[0]:,.0f}M" for n, x in (("Reservoir Characterization", g_[0]), ("Production", g_[2]), ("Drilling", g_[1])) + ((("Cameron", g_[3]),) if cameron else ()))
    gm = lambda r_, c_: (r_ - c_) / r_ * 100
    qe = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}[q]
    i, ndl, nd = allrows(sid, rf"Net [Dd]ebt(?: ?\(1\)|, end of period|, {qe}, {fy}|, {qe}(?:th|st))?", 1)[0]
    need(sid, ndl)
    qdoc = "qa" if sid in ("SL57", "SL59") else "main"
    cx = [l for l in ROWS[load(sid, qdoc)] if re.search(r"(?i)\bcapex\b[^|]*\b(?:is|to be|was)\b[^|]*\$[\d.]+ billion", l) and re.match(r"(?i)(?:Schlumberger |Oilfield Services )?capex", l.split(" | ")[-1])]
    capex = need(sid, norm(cx[0].split(" | ")[-1]), qdoc)
    buy = next((norm(l).lstrip("• |") for l in ROWS[load(sid)] if "Schlumberger repurchased" in l and "shares of its common stock" in l), "")
    buy = need(sid, re.match(r".*? for a total (?:purchase price )?of \$[\d.,]+ (?:million|billion)", buy)[0]) if buy else ""
    d_ = ACCEPTED[sid]
    need(sid, f"{d_:%B} {d_.day}, {d_.year}")
    assert "before the open" in SOURCES[sid]["filed"] or "after the close" in SOURCES[sid]["filed"]
    # the Q4 2015 statement leaves the count out: the quarter's is in the release's supplementary information
    sh = row(sid, SHR if qn != "Q4 2015" else "Average shares outstanding, assuming dilution", 1, PD)[0]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SOURCES[sid]["filed"],
         "raw": raw, "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "na_pct": nap, "intl_pct": whole(intl),
         "gross_margin": round(gm(rev[0], cg[0]), 2), "gross_margin_bp": round((gm(rev[0], cg[0]) - gm(rev[1], cg[1])) * 100 + 0.0, 1),
         "pretax_margin": round(ptx[0] / rev[0] * 100, 2), "pretax_margin_bp": round((ptx[0] / rev[0] - ptx[1] / rev[1]) * 1e4 + 0.0, 1),
         "ofs_margin": round(ofi[0] / ofs[0] * 100, 2), "ofs_margin_bp": round((ofi[0] / ofs[0] - ofi[1] / ofs[1]) * 1e4 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "charges_note": "; ".join(x for x in (now, ago) if x) or "no charges or credits in either quarter",
         "na_quote": "", "areas_note": areas_note, "diluted_shares_m": sh, "net_debt_m": -nd[0], "net_debt_date": f"{qe}, {fy}",
         "capex_quote": capex, "outlook": sentence(sid, outlook), "buyback_quote": buy, "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)",
         "segments_note": seg_note}
    if sid in DEAL:
        p["deal_note"] = sentence(sid, DEAL[sid])
    if qn in YEAR_AGO:
        p["year_ago_sources"] = [YEAR_AGO[qn]]
    if q == 4:
        y1, y0 = row(sid, REV, 4, PD)[2:]
        gy = row(sid, PTX, 4, PD)[2:]
        eg = [v for v in allrows(sid, r"(?i)Diluted earnings (?:\(loss\) )?per share of Schlumberger ?(?:\(\d\))?", 4)]
        eg = eg[0][2][2:] if eg else row(sid, r"(?i)Income (?:\(loss\) )?from continuing operations ?(?:\(\d\))?", 4, r"(?i)^Diluted earnings (?:\(loss\) )?per share of Schlumberger")[2:]
        if fy == 2013:
            en, ep = [float(x) for x in re.findall(r"\$([\d.]+)", need(sid, "representing diluted earnings-per-share of $4.75 versus $4.01 in 2012."))]
        else:
            en, ep = row(sid, EPS_ROW, 2, "^Twelve Months Ended")
        bp, bt, be, br = before(sid, gy[0], en)
        assert (be, br) == (en, eg[0]), (qn, be, br, eg)
        ytd = [x for x in list(by.values()) + [p] if x["fy"] == fy]
        csh = row(sid, SHR, 4, PD)[2] if fy != 2015 else sum(x["diluted_shares_m"] for x in ytd) / 4      # no full-year count in that release
        if fy != 2013:                               # 2013's first quarter was printed with the operations in Iran
            assert len(ytd) == 4 and abs(sum(x["raw"]["rev_m"] for x in ytd) - y1) <= 2.01 and abs(sum(x["raw"]["ptx_m"] for x in ytd) - bp) <= 3.01, (qn, "quarters")
            assert ep == by[f"Q4 {fy - 1}"]["fy_actual"]["eps_normalized"], (qn, "the year before")
        i2 = [i for i, l in enumerate(ROWS[load(sid)]) if l.startswith("Twelve Months Ended")][-1 if cameron else -2]
        grp = []
        for n in ("Reservoir Characterization", "Drilling", "Production") + (("Cameron",) if cameron else ()):
            i, line, v = next(x for x in allrows(sid, n, 4) if x[0] > i2)
            need(sid, line)
            grp.append([n, v[0], pct(v[2], v[0]) if v[2] else None])
        el = next(x for x in allrows(sid, GROUP_ROWS[3], 4) if x[0] > i2)[2][0]
        assert abs(sum(g[1] for g in grp) + el - y1) < 2.01, (qn, "the groups and the year", grp, el, y1)
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en, "eps_gaap": eg[0], "revenue_usd_b": r4(y1 / 1000), "diluted_shares_m": round(csh),
                          "sales_growth": pct(y0, y1), "pretax_margin": round(bp / y1 * 100, 2),
                          "pretax_margin_note": f"income from continuing operations before taxes, charges and credits, ${bp:,.1f}M on ${y1:,.1f}M of revenue",
                          "tax_rate": r4(bt / bp), "tax_note": f"${bt:,.1f}M on the same income", "groups": grp, "groups_basis": f"FY{fy % 100} revenue by product group, $M ({sid})"}
        if fy == 2015:
            p["fy_actual"]["shares_note"] = "2015 is the mean of the four quarters' counts: the Q4 2015 release prints no full-year count"
        if fy == 2013:                               # the release restates 2012 without the operations in Iran
            b12 = before(sid, gy[1], ep)
            assert (ep, eg[1]) == (4.01, 3.91) and b12[2] == ep and b12[3] == eg[1]
            p["fy_actual"]["restates"] = {"2012": {"eps_normalized": ep, "eps_gaap": eg[1], "revenue_usd_b": r4(y0 / 1000),
                                                   "note": "2012 restated without the operations in Iran: $4.01 before charges and credits, $3.91 with them"}}
    p["_areas"] = a_
    by[qn] = p
    out.append(p)
for p in out:
    p.pop("_areas")
sheet["prints"] += out

# ── dividends ──
for sid, qv, s, note in (
        ("SL57", 0.40, "On January 16, 2014, the Board of Directors approved a 28% increase in the quarterly dividend. The next quarterly dividend, which will increase to $0.40 per share of outstanding common stock, is payable on April 11, 2014 to stockholders of record on February 19, 2014.", "$0.40 a quarter, approved in January 2014"),
        ("SL64", 0.50, "On January 15, 2015, the Board of Directors approved a 25% increase in the quarterly dividend from $0.40 per share of outstanding common stock to $0.50 per share, beginning with the dividend payable on April 10, 2015 to stockholders of record on February 11, 2015.", "$0.50 a quarter, approved in January 2015")):
    sheet["dividends"].append({"published": pub(sid), "source": sid, "quarterly": qv, "quote": need(sid, s), "note": note})
for sid, d4 in (("SL58", 0.3125), ("SL65", 0.40), ("SL73", 0.50), ("SL80", 0.50)):
    for n in ("First", "Second", "Third", "Fourth"):
        assert row(sid, n, 3, r"Price Range|Dividends")[2] == d4, (sid, n, "the declared dividend")
for sid in ("SL72", "SL76", "SL77", "SL78", "SL79", "SL81", "SL82", "SL83"):
    assert re.search(r"approved (?:a|the) quarterly cash dividend of \$0\.50 per share", TXT[load(sid)]), (sid, "the dividend")

# ── statements between two releases: words, display only, and the one revenue guide in numbers ──
for fy, sid, doc, disp, dd in (
        (2014, "SL61", "8-K of 2014-08-12", "The financial impact of the sanctions in the third quarter is limited, and is currently estimated to be up to $0.03 of earnings per share.", "main"),
        (2014, "SL63", "8-K of 2014-12-02", "Schlumberger expects to record a pretax impairment charge of approximately $800 million in the fourth quarter of 2014", "8k"),
        (2015, "SL66", "8-K of 2015-03-25", "On March 25, 2015, Schlumberger Limited (“Schlumberger”) resolved a previously disclosed investigation by the U.S. Department of Justice into past violations of U.S. sanctions regarding its historical operations in Iran and Sudan that occurred between 2004 and 2010.", "8k"),
        (2015, "SL69", "8-K of 2015-08-26", "Under the terms of the agreement, Cameron shareholders will receive 0.716 shares of Schlumberger common stock and a cash payment of $14.44 in exchange for each Cameron share.", "main"),
        (2015, "SL71", "8-K of 2015-12-01", "Schlumberger currently expects to record a pre-tax restructuring charge in the fourth quarter of 2015 that is estimated to be approximately $350 million", "8k"),
        (2016, "SL74", "8-K of 2016-04-04", "Schlumberger has issued approximately 138 million shares pursuant to the merger.", "main"),
        (2016, "SL75", "8-K of 2016-04-12", "Schlumberger reaffirms its first-quarter revenue guidance of approximately $6.5 billion.", "main")):
    g = {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "display": need(sid, disp, dd).rstrip(".")}
    if sid == "SL75":                                # the next quarter's revenue in numbers: BASE takes it (method r2), against the year-ago quarter's release
        assert by["Q1 2015"]["raw"]["rev_m"] == 10248
        g["revenue_guide"] = {"quarter": "Q1 2016", "revenue_m": 6500.0, "prior_m": by["Q1 2015"]["raw"]["rev_m"], "prior_source": by["Q1 2015"]["source"]}
    sheet["guides"].append(g)

# ── history vintages: each year from the latest filing that reports it ──
DOWN = "The oil and gas industry has historically experienced periodic downturns, which have been characterized by diminished demand for oilfield services and downward pressure on the prices we charge."
NOW = "The current significant oil and gas industry downturn has resulted in reduced demand for oilfield services"
DEMAND = "Demand for the majority of our services is substantially dependent on the levels of expenditures by "
LEAD = "Founded in 1926, Schlumberger is the world’s leading supplier of technology, integrated project management and information solutions to the international oil and gas exploration and production industry."
COMP = "Technological innovation, quality of service and price differentiation are the principal methods of competition"
GHG = "may significantly curtail demand for and production of fossil fuels such as oil and gas in areas of the world where our customers operate"
US = "Our non-United States operations accounted for approximately {}% of our consolidated revenue in {}"
OFS = "Oilfield Services (Reservoir Characterization, Drilling and Production)"
K = {"SL58": dict(year=2013, rel="SL57", abroad=73, line=OFS, down=DOWN, by="the oil and gas industry.", lead=LEAD, sells="technology, integrated project management and information solutions"),
     "SL65": dict(year=2014, rel="SL64", abroad=71, line=OFS, down=DOWN, by="the oil and gas industry.", lead=LEAD, sells="technology, integrated project management and information solutions"),
     "SL73": dict(year=2015, rel="SL72", abroad=76, line=OFS, down=NOW, by="the oil and gas industry.", lead=LEAD, sells="technology, integrated project management and information solutions"),
     "SL80": dict(year=2016, rel="SL79", abroad=80, line="Reservoir Characterization, Drilling, Production and Cameron", down=NOW, by="our customers.",
                  lead="Founded in 1926, Schlumberger is the world’s leading provider of technology for reservoir characterization, drilling, production and processing to the oil and gas industry.",
                  sells="technology for reservoir characterization, drilling, production and processing")}
fya = {p["fy"]: p["fy_actual"] for p in sheet["prints"] if "fy_actual" in p}
REL = {2009: "SL26", 2010: "SL35", 2011: "SL51", 2012: "SL57", 2013: "SL57", 2014: "SL64", 2015: "SL72", 2016: "SL79"}
RESTATED = {2011: fya[2012]["restates"]["2011"], 2012: fya[2013]["restates"]["2012"]}
IRAN = {2009: (2.61, 2.50), 2010: (3.38, 3.21), 2011: (3.47, 3.32)}      # with charges: beside the company's own figure, and without the operations in Iran
ADJ = "before charges and credits, as the company published it"
for sid, c in K.items():
    y, v0 = c["year"], sheet["history_vintages"][-1]
    five = [y - i for i in range(5)]
    SO = r"^Item 6\. (?:\| )?Selected Financial Data\.$"
    rv = dict(zip(five, row(sid, "Revenue", 5, SO)))
    ge = dict(zip(five, row(sid, r"(?i)Diluted earnings (?:\(loss\) )?per share from continuing operations", 5, SO)))
    shr = dict(zip(five[:3], row(sid, "Assuming dilution", 3, r"(?i)CONSOLIDATED STATEMENT OF INCOME(?: \(LOSS\))?$")))
    de, ds, eps, rev, sh = {}, {}, {}, {}, {}
    for x in range(y - 9, y + 1):
        s = str(x)
        de[s] = dict(v0["eps_detail"][s]) if s in v0["eps_detail"] else {}
        rev[s] = r4(rv[x] / 1000) if x in rv else v0["revenue_usd_b"][s]
        ds[s] = {"printed_m": shr[x], "source": sid, "times": 1} if x in shr else v0["shares_detail"][s]
        sh[s] = ds[s]["printed_m"] * ds[s]["times"]
        if x in REL and x in ge:                     # the latest release that publishes the year before charges and credits
            a = RESTATED.get(x, fya[x])
            de[s] = {"printed": a["eps_normalized"], "source": REL[x], "divided_by": 1, "gaap": ge[x], "gaap_source": sid, "basis": ADJ}
            # 2009-2011: no filing publishes them before charges without the operations in Iran, so the only published figure stands
            assert abs(a["eps_gaap"] - ge[x]) < 0.0051 or IRAN.get(x) == (a["eps_gaap"], ge[x]), (x, y, a["eps_gaap"], ge[x])
        eps[s] = r4(de[s]["printed"] / de[s]["divided_by"])
    a = fya[y]
    assert abs(rev[str(y)] - a["revenue_usd_b"]) < 0.0011 and eps[str(y)] == a["eps_normalized"] and sh[str(y)] == a["diluted_shares_m"], (sid, "the release and the 10-K")
    grp = []
    for n, x, g in a["groups"]:
        need(sid, next(z for z in allrows(sid, n, 2) if z[2][0] == x)[1])
        grp.append([n, x, g])
    q = [need(sid, s) for s in (c["lead"], c["down"], DEMAND + c["by"], COMP, US.format(c["abroad"], y), GHG)]
    need(sid, c["sells"])
    why = ("CYCLICAL, on the 10-K's own words: '" + q[1].rstrip(".") + "'; '" + q[2].rstrip(".") + "'. The business: '" + q[0].rstrip(".") + "'; '" + q[3] + "'; '" + q[4]
           + "'. On greenhouse gas rules: '" + q[5] + "'")
    srcs = [sid] + sorted({x["source"] for x in list(de.values()) + list(ds.values())} | {x["gaap_source"] for x in de.values()} | {c["rel"]}, key=lambda s: int(s[2:]), reverse=True)
    ir = [x for x in IRAN if str(x) in eps]
    lst = lambda t: ", ".join(t[:-1]) + (" and " if len(t) > 1 else "") + t[-1]
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": list(dict.fromkeys(srcs)), "fy_label": f"FY{y % 100:02d}", "company": "Schlumberger Limited", "exchange": "NYSE", "symbol": "SLB",
           "business_line": c["line"], "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
           "normalization": (f"diluted EPS from continuing operations: before charges and credits as the company published it for {y - 9}-{y}"
                             + ("; figures printed before the 2-for-1 split of 2006-04-10 are halved" if any(de[k]["divided_by"] == 2 for k in de) else "")
                             + (f"; {lst([str(x) for x in ir])} {'are the company figures' if len(ir) > 1 else 'is the company figure'} with the operations in Iran ({lst([f'${IRAN[x][0]:.2f}' for x in ir])} with charges and credits, "
                                f"against {lst([f'${IRAN[x][1]:.2f}' for x in ir])} in the latest 10-K with {'them' if len(ir) > 1 else 'it'})" if ir else "")),
           "pe_window_start": None, "one_off_test": {}, "prev_fy_sales_growth": pct(rv[y - 1], rv[y]), "prev_fy_pretax_margin": a["pretax_margin"],
           "prev_fy_pretax_margin_note": a["pretax_margin_note"], "tax_rate": a["tax_rate"], "tax_note": f"{a['tax_note']} ({c['rel']})", "groups": grp,
           "groups_basis": re.sub(r"\(.*\)$", f"({sid})", a["groups_basis"]), "why": why}
    name = f"the {SRC[sid][2].replace(' Form', '')}"
    for w in (r"(?i)\bclouds?\b", r"(?i)e-commerce", r"(?i)\bstreaming\b"):
        assert not re.search(w, TXT[load(sid)]), (sid, w)
    vin["theme_reads"] = {"CLOUD": f"does not apply: {name} does not contain the word 'cloud', and Schlumberger sells none of the products in that scope",
                          "ECOMMERCE": f"does not apply: {name} does not contain the word 'e-commerce', and Schlumberger has no retail or distribution business"}
    if y >= 2014:                                    # STREAMING goes live on 2015-08-04, ENERGY_TRANSITION on 2015-12-12 (out of scope: the BKR reading)
        vin["theme_reads"].update({
            "STREAMING": f"does not apply: {name} does not contain the word 'streaming', and Schlumberger has no television business",
            "ENERGY_TRANSITION": f"does not apply: Schlumberger supplies '{c['sells']}' to the owners of those reserves; {name} names greenhouse gas rules as a risk to its customers' demand, in the words quoted above"})
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the 10-Ks' quarterly highs and lows against Yahoo's ──
Q_ = {"First": ("01-01", "03-31"), "Second": ("04-01", "06-30"), "Third": ("07-01", "09-30"), "Fourth": ("10-01", "12-31")}
pc, off_ = 0, []
for sid, years in (("SL65", (2014, 2013)), ("SL80", (2016, 2015))):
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
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
