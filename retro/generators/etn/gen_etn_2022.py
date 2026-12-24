#!/usr/bin/env python3
"""
Extend retro/facts/ETN.json (Eaton Corporation plc, NYSE: ETN) with 2022-2026, asserting every 2008-2021 fact unchanged (retro/README.md,
"ETN 2022-2026"). The readers are gen_etn.py's own code, taken from its source.

    python3 retro/tools/edgar.py index 1551182 PLC
    python3 retro/tools/edgar.py fetch 1551182 PLC --from 2022-01-01 --to 2026-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/etn/gen_etn_2022.py PLC       # -> retro/facts/ETN.json, PLC/checklist_etn_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py PLC/checklist_etn_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_etn_2018.py writes. To rebuild from
nothing, run gen_etn.py, gen_etn_2010.py, gen_etn_2014.py, gen_etn_2018.py, then this file. Every figure is read from its own row by label. Asserted:
the lines of each statement add to pre-tax income; the segments add to net sales, and the total segment margin is the one the release states;
each year-ago quarter equals that quarter's own release; the quarters add to the year; each full year agrees between the release and the 10-K; each
guided range is the one in the release's sentence or bullet and in its reconciliation; the years two 10-Ks share agree; the average prices of the
fourth-quarter repurchases lie inside Yahoo's range of the month. Only filings dated to 2026-12-18 are read.

The 10-Ks print three years: an older year stays as the last 10-K that reports it prints it (the ACN rule on 10-Ks without selected data).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_etn.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = lambda a, b: exec(compile(_part(a, b), os.path.join(HERE, "gen_etn.py"), "exec"), globals())
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "24c7895a473729c18345a3c967cd3d27e155a74e504260a4e1a0cef910296606"
_run("import datetime as dt", "# ── sources: accession")
R8 = "results (8-K)"
q_ = lambda n, y, what="": f"the Q{n} FY{y} print and the FY{y} guide{what}"
SRC = {   # id: accession, form folder, title, what it supports
    "ET97": ("0001157523-22-000149", "eightk", f"Q4 and full-year 2021 {R8}", "the Q4 FY2021 print, the FY2021 figures and the FY2022 guide"),
    "ET98": ("0001551182-22-000004", "tenk", "FY2021 Form 10-K", "the FY2021 history vintage: 2019-2021; the business and risk sentences; the $0.81 dividend"),
    "ET99": ("0001157523-22-000535", "eightk", f"Q1 2022 {R8}", q_(1, 2022)),
    "ET100": ("0001157523-22-000983", "eightk", f"Q2 2022 {R8}", q_(2, 2022)),
    "ET101": ("0001157523-22-001451", "eightk", f"Q3 2022 {R8}", q_(3, 2022)),
    "ET102": ("0001157523-23-000204", "eightk", f"Q4 and full-year 2022 {R8}", "the Q4 FY2022 print, the FY2022 figures and the FY2023 guide"),
    "ET103": ("0001551182-23-000004", "tenk", "FY2022 Form 10-K", "the FY2022 history vintage: 2020-2022; the business and risk sentences; the $0.86 dividend"),
    "ET104": ("0001157523-23-000671", "eightk", f"Q1 2023 {R8}", q_(1, 2023)),
    "ET105": ("0001157523-23-001199", "eightk", f"Q2 2023 {R8}", q_(2, 2023)),
    "ET106": ("0001157523-23-001583", "eightk", f"Q3 2023 {R8}", q_(3, 2023)),
    "ET107": ("0001157523-24-000149", "eightk", f"Q4 and full-year 2023 {R8}", "the Q4 FY2023 print, the FY2023 figures and the FY2024 guide"),
    "ET108": ("0001551182-24-000006", "tenk", "FY2023 Form 10-K", "the FY2023 history vintage: 2021-2023; the business and risk sentences; the $0.94 dividend"),
    "ET109": ("0001551182-24-000010", "eightk", f"Q1 2024 {R8}", q_(1, 2024, ", with a segment margin range")),
    "ET110": ("0001551182-24-000033", "eightk", f"Q2 2024 {R8}", q_(2, 2024)),
    "ET111": ("0001551182-24-000038", "eightk", f"Q3 2024 {R8}", q_(3, 2024)),
    "ET112": ("0001551182-25-000003", "eightk", f"Q4 and full-year 2024 {R8}", "the Q4 FY2024 print, the FY2024 figures and the FY2025 guide"),
    "ET113": ("0001551182-25-000006", "tenk", "FY2024 Form 10-K", "the FY2024 history vintage: 2022-2024; the business and risk sentences; the $1.04 dividend"),
    "ET114": ("0001551182-25-000011", "eightk", f"Q1 2025 {R8}", q_(1, 2025)),
    "ET115": ("0001551182-25-000025", "eightk", f"Q2 2025 {R8}", q_(2, 2025, "; the agreed purchase of Ultra PCS")),
    "ET116": ("0001551182-25-000033", "eightk", f"Q3 2025 {R8}", q_(3, 2025, "; the agreed purchase of Boyd Thermal")),
    "ET117": ("0001140361-26-002286", "eightk", "plan to spin off the Mobility Group (8-K)", "the planned spin-off of the vehicle businesses and the Ultra PCS purchase closed (display only)"),
    "ET118": ("0001551182-26-000002", "eightk", f"Q4 and full-year 2025 {R8}", "the Q4 FY2025 print, the FY2025 figures and the FY2026 guide"),
    "ET119": ("0001551182-26-000007", "tenk", "FY2025 Form 10-K", "the FY2025 history vintage: 2023-2025; the business and risk sentences; the $1.10 dividend"),
    "ET120": ("0001140361-26-008836", "eightk", "notes issued (8-K)", "the notes sold to pay for Boyd Thermal (display only)"),
    "ET121": ("0001551182-26-000010", "eightk", f"Q1 2026 {R8}", q_(1, 2026, "; the Boyd Thermal purchase closed; the Mobility segment")),
    "ET122": ("0000950142-26-001733", "eightk", "agreement to combine the Mobility Group with Dana (8-K)", "the agreed combination of the vehicle businesses with Dana (display only)"),
    "ET123": ("0001551182-26-000027", "eightk", f"Q2 2026 {R8}", q_(2, 2026)),
    "ET124": ("0001551182-26-000034", "eightk", "FY2025 financial statements recast for the new segments (8-K)", "the FY2025 history vintage with 2023-2025 segment sales on the segments of 2026"),
    "ET125": ("0001551182-26-000037", "eightk", f"Q3 2026 {R8}", q_(3, 2026, "; the agreed purchase of COL Group")),
}
MAIN = {"ET120"}                             # the 8-K's own document, not its exhibit
_run("FILE, TXT, ROWS, CHECK", "def load(doc)")
N = lambda sid: int(sid[2:])


def load(doc):
    """The filing's document (the 10-K, the 8-K, the release or the recast statements), converted to rows."""
    if doc not in TXT:
        acc, folder = SRC[doc][:2]
        fs = glob.glob(os.path.join(DIR, folder, acc, ("10-K__*" if folder == "tenk" else "8-K__*" if doc in MAIN else "EX-99*__*") + ".rows.txt"))
        assert len(fs) == 1, (doc, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[doc], TXT[doc], ROWS[doc], NATIVE[doc] = fs[0], norm(t), t.splitlines(), False
    return doc


_run("def need(doc, s)", "PX = prices()")
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
assert hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_etn_2018.py's sheet"

SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET_)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Eaton Corporation plc, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/1551182/{acc.replace('-', '')}/{r[4]}", "supports": supports}
    assert RANGE_START <= day <= RANGE_END, (sid, day)
seen = [v["published"] for v in SOURCES.values()]
assert seen == sorted(seen)
pub = lambda sid: SOURCES[sid]["published"]
r4 = lambda v: round(v, 4)
money = lambda v: f"{v:.2f}"
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
m = lambda x, s: x / s * 100


def opt(s, label, n, span):
    """A line the statement has only in some periods: zeros where it is absent."""
    if any(re.fullmatch(label, norm(l.split(" | ")[0]), re.I) for l in ROWS[s[0]][s[1]:s[1] + span]):
        return get(s, label, n, None, span)
    return [0.0] * n


OTH = r"Other (?:income|expense)(?: \((?:income|expense)\))? - net"
GAIN = r"Gain on sale of business(?:es)?"
COST = ("cogs", "sga", "rd", "int", "oth")
EPS_ROW = "Net income per share attributable to Eaton ordinary shareholders - diluted"
EPS_HEAD = r"^Net income per share attributable to Eaton ordinary shareholders$"
SH_HEAD = r"^Weighted-average number of ordinary shares outstanding$"

# ── the annual history: the three years each 10-K's statement of income prints; older years as the last 10-K that reports them ──
TEN, STM, TEN_K = {}, {}, {"ET98": 2021, "ET103": 2022, "ET108": 2023, "ET113": 2024, "ET119": 2025, "ET124": 2025}
prior = sheet["history_vintages"][-1]
assert prior["fy_label"] == "FY20"
FROM = {2012: "ET68", 2013: "ET74", 2014: "ET79", 2015: "ET86", 2016: "ET93", 2017: "ET93", 2018: "ET93", 2019: "ET93", 2020: "ET93"}
DOC = {"ET68": "FY2016", "ET74": "FY2017", "ET79": "FY2018", "ET86": "FY2019", "ET93": "FY2020", "ET98": "FY2021", "ET103": "FY2022", "ET108": "FY2023", "ET113": "FY2024"}
KEEP = {y: dict(sales=round(prior["revenue_usd_b"][str(y)] * 1000, 1), eps=prior["eps_normalized"][str(y)], sh=prior["diluted_shares_m"][str(y)], src=s) for y, s in FROM.items()}
for sid, last in TEN_K.items():
    load(sid)
    i0 = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"Cost of products sold \| [\d,]+ \| [\d,]+ \| [\d,]+$", norm(l)))
    s = (sid, i0 - 2)
    assert f"| {last} | {last - 1} | {last - 2}" in norm(ROWS[sid][i0 - 2]), (sid, ROWS[sid][i0 - 2])
    g = lambda lab, after=None: get(s, lab, 3, after, 24)
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling and administrative expense"), rd=g("Research and development expense"), gain=opt(s, GAIN, 3, 14),
             int=g("Interest expense - net"), oth=g(OTH), pt=g("Income before income taxes"), tax=g("Income tax expense"), inc=g("Net income attributable to Eaton ordinary shareholders"),
             eps=g("Diluted", EPS_HEAD), sh=g("Diluted", SH_HEAD))
    for i in range(3):
        y = last - i
        assert abs(d["sales"][i] + d["gain"][i] - sum(d[k][i] for k in COST) - d["pt"][i]) <= 2, (sid, y, d)
        new = dict(sales=d["sales"][i], pt=d["pt"][i], inc=d["inc"][i], eps=d["eps"][i], sh=d["sh"][i], src=sid)
        if y in KEEP:
            assert all(KEEP[y][k] == new[k] for k in ("sales", "eps", "sh")), (sid, y, KEEP[y], new, "a later 10-K changes an earlier year")
        KEEP[y] = new
        STM.setdefault(sid, {})[y] = dict(sales=d["sales"][i], op=d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i], pt=d["pt"][i], tax=d["tax"][i])
    TEN[sid] = {y: dict(KEEP[y]) for y in range(last - 9, last + 1)}

# ── prints ──
Y_ORG = "The sales increase consisted of {}% growth in organic sales"
UQ = {   # organic growth of the quarter, as the release states it, and the segment margin it states
    "ET97": (Y_ORG.format(6) + " and 7% growth from acquisitions, which was partially offset by 10% from the divestiture of the Hydraulics business and 1% from negative currency translation.", 6, 19.3),
    "ET99": (Y_ORG.format(10) + " and 6% growth from acquisitions, which was partially offset by 12% from the divestiture of the Hydraulics business and 1% from negative currency translation.", 10, 18.8),
    "ET100": ("Organic sales were up 11% and acquisitions added 2%, which was offset by 11% from the divestiture of the Hydraulics business and 2% from negative currency translation.", 11, 20.1),
    "ET101": ("Organic sales were up 15% and acquisitions added 1%, which was partially offset by 4% from the divestiture of the Hydraulics business and 4% from negative currency translation.", 15, 21.2),
    "ET102": ("Organic sales were up 15% and acquisitions added 1%, which was partially offset by 4% from negative currency translation.", 15, 20.8),
    "ET104": ("Organic sales were up 15%, which was partially offset by 2% from negative currency translation.", 15, 19.7),
    "ET105": ("Sales in the quarter were $5.9 billion, a quarterly record and up 13% from the second quarter of 2022, driven entirely by organic sales growth.", 13, 21.6),
    "ET106": ("Organic sales were up 9%, and positive currency translation added 2%.", 9, 23.6),
    "ET107": ("Sales in the quarter were $6.0 billion, a record and up 11% from the fourth quarter of 2022, driven by 10% organic sales growth and 1% foreign exchange.", 10, 22.8),
    "ET109": ("Sales in the quarter were $5.9 billion, a first quarter record and up 8% from the first quarter of 2023, driven entirely by organic sales growth.", 8, 23.1),
    "ET110": ("Organic sales were up 9%, which was partially offset by 1% from negative currency translation.", 9, 23.7),
    "ET111": ("Sales in the quarter were $6.3 billion, a third quarter record and up 8% from the third quarter of 2023, driven entirely by organic sales growth.", 8, 24.3),
    "ET112": ("Organic sales were up 6%, which was partially offset by 1% from negative currency translation.", 6, 24.7),
    "ET114": ("Organic sales were up 9%, which was partially offset by 2% from negative currency translation.", 9, 23.9),
    "ET115": (Y_ORG.format(8) + ", 2% growth from acquisitions, and 1% from positive currency translation.", 8, 23.9),
    "ET116": (Y_ORG.format(7) + " and 3% growth from acquisitions.", 7, 25.0),
    "ET118": (Y_ORG.format(9) + ", 2% growth from acquisitions and 2% growth from foreign exchange.", 9, 24.9),
    "ET121": (Y_ORG.format(10) + ", 4% growth from acquisitions and 3% growth from foreign exchange.", 10, 22.7),
    "ET123": (Y_ORG.format(14) + " and 7% growth from acquisitions.", 14, 23.1),
    "ET125": (Y_ORG.format(19) + ", 8% growth from acquisitions, and 1% growth from foreign exchange.", 19, 25.3),
}
S5 = ["Electrical Americas", "Electrical Global", "Aerospace", "Vehicle", "eMobility"]
SH_ = S5[:2] + ["Hydraulics"] + S5[2:]
S4 = S5[:3] + ["Mobility"]
SEGS = lambda sid: S4 if N(sid) >= 121 else S5 if N(sid) >= 104 else SH_          # the business sold in August 2021 stays a line while its year-ago sales are shown
PRINTS = [(f"Q{q} FY{y}", s) for (q, y), s in zip([(4, 21)] + [(q, y) for y in (22, 23, 24, 25) for q in (1, 2, 3, 4)] + [(1, 26), (2, 26), (3, 26)], UQ)]
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
IC, RP = r"Excluding acquisition and divestiture charges(?: \(income\))?, after-tax", r"Excluding restructuring program charges(?: \(income\))?, after-tax"


def statement(sid, j, n):
    """A release's statement of income, columns j (the period) and j + 1 (the year-ago one) of n."""
    s = sec(sid, r"^Consolidated Statements of Income$")
    g = lambda lab, after=None: get(s, lab, n, after, 45)[j:j + 2]
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling and administrative expense"), rd=g("Research and development expense"), gain=opt(s, GAIN, n, 14)[j:j + 2],
             int=g("Interest expense - net"), oth=g(OTH), pt=g("Income before income taxes"), ni=g("Net income attributable to Eaton ordinary shareholders"), tax=g("Income tax expense"),
             eps=g("Diluted", EPS_HEAD), sh=g("Diluted", SH_HEAD))
    for i in (0, 1):
        assert abs(d["sales"][i] + d["gain"][i] - sum(d[k][i] for k in COST) - d["pt"][i]) <= 2, (sid, j, i, d)
        assert abs(d["ni"][i] / d["sh"][i] - d["eps"][i]) < 0.0101, (sid, j, i, d)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i] for i in (0, 1)]
    return d


def segments(sid, j, n):
    s = sec(sid, r"^Business Segment Information$")
    v = {x: get(s, re.escape(x), n, r"^Net sales$", 16)[j:j + 2] for x in SEGS(sid) if x != "Hydraulics" or any(l.startswith("Hydraulics |") for l in ROWS[sid][s[1]:s[1] + 14])}
    return {x: a for x, a in v.items() if any(a)}, get(s, "Total segment operating profit", n, None, 30)[j:j + 2]


gro = lambda v: pct(v[1], v[0])
seg = lambda g: ", ".join(f"{x} {gro(v):+.1f}%" if v[0] else f"{x} none (${v[1]:,.0f}M a year earlier)" for x, v in g.items())
sgn = lambda v: f"${v:.0f}M" if v >= 0 else f"income of ${-v:.0f}M"
out, by = [], {p["quarter"]: p for p in sheet["prints"]}
SEGM = {}                                              # full year -> total segment margin, percent
for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    ly = f"Q{q} FY{(fy - 1) % 100:02d}"
    n = 2 if q == 1 else 4
    d = statement(sid, 0, n)
    sg, sp = segments(sid, 0, n)
    assert all(abs(sum(v[i] for v in sg.values()) - d["sales"][i]) <= 2 for i in (0, 1)), (sid, "segments", sg)
    oq, og, sm = UQ[sid]
    need(sid, oq)
    assert abs(m(sp[0], d["sales"][0]) - sm) < 0.06 and re.search(rf"[Ss]egment margins (?:of|were|were a record) {sm:.1f}%", TXT[sid]), (sid, "segment margin", m(sp[0], d["sales"][0]), sm)
    rs = sec(sid, r"^Reconciliation of net income")
    ic, rp = get(rs, IC, 2, None, 12), get(rs, RP, 2, None, 12)
    extra = f"; restructuring program{' charges' if rp[0] >= 0 else ': net'} {sgn(rp[0])} after tax vs {sgn(rp[1])}{' of charges' if rp[0] < 0 else ''}"
    of = lambda x: "a $24M pre-tax gain added on the hydraulics business sold in 2021" if x == 24 else f"a ${x:,.0f}M pre-tax gain on the hydraulics business sold"
    if d["gain"][0]:
        extra += f"; as reported, with {of(d['gain'][0])}"
    if d["gain"][1]:
        extra += f"; the year-ago quarter is as reported, with {of(d['gain'][1])}"
    if sid == "ET121":
        need(sid, "During the first quarter of 2026, Eaton re-segmented certain business segments due to a reorganization of the Company's businesses.")
        extra += "; the Mobility segment joins the former Vehicle and eMobility segments"
    b = sec(sid, r"^Condensed Consolidated Balance Sheets$")
    cash, sti, std, cpl, ltd = (get(b, x, 2)[0] for x in ("Cash", "Short-term investments", "Short-term debt", "Current portion of long-term debt", "Long-term debt"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "rd", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["organic_pct"] = og
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i], d["sales"][i]) for i in (0, 1)]
    now = f"charges of {sgn(ic[0])} after tax" if ic[0] > 0 else f"net {sgn(ic[0])} after tax"
    nq, ny = q % 4 + 1, fy + (q == 4)
    ol = (f"For the {ORD[nq]} quarter of {ny}, the company anticipates organic growth of " if N(sid) < 109 else f"For the {ORD[nq]} quarter of {ny}, the company anticipates: •Organic growth of ")
    ol = need(sid, re.search(re.escape(ol) + r"[\d.]+-[\d.]+%", TXT[sid]).group(0))        # the same sentence of every release: nothing picked
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "organic_pct": og, "organic_quote": oq, "markets_pct": None,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": d["eps"][0], "eps_q_prior": d["eps"][1], "eps_pct": pct(d["eps"][1], d["eps"][0]), "segments_note": seg(sg),
         "items_note": f"segment margin {sm:.1f}%; {'acquisition and divestiture charges' if ic[0] >= 0 else 'acquisitions and divestitures: net'} {sgn(ic[0])} after tax vs {sgn(ic[1])}{' of charges' if ic[0] < 0 else ''}{extra}",
         "integration_m": ic, "integration_label": "acquisition and divestiture charges",
         "integration_text": f"Acquisitions and divestitures — {now} in {qn}, {('charges of ' if ic[0] < 0 else '') + sgn(ic[1]) if ic[1] else 'none'} a year earlier",
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + cpl + ltd - cash - sti, "net_debt_date": f"{QEND[q]}, {fy}",
         "outlook": ol.replace(": •Organic", ": Organic"), "next_print": f"Q{nq} FY{ny % 100:02d} results (the next quarterly release)"}
    ago = by[ly]
    for x, v in (("sales", d["sales"][1]), ("pt", d["pt"][1])):
        assert abs(ago["raw"][x] - v) <= 1, (qn, "year-ago", x, ago["raw"][x], v)
    assert abs(ago["eps_q"] - d["eps"][1]) < 0.0101, (qn, "year-ago EPS", ago["eps_q"], d["eps"][1])
    if q == 4:
        a = statement(sid, 2, 4)
        fyl = f"FY{fy % 100:02d}"
        ag, asp = segments(sid, 2, 4)
        assert all(abs(sum(v[i] for v in ag.values()) - a["sales"][i]) <= 2 for i in (0, 1)), (sid, "full-year segments")
        SEGM[fy] = round(m(asp[0], a["sales"][0]), 2)
        assert abs(float(re.search(rf"Segment margins of ([\d.]+)% for {fy}", TXT[sid]).group(1)) - SEGM[fy]) < 0.06, (sid, SEGM[fy])
        p["fy_actual"] = {"fy": fy, "fy_label": fyl, "eps_normalized": a["eps"][0], "revenue_usd_b": r4(a["sales"][0] / 1000), "diluted_shares_m": a["sh"][0],
                          "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0], a["sales"][0]), 2), "pretax_margin_note": f"income before income taxes, ${a['pt'][0]:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(a["tax"][0] / a["pt"][0]), "tax_note": f"${a['tax'][0]:,.0f}M on the same income", "segment_margin": SEGM[fy],
                          "groups": [[x + (" (sold)" if x == "Hydraulics" else ""), v[0], gro(v)] for x, v in ag.items() if v[0]], "groups_basis": f"FY{fy % 100:02d} segment net sales, $M ({sid})"}
        ytd = [by[f"Q{i} FY{fy % 100:02d}"] for i in (1, 2, 3)] + [p]
        assert abs(sum(x["raw"]["sales"] for x in ytd) - a["sales"][0]) <= 3 and abs(sum(x["raw"]["pt"] for x in ytd) - a["pt"][0]) <= 3, (qn, "the quarters add to the year")
    by[qn] = p
    out.append(p)

# ── one-off test (the AAPL FY2002 rule and its mirror): the reported EPS of 2021-2025 against EPS without the deal and restructuring items ──
ONE_OFF = dict(prior["one_off_test"])
for sid, y, note in (("ET97", 2021, "acquisition and divestiture charges, net of the gain on the hydraulics business ($0.23 a share), and the restructuring program ($0.15)"),
                     ("ET102", 2022, "acquisition and divestiture charges ($0.37 a share) and the restructuring program ($0.07)"),
                     ("ET107", 2023, "acquisition and divestiture charges ($0.10 a share) and the restructuring program ($0.11)"),
                     ("ET112", 2024, "acquisition and divestiture charges ($0.06 a share) and the restructuring program ($0.40)"),
                     ("ET118", 2025, "acquisition and divestiture charges ($0.37 a share) and the restructuring program ($0.26)")):
    rs = sec(sid, r"^Reconciliation of net income")
    a, c = (get(rs, x.replace("Excluding ", "Excluding per share impact of "), 4, None, 14)[2] for x in (IC, RP))
    assert f"(${a:.2f} a share)" in note and f"(${c:.2f})" in note, (sid, a, c)
    t = TEN[next(k for k, v in TEN_K.items() if v == y)][y]
    ONE_OFF[str(y)] = {"source": sid, "item_m": float(-round((a + c) * t["sh"])), "income_m": t["inc"], "note": note}
for y, x in ONE_OFF.items():
    assert 0.5 < x["income_m"] / (x["income_m"] - x["item_m"]) < 2, (y, x)


# ── guides: each range in the release's words and in the reconciliation of its Note 1 ──
A21 = ["adjusted earnings per share", "before intangible amortization and acquisition, divestiture and restructuring charges"]
R_ = lambda v, d=0: f"{v[0]:g}-{v[1]:g}%"
GD = {   # release: year, organic growth for the year (None: not restated), for the next quarter, net income per share, adjusted, segment margin (None: not in the release)
    "ET97": (2022, [7, 9], [7, 9], [6.05, 6.45], [7.30, 7.70], None),
    "ET99": (2022, [9, 11], [9, 11], [5.99, 6.39], [7.32, 7.72], None),
    "ET100": (2022, [11, 13], [13, 15], [5.99, 6.39], [7.36, 7.76], None),
    "ET101": (2022, None, [13, 15], [6.00, 6.10], [7.51, 7.61], None),
    "ET102": (2023, [7, 9], [8, 10], [6.91, 7.31], [8.04, 8.44], None),
    "ET104": (2023, [9, 11], [10, 12], [7.18, 7.38], [8.30, 8.50], None),
    "ET105": (2023, None, [9, 11], [7.46, 7.66], [8.65, 8.85], None),
    "ET106": (2023, [11, 12], [8, 10], [7.79, 7.89], [8.95, 9.05], None),
    "ET107": (2024, [6.5, 8.5], [6, 8], [8.69, 9.09], [9.95, 10.35], None),
    "ET109": (2024, [7, 9], [6.5, 8.5], [8.95, 9.35], [10.20, 10.60], [22.8, 23.2]),
    "ET110": (2024, [8, 9], [8, 9], [9.38, 9.48], [10.65, 10.75], [23.3, 23.7]),
    "ET111": (2024, None, [6, 7], [9.47, 9.53], [10.75, 10.81], [23.5, 23.9]),
    "ET112": (2025, [7, 9], [5.5, 7.5], [10.60, 11.00], [11.80, 12.20], [24.4, 24.8]),
    "ET114": (2025, [7.5, 9.5], [6, 8], [10.29, 10.69], [11.80, 12.20], [24.0, 24.4]),
    "ET115": (2025, [8.5, 9.5], [8, 9], [10.41, 10.61], [11.97, 12.17], [24.1, 24.5]),
    "ET116": (2025, [8.5, 9.5], [10, 12], [10.29, 10.49], [11.97, 12.17], [24.1, 24.5]),
    "ET118": (2026, [7, 9], [5, 7], [11.57, 12.07], [13.00, 13.50], [24.6, 25.0]),
    "ET121": (2026, [9, 11], [9, 11], [10.88, 11.33], [13.05, 13.50], [24.1, 24.5]),
    "ET123": (2026, [11, 13], [13.5, 15.5], [10.36, 10.56], [13.40, 13.60], [24.1, 24.5]),
    "ET125": (2026, [13, 15], [13, 15], [10.39, 10.49], [13.70, 13.80], [24.1, 24.5]),
}
SAYS = {   # the sentence on the year where the release writes sentences (to January 2024)
    "ET97": "For full year 2022, the company expects organic growth of 7-9% and adjusted earnings per share to be between $7.30 and $7.70,",
    "ET99": "For the full year 2022, the company is increasing its organic growth guidance from 7-9% to 9-11% and raising adjusted earnings per share to between $7.32 and $7.72.",
    "ET100": "For the full year 2022, the company is raising its organic growth guidance from 9-11% to 11-13% and raising adjusted earnings per share to between $7.36 and $7.76.",
    "ET101": "The company reaffirms its full year adjusted earnings per share guidance midpoint of $7.56.",
    "ET102": "For the full year 2023, the company expects organic growth of 7-9% and adjusted earnings per share to be between $8.04 and $8.44,",
    "ET104": "For the full year 2023, the company is increasing its organic growth guidance from 7-9% to 9-11% and raising adjusted earnings per share to between $8.30 and $8.50,",
    "ET105": "The company raised its full year adjusted earnings per share guidance to between $8.65 and $8.85,",
    "ET106": "The company narrowed full year organic growth guidance to a range of 11% to 12%, up 50 basis points at the midpoint, and raised adjusted earnings per share guidance to between $8.95 and $9.05,",
    "ET107": "For the full year 2024, the company expects organic growth of 6.5-8.5% and adjusted earnings per share to be between $9.95 and $10.35,",
}
assert list(GD) == list(UQ)
GUIDES = []
for sid, (fy, org, qorg, eps, adj, seg_m) in GD.items():
    p = next(x for x in out if x["source"] == sid)
    nq = p["q"] % 4 + 1
    assert fy == p["fy"] + (p["q"] == 4)
    row = next(l for l in ROWS[load(sid)] if l.startswith(EPS_ROW) and l.count(" - $") == 2)              # the next quarter's range, then the year's
    lo_hi = [[float(x) for x in re.findall(r"\$([\d.]+)", c)] for c in row.split(" | ")[1:]]
    aj = next(l for l in ROWS[sid] if l.startswith("Adjusted earnings per ordinary share") and l.count(" - $") == 2)
    assert lo_hi[1] == eps and [float(x) for x in re.findall(r"\$([\d.]+)", aj.split(" | ")[2])] == adj, (sid, row, aj)
    assert qorg == [float(x) for x in re.search(r"([\d.]+)-([\d.]+)%$", p["outlook"]).groups()], (sid, p["outlook"])
    quotes = [need(sid, p["outlook"] if N(sid) < 109 else p["outlook"].replace(": Organic", ": •Organic"))]
    if sid in SAYS:
        quotes.append(need(sid, SAYS[sid]))
        said = re.search(r"organic growth (?:of|guidance from [\d.]+-[\d.]+% to|guidance to a range of) ([\d.]+)%?(?:-| to )([\d.]+)%", SAYS[sid])
        assert (org is None) == (said is None) and (org is None or [float(x) for x in said.groups()] == org), (sid, org)
        assert seg_m is None and not re.search(r"segment margin guidance|segment margins? (?:guidance|to be|between)", TXT[sid]), (sid, "a segment margin guide")
    else:
        part = TXT[sid][TXT[sid].index(f"For the full year {fy}, the company "):TXT[sid].index(p["outlook"].split(": ")[0])]
        for head, v in ((r"•Organic growth (?:guidance )?", org), (r"•Segment margins? (?:guidance )?", seg_m)):
            b_ = re.search(head + r"(?:from [\d.]+-[\d.]+% to|of) ([\d.]+)-([\d.]+)%", part)
            assert (b_ is None) == (v is None) and (v is None or [float(x) for x in b_.groups()] == v), (sid, head, v)
            if b_:
                quotes.append(need(sid, b_.group(0)))
        e_ = re.search(r"•Earnings per share (?:guidance )?(?:to )?between \$([\d.]+) and \$([\d.]+)", part)
        assert [float(x) for x in e_.groups()] == eps, sid
        quotes.append(need(sid, e_.group(0)))
    need(sid, row), need(sid, aj)
    GUIDES.append({"fy": fy, "published": pub(sid), "source": sid, "doc": f"{p['quarter']} release", "quote": " / ".join(quotes + [row]),
                   **({"organic": org} if org else {}), "q_organic": {"quarter": f"Q{nq} FY{fy % 100:02d}", "pct": qorg}, **({"seg_margin": seg_m} if seg_m else {}),
                   "eps_guide": eps, "op_eps_guide": adj, "op_words": A21, "eps_note": "net income per share, in the release's reconciliation of its adjusted earnings per share"})

# ── agreed purchases and sales of $500 million or more, open on a date: display only, from the first filing to the one that reports them closed ──
NOTES = [{"published": pub(s), "source": s, "topic": "deal", "deal": k, "text": t, "quote": need(s, q), **({"ends": True} if e else {})} for s, k, t, q, e in (
    ("ET115", "ultra", "The agreed purchase of Ultra PCS for $1.55 billion", "On June 16, 2025, Eaton signed an agreement to acquire Ultra PCS Limited (Ultra PCS),", 0),
    ("ET116", "boyd", "The agreed purchase of Boyd Thermal", "Under the terms of the agreement, Eaton will pay $9.5 billion for Boyd Thermal.", 0),
    ("ET117", "ultra", "Ultra PCS bought", "strengthened by the recent acquisition of Ultra PCS", 1),
    ("ET117", "mobility", "The planned spin-off of the Vehicle and eMobility segments",
     "it intends to pursue a separation of its Vehicle and eMobility segments (together, “Mobility Group” or “Mobility”) into an independent, publicly traded company.", 0),
    ("ET120", "boyd", "The agreed purchase of Boyd Thermal for $9.5 billion, with $8.5 billion and €1.2 billion of new notes",
     "intend to use the net proceeds from the respective Notes for general corporate purposes, including to consummate the previously disclosed acquisition of Boyd Thermal.", 0),
    ("ET121", "boyd", "Boyd Thermal bought", "On March 12, 2026, Eaton acquired Boyd Thermal for $9.55 billion, net of cash acquired.", 1),
    ("ET122", "mobility", "The agreed separation of the Mobility Group and its combination with Dana",
     "Eaton entered into a definitive agreement with Dana Incorporated (NYSE: DAN) under which Eaton will separate and combine its Mobility Group with Dana in a Reverse Morris Trust (RMT) transaction", 0),
    ("ET125", "col", "The agreed purchase of COL Group", "Under the terms of the agreement, Eaton will pay €810 million ($921 million, translated at the September 30, 2026 exchange rate) for COL Group.", 0))]
need("ET115", "Under the terms of the agreement, Eaton will pay $1.55 billion for Ultra PCS")
for x in ("$1,500.0 million (the “2028 U.S. Notes”)", "$1,500.0 million (the “2029 U.S. Notes”)", "$1,500.0 million (the “2031 U.S. Notes”)", "$1,000.0 million (the “2033 U.S. Notes”)", "$2,000.0 million (the “2036 U.S. Notes”)",
          "€600.0 million (the “2034 Euro Notes”)", "€600.0 million (the “2038 Euro Notes,”"):
    need("ET120", x)

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": q, "quote": norm(need(s, f"On {day}, Eaton's Board of Directors declared a quarterly dividend of ${money(q)} per ordinary share")),
        "note": f"${money(q)} a quarter, raised in February {y}"} for s, q, day, y in (
    ("ET98", 0.81, "February 23, 2022", 2022), ("ET103", 0.86, "February 23, 2023", 2023), ("ET108", 0.94, "February 29, 2024", 2024), ("ET113", 1.04, "February 27, 2025", 2025), ("ET119", 1.10, "February 26, 2026", 2026))]

# ── vintages ──
COMP = "Principal methods of competition in these segments are performance of products and systems, technology, customer service and support, and price."
RISK = "Future downturns in any of the markets could adversely affect revenues, operating results, and profitability."
JV, LAW, ARBT = "gain on the joint venture with Cummins, Inc.", "income from the U.S. tax law of December 2017", "arbitration decision on the former Cooper business"
APART = {2017: (6.68, 4.65, f"{JV} and the {LAW}"), 2018: (4.91, 5.39, ARBT)}
BUY = {"ET98": ("During 2021 and 2020, 0.9 million and 17.1 million ordinary shares, respectively, were repurchased under the 2019 Program in the open market at a total cost of $122 million and $1,608 million, respectively.", "$122M of ordinary shares repurchased in 2021"),
       "ET103": ("at a total cost of $286 million. During 2021,", "$286M of ordinary shares repurchased in 2022"),
       "ET108": ("During 2023, no ordinary shares were repurchased.", "no ordinary shares repurchased in 2023"),
       "ET113": ("in the open market at a total cost of $2.5 billion and $286 million, respectively. During 2023, no ordinary shares were repurchased.", "$2.5 billion of ordinary shares repurchased in 2024"),
       "ET119": ("in the open market at a total cost of $1.9 billion and $2.5 billion, respectively. During 2023, no ordinary shares were repurchased.", "$1.9 billion of ordinary shares repurchased in 2025")}
span = lambda ys: f"{min(ys)}" if len(ys) == 1 else f"{min(ys)}-{max(ys)}"
LACKS = {"a cyclical business": (r"\bcyclical", ()), "online trade": (r"e-commerce|electronic commerce|\bonline|streaming|broadcast", ()), "digital currencies": (r"cryptocurrenc|blockchain|bitcoin|digital currenc", ()),
         "obesity drugs": (r"obes|GLP-?1|weight.loss", ()), "the cloud": (r"\bcloud\b", (2024, 2025)), "artificial intelligence": (r"artificial intelligence|\bAI\b|machine.learning", (2025,)),
         "retail": (r"\bretail", (2021,)), "combustion engines": (r"combustion", (2021, 2025)), "oil": (r"oil and gas", (2021, 2022, 2023)), "extraction": (r"\bcoal\b|petroleum|refinery", ())}
VINT = []
for sid, y in TEN_K.items():
    if sid == "ET124":                                    # the same 10-K, its statements on the segments of 2026
        t = TXT[load(sid)]
        need(sid, "During the first quarter of 2026, Eaton re-segmented certain business segments due to a reorganization of the Company's businesses.")
        i = next(i for i, l in enumerate(ROWS[sid]) if re.fullmatch(r"Electrical Americas \| \d\d?,\d+ \| \d\d?,\d+ \| \d\d?,\d+", norm(l)))
        gr = {x: get((sid, i), re.escape(x), 3, None, 9) for x in S4}
        assert all(abs(sum(v[j] for v in gr.values()) - TEN[sid][y - j]["sales"]) <= 2 for j in range(3))
        assert STM[sid] == STM["ET119"] and abs(m(get((sid, i), "Total segment operating profit", 3, None, 30)[0], STM[sid][y]["sales"]) - SEGM[y]) < 0.01
        w = json.loads(json.dumps(VINT[-1]))
        w.update(published=pub(sid), doc="FY2025 Form 10-K and its statements recast for the segments of 2026", sources=w["sources"] + [sid],
                 business_line=f"intelligent power management company ({'; '.join(S4)})", groups=[[x, v[0], gro(v)] for x, v in gr.items()], groups_basis=f"FY{y % 100:02d} segment net sales on the segments of 2026, $M ({sid})")
        w["normalization"] += "; the recast statements (8-K) change the segments only"
        VINT.append(w)
        continue
    t = TXT[load(sid)]
    for what, (pat, but) in LACKS.items():
        assert (re.search(pat, t, 0 if "AI" in pat else re.I) is not None) == (y in but), (sid, what, "a word its readings say it lacks or has")
    fyl = f"the FY{y} 10-K"
    pm_ = need(sid, re.search(r"is an intelligent power management company dedicated to [^.]*\.", t).group(0))
    use = need(sid, re.search(r"These products are used wherever there is a demand for electrical power in [^.|]*\.", t).group(0))
    dist = need(sid, re.search(rf"In {y}, \d+% of these segments' sales were made to \w+ large customers of electrical products and electrical systems and services\.", t).group(0))
    ws = [need(sid, x).rstrip(".") for x in (pm_, COMP, RISK)]
    T = TEN[sid]
    names = [x for x in SH_ if x != "Hydraulics" or y == 2021]
    i = next(i for i, l in enumerate(ROWS[sid]) if re.fullmatch(r"Electrical Americas \| \d\d?,\d+ \| \d\d?,\d+ \| \d\d?,\d+", norm(l))
             and abs(sum(get((sid, i), re.escape(x), 3, None, 9)[0] for x in names) - T[y]["sales"]) <= 2)
    gr = {x: get((sid, i), re.escape(x), 3, None, 9) for x in names}
    z = STM[sid][y]
    segm = round(m(get((sid, i), "Total segment operating profit", 3, None, 30)[0], z["sales"]), 2)
    assert segm == SEGM[y], (sid, segm)
    need(sid, BUY[sid][0])
    from_ = {}
    for x in range(y - 9, y + 1):
        from_.setdefault(T[x]["src"], []).append(x)
    older = [f"{span(v)} from the {DOC[k]} one" for k, v in from_.items() if k != sid]
    epsn = {str(x): T[x]["eps"] if x not in APART or T[x]["src"] != "ET93" else APART[x][1] for x in range(y - 9, y + 1)}
    apart = [f"{x} ${money(epsn[str(x)])} without the {APART[x][2]} (${money(APART[x][0])} reported), the figure its Q4 release publishes" for x in APART if x >= y - 9]
    stay = [w for yy, w in ((2012, "2012's transaction costs for Cooper"), (2014, "2014's legal settlements and gain on the aerospace units sold"), (2021, "the gains of 2020 and 2021 on the lighting and hydraulics businesses")) if yy >= y - 9]
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": [k for k in from_ if k != sid] + [sid, "ET73", "ET78"], "fy_label": f"FY{y % 100:02d}", "company": "Eaton Corporation plc",
         "exchange": "NYSE", "symbol": "ETN", "business_line": f"intelligent power management company ({'; '.join(x for x in names if x != 'Hydraulics')})", "eps_normalized": epsn,
         "revenue_usd_b": {str(x): r4(T[x]["sales"] / 1000) for x in range(y - 9, y + 1)}, "diluted_shares_m": {str(x): T[x]["sh"] for x in range(y - 9, y + 1)},
         "normalization": f"GAAP diluted EPS from continuing operations, the statement of income of the FY{y} 10-K for the three years it prints (" + ", ".join(older) + "); " + "; ".join(apart)
                          + "; charges on acquisitions, divestitures and restructuring stay in, and so do " + ", ".join(stay[:-1]) + (" and " if len(stay) > 1 else "") + stay[-1] + " (no figure without only these is published)",
         "pe_window_start": None, "one_off_test": {k: x for k, x in sorted(ONE_OFF.items()) if y - 9 <= int(k) <= y},
         "prev_fy_sales_growth": pct(T[y - 1]["sales"], T[y]["sales"]), "prev_fy_op_margin": round(m(z["op"], z["sales"]), 2), "prev_fy_pretax_margin": round(m(z["pt"], z["sales"]), 2),
         "prev_fy_pretax_margin_note": f"income before income taxes, ${z['pt']:,.0f}M on ${z['sales']:,.0f}M of net sales", "prev_fy_segment_margin": segm,
         "tax_rate": r4(z["tax"] / z["pt"]), "tax_note": f"${z['tax']:,.0f}M on the same income ({sid})", "buyback_note": BUY[sid][1],
         "groups": [[x + (" (sold)" if x == "Hydraulics" else ""), a[0], gro(a)] for x, a in gr.items()], "groups_basis": f"FY{y % 100:02d} segment net sales, $M ({sid})",
         "why": f"DURABLE: the FY{y} 10-K does not call its business cyclical. The business: Eaton '{ws[0]}'; '{ws[1]}' (the Electrical segments); the risk: '{ws[2]}'"}
    use = use.rstrip(".")
    if y >= 2024:
        cloud = need(sid, "Some of this information may be stored in the cloud or on networks not managed by")
        cl = f"names the cloud only as a place where its own information may be kept ('{cloud}' the company)"
    else:
        cl = "does not mention the cloud"
    if y <= 2023:
        mk = need(sid, "Historically, the principal markets for the Hydraulics business included renewable energy, marine, agriculture, oil and gas")
        en = f"oil and gas is named only as a market of the hydraulics business it sold: '{mk}'"
    else:
        en = "it does not mention oil and gas, and its electrical products are used in 'industrial and energy facilities'"
        need(sid, "industrial and energy facilities")
    car = need(sid, re.search(r"The eMobility segment designs, manufactures, markets, and supplies [^.]*\.", t).group(0)).rstrip(".")
    need(sid, "drivetrain, powertrain systems and critical components that reduce emissions and improve fuel economy")
    ice = {2021: " It names combustion engines once, for the pandemic's effect on that segment's sales: '" + "with particular weakness in the legacy internal combustion engine platforms" + "'",
           2025: " It names combustion engines once: 'The company is committed to enabling the transition to electrified vehicles (EVs) while also continuing to provide innovative and efficient internal combustion engine (ICE) solutions'"}.get(y, " It does not mention combustion engines")
    if y in (2021, 2025):
        need(sid, ice[ice.index("'", ice.index(": ")) + 1:-1])
    if y == 2025:
        ai = need(sid, "our competitive position and business results may suffer, particularly if our competitors more effectively use AI")
    v["theme_reads"] = {
        "CLOUD": f"is not applied: {fyl} {cl}, and data centers are one of the places that use its power equipment: '{use}'",
        "ECOMMERCE": f"is not applied: {fyl} mentions no online trade{', names retail outlets only among its customers' if y == 2021 else ' and no retail trade'}, and the Electrical segments sell to other businesses: '{dist.rstrip('.')}'",
        "STREAMING": f"is not applied: {fyl} reports no television network and no pay-television service",
        "ENERGY_TRANSITION": f"is not applied: {fyl} reports no oil, gas or coal reserves and no refining; {en}",
        "EV": f"is not applied: no risk factor of {fyl} names a shift from combustion engines to electric vehicles; the Vehicle segment, {gr['Vehicle'][0] / z['sales'] * 100:.0f}% of FY{y} net sales, sells "
              f"'drivetrain, powertrain systems and critical components', and eMobility sells parts for electric vehicles too: '{car}'.{ice}",
        "CRYPTO": f"is not applied: {fyl} reports no payments network, bank or exchange and does not mention digital currencies",
        "GENAI": f"is not applied: {fyl} " + (f"names artificial intelligence as a general risk, not as a substitute for its products: '{ai}'; those products are electrical and mechanical equipment, and data centers are among the places that use it" if y == 2025 else
                 "does not mention artificial intelligence; the company sells electrical and mechanical equipment, not software, services or content, and data centers are among the places that use it"),
        "GLP1": f"is not applied: {fyl} mentions no obesity drug, and the company sells no food, drink or medical device"}
    VINT.append(v)
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        assert v["revenue_usd_b"][str(a["fy"])] == a["revenue_usd_b"] and v["eps_normalized"][str(a["fy"])] == a["eps_normalized"] and v["diluted_shares_m"][str(a["fy"])] == a["diluted_shares_m"], p["quarter"]
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], (p["quarter"], v["groups"], a["groups"])

# ── prices: the average prices of the fourth-quarter repurchases (the 10-Ks print no price table) ──
avg, off_ = 0, []
for sid, y in TEN_K.items():
    rows = [l for l in ROWS[sid] if re.match(r"(October|November|December)(?: 1 to \w+ 3[01])? \| [\d,]+ \| \$?[\d.]+ \|", l)]
    assert len(rows) == (3 if y == 2024 else 1 if sid == "ET119" else 0), (sid, rows)
    for l in rows:
        need(sid, l)
        mon, x = l.split()[0], num(l.split(" | ")[2])
        ds_ = [d for d in DAYS if d[:7] == f"{y}-{dict(October=10, November=11, December=12)[mon]}"]
        if x:
            avg += 1
            if not min(PX[d][1] for d in ds_) <= x <= max(PX[d][0] for d in ds_):
                off_.append((sid, y, mon, x))
print("price checks:", avg, "repurchase averages; off:", off_)
assert avg == 4 and not off_

sheet["sources"].update(SOURCES)
NEW = {"history_vintages": VINT, "prints": out, "guides": GUIDES, "notes": NOTES, "dividends": DIV}
for k, v in NEW.items():
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in v), k
    sheet[k] += v
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet to", RANGE_END, "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_etn_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
