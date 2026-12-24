#!/usr/bin/env python3
"""Extend retro/facts/BKNG.json to 2014-2017 from the filings of priceline.com Incorporated, The Priceline Group Inc. from 2014-04-01.

Runs gen_bkng_2010.py first (which runs gen_bkng.py: the 2008-2013 sheet, rebuilt from the filings), asserts that the committed sheet still
holds every one of those facts unchanged, and appends the facts published from 2014-01-01 to 2017-12-31: the releases of Q4 2013 to Q3 2017,
the FY2013-FY2016 10-Ks, the next-quarter guides (revenue growth to the Q2 2016 release, gross profit growth after it: display only), the
change of the registrant's name and the closings of the OpenTable and Momondo acquisitions. Only filings accepted on or before 2017-12-31 are read.

    python3 retro/tools/edgar.py index 1075531 <dir>
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2006-10-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 1999-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 424B4

    python3 -I retro/generators/bkng/gen_bkng_2014.py --filings <dir> [--out retro/facts/BKNG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bkng_2014.json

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

# ── the 2008-2013 sheet, rebuilt by its own generators into a temporary file ──
_tmp = tempfile.mkdtemp()
_argv, sys.argv = sys.argv, ["gen_bkng_2010.py", "--filings", SP, "--out", os.path.join(_tmp, "b.json"), "--checklist", os.path.join(_tmp, "c.json")]
_spec = importlib.util.spec_from_file_location("gen_bkng_2010", os.path.join(HERE, "gen_bkng_2010.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
sys.argv = _argv
G = P.G
with open(os.path.join(_tmp, "b.json"), encoding="utf-8") as fh:
    FACTS = json.load(fh)
G.CUT = "2017-12-31"
G.CHECK.clear()             # this batch's own checklist
OLD_CUT = "2013-12-31"
DATED = ("history_vintages", "prints", "guides", "guidance_policy", "buyback_programs", "company_names", "dividends", "splits")


def upto(sheet, cut):
    """The sheet's facts published by `cut` (the undated blocks whole), to compare two states of it."""
    out = {}
    for k, v in sheet.items():
        if k == "sources":
            out[k] = {s: x for s, x in v.items() if x["published"] <= cut}
        elif k in DATED:
            out[k] = [x for x in v if x["published"] <= cut]
        elif k == "one_off_tests":
            out[k] = {y: x for y, x in v.items() if int(y[2:]) < int(cut[:4])}
        elif k != "_doc":
            out[k] = v
    return out


with open(SHEET, encoding="utf-8") as fh:
    assert upto(json.load(fh), OLD_CUT) == upto(FACTS, OLD_CUT), "a fact of 2008-2013 differs from the committed sheet"

text, quote, row, rows, num, pub, src, pct1, sentence = (G.text, G.quote, G.row, G.rows, G.num, G.pub, G.src, G.pct1, G.sentence)
SOURCES, TDAYS, CLOSE, CHECK = G.SOURCES, G.TDAYS, G.CLOSE, G.CHECK

# ── sources, in the order they were published ──
ACC = {"F2013": "0001075531-14-000007", "F2014": "0001075531-15-000007", "F2015": "0001075531-16-000084", "F2016": "0001075531-17-000009"}
REL = {"Q4 2013": ("0001075531-14-000005", "PC43"), "Q1 2014": ("0001075531-14-000026", "PC46"), "Q2 2014": ("0001075531-14-000047", "PC48"),
       "Q3 2014": ("0001075531-14-000064", "PC49"), "Q4 2014": ("0001075531-15-000006", "PC50"), "Q1 2015": ("0001075531-15-000033", "PC52"),
       "Q2 2015": ("0001075531-15-000053", "PC53"), "Q3 2015": ("0001075531-15-000064", "PC54"), "Q4 2015": ("0001075531-16-000082", "PC55"),
       "Q1 2016": ("0001075531-16-000097", "PC57"), "Q2 2016": ("0001075531-16-000108", "PC58"), "Q3 2016": ("0001075531-16-000116", "PC59"),
       "Q4 2016": ("0001075531-17-000007", "PC60"), "Q1 2017": ("0001075531-17-000016", "PC62"), "Q2 2017": ("0001075531-17-000027", "PC64"),
       "Q3 2017": ("0001075531-17-000038", "PC65")}
NAME8K, OT8K, MO8K = "0001075531-14-000014", "0001104659-14-053138", "0001075531-17-000023"
RENAMED = pub(NAME8K)[0]
co = lambda acc: "The Priceline Group" if pub(acc)[0] >= RENAMED else "priceline.com"
SID = {k: src(s, ACC[k], f"{co(ACC[k])} FY{k[1:]} 10-K", f"history vintage FY{k[1:]}; the 'why'")
       for k, s in (("F2013", "PC44"), ("F2014", "PC51"), ("F2015", "PC56"), ("F2016", "PC61"))}
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"{co(acc)} {qq} earnings release (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet, statistical data (gross bookings, room nights), guidance")
NAMEC = src("PC45", NAME8K, "The Priceline Group Inc. 8-K on the change of the registrant's name", "the company's name")
OPENT = src("PC47", OT8K, "The Priceline Group 8-K on the completion of the OpenTable merger", "the closing of the OpenTable merger")
MOMON = src("PC63", MO8K, "The Priceline Group 8-K on the completion of the Momondo Group acquisition", "the closing of the Momondo Group acquisition")
D = {k: G.path(a, "10-K__*.rows.txt") for k, a in ACC.items()}
R = {qq: G.path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
order = [SOURCES[f"PC{i}"]["published"] for i in range(43, 66)]
assert order == sorted(order), order

# ── the registrant's name ──
_n8 = G.path(NAME8K, "8-K__*.rows.txt")
NAMES = [{"published": RENAMED, "name": "The Priceline Group Inc.", "source": NAMEC,
          "quote": quote(_n8, "On April 1, 2014, priceline.com Incorporated changed its legal name to “The Priceline Group Inc.”"),
          "symbol_quote": quote(_n8, "The merger and resulting name change do not affect the Company’s ticker symbol (PCLN)")}]

# ── prices as traded: the closing price an 8-K states, and the 10-Ks' quarterly high and low sales prices ──
fx = G.fx
assert G.retro_tool.split_factor(G.chart, "2017-12-29") == fx          # no split in the price data from 2008 to 2017
_c = G.path("0001075531-14-000054", "EX-99.1*.rows.txt")
quote(_c, "closing price of $1,284.81 per share on August 14, 2014")
assert abs(CLOSE["2014-08-14"] * fx - 1284.81) < 0.011, CLOSE["2014-08-14"] * fx
RANGE_CHECKS = 0
for f, p in D.items():
    y = int(f[1:])
    for i, n in enumerate(("First", "Second", "Third", "Fourth")):
        hi, lo = row(p, f"{n} Quarter", n=2)[0]
        span = [v for d, v in P.HILO.items() if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == i]
        got = max(v[0] for v in span), min(v[1] for v in span)
        assert abs(got[0] / hi - 1) < 0.02 and abs(got[1] / lo - 1) < 0.02, (f, n, got, hi, lo)
        RANGE_CHECKS += 1

# ── the prints ──
PRE = r"^(priceline\.com Incorporated|The Priceline Group Inc\.)?(UNAUDITED )?CONSOLIDATED "
STMT, BAL = PRE + "STATEMENTS OF OPERATIONS", PRE + "BALANCE SHEETS"
LC = r"excluding F/X impact|Constant Currency"
split_neg = lambda ln: re.sub(r" \| \)%", ")%", ln)          # a negative percentage the conversion splits over two cells: "(1.8 | )%"


def stats(p):
    """The statistical data by quarter label ('1Q14'), in $ millions and millions of nights. The releases give the international and
    domestic bookings to Q4 2015 and the revenue row to Q4 2016; the agency and merchant split and the total stand in every one."""
    lines = text(p)[1]
    i = next(k for k in range(len(lines)) if re.match(r"^Gross Bookings( \(\d\))? \| [1-4]Q\d\d \| [1-4]Q\d\d", lines[k]))
    cols = [c.strip() for c in lines[i].split("|")][1:]
    CHECK.setdefault(p, []).append(lines[i])
    assert next(m.group(1) for m in (re.search(r"In (thousands|millions)", ln) for ln in reversed(lines[:i])) if m) == "millions", p
    out = {"cols": cols, "rows": []}
    lab = lambda k: lines[k].split("|")[0].strip()

    def take(key, label, start, only_next=False):
        for k in range(start, start + 1 if only_next else len(lines)):
            cells = [c.strip() for c in split_neg(lines[k]).split("|")]
            if re.fullmatch(label, cells[0]) and len(cells) == len(cols) + 1:
                CHECK.setdefault(p, []).append(lines[k])
                out[key] = dict(zip(cols, [num(c) for c in cells[1:]]))
                out["rows"].append(lines[k])
                return k
        raise AssertionError((p, label))
    k = take("bookings", "Total", i)
    y = next(j for j in range(k, len(lines)) if re.match(r"(Gross Bookings )?Year/Year Growth", lines[j]))
    out["intl"] = None
    if any(lab(j) == "International" for j in range(i, y)):
        take("intl", "International", i)
        j = take("intl_pct", "International", y)
        take("intl_lc", LC, j + 1, only_next=True)
    k = take("total_pct", "Total", y)
    take("total_lc", LC, k + 1, only_next=True)
    k = take("nights", r"(Hotel )?Room[- ]Nights( and Accommodations)?", y)
    take("nights_pct", "Year/Year Growth", k + 1, only_next=True)
    out["revenue"] = None
    if any(lab(j) == "Revenue" for j in range(k, len(lines))):
        take("revenue", "Revenue", k)
    return out


KAYAK8 = G.path("0001075531-13-000030", "8-K__*.rows.txt")
OT8, MO8 = G.path(OT8K, "8-K__*.rows.txt"), G.path(MO8K, "8-K__*.rows.txt")
CLOSED = {   # the first quarters that hold an acquired business, until its closing quarter is itself the year-ago quarter
    "KAYAK": (("Q4 2013", "Q1 2014"), "PC39", "'On May 21, 2013, priceline.com Incorporated ... "
              + quote(KAYAK8, "completed the merger contemplated by the Agreement and Plan of Merger by and among priceline.com, KAYAK, and Merger Sub, "
                              "dated as of November 8, 2012") + "' (the 8-K of that day)"),
    "OpenTable": (("Q3 2014", "Q4 2014", "Q1 2015", "Q2 2015"), OPENT, "'" + quote(OT8, "on July 24, 2014, Purchaser merged with and into "
                   "OpenTable, with OpenTable surviving as a wholly owned subsidiary of the Company") + "' (the 8-K of that day)"),
    "Momondo Group": (("Q3 2017",), MOMON, "'" + quote(MO8, "On July 24, 2017, The Priceline Group Inc. (the \"Company\") completed its acquisition of "
                                                            "Momondo Group Holdings Limited (the \"Momondo Group\").") + "' (the 8-K of that day)")}
GOODWILL = "Net income and net income per diluted share for the 3rd quarter were negatively impacted by a non-cash charge of $941 million"


def note_text(qq, p):
    out = [f"the figures include {n} from its closing: {w}" for n, (qs, _, w) in CLOSED.items() if qq in qs]
    if qq == "Q1 2015":
        out += ["'" + quote(p, "the reversal of previously accrued travel transaction taxes (including estimated interest and penalties) of $16.4 million "
                              "recorded in the 1st quarter of 2015 related to a favorable ruling in the State of Hawaii") + "' is in the figures (the release)"]
    if qq == "Q1 2016":
        out += ["'" + quote(p, "impairment of a cost-method investment in Hotel Urbano recorded in the 1st quarter of 2016") + "' is in the EPS (the release)"]
    if qq == "Q3 2016":
        out += [f"'{sentence(p, GOODWILL)}' (the release); no filing states an operating income or an EPS excluding only it, so the operating "
                "margin and the EPS keep it"]
    if qq == "Q4 2016":
        out += [f"'{sentence(p, 'Net income for full-year 2016 was negatively impacted')}' (the release)"]
    if qq == "Q3 2017":
        out += ["the year-ago quarter's operating income and EPS hold the '" + quote(p, "$941 million non-cash goodwill impairment charge recorded in the "
                                                                                       "3rd quarter of 2016") + "' (the release)"]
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
    k = 1000
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if re.search(STMT, lines[j]))
    hdr = [ln for ln in lines[i + 1:i + 9] if re.search(r"Months Ended|Year Ended|^\d{4}", ln)]
    # the current quarter is the first column, the year-ago quarter the second
    assert "Three Months Ended" + G.MONTH[q] in hdr[0].replace("Ended ", "Ended") and re.match(rf"^{fy} \| {fy - 1}(?!\d)", hdr[1]), (qq, hdr)
    CHECK.setdefault(p, []).extend(hdr[:2])
    g = lambda lab: row(p, lab, anchor=STMT)
    s = {"rev": g("Total revenues"), "cost": g("Cost of revenues"), "gp": g("Gross profit"),
         "adv_off": g(r"Advertising [–—-] Offline|Brand advertising"), "adv_on": g(r"Advertising [–—-] Online|Performance advertising"),
         "oi": g("Operating income"), "pti": g("Earnings before income taxes"), "tax": g("Income tax expense"),
         "eps": g("Net income applicable to common stockholders per diluted common share"),
         "shares": g("Weighted[ -]average number of diluted common shares outstanding"),
         "cash": row(p, "Cash and cash equivalents", anchor=BAL), "sti": row(p, "Short-term investments", anchor=BAL)}
    # the notes: every 'Convertible debt' row of the balance sheet (the current part and, below 'Total liabilities', the rest of the
    # principal holders may convert) and, from the Q3 2014 release, 'Long-term debt' (senior and convertible notes, net)
    conv, ltd = rows(p, "Convertible debt", anchor=BAL, stop=STMT), rows(p, "Long-term debt", anchor=BAL, stop=STMT)
    assert len(conv) <= 3 and len(ltd) == (1 if pubd >= "2014-11-01" else 0) and conv + ltd, (qq, conv, ltd)
    for _, ln in conv + ltd:
        CHECK.setdefault(p, []).append(ln)
    v = lambda key, j=0: s[key][0][j]
    near = lambda a, b: abs(a - b) <= 50.001       # the statistical data round revenue to $0.1 million
    if st["revenue"]:
        assert near(v("rev"), st["revenue"][c] * k) and near(v("rev", 1), st["revenue"][ya] * k), qq
        assert near(PREV[f"Q{pq[0]} 20{pq[2:]}"], st["revenue"][pq] * k), (qq, "the quarter before differs from its own release")
    if f"Q{ya[0]} 20{ya[2:]}" in PREV:
        assert v("rev", 1) == PREV[f"Q{ya[0]} 20{ya[2:]}"], (qq, "the year-ago quarter's revenues were restated")
    PREV[qq] = v("rev")
    raw = {"sales_k": v("rev"), "sales_prior_k": v("rev", 1), "sales_prev_q_k": PREV[f"Q{pq[0]} 20{pq[2:]}"], "gross_profit_k": v("gp"),
           "gross_profit_prior_k": v("gp", 1), "op_income_k": v("oi"), "op_income_prior_k": v("oi", 1), "pretax_k": v("pti"),
           "advertising_k": v("adv_off") + v("adv_on"), "advertising_prior_k": v("adv_off", 1) + v("adv_on", 1),
           "bookings_k": round(st["bookings"][c] * k, 1), "bookings_prior_k": round(st["bookings"][ya] * k, 1),
           "nights_k": round(st["nights"][c] * k, 1), "nights_prior_k": round(st["nights"][ya] * k, 1)}
    if st["intl"]:
        raw["intl_bookings_k"] = round(st["intl"][c] * k, 1)
    raw.update(cash_k=v("cash"), sti_k=v("sti"), convertible_debt_k=sum(x[0][0] for x in conv))
    if ltd:
        raw["long_term_debt_k"] = ltd[0][0][0]
    # levels rounded to $1 million and 0.1 million nights: the growth rates are the release's own (as rule T reads a 10-K's)
    raw["bookings_stated_pct"], raw["nights_stated_pct"] = st["total_pct"][c], st["nights_pct"][c]
    assert abs(pct1(raw["bookings_prior_k"], raw["bookings_k"]) - st["total_pct"][c]) < 0.11, qq
    assert abs(pct1(raw["nights_prior_k"], raw["nights_k"]) - st["nights_pct"][c]) < 0.65, qq
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    adv, gpg = G.pct(raw["advertising_prior_k"], raw["advertising_k"]), G.pct(raw["gross_profit_prior_k"], raw["gross_profit_k"])
    m = re.search(r"NORWALK, (?:Conn\.,|CT [–-]) ([A-Z][a-z]+ \d+, \d{4})", text(p)[0])
    quote(p, m.group(0))
    rel_day = m.group(1)
    rd = dt.datetime.strptime(rel_day, "%B %d, %Y").date()
    week = lambda d: dt.date.fromisoformat(d).isocalendar()[:2]
    last_of_week = not any(d > pubd and week(d) == week(pubd) for d in TDAYS)
    part = when.split(", ", 1)[1]
    release_time = (f"{'before the open' if 'before the open' in part else 'during the session' if 'session' in part else 'after the close'}: "
                    f"8-K {when.split(',')[0]}, the release dated {rel_day}")
    if "after the close" in part:
        release_time += f"; public before the open of the next trading day {pubd}"
    # what the release's non-GAAP net income leaves out: from the Q4 2016 release no longer stock-based compensation
    new = pubd >= "2017-01-01"
    assert ("excludes stock-based employee compensation expense" in text(p)[0] or "excludes non-cash stock-based employee compensation" in text(p)[0]) != new, qq
    basis = ("excludes the amortization of intangibles and of debt discount, which recur, so GAAP is used" if new else
             "excludes stock-based compensation and amortization, which recur, so GAAP is used")
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{rd:%b %d}", "release_time": release_time,
          "last_day_of_week": last_of_week, "period_end": f"{fy}-{G.ENDS[q]}", "raw": raw,
          "rows": {**{key: x[1] for key, x in s.items()}, "convertible_debt": [x[1] for x in conv], "long_term_debt": [x[1] for x in ltd],
                   "statistics": st["rows"]}, "header": hdr[:2],
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]), "bookings_b": round(raw["bookings_k"] / 1e6, 4),
          "bookings_pct": raw["bookings_stated_pct"], "intl_pct": st["intl_pct"][c] if st["intl"] else None,
          "intl_lc_pct": st["intl_lc"][c] if st["intl"] else None, "total_lc_pct": st["total_lc"][c],
          "nights_m": round(raw["nights_k"] / 1000, 3), "nights_pct": raw["nights_stated_pct"],
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1),
          "adv_pct": round(adv, 1), "gp_pct": round(gpg, 1),
          "adv_gap": round((raw["advertising_k"] / raw["advertising_prior_k"] - raw["gross_profit_k"] / raw["gross_profit_prior_k"]) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": round(v("shares") / 1000, 3), "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "debt_b": round((raw["convertible_debt_k"] + raw.get("long_term_debt_k", 0)) / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before; gross profit ${raw['gross_profit_k'] / 1000:,.1f}M vs "
                         f"${raw['gross_profit_prior_k'] / 1000:,.1f}M"),
          "volume_note": (f"gross bookings ${raw['bookings_k'] / 1000:,.0f}M vs ${raw['bookings_prior_k'] / 1000:,.0f}M ("
                          + (f"international {st['intl_pct'][c]:+.1f}%, {st['intl_lc'][c]:+.1f}% excluding the currency impact, as the release states them"
                             if st["intl"] else f"{st['total_lc'][c]:+.1f}% excluding the currency impact, as the release states it; it gives no "
                                                "international figure")
                          + f"); hotel room-nights {raw['nights_k'] / 1000:,.1f}M vs {raw['nights_prior_k'] / 1000:,.1f}M (levels as the release rounds "
                            "them; the growth rates are the release's own)"),
          "adv_note": ((f"advertising (offline and online) " if "Offline" in s["adv_off"][1] else "advertising (performance and brand) ")
                       + f"${raw['advertising_k'] / 1000:,.1f}M vs ${raw['advertising_prior_k'] / 1000:,.1f}M"),
          "eps_note": f"GAAP diluted EPS ${v('eps'):.2f} vs ${v('eps', 1):.2f}; the release's non-GAAP net income {basis}",
          "shares_note": f"diluted shares {v('shares') / 1000:,.1f}M", "next_print": G.NEXT[q].format(fy + (q == 4))}
    notes = note_text(qq, p)
    if notes:
        pr["note"] = "; ".join(notes)
    extra = [x for qs, x, _ in CLOSED.values() if qq in qs]
    if extra:
        pr["extra_sources"] = extra
    if q == 3:
        pr["ytd_eps"] = v("eps", 2)
        assert len(s["eps"][0]) == 4
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a, a0 = (lambda key: s[key][0][2]), (lambda key: s[key][0][3])
        y2 = f"FY{fy % 100:02d}"
        yr = lambda y: sum(st["bookings"][f"{n}Q{y % 100:02d}"] for n in (1, 2, 3, 4))
        exp = a("tax")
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
            "tax_note": f"{y2} income tax expense ${exp / 1000:,.1f}M / pre-tax ${a('pti') / 1000:,.1f}M",
            "rows": [s[key][1] for key in ("rev", "gp", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)

# ── guides: the next quarter's revenue growth to the Q2 2016 release, its gross profit growth (display) after it; no release of the
# range states a fiscal-year figure ──
GUIDES = []
ORD = {"1": "1st", "2": "2nd", "3": "3rd", "4": "4th"}
for qq, (acc, sid) in REL.items():
    p, pubd = R[qq], pub(acc)[0]
    q, fy = int(qq[1]), int(qq[3:])
    gq = f"Q{q % 4 + 1} {fy + (q == 4)}"
    L = [x.strip() for x in text(p)[1] if x.strip()]
    base = {"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": f"{qq} release", "quarter": gq}
    assert not any(re.search(r"(full[- ]year|fiscal|year) \d{4}[^|]{0,60}(guid|target)|(guid|target)\w*[^|]{0,60}full[- ]year", x) for x in L), qq
    if pubd < "2016-11-01":
        want = f"{ORD[gq[1]]} quarter {gq[3:]}"
        j = next(k for k in range(len(L)) if f"targeting the following for {want}" in L[k])
        quote(p, f"targeting the following for {want}")
        bs = []
        for ln in L[j + 1:]:
            if re.match(r"^Non-GAAP (guidance for the|Financial Measures)", ln):
                break
            if re.fullmatch(r"\d+( of \d+)?", ln):                  # a page number inside the list
                continue
            if ln.startswith("•"):
                bs.append([re.sub(r"^•( \|)?\s*", "", ln).strip()])
            else:                                                   # a bullet that runs over the page break
                assert ln[0].islower(), (qq, ln)
                bs[-1].append(ln)
        for b in bs:
            for x in b:
                quote(p, x)
        bs = [" ".join(b) for b in bs]
        rev = [b for b in bs if b.startswith("Year-over-year increase in revenue of approximately")]
        assert len(rev) == 1 and 6 <= len(bs) <= 9, (qq, bs)
        others = "; ".join(b.rstrip(" .") for b in bs if b != rev[0])
        if qq != "Q2 2016":
            gaap = sentence(p, "The Group estimates GAAP net income per diluted share")
            assert want in gaap, (qq, gaap)
            others += f"; '{gaap}'"
        GUIDES.append({**base, "growth_stated": True, "yoy_pct": G.rng(rev[0]), "quote": rev[0].rstrip(" ."), "display": others})
        assert re.fullmatch(r".*approximately \d+% - \d+%", GUIDES[-1]["quote"]), GUIDES[-1]["quote"]
    else:
        j = next(k for k in range(len(L)) if L[k] == "Guidance Ranges")
        head = quote(p, next(x for x in reversed(L[:j]) if re.search(r"[Gg]uidance for (the )?\d", x)))
        assert re.search(rf"{ORD[gq[1]]} [Qq]uarter (of )?{gq[3:]}", head), (qq, head)
        end = next(k for k in range(j, len(L)) if L[k].startswith("Adjusted EBITDA |"))
        rs = [x for x in L[j + 2:end + 1] if x.count("|") == 2]
        for x in L[j:end + 1]:
            quote(p, x)
        assert not any(re.search(r"\b[Rr]evenue", x) for x in L[j:end + 1]), qq            # no revenue figure in the table
        gp = [x for x in rs if x.startswith("Year over year growth - Gross profit |")]
        assert len(gp) == 1, (qq, rs)
        show = lambda x: "{0} {1} to {2}".format(*(c.strip() for c in re.sub(r"\(\d\) \|", " |", x).split("|")))
        GUIDES.append({**base, "quote": gp[0], "display": "; ".join(show(x) for x in rs if x != gp[0])})

# ── history vintages ──
F, EPS, REVS, SHS, pick = D, P.EPS, P.REVS, P.SHS, P.pick
EPS_SEL = r"Net income applicable to common stockholders per diluted (common )?share ?(\([1-4]\))*"


def vintage(f, note, why, business, cash_return):
    p, sid = F[f], SID[f]
    y0 = int(f[1:])
    fyl, doc = f"FY{f[3:]}", f"FY{f[1:]} 10-K"
    cols = [y0 - i for i in range(5)]
    head = next(ln for ln in text(p)[1] if re.sub(r"\(\d\)", "", ln).strip() == " | ".join(map(str, cols)))
    CHECK.setdefault(p, []).append(head)
    rev, r1 = row(p, "Total revenues", n=5)
    eps, r2 = row(p, EPS_SEL, n=5)
    st = r"^(The Priceline Group Inc\.|priceline\.com Incorporated)?CONSOLIDATED STATEMENTS OF OPERATIONS"
    g = lambda lab, n=3: row(p, lab, anchor=st, n=n)
    srev, s1 = g("Total revenues")
    sgp, s2 = g("Gross profit")
    soi, s3 = g("Operating income")
    spt, s4 = g("Earnings before income taxes")
    stx, s5 = g("Income tax expense")
    ssh, s6 = g("Weighted[ -]average number of diluted common shares outstanding")
    seps, s7 = g("Net income applicable to common stockholders per diluted common share")
    mer, m1 = g("Merchant revenues")
    age, m2 = g("Agency revenues")
    oth, m3 = g("Advertising and other revenues")
    assert mer[0] + age[0] + oth[0] == srev[0] and mer[1] + age[1] + oth[1] == srev[1], f
    cfo, c1 = row(p, "Net cash provided by operating activities", n=3)
    cap, c2 = row(p, "Additions to property and equipment", n=3)
    assert srev == rev[:3] and seps == eps[:3], f
    m = re.search(rf"Gross bookings increased by ([\d.]+)% for the year ended December 31, {y0}", text(p)[0])
    quote(p, m.group(0))
    EPS[sid] = dict(zip(cols, eps))
    REVS[sid] = dict(zip(cols, rev))
    SHS[sid] = {y0 - i: round(ssh[i] / 1000, 3) for i in range(3)}
    years = range(max(2006, y0 - 9), y0 + 1)                       # the ten fiscal years to the latest one
    ep, rv, sh = ({y: pick(t, sid, y) for y in years} for t in (EPS, REVS, SHS))
    used = sorted({x[1] for d in (ep, rv, sh) for x in d.values()}, key=lambda x: -int(x[2:]))
    assert used[0] == sid
    lq = 'Our common stock is quoted on the NASDAQ Global Select Market under the symbol "PCLN."'
    out = {
        "published": SOURCES[sid]["published"], "vintage": doc, "sources": used, "fiscal_year": "ends December 31",
        "company": "priceline.com Incorporated" if f == "F2013" else "The Priceline Group Inc.", "exchange": "NASDAQ Global Select Market",
        "symbol": "PCLN", "listing_quote": quote(p, lq),
        "fy_label": fyl, "eps_normalized": {str(y): ep[y][0] for y in years}, "eps_sources": {str(y): ep[y][1] for y in years},
        "eps_first_excluded": {"2005": G.EXCL05} if min(years) == 2006 else {}, "pe_window_start": "2006-01-01", "normalization": note,
        "revenue_usd_b": {str(y): round(rv[y][0] / 1e6, 6) for y in years},
        "diluted_shares_m": {str(y): sh[y][0] for y in years}, "shares_sources": {str(y): sh[y][1] for y in years},
        "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_op_margin_note": f"{fyl} operating income ${soi[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({doc})",
        "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_pretax_margin_note": f"{fyl} earnings before income taxes ${spt[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({doc})",
        "prev_fy_gross_margin": round(sgp[0] / srev[0] * 100 + 0.0, 2), "prev_fy_sales_growth": pct1(srev[1], srev[0]),
        "prev_fy_bookings_growth": float(m.group(1)), "tax_rate": round(stx[0] / spt[0] + 0.0, 3),
        "tax_note": f"{fyl} income tax expense ${stx[0] / 1000:,.1f}M / pre-tax ${spt[0] / 1000:,.1f}M ({doc})",
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "why": why, "business_line": business,
        "fcf_b": round((cfo[0] + cap[0]) / 1e6, 4), "fcf_label": fyl,
        "fcf_note": f"operating cash ${cfo[0] / 1000:,.1f}M less additions to property and equipment ${-cap[0] / 1000:,.1f}M, {doc}",
        "dividend_annual": 0.0,
        "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends on our capital stock since our inception and do "
                                              "not expect to pay any cash dividends for the foreseeable future.") + f"' ({doc})",
        "groups": [["Merchant revenues", round(mer[0] / 1e6, 4), pct1(mer[1], mer[0])],
                   ["Agency revenues", round(age[0] / 1e6, 4), pct1(age[1], age[0])],
                   ["Advertising and other revenues", round(oth[0] / 1e6, 4), pct1(oth[1], oth[0])]],
        "groups_basis": f"{fyl} revenues ({doc}: merchant, agency, and advertising and other), growth on the year before",
        "cash_return_text": cash_return, "rows": [r1, r2, s1, s2, s3, s4, s5, s6, s7, m1, m2, m3, c1, c2]}
    return out


assert P.ADJ and quote(F["F2013"], "The Company recorded non-cash income tax benefits for the year ended December 31, 2009")
NOTE = {}
for f, fromto, tail in (
        ("F2013", "the FY2013 10-K for 2009-2013, the FY2012 10-K for 2008, the FY2011 10-K for 2007, the FY2010 10-K for 2006",
         "; FY2010-FY2013 have no one-off item of any size"),
        ("F2014", "the FY2014 10-K for 2010-2014 and the FY2010-FY2013 10-Ks for 2006-2009", "; FY2010-FY2014 have no one-off item of any size"),
        ("F2015", "the FY2015 10-K for 2011-2015 and the FY2010-FY2014 10-Ks for 2006-2010", "; FY2010-FY2015 have no one-off item of any size"),
        ("F2016", None, None)):
    if fromto:
        NOTE[f] = P.BASIS.format(fromto, "non-GAAP") + tail
Q416 = sentence(R["Q4 2016"], "Net income for full-year 2016 was negatively impacted")
NOTE["F2016"] = ("GAAP diluted EPS applicable to common stockholders, each year from the latest 10-K that reports it (the FY2016 10-K for 2012-2016 "
                 "and the FY2011-FY2015 10-Ks for 2007-2011): the releases' non-GAAP net income excludes the amortization of acquired intangibles and "
                 "of debt discount, which recur, so GAAP stands; 2007 and 2008 as the FY2009 10-K adjusts them for the convertible-note accounting; "
                 "each year's one-off items were tested on its own 10-K: FY2007's stay in, FY2009's $183.3M reversal of the tax valuation allowance is under "
                 "the $306.2M of net income without it and stays in; FY2016 holds the $940.7M goodwill impairment, under the year's $2,135.0M net "
                 f"income, and no filing publishes an EPS excluding only it ('{Q416}', the Q4 2016 release: a per-share effect, not an EPS without it), "
                 "so $42.65 stands")


def why(f, starts):
    return "'" + "' '".join(sentence(F[f], x) for x in starts) + f"' (FY{f[1:]} 10-K)"


LEAD, SALES = "We are the leader in the worldwide online accommodation reservation market", "As a result, sales of travel services tend to decline"
WHY = {"F2013": why("F2013", [LEAD, "The market for the travel reservation services we offer is intensely competitive", SALES,
                              "Accordingly, the recent worldwide recession led"]),
       "F2014": why("F2014", [LEAD, "The market for the travel reservation services we offer is intensely competitive", SALES,
                              "For example, the recent worldwide recession led"]),
       "F2015": why("F2015", [LEAD, "The market for the services we offer is intensely competitive", SALES, "For example, the recent worldwide recession led"]),
       "F2016": why("F2016", ["The Company is the leader in the worldwide online accommodation reservation market",
                              "The markets for the services we offer are intensely competitive", SALES, "For example, the worldwide recession that began in 2007 led"])}
for f in F:
    assert "cyclical" not in text(F[f])[0].lower(), f          # no 10-K calls the business cyclical: DURABLE
CR = {f: "'" + quote(F[f], q) + f"' (FY{f[1:]} 10-K); no dividend" for f, q in (
    ("F2013", "As of December 31, 2013, we have a remaining aggregate amount of $654.5 million authorized by our Board of Directors to purchase our common stock."),
    ("F2014", "As of December 31, 2014, we had a remaining aggregate amount of $7.2 million authorized by our Board of Directors to purchase our common stock. "
              "On February 5, 2015, our Board of Directors authorized us to repurchase up to an additional $3.0 billion of our common stock."),
    ("F2015", "In the first quarter of 2016, the Board of Directors authorized a program allowing us to purchase of up to $3.0 billion of our common stock."),
    ("F2016", "As of December 31, 2016, the Company had a remaining authorization of $2.1 billion to purchase its common stock. In the first quarter of 2017, "
              "the Board of Directors authorized a program to repurchase up to $2.0 billion of our common stock, in addition to amounts previously authorized."))}
BIZ = {"F2013": "online travel: hotel and accommodation reservations, rental cars, airline tickets, vacation packages, travel meta-search",
       "F2014": "online travel: accommodation, rental car, airline ticket and restaurant reservations, travel meta-search",
       "F2015": "online travel: accommodation, rental car, airline ticket and restaurant reservations, travel meta-search",
       "F2016": "online travel: accommodation, rental car, airline ticket and restaurant reservations, travel meta-search"}
V = [vintage(f, NOTE[f], WHY[f], BIZ[f], CR[f]) for f in F]
assert V[0]["eps_normalized"] == {"2006": 1.61, "2007": 3.05, "2008": 3.74, "2009": 9.88, "2010": 10.35, "2011": 20.63, "2012": 27.66, "2013": 36.11}
assert V[-1]["eps_normalized"] == {"2007": 3.05, "2008": 3.74, "2009": 9.88, "2010": 10.35, "2011": 20.63, "2012": 27.66, "2013": 36.11, "2014": 45.67,
                                   "2015": 49.45, "2016": 42.65}

# ── the readings of the live themes, each vintage's own words (CLOUD from 2012-10-30, ECOMMERCE from 2015-01-01, STREAMING from
# 2015-08-04, ENERGY_TRANSITION from 2015-12-12) ──
low = {f: text(F[f])[0].lower() for f in F}
count = lambda f, w: len(re.findall(w, low[f]))
for f, v in zip(F, V):
    doc = v["vintage"]
    reads = {}
    if f == "F2015":
        quote(F[f], "the FASB issued a new accounting update which requires an entity that enters into a cloud computing arrangement to determine if the "
                    "arrangement contains a software license")
        assert count(f, "cloud") == 4
        reads["CLOUD"] = f"its {doc} names cloud computing only in an accounting update"
    else:
        assert count(f, "cloud") == 0, f
        reads["CLOUD"] = f"its {doc} does not name cloud computing"
    brands = next(x for x in ("have established widely used and recognized e-commerce brands through aggressive marketing and promotion campaigns",
                              "have established widely used and recognized e-commerce brands through marketing and promotional campaigns") if x in text(F[f])[0])
    reads["ECOMMERCE"] = (f"the company is itself an e-commerce seller of reservations: its {doc} says its brands '" + quote(F[f], brands) + "'")
    if f != "F2013":
        assert count(f, "streaming") == 0 and count(f, r"pay[- ]tv|cord[- ]cut") == 0, f
        assert count(f, r"decarboni[sz]|greenhouse|carbon|fossil|energy transition") == 0, f
        reads["STREAMING"] = f"its {doc} does not name streaming"
        reads["ENERGY_TRANSITION"] = f"its {doc} does not name carbon or decarbonisation"
    v["theme_reads"] = reads

# ── the one-off tests, each year on its own 10-K and Q4 release ──
T = dict(FACTS["one_off_tests"])
NI = {f: row(F[f], "Net income", anchor=r"^(The Priceline Group Inc\.|priceline\.com Incorporated)?CONSOLIDATED STATEMENTS OF OPERATIONS", n=3)[0][0] for f in F}


def yearly(qq, lab):
    """A reconciliation row's twelve-month figure (its cells: footnote letter, label, two quarters, two years)."""
    for ln in text(R[qq])[1]:
        cells = [c.strip() for c in split_neg(ln).split("|")]
        if len(cells) == 6 and re.fullmatch(r"\([a-l]\)", cells[0]) and re.match(lab, cells[1]):
            CHECK.setdefault(R[qq], []).append(ln)
            return num(cells[4])
    raise AssertionError((qq, lab))


TT = r"Adjustments? (for \(credits\) charges|to exclude favorable impact)"
T["FY2013"] = {"benefits_k": {}, "charges_k": {"travel transaction tax rulings (pre-tax)": yearly("Q4 2013", TT), "KAYAK acquisition costs": yearly(
    "Q4 2013", "Acquisition costs"), "loss on early extinguishment of debt (pre-tax)": yearly("Q4 2013", "Loss on early")}, "net_income_k": NI["F2013"]}
T["FY2014"] = {"benefits_k": {}, "charges_k": {"loss on early extinguishment of debt (pre-tax)": yearly("Q4 2014", "Loss on early")}, "net_income_k": NI["F2014"]}
T["FY2015"] = {"benefits_k": {"travel transaction tax rulings (pre-tax)": -yearly("Q4 2015", TT)}, "net_income_k": NI["F2015"]}
T["FY2016"] = {"benefits_k": {}, "charges_k": {"impairment of goodwill (not tax-deductible)": yearly("Q4 2016", "Impairment of goodwill"),
                                               "impairment of cost-method investments": yearly("Q4 2016", "Impairment of cost-method")},
               "net_income_k": NI["F2016"], "quote": Q416}
for y in ("FY2013", "FY2014", "FY2015", "FY2016"):
    t = T[y]
    t["net_income_without_k"] = round(t["net_income_k"] - sum(t["benefits_k"].values()) + sum(t.get("charges_k", {}).values()), 1)
    assert sum(t["benefits_k"].values()) < t["net_income_without_k"]                    # the mirror test: not met
    assert sum(t.get("charges_k", {}).values()) < t["net_income_k"], y                  # the AAPL FY2002 test: not met
    if y != "FY2016":
        assert sum(t["benefits_k"].values()) + sum(t.get("charges_k", {}).values()) < 0.03 * t["net_income_k"], y

FACTS["_doc"] = FACTS["_doc"].replace("priceline.com Incorporated (Nasdaq: PCLN, CIK 1075531)", "priceline.com Incorporated, The Priceline Group Inc. from "
                                      "2014-04-01 (Nasdaq: PCLN, CIK 1075531)").replace("and gen_bkng_2010.py (2010-2013) from", "gen_bkng_2010.py "
                                      "(2010-2013) and gen_bkng_2014.py (2014-2017) from").replace("(2008-2009) gen", "(2008-2009), gen")
assert "gen_bkng_2014.py" in FACTS["_doc"] and "The Priceline Group Inc." in FACTS["_doc"]
FACTS["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] += V
FACTS["prints"] += PRINTS
FACTS["guides"] += GUIDES
FACTS["company_names"] = NAMES
FACTS["one_off_tests"] = T
out = A.out or SHEET
with open(out, "w", encoding="utf-8") as fh:
    json.dump(FACTS, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_bkng_2014.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if __name__ == "__main__":
    print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
          f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}; quarterly price ranges matched: {RANGE_CHECKS}")
    for p in PRINTS:
        g = next(x for x in GUIDES if x["doc"] == f"{p['quarter']} release")
        print(p["quarter"], p["published"], p["release_time"].split(":")[0], "last day of its week" if p["last_day_of_week"] else "", *(p[k] for k in (
            "sales_pct", "bookings_pct", "nights_pct", "gross_margin_bp", "adv_gap", "op_margin_bp", "eps_q", "cash_b", "debt_b")), g["quarter"],
              g.get("yoy_pct", g["quote"]))
