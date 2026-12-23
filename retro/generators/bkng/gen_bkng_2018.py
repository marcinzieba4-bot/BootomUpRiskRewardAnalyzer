#!/usr/bin/env python3
"""Extend retro/facts/BKNG.json to 2018-2021 from the filings of The Priceline Group Inc., Booking Holdings Inc. from 2018-02-21.

Runs gen_bkng_2014.py first (which runs gen_bkng_2010.py and gen_bkng.py: the 2008-2017 sheet, rebuilt from the filings), asserts that the
committed sheet still holds every one of those facts unchanged, and appends the facts published from 2018-01-01 to 2021-12-31: the releases
of Q4 2017 to Q3 2021, the FY2017-FY2020 10-Ks, the next-quarter revenue guides (constant currency; none after the Q4 2019 release), the
withdrawal of the Q1 2020 guide, the change of the registrant's name, and the share repurchase sentences of two 10-Qs. Only filings accepted
on or before 2021-12-31 are read.

    python3 retro/tools/edgar.py index 1075531 <dir>
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2006-10-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2019-05-01 --to 2020-05-31 --forms 10-Q
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 1999-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 424B4

    python3 -I retro/generators/bkng/gen_bkng_2018.py --filings <dir> [--out retro/facts/BKNG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bkng_2018.json

A later batch chains on this one in the same way.
"""
import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
SHEET = os.path.join(REPO, "retro", "facts", "BKNG.json")

# ── the 2008-2017 sheet, rebuilt by its own generators into a temporary file ──
_tmp = tempfile.mkdtemp()
_argv, sys.argv = sys.argv, ["gen_bkng_2014.py", "--filings", SP, "--out", os.path.join(_tmp, "b.json"), "--checklist", os.path.join(_tmp, "c.json")]
_spec = importlib.util.spec_from_file_location("gen_bkng_2014", os.path.join(HERE, "gen_bkng_2014.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
sys.argv = _argv
G = P.G
with open(os.path.join(_tmp, "b.json"), encoding="utf-8") as fh:
    FACTS = json.load(fh)
G.CUT = "2021-12-31"
G.CHECK.clear()             # this batch's own checklist
OLD_CUT = "2017-12-31"
with open(SHEET, encoding="utf-8") as fh:
    assert P.upto(json.load(fh), OLD_CUT) == P.upto(FACTS, OLD_CUT), "a fact of 2008-2017 differs from the committed sheet"

text, quote, row, rows, num, pub, src, pct1, sentence, split_neg = (G.text, G.quote, G.row, G.rows, G.num, G.pub, G.src, G.pct1, G.sentence, P.split_neg)
SOURCES, TDAYS, CLOSE, CHECK = G.SOURCES, G.TDAYS, G.CLOSE, G.CHECK

# ── sources, in the order they were published ──
ACC = {"F2017": "0001075531-18-000015", "F2018": "0001075531-19-000009", "F2019": "0001075531-20-000011", "F2020": "0001075531-21-000019"}
REL = {"Q4 2017": ("0001075531-18-000013", "PC67"), "Q1 2018": ("0001075531-18-000028", "PC69"), "Q2 2018": ("0001075531-18-000042", "PC70"),
       "Q3 2018": ("0001075531-18-000049", "PC71"), "Q4 2018": ("0001075531-19-000007", "PC72"), "Q1 2019": ("0001075531-19-000018", "PC74"),
       "Q2 2019": ("0001075531-19-000042", "PC76"), "Q3 2019": ("0001075531-19-000062", "PC77"), "Q4 2019": ("0001075531-20-000009", "PC78"),
       "Q1 2020": ("0001075531-20-000025", "PC81"), "Q2 2020": ("0001075531-20-000048", "PC83"), "Q3 2020": ("0001075531-20-000071", "PC84"),
       "Q4 2020": ("0001075531-21-000016", "PC85"), "Q1 2021": ("0001075531-21-000028", "PC87"), "Q2 2021": ("0001075531-21-000042", "PC88"),
       "Q3 2021": ("0001075531-21-000051", "PC89")}
NAME8K, WD8K, TENQ19, TENQ20 = "0001075531-18-000008", "0001075531-20-000014", "0001075531-19-000021", "0001075531-20-000027"
SID = {k: src(s, ACC[k], f"Booking Holdings FY{k[1:]} 10-K", f"history vintage FY{k[1:]}; the 'why'")
       for k, s in (("F2017", "PC68"), ("F2018", "PC73"), ("F2019", "PC79"), ("F2020", "PC86"))}
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"Booking Holdings {qq} earnings release (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet, statistical data (gross bookings, room nights)"
        + (", guidance" if acc < "0001075531-20-000020" else ""))
NAMEC = src("PC66", NAME8K, "Booking Holdings Inc. 8-K on the change of the registrant's name", "the company's name")
BB19 = src("PC75", TENQ19, "Booking Holdings Q1 2019 10-Q", "the repurchase authorization of the second quarter of 2019")
WDS = src("PC80", WD8K, "Booking Holdings 8-K on the withdrawal of its first quarter 2020 guidance", "the withdrawal of the Q1 2020 guide")
BB20 = src("PC82", TENQ20, "Booking Holdings Q1 2020 10-Q", "the pause of the share repurchases")
D = {k: G.path(a, "10-K__*.rows.txt") for k, a in ACC.items()}
R = {qq: G.path(acc, "EX-99*.rows.txt") for qq, (acc, _) in REL.items()}
order = [SOURCES[f"PC{i}"]["published"] for i in range(66, 90)]
assert order == sorted(order), order

# ── the registrant's name; the symbol changes with the FY2017 10-K's own listing sentence (its first weekly date is after 2018-02-27) ──
_n8 = G.path(NAME8K, "8-K__*.rows.txt")
NAMES = [{"published": pub(NAME8K)[0], "name": "Booking Holdings Inc.", "source": NAMEC,
          "quote": quote(_n8, "to change the legal name of the Company from The Priceline Group Inc. to Booking Holdings Inc."),
          "symbol_quote": quote(_n8, "Effective February 27, 2018, the Company’s common stock will trade under the ticker symbol BKNG.")}]
assert NAMES[0]["published"] == "2018-02-22" and SOURCES[SID["F2017"]]["published"] == "2018-02-28"

# ── prices as traded: the closing price the filings state, and the FY2017 10-K's quarterly high and low sales prices ──
fx = G.fx
assert G.retro_tool.split_factor(G.chart, "2021-12-31") == fx          # no split in the price data from 2008 to 2021
_c = G.path("0001104659-20-044795", "EX-99.2*.rows.txt")
quote(_c, "over the last reported sale of $1372.06 per share of Booking Holdings’s common stock on April 8, 2020")
assert abs(CLOSE["2020-04-08"] * fx - 1372.06) < 0.011, CLOSE["2020-04-08"] * fx
RANGE_CHECKS = 0
for i, n in enumerate(("First", "Second", "Third", "Fourth")):          # (the later 10-Ks print no price table)
    hi, lo = row(D["F2017"], f"{n} Quarter", n=2)[0]
    span = [v for d, v in P.P.HILO.items() if d[:4] == "2017" and (int(d[5:7]) - 1) // 3 == i]
    got = max(v[0] for v in span), min(v[1] for v in span)
    assert abs(got[0] / hi - 1) < 0.02 and abs(got[1] / lo - 1) < 0.02, (n, got, hi, lo)
    RANGE_CHECKS += 1

# ── the prints ──
PRE = r"^(Booking Holdings Inc\.)?(UNAUDITED )?CONSOLIDATED "
STMT, BAL = PRE + "STATEMENTS OF OPERATIONS", PRE + "BALANCE SHEETS"
STD = {qq: "compare total revenues in 2018 to gross profit in 2017" for qq in ("Q1 2018", "Q2 2018", "Q3 2018")}


def stats(p):
    """The statistical data by quarter label ('1Q18'): gross bookings in $ millions, room nights in millions, and the row of gross
    profit (to 2017) and total revenues (from 2018) the growth rates compare."""
    lines = [split_neg(x) for x in text(p)[1]]
    raw = text(p)[1]
    i = next(k for k in range(len(lines)) if lines[k].strip() == "Statistical Data")
    assert re.match(r"In millions", lines[i + 1]), p
    out, cols = {}, None
    want = {"nights": r"Room Nights", "bookings": "Total", "gp": r"(Gross Profit/)?Total Revenues.*|Gross Profit"}
    k = i
    while k < len(lines):
        cells = [c.strip() for c in lines[k].split("|")]
        q = [c for c in cells if re.fullmatch(r"[1-4]Q\d\d", c)]
        if len(q) == 9:
            cols = q
            CHECK.setdefault(p, []).append(raw[k])
        for key, lab in want.items():
            if key not in out and re.fullmatch(lab, cells[0]) and len(cells) == 10:
                out[key], out[key + "_row"] = dict(zip(cols, map(num, cells[1:]))), raw[k]
                j = next(j for j in range(k + 1, len(lines)) if re.match(r"(Total|Year/Year[^|]*) \|", lines[j]) and lines[j].count("|") == 9)
                out[key + "_pct"], out[key + "_pct_row"] = dict(zip(cols, map(num, [c.strip() for c in lines[j].split("|")][1:]))), raw[j]
                if key != "nights":
                    assert re.match(r"Constant[ -][Cc]urrency", lines[j + 1]), (p, lines[j + 1])
                    out[key + "_lc"], out[key + "_lc_row"] = dict(zip(cols, map(num, [c.strip() for c in lines[j + 1].split("|")][1:]))), raw[j + 1]
        k += 1
    assert set(want) <= set(out), (p, set(out))
    out["cols"], out["rows"] = cols, [v for k, v in out.items() if k.endswith("_row")]
    CHECK.setdefault(p, []).extend(out["rows"])
    return out


# what each release says of the items in its GAAP figures, word for word
SAYS = {
    "Q4 2017": ["GAAP net income for full-year 2017 was $2.3 billion"],
    "Q1 2018": ["Revenue in the 1st quarter of 2018 includes a favorable adjustment", "Net income in the 1st quarter of 2018 includes approximately"],
    "Q2 2018": ["Net income in the 2nd quarter of 2018 includes approximately"], "Q3 2018": ["Net income in the 3rd quarter of 2018 includes"],
    "Q1 2019": ["Net income in the 1st quarter of 2019 and 2018 include"],
    "Q4 2019": ["Net income in the 4th quarters of 2019 and 2018 includes"],
    "Q1 2020": ["Additionally, the net loss in the 1st quarter of 2020 includes"],
    "Q2 2020": ["Net income for the 2nd quarters of 2020 and 2019 includes"],
    "Q3 2020": ["Net income for the 3rd quarter of 2020 includes", "Additionally, the Company recorded an impairment charge of $573 million"],
    "Q4 2020": ["The 4th quarters of 2020 and 2019 include"],
    "Q1 2021": ["The results for the 1st quarter of 2021 include", "Additionally, in the 1st quarter of 2020, the Company recorded"],
    "Q2 2021": ["The results for the 2nd quarter of 2021 and 2020 include", "Additionally, in the 2nd quarter of 2021, the Company recorded a loss"],
    "Q3 2021": ["The results for the 3rd quarter of 2021 include", "Additionally, the Company recorded an impairment charge of $573 million"]}
FRAG = {"Q4 2017": "Net loss in the 4th quarter was $555 million, or $11.41 per share, including $1.3 billion of provisional net income tax expense",
        "Q4 2018": "Net income in the 4th quarter was $646 million, or $13.86 per share, including before tax amounts of approximately $474 million of net "
                   "unrealized losses on marketable equity securities",
        "Q2 2019": "a $66 million charge in the 2nd quarter of 2019 to correct an immaterial error related to the nonpayment of prior-period wage-related tax"}
IMPAIRED = {"Q1 2020": 489, "Q3 2020": 573}


def note_text(qq, p):
    out = [f"'{' '.join(sentence(p, x) for x in SAYS[qq])}' (the release)"] if qq in SAYS else []
    if qq in FRAG:
        out.insert(0, f"'{quote(p, FRAG[qq])}' (the release" + (", among the items its non-GAAP net income leaves out)" if qq == "Q2 2019" else ")"))
    if qq[3:] == "2018":
        out += [("'" + sentence(p, "Therefore, the Company no longer presents cost of revenues or gross profit") + "' (the release): " if qq in STD else "")
                + "the growth rates and the margin change compare 2018's total revenues with 2017's gross profit, as the release does, so the gross "
                  "margin has no value (the signal scores BASE) and advertising is set against total revenues"]
        if qq in STD:
            quote(p, STD[qq])
        else:
            quote(p, "The year over year growth rate compares total revenues in 2018")
    elif int(qq[3:]) >= 2019:
        out += ["the statements present no cost of revenues or gross profit, so the gross margin has no value (the signal scores BASE) and advertising is "
                "set against total revenues"]
    if qq in IMPAIRED:
        out += [f"the operating income holds the ${IMPAIRED[qq]} million goodwill impairment; no filing states an operating income excluding only it, so "
                "the operating margin keeps it"]
    if qq in ("Q1 2021", "Q3 2021"):
        out += [f"the year-ago quarter's operating income holds the ${IMPAIRED[qq[:3] + '2020']} million goodwill impairment"]
    return out


PREV = {p["quarter"]: p["raw"]["sales_k"] for p in FACTS["prints"]}
PRINTS = []
for qq, (acc, sid) in REL.items():
    q, fy = int(qq[1]), int(qq[3:])
    p = R[qq]
    pubd, when = pub(acc)
    st = stats(p)
    c, ya, pq = f"{q}Q{fy % 100:02d}", f"{q}Q{fy % 100 - 1:02d}", (f"{q - 1}Q{fy % 100:02d}" if q > 1 else f"4Q{fy % 100 - 1:02d}")
    assert st["cols"][-1] == c and st["cols"][-5] == ya and st["cols"][-2] == pq, (qq, st["cols"])
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if re.search(STMT, lines[j]))
    unit = 1 if "thousands" in lines[i] + lines[i + 1] else 1000
    assert unit == (1 if pubd < "2019-01-01" else 1000) and ("millions" in lines[i] + lines[i + 1]) == (unit == 1000), qq
    hdr = [ln for ln in lines[i + 1:i + 9] if re.search(r"Months Ended|Year Ended|^\d{4}", ln)]
    assert "Three Months Ended" + G.MONTH[q] in hdr[0].replace("Ended ", "Ended") and re.match(rf"^{fy} \| {fy - 1}(?!\d)", hdr[1]), (qq, hdr)
    CHECK.setdefault(p, []).extend(hdr[:2])
    CHECK[p].append(lines[i])

    def g(lab, scale=unit):
        v, ln = row(p, lab, anchor=STMT)
        return [x * scale for x in v], ln
    new = fy >= 2018                 # the revenue standard of 2018: no cost of revenues or gross profit for the quarter
    s = {"rev": g("Total revenues"), "oi": g(r"Operating (income|loss|\(loss\) income|income \(loss\))"),
         "pti": g(r"(Earnings|Income|Loss|\(Loss\) income|\(Loss\) earnings|Income \(loss\)) before income taxes"),
         "tax": g(r"Income tax (expense|benefit|\(benefit\) expense|expense \(benefit\))"),
         "eps": g(r"Net (income|loss|income \(loss\)|\(loss\) income) applicable to common stockholders per diluted common share", 1),
         "shares": g(r"Weighted[ -]average number of diluted common shares outstanding( \(in 000's\))?", 1),
         "cash": row(p, "Cash and cash equivalents", anchor=BAL), "sti": row(p, "Short-term investments.*", anchor=BAL)}
    if not new:
        s["cost"], s["gp"] = g("Cost of revenues"), g("Gross profit")
    elif fy == 2018:
        s["gp"] = g("Gross profit")                 # 2017's columns only: the year-ago quarter first
        assert len(s["gp"][0]) == (1 if q == 1 else 2), (qq, s["gp"])
    else:
        assert not rows(p, "Gross profit", anchor=STMT), qq
    if fy < 2020:
        s["adv_perf"], s["adv_brand"] = g("Performance (advertising|marketing)"), g("Brand (advertising|marketing)")
        adv = [x + y for x, y in zip(s["adv_perf"][0], s["adv_brand"][0])]
    else:
        s["adv"] = g("Marketing expenses")
        adv = s["adv"][0]
    debt = {k: rows(p, lab, anchor=BAL, stop=STMT) for k, lab in (("convertible_debt", "Convertible debt"), ("short_term_debt", "Short-term debt"),
                                                                  ("long_term_debt", "Long-term debt"))}
    assert len(debt["convertible_debt"]) <= 2 and len(debt["short_term_debt"]) == (pubd >= "2021-05-01") and len(debt["long_term_debt"]) == 1, (qq, debt)
    for v in debt.values():
        CHECK[p].extend(ln for _, ln in v)
    v = lambda key, j=0: s[key][0][j]
    ago = f"Q{ya[0]} 20{ya[2:]}"
    tol = 0.001 if unit == 1 else 600                # a release in $ millions against the year-ago release in $ thousands
    assert abs(v("rev", 1) - PREV[ago]) <= tol, (qq, "the year-ago quarter's revenues were restated", v("rev", 1), PREV[ago])
    base = v("gp", 0) if fy == 2018 else v("rev", 1)            # 2018 against 2017's gross profit, the release's own comparison
    prevq = st["gp"][pq] * 1000 if qq == "Q1 2018" else PREV[f"Q{pq[0]} 20{pq[2:]}"]
    PREV[qq] = v("rev")
    if new:
        assert abs(v("rev") - st["gp"][c] * 1000) <= 600 and abs(base - st["gp"][ya] * 1000) <= 600, qq
        assert abs(pct1(base, v("rev")) - st["gp_pct"][c]) < 0.35, (qq, pct1(base, v("rev")), st["gp_pct"][c])
    raw = {"sales_k": v("rev"), "sales_prior_k": base, "sales_prev_q_k": prevq,
           "gross_profit_k": None if new else v("gp"), "gross_profit_prior_k": base if fy == 2018 else None if new else v("gp", 1),
           "op_income_k": v("oi"), "op_income_prior_k": v("oi", 1), "pretax_k": v("pti"), "advertising_k": adv[0], "advertising_prior_k": adv[1],
           "bookings_k": round(st["bookings"][c] * 1000, 1), "bookings_prior_k": round(st["bookings"][ya] * 1000, 1),
           "nights_k": round(st["nights"][c] * 1000, 1), "nights_prior_k": round(st["nights"][ya] * 1000, 1),
           "nights_unit_k": 1000 if pubd >= "2019-01-01" else 100, "cash_k": v("cash") * unit, "sti_k": v("sti") * unit}
    for key, got in debt.items():
        if got or key == "convertible_debt":
            raw[key + "_k"] = sum(x[0][0] for x in got) * unit
    # levels rounded to $1 million and 0.1 million (from the Q4 2018 release, 1 million) nights: the growth rates are the release's own
    raw["bookings_stated_pct"], raw["nights_stated_pct"] = st["bookings_pct"][c], st["nights_pct"][c]
    for key, u in (("bookings", 1000), ("nights", raw["nights_unit_k"])):
        x0, x1 = raw[key + "_prior_k"], raw[key + "_k"]
        # (within one unit: Q2 2020's bookings of 2,306 are cut, not rounded, against the 851.7% the Q2 2021 release states)
        assert (x1 - u) / (x0 + u) - 1.0006 <= raw[key + "_stated_pct"] / 100 <= (x1 + u) / (x0 - u) - 0.9994, (qq, key)
    gm, gm0 = (None, None) if new else (raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100)
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    sales_pct = pct1(raw["sales_prior_k"], raw["sales_k"])
    gp_ratio = raw["sales_k"] / raw["sales_prior_k"] if new else raw["gross_profit_k"] / raw["gross_profit_prior_k"]
    m = re.search(r"NORWALK, CT [–-] ([A-Z][a-z]+ \d+, \d{4})", text(p)[0])
    quote(p, m.group(0))
    rel_day = m.group(1)
    if qq == "Q4 2017":
        assert rel_day == "February 27, 2017"           # the release's own misprint of the year (its 8-K is of February 27, 2018)
        rel_day = "February 27, 2018"
    rd = dt.datetime.strptime(rel_day, "%B %d, %Y").date()
    week = lambda d: dt.date.fromisoformat(d).isocalendar()[:2]
    last_of_week = not any(d > pubd and week(d) == week(pubd) for d in TDAYS)
    part = when.split(", ", 1)[1]
    release_time = (f"{'before the open' if 'before the open' in part else 'during the session' if 'session' in part else 'after the close'}: "
                    f"8-K {when.split(',')[0]}, the release dated {rel_day}")
    if "after the close" in part:
        release_time += f"; public before the open of the next trading day {pubd}"
    assert "excludes amortization expense of intangible assets" in text(p)[0], qq
    dd = "amortization of debt discount" in text(p)[0]
    gains = "equity securities" in text(p)[0]
    basis = ("excludes the amortization of intangibles" + (" and of debt discount" if dd else "") + (", and the gains and losses on equity securities"
             if gains and new else "") + ", which recur, so GAAP is used")
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m1 = lambda x: f"{x / 1000:,.1f}M" if unit == 1 else f"{x / 1000:,.0f}M"
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{rd:%b %d}", "release_time": release_time,
          "last_day_of_week": last_of_week, "period_end": f"{fy}-{G.ENDS[q]}", "raw": raw,
          "rows": {**{key: x[1] for key, x in s.items()}, **{key: [x[1] for x in got] for key, got in debt.items()}, "statistics": st["rows"]},
          "header": hdr[:2], "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": sales_pct,
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]), "bookings_b": round(raw["bookings_k"] / 1e6, 4),
          "bookings_pct": raw["bookings_stated_pct"], "intl_pct": None, "intl_lc_pct": None, "total_lc_pct": st["bookings_lc"][c],
          "nights_m": round(raw["nights_k"] / 1000, 3), "nights_pct": raw["nights_stated_pct"],
          "gross_margin": None if new else round(gm + 0.0, 2), "gross_margin_bp": None if new else round((gm - gm0) * 100 + 0.0, 1),
          "adv_pct": pct1(raw["advertising_prior_k"], raw["advertising_k"]), "gp_pct": round((gp_ratio - 1) * 100 + 0.0, 1),
          "adv_gap": round((raw["advertising_k"] / raw["advertising_prior_k"] - gp_ratio) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": round(v("shares") / 1000, 3), "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "debt_b": round(sum(raw.get(k + "_k", 0) for k in debt) / 1e6, 4),
          "sales_note": (f"total revenues ${m1(raw['sales_k'])} vs " + (f"gross profit of ${m1(base)} a year earlier (the release's comparison) and "
                         f"${m1(prevq)}" if fy == 2018 else f"${m1(base)} a year earlier, ${m1(prevq)}")
                         + (" of gross profit" if qq == "Q1 2018" else "") + " the quarter before"
                         + ("" if new else f"; gross profit ${m1(raw['gross_profit_k'])} vs ${m1(raw['gross_profit_prior_k'])}")),
          "volume_note": (f"gross bookings ${raw['bookings_k'] / 1000:,.0f}M vs ${raw['bookings_prior_k'] / 1000:,.0f}M ({st['bookings_lc'][c]:+.1f}% at "
                          f"constant currency, as the release states it); room nights {raw['nights_k'] / 1000:,g}M vs {raw['nights_prior_k'] / 1000:,g}M "
                          "(levels as the release rounds them; the growth rates are the release's own)"),
          "adv_note": (f"advertising ({'performance and brand' if fy < 2020 else 'the marketing expenses, performance and brand together'}) "
                       f"${m1(adv[0])} vs ${m1(adv[1])}"),
          "eps_note": f"GAAP diluted EPS {usd(v('eps'))} vs {usd(v('eps', 1))}; the release's non-GAAP net income {basis}",
          "shares_note": f"diluted shares {v('shares') / 1000:,.1f}M", "next_print": G.NEXT[q].format(fy + (q == 4))}
    notes = note_text(qq, p)
    if notes:
        pr["note"] = "; ".join(notes)
    if q == 3:
        pr["ytd_eps"] = v("eps", 2)
        assert len(s["eps"][0]) == 4
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a, a0 = (lambda key: s[key][0][2]), (lambda key: s[key][0][3])
        y2 = f"FY{fy % 100:02d}"
        yr = lambda y: sum(st["bookings"][f"{n}Q{y % 100:02d}"] for n in (1, 2, 3, 4))
        prior_year = {f"{n}Q{fy % 100 - 1:02d}" for n in (1, 2, 3, 4)}
        assert prior_year <= set(st["cols"])
        exp = a("tax")
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"{y2} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"{y2} operating income ${m1(a('oi'))} / revenues ${m1(a('rev'))} ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"{y2} earnings before income taxes ${m1(a('pti'))} / revenues ${m1(a('rev'))} ({qq} release)",
            "gross_margin": None if new else round(a("gp") / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "bookings_growth": pct1(yr(fy - 1), yr(fy)), "tax_rate": round(exp / a("pti") + 0.0, 3),
            "tax_note": f"{y2} income tax expense ${m1(exp)} / pre-tax ${m1(a('pti'))}",
            "rows": [s[key][1] for key in ("rev", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)

# ── guides: the next quarter's revenue growth at constant currency (method r2's local-currency guide), a table row of each release from
# Q4 2017 to Q4 2019; the growth as reported and every other row are display. No release of the range states a fiscal-year figure in numbers ──
GUIDES = []
CCREV = r"Year[ -]over[ -]year (?:growth|decline) - Revenues? \(constant currency\)(?: \(\d\))?"
for qq, (acc, sid) in REL.items():
    p, pubd = R[qq], pub(acc)[0]
    q, fy = int(qq[1]), int(qq[3:])
    gq = f"Q{q % 4 + 1} {fy + (q == 4)}"
    L = [x.strip() for x in text(p)[1] if x.strip()]
    if pubd >= "2020-05-01":
        assert not any(re.search(r"Guidance Ranges|[Gg]uidance for|we (currently )?expect .*(revenue|per share)", x) for x in L), qq
        continue
    head = next(x for x in L if re.search(rf"guidance for the (1st|2nd|3rd|4th) [Qq]uarter|Guidance for the 1st quarter is", x))
    quote(p, head)
    assert P.ORD[gq[1]] in head, (qq, head)
    j = next(k for k in range(len(L)) if "Guidance Ranges" in L[k])
    end = next(k for k in range(j, len(L)) if L[k].startswith("Adjusted EBITDA |"))
    raws = L[j:end + 1]
    for x in raws:
        quote(p, x)
    rs = []
    for x in raws:
        cells = [y.strip() for y in split_neg(x).split("|")]
        if len(cells) == 3 and cells[1] != "Low":
            rs.append((re.sub(r" ?\(\d\)", "", cells[0]).strip(), cells[1], cells[2], x))
    cc = [r for r in rs if re.fullmatch(CCREV, r[0])]
    rep = [r for r in rs if re.fullmatch(r"Year[ -]over[ -]year (growth|decline) - Revenues?", r[0])]
    assert len(cc) == 1 and 1 <= len(rep) <= 2, (qq, rs)
    nongaap = raws.index(cc[0][3]) > raws.index("Non-GAAP")
    lo, hi = num(cc[0][1]), num(cc[0][2])
    assert lo < hi, (qq, lo, hi)
    cell = lambda x: f"{num(x):g}%" if "%" in x else x
    others = [f"{a} {cell(b)} to {cell(c)}" for a, b, c, x in [rep[0]] + [r for r in rs if r not in rep and r is not cc[0]]]
    g = {"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": f"{qq} release", "quarter": gq, "growth_stated": True,
         "basis": "constant currency", "yoy_pct": [lo, hi], "quote": cc[0][0], "display": "; ".join(others)}
    notes = []
    if fy == 2017 or (fy == 2018 and q < 4):
        notes += ["'" + sentence(p, next(x for x in L if x.startswith("(1) Growth rates compare"))[4:].split(" and ")[0]) + "' (the release)"]
    if nongaap:
        notes += ["the constant-currency row is given for the release's non-GAAP revenue only"]
    if qq == "Q4 2018":
        notes += ["'" + sentence(p, "For the full year 2019, we currently expect our non-GAAP net income per diluted share") + "' (the release: words, no range)"]
    if qq == "Q4 2019":
        notes += ["'" + sentence(p, "The guidance for the 1st quarter is based on the trends observed in the quarter so far") + "' (the release)"]
    if notes:
        g["note"] = "; ".join(notes)
    GUIDES.append(g)
_w = G.path(WD8K, "EX-99.1*.rows.txt")
GUIDES.append({"fy": 2020, "published": pub(WD8K)[0], "source": WDS, "doc": "8-K of 2020-03-09", "quarter": "Q1 2020", "withdrawn": True,
               "quote": quote(_w, "it is withdrawing its previously announced first quarter 2020 financial guidance as a result of the worsening impact of "
                                  "the COVID-19 outbreak on travel demand")})
GUIDES.sort(key=lambda g: g["published"])

# ── the repurchase authorization and the pause, each from the first filing that states it ──
_q19, _q20 = G.path(TENQ19, "10-Q__*.rows.txt"), G.path(TENQ20, "10-Q__*.rows.txt")
BUYBACKS = [{"published": pub(TENQ19)[0], "source": BB19, "doc": "Q1 2019 10-Q",
             "quote": quote(_q19, "In the second quarter of 2019, the Board of Directors authorized an additional program to repurchase up to $15.0 billion of "
                                  "our common stock.")},
            {"published": pub(TENQ20)[0], "source": BB20, "doc": "Q1 2020 10-Q",
             "quote": quote(_q20, "The Company has not repurchased any shares in the second quarter of 2020 and does not intend to initiate any repurchases "
                                  "until it has better visibility into the shape and timing of a recovery from the COVID-19 pandemic.")}]

# ── history vintages ──
F, EPS, REVS, SHS, pick = D, P.EPS, P.REVS, P.SHS, P.pick
EPS_SEL = r"Net income applicable to common stockholders per diluted common share( ?\(\d\))*"
ST10K = r"^(Booking Holdings Inc\.)?CONSOLIDATED STATEMENTS OF OPERATIONS"


def vintage(f, note, why, business, cash_return, excluded=None):
    p, sid = F[f], SID[f]
    y0 = int(f[1:])
    fyl, doc = f"FY{f[3:]}", f"FY{f[1:]} 10-K"
    unit = 1 if y0 == 2017 else 1000
    n = 3 if y0 == 2020 else 5                  # the FY2020 10-K omits the five-year selected data: the three years of its statements
    cols = [y0 - i for i in range(n)]
    ls = text(p)[1]
    i = max(k for k in range(len(ls)) if re.search(ST10K, ls[k]))
    assert ("thousands" if unit == 1 else "millions") in " ".join(ls[i:i + 3]), f
    g = lambda lab, k=3: row(p, lab, anchor=ST10K, n=k)
    if n == 5:
        head = next(ln for ln in ls if re.sub(r"\(\d\)", "", ln).strip() == " | ".join(map(str, cols)))
        rev, r1 = row(p, "Total revenues", n=5)
        eps, r2 = row(p, EPS_SEL, n=5)
    else:
        assert any("We elected to adopt the amendments to Item 301 of Regulation S-K in their entirety" in x for x in ls)
        head = next(ln for ln in ls[i:i + 6] if ln.strip() == " | ".join(map(str, cols)))
        rev, r1 = g("Total revenues")
        eps, r2 = g(EPS_SEL)
    CHECK.setdefault(p, []).append(head)
    srev, s1 = g("Total revenues")
    soi, s3 = g(r"Operating (income|\(loss\) income)")
    spt, s4 = g("Earnings before income taxes")
    stx, s5 = g("Income tax expense")
    ssh, s6 = g(r"Weighted[ -]average number of diluted common shares outstanding( \(in 000's\))?")
    seps, s7 = g(EPS_SEL)
    mer, m1 = g("Merchant revenues")
    age, m2 = g("Agency revenues")
    oth, m3 = g("Advertising and other revenues")
    assert abs(mer[0] + age[0] + oth[0] - srev[0]) < 1.01 and abs(mer[1] + age[1] + oth[1] - srev[1]) < 1.01, f
    extra = []
    gmargin = None
    if y0 == 2017:
        sgp, s2 = g("Gross profit")
        gmargin, extra = round(sgp[0] / srev[0] * 100 + 0.0, 2), [s2]
    cfo, c1 = row(p, "Net cash provided by operating activities", n=3)
    cap, c2 = row(p, "Additions to property and equipment", n=3)
    assert srev == rev[:3] and seps == eps[:3], f
    m = re.search(rf"Gross bookings (in|de)creased by ([\d.]+)% for the year ended December 31, {y0}", text(p)[0])
    quote(p, m.group(0))
    EPS[sid] = dict(zip(cols, eps))
    REVS[sid] = {y: x * unit for y, x in zip(cols, rev)}
    SHS[sid] = {y0 - i: round(ssh[i] / 1000, 3) for i in range(3)}
    years = range(y0 - 9, y0 + 1)                                  # the ten fiscal years to the latest one
    ep, rv, sh = ({y: pick(t, sid, y) for y in years} for t in (EPS, REVS, SHS))
    used = sorted({x[1] for d in (ep, rv, sh) for x in d.values()}, key=lambda x: -int(x[2:]))
    assert used[0] == sid
    M = lambda x: f"{x * unit / 1000:,.1f}M" if unit == 1 else f"{x:,.0f}M"
    out = {
        "published": SOURCES[sid]["published"], "vintage": doc, "sources": used, "fiscal_year": "ends December 31",
        "company": "Booking Holdings Inc.", "exchange": "NASDAQ Global Select Market", "symbol": "BKNG",
        "listing_quote": quote(p, 'Our common stock is quoted on the NASDAQ Global Select Market under the symbol "BKNG."'),
        "fy_label": fyl, "eps_normalized": {str(y): ep[y][0] for y in years if not (excluded and y == y0)},
        "eps_sources": {str(y): ep[y][1] for y in years}, "eps_first_excluded": {}, "pe_window_start": "2006-01-01", "normalization": note,
        "revenue_usd_b": {str(y): round(rv[y][0] / 1e6, 6) for y in years},
        "diluted_shares_m": {str(y): sh[y][0] for y in years}, "shares_sources": {str(y): sh[y][1] for y in years},
        "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_op_margin_note": f"{fyl} operating income ${M(soi[0])} / revenues ${M(srev[0])} ({doc})",
        "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_pretax_margin_note": f"{fyl} earnings before income taxes ${M(spt[0])} / revenues ${M(srev[0])} ({doc})",
        "prev_fy_gross_margin": gmargin, "prev_fy_sales_growth": pct1(srev[1], srev[0]),
        "prev_fy_bookings_growth": float(m.group(2)) * (1 if m.group(1) == "in" else -1), "tax_rate": round(stx[0] / spt[0] + 0.0, 3),
        "tax_note": f"{fyl} income tax expense ${M(stx[0])} / pre-tax ${M(spt[0])} ({doc})",
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "why": why, "business_line": business,
        "fcf_b": round((cfo[0] + cap[0]) * unit / 1e6, 4), "fcf_label": fyl,
        "fcf_note": f"operating cash ${M(cfo[0])} less additions to property and equipment ${M(-cap[0])}, {doc}",
        "dividend_annual": 0.0,
        "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends on our capital stock since our inception and do "
                                              "not expect to pay any cash dividends for the foreseeable future.") + f"' ({doc})",
        "groups": [["Merchant revenues", round(mer[0] * unit / 1e6, 4), pct1(mer[1], mer[0])],
                   ["Agency revenues", round(age[0] * unit / 1e6, 4), pct1(age[1], age[0])],
                   ["Advertising and other revenues", round(oth[0] * unit / 1e6, 4), pct1(oth[1], oth[0])]],
        "groups_basis": f"{fyl} revenues ({doc}: merchant, agency, and advertising and other), growth on the year before",
        "cash_return_text": cash_return, "rows": [r1, r2, s1, *extra, s3, s4, s5, s6, s7, m1, m2, m3, c1, c2]}
    if excluded:
        out["eps_excluded"] = {str(y0): excluded}
    return out


def recon(qq, lab):
    """A net income reconciliation row's twelve-month figure (its cells: footnote letter, label, two quarters, two years), $ thousands."""
    ls = text(R[qq])[1]
    i = next(k for k in range(len(ls)) if re.match(r"^RECONCILIATION OF NET .* TO NON-GAAP NET", ls[k]))
    unit = 1 if qq == "Q4 2017" else 1000
    for ln in ls[i:]:
        cells = [c.strip() for c in ln.split("|")]
        if len(cells) == 6 and re.fullmatch(r"\([a-l]\)", cells[0]) and re.match(lab, cells[1]):
            CHECK.setdefault(R[qq], []).append(ln)
            return num(cells[4]) * unit
    raise AssertionError((qq, lab))


NI = {f: row(F[f], "Net income", anchor=ST10K, n=3)[0][0] * (1 if f == "F2017" else 1000) for f in F}
T = dict(FACTS["one_off_tests"])
T["FY2017"] = {"benefits_k": {"travel transaction tax judgment (pre-tax)": -recon("Q4 2017", "Adjustment to exclude favorable")},
               "charges_k": {"provisional net income tax expense of the Tax Act": recon("Q4 2017", "Provisional net income tax"),
                             "litigation settlement (pre-tax)": recon("Q4 2017", "Litigation settlement")}, "net_income_k": NI["F2017"]}
T["FY2018"] = {"benefits_k": {"loyalty program liability (pre-tax)": -recon("Q4 2018", "Adjustment to loyalty"),
                              "adjustment of the Tax Act expense": -recon("Q4 2018", "Provisional net income tax")},
               "charges_k": {"net unrealized losses on marketable equity securities (pre-tax)": recon("Q4 2018", "Net unrealized losses"),
                             "net travel transaction tax charge (pre-tax)": recon("Q4 2018", "Net travel transaction")}, "net_income_k": NI["F2018"]}
T["FY2019"] = {"benefits_k": {"net unrealized gains on marketable equity securities (pre-tax)": -recon("Q4 2019", "Net unrealized"),
                              "remeasurement gains on Euro debt (pre-tax)": -recon("Q4 2019", "Remeasurement"), "Tax Act": -recon("Q4 2019", "Impact of Tax Act")},
               "charges_k": {"personnel expenses of prior periods (pre-tax)": recon("Q4 2019", "Adjustment to personnel")}, "net_income_k": NI["F2019"]}
T["FY2020"] = {"benefits_k": {"net gains on marketable equity securities (pre-tax)": -recon("Q4 2020", "Net gains"), "Tax Act": -recon("Q4 2020", "Impact of Tax Act")},
               "charges_k": {"impairment of goodwill": recon("Q4 2020", "Impairment of goodwill"),
                             "impairment of investment (pre-tax)": recon("Q4 2020", "Impairment of investment"),
                             "remeasurement losses on Euro debt (pre-tax)": recon("Q4 2020", "Remeasurement"),
                             "French and Italian unrecognized tax benefits": recon("Q4 2020", "French and Italian")}, "net_income_k": NI["F2020"]}
for y in ("FY2017", "FY2018", "FY2019", "FY2020"):
    t = T[y]
    b, ch = sum(t["benefits_k"].values()), sum(t["charges_k"].values())
    t["net_income_without_k"] = round(t["net_income_k"] - b + ch, 1)
    met = ch > t["net_income_k"], b > t["net_income_without_k"]                         # the AAPL FY2002 test, its mirror
    assert met == ((True, True) if y == "FY2020" else (False, False)), (y, met)
assert T["FY2020"]["charges_k"]["impairment of goodwill"] == 1062000 and T["FY2017"]["charges_k"]["provisional net income tax expense of the Tax Act"] == 1345960
_r20 = R["Q4 2020"]
quote(_r20, "Non-GAAP net income was $4.71 per diluted share")
EXCL20 = ("excluded, a year distorted by one-off items: GAAP $1.44 a diluted share on $59M of net income, which holds a $1,062M goodwill impairment "
          "(the AAPL FY2002 test: the charge is larger than the year's net income) and, the other way, $1,811M of net gains on marketable equity securities; "
          "the release's non-GAAP $4.71 also leaves out amortization, which recurs, so no filing publishes a figure excluding only them")
PRINTS[[p["quarter"] for p in PRINTS].index("Q4 2020")]["fy_actual"].update(eps_normalized=None, excluded_note=EXCL20,
                                                                          normalization_note=f"FY20 {EXCL20}")

RECUR = ("the releases' non-GAAP net income excludes the amortization of acquired intangibles and of debt discount, which recur, so GAAP stands; ")
OLD = {2008: "2008 as the FY2009 10-K adjusts it for the convertible-note accounting; ",
       2009: "FY2009's $183.3M reversal of the tax valuation allowance is under the $306.2M of net income without it and stays in; "}
IMP16 = "FY2016 holds the $940.7M goodwill impairment, under the year's $2,135.0M net income"
TAX17 = ("FY2017 the Tax Act's $1,346.0M provisional net income tax expense, under the year's $2,340.8M net income; no filing publishes an EPS excluding "
         "only either item, so $42.65 and $46.86 stand")
_f18 = quote(F["F2018"], "which reduced the 2017 basic and diluted net income per share by $27.47 and $26.94, respectively")
_lead = "GAAP diluted EPS applicable to common stockholders, each year from the latest 10-K that reports it ({}): " + RECUR
NOTE = {
    "F2017": _lead.format("the FY2017 10-K for 2013-2017 and the FY2012-FY2016 10-Ks for 2008-2012") + OLD[2008]
             + "each year's one-off items were tested on its own 10-K: " + OLD[2009] + IMP16 + ", and " + TAX17,
    "F2018": _lead.format("the FY2018 10-K for 2014-2018 and the FY2013-FY2017 10-Ks for 2009-2013") + "each year's one-off items were tested on its own "
             "10-K: " + OLD[2009] + IMP16 + ", and " + TAX17 + f" (the Tax Act items, '{_f18}', the FY2018 10-K: a per-share effect, not an EPS without it); "
             "FY2018's $367M of net unrealized losses on marketable equity securities are under its $3,998M net income",
    "F2019": _lead.format("the FY2019 10-K for 2015-2019 and the FY2014-FY2018 10-Ks for 2010-2014") + "each year's one-off items were tested on its own "
             "10-K: " + IMP16 + ", and " + TAX17 + "; the net unrealized gains and losses on marketable equity securities ($367M of losses in FY2018, "
             "$745M of gains in FY2019) are far under each year's net income",
    "F2020": _lead.format("the FY2020 10-K for 2018-2020 and the FY2015-FY2019 10-Ks for 2011-2017") + "each year's one-off items were tested on its own "
             "10-K: " + IMP16 + ", and " + TAX17 + "; the net unrealized gains and losses on marketable equity securities ($367M of losses in FY2018, "
             "$745M of gains in FY2019) are far under each year's net income; FY2020 " + EXCL20}


def why(f, parts):
    return "'" + "' '".join(parts) + f"' (FY{f[1:]} 10-K)"


COMP = {"F2017": "The markets for the services we offer are intensely competitive, and current and new competitors can launch new services at a relatively low cost.",
        "F2018": "The markets for the services we offer are intensely competitive, constantly evolving and subject to rapid change, and current and new "
                 "competitors can launch new services at a relatively low cost."}
COMP["F2019"] = COMP["F2020"] = COMP["F2018"]
BRAND = "Booking.com is the world's leading brand for booking online accommodation reservations, based on room nights booked"
WHY = {f: why(f, [sentence(F[f], "The Company is the leader in the worldwide online accommodation reservation market") if f == "F2017" else quote(F[f], BRAND),
                  quote(F[f], COMP[f]), sentence(F[f], "As a result, sales of travel services " + ("decline" if f == "F2020" else "tend to decline"))]
                 + ([sentence(F[f], "The COVID-19 pandemic has materially adversely affected, and may further adversely impact, our business and financial")]
                    if f == "F2020" else []))
       for f in F}
for f in F:
    assert "cyclical" not in text(F[f])[0].lower(), f          # no 10-K calls the business cyclical: DURABLE
CR = {f: "'" + "' '".join(quote(F[f], q) for q in qs) + f"' (FY{f[1:]} 10-K); no dividend" for f, qs in (
    ("F2017", ["As of December 31, 2017, the Company had a remaining authorization of $2.4 billion to purchase its common stock.",
               "In the first quarter of 2018, our Board of Directors authorized an additional program to repurchase up to $8.0 billion of our common stock."]),
    ("F2018", ["At December 31, 2018, we had a remaining aggregate amount of $4.5 billion authorized by our Board of Directors to repurchase our common stock."]),
    ("F2019", ["At December 31, 2019, we had a remaining aggregate amount of $11.5 billion authorized by our Board of Directors to repurchase our common stock."]),
    ("F2020", ["At December 31, 2020, we had a remaining aggregate amount of $10.4 billion authorized by our Board of Directors to repurchase our common stock.",
               "Suspended general share repurchases"]))}
BIZ = "online travel: accommodation, rental car, airline ticket and restaurant reservations, travel meta-search"
V = [vintage(f, NOTE[f], WHY[f], BIZ, CR[f], EXCL20 if f == "F2020" else None) for f in F]
assert V[0]["eps_normalized"] == {"2008": 3.74, "2009": 9.88, "2010": 10.35, "2011": 20.63, "2012": 27.66, "2013": 36.11, "2014": 45.67, "2015": 49.45,
                                  "2016": 42.65, "2017": 46.86}
assert V[2]["eps_normalized"] == {"2010": 10.35, "2011": 20.63, "2012": 27.66, "2013": 36.11, "2014": 45.67, "2015": 49.45, "2016": 42.65, "2017": 46.86,
                                  "2018": 83.26, "2019": 111.82}
assert V[3]["eps_normalized"] == {y: x for y, x in V[2]["eps_normalized"].items() if y != "2010"} and "2020" in V[3]["revenue_usd_b"]

# ── the readings of the live themes, each vintage's own words (EV from 2020-01-01, CRYPTO from 2020-10-21, the others as before) ──
low = {f: text(F[f])[0].lower() for f in F}
count = lambda f, w: len(re.findall(w, low[f]))
for f, v in zip(F, V):
    doc = v["vintage"]
    cloud = quote(F[f], "New developments in other areas, such as cloud computing, could make entering our markets easier for competitors due to lower upfront "
                        "technology costs.")
    reads = {"CLOUD": f"its {doc} names cloud computing among its own costs and as what may let competitors in ('{cloud}')" if f != "F2017" else
             f"its {doc} names cloud computing only as what may let competitors in ('{cloud}')"}
    assert count(f, "cloud") == 1 if f == "F2017" else count(f, "cloud") > 1, (f, count(f, "cloud"))
    reads["ECOMMERCE"] = (f"the company is itself an e-commerce seller of reservations: its {doc} says its brands '"
                          + quote(F[f], "have established widely used and recognized e-commerce brands through marketing and promotional campaigns") + "'")
    assert count(f, "streaming") == 0 and count(f, r"pay[- ]tv|cord[- ]cut") == 0, f
    assert count(f, r"decarboni[sz]|greenhouse|carbon|fossil|energy transition") == 0, f
    reads["STREAMING"] = f"its {doc} does not name streaming"
    reads["ENERGY_TRANSITION"] = f"its {doc} does not name carbon or decarbonisation"
    if f != "F2017":
        assert count(f, r"electric (vehicle|car)|battery") == 0, f
        reads["EV"] = f"its {doc} does not name electric vehicles"
    if f in ("F2019", "F2020"):
        assert count(f, r"crypto|blockchain|bitcoin|digital currenc|virtual currenc") == 0, f
        reads["CRYPTO"] = f"its {doc} does not name crypto-currencies"
    v["theme_reads"] = reads

FACTS["_doc"] = FACTS["_doc"].replace("The Priceline Group Inc. from 2014-04-01 (Nasdaq: PCLN, CIK 1075531)", "The Priceline Group Inc. from 2014-04-01, Booking "
                                      "Holdings Inc. from 2018-02-21 (Nasdaq: PCLN, BKNG from 2018-02-27, CIK 1075531)").replace(
                                      "and gen_bkng_2014.py (2014-2017) from", "gen_bkng_2014.py (2014-2017) and gen_bkng_2018.py (2018-2021) from").replace(
                                      "(2010-2013) gen", "(2010-2013), gen")
assert "gen_bkng_2018.py" in FACTS["_doc"] and "Booking Holdings Inc." in FACTS["_doc"].replace("Booking \nHoldings", "Booking Holdings"), FACTS["_doc"]
FACTS["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] += V
FACTS["prints"] += PRINTS
FACTS["guides"] += GUIDES
FACTS["buyback_programs"] += BUYBACKS
FACTS["company_names"] += NAMES
FACTS["one_off_tests"] = T
out = A.out or SHEET
with open(out, "w", encoding="utf-8") as fh:
    json.dump(FACTS, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_bkng_2018.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if __name__ == "__main__":
    print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
          f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}; quarterly price ranges matched: {RANGE_CHECKS}")
    for p in PRINTS:
        g = next((x for x in GUIDES if x["doc"] == f"{p['quarter']} release"), None)
        print(p["quarter"], p["published"], p["release_time"].split(":")[0], "last day of its week" if p["last_day_of_week"] else "", *(p[k] for k in (
            "sales_pct", "seq_pct", "bookings_pct", "nights_pct", "gross_margin_bp", "adv_gap", "op_margin_bp", "eps_q", "cash_b", "debt_b")),
              (g["quarter"], g["yoy_pct"], g["display"][:60]) if g else "no guide")
