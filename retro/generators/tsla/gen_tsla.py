#!/usr/bin/env python3
"""Generate retro/facts/TSLA.json (Tesla Motors, Inc., later Tesla, Inc., CIK 1318605) for 2008-2021 from its own filings (retro/README.md, "TSLA").

    python3 retro/tools/edgar.py index 1318605 <dir>
    python3 retro/tools/edgar.py fetch 1318605 <dir> --from 2010-01-01 --to 2021-12-31 --forms S-1 S-1/A 8-A12B 424B4 10-K 10-K/A 10-Q 8-K
    python3 -I retro/generators/tsla/gen_tsla.py --filings <dir>            # retro/facts/TSLA.json and <dir>/checklist_tsla.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_tsla.json

What it writes:
  - the gate's facts: every offering document's and 10-K's annual loss or income per share, each Q4 release's year until its 10-K, the
    10-Qs' year-to-date periods (interims, not years), the listing, the names, the split, the no-dividend sentences;
  - the model's facts from the Q4 2020 release on: four prints (Q4 2020 to Q3 2021), the FY2020 year of the release and of the 10-K, the
    outlook statements (none gives a field: a multi-year average of deliveries, words on the margin, capital spending), the quarterly
    production and delivery releases, the 10-Ks' words for durability and the live themes, and rule T's 2011-2020 changes.
Figures are read from their labelled rows and every row or quotation goes on the checklist. The update decks from Q3 2020 on print their
financial tables as images only: those figures are transcribed once from the images (IMG below, with each slide's file name) and every one is asserted
against the text of the 10-K or 10-Q that reports the same quarter (directly, or the year less the nine months). Those checks run here
and leave no trace in the facts, which are dated and sourced by the release.

To extend (2022 on): a gen_tsla_2226.py that reads this sheet, asserts every fact here unchanged and appends (the MRNA, FANG and TRGP
pattern).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "TSLA.json"))
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2021-12-31"
CIK = 1318605
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json"), encoding="utf-8"))}
_c = retro_tool.chart("^GSPC")
TDAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "")
    if c in ("--", "—", "-"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def is_num(c):
    try:
        num(c)
        return True
    except ValueError:
        return False


def row(p, pattern, cols=None, start=0, nth=0, only=None):
    """The nth row from line `start` whose first cell matches `pattern` (a full-match regular expression), as numbers; the row goes on
    the checklist. `only` keeps the rows with that many numbers."""
    k = 0
    for x in lines(p)[start:]:
        cells = [c.strip() for c in x.split("|")]
        if len(cells) < 2 or not re.fullmatch(pattern, cells[0]):
            continue
        body = [c for c in cells[1:] if c]
        if not body or not all(is_num(c) for c in body) or (only and len(body) != only):
            continue
        if k < nth:
            k += 1
            continue
        vals = [num(c) for c in body]
        assert cols is None or len(vals) == cols, (p, pattern, vals)
        CHECK.setdefault(p, []).append(x)
        return vals
    raise AssertionError((p, pattern))


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else "before the open" if (t.hour, t.minute) < (9, 30) else "during the session"
    if t.date().isoformat() not in TDAYS:
        when = "not a trading day"
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


# ── the documents read, their sources numbered by date ───────────────────────────────────────────────────────────────────────────────
OFFERING = [("0001193125-10-017054", "S-1", "S-1__ds1.rows.txt"), ("0001193125-10-068933", "S-1/A No. 1", "S-1_A__ds1a.rows.txt"),
            ("0001193125-10-099603", "S-1/A No. 2", "S-1_A__ds1a.rows.txt"), ("0001193125-10-129878", "S-1/A No. 3", "S-1_A__ds1a.rows.txt"),
            ("0000950130-10-002906", "S-1/A No. 4", "S-1_A__ds1a.rows.txt"), ("0001193125-10-139143", "S-1/A No. 5", "S-1_A__ds1a.rows.txt"),
            ("0001193125-10-147655", "S-1/A No. 6", "S-1_A__ds1a.rows.txt"), ("0001193125-10-147850", "S-1/A No. 7", "S-1_A__ds1a.rows.txt"),
            ("0001193125-10-149105", "424B4", "424B4__d424b4.rows.txt")]
TENK = {2010: "0001193125-11-054847", 2011: "0001193125-12-081990", 2012: "0001193125-13-096241", 2013: "0001193125-14-069681",
        2014: "0001564590-15-001031", 2015: "0001564590-16-013195", 2016: "0001564590-17-003118", 2017: "0001564590-18-002956",
        2018: "0001564590-19-003165", 2019: "0001564590-20-004475", 2020: "0001564590-21-004599"}
Q4REL = {2010: "0001193125-11-036784", 2011: "0001193125-12-063402", 2012: "0001193125-13-067177", 2013: "0001193125-14-058778",
         2014: "0001193125-15-044423", 2015: "0001193125-16-457674", 2016: "0001193125-17-052093", 2017: "0001564590-18-001521",
         2018: "0001564590-19-001399", 2019: "0001564590-20-002489", 2020: "0001564590-21-002645"}
Q21 = {1: "0001564590-21-020558", 2: "0001564590-21-037953", 3: "0001564590-21-051307"}
TENQ = sorted(r[3] for r in FILINGS.values() if r[2] == "10-Q" and "2010-07-01" <= r[0] <= CUT)
DELIV = {(2020, 4): "0001564590-21-000008", (2021, 1): "0001564590-21-017443", (2021, 2): "0000950170-21-000423",
         (2021, 3): "0001564590-21-049874"}
OTHER = {"8A": ("0001193125-10-129881", "8-A12B__*.rows.txt", "Form 8-A12B"),
         "NAME": ("0001564590-17-000802", "8-K__*.rows.txt", "8-K of 2017-02-01 (Item 5.03, the change of name)"),
         "SPLIT": ("0001564590-20-039353", "EX-99*.rows.txt", "8-K of 2020-08-11 (exhibit 99.1, the five-for-one split)"),
         "D15": ("0001193125-16-418701", "EX-99*.rows.txt", "8-K of 2016-01-04 (exhibit 99.1, Q4 2015 deliveries)"),
         "D16": ("0001564590-17-000024", "EX-99*.rows.txt", "8-K of 2017-01-03 (exhibit 99.1, Q4 2016 production and deliveries)")}
assert len(TENQ) == 35, len(TENQ)
_accs = [a for a, _, _ in OFFERING] + list(TENK.values()) + list(Q4REL.values()) + list(Q21.values()) + TENQ + list(DELIV.values()) + \
    [a for a, _, _ in OTHER.values()]
assert len(set(_accs)) == len(_accs)
SID = {a: f"TS{i}" for i, a in enumerate(sorted(_accs, key=lambda a: (published(a)[0], FILINGS[a][1])), 1)}
SOURCES = {}


def source(acc, p, title, supports):
    day, filed = published(acc)
    f = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    if not f.endswith((".htm", ".html")):
        f = os.path.basename(glob.glob(p.replace(".rows.txt", ".htm*"))[0]).split("__", 1)[1]
    SOURCES[SID[acc]] = {"published": day, "filed": filed, "accession": acc, "title": title, "supports": supports,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{f}"}
    return SID[acc], day


# the registrant's name on a date: Tesla Motors, Inc. until the charter amendment effective 2017-02-01 (its 8-K, during the session)
NAME_DAY = published(OTHER["NAME"][0])[0]
name_on = lambda day: "Tesla, Inc." if day >= NAME_DAY else "Tesla Motors, Inc."


def period(day, y, eps, rev=None, sh=None, months=12, start=None, end=None, **kw):
    return {"issuer": name_on(day), "start": start or f"{y}-01-01", "end": end or f"{y}-12-31", "months": months, "revenue_m": rev,
            "eps_diluted": eps, "diluted_shares_m": sh, **kw}


# ── the offering documents (no share was public) ───────────────────────────────────────────────────────────────────────────────────
EPS_OFF = r"Net loss per share of common stock, basic and diluted ?\(3\)"
vintages = []
for acc, lab, fname in OFFERING:
    p = path(acc, fname)
    i0 = next(i for i, x in enumerate(lines(p)) if x == "SELECTED CONSOLIDATED FINANCIAL DATA" and
              any(re.match(EPS_OFF, y) for y in lines(p)[i:i + 60]))
    hdr = next(x for x in lines(p)[i0:i0 + 30] if re.fullmatch(r"20\d\d( \| 20\d\d)+", x))
    CHECK.setdefault(p, []).append(hdr)
    cols = [int(c) for c in hdr.split(" | ")]
    eps = row(p, EPS_OFF, len(cols), i0)
    sid, day = source(acc, p, f"Tesla Motors {lab}" + (" (the initial public offering's prospectus)" if lab == "424B4" else ""),
                      "the selected consolidated financial data: net loss per share of each year and interim period")
    ys = {}
    for y, e in zip(cols[:5], eps[:5]):
        ys[str(y)] = period(day, y, e)
    if len(cols) == 7:           # two interim periods of the last two columns, nine months in the S-1, three from S-1/A No. 3
        m, w, end = (9, "nine months", "09-30") if lab == "S-1" else (3, "three months", "03-31")
        for y, e in zip(cols[5:], eps[5:]):
            ys[f"{y} {w}"] = period(day, y, e, months=m, end=f"{y}-{end}")
    assert all(v["eps_diluted"] < 0 for v in ys.values()), lab
    vintages.append({"published": day, "source": sid, "kind": "offering", "fy_label": lab, "periods": ys})

# ── the 10-Ks: five years each from Item 6, the earlier years carried from the latest earlier 10-K ───────────────────────────────────
WANT = {2006: -10.18, 2007: -22.69, 2008: -12.46, 2009: -7.94, 2010: -3.04, 2011: -2.53, 2012: -3.69, 2013: -0.62, 2014: -2.36, 2015: -6.93,
        2016: -4.68, 2017: -11.83, 2018: -5.72, 2019: -4.92}
WANT20 = {2016: -0.94, 2017: -2.37, 2018: -1.14, 2019: -0.98, 2020: 0.64}     # after the five-for-one split
NO_DIV = {fy: ("We have never declared or paid cash dividends on our common" + (" or convertible preferred stock" if fy == 2010 else " stock"))
          for fy in TENK}
no_dividend, K = [], {}
prev = None
for fy, acc in TENK.items():
    p = K[fy] = path(acc, "10-K__*.rows.txt")
    s0 = next(i for i, x in enumerate(lines(p)) if re.search(r"SELECTED CONSOLIDATED FINANCIAL DATA", x, re.I) and
              any(re.match(r"Total revenues \|", y) and y.count("|") == 5 for y in lines(p)[i:i + 40]))
    if fy < 2020:
        eps = row(p, r"Net loss per share of common stock( attributable to common stockholders)?, basic and diluted( \(\d\))?", 5, s0)
        sh = row(p, r"Weighted average shares used in computing net loss per share of common stock, basic and diluted( \(\d\))?", 5, s0)
    else:
        eps, sh = row(p, "Diluted", 5, s0), row(p, "Diluted", 5, s0, nth=1)
    rev = row(p, "Total revenues", 5, s0)
    ys = [fy - i for i in range(5)]
    assert eps == [(WANT20 if fy == 2020 else WANT)[y] for y in ys], (fy, eps)
    k = 1e3 if fy < 2019 else 1
    ku = 1e6 if sh[0] > 1e6 else 1e3 if sh[0] > 2e3 else 1
    sid, day = source(acc, p, f"{name_on(published(acc)[0]).split(',')[0]} FY{fy} 10-K",
                      "Item 6: total revenues, net income (loss) per share and its weighted average shares for five years; Item 5: the dividend "
                      "policy" + ("; Items 1, 1A and 7: the business, its industry and competition; the statements of operations"
                                  if fy >= 2019 else "; the statements of operations"))
    per = {str(y): period(day, y, eps[i], round(rev[i] / k, 3), round(sh[i] / ku, 3)) for i, y in enumerate(ys)}
    carried = {}
    if prev:
        for y, v in prev["periods"].items():
            if y not in per and int(y) > fy - 10:
                per[y] = v
                carried[y] = prev["carried_from"].get(y, prev["source"])
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy}", "periods": dict(sorted(per.items())),
         "carried_from": carried}
    if fy == 2020:
        v["split_note"] = ("2016-2020 after the five-for-one split of 2020-08-31, as this 10-K reports them; the carried years as "
                           "each earlier 10-K printed them before it")
    no_dividend.append({"published": day, "source": sid, "quote": quote(p, NO_DIV[fy])})
    vintages.append(v)
    prev = v
VK = {fy: next(v for v in vintages if v["fy_label"] == f"FY{fy}") for fy in TENK}

# ── the Q4 releases' years (GAAP as printed; the company's non-GAAP figure for the reading that is not the rule) ─────────────────────
NONGAAP = {2010: None, 2011: None, 2012: None, 2013: 0.78, 2014: 0.14, 2015: -2.30, 2016: -2.87, 2017: -8.66, 2018: -1.33, 2019: None}
q4_actuals = []
for fy, acc in Q4REL.items():
    if fy == 2020:
        continue
    p = path(acc, "EX-99.1*.rows.txt" if fy != 2016 else "EX-99*.rows.txt")
    sid, day = source(acc, p, f"{name_on(published(acc)[0]).split(',')[0]} Q4 {fy} release (8-K, exhibit 99.1)",
                      "the statement of operations: the year's net loss per share" + (
                          "; the reconciliation of GAAP to non-GAAP figures" if fy != 2019 else ""))
    if fy < 2019:
        r = [x for x in lines(p) if "|" in x and x.count("|") == 5 and re.search(r"(basic and diluted|^Diluted)", x.split("|")[0]) and
             x.endswith("| " + " | ".join(f"({-WANT[y]:.2f})" for y in (fy, fy - 1)))]
        assert r, fy
        CHECK.setdefault(p, []).append(r[0])
    else:
        quote(p, "Diluted 0.78 0.78 0.56 (5.72) (4.92)")
    ng = NONGAAP[fy]
    if ng is not None:
        r = [x for x in lines(p) if x.count("|") == 5 and re.search(r"[Nn]on-GAAP\)?$", x.split("|")[0].strip()) and "diluted" in x.split("|")[0]]
        assert num(r[0].split("|")[4]) == ng, (fy, r[0])
        CHECK.setdefault(p, []).append(r[0])
    q4_actuals.append({"published": day, "source": sid, "fy": fy, "period": period(day, fy, WANT[fy], eps_non_gaap=ng)})
P13, P14 = (path(Q4REL[y], "EX-99.1*.rows.txt") for y in (2013, 2014))
non_gaap_basis = [
    {"published": q4_actuals[3]["published"], "source": q4_actuals[3]["source"],
     "quote": quote(P13, "On a non-GAAP basis, financial measures exclude non-cash items such as stock-based compensation, the change in fair value "
                         "related to Tesla’s warrant liability, non-cash interest expense related to Tesla’s 1.5% convertible senior notes as well as "
                         "one-time expenses associated with the early repayment of the Department of Energy Loan. Non-GAAP financial measures also "
                         "exclude the impact of lease accounting on Model S related revenues and cost of revenues")}]

# ── the 10-Qs' year-to-date periods ─────────────────────────────────────────────────────────────────────────────────────────────────
interims, QP = [], {}
for acc in TENQ:
    p = path(acc, "10-Q__*.rows.txt")
    m0 = re.search(r"For the quarterly period ended (\w+) (\d+), (\d{4})", " ".join(lines(p)[:60]))
    fy, q = int(m0.group(3)), {"March": 1, "June": 2, "September": 3}[m0.group(1)]
    QP[(fy, q)] = p
    n = 2 if q == 1 else 4
    got = None
    for x in lines(p):
        c = [z.strip() for z in x.split("|")]
        if len(c) == n + 1 and all(is_num(z) for z in c[1:]) and all(re.search(r"\.\d\d\)?$", z) for z in c[1:]) and \
                re.search(r"(basic and diluted|, diluted|^Diluted)", c[0]):
            got = (x, [num(z) for z in c[1:]])
            break
    assert got, (fy, q)
    CHECK.setdefault(p, []).append(got[0])
    sid, day = source(acc, p, f"{name_on(published(acc)[0]).split(',')[0]} Q{q} {fy} 10-Q",
                      "the consolidated statement of operations: total revenues and net income (loss) per share for the quarter and the year to date")
    v = got[1]
    interims.append({"published": day, "source": sid, "fy": fy, "q": q, "months": 3 * q, "quarter_eps_diluted": v[0],
                     "ytd_eps_diluted": v[-2], "prior_ytd_eps_diluted": v[-1]})
assert len(QP) == 35
interims.sort(key=lambda i: i["published"])

# ── the listing, the names, the split ───────────────────────────────────────────────────────────────────────────────────────────────
p8a, pn, ps = (path(OTHER[k][0], OTHER[k][1]) for k in ("8A", "NAME", "SPLIT"))
s8a = source(OTHER["8A"][0], p8a, f"Tesla Motors {OTHER['8A'][2]}", "the registration of the common stock on The Nasdaq Stock Market LLC")
sn = source(OTHER["NAME"][0], pn, f"Tesla {OTHER['NAME'][2]}", "the change of the corporate name to Tesla, Inc.")
ss = source(OTHER["SPLIT"][0], ps, f"Tesla {OTHER['SPLIT'][2]}", "the five-for-one split in the form of a stock dividend: record, distribution and trading dates")
s424, sk10 = vintages[len(OFFERING) - 1], VK[2010]
listings = [
    {"published": s8a[1], "source": s8a[0], "kind": "registration", "issuer": "Tesla Motors, Inc.",
     "quote": quote(p8a, "Common Stock, $0.001 par value per share | The Nasdaq Stock Market LLC")},
    {"published": s424["published"], "source": s424["source"], "kind": "offering", "issuer": "Tesla Motors, Inc.",
     "quote": quote(path(*[(a, f) for a, l, f in OFFERING if l == "424B4"][0]), "Prior to this offering, there has been no public market for the "
                    "common stock. The initial public offering price per share is $17.00.")},
    {"published": sk10["published"], "source": sk10["source"], "kind": "listing", "issuer": "Tesla Motors, Inc.",
     "exchange": "NASDAQ Global Select Market", "symbol": "TSLA", "effective": "2010-06-29",
     "quote": quote(K[2010], "Our common stock has traded on The NASDAQ Global Select Market under the symbol “TSLA” since it began trading on June 29, "
                             "2010. Our initial public offering was priced at $17.00 per share on June 28, 2010.")}]
company_names = [
    {"published": vintages[0]["published"], "source": vintages[0]["source"], "name": "Tesla Motors, Inc."},
    {"published": sn[1], "source": sn[0], "name": "Tesla, Inc.",
     "quote": quote(pn, "Effective February 1, 2017, Tesla Motors, Inc. amended each of its certificate of incorporation and its bylaws solely to reflect "
                        "a change of its corporate name to “Tesla, Inc.”")}]
splits = [{"published": ss[1], "source": ss[0], "effective": "2020-08-31", "ratio": 5, "label": "five-for-one",
           "quote": quote(ps, "Trading will begin on a stock split-adjusted basis on August 31, 2020.")}]

# ── prices printed in the filings: the high and low closing sale price of each quarter (10-Ks FY2010-FY2017), against Yahoo ───────────
from build_acn import load_series  # noqa: E402
raw, chart = load_series("TSLA"), retro_tool.chart("TSLA")
n_px = 0
for fy in range(2010, 2018):
    p = K[fy]
    i0 = next(j for j, x in enumerate(lines(p)) if x.startswith("Our common stock has traded"))
    for i, nm in enumerate(("First", "Second", "Third", "Fourth")):
        if (fy, i) == (2010, 0):
            continue
        r = row(p, rf"{nm} [Qq]uarter( \(from June 29, 2010\))?", None, i0)
        dd = [d for d in raw if d[:4] == str(fy) and (int(d[5:7]) - 1) // 3 == i]
        fx = retro_tool.split_factor(chart, dd[0])
        # the FY2011 and FY2015 tables say 'closing' but print the quarter's highest and lowest trades
        hi, lo = (0, 1) if fy in (2011, 2015) else (2, 2)
        got = (max(raw[d][hi] for d in dd) * fx, min(raw[d][lo] for d in dd) * fx)
        assert abs(got[0] - r[0]) < 0.0101 and abs(got[1] - r[1]) < 0.0101, (fy, nm, r, got)
        n_px += 2
PA = path("0001564590-21-022604", "10-K_A__*.rows.txt")     # the FY2020 10-K/A (Part III only, read for this price; no vintage)
quote(PA, "the closing price of our common stock on December 31, 2020, which was $705.67")
assert abs(raw["2020-12-31"][2] * retro_tool.split_factor(chart, "2020-12-31") - 705.67) < 0.0051
print(f"prices: the 2020-12-31 close and {n_px} quarterly highs and lows printed in the FY2010-FY2017 10-Ks match Yahoo's series with the later splits undone")

# ── the four prints: figures of the images, asserted against the text filings ───────────────────────────────────────────────────────
# (the slide with the financial summary, the one with the operational summary, the one with the statement of operations)
IMG = {
    (2020, 4): dict(slides=("slide-fu5k400vlm5.jpg", "slide-gole44sktvq.jpg", "slide-d5qmwayw1xq.jpg"),
                    rev=(10744, 7384), auto=(9314, 6368), auto_cost=(7070, 4934), credits=(401, 133), energy=(752, 436), services=(678, 580),
                    opex=(1491, 1032), op=(575, 359), pti=(379, 174), tax=(83, 42), eps=(0.24, 0.11), eps_ng=(0.80, 0.41), shares=(1124, 935),
                    deliveries=(180667, 112095), production=(179757, 104891), cash=19384, auto_gm_bp=157, op_margin_bp=49),
    (2021, 1): dict(slides=("slide-rcg33zj23wq.jpg", "slide-av0b3nvpoup.jpg", "slide-5jq1isrlf4x.jpg"),
                    rev=(10389, 5985), auto=(9002, 5132), auto_cost=(6617, 3821), credits=(518, 354), energy=(494, 293), services=(893, 560),
                    opex=(1621, 951), op=(594, 283), pti=(533, 70), tax=(69, 2), eps=(0.39, 0.02), eps_ng=(0.93, 0.23), shares=(1133, 994),
                    deliveries=(184877, 88496), production=(180338, 102672), cash=17141, auto_gm_bp=95, op_margin_bp=99),
    (2021, 2): dict(slides=("slide-hetsshm2iyo.jpg", "slide-ggohwk5usdo.jpg", "slide-15sivdws25b.jpg"),
                    rev=(11958, 6036), auto=(10206, 5179), auto_cost=(7307, 3862), credits=(354, 428), energy=(801, 370), services=(951, 487),
                    opex=(1572, 940), op=(1312, 327), pti=(1293, 150), tax=(115, 21), eps=(1.02, 0.10), eps_ng=(1.45, 0.44), shares=(1119, 1036),
                    deliveries=(201304, 90891), production=(206421, 82272), cash=16229, auto_gm_bp=298, op_margin_bp=555),
    (2021, 3): dict(slides=("slide-ikmdaflaug0.jpg", "slide-eejr1kad5wk.jpg", "slide-o20mmwzedey.jpg"),
                    rev=(13757, 8771), auto=(12057, 7611), auto_cost=(8384, 5506), credits=(279, 397), energy=(806, 579), services=(894, 581),
                    opex=(1656, 1254), op=(2004, 809), pti=(1882, 555), tax=(223, 186), eps=(1.44, 0.27), eps_ng=(1.86, 0.76), shares=(1123, 1105),
                    deliveries=(241391, 139593), production=(237823, 145036), cash=16065, auto_gm_bp=281, op_margin_bp=534)}
# the Q4 2020 update's second financial summary (slide-vqfxajlhp33.jpg) and reconciliation (slide-d5fyzzza2ek.jpg): the years 2016-2020
IMG_YEARS = {"slides": ("slide-vqfxajlhp33.jpg", "slide-d5fyzzza2ek.jpg"),
             "auto": {2016: 6351, 2017: 9642, 2018: 18515, 2019: 20821, 2020: 27236}, "auto_gp": {2016: 1601, 2017: 2209, 2018: 4341, 2019: 4423, 2020: 6977},
             "rev": {2016: 7000, 2017: 11759, 2018: 21461, 2019: 24578, 2020: 31536}, "opex": {2016: 2267, 2017: 3855, 2018: 4430, 2019: 4138, 2020: 4636},
             "op": {2016: -667, 2017: -1632, 2018: -388, 2019: -69, 2020: 1994}, "eps": WANT20, "eps_ng": {2016: -0.47, 2017: -1.80, 2018: -0.27, 2019: 0.03, 2020: 2.24},
             "shares": {2016: 721, 2017: 829, 2018: 853, 2019: 887, 2020: 1083}, "tax": {2020: 292}}
ROWS = {"rev": ("Total revenues", 0), "auto": ("Total automotive revenues", 0), "auto_cost": ("Total automotive cost of revenues", 0),
        "energy": ("Energy generation and storage", 0), "services": ("Services and other", 0), "opex": ("Total operating expenses", 0),
        "op": (r"Income from operations|Income \(loss\) from operations", 0), "pti": (r"Income before income taxes|Income \(loss\) before income taxes", 0),
        "tax": ("Provision for income taxes", 0), "eps": ("Diluted", 0), "shares": ("Diluted", 1)}


def stmt(p):
    """The first line of the consolidated statement of operations (its Revenues heading before a Total automotive revenues row)."""
    return next(i for i, x in enumerate(lines(p)) if x == "Revenues" and any(y.startswith("Total automotive revenue") for y in lines(p)[i:i + 14]))


N9 = QP[(2020, 3)]
f19 = " ".join(lines(path(Q4REL[2019], "EX-99.1*.rows.txt")))
K20, s20 = K[2020], stmt(K[2020])
for (fy, q), im in IMG.items():
    if fy == 2021:
        p, s = QP[(fy, q)], stmt(QP[(fy, q)])
        for k, (lab, nth) in ROWS.items():
            v = row(p, lab, 2 if q == 1 else 4, s, nth)
            assert (v[0], v[1]) == im[k], (fy, q, k, v, im[k])
        assert row(p, "Cash and cash equivalents", None, 0)[0] == im["cash"]
    else:                          # the year (the FY2020 10-K) less the nine months (the Q3 2020 10-Q); Q4 2019 from the Q4 2019 update's text
        s9 = stmt(N9)
        for k, (lab, nth) in ROWS.items():
            if k in ("eps", "shares"):
                continue
            y, n9 = row(K20, lab, 3, s20, nth), row(N9, lab, 4, s9, nth)
            assert y[0] - n9[2] == im[k][0], (k, y, n9)
        assert row(K20, "Cash and cash equivalents", 2)[0] == im["cash"]
        quote(K20, "Total revenues | 5,985 | 6,036 | 8,771 | 10,744")
        for k, t in (("rev", "Total revenues 7,226 6,303 7,384 21,461 24,578"), ("auto", "Total automotive revenue 6,323 5,353 6,368 18,515 20,821"),
                     ("auto_cost", "Total automotive cost of revenues 4,786 4,131 4,934 14,174 16,398"), ("opex", "Total operating expenses 1,029 930 1,032 4,430 4,138"),
                     ("op", "INCOME (LOSS) FROM OPERATIONS 414 261 359 (388) (69)"), ("pti", "INCOME (LOSS) BEFORE INCOME TAXES 232 176 174 (1,005) (665)"),
                     ("tax", "Provision for income taxes 22 26 42 58 110"), ("energy", "Energy generation and storage 372 402 436 1,555 1,531"),
                     ("services", "Services and other 531 548 580 1,391 2,226")):
            assert t in f19 and num(t.split()[-3]) == im[k][1], (k, t)
        assert round(0.56 / 5, 2) == im["eps"][1]
    assert im["auto_gm_bp"] == math.floor(((im["auto"][0] - im["auto_cost"][0]) / im["auto"][0] - (im["auto"][1] - im["auto_cost"][1]) / im["auto"][1]) * 1e4 + 0.5)
    assert im["op_margin_bp"] == math.floor((im["op"][0] / im["rev"][0] - im["op"][1] / im["rev"][1]) * 1e4 + 0.5)
    assert im["auto"][0] + im["energy"][0] + im["services"][0] == im["rev"][0]
D9 = {"y20": 499647, "n20": 318980, "h20": 179387, "q120": 88496, "q121": 184877, "h21": 386181, "n21": 627572}
quote(K20, "In 2020, we produced 509,737 vehicles and delivered 499,647 vehicles.")
quote(N9, "we have produced 329,980 vehicles and delivered 318,980 vehicles through the third quarter")
quote(QP[(2020, 2)], "we produced 184,944 vehicles and delivered 179,387 vehicles")
quote(QP[(2021, 1)], "In 2021, we have produced 180,338 vehicles and delivered 184,877 vehicles through the first quarter.")
quote(QP[(2021, 2)], "In 2021, we have produced 386,759 vehicles and delivered 386,181 vehicles through the second quarter.")
quote(QP[(2021, 3)], "In 2021, we have produced 624,582 vehicles and delivered 627,572 vehicles through the third quarter.")
assert "Record vehicle deliveries of 112,095 in Q4" in f19
DV = {k: im["deliveries"] for k, im in IMG.items()}
assert DV[(2020, 4)] == (D9["y20"] - D9["n20"], 112095) and DV[(2021, 1)] == (D9["q121"], D9["q120"]) and \
    DV[(2021, 2)] == (D9["h21"] - D9["q121"], D9["h20"] - D9["q120"]) and DV[(2021, 3)] == (D9["n21"] - D9["h21"], D9["n20"] - D9["h20"])
PV = {k: im["production"][0] for k, im in IMG.items()}
assert PV == {(2020, 4): 509737 - 329980, (2021, 1): 180338, (2021, 2): 386759 - 180338, (2021, 3): 624582 - 386759}
Y = IMG_YEARS
ky = [2020, 2019, 2018]
for k, lab in (("rev", "Total revenues"), ("auto", "Total automotive revenues"), ("opex", "Total operating expenses"), ("op", r"Income \(loss\) from operations")):
    assert row(K20, lab, 3, s20) == [Y[k][y] for y in ky], k
cst = row(K20, "Total automotive cost of revenues", 3, s20)
assert [Y["auto_gp"][y] for y in ky] == [Y["auto"][y] - c for y, c in zip(ky, cst)]
assert row(K20, "Diluted", 3, s20) == [Y["eps"][y] for y in ky] and row(K20, "Diluted", 3, s20, nth=1) == [Y["shares"][y] for y in ky]
K17 = K[2017]
for k, lab in (("rev", "Total revenues"), ("auto", "Total automotive revenues"), ("opex", "Total operating expenses"), ("op", "Loss from operations")):
    v = row(K17, lab, 3, stmt(K17))
    assert [round(v[0] / 1e3), round(v[1] / 1e3)] == [Y[k][2017], Y[k][2016]] or k == "auto" and abs(v[0] / 1e3 - Y[k][2017]) < 1, (k, v)

pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
mg = lambda x, y: x / y * 100
ASP = {(2020, 4): "declined by 11% YoY as our product mix continued to shift", (2021, 1): "declined by 13% YoY as Model S and Model X deliveries reduced",
       (2021, 2): "declined by 2% YoY as Model S and Model X deliveries were reduced", (2021, 3): "declined by 6% YoY as the Model S and Model X mix reduced"}
CALL = {(2020, 4): "conference call beginning at 3:30 p.m. PT on January 27, 2021", (2021, 1): "conference call beginning at 2:30 p.m. PT on April 26, 2021",
        (2021, 2): "conference call beginning at 2:30 p.m. PT on July 26, 2021", (2021, 3): "conference call beginning at 4:30 p.m. CT on October 20, 2021"}
REVQ = {(2020, 4): "Total revenue grew 46% YoY in Q4.", (2021, 1): "Total revenue grew 74% YoY in Q1.", (2021, 2): "Total revenue grew 98% YoY in Q2.",
        (2021, 3): "Total revenue grew 57% YoY in Q3."}
rev9 = row(N9, "Total revenues", 4, stmt(N9))
prints, REL = [], {}
for (fy, q), im in IMG.items():
    acc = Q4REL[2020] if fy == 2020 else Q21[q]
    p = path(acc, "EX-99*.rows.txt")
    for s in im["slides"]:
        assert len(glob.glob(os.path.join(SP, "eightk", acc, f"GRAPHIC__{s}"))) == 1, (acc, s)
    quarter = f"Q{q} {fy}"
    sid, day = source(acc, p, f"Tesla {quarter}{' and FY2020' if q == 4 else ''} update (8-K, exhibit 99.1)",
                      "the financial summary, the operational summary and the statement of operations (printed as images: slides "
                      + ", ".join(im["slides"] + (IMG_YEARS["slides"] if q == 4 else ())) + "); the text on revenue and prices; the outlook")
    REL[(fy, q)] = (sid, day, p)
    _, rtime = published(acc)
    assert "(after the close)" in rtime
    r = {"rev_m": im["rev"][0], "rev_prior_m": im["rev"][1], "auto_m": im["auto"][0], "auto_prior_m": im["auto"][1],
         "auto_cost_m": im["auto_cost"][0], "auto_cost_prior_m": im["auto_cost"][1], "credits_m": im["credits"][0], "credits_prior_m": im["credits"][1],
         "energy_m": im["energy"][0], "energy_prior_m": im["energy"][1], "services_m": im["services"][0], "services_prior_m": im["services"][1],
         "opex_m": im["opex"][0], "opex_prior_m": im["opex"][1], "op_m": im["op"][0], "op_prior_m": im["op"][1], "pti_m": im["pti"][0],
         "eps_q": im["eps"][0], "eps_q_prior": im["eps"][1], "eps_non_gaap": im["eps_ng"][0], "dil_sh_m": im["shares"][0],
         "deliveries": im["deliveries"][0], "deliveries_prior": im["deliveries"][1], "production": im["production"][0], "cash_m": im["cash"]}
    agm = lambda k: mg(im["auto"][k] - im["auto_cost"][k], im["auto"][k])
    om = lambda k: mg(im["op"][k], im["rev"][k])
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": rtime + "; '" + quote(p, CALL[(fy, q)]) + "'", "raw": r,
          "sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
          "deliveries_pct": pct(r["deliveries_prior"], r["deliveries"]),
          "auto_gm": round(agm(0), 2), "auto_gm_bp": round((agm(0) - agm(1)) * 100, 1),
          "opex_gap_pp": round(round((r["opex_m"] / r["opex_prior_m"] - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
          "op_margin": round(om(0), 2), "op_margin_bp": round((om(0) - om(1)) * 100, 1),
          "asp_quote": quote(p, ASP[(fy, q)]), "revenue_quote": quote(p, REVQ[(fy, q)]),
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} update"}
    if q == 4:
        qi = next(i for i in interims if (i["fy"], i["q"]) == (2020, 3))
        pr["prior_quarter"] = {"quarter": "Q3 2020", "source": qi["source"], "sales_pct": pct(rev9[1], rev9[0])}
        grp = [("Automotive", Y["auto"][2020], Y["auto"][2019]), ("Energy generation and storage", 293 + 370 + 579 + 752, 1531),
               ("Services and other", 560 + 487 + 581 + 678, 2226)]
        assert sum(g[1] for g in grp) == Y["rev"][2020] and sum(g[2] for g in grp) == Y["rev"][2019]
        assert row(K20, "Energy generation and storage", 3, s20)[:2] == [1994, 1531] and row(K20, "Services and other", 3, s20)[:2] == [2306, 2226]
        pti = 1154
        assert sum((70, 150, 555, 379)) == pti == row(K20, r"Income \(loss\) before income taxes", 3, s20)[0]
        assert row(K20, "Provision for income taxes", 3, s20)[0] == Y["tax"][2020] == 2 + 21 + 186 + 83
        pr["fy_actual"] = {
            "fy": 2020, "eps_gaap": Y["eps"][2020], "eps_non_gaap": Y["eps_ng"][2020], "revenue_m": Y["rev"][2020], "revenue_prior_m": Y["rev"][2019],
            "op_m": Y["op"][2020], "op_prior_m": Y["op"][2019], "pretax_m": pti, "tax_m": Y["tax"][2020], "diluted_shares_m": Y["shares"][2020],
            "groups_m": [list(g) for g in grp],
            "one_off_test": {"fy": 2020, "pretax_m": pti, "listed_charges_m": 0.0, "listed_benefits_m": 0.0, "loss": False, "distorted": False, "kept": True,
                             "note": "the update lists no one-off item of 2020 (restructuring and other is nil in every quarter); its non-GAAP figure removes "
                                     "stock-based compensation alone, a recurring cost, so the year is GAAP"}}
        q4_actuals.append({"published": day, "source": sid, "fy": 2020,
                           "period": period(day, 2020, Y["eps"][2020], Y["rev"][2020], Y["shares"][2020], eps_non_gaap=Y["eps_ng"][2020])})
    prints.append(pr)

# ── the vintages' model fields: FY2019 (its words only: no year with a P/E) and FY2020 ───────────────────────────────────────────────
WORDS = {
    2019: dict(industry="We operate in the automotive industry, which is generally susceptible to cyclicality and volatility.",
               business="We design, develop, manufacture, sell and lease high-performance fully electric vehicles and energy generation and storage systems, "
                        "and offer services related to our products.",
               ev_demand="Our future growth and success is dependent upon consumers’ willingness to adopt electric vehicles and specifically our vehicles.",
               ev_rivals="many established and new automobile manufacturers have entered or have announced plans to enter the alternative fuel vehicle market"),
    2020: dict(industry="we operate in a cyclical industry that is sensitive to trade, environmental and political uncertainty",
               business="We design, develop, manufacture, sell and lease high-performance fully electric vehicles and energy generation and storage systems, "
                        "and offer services related to our sustainable energy products.",
               ev_demand="Our future growth and success are dependent upon consumers’ demand for electric vehicles and specifically our vehicles",
               ev_rivals="many established and new automobile manufacturers have entered or have announced plans to enter the market for electric and other "
                         "alternative fuel vehicles",
               crypto="we invested an aggregate $1.50 billion in bitcoin under this policy and may acquire and hold digital assets from time to time or long-term")}
for fy in (2019, 2020):
    v, p = VK[fy], K[fy]
    T = " ".join(lines(p)).lower()
    for w in ("our business is cyclical", "our business is highly cyclical", "e-commerce", "glp-1"):
        assert w not in T, (fy, w, "needs its reading first")
    assert ("bitcoin" in T) == (fy == 2020)
    v["words"] = {k: quote(p, x) for k, x in WORDS[fy].items()}
    v["no_dividend_quote"] = quote(p, NO_DIV[fy])
VK[2019].update(eps_normalized={}, revenue_usd_b={}, diluted_shares_m={},
                normalization="no year with a P/E: 2010-2019 are losses per share")
rv, ga = (row(K20, lab, 3, s20) for lab in ("Total revenues", "Total automotive revenues"))
opv, ptv, txv = (row(K20, lab, 3, s20) for lab in (r"Income \(loss\) from operations", r"Income \(loss\) before income taxes", "Provision for income taxes"))
VK[2020].update(
    eps_normalized={"2020": 0.64}, revenue_usd_b={"2020": 31.536}, diluted_shares_m={"2020": 1083.0},
    prev_fy_op_margin=round(opv[0] / rv[0] * 100, 2), prev_fy_sales_growth=pct(rv[1], rv[0]), check_pretax_margin=round(ptv[0] / rv[0] * 100, 2),
    tax_rate=round(txv[0] / ptv[0], 4),
    groups=[["Automotive", 27.236, pct(20821, 27236)], ["Energy generation and storage", 1.994, pct(1531, 1994)], ["Services and other", 2.306, pct(2226, 2306)]],
    groups_basis="FY2020 revenues (the 10-K's statement of operations)",
    normalization="GAAP diluted EPS of FY2020, the first year with income; 2010-2019 are losses per share, before the history (a loss has no P/E)")
assert (rv[0], ga[0]) == (31536, 27236)
VK[2020]["history_start_note"] = ("the history and the P/E window start with FY2020, the first year with income: the years to FY2019 are losses, so FY2019 "
                                  "takes the years before it (the MU, NEM and MRNA rule)")

# ── the outlook statements: none gives revenue, EPS or a margin in numbers ───────────────────────────────────────────────────────────
MULTI = "Over a multi-year horizon, we expect to achieve 50% average annual growth in vehicle deliveries."
FASTER = " In some years we may grow faster, which we expect to be the case in 2021."
OPM = "We expect our operating margin will continue to grow over time, continuing to reach industry-leading levels with capacity expansion and localization plans underway."
guides = []


def guide(where, q_, about, why):
    sid, day, p = where
    guides.append({"published": day, "source": sid, "fy": 2021, "quote": quote(p, q_), "field": False, "about": about, "why": why})


for k, w in REL.items():
    guide(w, MULTI + (FASTER if k != (2021, 3) else ""), "deliveries",
          "an average over years not named" + (", and 'faster' in 2021 is a one-sided bound" if k != (2021, 3) else "")
          + ", in vehicles and not in revenue: no field")
    guide(w, OPM, "margin", "words only: no field")
w20 = (VK[2020]["source"], VK[2020]["published"], K20)
CAPEX = "we currently expect our capital expenditures to be $4.50 to $6.00 billion in 2021 and in each of the next two fiscal years"
guide(w20, CAPEX, "capex", "capital spending is a component: display only")
qw = lambda q: (SID[next(a for a in TENQ if path(a, "10-Q__*.rows.txt") == QP[(2021, q)])],
                next(i["published"] for i in interims if (i["fy"], i["q"]) == (2021, q)), QP[(2021, q)])
guide(qw(3), "we currently expect our capital expenditures to support our projects globally to exceed $6 billion in 2021 and be between $5 to $7 billion in each of "
      "the next two fiscal years", "capex", "capital spending is a component: display only")
guides.sort(key=lambda g: (g["published"], g["source"]))

# ── the quarterly production and delivery releases (published days after each quarter, before its update) ─────────────────────────────
deliveries = []
for (fy, q), acc in DELIV.items():
    p = path(acc, "EX-99*.rows.txt")
    sid, day = source(acc, p, f"Tesla Q{q} {fy} vehicle production and deliveries (8-K, exhibit 99.1)", "the quarter's production and deliveries, a count before the update's")
    v = row(p, "Total", None)[:2] if False else [num(c) for c in next(x for x in lines(p) if x.startswith("Total |")).split(" | ")[1:3]]
    CHECK.setdefault(p, []).append(next(x for x in lines(p) if x.startswith("Total |")))
    deliveries.append({"published": day, "source": sid, "quarter": f"Q{q} {fy}", "fy": fy, "q": q, "production": int(v[0]), "deliveries": int(v[1]),
                       "quote": quote(p, "Our delivery count should be viewed as slightly conservative"),
                       "note": "the company's early count of the quarter ('Final numbers could vary by up to 0.5% or more')"})
    quote(p, "Final numbers could vary by up to 0.5% or more")

# ── rule T: 2011-2020, each change within the latest filing public on 2021-01-29 that tabulates both years ───────────────────────────
PAIRS = {}   # year: (source, current, prior) with revenue, automotive revenue, automotive cost of revenues, operating expenses, operating result ($M)
for y, kfy in ((2011, 2012), (2012, 2013), (2013, 2014), (2014, 2015), (2015, 2016), (2016, 2017)):
    p = K[kfy]
    s = next(i for i, x in enumerate(lines(p)) if x == "Revenues" and any(re.match(r"Total revenues \|", z) and z.count("|") == 3 for z in lines(p)[i:i + 14])
             and any(re.match(r"Total operating expenses \|", z) and z.count("|") == 3 for z in lines(p)[i:i + 32]))
    a_lab = "Automotive sales" if kfy <= 2014 else "Automotive" if kfy == 2015 else "Total automotive revenues?"
    c_lab = a_lab if kfy <= 2015 else "Total automotive cost of revenues"
    got = [row(p, lab, 3, s, nth) for lab, nth in (("Total revenues", 0), (a_lab, 0), (c_lab, 1 if kfy <= 2015 else 0),
                                                   ("Total operating expenses", 0), ("Loss from operations", 0))]
    j = kfy - y
    PAIRS[y] = (VK[kfy]["source"], *({k: round(g[i] / 1e3, 3) for k, g in zip(("revenue_m", "auto_m", "auto_cost_m", "opex_m", "op_m"), got)} for i in (j, j + 1)))
for y in range(2017, 2021):
    PAIRS[y] = (SID[Q4REL[2020]], *({"revenue_m": Y["rev"][z], "auto_m": Y["auto"][z], "auto_cost_m": Y["auto"][z] - Y["auto_gp"][z], "opex_m": Y["opex"][z],
                                     "op_m": Y["op"][z]} for z in (y, y - 1)))
P15, P16 = (path(OTHER[k][0], OTHER[k][1]) for k in ("D15", "D16"))
s15 = source(OTHER["D15"][0], P15, f"Tesla Motors {OTHER['D15'][2]}", "the year's deliveries")
s16 = source(OTHER["D16"][0], P16, f"Tesla Motors {OTHER['D16'][2]}", "the year's deliveries")
quote(K[2014], "Deliveries of Model S vehicles were 31,655 in 2014, 22,477 in 2013, and 2,636 in 2012")
quote(P15, "TOTAL 2015 DELIVERIES WERE 50,580")
quote(P16, "total 2016 deliveries were approximately 76,230")
quote(K17, "we delivered 101,420 Model S and Model X vehicles and 1,764 Model 3 vehicles in 2017")
quote(K[2018], "delivered 245,506 vehicles")
quote(K[2019], "we achieved annual vehicle delivery and production records of 367,656 and 365,232 total vehicles, respectively")
UNITS = {2012: (VK[2014]["source"], 2636), 2013: (VK[2014]["source"], 22477), 2014: (VK[2014]["source"], 31655), 2015: (s15[0], 50580), 2016: (s16[0], 76230),
         2017: (VK[2017]["source"], 101420 + 1764), 2018: (VK[2018]["source"], 245506), 2019: (VK[2019]["source"], 367656),
         2020: (SID[Q4REL[2020]], 88496 + 90891 + 139593 + 180667)}
RT = {"deliveries": (1, False, "total vehicle deliveries growth"), "auto_gm": (10, False, "the change in the automotive gross margin (regulatory credits in), in basis points"),
      "revenue": (1, False, "total revenue growth"),
      "opex_gap": (1, True, "total operating expense growth less total revenue growth, in points (lower is better)"),
      "op_margin": (10, False, "the change in the operating margin, in basis points")}
vals = {k: {} for k in RT}
g_ = lambda a, b: round((b / a - 1) * 100, 2)
for y, (_, c, p0) in sorted(PAIRS.items()):
    vals["revenue"][str(y)] = g_(p0["revenue_m"], c["revenue_m"])
    vals["auto_gm"][str(y)] = round(((c["auto_m"] - c["auto_cost_m"]) / c["auto_m"] - (p0["auto_m"] - p0["auto_cost_m"]) / p0["auto_m"]) * 1e4, 1)
    vals["opex_gap"][str(y)] = round(g_(p0["opex_m"], c["opex_m"]) - g_(p0["revenue_m"], c["revenue_m"]), 2)
    vals["op_margin"][str(y)] = round((c["op_m"] / c["revenue_m"] - p0["op_m"] / p0["revenue_m"]) * 1e4, 1)
for y in range(2013, 2021):
    vals["deliveries"][str(y)] = g_(UNITS[y - 1][1], UNITS[y][1])


def thresholds(v, unit, lower):
    v = sorted(v.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


rule_t = {k: {"unit": u, "lower_is_better": low, "what": w, "values": vals[k], "thresholds": thresholds(vals[k], u, low)} for k, (u, low, w) in RT.items()}

# ── assemble ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
facts = {
    "_doc": ("Point-in-time fact sheet for TSLA (Tesla Motors, Inc., from 2017-02-01 Tesla, Inc., CIK 1318605), generated by retro/generators/tsla/gen_tsla.py "
             "from the filings; every value is tied to a source and becomes visible only on or after its 'published' date (EDGAR's acceptance time in ET: "
             "accepted at or after 16:00, or on a day without trading, the next trading day). The history vintages, Q4 releases' years and interims decide "
             "whether a date can be built under method r2 (retro/README.md, \"TSLA\"); the prints, guides, deliveries and the FY2019 and FY2020 vintages' "
             "words feed the models."),
    "ticker": "TSLA", "company": "Tesla, Inc.",
    "price_basis": ("Yahoo's TSLA series is the common stock of Tesla Motors, Inc., later Tesla, Inc. (Nasdaq Global Select Market: TSLA) from its first point, "
                    "2010-06-29, the first trading day the FY2010 10-K states. Yahoo's closes are adjusted for every split it books: retro_tool.split_factor undoes "
                    "those after a date, so each close is the price as traded. No cash dividend. No share traded publicly before the first point."),
    "series_start": "2010-06-29", "sources": {}, "history_vintages": sorted(vintages, key=lambda v: v["published"]),
    "q4_actuals": q4_actuals, "interims": interims, "listings": listings, "company_names": company_names, "splits": splits, "no_dividend": no_dividend,
    "dividends": [], "events": [], "non_gaap_basis": non_gaap_basis, "prints": prints, "guides": guides, "deliveries": deliveries, "rule_t": rule_t,
    "rule_t_years": {"pairs": {str(y): {"source": s, "current": c, "prior": p0} for y, (s, c, p0) in sorted(PAIRS.items())},
                     "deliveries": {str(y): {"source": s, "units": u} for y, (s, u) in sorted(UNITS.items())},
                     "note": ("2011-2020 changes, each within the latest filing public on 2021-01-29 that tabulates both years (the FY2012-FY2017 10-Ks' statements of "
                              "operations, the Q4 2020 update's five-year summary), so every change is on one definition; deliveries from the first full year after "
                              "Model S deliveries began in June 2012, each year from the filing that states it (no unit count is derived from cumulative figures)")}}
for a in sorted(_accs, key=lambda a: int(SID[a][2:])):
    assert SID[a] in SOURCES, a
    facts["sources"][SID[a]] = SOURCES[SID[a]]
v0 = facts["history_vintages"]
for v in v0:       # every vintage carries the model's fields (empty where it has no year with a P/E), the shape retro/tools/firewall.py reads
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v.setdefault(k, {})
assert [v["published"] for v in v0] == sorted(v["published"] for v in v0)
with open(A.sheet, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_tsla.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{A.sheet}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(q4_actuals)} Q4 years, {len(interims)} interims, {len(prints)} prints, {len(guides)} "
      f"outlook statements, {len(deliveries)} delivery releases; rule T " + ", ".join(f"{k} {tuple(v['thresholds'].values())}" for k, v in rule_t.items())
      + f"; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
