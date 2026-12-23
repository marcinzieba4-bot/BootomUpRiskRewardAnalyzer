#!/usr/bin/env python3
"""Extend retro/facts/LIN.json with 2022-2026 (Linde plc), asserting that every earlier fact is unchanged. Same discipline as gen_lin_2018.py:
every raw figure is read from its own filing by the label of its row, the matched text is kept in the fact and written to the verbatim
checklist, every rate, margin and change is computed, and every quoted sentence is asserted present word for word. The downloads (outside
the repo):

    python3 retro/tools/edgar.py index 1707925 <lin>
    python3 retro/tools/edgar.py fetch 1707925 <lin> --from 2022-01-01 --to 2026-12-18 --forms 8-K 10-Q 10-K 8-K/A 8-K12B

    python3 -I retro/generators/lin/gen_lin_2022.py --linde <lin> [--facts-in <2008-2021 sheet>] [--out retro/facts/LIN.json]
    python3 -I retro/tools/verbatim.py <lin>/checklist_lin_2022.json

--facts-in is the 2008-2021 sheet gen_lin_2018.py writes (default: retro/facts/LIN.json, which must then hold 2008-2021 only).
From the third quarter of 2024 most releases are filed with their tables (that one with its text too) as page pictures. What only a picture
gives was read by eye and is typed in PIC below with the SHA-256 of the picture, which the generator checks; every such figure is also
checked against a neighbouring filing's text where one prints it. What the batch reads and decides is in retro/README.md, "LIN 2022-2026".
"""
import argparse
import binascii
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--linde", required=True, help="Linde plc's downloads (CIK 1707925)")
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.linde)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json"))) if START <= r[0] <= CUT}
chart = retro_tool.chart("LIN")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted(dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
               for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None)
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "LIN.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


# ── the readers of gen_lin.py ──
def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = re.sub(r"\s+", " ", fh.read())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    s = re.sub(r"\s+", " ", s)
    assert s in text(p), (os.path.basename(p), s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


NUM = r"\(?\d[\d,]*(?:\.\d+)?(?: ?\))?|\(?\.\d+\)?|—|--|-(?![\w-])"
SEP = r"(?:[\s|$%]|\) ?%?)*"


def num(t):
    t = t.replace(",", "").replace(" ", "")
    if t in ("—", "--", "-"):
        return 0.0
    return -float(t.strip("()")) if t.startswith("(") else float(t.rstrip(")"))


def row(p, label, n, *anchors):
    """The first `label` (a regex) followed by at least n figures, after each of `anchors` in turn; returns (figures, the text)."""
    t, i = text(p), 0
    for a in anchors:
        if isinstance(a, int):
            i = a
            continue
        m = re.compile(a).search(t, i)
        assert m, (os.path.basename(p), "no anchor", a)
        i = m.end()
    m = re.compile(r"(?<![\w-])" + label + r"(?: ?\([a-z](?:,[a-z])*\))*" + (SEP + f"({NUM})") * n).search(t, i)
    assert m, (os.path.basename(p), label, n, anchors)
    CHECK.setdefault(p, []).append(m.group(0))
    return [num(x) for x in m.groups()[-n:]], m.group(0)


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── the sources, numbered in the order they became public ──
REL = {"Q4 2021": "0001654954-22-001380", "Q1 2022": "0001654954-22-005503", "Q2 2022": "0001654954-22-010130", "Q3 2022": "0001654954-22-014269",
       "Q4 2022": "0001654954-23-001367", "Q1 2023": "0001654954-23-005242", "Q2 2023": "0001654954-23-009714", "Q3 2023": "0001654954-23-013397",
       "Q4 2023": "0001654954-24-001330", "Q1 2024": "0001654954-24-005420", "Q2 2024": "0001654954-24-009830", "Q3 2024": "0001654954-24-013519",
       "Q4 2024": "0001654954-25-001186", "Q1 2025": "0001654954-25-004916", "Q2 2025": "0001654954-25-008771", "Q3 2025": "0001654954-25-012384",
       "Q4 2025": "0001654954-26-000913", "Q1 2026": "0001654954-26-004202", "Q2 2026": "0001654954-26-007052", "Q3 2026": "0001654954-26-009199"}
TK = {2021: "0001628280-22-004180", 2022: "0001628280-23-005434", 2023: "0001628280-24-007424", 2024: "0001628280-25-007990", 2025: "0001628280-26-011430"}
TQ = {"Q1 2022": "0001628280-22-011722", "Q2 2022": "0001628280-22-019683", "Q3 2022": "0001628280-22-027183", "Q1 2023": "0001628280-23-013457",
      "Q2 2023": "0001628280-23-025878", "Q3 2023": "0001628280-23-035251", "Q1 2024": "0001707925-24-000090", "Q2 2024": "0001628280-24-034299",
      "Q3 2024": "0001628280-24-044457", "Q1 2025": "0001628280-25-021379", "Q2 2025": "0001628280-25-037164", "Q3 2025": "0001628280-25-047710",
      "Q1 2026": "0001628280-26-029165", "Q2 2026": "0001628280-26-051289", "Q3 2026": "0001628280-26-068079"}
REORG = "0001193125-23-055949"
# the releases whose tables are page pictures; the first one's text is a picture too
PICTURED = ("Q3 2024", "Q4 2024", "Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025", "Q2 2026", "Q3 2026")
ROCLAB = "After-tax ROC (4 quarter reported NOPAT / 5-quarter average ending capital)"
STAT = ("Sales", "Operating Profit", "Income Before Income Taxes and Equity Investments", "Income taxes", "Diluted earnings per share",
        "Diluted shares outstanding (000's)")
PIC = {  # quarter: {picture: (SHA-256, what it prints)}; the return on capital newest first
    "Q3 2024": {"img14": ("aedc18ed44f0a770c102760e223784c98925cfb8f67fecd8591cccc86af8c731", {ROCLAB: [12.1, 12.1, 12.0, 11.8, 11.6, 11.0, 8.7]}),
                "img1": ("70bb5157ed09cd49488c32284d3d43a235c39261a2224a60d36cdf542ce16e45", {"guide": "For the full year 2024, the company expects adjusted diluted earnings per share to be in the range of $15.40 to $15.50"})},
    "Q4 2024": {"img14": ("02b4e0e10fd314bad211d9bd168ec1deb772529b7bfee2c7ece586503fa74758", {ROCLAB: [12.3, 12.1, 12.1, 12.0, 11.8, 11.6, 11.0, 8.7]}),
                "img5": ("e01505c7549d89487a62f1daaa916202477759b39d30d79c6ac4c35f7344b6f3", dict(zip(STAT, ([8282, 8302, 33005, 32854], [2270, 2028, 8635, 8024], [2263, 1996, 8569, 7988], [533, 459, 2002, 1814],
                                                             [3.60, 3.16, 13.62, 12.59], [478877, 488249, 482092, 492290]))))},
    "Q1 2025": {"img11": ("0285a401430a1605227dc687ac75e70f4c71fdf7221127243a5adbefd6a8d3e8", {ROCLAB: [12.3, 12.3, 12.1, 12.1, 12.0]})},
    "Q2 2025": {"img11": ("29b70a227171735055a32fc3d1f58158146c32809e0eb1a213b1ea7bcd177e3a", {ROCLAB: [12.2, 12.3, 12.3, 12.1, 12.1, 12.0]})},
    "Q3 2025": {"img18": ("369d3353840a8291de04ca4bba932d856af56e84acf6dcb0929155ce9ce6ae3c", {ROCLAB: [12.6, 12.2, 12.3, 12.3, 12.1, 12.1, 12.0]})},
    "Q4 2025": {"img14": ("1522199030df9a61e0f30566cdb5be7df410e75d2c70ac629b420b2d0f8f763c", {ROCLAB: [12.1, 12.6, 12.2, 12.3, 12.3, 12.1, 12.1, 12.0]}),
                "img5": ("e5d30266b34e3d1aa809d17ccdb9b16ea202ee940e4ad0c25bb36f7ddc6c4fb9", dict(zip(STAT, ([8764, 8282, 33986, 33005], [2018, 2270, 8923, 8635], [2011, 2263, 8897, 8569], [481, 533, 1989, 2002],
                                                             [3.26, 3.60, 14.61, 13.62], [468702, 478877, 472195, 482092])),
                                                    **{"Cost reduction program and other charges": [229, 0, 273, 145]}))},
    "Q2 2026": {"img14": ("d5d8477769b0952ce529fe395893c79d35e85b4e172b6867fb9261a2b997165b", {ROCLAB: [12.2, 12.2, 12.1, 12.6, 12.2, 12.3]})},
    "Q3 2026": {"img15": ("595f0afde84b93c7daad747bc9920f73fe5f6f4159a001e0126887333cea7d39", {ROCLAB: [11.8, 12.2, 12.2, 12.1, 12.6, 12.2, 12.3]})}}
assert tuple(PIC) == PICTURED


def picture(acc, name):
    """The JPEG of a full submission's uuencoded GRAPHIC document."""
    b = bytearray()
    with open(path(acc, f"GRAPHIC__*{name}.jpg"), "rb") as fh:
        for ln in fh.read().split(b"\n"):
            if ln.startswith(b"begin ") or ln.strip() in (b"end", b"", b"`"):
                continue
            try:
                b += binascii.a2b_uu(ln)
            except binascii.Error:
                b += binascii.a2b_uu(ln[:(((ln[0] - 32) & 63) * 4 + 5) // 3])
    return bytes(b)


SEEN = {}
for q, d in PIC.items():
    for name, (sha, got) in d.items():
        assert hashlib.sha256(picture(REL[q], name)).hexdigest() == sha, (q, name, "another picture")
        for k, v in got.items():
            SEEN[q, k] = v


def pic_row(q, label):
    v = SEEN[q, label]
    fm = (lambda x: f"{x:.1f}%") if label == ROCLAB else (lambda x: f"{x:.2f}") if "per share" in label else (lambda x: f"{x:,}")
    return v, f"[picture] {label} | " + " | ".join(map(fm, v))


SOURCES, SID = {}, {}
items = [(ROWS[a][1], (k, q), a) for k, d in (("rel", REL), ("tk", TK), ("tq", TQ), ("deal", {"reorg": REORG})) for q, a in d.items()]
n0 = max(int(k[2:]) for k in old["sources"])
for i, (_, key, acc) in enumerate(sorted(items)):
    sid, (kind, k) = f"PX{n0 + 1 + i}", key
    day, when = pub(acc)
    title, sup = {
        "rel": (f"Linde plc {k} earnings release (8-K Item 2.02, exhibit {'95.1' if k == 'Q1 2022' else '99.1'})",
                f"the {k} print" + (": the text and the adjusted outlook, the return on capital from its page pictures" if k in PICTURED else
                                    ": the statement of income, the return on capital") +
                ("; notice of the transfer of the listing to Nasdaq (8-K Item 3.01)" if k == "Q3 2023" else "")),
        "tk": (f"Linde plc FY{k} 10-K", f"history vintage FY{k}"),
        "tq": (f"Linde plc {k} 10-Q", "the currency effect on the quarter's sales, in whole percent" +
               ("; the statement of income" if k in PICTURED else "")),
        "deal": ("Linde plc 8-K12B of 2023-03-01", "the new holding company, one share for one")}[kind]
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/1707925/{acc.replace('-', '')}/{acc}.txt", "supports": sup}
    SID[key] = sid
f["sources"].update(SOURCES)
PUB = lambda sid: f["sources"][sid]["published"]
RP = {q: path(a, "EX-9*.rows.txt") for q, a in REL.items()}
QP = {q: path(a, "10-Q__*.rows.txt") for q, a in TQ.items()}
K = {y: path(a, "10-K__*.rows.txt") for y, a in TK.items()}
# a 10-Q counts from its release's day, or from its own later one (then the print has no currency figure until it is public)
LATER = {q: PUB(SID["tq", q]) for q in TQ if PUB(SID["tq", q]) > PUB(SID["rel", q])}
assert LATER == {"Q1 2022": "2022-05-03"}, LATER

# ── the annual figures: each 10-K's three-year statement of income. Every year of the range stays as reported: the company's adjusted figure
# also leaves out the purchase accounting of Linde AG, whose amortization recurs, so no filing prints a figure excluding only one-offs ──
TAB = {}
STMT = r"CONSOLIDATED STATEMENTS OF INCOME LINDE PLC AND SUBSIDIARIES \(Dollar"
for y, p in K.items():
    assert not re.search(r"(?i)five-year financial summary", text(p))
    g = {"sales": row(p, "Sales", 3, STMT)[0], "op": row(p, "Operating [Pp]rofit", 3, STMT)[0],
         "eps": row(p, r"Diluted earnings per share(?: from continuing operations)?", 3, STMT)[0],
         "sh": row(p, r"Diluted shares outstanding(?: \(000[’']s\))?", 3, STMT)[0]}
    TAB[y] = {k: {y - i: v[i] for i in range(3)} for k, v in g.items()}
EPSROW = {2019: 4.00, 2020: 4.70, 2021: 7.32, 2022: 8.23, 2023: 12.59, 2024: 13.62, 2025: 14.61}
for y in TAB:
    assert all(TAB[y]["eps"][z] == EPSROW[z] for z in TAB[y]["eps"]), (y, TAB[y]["eps"])
# neither the AAPL FY2002 test nor its mirror: each year's listed charges are far under its net income (the year's own Q4 release)
ONE = {"Q4 2021": r"Cost reduction programs? and other charges", "Q4 2022": r"Russia-Ukraine conflict and other charges",
       "Q4 2023": r"Other charges"}
CHARGES = {}
SI = r"(?i)CONSOLIDATED STATEMENTS? OF INCOME"
for q, lab in ONE.items():
    CHARGES[q] = row(RP[q], lab, 4, SI)[0][2]
CHARGES.update({"Q4 2024": 145.0, "Q4 2025": 273.0})
for y in (2024, 2025):
    assert row(K[y], r"Cost reduction program and other charges", 3, STMT)[0][0] == CHARGES[f"Q4 {y}"]
NI = {q: EPSROW[int(q[3:])] * TAB[int(q[3:])]["sh"][int(q[3:])] / 1000 for q in CHARGES}
assert all(abs(CHARGES[q]) < 0.35 * NI[q] for q in CHARGES), (CHARGES, NI)

V20 = old["history_vintages"][-1]
assert V20["fy_label"] == "FY20"
(CO_TEXT,) = re.findall(r"where a filing prints it: (.*); the other years as reported$", V20["normalization"])
CO = {2000 + int(t[2:4]): t for t in re.split(r"; (?=FY\d\d \$)", CO_TEXT)}
assert set(CO) == set(range(2011, 2018))
by_pub = {}
for sid, s in old["sources"].items():
    if "10-K" in s["title"]:
        by_pub.setdefault(s["published"], []).append(sid)


def hist(last):
    """The ten fiscal years to `last`, each from the latest 10-K that reports it; earlier years as the FY2020 vintage carries them."""
    eps, es, rev, sh, ss = {}, {}, {}, {}, {}
    for y in range(last - 9, last + 1):
        fs, s = [k for k in TAB if k <= last and y in TAB[k]["sales"]], str(y)
        if fs:
            k = max(fs)
            rev[y], sh[y], eps[y] = round(TAB[k]["sales"][y] / 1000, 3), round(TAB[k]["sh"][y] / 1000, 3), TAB[k]["eps"][y]
            es[y] = ss[y] = SID["tk", k]
        else:
            rev[y], sh[y] = V20["revenue_usd_b"][s], V20["diluted_shares_m"][s]
            (ss[y],) = by_pub[V20["shares_published"][s]]
            if y != 2018:                           # excluded: distorted by one-off benefits (LIN 2018-2021)
                eps[y], es[y] = V20["eps_normalized"][s], V20["eps_sources"][s]
    return eps, es, rev, sh, ss


# ── the prints: as reported in both quarters, from one filing ──
STATED = {"Q4 2022": (1, "Linde’s sales for the fourth quarter were $7,899 million, 5% below prior year or 1% above when excluding negative currency impact"),
          "Q4 2023": (3, "Linde’s sales for the fourth quarter were $8,302 million, 5% above prior year or 3% above when excluding positive currency impact"),
          "Q4 2024": (2, "Linde’s sales for the fourth quarter were $8,282 million, flat versus prior year or 2% above when excluding negative currency impact")}
NOFX = {"Q4 2021": "Compared to prior year, underlying sales increased 9% from 3% price attainment and 6% higher volumes",
        "Q4 2025": "Compared to prior year, underlying sales increased 3% from 2% price attainment and 1% volumes"}
# what the statement of income itself lists in the quarter or the year-ago one, so that the as-reported change can be read
ITEM = {"Q2 2022": (r"Russia-Ukraine conflict and other charges", 2, "Russia-Ukraine conflict and other charges of $993 million are in the quarter"),
        "Q2 2023": (r"Other charges", 2, "the year-ago quarter holds $993 million of charges, mostly for Russia"),
        "Q3 2024": (r"Cost reduction program and other charges", 2, "cost reduction and other charges of $145 million are in the quarter"),
        "Q3 2025": (r"Cost reduction program and other charges", 2, "the year-ago quarter holds $145 million of cost reduction and other charges"),
        "Q3 2026": (r"Cost reduction program and other charges", 2, "cost reduction and other charges of $425 million are in the quarter")}
PRINTS = []
for q in REL:
    qn, fy = int(q[1]), int(q[3:])
    p, sid, extra = RP[q], SID["rel", q], {"basis": "as reported"}
    y4 = q in PICTURED and qn == 4                   # no 10-Q and no table in text: the statement of income is a picture
    if y4:
        (sales, t1), (op, t2), (ep, t3), (sh, t4) = (pic_row(q, STAT[i]) for i in (0, 1, 4, 5))
        quote(p, f"sales for the fourth quarter were ${sales[0]:,} million")
        quote(p, f"Fourth-quarter operating profit was ${op[0]:,} million")
        quote(p, f"diluted earnings per share of ${ep[0]:.2f}")
    else:
        st = QP[q] if q in PICTURED else p          # the release's tables are pictures: the same day's 10-Q
        n = 4 if (qn == 4 or qn > 1 and q not in PICTURED or qn > 1 and fy >= 2025) else 2
        a = (SI, r"\) \(UNAUDITED\)") if q in PICTURED and fy < 2025 else (SI,)
        sales, t1 = row(st, r"(?:SALES|Sales)", n, *a)
        op, t2 = row(st, r"(?:OPERATING PROFIT|Operating Profit)", n, *a)
        ep, t3 = row(st, r"Diluted [Ee]arnings per share(?: from continuing operations)?", n, *a)
        sh, t4 = row(st, r"Diluted shares outstanding(?: \(000[’']s\))?", n, *a)
        if q in PICTURED:
            extra["tables_source"] = SID["tq", q]
            if q != "Q3 2024":
                quote(p, f"diluted earnings per share of ${ep[0]:.2f}")
    rows_ = [t1, t2, t3, t4]
    raw = {"rev_m": float(sales[0]), "rev_prior_m": float(sales[1])}
    if q in STATED:
        c, s = STATED[q]
        rows_.append(quote(p, s))
        raw["lc_stated"] = c
        fxt = f"sales growth without currency as the release states it, {c}%"
    elif q in TQ:
        qs, _ = row(QP[q], r"Sales", 2, SI)
        assert qs == list(sales[:2]), (q, "the 10-Q repeats the release's sales", qs, sales)
        (c,), t5 = row(QP[q], r"Currency", 1, r"Factors Contributing to Changes - Sales Volume \|")
        c = int(c)
        raw["fx_pct"], extra["fx_source"] = c, SID["tq", q]
        rows_.append(t5)
        fxt = (f"currency {'added' if c > 0 else 'took'} {abs(c)}% {'to' if c > 0 else 'from'} sales" if c else
               "currency had no effect on sales in whole percent") + f" (the quarter's 10-Q, {SID['tq', q]})"
    else:
        raw["fx_m"] = None
        fxt = f"the release gives underlying growth only, without currency, cost pass-through and divestitures ('{quote(p, NOFX[q])}'), no currency effect alone"
    if q in PICTURED:
        v, t8 = pic_row(q, ROCLAB)
    else:
        v, t8 = row(p, r"After-tax ROC \(4 quarter reported NOPAT / 5-quarter average ending capital\)", 5)
    rows_.append(t8)                                 # newest first: the fifth is a year earlier
    head = "as reported" + (" from continuing operations" if fy < 2023 else "") + ", with the amortization of the merger's purchase accounting in both quarters"
    if q == "Q4 2025":
        rows_.append(pic_row(q, "Cost reduction program and other charges")[1])
        head += "; cost reduction and other charges of $229 million are in the quarter"
    if q in ITEM:
        lab, k, words = ITEM[q]
        rows_.append(row(QP[q], lab, k, SI)[1])
        head += f"; {words}"
    fxt += "; the return on capital is on reported profit (the release's adjusted one also leaves out the purchase accounting)"
    dil = round(sh[0] / 1000, 3)
    raw.update(oi_m=float(op[0]), oi_prior_m=float(op[1]), eps_q=ep[0], eps_q_prior=ep[1], oi_gaap_m=float(op[0]), eps_gaap=ep[0], dil_sh_m=dil,
               roc=v[0], roc_prior=v[4])
    m1, m0 = round(op[0] / sales[0] * 100, 2), round(op[1] / sales[1] * 100, 2)
    g_ = pct1(sales[1], sales[0])
    lc = float(raw["lc_stated"]) if "lc_stated" in raw else round(g_ - raw["fx_pct"], 1) if "fx_pct" in raw else None
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB(sid), "release_time": f["sources"][sid]["filed"], "release": PUB(sid),
          "raw": raw, "sales_b": round(sales[0] / 1000, 3), "sales_pct": g_, "lc_pct": lc, "op_margin": m1, "op_margin_bp": round((m1 - m0) * 100, 1),
          "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": pct1(ep[1], ep[0]), "roc": v[0], "roc_bp": round((v[0] - v[4]) * 100 + 0.0, 1),
          "diluted_shares_m": dil, "rows": rows_, "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} print",
          "note": f"operating profit ${op[0]:,.0f}M and diluted EPS ${ep[0]:.2f} {head}; {fxt}", **extra}
    if q in LATER:                                   # the note of the days before the 10-Q is public: nothing of it
        i0, i1 = pr["note"].index("; currency "), pr["note"].index("; the return on capital is on")
        pr["note_before_10q"] = pr["note"][:i0] + "; the release gives underlying growth only, without currency, cost pass-through and divestitures" + pr["note"][i1:]
        assert SID["tq", q] not in pr["note_before_10q"]
    if qn == 4:                                      # the full year, until the 10-K (the rollover rule)
        if y4:
            (pt, _), (tx, _) = pic_row(q, STAT[2]), pic_row(q, STAT[3])
        else:
            pt, _ = row(p, r"(?i:INCOME (?:FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES AND EQUITY INVESTMENTS)", 4, SI)
            tx, _ = row(p, r"Income taxes(?: on continuing operations)?", 4, SI)
        y2 = f"FY{fy % 100:02d}"
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": ep[2], "revenue_usd_b": round(sales[2] / 1000, 3), "diluted_shares_m": round(sh[2] / 1000, 3),
            "op_margin": round(op[2] / sales[2] * 100, 2), "pretax_margin": round(pt[2] / sales[2] * 100, 2), "tax_rate": round(tx[2] / pt[2], 4),
            "sales_growth": pct1(sales[3], sales[2]), "lc_growth": None,
            "normalization_note": f"{y2} ${ep[2]:.2f} " + ("from continuing operations " if fy < 2023 else "") + "as reported (the adjusted figure also leaves out the purchase accounting)"}
        T = TAB[fy]
        assert (ep[2], sales[2], op[2], sh[2]) == tuple(T[k][fy] for k in ("eps", "sales", "op", "sh")), (q, "the 10-K repeats the release")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in old["prints"] + PRINTS}
new = list(REL)
# every year-ago column equals the year-ago print's own figures, and every return on capital the neighbouring releases'
for q in new:
    x, z = P[f"{q[:3]}{int(q[3:]) - 1}"]["raw"], P[q]["raw"]
    assert (x["rev_m"], x["oi_m"], x["eps_q"], x["roc"]) == (z["rev_prior_m"], z["oi_prior_m"], z["eps_q_prior"], z["roc_prior"]), (q, x, z)
SERIES = {q: P[q]["roc"] for q in P if P[q]["fy"] >= 2020}
for q in new:
    v = SEEN[q, ROCLAB] if q in PICTURED else [num(x) for x in re.findall(r"\d+\.\d", next(r for r in P[q]["rows"] if "After-tax ROC" in r))]
    back = list(SERIES)[:list(SERIES).index(q) + 1][::-1]
    assert len(v) >= 5 and all(SERIES[b] == x for b, x in zip(back, v)), (q, v)
assert [num(x) for x in re.findall(r"[\d.]+(?=%)", text(RP["Q1 2026"])[text(RP["Q1 2026"]).index(ROCLAB) + len(ROCLAB):][:45])][:5] == \
    [SERIES[q] for q in ("Q1 2026", "Q4 2025", "Q3 2025", "Q2 2025", "Q1 2025")], "a later release's text repeats what the pictures print"

# ── the history vintages ──
WHY = "Linde is the largest industrial gas company worldwide and is a major technological innovator in the industrial gases industry."
CYC = {y: "many of Linde’s customers are in businesses that are cyclical in nature, such as the chemicals, metals and energy industries." for y in K}
CYC[2025] = "many of Linde’s customers are in businesses that are cyclical in nature, such as the chemicals and energy, and metals and mining end markets."
P22 = "On February 28, 2022 the company's board of directors approved the repurchase of $10.0 billion of its ordinary shares"
P23 = "On October 23, 2023, the company's board of directors approved the repurchase of $15{} billion of its ordinary shares"
BUY = {2021: P22, 2022: P22, 2023: P23.format(".0"), 2024: P23.format(""), 2025: P23.format("")}
HYD = "application of hydrogen which supports the transition to clean energy"
RAISE = "such regulations are expected to raise the cost of energy, which is a significant cost for Linde"
COST = {2021: RAISE, 2022: RAISE, 2023: RAISE, 2024: RAISE.replace("raise", "affect"),
        2025: "faces a highly uncertain regulatory environment in this area"}
SERVES = "a diverse group of industries including healthcare, chemicals and energy, manufacturing, metals and mining, food and beverage, and electronics"
ABSENT = {"ECOMMERCE": r"(?i)e-commerce|electronic commerce|online retail", "STREAMING": r"(?i)\bstreaming|television|cord.cutting",
          "EV": r"(?i)electric (?:vehicle|car)|\bEVs?\b|automotive|automaker|internal combustion",
          "CRYPTO": r"(?i)crypto|bitcoin|blockchain|digital asset", "GLP1": r"(?i)\bGLP|obesity|weight.loss|diabet|sleep apnea",
          "GENAI": r"(?i)artificial intelligence|\bAI\b|generative|machine learning|language model"}
OWN = r"(?i)proved reserves|(?:oil|gas|coal) reserves|crude oil|our refiner|coal mine|strand(?!ed tax)"
FX10K = {2021: 2, 2022: -5, 2023: -1, 2024: -1, 2025: 0}
VINT = []
for y, p in K.items():
    sid, t = SID["tk", y], text(p)
    eps, es, rev, sh, ss = hist(y)
    ocf, _ = row(p, r"Net cash provided by operating activities", 3)
    cap, _ = row(p, r"Capital expenditures", 3)
    pt, _ = row(p, r"(?i:Income (?:From Continuing Operations )?Before Income Taxes and Equity Investments)", 3, STMT)
    tx, _ = row(p, r"Income taxes(?: on continuing operations)?", 3, STMT)
    groups = []
    for s in ("Americas", "EMEA", "APAC", "Engineering", "Other"):
        v, _ = row(p, s, 2, r"Variance \|? ?Sales (?=Americas \|)")
        groups.append([s, round(v[0] / 1000, 3), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in groups) - rev[y]) < 0.0025, (y, groups, rev[y])
    said = [t[m.start() - 60:m.end() + 16] for m in re.finditer(r"(?i)cyclical", t)]
    assert said and all("customers are in businesses that are cyclical" in x or "led by cyclical end markets" in x for x in said), (y, said)
    used = [k for k in sorted(eps) if k in CO]
    a = P[f"Q4 {y}"]["fy_actual"]
    (c,), _ = row(p, r"Currency", 1, r"Factors Contributing to Changes - Sales Volume \|")
    assert int(c) == FX10K[y], (y, c)
    dq = {2021: "10% increase in dividends per share from $3.852 per share to $4.24 per share", 2022: "10% increase in dividends per share to $4.68 per share",
          2023: "9% increase in dividends per share to $5.10 per share", 2024: "9% increase in dividends per share to $5.56 per share",
          2025: "8% increase in dividends per share to $6.00 per share"}[y]
    v = {
        "published": PUB(sid), "sources": [sid] + sorted({s for d_ in (es, ss) for s in d_.values() if s != sid}, key=lambda s: int(s[2:])),
        "company": "Linde plc", "exchange": "NYSE" if y <= 2022 else "Nasdaq",
        "business_line": V20["business_line"], "fiscal_year_ends": {str(k): f"{k}-12-31" for k in rev},
        "eps_normalized": {str(k): x for k, x in eps.items()}, "eps_published": {str(k): PUB(es[k]) for k in eps},
        "eps_sources": {str(k): x for k, x in es.items()},
        "normalization": "diluted EPS from continuing operations before the cumulative effects of accounting changes, at the company's figure excluding "
                         "only one-offs where a filing prints it: " + "; ".join(CO[k] for k in used) + "; the other years as reported",
        "revenue_usd_b": {str(k): x for k, x in rev.items()},
        "diluted_shares_m": {str(k): x for k, x in sh.items()}, "shares_published": {str(k): PUB(ss[k]) for k in sh},
        "fy_label": f"FY{y % 100:02d}", "prev_fy_pretax_margin": round(pt[0] / (rev[y] * 1000) * 100, 2), "tax_rate": round(tx[0] / pt[0], 4),
        "groups": groups, "groups_basis": f"{y} sales by segment",
        "why": f"'{quote(p, WHY)}' The 10-K's risk factors: '{quote(p, CYC[y])}' It calls its customers' businesses cyclical, not its own",
        "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
        "fcf_label": f"FY{y % 100:02d}", "cash_return_text": quote(p, BUY[y]),
        "pe_window_start": None, "eps_excluded": V20["eps_excluded"], "prev_fy_op_margin": a["op_margin"], "prev_fy_sales_growth": a["sales_growth"],
        "prev_fy_lc_growth": round(a["sales_growth"] - c, 1), "prev_fy_op_margin_note": f"FY{y % 100:02d} operating profit as reported on sales",
        "dividend_annual": float(re.findall(r"\$([\d.]+) per share$", dq)[0]), "dividend_note": f"{y}'s cash dividends per share: '{quote(p, dq)}' ({sid})"}
    assert (v["prev_fy_pretax_margin"], v["tax_rate"]) == (a["pretax_margin"], a["tax_rate"]), (y, v["prev_fy_pretax_margin"], v["tax_rate"], a)
    if y == max(K):
        assert "2016" in v["eps_normalized"]
    assert not re.search(r"(?i)\bcloud", t), y
    v["cloud_note"] = f"the FY{y} 10-K ({sid}) never uses the word 'cloud'"
    for k, rx in ABSENT.items():
        hits = [m.group(0) for m in re.finditer(rx, t)]
        assert hits == (["AI", "artificial intelligence"] if (k, y) == ("GENAI", 2025) else []), (y, k, hits)
    assert not re.search(OWN, t), (y, re.search(OWN, t).group(0))
    if y == 2025:
        quote(p, "Senior Vice President of Communications, AI, and Corporate Procurement")
        ai = f"the FY{y} 10-K names artificial intelligence only as a field of regulation ('{quote(p, 'data protection including artificial intelligence')}') and in an officer's earlier title"
    else:
        ai = f"the FY{y} 10-K names no artificial intelligence"
    v["theme_reads"] = {
        "ECOMMERCE": f"ECOMMERCE is out of scope: the FY{y} 10-K names no e-commerce, and Linde serves '{quote(p, 'a diverse group of industries')}'",
        "STREAMING": f"STREAMING is out of scope: the FY{y} 10-K names no streaming or television",
        "ENERGY_TRANSITION": f"ENERGY_TRANSITION is read as out of scope: Linde supplies refiners and energy producers and the FY{y} 10-K names no "
                             f"reserves or refinery of its own; it describes the '{quote(p, HYD)}' and " +
                             (f"reads climate rules as a cost: '{quote(p, COST[y])}'" if y < 2025 else f"says of climate rules that it '{quote(p, COST[y])}'"),
        "EV": f"EV is out of scope: the FY{y} 10-K names no electric vehicle and no automotive business",
        "CRYPTO": f"CRYPTO is out of scope: the FY{y} 10-K names no crypto asset, and Linde runs no payments network, bank or exchange",
        "GENAI": f"GENAI is out of scope: {ai}, and Linde sells gases and plants, not software, content or office work, to '{quote(p, SERVES)}'"}
    if y >= 2022:
        v["theme_reads"]["GLP1"] = (f"GLP1 is out of scope: the FY{y} 10-K names no obesity drug; Linde sells gases to food, beverage and healthcare customers, "
                                    "not their products")
    VINT.append(v)

# ── the dividends: the first filing of each year at the new rate ──
f["dividends"].append({"published": PUB(SID["rel", "Q1 2022"]), "source": SID["rel", "Q1 2022"], "quarterly": 1.17,
                       "quote": quote(RP["Q1 2022"], "Cash dividends | 1.17 | 1.06")})
for q, was, rate in (("Q1 2023", "1.17", "1.275"), ("Q1 2024", "1.275", "1.39"), ("Q1 2025", "1.39", "1.50"), ("Q1 2026", "1.50", "1.60")):
    assert PUB(SID["tq", q]) == PUB(SID["rel", q])
    f["dividends"].append({"published": PUB(SID["tq", q]), "source": SID["tq", q], "quarterly": float(rate),
                           "quote": quote(QP[q], f"dividends per share from ${was} per share to ${rate} per share")})

# ── the guides: display-only adjusted ranges; no filing of the range gives a full-year GAAP EPS range or a sales outlook ──
GUIDES = {"Q4 2021": (2022, "11.55", "11.85"), "Q1 2022": (2022, "11.65", "11.90"), "Q2 2022": (2022, "11.73", "11.93"), "Q3 2022": (2022, "11.93", "12.03"),
          "Q4 2022": (2023, "13.15", "13.55"), "Q1 2023": (2023, "13.45", "13.85"), "Q2 2023": (2023, "13.80", "14.00"), "Q3 2023": (2023, "14.00", "14.10"),
          "Q4 2023": (2024, "15.25", "15.65"), "Q1 2024": (2024, "15.30", "15.60"), "Q2 2024": (2024, "15.40", "15.60"), "Q3 2024": (2024, "15.40", "15.50"),
          "Q4 2024": (2025, "16.15", "16.55"), "Q1 2025": (2025, "16.20", "16.50"), "Q2 2025": (2025, "16.30", "16.50"), "Q3 2025": (2025, "16.35", "16.45"),
          "Q4 2025": (2026, "17.40", "17.90"), "Q1 2026": (2026, "17.60", "17.90"), "Q2 2026": (2026, "17.70", "17.90"), "Q3 2026": (2026, "17.82", "17.92")}
G = []
for q, (fy, lo, hi) in GUIDES.items():
    if q == "Q3 2024":
        s = SEEN[q, "guide"]
        assert f"${lo} to ${hi}" in s
        s = "[picture] " + s
    else:
        s = quote(RP[q], f"the company expects adjusted diluted earnings per share to be in the range of ${lo} to ${hi}")
        assert re.search(r"(?i)(?:excluding|exclusive of)[^.]{0,160}purchase accounting", text(RP[q])), q
    G.append({"fy": fy, "published": PUB(SID["rel", q]), "source": SID["rel", q], "doc": f"{q} release", "quote": s + ".", "adj_eps_guide": [float(lo), float(hi)]})
RANGE = re.compile(r"(?i)(?<!adjusted )(?<!adjusted pro forma )(?:diluted earnings per share|diluted EPS)(?! guidance)[^.|]{0,80}range")
SALES_OUT = re.compile(r"(?i)expects (?:full-year )?sales|sales (?:are|is) (?:forecasted|expected)|sales guidance|sales outlook|full-year sales in the")
for d in (RP, QP, K):
    for q, p in d.items():
        assert not RANGE.search(text(p)), (q, os.path.basename(p), RANGE.search(text(p)).group(0))
        assert not SALES_OUT.search(text(p)), (q, os.path.basename(p), SALES_OUT.search(text(p)).group(0))

# ── the new holding company of 2023-03-01 (same name, same symbol, one share for one) and the move of the listing to Nasdaq on 2023-11-07 ──
RO = path(REORG, "8-K12B__*.rows.txt")
R = SID["deal", "reorg"]
quote(RO, "On March 1, 2023, Linde plc (formerly known as Rounderway plc)")
quote(RO, "under the symbol “LIN,” the same symbol under which the Predecessor Shares traded until such time")
f["completed_deals"] = old["completed_deals"] + [
    {"published": PUB(R), "effective": "2023-03-01", "source": R,
     "note": f"completed ({R}): on March 1, 2023 Linde plc merged into a new Irish holding company of the same name, and each share '"
             + quote(RO, "was exchanged for one ordinary share, €0.001 nominal value per share, of the Company") + "'; the history and the symbol continue"}]
N = path(REL["Q3 2023"], "8-K__*.rows.txt")
quote(N, "The Company expects that the listing and trading of its Ordinary Shares on the NYSE will end at market close on November 6, 2023")
f["listings"] = old["listings"] + [
    {"published": PUB(SID["rel", "Q3 2023"]), "effective": "2023-11-07", "source": SID["rel", "Q3 2023"], "exchange": "Nasdaq", "symbol": "LIN",
     "quote": quote(N, "transfer the listing to The Nasdaq Stock Market LLC (“Nasdaq”), effective November 7, 2023")}]
quote(RP["Q4 2023"], "Linde plc (Nasdaq: LIN)")
assert all("Nasdaq" in text(K[y]) for y in (2023, 2024, 2025))

f["_doc"] = old["_doc"].replace("2008-2021 retrospective", "2008-2026 retrospective").replace(
    "gen_lin_2014.py and gen_lin_2018.py from", "gen_lin_2014.py, gen_lin_2018.py and gen_lin_2022.py from")
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
for k, v in old.items():                            # every earlier fact unchanged, in its place
    if k == "_doc":
        assert f[k] != v
    elif isinstance(v, dict):
        assert {x: f[k][x] for x in v} == v and (k == "sources" or f[k] == v), k
    elif isinstance(v, list):
        assert f[k][:len(v)] == v, k
    else:
        assert f[k] == v, k
assert set(f) == set(old) and all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "LIN.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_lin_2022.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; "
      f"checklist {sum(len(set(v)) for v in CHECK.values())} strings, {sum(len(d) for d in PIC.values())} pictures checked by hash -> {ck}")
print("  one-off charges, $M:", CHARGES)
for q in new:
    x = P[q]
    print(f"  {q} {x['published']} sales {x['sales_pct']} lc {x['lc_pct']} eps {x['eps_q']} {x['eps_pct']} margin {x['op_margin']} bp {x['op_margin_bp']} roc {x['roc']} {x['roc_bp']}")
