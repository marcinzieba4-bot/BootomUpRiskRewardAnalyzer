#!/usr/bin/env python3
"""
Extend retro/facts/PH.json (Parker-Hannifin Corporation, NYSE: PH, CIK 76334) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "PH 2022-2026"). The readers (need(), row(), num(), prices()) are gen_ph.py's own, taken from its source.

    python3 retro/tools/edgar.py index 76334 DIR
    python3 retro/tools/edgar.py fetch 76334 DIR --from 2021-08-05 --to 2021-08-05 --forms 8-K          # the recast quarters of fiscal 2021
    python3 retro/tools/edgar.py fetch 76334 DIR --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/ph/gen_ph_2022.py DIR         # -> retro/facts/PH.json, DIR/checklist_ph_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_ph_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_ph_2018.py writes. Every figure is
read from its own row by label, in the three layouts of the releases: thousands with the two industrial lines in the segment table (to Q3 FY24),
thousands with those lines in a supplement (Q4 FY24 to Q3 FY25), millions with one table across (from Q4 FY25). Asserted: the segments add to sales
and to segment operating income; each year-ago quarter equals that quarter's own release (fiscal 2021's income and EPS: the recast table of
2021-08-05); the quarters add to the year; each full year agrees between the Q4 release and the 10-K; reported EPS and the listed items give the
company's adjusted EPS, for the quarter and for the guide; the guided totals are the same in the release and on the slides where both print them, and
are compared with what the segments give. Only filings dated to 2026-12-18 are read.

EPS basis: as reported, for the guides, the segment margin ranges and the years, because the company's adjusted figures also leave out the amortization
of acquired intangibles, which recurs (since 2020-08-06; the SYK 2014 and HON 2024 rule). Every year passes the one-off test and its mirror.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_ph.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile("import datetime as dt\n" + _part("import glob", "# ── sources: accession"), os.path.join(HERE, "gen_ph.py"), "exec"))

RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "6806cf6fc0b17ddea66948b95fb3db2edca1efdb4a3de92e7c0d359f7c1e5782"
X1, X2 = "(8-K, exhibit 99.1)", "(8-K, exhibits 99.1 and 99.2)"
A = "0000076334-"
SRC = {
    "PN83": (A + "22-000004", "eightk", f"Q2 FY2022 results {X2}", "the Q2 FY22 print and the revised FY2022 ranges"),
    "PN84": (A + "22-000015", "eightk", f"Q3 FY2022 results {X2}", "the Q3 FY22 print and the revised FY2022 ranges"),
    "PN85": (A + "22-000018", "tenq", "Form 10-Q for the quarter ended March 31, 2022", "the dividend of $1.33 a quarter"),
    "PN86": (A + "22-000030", "eightk", f"Q4 and full-year FY2022 results {X2}", "the Q4 FY22 print, the FY2022 figures and the first FY2023 ranges"),
    "PN87": (A + "22-000034", "tenk", "FY2022 Form 10-K", "the FY2022 history vintage: fiscal 2020-2022; the dividend rate of $5.32 a year"),
    "PN88": (A + "22-000045", "eightk", f"Q1 FY2023 results {X2}", "the Q1 FY23 print and the revised FY2023 ranges, the first with Meggitt"),
    "PN89": (A + "23-000005", "eightk", f"Q2 FY2023 results {X2}", "the Q2 FY23 print and the revised FY2023 ranges"),
    "PN90": (A + "23-000025", "eightk", f"Q3 FY2023 results {X2}", "the Q3 FY23 print, the revised FY2023 ranges and the dividend of $1.48 a quarter"),
    "PN91": (A + "23-000038", "eightk", f"Q4 and full-year FY2023 results {X2}", "the Q4 FY23 print, the FY2023 figures and the first FY2024 ranges"),
    "PN92": (A + "23-000042", "tenk", "FY2023 Form 10-K", "the FY2023 history vintage: fiscal 2021-2023; the dividend rate of $5.92 a year"),
    "PN93": (A + "23-000060", "eightk", f"Q1 FY2024 results {X2}", "the Q1 FY24 print and the revised FY2024 ranges"),
    "PN94": (A + "24-000004", "eightk", f"Q2 FY2024 results {X2}", "the Q2 FY24 print and the revised FY2024 ranges"),
    "PN95": (A + "24-000017", "eightk", f"Q3 FY2024 results {X2}", "the Q3 FY24 print, the revised FY2024 ranges and the dividend of $1.63 a quarter"),
    "PN96": (A + "24-000039", "eightk", f"Q4 and full-year FY2024 results {X2}", "the Q4 FY24 print, the FY2024 figures and the first FY2025 ranges"),
    "PN97": (A + "24-000044", "tenk", "FY2024 Form 10-K", "the FY2024 history vintage: fiscal 2022-2024; the dividend rate of $6.52 a year"),
    "PN98": (A + "24-000062", "eightk", f"Q1 FY2025 results {X2}", "the Q1 FY25 print and the revised FY2025 ranges"),
    "PN99": (A + "25-000007", "eightk", f"Q2 FY2025 results {X2}", "the Q2 FY25 print and the revised FY2025 ranges"),
    "PN100": (A + "25-000017", "eightk", f"Q3 FY2025 results {X2}", "the Q3 FY25 print, the revised FY2025 ranges and the dividend of $1.80 a quarter"),
    "PN101": (A + "25-000031", "eightk", f"Q4 and full-year FY2025 results {X1}", "the Q4 FY25 print, the FY2025 figures and the first FY2026 ranges"),
    "PN102": (A + "25-000035", "tenk", "FY2025 Form 10-K", "the FY2025 history vintage: fiscal 2023-2025; the dividend rate of $7.20 a year"),
    "PN103": (A + "25-000068", "eightk", f"Q1 FY2026 results {X1}", "the Q1 FY26 print and the revised FY2026 ranges"),
    "PN104": (A + "26-000005", "eightk", f"Q2 FY2026 results {X1}", "the Q2 FY26 print and the revised FY2026 ranges"),
    "PN105": (A + "26-000070", "eightk", f"Q3 FY2026 results {X1}", "the Q3 FY26 print and the updated FY2026 guide"),
    "PN106": (A + "26-000073", "tenq", "Form 10-Q for the quarter ended March 31, 2026", "the dividend of $2.00 a quarter"),
    "PN107": (A + "26-000082", "eightk", f"Q4 and full-year FY2026 results {X1}", "the Q4 FY26 print, the FY2026 figures and the first FY2027 ranges"),
    "PN108": (A + "26-000105", "tenk", "FY2026 Form 10-K", "the FY2026 history vintage: fiscal 2024-2026; the dividend rate of $8.00 a year"),
    "PN109": (A + "26-000170", "eightk", f"Q1 FY2027 results {X1}", "the Q1 FY27 print and the revised FY2027 ranges, the first with Filtration Group"),
}
RECAST_ACC = "0000076334-21-000140"      # PN80, the 2021-08-05 release: its recast quarters are the year-ago figures of Q2-Q4 FY22
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_ph.py (readers)", "exec"))
PATTERN["tenq"] = "10-Q__*"
_load = load


def load(key):
    """gen_ph.py's reader; the annual report is inside the 10-K, without an exhibit 13; a 10-Q by its body."""
    if key in TXT:
        return key
    part = {"tenk": "body", "tenq": "tenq"}.get(SRC[key.partition(":")[0]][1])
    if part and ":" not in key:
        k = _load(f"{key}:{part}")
        FILE[key], TXT[key], ROWS[key] = FILE[k], TXT[k], ROWS[k]
        return key
    return _load(key)


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda x: x["published"] < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v)}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x)]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_ph_2018.py's sheet"
assert sheet["sources"]["PN80"]["title"].endswith(f"(accession {RECAST_ACC})")

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert (t.hour, t.minute) < (9, 30) and day in PX, (sid, t, "not before the open of a trading day: date it by the rule first")
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": f"accepted {t:%Y-%m-%d %H:%M} ET, before the open",
                             "title": f"Parker-Hannifin Corporation, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/76334/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
fm = lambda v, d=1: f"${v:,.{d}f}M" if v >= 0 else f"$({-v:,.{d}f})M"
NAMES = {"na": "Diversified Industrial North America", "intl": "Diversified Industrial International", "aero": "Aerospace Systems"}
SEG_ROWS = [("na", "North America"), ("intl", "International"), ("aero", "Aerospace Systems")]
KS = ("na", "intl", "aero")

# ── prints and guides ──
PRINTS = [("Q2 FY22", "PN83"), ("Q3 FY22", "PN84"), ("Q4 FY22", "PN86"), ("Q1 FY23", "PN88"), ("Q2 FY23", "PN89"), ("Q3 FY23", "PN90"), ("Q4 FY23", "PN91"),
          ("Q1 FY24", "PN93"), ("Q2 FY24", "PN94"), ("Q3 FY24", "PN95"), ("Q4 FY24", "PN96"), ("Q1 FY25", "PN98"), ("Q2 FY25", "PN99"), ("Q3 FY25", "PN100"),
          ("Q4 FY25", "PN101"), ("Q1 FY26", "PN103"), ("Q2 FY26", "PN104"), ("Q3 FY26", "PN105"), ("Q4 FY26", "PN107"), ("Q1 FY27", "PN109")]
ORDER = [s for _, s in PRINTS]
layout = lambda sid: "A" if ORDER.index(sid) < ORDER.index("PN96") else "B" if ORDER.index(sid) < ORDER.index("PN101") else "C"
# what a guide says it leaves out or first includes: the note's words, and the release's own
SCOPE = {"PN86": ("without the pending acquisition of Meggitt", "its outlook excludes the pending acquisition of Meggitt plc"),
         "PN88": ("with Meggitt and without the Aircraft Wheel and Brake Division", "now includes the acquisition of Meggitt plc and the divestiture of the Aircraft Wheel and Brake Division"),
         "PN98": ("with divestitures expected in the North America businesses", "Guidance now reflects divestiture activity in the Diversified Industrial Segment, North America Businesses expected to be completed during the second quarter of fiscal 2025."),
         "PN103": ("with Curtis", "now includes the Curtis acquisition"),
         "PN107": ("without the pending acquisitions of Filtration Group and CIRCOR's Commercial and Defense Aerospace Business", "it excludes the pending acquisitions of Filtration Group Corporation and CIRCOR's Commercial and Defense Aerospace Business"),
         "PN109": ("with Filtration Group", "which now includes Filtration Group Corporation")}
AM = r"(?:Acquired intangible asset amortization expense|Acquisition-related intangible asset amortization expense|Amortization of acquired intangibles)"
NEXT = {1: "Q2 FY{0} print (January or February)", 2: "Q3 FY{0} print (April or May)", 3: "Q4 FY{0} print (August)", 4: "Q1 FY{1} print (October or November)"}
QEND = {1: "September 30", 2: "December 31", 3: "March 31", 4: "June 30"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PTI = "Income before income taxes"
by = {p["quarter"]: p for p in sheet["prints"]}
out, guides = [], []


def recast():
    """Fiscal 2021's quarters as recast on 2021-08-05 (income before taxes, thousands; diluted EPS), from the release that is source PN80."""
    SRC["PN80"] = (RECAST_ACC, "eightk", "", "")
    load("PN80")
    i21 = next(i for i, l in enumerate(ROWS["PN80"]) if norm(l) == "LIFO ACCOUNTING CHANGE")
    i_, pti = row("PN80", PTI, 4, i21)
    eps = row("PN80", "Diluted", 4, i_)[1]
    del SRC["PN80"]
    return pti, eps


RECAST21 = recast()


def optional(sid, label, n, start, stop):
    """row(), or None when the release prints no such line."""
    return row(sid, label, n, start, stop=stop) if any(re.fullmatch(label, cells(sid, i)[0]) and len(cells(sid, i)[1]) >= n for i in range(start, stop)) else None


def segments(sid, q, tot_i):
    """{line: [quarter, year-ago quarter(, year, year before)]} for sales and operating income, in the release's own unit."""
    n = 4 if q == 4 else 2
    lay = layout(sid)
    if lay == "A":
        ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Diversified Industrial:"]
        s0, o0 = [i for i in ind if i < tot_i][-2:]
        return ({k: row(sid, re.escape(lbl), n, s0, stop=o0)[1] for k, lbl in SEG_ROWS}, {k: row(sid, re.escape(lbl), n, o0, stop=tot_i)[1] for k, lbl in SEG_ROWS})
    if lay == "B":
        i0 = next(i for i, l in enumerate(ROWS[sid]) if norm(l) == "BUSINESS SEGMENT INFORMATION")
        res = []
        for nth in (0, 1):
            d = {k: row(sid, f"{lbl} businesses", n, nth=nth)[1] for k, lbl in SEG_ROWS[:2]}
            d["aero"] = row(sid, "Aerospace Systems", n, i0, nth, stop=tot_i)[1]
            di = row(sid, "Diversified Industrial", n, i0, nth, stop=tot_i)[1]
            assert all(abs(d["na"][j] + d["intl"][j] - di[j]) <= 1 for j in range(n)), (sid, "the supplement's lines against the segment")
            res.append(d)
        return tuple(res)
    res = []
    for lbl in ("Net sales", "Segment operating income"):
        d = {k: [] for k in KS}
        for nth in range(n // 2):
            v = row(sid, lbl, 10, nth=nth)[1]
            for j in (0, 5):
                assert abs(v[j] + v[j + 1] - v[j + 2]) <= 1 and abs(v[j + 2] + v[j + 3] - v[j + 4]) <= 1, (sid, lbl, v)
                for k, c in (("na", 0), ("intl", 1), ("aero", 3)):
                    d[k].append(v[j + c])
        res.append(d)
    return tuple(res)


def recon(sid, eps, n):
    """The release's reconciliation: {item: values}, adjusted EPS. Reported EPS plus the items gives the adjusted figure."""
    c = layout(sid) == "C"
    m, step = (2 * n, slice(1, None, 2)) if c else (n, slice(None))
    i_a, a = row(sid, r"As reported(?: \(GAAP\))?" if c else "Earnings per diluted share", m)
    assert a[step] == eps, (sid, "the reconciliation starts from reported EPS", a, eps)
    i_z, adj = row(sid, r"As adjusted(?: \(non-GAAP\))?" if c else "Adjusted earnings per diluted share", m, i_a)
    items = {}
    for i in range(i_a + 1, i_z):
        lab, v = cells(sid, i)
        if len(v) >= m:
            need(sid, ROWS[sid][i])
            items[re.sub(r"\d$", "", lab)] = v[:m][step]
    adj = adj[step]
    for j in range(n):
        assert abs(eps[j] + sum(v[j] for v in items.values()) - adj[j]) < 0.0251, (sid, j, eps[j], items, adj[j])
    return items, adj


PROPER = r"U\.S\.|Meggitt|Russia|Swiss|Saegertown"
def low(k):
    """An item's label inside a sentence."""
    k = k.replace("Tax Benefit", "tax benefit").replace("Liquidation", "liquidation").replace(", net", " (net)")
    return k if re.match(PROPER, k) else k[0].lower() + k[1:]


words = lambda items, j: ", ".join(f"{low(k)} {'-' if v[j] < 0 else ''}${abs(v[j]):.2f}" for k, v in items.items() if v[j])


def orders(sid):
    """Total orders and the three lines, percent against the year before; the basis in words."""
    if layout(sid) == "A":
        def order(where):
            g = re.search(rf"Orders (?:(increased|declined|decreased) (\d+)%|were flat)\*? {where}", TXT[sid])
            assert g, (sid, where)
            need(sid, g[0])
            return 0.0 if g[1] is None else float(g[2]) * (1 if g[1] == "increased" else -1)
        v = [order("for total Parker")] + [order(f"in the {nm} {'Segment on a rolling 12-month average basis' if nm.startswith('Aero') else 'businesses'}") for nm in NAMES.values()]
        need(sid, "All comparisons are at constant currency exchange rates, with the prior year restated to the current-year rates.")
        if ORDER.index(sid) < ORDER.index("PN90"):
            need(sid, "All exclude acquisitions until they can be reflected in both the numerator")
            return v, "at constant currency and without acquisitions, as the release states them", False
        need(sid, "all comparisons include acquisitions in both the numerator and denominator and exclude divestitures.")
        return v, "at constant currency, with acquisitions in both years and without divestitures, as the release states them", False
    i0 = next(i for i, l in enumerate(ROWS[sid]) if re.fullmatch(r"(?:Rolling 12-Month )?Order Rates", norm(l)))
    roll = norm(ROWS[sid][i0]).startswith("Rolling")
    v = []
    for lbl in ("Parker", "Diversified Industrial Segment - North America Businesses", "Diversified Industrial Segment - International Businesses", "Aerospace Systems Segment"):
        line = next(l for l in ROWS[sid][i0:i0 + 8] if norm(l).split(" | ")[0] == lbl)
        need(sid, line)
        v.append(num(norm(line).split(" | ")[1].replace("+", "").replace("%", "")))
    note = TXT[sid][TXT[sid].index("Note on Orders"):][:700]
    need(sid, "All comparisons are at constant currency exchange rates, with the prior year quarter restated to the current-year rates")
    need(sid, "all order comparisons are on rolling 12-month average computations." if roll else "Aerospace Systems comparisons " + ("have been" if sid == "PN107" else "are") + " on rolling 12-month average computations.")
    return v, "at constant currency" + (" and without divestitures" if "exclude divestitures" in note else "") + ", as the release states them", roll


# ── the guides: percent ranges as printed on the slides or in the release ──
P = r"\(?-?\d+(?:\.\d+)?%?\)?%?"
ITEM = rf"(~? ?{P}(?: ?[-–] ?{P})?)"
val = lambda x: num(x.replace("%", "").replace("~", "").strip())


def rng(s):
    g = re.fullmatch(rf"~? ?({P})(?: ?[-–] ?({P}))?", s.strip())
    a, b = val(g[1]), val(g[2] or g[1])
    assert a <= b, (s, a, b)
    return [a, b]


def slide_guide(sid):
    """The guidance slide: sales growth by line and total, segment margins as reported and as adjusted."""
    sl = load(f"{sid}:slides")
    line = [norm(l) for l in ROWS[sl] if "Segment Operating Margins" in l and "Sales Growth vs. Prior Year" in l and "Guidance" in l]
    if not line:                                       # a slide's title on a line of its own (Q1 FY25: on the same line)
        raise SystemExit(f"{sid}: no guidance slide")
    u = line[-1]
    head, tail = u[u.index("Sales Growth vs. Prior Year"):u.index("Segment Operating Margins")], u[u.index("Segment Operating Margins"):]
    L = ("(?:Diversified Industrial )?North America(?: Businesses)?", "(?:Diversified Industrial )?International(?: Businesses)?", "Aerospace Systems(?: Segment)?", "(?:Total )?Parker")
    two = "Organic" in head
    m = re.search(" ".join(f"{l} {ITEM}" + (f" {ITEM}" if two else "") for l in L), head)
    z = re.search(" ".join(f"{l} {ITEM} {ITEM}" for l in L), tail)
    assert m and z, (sid, head, tail[:600])
    need(sl, m[0]), need(sl, z[0])
    step = 2 if two else 1
    return [rng(x) for x in m.groups()[::step]], [rng(x) for x in z.groups()[::2]], [rng(x) for x in z.groups()[1::2]]


R2 = rf"({P})(?: (?:to|-) ({P}))?"


def release_guide(sid):
    """The company totals in the release's own words (from the FY2024 guide): sales growth, segment margin as reported and as adjusted."""
    t = TXT[sid]
    s = re.search(rf"(?:Total sales growth|total sales growth|Reported sales growth|•Sales growth)(?: in fiscal \d{{4}})? (?:to be in the range of|to be approximately|of approximately|of|has been increased to the range of) {R2}", t)
    m = re.search(rf"[Ss]egment operating margin (?:in the range of|to increase to approximately|of approximately|of|outlook has been increased to the range of) {R2}, or (?:approximately )?{R2}", t[s.start():])
    assert s and m, (sid, "no totals in the release")
    need(sid, s[0]), need(sid, m[0])
    pair = lambda a, b: [val(a), val(b or a)]
    return pair(s[1], s[2]), pair(m[1], m[2]), pair(m[3], m[4])


def eps_guide(sid):
    """The release's forecast table: reported and adjusted EPS ranges and the items between them."""
    i = next(i for i, l in enumerate(ROWS[sid]) if norm(l).startswith("Forecasted earnings per diluted share |"))
    j = next(j for j in range(i, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Adjusted forecasted earnings per diluted share |"))
    need(sid, ROWS[sid][i]), need(sid, ROWS[sid][j])
    two = lambda k: [float(x) for x in re.findall(r"\$(\d+\.\d\d)", ROWS[sid][k])]
    rep, adj = (v * 2 if len(v) == 1 else v for v in (two(i), two(j)))
    assert len(rep) == len(adj) == 2 and rep[0] <= rep[1] < adj[1]
    items = {}
    for k in range(i + 1, j):
        lab, v = cells(sid, k)
        if v:
            need(sid, ROWS[sid][k])
            items[re.sub(r"\d$", "", lab).replace(" & ", " and ")] = v[0]
    assert abs((rep[0] + rep[1]) / 2 + sum(items.values()) - (adj[0] + adj[1]) / 2) < 0.035, (sid, rep, items, adj)
    fmt = lambda v: rf"\${v[0]:.2f}(?: to \${v[1]:.2f})?"
    q = re.search(rf"(?:For the fiscal year ending June 30, 2022, the company has (?:increased|updated) guidance for earnings per share|The company expects (?:fiscal|total)(?:(?!The company expects).)*?earnings per share|EPS)"
                  rf"(?: to increase to| of| to the range of| in the range of| guidance has been increased to the range of) {fmt(rep)}, or {fmt(adj)} on an adjusted basis", TXT[sid])
    assert q, (sid, rep, adj, "the text's ranges")
    return rep, adj, items, need(sid, q[0])


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    n = 2 if q == 1 else 4
    load(sid)
    mil = layout(sid) == "C"                           # the release's unit: millions, or thousands
    U, dec = (1, 0) if mil else (0.001, 1)
    M = lambda v: round(v * U, 3)
    f = lambda v: fm(M(v), dec)
    _, rev = row(sid, "Net sales", n)
    i_p, pti = row(sid, PTI, n)
    _, tax = row(sid, "Income taxes", n, i_p)
    i_n, nall = row(sid, "Net income", n, i_p)
    ni_ = optional(sid, "Net income attributable to common shareholders", n, i_n, i_n + 4)
    ni = ni_[1] if ni_ else nall
    if ni_:
        nci = row(sid, "Less: Noncontrolling interests", n, i_n)[1]
        assert all(abs(nall[j] - nci[j] - ni[j]) <= 1 for j in range(n)), (sid, "noncontrolling interests")
    if mil:
        i_e, eps = row(sid, "Diluted", n, i_n)
        _, sh = row(sid, "Diluted", n, i_e + 1)
        shm = [round(x, 3) for x in sh]
    else:
        _, eps = row(sid, "Diluted earnings per share", n)
        _, sh = row(sid, r"Average shares outstanding during period ?[-–—] ?Diluted", n)
        shm = [round(x / 1e6, 3) for x in sh]
    _, div = row(sid, "Cash dividends per common share", n)
    for j in range(n):
        assert abs(pti[j] - tax[j] - nall[j]) <= 1 and abs(ni[j] * U / shm[j] - eps[j]) < (0.03 if mil else 0.0101), (sid, j, "income", ni[j] * U / shm[j], eps[j])
    tot_i, sop = row(sid, "Total segment operating income", n)
    S, O = segments(sid, q, tot_i)
    ns = 4 if q == 4 else 2
    seg_rev = [sum(v[j] for v in S.values()) for j in range(ns)]
    corp = None
    if sid == "PN109":                                 # the first release whose segments do not add to net sales: refunds of tariffs booked at Corporate
        corp = row(sid, r"Corporate \(1\)", 2)[1]
        assert row(sid, "Total segment sales", 2)[1] == seg_rev and corp[0] == -27 and corp[1] == 0
    for j in range(ns):
        assert abs(seg_rev[j] + (corp[j] if corp else 0) - rev[j]) <= 1 and abs(sum(v[j] for v in O.values()) - sop[j]) <= 1 + mil, (sid, j, "segments")
    _, cash = row(sid, "Cash and cash equivalents", 2)
    _, notes = row(sid, "Notes payable and (?:long-term debt payable within one year|current portion of long-term debt)", 2)
    _, ltd = row(sid, "Long-term debt", 2)
    items, A_ = recon(sid, eps, n)
    am = next(v for k, v in items.items() if re.fullmatch(AM, k))
    raw = {"rev_m": M(rev[0]), "rev_prior_m": M(rev[1]), "na_m": M(S["na"][0]), "na_prior_m": M(S["na"][1]), "intl_m": M(S["intl"][0]), "intl_prior_m": M(S["intl"][1]),
           "sp_m": M(sop[0]), "sp_prior_m": M(sop[1]), "pti_m": M(pti[0]), "pti_prior_m": M(pti[1]),
           "eps_printed": eps[0], "eps_prior_printed": eps[1], "dil_sh_printed_m": shm[0], "split_factor": 1}
    if corp:
        raw["seg_rev_m"] = M(seg_rev[0])
    den = seg_rev[0] if corp else rev[0]
    others = words({k: v for k, v in items.items() if v is not am}, 0)
    enote = (f"diluted ${eps[0]:.2f} vs ${eps[1]:.2f} as reported; the company's adjusted figures (${A_[0]:.2f} vs ${A_[1]:.2f}) also leave out the amortization of acquired intangibles "
             f"(${am[0]:.2f} vs ${am[1]:.2f} a share before tax), which recurs, and are not used; the release's other items this quarter: {others}")
    ov, basis, roll = orders(sid)
    otail = lambda nm: " on a rolling 12 months" if nm.startswith("Aerospace") and not roll else ""
    lifo = fy == 2022                                  # the year-ago quarter as recast for the change of inventory method on 2021-08-05
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7]) - 1]} {int(pub(sid)[8:])}", "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(S["na"][1], S["na"][0]), "intl_pct": pct(S["intl"][1], S["intl"][0]),
         "segm": mg(sop[0], den), "segm_bp": round((mg(sop[0], den) - mg(sop[1], rev[1])) * 100, 1),
         "ptm": mg(pti[0], rev[0]), "ptm_bp": round((mg(pti[0], rev[0]) - mg(pti[1], rev[1])) * 100, 1),
         "orders_pct": ov[0], "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": shm[0],
         "sales_note": f"net sales {f(rev[0])} vs {f(rev[1])} a year earlier; Aerospace Systems {pct(S['aero'][1], S['aero'][0]):+.1f}%",
         "seg_note": (f"total orders {ov[0]:+.0f}%{' on a rolling 12 months' if roll else ''} (" + ", ".join(f"{nm} {v:+.0f}%{otail(nm)}" for nm, v in zip(NAMES.values(), ov[1:])) + f"), {basis}"),
         "margin_note": f"total segment operating income {f(sop[0])} vs {f(sop[1])}" + (f" on segment sales of {f(den)}" if corp else "") + f", income before taxes {f(pti[0])} vs {f(pti[1])}"
                        + (" (the year-ago quarter as recast for the change of inventories from the LIFO to the FIFO method)" if lifo else ""),
         "eps_note": enote, "cash_note": f"cash {f(cash[0])}, notes payable and long-term debt {f(notes[0] + ltd[0])} on {QEND[q]}",
         "next_print": NEXT[q].format(f"{fy % 100:02d}", f"{fy % 100 + 1:02d}"), "seg_names": {"na": NAMES["na"], "intl": NAMES["intl"]}}
    a = by[f"Q{q} FY{fy % 100 - 1:02d}"]["raw"]        # the year-ago quarter is that quarter's own release (in millions from Q4 FY25: within the rounding)
    for k in ("rev_m", "na_m", "intl_m", "sp_m") + (() if lifo and q < 4 else ("pti_m",)):
        assert abs(raw[k.replace("_m", "_prior_m")] - a[k]) < (1.01 if mil else 0.0015), (qn, k, raw[k.replace("_m", "_prior_m")], a[k])
    if lifo:
        assert (RECAST21[0][q - 1], RECAST21[1][q - 1]) == (pti[1], eps[1]), (qn, "the recast year-ago quarter", RECAST21, pti[1], eps[1])
    else:
        assert abs(eps[1] - a["eps_printed"]) < 0.0051, (qn, "year-ago EPS")
    if q == 4:
        ytd = [by[f"Q{k} FY{fy % 100:02d}"] for k in (1, 2, 3)]
        for k, v in (("rev_m", rev), ("pti_m", pti), ("sp_m", sop)):
            assert abs(sum(x["raw"][k] for x in ytd) + raw[k] - M(v[2])) < (2.6 if mil else 0.0045), (qn, k, "quarters", sum(x["raw"][k] for x in ytd) + raw[k], M(v[2]))
        ly = f"FY{fy % 100:02d}"
        p["fy_actual"] = {"fy": fy, "fy_label": ly, "eps_normalized": eps[2], "gaap_eps": eps[2], "revenue_usd_b": round(M(rev[2]) / 1000, 6),
                          "diluted_shares_m": shm[2], "sales_growth": pct(rev[3], rev[2]),
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{ly} income before taxes {f(pti[2])} / net sales {f(rev[2])} ({qn} release), as reported",
                          "tax_rate": r4(tax[2] / pti[2]), "tax_note": f"{ly} income taxes {f(tax[2])} on the same income", "op_margin_reported": mg(sop[2], rev[2]),
                          "op_margin": mg(sop[2], rev[2]),
                          "op_margin_note": f"{ly} total segment operating income {f(sop[2])} / net sales {f(rev[2])} ({qn} release), as reported, the basis of the margin range used",
                          "normalization_note": f"{ly} ${eps[2]:.2f} GAAP: the company's adjusted ${A_[2]:.2f} also leaves out the amortization of acquired intangibles, which recurs ({qn} release)"}
        # GAAP kept: the listed items without the amortization stay under the year's income (the AAPL FY2002 test), the benefits under the income without them (its mirror)
        it = {k: v[2] for k, v in items.items() if v is not am and k != "Tax effect of adjustments"}
        up, dn = sum(v for v in it.values() if v > 0), -sum(v for v in it.values() if v < 0)
        assert up < eps[2] and dn < eps[2] - dn, (qn, "the one-off tests", up, dn, eps[2])
        print(f"{ly} one-off test: items ${up:.2f}, benefits ${dn:.2f} a share before tax, against ${eps[2]:.2f} reported")
        p["_one"] = {"source": sid, "item_k": round(-(up - dn) * shm[2] * 1000), "income_k": ni[2] * U * 1000,
                     "note": ", ".join(low(k) for k, v in it.items() if v) + ", net, before tax: the per-share items times diluted shares"}
    by[qn] = p
    p["_div"] = div[0]
    out.append(p)

    # ── the guide ──
    gfy = fy + 1 if q == 4 else fy
    rep, adj, gi, quote = eps_guide(sid)
    ga = next(v for k, v in gi.items() if re.fullmatch(AM, k))
    held = ", ".join(f"{low(k)} {'-' if v < 0 else ''}${abs(v):.2f}" for k, v in gi.items() if k != "Tax effect of adjustments")
    if sid in SCOPE:
        need(sid, SCOPE[sid][1])
    slides = not mil
    if slides:
        sales, margin, madj = slide_guide(sid)
        need(f"{sid}:slides", f"${rep[0]:.2f} - ${rep[1]:.2f} ${adj[0]:.2f} - ${adj[1]:.2f}") if sid != "PN100" else need(f"{sid}:slides", "Midpoint $26.02 $26.70")
        if gfy >= 2024:
            assert release_guide(sid) == (sales[3], margin[3], madj[3]), (sid, "release and slides", release_guide(sid), sales[3], margin[3], madj[3])
        tot, mrep, mad = sales[3], margin[3], madj[3]
    else:
        tot, mrep, mad = release_guide(sid)
    g = {"fy": gfy, "published": pub(sid), "source": sid, "doc": f"{qn} release", "quote": quote, "eps_guide": rep,
         "eps_guide_note": (f"as reported" + (f", {SCOPE[sid][0]}" if sid in SCOPE else "") + f"; it holds, a share before tax: {held}; the company's adjusted ${adj[0]:.2f}"
                            + (f"-{adj[1]:.2f}" if adj[1] != adj[0] else "") + " also leaves out that amortization, which recurs, and is not used")}
    if slides:
        base = {k: S[k][2] for k in KS} if q == 4 else {k: v * 1000 for k, v in (guides or sheet["guides"])[-1]["seg_base_m"].items()}
        g.update({"seg_sales_guide": dict(zip(KS, sales)), "seg_margin_guide": dict(zip(KS, margin)), "seg_base_m": {k: M(v) for k, v in base.items()}})
        sb = sum(base.values())
        for j in (0, 1):                               # the company's range against what its segments give
            s_ = sum(base[k] * g["seg_sales_guide"][k][j] for k in KS) / sb
            w_ = {k: base[k] * (1 + g["seg_sales_guide"][k][j] / 100) for k in KS}
            m_ = sum(w_[k] * g["seg_margin_guide"][k][j] for k in KS) / sum(w_.values())
            if abs(s_ - tot[j]) >= 0.5 or abs(m_ - mrep[j]) >= 0.3:
                print("total against its segments:", sid, j, round(s_, 2), tot[j], round(m_, 2), mrep[j])
                assert abs(s_ - tot[j]) < 1.0 and abs(m_ - mrep[j]) < 0.7, (sid, j)
    g.update({"seg_guide_doc": f"the slides filed with the {qn} release (exhibit 99.2)" if slides else f"the {qn} release", "seg_names": NAMES,
              "total_sales_guide": tot, "total_margin_guide": mrep, "eps_guide_company": adj, "total_margin_company": mad,
              "total_note": "margins as reported, as the " + ("slides state" if slides else "release states")})
    guides.append(g)
    print(qn, pub(sid), "EPS", rep, "adjusted", adj, "| sales", tot, "| margin", mrep, "| orders", ov, "| signals", p["na_pct"], p["intl_pct"], p["sales_pct"], p["segm_bp"], p["ptm_bp"])

# ── dividends: each new quarterly rate from the first filing that states it in numbers ──
STATED = {"PN85": (1.33, "we declared a quarterly dividend of $1.33 on April 28, 2022, payable on June 3, 2022"), "PN90": (1.48, "$1.48 declared on April 27, 2023"),
          "PN95": (1.63, None), "PN100": (1.80, None), "PN106": (2.00, "we declared a quarterly cash dividend of $2.00 per share on April 23, 2026, payable on June 5, 2026")}
DIVS = {s: (v, f"The current annual dividend rate is ${v:.2f} per common share.") for s, v in {"PN87": 5.32, "PN92": 5.92, "PN97": 6.52, "PN102": 7.20, "PN108": 8.00}.items()}
rate = sheet["dividends"][-1]["quarterly"]
seq = sorted([(pub(p["source"]), 1, p["source"], p["_div"], None) for p in out] + [(pub(s), 1, s, round(v[0] / 4, 4), None) for s, v in DIVS.items()]
             + [(pub(s), 0, s, v, w or "") for s, (v, w) in STATED.items()])
divs = []
for day, _, sid, v, w in seq:
    if w is None:                                      # a release's table or a 10-K's rate: the rate paid, never one not yet stated
        assert v <= rate, (sid, v, rate)
        continue
    assert v > rate
    key = sid if SRC[sid][1] == "tenq" else f"{sid}:slides"
    if not w:
        w = re.search(rf"\${v:.2f} declared (?:on )?April \d+, 20\d\d", TXT[load(key)])[0]
    doc = SRC[sid][2] if SRC[sid][1] == "tenq" else f"the slides filed with the {next(q_ for q_, s in PRINTS if s == sid)} release"
    divs.append({"published": day, "source": sid, "quarterly": v, "quote": need(key, w), "note": f"${v:.2f} a quarter ({doc})"})
    rate = v
assert len(divs) == 5 and [out[-1]["_div"], out[2]["_div"]] == [2.0, 1.33]

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before; the company's own figure for a year keeps its place ──
BUS = {2022: ("Parker-Hannifin Corporation is a leading worldwide diversified manufacturer of motion and control technologies and systems, providing precision "
              "engineered solutions for a wide variety of mobile, industrial and aerospace markets.")}
BUS[2023] = BUS[2022]
BUS2 = ("we design, manufacture, and provide aftermarket support for highly engineered solutions that create value for customers primarily in aerospace & defense, in-plant & industrial "
        "equipment, transportation, off-highway, energy, and HVAC & refrigeration markets around the world.")
RISK = "Risks arising from uncertainty in worldwide and regional economic conditions may harm our business and make it difficult to project long-term performance."
CLIM = {2026: "These regulations or standards could mandate more restrictive requirements, such as stricter limits on greenhouse gas emissions"}
CLIM1 = "Increased regulation of greenhouse gas emissions and other climate change concerns could subject us to additional costs and restrictions"
DIST = {2022: "Diversified Industrial Segment products are marketed primarily through field sales employees and independent distributors."}
DIST1 = "We market our Diversified Industrial Segment products primarily through field sales employees and independent distributors located throughout the world."
AI = {2024: "the increased adoption of generative artificial intelligence may increase our vulnerability to cyber and data protection risks",
      2026: "if we cannot effectively position our products to serve the needs of artificial intelligence technology providers, including data center infrastructure"}
AI[2025] = AI[2024]
EVW = "Parker’s strength in electric vehicle motors, hydraulic and electrification technologies"
VERT = "aerospace & defense, in-plant & industrial equipment, transportation, off-highway, energy, and HVAC and refrigeration"
ABSENT = ("cyclical", "cloud", "e-commerce", "ecommerce", "online", "on-line", "streaming", "crypto", "blockchain", "bitcoin", "digital currenc", "GLP-1", "obesity", "semaglutide", "weight-loss")
CO = {y: next(p for p in out if p["quarter"] == f"Q4 FY{y % 100}") for y in (2022, 2023, 2024, 2025, 2026)}
GAAPN = "GAAP, as the company's adjusted figure also leaves out the amortization of acquired intangibles, which recurs"
VINT, moved = [], []
prior = sheet["history_vintages"][-1]
for sid, y in (("PN87", 2022), ("PN92", 2023), ("PN97", 2024), ("PN102", 2025), ("PN108", 2026)):
    ly = f"FY{y % 100:02d}"
    load(sid)
    mil = y >= 2025
    U, dec = (1, 0) if mil else (0.001, 1)
    M = lambda v: round(v * U, 3)
    f = lambda v: fm(M(v), dec)
    st = next(i for i in range(len(ROWS[sid])) if cells(sid, i)[0] == PTI and len(cells(sid, i)[1]) >= 3)      # the statement of income: the last sales line before its income
    a0, sales = row(sid, "Net [Ss]ales", 3, max(i for i in range(st) if re.fullmatch("Net [Ss]ales", cells(sid, i)[0]) and len(cells(sid, i)[1]) >= 3))
    _, eps = row(sid, "Diluted" if mil else "Diluted earnings per share", 3, a0)
    sh = [x if mil else x / 1e6 for x in row(sid, r"Diluted - weighted-average common shares(?:, assuming exercise of equity-based awards)?", 3)[1]]
    for w in ABSENT + (("artificial intelligence", "generative") if y <= 2023 else ()) + (("electric vehicle", "electrif", "battery-electric") if y != 2025 else ()):
        assert not re.search(rf"\b{w}", TXT[sid], re.I), (sid, "the word", w)
    i_p, pti = row(sid, PTI, 3, a0)
    _, tax = row(sid, "Income taxes", 3, i_p)
    tot_i, segop = row(sid, "Total segment operating income", 3)
    assert row(sid, PTI, 3, tot_i)[1] == pti
    if y <= 2023:                                      # the segment table prints the two industrial lines
        ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Diversified Industrial:"]
        s0, o0 = [i for i in ind if i < tot_i][-2:]
        SG = {k: [M(x) for x in row(sid, re.escape(lbl), 3, s0, stop=o0)[1][:2]] for k, lbl in SEG_ROWS}
    else:                                              # it prints the segment only; the lines are in management's discussion, in $M
        if y == 2026:
            SG = {k: row(sid, "Net sales", 2, next(i for i, l in enumerate(ROWS[sid]) if norm(l) == f"{lbl} businesses"))[1] for k, lbl in SEG_ROWS[:2]}
        else:
            SG = {k: row(sid, f"{lbl} businesses", 2)[1] for k, lbl in SEG_ROWS[:2]}
        i_s = next(i for i in range(tot_i, 0, -1) if cells(sid, i)[0] == "Diversified Industrial" and [round(M(x)) for x in cells(sid, i)[1][:2]] == [round(SG["na"][j] + SG["intl"][j]) for j in (0, 1)]
                   or cells(sid, i)[0] == "Diversified Industrial" and len(cells(sid, i)[1]) >= 3 and abs(M(cells(sid, i)[1][0]) - SG["na"][0] - SG["intl"][0]) <= 1)
        SG["aero"] = [M(x) for x in row(sid, "Aerospace Systems", 3, i_s)[1][:2]]
    assert all(abs(sum(v[j] for v in SG.values()) - M(sales[j])) <= (1.6 if y >= 2024 else 0.0015) for j in (0, 1)), (sid, SG, sales)
    H = {k: dict(prior[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    for i in range(3):
        k = str(y - i)
        if i == 0:
            assert CO[y]["fy_actual"]["gaap_eps"] == eps[0], (sid, k)
            H["eps_detail"][k] = {"printed": eps[0], "source": sid, "divided_by": 1, "gaap": eps[0], "basis": "GAAP"}
        else:                                          # no 10-K of the range restates an earlier year's EPS
            assert H["eps_detail"][k]["gaap"] == eps[i], (sid, k, H["eps_detail"][k], eps[i])
            if H["eps_detail"][k]["basis"] == "GAAP":
                H["eps_detail"][k]= {**H["eps_detail"][k], "source": sid}
        new_ = (H["eps_detail"][k]["printed"], round(M(sales[i]) / 1000, 6), round(sh[i], 3))
        if k in H["eps_normalized"]:
            old_ = tuple(H[f_][k] for f_ in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))
            assert old_[0] == new_[0] and abs(old_[1] - new_[1]) < 0.00051 and abs(old_[2] - new_[2]) < 0.09, (sid, k, old_, new_)
            if old_ != new_:
                moved.append((sid, k, old_, new_))
        H["eps_normalized"][k], H["revenue_usd_b"][k], H["diluted_shares_m"][k] = new_
        H["shares_detail"][k] = {"printed_m": round(sh[i], 6), "source": sid, "times": 1}
    keep = [str(n_) for n_ in range(y - 9, y + 1)]
    H = {k: {n_: v[n_] for n_ in keep} for k, v in H.items()}
    a = CO[y]["fy_actual"]
    assert (H["eps_normalized"][str(y)], H["revenue_usd_b"][str(y)]) == (a["eps_normalized"], a["revenue_usd_b"]) and abs(H["diluted_shares_m"][str(y)] - a["diluted_shares_m"]) < 0.002, (sid, a)
    assert (mg(pti[0], sales[0]), r4(tax[0] / pti[0]), mg(segop[0], sales[0]), pct(sales[1], sales[0])) == (a["pretax_margin"], a["tax_rate"], a["op_margin_reported"], a["sales_growth"]), sid
    bus, risk, clim, dist = need(sid, BUS.get(y, BUS2)), need(sid, RISK), need(sid, CLIM.get(y, CLIM1)), need(sid, DIST.get(y, DIST1))
    if y <= 2023:
        cars = need(sid, "cars and light trucks")
        ev = (f"EV's 'auto parts suppliers' is read as companies that live on cars: the FY{y} 10-K names '{cars}' as one of many end markets of the industrial businesses, and electric vehicles nowhere")
        ai = f"GENAI's core products are software, services and information: Parker makes physical motion and control products, and the FY{y} 10-K names artificial intelligence nowhere"
    else:
        vert = need(sid, VERT)
        ev = (f"EV's 'auto parts suppliers' is read as companies that live on cars: transportation is one of six market verticals the FY{y} 10-K names ('{vert}'), and "
              + (f"electric vehicles appear in it only as a market it supplies ('{need(sid, EVW)}')" if y == 2025 else "electric vehicles nowhere"))
        ai = (f"GENAI's core products are software, services and information: Parker makes physical motion and control products, and the FY{y} 10-K names artificial intelligence as "
              + ("a cyber risk, a technology to integrate and a kind of customer" if y == 2026 else "a cyber risk only") + f", not as a substitute for them: '{need(sid, AI[y])}'")
    _, cfo = row(sid, "Net cash provided by operating activities", 3)
    _, cx = row(sid, "Capital expenditures", 3)
    _, rp = row(sid, "Payments for common shares", 3)
    need(sid, DIVS[sid][1])
    items = []
    for n_ in keep:
        d_ = H["eps_detail"][n_]
        if d_["printed"] != d_["gaap"]:
            items.append(f"FY{n_[2:]} the company's ${d_['printed']:.2f} {d_['basis'].removesuffix(', as the company published it')} (${d_['gaap']:.2f} GAAP"
                         + (", restated for the change of inventory method" if n_ in ("2019", "2020") else "") + ")")
    items.append(f"FY21 {'and' if y == 2022 else 'to'} FY{y % 100} are {GAAPN}")
    srcs = [sid] + [s for s in dict.fromkeys([CO[y]["source"]] + [d_["source"] for k in reversed(keep) for d_ in (H["eps_detail"][k], H["shares_detail"][k])]) if s != sid]
    tests = {**{k: v for k, v in prior["one_off_test"].items() if k in keep}, str(y): CO[y]["_one"]}
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": ly, "company": "Parker-Hannifin Corporation",
                 "business_line": "motion and control products (Diversified Industrial; Aerospace Systems)",
                 "fiscal_year_ends": {k: f"{k}-06-30" for k in keep}, "eps_normalized": H["eps_normalized"], "eps_excluded": {}, "revenue_usd_b": H["revenue_usd_b"],
                 "diluted_shares_m": H["diluted_shares_m"], "eps_detail": H["eps_detail"], "shares_detail": H["shares_detail"],
                 "normalization": "diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it, except where the company published a figure without one-offs: " + "; ".join(items),
                 "shares_note": "average diluted shares, millions (the 10-Ks' five-year summaries and earnings-per-share notes)",
                 "pe_window_start": prior["pe_window_start"], "one_off_test": tests,
                 "prev_fy_sales_growth": a["sales_growth"], "prev_fy_op_margin": a["op_margin"], "prev_fy_op_margin_note": a["op_margin_note"] + f" (FY{y} 10-K)",
                 "check_pretax_margin": a["pretax_margin"], "check_pretax_note": f"{ly} income before taxes {f(pti[0])} / net sales {f(sales[0])} (FY{y} 10-K), as reported",
                 "tax_rate": a["tax_rate"], "tax_note": f"{ly} income taxes {f(tax[0])} on the same income (FY{y} 10-K)",
                 "fcf_label": ly, "fcf_b": round((cfo[0] + cx[0]) * U / 1000, 3),
                 "fcf_note": f"net cash provided by operating activities {f(cfo[0])} less capital expenditures {f(-cx[0])}",
                 "cash_return_text": f"{f(-rp[0])} paid for common shares in {ly}",
                 "groups": [[NAMES[k], SG[k][0], pct(SG[k][1], SG[k][0])] for k in KS],
                 "groups_basis": f"{ly} segment net sales, $M (FY{y} 10-K " + ("segment table)" if y <= 2023 else "management's discussion and segment table)"),
                 "dividend_annual": DIVS[sid][0], "dividend_note": f"${DIVS[sid][0]:.2f} a year, the current annual rate (FY{y} 10-K)",
                 "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial manufacturer",
                 "why": f"DURABLE: a diversified manufacturer that no 10-K to date calls cyclical. The FY{y} 10-K: '" + bus.rstrip(".") + "'; its risk factors: '" + risk.rstrip(".") + "'",
                 "cloud_note": f"the FY{y} 10-K does not use the word cloud, and Parker sells none of the products in that scope",
                 "ecommerce_note": (f"ECOMMERCE's 'distribution' is read as the retail and consumer distribution it displaces, which Parker does not run: the FY{y} 10-K says '"
                                    + dist.rstrip(".") + "', and never uses the words e-commerce or online"),
                 "streaming_note": "Parker owns no networks and sells no pay-TV",
                 "transition_note": (f"Parker holds no oil, gas or coal reserves and refines nothing (energy is one of the markets it sells to), and the FY{y} 10-K's climate words name "
                                     f"{'requirements' if y == 2026 else 'costs'}, not lost markets: '{clim}'"),
                 "ev_note": ev,
                 "crypto_note": f"Parker is no payments network, bank or exchange, and the FY{y} 10-K names no cryptocurrency or blockchain",
                 "genai_note": ai,
                 "glp1_note": f"GLP1's scope is food, drinks and medical devices: the FY{y} 10-K describes motion and control products and names neither obesity nor its drugs"})
    prior = VINT[-1]
for m in moved:
    print("a year the new 10-K prints in a coarser unit:", m)

for p in out:
    p.pop("_div"), p.pop("_one", None)
sheet["history_vintages"] += VINT
sheet["prints"] += out
sheet["guides"] += guides
sheet["dividends"] += divs
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_ph_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SRC)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(guides)} guides, {len(divs)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
