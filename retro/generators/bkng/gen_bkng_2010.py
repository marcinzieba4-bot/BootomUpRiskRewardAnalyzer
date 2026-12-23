#!/usr/bin/env python3
"""Extend retro/facts/BKNG.json to 2010-2013 from priceline.com Incorporated's own filings.

Runs gen_bkng.py first (the 2008-2009 sheet, rebuilt from the filings), asserts that the committed sheet still holds every one of those
facts unchanged, and appends the facts published from 2010-01-01 to 2013-12-31: the releases of Q4 2009 to Q3 2013, the FY2009-FY2012
10-Ks, the next-quarter revenue guides, the repurchase authorizations and the closing of the KAYAK merger. The helpers (rows by label,
quotations asserted verbatim, the acceptance-time rule) are gen_bkng.py's own. Only filings accepted on or before 2013-12-31 are read.

    python3 retro/tools/edgar.py index 1075531 <dir>
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2006-10-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 1999-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 424B4

    python3 -I retro/generators/bkng/gen_bkng_2010.py --filings <dir> [--out retro/facts/BKNG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bkng_2010.json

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

# ── the 2008-2009 sheet, rebuilt by its own generator into a temporary file ──
_tmp = tempfile.mkdtemp()
_argv, sys.argv = sys.argv, ["gen_bkng.py", "--filings", SP, "--out", os.path.join(_tmp, "b.json"), "--checklist", os.path.join(_tmp, "c.json")]
_spec = importlib.util.spec_from_file_location("gen_bkng", os.path.join(HERE, "gen_bkng.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
sys.argv = _argv
with open(os.path.join(_tmp, "b.json"), encoding="utf-8") as fh:
    FACTS = json.load(fh)
G.CUT = "2013-12-31"
G.CHECK.clear()             # this batch's own checklist
OLD_CUT = "2009-12-31"


def upto(sheet, cut):
    """The sheet's facts published by `cut` (the undated blocks whole), to compare two states of it."""
    out = {}
    for k, v in sheet.items():
        if k == "sources":
            out[k] = {s: x for s, x in v.items() if x["published"] <= cut}
        elif k in ("history_vintages", "prints", "guides", "guidance_policy", "buyback_programs", "company_names", "dividends", "splits"):
            out[k] = [x for x in v if x["published"] <= cut]
        elif k == "one_off_tests":
            out[k] = {y: x for y, x in v.items() if y in ("FY2005", "FY2006", "FY2007")}
        elif k != "_doc":
            out[k] = v
    return {k: v for k, v in out.items() if v or k in FACTS}


with open(SHEET, encoding="utf-8") as fh:
    assert upto(json.load(fh), OLD_CUT) == upto(FACTS, OLD_CUT), "a fact of 2008-2009 differs from the committed sheet"

text, quote, row, rows, num, pub, src, pct1, sentence = (G.text, G.quote, G.row, G.rows, G.num, G.pub, G.src, G.pct1, G.sentence)
SOURCES, TDAYS, CLOSE, CHECK = G.SOURCES, G.TDAYS, G.CLOSE, G.CHECK

# ── sources, in the order they were published ──
ACC = {"F2009": "0001104659-10-008002", "F2010": "0001104659-11-010302", "F2011": "0001075531-12-000005", "F2012": "0001075531-13-000011"}
REL = {"Q4 2009": ("0001104659-10-007805", "PC19"), "Q1 2010": ("0001104659-10-027559", "PC22"), "Q2 2010": ("0001104659-10-041701", "PC23"),
       "Q3 2010": ("0001104659-10-057328", "PC24"), "Q4 2010": ("0001104659-11-010304", "PC26"), "Q1 2011": ("0001104659-11-026648", "PC27"),
       "Q2 2011": ("0001104659-11-044135", "PC28"), "Q3 2011": ("0001104659-11-062138", "PC29"), "Q4 2011": ("0001075531-12-000008", "PC31"),
       "Q1 2012": ("0001075531-12-000028", "PC33"), "Q2 2012": ("0001075531-12-000038", "PC34"), "Q3 2012": ("0001075531-12-000049", "PC35"),
       "Q4 2012": ("0001075531-13-000010", "PC37"), "Q1 2013": ("0001075531-13-000026", "PC38"), "Q2 2013": ("0001075531-13-000044", "PC41"),
       "Q3 2013": ("0001075531-13-000051", "PC42")}
SID = {k: src(s, ACC[k], f"priceline.com FY{k[1:]} 10-K", f"history vintage FY{k[1:]}; the 'why'")
       for k, s in (("F2009", "PC20"), ("F2010", "PC25"), ("F2011", "PC30"), ("F2012", "PC36"))}
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"priceline.com {qq} earnings release (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet, statistical data (gross bookings, room nights), guidance")
BB = {"PC21": "0001104659-10-012198", "PC32": "0001075531-12-000010", "PC40": "0001075531-13-000032"}
for sid, acc in BB.items():
    src(sid, acc, "priceline.com press release on a share repurchase authorization (8-K, exhibit 99.1)", "the repurchase authorization")
KAYAK = src("PC39", "0001075531-13-000030", "priceline.com 8-K on the completion of the KAYAK merger", "the closing of the KAYAK merger")
D = {k: G.path(a, "10-K__*.rows.txt") for k, a in ACC.items()}
R = {qq: G.path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
B8 = {qq: G.path(acc, "8-K__*.rows.txt") for qq, (acc, _) in REL.items()}
order = [SOURCES[f"PC{i}"]["published"] for i in range(19, 43)]
assert order == sorted(order), order

# ── prices as traded: the closing prices the 8-Ks state, and the 10-Ks' quarterly high and low sales prices ──
fx = G.fx
assert G.retro_tool.split_factor(G.chart, "2013-12-31") == fx          # no split in the price data from 2008 to 2013
PRICE_CHECKS = {}
for qq in REL:
    m = re.search(r"([A-Z][a-z]+ \d+, 201\d) closing stock price(?: of \$([\d.]+\d))?", text(B8[qq])[0])
    if m and m.group(2):
        d = dt.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
        quote(B8[qq], m.group(0))
        assert abs(round(CLOSE[d] * fx, 2) - float(m.group(2))) < 0.011, (qq, d, CLOSE[d] * fx, m.group(2))
        PRICE_CHECKS[d] = float(m.group(2))
assert len(PRICE_CHECKS) == 11, PRICE_CHECKS
_q = G.chart["indicators"]["quote"][0]
HILO = {dt.datetime.fromtimestamp(t + G.off, dt.timezone.utc).date().isoformat(): (h * fx, lo * fx)
        for t, h, lo in zip(G.chart["timestamp"], _q["high"], _q["low"]) if h is not None}
RANGE_CHECKS = 0
for f, p in D.items():
    y = int(f[1:])
    for i, n in enumerate(("First", "Second", "Third", "Fourth")):
        hi, lo = row(p, f"{n} Quarter", n=2)[0]
        span = [v for d, v in HILO.items() if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == i]
        got = max(v[0] for v in span), min(v[1] for v in span)
        assert abs(got[0] / hi - 1) < 0.02 and abs(got[1] / lo - 1) < 0.02, (f, n, got, hi, lo)
        RANGE_CHECKS += 1

# ── the prints ──
PRE = r"^(priceline\.com Incorporated)?(UNAUDITED )?CONSOLIDATED "
STMT, BAL = PRE + "STATEMENTS OF OPERATIONS", PRE + "BALANCE SHEETS"
EPS_L = r"Net income (applicable to common stockholders )?per diluted common share"


def stats(p):
    """The statistical data by quarter label ('1Q10'), as gen_bkng.py reads them; the release says whether they are in thousands or millions."""
    lines = text(p)[1]
    # the quarters stand on the 'Gross Bookings' line, or (2010's second and third quarters) on the line above it
    i = next(k for k in range(len(lines)) if re.match(r"^(Gross Bookings\*? \| )?[1-4]Q\d\d \| [1-4]Q\d\d", lines[k]))
    cols = [c.strip() for c in lines[i].split("|") if not c.startswith("Gross")]
    CHECK.setdefault(p, []).append(lines[i])
    unit = next(m.group(1) for m in (re.search(r"In (thousands|millions)", ln) for ln in reversed(lines[:i])) if m)
    out = {"cols": cols, "rows": [], "millions": unit == "millions"}

    def take(key, label, start):
        for k in range(start, len(lines)):
            cells = [c.strip() for c in lines[k].split("|")]
            if re.fullmatch(label, cells[0]) and len(cells) == len(cols) + 1:
                CHECK.setdefault(p, []).append(lines[k])
                out[key] = dict(zip(cols, [num(c) for c in cells[1:]]))
                out["rows"].append(lines[k])
                return k
        raise AssertionError((p, label))
    k = take("bookings", "Total", i)
    take("intl", r"International\*{0,2}", i)
    y = next(j for j in range(k, len(lines)) if re.match(r"(Gross Bookings )?Year/Year Growth", lines[j]))
    j = take("intl_pct", "International", y)
    take("intl_lc", r"excluding F/X impact", j)
    take("total_pct", "Total", y)
    k = take("nights", "Hotel Room-Nights", y)
    take("nights_pct", "Year/Year Growth", k)
    take("revenue", "Revenue", k)
    return out


def note_text(qq, p):
    if qq == "Q4 2009":
        return [f"'{sentence(p, 'GAAP net income for 2009 was positively affected')}' (the release)"]
    if qq == "Q3 2010":
        return [f"'{sentence(p, 'Net income for the 3rd quarter 2009 was positively affected')}' (the release)"]
    if qq == "Q4 2010":
        return [f"'{sentence(p, 'Net income for the full-year 2009 was positively affected')}' (the release)"]
    if qq in ("Q2 2013", "Q3 2013"):
        k = G.path("0001075531-13-000030", "8-K__*.rows.txt")
        q1 = quote(k, "completed the merger contemplated by the Agreement and Plan of Merger by and among priceline.com, KAYAK, and Merger Sub, "
                      "dated as of November 8, 2012")
        return [f"the figures include KAYAK from its closing: 'On May 21, 2013, priceline.com Incorporated ... {q1}' (the 8-K of that day); "
                f"'{sentence(p, 'KAYAK is a leading travel meta-search service')}' (the release)"]
    return []


quote(G.path("0001075531-13-000030", "8-K__*.rows.txt"), "On May 21, 2013, priceline.com Incorporated")
PREV = {p["quarter"]: p["raw"]["sales_k"] for p in FACTS["prints"]}
PRINTS = []
for qq, (acc, sid) in REL.items():
    q, fy = int(qq[1]), int(qq[3:])
    p = R[qq]
    pubd, when = pub(acc)
    st = stats(p)
    c, ya, pq = f"{q}Q{fy % 100:02d}", f"{q}Q{fy % 100 - 1:02d}", (f"{q - 1}Q{fy % 100:02d}" if q > 1 else f"4Q{fy % 100 - 1:02d}")
    assert st["cols"][-1] == c, (qq, st["cols"])
    mm = st["millions"]
    assert mm == (pubd >= "2010-11-01"), (qq, mm)       # in thousands to the Q2 2010 release, in millions after
    k = 1000 if mm else 1                          # the statistical data to $ thousands and thousands of nights
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if re.search(STMT, lines[j]))
    hdr = [ln for ln in lines[i + 1:i + 9] if re.search(r"Months Ended|Year Ended|^September, 30|Adjusted|^\d{4}|^" + G.MONTH[q], ln)]
    # the current quarter is the first column, the year-ago quarter the second
    assert "Three Months Ended" in " ".join(hdr) and any(re.match(rf"^{fy} \| ({fy - 1}|As Adjusted)", h) for h in hdr), (qq, hdr)
    CHECK.setdefault(p, []).extend(hdr)
    g = lambda lab: row(p, lab, anchor=STMT)
    s = {"rev": g("Total revenues"), "cost": g("Cost of revenues"), "gp": g("Gross profit"),
         "adv_off": g("Advertising [–—-] Offline"), "adv_on": g("Advertising [–—-] Online"), "oi": g("Operating income"),
         "pti": g(r"Earnings before income taxes.*"), "tax": g(r"Income tax .*"), "eps": g(EPS_L),
         "shares": g("Weighted average number of diluted common shares outstanding"),
         "cash": row(p, "Cash and cash equivalents", anchor=BAL), "sti": row(p, "Short-term investments", anchor=BAL)}
    # every 'Convertible debt' row of the balance sheet, as the 2009 prints take them: the liabilities' and, for notes the holders may
    # convert, the rest of their principal below 'Total liabilities'
    debt = rows(p, "Convertible debt", anchor=BAL, stop=STMT)
    assert 1 <= len(debt) <= 3, (qq, debt)
    for _, ln in debt:
        CHECK.setdefault(p, []).append(ln)
    v = lambda key, j=0: s[key][0][j]
    near = lambda a, b: abs(a - b) <= (50.001 if mm else 0)       # the statistical data round revenue to $0.1 million
    assert near(v("rev"), st["revenue"][c] * k) and near(v("rev", 1), st["revenue"][ya] * k), qq
    assert near(PREV[f"Q{pq[0]} 20{pq[2:]}"], st["revenue"][pq] * k), (qq, "the quarter before differs from its own release")
    PREV[qq] = v("rev")
    raw = {"sales_k": v("rev"), "sales_prior_k": v("rev", 1), "sales_prev_q_k": PREV[f"Q{pq[0]} 20{pq[2:]}"], "gross_profit_k": v("gp"),
           "gross_profit_prior_k": v("gp", 1), "op_income_k": v("oi"), "op_income_prior_k": v("oi", 1), "pretax_k": v("pti"),
           "advertising_k": v("adv_off") + v("adv_on"), "advertising_prior_k": v("adv_off", 1) + v("adv_on", 1),
           "bookings_k": round(st["bookings"][c] * k, 1), "bookings_prior_k": round(st["bookings"][ya] * k, 1),
           "nights_k": round(st["nights"][c] * k, 1), "nights_prior_k": round(st["nights"][ya] * k, 1),
           "intl_bookings_k": round(st["intl"][c] * k, 1), "cash_k": v("cash"), "sti_k": v("sti"),
           "convertible_debt_k": sum(x[0][0] for x in debt)}
    if mm:     # levels rounded to $1 million and 0.1 million nights: the growth rates are the release's own (as rule T reads a 10-K's)
        raw["bookings_stated_pct"], raw["nights_stated_pct"] = st["total_pct"][c], st["nights_pct"][c]
    b_pct = raw.get("bookings_stated_pct", pct1(raw["bookings_prior_k"], raw["bookings_k"]))
    n_pct = raw.get("nights_stated_pct", pct1(raw["nights_prior_k"], raw["nights_k"]))
    assert abs(pct1(raw["bookings_prior_k"], raw["bookings_k"]) - st["total_pct"][c]) < 0.11, qq
    assert abs(pct1(raw["nights_prior_k"], raw["nights_k"]) - st["nights_pct"][c]) < (0.65 if mm else 0.11), qq
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    adv, gpg = G.pct(raw["advertising_prior_k"], raw["advertising_k"]), G.pct(raw["gross_profit_prior_k"], raw["gross_profit_k"])
    m = re.search(r"NORWALK, Conn\., ([A-Z][a-z]+\.? \d+)(, \d{4})?", text(p)[0])
    quote(p, m.group(0))
    rel_day = m.group(1) + (m.group(2) or f", {pubd[:4]}")
    rd = dt.datetime.strptime(rel_day.replace(".", ""), "%B %d, %Y" if m.group(2) else "%b %d, %Y").date()
    week = lambda d: dt.date.fromisoformat(d).isocalendar()[:2]
    last_of_week = not any(d > pubd and week(d) == week(pubd) for d in TDAYS)
    part = when.split(", ", 1)[1]
    release_time = (f"{'before the open' if 'before the open' in part else 'during the session' if 'session' in part else 'after the close'}: "
                    f"8-K {when.split(',')[0]}, the release dated {rel_day}")
    if "after the close" in part:
        release_time += f"; public before the open of the next trading day {pubd}"
    words = "pro forma" if "Pro forma net income" in text(p)[0] else "non-GAAP"
    lvl = (lambda x: f"${x / 1000:,.0f}M") if mm else (lambda x: f"${x / 1000:,.1f}M")
    nts = (lambda x: f"{x / 1000:,.1f}M") if mm else (lambda x: f"{x / 1000:,.3f}M")
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{rd:%b %d}", "release_time": release_time,
          "last_day_of_week": last_of_week, "period_end": f"{fy}-{G.ENDS[q]}", "raw": raw,
          "rows": {**{key: x[1] for key, x in s.items()}, "convertible_debt": [x[1] for x in debt], "statistics": st["rows"]}, "header": hdr,
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]), "bookings_b": round(raw["bookings_k"] / 1e6, 4),
          "bookings_pct": b_pct, "intl_pct": st["intl_pct"][c], "intl_lc_pct": st["intl_lc"][c],
          "nights_m": round(raw["nights_k"] / 1000, 3), "nights_pct": n_pct,
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1),
          "adv_pct": round(adv, 1), "gp_pct": round(gpg, 1),
          "adv_gap": round((raw["advertising_k"] / raw["advertising_prior_k"] - raw["gross_profit_k"] / raw["gross_profit_prior_k"]) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": round(v("shares") / 1000, 3), "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "debt_b": round(raw["convertible_debt_k"] / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before; gross profit ${raw['gross_profit_k'] / 1000:,.1f}M vs "
                         f"${raw['gross_profit_prior_k'] / 1000:,.1f}M"),
          "volume_note": (f"gross bookings {lvl(raw['bookings_k'])} vs {lvl(raw['bookings_prior_k'])} (international "
                          f"{st['intl_pct'][c]:+.1f}%, {st['intl_lc'][c]:+.1f}% excluding the currency impact, as the release states them); hotel "
                          f"room-nights {nts(raw['nights_k'])} vs {nts(raw['nights_prior_k'])}"
                          + (" (levels as the release rounds them; the growth rates are the release's own)" if mm else "")),
          "adv_note": (f"advertising (offline and online) ${raw['advertising_k'] / 1000:,.1f}M vs ${raw['advertising_prior_k'] / 1000:,.1f}M"),
          "eps_note": (f"GAAP diluted EPS ${v('eps'):.2f} vs ${v('eps', 1):.2f}"
                       + (" (the year-ago quarter as adjusted for FSP APB 14-1, the release's own column)" if fy == 2009 else "")
                       + f"; the release's {words} net income excludes stock-based compensation and amortization, which recur, so GAAP is used"),
          "shares_note": f"diluted shares {v('shares') / 1000:,.1f}M", "next_print": G.NEXT[q].format(fy + (q == 4))}
    notes = note_text(qq, p)
    if notes:
        pr["note"] = "; ".join(notes)
    if qq in ("Q2 2013", "Q3 2013"):
        pr["extra_sources"] = [KAYAK]
    if q == 3:
        pr["ytd_eps"] = v("eps", 2)
        assert len(s["eps"][0]) == 4
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a, a0 = (lambda key: s[key][0][2]), (lambda key: s[key][0][3])
        y2 = f"FY{fy % 100:02d}"
        yr = lambda y: sum(st["bookings"][f"{n}Q{y % 100:02d}"] for n in (1, 2, 3, 4))
        exp = -a("tax") if fy < 2012 else a("tax")             # the FY2012 release prints the expense without parentheses
        assert ("(expense)" in s["tax"][1] or fy == 2011) == (fy < 2012), s["tax"][1]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"{y2} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"{y2} operating income ${a('oi') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"{y2} earnings before income taxes ${a('pti') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "gross_margin": round(a("gp") / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "bookings_growth": pct1(yr(fy - 1), yr(fy)), "tax_rate": round(exp / a("pti") + 0.0, 3),
            "tax_note": f"{y2} income tax {'benefit' if exp < 0 else 'expense'} ${abs(exp) / 1000:,.1f}M / pre-tax ${a('pti') / 1000:,.1f}M",
            "rows": [s[key][1] for key in ("rev", "gp", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)

# ── guides: the next quarter's revenue growth (no release of the range states a fiscal-year figure) ──
HEAD = r"targeting the following for (?:the )?|provided the following guidance for (?:the )?"
GUIDES = []
for qq, (acc, sid) in REL.items():
    p, pubd = R[qq], pub(acc)[0]
    q, fy = int(qq[1]), int(qq[3:])
    gq = f"Q{q % 4 + 1} {fy + (q == 4)}"
    L = text(p)[1]
    j = next(k for k in range(len(L)) if re.search(HEAD, L[k]))
    want = f"{ {'1': '1st', '2': '2nd', '3': '3rd', '4': '4th'}[gq[1]]} quarter {gq[3:]}"
    m = re.search(rf"({HEAD}){want}", L[j])
    assert m, (qq, L[j][-200:])
    quote(p, m.group(0))
    bs = []
    for ln in L[j + 1:]:
        if re.search(r"guidance for the|^The Company|^The above targets", re.sub(r"^[·•]( \|)?\s*", "", ln)):
            break
        if re.fullmatch(r"\d+( of \d+)?", ln.strip()):         # a page number inside the list
            continue
        if re.match(r"^[·•]", ln):
            bs.append([re.sub(r"^[·•]( \|)?\s*", "", ln).strip()])
        else:                                                   # a bullet that runs over the page break
            assert ln[0].islower(), (qq, ln)
            bs[-1].append(ln.strip())
    for b in bs:
        for part in b:
            quote(p, part)
    bs = [" ".join(b) for b in bs]
    rev = [b for b in bs if b.startswith("Year-over-year increase in revenue of approximately")]
    assert len(rev) == 1 and 7 <= len(bs) <= 8, (qq, bs)
    gaap = next(sentence(p, x) for x in ("On a per share basis, the Company estimates GAAP net income of",
                                         "On a per share basis, the Group estimates GAAP net income of",
                                         "The Group estimates GAAP net income per diluted share") if x in text(p)[0])
    assert want in gaap, (qq, gaap)
    assert not re.search(r"full[- ]year \d{4}", gaap) and not any(re.match(r"^For (the )?full[- ]year \d{4}, .*(target|guid|expect)", x) for x in L), qq
    others = [b.rstrip(" .") for b in bs if b != rev[0]]
    GUIDES.append({"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": f"{qq} release", "quarter": gq, "growth_stated": True,
                   "yoy_pct": G.rng(rev[0]), "quote": rev[0].rstrip(" ."), "display": "; ".join(others) + f"; '{gaap}'"})

# ── history vintages ──
F = D
EARLIER = {int(v["fy_label"][2:]): v for v in FACTS["history_vintages"]}
EPS, REVS, SHS = {}, {}, {}               # per 10-K: fiscal year -> value, from the 10-K that reports it
_v08 = FACTS["history_vintages"][-1]
SHS["PC15"] = {int(y): x for y, x in _v08["diluted_shares_m"].items()}


def tax_sign(f, v):
    return -v if f != "F2012" else v          # the FY2012 10-K prints the expense without parentheses


def pick(tab, upto_sid, y):
    """A year's value from the latest 10-K, up to the vintage's own, that reports it."""
    for sid in reversed(list(tab)):
        if int(sid[2:]) <= int(upto_sid[2:]) and y in tab[sid]:
            return tab[sid][y], sid
    raise AssertionError((upto_sid, y))


def vintage(f, note, why, business, cash_return):
    p, sid = F[f], SID[f]
    y0 = int(f[1:])
    fyl, doc = f"FY{f[3:]}", f"FY{f[1:]} 10-K"
    cols = [y0 - i for i in range(5)]
    head = next(ln for ln in text(p)[1] if re.match(rf"^{y0} \| {y0 - 1}( As Adjusted)? \| {y0 - 2}", ln) and ln.count("|") == 4)
    CHECK.setdefault(p, []).append(head)
    rev, r1 = row(p, "Total revenues", n=5)
    eps, r2 = row(p, G.EPS_SEL, n=5)
    st = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
    g = lambda lab, n=3: row(p, lab, anchor=st, n=n)
    srev, s1 = g("Total revenues")
    sgp, s2 = g("Gross profit")
    soi, s3 = g("Operating income")
    spt, s4 = g("Earnings before income taxes.*")
    stx, s5 = g("Income tax .*")
    ssh, s6 = g("Weighted average number of diluted common shares outstanding")
    seps, s7 = g("Net income applicable to common stockholders per diluted common share")
    typo = f == "F2012"                       # two extraneous amounts between the 2012 and 2011 columns of the two rows (see the note)
    mer, m1 = g("Merchant revenues", 4 if typo else 3)
    age, m2 = g("Agency revenues", 4 if typo else 3)
    oth, m3 = g("Other revenues")
    if typo:
        assert mer[1] == mer[2] * 1000 and age[1] == age[2] * 1000
        mer, age = [mer[0], *mer[2:]], [age[0], *age[2:]]
    assert mer[0] + age[0] + oth[0] == srev[0] and mer[1] + age[1] + oth[1] == srev[1], f
    cfo, c1 = row(p, "Net cash provided by operating activities", n=3)
    cap, c2 = row(p, "Additions to property and equipment", n=3)
    assert srev == rev[:3] and seps == eps[:3], f
    m = re.search(rf"Gross bookings increased by ([\d.]+)% for the year ended December 31, {y0}", text(p)[0])
    quote(p, m.group(0))
    EPS[sid] = dict(zip(cols, eps))
    REVS[sid] = dict(zip(cols, rev))
    SHS[sid] = {y0 - i: round(ssh[i] / 1000, 3) for i in range(3)}
    years = range(2006, y0 + 1)
    ep, rv, sh = ({y: pick(t, sid, y) for y in years} for t in (EPS, REVS, SHS))
    used = sorted({x[1] for d in (ep, rv, sh) for x in d.values()}, key=lambda x: -int(x[2:]))
    assert used[0] == sid
    tx = tax_sign(f, stx[0])
    lq = next(x for x in ("Our common stock is quoted on the NASDAQ Global Select Market under the symbol “PCLN.”",
                          'Our common stock is quoted on the NASDAQ Global Select Market under the symbol "PCLN."') if x in text(p)[0])
    return {
        "published": SOURCES[sid]["published"], "vintage": doc, "sources": used, "fiscal_year": "ends December 31",
        "company": "priceline.com Incorporated", "exchange": "NASDAQ Global Select Market", "symbol": "PCLN", "listing_quote": quote(p, lq),
        "fy_label": fyl, "eps_normalized": {str(y): ep[y][0] for y in years}, "eps_sources": {str(y): ep[y][1] for y in years},
        "eps_first_excluded": {"2005": G.EXCL05}, "pe_window_start": "2006-01-01", "normalization": note,
        "revenue_usd_b": {str(y): round(rv[y][0] / 1e6, 6) for y in years},
        "diluted_shares_m": {str(y): sh[y][0] for y in years}, "shares_sources": {str(y): sh[y][1] for y in years},
        "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_op_margin_note": f"{fyl} operating income ${soi[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({doc})",
        "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_pretax_margin_note": f"{fyl} earnings before income taxes ${spt[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({doc})",
        "prev_fy_gross_margin": round(sgp[0] / srev[0] * 100 + 0.0, 2), "prev_fy_sales_growth": pct1(srev[1], srev[0]),
        "prev_fy_bookings_growth": float(m.group(1)), "tax_rate": round(tx / spt[0] + 0.0, 3),
        "tax_note": f"{fyl} income tax {'benefit' if tx < 0 else 'expense'} ${abs(tx) / 1000:,.1f}M / pre-tax ${spt[0] / 1000:,.1f}M ({doc})",
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "why": why, "business_line": business,
        "fcf_b": round((cfo[0] + cap[0]) / 1e6, 4), "fcf_label": fyl,
        "fcf_note": f"operating cash ${cfo[0] / 1000:,.1f}M less additions to property and equipment ${-cap[0] / 1000:,.1f}M, {doc}",
        "dividend_annual": 0.0,
        "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends on our capital stock since our inception and do "
                                              "not expect to pay any cash dividends for the foreseeable future.") + f"' ({doc})",
        "groups": [["Merchant revenues", round(mer[0] / 1e6, 4), pct1(mer[1], mer[0])],
                   ["Agency revenues", round(age[0] / 1e6, 4), pct1(age[1], age[0])],
                   ["Other revenues", round(oth[0] / 1e6, 4), pct1(oth[1], oth[0])]],
        "groups_basis": f"{fyl} revenues ({doc}: merchant, agency and other), growth on the year before",
        "cash_return_text": cash_return, "rows": [r1, r2, s1, s2, s3, s4, s5, s6, s7, m1, m2, m3, c1, c2]}


ADJ = quote(F["F2009"], "On January 1, 2009, we adopted a new accounting standard that impacts the accounting for convertible debt that may be settled in cash.")
BASIS = ("GAAP diluted EPS applicable to common stockholders, each year from the latest 10-K that reports it ({}): the releases' {} net "
         "income excludes stock-based compensation and the amortization of acquired intangibles, which recur, so GAAP stands; 2006-2008 as the "
         "FY2009 10-K adjusts them ('" + ADJ + "'); each year's one-off items were tested on its own 10-K: FY2006's and FY2007's stay in, and "
         "FY2009's $183.3M reversal of the tax valuation allowance is under the $306.2M of net income without it and stays in")
NOTE = {"F2009": BASIS.format("the FY2009 10-K for 2006-2009", "pro forma"),
        "F2010": BASIS.format("the FY2010 10-K for 2006-2010", "non-GAAP") + "; FY2010 has no one-off item of any size",
        "F2011": BASIS.format("the FY2011 10-K for 2007-2011, the FY2010 10-K for 2006", "non-GAAP") + "; FY2010 and FY2011 have no one-off item of "
                                                                                                   "any size",
        "F2012": BASIS.format("the FY2012 10-K for 2008-2012, the FY2011 10-K for 2007, the FY2010 10-K for 2006", "non-GAAP")
        + "; FY2010-FY2012 have no one-off item of any size"}


def why(f, starts):
    return "'" + "' '".join(sentence(F[f], x) for x in starts) + f"' (FY{f[1:]} 10-K)"


LEAD, SALES = "We are a leading online travel company", "As a result, sales of travel services tend to decline"
WHY = {"F2009": why("F2009", [LEAD, "The market for the services we offer is intensely competitive", "As a result, sales of leisure travel services tend",
                              "Accordingly, the current worldwide recession has led"]),
       "F2010": why("F2010", [LEAD, "The market for the services we offer is intensely competitive", SALES, "Accordingly, the recent worldwide recession led"]),
       "F2011": why("F2011", [LEAD, "The market for the services we offer is intensely competitive", SALES, "Accordingly, the recent worldwide recession led"]),
       "F2012": why("F2012", [LEAD, "The market for the travel reservation services we offer is intensely competitive", SALES,
                              "Accordingly, the recent worldwide recession led"])}
for f in F:
    assert "cyclical" not in text(F[f])[0].lower(), f          # no 10-K calls the business cyclical: DURABLE
# CLOUD is live from 2012-10-30: neither vintage in force from that date names cloud computing (the only 'cloud' of the FY2010 10-K is ash)
for f in ("F2011", "F2012"):
    assert "cloud" not in text(F[f])[0].lower(), f
CR = {f: "'" + quote(F[f], q) + f"' (FY{f[1:]} 10-K); no dividend" for f, q in (
    ("F2009", "in the third quarter of 2006, the Company’s Board of Directors authorized the repurchase of up to an additional $150 million of the "
              "Company’s common stock"),
    ("F2010", "As of December 31, 2010, we have a remaining authorization to repurchase $459.2 million of our common stock."),
    ("F2011", "As of December 31, 2011, we have a remaining authorization from our Board of Directors to repurchase $459.2 million of our common stock."),
    ("F2012", "As of December 31, 2012, we had remaining authorizations from our Board of Directors to repurchase $459.2 million of our common stock."))}
BIZ = {"F2009": "online travel: hotel rooms, rental cars, airline tickets, vacation packages",
       "F2010": "online travel: hotel rooms, rental cars, airline tickets, vacation packages",
       "F2011": "online travel: hotel rooms, rental cars, airline tickets, vacation packages",
       "F2012": "online travel: hotel and accommodation reservations, rental cars, airline tickets, vacation packages"}
V = [vintage(f, NOTE[f], WHY[f], BIZ[f], CR[f]) for f in F]
V[-1]["groups_basis"] = V[-1]["groups_basis"].replace("growth on the year before", "growth on the year before; the statement prints an extraneous "
                                                      "amount in two rows, left out here")
READS = {"FY2011 10-K": "F2011", "FY2012 10-K": "F2012"}
for v in V:
    if v["vintage"] in READS:
        v["theme_reads"] = {"CLOUD": f"its {v['vintage']} does not name cloud computing"}
assert V[0]["eps_normalized"] == {"2006": 1.61, "2007": 3.05, "2008": 3.74, "2009": 9.88} and V[0]["diluted_shares_m"]["2006"] == 44.722
assert V[-1]["eps_normalized"] == {"2006": 1.61, "2007": 3.05, "2008": 3.74, "2009": 9.88, "2010": 10.35, "2011": 20.63, "2012": 27.66}

# ── the repurchase authorizations between two 10-Ks (display) ──
PROGRAMS = []
for sid, q in (("PC21", "Board of Directors authorized the repurchase of up to $500 million of priceline.com’s common stock, including up to $100 million "
                        "of common stock to be repurchased concurrently with the offering."),
               ("PC32", "Board of Directors authorized the repurchase of up to $200 million of priceline.com's common stock, to be repurchased "
                        "concurrently with the offering."),
               ("PC40", "Board of Directors authorized the repurchase of up to an additional $1 billion of priceline.com’s common stock, concurrently "
                        "with the consummation of the offering and thereafter from time to time.")):
    PROGRAMS.append({"published": SOURCES[sid]["published"], "source": sid, "quote": quote(G.path(BB[sid], "EX-99.1*.rows.txt"), q)})

# ── the one-off tests, each year on its own 10-K ──
T = dict(FACTS["one_off_tests"])
q9 = quote(F["F2009"], "The Company recorded non-cash income tax benefits for the year ended December 31, 2009, resulting from the reversal of a portion of "
                       "its valuation allowance on its deferred tax assets related to net operating loss carryforwards of $183.3 million.")
ni9 = row(F["F2009"], r"Net income applicable to common stockholders of priceline\.com Incorporated \(1\)\(2\)", n=5)
T["FY2009"] = {"benefits_k": {"valuation allowance reversal": 183300.0}, "net_income_k": ni9[0][0], "net_income_without_k": ni9[0][0] - 183300.0,
               "quote": q9, "net_income_row": ni9[1]}
assert 183300.0 < T["FY2009"]["net_income_without_k"]             # kept at GAAP: the benefit is under the income without it
ni = {y: row(F[f], r"Net income applicable to common stockholders( of priceline\.com Incorporated)? ?(\([12]\))*", n=5)[0][0]
      for y, f in (("FY2010", "F2010"), ("FY2011", "F2011"), ("FY2012", "F2012"))}
quote(F["F2010"], "included a favorable adjustment of approximately $2.7 million in connection with the resolution of certain franchise tax and sales and use tax issues")
quote(F["F2011"], "the Company reversed approximately $12.5 million in the three months ended June 30, 2011 for unrecognized tax benefits attributable to tax positions taken in 2010")
quote(F["F2012"], "This levy resulted in additional payroll taxes recorded in personnel expense of approximately $14 million (approximately $10 million after tax).")
quote(R["Q4 2012"], "including the $16.1 million charge recorded in the")
T["FY2010"] = {"benefits_k": {"franchise, sales and use tax adjustment (pre-tax)": 2700.0}, "net_income_k": ni["FY2010"]}
T["FY2011"] = {"benefits_k": {"reserve for unrecognized tax benefits reversed": 12500.0}, "net_income_k": ni["FY2011"]}
T["FY2012"] = {"benefits_k": {}, "charges_k": {"Dutch wage tax levy (pre-tax)": 14000.0, "hotel occupancy tax proceedings (pre-tax)": 16100.0},
               "net_income_k": ni["FY2012"]}
for y in ("FY2010", "FY2011", "FY2012"):
    T[y]["net_income_without_k"] = round(T[y]["net_income_k"] - sum(T[y]["benefits_k"].values()), 1)
    assert sum(T[y]["benefits_k"].values()) + sum(T[y].get("charges_k", {}).values()) < 0.03 * T[y]["net_income_k"], y

FACTS["_doc"] = FACTS["_doc"].replace("Generated by retro/generators/bkng/gen_bkng.py from", "Generated by retro/generators/bkng/gen_bkng.py (2008-2009) and "
                                      "gen_bkng_2010.py (2010-2013) from")
assert "gen_bkng_2010.py" in FACTS["_doc"]
FACTS["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] += V
FACTS["prints"] += PRINTS
FACTS["guides"] += GUIDES
FACTS["buyback_programs"] = PROGRAMS
FACTS["one_off_tests"] = T
out = A.out or SHEET
with open(out, "w", encoding="utf-8") as fh:
    json.dump(FACTS, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_bkng_2010.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} "
      f"checklist strings -> {ck}; closes matched: {PRICE_CHECKS}; quarterly price ranges matched: {RANGE_CHECKS}")
for p in PRINTS:
    g = next(x for x in GUIDES if x["doc"] == f"{p['quarter']} release")
    print(p["quarter"], p["published"], p["release_time"].split(":")[0], "last day of its week" if p["last_day_of_week"] else "", *(p[k] for k in (
        "sales_pct", "bookings_pct", "nights_pct", "gross_margin_bp", "adv_gap", "op_margin_bp", "eps_q", "cash_b", "debt_b")), g["quarter"], g["yoy_pct"])
