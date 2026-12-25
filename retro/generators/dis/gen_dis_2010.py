#!/usr/bin/env python3
"""
Extend retro/facts/DIS.json (The Walt Disney Company, NYSE: DIS, CIK 1001039) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "DIS 2010-2013"). The readers (sec(), row(), need(), seg_table(), prices()) are gen_dis.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1001039 DIR            # and gen_dis.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 1001039 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/dis/gen_dis_2010.py DIR       # -> retro/facts/DIS.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_dis.py writes. To rebuild from
nothing, run gen_dis.py, then this file. Every figure is read from its own row by label. Asserted: the segments add to revenue and to segment
operating income; each year-ago quarter (revenue, Media Networks, Parks and Resorts, segment income, corporate costs, EPS) equals that quarter's
own release; the quarters add to the year; each full year agrees between the release and the 10-K; the EPS without items of a year is the same in
every release that prints it; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2013-12-31 are read.

The sentence quoted from each release is the last sentence of the chief executive's quotation, in every quarter (display only).
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_dis.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_dis.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "8c5f8c4f313e5e23fe2c282e7c5cdf1368f0a6c33f1b3a76baba5fd0ec75af96"
EX, K10, Q10 = "EX-99.1__*.rows.txt", "10-K__*.rows.txt", "10-Q__*.rows.txt"
Q8 = "results (8-K)"
SRC = {
    "DI29": ("0001193125-10-025841", "eightk", EX, f"Q1 fiscal 2010 {Q8}", "the Q1 fiscal 2010 print"),
    "DI30": ("0001193125-10-025949", "tenq", Q10, "Q1 fiscal 2010 Form 10-Q", "the $0.35 dividend for fiscal 2009"),
    "DI31": ("0001193125-10-116144", "eightk", EX, f"Q2 fiscal 2010 {Q8}", "the Q2 fiscal 2010 print"),
    "DI32": ("0001193125-10-184806", "eightk", EX, f"Q3 fiscal 2010 {Q8}", "the Q3 fiscal 2010 print"),
    "DI33": ("0001193125-10-258967", "eightk", EX, f"Q4 and full-year fiscal 2010 {Q8}", "the Q4 fiscal 2010 print and the fiscal 2010 figures"),
    "DI34": ("0001193125-10-268910", "tenk", K10, "FY2010 Form 10-K", "the FY2010 history vintage: 2006-2010; the business sentences"),
    "DI35": ("0001193125-11-027218", "eightk", EX, f"Q1 fiscal 2011 {Q8}", "the Q1 fiscal 2011 print"),
    "DI36": ("0001193125-11-027450", "tenq", Q10, "Q1 fiscal 2011 Form 10-Q", "the $0.40 dividend for fiscal 2010"),
    "DI37": ("0001193125-11-134204", "eightk", EX, f"Q2 fiscal 2011 {Q8}", "the Q2 fiscal 2011 print"),
    "DI38": ("0001193125-11-216520", "eightk", EX, f"Q3 fiscal 2011 {Q8}", "the Q3 fiscal 2011 print"),
    "DI39": ("0001193125-11-307001", "eightk", EX, f"Q4 and full-year fiscal 2011 {Q8}", "the Q4 fiscal 2011 print and the fiscal 2011 figures"),
    "DI40": ("0001193125-11-321340", "tenk", K10, "FY2011 Form 10-K", "the FY2011 history vintage: 2007-2011; the business sentences"),
    "DI41": ("0001193125-12-043763", "eightk", EX, f"Q1 fiscal 2012 {Q8}", "the Q1 fiscal 2012 print"),
    "DI42": ("0001193125-12-043966", "tenq", Q10, "Q1 fiscal 2012 Form 10-Q", "the $0.60 dividend for fiscal 2011"),
    "DI43": ("0001193125-12-218486", "eightk", EX, f"Q2 fiscal 2012 {Q8}", "the Q2 fiscal 2012 print"),
    "DI44": ("0001193125-12-340971", "eightk", EX, f"Q3 fiscal 2012 {Q8}", "the Q3 fiscal 2012 print"),
    "DI45": ("0001193125-12-460480", "eightk", EX, f"Q4 and full-year fiscal 2012 {Q8}", "the Q4 fiscal 2012 print and the fiscal 2012 figures"),
    "DI46": ("0001193125-12-479027", "tenk", K10, "FY2012 Form 10-K", "the FY2012 history vintage: 2008-2012; the business sentences"),
    "DI47": ("0001001039-13-000017", "eightk", EX, f"Q1 fiscal 2013 {Q8}", "the Q1 fiscal 2013 print"),
    "DI48": ("0001001039-13-000019", "tenq", Q10, "Q1 fiscal 2013 Form 10-Q", "the $0.75 dividend for fiscal 2012"),
    "DI49": ("0001001039-13-000079", "eightk", EX, f"Q2 fiscal 2013 {Q8}", "the Q2 fiscal 2013 print"),
    "DI50": ("0001001039-13-000122", "eightk", EX, f"Q3 fiscal 2013 {Q8}", "the Q3 fiscal 2013 print"),
    "DI51": ("0001001039-13-000154", "eightk", EX, f"Q4 and full-year fiscal 2013 {Q8}", "the Q4 fiscal 2013 print and the fiscal 2013 figures"),
    "DI52": ("0001001039-13-000164", "tenk", K10, "FY2013 Form 10-K", "the FY2013 history vintage: 2009-2013; the business sentences"),
}
CITED = list(SRC)
SRC["RECAST"] = ("0001193125-10-034314", "eightk", "EX-99__*.rows.txt", "", "")      # read, changes nothing: no source of the sheet
SRC["LUCAS"] = ("0001193125-12-441509", "eightk", EX, "", "")
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_dis.py (readers)", "exec"))


def cells(line):
    """gen_dis.py's reader, for tables that also print a negative change as '(4 | ) %'."""
    r = [norm(c) for c in line.split(" | ")]
    return r[0], [num(c) for i, c in enumerate(r[1:], 1) if is_num(c) and not (i + 1 < len(r) and re.match(r"\) ?%", r[i + 1]))]


exec(compile(_part("def seg_table(", "# rule T: annual changes"), "gen_dis.py (segment reader)", "exec"))
NAMES = lambda last: ["Media Networks", "Parks and Resorts", "Studio Entertainment", "Consumer Products", last]
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_dis.py's sheet"
BASE_PRINTS = {p["quarter"]: p for p in sheet["prints"]}

for sid in CITED:
    acc, _, _, title, supports = SRC[sid]
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    assert t.hour >= 16, (sid, "every filing of the range was accepted after the close")
    day = min(d for d in DAYS if d > t.date().isoformat())
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counted from the next trading day",
                             "title": f"The Walt Disney Company, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1001039/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in CITED] == sorted(pub(s) for s in CITED)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
FYL = lambda y: f"FY{y % 100:02d}"
usd_m = lambda v: f"$({-v:,.0f}M)" if v < 0 else f"${v:,.0f}M"

# ── prints: quarter, source, period end, the reconciliation's label and its column for the quarter (None: the release prints none for the quarter), the items ──
X = r"Diluted EPS (?:attributable to Disney )?excluding certain items ?(?:\(\d\))?"
PRINTS = [
    ("Q1 FY10", "DI29", "January 2, 2010", 0, "EPS excludes $0.03 of restructuring and impairment charges less a gain on a television service in Europe; the year-ago quarter's $0.04 gain is out",
     ["which together had a net adverse impact of $0.03 on EPS", "which benefited EPS by $0.04"],
     "“Our unique ability to deliver outstanding experiences to consumers across platforms, markets and businesses gives us a strong competitive advantage and positions us well for long-term growth.”"),
    ("Q2 FY10", "DI31", "April 3, 2010", 0, "EPS excludes restructuring and impairment charges and two gains, which net to nothing; the year-ago quarter's $0.10 of charges is out",
     ["which collectively had no net impact on EPS", "which had a $0.10 per share impact on EPS"],
     "“With the economy showing signs of improvement, we’re confident our strategy is the right one to provide consumers the best in entertainment while building long-term value for our shareholders.”"),
    ("Q3 FY10", "DI32", "July 3, 2010", 0, "EPS excludes $0.01 of restructuring and impairment charges and a $0.01 gain on the sale of the Power Rangers property; Media Networks holds earlier recognition of previously deferred revenue at ESPN",
     ["Media Networks benefitted from earlier recognition of previously deferred revenue at ESPN.", "Restructuring and impairment charges | 0.01 | 0.01 |"],
     "“Our performance underscores the value of sticking to a smart strategy even in tough times, of investing in the right people, and of focusing relentlessly on quality and innovation to drive growth in shareholder value.”"),
    ("Q4 FY10", "DI33", "October 2, 2010", 2, "EPS excludes $0.02 of restructuring and impairment charges; it holds a $0.09 shift of deferred ESPN revenue into the third quarter, and the quarter has one week fewer than the year-ago one",
     ["The decrease for the quarter reflected a $0.09 adverse impact from a shift in the timing of recognition of previously deferred revenues between the third and fourth quarters at ESPN.",
      "Additionally, fiscal 2010 results for the full year and for the quarter include one fewer week of operations compared to fiscal 2009 due to our fiscal period end."],
     "With the acquisition of Marvel, our brand and franchise portfolio is stronger than ever and we’re confident our global growth strategy positions the company well to thrive in the coming years.”"),
    ("Q1 FY11", "DI35", "January 1, 2011", 0, "EPS excludes gains on sales of businesses, primarily Miramax, and charges, which net to nothing after tax; the year-ago quarter's $0.03 of items is out",
     ["as a result, these items collectively had no impact on EPS"], "“With net income up 54%, it’s a great start to a new fiscal year.”"),
    ("Q2 FY11", "DI37", "April 2, 2011", None, "EPS as reported: the release prints EPS excluding certain items for the six months only ($1.17 against $0.95)", ["Diluted EPS excluding certain items (3) | 1.17 | 0.95 |"],
     "“There is great creative momentum throughout the company which gives us continued confidence in our ability to grow our businesses.”"),
    ("Q3 FY11", "DI38", "July 2, 2011", 0, "EPS excludes $0.01 of restructuring and impairment charges, primarily at Studio Entertainment",
     ["EPS for the current quarter included restructuring and impairment charges totaling $34 million primarily at Studio Entertainment."],
     "“In these turbulent times, our company and its array of strong brands are well-positioned to deliver long-term shareholder value.”"),
    ("Q4 FY11", "DI39", "October 1, 2011", 2, "EPS excludes $9M of restructuring and impairment charges ($0.59 against $0.58 as reported, by the release's rounding)",
     ["Restructuring and impairment charges for the current quarter totaled $9 million primarily for radio FCC license impairments."],
     "“We are confident the Company is well-positioned to deliver long-term value for our shareholders with our focus on quality content, compelling uses of technology and global asset growth.”"),
    ("Q1 FY12", "DI41", "December 31, 2011", 0, "EPS excluding certain items equals EPS as reported in both quarters", ["Diluted EPS attributable to Disney excluding certain items (2) | 0.80 | 0.68 |"],
     "“We are confident that our commitment to creating and providing exceptional family entertainment on multiple platforms continues to position us to deliver long-term shareholder value.”"),
    ("Q2 FY12", "DI43", "March 31, 2012", 0, "EPS excludes a gain related to an acquisition (UTV) less restructuring and impairment charges, $0.05 net", ["which together resulted in a net $0.05 benefit to EPS"],
     "“We’re incredibly optimistic about our future, given the strength of our core brands, Disney, Pixar, Marvel, ESPN, and ABC, and our extraordinary ability to grow franchises across our businesses, such as The Avengers, which shattered domestic box office records with a $207.1 million opening weekend for a global performance of more than $702 million to date.”"),
    ("Q3 FY12", "DI44", "June 30, 2012", 0, "EPS excludes $7M of restructuring and impairment charges, which rounds to nothing; the year-ago quarter's $0.01 of charges is out",
     ["EPS for the current quarter includes restructuring and impairment charges totaling $7 million, which had no net impact on EPS"],
     "We also delivered record earnings per share for the first nine months of our fiscal year, and we believe our results clearly demonstrate Disney’s unique value proposition and great potential to deliver long-term growth.”"),
    ("Q4 FY12", "DI45", "September 29, 2012", 2, "EPS excludes a recovery from Lehman Brothers less restructuring and impairment charges and a debt refinancing charge, which net to nothing",
     ["a $79 million recovery of a receivable from Lehman Brothers (Lehman) that was written off in 2008"],
     "“The addition of Lucasfilm will further fuel Disney’s creative engine across our company to create additional value for our shareholders and we’re confident the Company is well positioned to continue our strong performance and growth.”"),
    ("Q1 FY13", "DI47", "December 29, 2012", 0, "EPS excludes a charge for the Celador litigation, a charge for an equity redemption at Hulu, a gain on ESPN STAR Sports and a tax benefit, $0.02 net",
     ["Collectively, these items had a net adverse impact on EPS of $0.02."],
     "“Our ongoing success is driven by our long-term strategy, the strength of our brands and businesses, and our high quality family entertainment.”"),
    ("Q2 FY13", "DI49", "March 30, 2013", 0, "EPS excludes tax benefits of prior years and a gain less restructuring charges, $0.04 net; the year-ago quarter's $0.05 benefit is out",
     ["Collectively, these items had a net positive impact on EPS of $0.04 in the current quarter."],
     "“Our results reflect our successful strategy, the strength of our brands and the value of our high-quality creative content, all of which continue to drive long-term growth and shareholder value.”"),
    ("Q3 FY13", "DI50", "June 29, 2013", 0, "EPS excludes $0.02 of restructuring and impairment charges",
     ["EPS for the current quarter includes $60 million of restructuring and impairment charges, which had a negative impact of $0.02 on EPS."],
     "\"We are confident that our strategy of creating high-quality branded content positions us well for the future.\""),
    ("Q4 FY13", "DI51", "September 28, 2013", 0, "EPS excludes restructuring and impairment charges, a gain and a tax benefit, which net to nothing",
     ["For the quarter, items affecting comparability had no net effect on year-over-year growth."],
     "“It was another great year for the Company, both creatively and financially, and we remain confident that we are well positioned to continue our strong performance and drive long-term shareholder value.”")]
SPAN = {1: "the quarter", 2: "the first six months", 3: "the first nine months", 4: "the year"}
NI = r"Net income attributable to The Walt Disney Company \(Disney\)"
RESTATED_OK = {("Q1 FY10", 0.41, 0.45)}         # the Q1 FY09 release prints no EPS without its gain; this one does
RESTATED_EPS = {}                                # EPS without items by year and release: the same figure every time
out, by = [], dict(BASE_PRINTS)
for qn, sid, end, xc, items, quotes, outlook in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    load(sid)
    need(sid, end)
    w = 2 if q == 1 else 4
    i = 2 if q == 4 and sid != "DI51" else 0     # a Q4 release puts the year first, then the quarter; the one for fiscal 2013 the quarter first
    yr = 2 - i
    s = sec(sid, "^SEGMENT RESULTS$")[1]
    if q == 4:
        hd = next(norm(l) for l in ROWS[sid][s:] if re.match(r"(Year|Quarter) Ended \| ", norm(l)))
        assert hd == ("Quarter Ended | Year Ended" if i == 0 else "Year Ended | Quarter Ended"), (sid, hd)
    a = next(j for j in range(s, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Media Networks |"))
    o = next(j for j in range(a, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Segment operating income"))
    names = NAMES(norm(ROWS[sid][a + 4]).split(" | ")[0])
    assert names[-1] in ("Interactive Media", "Interactive"), names
    rv, op = seg_table(sid, a, o, names, w), seg_table(sid, o + 1, o + 8, names, w)
    rec = sec(sid, r"^Aggregate segment operating income ?[–—]")
    so, co = row(rec, "Segment operating income", w), row(rec, "Corporate and unallocated shared expenses", w)
    hl = sec(sid, "^Revenues \\|")
    tr = row(hl, "Revenues", w)
    assert all(sum(v[j] for v in rv.values()) == tr[j] and sum(v[j] for v in op.values()) == so[j] for j in range(w)), (sid, "segments")
    raw = {"rev_m": tr[i], "rev_prior_m": tr[i + 1], "media_m": rv["Media Networks"][i], "media_prior_m": rv["Media Networks"][i + 1], "parks_m": rv["Parks and Resorts"][i], "parks_prior_m": rv["Parks and Resorts"][i + 1],
           "seg_m": so[i], "seg_prior_m": so[i + 1], "corp_m": -co[i], "corp_prior_m": -co[i + 1]}
    ye = row(hl, r"Diluted EPS ?\(\d\)", w)
    ge = ye[i:i + 2]
    e = tuple(ge)
    if xc is not None:
        xv = row(sec(sid, r"^Diluted EPS (attributable to Disney )?as reported"), X, w)
        assert xc == i
        e = tuple(xv[xc:xc + 2])
    sh = row(sec(sid, r"(?i)^(Weighted average|Average) number of common", -1), "Diluted", w)
    m = lambda x, r: x / r * 100
    S0, S1 = m(raw["seg_m"], raw["rev_m"]), m(raw["seg_prior_m"], raw["rev_prior_m"])
    O0, O1 = m(raw["seg_m"] - raw["corp_m"], raw["rev_m"]), m(raw["seg_prior_m"] - raw["corp_prior_m"], raw["rev_prior_m"])
    bs = sec(sid, r"(?i)^(CONDENSED )?CONSOLIDATED BALANCE SHEETS")
    nb = row(bs, "Current portion of borrowings", 2)[0] + row(bs, "Borrowings", 2)[0] - row(bs, "Cash and cash equivalents", 2)[0]
    own = any(norm(l).startswith("Total borrowings and net borrowings are detailed below") for l in ROWS[sid])
    assert own == ((fy, q) < (2013, 2)), (sid, "the table of net borrowings ends with the Q1 FY13 release")
    assert not own or row(sec(sid, "^Total borrowings and net borrowings are detailed below"), r"Net borrowings ?\(1\)", 2)[0] == nb, (sid, "net borrowings are the balance sheet's")
    cx = row(sec(sid, "^Cash provided by"), r"Investments in parks, resorts and ?other property", 2)
    rp = row(sec(sid, r"^Repurchases of common stock \|"), "Repurchases of common stock", 2)
    for k in quotes + [outlook]:
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"]), "media_pct": pct(raw["media_prior_m"], raw["media_m"]), "parks_pct": pct(raw["parks_prior_m"], raw["parks_m"]),
         "seg_margin": round(S0, 2), "seg_margin_bp": round((S0 - S1) * 100 + 0.0, 1), "op_margin": round(O0, 2), "op_margin_bp": round((O0 - O1) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "segments_note": "; ".join(f"{n} revenue {pct(rv[n][i + 1], rv[n][i]):+.1f}%, operating income {usd_m(op[n][i])} vs {usd_m(op[n][i + 1])}" for n in names),
         "diluted_shares_m": sh[i], "net_debt_m": nb, "net_debt_date": end, "capex_note": f"${abs(cx[0]):,.0f}M in {SPAN[q]} against ${abs(cx[1]):,.0f}M a year earlier",
         "outlook": outlook.strip('"'), "buyback_quote": "", "next_print": f"Q{q % 4 + 1} {FYL(fy + (q == 4))} results (the next quarterly release)",
         "buyback_note": f"${abs(rp[0]):,.0f}M of common stock repurchased in {SPAN[q]} against ${abs(rp[1]):,.0f}M a year earlier"}
    if not own:
        p["net_debt_basis"] = "borrowings less cash and cash equivalents on the release's balance sheet"
    ago = by[f"Q{q} {FYL(fy - 1)}"]              # each year-ago quarter is that quarter's own release
    for k in ("rev", "media", "parks", "seg", "corp"):
        assert ago["raw"][k + "_m"] == raw[k + "_prior_m"], (qn, k, ago["raw"][k + "_m"], raw[k + "_prior_m"])
    assert ago["eps_gaap"] == ge[1] and (xc is None or ago["eps_q"] == e[1] or (qn, e[1], ago["eps_q"]) in RESTATED_OK), (qn, "year-ago EPS", ago["eps_gaap"], ge, ago["eps_q"], e)
    if q == 4:
        ytd = [by[f"Q{n} {FYL(fy)}"] for n in (1, 2, 3)]
        for k, v in (("rev", tr), ("media", rv["Media Networks"]), ("parks", rv["Parks and Resorts"]), ("seg", so), ("corp", [-x for x in co])):
            assert sum(x["raw"][k + "_m"] for x in ytd) + raw[k + "_m"] == v[yr], (qn, k, "the quarters")
        st = sec(sid, r"^(CONDENSED )?CONSOLIDATED STATEMENTS OF INCOME", 0)
        pt, ni = row(st, "Income before income taxes", 4)[yr], row(st, NI, 4)[yr]
        for y, v in ((fy, xv[yr]), (fy - 1, xv[yr + 1])):
            RESTATED_EPS.setdefault(y, []).append((sid, v))
            assert {x for _, x in RESTATED_EPS[y]} == {v}, (y, RESTATED_EPS[y])
        p["fy_actual"] = {"fy": fy, "fy_label": FYL(fy), "eps_normalized": xv[yr], "eps_reported": ye[yr], "revenue_usd_b": r4(tr[yr] / 1000), "diluted_shares_m": sh[yr],
                          "sales_growth": pct(tr[yr + 1], tr[yr]), "pretax_margin": round(pt / tr[yr] * 100, 2), "pretax_margin_note": f"income before income taxes and noncontrolling interests, ${pt:,.0f}M on ${tr[yr]:,.0f}M of revenue, as reported",
                          "tax_rate": r4(1 - ni / pt), "tax_note": f"income taxes and noncontrolling interests, ${pt - ni:,.0f}M on the same income",
                          "groups": [[n, rv[n][yr], pct(rv[n][yr + 1], rv[n][yr])] for n in names], "groups_basis": f"{FYL(fy)} revenue by segment, $M ({sid})"}
    by[qn] = p
    out.append(p)
sheet["prints"] += out
assert RESTATED_EPS[2009][0][1] == sheet["history_vintages"][-1]["eps_normalized"]["2009"] == 1.82

# ── dividends: declared once a year, first stated in the 10-Q for the first quarter ──
for sid, v, q_, day, y in (("DI30", 0.35, "On December 2, 2009, the Company declared a $653 million dividend ($0.35 per share) related to fiscal 2009", "2009-12-02", 2009),
                           ("DI36", 0.40, "On December 1, 2010, the Company declared a $756 million dividend ($0.40 per share) related to fiscal 2010", "2010-12-01", 2010),
                           ("DI42", 0.60, "declared a $0.60 per share dividend ($1.1 billion) related to fiscal 2011 for shareholders of record on December 16, 2011", "2011-11-30", 2011),
                           ("DI48", 0.75, "declared a $0.75 per share dividend ($1.3 billion) related to fiscal 2012 for shareholders of record on December 10, 2012", "2012-11-28", 2012)):
    need(sid, dt.date.fromisoformat(day).strftime("%B ") + f"{int(day[8:])}, {day[:4]}")
    sheet["dividends"].append({"published": pub(sid), "source": sid, "annual": v, "quote": need(sid, q_), "note": f"${v:.2f} a year, declared on {day} for fiscal {y}"})
for sid, y in (("DI34", 2010), ("DI40", 2011), ("DI46", 2012), ("DI52", 2013)):      # so no 10-K of the range states the next one
    need(sid, f"The Board of Directors has not declared a dividend related to fiscal {y} as of the date of this report.")

# ── vintages ──
WHO = "is a diversified worldwide entertainment company with operations in five business segments: Media Networks, Parks and Resorts, Studio Entertainment, Consumer Products and {}."
ECON = "A decline in economic activity in the {} and other regions of the world in which we do business can adversely affect demand for any of our businesses, thus reducing our revenue and earnings."
TECH = "Changes in technology and in consumer consumption patterns may affect demand for our entertainment products or the cost of producing or distributing products."
TECH13 = "Changes in technology and in consumer consumption patterns may affect demand for our entertainment products, the revenue we can generate from these products or the cost of producing or distributing products."
WORDS = {"DI34": (WHO.format("Interactive Media"), [ECON.format("United States"), TECH]), "DI40": (WHO.format("Interactive Media"), [ECON.format("United States"), TECH]),
         "DI46": (WHO.format("Interactive"), [ECON.format("U.S."), TECH]), "DI52": (WHO.format("Interactive"), [ECON.format("U.S."), TECH13])}
END = {"DI34": ("October 2, 2010", "2010-10-02"), "DI40": ("October 1, 2011", "2011-10-01"), "DI46": ("September 29, 2012", "2012-09-29"), "DI52": ("September 28, 2013", "2013-09-28")}
B3 = "excluding certain items, as the company lists them"
for sid, y in (("DI34", 2010), ("DI40", 2011), ("DI46", 2012), ("DI52", 2013)):
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    s = sec(sid, r"(?i)^ITEM 6\. ?(\| )?Selected Financial Data$", -1, r"(?i)^ITEM 7\.")
    rev, eps = row(s, "Revenues", 5), row(s, "Diluted", 5)
    sh = row(sec(sid, r"(?i)^CONSOLIDATED STATEMENTS OF INCOME", -1), "Diluted", 3, r"(?i)^(Weighted average|Average) number of common")
    for n in range(5):
        k, yy = str(y - n), y - n
        H["revenue_usd_b"][k] = r4(rev[n] / 1000)
        co = next(((s_, v) for s_, v in reversed(RESTATED_EPS.get(yy, [])) if pub(s_) <= pub(sid)), None)      # the newest release public by then that prints the year without items
        d = v0["eps_detail"].get(k)
        if co:
            H["eps_detail"][k] = {"printed": co[1], "source": co[0], "gaap": eps[n], "gaap_source": sid, "basis": B3}
        else:
            assert d and d["gaap"] == eps[n], (sid, k, "reported EPS")
            H["eps_detail"][k] = {**d, "gaap_source": sid} if d["basis"] != "GAAP" else {**d, "source": sid, "gaap_source": sid}
        H["eps_normalized"][k] = H["eps_detail"][k]["printed"]
        assert k not in v0["revenue_usd_b"] or v0["revenue_usd_b"][k] == H["revenue_usd_b"][k], (sid, k, "revenue restated")
        if n < 3:
            assert k not in v0["diluted_shares_m"] or v0["diluted_shares_m"][k] == sh[n], (sid, k, "shares restated")
            H["diluted_shares_m"][k], H["shares_detail"][k] = sh[n], {"printed_m": sh[n], "source": sid}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep} for k, v in H.items()}
    e = sec(sid, r"^Total consolidated revenues \|", -1)[1]
    a = max(i for i in range(e) if norm(ROWS[sid][i]).startswith("Media Networks |"))
    names = NAMES("Interactive" if sid in ("DI46", "DI52") else "Interactive Media")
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
    for k in keep:                                                               # the one-off test (r2) needs no exclusion: reported EPS is within a factor of two of the company's figure
        d = H["eps_detail"][k]
        assert k == "2001" or 0.5 < d["gaap"] / d["printed"] < 2, (sid, k)
    who, risks = WORDS[sid]
    assert not re.search(r"\bcyclical", TXT[sid], re.I) and not re.search(r"\bcloud\b", TXT[sid], re.I), (sid, "the words cyclical and cloud")
    for x in [who, END[sid][0]] + risks:
        need(sid, x)
    src = sorted({x for d in H["eps_detail"].values() for x in (d["source"], d["gaap_source"])} | {d["source"] for d in H["shares_detail"].values()} - {sid}, key=lambda s_: int(s_[2:]), reverse=True)
    sheet["history_vintages"].append({
        "published": pub(sid), "doc": SRC[sid][3], "tenk": SRC[sid][3].replace(" Form", ""), "sources": [sid] + [x for x in src if x != sid], "fy_label": FYL(y), "company": "The Walt Disney Company", "exchange": "NYSE", "symbol": "DIS",
        "business_line": "entertainment (" + ", ".join(names) + ")", **{k: H[k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")},
        "normalization": v0["normalization"].split(": ")[0] + ": " + ", ".join(f"{yy} ${d['printed']:.2f} (${d['gaap']:.2f} reported)" for yy, d in H["eps_detail"].items() if d["basis"] != "GAAP"),
        "one_off_test": {yy: x for yy, x in v0["one_off_test"].items() if yy in keep}, "fiscal_year_ends": {**v0["fiscal_year_ends"], str(y): END[sid][1]},
        "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": round(pt / rev[0] * 100, 2), "prev_fy_pretax_margin_note": f"income before income taxes and noncontrolling interests, ${pt:,.0f}M on ${rev[0]:,.0f}M of revenue, as reported",
        "tax_rate": r4(1 - ni / pt), "tax_note": f"income taxes and noncontrolling interests, ${pt - ni:,.0f}M on the same income ({sid})", "groups": g, "groups_basis": f"{FYL(y)} revenue by segment, $M ({sid})",
        "theme_readings": {"CLOUD": f"the {SRC[sid][3]} does not use the word cloud"},
        "why": f"DURABLE, the default for a company whose 10-K does not call its business cyclical ({SRC[sid][3]}): The Walt Disney Company '{who.rstrip('.')}'. Its risk factors: '{risks[0].rstrip('.')}'; '{risks[1].rstrip('.')}'"})

# ── read, and no fact: the recast of the FY2009 10-K for noncontrolling interests, and the agreement to buy Lucasfilm (no guide in numbers) ──
v9 = next(v for v in sheet["history_vintages"] if v["fy_label"] == "FY09")
s = sec("RECAST", r"(?i)^(ITEM 6\. ?(\| )?)?Selected Financial Data$", 0)
assert [r4(x / 1000) for x in row(sec("RECAST", r"^Revenues \| 36,149"), "Revenues", 3)] == [v9["revenue_usd_b"][k] for k in ("2009", "2008", "2007")]
assert row((s[0], 0, len(ROWS["RECAST"])), "Diluted", 5) == [v9["eps_detail"][str(k)]["gaap"] for k in (2009, 2008, 2007, 2006, 2005)]
tb = sec("RECAST", r"^Income from continuing operations before income taxes \| 5,658")
assert r4(1 - row(tb, NI, 3)[0] / row(tb, "Income from continuing operations before income taxes", 3)[0]) == v9["tax_rate"]
e = sec("RECAST", r"^Total consolidated revenues \|", -1)[1]
rv = seg_table("RECAST", max(i for i in range(e) if norm(ROWS["RECAST"][i]).startswith("Media Networks |")), e, NAMES("Interactive Media"), 3)
rv["Studio Entertainment"] = [x + y for x, y in zip(rv["Studio Entertainment"], row((s[0], 0, e), "Intersegment", 3, r"^Studio Entertainment \| 6,016"))]      # its line holds third parties alone here
assert sum(v[0] for v in rv.values()) == 36149 and [[n, v[0], pct(v[1], v[0])] for n, v in rv.items()] == v9["groups"], "the recast moves a segment line"
need("LUCAS", "we expect the acquisition to be dilutive to our EPS by low single digit percentage points in fiscal 2013 and 2014 and become accretive to EPS in 2015.")

# ── prices: the 10-Ks' quarterly highs and lows of fiscal 2010-2013 against Yahoo's ──
ENDS = {(int(p["quarter"][1]), p["fy"]): dt.datetime.strptime(p["net_debt_date"], "%B %d, %Y").date().isoformat() for p in out}
ENDS[(4, 2009)] = "2009-10-03"
diffs = []
for sid in ("DI34", "DI40", "DI46", "DI52"):
    a = sec(sid, r"^High \| Low$")[1]
    y = None
    for line in ROWS[sid][a + 1:a + 12]:
        l = norm(line)
        y = int(l) if re.fullmatch(r"\d{4}", l) else y
        m_ = re.match(r"([1-4])(?:st|nd|rd|th) Quarter$", l.split(" | ")[0])
        if m_ and y >= 2010:
            need(sid, line)
            q, (hi, lo) = int(m_[1]), cells(line)[1]
            ds = [d for d in DAYS if ENDS[(q - 1, y) if q > 1 else (4, y - 1)] < d <= ENDS[(q, y)]]
            diffs += [(abs(max(PX[d][0] for d in ds) / hi - 1), y, q, "high", hi), (abs(min(PX[d][1] for d in ds) / lo - 1), y, q, "low", lo)]
diffs.sort(reverse=True)
print(f"prices: {len(diffs)} quarterly highs and lows; largest differences from Yahoo's:", [(round(d[0] * 100, 2),) + d[1:] for d in diffs[:4]])
assert diffs[0][0] < 0.005 and {d[1] for d in diffs} == {2010, 2011, 2012, 2013}

text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2010.json"), "w"), ensure_ascii=False, indent=1)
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
