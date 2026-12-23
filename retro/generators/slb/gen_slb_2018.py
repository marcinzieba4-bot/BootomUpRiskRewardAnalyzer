#!/usr/bin/env python3
"""
Extend retro/facts/SLB.json (Schlumberger Limited, NYSE: SLB, CIK 87347) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "SLB 2018-2021"). The readers (row(), need(), num(), prices()) are gen_slb.py's own, taken from its source.

    python3 retro/tools/edgar.py index 87347 DIR
    python3 retro/tools/edgar.py fetch 87347 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/slb/gen_slb_2018.py DIR       # -> retro/facts/SLB.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_slb_2014.py writes. To rebuild
from nothing, run gen_slb.py, gen_slb_2010.py, gen_slb_2014.py, then this file. Every figure is read from its own row by label. Asserted: in each
reconciliation reported income plus the listed items is income before charges, and the reported side is the statement's; the charges and gains named
in a print's note add to that difference; each year-ago quarter equals that quarter's own release; the groups and the areas add to revenue and to the
pretax operating income the release states; the quarters add to the year; each full year agrees between the release and the 10-K; the FY2017 10-K's
price table (the last one printed) equals Yahoo's. Only filings dated to 2021-12-31 are read.

Segments. Oilfield Services is the sum of the groups the release reports: the four product groups to the Q3 2020 release, the four Divisions from the
Q4 2020 one. Both add to revenue and to one pretax segment operating income, so the signals keep their meaning. Year-ago sides are each release's own.
The Q1 2018 release misprints its EPS excluding charges ("8.38"); the quarter had no charges, so its $0.38 is the statement's.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_slb.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_slb.py (constants)", "exec"))
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "b0a54248316dcb3c33218bb30b66c2e1f1ca764fdd46151a23b2e1e12d30d875"

R1 = "results (8-K, exhibit 99)"
SRC = {
    "SL84": ("0001193125-18-013992", "eightk", f"Q4 and full-year 2017 {R1}", "the Q4 2017 print and the 2017 figures"),
    "SL85": ("0001564590-18-000821", "tenk", "FY2017 Form 10-K", "the FY2017 history vintage: 2013-2017; the business and risk sentences"),
    "SL86": ("0001193125-18-123640", "eightk", f"Q1 2018 {R1}", "the Q1 2018 print"),
    "SL87": ("0001193125-18-221884", "eightk", f"Q2 2018 {R1}", "the Q2 2018 print"),
    "SL88": ("0001193125-18-302405", "eightk", f"Q3 2018 {R1}", "the Q3 2018 print"),
    "SL89": ("0001193125-19-012016", "eightk", f"Q4 and full-year 2018 {R1}", "the Q4 2018 print and the 2018 figures"),
    "SL90": ("0001564590-19-000928", "tenk", "FY2018 Form 10-K", "the FY2018 history vintage: 2014-2018; the business and risk sentences"),
    "SL91": ("0001193125-19-109852", "eightk", f"Q1 2019 {R1}", "the Q1 2019 print"),
    "SL92": ("0001193125-19-197186", "eightk", f"Q2 2019 {R1}", "the Q2 2019 print"),
    "SL93": ("0001193125-19-197816", "eightk", "Departure and appointment of the chief executive officer (8-K)", "the change of chief executive, in words"),
    "SL94": ("0001193125-19-237414", "eightk", "Material impairments (8-K)", "the impairment charges expected in the third quarter of 2019, in words"),
    "SL95": ("0001193125-19-269681", "eightk", f"Q3 2019 {R1}", "the Q3 2019 print"),
    "SL96": ("0001193125-20-009501", "eightk", f"Q4 and full-year 2019 {R1}", "the Q4 2019 print and the 2019 figures"),
    "SL97": ("0001564590-20-001578", "tenk", "FY2019 Form 10-K", "the FY2019 history vintage: 2015-2019; the business and risk sentences"),
    "SL98": ("0001193125-20-109899", "eightk", f"Q1 2020 {R1}", "the Q1 2020 print and the $0.125 dividend"),
    "SL99": ("0001193125-20-170138", "eightk", "Costs associated with exit or disposal activities (8-K)", "the reorganization, in words"),
    "SL100": ("0001193125-20-198177", "eightk", f"Q2 2020 {R1}", "the Q2 2020 print"),
    "SL101": ("0001193125-20-236677", "eightk", "Agreement to contribute OneStim to Liberty Oilfield Services (8-K, exhibit 99)", "the terms of the OneStim transaction, in words"),
    "SL102": ("0001193125-20-270684", "eightk", f"Q3 2020 {R1}", "the Q3 2020 print"),
    "SL103": ("0001193125-20-301712", "eightk", "Historical information by the new Divisions (8-K)", "the four Divisions, in words"),
    "SL104": ("0001193125-21-014161", "eightk", f"Q4 and full-year 2020 {R1}", "the Q4 2020 print and the 2020 figures"),
    "SL105": ("0001564590-21-002477", "tenk", "FY2020 Form 10-K", "the FY2020 history vintage: 2016-2020; the business and risk sentences"),
    "SL106": ("0001193125-21-127802", "eightk", f"Q1 2021 {R1}", "the Q1 2021 print"),
    "SL107": ("0001193125-21-222347", "eightk", f"Q2 2021 {R1}", "the Q2 2021 print"),
    "SL108": ("0001193125-21-304697", "eightk", f"Q3 2021 {R1}", "the Q3 2021 print"),
}
_readers = _part("FILE, TXT, ROWS, CHECK", "PX = prices()")
_readers = _readers.replace('"eightk": "EX-99.1__*" if doc == "main"', '"eightk": "8-K__*" if doc == "8k" else "EX-99__*" if doc == "main"')
exec(compile(_readers, "gen_slb.py (readers)", "exec"))
_num = num
num = lambda c: -_num(c.replace(")", "")) if ")" in c and "(" not in c else _num(c)      # '($ | 10)': the sign's cell is split from the number's
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_slb_2014.py's sheet"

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


WHO = r"(?i)(?:Schlumberger (?:(?:income|loss) from continuing operations|net (?:income|loss)(?: \(loss\))?)|Net income attributable to Schlumberger)"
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


def nrows(sid, label, k):
    """The converted rows whose label matches and that hold exactly k numbers: (index, line, numbers)."""
    return [x for x in allrows(sid, label, k) if len([c for c in x[1].split(" | ")[1:] if is_num(norm(c))]) == k]


# ── prints ──
PD = r"^Periods Ended"
REV, SHR = "Revenue", "Average shares outstanding assuming dilution"
PTX = r"(?i)(?:Income|Loss|Income \(loss\)) before taxes ?(?:\(\d ?\))?"
GEPS = r"(?i)Diluted (?:earnings|loss|earnings \(loss\)) per share of Schlumberger ?(?:\(\d ?\))?"
AREAS = ("Latin America", "Europe/CIS/Africa", "Middle East & Asia")
GROUPS = ("Reservoir Characterization", "Drilling", "Production", "Cameron")                      # to the Q3 2020 release
DIVISIONS = ("Digital & Integration", "Reservoir Performance", "Well Construction", "Production Systems")      # from the Q4 2020 release
REST = "Eliminations & other"
EPS_ROW = r"Diluted EPS, excluding charges (?:and|&) credits\*{0,2}"
Q417 = "$3,041M of pretax charges (the exit from seismic acquisition, the write-down of the investment in Venezuela, workforce reductions, a provision on a construction project and other items)"
Q418 = "a $215M pretax gain on the sale of the marine seismic acquisition business and $172M of pretax asset impairments"
Q319 = "$12,692M of pretax charges (impairments of goodwill, intangible assets, North America pressure pumping and other assets)"
Q419 = "$456M of pretax charges (restructuring, workforce reductions, a pension settlement and the repurchase of notes) and a $247M pretax gain on the formation of Sensia"
Q120 = "$8,523M of pretax charges (impairments of goodwill, intangible assets, production investments and North America pressure pumping, severance and other items)"
Q220 = "$3,793M of pretax charges (workforce reductions, impairments of production investments, fixed assets and leases, inventory write-downs and other items) and a $69M pretax gain on a benefit plan curtailment"
Q320 = "$350M of pretax charges (facility exits, workforce reductions and other items)"
MACRO = "From a macro perspective, we expect "
# quarter: source, items in the quarter, items a year before, the outlook sentence's first words
PRINTS = [
    ("Q4 2017", "SL84", "before " + Q417, "Q4 2016 before $675M of pretax charges (a workforce reduction, facility closure costs, merger and integration costs and other items)",
     "So, as we enter the first year of growth in all parts of our global operations since 2014"),
    ("Q1 2018", "SL86", "", "Q1 2017 before $82M of pretax merger and integration costs (Cameron)", "We remain optimistic about the outlook for sustainable activity growth"),
    ("Q2 2018", "SL87", "before $184M of pretax charges (workforce reductions)", "Q2 2017 before $591M of pretax charges (the fair value adjustment of a promissory note and merger and integration costs)",
     "These views underpin the strong confidence we have in our business outlook"),
    ("Q3 2018", "SL88", "", "Q3 2017 before $49M of pretax merger and integration costs (Cameron)", "With the outlook for global economic growth and oil demand remaining solid"),
    ("Q4 2018", "SL89", "before " + Q418, "Q4 2017 before " + Q417, "For Schlumberger, this means that even with the current oil prices, we expect solid, single-digit growth"),
    ("Q1 2019", "SL91", "", "", MACRO + "the oil market sentiments to steadily improve"),
    ("Q2 2019", "SL92", "", "Q2 2018 before $184M of pretax charges (workforce reductions)", MACRO + "oil market sentiments to remain balanced"),
    ("Q3 2019", "SL95", "before " + Q319, "", "Market uncertainty, however, is weighing on future oil demand outlook"),
    ("Q4 2019", "SL96", "before " + Q419, "Q4 2018 before " + Q418, "Based on this, we expect 2020 E&P capex spending growth rate in the international markets"),
    ("Q1 2020", "SL98", "before " + Q120, "", "At this time, customer feedback and our analysis indicate global capex spend is expected to decline"),
    ("Q2 2020", "SL100", "before " + Q220, "", "Absent these risks, we anticipate flat sequential revenue on a global basis"),
    ("Q3 2020", "SL102", "before " + Q320, "Q3 2019 before " + Q319, "Therefore, in this flattening near-term activity outlook"),
    ("Q4 2020", "SL104", "before a $104M pretax gain on the sale of OneStim, a $39M pretax gain on marketable securities and $62M of other pretax charges", "Q4 2019 before " + Q419,
     "In North America, spending and activity momentum will continue in the first half of 2021"),
    ("Q1 2021", "SL106", "", "Q1 2020 before " + Q120, "Consequently, we are increasingly confident that our international revenue will see double-digit growth"),
    ("Q2 2021", "SL107", "", "Q2 2020 before " + Q220, "Consequently, absent any further setback in the recovery"),
    ("Q3 2021", "SL108", "before a $47M pretax gain on marketable securities", "Q3 2020 before " + Q320, "Looking ahead, we anticipate another quarter of growth"),
]
DEAL = {"SL84": "On December 29, 2017, Schlumberger purchased the US hydraulic fracturing and pump-down perforating business from Weatherford",
        "SL88": "On August 22, 2018, Schlumberger and Shearwater GeoServices Holding AS announced",
        "SL89": "On November 15, 2018, Shearwater GeoServices Holding AS completed the purchase",
        "SL91": "On February 19, 2019, Schlumberger and Rockwell Automation announced",
        "SL92": "On May 14, 2019, Schlumberger and Wellbore Integrity Solutions (WIS)",
        "SL95": "On October 2, 2019, Schlumberger and Rockwell Automation announced the closing",
        "SL96": "On October 1, 2019, Schlumberger and Rockwell Automation closed Sensia",
        "SL98": "In January, Schlumberger completed the sale of its 49% interest in the Bandurria Sur Block",
        "SL102": "On August 31, 2020, Schlumberger and Liberty Oilfield Services Inc. (Liberty) signed an agreement",
        "SL104": "On December 31, 2020, Schlumberger closed the contribution to Liberty Oilfield Services Inc. (Liberty) of OneStim",
        "SL106": "Excluding the impact of these divestitures, worldwide first-quarter 2021 revenue",
        "SL107": "Excluding the impact of these divestitures, global second-quarter 2021 revenue",
        "SL108": "Excluding the impact of these divestitures, global third-quarter 2021 revenue"}
amount = lambda s: sum(float(x.replace(",", "")) * (-1 if g else 1) for x, g in re.findall(r"\$([\d,]+)M( pretax gain)?", s))


def deal(sid, start):
    """The sentence that begins with these words; 'Inc.' does not end it."""
    m = re.search(re.escape(start) + r".*?(?<!Inc)\.(?= |$)", TXT[load(sid)])
    assert m, (sid, start)
    return need(sid, m[0])


def areas(sid, revs):
    """The area table whose first and third columns add to the quarter's and the year-ago quarter's revenue: [quarter], [year-ago]."""
    R = [[norm(c) for c in l.split(" | ")] for l in ROWS[load(sid)]]
    for i, r in enumerate(R):
        if r[0].replace(" ", "") == "LatinAmerica" and len([c for c in r[1:] if is_num(c)]) >= 3:
            t = R[i - 1:i + 4]
            if not (re.fullmatch(r"North America\*?", t[0][0]) and [x[0] for x in t[2:]] == ["Europe/CIS/Africa", "Middle East & Asia", "Other"]):
                continue
            v = [[num(c) for c in x[1:] if is_num(c)] for x in t]
            if all(len(x) >= 3 for x in v) and abs(sum(x[0] for x in v) - revs[0]) < 2.01 and abs(sum(x[2] for x in v) - revs[1]) < 2.01:
                for l in ROWS[load(sid)][i - 1:i + 4]:
                    need(sid, l)
                return [x[0] for x in v], [x[2] for x in v]
    raise SystemExit((sid, "no area table adds to revenue"))


by = {p["quarter"]: p for p in sheet["prints"]}
out = []
for qn, sid, now, ago, outlook in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    names = DIVISIONS if pub(sid) > "2021-01-01" else GROUPS
    rev, cg, pt = row(sid, REV, 2, PD), row(sid, r"Cost of revenue ?(?:\(\d\))*", 2, PD), row(sid, PTX, 2, PD)
    e, _, e0 = row(sid, EPS_ROW, 3, r"^Three Months Ended")[:3]
    ge = row(sid, GEPS, 2, PD)
    if qn == "Q1 2018":                              # the table's misprint: the quarter had no charges, so the statement's figure stands
        assert e == 8.38 and ge[0] == 0.38
        need(sid, "EPS was $0.38"), need(sid, "There were no charges or credits during the first quarter of 2018.")
        e = ge[0]
    ptx = [pt[0], pt[1]]
    for i, (note, x) in enumerate(((now, e), (ago, e0))):
        if not note:
            assert ge[i] == x, (qn, i, ge, x, "no charges noted, and the reported EPS differs")
            continue
        b = before(sid, pt[i], x)
        assert b[3] == ge[i], (qn, i, "reported EPS", b, ge)
        assert abs((b[0] - pt[i]) - amount(note)) <= 1.51, (qn, "the note's charges", b[0] - pt[i], amount(note))
        ptx[i] = b[0]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cg[0], "cogs_prior_m": cg[1], "ptx_m": ptx[0], "ptx_prior_m": ptx[1], "pt_gaap_m": pt[0], "pt_gaap_prior_m": pt[1]}
    seg = []
    for n in names + (REST,):                        # this quarter, the quarter before and the year-ago one: revenue and pretax income of each
        i, line, v = nrows(sid, n, 6)[0]
        need(sid, line)
        seg.append(v)
    i0 = i
    ofs, ofi = [sum(v[c] for v in seg) for c in (0, 4)], [sum(v[c] for v in seg) for c in (1, 5)]
    po = next(v for j, line, v in allrows(sid, r"Pretax (?:segment )?operating income", 3) if j > i0)      # the release's own total
    assert abs(po[0] - ofi[0]) < 2.01 and abs(po[2] - ofi[1]) < 2.01, (qn, "pretax operating income", po, ofi)
    assert abs(ofs[0] - rev[0]) < 2.01 and abs(ofs[1] - rev[1]) < 2.01, (qn, "the groups and revenue", ofs, rev)
    a_, a0 = areas(sid, rev)
    na, nap_, inp_ = a_[0], a0[0], ofs[1] - a0[0]
    y = by[f"Q{q} {fy - 1}"]                         # each year-ago quarter is that quarter's own release
    assert abs(y["raw"]["rev_m"] - rev[1]) <= 1.01 and abs(y["raw"]["ptx_m"] - ptx[1]) <= 1.51 and y["eps_q"] == e0, (qn, y["raw"]["ptx_m"], ptx[1], y["eps_q"], e0)
    if abs(y["raw"]["na_m"] - nap_) > 1.01 or abs(y["raw"]["ofs_inc_m"] - ofi[1]) > 2.01:
        print(qn, "year-ago North America or operating income differs from its own release:", y["raw"]["na_m"], nap_, y["raw"]["ofs_inc_m"], ofi[1])
    raw.update({"ofs_m": ofs[0], "ofs_prior_m": ofs[1], "ofs_inc_m": ofi[0], "ofs_inc_prior_m": ofi[1], "na_m": na, "na_prior_m": nap_, "intl_prior_m": round(inp_, 1)})
    nap, intl = whole((na / nap_ - 1) * 100), ((ofs[0] - na) / inp_ - 1) * 100
    areas_note = ", ".join(f"{n} ${x:,.0f}M" for n, x in zip(AREAS, a_[1:]))
    order = (0, 2, 1, 3) if names == GROUPS else range(4)
    seg_note = ", ".join(f"{names[k]} ${seg[k][0]:,.0f}M" for k in order)
    gm = lambda r_, c_: (r_ - c_) / r_ * 100
    qe = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}[q]
    i, ndl, nd = allrows(sid, r"Net Debt ?\(1\)", 1)[0]
    need(sid, ndl)
    cx = [l for l in ROWS[load(sid)] if re.match(r"(?:Capex|Capital investment) \(", l) and re.search(r"\$[\d.]+ (?:to \$[\d.]+ )?billion", l)]
    capex = need(sid, re.match(r".*?\.(?= [A-Z]|$)", norm(cx[0]))[0])
    buy = next((norm(l).lstrip("• |") for l in ROWS[load(sid)] if "Schlumberger repurchased" in l and "shares of its common stock" in l), "")
    buy = need(sid, re.match(r".*?,? for a total purchase price of \$[\d.,]+ (?:million|billion)", buy)[0]) if buy else ""
    d_ = ACCEPTED[sid]
    need(sid, f"{d_:%B} {d_.day}, {d_.year}")
    assert "before the open" in SOURCES[sid]["filed"]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SOURCES[sid]["filed"],
         "raw": raw, "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "na_pct": nap, "intl_pct": whole(intl),
         "gross_margin": round(gm(rev[0], cg[0]), 2), "gross_margin_bp": round((gm(rev[0], cg[0]) - gm(rev[1], cg[1])) * 100 + 0.0, 1),
         "pretax_margin": round(ptx[0] / rev[0] * 100, 2), "pretax_margin_bp": round((ptx[0] / rev[0] - ptx[1] / rev[1]) * 1e4 + 0.0, 1),
         "ofs_margin": round(ofi[0] / ofs[0] * 100, 2), "ofs_margin_bp": round((ofi[0] / ofs[0] - ofi[1] / ofs[1]) * 1e4 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "charges_note": "; ".join(x for x in (now, ago) if x) or "no charges or credits in either quarter",
         "na_quote": "", "areas_note": areas_note, "diluted_shares_m": row(sid, SHR, 1, PD)[0], "net_debt_m": -nd[0], "net_debt_date": f"{qe}, {fy}",
         "capex_quote": capex, "outlook": sentence(sid, outlook), "buyback_quote": buy, "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)",
         "segments_note": seg_note}
    if sid in DEAL:
        p["deal_note"] = deal(sid, DEAL[sid])
    if q == 4:
        y1, y0 = row(sid, REV, 4, PD)[2:]
        gy, eg = row(sid, PTX, 4, PD)[2:], row(sid, GEPS, 4, PD)[2:]
        # the Q4 2020 release has no full-year summary: its reconciliations give both years
        en, ep = row(sid, EPS_ROW, 2, "^Twelve Months Ended") if fy != 2020 else (0.68, 1.47)
        bp, bt, be, br = before(sid, gy[0], en)
        assert (be, br) == (en, eg[0]) and before(sid, gy[1], ep)[2:] == (ep, eg[1]), (qn, be, br, eg)
        ytd = [x for x in list(by.values()) + [p] if x["fy"] == fy]
        assert len(ytd) == 4 and abs(sum(x["raw"]["rev_m"] for x in ytd) - y1) <= 2.01 and abs(sum(x["raw"]["ptx_m"] for x in ytd) - bp) <= 3.01, (qn, "quarters")
        ya = by[f"Q4 {fy - 1}"]["fy_actual"]
        assert ep == ya["eps_normalized"] and abs(y0 / 1000 - ya["revenue_usd_b"]) < 0.0011, (qn, "the year before")
        if names == GROUPS:                          # both years in one table
            full = [next(x for x in nrows(sid, n, 4) if x[0] > i0) for n in names + (REST,)]
        else:                                        # a table for each year, the second and third with six figures to a row
            full = [(t[1][0], t[1][1], [t[1][2][0], t[1][2][1], t[2][2][0], t[2][2][1]]) for t in (nrows(sid, n, 6) for n in names + (REST,))]
            for n in names + (REST,):
                need(sid, nrows(sid, n, 6)[2][1])
        assert abs(sum(v[0] for _, _, v in full) - y1) < 2.01 and abs(sum(v[2] for _, _, v in full) - y0) < 2.01, (qn, "the groups and the year")
        grp = [[n, v[0], pct(v[2], v[0])] for n, (_, _, v) in zip(names, full)]
        for _, line, _ in full:
            need(sid, line)
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en, "eps_gaap": eg[0], "revenue_usd_b": r4(y1 / 1000), "diluted_shares_m": round(row(sid, SHR, 4, PD)[2]),
                          "sales_growth": pct(y0, y1), "pretax_margin": round(bp / y1 * 100, 2),
                          "pretax_margin_note": f"income from continuing operations before taxes, charges and credits, ${bp:,.1f}M on ${y1:,.1f}M of revenue",
                          "tax_rate": r4(bt / bp), "tax_note": f"${bt:,.1f}M on the same income", "groups": grp,
                          "groups_basis": f"FY{fy % 100} revenue by {'Division' if names == DIVISIONS else 'product group'}, $M ({sid})"}
    by[qn] = p
    out.append(p)
sheet["prints"] += out

# ── dividends ──
CUT = "On April 16, 2020, Schlumberger’s Board of Directors approved a quarterly cash dividend of $0.125 per share of outstanding common stock, payable on July 9, 2020 to stockholders of record on June 3, 2020."
sheet["dividends"].append({"published": pub("SL98"), "source": "SL98", "quarterly": 0.125, "quote": need("SL98", CUT), "note": "$0.125 a quarter, approved in April 2020 (it was $0.50)"})
for _, sid, *_ in PRINTS:
    assert re.search(r"approved a quarterly cash dividend of \$0\." + ("50" if pub(sid) < "2020-04-01" else "125") + " per share", TXT[load(sid)]), (sid, "the dividend")
for n in ("First", "Second", "Third", "Fourth"):
    assert row("SL85", n, 3, r"^Quarterly high and low prices")[2] == 0.50, (n, "the declared dividend")

# ── statements between two releases: words, display only ──
for fy, sid, doc, disp, dd in (
        (2019, "SL93", "8-K of 2019-07-19", "Effective August 1, 2019, Olivier Le Peuch, 55, will become the Company’s Chief Executive Officer.", "8k"),
        (2019, "SL94", "8-K of 2019-09-04", "expects that it will, during the third quarter of 2019, record material non-cash impairment charges relating to goodwill, intangible assets and fixed assets", "8k"),
        (2020, "SL99", "8-K of 2020-06-16", "The impact of this reorganization, and other actions Schlumberger has taken, will permanently remove more than $1.5 billion of structural costs on an annual basis.", "8k"),
        (2020, "SL101", "8-K of 2020-09-01", "in exchange for a 37% equity interest in the combined company", "main"),
        (2020, "SL103", "8-K of 2020-11-23", "The new Schlumberger organization consists of four Divisions that combine and integrate our technologies", "8k")):
    need(sid, disp, dd)
    if sid == "SL101":
        disp = deal(sid, "an agreement for the contribution of Schlumberger’s onshore hydraulic fracturing business").split(". ")[0]
    sheet["guides"].append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "display": disp.rstrip(".")})

# ── history vintages: each year from the latest filing that reports it ──
DEMAND = "products and services is substantially dependent on the levels of expenditures by our customers."
LEAD = "Founded in 1926, Schlumberger is the world’s leading provider of technology for reservoir characterization, drilling, production and processing to the oil and gas industry"
COMP = "Technological innovation, quality of service and price differentiation are the principal methods of competition"
GHG = "may significantly curtail demand for and production of fossil fuels such as oil and gas in areas of the world where our customers operate"
US = "Our non-United States operations accounted for approximately {}% of our consolidated revenue in {}"
FOUR = "Reservoir Characterization, Drilling, Production and Cameron"
TECH = "technology for reservoir characterization, drilling, production and processing"
OLD = dict(line=FOUR, lead=LEAD, comp=COMP, ghg=GHG, us=US, sells=TECH, demand="Demand for our " + DEMAND, ev="")
K = {"SL85": dict(OLD, year=2017, rel="SL84", abroad=74, demand="Demand for the majority of our " + DEMAND, down="The oil and gas industry downturn has resulted in reduced demand for oilfield services"),
     "SL90": dict(OLD, year=2018, rel="SL89", abroad=69, down="The oil and gas industry has historically experienced periodic downturns, which have been characterized by diminished demand for our products and services"),
     "SL97": dict(OLD, year=2019, rel="SL96", abroad=72, ev="increased demand for (and availability of) alternative fuels and electric vehicles",
                  down="The oil and gas industry has historically experienced downturns, which have been characterized by diminished demand for our products and services and downward pressure on the prices that we are able to charge."),
     "SL105": dict(year=2020, rel="SL104", abroad=81, line="Digital & Integration, Reservoir Performance, Well Construction and Production Systems", down="The oil and gas industry has historically been extremely cyclical.",
                   demand="Demand for our " + DEMAND, comp="The principal methods of competition within the energy services industry are technological innovation, quality of service and price differentiation",
                   lead="Schlumberger is a technology company that partners with customers to access energy by providing leading digital solutions and deploying innovative technologies to enable performance and sustainability for the global energy industry.",
                   ghg="may significantly curtail demand for and production of oil and gas in areas of the world where our customers operate", us="Our non-US operations accounted for approximately {}% of our consolidated revenue in {}",
                   sells="technology that unlocks access to energy", ev="increased demand for (and availability of) alternative energy sources and electric vehicles")}
fya = {p["fy"]: p["fy_actual"] for p in sheet["prints"] if "fy_actual" in p}
REL = {2013: "SL57", 2014: "SL64", 2015: "SL72", 2016: "SL79", 2017: "SL84", 2018: "SL89", 2019: "SL96", 2020: "SL104"}
IRAN = {2009: (2.61, 2.50), 2010: (3.38, 3.21), 2011: (3.47, 3.32)}      # with charges: beside the company's own figure, and without the operations in Iran
ADJ = "before charges and credits, as the company published it"
for sid, c in K.items():
    y, v0 = c["year"], sheet["history_vintages"][-1]
    five = [y - i for i in range(5)]
    SO = r"^Item 6\. Selected Financial Data\.$"
    rv = dict(zip(five, row(sid, "Revenue", 5, SO)))
    ge = dict(zip(five, row(sid, r"(?i)Diluted earnings (?:\(loss\) )?per share (?:from continuing operations|of Schlumberger)", 5, SO)))
    shr = dict(zip(five[:3], row(sid, "Assuming dilution", 3, r"(?i)CONSOLIDATED STATEMENT OF INCOME(?: \(LOSS\))?$")))
    de, ds, eps, rev, sh = {}, {}, {}, {}, {}
    for x in range(y - 9, y + 1):
        s = str(x)
        de[s] = dict(v0["eps_detail"][s]) if s in v0["eps_detail"] else {}
        rev[s] = r4(rv[x] / 1000) if x in rv else v0["revenue_usd_b"][s]
        ds[s] = {"printed_m": shr[x], "source": sid, "times": 1} if x in shr else v0["shares_detail"][s]
        sh[s] = ds[s]["printed_m"] * ds[s]["times"]
        if x in REL and x in ge:                     # the latest release that publishes the year before charges and credits
            a = fya[x]
            de[s] = {"printed": a["eps_normalized"], "source": REL[x], "divided_by": 1, "gaap": ge[x], "gaap_source": sid, "basis": ADJ}
            assert abs(a["eps_gaap"] - ge[x]) < 0.0051, (x, y, a["eps_gaap"], ge[x])
        eps[s] = r4(de[s]["printed"] / de[s]["divided_by"])
    a = fya[y]
    assert abs(rev[str(y)] - a["revenue_usd_b"]) < 0.0011 and eps[str(y)] == a["eps_normalized"] and sh[str(y)] == a["diluted_shares_m"], (sid, "the release and the 10-K")
    grp = []
    for n, x, g in a["groups"]:
        need(sid, next(z for z in allrows(sid, n, 2) if z[2][0] == x)[1])
        grp.append([n, x, g])
    q = [need(sid, s) for s in (c["lead"], c["down"], c["demand"], c["comp"], c["us"].format(c["abroad"], y), c["ghg"])]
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
    for w in (r"(?i)\bclouds?\b", r"(?i)e-commerce", r"(?i)\bstreaming\b", r"(?i)crypto|blockchain|digital currenc") + (() if c["ev"] else (r"(?i)electric vehicle|\bEVs?\b",)):
        assert not re.search(w, TXT[load(sid)]), (sid, w)
    vin["theme_reads"] = {"CLOUD": f"does not apply: {name} does not contain the word 'cloud', and Schlumberger sells none of the products in that scope",
                          "ECOMMERCE": f"does not apply: {name} does not contain the word 'e-commerce', and Schlumberger has no retail or distribution business"}
    vin["theme_reads"].update({
        "STREAMING": f"does not apply: {name} does not contain the word 'streaming', and Schlumberger has no television business",
        "ENERGY_TRANSITION": f"does not apply: Schlumberger supplies '{c['sells']}' to the owners of those reserves; {name} names greenhouse gas rules as a risk to its customers' demand, in the words quoted above"})
    if y == 2020:                                    # the first 10-K with a view of its own business in the transition (the reading stays: no reserves, no refining)
        vin["theme_reads"]["ENERGY_TRANSITION"] += ", and says '" + need(sid, "Schlumberger recognizes that its future will expand beyond oil and gas with the energy transition") + "'"
    if y >= 2018:                                    # EV goes live on 2020-01-01, when the FY2018 10-K is the current one, and CRYPTO on 2020-10-21
        vin["theme_reads"]["EV"] = (f"does not apply: {name} " + (f"lists '{need(sid, c['ev'])}' among the factors of oil and gas demand" if c["ev"] else "does not name electric vehicles")
                                    + ", and Schlumberger makes no powertrains or auto parts and sells no fuel")
    if y >= 2019:
        vin["theme_reads"]["CRYPTO"] = f"does not apply: {name} does not name crypto-assets, and Schlumberger has no payments or banking business"
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the FY2017 10-K's quarterly highs and lows against Yahoo's ──
Q_ = {"First": ("01-01", "03-31"), "Second": ("04-01", "06-30"), "Third": ("07-01", "09-30"), "Fourth": ("10-01", "12-31")}
pc, off_ = 0, []
for sid, years in (("SL85", (2017, 2016)),):
    for i_, y in enumerate(years):
        for qn, (a, b) in Q_.items():
            v = row(sid, qn, 3, r"^Quarterly high and low prices", skip=i_)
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
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
