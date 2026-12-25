#!/usr/bin/env python3
"""
Extend retro/facts/DIS.json (The Walt Disney Company, NYSE: DIS) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "DIS 2018-2021"). The registrant is CIK 1001039 to March 2019 and CIK 1744489 from 2019-03-20, when the acquisition of
Twenty-First Century Fox closed; the share and its symbol are the same. The readers are gen_dis.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1001039 DIR; python3 retro/tools/edgar.py index 1744489 DIR/new
    python3 retro/tools/edgar.py fetch 1001039 DIR --from 2017-10-01 --to 2019-03-31 --forms 8-K 8-K/A 8-K12B 10-Q 10-K
    python3 retro/tools/edgar.py fetch 1744489 DIR/new --from 2019-03-19 --to 2021-12-31 --forms 8-K 8-K/A 8-K12B 10-Q 10-K 10-K/A
    python3 -I retro/generators/dis/gen_dis_2018.py DIR       # -> retro/facts/DIS.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_dis_2014.py writes. Every figure is
read from its own row by label. Asserted: the segments, eliminations included, add to revenue and to segment operating income; each year-ago
quarter equals that quarter's own release, and the quarters add to the year, but for the restatements listed in SEAMS; each full year agrees
between the release and the 10-K; the average prices paid for shares agree with Yahoo's.

EPS. To fiscal 2018 the company's figure without one-offs. From the Q2 fiscal 2019 release that figure also excludes the amortization of the
assets acquired with 21CF and Hulu, which recurs, so it no longer excludes one-offs alone (the CMCSA 2018-2021 rule): fiscal 2019 and 2021 are as
reported, and fiscal 2020, a loss as reported, has no usable figure and is excluded. The items' per-share lines serve the one-off test only.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_dis.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_dis.py (constants)", "exec"))
ACC.update({r[3]: r for r in json.load(open(os.path.join(DIR, "new", "allrows.json")))})
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "6f4bb74dbb9da6d967f51c9809ca91a9b4fb841a5b24728ef14ccb2330a527cf"
EX, K10, Q10 = "EX-99.1__*.rows.txt", "10-K__*.rows.txt", "10-Q__*.rows.txt"
Q8 = "results (8-K)"
o_, n_ = "0001001039-", "0001744489-"
SRC = {
    "DI80": (o_ + "18-000032", "eightk", EX, f"Q1 fiscal 2018 {Q8}", "the Q1 fiscal 2018 print"),
    "DI81": ("0001628280-18-001147", "tenq", Q10, "Q1 fiscal 2018 Form 10-Q", "the $0.84 dividend for the second half of fiscal 2017"),
    "DI82": (o_ + "18-000077", "eightk", EX, f"Q2 fiscal 2018 {Q8}", "the Q2 fiscal 2018 print"),
    "DI83": (o_ + "18-000133", "eightk", EX, f"Q3 fiscal 2018 {Q8}", "the Q3 fiscal 2018 print"),
    "DI84": (o_ + "18-000134", "tenq", Q10, "Q3 fiscal 2018 Form 10-Q", "the $0.84 dividend for the first half of fiscal 2018"),
    "DI85": (o_ + "18-000179", "eightk", EX, f"Q4 and full-year fiscal 2018 {Q8}", "the Q4 fiscal 2018 print and the fiscal 2018 figures"),
    "DI86": (o_ + "18-000187", "tenk", K10, "FY2018 Form 10-K", "the FY2018 history vintage: 2014-2018; the business sentences"),
    "DI87": (o_ + "19-000053", "eightk", EX, "segment reporting changes (8-K)", "fiscal 2018 and 2017 revenue by the segments reported from fiscal 2019"),
    "DI88": (o_ + "19-000060", "eightk", EX, f"Q1 fiscal 2019 {Q8}", "the Q1 fiscal 2019 print"),
    "DI89": (o_ + "19-000062", "tenq", Q10, "Q1 fiscal 2019 Form 10-Q", "the $0.88 dividend for the second half of fiscal 2018"),
    "DI90": (n_ + "19-000097", "new/eightk", EX, f"Q2 fiscal 2019 {Q8}", "the Q2 fiscal 2019 print"),
    "DI91": (n_ + "19-000163", "new/eightk", EX, f"Q3 fiscal 2019 {Q8}", "the Q3 fiscal 2019 print"),
    "DI92": (n_ + "19-000167", "new/tenq", Q10, "Q3 fiscal 2019 Form 10-Q", "the $0.88 dividend for the first half of fiscal 2019"),
    "DI93": (n_ + "19-000208", "new/eightk", EX, f"Q4 and full-year fiscal 2019 {Q8}", "the Q4 fiscal 2019 print and the fiscal 2019 figures"),
    "DI94": (n_ + "19-000225", "new/tenk", K10, "FY2019 Form 10-K", "the FY2019 history vintage: 2015-2019; the business sentences"),
    "DI95": (n_ + "20-000044", "new/eightk", EX, f"Q1 fiscal 2020 {Q8}", "the Q1 fiscal 2020 print"),
    "DI96": (n_ + "20-000046", "new/tenq", Q10, "Q1 fiscal 2020 Form 10-Q", "the $0.88 dividend for the second half of fiscal 2019"),
    "DI97": (n_ + "20-000101", "new/eightk", EX, f"Q2 fiscal 2020 {Q8}", "the Q2 fiscal 2020 print"),
    "DI98": (n_ + "20-000102", "new/tenq", Q10, "Q2 fiscal 2020 Form 10-Q", "no dividend for the first half of fiscal 2020"),
    "DI99": (n_ + "20-000149", "new/eightk", EX, f"Q3 fiscal 2020 {Q8}", "the Q3 fiscal 2020 print"),
    "DI100": (n_ + "20-000189", "new/eightk", EX, f"Q4 and full-year fiscal 2020 {Q8}", "the Q4 fiscal 2020 print and the fiscal 2020 figures; fiscal 2019 as restated"),
    "DI101": (n_ + "20-000197", "new/tenk", K10, "FY2020 Form 10-K", "the FY2020 history vintage: 2016-2020; the business sentences; no dividend for fiscal 2020"),
    "DI102": (n_ + "21-000031", "new/eightk", EX, "segment reporting changes (8-K)", "fiscal 2020 revenue by the segments reported from fiscal 2021"),
    "DI103": (n_ + "21-000045", "new/eightk", EX, f"Q1 fiscal 2021 {Q8}", "the Q1 fiscal 2021 print"),
    "DI104": (n_ + "21-000074", "new/eightk", EX, "updates to the FY2020 Form 10-K for the segments reported from fiscal 2021 (8-K)", "fiscal 2020 and 2019 revenue by the new segments"),
    "DI105": (n_ + "21-000105", "new/eightk", EX, f"Q2 fiscal 2021 {Q8}", "the Q2 fiscal 2021 print"),
    "DI106": (n_ + "21-000179", "new/eightk", EX, f"Q3 fiscal 2021 {Q8}", "the Q3 fiscal 2021 print"),
    "DI107": (n_ + "21-000214", "new/eightk", EX, f"Q4 and full-year fiscal 2021 {Q8}", "the Q4 fiscal 2021 print and the fiscal 2021 figures"),
    "DI108": (n_ + "21-000220", "new/tenk", K10, "FY2021 Form 10-K", "the FY2021 history vintage: 2019-2021; the business sentences; no dividend in fiscal 2021"),
}
CITED = list(SRC)
SRC.update({"Q2FY18": (o_ + "18-000079", "tenq", Q10, "", "")})      # read for the price check only
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_dis.py (readers)", "exec"))


def cells(line):
    """gen_dis.py's reader, for tables that also print a negative change as '(4 | ) %'."""
    r = [norm(c) for c in line.split(" | ")]
    return r[0], [num(c) for i, c in enumerate(r[1:], 1) if is_num(c) and c.count("(") == c.count(")") and not (i + 1 < len(r) and re.match(r"\) ?%", r[i + 1]))]


exec(compile(_part("def seg_table(", "# rule T: annual changes"), "gen_dis.py (segment reader)", "exec"))
MN, PR, SE, DTCI, EL = "Media Networks", "Parks and Resorts", "Studio Entertainment", "Direct-to-Consumer & International", "Eliminations"
CPIM, PECP, PEP = "Consumer Products & Interactive Media", "Parks, Experiences & Consumer Products", "Parks, Experiences and Products"
DMED, DPEP, LN = "Disney Media and Entertainment Distribution", "Disney Parks, Experiences and Products", "Linear Networks"
DLINES = [LN, "Direct-to-Consumer", "Content Sales/Licensing and Other", "Elimination of Intrasegment Revenue(1)"]


def names_of(fy, q):
    """The segment table's lines, the parks' own among them."""
    if fy == 2018:
        return [MN, PR, SE, CPIM], PR
    if fy == 2021:
        return [DMED, DPEP], DPEP
    pk = PECP if (fy, q) == (2019, 1) else PEP
    return [MN, pk, SE, DTCI] + ["21CF"] * ((fy, q) == (2019, 2)) + [EL], pk


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_dis_2014.py's sheet"

for sid in CITED:
    acc, folder, _, title, supports = SRC[sid]
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day, how = min(d for d in DAYS if d > day), how + ", after the close: counted from the next trading day"
    else:                                        # the segment 8-K of January 2019 alone
        assert sid == "DI87" and (9, 30) < (t.hour, t.minute) and day in PX, (sid, how)
        how += ", before the close"
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"The Walt Disney Company, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/{1744489 if folder.startswith('new/') else 1001039}/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in CITED] == sorted(pub(s) for s in CITED)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
FYL = lambda y: f"FY{y % 100:02d}"
usd_m = lambda v: f"$({-v:,.0f}M)" if v < 0 else f"${v:,.0f}M"
usd = lambda v: f"$({-v:.2f})" if v < 0 else f"${v:.2f}"
grow = lambda a, b: "none a year earlier" if not a else f"{pct(a, b):+.1f}%"

PRINTS = [("Q1 FY18", "DI80", "December 30, 2017"), ("Q2 FY18", "DI82", "March 31, 2018"), ("Q3 FY18", "DI83", "June 30, 2018"), ("Q4 FY18", "DI85", "September 29, 2018"),
          ("Q1 FY19", "DI88", "December 29, 2018"), ("Q2 FY19", "DI90", "March 30, 2019"), ("Q3 FY19", "DI91", "June 29, 2019"), ("Q4 FY19", "DI93", "September 28, 2019"),
          ("Q1 FY20", "DI95", "December 28, 2019"), ("Q2 FY20", "DI97", "March 28, 2020"), ("Q3 FY20", "DI99", "June 27, 2020"), ("Q4 FY20", "DI100", "October 3, 2020"),
          ("Q1 FY21", "DI103", "January 2, 2021"), ("Q2 FY21", "DI105", "April 3, 2021"), ("Q3 FY21", "DI106", "July 3, 2021"), ("Q4 FY21", "DI107", "October 2, 2021")]
EXTRA = {"Q4 FY20": ("the quarter has one week more than the year-ago one", "fiscal 2020 results for the full year and fourth quarter include one additional week of operations"),
         "Q4 FY21": ("the year-ago quarter had one week more", "Fiscal 2020 was a fifty-three week year, which began on September 29, 2019 and ended on October 3, 2020.")}
GAAP_FROM = (2019, 2)                            # from this release the company's figure also excludes the amortization of acquired assets
SPAN = {1: "the quarter", 2: "the first six months", 3: "the first nine months", 4: "the year"}
NOTE = r"(?: ?\(\d\))*"
X = rf"(?:Diluted )?EPS excluding certain items(?: affecting comparability)?{NOTE}"
GE = rf"Diluted EPS(?: from continuing operations)?{NOTE}"
AMORT = re.compile(r"Amortization of (?:21CF|TFCF) and Hulu intangible assets")


def items_table(sid, nth):
    """The nth reconciliation of EPS: as reported, the items' per-share effects by their printed names, and the company's figure."""
    s = sec(sid, r"^As reported \|", nth)[1]
    ge, items = None, []
    for line in ROWS[load(sid)][s:s + 12]:
        lab, v = cells(line)
        if lab == "As reported":
            ge = v[3]
        elif lab.startswith("Excluding certain items"):
            need(sid, line)
            return ge, items, v[3]
        elif len(v) == 4:
            need(sid, line)
            items.append((re.sub(NOTE + "$", "", lab), v[3]))
    raise SystemExit(f"{sid}: no reconciliation {nth}")


def last_sentence(sid):
    """The last sentence of the chief executive's quotation, as printed, its closing quotation mark left out."""
    p = next(norm(l) for l in ROWS[sid] if re.search(r"said (Robert A\. Iger|Bob Chapek)", l))
    q = re.findall(r"[“\"]([^“”\"]+)[”\"]", p)
    s = re.split(r"(?<=[a-z+][.!]) (?=[A-Z])", q[-1].strip())[-1]
    assert len(q) == 2 and len(s) > 60, (sid, q)
    return need(sid, s)


def two(sid, label):
    """The first row with that label and exactly two figures: the cash flow statement's year to date and the year before."""
    for line in ROWS[sid]:
        lab, v = cells(line)
        if re.fullmatch(label, lab) and len(v) == 2:
            need(sid, line)
            return v


# year-ago figures that differ from that quarter's own release, and years that differ from the sum of their quarters' releases (all asserted)
seams, RESTATED_EPS, out, by = {}, {}, [], {p["quarter"]: p for p in sheet["prints"]}
for qn, sid, end in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    load(sid)
    need(sid, end)
    w = 2 if q == 1 else 4
    s = sec(sid, "^SEGMENT RESULTS$")[1]
    hd = next(norm(l) for l in ROWS[sid][s:] if re.match(r"(Year|Quarter) Ended", norm(l)))
    assert hd == {1: "Quarter Ended", 2: "Quarter Ended | Six Months Ended", 3: "Quarter Ended | Nine Months Ended", 4: "Quarter Ended | Year Ended"}[q], (sid, hd)      # the quarter first, always
    names, pk = names_of(fy, q)
    a = next(j for j in range(s, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith(names[0] + " |"))
    o = next(j for j in range(a, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Segment operating income"))
    rv, op = seg_table(sid, a, o, names, w), seg_table(sid, o + 1, o + 2 + len(names), names, w)
    whole = (sid, 0, len(ROWS[sid]))
    so, co = row(whole, r"(?i)(Total )?segment operating income" + NOTE, w), [abs(v) for v in row(whole, "Corporate and unallocated shared expenses", w)]
    hl = sec(sid, "^Revenues \\|")
    tr = row(hl, "Revenues", w)
    assert all(sum(v[j] for v in rv.values()) == tr[j] and sum(v[j] for v in op.values()) == so[j] for j in range(w)), (sid, "segments")
    media, note2 = rv.get(MN), ""
    if fy == 2021:                               # the networks are a line of business of the new segment
        b = next(j for j in range(o, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith(LN + " |"))
        dl = seg_table(sid, b, b + 4, DLINES, w)
        assert all(sum(v[j] for v in dl.values()) == rv[DMED][j] for j in range(w)), (sid, "lines of business")
        media = dl[LN]
        note2 = f" (of which " + ", ".join(f"{n} {grow(dl[n][1], dl[n][0])}" for n in DLINES[:3]) + ")"
    raw = {"rev_m": tr[0], "rev_prior_m": tr[1], "media_m": media[0], "media_prior_m": media[1], "parks_m": rv[pk][0], "parks_prior_m": rv[pk][1],
           "seg_m": so[0], "seg_prior_m": so[1], "corp_m": co[0], "corp_prior_m": co[1]}
    ge, xv = row(hl, GE, w), row(whole, X, w)
    gaap = (fy, q) >= GAAP_FROM
    e = ge[:2] if gaap else xv[:2]
    g_, its, x_ = items_table(sid, 0)
    assert (g_, x_) == (ge[0], xv[0]) and any(AMORT.match(n) for n, _ in its) == gaap, (sid, its)
    listed = ", ".join(f"{n} {usd(v)}" for n, v in its)
    items = (f"EPS from continuing operations as reported; the company's {usd(x_)} excludes, by its own per-share lines (a charge positive, a gain negative), {listed}, and the amortization recurs" if gaap
             else f"EPS excludes, by the company's per-share lines (a charge positive, a gain negative), {listed}")
    if qn in EXTRA:
        need(sid, EXTRA[qn][1])
        items += "; " + EXTRA[qn][0]
    sh = row(sec(sid, r"(?i)^(Weighted average|Average) number of common", -1), "Diluted", w)
    m = lambda x, r: x / r * 100
    S0, S1 = m(raw["seg_m"], raw["rev_m"]), m(raw["seg_prior_m"], raw["rev_prior_m"])
    O0, O1 = m(raw["seg_m"] - raw["corp_m"], raw["rev_m"]), m(raw["seg_prior_m"] - raw["corp_prior_m"], raw["rev_prior_m"])
    bs = sec(sid, r"(?i)^(CONDENSED )?CONSOLIDATED BALANCE SHEETS")
    nb = row(bs, "Current portion of borrowings", 2)[0] + row(bs, "Borrowings", 2)[0] - row(bs, "Cash and cash equivalents", 2)[0]
    cx = two(sid, r"Investments in parks, resorts and other property")
    rp = two(sid, "Repurchases of common stock")
    assert (rp is None) == (fy >= 2020), (sid, rp)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"]), "media_pct": pct(raw["media_prior_m"], raw["media_m"]), "parks_pct": pct(raw["parks_prior_m"], raw["parks_m"]),
         "seg_margin": round(S0, 2), "seg_margin_bp": round((S0 - S1) * 100 + 0.0, 1), "op_margin": round(O0, 2), "op_margin_bp": round((O0 - O1) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "segments_note": "; ".join(f"{n} revenue {usd_m(rv[n][0])} vs {usd_m(rv[n][1])}" + ("" if n == EL else f" ({grow(rv[n][1], rv[n][0])})") + (note2 if n == DMED else "")
                                    + f", operating income {usd_m(op[n][0])} vs {usd_m(op[n][1])}" for n in names) if fy > 2018 else
                          "; ".join(f"{n} revenue {pct(rv[n][1], rv[n][0]):+.1f}%, operating income {usd_m(op[n][0])} vs {usd_m(op[n][1])}" for n in names),
         "diluted_shares_m": sh[0], "net_debt_m": nb, "net_debt_date": end, "net_debt_basis": "borrowings less cash and cash equivalents on the release's balance sheet",
         "capex_note": f"${abs(cx[0]):,.0f}M in {SPAN[q]} against ${abs(cx[1]):,.0f}M a year earlier",
         "outlook": last_sentence(sid), "buyback_quote": "", "next_print": f"Q{q % 4 + 1} {FYL(fy + (q == 4))} results (the next quarterly release)",
         "buyback_note": "the release's cash flow statement lists no repurchase of common stock" if rp is None else f"{f'${abs(rp[0]):,.0f}M of' if rp[0] else 'no'} common stock repurchased in {SPAN[q]} against ${abs(rp[1]):,.0f}M a year earlier"}
    p["subscribers_quote"] = need(sid, re.search(r"[^.|]*(?:decline in|decrease in|fewer) subscribers[^.]*\.", TXT[sid])[0].strip())
    if fy >= 2019:
        p["lines"] = {"media": LN if fy == 2021 else MN, "parks": pk}
    ago = by[f"Q{q} {FYL(fy - 1)}"]
    for k in ("rev", "media", "parks", "seg", "corp"):
        if ago["raw"][k + "_m"] != raw[k + "_prior_m"]:
            seams.setdefault(qn, {})[k] = (ago["raw"][k + "_m"], raw[k + "_prior_m"])
    if ago["eps_gaap"] != ge[1] or (not gaap and ago["eps_q"] != e[1]):
        seams.setdefault(qn, {})["eps"] = (ago["eps_gaap"], ge[1])
    if q == 4:
        ytd = [by[f"Q{n} {FYL(fy)}"] for n in (1, 2, 3)]
        for k, v in (("rev", tr), ("media", media), ("parks", rv[pk]), ("seg", so), ("corp", co)):
            tot = sum(x["raw"][k + "_m"] for x in ytd) + raw[k + "_m"]
            if tot != v[2]:
                seams.setdefault(f"FY{fy}", {})[k] = (tot, v[2])
        if fy == 2018:
            st = sec(sid, r"^(CONDENSED )?CONSOLIDATED STATEMENTS OF INCOME", 0)
            pt, ni = row(st, "Income before income taxes", 4)[2], row(st, r"Net income attributable to The Walt Disney Company \(Disney\)", 4)[2]
        else:
            pt = row(hl, rf"Income (?:\(loss\) )?from continuing operations before income taxes", 4)[2]
            ni = row(hl, rf"Net income (?:\(loss\) )?from continuing operations{NOTE}", 4)[2]
        n_it = sum(norm(l).startswith("As reported |") for l in ROWS[sid])
        assert n_it == 4
        g2, it2, x2 = items_table(sid, 2)        # the year's own reconciliation
        assert (g2, x2) == (ge[2], xv[2]), (sid, g2, x2)
        once = round(sum(v for n, v in it2 if not AMORT.match(n)), 2)
        fa = {"fy": fy, "fy_label": FYL(fy), "eps_normalized": ge[2] if fy > 2018 else xv[2], "eps_reported": ge[2], "revenue_usd_b": r4(tr[2] / 1000), "diluted_shares_m": sh[2],
              "sales_growth": pct(tr[3], tr[2]), "pretax_margin": round(pt / tr[2] * 100, 2),
              "pretax_margin_note": f"income {'(loss) ' if pt < 0 else ''}{'from continuing operations ' if fy > 2018 else ''}before income taxes and noncontrolling interests, {usd_m(pt)} on ${tr[2]:,.0f}M of revenue, as reported",
              "tax_rate": r4(1 - ni / pt), "tax_note": f"income taxes and noncontrolling interests, ${pt - ni:,.0f}M on the same {'loss, which they add to' if pt < 0 else 'income'}",
              "groups": [[n, rv[n][2], pct(rv[n][3], rv[n][2])] for n in names if n != EL], "groups_basis": f"{FYL(fy)} revenue by segment{', before eliminations' if EL in names else ''}, $M ({sid})"}
        why = f"the company's {usd(x2)} also excludes the amortization of assets acquired with 21CF and Hulu, which recurs"
        if ge[2] < 0:
            fa.update(eps_normalized=None, excluded_note=f"a loss from continuing operations as reported, {usd(ge[2])} a share, and no figure excludes one-offs alone ({why})")
        elif fy > 2018:
            assert 0.5 < ge[2] / (ge[2] + once) < 2, (fy, once)
            fa["basis_note"] = why
        ONCE = globals().setdefault("ONCE", {})
        ONCE[fy] = {"source": sid, "items_per_share": -once, "note": "the release's per-share lines, the amortization of acquired assets aside: " + ", ".join(f"{n} {usd(v)}" for n, v in it2 if not AMORT.match(n)) + " (a charge positive)"}
        p["fy_actual"] = fa
        RESTATED_EPS[fy] = (sid, xv[2], ge[2])
        old = by[f"Q4 {FYL(fy - 1)}"]["fy_actual"]
        if (old["eps_reported"], old["revenue_usd_b"], old["diluted_shares_m"]) != (ge[3], r4(tr[3] / 1000), sh[3]):
            assert fy == 2020 and sh[3] == old["diluted_shares_m"]
            p["restates"] = {"2019": {"eps_normalized": ge[3], "revenue_usd_b": r4(tr[3] / 1000)}}
            p["restates_note"] = f"2019 as this release restates it: ${ge[3]:.2f} on ${tr[3]:,.0f}M of revenue (${old['eps_reported']:.2f} on ${old['revenue_usd_b'] * 1000:,.0f}M in the release and 10-K of the year)"
        elif fy <= 2019:
            assert xv[3] == {2018: 5.70, 2019: 7.08}[fy], (fy, "EPS without items of the year before")
    by[qn] = p
    out.append(p)
sheet["prints"] += out
# $M, that quarter's own release against the later one (or the quarters' sum against the year): the segments of fiscal 2019 and 2021, content transactions
# between segments shown gross in fiscal 2019 and 2020, pension costs moved in fiscal 2019, and the small restatement of the results since March 2019
SEAMS = {
    "Q1 FY19": {"media": (6243, 5555), "parks": (5154, 6527)},
    "Q2 FY19": {"media": (6138, 5508), "parks": (4879, 5903)},
    "Q3 FY19": {"rev": (15228, 15229), "media": (6156, 5534), "parks": (5193, 6136), "seg": (4193, 4189), "corp": (196, 192)},
    "Q4 FY19": {"rev": (14307, 14306), "media": (5963, 5325), "parks": (5070, 6135), "seg": (3290, 3277), "corp": (221, 208)},
    "FY2019": {"media": (24669, 24827), "parks": (26223, 26225)},
    "Q2 FY20": {"media": (5525, 5683), "parks": (6169, 6171)},
    "Q3 FY20": {"rev": (20245, 20262), "seg": (3961, 3952)},
    "Q4 FY20": {"rev": (19100, 19118), "seg": (3436, 3425)},
    "FY2020": {"rev": (65353, 65388), "seg": (8123, 8108)},
    "Q1 FY21": {"rev": (20858, 20877), "media": (7361, 7536), "parks": (7396, 7580), "seg": (4002, 3996)},
    "Q2 FY21": {"rev": (18009, 18025), "media": (7257, 7025), "parks": (5543, 5660), "seg": (2416, 2407)},
    "Q3 FY21": {"media": (6562, 6010), "parks": (983, 1065)},
    "Q4 FY21": {"media": (7213, 7012), "parks": (2580, 2733)},
}
assert seams == SEAMS, seams

# ── dividends: one for each half of the year, the rate twice the latest; none from the first half of fiscal 2020 ──
for sid, v, quote, half in (("DI81", 0.84, "$0.84 | $1.3 billion | Second Quarter of Fiscal 2018 | Second Half 2017", "second half of fiscal 2017"),
                            ("DI84", 0.84, "$0.84 | $1.2 billion | Fourth Quarter of Fiscal 2018 | First Half of 2018", "first half of fiscal 2018"),
                            ("DI89", 0.88, "$0.88 | $1.3 billion | Second quarter of Fiscal 2019 | Second Half of 2018", "second half of fiscal 2018"),
                            ("DI92", 0.88, "$0.88 | $1.6 billion | Fourth quarter of Fiscal 2019 | First Half of 2019", "first half of fiscal 2019"),
                            ("DI96", 0.88, "$0.88 | $1.6 billion | Second Quarter of Fiscal 2020 | Second Half 2019", "second half of fiscal 2019")):
    sheet["dividends"].append({"published": pub(sid), "source": sid, "annual": round(v * 2, 2), "quote": need(sid, quote), "note": f"${v * 2:.2f} a year, twice the ${v:.2f} for the {half}"})
sheet["dividends"].append({"published": pub("DI98"), "source": "DI98", "annual": 0.0, "quote": need("DI98", "The Board of Directors elected not to declare a dividend payable in July 2020 with respect to the first half of fiscal year 2020."),
                           "note": "no dividend declared for the first half of fiscal 2020"})
for sid, x, note in (("DI101", "The Board of Directors did not declare a dividend with respect to fiscal year 2020 operations.", "no dividend declared for fiscal 2020"),
                     ("DI108", "The Company did not declare or pay a dividend in fiscal 2021.", "no dividend declared in fiscal 2021")):
    sheet["dividends"].append({"published": pub(sid), "source": sid, "annual": 0.0, "quote": need(sid, x), "note": note})
for sid, x in (("DI86", "The Board of Directors has not declared a dividend related to the second half of fiscal 2018 as of the date of this report."),
               ("DI94", "The Board of Directors has not declared a dividend related to the second half of fiscal 2019 as of the date of this report.")):
    need(sid, x)

# ── vintages ──
take = lambda sid, rx: need(sid, re.search(rx, TXT[load(sid)])[0].strip())
OWN = {"DI86": r"The Company is developing a new direct-to-consumer \(DTC\) service, Disney\+, that is scheduled to launch in the U\.S\. in late 2019\.",
       "DI94": r"In November 2019, the Company launched Disney\+, a subscription based direct-to-consumer video streaming service with [^.]*\.",
       "DI101": r"In November 2019, the Company launched Disney\+, a subscription-based DTC video streaming service with .*? in the Spring of 2020\.",
       "DI108": r"Disney\+ is a subscription based DTC video streaming service with [^.]*\."}
B3 = "excluding certain items, as the company lists them"
KS = [("DI86", 2018, "September 29, 2018"), ("DI94", 2019, "September 28, 2019"), ("DI101", 2020, "October 3, 2020"), ("DI108", 2021, "October 2, 2021")]
PTAX = r"Income (?:\(loss\) )?(?:from continuing operations )?before income taxes"
for sid, y, end in KS:
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    load(sid)
    if y < 2021:
        s = sec(sid, r"(?i)^ITEM 6\. ?(\| )?Selected Financial Data$", -1, r"(?i)^ITEM 7\.")
        rev, eps = row(s, "Revenues", 5), row(s, "Diluted" if y == 2018 else "Continuing Operations - Diluted", 5)
        ni = row(s, r"Net income (?:\(loss\) )?(?:from continuing operations )?attributable to Disney", 5)[0]
    st = sec(sid, r"(?i)^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)$", -1)
    sh = row(st, "Diluted", 3, r"(?i)^(Weighted average|Average) number of common")
    if y == 2021:                                # no five-year table any more: the three years of the statement (the ACN FY21 rule)
        assert not re.search(r"Selected Financial Data", TXT[sid])
        rev, eps = row(st, "Total revenues", 3), row(st, "Continuing operations", 3, r"^Diluted")
        ni = row(st, r"Net income (?:\(loss\) )?from continuing operations", 3)[0] + row(st, r"Net income from continuing operations attributable to noncontrolling and redeemable noncontrolling interests", 3)[0]
    why20 = next((p["fy_actual"]["excluded_note"] for p in out if p["fy"] <= y and "excluded_note" in p.get("fy_actual", {})), None)
    for n in range(len(rev)):
        k, yy = str(y - n), y - n
        H["revenue_usd_b"][k] = r4(rev[n] / 1000)
        d = v0["eps_detail"].get(k)
        if yy == 2020:                           # the excluded year: out of the EPS history, its revenue and shares in
            assert eps[n] == RESTATED_EPS[2020][2] < 0
        elif yy > 2018:
            H["eps_detail"][k] = {"printed": eps[n], "source": sid, "gaap": eps[n], "gaap_source": sid, "basis": "GAAP"}
        else:                                    # the newest release that prints the year without its items
            c = RESTATED_EPS.get(2018) if yy == 2018 else ("DI85", 5.70, eps[n]) if yy == 2017 else None
            if yy == 2018 and y >= 2019:
                c = ("DI93", 7.08, eps[n])
            if c:
                assert c[2] == eps[n], (sid, k)
                H["eps_detail"][k] = {"printed": c[1], "source": c[0], "gaap": eps[n], "gaap_source": sid, "basis": B3}
            else:
                assert d["gaap"] == eps[n] and d["basis"] != "GAAP", (sid, k, "reported EPS")
                H["eps_detail"][k] = {**d, "gaap_source": sid}
        if yy != 2020:
            H["eps_normalized"][k] = H["eps_detail"][k]["printed"]
            assert k not in v0["eps_normalized"] or v0["eps_normalized"][k] == H["eps_normalized"][k] or (k, y) == ("2019", 2020), (sid, k, "EPS restated")
        assert k not in v0["revenue_usd_b"] or v0["revenue_usd_b"][k] == H["revenue_usd_b"][k] or (k, y) == ("2019", 2020), (sid, k, "revenue restated")
        if n < 3:
            assert k not in v0["diluted_shares_m"] or v0["diluted_shares_m"][k] == sh[n], (sid, k, "shares restated")
            H["diluted_shares_m"][k], H["shares_detail"][k] = sh[n], {"printed_m": sh[n], "source": sid}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep if n in v} for k, v in H.items()}
    assert set(keep) - set(H["eps_normalized"]) == ({"2020"} if y >= 2020 else set())
    names, pk = names_of(y, 4)
    a = next(j for j in range(sec(sid, r"(?i)^CONSOLIDATED RESULTS$")[1], len(ROWS[sid])) if norm(ROWS[sid][j]).startswith(names[0] + " |"))
    o = next(j for j in range(a + 1, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Segment operating income"))
    w = 2 if y >= 2020 else 3
    rv = seg_table(sid, a, o, names, w)
    assert sum(v[0] for v in rv.values()) == rev[0] and sum(v[1] for v in rv.values()) == rev[1], (sid, "segments")
    g = [[n, v[0], pct(v[1], v[0])] for n, v in rv.items() if n != EL]
    pt = row(sec(sid, r"(?i)^CONSOLIDATED RESULTS$"), PTAX, 2)[0]
    a_ = next(p for p in out if p["quarter"] == f"Q4 {FYL(y)}")["fy_actual"]     # the full year of a Q4 release is the 10-K's that follows
    assert (H["revenue_usd_b"][str(y)], H["eps_normalized"].get(str(y)), H["diluted_shares_m"][str(y)], eps[0], round(pt / rev[0] * 100, 2), r4(1 - ni / pt), g) == \
           (a_["revenue_usd_b"], a_["eps_normalized"], a_["diluted_shares_m"], a_["eps_reported"], a_["pretax_margin"], a_["tax_rate"], a_["groups"]), (sid, "the release and the 10-K")
    for d in H["eps_detail"].values():           # the one-off test (r2) on the company's figure or, for the years as reported, on the release's lines
        assert 0.5 < d["gaap"] / d["printed"] < 2, sid
    ten_k = SRC[sid][3]
    count = {x: len(re.findall(rf"\b{x}\b", TXT[sid], re.I)) for x in (r"cyclical\w*", "cloud", "e-commerce", "climate change", "greenhouse", "carbon", r"electric vehicles?", r"crypto\w*", "blockchain", r"digital currenc\w+")}
    assert all(not n for x, n in count.items() if y < 2021 or x not in ("e-commerce", "climate change", "greenhouse")), (sid, count)
    ec, et = f"the {ten_k} does not use the word e-commerce", f"the {ten_k} names neither climate change nor carbon"
    if y == 2021:
        assert (count["e-commerce"], count["climate change"], count["greenhouse"]) == (1, 1, 1), count
        ec = f"the {ten_k} uses the word e-commerce once, of its own stores: '{take(sid, r'During 2021, the Company announced plans to focus on its e-commerce business[^.]*').rstrip('.')}'"
        et = f"the {ten_k} names climate change once, as a cause of bad weather for travel, and greenhouse gases once, in its own goals; it has no reserves or refining"
        need(sid, "adverse weather conditions arising from short-term weather patterns or long-term climate change"), need(sid, "net zero Scope 1 and 2 greenhouse gas emissions for our direct operations")
    who = take(sid, r"is a diversified worldwide entertainment company with operations in [^.]*\.")
    risks = [take(sid, r"A decline in economic activity[^.]* in the U\.S\. and other regions[^.]*\."), take(sid, r"Changes in technology and in consumer consumption patterns may affect demand[^.]*\.")]
    trend, own = take(sid, r"This trend has impacted the business model[^.]*\."), take(sid, OWN[sid])
    need(sid, end)
    src = sorted({x for d in H["eps_detail"].values() for x in (d["source"], d["gaap_source"])} | {d["source"] for d in H["shares_detail"].values()} - {sid}, key=lambda s_: int(s_[2:]), reverse=True)
    as_rep = [yy for yy, d in H["eps_detail"].items() if d["basis"] == "GAAP"]
    norm_ = v0["normalization"].split(": ")[0] + ": " + ", ".join(f"{yy} ${d['printed']:.2f} (${d['gaap']:.2f} reported)" for yy, d in H["eps_detail"].items() if d["basis"] != "GAAP")
    if as_rep:
        norm_ += f"; {' and '.join(as_rep)} as reported, because the company's figure from fiscal 2019 also excludes the amortization of assets acquired with 21CF and Hulu, which recurs"
    v = {"published": pub(sid), "doc": ten_k, "tenk": ten_k.replace(" Form", ""), "sources": [sid] + [x for x in src if x != sid], "fy_label": FYL(y), "company": "The Walt Disney Company", "exchange": "NYSE", "symbol": "DIS",
         "business_line": "entertainment (" + ", ".join(n for n in names if n != EL) + ")", **{k: H[k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}}
    if y >= 2020:
        v["eps_excluded"] = {"2020": why20}
        norm_ += f"; 2020 is excluded: {why20}"
    v.update({"normalization": norm_, "one_off_test": {str(yy): x for yy, x in ONCE.items() if 2018 < yy <= y}, "fiscal_year_ends": {**v0["fiscal_year_ends"], str(y): dt.datetime.strptime(end, "%B %d, %Y").date().isoformat()},
              "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a_["pretax_margin"], "prev_fy_pretax_margin_note": a_["pretax_margin_note"], "tax_rate": a_["tax_rate"], "tax_note": f"{a_['tax_note']} ({sid})",
              "groups": g, "groups_basis": a_["groups_basis"].split(" (")[0] + f" ({sid})",
              "theme_readings": {"CLOUD": f"the {ten_k} does not use the word cloud", "ECOMMERCE": ec, "STREAMING": {"trend": trend, "own": own}, "ENERGY_TRANSITION": et,
                                 "EV": f"the {ten_k} does not name electric vehicles", "CRYPTO": f"the {ten_k} names neither cryptocurrency nor blockchain"},
              "why": f"DURABLE, the default for a company whose 10-K does not call its business cyclical ({ten_k}): The Walt Disney Company '{who.rstrip('.')}'. Its risk factors: '{risks[0].rstrip('.')}'; '{risks[1].rstrip('.')}'"})
    sheet["history_vintages"].append(v)
    # the 8-Ks that recast the last 10-K's segments: vintages of their own (the TGT rule); every consolidated figure stays the 10-K's
    for rid in {2018: ["DI87"], 2020: ["DI102", "DI104"]}.get(y, []):
        load(rid)
        if rid == "DI87":
            t_ = sec(rid, "^SUMMARY RECAST FISCAL 2018, 2017 AND 2016 SEGMENT RESULTS$", -1)[1]
            nm = [MN, PECP, SE, DTCI, EL]
            rr = seg_table(rid, t_, t_ + 12, nm, 3)
            assert all(sum(x[i] for x in rr.values()) == rev[i] for i in range(3))
            gg = [[n, x[0], pct(x[1], x[0])] for n, x in rr.items() if n != EL]
        elif rid == "DI102":                     # fiscal 2020 only: the growth of each segment is not in the filing
            nm = [DMED, DPEP]
            i = next(i for i, l in enumerate(ROWS[rid]) if norm(l).startswith(MN + " |"))      # the reconciliation of old to new; its last column is the recast
            rr = {n: next(cells(l)[1] for l in ROWS[rid][i:i + 6] if norm(l).startswith(n + " |") and need(rid, l)) for n in nm}
            assert sum(x[-1] for x in rr.values()) == rev[0]
            gg = [[n, x[-1], None] for n, x in rr.items()]
        else:
            nm = [DMED, DPEP]
            i = next(i for i, l in enumerate(ROWS[rid]) if norm(l).startswith(DMED + " |") and len(cells(l)[1]) == 3)
            rr = seg_table(rid, i, i + 2, nm, 3)
            assert all(sum(x[j] for x in rr.values()) == rev[j] for j in range(3))
            gg = [[n, x[0], pct(x[1], x[0])] for n, x in rr.items()]
        real = [n for n in nm if n != EL]
        sheet["history_vintages"].append({**json.loads(json.dumps(v)), "published": pub(rid), "doc": SRC[rid][3], "sources": [rid] + v["sources"], "business_line": "entertainment (" + ", ".join(real) + ")",
                                          "groups": gg, "groups_basis": f"{FYL(y)} revenue by segment{', before eliminations' if EL in nm else ''}, $M ({rid})",
                                          "why": v["why"] + f". An 8-K then recast its segments: {'; '.join(real)}"})

# ── prices: the 10-Qs' average prices paid for shares against the mean of Yahoo's daily ranges (no 10-K from fiscal 2018 prints highs and lows) ──
diffs = []
for sid in ("DI81", "Q2FY18", "DI84", "DI89"):
    for line in ROWS[load(sid)]:
        m_ = re.match(r"(\w+ \d+, \d{4}) - (\w+ \d+, \d{4}) \| [\d,]+ \| ([\d.]+) \|", norm(line))
        if m_:
            need(sid, line)
            a, b = (dt.datetime.strptime(m_[i], "%B %d, %Y").date().isoformat() for i in (1, 2))
            c = [PX[d] for d in DAYS if a <= d <= b]
            assert min(x[1] for x in c) <= float(m_[3]) <= max(x[0] for x in c), (sid, a, m_[3])
            diffs.append((round(float(m_[3]) / (sum(x[2] for x in c) / len(c)) * 100 - 100, 2), a[:7]))
print(f"prices: {len(diffs)} monthly average prices paid, each inside the month's range; largest differences from the mean close:", sorted(diffs, key=lambda d: -abs(d[0]))[:4])
assert len(diffs) == 12 and max(abs(d[0]) for d in diffs) < 3

text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2018.json"), "w"), ensure_ascii=False, indent=1)
print(f"{sum(map(len, CHECK.values()))} strings on the checklist")
for p in out:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "media_pct", "parks_pct", "seg_margin_bp", "op_margin_bp", "eps_q", "eps_q_prior", "eps_gaap", "diluted_shares_m", "net_debt_m")))
for v in sheet["history_vintages"][-7:]:
    print(v["published"], v["fy_label"], v["eps_normalized"], v["tax_rate"], v["prev_fy_pretax_margin"], v["groups"], v["sources"][:4])
print("one-offs:", {k: (v["items_per_share"]) for k, v in ONCE.items()})
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
