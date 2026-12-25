#!/usr/bin/env python3
"""
Extend retro/facts/DIS.json (The Walt Disney Company, NYSE: DIS, CIK 1744489) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "DIS 2022-2026"). The readers are gen_dis.py's and gen_dis_2018.py's own, taken from their source.

    python3 retro/tools/edgar.py index 1744489 DIR/new
    python3 retro/tools/edgar.py fetch 1744489 DIR/new --from 2021-12-20 --to 2026-12-24 --forms 8-K 8-K/A 8-K12B 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1744489 DIR/new --from 2023-11-30 --to 2024-01-17 --forms DEFA14A PREC14A
    python3 retro/tools/edgar.py fetch 1744489 DIR/new --from 2024-12-01 --to 2025-02-01 --forms "DEF 14A" DEFA14A
    python3 -I retro/generators/dis/gen_dis_2022.py DIR       # -> retro/facts/DIS.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_dis_2018.py writes. Every figure is
read from its own row by label. Asserted: the segments, eliminations and the content licence reduction included, add to revenue and to segment
operating income; each year-ago quarter equals that quarter's own release, and the quarters add to the year, but for the restatements listed in
SEAMS; each full year agrees between the release and the 10-K; the average prices paid for shares lie in Yahoo's range.

EPS is as reported, from continuing operations (the rule of fiscal 2019): the company's figure also excludes the amortization of the assets acquired
with 21CF and Hulu, which recurs. The one-off test takes the release's per-share lines, that amortization aside. Fiscal 2023 fails it (reported
EPS under half the EPS without the items), so it is excluded, as no published figure excludes one-offs alone (the SYK FY2014 rule).
The company's guides are for that same adjusted EPS, so they are display only and give no field.
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_dis.py"), encoding="utf-8").read()
_s18 = open(os.path.join(HERE, "gen_dis_2018.py"), encoding="utf-8").read()
_part = lambda a, b, s=None: (s or _src)[(s or _src).index(a):(s or _src).index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_dis.py (constants)", "exec")
     if os.path.exists(os.path.join(__import__("sys").argv[1], "allrows.json")) else
     compile(_part("import datetime as dt", "# ── sources: accession").replace('"allrows.json"', '"new", "allrows.json"'), "gen_dis.py (constants)", "exec"))
ACC.update({r[3]: r for r in json.load(open(os.path.join(DIR, "new", "allrows.json")))})
RANGE_START, RANGE_END = "2022-01-01", "2026-12-31"
BASE_SHA = "189a4f3800479d9c5d7bc964ee27f6d56cfec0798acb0e0b810aa1a7c2343a79"
EX, K10, Q10 = "EX-99.1__*.rows.txt", "10-K__*.rows.txt", "10-Q__*.rows.txt"
n_ = "0001744489-"
REL = ["22-000057", "22-000099", "22-000160", "22-000192", "23-000047", "23-000097", "23-000169", "23-000213", "24-000079", "24-000149", "24-000231", "24-000275",
       "25-000066", "25-000096", "25-000135", "25-000154", "26-000018", "26-000036", "26-000056", "26-000065"]
ENDS = ["January 1, 2022", "April 2, 2022", "July 2, 2022", "October 1, 2022", "December 31, 2022", "April 1, 2023", "July 1, 2023", "September 30, 2023",
        "December 30, 2023", "March 30, 2024", "June 29, 2024", "September 28, 2024", "December 28, 2024", "March 29, 2025", "June 28, 2025", "September 27, 2025",
        "December 27, 2025", "March 28, 2026", "June 27, 2026", "October 3, 2026"]
KACC = {2022: "22-000213", 2023: "23-000216", 2024: "24-000276", 2025: "25-000155", 2026: "26-000066"}
items_ = []                                       # (accession, folder, pattern, title, what it supports)
for i, acc in enumerate(REL):
    y_, q_ = 2022 + i // 4, i % 4 + 1
    items_.append((n_ + acc, "new/eightk", EX, f"{f'Q4 and full-year fiscal {y_}' if q_ == 4 else f'Q{q_} fiscal {y_}'} results (8-K)",
                   f"the Q{q_} fiscal {y_} print" + (f" and the fiscal {y_} figures" if q_ == 4 else "")))
KTXT = {2022: "2020-2022; the business sentences; no dividend for fiscal 2022", 2023: "2021-2023; the business sentences; no dividend in fiscal 2023", 2024: "2022-2024; the business sentences",
        2025: "2023-2025; the business sentences", 2026: "2024-2026; the business sentences"}
items_ += [(n_ + KACC[y_], "new/tenk", K10, f"FY{y_} Form 10-K", f"the FY{y_} history vintage: {KTXT[y_]}") for y_ in KACC]
items_ += [(n_ + "23-000203", "new/eightk", EX, "segment reporting changes (8-K)", "fiscal 2022 and 2021 revenue by the segments reported from the Q4 fiscal 2023 release"),
           (n_ + "24-000050", "new/other", "PREC14A__*.rows.txt", "preliminary proxy statement", "the $0.30 dividend for the second half of fiscal 2023"),
           (n_ + "25-000059", "new/other", "DEF 14A__*.rows.txt", "proxy statement", "the $1.00 dividend declared in December 2024"),
           (n_ + "26-000067", "new/eightk", EX, "segment reporting changes (8-K)", "fiscal 2026 and 2025 revenue by the segments reported from fiscal 2027")]
items_.sort(key=lambda x: ACC[x[0]][1])
SRC = {f"DI{109 + i}": x for i, x in enumerate(items_)}
SID = {x[0][len(n_):]: s for s, x in SRC.items()}
CITED = list(SRC)
SRC.update({f"P{a}": (n_ + a, "new/tenq", Q10, "", "") for a in ("24-000152", "24-000232", "25-000067", "25-000098", "25-000136", "26-000019", "26-000037", "26-000057")})      # read for the price check only
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_dis.py (readers)", "exec"))
exec(compile(_part("def cells(line):", "exec(compile(_part(\"def seg_table(", _s18), "gen_dis_2018.py (cells)", "exec"))
exec(compile(_part("def seg_table(", "# rule T: annual changes"), "gen_dis.py (segment reader)", "exec"))
DMED, DPEP, LN = "Disney Media and Entertainment Distribution", "Disney Parks, Experiences and Products", "Linear Networks"
ENT, SP, XP, EL, CL = "Entertainment", "Sports", "Experiences", "Eliminations", "Content License Early Termination"
DLINES = [LN, "Direct-to-Consumer", "Content Sales/Licensing and Other", "Elimination of Intrasegment Revenue(1)"]
BOTH = f"{LN} plus {SP}"                          # the name of the two lines that hold the former Linear Networks

PX = prices()
DAYS = sorted(PX)

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_dis_2018.py's sheet"

for sid in CITED:
    acc, folder, _, title, supports = SRC[sid]
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day, how = min(d for d in DAYS if d > day), how + ", after the close: counted from the next trading day"
    else:                                        # from May 2024 the company reports before the open
        assert (t.hour, t.minute) < (9, 30) and day in PX and day >= "2024-05-07", (sid, how)
        how += ", before the open"
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"The Walt Disney Company, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1744489/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in CITED] == sorted(pub(s) for s in CITED)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
FYL = lambda y: f"FY{y % 100:02d}"
usd_m = lambda v: f"$({-v:,.0f}M)" if v < 0 else f"${v:,.0f}M"
usd = lambda v: f"$({-v:.2f})" if v < 0 else f"${v:.2f}"
grow = lambda a, b: "none a year earlier" if not a else f"{pct(a, b):+.1f}%"
SPAN = {1: "the quarter", 2: "the first six months", 3: "the first nine months", 4: "the year"}
NOTE = r"(?: ?\(\d\))*"
X = rf"(?:Diluted )?EPS excluding certain items(?: affecting comparability)?{NOTE}"
GE = rf"Diluted EPS(?: from continuing operations)?{NOTE}"
AMORT = re.compile(r"Amortization of TFCF and Hulu intangible assets|Acquisition Amortization$")
AMN = "the amortization of assets acquired with 21CF and Hulu"
EXTRA = {"Q2 FY22": ("revenue is as reported, after a reduction of $1,023M for the early termination of content licenses", "Content License Early Termination(1) | 1,023 | — | nm | 1,023 | — | nm"),
         "Q2 FY23": ("the year-ago quarter's revenue is after a reduction of $1,023M for the early termination of content licenses", None),
         "Q4 FY26": ("the quarter has one week more than the year-ago one", "Fiscal 2026 results for the fourth quarter and full year include the benefit from one additional week of operations compared to the prior-year quarter and prior year due to our fiscal period end.")}
# the company's guide of its adjusted EPS, word for word; display only (the figure also leaves out the recurring amortization)
ADJ = {"Q1 FY24": "we expect full year fiscal 2024 earnings per share excluding certain items(1) to increase by at least 20% versus 2023, to approximately $4.60.",
       "Q2 FY24": "our new full year adjusted EPS(1) growth target is now 25%.", "Q3 FY24": "our new full year adjusted EPS(1) growth target is now 30%.",
       "Q4 FY24": "High-single digit adjusted EPS(1) growth compared to fiscal 2024", "Q1 FY25": "High-single digit adjusted EPS(2) growth compared to fiscal 2024",
       "Q2 FY25": "Adjusted EPS(1) of $5.75, an increase of 16% over fiscal 2024", "Q3 FY25": "Adjusted EPS(1) of $5.85, an increase of 18% over fiscal 2024", "Q4 FY25": "Double digit adjusted EPS(1) growth compared to fiscal 2025", "Q1 FY26": "Double digit adjusted EPS(5) growth compared to fiscal 2025",
       "Q2 FY26": "We expect fiscal 2026 adjusted EPS growth of approximately 16%, including the impact of the 53rd week.",
       "Q3 FY26": "We continue to expect fiscal 2026 adjusted EPS growth of approximately 16%, including the impact of the 53rd week.",
       "Q4 FY26": "We continue to expect double-digit growth in adjusted EPS in fiscal 2027, excluding the impact of the 53rd week."}
exec(compile(_part("def items_table(", "def last_sentence(", _s18), "gen_dis_2018.py (reconciliation)", "exec"))
exec(compile(_part("def two(", "# year-ago figures that differ", _s18), "gen_dis_2018.py (cash flow)", "exec"))


def last_sentence(sid):
    """The last sentence of the chief executive's quotation, as printed, its closing quotation mark left out; in the shareholder letters that
    replace it from May 2026, the last sentence of the first paragraph."""
    ls = [norm(l) for l in ROWS[sid]]
    i = next((i for i, l in enumerate(ls) if re.search(r"said (Robert A\. Iger|Bob Chapek)", l)), None)
    if i is None:
        i = ls.index("To Our Shareholders and the Broader Investment Community,") + 1
        text = ls[i]
    else:
        while ls[i + 1].startswith(("“", '"')):  # a quotation of several paragraphs
            i += 1
        text = re.sub(NOTE + "$", "", ls[i].strip())
        assert text.endswith(("”", '"')), (sid, text[-40:])
        text = text[:-1]
    s = re.split(r"(?<=[a-z+)0-9][.!]) (?=[A-Z“])", text)[-1].strip().lstrip("“")
    assert len(s) > 50, (sid, s)
    return need(sid, s)


seams, FIG, ONCE, out, by = {}, {}, {}, [], {p["quarter"]: p for p in sheet["prints"]}
for i_, acc in enumerate(REL):
    sid, end, fy, q = SID[acc], ENDS[i_], 2022 + i_ // 4, i_ % 4 + 1
    qn = f"Q{q} {FYL(fy)}"
    load(sid)
    need(sid, end)
    w = 2 if q == 1 else 4
    whole = (sid, 0, len(ROWS[sid]))
    new_seg = (fy, q) >= (2023, 4)
    names, pk = ([ENT, SP, XP, EL], XP) if new_seg else ([DMED, DPEP], DPEP)
    s = sec(sid, r"^SUMMARIZED SEGMENT FINANCIAL RESULTS$" if (fy, q) > (2023, 4) else r"^The following table summarizes fourth quarter and full year segment revenue" if new_seg else "^SEGMENT RESULTS$")[1]
    hd = next(norm(l) for l in ROWS[sid][s:] if re.match(r"(Year|Quarter) Ended", norm(l)))
    assert hd == {1: "Quarter Ended", 2: "Quarter Ended | Six Months Ended", 3: "Quarter Ended | Nine Months Ended", 4: "Quarter Ended | Year Ended"}[q], (sid, hd)      # the quarter first, always
    seg_ = [EL + NOTE if n == EL else re.escape(n) + NOTE for n in names]
    lab = lambda j: re.sub(NOTE + "$", "", norm(ROWS[sid][j]).split(" | ")[0])
    a = next(j for j in range(s, len(ROWS[sid])) if lab(j) == names[0] and " | " in norm(ROWS[sid][j]))
    o = next(j for j in range(a, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Segment operating income"))

    def table(a_, b_, nm):
        got = {}
        for j in range(a_, b_):
            l_, v_ = lab(j), cells(ROWS[sid][j])[1]
            if l_ in nm and l_ not in got and len(v_) >= w:
                got[l_] = v_
                need(sid, ROWS[sid][j])
        assert list(got) == nm, (sid, list(got), nm)
        return got

    rv, op = table(a, o, names), table(o + 1, o + 8, [n for n in names if n != EL])
    so, co = row(whole, r"(?i)Total segment operating income" + NOTE, w), [abs(v) for v in row(whole, "Corporate and unallocated shared expenses", w)]
    hl = sec(sid, "^Revenues \\|")
    tr = row(hl, "Revenues", w)
    lic = [0.0] * w                              # fiscal 2022's reduction of revenue, outside the segments
    for l_ in ROWS[sid]:
        n2, v2 = cells(l_)
        if re.sub(NOTE + "$", "", n2) == CL and len(v2) >= w:
            lic = [abs(v) for v in v2]
            need(sid, l_)
            break
    if (fy, q) == (2023, 2):
        lic = lic if any(lic) else [0.0, 1023.0, 0.0, 1023.0]
    assert all(sum(v[j] for v in rv.values()) - lic[j] == tr[j] and sum(v[j] for v in op.values()) == so[j] for j in range(w)), (sid, "segments", lic, tr, rv)
    note2 = ""
    if not new_seg:                              # the networks are a line of business of the segment
        b = next(j for j in range(o, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith(LN + " |"))
        dl = seg_table(sid, b, b + 4, DLINES, w)
        assert all(sum(v[j] for v in dl.values()) == rv[DMED][j] for j in range(w)), (sid, "lines of business")
        media, mname = dl[LN], LN
        note2 = " (of which " + ", ".join(f"{n} {grow(dl[n][1], dl[n][0])}" for n in DLINES[:3]) + ")"
    elif fy < 2026:                              # the former line is split between two: their sum (the HON 2016 rule)
        b = next(j for j in range(o + 5, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith(LN + " |"))
        dl = {}
        for j, n in enumerate(DLINES[:3]):
            l_, v_ = cells(ROWS[sid][b + j])
            assert l_ == n, (sid, l_)
            dl[n] = v_
            need(sid, ROWS[sid][b + j])
        assert all(sum(v[j] for v in dl.values()) == rv[ENT][j] for j in range(2)), (sid, "lines of business")
        media, mname = [dl[LN][j] + rv[SP][j] for j in range(2)], BOTH
        note2 = " (of which " + ", ".join(f"{n} {grow(dl[n][1], dl[n][0])}" for n in DLINES[:3]) + ")"
    else:                                        # Linear Networks has no figure any more: the segment that holds the larger part of the two
        assert LN not in TXT[sid], (sid, "Linear Networks is reported")
        media, mname = rv[SP], SP
    raw = {"rev_m": tr[0], "rev_prior_m": tr[1], "media_m": media[0], "media_prior_m": media[1], "parks_m": rv[pk][0], "parks_prior_m": rv[pk][1],
           "seg_m": so[0], "seg_prior_m": so[1], "corp_m": co[0], "corp_prior_m": co[1]}
    ge, xv = row(hl, GE, w), row(whole, X, w)
    g_, its, x_ = items_table(sid, 0)
    assert (g_, x_) == (ge[0], xv[0]) and any(AMORT.match(n) for n, _ in its), (sid, its)
    items = (f"EPS from continuing operations as reported; the company's {usd(x_)} excludes, by its own per-share lines (a charge positive, a gain negative), "
             + ", ".join(f"{n} {usd(v)}" for n, v in its) + ", and the amortization recurs")
    if qn in EXTRA:
        if EXTRA[qn][1]:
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
    assert (rp is None) == ((fy, q) <= (2024, 1)), (sid, rp)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"]), "media_pct": pct(raw["media_prior_m"], raw["media_m"]), "parks_pct": pct(raw["parks_prior_m"], raw["parks_m"]),
         "seg_margin": round(S0, 2), "seg_margin_bp": round((S0 - S1) * 100 + 0.0, 1), "op_margin": round(O0, 2), "op_margin_bp": round((O0 - O1) * 100 + 0.0, 1),
         "eps_q": ge[0], "eps_q_prior": ge[1], "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "segments_note": "; ".join(f"{n} revenue {usd_m(rv[n][0])} vs {usd_m(rv[n][1])}" + ("" if n == EL else f" ({grow(rv[n][1], rv[n][0])})") + (note2 if n in (DMED, ENT) else "")
                                    + ("" if n == EL else f", operating income {usd_m(op[n][0])} vs {usd_m(op[n][1])}") for n in names),
         "diluted_shares_m": sh[0], "net_debt_m": nb, "net_debt_date": end, "net_debt_basis": "borrowings less cash and cash equivalents on the release's balance sheet",
         "capex_note": f"${abs(cx[0]):,.0f}M in {SPAN[q]} against ${abs(cx[1]):,.0f}M a year earlier",
         "outlook": last_sentence(sid), "buyback_quote": "", "next_print": f"Q{q % 4 + 1} {FYL(fy + (q == 4))} results (the next quarterly release)",
         "buyback_note": "the release's cash flow statement lists no repurchase of common stock" if rp is None else
                         f"${abs(rp[0]):,.0f}M of common stock repurchased in {SPAN[q]} against {f'${abs(rp[1]):,.0f}M' if rp[1] else 'none'} a year earlier"}
    subs = re.search(r"[^.|•◦]*(?:decline in|decrease in|fewer) subscribers[^.|•◦]*", TXT[sid])
    assert (subs is None) == ((fy, q) in ((2026, 3), (2026, 4))), (sid, "subscribers")
    p["subscribers_quote"] = need(sid, subs[0].strip()) if subs else ""
    p["lines"] = {"media": mname, "parks": pk}
    if qn in ADJ:
        g = ADJ[qn]
        p["adjusted_guide"] = need(sid, g)
    ago = by[f"Q{q} {FYL(fy - 1)}"]
    for k in ("rev", "media", "parks", "seg", "corp"):
        if ago["raw"][k + "_m"] != raw[k + "_prior_m"]:
            seams.setdefault(qn, {})[k] = (ago["raw"][k + "_m"], raw[k + "_prior_m"])
    if ago["eps_gaap"] != ge[1]:
        seams.setdefault(qn, {})["eps"] = (ago["eps_gaap"], ge[1])
    if q == 4:
        ytd = [by[f"Q{n} {FYL(fy)}"] for n in (1, 2, 3)]
        for k, v in (("rev", tr), ("parks", rv[pk]), ("seg", so), ("corp", co)):
            tot = sum(x["raw"][k + "_m"] for x in ytd) + raw[k + "_m"]
            if tot != v[2]:
                seams.setdefault(f"FY{fy}", {})[k] = (tot, v[2])
        pt = row(hl, r"Income (?:from continuing operations )?before income taxes", 4)[2]
        ni = (row(hl, rf"Net income from continuing operations{NOTE}", 4) if fy == 2022 else row(whole, r"Net income attributable to The Walt Disney Company \(Disney\)", 4))[2]
        assert sum(norm(l).startswith("As reported |") for l in ROWS[sid]) == 4
        g2, it2, x2 = items_table(sid, 2)        # the year's own reconciliation
        assert (g2, x2) == (ge[2], xv[2]), (sid, g2, x2)
        once = round(sum(v for n, v in it2 if not AMORT.match(n)), 2)
        am = round(sum(v for n, v in it2 if AMORT.match(n)), 2)
        clean = round(ge[2] + once, 2)
        ti = pt - ni
        fa = {"fy": fy, "fy_label": FYL(fy), "eps_normalized": ge[2], "eps_reported": ge[2], "revenue_usd_b": r4(tr[2] / 1000), "diluted_shares_m": sh[2],
              "sales_growth": pct(tr[3], tr[2]), "pretax_margin": round(pt / tr[2] * 100, 2),
              "pretax_margin_note": f"income {'from continuing operations ' if fy < 2024 else ''}before income taxes and noncontrolling interests, {usd_m(pt)} on ${tr[2]:,.0f}M of revenue, as reported",
              "tax_rate": r4(1 - ni / pt), "tax_note": f"income taxes and noncontrolling interests, ${ti:,.0f}M on the same income" if ti > 0 else f"a tax benefit exceeds the noncontrolling interests by ${-ti:,.0f}M on the same income",
              "groups": [[n, rv[n][2], pct(rv[n][3], rv[n][2])] for n in names if n != EL], "groups_basis": f"{FYL(fy)} revenue by segment{', before eliminations' if new_seg else ''}, $M ({sid})"}
        why = f"the company's {usd(x2)} also excludes {AMN}, which recurs"
        ok = 0.5 < ge[2] / clean < 2
        assert ok == (fy != 2023), (fy, ge[2], clean)
        print(f"one-off test {fy}: reported {ge[2]}, items {once:+}, amortization {am:+}, without items {clean}: {ge[2] / clean:.2f}; {it2}")
        if ok:
            fa["basis_note"] = why
        else:
            fa.update(eps_normalized=None, excluded_note=f"as reported, {usd(ge[2])} a share, it is under half the {usd(clean)} without the one-off items on the release's per-share lines, and no published figure excludes one-offs alone ({why})")
        ONCE[fy] = {"source": sid, "items_per_share": round(-once, 2), "note": "the release's per-share lines, the amortization of acquired assets aside: " + ", ".join(f"{n} {usd(v)}" for n, v in it2 if not AMORT.match(n)) + " (a charge positive)"}
        p["fy_actual"] = fa
        FIG[fy] = (sid, x2, ge[2], clean)
        old = by[f"Q4 {FYL(fy - 1)}"]["fy_actual"]
        assert (old["eps_reported"], old["revenue_usd_b"], old["diluted_shares_m"]) == (ge[3], r4(tr[3] / 1000), sh[3]), (fy, "the year before is restated")
    by[qn] = p
    out.append(p)
sheet["prints"] += out
assert set(ADJ) == {p["quarter"] for p in out if "adjusted_guide" in p}
# $M, that quarter's own release against the later one (or the quarters' sum against the year): the segments reported from the Q4 fiscal 2023 release, and the
# networks' line read on Linear Networks to Q3 FY23, on Linear Networks plus Sports to Q4 FY25 and on Sports after; no total, margin or EPS is restated
SEAMS = {
    "Q4 FY23": {"media": (6335, 6792), "parks": (7425, 7253)},
    "FY2023": {"parks": (32998, 32549)},
    "Q1 FY24": {"media": (7293, 7842), "parks": (8736, 8545)},
    "Q2 FY24": {"media": (6625, 7225), "parks": (7776, 7646)},
    "Q3 FY24": {"media": (6690, 7207), "parks": (8326, 8198)},
    "Q1 FY26": {"media": (7467, 4850)},
    "Q2 FY26": {"media": (6952, 4534)},
    "Q3 FY26": {"media": (6579, 4308)},
    "Q4 FY26": {"media": (6038, 3980)},
}
assert seams == SEAMS, seams

# ── dividends: none to 2023; one for the second half of fiscal 2023 and one for the first half of 2024 (the rate twice the latest); then one a year, paid in two parts ──
for a_, v, quote, note in (
        (KACC[2022], 0.0, "The Company did not pay a dividend with respect to fiscal year 2020 nor fiscal year 2021 operations and has not declared or paid a dividend with respect to fiscal 2022 operations.", "no dividend declared for fiscal 2022"),
        (KACC[2023], 0.0, "The Company did not declare or pay a dividend or repurchase any of its shares in fiscal 2023, 2022 and 2021.", "no dividend declared in fiscal 2023"),
        ("24-000050", 0.60, "The Board announced a cash dividend of $0.30 per share in respect of the second half of fiscal 2023.", "$0.60 a year, twice the $0.30 for the second half of fiscal 2023"),
        ("24-000079", 0.90, "The Board also declared on February 7, 2024 a cash dividend of $0.45 per share - an increase of 50% versus the last dividend paid in January - payable July 25, 2024", "$0.90 a year, twice the $0.45 declared on 2024-02-07"),
        ("25-000059", 1.00, "In December 2024, the Company declared a cash dividend of $1.00 per share.", "$1.00 a year, declared in December 2024"),
        ("25-000154", 1.50, "The Board has declared a cash dividend of $1.50 per share, payable in two installments of $0.75", "$1.50 a year, in two installments of $0.75"),
        ("26-000065", 2.00, "We are pleased to announce that our Board of Directors has declared a dividend of $2.00 per share, payable in two installments of $1.00", "$2.00 a year, in two installments of $1.00")):
    sheet["dividends"].append({"published": pub(SID[a_]), "source": SID[a_], "annual": v, "quote": need(SID[a_], quote), "note": note})
assert [d["published"] for d in sheet["dividends"]] == sorted(d["published"] for d in sheet["dividends"])

# ── vintages ──
take = lambda sid, rx: need(sid, re.search(rx, TXT[load(sid)])[0].strip())
WORDS = {"cyclical": r"\bcyclical\w*", "cloud": r"\bcloud\b", "e-commerce": r"\be-commerce\b", "climate change": r"\bclimate change\b", "greenhouse": r"\bgreenhouse\b", "carbon": r"\bcarbon\b", "ev": r"\belectric vehicles?\b",
         "crypto": r"\bcrypto\w*|\bblockchain\b|\bdigital currenc\w+", "ai": r"\bartificial intelligence\b|\bgenerative\b", "glp": r"\bGLP-?1\b|\bobesity\b|\bsemaglutide\b"}
COUNTS = {2022: (0, 0, 0, 2, 1, 0, 0, 0, 0, 0), 2023: (0, 0, 1, 2, 0, 0, 0, 0, 4, 0), 2024: (0, 1, 1, 2, 1, 0, 0, 0, 4, 0), 2025: (2, 1, 1, 2, 0, 0, 0, 0, 4, 0), 2026: (1, 1, 1, 2, 0, 0, 0, 0, 3, 0)}
OWN = {2022: r"Disney\+ is a subscription-based DTC service with [^.]*\.", 2023: r"Disney\+ is a subscription-based DTC service with [^.]*\.", 2024: r"Disney\+ is a subscription-based DTC service with [^.]*\.",
       2025: r"Disney\+ and Hulu are subscription-based DTC services offered individually or in various bundles[^.]*\.", 2026: r"Disney\+, Hulu, Hulu Live TV and Fubo are subscription-based DTC services offered individually or in various bundles[^.]*\."}
AI = {2023: r"Rules governing new technological developments, such as developments in generative artificial intelligence \(AI\)[^.]*\.", 2024: r"Technological developments, including developments in generative AI tools that can be used to create competing low-cost content[^.]*\."}
AI[2025] = AI[2026] = AI[2024]
AMN19 = "the company's figure from fiscal 2019 also excludes the amortization of assets acquired with 21CF and Hulu, which recurs"
for y in KACC:
    sid, end = SID[KACC[y]], ENDS[(y - 2022) * 4 + 3]
    load(sid)
    need(sid, end)
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    st = sec(sid, r"(?i)^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)$", -1)
    sh = row(st, "Diluted", 3, r"(?i)^(Weighted average|Average) number of common")
    rev = row(st, "Total revenues", 3)
    eps = row(st, "Continuing operations", 3, r"^Diluted") if y < 2025 else row(st, "Diluted", 3)
    a_ = by[f"Q4 {FYL(y)}"]["fy_actual"]
    OUTY = {2020: v0.get("eps_excluded", {}).get("2020")} | ({2023: by["Q4 FY23"]["fy_actual"]["excluded_note"]} if y >= 2023 else {})
    for n in range(3):                           # the three years of the statement (the ACN FY21 rule)
        k, yy = str(y - n), y - n
        H["revenue_usd_b"][k] = r4(rev[n] / 1000)
        H["diluted_shares_m"][k], H["shares_detail"][k] = sh[n], {"printed_m": sh[n], "source": sid}
        assert yy == y or (v0["revenue_usd_b"][k], v0["diluted_shares_m"][k]) == (H["revenue_usd_b"][k], sh[n]), (sid, k, "restated")
        if yy in OUTY:
            assert eps[n] == (FIG[yy][2] if yy in FIG else -1.57), (sid, k)
            continue
        assert yy == y or v0["eps_normalized"][k] == eps[n], (sid, k, "EPS restated")
        H["eps_normalized"][k] = eps[n]
        H["eps_detail"][k] = {"printed": eps[n], "source": sid, "gaap": eps[n], "gaap_source": sid, "basis": "GAAP"}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep if n in v} for k, v in H.items()}
    assert set(keep) - set(H["eps_normalized"]) == {str(n) for n in OUTY} and len(H["eps_normalized"]) >= 8
    new_seg = y >= 2023
    names = [ENT, SP, XP, EL] if new_seg else [DMED, DPEP]
    rows_ = ROWS[sid]
    a = next(j for j in range(sec(sid, r"(?i)^CONSOLIDATED RESULTS$")[1], len(rows_)) if norm(rows_[j]).startswith(names[0] + " |"))
    rv = {n: cells(need(sid, rows_[a + i]))[1] for i, n in enumerate(names) if cells(rows_[a + i])[0] == n}
    assert list(rv) == names and all(len(v) >= 2 for v in rv.values()), (sid, rv)
    lic = [1023.0 if y - i == 2022 else 0.0 for i in (0, 1)]
    assert all(sum(v[i] for v in rv.values()) - lic[i] == rev[i] for i in (0, 1)), (sid, "segments")
    g = [[n, v[0], pct(v[1], v[0])] for n, v in rv.items() if n != EL]
    pt = row(sec(sid, r"(?i)^CONSOLIDATED RESULTS$"), r"Income (?:from continuing operations )?before income taxes", 2)[0]
    assert (H["revenue_usd_b"][str(y)], H["eps_normalized"].get(str(y)), H["diluted_shares_m"][str(y)], eps[0], round(pt / rev[0] * 100, 2), g) == \
           (a_["revenue_usd_b"], a_["eps_normalized"], a_["diluted_shares_m"], a_["eps_reported"], a_["pretax_margin"], a_["groups"]), (sid, "the release and the 10-K")
    for d in H["eps_detail"].values():
        assert 0.5 < d["gaap"] / d["printed"] < 2, sid
    ten_k = SRC[sid][3]
    count = dict(zip(WORDS, (len(re.findall(rx, TXT[sid], re.I)) for rx in WORDS.values())))
    assert tuple(count.values()) == COUNTS[y], (sid, count)
    cl = f"the {ten_k} does not use the word cloud" if not count["cloud"] else f"the {ten_k} uses the word cloud once, of systems the company itself uses: '{take(sid, r'We also use computer and cloud-based systems[^.]*').rstrip('.')}'"
    ec = f"the {ten_k} does not use the word e-commerce" if not count["e-commerce"] else f"the {ten_k} uses the word e-commerce once, in an officer's earlier career"
    et = f"the {ten_k} names climate change as a cause of bad weather and a subject of rules, and no reserves or refining"
    ai = f"the {ten_k} does not name artificial intelligence" if y == 2022 else f"the {ten_k} names generative AI as a matter of rules{', rights and competition' if y > 2023 else ' and rights'} for its content, none of the products in that scope: '{take(sid, AI[y]).rstrip('.')}'"
    who = take(sid, r"is a diversified worldwide entertainment company with operations in [^.]*\.")
    risks = [take(sid, r"Declines in (?:U\.S\., global and regional )?economic conditions, such as.*?reducing our revenue and earnings\." if y > 2022 else r"(?:A decline|Declines) in economic (?:activity|conditions).*?reducing our revenue and earnings\."),
             take(sid, r"Changes in technology(?:,| and) in consumer consumption patterns[^.]*\." if y > 2022 else r"Changes in technology and in consumer consumption patterns[^.]*\.")]
    trend, own = take(sid, r"These developments have impacted the business model[^.]*\." if y > 2022 else r"This trend has impacted the business model[^.]*\."), take(sid, OWN[y])
    src = sorted({x for d in H["eps_detail"].values() for x in (d["source"], d["gaap_source"])} | {d["source"] for d in H["shares_detail"].values()} - {sid}, key=lambda s_: int(s_[2:]), reverse=True)
    as_rep = [yy for yy, d in H["eps_detail"].items() if d["basis"] == "GAAP"]
    listed = ", ".join(f"{yy} ${d['printed']:.2f} (${d['gaap']:.2f} reported)" for yy, d in H["eps_detail"].items() if d["basis"] != "GAAP")
    norm_ = v0["normalization"].split(": ")[0] + ": " + listed + f"; {', '.join(as_rep[:-1])} and {as_rep[-1]} as reported, because {AMN19}"
    norm_ += "".join(f"; {yy} is excluded: {x}" for yy, x in OUTY.items())
    dur = "DURABLE, the default for a company whose 10-K does not call its business cyclical" + (", only the advertising patterns of its networks and services" if count["cyclical"] else "")
    v = {"published": pub(sid), "doc": ten_k, "tenk": ten_k.replace(" Form", ""), "sources": [sid] + [x for x in src if x != sid], "fy_label": FYL(y), "company": "The Walt Disney Company", "exchange": "NYSE", "symbol": "DIS",
         "business_line": "entertainment (" + ", ".join(n for n in names if n != EL) + ")", **H, "eps_excluded": {str(yy): x for yy, x in OUTY.items()}, "normalization": norm_,
         "one_off_test": {**{k: x for k, x in v0.get("one_off_test", {}).items() if k in keep}, **{str(yy): x for yy, x in ONCE.items() if yy <= y}},
         "fiscal_year_ends": {**v0["fiscal_year_ends"], str(y): dt.datetime.strptime(end, "%B %d, %Y").date().isoformat()},
         "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a_["pretax_margin"], "prev_fy_pretax_margin_note": a_["pretax_margin_note"], "tax_rate": a_["tax_rate"], "tax_note": f"{a_['tax_note']} ({sid})",
         "groups": g, "groups_basis": a_["groups_basis"].split(" (")[0] + f" ({sid})",
         "theme_readings": {"CLOUD": cl, "ECOMMERCE": ec, "STREAMING": {"trend": trend, "own": own}, "ENERGY_TRANSITION": et, "EV": f"the {ten_k} does not name electric vehicles",
                            "CRYPTO": f"the {ten_k} names neither cryptocurrency nor blockchain", "GENAI": ai, "GLP1": f"the {ten_k} does not name these drugs"},
         "why": f"{dur} ({ten_k}): The Walt Disney Company '{who.rstrip('.')}'. Its risk factors: '{risks[0].rstrip('.')}'; '{risks[1].rstrip('.')}'"}
    sheet["history_vintages"].append(v)
    rid = {2022: SID["23-000203"], 2026: SID["26-000067"]}.get(y)      # the 8-Ks that recast the last 10-K's segments (the TGT rule); no consolidated figure changes
    if rid:
        load(rid)
        got = {}
        for line in ROWS[rid]:                   # the last column of each year's table is the recast, the latest year first in one filing and second in the other
            l_, v_ = cells(line)
            l_ = re.sub(NOTE + "$", "", l_)
            if l_ in (ENT, SP, XP, EL) and len(v_) in (4, 5) and re.search(r"\|", norm(line)) and not norm(line).startswith(l_ + " | Year"):
                got.setdefault(l_, []).append((v_[-1], line))
        want = {ENT: (39569, 36489), SP: (17270, 15960), XP: (28085, 15961), EL: (-1179, -992)} if y == 2022 else {ENT: (50273, 46020), SP: (18632, 17672), XP: (35855, 32602), EL: (-2416, -1869)}
        for n, vals in want.items():
            for x in vals:
                need(rid, next(line for z, line in got[n] if z == x))
        assert all(sum(v_[i] for v_ in want.values()) - lic[i] == rev[i] for i in (0, 1)), (rid, "segments")
        gg = [[n, float(x[0]), pct(x[1], x[0])] for n, x in want.items() if n != EL]
        sheet["history_vintages"].append({**json.loads(json.dumps(v)), "published": pub(rid), "doc": SRC[rid][3], "sources": [rid] + v["sources"], "business_line": f"entertainment ({ENT}, {SP}, {XP})",
                                          "groups": gg, "groups_basis": f"{FYL(y)} revenue by segment, before eliminations, $M ({rid})", "why": v["why"] + (f". An 8-K then recast its segments: {ENT}; {SP}; {XP}" if y == 2022 else f". An 8-K of the same day moves merchandise licensing and publishing from {XP} to {ENT} from the first quarter of fiscal 2027")})
        if y == 2026:
            need(rid, "Shift of Disney Consumer Products Businesses to Entertainment")

# ── prices: the 10-Qs' average prices paid for shares against Yahoo's daily ranges ──
diffs = []
for sid in [s for s in SRC if s.startswith("P2")] + [SID[KACC[y]] for y in (2022, 2024, 2025, 2026)]:
    for line in ROWS[load(sid)]:
        m_ = re.match(r"(\w+ \d+, \d{4}) ?[-–] ?(\w+ \d+, \d{4}) \| [\d,]+ \| \$? ?([\d.]+) \|", norm(line))
        if m_:
            need(sid, line)
            a, b = (dt.datetime.strptime(m_[i], "%B %d, %Y").date().isoformat() for i in (1, 2))
            c = [PX[d] for d in DAYS if a <= d <= b]
            assert min(x[1] for x in c) <= float(m_[3]) <= max(x[0] for x in c), (sid, a, m_[3])
            diffs.append((round(float(m_[3]) / (sum(x[2] for x in c) / len(c)) * 100 - 100, 2), a[:7]))
print(f"prices: {len(diffs)} monthly average prices paid, each inside the month's range; largest differences from the mean close:", sorted(diffs, key=lambda d: -abs(d[0]))[:4])
assert len(diffs) == 35 and max(abs(d[0]) for d in diffs) < 6       # November 2024: bought after a jump inside the month

text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2022.json"), "w"), ensure_ascii=False, indent=1)
print(f"{sum(map(len, CHECK.values()))} strings on the checklist")
for p in out:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "media_pct", "parks_pct", "seg_margin_bp", "op_margin_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "net_debt_m")), p["lines"]["media"], "|", p["outlook"][:90])
for v in sheet["history_vintages"][-7:]:
    print(v["published"], v["fy_label"], v["eps_normalized"], v["tax_rate"], v["prev_fy_pretax_margin"], v["groups"], v["sources"][:3])
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
