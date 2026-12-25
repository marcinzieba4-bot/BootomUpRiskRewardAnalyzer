#!/usr/bin/env python3
"""
Extend retro/facts/DIS.json (The Walt Disney Company, NYSE: DIS, CIK 1001039) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "DIS 2014-2017"). The readers (sec(), row(), need(), seg_table(), prices()) are gen_dis.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1001039 DIR
    python3 retro/tools/edgar.py fetch 1001039 DIR --from 2013-10-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/dis/gen_dis_2014.py DIR       # -> retro/facts/DIS.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_dis_2010.py writes. To rebuild from
nothing, run gen_dis.py, gen_dis_2010.py, then this file. Every figure is read from its own row by label. Asserted: the segments add to revenue and
to segment operating income; each year-ago quarter (revenue, Media Networks, Parks and Resorts, segment income, corporate costs, EPS) equals that
quarter's own release; the quarters add to the year; each full year agrees between the release and the 10-K; the EPS without items of a year is the
same in every release that prints it; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2017-12-31 are read.

The sentence quoted from each release is the last sentence of the chief executive's quotation, and the sentence on subscribers is the first one that
holds "decline in subscribers"; the generator takes both, so neither is picked by hand (display only).
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_dis.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_dis.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "1e3097b36cd5f22240a83c2681e6fb28df733d287dba123fa2a49fcbf5f55173"
EX, K10, Q10 = "EX-99.1__*.rows.txt", "10-K__*.rows.txt", "10-Q__*.rows.txt"
Q8 = "results (8-K)"
SRC = {
    "DI53": ("0001001039-14-000081", "eightk", EX, f"Q1 fiscal 2014 {Q8}", "the Q1 fiscal 2014 print"),
    "DI54": ("0001001039-14-000082", "tenq", Q10, "Q1 fiscal 2014 Form 10-Q", "the $0.86 dividend for fiscal 2013"),
    "DI55": ("0001001039-14-000153", "eightk", EX, f"Q2 fiscal 2014 {Q8}", "the Q2 fiscal 2014 print"),
    "DI56": ("0001001039-14-000192", "eightk", EX, f"Q3 fiscal 2014 {Q8}", "the Q3 fiscal 2014 print"),
    "DI57": ("0001001039-14-000221", "eightk", EX, f"Q4 and full-year fiscal 2014 {Q8}", "the Q4 fiscal 2014 print and the fiscal 2014 figures"),
    "DI58": ("0001001039-14-000228", "tenk", K10, "FY2014 Form 10-K", "the FY2014 history vintage: 2010-2014; the business sentences"),
    "DI59": ("0001001039-15-000058", "eightk", EX, f"Q1 fiscal 2015 {Q8}", "the Q1 fiscal 2015 print"),
    "DI60": ("0001001039-15-000060", "tenq", Q10, "Q1 fiscal 2015 Form 10-Q", "the $1.15 dividend for fiscal 2014"),
    "DI61": ("0001001039-15-000131", "eightk", EX, f"Q2 fiscal 2015 {Q8}", "the Q2 fiscal 2015 print"),
    "DI62": ("0001001039-15-000204", "eightk", EX, f"Q3 fiscal 2015 {Q8}", "the Q3 fiscal 2015 print"),
    "DI63": ("0001001039-15-000206", "tenq", Q10, "Q3 fiscal 2015 Form 10-Q", "the $0.66 dividend for the first six months of fiscal 2015, the first of two a year"),
    "DI64": ("0001001039-15-000245", "eightk", EX, f"Q4 and full-year fiscal 2015 {Q8}", "the Q4 fiscal 2015 print and the fiscal 2015 figures"),
    "DI65": ("0001001039-15-000255", "tenk", K10, "FY2015 Form 10-K", "the FY2015 history vintage: 2011-2015; the business sentences"),
    "DI66": ("0001001039-16-000360", "eightk", EX, f"Q1 fiscal 2016 {Q8}", "the Q1 fiscal 2016 print"),
    "DI67": ("0001001039-16-000362", "tenq", Q10, "Q1 fiscal 2016 Form 10-Q", "the $0.71 dividend for the second half of fiscal 2015"),
    "DI68": ("0001001039-16-000417", "eightk", EX, f"Q2 fiscal 2016 {Q8}", "the Q2 fiscal 2016 print"),
    "DI69": ("0001001039-16-000466", "eightk", EX, f"Q3 fiscal 2016 {Q8}", "the Q3 fiscal 2016 print"),
    "DI70": ("0001001039-16-000468", "tenq", Q10, "Q3 fiscal 2016 Form 10-Q", "the $0.71 dividend for the first half of fiscal 2016"),
    "DI71": ("0001001039-16-000495", "eightk", EX, f"Q4 and full-year fiscal 2016 {Q8}", "the Q4 fiscal 2016 print and the fiscal 2016 figures"),
    "DI72": ("0001001039-16-000516", "tenk", K10, "FY2016 Form 10-K", "the FY2016 history vintage: 2012-2016; the business sentences"),
    "DI73": ("0001001039-17-000045", "eightk", EX, f"Q1 fiscal 2017 {Q8}", "the Q1 fiscal 2017 print"),
    "DI74": ("0001001039-17-000046", "tenq", Q10, "Q1 fiscal 2017 Form 10-Q", "the $0.78 dividend for the second half of fiscal 2016"),
    "DI75": ("0001001039-17-000090", "eightk", EX, f"Q2 fiscal 2017 {Q8}", "the Q2 fiscal 2017 print"),
    "DI76": ("0001001039-17-000140", "eightk", EX, f"Q3 fiscal 2017 {Q8}", "the Q3 fiscal 2017 print"),
    "DI77": ("0001001039-17-000141", "tenq", Q10, "Q3 fiscal 2017 Form 10-Q", "the $0.78 dividend for the first half of fiscal 2017"),
    "DI78": ("0001001039-17-000192", "eightk", EX, f"Q4 and full-year fiscal 2017 {Q8}", "the Q4 fiscal 2017 print and the fiscal 2017 figures"),
    "DI79": ("0001001039-17-000198", "tenk", K10, "FY2017 Form 10-K", "the FY2017 history vintage: 2013-2017; the business sentences"),
}
CITED = list(SRC)
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_dis.py (readers)", "exec"))


def cells(line):
    """gen_dis.py's reader, for tables that also print a negative change as '(4 | ) %'."""
    r = [norm(c) for c in line.split(" | ")]
    return r[0], [num(c) for i, c in enumerate(r[1:], 1) if is_num(c) and not (i + 1 < len(r) and re.match(r"\) ?%", r[i + 1]))]


exec(compile(_part("def seg_table(", "# rule T: annual changes"), "gen_dis.py (segment reader)", "exec"))
CPIM = "Consumer Products & Interactive Media"      # one segment from fiscal 2016
NAMES = lambda fy: ["Media Networks", "Parks and Resorts", "Studio Entertainment"] + (["Consumer Products", "Interactive"] if fy < 2016 else [CPIM])
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_dis_2010.py's sheet"
BASE_PRINTS = {p["quarter"]: p for p in sheet["prints"]}

for sid in CITED:
    acc, _, _, title, supports = SRC[sid]
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day, how = min(d for d in DAYS if d > day), how + ", after the close: counted from the next trading day"
    else:                                        # the Q2 fiscal 2015 release alone
        assert sid == "DI61" and (t.hour, t.minute) < (9, 30) and day in PX, (sid, how)
        how += ", before the open"
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"The Walt Disney Company, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1001039/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in CITED] == sorted(pub(s) for s in CITED)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
FYL = lambda y: f"FY{y % 100:02d}"
usd_m = lambda v: f"$({-v:,.0f}M)" if v < 0 else f"${v:,.0f}M"

# ── prints: quarter, source, period end, the items, and the words that carry them ──
PRINTS = [
    ("Q1 FY14", "DI53", "December 28, 2013", "EPS excludes $0.01 of restructuring and impairment charges; the year-ago quarter's $0.02 of items is out",
     ["Certain items affecting comparability had a $0.01 and $0.02 net adverse impact on the current and prior-year quarters, respectively."]),
    ("Q2 FY14", "DI55", "March 29, 2014", "EPS excludes a currency loss in Venezuela and restructuring and impairment charges less a gain on a property and a contract settlement, $0.03 net; the year-ago quarter's $0.04 benefit is out",
     ["Certain items affecting comparability had a $0.03 net adverse impact on EPS for the current quarter and included a $143 million foreign currency exchange loss in Venezuela, $48 million of restructuring and impairment charges, a $77 million gain on the sale of a property and income of $29 million representing a portion of a settlement of an affiliate contract dispute."]),
    ("Q3 FY14", "DI56", "June 28, 2014", "EPS excluding certain items equals EPS as reported; the year-ago quarter's $0.02 of restructuring and impairment charges is out",
     ["Restructuring and impairment charges (1) | — | 0.02 |"]),
    ("Q4 FY14", "DI57", "September 27, 2014", "EPS excludes $0.03 of restructuring and impairment charges, driven by the impairment of radio licenses",
     ["driven by impairment of radio FCC licenses for the quarter"]),
    ("Q1 FY15", "DI59", "December 27, 2014", "EPS excluding certain items equals EPS as reported; the year-ago quarter's $0.01 of charges is out",
     ["Restructuring and impairment charges (1) | — | 0.01 |"]),
    ("Q2 FY15", "DI61", "March 28, 2015", "EPS excluding certain items equals EPS as reported; the year-ago quarter's $0.03 of items is out",
     ["Restructuring and impairment charges(1) | — | 0.02 |", "Other expense, net(2) | — | 0.01 |"]),
    ("Q3 FY15", "DI62", "June 27, 2015", "EPS excluding certain items equals EPS as reported in both quarters", []),
    ("Q4 FY15", "DI64", "October 3, 2015", "EPS excludes a $0.24 write-off of a deferred tax asset on the recapitalization of Disneyland Paris and $0.02 of restructuring and impairment charges; the quarter has one week more than the year-ago one",
     ["Deferred tax asset write-off due to the Disneyland Paris recapitalization(1) | 0.24 |", "Restructuring and impairment charges(2) | 0.02 |",
      "Fiscal 2015 results for the full year and fourth quarter include the benefit from one additional week of operations compared to the prior-year and prior-year fourth quarter due to our fiscal period end."]),
    ("Q1 FY16", "DI66", "January 2, 2016", "EPS excludes a $0.13 gain at A&E Television Networks on an interest in Vice and $0.03 of restructuring and impairment charges",
     ["Vice Gain | (0.13) |", "Restructuring and impairment charges(1) | 0.03 |"]),
    ("Q2 FY16", "DI68", "April 2, 2016", "EPS excludes a $0.06 charge for ending the self-published console games business",
     ["Items affecting comparability during the quarter ended April 2, 2016 included a $147 million charge in connection with the discontinuation of our self-published console games business", "Infinity Charge | 0.06 |"]),
    ("Q3 FY16", "DI69", "July 2, 2016", "EPS excludes $0.03 of restructuring and impairment charges, on ending certain international film production operations",
     ["restructuring and impairment charges ($44 million) in connection with shutting down certain international film production operations", "Restructuring and impairment charges (4) | 44 | (2) | 42 | 0.03"]),
    ("Q4 FY16", "DI71", "October 1, 2016", "EPS excludes restructuring and impairment charges and a favorable adjustment to the games charge, which net to nothing; the year-ago quarter's $0.25 of items is out, and that quarter had one week more",
     ["results for the fourth quarter and full year of fiscal 2015 include the benefit from one additional week of operations (Fiscal Period Impact) compared to the current-year periods", "Infinity Charge | (18) | 7 | (11) | (0.01)", "Restructuring and impairment charges | 31 | (11) | 20 | 0.01"]),
    ("Q1 FY17", "DI73", "December 31, 2016", "EPS excluding certain items equals EPS as reported; the year-ago quarter's $0.13 gain and $0.03 of charges are out",
     ["The decrease was driven by a $0.13 per share gain in the prior year related to the Company’s investment in A+E Television Networks."]),
    ("Q2 FY17", "DI75", "April 1, 2017", "EPS excluding certain items equals EPS as reported; the year-ago quarter's $0.06 games charge is out", ["Infinity Charge | 147 | (53) | 94 | 0.06"]),
    ("Q3 FY17", "DI76", "July 1, 2017", "EPS excludes a $0.07 charge for the settlement of litigation; the year-ago quarter's $0.03 of charges is out",
     ["incurred in connection with the settlement of litigation ($177 million)", "Other expense | 177 | (65) | 112 | 0.07"]),
    ("Q4 FY17", "DI78", "September 30, 2017", "EPS excludes a $0.10 gain on taking control of BAMTech, a streaming technology company, less $0.04 of restructuring and impairment charges",
     ["Gain related to the acquisition of BAMTech | (255) | 93 | (162) | (0.10)", "Restructuring and impairment charges | 98 | (31) | 67 | 0.04"])]
SPAN = {1: "the quarter", 2: "the first six months", 3: "the first nine months", 4: "the year"}
NI = r"Net income attributable to The Walt Disney Company \(Disney\)"
NOTE = r"(?: ?\(\d\))*"
X = rf"(?:Diluted )?EPS excluding certain items(?: affecting comparability)?{NOTE}"
BLOCKS = {"DI69": (4.61, 3.95, 1.45, "Excluding certain items affecting comparability(1), EPS for the quarter increased 12% to $1.62 from $1.45 in the prior-year quarter.")}      # no row holds both columns


def ex_items(sid, w):
    """The company's EPS without its items: quarter, year-ago quarter, then (from the second quarter) the year to date and the year before."""
    if sid in BLOCKS:
        ytd, ytd0, ago, words = BLOCKS[sid]
        need(sid, words)
        need(sid, f"Excluding certain items affecting comparability(1), EPS for the nine months increased to ${ytd} from ${ytd0} in the prior-year period.")
        return [cells(need(sid, "Excluding certain items affecting comparability | 4,227 | (1,473) | 2,754 | 1.62"))[1][3], ago, ytd, ytd0]
    return row((sid, 0, len(ROWS[sid])), X, w)


def last_sentence(sid):
    """The last sentence of the chief executive's quotation, as printed, its closing quotation mark left out."""
    p = next(norm(l) for l in ROWS[sid] if "said Robert A. Iger" in l)
    q = re.findall(r"[“\"]([^“”\"]+)[”\"]", p)
    s = re.split(r"(?<=[a-z][.!]) (?=[A-Z])", q[-1].strip())[-1]
    assert len(q) == 2 and len(s) > 60, (sid, q)
    return need(sid, s)


RESTATED_EPS, out, by = {}, [], dict(BASE_PRINTS)
for qn, sid, end, items, quotes in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    load(sid)
    need(sid, end)
    w = 2 if q == 1 else 4
    s = sec(sid, "^SEGMENT RESULTS$")[1]
    hd = next(norm(l) for l in ROWS[sid][s:] if re.match(r"(Year|Quarter) Ended", norm(l)))
    assert hd == {1: "Quarter Ended", 2: "Quarter Ended | Six Months Ended", 3: "Quarter Ended | Nine Months Ended", 4: "Quarter Ended | Year Ended"}[q], (sid, hd)      # the quarter first, always
    names = NAMES(fy)
    a = next(j for j in range(s, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Media Networks |"))
    o = next(j for j in range(a, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Segment operating income"))
    rv, op = seg_table(sid, a, o, names, w), seg_table(sid, o + 1, o + 2 + len(names), names, w)
    rec = sec(sid, r"^Aggregate segment operating income ?[–—]")
    so, co = row(rec, "Segment operating income", w), row(rec, "Corporate and unallocated shared expenses", w)
    hl = sec(sid, "^Revenues \\|")
    tr = row(hl, "Revenues", w)
    assert all(sum(v[j] for v in rv.values()) == tr[j] and sum(v[j] for v in op.values()) == so[j] for j in range(w)), (sid, "segments")
    raw = {"rev_m": tr[0], "rev_prior_m": tr[1], "media_m": rv["Media Networks"][0], "media_prior_m": rv["Media Networks"][1], "parks_m": rv["Parks and Resorts"][0], "parks_prior_m": rv["Parks and Resorts"][1],
           "seg_m": so[0], "seg_prior_m": so[1], "corp_m": -co[0], "corp_prior_m": -co[1]}
    ye, xv = row(hl, rf"Diluted EPS{NOTE}", w), ex_items(sid, w)
    ge, e = ye[:2], xv[:2]
    sh = row(sec(sid, r"(?i)^(Weighted average|Average) number of common", -1), "Diluted", w)
    m = lambda x, r: x / r * 100
    S0, S1 = m(raw["seg_m"], raw["rev_m"]), m(raw["seg_prior_m"], raw["rev_prior_m"])
    O0, O1 = m(raw["seg_m"] - raw["corp_m"], raw["rev_m"]), m(raw["seg_prior_m"] - raw["corp_prior_m"], raw["rev_prior_m"])
    bs = sec(sid, r"(?i)^(CONDENSED )?CONSOLIDATED BALANCE SHEETS")
    nb = row(bs, "Current portion of borrowings", 2)[0] + row(bs, "Borrowings", 2)[0] - row(bs, "Cash and cash equivalents", 2)[0]
    assert not any(norm(l).startswith("Total borrowings and net borrowings are detailed below") for l in ROWS[sid]), sid
    cx = row(sec(sid, "^Cash provided by"), r"Investments in parks, resorts and ?other property", 2)
    rp = row(sec(sid, r"^Repurchases of common stock \|"), "Repurchases of common stock", 2)
    for k in quotes:
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"]), "media_pct": pct(raw["media_prior_m"], raw["media_m"]), "parks_pct": pct(raw["parks_prior_m"], raw["parks_m"]),
         "seg_margin": round(S0, 2), "seg_margin_bp": round((S0 - S1) * 100 + 0.0, 1), "op_margin": round(O0, 2), "op_margin_bp": round((O0 - O1) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "segments_note": "; ".join(f"{n} revenue {pct(rv[n][1], rv[n][0]):+.1f}%, operating income {usd_m(op[n][0])} vs {usd_m(op[n][1])}" for n in names),
         "diluted_shares_m": sh[0], "net_debt_m": nb, "net_debt_date": end, "net_debt_basis": "borrowings less cash and cash equivalents on the release's balance sheet",
         "capex_note": f"${abs(cx[0]):,.0f}M in {SPAN[q]} against ${abs(cx[1]):,.0f}M a year earlier",
         "outlook": last_sentence(sid), "buyback_quote": "", "next_print": f"Q{q % 4 + 1} {FYL(fy + (q == 4))} results (the next quarterly release)",
         "buyback_note": f"${abs(rp[0]):,.0f}M of common stock repurchased in {SPAN[q]} against ${abs(rp[1]):,.0f}M a year earlier"}
    if (fy, q) >= (2015, 3):                     # every release from STREAMING's live date on
        p["subscribers_quote"] = need(sid, re.search(r"[^.|]*decline in subscribers[^.]*\.", TXT[sid])[0].strip())
    ago = by[f"Q{q} {FYL(fy - 1)}"]              # each year-ago quarter is that quarter's own release
    for k in ("rev", "media", "parks", "seg", "corp"):
        assert ago["raw"][k + "_m"] == raw[k + "_prior_m"], (qn, k, ago["raw"][k + "_m"], raw[k + "_prior_m"])
    assert ago["eps_gaap"] == ge[1] and ago["eps_q"] == e[1], (qn, "year-ago EPS", ago["eps_gaap"], ge, ago["eps_q"], e)
    if q == 4:
        ytd = [by[f"Q{n} {FYL(fy)}"] for n in (1, 2, 3)]
        for k, v in (("rev", tr), ("media", rv["Media Networks"]), ("parks", rv["Parks and Resorts"]), ("seg", so), ("corp", [-x for x in co])):
            assert sum(x["raw"][k + "_m"] for x in ytd) + raw[k + "_m"] == v[2], (qn, k, "the quarters")
        st = sec(sid, r"^(CONDENSED )?CONSOLIDATED STATEMENTS OF INCOME", 0)
        pt, ni = row(st, "Income before income taxes", 4)[2], row(st, NI, 4)[2]
        for y, v in ((fy, xv[2]), (fy - 1, xv[3])):
            RESTATED_EPS.setdefault(y, []).append((sid, v))
            assert {x for _, x in RESTATED_EPS[y]} == {v}, (y, RESTATED_EPS[y])
        p["fy_actual"] = {"fy": fy, "fy_label": FYL(fy), "eps_normalized": xv[2], "eps_reported": ye[2], "revenue_usd_b": r4(tr[2] / 1000), "diluted_shares_m": sh[2],
                          "sales_growth": pct(tr[3], tr[2]), "pretax_margin": round(pt / tr[2] * 100, 2), "pretax_margin_note": f"income before income taxes and noncontrolling interests, ${pt:,.0f}M on ${tr[2]:,.0f}M of revenue, as reported",
                          "tax_rate": r4(1 - ni / pt), "tax_note": f"income taxes and noncontrolling interests, ${pt - ni:,.0f}M on the same income",
                          "groups": [[n, rv[n][2], pct(rv[n][3], rv[n][2])] for n in names], "groups_basis": f"{FYL(fy)} revenue by segment, $M ({sid})"}
    by[qn] = p
    out.append(p)
sheet["prints"] += out
assert RESTATED_EPS[2013][0][1] == sheet["history_vintages"][-1]["eps_normalized"]["2013"] == 3.39

# ── dividends: one a year to fiscal 2014, one for each half of the year after; the rate for a year is then twice the latest one ──
SEMI = "The Company paid the following dividends in fiscal {} and {}:"
for sid, v, words, note in (
        ("DI54", 0.86, ["On December 4, 2013, the Company declared a $0.86 per share dividend ($1.5 billion) related to fiscal 2013"], "$0.86 a year, declared on 2013-12-04 for fiscal 2013"),
        ("DI60", 1.15, ["On December 3, 2014, the Company declared a $1.15 per share dividend ($1.9 billion) related to fiscal 2014"], "$1.15 a year, declared on 2014-12-03 for fiscal 2014"),
        ("DI63", 0.66, ["On June 24, 2015, the Company declared a $0.66 per share dividend ($1.1 billion) for the first six months of fiscal 2015"], "$1.32 a year, twice the $0.66 declared on 2015-06-24 for the first six months of fiscal 2015"),
        ("DI67", 0.71, [SEMI.format(2016, 2015), "$0.71 | $1.2 billion | Second Quarter of Fiscal 2016 | Second Half 2015"], "$1.42 a year, twice the $0.71 for the second half of fiscal 2015"),
        ("DI70", 0.71, [SEMI.format(2016, 2015), "$0.71 | $1.1 billion | Fourth Quarter of Fiscal 2016 | First Half 2016"], "$1.42 a year, twice the $0.71 for the first half of fiscal 2016"),
        ("DI74", 0.78, [SEMI.format(2017, 2016), "$0.78 | $1.2 billion | Second Quarter of Fiscal 2017 | Second Half 2016"], "$1.56 a year, twice the $0.78 for the second half of fiscal 2016"),
        ("DI77", 0.78, [SEMI.format(2017, 2016), "$0.78 | $1.2 billion | Fourth Quarter of Fiscal 2017 | First Half 2017"], "$1.56 a year, twice the $0.78 for the first half of fiscal 2017")):
    quote = [need(sid, x) for x in words][-1]
    sheet["dividends"].append({"published": pub(sid), "source": sid, "annual": round(v * (1 + ("twice" in note)), 2), "quote": quote, "note": note})
for sid, x in (("DI58", "fiscal 2014"), ("DI65", "the last half of fiscal 2015"), ("DI72", "the second half of fiscal 2016"), ("DI79", "the second half of fiscal 2017")):      # so no 10-K of the range states the next one
    need(sid, f"The Board of Directors has not declared a dividend related to {x} as of the date of this report.")

# ── vintages ──
WHO = "is a diversified worldwide entertainment company with operations in {} business segments: Media Networks, Parks and Resorts, Studio Entertainment, {}."
W5, W4 = WHO.format("five", "Consumer Products and Interactive"), WHO.format("four", "and " + CPIM)
RISKS = ["A decline in economic activity in the U.S. and other regions of the world in which we do business can adversely affect demand for any of our businesses, thus reducing our revenue and earnings.",
         "Changes in technology and in consumer consumption patterns may affect demand for our entertainment products, the revenue we can generate from these products or the cost of producing or distributing products."]
TREND = "This trend has {} the business model for certain traditional forms of distribution, as evidenced by the industry-wide decline in ratings for broadcast television, the reduction in demand for home entertainment sales of theatrical content{} the development of alternative distribution channels for broadcast and cable programming{}."
# 10-K: fiscal year, its last day, the business sentence, the sentence on the trend, the company's own streaming in the 10-K's words
KS = [("DI58", 2014, "September 27, 2014", W5, TREND.format("disrupted and challenged", " and", ""), "a 33% interest in Hulu LLC (Hulu), a venture that distributes film and television content on the internet"),
      ("DI65", 2015, "October 3, 2015", W5, TREND.format("impacted", ",", " and declines in subscriber levels for certain of our networks"), "a 33% interest in Hulu LLC (Hulu), a venture that acquires and produces film and television content and distributes it on the internet"),
      ("DI72", 2016, "October 1, 2016", W4, TREND.format("impacted", ",", " and declines in subscriber levels across the industry, including for a number of our networks"), "a 15% interest in BAMTech, LLC (BAMTech), an entity which holds Major League Baseball’s streaming technology and content delivery businesses"),
      ("DI79", 2017, "September 30, 2017", W4, TREND.format("impacted", ",", " and declines in subscriber levels across the industry, including for a number of our networks"), "The Company is preparing to launch two direct-to-consumer (DTC) streaming services, one in 2018 and one in late 2019.")]
B3 = "excluding certain items, as the company lists them"
for sid, y, end, who, trend, own in KS:
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    s = sec(sid, r"(?i)^ITEM 6\. ?(\| )?Selected Financial Data$", -1, r"(?i)^ITEM 7\.")
    rev, eps = row(s, "Revenues", 5), row(s, "Diluted", 5)
    sh = row(sec(sid, r"(?i)^CONSOLIDATED STATEMENTS OF INCOME$", -1), "Diluted", 3, r"(?i)^(Weighted average|Average) number of common")
    for n in range(5):
        k, yy = str(y - n), y - n
        H["revenue_usd_b"][k] = r4(rev[n] / 1000)
        co = next(((s_, v) for s_, v in reversed(RESTATED_EPS.get(yy, [])) if pub(s_) <= pub(sid)), None)      # the newest release public by then that prints the year without items
        d = v0["eps_detail"].get(k)
        if co:
            H["eps_detail"][k] = {"printed": co[1], "source": co[0], "gaap": eps[n], "gaap_source": sid, "basis": B3}
        else:
            assert d and d["gaap"] == eps[n] and d["basis"] != "GAAP", (sid, k, "reported EPS")
            H["eps_detail"][k] = {**d, "gaap_source": sid}
        H["eps_normalized"][k] = H["eps_detail"][k]["printed"]
        assert k not in v0["eps_normalized"] or v0["eps_normalized"][k] == H["eps_normalized"][k], (sid, k, "EPS without items restated")
        assert k not in v0["revenue_usd_b"] or v0["revenue_usd_b"][k] == H["revenue_usd_b"][k], (sid, k, "revenue restated")
        if n < 3:
            assert k not in v0["diluted_shares_m"] or v0["diluted_shares_m"][k] == sh[n], (sid, k, "shares restated")
            H["diluted_shares_m"][k], H["shares_detail"][k] = sh[n], {"printed_m": sh[n], "source": sid}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep} for k, v in H.items()}
    names = NAMES(y)
    e = sec(sid, r"^Total consolidated revenues \|", -1)[1]
    a = max(i for i in range(e) if norm(ROWS[sid][i]).startswith("Media Networks |"))
    rv = seg_table(sid, a, e, names, 3)
    tot = row((sid, e, e + 1), "Total consolidated revenues", 3)
    o = next(i for i in range(e, len(ROWS[sid])) if norm(ROWS[sid][i]).startswith("Media Networks |"))
    ops = seg_table(sid, o, o + 8, names, 3)
    ts = row((sid, o, o + 12), "Total segment operating income", 3)
    assert all(sum(v[i] for v in rv.values()) == tot[i] == rev[i] and sum(v[i] for v in ops.values()) == ts[i] for i in range(3)), (sid, "segments")
    g = [[n, v[0], pct(v[1], v[0])] for n, v in rv.items()]
    tb = sec(sid, r"(?i)^CONSOLIDATED RESULTS$")
    pt, ni = row(tb, "Income before income taxes", 3)[0], row(tb, NI, 3)[0]
    a_ = next(p for p in out if p["quarter"] == f"Q4 {FYL(y)}")["fy_actual"]     # the full year of a Q4 release is the 10-K's that follows
    assert (H["revenue_usd_b"][str(y)], H["eps_normalized"][str(y)], H["diluted_shares_m"][str(y)], eps[0], round(pt / rev[0] * 100, 2), r4(1 - ni / pt), g) == \
           (a_["revenue_usd_b"], a_["eps_normalized"], a_["diluted_shares_m"], a_["eps_reported"], a_["pretax_margin"], a_["tax_rate"], a_["groups"]), (sid, "the release and the 10-K")
    for k in keep:                                                               # the one-off test (r2) needs no exclusion
        d = H["eps_detail"][k]
        assert 0.5 < d["gaap"] / d["printed"] < 2, (sid, k)
    ten_k = SRC[sid][3]
    for word in (r"cyclical\w*", "cloud", "e-commerce", "climate change", "greenhouse", "carbon"):
        assert not re.search(rf"\b{word}\b", TXT[sid], re.I), (sid, word)
    for x in [who, end, trend, own] + RISKS:
        need(sid, x)
    src = sorted({x for d in H["eps_detail"].values() for x in (d["source"], d["gaap_source"])} | {d["source"] for d in H["shares_detail"].values()} - {sid}, key=lambda s_: int(s_[2:]), reverse=True)
    sheet["history_vintages"].append({
        "published": pub(sid), "doc": ten_k, "tenk": ten_k.replace(" Form", ""), "sources": [sid] + [x for x in src if x != sid], "fy_label": FYL(y), "company": "The Walt Disney Company", "exchange": "NYSE", "symbol": "DIS",
        "business_line": "entertainment (" + ", ".join(names) + ")", **{k: H[k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")},
        "normalization": v0["normalization"].split(": ")[0] + ": " + ", ".join(f"{yy} ${d['printed']:.2f} (${d['gaap']:.2f} reported)" for yy, d in H["eps_detail"].items() if d["basis"] != "GAAP"),
        "one_off_test": {yy: x for yy, x in v0["one_off_test"].items() if yy in keep}, "fiscal_year_ends": {**v0["fiscal_year_ends"], str(y): dt.datetime.strptime(end, "%B %d, %Y").date().isoformat()},
        "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": round(pt / rev[0] * 100, 2), "prev_fy_pretax_margin_note": f"income before income taxes and noncontrolling interests, ${pt:,.0f}M on ${rev[0]:,.0f}M of revenue, as reported",
        "tax_rate": r4(1 - ni / pt), "tax_note": f"income taxes and noncontrolling interests, ${pt - ni:,.0f}M on the same income ({sid})", "groups": g, "groups_basis": f"{FYL(y)} revenue by segment, $M ({sid})",
        "theme_readings": {"CLOUD": f"the {ten_k} does not use the word cloud", "ECOMMERCE": f"the {ten_k} does not use the word e-commerce",
                           "STREAMING": {"trend": trend, "own": own}, "ENERGY_TRANSITION": f"the {ten_k} names neither climate change nor carbon"},
        "why": f"DURABLE, the default for a company whose 10-K does not call its business cyclical ({ten_k}): The Walt Disney Company '{who.rstrip('.')}'. Its risk factors: '{RISKS[0].rstrip('.')}'; '{RISKS[1].rstrip('.')}'"})

# ── prices: the 10-Ks' quarterly highs and lows of fiscal 2014-2017 against Yahoo's ──
ENDS = {(int(p["quarter"][1]), p["fy"]): dt.datetime.strptime(p["net_debt_date"], "%B %d, %Y").date().isoformat() for p in out}
ENDS[(4, 2013)] = "2013-09-28"
diffs = []
for sid, *_ in KS:
    a = sec(sid, r"^High \| Low$")[1]
    y = None
    for line in ROWS[sid][a + 1:a + 12]:
        l = norm(line)
        y = int(l) if re.fullmatch(r"\d{4}", l) else y
        m_ = re.match(r"([1-4])(?:st|nd|rd|th) Quarter$", l.split(" | ")[0])
        if m_ and y >= 2014:
            need(sid, line)
            q, (hi, lo) = int(m_[1]), cells(line)[1]
            ds = [d for d in DAYS if ENDS[(q - 1, y) if q > 1 else (4, y - 1)] < d <= ENDS[(q, y)]]
            diffs += [(abs(max(PX[d][0] for d in ds) / hi - 1), y, q, "high", hi), (abs(min(PX[d][1] for d in ds) / lo - 1), y, q, "low", lo)]
diffs.sort(reverse=True)
print(f"prices: {len(diffs)} quarterly highs and lows; largest differences from Yahoo's:", [(round(d[0] * 100, 2),) + d[1:] for d in diffs[:4]])
assert diffs[0][0] < 0.005 and {d[1] for d in diffs} == {2014, 2015, 2016, 2017}

text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2014.json"), "w"), ensure_ascii=False, indent=1)
print(f"{sum(map(len, CHECK.values()))} strings on the checklist")
for p in out:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "media_pct", "parks_pct", "seg_margin_bp", "op_margin_bp", "eps_q", "eps_q_prior", "eps_gaap", "diluted_shares_m", "net_debt_m")))
for v in sheet["history_vintages"][-4:]:
    print(v["published"], v["fy_label"], v["eps_normalized"], v["tax_rate"], v["prev_fy_pretax_margin"], v["sources"])
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
