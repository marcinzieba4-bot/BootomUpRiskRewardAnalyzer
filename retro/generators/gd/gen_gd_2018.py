#!/usr/bin/env python3
"""
Extend retro/facts/GD.json with 2018-2021 (retro/README.md, "GD 2018-2021"), asserting that every earlier fact is unchanged.

    python3 retro/tools/edgar.py index 40533 DIR
    python3 retro/tools/edgar.py fetch 40533 DIR --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/gd/gen_gd_2018.py DIR          # -> retro/facts/GD.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

It reads the sheet of gen_gd.py, gen_gd_2010.py and gen_gd_2014.py (sources GD1-GD99 and what cites them) out of retro/facts/GD.json and compares it with
its hash, so it can run again on its own output; facts of later ranges are put back unchanged. Every figure is read from its own labelled row, every
quotation asserted. The generator asserts: the segments add to revenue, operating earnings and backlog; earnings before tax less tax are the earnings, and
over the shares the EPS; each full year agrees between the Q4 release and the 10-K that follows; the FY2017 10-K's quarterly high and low prices agree with
Yahoo's, and the average prices the company paid for its shares lie inside Yahoo's range of the same weeks.
It prints every year-ago figure that differs from that quarter's own release (pension cost from 2018, pension accounting from the Q4 2020 release).
"""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "GD.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── the 2008-2017 sheet, taken out of the current one and compared with its hash ──
LAST, LATE = "2017-12-31", "2021-12-31"
sheet = json.load(open(OUT, encoding="utf-8"))
cut = lambda ok: {k: ([x for x in v if ok(x["published"])] if isinstance(v, list) else {s: x for s, x in v.items() if ok(x["published"])} if k == "sources" else v)
                  for k, v in sheet.items() if not k.startswith("price_check_")}
old, late = cut(lambda d: d <= LAST), cut(lambda d: d > LATE)
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "dea6594880eaec5ae42bbefecd69c1b5c420cb06c71ddabbc0ef5e727191be18", ("the 2008-2017 facts changed", digest)

S8, S10, SQ = "eightk", "tenk", "tenq"
SRC = {
    "GD100": ("0000040533-18-000003", S8, "Q4 and full-year 2017 results (8-K)", "the Q4 2017 print and the 2017 figures, as reported and without the one-time charge from tax reform"),
    "GD101": ("0000040533-18-000008", S10, "FY2017 Form 10-K", "the FY2017 history vintage: 2013-2017, with 2015 and 2016 on the revenue standard of 2017; sales by group expected for 2018 (display only); the business and demand sentences"),
    "GD102": ("0000040533-18-000016", S8, "Q1 2018 results (8-K)", "the Q1 2018 print and the $0.93 quarterly dividend"),
    "GD103": ("0000040533-18-000018", SQ, "Q1 2018 Form 10-Q", "the revenue CSRA is expected to add in 2018 (display only)"),
    "GD104": ("0000040533-18-000040", S8, "Q2 2018 results (8-K)", "the Q2 2018 print, the first with CSRA and with five segments"),
    "GD105": ("0000040533-18-000043", SQ, "Q2 2018 Form 10-Q", "sales by segment expected for 2018 (display only)"),
    "GD106": ("0000040533-18-000058", S8, "Q3 2018 results (8-K)", "the Q3 2018 print"),
    "GD107": ("0000040533-18-000060", SQ, "Q3 2018 Form 10-Q", "sales by segment expected for 2018 (display only)"),
    "GD108": ("0000040533-19-000004", S8, "Q4 and full-year 2018 results (8-K)", "the Q4 2018 print and the 2018 figures"),
    "GD109": ("0000040533-19-000010", S10, "FY2018 Form 10-K", "the FY2018 history vintage: 2014-2018; sales by segment expected for 2019 (display only); the business and demand sentences"),
    "GD110": ("0000040533-19-000018", S8, "Q1 2019 results (8-K)", "the Q1 2019 print and the $1.02 quarterly dividend"),
    "GD111": ("0000040533-19-000046", S8, "Q2 2019 results (8-K)", "the Q2 2019 print"),
    "GD112": ("0000040533-19-000048", SQ, "Q2 2019 Form 10-Q", "sales by segment expected for 2019 (display only)"),
    "GD113": ("0000040533-19-000054", S8, "Q3 2019 results (8-K)", "the Q3 2019 print"),
    "GD114": ("0000040533-20-000007", S8, "Q4 and full-year 2019 results (8-K)", "the Q4 2019 print and the 2019 figures"),
    "GD115": ("0000040533-20-000015", S10, "FY2019 Form 10-K", "the FY2019 history vintage: 2015-2019; sales by segment expected for 2020 (display only); the business and demand sentences"),
    "GD116": ("0000040533-20-000026", S8, "Q1 2020 results (8-K)", "the Q1 2020 print and the $1.10 quarterly dividend"),
    "GD117": ("0000040533-20-000029", SQ, "Q1 2020 Form 10-Q", "Aerospace sales expected for 2020 after the cut in production (display only)"),
    "GD118": ("0000040533-20-000055", S8, "Q2 2020 results (8-K)", "the Q2 2020 print"),
    "GD119": ("0000040533-20-000057", SQ, "Q2 2020 Form 10-Q", "sales by segment expected for 2020 (display only)"),
    "GD120": ("0000040533-20-000061", S8, "Q3 2020 results (8-K)", "the Q3 2020 print"),
    "GD121": ("0000040533-21-000004", S8, "Q4 and full-year 2020 results (8-K)", "the Q4 2020 print, the first with four segments, and the 2020 figures"),
    "GD122": ("0000040533-21-000010", S10, "FY2020 Form 10-K", "the FY2020 history vintage: 2016-2020; sales by segment expected for 2021 (display only); the business and demand sentences"),
    "GD123": ("0000040533-21-000014", S8, "Q1 2021 results (8-K)", "the Q1 2021 print"),
    "GD124": ("0000040533-21-000016", SQ, "Q1 2021 Form 10-Q", "the $1.19 quarterly dividend"),
    "GD125": ("0000040533-21-000041", S8, "Q2 2021 results (8-K)", "the Q2 2021 print"),
    "GD126": ("0000040533-21-000043", SQ, "Q2 2021 Form 10-Q", "sales by segment expected for 2021 (display only)"),
    "GD127": ("0000040533-21-000047", S8, "Q3 2021 results (8-K)", "the Q3 2021 print"),
}
UNUSED = {"Q1 2019 10-Q": "0000040533-19-000021", "Q3 2019 10-Q": "0000040533-19-000056", "Q3 2020 10-Q": "0000040533-20-000063", "Q3 2021 10-Q": "0000040533-21-000050"}      # read; they hold no fact the models use
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid not in TXT:
        acc, folder = SRC[sid][:2]
        for p in {S10: ("10-K__*",), SQ: ("10-Q__*",), S8: ("EX-99.1__*", "EX-99__*")}[folder]:
            fs = glob.glob(os.path.join(DIR, folder, acc, p + ".rows.txt"))
            if fs:
                break
        assert len(fs) == 1, (sid, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace(",", "").replace("%", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—")


def row(sid, label, n, after=None, nth=0, span=None):
    """The first n numbers of the first row whose first cell matches the label, after the nth row matching 'after' (-1: the last), within 'span' rows."""
    load(sid)
    a = 0
    if after:
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l), re.I)]
        assert hits, (sid, "no row matches", after)
        a = hits[nth] + 1
    for line in ROWS[sid][a:a + span if span else None]:
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0], re.I):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                need(sid, line)
                return [num(c) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def prices():
    c = retro_tool.chart("GD")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    assert max(day(v["date"]) for v in c["events"]["splits"].values()) == "2006-03-27", "a split after 2006 needs its encoding"
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)


def published(sid):
    r = ACC[SRC[sid][0]]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    if t.hour >= 16:
        return next(x for x in DAYS if x > d), f"accepted {d} {t:%H:%M} ET, after the close: dated the next trading day", t
    assert d in PX, (sid, d, "not a trading day")
    return d, f"accepted {d} {t:%H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session"), t


PUB = {k: published(k) for k in SRC}
assert all(LAST < p[0] <= LATE for p in PUB.values()) and [p[0] for p in PUB.values()] == sorted(p[0] for p in PUB.values())
pub = lambda sid: PUB[sid][0]
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── prices: the FY2017 10-K's quarterly high and low against Yahoo's, on the company's own quarters (the 10-Qs' cover pages); later 10-Ks print none ──
QEND = {2016: ("04-03", "07-03", "10-02"), 2017: ("04-02", "07-02", "10-01")}
nprice, worst = 0, (0, None)
hi, lo = row("GD101", "High", 8, r"^Market price range", -1), row("GD101", "Low", 8, r"^Market price range", -1)
for i in range(8):                    # in order of time
    y, q = 2016 + i // 4, 1 + i % 4
    e = (f"{y - 1}-12-31",) + tuple(f"{y}-{x}" for x in QEND[y]) + (f"{y}-12-31",)
    ds = [d for d in DAYS if e[q - 1] < d <= e[q]]
    for printed, got in ((hi[i], max(PX[d][0] for d in ds)), (lo[i], min(PX[d][1] for d in ds))):
        nprice += 1
        worst = max(worst, (abs(got / printed - 1), f"{y} Q{q}: {printed} printed, {got:.2f} at Yahoo"))
print(f"price check: {nprice} figures, largest difference {worst[0] * 100:.2f}% ({worst[1]})")
assert worst[0] < 0.015
nbuy = 0                              # the average price paid for its shares in each period of a fourth quarter, inside Yahoo's range of the same days
for sid in ("GD101", "GD109", "GD122"):
    load(sid)
    for line in ROWS[sid]:
        m = re.match(r"(\d+/\d+/\d\d)-(\d+/\d+/\d\d) \| ([\d,]+) \| ([\d.]+) \| ", line)
        if m and num(m[3]) > 10000:
            a_, b_ = (dt.datetime.strptime(x, "%m/%d/%y").date().isoformat() for x in (m[1], m[2]))
            ds = [d for d in DAYS if a_ <= d <= b_]
            assert min(PX[d][1] for d in ds) <= float(m[4]) <= max(PX[d][0] for d in ds), (sid, line)
            need(sid, line)
            nbuy += 1
print(f"  {nbuy} average purchase prices inside Yahoo's range")
assert nbuy == 8

# ── the 10-Ks' five-year tables ──
FIVE, TEN_K = {}, {"GD101": 2017, "GD109": 2018, "GD115": 2019, "GD122": 2020}
AFT = r"^ITEM 6\. SELECTED FINANCIAL DATA$"
for sid, last in TEN_K.items():
    load(sid)
    k = next(i for i, l in enumerate(ROWS[sid]) if re.search(AFT, norm(l)))
    ys = next([int(c) for c in re.findall(r"\b20\d\d\b", l)] for l in ROWS[sid][k:k + 6] if len(re.findall(r"\b20\d\d\b", l)) == 5)
    assert ys == list(range(last, last - 5, -1)), (sid, ys)
    g = lambda lab, sub=AFT: row(sid, lab, 5, sub, span=45)
    d = {"rev": g("Revenues?"), "op": g("Operating earnings"), "tx": [abs(v) for v in g("Provision for income tax(?:es)?, net")], "ni": g(r"Earnings(?: \(loss\))? from continuing operations"), "bl": g("Total backlog"),
         "eps": g(r"Continuing operations(?: \(b\))?"), "sh": row(sid, "Diluted", 5, r"^Weighted average shares outstanding:$", 0, 4)}
    FIVE[sid] = {y: {n: v[i] for n, v in d.items()} for i, y in enumerate(ys)}
    for y, v in FIVE[sid].items():
        assert abs(v["ni"] / v["sh"] - v["eps"]) < 0.02, (sid, y)
for y in range(2013, 2021):           # a year two 10-Ks report differently
    vs = {s: tuple(FIVE[s][y][k] for k in ("rev", "op", "eps", "sh", "bl")) for s in TEN_K if y in FIVE[s]}
    if len(set(vs.values())) > 1:
        print(f"  {y}: the 10-Ks differ: {vs}")

# ── 2017: the company's figures without the one-time charge from tax reform (the Q4 2017 release, exhibits A and B) ──
R17, R18, K17, R20 = "GD100", "GD108", "GD101", "GD121"
need(R17, "• | A $119 million one-time, non-cash decrement to earnings in the fourth quarter from tax reform, primarily a provision that reduces the value of a future deferred tax asset")
need(R17, "Excluding the impact of tax reform, full-year earnings from continuing operations were $3 billion, up 13.1 percent, and diluted EPS from continuing operations was $9.95, a 15.2 percent increase (see Exhibit B).")
xt = lambda lab: [row(R17, lab, 1, r"^\(a\).*tax reform", n, 25)[0] for n in (0, 1)]
ADJ_EPS, ADJ_NI, ADJ_TX = (xt(l) for l in ("Adjusted non-GAAP diluted earnings per share from continuing operations", "Adjusted non-GAAP earnings from continuing operations", "Adjusted non-GAAP provision for income tax, net"))
assert ADJ_EPS == [2.50, 9.95] and ADJ_NI == [755, 3031] and ADJ_TX == [253, 1046] and xt("Non-GAAP adjustment for change in tax law") == [-119, -119]
assert ADJ_NI[1] - FIVE[K17][2017]["ni"] == 119 and abs(ADJ_NI[1] / FIVE[K17][2017]["sh"] - 9.95) < 0.005
need(R18, "Fourth-quarter 2018 earnings from continuing operations, which grew 42.9 percent over fourth-quarter 2017, would have grown 20.4 percent absent a one-time, non-cash decrement to earnings in 2017 from the 2017 Tax Cuts and Jobs Act.")
X17 = "before the one-time charge from tax reform"
ADJ = {2017: (ADJ_EPS[1], R17)}
# 2015 and 2016 on the revenue standard adopted on 2017-01-01, as the FY2016 10-K's Note S and the Q4 2016 release already gave them
assert (FIVE[K17][2015]["eps"], FIVE[K17][2016]["eps"]) == (9.29, 8.64)
# the change in pension accounting made with the Q4 2020 release moves $65M of 2017's tax: the charge falls to $54M and 2017 without it stays at $3,031M, or $9.95
assert FIVE["GD122"][2017]["tx"] == 1100 and FIVE[K17][2017]["tx"] == 1165
assert FIVE["GD122"][2017]["ni"] + (119 - 65) == ADJ_NI[1]

# ── history vintages ──
THREATS = "Levels of U.S. defense spending are driven by threats to national security."
WHY = {s: (THREATS, f"In {y}, approximately {n}% of our consolidated revenue was from the U.S. government.") for s, y, n in (("GD101", 2017, 60), ("GD109", 2018, 65), ("GD115", 2019, 65), ("GD122", 2020, 70))}
# what sits below continuing operations: (the text the trigger line prints, the rows and sentences it stands on)
BELOW = {
    "GD101": ("discontinued operations hold\n  nothing in 2017, after a loss of $107M after tax\n  in 2016 (FY2017 10-K).", ["Discontinued operations, net of tax | — | (107) | — | (140) | (129)"]),
    "GD109": ("a $13M tax cost on the sale of\n  operations that the purchase of CSRA required is in\n  discontinued operations, outside the EPS used here (FY2018 10-K).",
              ["Concurrent with the acquisition of CSRA, we were required by a government customer to dispose of certain CSRA operations to address an organizational conflict of interest with respect to services provided to the customer.",
               "However, the sale generated a taxable gain, resulting in tax expense of $13."]),
    "GD115": ("discontinued operations hold\n  nothing in 2019, after a tax cost of $13M\n  in 2018 (FY2019 10-K).", ["Discontinued operations, net of tax | — | (13) | — | (107) | —"]),
    "GD122": ("discontinued operations hold\n  nothing in 2020 and 2019, after a tax cost of $13M\n  in 2018 (FY2020 10-K).", ["Discontinued operations, net of tax | — | — | (13) | — | (107)"]),
}
LINES = {"GD101": old["history_vintages"][-1]["business_line"], "GD109": "business aviation, combat vehicles and munitions, information technology services, C4ISR solutions, shipbuilding",
         "GD115": "business aviation, combat vehicles and munitions, information technology services, C4ISR solutions, shipbuilding",
         "GD122": "business aviation, shipbuilding, combat vehicles and munitions, technology products and services"}
need("GD109", "information technology (IT) services; C4ISR (command, control, communications, computers, intelligence, surveillance and reconnaissance) solutions; and shipbuilding and ship repair.")
need("GD122", "business aviation; ship construction and repair; land combat vehicles, weapons systems and munitions; and technology products and services.")
# the 10-Ks' own words on each theme live while they are in force: a quotation, how often the word stands in the filing, the reading
CARBON, SHOP = r"climate change|\bcarbon|greenhouse|global warming|fossil", r"e-commerce|electronic commerce|online retail"
TV, CARS, COINS = r"\bstreaming|cable television|pay-tv", r"electric vehicle|electric-powered|electrif", r"cryptocurrenc|\bcrypto\b|blockchain|bitcoin|digital currenc|digital asset"
SHIPS = "no climate or carbon rule is named; gas-powered ships that cut emissions are something its shipyard has delivered"
silent = lambda doc: f"not named in the {doc}"
READS = {
    "GD101": {"CLOUD": ("The group is at the forefront of agile development, big data analytics and cloud and virtualization technologies and services, offering solutions that meet multiple federal government and military compliance requirements.", r"\bcloud", 4,
                        "the group’s information-technology services go mostly to government agencies, and the FY2017 10-K names the cloud four times, as work General Dynamics does for them and as a demand its security products meet"),
              "ECOMMERCE": (None, SHOP, 0, silent("FY2017 10-K")), "STREAMING": (None, TV, 0, silent("FY2017 10-K")), "ENERGY_TRANSITION": (None, CARBON, 0, SHIPS + " (FY2017 10-K)")},
    "GD109": {"CLOUD": ("IT infrastructure modernization: IT infrastructure modernization includes system development and engineering; data center consolidation; and cloud strategy, migration and operations.", r"\bcloud", 4,
                        "the Information Technology segment works for defense, intelligence and federal civilian customers, and the FY2018 10-K names the cloud four times, each time as a service General Dynamics itself sells"),
              "ECOMMERCE": (None, SHOP, 0, silent("FY2018 10-K")), "STREAMING": (None, TV, 0, silent("FY2018 10-K")), "ENERGY_TRANSITION": (None, CARBON, 0, SHIPS + " (FY2018 10-K)"), "EV": (None, CARS, 0, silent("FY2018 10-K"))},
    "GD115": {"CLOUD": ("We are working with the Department of Defense (DoD) to migrate its applications to the cloud.", r"\bcloud", 5,
                        "the Information Technology segment works for defense, intelligence and federal civilian customers, and the FY2019 10-K names the cloud five times, each time as a service General Dynamics itself sells"),
              "ECOMMERCE": (None, SHOP, 0, silent("FY2019 10-K")), "STREAMING": (None, TV, 0, silent("FY2019 10-K")), "ENERGY_TRANSITION": (None, CARBON, 0, SHIPS + " (FY2019 10-K)"), "EV": (None, CARS, 0, silent("FY2019 10-K")),
              "CRYPTO": (None, COINS, 0, silent("FY2019 10-K"))},
    "GD122": {"CLOUD": ("GDIT has significantly expanded its cloud footprint and now holds leading positions on two of the three pillars of the Pentagon’s enterprise cloud migration strategy", r"\bcloud", 8,
                        "the Technologies segment’s services go mostly to government agencies, and the FY2020 10-K names the cloud eight times, as a service General Dynamics itself sells and as a reason its customers buy more"),
              "ECOMMERCE": (None, SHOP, 0, silent("FY2020 10-K")), "STREAMING": (None, TV, 0, silent("FY2020 10-K")),
              "ENERGY_TRANSITION": ("The Aerospace segment is committed to sustainability and the reduction of aviation’s carbon footprint.", CARBON, 3, "the FY2020 10-K names carbon three times, on the sustainable aviation fuel and the offset credits its jet services sell, and no climate or carbon rule"),
              "EV": (None, CARS, 0, silent("FY2020 10-K")), "CRYPTO": (None, COINS, 0, silent("FY2020 10-K"))},
}
A, C, M, I = "Aerospace", "Combat Systems", "Marine Systems", "Information Systems and Technology"
IT, MS, TE = "Information Technology", "Mission Systems", "Technologies"
GR4, GR5, GR3 = (A, C, M, I), (A, C, IT, MS, M), (A, M, C, TE)
need("GD104", "Information Technology | 2,442 | 1,052 | 1,390 | 132.1%")
need(R20, "(b)Effective December 31, 2020, we have reorganized our Mission Systems and Information Technology business units into a single reporting unit — Technologies — to better reflect the way we are running the business, the overlap and commonality of customers, and customer demand for end-to-end solutions melding technology, hardware and software.")
TEN_GR = {"GD101": GR4, "GD109": GR5, "GD115": GR5, "GD122": GR3}
bare = lambda c: re.sub(r" \([a-z]\)$", "", norm(c))      # a label without its footnote letter
hist = {k: dict(old["history_vintages"][-1][k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail", "revenue_sources")}
vintages = []
for sid, y in TEN_K.items():
    doc, FY, d, p = f"FY{y} 10-K", f"FY{y % 100:02d}", FIVE[sid][y], FIVE[sid][y - 1]
    for yy, v in sorted(FIVE[sid].items()):
        Y = str(yy)
        hist["revenue_usd_b"][Y], hist["revenue_sources"][Y] = round(v["rev"] / 1000, 4), sid
        hist["diluted_shares_m"][Y], hist["shares_detail"][Y] = v["sh"], {"printed_m": v["sh"], "source": sid, "times": 1}
        if yy in ADJ:
            e_, s_ = ADJ[yy]
            hist["eps_normalized"][Y] = e_
            hist["eps_detail"][Y] = {"figure": e_, "printed": e_, "source": s_, "divided_by": 1, "basis": f"the company's, {X17}", "reported": v["eps"], "reported_source": sid}
        else:
            hist["eps_normalized"][Y] = v["eps"]
            hist["eps_detail"][Y] = {"figure": v["eps"], "printed": v["eps"], "source": sid, "divided_by": 1, "basis": "GAAP"}
    h = {k: {yy: v[yy] for yy in sorted(v) if y - 10 < int(yy) <= y} for k, v in hist.items()}
    assert all(list(v) == [str(yy) for yy in range(y - 9, y + 1)] for v in h.values()) and min(h["eps_normalized"].values()) > 0
    cited = set(h["revenue_sources"].values()) | {x["source"] for k in ("eps_detail", "shares_detail") for x in h[k].values()}
    src = [sid] + [s for s in list(old["sources"]) + list(SRC) if s in cited and s != sid]
    pt = row(sid, "Earnings from continuing operations before income tax(?:es)?", 3)[0]
    assert pt - d["tx"] == d["ni"], (sid, pt, d)
    c, ocf = (row(sid, l, 5, AFT, span=45)[0] for l in ("Cash and equivalents", "Net cash provided by operating activities"))
    bb = row(sid, "Purchases of common stock", 3)[0]
    k1, k2 = (need(sid, s) for s in WHY[sid])
    for q_ in BELOW[sid][1]:
        need(sid, q_)
    assert not re.search(r"(?i)\bcyclical", TXT[sid]), (sid, "the 10-K uses the word: read it")
    groups = []
    for G in TEN_GR[sid]:             # the segment note: revenues of three years beside operating earnings
        line = next(l for l in ROWS[sid] if bare(l.split(" | ")[0]) == G and l.count(" | ") == 9 and all(is_num(norm(x)) and num(x) > 1500 for x in l.split(" | ")[1:4]))
        need(sid, line)
        v = [num(x) for x in line.split(" | ")[1:4]]
        groups.append([G, round(v[0] / 1000, 3), pct(v[1], v[0])])
    assert round(sum(x[1] for x in groups), 3) == round(d["rev"] / 1000, 3), (sid, groups, d["rev"])
    text = "diluted EPS from continuing operations, each year from the latest 10-K that reports it"
    text += f"; {max(2010, y - 9)} to 2013 without the axle business, sold in January 2015"
    d12 = hist["eps_detail"]["2012"]
    text += f"; 2012 $6.48 {d12['basis'].split(chr(39) + 's, ')[1]} (a loss of ${-d12['reported']:.2f} as reported; Q4 2012 release)"
    text += "; 2015 and 2016 on the revenue standard adopted on January 1, 2017 ($9.08 and $9.87 as first reported)"
    text += f"; 2017 ${ADJ_EPS[1]:.2f} {X17} (${FIVE[sid][2017]['eps']:.2f} as reported" + (" in the 10-K, after a change in pension accounting" if sid == "GD122" else "") + "; Q4 2017 release)"
    tax = ADJ_TX[1] if y == 2017 else d["tx"]
    v_ = {
        "published": pub(sid), "doc": doc, "sources": src, "company": "General Dynamics Corporation", "exchange": "NYSE", "fy_label": FY, "kind": "DURABLE",
        "why": f"'{k1.rstrip('.')}' ({doc}, Item 1A): the 10-K does not call its markets cyclical, so DURABLE (the LMT reading); '{k2.rstrip('.')}' (Item 1A)",
        **h, "normalization": text, "pe_window_start": None,
        "prev_fy_op_margin": round(d["op"] / d["rev"] * 100, 2), "prev_fy_op_margin_note": f"operating earnings ${d['op']:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_pretax_margin": round(pt / d["rev"] * 100, 2), "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes ${pt:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_sales_growth": pct(p["rev"], d["rev"]), "prev_fy_backlog_pct": pct(p["bl"], d["bl"]), "prev_fy_op_growth": pct(p["op"], d["op"]),
        "tax_rate": round(tax / pt, 4), "tax_note": (f"provision for income taxes ${tax:,.0f}M {X17} (Q4 2017 release)" if y == 2017 else f"provision for income taxes ${tax:,.0f}M") + f" / earnings before income taxes ${pt:,.0f}M ({doc})",
        "cash_b": round(c / 1000, 3), "cash_label": FY, "cash_words": "cash and equivalents", "ocf_b": round(ocf / 1000, 3), "cash_return_text": f"common stock purchased ${-bb:,.0f}M in {y} ({doc})",
        "key_head": "The 10-K ties defense spending\n  to threats to national security; ",
        "litigation": BELOW[sid][0], "business_line": LINES[sid], "groups": groups, "groups_basis": f"{FY} net sales by {'group' if y == 2017 else 'segment'} ({doc})"}
    reads = {}
    for th, (qt, pat, n_, txt) in READS[sid].items():
        got = len(re.findall("(?i)" + pat, TXT[sid]))
        assert got == n_, (sid, th, got)
        if qt:
            need(sid, qt)
        reads[th] = txt
    if "ENERGY_TRANSITION" in READS[sid] and sid != "GD122":
        assert re.search(r"LNG\)-powered containerships", TXT[sid]) and "emissions" in TXT[sid], sid
    v_["theme_reads"] = reads
    vintages.append(v_)

# ── the quarterly releases ──
ORD, CUM = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}, {2: "Six Months", 3: "Nine Months", 4: "Twelve Months"}
PT = r"Earnings(?: \(loss\))?(?: from continuing operations)? before income tax(?:es)?"
NI = r"(?:Earnings(?: \(loss\))? from continuing operations|Net earnings)"
OPE = r"Operating earnings(?: \(loss\))?"


groups_of = lambda q, y: GR4 if (y, q) <= (2018, 1) else GR3 if (y, q) >= (2020, 4) else GR5      # the business groups or segments of the release


def rel(sid, q, y):
    """The quarter and the year to date of one release, each [this year, a year ago], whichever column comes first."""
    w = {2: "Six", 3: "Nine"}.get(q)
    GRQ = groups_of(q, y)
    qh = r"^Three Months Ended" + (" December 31" if q == 4 else "") + r" \| Variance$"
    ch = rf"^(?:{CUM.get(q)}|{w} Months Ended|Year Ended December 31) \| Variance$"
    o = {}
    for key, hd in (("q", qh), ("ytd", ch if q > 1 else qh)):
        load(sid)
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(hd, norm(l))]
        assert len(hits) == 2, (sid, hd, hits)
        for i in hits:
            m = re.findall(r"\b(20\d\d)(?=\D|$)", norm(ROWS[sid][i + 1]))
            assert len(m) == 2 and {int(x) for x in m} == {y, y - 1} and len(ROWS[sid][i + 1].split(" | ")) == 2, (sid, ROWS[sid][i + 1])
            need(sid, ROWS[sid][i + 1])
        flip = lambda v, m=m: v if int(m[0]) == y else v[::-1]
        g = lambda lab, nth=0: flip(row(sid, lab, 2, hd, nth, 32))
        o[key] = {"rev": g("Revenues?"), "op": g(OPE), "ni": g(NI), "pt": g(PT), "tx": [abs(v) for v in g("Provision for income tax(?:es)?(?:, net)?")]}
        j = next(k for k in range(hits[0], hits[0] + 34) if re.match(r"(?i)earnings(?: \(loss\))? per share\s*[-—–]\s*diluted", ROWS[sid][k]))
        line = ROWS[sid][j] if " | " in ROWS[sid][j] else ROWS[sid][j + 1]
        assert " | " in ROWS[sid][j] or line.lower().startswith("continuing operations |"), (sid, line)
        need(sid, line)
        o[key]["eps"] = flip([num(c) for c in line.split(" | ")[1:] if is_num(norm(c))][:2])
        o[key]["sh"] = flip(row(sid, r"Diluted weighted average shares outstanding(?: \(in millions\))?", 2, hd, 0, 40))
        a = hits[1] + next(k for k, l in enumerate(ROWS[sid][hits[1]:]) if re.fullmatch("Revenues?:", norm(l)))
        b = hits[1] + next(k for k, l in enumerate(ROWS[sid][hits[1]:]) if re.fullmatch(OPE + ":", norm(l)))
        for name, at in (("grev", a), ("gop", b)):
            o[key][name] = {}
            for G in list(GRQ) + (["Corporate"] if name == "gop" else []):
                line = next(l for l in ROWS[sid][at:at + 8] if bare(l.split(" | ")[0]) == G)
                need(sid, line)
                o[key][name][G] = flip([num(norm(x)) for x in line.split(" | ")[1:3]])
        for t in (0, 1):
            assert sum(v[t] for v in o[key]["grev"].values()) == o[key]["rev"][t] and sum(v[t] for v in o[key]["gop"].values()) == o[key]["op"][t], (sid, key, t)
            assert o[key]["pt"][t] - o[key]["tx"][t] == o[key]["ni"][t], (sid, key, t)
            assert abs(o[key]["ni"][t] / o[key]["sh"][t] - o[key]["eps"][t]) < 0.02, (sid, key, t)
    return o


def backlog(sid, q, y, GRQ):
    """Total backlog (funded and unfunded) by group at the end of a quarter, from the release's own table."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(rf"{ORD[q]} Quarter {y}(?: \(b\))?(?: \||:?\s*$)", l) and ROWS[sid][i + 1].startswith("Aerospace |"))
    r = {}
    for line in ROWS[sid][i + 1:i + 2 + len(GRQ)]:
        c = [norm(x) for x in line.split(" | ")]
        need(sid, line)
        r[bare(c[0]).rstrip("*")] = num(c[3])
        assert num(c[1]) + num(c[2]) == num(c[3]), (sid, line)
    assert sum(r[G] for G in GRQ) == r["Total"], (sid, r)
    return r


def deliveries(sid, y):
    """Finished aircraft delivered in the quarter: [this year, a year ago]."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"(?:Gulfstream )?(?:Green|Aircraft) Deliveries \(units\)", l))
    ys = [int(x) for x in re.findall(r"20\d\d", need(sid, ROWS[sid][i - 1]))][:2]
    line = next(l for l in ROWS[sid][i:i + 5] if l.startswith("Total |"))
    need(sid, line)
    v = [int(num(x)) for x in line.split(" | ")[1:3]]
    assert set(ys) == {y, y - 1}
    return v if ys[0] == y else v[::-1]


CASHED = {}


def cash(sid, y):
    """Common stock purchased and dividends paid, this year to date (the cash flow statement's column)."""
    i = next(i for i, l in enumerate(ROWS[sid]) if "CONSOLIDATED STATEMENT" in l and "CASH FLOWS" in l)
    ys = [int(x) for l in ROWS[sid][i:i + 6] for x in re.findall(r"\b(20\d\d)\b", l)][:2]
    assert set(ys) == {y, y - 1}, (sid, ys)
    k = ys.index(y)
    return -row(sid, "Purchases of common stock", 2)[k], -row(sid, "Dividends paid", 2)[k]


PRINTS = [("GD100", 4, 2017), ("GD102", 1, 2018), ("GD104", 2, 2018), ("GD106", 3, 2018), ("GD108", 4, 2018), ("GD110", 1, 2019), ("GD111", 2, 2019), ("GD113", 3, 2019), ("GD114", 4, 2019),
          ("GD116", 1, 2020), ("GD118", 2, 2020), ("GD120", 3, 2020), ("GD121", 4, 2020), ("GD123", 1, 2021), ("GD125", 2, 2021), ("GD127", 3, 2021)]
QUOTE = {              # what a release says of a one-off item, of the purchase or of the pandemic: one sentence, quoted
    "GD104": ["In the quarter, the company incurred one-time charges totaling $0.20 per share related to the acquisition of CSRA.", "Absent the charge, EPS would have been 15.1 percent higher than second-quarter 2017."],
    "GD106": ["While a large portion of the growth was attributed to the acquisition of CSRA, revenue in all segments grew."],
    "GD116": ["Travel restrictions due to the COVID-19 pandemic delayed deliveries of business-jet aircraft, which resulted in a $549 million decline in revenue for the Aerospace segment."]}
R606, A1707, PENS = "restated for the adoption of Accounting Standards Codification (ASC) Topic 606", "(ASU) 2017-07, Compensation - Retirement Benefits (Topic 715)", "restated for the retrospective application of a change in accounting principle related to the amortization of actuarial gains and losses"
BASIS = {("GD100",): (R606, "year-ago figures as this release restates them for the revenue standard adopted on January 1, 2017"),
         ("GD102", "GD104", "GD106", "GD108"): (A1707, "year-ago operating earnings as this release restates them for the new presentation of pension cost adopted on January 1, 2018"),
         ("GD121",): (PENS, "year-ago operating earnings as this release restates them for a change in pension accounting made in the fourth quarter of 2020")}
BASIS = {s: v for k, v in BASIS.items() for s in k}
MONTH = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NEXT = {1: "Q2 {y} print (late July)", 2: "Q3 {y} print (late October)", 3: "Q4 {y} print (late January)", 4: "Q1 {n} print (late April)"}
OWN = {(p["fy"], p["q"]): {"rev": p["raw"]["rev_m"], "op": p["raw"].get("op_reported_m", p["raw"]["op_m"]), "eps": p["eps_q"], "sh": p["diluted_shares_m"], "bl": p["raw"]["backlog_m"], "dl": p["raw"]["deliveries"]} for p in old["prints"]}
assert need("GD110", "(a) Reflects the acquisition of CSRA.") and need("GD103", "On April 3, 2018, we completed our acquisition of CSRA Inc. (CSRA) for $41.25 per share in cash.")
prints = []
for sid, q, y in PRINTS:
    o, b, b0, dl = rel(sid, q, y), backlog(sid, q, y, groups_of(q, y)), backlog(sid, q, y - 1, groups_of(q, y)), deliveries(sid, y)
    m = o["q"]
    own = OWN[(y - 1, q)]
    diff = []
    for k, now in (("rev", m["rev"][1]), ("op", m["op"][1]), ("eps", m["eps"][1]), ("sh", m["sh"][1]), ("bl", b0["Total"]), ("dl", dl[1])):
        if own[k] != now:
            diff.append(k)
            print(f"  {y} Q{q}: the year-ago {k} is {now}, {own[k]} in that quarter's own release")
    OWN[(y, q)] = {"rev": m["rev"][0], "op": m["op"][0], "eps": m["eps"][0], "sh": m["sh"][0], "bl": b["Total"], "dl": dl[0], "ni": m["ni"][0], "ytd": o["ytd"]}
    d, how, t = PUB[sid]
    assert t.hour < 16 and t.weekday() == 2, (sid, t)      # a Wednesday
    bb, dv = cash(sid, y)
    when = {1: "in the first quarter", 2: "in the first half", 3: "in the first nine months", 4: "in the year"}[q]
    r = {"rev_m": m["rev"][0], "rev_prior_m": m["rev"][1], "op_m": m["op"][0], "op_prior_m": m["op"][1], "backlog_m": b["Total"], "backlog_prior_m": b0["Total"],
         "diluted_shares_m": m["sh"][0], "deliveries": dl[0], "deliveries_prior": dl[1], "aero_backlog_m": b["Aerospace"], "aero_backlog_prior_m": b0["Aerospace"], "deliveries_words": "finished aircraft delivered"}
    e, e0, notes = m["eps"][0], m["eps"][1], []
    if sid == R17:                    # the quarter's EPS without the charge from tax reform; sales, operating earnings and margin do not hold it, so they are the reported ones
        r.update(margin_rev_m=r["rev_m"], op_reported_m=r["op_m"])
        assert e == 2.10
        e = ADJ_EPS[0]
        notes.append(f"EPS is the company's figure {X17}; ${m['eps'][0]:.2f} as reported")
    if sid == R18:                    # the year-ago quarter holds that charge: the company's figure, which its own comparison here rests on
        r.update(margin_rev_prior_m=r["rev_prior_m"], op_prior_reported_m=r["op_prior_m"])
        assert e0 == 2.10 and round((m["ni"][0] / ADJ_NI[0] - 1) * 100, 1) == 20.4
        e0 = ADJ_EPS[0]
        notes.append(f"the year-ago EPS is the company's figure {X17} (Q4 2017 release); ${m['eps'][1]:.2f} as reported")
    if sid in BASIS:
        load(sid)
        assert BASIS[sid][0] in TXT[sid], sid
        notes.append(BASIS[sid][1])
    if (2018, 2) <= (y, q) <= (2019, 1):
        notes.append("net sales and backlog hold CSRA, bought on April 3, 2018, and the year-ago ones do not")
    if sid in QUOTE:
        notes.append("the release: '" + " ".join(need(sid, s) for s in QUOTE[sid]).rstrip(".") + "'")
    if sid not in BASIS:              # a year-ago figure changed without a word in the release
        assert set(diff) <= ({"op"} if y == 2021 else set()), (sid, diff)
        if diff:
            assert need("GD122", PENS)
            notes.append("year-ago operating earnings as this release prints them, after the change in pension accounting of the fourth quarter of 2020")
    mg, mg0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": d, "source": sid, "release": f"{MONTH[t.month][:3]} {t.day}",
         "release_time": f"{'before the open' if (t.hour, t.minute) < (9, 30) else 'during the session'} on {MONTH[t.month][:3]} {t.day}: 8-K accepted {t:%H:%M} ET",
         "raw": r, "sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "backlog_pct": pct(r["backlog_prior_m"], r["backlog_m"]),
         "op_pct": pct(r["op_prior_m"], r["op_m"]), "op_margin": round(mg, 2), "op_margin_bp": round((mg - mg0) * 100, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": pct(e0, e), "diluted_shares_m": r["diluted_shares_m"], "next_print": NEXT[q].format(y=y, n=y + 1),
         "cash_return_text": f"common stock purchased ${bb:,.0f}M and dividends ${dv:,.0f}M {when} (Q{q} {y} release)"}
    assert bb > 0 and dv > 0
    if sid == R17:
        p["eps_reported"] = m["eps"][0]
    if sid == R18:
        p["eps_prior_reported"] = m["eps"][1]
    if notes:
        p["note"] = "; ".join(notes)
    if q == 4:
        a = o["ytd"]
        adj = y == 2017
        tx, pt, eps = ADJ_TX[1] if adj else a["tx"][0], a["pt"][0], ADJ_EPS[1] if adj else a["eps"][0]
        p["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": eps, "eps_reported": a["eps"][0], "revenue_usd_b": round(a["rev"][0] / 1000, 3), "diluted_shares_m": a["sh"][0],
            "normalization_note": f"{y} ${eps:.2f} " + (f"{X17} (${a['eps'][0]:.2f} as reported; Q4 {y} release)" if adj else f"(Q4 {y} release)"), "op_margin": round(a["op"][0] / a["rev"][0] * 100, 2), "pretax_margin": round(pt / a["rev"][0] * 100, 2),
            "pretax_margin_note": f"earnings from continuing operations before income taxes ${pt:,.0f}M / net sales ${a['rev'][0]:,.0f}M (Q4 {y} release)",
            "sales_growth": pct(a["rev"][1], a["rev"][0]), "backlog_pct": p["backlog_pct"], "op_growth": pct(a["op"][1], a["op"][0]),
            "tax_rate": round(tx / pt, 4), "tax_note": f"provision for income taxes ${tx:,.0f}M {X17 + ' ' if adj else ''}/ earnings before income taxes ${pt:,.0f}M",
            "groups": [[G, round(v[0] / 1000, 3), pct(v[1], v[0])] for G, v in a["grev"].items()], "groups_basis": f"FY{y % 100:02d} net sales by {'group' if adj else 'segment'} (Q4 {y} release)"}
        k, v = next((s, x) for s, x in zip(TEN_K, vintages) if x["fy_label"] == p["fy_actual"]["fy_label"])
        f = FIVE[k][y]
        same = {n: (f[n], w) for n, w in (("rev", a["rev"][0]), ("ni", a["ni"][0]), ("eps", a["eps"][0]), ("sh", a["sh"][0]), ("tx", a["tx"][0]), ("bl", b["Total"]), ("op", a["op"][0])) if f[n] != w}
        assert not same, (y, "the release and the 10-K differ", same)
        assert v["groups"] == p["fy_actual"]["groups"], (y, v["groups"], p["fy_actual"]["groups"])
        for n in ("rev", "op", "ni"):
            s = sum(OWN[(y, i)][n] for i in (1, 2, 3, 4)) if "ni" in OWN[(y, 1)] else None
            if s is not None and s != a[n][0]:
                print(f"  {y} {n}: the quarters' own releases add to {s}, the year is {a[n][0]}")
    prints.append(p)

# ── guides: no filing of these years states an EPS or a revenue figure for the company ahead ──
guides = []
for sid in SRC:
    body = TXT[load(sid)].split("EXHIBIT A")[0]
    assert not re.search(r"(?i)\b(?:expect|anticipate|guidance|outlook)\b[^.]*(?:per share|EPS)[^.]*\$\d", body) and not re.search(r"(?i)EPS guidance|earnings guidance|EPS outlook", body), (sid, "a guide sentence is not encoded")
need("GD103", "• | After a one-time charge of approximately $80 in the second quarter of 2018 associated with the costs to complete the acquisition, we expect the acquisition to be break even to slightly accretive to our diluted earnings per share in the second half of 2018.")

# ── sales by segment, as the 10-Ks and 10-Qs expect them: display only (the company gives no total, and none is derived) ──
E = "We expect the {} segment’s {} revenue to be "
seg = lambda n, y, rest: E.format(n, y) + rest
K18 = {A: ("We expect the Aerospace group’s 2018 revenue to increase between 2 and 3% from 2017.", "2-3%"), C: ("We expect the Combat Systems group’s 2018 revenue to increase between 3 and 4% from 2017.", "3-4%"),
       M: ("We expect the Marine Systems group’s 2018 revenue to increase between 5 and 6% from 2017.", "5-6%"), I: ("We expect the Information Systems and Technology group’s 2018 revenue to increase between 5 and 6% from 2017, with operating margin around 11%.", "5-6%")}
K20 = {A: (seg(A, 2020, "around $10 billion"), "about $10B"), C: (seg(C, 2020, "about $7.3 billion"), "about $7.3B"), IT: (seg(IT, 2020, "between $8.4 and $8.5 billion"), "$8.4-8.5B"),
       MS: (seg(MS, 2020, "between $5 and $5.1 billion"), "$5-5.1B"), M: (seg(M, 2020, "approximately $9.8 billion"), "about $9.8B")}
need("GD101", "do not include any estimated amounts for the CSRA acquisition and any associated impacts.")
need("GD117", "Therefore, the full-year outlook for our defense businesses remains unchanged.")
GROUPS_WORDS = [                      # (source, year, words, {segment: (quotation, words shown)}, sources of quotations taken over from the 10-K)
    ("GD101", 2018, "FY2017 10-K, without CSRA", K18, {}),
    ("GD103", 2018, "FY2017 10-K, and the Q1 2018 10-Q on CSRA", {**K18, I: ("• | CSRA is expected to add approximately $3.6 billion of revenue in 2018 to the Information Systems and Technology group’s revenue.", "5-6% and about $3.6B from CSRA")}, {A: "GD101", C: "GD101", M: "GD101"}),
    ("GD105", 2018, "Q2 2018 10-Q", {A: (seg(A, 2018, "around $8.6 billion"), "about $8.6B"), C: (seg(C, 2018, "between $6.3 and $6.35 billion"), "$6.3-6.35B"), IT: (seg(IT, 2018, "between $8.3 and $8.4 billion"), "$8.3-8.4B"),
                                     MS: ("We expect Mission Systems’ 2018 revenue to be between $4.8 and $4.9 billion", "$4.8-4.9B"), M: (seg(M, 2018, "slightly over $8.5 billion"), "slightly over $8.5B")}, {}),
    ("GD107", 2018, "Q3 2018 10-Q", {A: (seg(A, 2018, "around $8.5 billion"), "about $8.5B"), C: (seg(C, 2018, "approximately $6.2 billion"), "about $6.2B"), IT: (seg(IT, 2018, "approximately $8.2 billion"), "about $8.2B"),
                                     MS: ("We expect Mission Systems’ 2018 revenue to be between $4.8 and $4.9 billion", "$4.8-4.9B"), M: (seg(M, 2018, "slightly over $8.5 billion"), "slightly over $8.5B")}, {}),
    ("GD109", 2019, "FY2018 10-K", {A: (seg(A, 2019, "around $9.7 billion"), "about $9.7B"), C: (seg(C, 2019, "between $6.5 and $6.6 billion"), "$6.5-6.6B"), IT: (seg(IT, 2019, "approximately $8.3 billion"), "about $8.3B"),
                                    MS: (seg(MS, 2019, "between $4.8 and $4.9 billion"), "$4.8-4.9B"), M: (seg(M, 2019, "approximately $9 billion"), "about $9B")}, {}),
    ("GD112", 2019, "Q2 2019 10-Q", {A: ("We expect 2019 revenue in the Aerospace segment to be $9.95 billion", "$9.95B"), C: (seg(C, 2019, "approximately $6.8 billion"), "about $6.8B"), IT: (seg(IT, 2019, "approximately $8.5 billion"), "about $8.5B"),
                                     MS: (seg(MS, 2019, "approximately $5 billion"), "about $5B"), M: (seg(M, 2019, "approximately $9 billion"), "about $9B")}, {}),
    ("GD115", 2020, "FY2019 10-K", K20, {}),
    ("GD117", 2020, "Q1 2020 10-Q for Aerospace, the others unchanged from the FY2019 10-K", {**K20, A: ("we now expect the Aerospace segment’s 2020 revenue to be around $8.5 billion", "about $8.5B")}, {k: "GD115" for k in (C, IT, MS, M)}),
    ("GD119", 2020, "Q2 2020 10-Q", {A: ("we now expect the Aerospace segment’s 2020 revenue to be around $8.4 billion", "about $8.4B"), C: (seg(C, 2020, "about $7.3 billion"), "about $7.3B"), IT: (seg(IT, 2020, "around $8.1 billion"), "about $8.1B"),
                                     MS: (seg(MS, 2020, "around $4.9 billion"), "about $4.9B"), M: (seg(M, 2020, "approximately $9.6 billion"), "about $9.6B")}, {}),
    ("GD122", 2021, "FY2020 10-K", {A: (seg(A, 2021, "around $8 billion"), "about $8B"), M: (seg(M, 2021, "approximately $10.3 billion"), "about $10.3B"), C: (seg(C, 2021, "about $7.3 billion"), "about $7.3B"),
                                    TE: (seg(TE, 2021, "approximately $13.2 billion"), "about $13.2B")}, {}),
    ("GD126", 2021, "Q2 2021 10-Q", {A: (seg(A, 2021, "about $8.2 billion"), "about $8.2B"), M: (seg(M, 2021, "approximately $10.6 billion"), "about $10.6B"), C: (seg(C, 2021, "about $7.4 billion"), "about $7.4B"),
                                     TE: (seg(TE, 2021, "approximately $13 billion"), "about $13B")}, {})]
group_guides = []
for sid, fy, doc, w, other in GROUPS_WORDS:
    for G, (q, _) in w.items():
        need(other.get(G, sid), q)
    group_guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "words": {k: v[1] for k, v in w.items()}, "quotes": {k: v[0] for k, v in w.items()}})
for doc, acc in {**UNUSED, "Q1 2021 10-Q": SRC["GD124"][0]}.items():      # these give no sales by segment for the year: the last words stand
    f = glob.glob(os.path.join(DIR, SQ, acc, "10-Q__*.rows.txt"))
    assert len(f) == 1 and not re.search(r"segment’s 20\d\d revenue to be|20\d\d Outlook|(?:EPS|per share) (?:guidance|outlook)", norm(open(f[0], encoding="utf-8").read())), (doc, "an outlook is not encoded")

# ── dividends: each rate from the first filing read that states it ──
DIV = [("GD102", 0.93, "in March, the board of directors increased the company’s quarterly dividend to $0.93 per share", "raised in March 2018", "Q1 2018 release"),
       ("GD110", 1.02, "In March, the board of directors increased the company’s quarterly dividend to $1.02 per share.", "raised in March 2019", "Q1 2019 release"),
       ("GD116", 1.10, "In March, the board of directors increased the company’s quarterly dividend 8 cents to $1.10 per share", "raised in March 2020", "Q1 2020 release"),
       ("GD124", 1.19, "On March 3, 2021, our board of directors declared an increased quarterly dividend of $1.19 per share, the 24th consecutive annual increase.", "raised in March 2021", "Q1 2021 10-Q")]
dividends = []
for sid, v, qt, w, doc in DIV:
    need(sid, qt)
    for s in SRC:                     # no earlier filing read states the rate
        if (pub(s), int(s[2:])) < (pub(sid), int(sid[2:])):
            assert f"dividend of ${v:.2f}" not in TXT[load(s)] and f"to ${v:.2f} per share" not in TXT[s], (s, v)
    dividends.append({"published": pub(sid), "source": sid, "quarterly": v, "note": f"${v:.2f} quarterly, {w} ({doc})", "quote": qt})

SOURCES = {sid: {"published": pub(sid), "filed": PUB[sid][1], "title": f"General Dynamics Corporation, {title}",
                 "url": f"https://www.sec.gov/Archives/edgar/data/40533/{acc.replace('-', '')}/{acc}.txt", "supports": sup} for sid, (acc, _, title, sup) in SRC.items()}
new = {"history_vintages": vintages, "prints": prints, "guides": guides, "group_guides": group_guides, "dividends": dividends}
facts = {}
for k, v in old.items():
    facts[k] = {**v, **SOURCES, **late["sources"]} if k == "sources" else v + new.get(k, []) + late[k] if isinstance(v, list) else v
facts["price_check_2010"], facts["price_check_2014"] = sheet["price_check_2010"], sheet["price_check_2014"]
facts["price_check_2018"] = (f"The quarterly high and low prices of the FY2017 10-K for 2016-2017 ({nprice} comparisons) agree with Yahoo's within {int(worst[0] * 1000 + 1) / 10:.1f}%; the 10-Ks print none after it. "
                             f"The {nbuy} average prices the company paid for its shares in the fourth quarters of 2017, 2018 and 2020 lie inside Yahoo's range of the same days")
facts.update({k: v for k, v in sheet.items() if k not in facts})
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2018.json"), "w"), ensure_ascii=False)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("identical" if same else "DIFFERENT")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
print(f"{len(SOURCES)} sources, {len(prints)} prints, {len(guides)} guides, {len(vintages)} vintages, {sum(map(len, CHECK.values()))} strings")
for v in vintages:
    print(v["published"], v["eps_normalized"], v["diluted_shares_m"], v["groups"], v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["tax_rate"], v["cash_b"], v["ocf_b"], v["cash_return_text"])
for p in prints:
    print(p["quarter"], p["published"], p["release_time"][:18], p["sales_pct"], p["backlog_pct"], p["op_pct"], p["eps_pct"], p["op_margin"], p["op_margin_bp"], p["eps_q"], p["raw"]["deliveries"], p["cash_return_text"][:90])
