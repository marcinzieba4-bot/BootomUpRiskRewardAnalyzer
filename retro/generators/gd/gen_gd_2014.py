#!/usr/bin/env python3
"""
Extend retro/facts/GD.json with 2014-2017 (retro/README.md, "GD 2014-2017"), asserting that every earlier fact is unchanged.

    python3 retro/tools/edgar.py index 40533 DIR
    python3 retro/tools/edgar.py fetch 40533 DIR --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/gd/gen_gd_2014.py DIR          # -> retro/facts/GD.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

It reads the sheet of gen_gd.py and gen_gd_2010.py (sources GD1-GD67 and what cites them) out of retro/facts/GD.json and compares it with its hash, so it
can run again on its own output; facts of later ranges are put back unchanged. Every figure is read from its own labelled row, every quotation asserted.
The generator asserts: the four groups add to revenue, operating earnings and backlog; earnings before tax less tax are the earnings, and over the
shares the EPS; each full year agrees between the Q4 release and the 10-K that follows; and the 10-Ks' quarterly high and low prices agree with Yahoo's.
It prints every year-ago figure that differs from that quarter's own release (the axle business sold, the revenue standard of 2017).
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

# ── the 2008-2013 sheet, taken out of the current one and compared with its hash ──
LAST, LATE = "2013-12-31", "2017-12-31"
sheet = json.load(open(OUT, encoding="utf-8"))
cut = lambda ok: {k: ([x for x in v if ok(x["published"])] if isinstance(v, list) else {s: x for s, x in v.items() if ok(x["published"])} if k == "sources" else v)
                  for k, v in sheet.items() if not k.startswith("price_check_")}
old, late = cut(lambda d: d <= LAST), cut(lambda d: d > LATE)
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "d61df14c78a733f8ce71174a432f104794b9a0eff873b39dca052d170d29eebb", ("the 2008-2013 facts changed", digest)

S8, S10, SQ = "eightk", "tenk", "tenq"
SRC = {
    "GD68": ("0001193125-14-016779", S8, "Q4 and full-year 2013 results (8-K)", "the Q4 2013 print and the 2013 figures, and the Q4 2012 quarter without its charges"),
    "GD69": ("0000040533-14-000002", S10, "FY2013 Form 10-K", "the FY2013 history vintage: 2009-2013; sales by group expected for 2014 (display only); the business and demand sentences"),
    "GD70": ("0001193125-14-153740", S8, "Q1 2014 results (8-K)", "the Q1 2014 print and the $0.62 quarterly dividend"),
    "GD71": ("0000040533-14-000010", SQ, "Q1 2014 Form 10-Q", "sales by group expected for 2014 (display only)"),
    "GD72": ("0001193125-14-276389", S8, "Q2 2014 results (8-K)", "the Q2 2014 print"),
    "GD73": ("0000040533-14-000015", SQ, "Q2 2014 Form 10-Q", "sales by group expected for 2014 (display only)"),
    "GD74": ("0000040533-14-000024", S8, "Q3 2014 results (8-K)", "the Q3 2014 print"),
    "GD75": ("0000040533-14-000025", SQ, "Q3 2014 Form 10-Q", "sales by group expected for 2014 (display only)"),
    "GD76": ("0000040533-15-000004", S8, "Q4 and full-year 2014 results (8-K)", "the Q4 2014 print and the 2014 figures"),
    "GD77": ("0000040533-15-000009", S10, "FY2014 Form 10-K", "the FY2014 history vintage: 2010-2014; sales by group expected for 2015 (display only); the business and demand sentences"),
    "GD78": ("0000040533-15-000015", S8, "Q1 2015 results (8-K)", "the Q1 2015 print and the $0.69 quarterly dividend"),
    "GD79": ("0000040533-15-000016", SQ, "Q1 2015 Form 10-Q", "sales by group expected for 2015 (display only)"),
    "GD80": ("0000040533-15-000037", S8, "Q2 2015 results (8-K)", "the Q2 2015 print and EPS guide"),
    "GD81": ("0000040533-15-000038", SQ, "Q2 2015 Form 10-Q", "sales by group expected for 2015 (display only)"),
    "GD82": ("0000040533-15-000044", S8, "Q3 2015 results (8-K)", "the Q3 2015 print"),
    "GD83": ("0000040533-15-000046", SQ, "Q3 2015 Form 10-Q", "sales by group expected for 2015 (display only)"),
    "GD84": ("0000040533-16-000052", S8, "Q4 and full-year 2015 results (8-K)", "the Q4 2015 print and the 2015 figures"),
    "GD85": ("0000040533-16-000056", S10, "FY2015 Form 10-K", "the FY2015 history vintage: 2011-2015; sales by group expected for 2016 (display only); the business and demand sentences"),
    "GD86": ("0000040533-16-000063", S8, "Q1 2016 results (8-K)", "the Q1 2016 print and the $0.76 quarterly dividend"),
    "GD87": ("0000040533-16-000065", SQ, "Q1 2016 Form 10-Q", "sales by group expected for 2016 (display only)"),
    "GD88": ("0000040533-16-000079", S8, "Q2 2016 results (8-K)", "the Q2 2016 print and EPS guide"),
    "GD89": ("0000040533-16-000081", SQ, "Q2 2016 Form 10-Q", "sales by group expected for 2016 (display only)"),
    "GD90": ("0000040533-16-000088", S8, "Q3 2016 results (8-K)", "the Q3 2016 print"),
    "GD91": ("0000040533-16-000090", SQ, "Q3 2016 Form 10-Q", "sales by group expected for 2016 (display only)"),
    "GD92": ("0000040533-17-000002", S8, "Q4 and full-year 2016 results (8-K)", "the Q4 2016 print and the 2016 figures, also restated for the revenue standard adopted on January 1, 2017 (text only)"),
    "GD93": ("0000040533-17-000006", S10, "FY2016 Form 10-K", "the FY2016 history vintage: 2012-2016; sales by group expected for 2017 (display only); the business and demand sentences"),
    "GD94": ("0000040533-17-000012", S8, "Q1 2017 results (8-K)", "the Q1 2017 print and the $0.84 quarterly dividend"),
    "GD95": ("0000040533-17-000014", SQ, "Q1 2017 Form 10-Q", "sales by group expected for 2017 (display only)"),
    "GD96": ("0000040533-17-000031", S8, "Q2 2017 results (8-K)", "the Q2 2017 print and EPS guide"),
    "GD97": ("0000040533-17-000033", SQ, "Q2 2017 Form 10-Q", "sales by group expected for 2017 (display only)"),
    "GD98": ("0000040533-17-000040", S8, "Q3 2017 results (8-K)", "the Q3 2017 print"),
    "GD99": ("0000040533-17-000043", SQ, "Q3 2017 Form 10-Q", "sales by group expected for 2017 (display only)"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid not in TXT:
        acc, folder = SRC[sid][:2]
        for p in {S10: ("10-K__*",), SQ: ("10-Q__*",), S8: ("EX-99.1__*",)}[folder]:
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
    c = c.replace("$", "").replace(",", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c.rstrip("%"))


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

# ── prices: the 10-Ks' quarterly high and low against Yahoo's, on the company's own quarters (the 10-Qs' cover pages) ──
QEND = {2013: ("03-31", "06-30", "09-29"), 2014: ("03-30", "06-29", "09-28"), 2015: ("04-05", "07-05", "10-04"), 2016: ("04-03", "07-03", "10-02")}
nprice, worst = 0, (0, None)
for sid, last in (("GD69", 2013), ("GD77", 2014), ("GD85", 2015), ("GD93", 2016)):
    hi, lo = row(sid, "High", 8, r"^Market price range", -1), row(sid, "Low", 8, r"^Market price range", -1)
    for i in range(8):                # in order of time
        y, q = last - 1 + i // 4, 1 + i % 4
        if y < 2013:
            continue
        e = (f"{y - 1}-12-31",) + tuple(f"{y}-{x}" for x in QEND[y]) + (f"{y}-12-31",)
        ds = [d for d in DAYS if e[q - 1] < d <= e[q]]
        for printed, got in ((hi[i], max(PX[d][0] for d in ds)), (lo[i], min(PX[d][1] for d in ds))):
            nprice += 1
            worst = max(worst, (abs(got / printed - 1), f"{y} Q{q} {sid}: {printed} printed, {got:.2f} at Yahoo"))
print(f"price check: {nprice} figures, largest difference {worst[0] * 100:.2f}% ({worst[1]})")
assert worst[0] < 0.015

# ── the 10-Ks' five-year tables ──
FIVE, TEN_K = {}, {"GD69": 2013, "GD77": 2014, "GD85": 2015, "GD93": 2016}
AFT = r"^ITEM 6\. SELECTED FINANCIAL DATA$"
for sid, last in TEN_K.items():
    load(sid)
    k = next(i for i, l in enumerate(ROWS[sid]) if re.search(AFT, norm(l)))
    ys = next([int(c) for c in re.findall(r"\| (20\d\d)(?= |$)|^(20\d\d)(?= \|)", l) for c in c if c] for l in ROWS[sid][k:k + 6] if len(re.findall(r"\b20\d\d\b", l)) == 5)
    assert sorted(ys) == list(range(last - 4, last + 1)), (sid, ys)
    g = lambda lab, sub=AFT: row(sid, lab, 5, sub, span=45)
    d = {"rev": g("Revenues?"), "op": g("Operating earnings"), "tx": g("Provision for income tax(?:es)?, net"), "ni": g(r"Earnings(?: \(loss\))? from continuing operations"), "bl": g("Total backlog"),
         "eps": g(r"Continuing operations(?: \(b\))?"), "sh": row(sid, "Diluted", 5, r"^Weighted average shares outstanding:$", 0, 4)}
    FIVE[sid] = {y: {n: v[i] for n, v in d.items()} for i, y in enumerate(ys)}
    for y, v in FIVE[sid].items():
        assert abs(v["ni"] / v["sh"] - v["eps"]) < 0.02, (sid, y)
H12 = old["history_vintages"][-1]
for y in range(2009, 2017):           # a year two 10-Ks report differently: the axle business, moved to discontinued operations by the FY2014 10-K
    vs = {s: tuple(FIVE[s][y][k] for k in ("rev", "op", "eps", "sh", "bl")) for s in TEN_K if y in FIVE[s]}
    if len(set(vs.values())) > 1:
        print(f"  {y}: the 10-Ks differ: {vs}")

# ── 2012: the company's figures without the charges its Q4 release listed; the Q4 2013 release prints them again (exhibits K to M) ──
R12, R13 = "GD60", "GD68"
need(R13, "Exhibits K through M on the following pages were included in the 4Q12 earnings release and are provided herein to")
need(R13, "facilitate the comparison to 2013 operating results.")
need(R13, "Company-wide operating margins in 2013 were 11.4 percent for the fourth quarter and 11.8 percent for the full year, increasing over 2012 margins calculated on a non-GAAP basis for the same periods.")
XC = r"^CALCULATION OF ADJUSTED NON-GAAP EARNINGS FROM CONTINUING OPERATIONS AND$"
xc = lambda lab: row(R13, lab, 2, XC, 0, 30)
ADJ_EPS, ADJ_NI, ADJ_SH = (xc(l) for l in ("Adjusted non-GAAP diluted earnings per share from continuing operations", "Adjusted non-GAAP earnings from continuing operations", "Diluted weighted average shares outstanding"))
ADJ_REV, ADJ_OP = [], []
for hd in ("GAAPFourth Quarter2012", "GAAPTwelve Months2012"):      # GAAP, adjustments, adjusted
    i = next(i for i, l in enumerate(ROWS[R13]) if l.startswith(hd))
    line = [l for l in ROWS[R13][i:i + 15] if l.startswith("Total | ")][:2]
    v = [[num(c) for c in need(R13, l).split(" | ")[1:]] for l in line]
    assert all(a + b == c for a, b, c in v), v
    ADJ_REV.append(v[0][2]), ADJ_OP.append(v[1][2])
D12, Q12 = H12["eps_detail"]["2012"], next(p for p in old["prints"] if p["quarter"] == "Q4 2012")
assert ADJ_EPS == [1.39, 6.48] == [Q12["eps_q"], D12["figure"]] and ADJ_SH[1] == H12["diluted_shares_m"]["2012"]
assert [ADJ_REV[0], ADJ_OP[0]] == [Q12["raw"]["margin_rev_m"], Q12["raw"]["op_m"]] and Q12["fy_actual"]["op_margin"] == round(ADJ_OP[1] / ADJ_REV[1] * 100, 2)
X12 = D12["basis"].split("the company's, ")[1]

# ── 2015 and 2016 on the revenue standard adopted on 2017-01-01: the Q4 2016 release's exhibit K-1 and the FY2016 10-K's Note S (text only, never in the history) ──
R16, K16 = "GD92", "GD93"
i = next(i for i, l in enumerate(ROWS[load(R16)]) if l.startswith("2016 RESTATED (b)"))
tot = [[num(c) for c in need(R16, l).split(" | ")[1:]] for l in ROWS[R16][i:i + 20] if l.startswith("Total | ")][:2]
ep = [num(c) for c in need(R16, next(l for l in ROWS[R16][i:i + 20] if l.startswith("Earnings per share (a) |"))).split(" | ")[1:]]
R606 = {"rev": tot[0], "op": tot[1], "eps": ep}
assert all(abs(sum(v[:4]) - v[4]) <= 0.02 for v in R606.values()) and R606["eps"][4] == 8.64 and R606["rev"][4] == 30561, R606
need(K16, "Diluted earnings per share from continuing operations reflecting the adoption of ASC Topic 606 were $8.64 in 2016 and $9.29 in 2015.")

# ── history vintages ──
THREAT, THREATS = "U.S. defense spending is driven by threats to national security.", "Levels of U.S. defense spending are driven by threats to national security."
WHY = {
    "GD69": (THREAT, "In each of the past three years, approximately two-thirds of our revenues were from the U.S. government."),
    "GD77": (THREAT, "Approximately 60 percent of our revenues are from the U.S. government."),
    "GD85": (THREATS, "Approximately 55 percent of our revenue is from the U.S. government."),
    "GD93": (THREATS, "60 percent of our consolidated revenue in 2016 was from the U.S. government."),
}
# the A-12 case, settled, and what else sits below continuing operations: (the text the trigger line prints, the sentences it stands on)
BELOW = {
    "GD69": ("the A-12 contract\n  litigation was settled at a $129M loss after tax in 2013,\n  in discontinued operations (FY2013 10-K).", ["In 2013, we recognized a $129 loss, net of taxes, from the settlement of the A-12 litigation with the U.S. Navy.", "the Court dismissed the A-12 litigation on January 23, 2014"]),
    "GD77": ("a $146M loss after tax on the\n  sale of the axle business is in discontinued\n  operations, outside the EPS used here (FY2014 10-K).", ["In 2014, we entered into an agreement to sell our axle business in the Combat Systems group and recognized a $146 loss, net of tax (the sale was completed in January 2015)."]),
    "GD85": ("nothing is in discontinued\n  operations in 2015, after a $140M loss after tax\n  in 2014 (FY2015 10-K).", ["Discontinued operations, net of tax | — | (140) | (129) | 49 | 26"]),
    "GD93": ("a further $84M loss after tax\n  on the A-12 settlement is in discontinued operations,\n  outside the EPS used here (FY2016 10-K).", ["in the third quarter of 2016, we recognized an $84 loss, net of tax, to adjust the previously-recognized settlement value."]),
}
GOV = "the group’s information-technology services go mostly to government agencies, and the "
# the 10-Ks' own words on each theme live while they are in force: a quotation, how often the word stands in the filing, the reading
READS = {
    "GD69": {"CLOUD": ("We are at the forefront of cloud technologies and services.", r"\bcloud", 2, GOV + "FY2013 10-K names the cloud twice, as a service General Dynamics itself offers and as what a company it bought provides"),
             "ECOMMERCE": (None, r"e-commerce|electronic commerce|online retail", 0, "the FY2013 10-K does not name it")},
    "GD77": {"CLOUD": ("We are also at the forefront of cloud and virtualization technologies and services.", r"\bcloud", 1, GOV + "FY2014 10-K names the cloud once, as a service General Dynamics itself offers"),
             "ECOMMERCE": (None, r"e-commerce|electronic commerce|online retail", 0, "the FY2014 10-K does not name it"),
             "STREAMING": (None, r"\bstreaming|cable television|pay-tv", 0, "the FY2014 10-K does not name it"),
             "ENERGY_TRANSITION": (None, r"climate change|\bcarbon|greenhouse|global warming|fossil", 0, "the FY2014 10-K does not name climate or carbon rules; it names renewable fuels and gas-powered ships as things General Dynamics develops")},
    "GD85": {"CLOUD": ("We are also at the forefront of cloud and virtualization technologies and services.", r"\bcloud", 2, GOV + "FY2015 10-K names the cloud twice, as a service General Dynamics itself offers and as a demand its security products meet"),
             "ECOMMERCE": (None, r"e-commerce|electronic commerce|online retail", 0, "the FY2015 10-K does not name it"),
             "STREAMING": (None, r"\bstreaming|cable television|pay-tv", 0, "the FY2015 10-K does not name it"),
             "ENERGY_TRANSITION": (None, r"climate change|\bcarbon|greenhouse|global warming|fossil", 1, "the FY2015 10-K names greenhouse gas once, as what the renewable fuel Gulfstream buys saves, and stricter emission limits as a chance for its shipyards")},
    "GD93": {"CLOUD": ("The group is at the forefront of cloud and virtualization technologies and services, offering market-leading cloud-based solutions that meet multiple federal government and military compliance requirements.", r"\bcloud", 3, GOV + "FY2016 10-K names the cloud three times, as a service General Dynamics itself offers and as a demand its security products meet"),
             "ECOMMERCE": (None, r"e-commerce|electronic commerce|online retail", 0, "the FY2016 10-K does not name it"),
             "STREAMING": (None, r"\bstreaming|cable television|pay-tv", 0, "the FY2016 10-K does not name it"),
             "ENERGY_TRANSITION": (None, r"climate change|\bcarbon|greenhouse|global warming|fossil", 0, "the FY2016 10-K names no climate or carbon rule; it names stricter emission limits as a chance for its shipyards")},
}
GR = {"Aerospace": "aero", "Combat Systems": "combat", "Marine Systems": "marine", "Information Systems and Technology": "ist"}
hist = {k: dict(old["history_vintages"][-1][k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail", "revenue_sources")}
vintages = []
for sid, y in TEN_K.items():
    doc, FY, d, p = f"FY{y} 10-K", f"FY{y % 100:02d}", FIVE[sid][y], FIVE[sid][y - 1]
    for yy, v in sorted(FIVE[sid].items()):
        Y = str(yy)
        hist["revenue_usd_b"][Y], hist["revenue_sources"][Y] = round(v["rev"] / 1000, 4), sid
        if yy == 2012:
            hist["eps_normalized"][Y], hist["diluted_shares_m"][Y] = ADJ_EPS[1], ADJ_SH[1]
            hist["eps_detail"][Y] = {"figure": ADJ_EPS[1], "printed": ADJ_EPS[1], "source": R12, "divided_by": 1, "basis": f"the company's, {X12}", "reported": v["eps"], "reported_source": sid}
            hist["shares_detail"][Y] = {"printed_m": ADJ_SH[1], "source": R12, "times": 1}
        else:
            hist["eps_normalized"][Y], hist["diluted_shares_m"][Y] = v["eps"], v["sh"]
            hist["eps_detail"][Y] = {"figure": v["eps"], "printed": v["eps"], "source": sid, "divided_by": 1, "basis": "GAAP"}
            hist["shares_detail"][Y] = {"printed_m": v["sh"], "source": sid, "times": 1}
    h = {k: {yy: v[yy] for yy in sorted(v) if y - 10 < int(yy) <= y} for k, v in hist.items()}
    assert all(list(v) == [str(yy) for yy in range(y - 9, y + 1)] for v in h.values()) and min(h["eps_normalized"].values()) > 0
    cited = set(h["revenue_sources"].values()) | {x["source"] for k in ("eps_detail", "shares_detail") for x in h[k].values()}
    src = [sid] + [s for s in list(old["sources"]) + list(SRC) if s in cited and s != sid]
    new = y > 2013                    # from FY2014 the 10-Ks print the latest year first
    pt = row(sid, "Earnings from continuing operations before income tax(?:es)?", 3)[0 if new else 2]
    assert pt - d["tx"] == d["ni"], (sid, pt, d)
    c, ocf = (dict(zip(FIVE[sid], row(sid, l, 5, AFT, span=45)))[y] for l in ("Cash and equivalents", "Net cash provided by operating activities"))
    bb = row(sid, "Purchases of common stock", 3)[0 if new else 2]
    k1, k2 = (need(sid, s) for s in WHY[sid])
    for q_ in BELOW[sid][1]:
        need(sid, q_)
    assert not re.search(r"(?i)\bcyclical", TXT[sid]), (sid, "the 10-K uses the word: read it")
    groups = []
    for G in GR:                      # the segment note: revenues of three years beside operating earnings
        line = next(l for l in ROWS[sid] if re.fullmatch(G + r"(?: \(a\))?", norm(l.split(" | ")[0])) and l.count(" | ") == 9 and all(is_num(norm(x)) and num(x) > 1500 for x in l.split(" | ")[1:4]))
        need(sid, line)
        v = [num(x) for x in line.split(" | ")[1:4]]
        v = v if new else v[::-1]
        groups.append([G, round(v[0] / 1000, 3), pct(v[1], v[0])])
    assert round(sum(x[1] for x in groups), 3) == round(d["rev"] / 1000, 3), (sid, groups, d["rev"])
    text = "diluted EPS from continuing operations, each year from the latest 10-K that reports it"
    if y - 10 < 2006:
        text += "; figures printed before the 2-for-1 split of 2006-03-27 are halved"
    if y >= 2014:
        text += "; 2010 to 2013 without the axle business, sold in January 2015"
    text += f"; 2012 $6.48 {X12} (a loss of ${-FIVE[sid][2012]['eps']:.2f} as reported; Q4 2012 release)"
    if y == 2016:
        text += "; 2015 and 2016 as reported (the 10-K's Note S puts them at $9.29 and $8.64 under the revenue standard adopted on January 1, 2017)"
    v_ = {
        "published": pub(sid), "doc": doc, "sources": src, "company": "General Dynamics Corporation", "exchange": "NYSE", "fy_label": FY, "kind": "DURABLE",
        "why": f"'{k1.rstrip('.')}' ({doc}, Item 1A): the 10-K does not call its markets cyclical, so DURABLE (the LMT reading); '{k2.rstrip('.')}' (Item 1A)",
        **h, "normalization": text, "pe_window_start": None,
        "prev_fy_op_margin": round(d["op"] / d["rev"] * 100, 2), "prev_fy_op_margin_note": f"operating earnings ${d['op']:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_pretax_margin": round(pt / d["rev"] * 100, 2), "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes ${pt:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_sales_growth": pct(p["rev"], d["rev"]), "prev_fy_backlog_pct": pct(p["bl"], d["bl"]), "prev_fy_op_growth": pct(p["op"], d["op"]),
        "tax_rate": round(d["tx"] / pt, 4), "tax_note": f"provision for income taxes ${d['tx']:,.0f}M / earnings before income taxes ${pt:,.0f}M ({doc})",
        "cash_b": round(c / 1000, 3), "cash_label": FY, "cash_words": "cash and equivalents", "ocf_b": round(ocf / 1000, 3), "cash_return_text": f"common stock purchased ${-bb:,.0f}M in {y} ({doc})",
        "key_head": "The 10-K ties defense spending\n  to threats to national security; ",
        "litigation": BELOW[sid][0],
        "business_line": old["history_vintages"][-1]["business_line"], "groups": groups, "groups_basis": f"{FY} net sales by group ({doc})"}
    reads = {}
    for th, (qt, pat, n_, txt) in READS[sid].items():
        got = len(re.findall("(?i)" + pat, TXT[sid]))
        assert got == n_, (sid, th, got)
        if qt:
            need(sid, qt)
        reads[th] = txt
    v_["theme_reads"] = reads
    vintages.append(v_)

# ── the quarterly releases ──
ORD, CUM = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}, {2: "Six Months", 3: "Nine Months", 4: "Twelve Months"}
PT = r"Earnings(?: \(loss\))?(?: from continuing operations)? before income tax(?:es)?"
NI = r"(?:Earnings(?: \(loss\))? from continuing operations|Net earnings)"
OPE = r"Operating earnings(?: \(loss\))?"


def rel(sid, q, y):
    """The quarter and the year to date of one release, each [this year, a year ago], whichever column comes first."""
    w = {2: "Six", 3: "Nine"}.get(q)
    qh = rf"^(?:{ORD[q]} Quarter|Three Months Ended(?: December 31)?) \| Variance$"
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
        o[key] = {"rev": g("Revenues?"), "op": g(OPE), "ni": g(NI), "pt": g(PT), "tx": g("Provision for income tax(?:es)?(?:, net)?")}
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
            for G in list(GR) + (["Corporate"] if name == "gop" else []):
                line = next(l for l in ROWS[sid][at:at + 8] if norm(l.split(" | ")[0]) == G)
                need(sid, line)
                o[key][name][G] = flip([num(norm(x)) for x in line.split(" | ")[1:3]])
        for t in (0, 1):
            assert sum(v[t] for v in o[key]["grev"].values()) == o[key]["rev"][t] and sum(v[t] for v in o[key]["gop"].values()) == o[key]["op"][t], (sid, key, t)
            assert o[key]["pt"][t] - o[key]["tx"][t] == o[key]["ni"][t], (sid, key, t)
            assert abs(o[key]["ni"][t] / o[key]["sh"][t] - o[key]["eps"][t]) < 0.02, (sid, key, t)
    return o


def backlog(sid, q, y):
    """Total backlog (funded and unfunded) by group at the end of a quarter, from the release's own table."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(rf"{ORD[q]} Quarter {y}(?: \(b\))?(?: \||:?\s*$)", l) and ROWS[sid][i + 1].startswith("Aerospace |"))
    r = {}
    for line in ROWS[sid][i + 1:i + 6]:
        c = [norm(x) for x in line.split(" | ")]
        need(sid, line)
        r[c[0]] = num(c[3])
        assert num(c[1]) + num(c[2]) == num(c[3]), (sid, line)
    assert sum(r[G] for G in GR) == r["Total"], (sid, r)
    return r


def deliveries(sid, y):
    """Green aircraft delivered in the quarter: [this year, a year ago]."""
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


PRINTS = [("GD68", 4, 2013), ("GD70", 1, 2014), ("GD72", 2, 2014), ("GD74", 3, 2014), ("GD76", 4, 2014), ("GD78", 1, 2015), ("GD80", 2, 2015), ("GD82", 3, 2015), ("GD84", 4, 2015), ("GD86", 1, 2016), ("GD88", 2, 2016), ("GD90", 3, 2016), ("GD92", 4, 2016), ("GD94", 1, 2017), ("GD96", 2, 2017), ("GD98", 3, 2017)]
NOTE = {               # a one-off item a release names: one sentence, quoted
    "GD88": "Excluding a $23 million non-recurring gain on the sale of a business in the second quarter of 2015, margin expanded 60 basis points."}
RESTATED = "which we adopted on January 1, 2017"
MONTH = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NEXT = {1: "Q2 {y} print (late July)", 2: "Q3 {y} print (late October)", 3: "Q4 {y} print (late January)", 4: "Q1 {n} print (late April)"}
OWN = {(p["fy"], p["q"]): {"rev": p["raw"]["rev_m"], "op": p["raw"].get("op_reported_m", p["raw"]["op_m"]), "eps": p["eps_q"], "sh": p["diluted_shares_m"], "bl": p["raw"]["backlog_m"], "dl": p["raw"]["deliveries"]} for p in old["prints"]}
prints = []
for sid, q, y in PRINTS:
    o, b, b0, dl = rel(sid, q, y), backlog(sid, q, y), backlog(sid, q, y - 1), deliveries(sid, y)
    m = o["q"]
    own = OWN[(y - 1, q)]
    for k, now in (("rev", m["rev"][1]), ("op", m["op"][1]), ("eps", m["eps"][1]), ("sh", m["sh"][1]), ("bl", b0["Total"]), ("dl", dl[1])):
        if own[k] != now:
            print(f"  {y} Q{q}: the year-ago {k} is {now}, {own[k]} in that quarter's own release")
    OWN[(y, q)] = {"rev": m["rev"][0], "op": m["op"][0], "eps": m["eps"][0], "sh": m["sh"][0], "bl": b["Total"], "dl": dl[0], "ni": m["ni"][0], "ytd": o["ytd"]}
    d, how, t = PUB[sid]
    assert t.hour < 16 and t.weekday() == (4 if d == "2017-01-27" else 2), (sid, t)      # a Wednesday, and once a Friday, before the open
    bb, dv = cash(sid, y)
    when = {1: "in the first quarter", 2: "in the first half", 3: "in the first nine months", 4: "in the year"}[q]
    adj = sid == R13                  # the year-ago quarter is the loss of Q4 2012: the company's figures without its charges, which this release prints again
    r = {"rev_m": m["rev"][0], "rev_prior_m": m["rev"][1], "op_m": m["op"][0], "op_prior_m": ADJ_OP[0] if adj else m["op"][1], "backlog_m": b["Total"], "backlog_prior_m": b0["Total"],
         "diluted_shares_m": m["sh"][0], "deliveries": dl[0], "deliveries_prior": dl[1], "aero_backlog_m": b["Aerospace"], "aero_backlog_prior_m": b0["Aerospace"]}
    if adj:
        r.update(margin_rev_prior_m=ADJ_REV[0], op_prior_reported_m=m["op"][1])
        assert (m["eps"][1], m["op"][1]) == (-6.07, -1902)
    if y == 2017:                     # from 2017 the releases count finished aircraft as they are handed over, not green ones
        r["deliveries_words"] = "finished aircraft delivered"
    mg, mg0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r.get("margin_rev_prior_m", r["rev_prior_m"]) * 100
    e, e0 = m["eps"][0], ADJ_EPS[0] if adj else m["eps"][1]
    p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": d, "source": sid, "release": f"{MONTH[t.month][:3]} {t.day}",
         "release_time": f"{'before the open' if (t.hour, t.minute) < (9, 30) else 'during the session'} on {MONTH[t.month][:3]} {t.day}: 8-K accepted {t:%H:%M} ET",
         "raw": r, "sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "backlog_pct": pct(r["backlog_prior_m"], r["backlog_m"]),
         "op_pct": pct(r["op_prior_m"], r["op_m"]), "op_margin": round(mg, 2), "op_margin_bp": round((mg - mg0) * 100, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": pct(e0, e), "diluted_shares_m": r["diluted_shares_m"], "next_print": NEXT[q].format(y=y, n=y + 1),
         "cash_return_text": f"common stock purchased ${bb:,.0f}M and dividends ${dv:,.0f}M {when} (Q{q} {y} release)"}
    assert bb > 0 and dv > 0
    if sid in NOTE:
        p["note"] = f"the release: '{need(sid, NOTE[sid]).rstrip('.')}'"
    if adj:
        p["eps_prior_reported"] = m["eps"][1]
        p["note"] = (f"the year-ago operating earnings, margin and EPS are the company's figures {X12}, printed again in this release; as reported Q4 2012 was an operating loss of ${-m['op'][1]:,.0f}M "
                     f"and a loss of ${-m['eps'][1]:.2f} a share; net sales as reported")
    if sid == R16:
        p["note"] = (f"the release also restates 2016 for the revenue standard adopted on January 1, 2017: revenue ${R606['rev'][4]:,.0f}M, operating earnings ${R606['op'][4]:,.0f}M and EPS ${R606['eps'][4]:.2f}, "
                     f"against ${o['ytd']['rev'][0]:,.0f}M, ${o['ytd']['op'][0]:,.0f}M and ${o['ytd']['eps'][0]:.2f} as reported")
    if y == 2017:
        assert (m["rev"][1], m["op"][1], m["eps"][1]) == tuple(R606[k][q - 1] for k in ("rev", "op", "eps")) and RESTATED in TXT[sid], sid
        p["note"] = "year-ago figures as this release restates them for the revenue standard adopted on January 1, 2017"
    if q == 4:
        a = o["ytd"]
        tx, pt, op0 = a["tx"][0], a["pt"][0], ADJ_OP[1] if adj else a["op"][1]
        p["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": a["eps"][0], "eps_reported": a["eps"][0], "revenue_usd_b": round(a["rev"][0] / 1000, 3), "diluted_shares_m": a["sh"][0],
            "normalization_note": f"{y} ${a['eps'][0]:.2f} (Q4 {y} release)", "op_margin": round(a["op"][0] / a["rev"][0] * 100, 2), "pretax_margin": round(pt / a["rev"][0] * 100, 2),
            "pretax_margin_note": f"earnings from continuing operations before income taxes ${pt:,.0f}M / net sales ${a['rev'][0]:,.0f}M (Q4 {y} release)",
            "sales_growth": pct(a["rev"][1], a["rev"][0]), "backlog_pct": p["backlog_pct"], "op_growth": pct(op0, a["op"][0]),
            "tax_rate": round(tx / pt, 4), "tax_note": f"provision for income taxes ${tx:,.0f}M / earnings before income taxes ${pt:,.0f}M",
            "groups": [[G, round(v[0] / 1000, 3), pct(v[1], v[0])] for G, v in a["grev"].items()], "groups_basis": f"FY{y % 100:02d} net sales by group (Q4 {y} release)"}
        k, v = next((s, x) for s, x in zip(TEN_K, vintages) if x["fy_label"] == p["fy_actual"]["fy_label"])
        f = FIVE[k][y]
        assert (f["rev"], f["op"], f["ni"], f["eps"], f["sh"], f["tx"], f["bl"]) == (a["rev"][0], a["op"][0], a["ni"][0], a["eps"][0], a["sh"][0], a["tx"][0], b["Total"]), (y, "the release and the 10-K differ")
        assert v["groups"] == p["fy_actual"]["groups"], (y, v["groups"], p["fy_actual"]["groups"])
        if adj:                       # 2013 against 2012 without its charges, as the release compares them
            v["prev_fy_op_growth"] = p["fy_actual"]["op_growth"]
        assert "6.48" not in TXT[k], (k, "the 10-K prints a figure for 2012 without the charges: read it")
        for n in ("rev", "op", "ni"):
            s = sum(OWN[(y, i)][n] for i in (1, 2, 3, 4)) if (y, 1) in OWN and "ni" in OWN[(y, 1)] else None
            if s is not None and s != a[n][0]:
                print(f"  {y} {n}: the quarters' own releases add to {s}, the year is {a[n][0]}")
    prints.append(p)

# ── guides: company-wide figures, each quoted ──
GUIDES = [
    ("GD80", 2015, "Q2 2015 release", "The company is increasing full-year EPS guidance for continuing operations from $8.05 - $8.10 to $8.70 - $8.80."),
    ("GD88", 2016, "Q2 2016 release", "Given the strong performance in the first half of 2016, the company is increasing full-year EPS guidance for continuing operations from $9.20 to $9.70."),
    ("GD96", 2017, "Q2 2017 release", "The company is increasing its full-year EPS guidance from $9.50 - $9.55 to $9.70 - $9.75.")]
guides = []
for sid, fy, doc, words in GUIDES:
    v = [float(x) for x in re.findall(r"\$(\d+\.\d\d)", need(sid, words))]      # the old range (or level), then the new one: no earlier filing gives the old one
    v = v[len(v) // 2:] * (1 if len(v) == 4 else 2)
    assert len(v) == 2 and v[0] <= v[1]
    guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "eps_guide": v, "eps_words": words})
for sid in SRC:                       # the other releases, the 10-Ks and the 10-Qs state no EPS for a year ahead
    if sid not in {g[0] for g in GUIDES}:
        body = TXT[load(sid)].split("EXHIBIT A")[0]
        assert not re.search(r"(?i)\b(?:expect|anticipate|guidance|outlook)\b[^.]*(?:per share|EPS)[^.]*\$\d", body) and not re.search(r"EPS guidance|earnings guidance", body), (sid, "a guide sentence is not encoded")
need(R16, "The company will provide its 2017 financial outlook on the financial results conference call, held at 9 a.m. EST, on Friday,")

# ── sales by group, as the 10-Ks and 10-Qs expect them: display only (the company gives no total, and none is derived) ──
A, C, M, I = GR
# FY2016 10-K and after: against 2016 on the revenue standard adopted on January 1, 2017
GROUPS_WORDS = [
    ("GD69", 2014, "FY2013 10-K", {A: ("we expect an increase of approximately 11 percent in the group’s revenues in 2014 compared with 2013", "about 11%"), C: ("We expect the Combat Systems group’s revenues in 2014 to decrease 4 to 4.5 percent from 2013", "down 4-4.5%"),
        M: ("We expect the Marine Systems group’s 2014 revenues to increase 2.5 percent from 2013", "2.5%"), I: ("We expect 2014 revenues in the Information Systems and Technology group to decrease nearly 20 percent from 2013", "down nearly 20%")}),
    ("GD71", 2014, "Q1 2014 10-Q", {A: ("We expect an increase of approximately 11 percent in the group’s full-year revenues in 2014 compared with 2013", "about 11%"), C: ("We expect the Combat Systems group’s full-year revenues in 2014 to decrease 4 to 4.5 percent from 2013", "down 4-4.5%"),
        M: ("We expect the Marine Systems group’s 2014 full-year revenues to increase about 2.5 percent from 2013", "about 2.5%"), I: ("We expect 2014 full-year revenues in the Information Systems and Technology group to decrease nearly 20 percent from 2013", "down nearly 20%")}),
    ("GD73", 2014, "Q2 2014 10-Q", {A: ("We expect an increase of approximately 8 percent in the group’s full-year revenues in 2014 compared with 2013", "about 8%"), C: ("We expect the Combat Systems group’s full-year revenues in 2014 to be about $5.7 billion", "about $5.7B"),
        M: ("We expect the Marine Systems group’s 2014 full-year revenues to increase about 4.5 percent from 2013", "about 4.5%"), I: ("We expect 2014 full-year revenues in the Information Systems and Technology group to decrease 15 percent from 2013", "down 15%")}),
    ("GD75", 2014, "Q3 2014 10-Q", {A: ("We expect an increase of approximately 8 percent in the group's full-year revenues in 2014 compared with 2013", "about 8%"), C: ("We expect the Combat Systems group’s full-year revenues in 2014 to be about $5.7 billion", "about $5.7B"),
        M: ("We expect the Marine Systems group’s 2014 full-year revenues to increase about 7 percent from 2013", "about 7%"), I: ("We expect 2014 full-year revenues in the Information Systems and Technology group to be approximately $9 billion, down 12 percent from 2013", "about $9B, down 12%")}),
    ("GD77", 2015, "FY2014 10-K", {A: ("We expect an increase of approximately 8 percent in the group’s revenues in 2015 compared with 2014", "about 8%"), C: ("We expect the Combat Systems group’s revenues and margins in 2015 to be consistent with 2014", "about flat"),
        M: ("We expect the Marine Systems group’s 2015 revenues to increase 2 to 2.5 percent from 2014", "2-2.5%"), I: ("We expect 2015 revenues in the Information Systems and Technology group to decrease approximately 5.5 percent from 2014", "down about 5.5%")}),
    ("GD79", 2015, "Q1 2015 10-Q", {A: ("we expect an increase of approximately 8 percent in the group's full-year revenues in 2015 compared with 2014", "about 8%"), C: ("we expect the Combat Systems group’s revenues and operating margins in 2015 to be consistent with 2014", "about flat"),
        M: ("we expect the Marine Systems group’s 2015 full-year revenues to increase approximately 2 to 2.5 percent from 2014", "about 2-2.5%"), I: ("we expect 2015 full-year revenues in the Information Systems and Technology group to decrease approximately 5.5 percent from 2014", "down about 5.5%")}),
    ("GD81", 2015, "Q2 2015 10-Q", {A: ("We expect an increase in the group's full-year revenues of approximately 6 percent in 2015 compared with 2014", "about 6%"), C: ("We expect the Combat Systems group’s 2015 revenues to be generally consistent with 2014", "about flat"),
        M: ("We expect the Marine Systems group’s 2015 full-year revenues to increase approximately 7 percent from 2014", "about 7%"), I: ("We expect 2015 full-year revenues in the Information Systems and Technology group to be essentially flat compared with 2014", "about flat")}),
    ("GD83", 2015, "Q3 2015 10-Q", {A: ("We expect an increase in the group's full-year revenue of approximately 4 percent in 2015 compared with 2014", "about 4%"), C: ("We expect the Combat Systems group’s 2015 revenue to be generally consistent with 2014", "about flat"),
        M: ("We expect the Marine Systems group’s 2015 full-year revenue to increase approximately 7 percent from 2014", "about 7%"), I: ("We expect 2015 full-year revenue in the Information Systems and Technology group to be essentially flat compared with 2014", "about flat")}),
    ("GD85", 2016, "FY2015 10-K", {A: ("We expect the group’s 2016 revenue to be modestly higher and margin somewhat lower compared with 2015", "modestly higher"), C: ("We expect the Combat Systems group’s revenue to increase slightly in 2016", "up slightly"),
        M: ("We expect the Marine Systems group’s 2016 revenue to be consistent with 2015", "about flat"), I: ("We expect 2016 revenue in the Information Systems and Technology group to be consistent with 2015", "about flat")}),
    ("GD87", 2016, "Q1 2016 10-Q", {A: ("We expect the group's full-year revenue to be slightly lower and operating margin somewhat higher compared with 2015", "slightly lower"), C: ("We expect the Combat Systems group’s full-year revenue to increase slightly in 2016", "up slightly"),
        M: ("We expect the Marine Systems group’s full-year 2016 revenue to be consistent with 2015", "about flat"), I: ("We expect full-year 2016 revenue in the Information Systems and Technology group to be consistent with 2015", "about flat")}),
    ("GD89", 2016, "Q2 2016 10-Q", {A: ("We expect the group's full-year 2016 revenue to be between $8.5 and $8.6 billion", "$8.5-8.6B"), C: ("We expect the Combat Systems group’s full-year revenue to increase slightly in 2016", "up slightly"),
        M: ("We expect the Marine Systems group’s full-year 2016 revenue to be somewhat higher compared with 2015", "somewhat higher"), I: ("We expect full-year 2016 revenue in the Information Systems and Technology group to be up slightly from 2015", "up slightly")}),
    ("GD91", 2016, "Q3 2016 10-Q", {A: ("We expect the group's full-year 2016 revenue to be between $8.4 and $8.5 billion", "$8.4-8.5B"), C: ("We expect the Combat Systems group’s full-year revenue to increase slightly in 2016", "up slightly"),
        M: ("We expect the Marine Systems group’s full-year 2016 revenue to be somewhat higher compared with 2015", "somewhat higher"), I: ("We expect full-year 2016 revenue in the Information Systems and Technology group to be up slightly from 2015", "up slightly")}),
    ("GD93", 2017, "FY2016 10-K", {A: ("We expect the Aerospace group’s 2017 revenue to be up about 6 percent from 2016", "about 6%"), C: ("We expect the Combat Systems group’s revenue to increase between 6 and 7 percent in 2017", "6-7%"),
        M: ("We expect the Marine Systems group’s revenue to decrease slightly in 2017", "down slightly"), I: ("We expect the Information Systems and Technology group’s revenue to increase slightly in 2017", "up slightly")}),
    ("GD95", 2017, "Q1 2017 10-Q", {A: ("We expect the group’s full-year 2017 revenue to increase about 6 percent from 2016", "about 6%"), C: ("We expect the Combat Systems group’s full-year revenue to increase between 6 and 7 percent in 2017", "6-7%"),
        M: ("We expect the Marine Systems group’s full-year revenue to decrease slightly in 2017", "down slightly"), I: ("We expect full-year revenue in the Information Systems and Technology group to increase slightly in 2017", "up slightly")}),
    ("GD97", 2017, "Q2 2017 10-Q", {A: ("We expect the group’s full-year 2017 revenue to be approximately $8.1 billion", "about $8.1B"), C: ("We expect the Combat Systems group’s full-year revenue to increase approximately 7% in 2017", "about 7%"),
        M: ("We expect the Marine Systems group’s full-year revenue to be about $8.1 billion", "about $8.1B"), I: ("We expect full-year revenue in the Information Systems and Technology group to be essentially flat from 2016", "about flat")}),
    ("GD99", 2017, "Q3 2017 10-Q", {A: ("We expect the group’s full-year 2017 revenue to be consistent with our second-quarter estimate of approximately $8 to $8.1 billion", "about $8-8.1B"), C: ("We expect the Combat Systems group’s full-year 2017 revenue to be consistent with our prior outlook of $5.9 billion", "about $5.9B"),
        M: ("We expect the Marine Systems group’s full-year 2017 revenue to remain steady compared with 2016", "about flat"), I: ("We expect full-year revenue in the Information Systems and Technology group to be essentially flat from 2016", "about flat")})]
group_guides = []
for sid, fy, doc, w in GROUPS_WORDS:
    for q, _ in w.values():
        need(sid, q)
    group_guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "words": {k: v[1] for k, v in w.items()}, "quotes": {k: v[0] for k, v in w.items()}})

# ── dividends: each rate from the first filing read that states it ──
DIV = [("GD70", 0.62, "in March, the board of directors increased the company’s quarterly dividend by 10.7 percent to $0.62 per share", "raised in March 2014", "Q1 2014 release"),
       ("GD78", 0.69, "in March, the board of directors increased the company’s quarterly dividend by 11.3 percent to $0.69 per share", "raised in March 2015", "Q1 2015 release"),
       ("GD86", 0.76, "in March, the board of directors increased the company’s quarterly dividend by 10.1 percent to $0.76 per share", "raised in March 2016", "Q1 2016 release"),
       ("GD94", 0.84, "in March, the board of directors increased the company’s quarterly dividend by 10.5 percent to $0.84 per share", "raised in March 2017", "Q1 2017 release")]
dividends = []
for sid, v, qt, w, doc in DIV:
    need(sid, qt)
    for s in SRC:                     # no earlier filing read states the rate
        if SRC[s][1] in (S8, SQ, S10) and pub(s) < pub(sid):
            assert f"quarterly dividend of ${v:.2f}" not in TXT[load(s)] and f"to ${v:.2f} per share" not in TXT[s], (s, v)
    dividends.append({"published": pub(sid), "source": sid, "quarterly": v, "note": f"${v:.2f} quarterly, {w} ({doc})", "quote": qt})

SOURCES = {sid: {"published": pub(sid), "filed": PUB[sid][1], "title": f"General Dynamics Corporation, {title}",
                 "url": f"https://www.sec.gov/Archives/edgar/data/40533/{acc.replace('-', '')}/{acc}.txt", "supports": sup} for sid, (acc, _, title, sup) in SRC.items()}
new = {"history_vintages": vintages, "prints": prints, "guides": guides, "group_guides": group_guides, "dividends": dividends}
facts = {}
for k, v in old.items():
    facts[k] = {**v, **SOURCES, **late["sources"]} if k == "sources" else v + new.get(k, []) + late[k] if isinstance(v, list) else v
facts["price_check_2010"] = sheet["price_check_2010"]
facts["price_check_2014"] = f"The quarterly high and low prices of the 10-Ks for 2013-2016 ({nprice} comparisons) agree with Yahoo's within {int(worst[0] * 1000 + 1) / 10:.1f}%"
facts.update({k: v for k, v in sheet.items() if k not in facts})
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2014.json"), "w"), ensure_ascii=False)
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
