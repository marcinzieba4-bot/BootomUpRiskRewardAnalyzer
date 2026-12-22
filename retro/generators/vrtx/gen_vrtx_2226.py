#!/usr/bin/env python3
"""Extend retro/facts/VRTX.json with 2022-2026 (retro/README.md, "VRTX 2022-2026"), from Vertex Pharmaceuticals Incorporated's own filings.

Reads the sheet gen_vrtx_1421.py wrote, asserts every earlier fact unchanged and only appends, from the filings accepted to 2026-12-18:
  - the FY2021-FY2025 10-K vintages (in millions; three years of the statement of income each, the older years carried from the earlier
    vintages: Item 6 is gone), with each 10-K's own words on artificial intelligence, GLP-1 drugs and obesity (none, or its own use);
  - the Q4 2021-Q4 2025 releases' years and the one-off tests of 2021, 2022, 2023 and 2025; 2024 is a loss, which needs no test;
  - the releases of Q4 2021 to Q3 2026 as prints; the fiscal-year guides (product revenue to 2024, total revenue from 2025);
  - the capital events (text only) and the credit agreements that ended. Rule T stays as set by gen_vrtx_1421.py.

    edgar.py fetch 875320 <dir> --from 2022-01-01 --to 2026-12-22 --forms 10-K 8-K 8-K/A 10-Q
    python3 -I retro/generators/vrtx/gen_vrtx_2226.py --filings <dir> [--sheet retro/facts/VRTX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vrtx_2226.json
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "VRTX.json"))
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT, CIK, ISSUER = "2026-12-18", 875320, "Vertex Pharmaceuticals Incorporated"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "")
    if c in ("--", "—", "-"):
        return 0.0
    return -float(c.strip("()")) if c.startswith("(") else float(c)


NOTE = re.compile(r"\s*(?:\((?:Note \d+|\d+)\)|\*)")       # footnote marks after a label


def row(p, labels, start, cols, span=None, missing=False):
    """The first row from line `start` (within `span` lines) whose first cell, its footnote marks apart, is one of `labels` or matches the
    pattern, as `cols` numbers; `missing` allows None where the statement has no such line."""
    for x in lines(p)[start:None if span is None else start + span]:
        cells = [c.strip() for c in x.split("|")]
        lab = NOTE.sub("", cells[0]).rstrip(":").strip()
        if (labels.fullmatch(lab) if isinstance(labels, re.Pattern) else lab in labels) and len(cells) > 1:
            try:
                vals = [num(c) for c in cells[1:] if c]
            except ValueError:
                continue
            if len(vals) != cols:
                continue
            CHECK.setdefault(p, []).append(x)
            return vals
    if missing:
        return None
    raise AssertionError((p, labels, start))


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert day <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
EARLIER = json.loads(json.dumps(facts))
SOURCES = facts["sources"]
_first = max(int(k[3:]) for k in SOURCES) + 1
assert "_doc_1421" in facts and "_doc_2226" not in facts, "start from the sheet gen_vrtx_1421.py writes (git show the 2014-2021 commit, or regenerate it)"
_n = [_first]


def source(acc, p, title, supports):
    sid = f"VRT{_n[0]}"
    _n[0] += 1
    day, filed = published(acc)
    u = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '.htm')}"
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": u, "supports": supports}
    return sid, day


def period(y, rev, ni, eps, sh, src):
    return {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev, "net_income_m": ni,
            "eps_diluted": eps, "diluted_shares_m": sh, "source": src}


R3 = lambda x: round(x, 3)
PROD, REV = ("Product revenues, net",), ("Total revenues",)
RD, AIP = ("Research and development expenses",), ("Acquired in-process research and development expenses",)
SGA = ("Selling, general and administrative expenses",)
PTI = re.compile(r"\(?(Loss|Income)\)?( \(loss\)| income)? before (provision for|\(?benefit)[^|]*income taxes")
NI = ("Net income", "Net (loss) income", "Net income (loss)")


def statement(p, hdr, nc):
    """A statement of income in millions: its column header, then every row the sheet needs. R&D is research and development plus acquired
    in-process research and development: one line to the Q1 2022 release and the FY2021 10-K, two from the Q2 2022 release on. Where the
    statement has no total (Q1 2023 to the FY2024 10-K, no other revenues), product revenues are total revenues."""
    L = lines(p)
    s = next(i for i, x in enumerate(L) if x == hdr and any(y.startswith("Product revenues, net |") for y in L[i:i + 4])
             and any(y.startswith("Research and development expenses") for y in L[i:i + 12]))
    CHECK.setdefault(p, []).append(hdr)
    prod, tot = row(p, PROD, s, nc, 4), row(p, REV, s, nc, 6, True)
    oth = row(p, ("Other revenues",), s, nc, 6, True)
    rev = tot or prod
    assert all(abs(a - b - (oth[i] if oth else 0)) < 0.051 for i, (a, b) in enumerate(zip(rev, prod))), (p, "revenue lines")
    rd, aip = row(p, RD, s, nc, 16), row(p, AIP, s, nc, 16, True)
    ni_at = next(i for i, x in enumerate(L) if i > s and x.split(" | ")[0] in NI and x.count("|") == nc)
    sh_at = next(i for i, x in enumerate(L) if i > ni_at and x.startswith("Shares used in per share calculations"))
    out = dict(rev=rev, prod=prod, rd=[R3(a + b) for a, b in zip(rd, aip or [0] * nc)], aip=aip, sga=row(p, SGA, s, nc, 16),
               pti=row(p, PTI, s, nc, 26), ni=row(p, NI, ni_at, nc, 1), eps=row(p, ("Diluted",), ni_at, nc, 8), sh=row(p, ("Diluted",), sh_at, nc, 5))
    tax = row(p, re.compile(r"Provision for[^|]*income taxes"), s, nc, 28)
    for i in range(nc):
        assert abs(out["pti"][i] - tax[i] - out["ni"][i]) < 0.11, (p, i, "income before taxes less taxes is not net income")
        assert abs(out["ni"][i] / out["sh"][i] - out["eps"][i]) < 0.015, (p, i, out)
    return out


# ── the releases' statements of income, in millions ──────────────────────────────────────────────────────────────────────────
REL = [(2021, 4, "0000875320-22-000003"), (2022, 1, "0000875320-22-000011"), (2022, 2, "0000875320-22-000026"), (2022, 3, "0000875320-22-000036"),
       (2022, 4, "0000875320-23-000004"), (2023, 1, "0000875320-23-000010"), (2023, 2, "0000875320-23-000019"), (2023, 3, "0000875320-23-000029"),
       (2023, 4, "0000875320-24-000012"), (2024, 1, "0000875320-24-000137"), (2024, 2, "0000875320-24-000193"), (2024, 3, "0000875320-24-000221"),
       (2024, 4, "0000875320-25-000029"), (2025, 1, "0000875320-25-000171"), (2025, 2, "0000875320-25-000213"), (2025, 3, "0000875320-25-000230"),
       (2025, 4, "0000875320-26-000034"), (2026, 1, "0000875320-26-000171"), (2026, 2, "0000875320-26-000256"), (2026, 3, "0000875320-26-000287")]
ST, RSRC = {}, {}
for fy, q, acc in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    nc = 2 if q == 1 else 4
    s = ST[fy, q] = statement(p, " | ".join([str(fy), str(fy - 1)] * (nc // 2)), nc)
    sid, day = source(acc, p, f"Vertex Q{q} {fy} release (8-K, exhibit 99.1)", "the consolidated statement of income for the quarter"
                      + ("" if q == 1 else " and the year" if q == 4 else " and the year to date") + " and the year-ago columns"
                      + ("; the reconciliation of GAAP to non-GAAP net income for the year" if q == 4 else "")
                      + "; the cash position; the financial guidance")
    RSRC[fy, q] = (sid, day, p)
# the year-ago columns are last year's own releases, the quarters add up to the years, R&D and in-process R&D together throughout
OLD = {(x["fy"], x["q"]): x["raw"] for x in EARLIER["prints"]}
for (fy, q), s in ST.items():
    for key, k in (("rev", "rev_m"), ("prod", "ps_m"), ("rd", "rd_m"), ("sga", "sga_m"), ("pti", "pti_m"), ("eps", "eps_q")):
        was = OLD[fy - 1, q][k] if (fy - 1, q) in OLD else ST[fy - 1, q][key][0]
        assert abs(was - s[key][1]) < 0.11, ((fy, q), key, was, s[key][1])
    if q == 4 and fy >= 2022:
        for key in ("rev", "prod", "rd", "sga", "pti", "ni"):
            assert abs(sum(ST[fy, k][key][0] for k in (1, 2, 3, 4)) - s[key][2]) < 0.21, (fy, key)
assert [ST[y, 4]["eps"][2] for y in range(2021, 2026)] == [9.01, 12.82, 13.89, -2.08, 15.32]

q4_actuals = []
for fy in range(2021, 2026):
    s, (sid, day, _) = ST[fy, 4], RSRC[fy, 4]
    q4_actuals.append({"published": day, "source": sid, "fy": fy, "period": period(fy, s["rev"][2], s["ni"][2], s["eps"][2], s["sh"][2], sid),
                       "quarter_eps_diluted": s["eps"][0], "prior_quarter_eps_diluted": s["eps"][1]})

# ── the 10-K vintages (three years each; the older years of the ten from the latest earlier vintage) ───────────────────────────────
TENK = [(2021, "0000875320-22-000007"), (2022, "0000875320-23-000007"), (2023, "0000875320-24-000062"), (2024, "0000875320-25-000053"),
        (2025, "0000875320-26-000056")]
LISTED = "Our common stock is traded on The Nasdaq Global Select Market under the symbol “VRTX.”"
NODIV = {fy: "We have never paid any cash dividends on our common stock, and we do not anticipate paying any in the foreseeable future."
         for fy in range(2022, 2026)}
NODIV[2021] = ("The estimate for annual dividends is $0.00 because we have not historically paid, and do not intend for the foreseeable future to pay, "
               "a dividend.")
# each 10-K's own words where a live theme's name appears (None: the words are not in it, asserted below)
OWN_USE = ("Similar risks relating to inappropriate disclosure of sensitive information or inaccurate information appearing in the public domain may "
           "also apply from our employees engaging with and use of new artificial intelligence tools, such as ChatGPT.")
AI = {2021: None, 2022: None, 2023: OWN_USE, 2024: OWN_USE,
      2025: "we face certain risks as we seek to leverage artificial intelligence to optimize productivity and efficiency in"}
AI_N = {2021: 0, 2022: 0, 2023: 2, 2024: 2, 2025: 6}      # lines naming it, every one read
known = {}
for v in facts["history_vintages"]:
    known.update(v["periods"])
vintages, KSRC, K3 = [], {}, {}
listings, no_dividend = [], []
for fy, acc in TENK:
    p = path(acc, "10-K__*.rows.txt")
    s = statement(p, f"{fy} | {fy - 1} | {fy - 2}", 3)
    sid, day = source(acc, p, f"Vertex FY{fy} 10-K", "the consolidated statements of income of three years: revenues, net income or loss, its diluted "
                      "per-share figure and shares; Item 5 (the listing); the dividend policy; the words on artificial intelligence")
    KSRC[fy] = (sid, day, p)
    K3[fy] = {fy - k: {key: s[key][k] for key in ("rev", "prod", "ni", "eps", "sh", "pti")} for k in range(3)}
    for k, (y, m) in enumerate(K3[fy].items()):
        o = known.get(str(y))                                          # no year is restated (millions round)
        assert o is None or (o["eps_diluted"] == m["eps"] and abs(o["revenue_m"] - m["rev"]) < 0.11 and abs(o["net_income_m"] - m["ni"]) < 0.11), (fy, y)
        known[str(y)] = period(y, m["rev"], m["ni"], m["eps"], m["sh"], sid)
    assert K3[fy][fy] == {key: ST[fy, 4][key][2] for key in ("rev", "prod", "ni", "eps", "sh", "pti")}, (fy, "the 10-K and the Q4 release differ")
    periods = {str(y): dict(known[str(y)]) for y in range(fy - 9, fy + 1)}
    vintages.append({"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy}", "periods": periods,
                     "carried_from": {y: q["source"] for y, q in periods.items() if q["source"] != sid},
                     "eps_basis": "GAAP net income or loss per diluted share, as each 10-K prints it (to FY2017 on continuing operations)"})
    listings.append({"published": day, "source": sid, "quote": quote(p, LISTED)})
    no_dividend.append({"published": day, "source": sid, "quote": quote(p, NODIV[fy])})
    low = [x.lower() for x in lines(p)]
    for w in ("cyclical", "seasonality", "cryptocurrenc", "electric vehicle", "e-commerce", "streaming", "offshoring", "glp-1", "obesity", "generative ai"):
        assert not any(w in x for x in low), (fy, w, "a durability or theme word needs its reading first")
    assert sum("artificial intelligence" in x for x in low) == AI_N[fy], fy
    vintages[-1]["theme_words"] = {"GENAI": quote(p, AI[fy]) if AI[fy] else None, "GLP1": None}

# ── the one-off tests (every listed line summed, recurring lines left out: the encoding of 2011 to 2020) ────────────────────────────
ln = lambda key, label, v, rec: {"key": key, "label": label, "adjustment_m": v, "recurring": rec}
SBC = ("stock_compensation", "Stock-based compensation expense", True)
AMORT = ("amortization", "Intangible asset amortization expense", True)
RECON = {
    2021: [SBC, ("investments", "Increase in fair value of strategic investments", False),
           ("contingent", "(Decrease) increase in fair value of contingent consideration", False),
           ("collaborations", "Collaborative revenues and expenses", False), ("acquisitions", "Acquisition-related costs", False)],
    2022: [SBC, ("investments", "Decrease (increase) in fair value of strategic investments", False),
           ("contingent", "Increase (decrease) in fair value of contingent consideration", False),
           ("impairment", "Intangible asset impairment charge", False), ("acquisitions", "Acquisition-related costs", False)],
    2023: [SBC, AMORT, ("investments", "Decrease in fair value of strategic investments", False),
           ("contingent", "Decrease (increase) in fair value of contingent consideration", False),
           ("impairment", "Intangible asset impairment charge", False), ("acquisitions", "Acquisition-related costs", False)],
    2024: [SBC, AMORT, ("investments", "Decrease in fair value of strategic investments", False),
           ("contingent", "Decrease in fair value of contingent consideration", False), ("acquisitions", "Acquisition-related costs", False)],
    2025: [SBC, ("impairment", "Intangible asset impairment charge", False), AMORT,
           ("investments", "(Increase) decrease in fair value of strategic investments", False),
           ("contingent", "Increase (decrease) in fair value of contingent consideration", False), ("acquisitions", "Acquisition-related costs", False)]}
NG = {2021: 13.02, 2022: 14.88, 2023: 15.23, 2024: 0.42, 2025: 18.4}
TNOTE = {
    2021: "The collaborative line is the upfront and milestone payments of the year's collaborations, counted whole.",
    2022: "From this release the company no longer removes acquired in-process research and development.",
    2023: "Intangible asset amortization is left out as recurring, like stock-based compensation.",
    2025: "The impairment is the VX-264 program's intangible asset. Intangible asset amortization is left out as recurring."}
tests, LOSS = [], {}
for fy, L in RECON.items():
    sid, day, p = RSRC[fy, 4]
    s = next(i for i, x in enumerate(lines(p)) if x.split(" | ")[0] in ("GAAP net income", "GAAP net income (loss)") and x.count("|") == 4
             and lines(p)[i + 1].startswith("Stock-based compensation expense"))
    vals = [ln(key, lab, row(p, (lab,), s, 4, 14)[2], rec) for key, lab, rec in L]
    vals.append(ln("tax", "Tax adjustments", row(p, ("Tax adjustments",), s, 4, 14)[2], False))
    g, ng = row(p, ("GAAP net income", "GAAP net income (loss)"), s, 4, 1)[2], row(p, ("Non-GAAP net income",), s, 4, 14)[2]
    assert g == ST[fy, 4]["ni"][2] and abs(g + sum(v["adjustment_m"] for v in vals) - ng) < 0.21, (fy, "the listed lines do not add up to non-GAAP net income")
    e = row(p, ("Non-GAAP",), s, 4, 20)[2]
    assert NG[fy] == e, (fy, e)
    sh = ST[fy, 4]["sh"][2]
    one = R3(sum(x["adjustment_m"] for x in vals if not x["recurring"]))
    if g < 0:                                           # a loss needs no test (the loss rule); its lines stay out of the tests
        LOSS[fy] = (e, one)
        continue
    without = R3(g + one)
    tests.append({"published": day, "source": sid, "fy": fy, "income_m": g, "eps_diluted": ST[fy, 4]["eps"][2], "lines": vals, "one_off_adjustment_m": one,
                  "income_without_m": without, "eps_without": round(without / sh, 2), "diluted_shares_m": sh,
                  "distorted": (one > g) if one >= 0 else (-one > without), "figure_without_published": None,
                  "note": f"Stock-based compensation is left out; every other one-off line is counted, the tax line whole. {TNOTE[fy]} The company's ${e:.2f} "
                          "also removes stock-based compensation, so it is not a figure excluding only one-offs.", "company_non_gaap_eps": e})
assert [(t["fy"], t["distorted"]) for t in tests] == [(2021, False), (2022, False), (2023, False), (2025, False)], tests
assert set(LOSS) == {2024}
TESTS = {t["fy"]: t for t in EARLIER["one_off_tests"] + tests}
AIP24 = ST[2024, 4]["aip"][2]
quote(RSRC[2024, 4][2], "Acquired in-process research and development expenses | 87.5 | 17.8 | 4,628.4 | 527.1")


def loss_note(src):
    return (f"a loss: GAAP $(2.08) diluted ({src}), after ${AIP24:,.1f}M of acquired in-process research and development, most of it Alpine Immune Sciences; "
            f"the company's non-GAAP ${LOSS[2024][0]:.2f} keeps that charge and removes stock-based compensation, and no filing publishes a figure "
            "excluding only the one-offs")


# ── the model fields: the history from FY2017 (FY2018 distorted, FY2024 a loss: gaps) ───────────────────────────────────────────────
def groups(rev, prod, rev0, prod0):
    out = [["Product revenues, net", R3(prod / 1e3), round((prod / prod0 - 1) * 100, 1)]]
    o, o0 = R3(rev - prod), R3(rev0 - prod0)
    if o:
        out.append(["Other revenues", R3(o / 1e3), round((o / o0 - 1) * 100, 1) if o0 else None])
    return out


GW = lambda rev, prod: "product, and other, revenues" if R3(rev - prod) else "product revenues, its only line"
base = max((v for v in EARLIER["history_vintages"]), key=lambda v: v["published"])
assert base["fy_label"] == "FY2020"
roll = {k: dict(base[k]) for k in ("eps_normalized", "eps_excluded", "revenue_usd_b", "product_usd_b", "diluted_shares_m")}
for v in vintages:
    fy = int(v["fy_label"][2:])
    sid = v["source"]
    for y, m in sorted(K3[fy].items()):
        roll["revenue_usd_b"][str(y)], roll["product_usd_b"][str(y)] = R3(m["rev"] / 1e3), R3(m["prod"] / 1e3)
        roll["diluted_shares_m"][str(y)] = m["sh"]
        if m["eps"] < 0:
            roll["eps_excluded"][str(y)] = loss_note(sid)
        else:
            assert not TESTS[y]["distorted"]
            roll["eps_normalized"][str(y)] = m["eps"]
    a, b = K3[fy][fy], K3[fy][fy - 1]
    lk = max(int(y) for y in roll["eps_normalized"])
    v.update({"history_start": 2017, "history_start_note": base["history_start_note"], **{k: dict(sorted(x.items())) for k, x in roll.items()},
              "prev_fy_pretax_margin": round(a["pti"] / a["rev"] * 100, 2), "prev_fy_sales_growth": round((a["rev"] / b["rev"] - 1) * 100, 1),
              "check_year": lk, "check_net_margin": round(K3[fy][lk]["ni"] / K3[fy][lk]["rev"] * 100, 2),
              "groups": groups(a["rev"], a["prod"], b["rev"], b["prod"]), "groups_basis": f"FY{fy} revenues (the 10-K's {GW(a['rev'], a['prod'])})",
              "no_dividend_quote": NODIV[fy]})

# ── the prints ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
mg = lambda x, y: x / y * 100
prints = []
for (fy, q), s in ST.items():
    sid, day, p = RSRC[fy, q]
    b0 = next(i for i, x in enumerate(lines(p)) if x.startswith("Condensed Consolidated Balance Sheets"))
    cash = row(p, ("Cash, cash equivalents and marketable securities",), b0, 2, 12)[0]
    r = {"rev_m": s["rev"][0], "rev_prior_m": s["rev"][1], "ps_m": s["prod"][0], "ps_prior_m": s["prod"][1], "rd_m": s["rd"][0], "rd_prior_m": s["rd"][1],
         "sga_m": s["sga"][0], "sga_prior_m": s["sga"][1], "pti_m": s["pti"][0], "pti_prior_m": s["pti"][1], "eps_q": s["eps"][0], "eps_q_prior": s["eps"][1],
         "dil_sh_m": s["sh"][0], "cash_b": R3(cash / 1e3)}
    if s["aip"]:
        r["aiprd_m"], r["aiprd_prior_m"] = s["aip"][:2]
    ox, ox0 = r["rd_m"] + r["sga_m"], r["rd_prior_m"] + r["sga_prior_m"]
    _, rtime = published(next(a for y, k_, a in REL if (y, k_) == (fy, q)))
    assert "(after the close)" in rtime, (fy, q, rtime)
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": day, "source": sid, "release": rtime[:10], "release_time": rtime, "raw": r,
          "sales_b": round(r["rev_m"] / 1e3, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "product_pct": pct(r["ps_prior_m"], r["ps_m"]),
          "rd_pct": pct(r["rd_prior_m"], r["rd_m"]),
          "opex_gap_pp": round(round((ox / ox0 - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
          "pretax_margin": round(mg(r["pti_m"], r["rev_m"]), 2),
          "pretax_margin_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} release"}
    if q == 4:
        f_ = lambda key, i=2: s[key][i]
        loss = f_("eps") < 0
        pr["fy_actual"] = {"fy": fy, "eps_gaap": f_("eps"), "revenue_m": f_("rev"), "product_m": f_("prod"), "pretax_m": f_("pti"), "net_income_m": f_("ni"),
                           "diluted_shares_m": f_("sh"), "revenue_usd_b": R3(f_("rev") / 1e3), "pretax_margin": round(mg(f_("pti"), f_("rev")), 2),
                           "sales_growth": pct(f_("rev", 3), f_("rev")), "groups": groups(f_("rev"), f_("prod"), f_("rev", 3), f_("prod", 3)),
                           "groups_words": GW(f_("rev"), f_("prod")), "distorted": loss, "excluded_note": loss_note(sid) if loss else None,
                           **({"loss": True} if loss else {})}
    prints.append(pr)

# ── the guides: the fiscal year's product revenues (2022 to 2024), its total revenues (from 2025) ────────────────────────────────────
guides = []
DOC = {}


def doc(acc, title, form="8-K"):
    p = path(acc, f"{form}__*.rows.txt")
    if acc not in DOC:
        DOC[acc] = (*source(acc, p, title, "the statement quoted"), p)
    return DOC[acc]


def guide(at, fy, q, usd):
    sid, day, p = RSRC[at]
    basis = "revenue" if q.startswith("Total revenue |") else "product_sales"
    assert (basis == "revenue") == (fy >= 2025), q
    for x in usd:
        assert f"{x:g}" in q.replace(".0 ", " "), (q, usd)
    guides.append({"published": day, "source": sid, "fy": fy, "quote": quote(p, q), "field": True, "kind": "fy", "basis": basis, "usd_b": usd})


guide((2021, 4), 2022, "Product revenues | $8.4 to $8.6 billion", [8.4, 8.6])
guide((2022, 1), 2022, "Product revenues | Unchanged | $8.4 to $8.6 billion", [8.4, 8.6])
guide((2022, 2), 2022, "Product revenues | $8.6 to $8.8 billion | $8.4 to $8.6 billion", [8.6, 8.8])
guide((2022, 3), 2022, "Product revenues | $8.8 to $8.9 billion | $8.6 to $8.8 billion", [8.8, 8.9])
guide((2022, 4), 2023, "CF product revenues | $9.55 to $9.7 billion", [9.55, 9.7])
guide((2023, 1), 2023, "CF product revenues | Unchanged | $9.55 to $9.7 billion", [9.55, 9.7])
guide((2023, 2), 2023, "CF product revenues | $9.7 to $9.8 billion | $9.55 to $9.7 billion", [9.7, 9.8])
guide((2023, 3), 2023, "CF product revenues | ~$9.85 billion | $9.7 to $9.8 billion", [9.85, 9.85])
guide((2023, 4), 2024, "Total product revenues | $10.55 to $10.75 billion", [10.55, 10.75])
guide((2024, 1), 2024, "Total product revenues | Unchanged | $10.55 to $10.75 billion", [10.55, 10.75])
guide((2024, 2), 2024, "Total product revenues | $10.65 to $10.85 billion | $10.55 to $10.75 billion", [10.65, 10.85])
guide((2024, 3), 2024, "Total product revenue | $10.8 to $10.9 billion | $10.65 to $10.85 billion", [10.8, 10.9])
guide((2024, 4), 2025, "Total revenue | $11.75 to $12.0 billion", [11.75, 12.0])
guide((2025, 1), 2025, "Total revenue | $11.85 to $12.0 billion | $11.75 to $12.0 billion", [11.85, 12.0])
guide((2025, 2), 2025, "Total revenue | Unchanged | $11.85 to $12.0 billion", [11.85, 12.0])
guide((2025, 3), 2025, "Total revenue | $11.9 to $12.0 billion | $11.85 to $12.0 billion", [11.9, 12.0])
guide((2025, 4), 2026, "Total revenue | $12.95 to $13.1 billion", [12.95, 13.1])
guide((2026, 1), 2026, "Total revenue | Unchanged | $12.95 to $13.1 billion", [12.95, 13.1])
guide((2026, 2), 2026, "Total revenue | $13.1 to $13.2 billion | $12.95 to $13.1 billion", [13.1, 13.2])
guide((2026, 3), 2026, "Total revenue | $13.15 to $13.25 billion | $13.1 to $13.2 billion", [13.15, 13.25])
assert len(guides) == len(prints) and [g["published"] for g in guides] == [p["published"] for p in prints]

# ── capital events (text only) and the credit agreements that ended ──────────────────────────────────────────────────────────────
events = []
CR19 = "The Credit Agreement provides for a $500 million senior unsecured revolving facility"
CR20 = "The Credit Agreement provides for a $2.0 billion senior unsecured revolving facility."
CR22 = "which provides for a $500 million senior unsecured revolving facility"
BRIDGE = ("the Banks have agreed to provide Parent with an unsecured 364-day bridge loan facility (the “Bridge Financing”) in an aggregate principal amount "
          "of $4.5 billion")
TERM = "which provides for a $4.5 billion senior unsecured delayed draw term loan A facility"
assert {CR19, CR20} == {e["quote"] for e in EARLIER["events"] if e["kind"] == "credit"}


def event(where, kind, q, **kw):
    sid, day, p = where
    events.append({"published": day, "source": sid, "kind": kind, "quote": quote(p, q), "note": "text only: repurchases reach BASE through the "
                   "diluted share count" if kind == "buyback" else "balance text only", **kw})


event(KSRC[2021], "credit_end", "which matures on September 18, 2022", ends=[CR20], ends_on="2022-09-18")
c22 = doc("0000875320-22-000019", "Vertex 8-K of 2022-07-05 (Items 1.01, 1.02 and 2.03, the credit agreement)")
event(c22, "credit", CR22)
event(c22, "credit_end", "we terminated and repaid all outstanding obligations under our existing credit agreement, dated as of September 17, 2019",
      ends=[CR19], ends_on="2022-07-01")
event(RSRC[2022, 4], "buyback", "approved a new share repurchase program, authorizing the repurchase of up to $3.0 billion of our common stock")
event(doc("0000875320-25-000199", "Vertex 8-K of 2025-05-19 (Item 8.01)"), "buyback",
      "has authorized an additional program to repurchase up to $4.0 billion of the Company’s common stock")
event(doc("0001193125-26-296710", "Vertex 8-K of 2026-07-06 (Items 1.01, 7.01 and 8.01, the Crinetics merger agreement)"), "credit", BRIDGE)
q26 = doc("0000875320-26-000259", "Vertex Q2 2026 10-Q", "10-Q")
event(q26, "credit", "entered into a $500.0 million senior unsecured revolving facility")
event(q26, "credit", TERM)
event(q26, "credit_end", "in conjunction with entering into the 2026 Revolver, we terminated the $500.0 million revolving credit", ends=[CR22], ends_on="2026-07-30")
event(q26, "credit_end", "commitment was terminated upon entry into the 2026 Term Loan", ends=[BRIDGE], ends_on="2026-07-30")
DRAWN = "$4.5 billion borrowed pursuant to a term loan executed in the third quarter of 2026"
event(RSRC[2026, 3], "credit", DRAWN)
event(RSRC[2026, 3], "credit_end", DRAWN, ends=[TERM], ends_on="2026-09-30")
events.sort(key=lambda e: e["published"])

# ── assemble; every earlier fact unchanged ───────────────────────────────────────────────────────────────────────────────────
NEW = {"history_vintages": vintages, "q4_actuals": q4_actuals, "one_off_tests": tests, "prints": prints, "guides": guides, "events": events,
       "listings": listings, "no_dividend": no_dividend}
for key, new in NEW.items():
    facts[key] = facts[key] + new
facts["_doc_2226"] = ("Appended by retro/generators/vrtx/gen_vrtx_2226.py (retro/README.md, \"VRTX 2022-2026\"): the FY2021-FY2025 vintages, the Q4 "
                      "releases' years, the one-off tests of 2021, 2022, 2023 and 2025 (2024 is a loss), the prints of Q4 2021 to Q3 2026, the product and "
                      "total revenue guides and the capital events. From these prints on, R&D is research and development plus acquired in-process "
                      "research and development, one line before. Rule T and every earlier fact are unchanged (asserted).")
for key, v in EARLIER.items():
    if isinstance(v, list):
        assert facts[key][:len(v)] == v, (key, "an earlier fact changed")
    elif key == "sources":
        assert all(facts[key][x] == s for x, s in v.items())
    else:
        assert facts[key] == v, key
for key, new in NEW.items():
    assert all("2022-01-01" <= x["published"] <= CUT for x in new), key
with open(A.sheet, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_vrtx_2226.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{A.sheet}: +{_n[0] - _first} sources, " + ", ".join(f"+{len(n)} {k}" for k, n in NEW.items())
      + f"; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
for t in tests:
    print(t["fy"], t["eps_diluted"], "one-offs", t["one_off_adjustment_m"], "without", t["income_without_m"], t["eps_without"], "company", t["company_non_gaap_eps"])
print("2024 loss: company", LOSS[2024])
