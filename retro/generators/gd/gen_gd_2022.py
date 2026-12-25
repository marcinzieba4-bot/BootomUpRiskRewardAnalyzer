#!/usr/bin/env python3
"""
Extend retro/facts/GD.json with 2022-2026 (retro/README.md, "GD 2022-2026"), asserting that every earlier fact is unchanged.

    python3 retro/tools/edgar.py index 40533 DIR
    python3 retro/tools/edgar.py fetch 40533 DIR --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/gd/gen_gd_2022.py DIR          # -> retro/facts/GD.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

It reads the sheet of the four earlier generators (sources GD1-GD127 and what cites them) out of retro/facts/GD.json and compares it with its hash, so it
can run again on its own output. Every figure is read from its own labelled row, every quotation asserted. The 10-Ks from FY2021 hold no five-year table:
the three years of the statement of earnings and the average diluted shares of the EPS note take its place. The generator asserts: the segments add to
revenue, operating earnings and backlog; earnings before tax less tax are the earnings, and over the shares the EPS; each full year agrees between the Q4
release and the 10-K that follows, and is the sum of its quarters; no year-ago figure differs from that quarter's own release; the average prices the
company paid for its shares lie inside Yahoo's range of the same weeks; no filing but the two encoded ones states an EPS, revenue or margin figure ahead.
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

# ── the 2008-2021 sheet, taken out of the current one and compared with its hash ──
LAST, LATE = "2021-12-31", "2026-12-18"
sheet = json.load(open(OUT, encoding="utf-8"))
cut = lambda ok: {k: ([x for x in v if ok(x["published"])] if isinstance(v, list) else {s: x for s, x in v.items() if ok(x["published"])} if k == "sources" else v)
                  for k, v in sheet.items() if not k.startswith("price_check_")}
old, late = cut(lambda d: d <= LAST), cut(lambda d: d > LATE)
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "eefed196214e36502ec0835de9c592aa24e8b4ad778ecb79cf22bf52fb187c2d", ("the 2008-2021 facts changed", digest)

S8, S10, SQ = "eightk", "tenk", "tenq"
REL = "results (8-K)"
_K = lambda y: f"the FY{y} history vintage: {y - 2}-{y} from the statement of earnings, earlier years from the 10-Ks before; sales by segment expected for {y + 1} (display only); the business and demand sentences"
_G = lambda y: f"sales by segment expected for {y} (display only)"
SRC = {
    "GD128": ("0000040533-22-000004", S8, f"Q4 and full-year 2021 {REL}", "the Q4 2021 print and the 2021 figures"),
    "GD129": ("0000040533-22-000007", S10, "FY2021 Form 10-K", _K(2021)),
    "GD130": ("0000040533-22-000011", S8, f"Q1 2022 {REL}", "the Q1 2022 print"),
    "GD131": ("0000040533-22-000013", SQ, "Q1 2022 Form 10-Q", "the $1.26 quarterly dividend"),
    "GD132": ("0000040533-22-000037", S8, f"Q2 2022 {REL}", "the Q2 2022 print"),
    "GD133": ("0000040533-22-000039", SQ, "Q2 2022 Form 10-Q", _G(2022)),
    "GD134": ("0000040533-22-000046", S8, f"Q3 2022 {REL}", "the Q3 2022 print"),
    "GD135": ("0000040533-23-000003", S8, f"Q4 and full-year 2022 {REL}", "the Q4 2022 print and the 2022 figures"),
    "GD136": ("0000040533-23-000014", S10, "FY2022 Form 10-K", _K(2022)),
    "GD137": ("0000040533-23-000025", S8, f"Q1 2023 {REL}", "the Q1 2023 print"),
    "GD138": ("0000040533-23-000027", SQ, "Q1 2023 Form 10-Q", "the $1.32 quarterly dividend"),
    "GD139": ("0000040533-23-000058", S8, f"Q2 2023 {REL}", "the Q2 2023 print"),
    "GD140": ("0000040533-23-000060", SQ, "Q2 2023 Form 10-Q", _G(2023)),
    "GD141": ("0000040533-23-000068", S8, f"Q3 2023 {REL}", "the Q3 2023 print"),
    "GD142": ("0000040533-24-000004", S8, f"Q4 and full-year 2023 {REL}", "the Q4 2023 print and the 2023 figures"),
    "GD143": ("0000040533-24-000007", S10, "FY2023 Form 10-K", _K(2023)),
    "GD144": ("0000040533-24-000013", S8, f"Q1 2024 {REL}", "the Q1 2024 print"),
    "GD145": ("0000040533-24-000014", SQ, "Q1 2024 Form 10-Q", "the $1.42 quarterly dividend"),
    "GD146": ("0000040533-24-000033", S8, f"Q2 2024 {REL}", "the Q2 2024 print"),
    "GD147": ("0000040533-24-000035", SQ, "Q2 2024 Form 10-Q", _G(2024)),
    "GD148": ("0000040533-24-000041", S8, f"Q3 2024 {REL}", "the Q3 2024 print"),
    "GD149": ("0000040533-24-000043", SQ, "Q3 2024 Form 10-Q", _G(2024)),
    "GD150": ("0000040533-25-000003", S8, f"Q4 and full-year 2024 {REL}", "the Q4 2024 print and the 2024 figures"),
    "GD151": ("0000040533-25-000008", S10, "FY2024 Form 10-K", _K(2024)),
    "GD152": ("0000040533-25-000012", S8, f"Q1 2025 {REL}", "the Q1 2025 print and the $1.50 quarterly dividend"),
    "GD153": ("0000040533-25-000033", S8, f"Q2 2025 {REL}", "the Q2 2025 print"),
    "GD154": ("0000040533-25-000035", SQ, "Q2 2025 Form 10-Q", _G(2025)),
    "GD155": ("0000040533-25-000043", S8, f"Q3 2025 {REL}", "the Q3 2025 print"),
    "GD156": ("0000040533-25-000045", SQ, "Q3 2025 Form 10-Q", _G(2025)),
    "GD157": ("0000040533-26-000003", S8, f"Q4 and full-year 2025 {REL}", "the Q4 2025 print and the 2025 figures"),
    "GD158": ("0000040533-26-000006", S10, "FY2025 Form 10-K", _K(2025)),
    "GD159": ("0000040533-26-000010", S8, f"Q1 2026 {REL}", "the Q1 2026 print"),
    "GD160": ("0000040533-26-000012", SQ, "Q1 2026 Form 10-Q", "the 2026 EPS range and the $1.59 quarterly dividend"),
    "GD161": ("0000040533-26-000029", S8, f"Q2 2026 {REL}", "the Q2 2026 print"),
    "GD162": ("0000040533-26-000032", SQ, "Q2 2026 Form 10-Q", _G(2026)),
    "GD163": ("0000040533-26-000036", S8, f"Q3 2026 {REL}", "the Q3 2026 print"),
    "GD164": ("0000040533-26-000038", SQ, "Q3 2026 Form 10-Q", "the 2026 revenue, operating margin and EPS outlook for the company"),
}
UNUSED = {"Q3 2022 10-Q": "0000040533-22-000048", "Q3 2023 10-Q": "0000040533-23-000070", "Q1 2025 10-Q": "0000040533-25-000014"}      # read; they hold no fact the models use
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

# ── prices: the average price the company paid for its shares in each period of a fourth quarter, inside Yahoo's range of the same days (no 10-K prints highs and lows) ──
nbuy = 0
for sid in ("GD129", "GD136", "GD143", "GD151", "GD158"):
    load(sid)
    for line in ROWS[sid]:
        m = re.match(r"(\d+/\d+/\d\d)-(\d+/\d+/\d\d) \| ([\d,]+) \| ([\d.]+)(?: \| |$)", line)
        if m and num(m[3]) > 10000:
            a_, b_ = (dt.datetime.strptime(x, "%m/%d/%y").date().isoformat() for x in (m[1], m[2]))
            ds = [d for d in DAYS if a_ <= d <= b_]
            assert min(PX[d][1] for d in ds) <= float(m[4]) <= max(PX[d][0] for d in ds), (sid, line)
            need(sid, line)
            nbuy += 1
print(f"price check: {nbuy} average purchase prices inside Yahoo's range")
assert nbuy == 8

# ── the 10-Ks: three years of the statement of earnings, the average diluted shares of the EPS note, two years of backlog ──
THREE, TEN_K = {}, {"GD129": 2021, "GD136": 2022, "GD143": 2023, "GD151": 2024, "GD158": 2025}
ST, BS, CF = (r"^CONSOLIDATED STATEMENT OF EARNINGS$", r"^CONSOLIDATED BALANCE SHEET$", r"^CONSOLIDATED STATEMENT OF CASH FLOWS$")
for sid, last in TEN_K.items():
    load(sid)
    need(sid, "ITEM 6. [RESERVED]")
    k = next(i for i, l in enumerate(ROWS[sid]) if re.search(ST, norm(l)))
    head = next(l for l in ROWS[sid][k:k + 6] if len(re.findall(r"\b20\d\d\b", l)) == 3)
    ys = [int(c) for c in re.findall(r"\b20\d\d\b", head)]
    assert ys == [last, last - 1, last - 2], (sid, ys)
    need(sid, head)
    tot = next(l for l in ROWS[sid][k:k + 12] if re.fullmatch(r"[\d,]+ \| [\d,]+ \| [\d,]+", norm(l)))      # the revenue total has no label
    need(sid, tot)
    g = lambda lab: row(sid, lab, 3, ST, 0, 32)
    rv = row(sid, "Total revenue|Revenue", 2)
    d = {"rev": [num(c) for c in tot.split(" | ")], "op": g("Operating earnings"), "pt": g("Earnings before income tax"), "tx": [abs(v) for v in g("Provision for income tax, net")], "ni": g("Net earnings"),
         "eps": g("Diluted"), "sh": [round(v / 1000, 1) for v in row(sid, "Diluted weighted average shares outstanding", 3)]}
    assert rv == d["rev"][:2], (sid, rv, d["rev"])
    THREE[sid] = {y: {n: v[i] for n, v in d.items()} for i, y in enumerate(ys)}
    for y, v in THREE[sid].items():
        assert v["pt"] - v["tx"] == v["ni"] and abs(v["ni"] / v["sh"] - v["eps"]) < 0.01, (sid, y)
    b = [l for l in ROWS[sid] if re.fullmatch(r"Total(?: \| [\d,]+){5}", norm(l)) and num(l.split(" | ")[1]) + num(l.split(" | ")[2]) == num(l.split(" | ")[3]) and num(l.split(" | ")[3]) > 80000]
    assert len(b) == 2, (sid, b)
    for i, l in enumerate(b):
        need(sid, l)
        THREE[sid][last - i]["bl"] = num(l.split(" | ")[3])
OLD5 = {int(y): (old["history_vintages"][-1]["revenue_usd_b"][y], old["history_vintages"][-1]["eps_normalized"][y], old["history_vintages"][-1]["diluted_shares_m"][y]) for y in ("2019", "2020")}
assert all((v["rev"] / 1000, v["eps"], v["sh"]) == OLD5[y] for y, v in THREE["GD129"].items() if y in OLD5)      # no year is restated by the FY2021 10-K ...
for y in range(2020, 2025):           # ... nor by a later one
    vs = {s: tuple(THREE[s][y][k] for k in ("rev", "op", "pt", "tx", "eps", "sh")) for s in TEN_K if y in THREE[s]}
    assert len(set(vs.values())) == 1, (y, vs)
for y in range(2021, 2025):
    assert len({THREE[s][y]["bl"] for s in TEN_K if "bl" in THREE[s].get(y, {})}) == 1, y

# ── history vintages ──
DRIVEN, MANY = "Levels of U.S. defense spending are driven by threats to national security.", "Levels of U.S. defense spending may be impacted by numerous factors, such as the domestic political environment, changes in national and international priorities, and threats to national security."
WHY = {"GD129": (DRIVEN, "In 2021, 70% of our consolidated revenue was from the U.S. government."), "GD136": (MANY, "In 2022, 70% of our consolidated revenue was from the U.S. government."),
       "GD143": (MANY, "In 2023, approximately 70% of our consolidated revenue was from the U.S. government."), "GD151": (MANY, "Approximately 70% of our consolidated revenue was from the U.S. government."),
       "GD158": (MANY, "Approximately 70% of our consolidated revenue was from the U.S. government.")}
KEY1 = "The 10-K ties defense spending\n  to threats to national security; "
KEY2 = "The 10-K names politics, changed\n  priorities and threats to national security as what\n  moves defense spending; "
# what the trigger line adds: (the text it prints, the sentences it stands on)
SUIT = "On October 6, 2023, a putative class action lawsuit was filed in the United States District Court for the Eastern District of Virginia against General Dynamics Corporation, certain of its subsidiaries and various other companies alleging that they conspired, in violation of the Sherman Act, not to solicit naval architects and marine engineers from each other."
BELOW = {
    "GD129": ("its statement of earnings has no\n  discontinued operations in 2019-2021 (FY2021 10-K).", []),
    "GD136": ("its statement of earnings has no\n  discontinued operations in 2020-2022 (FY2022 10-K).", []),
    "GD143": ("a class action of October\n  2023 on the pay of naval architects has no amount the\n  company can estimate (FY2023 10-K).", [SUIT, "we are unable to express a view regarding the ultimate outcome or, if the outcome is adverse, to estimate an amount or range of reasonably possible loss"]),
    "GD151": ("a class action of October\n  2023 on the pay of naval architects, dismissed in April\n  2024, is on appeal (FY2024 10-K).", [SUIT, "On April 19, 2024, the District Court dismissed the plaintiffs’ complaint."]),
    "GD158": ("a class action of October\n  2023 on the pay of naval architects, first dismissed, was\n  revived on appeal in May 2025 (FY2025 10-K).", [SUIT, "On May 9, 2025, the U.S. Court of Appeals for the Fourth Circuit reversed an earlier decision of the District Court dismissing the plaintiffs’ complaint and remanded the case for further proceedings."]),
}
LINE = old["history_vintages"][-1]["business_line"]
# the 10-Ks' own words on each theme live while they are in force: a quotation, how often the word stands in the filing, the reading
CARBON, SHOP = r"climate change|\bcarbon|greenhouse|global warming|fossil", r"e-commerce|electronic commerce|online retail"
TV, CARS, COINS = r"\bstreaming|cable television|pay-tv", r"electric vehicle|electric-powered|electrif", r"cryptocurrenc|\bcrypto\b|blockchain|bitcoin|digital currenc|digital asset"
AI, DRUGS, CLOUDS = r"artificial intelligence|\bAI\b|\bAI/ML\b|generative", r"GLP-1|obesity|semaglutide|weight-loss", r"\bcloud"
silent = lambda doc: f"not named in the {doc}"
WORD = ["no", "once", "twice", "three times", "four times", "five times", "six times", "seven times", "eight times", "nine times", "ten times", "eleven times", "twelve times", "thirteen times", "fourteen times", "fifteen times"]
FULL, PORT = "GDIT delivers a full spectrum of cloud solutions and services to modernize customers’ legacy IT infrastructures and systems.", "GDIT’s expansive portfolio includes cloud services"
RISK1, RISK2 = "Increased regulation related to global climate change could negatively affect our business.", "Global climate change could negatively affect our business."
IT_SOLD = {}                          # sales of information-technology services, $M, from each 10-K's own table
READS = {}
for sid, y in TEN_K.items():
    load(sid)
    doc = f"FY{y} 10-K"
    n = lambda pat, sid=sid: len(re.findall("(?i)" + pat, TXT[sid]))
    IT_SOLD[sid] = row(sid, "IT services", 3)[0]
    share = IT_SOLD[sid] / THREE[sid][y]["rev"] * 100
    cq, rq = (FULL if y <= 2023 else PORT), (RISK1 if y == 2021 else RISK2)
    need(sid, cq), need(sid, rq)
    assert n(SHOP) == n(TV) == n(COINS) == n(DRUGS) == 0 and n(CARS) == (1 if y == 2022 else 0), (sid, "a theme word is not read yet")
    AINAMES = {2021: 7, 2022: 6, 2023: 7, 2024: 5, 2025: 5}[y]
    assert n(AI) == AINAMES, (sid, n(AI))
    aq = {2021: "We apply AI/ML to expand the human capacity to make better decisions and implement smarter actions as we automate, secure and enhance our customers’ operations.",
          2022: "We apply AI/ML to expand the human capacity to make better decisions and implement smarter actions as we automate, secure and enhance our customers’ operations.",
          2023: "We apply AI to expand the human capacity to make better decisions and implement smarter actions as we automate, secure and enhance our customers’ operations.",
          2024: "We are utilizing AI/ML technologies to improve decision making", 2025: "We are utilizing AI/ML technologies to improve decision making"}[y]
    need(sid, aq)
    READS[sid] = {
        "CLOUD": f"the Technologies segment’s services go mostly to government agencies, and the {doc} names the cloud {WORD[n(CLOUDS)]}, as a service General Dynamics itself sells" + (" and as a reason its customers buy more" if y == 2021 else ""),
        "ECOMMERCE": silent(doc), "STREAMING": silent(doc),
        "ENERGY_TRANSITION": f"the {doc} names climate rules among its risks, as a source of cost (‘{rq.rstrip('.')}’), and its jet services sell sustainable aviation fuel and carbon offsets; the group holds no oil, gas or coal reserves",
        "EV": silent(doc) if y != 2022 else "the FY2022 10-K names electrification once, as an Army strategy its hybrid-electric combat vehicles support",
        "CRYPTO": silent(doc),
        "GENAI": f"IT services, which the scope names, are {share:.0f}% of {y} net sales; the {doc} names artificial intelligence {WORD[AINAMES]}, always as something the group applies or sells" + (" or as a reason its customers buy more" if y == 2021 else "")
                 + f" (‘{aq.rstrip('.')}’), never as a substitute for its services"}
    if y >= 2022:
        READS[sid]["GLP1"] = silent(doc)
need("GD136", "in support of the Army’s climate and electrification strategies, including incorporating next-generation electronic architecture technology, hybrid electric engines")
need("GD129", "Cloud computing capabilities, cyber security threats, and advancements in artificial intelligence have transformed technology resources from short-cycle back-office support functions to a strategic priority for this customer community.")
A, M, C, TE = "Aerospace", "Marine Systems", "Combat Systems", "Technologies"
GR3 = (A, M, C, TE)
bare = lambda c: re.sub(r" \([a-z]\)$", "", norm(c))      # a label without its footnote letter
hist = {k: dict(old["history_vintages"][-1][k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail", "revenue_sources")}
vintages = []
for sid, y in TEN_K.items():
    doc, FY, d, p = f"FY{y} 10-K", f"FY{y % 100:02d}", THREE[sid][y], THREE[sid][y - 1]
    for yy, v in sorted(THREE[sid].items()):
        Y = str(yy)
        hist["revenue_usd_b"][Y], hist["revenue_sources"][Y] = round(v["rev"] / 1000, 4), sid
        hist["diluted_shares_m"][Y], hist["shares_detail"][Y] = v["sh"], {"printed_m": v["sh"], "source": sid, "times": 1}
        hist["eps_normalized"][Y], hist["eps_detail"][Y] = v["eps"], {"figure": v["eps"], "printed": v["eps"], "source": sid, "divided_by": 1, "basis": "GAAP"}
    h = {k: {yy: v[yy] for yy in sorted(v) if y - 10 < int(yy) <= y} for k, v in hist.items()}
    assert all(list(v) == [str(yy) for yy in range(y - 9, y + 1)] for v in h.values()) and min(h["eps_normalized"].values()) > 0
    cited = set(h["revenue_sources"].values()) | {x["source"] for k in ("eps_detail", "shares_detail") for x in h[k].values()}
    src = [sid] + [s for s in list(old["sources"]) + list(SRC) if s in cited and s != sid]
    pt = d["pt"]
    c, ocf, bb = row(sid, "Cash and equivalents", 2, BS)[0], row(sid, "Net cash provided by operating activities", 3, CF)[0], row(sid, "Purchases of common stock", 3, CF)[0]
    k1, k2 = (need(sid, s) for s in WHY[sid])
    for q_ in BELOW[sid][1]:
        need(sid, q_)
    assert not re.search(r"(?i)\bcyclical", TXT[sid]), (sid, "the 10-K uses the word: read it")
    groups = []
    for G in GR3:             # the segment note: revenues of three years beside operating earnings
        line = next(l for l in ROWS[sid] if bare(l.split(" | ")[0]) == G and l.count(" | ") == 9 and all(is_num(norm(x)) and num(x) > 1500 for x in l.split(" | ")[1:4]))
        need(sid, line)
        v = [num(x) for x in line.split(" | ")[1:4]]
        groups.append([G, round(v[0] / 1000, 3), pct(v[1], v[0])])
    assert round(sum(x[1] for x in groups), 3) == round(d["rev"] / 1000, 3), (sid, groups, d["rev"])
    text = "diluted EPS from continuing operations, each year from the latest 10-K that reports it"
    if y <= 2022:
        text += f"; {y - 9} {'to 2013 ' if y < 2022 else ''}without the axle business, sold in January 2015"
    if y == 2021:
        text += "; 2012 $6.48 " + hist["eps_detail"]["2012"]["basis"].split("'s, ")[1] + " (a loss of $1.08 as reported; Q4 2012 release)"
    text += ("; 2015 and 2016" if y <= 2024 else "; 2016") + " on the revenue standard adopted on January 1, 2017 (" + ("$9.08 and $9.87" if y <= 2024 else "$9.87") + " as first reported)"
    text += "; 2017 $9.95 before the one-time charge from tax reform ($9.77 as reported in the FY2020 10-K, after a change in pension accounting; Q4 2017 release)"
    assert hist["eps_detail"]["2017"]["figure"] == 9.95 and hist["eps_detail"]["2017"]["reported"] == 9.77
    tax = d["tx"]
    v_ = {
        "published": pub(sid), "doc": doc, "sources": src, "company": "General Dynamics Corporation", "exchange": "NYSE", "fy_label": FY, "kind": "DURABLE",
        "why": f"'{k1.rstrip('.')}' ({doc}, Item 1A): the 10-K does not call its markets cyclical, so DURABLE (the LMT reading); '{k2.rstrip('.')}' (Item 1A)",
        **h, "normalization": text, "pe_window_start": None,
        "prev_fy_op_margin": round(d["op"] / d["rev"] * 100, 2), "prev_fy_op_margin_note": f"operating earnings ${d['op']:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_pretax_margin": round(pt / d["rev"] * 100, 2), "prev_fy_pretax_margin_note": f"earnings before income taxes ${pt:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_sales_growth": pct(p["rev"], d["rev"]), "prev_fy_backlog_pct": pct(p["bl"], d["bl"]), "prev_fy_op_growth": pct(p["op"], d["op"]),
        "tax_rate": round(tax / pt, 4), "tax_note": f"provision for income taxes ${tax:,.0f}M / earnings before income taxes ${pt:,.0f}M ({doc})",
        "cash_b": round(c / 1000, 3), "cash_label": FY, "cash_words": "cash and equivalents", "ocf_b": round(ocf / 1000, 3), "cash_return_text": f"common stock purchased ${-bb:,.0f}M in {y} ({doc})",
        "key_head": KEY1 if y == 2021 else KEY2,
        "litigation": BELOW[sid][0], "business_line": LINE, "groups": groups, "groups_basis": f"{FY} net sales by segment ({doc})", "theme_reads": READS[sid]}
    vintages.append(v_)

# ── the quarterly releases ──
ORD, CUM = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}, {2: "Six Months", 3: "Nine Months", 4: "Twelve Months"}
PT = r"Earnings(?: \(loss\))?(?: from continuing operations)? before income tax(?:es)?"
NI = r"(?:Earnings(?: \(loss\))? from continuing operations|Net earnings)"
OPE = r"Operating earnings(?: \(loss\))?"




def rel(sid, q, y):
    """The quarter and the year to date of one release, each [this year, a year ago], whichever column comes first."""
    w = {2: "Six", 3: "Nine"}.get(q)
    GRQ = GR3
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


def cash(sid, y):
    """Common stock purchased and dividends paid, this year to date (the cash flow statement's column)."""
    i = next(i for i, l in enumerate(ROWS[sid]) if "CONSOLIDATED STATEMENT" in l and "CASH FLOWS" in l)
    ys = [int(x) for l in ROWS[sid][i:i + 6] for x in re.findall(r"\b(20\d\d)\b", l)][:2]
    assert set(ys) == {y, y - 1}, (sid, ys)
    k = ys.index(y)
    return -row(sid, "Purchases of common stock", 2)[k], -row(sid, "Dividends paid", 2)[k]


PRINTS = [("GD128", 4, 2021), ("GD130", 1, 2022), ("GD132", 2, 2022), ("GD134", 3, 2022), ("GD135", 4, 2022), ("GD137", 1, 2023), ("GD139", 2, 2023), ("GD141", 3, 2023), ("GD142", 4, 2023), ("GD144", 1, 2024),
          ("GD146", 2, 2024), ("GD148", 3, 2024), ("GD150", 4, 2024), ("GD152", 1, 2025), ("GD153", 2, 2025), ("GD155", 3, 2025), ("GD157", 4, 2025), ("GD159", 1, 2026), ("GD161", 2, 2026), ("GD163", 3, 2026)]
FRIDAYS = {"GD155", "GD163"}
# what a release says of its supply chain and of the certification of a new jet: (the words quoted, the note); text only
QUOTE = {"GD134": ("Our businesses delivered solid operating performance and cash flow even as they managed through the challenges of inflation and supply chain constraints", "the release: '{}'"),
         "GD137": ("Our businesses delivered solid operating results despite persistent supply chain headwinds", "the release: '{}'"),
         "GD139": ("Our businesses demonstrated solid momentum despite continued supply chain headwinds in several units", "the release: '{}'"),
         "GD142": ("well positioned for a surge in deliveries upon FAA certification", "the release calls Aerospace '{}' of a new jet"),
         "GD144": ("has enabled us to begin customer deliveries", "the release says that the recent certification of a new jet '{}'")}
MONTH = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NEXT = {1: "Q2 {y} print (late July)", 2: "Q3 {y} print (late October)", 3: "Q4 {y} print (late January)", 4: "Q1 {n} print (late April)"}
OWN = {(p["fy"], p["q"]): {"rev": p["raw"]["rev_m"], "op": p["raw"].get("op_reported_m", p["raw"]["op_m"]), "eps": p["eps_q"], "sh": p["diluted_shares_m"], "bl": p["raw"]["backlog_m"], "dl": p["raw"]["deliveries"]} for p in old["prints"]}
prints = []
for sid, q, y in PRINTS:
    o, b, b0, dl = rel(sid, q, y), backlog(sid, q, y, GR3), backlog(sid, q, y - 1, GR3), deliveries(sid, y)
    m = o["q"]
    own = OWN[(y - 1, q)]
    diff = []
    for k, now in (("rev", m["rev"][1]), ("op", m["op"][1]), ("eps", m["eps"][1]), ("sh", m["sh"][1]), ("bl", b0["Total"]), ("dl", dl[1])):
        if own[k] != now:
            diff.append(k)
            print(f"  {y} Q{q}: the year-ago {k} is {now}, {own[k]} in that quarter's own release")
    OWN[(y, q)] = {"rev": m["rev"][0], "op": m["op"][0], "eps": m["eps"][0], "sh": m["sh"][0], "bl": b["Total"], "dl": dl[0], "ni": m["ni"][0], "ytd": o["ytd"]}
    d, how, t = PUB[sid]
    assert (t.hour, t.minute) < (9, 30) and t.weekday() == (4 if sid in FRIDAYS else 2), (sid, t)      # a Wednesday, twice a Friday, before the open
    bb, dv = cash(sid, y)
    when = {1: "in the first quarter", 2: "in the first half", 3: "in the first nine months", 4: "in the year"}[q]
    r = {"rev_m": m["rev"][0], "rev_prior_m": m["rev"][1], "op_m": m["op"][0], "op_prior_m": m["op"][1], "backlog_m": b["Total"], "backlog_prior_m": b0["Total"],
         "diluted_shares_m": m["sh"][0], "deliveries": dl[0], "deliveries_prior": dl[1], "aero_backlog_m": b["Aerospace"], "aero_backlog_prior_m": b0["Aerospace"], "deliveries_words": "finished aircraft delivered"}
    e, e0, notes = m["eps"][0], m["eps"][1], []
    if sid in QUOTE:
        notes.append(QUOTE[sid][1].format(need(sid, QUOTE[sid][0])))
    assert not diff, (sid, diff)
    mg, mg0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": d, "source": sid, "release": f"{MONTH[t.month][:3]} {t.day}",
         "release_time": f"{'before the open' if (t.hour, t.minute) < (9, 30) else 'during the session'} on {MONTH[t.month][:3]} {t.day}: 8-K accepted {t:%H:%M} ET",
         "raw": r, "sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "backlog_pct": pct(r["backlog_prior_m"], r["backlog_m"]),
         "op_pct": pct(r["op_prior_m"], r["op_m"]), "op_margin": round(mg, 2), "op_margin_bp": round((mg - mg0) * 100, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": pct(e0, e), "diluted_shares_m": r["diluted_shares_m"], "next_print": NEXT[q].format(y=y, n=y + 1),
         "cash_return_text": f"common stock purchased ${bb:,.0f}M and dividends ${dv:,.0f}M {when} (Q{q} {y} release)"}
    assert bb > 0 and dv > 0
    if notes:
        p["note"] = "; ".join(notes)
    if q == 4:
        a = o["ytd"]
        tx, pt, eps = a["tx"][0], a["pt"][0], a["eps"][0]
        p["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": eps, "eps_reported": eps, "revenue_usd_b": round(a["rev"][0] / 1000, 3), "diluted_shares_m": a["sh"][0],
            "normalization_note": f"{y} ${eps:.2f} (Q4 {y} release)", "op_margin": round(a["op"][0] / a["rev"][0] * 100, 2), "pretax_margin": round(pt / a["rev"][0] * 100, 2),
            "pretax_margin_note": f"earnings before income taxes ${pt:,.0f}M / net sales ${a['rev'][0]:,.0f}M (Q4 {y} release)",
            "sales_growth": pct(a["rev"][1], a["rev"][0]), "backlog_pct": p["backlog_pct"], "op_growth": pct(a["op"][1], a["op"][0]),
            "tax_rate": round(tx / pt, 4), "tax_note": f"provision for income taxes ${tx:,.0f}M / earnings before income taxes ${pt:,.0f}M",
            "groups": [[G, round(v[0] / 1000, 3), pct(v[1], v[0])] for G, v in a["grev"].items()], "groups_basis": f"FY{y % 100:02d} net sales by segment (Q4 {y} release)"}
        k, v = next((s, x) for s, x in zip(TEN_K, vintages) if x["fy_label"] == p["fy_actual"]["fy_label"])
        f = THREE[k][y]
        same = {n: (f[n], w) for n, w in (("rev", a["rev"][0]), ("ni", a["ni"][0]), ("eps", a["eps"][0]), ("sh", a["sh"][0]), ("tx", a["tx"][0]), ("bl", b["Total"]), ("op", a["op"][0])) if f[n] != w}
        assert not same, (y, "the release and the 10-K differ", same)
        assert v["groups"] == p["fy_actual"]["groups"], (y, v["groups"], p["fy_actual"]["groups"])
        for n in ("rev", "op", "ni"):
            s = sum(OWN[(y, i)][n] for i in (1, 2, 3, 4)) if n in OWN[(y, 1)] else None
            assert s in (None, a[n][0]), (y, n, "the quarters do not add to the year", s, a[n][0])
    prints.append(p)

# ── guides: two 10-Qs of 2026 state figures for the company ahead; no other filing of these years does ──
E1 = need("GD160", "We expect our full-year diluted earnings per share (EPS) to be between $16.45 and $16.55.")
need("GD164", "The following are updates to the previously-issued outlook from our second quarter 2026 Form 10-Q:")
R3, E3 = need("GD164", "•Revenue between $56.5 billion and $56.8 billion and operating margin around 10.5%,"), need("GD164", "•Diluted earnings per share (EPS) of $17.20 to $17.30")
guides = [{"fy": 2026, "published": pub("GD160"), "source": "GD160", "doc": "Q1 2026 10-Q", "eps_guide": [16.45, 16.55], "eps_words": E1},
          {"fy": 2026, "published": pub("GD164"), "source": "GD164", "doc": "Q3 2026 10-Q", "eps_guide": [17.20, 17.30], "eps_words": E3.lstrip("•"), "rev_guide_usd_b": [56.5, 56.8], "rev_words": R3.lstrip("•").rstrip(","),
           "op_margin_guide": [10.5, 10.5], "op_margin_words": "operating margin around 10.5%"}]
AHEAD = r"(?i)\b(?:expect|anticipate|guidance|outlook)\b[^.]*(?:per share|EPS)[^.]*\$\d|EPS\) of \$[\d.]+ to|(?:EPS|earnings) guidance|EPS outlook|OUTLOOK UPDATES"
others = {f: norm(open(f, encoding="utf-8", errors="replace").read()) for k in ("eightk", "tenq", "tenk") for f in glob.glob(os.path.join(DIR, k, "*", "*.rows.txt"))
          if os.path.basename(f).startswith(("8-K", "EX-99", "10-Q", "10-K")) and LAST < ACC[os.path.basename(os.path.dirname(f))][0] <= LATE}
assert len(others) > 60
said = {os.path.basename(os.path.dirname(f)) for f, t in others.items() if re.search(AHEAD, t)}
assert said == {SRC[s][0] for s in ("GD160", "GD164")}, (said, "a guide sentence is not encoded")

# ── sales by segment, as the 10-Ks and 10-Qs expect them: display only (what they add to is not derived) ──
seg = lambda n, y, rest: f"We expect the {n} segment’s {y} revenue to {rest}"
_ = lambda y, a, m, c, t: {A: (seg(A, y, a[0]), a[1]), M: (seg(M, y, m[0]), m[1]), C: (seg(C, y, c[0]), c[1]), TE: (seg(TE, y, t[0]), t[1])}
bea, inc = (lambda x: (f"be approximately ${x} billion", f"about ${x}B")), (lambda x: (f"increase to approximately ${x} billion", f"about ${x}B"))
GROUPS_WORDS = [                      # (source, year, words, {segment: (quotation, words shown)})
    ("GD129", 2022, "FY2021 10-K", _(2022, inc("8.4"), bea("10.8"), ("be between $7.15 and $7.25 billion", "$7.15-7.25B"), ("be between $12.8 and $13 billion", "$12.8-13B"))),
    ("GD133", 2022, "Q2 2022 10-Q", _(2022, inc("8.6"), bea("10.8"), bea("7.1"), bea("12.9"))),
    ("GD136", 2023, "FY2022 10-K", _(2023, inc("10.4"), ("remain steady at approximately $10.9 billion", "about $10.9B"), bea("7.3"), ("be between $12.5 and $12.6 billion", "$12.5-12.6B"))),
    ("GD140", 2023, "Q2 2023 10-Q", _(2023, bea("10.2"), bea("11.8"), bea("7.8"), bea("12.7"))),
    ("GD143", 2024, "FY2023 10-K", _(2024, inc("12"), ("increase to approximately $12.8-12.9 billion", "$12.8-12.9B"), inc("8.5"), ("increase to $13 billion", "$13B"))),
    ("GD147", 2024, "Q2 2024 10-Q", _(2024, bea("12.7"), ("be approximately $13.4-13.8 billion", "$13.4-13.8B"), bea("8.7"), bea("13"))),
    ("GD149", 2024, "Q3 2024 10-Q", _(2024, bea("12.3"), bea("13.9"), bea("8.7"), bea("13"))),
    ("GD151", 2025, "FY2024 10-K", _(2025, inc("12.7"), inc("15"), inc("9.1"), inc("13.5"))),
    ("GD154", 2025, "Q2 2025 10-Q", _(2025, bea("12.9"), bea("15.6"), bea("9.2"), bea("13.5"))),
    ("GD156", 2025, "Q3 2025 10-Q", _(2025, bea("13.2"), bea("16"), bea("9.2"), bea("13.5"))),
    ("GD158", 2026, "FY2025 10-K", _(2026, inc("13.6"), ("increase to $17.3-$17.7 billion", "$17.3-17.7B"), ("increase to approximately $9.6-$9.7 billion", "$9.6-9.7B"), inc("13.8"))),
    ("GD162", 2026, "Q2 2026 10-Q", _(2026, bea("13.8"), bea("18"), bea("9.8"), bea("14.1")))]
group_guides = []
for sid, fy, doc, w in GROUPS_WORDS:
    for q, _w in w.values():
        need(sid, q)
    group_guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "words": {k: v[1] for k, v in w.items()}, "quotes": {k: v[0] for k, v in w.items()}})
told = {SRC[g[0]][0] for g in GROUPS_WORDS}
for f, t in others.items():           # every other 10-Q and 10-K gives no sales by segment for the year: the last words stand
    if os.path.basename(f).startswith(("10-Q", "10-K")):
        assert bool(re.search(r"segment’s 20\d\d revenue to ", t)) == (os.path.basename(os.path.dirname(f)) in told), (f, "an outlook is not encoded")
for a_ in UNUSED.values():
    assert any(a_ in f for f in others), a_

# ── dividends: each rate from the first filing read that states it ──
RAISE = "our board of directors (Board) declared {} quarterly dividend of ${:.2f} per share, the {}th consecutive annual increase."
DIV = [("GD131", 1.26, "On March 2, 2022, our board of directors declared an increased quarterly dividend of $1.26 per share, the 25th consecutive annual increase.", "raised in March 2022", "Q1 2022 10-Q"),
       ("GD138", 1.32, "On March 8, 2023, " + RAISE.format("an increased", 1.32, 26), "raised in March 2023", "Q1 2023 10-Q"),
       ("GD145", 1.42, "On March 6, 2024, " + RAISE.format("an increased", 1.42, 27), "raised in March 2024", "Q1 2024 10-Q"),
       ("GD152", 1.50, "On March 5, the General Dynamics board declared a regular quarterly dividend of $1.50 per share, a 5.6% increase over last year’s dividend and the 28th consecutive annual increase.", "raised in March 2025", "Q1 2025 release"),
       ("GD160", 1.59, "On March 9, 2026, " + RAISE.format("a", 1.59, 29), "raised in March 2026", "Q1 2026 10-Q")]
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
facts.update({k: sheet[k] for k in ("price_check_2010", "price_check_2014", "price_check_2018")})
facts["price_check_2022"] = (f"The 10-Ks print no quarterly high and low prices. The {nbuy} average prices the company paid for its shares in the periods of the fourth quarters of 2021 to 2025 lie inside Yahoo's range of the same days")
facts.update({k: v for k, v in sheet.items() if k not in facts})
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2022.json"), "w"), ensure_ascii=False)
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
