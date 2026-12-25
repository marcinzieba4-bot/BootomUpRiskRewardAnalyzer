#!/usr/bin/env python3
"""
Extend retro/facts/PRU.json to 2018-2021 from Prudential Financial, Inc.'s own SEC filings (CIK 1137774).

    python3 -I retro/generators/pru/gen_pru_2018.py --filings <dir> [--out retro/facts/PRU.json]

It first runs gen_pru_2014.py (2008-2017), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads: those of
the docstrings of the three earlier generators, then

    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_pru.json (all ranges). No filing accepted after 2021-12-31 is opened.

What the range adds to the rules of the earlier generators (retro/README.md, "PRU 2018-2021"; decided before any model of the range was built or
scored):
  - FY2017 stays at GAAP $17.86: the benefit of the tax law of December 2017, $2,880M, is less than the $4,983M the year earned without it (the
    mirror test of one-off benefits), and no filing gives a year's EPS without only it (the LMT reading);
  - FY2018 and FY2019 stay at GAAP: the 2018 charge for long-term care comes from the annual review of assumptions, which recurs;
  - FY2020 is a loss, $(1.00) a share, and out from its 10-K. The sale of the Korean business cost about $800M after tax, more than the loss, but no
    filing gives the year's EPS without only it, and the company's adjusted figure leaves out marks, which recur. FY2019's $10.11 stands to the end;
  - no filing of the range gives an outlook in numbers for 2020 or 2021;
  - the 2019 outlook is read from the slide itself: the text behind the slide holds only the range of an alternative scenario.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_pru as G  # noqa: E402
import gen_pru_2014 as L  # noqa: E402
from gen_pru import M, US, derived, pct, r1  # noqa: E402

BASE_SHA = "a6d071cede969dcd37dfedfd406a2532865794851f7f3ad97078d87be9effa12"      # the 2008-2017 sheet
CLOSED = {"2018-01-01", "2018-01-15", "2018-02-19", "2018-03-30", "2018-05-28", "2018-07-04", "2018-09-03", "2018-11-22", "2018-12-05", "2018-12-25",
          "2019-01-01", "2019-01-21", "2019-02-18", "2019-04-19", "2019-05-27", "2019-07-04", "2019-09-02", "2019-11-28", "2019-12-25",
          "2020-01-01", "2020-01-20", "2020-02-17", "2020-04-10", "2020-05-25", "2020-07-03", "2020-09-07", "2020-11-26", "2020-12-25",
          "2021-01-01", "2021-01-18", "2021-02-15", "2021-04-02", "2021-05-31", "2021-07-05", "2021-09-06", "2021-11-25", "2021-12-24"}
r_, q_, x_, TK = L.r_, L.q_, L.x_, L.TK
k_ = lambda y, acc, sup: (acc, "tenk", "10-K__*", TK.format(y), sup)
SUPK = "{}-{} EPS and revenue, the {}-{} diluted share counts, the business; the Q4 {} print"
# id: (accession, folder, main-document glob, title, what it supports); the dates come from the acceptance times in <dir>/allrows.json
NEW = {
    "PR139": r_("Q4 2017", "0001193125-18-034761"),
    "PR140": x_("0001193125-18-034761", "2018-02-07", "Item 7.01", "the quarterly dividend of $0.90"),
    "PR141": k_(2017, "0001137774-18-000063", SUPK.format(2013, 2017, 2015, 2017, 2017)),
    "PR142": r_("Q1 2018", "0001193125-18-148731"),
    "PR143": q_("Q1 2018", "0001137774-18-000075"),
    "PR144": r_("Q2 2018", "0001193125-18-234973"),
    "PR145": q_("Q2 2018", "0001137774-18-000082"),
    "PR146": x_("0001193125-18-301077", "2018-10-17", "Items 7.01 and 8.01", "the designation by the Financial Stability Oversight Council rescinded"),
    "PR147": r_("Q3 2018", "0001193125-18-320944"),
    "PR148": q_("Q3 2018", "0001137774-18-000099"),
    "PR149": ("0001193125-18-342947", "eightk", "EX-99.1__*", "Prudential Financial slides of 2018-12-06 (8-K, exhibit 99.1)", "the 2019 outlook (display only)"),
    "PR150": x_("0001193125-18-342947", "2018-12-06", "Items 7.01 and 8.01", "the share repurchase programme for 2019"),
    "PR151": r_("Q4 2018", "0001193125-19-029574"),
    "PR152": x_("0001193125-19-029574", "2019-02-06", "Item 7.01", "the quarterly dividend of $1.00"),
    "PR153": k_(2018, "0001137774-19-000058", SUPK.format(2014, 2018, 2016, 2018, 2018)),
    "PR154": r_("Q1 2019", "0001193125-19-133046"),
    "PR155": q_("Q1 2019", "0001137774-19-000070"),
    "PR156": r_("Q2 2019", "0001193125-19-208715"),
    "PR157": q_("Q2 2019", "0001137774-19-000086"),
    "PR158": x_("0001193125-19-238185", "2019-09-05", "Items 1.01, 3.02, 7.01 and 8.01", "the acquisition of Assurance IQ agreed"),
    "PR159": x_("0001193125-19-265855", "2019-10-10", "Items 7.01 and 8.01", "the acquisition of Assurance IQ completed"),
    "PR160": r_("Q3 2019", "0001137774-19-000095"),
    "PR161": q_("Q3 2019", "0001137774-19-000099"),
    "PR162": x_("0001193125-19-318238", "2019-12-19", "Item 8.01", "the share repurchase programme for 2020"),
    "PR163": r_("Q4 2019", "0001137774-20-000036"),
    "PR164": x_("0001137774-20-000036", "2020-02-04", "Item 7.01", "the quarterly dividend of $1.10"),
    "PR165": k_(2019, "0001137774-20-000065", SUPK.format(2015, 2019, 2017, 2019, 2019)),
    "PR166": x_("0001564590-20-016195", "2020-04-10", "Items 1.01 and 7.01", "the sale of the Korean insurance business agreed"),
    "PR167": r_("Q1 2020", "0001137774-20-000079"),
    "PR168": q_("Q1 2020", "0001137774-20-000084"),
    "PR169": r_("Q2 2020", "0001137774-20-000101"),
    "PR170": q_("Q2 2020", "0001137774-20-000107"),
    "PR171": x_("0001193125-20-235415", "2020-08-31", "Item 8.01", "the sale of the Korean insurance business completed"),
    "PR172": r_("Q3 2020", "0001137774-20-000118"),
    "PR173": x_("0001137774-20-000118", "2020-11-03", "Item 8.01", "sales of variable annuities with guaranteed living benefits to end"),
    "PR174": q_("Q3 2020", "0001137774-20-000123"),
    "PR175": r_("Q4 2020", "0001137774-21-000008"),
    "PR176": x_("0001137774-21-000008", "2021-02-04", "Item 7.01", "the quarterly dividend of $1.15"),
    "PR177": k_(2020, "0001137774-21-000049", SUPK.format(2016, 2020, 2018, 2020, 2020)),
    "PR178": r_("Q1 2021", "0001137774-21-000059"),
    "PR179": x_("0001137774-21-000059", "2021-05-04", "Item 8.01", "the share repurchase programme for 2021 raised"),
    "PR180": q_("Q1 2021", "0001137774-21-000062"),
    "PR181": x_("0001193125-21-220107", "2021-07-21", "Items 7.01 and 8.01", "the sale of the full service retirement business agreed; the share repurchase programme for 2021 raised again"),
    "PR182": r_("Q2 2021", "0001137774-21-000091"),
    "PR183": q_("Q2 2021", "0001137774-21-000111"),
    "PR184": x_("0001193125-21-273555", "2021-09-15", "Items 7.01 and 8.01", "the sale of a block of variable annuities agreed"),
    "PR185": r_("Q3 2021", "0001137774-21-000134"),
    "PR186": q_("Q3 2021", "0001137774-21-000138"),
    "PR187": x_("0001193125-21-324530", "2021-11-09", "Item 8.01", "the share repurchase programme for 2022"),
}
TENK = {"PR141": 2017, "PR153": 2018, "PR165": 2019, "PR177": 2020}
WHOLE_SRC = {"PR119", "PR131", *TENK}                  # the 10-Ks whose five-year revenue is the whole company's
KEYS = L.KEYS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "PRU.json"))
    a = ap.parse_args()

    # ── the 2008-2017 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_pru_2014.py", "--filings", a.filings, "--out", tmp]
    L.main()
    sys.argv = argv
    raw0 = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw0).hexdigest() == BASE_SHA, ("the 2008-2017 facts must stay as built", hashlib.sha256(raw0).hexdigest())
    facts, base = json.loads(raw0), json.loads(raw0)
    # from the first quarter of 2020 the statement prints realized gains and losses in one row, without the "Total" of the rows before
    L.LINES = {**L.LINES, "gains": r"(Total realized|Realized) investment gains \(losses\), net"}

    # ── dates from the acceptance times ──
    acc_t = {x[3]: x[1] for x in json.load(open(os.path.join(a.filings, "allrows.json")))}

    def dated(sid, acc):
        t = datetime.fromisoformat(acc_t[acc].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        stamp, day, hour = t.strftime("%Y-%m-%d %H:%M"), t.date(), t.hour + t.minute / 60
        assert 2018 <= day.year <= 2021 and day.weekday() < 5 and not 9.5 <= hour < 16, (sid, stamp, "filed during market hours or on a weekend: decide its date")
        if hour < 9.5 and day.isoformat() not in CLOSED:
            return day.isoformat(), G.BEFORE.format(stamp)
        words = G.AFTER.format(stamp) if hour >= 16 else f"accepted {stamp} ET, a day the exchange was closed: the next trading day"
        while True:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in CLOSED:
                return day.isoformat(), words

    for sid, (acc, sub, pat, title, sup) in NEW.items():
        G.SRC[sid] = (acc, sub, pat, *dated(sid, acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("PR137", "PR138", *NEW)}
    F["PR181r"] = G.Filing(a.filings, "PR181", "EX-99.1__*")
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in G.SRC] == sorted(pub(s) for s in G.SRC), "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"
    day = lambda sid: G.SRC[sid][4].split()[1]          # the day the filing was accepted
    FILED = {s: f"FY{y} 10-K" for s, y in TENK.items()}

    # ── the annual statements, the five-year selected data and the note on earnings per share ──
    Y, EPS, REV5, SH = {}, {}, {}, {}
    for sid, y in TENK.items():
        f = F[sid]
        Y[sid] = L.statement(f, f"Years Ended December 31, {y}, {y - 1} and {y - 2}", True, (y, y - 1), n=3)
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Income Statement Data"))
        assert any(x.startswith(" | ".join(str(y - k) for k in range(5))) for x in f.lines[i - 4:i]), (sid, "years of the table")
        j = next(k for k in range(i, i + 60) if f.lines[k].startswith("Diluted earnings per share—Common Stock"))
        row, v = f.row(r"Income \(loss\) from continuing operations attributable to", 5, j, j + 3)
        EPS[sid] = {"v": dict(zip(range(y, y - 5, -1), v)), "row": row}
        row, v = f.row("Total revenues", 5, i, i + 15)
        assert v[:2] == Y[sid]["v"]["rev"]
        REV5[sid] = {"v": dict(zip(range(y, y - 5, -1), v)), "row": row}
        k = next(k for k, x in enumerate(f.lines) if re.match(r"Diluted earnings per share(\(1\))?$", x.strip()))
        row, v = f.row(r"Net income \(loss\) attributable to Prudential Financial available", 9, k, k + 4)
        for z in range(3):
            assert v[3 * z + 2] == EPS[sid]["v"][y - z], (sid, y - z, "the note's EPS against the selected data")
            SH[(sid, y - z)] = (v[3 * z + 1], row)
    assert EPS["PR177"]["v"] == {2020: -1.00, 2019: 10.11, 2018: 9.50, 2017: 17.86, 2016: 9.71}

    # ── FY2017: the mirror test of one-off benefits, on the year's own report ──
    f = F["PR141"]
    law = f.quote("As a result, upon enactment of the Tax Act of 2017, the Company recognized a $2,880 million tax benefit in “Total income tax expense (benefit)” in the Company’s Consolidated Statements of Operations for the year ended December 31, 2017.")
    i = next(k for k, x in enumerate(f.lines) if x.startswith("Income Statement Data"))
    ni17 = f.row(r"Net income \(loss\) attributable to Prudential Financial, Inc\.", 5, i, i + 35)[1][0]
    law_m, without = 2880, ni17 - 2880
    assert (ni17, without) == (7863, 4983) and "$2,880 million tax benefit" in law and law_m < without
    F["PR139"].quote("In the current quarter, net income includes a tax benefit of $2.871 billion or $6.64 per Common share related to the enactment of the Tax Cuts and Jobs Act (Tax Act).")
    kept17 = (f"FY2017's $17.86 stays at GAAP: it holds a one-off benefit of {M(law_m)} from the tax law of December 2017 (FY2017 10-K), less than the {M(without)} the year earned without it, "
              "and no filing gives a year's EPS without only it")
    ltc = F["PR153"].quote("Results for 2018 include a $1,458 million net charge from these updates including the removal of our assumption of expected future morbidity improvement")
    F["PR153"].quote("primarily reflecting unfavorable comparative net impacts from our annual reviews and update of assumptions and other refinements")
    kept18 = f"FY2018's $9.50 stays at GAAP: its charge for long-term care ('{ltc}', FY2018 10-K) comes from the annual review of assumptions, which recurs"
    F["PR177"].quote("The Company recognized an approximate $800 million after-tax loss on the transaction in 2020.")
    aoi20 = F["PR175"].row("After-tax adjusted operating income", 4, next(k for k, x in enumerate(F["PR175"].lines) if x.startswith("Earnings per share of Common Stock (diluted)")))
    assert aoi20[1][2] == 10.21
    out20 = ("FY2020 is a loss on this basis; the sale of the Korean business cost about $800M after tax, more than the loss, but no filing gives the year's EPS without only it, and the company's adjusted $10.21 "
             "leaves out realized losses and market marks, which recur, so the year has no P/E")
    recur = "the other years stay at GAAP: assumption reviews and derivative and currency marks recur, and no listed one-off comes near their income"
    NORM = {"PR141": f"{kept17}; {recur}", "PR153": f"{kept17}; {kept18}; {recur}", "PR165": f"{kept17}; {kept18}; {recur}", "PR177": f"{kept17}; {kept18}; {out20}; {recur}"}

    # ── the vintages: each year from the latest filing that reports it, ten fiscal years to the latest ──
    v16 = base["history_vintages"][-1]
    old = "Prudential Financial, Inc., a financial services leader with approximately ${} trillion of assets under management as of December 31, {}, has operations in the United States, Asia, Europe and Latin America."
    new = old.replace("a financial services leader", "a financial wellness leader and premier global investment manager")
    LEAD = {"PR141": old.format("1.394", 2017), "PR153": old.format("1.377", 2018), "PR165": new.format("1.551", 2019),
            "PR177": new.format("1.721", 2020).replace("Prudential Financial, Inc.,", "Prudential Financial, Inc. (“Prudential Financial” or “PFI”),")}
    COMP = dict.fromkeys(("PR141", "PR153"), "In each of our businesses we face intense competition") | dict.fromkeys(("PR165", "PR177"), "In each of our businesses, we face intense competition")
    # the word appears in the 10-Ks only for sectors of the bond portfolio and, in FY2020's, for the mortgage agency business of the investment manager
    CYC = re.compile(r"(counter[- ]?|non-|consumer )cyclical", re.I)
    climate = "climate change regulation may affect the prospects of companies and other entities whose securities we hold"
    online = "Shoppers can price and purchase many of Assurance IQ’s offerings completely online, without the involvement of an agent."
    why, themes, cloud = {}, {}, {}
    for sid, y in TENK.items():
        f, doc = F[sid], FILED[sid]
        left = [m.start() for m in re.finditer("cyclical", f.flat, re.I) if not CYC.search(f.flat[max(0, m.start() - 12):m.end()])]
        assert not left, (sid, "the filing calls something cyclical: read it", [f.flat[k - 80:k + 40] for k in left])
        why[sid] = f"'{f.quote(LEAD[sid])}' ({doc}); '{f.quote(COMP[sid])}' (Item 1A); the filing calls neither the company nor its business as a whole cyclical, so DURABLE (label only)"
        for w in (r"\bclouds?\b", r"e-commerce|electronic commerce|online (retail|shop|sales)|internet retail", r"\bstreaming|cord-cutting|pay[- ]tv|television", r"electric (vehicle|car)|battery[- ]electric|\bEVs?\b",
                  r"crypto|bitcoin|blockchain|digital (asset|currenc)|virtual currenc"):
            assert not re.search(w, f.flat, re.I if "EV" not in w else 0), (sid, w, re.search(w, f.flat, re.I).group())
        cloud[sid] = f"the {doc} does not mention cloud computing"
        themes[sid] = {"ECOMMERCE": f"the {doc} does not mention e-commerce or online retail" + (f"; online buying appears as a channel of its own insurance platform ('{f.quote(online)}'), not as a rival to its products" if y >= 2019 else ""),
                       "STREAMING": f"the {doc} does not mention streaming or television",
                       "ENERGY_TRANSITION": f"the {doc} names climate change regulation as a risk to what it invests in ('{f.quote(climate)}'), not to what it sells"}
        if y >= 2018:
            themes[sid]["EV"] = f"the {doc} does not mention electric vehicles"
        if y >= 2019:
            themes[sid]["CRYPTO"] = f"the {doc} does not mention cryptocurrencies"
    head = v16["normalization"].split("; 2012-2016 from")[0]
    said = "which recur, so it is not used"
    assert head != v16["normalization"] and head.endswith(said)
    end = "interest rate-related gains and losses.')"      # the quotation is the Q3 2007 release's, and no 10-K of the range repeats it: name its source
    assert head.count(end) == 1
    head = head.replace(end, end[:-1] + f", results release of {day('PR8')})")
    K0 = {"PR84": "FY2012 10-K", "PR96": "FY2013 10-K", "PR109": "FY2014 10-K", "PR119": "FY2015 10-K", "PR131": "FY2016 10-K", **FILED}

    def spans(src):
        """'2013-2017 from the FY2017 10-K, 2012 from ...', newest first."""
        out = []
        for y in sorted(src, reverse=True):
            if out and out[-1][0] == src[y]:
                out[-1][1] = y
            else:
                out.append([src[y], y, y])
        return ", ".join((f"{lo}" if lo == hi else f"{lo}-{hi}") + f" from the {K0[s]}" for s, lo, hi in out)

    def vintage(sid, bvps):
        y, p, lbl, doc = TENK[sid], facts["history_vintages"][-1], f"FY{TENK[sid] % 100:02d}", FILED[sid]
        t, years = Y[sid]["v"], [str(k) for k in range(y - 9, y + 1)]
        eps, src, out = {}, {}, {}
        for k in years:
            x = EPS[sid]["v"].get(int(k))
            src[k] = sid if x is not None else p["eps_sources"][k]
            if x is not None and x < 0:
                assert k in ("2013", "2020")
                out[k] = f"a loss, $({-x:.2f}) a share from continuing operations ({doc})"
            elif x is not None:
                eps[k] = x
            elif k in p["eps_excluded"]:
                out[k] = p["eps_excluded"][k]
            else:
                eps[k] = p["eps_normalized"][k]
        R = {str(k): x for k, x in REV5[sid]["v"].items()}
        S = {str(k): x for (s, k), x in SH.items() if s == sid}
        pf = [t["prem"][k] + t["fees"][k] for k in (0, 1)]
        note = f"{lbl} income (loss) from continuing operations before income taxes and equity in earnings of operating joint ventures {M(t['pre'][0])} / total revenues {M(t['rev'][0])}, the whole company ({doc})"
        margin = round(t["pre"][0] / t["rev"][0] * 100, 2)
        v = {"published": pub(sid), "sources": [sid], "company": "Prudential Financial, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": src, "eps_excluded": out, "eps_first_excluded": {},
             "revenue_usd_b": {k: round(R[k] / 1000, 3) if k in R else p["revenue_usd_b"][k] for k in years}, "revenue_sources": {k: sid if k in R else p["revenue_sources"][k] for k in years},
             "diluted_shares_m": {k: S[k][0] if k in S else p["diluted_shares_m"][k] for k in years}, "shares_sources": {k: sid if k in S else p["shares_sources"][k] for k in years},
             "shares_rows": {k: S[k][1] if k in S else p["shares_rows"][k] for k in years}, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": margin, "prev_fy_op_margin_note": note, "prev_fy_pretax_margin": margin, "prev_fy_pretax_margin_note": note,
             "prev_fy_benefit_ratio": round(t["ben"][0] / pf[0] * 100, 1), "prev_fy_sales_growth": r1(pct(t["rev"][1], t["rev"][0])), "prev_fy_pf_growth": r1(pct(pf[1], pf[0])),
             "tax_rate": round(t["tax"][0] / t["pre"][0], 4), "tax_note": f"{lbl} income tax {M(t['tax'][0])} on pre-tax {M(t['pre'][0])} ({doc})",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": [EPS[sid]["row"], REV5[sid]["row"]] + Y[sid]["rows"]}
        v["groups"] = [[n, round(t[k][0] / 1000, 3), r1(pct(t[k][1], t[k][0])) if min(t[k]) > 0 else None] for k, n in
                       (("prem", "Premiums"), ("fees", "Policy charges and fees"), ("nii", "Net investment income"), ("other", "Asset mgmt fees and other"), ("gains", "Realized investment gains"))]
        assert abs(sum(g[1] for g in v["groups"]) - t["rev"][0] / 1000) < 0.003 and min(v["diluted_shares_m"].values()) > 380
        first = min(k for k, s in v["revenue_sources"].items() if s in WHOLE_SRC)
        v.update(groups_basis=f"{lbl} total revenues by line ({lbl} growth)", business_line=v16["business_line"], kind="DURABLE", why=why[sid],
                 normalization=f"{head}; {spans(src)}; {NORM[sid]}", book_value_ps=bvps, cloud_note=cloud[sid], theme_notes=themes[sid],
                 revenue_basis="total revenues, USD bn: the whole company" + (f" from {first}, the Financial Services Businesses to {int(first) - 1}" if first > years[0] else ""))
        return v

    # ── the prints: the statement from the 10-Q or 10-K, per-share figures from the results release before it ──
    prints, releases = facts["prints"], facts["releases"]
    ORD = {1: "Three Months Ended March 31, {} and {}", 2: "Three and Six Months Ended June 30, {} and {}", 3: "Three and Nine Months Ended September 30, {} and {}"}
    NINE = {2017: L.statement(F["PR137"], ORD[3].format(2017, 2016), True, (2017, 2016), at=2, n=4)}
    GAPS = {}

    def add(q, y, rel, doc, next_print, note=""):
        g, what = F[doc], "10-K" if q == 4 else "10-Q"
        if q < 4:
            title = ORD[q].format(y, y - 1)
            c = L.statement(g, title, True, (y, y - 1), n=2 if q == 1 else 4)
            if q == 3:
                NINE[y] = L.statement(g, title, True, (y, y - 1), at=2, n=4)
            v, rows, how = c["v"], c["rows"], "the 10-Q's statement of operations"
        else:                                              # the year less the nine months, both columns; the 10-K's quarterly table is the check
            n, t = NINE[y], Y[doc]
            v = {k: [t["v"][k][i] - n["v"][k][i] for i in (0, 1)] for k in KEYS}
            rows, how = t["rows"] + n["rows"], "the 10-K's year less the third quarter 10-Q's nine months"
            i = max(k for k, x in enumerate(g.lines) if x.startswith("The unaudited quarterly results of operations for the years ended"))
            gaps = []
            for col, yy in ((0, y), (1, y - 1)):
                j = next(k for k in range(i, i + 45) if g.lines[k].strip() == str(yy))
                qr = g.row("Total revenues", 4, j)
                gaps.append(v["rev"][col] - qr[1][3])
                rows.append(qr[0])
            GAPS[y] = gaps
            assert not any(gaps), (y, gaps)
        f = F[rel]
        i = next(k for k, x in enumerate(f.lines) if x.lower().startswith("earnings per share of common stock (diluted)"))
        n_ = 2 if q == 1 else 4
        eps = f.row(r"Net income (\(loss\) )?attributable to Prudential Financial, Inc", n_, i)
        assert not any(re.search("discontinued operations", x) for x in f.lines[i:i + 12])
        op = f.row(r"After-tax adjusted operating income", 2, i)
        sh = f.row(r"Weighted average number of outstanding [Cc]ommon shares \(diluted", 2, i)
        eq = f.row(r"GAAP book value \(total PFI equity\)", 2, i)
        bv1 = f.row(r"GAAP book value per [Cc]ommon share ?- ?diluted", 2, i)
        bx = f.row(r"GAAP book value excluding AOCI per share", 2, i)
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": prints[-1]["raw"]["revenue_m"],
               "premiums_m": v["prem"][0], "premiums_prior_m": v["prem"][1], "fees_m": v["fees"][0], "fees_prior_m": v["fees"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1],
               "other_m": v["other"][0], "other_prior_m": v["other"][1], "benefits_m": v["ben"][0], "benefits_prior_m": v["ben"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "bvps": bv1[1][0], "bvps_prior": bv1[1][1]}
        d = derived(raw)
        if q == 4:
            assert eps[1][2] == EPS[doc]["v"][y], (y, "the release's EPS for the year against the 10-K")
        sg = lambda x: "n/r" if x is None else f"{x:+.1f}%"
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(doc), "source": doc, "extra_sources": [rel], "release": pub(doc), "release_time": G.SRC[doc][4], "raw": raw, **d,
             "bvps_now": raw["bvps"], "eps_q": eps[1][0], "eps_q_prior": eps[1][1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": sh[1][0],
             "next_print": next_print,
             "sales_note": f"total revenues {M(raw['revenue_m'])} vs {M(raw['revenue_prior_m'])} a year earlier ({sg(d['sales_pct'])}; the whole company, {how}), realized investment gains (losses) of {M(v['gains'][0])} vs {M(v['gains'][1])} in",
             "pf_note": f"premiums and policy charges {M(raw['premiums_m'] + raw['fees_m'])} ({sg(d['pf_pct'])}), premiums alone {M(raw['premiums_m'])} ({sg(d['prem_pct'])}); net investment income {M(raw['nii_m'])} ({sg(d['nii_pct'])}); "
                        f"asset management fees and other income {M(raw['other_m'])} vs {M(raw['other_prior_m'])}; policyholders' benefits {M(raw['benefits_m'])}, {d['ben']:.1f}% of premiums and policy charges",
             "eps_note": f"quarter net income (loss) per diluted share of Common Stock {US(eps[1][0])} vs {US(eps[1][1])}, with no discontinued operations; on the company's adjusted operating basis {US(op[1][0])} vs {US(op[1][1])}; "
                         f"pre-tax income (loss) from continuing operations {M(raw['pretax_m'])} vs {M(raw['pretax_prior_m'])}",
             "shares_note": f"{sh[1][0]:,.1f}M average diluted shares in the quarter; equity per diluted share {US(bv1[1][0])} vs {US(bv1[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} without accumulated other comprehensive income)",
             "rows": list(dict.fromkeys(rows)) + list(dict.fromkeys([eps[0], op[0], sh[0], eq[0], bv1[0], bx[0]]))}
        if note:
            p["note"] = note
        prints.append(p)
        year = f" and {US(eps[1][2])} for {y}" if q == 4 else ""
        releases.append({"published": pub(rel), "source": rel, "quarter": p["quarter"], "tag": f"({p['quarter']} release public, its {what} not yet)",
                         "text": f"the release of {day(rel)} gives {p['quarter']} at {US(eps[1][0])} a share{year}; its supplement gives revenue lines on the GAAP basis but not policyholders' benefits as the statement of "
                                 f"operations has them, so the quarter{' and the year' if q == 4 else ''} count{'' if q == 4 else 's'} from the {what}",
                         "next": f"the {what} for {p['quarter']}, whose results release is public"})

    NEXT = {1: "Q2 {} earnings (early August)", 2: "Q3 {} earnings (early November)", 3: "Q4 {} earnings (early February)"}
    nx = lambda q, y: f"Q1 {y + 1} earnings (early May)" if q == 4 else NEXT[q].format(y)
    tax = "the quarter's net income holds the benefit of the tax law of December 2017 (" + Q("PR139", "a tax benefit of $2.871 billion or $6.64 per Common share") + "); pre-tax income does not"
    lag = ("two accounting changes date from January 1, 2018: a Japanese subsidiary no longer reports a month late (" + Q("PR143", "The result of this reporting date difference was a one-month reporting lag for Gibraltar Life.") +
           "), and changes in the value of equity investments go through income")
    F["PR143"].quote("Elimination of Gibraltar Life reporting lag")
    prt = "premiums rose in the retirement business (" + Q("PR186", "This increase primarily reflected higher pension risk transfer premiums due to new sales in the current quarter, with corresponding offsets in policyholders’ benefits") + ")"
    for q, y, rel, doc, note in ((4, 2017, "PR139", "PR141", tax), (1, 2018, "PR142", "PR143", lag), (2, 2018, "PR144", "PR145", ""), (3, 2018, "PR147", "PR148", ""), (4, 2018, "PR151", "PR153", ""),
                                 (1, 2019, "PR154", "PR155", ""), (2, 2019, "PR156", "PR157", ""), (3, 2019, "PR160", "PR161", ""), (4, 2019, "PR163", "PR165", ""),
                                 (1, 2020, "PR167", "PR168", ""), (2, 2020, "PR169", "PR170", ""), (3, 2020, "PR172", "PR174", ""), (4, 2020, "PR175", "PR177", ""),
                                 (1, 2021, "PR178", "PR180", ""), (2, 2021, "PR182", "PR183", ""), (3, 2021, "PR185", "PR186", prt)):
        add(q, y, rel, doc, nx(q, y), note)
    bv = lambda y: next(p["bvps_now"] for p in prints if (p["q"], p["fy"]) == (4, y))
    for sid, y in TENK.items():
        facts["history_vintages"].append(vintage(sid, bv(y)))

    # ── guides: every one is on after-tax adjusted operating income, so all are text; none gives 2020 or 2021 ──
    only = "a figure without realized investment gains and losses: display only"
    gd = lambda sid, fy, text: {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None, "text": text}
    g18 = Q("PR138", "the Company will achieve Common Stock earnings per share in the range of $11.20 to $11.70 for 2018, based on after-tax adjusted operating income")
    F["PR149"].quote("2019 Earnings Per Share Guidance")
    g19 = "$12.50 to $13.00 a share, on the slide's drawing (" + Q("PR149", "Earnings per share information is on an Adjusted Operating Income basis.") + ")"
    facts["guides"] += [
        gd("PR138", 2018, f"the 8-K of {day('PR138')} guides 2018 on adjusted operating income only ({g18}), {only}"),
        gd("PR139", 2018, f"the 8-K of {day('PR138')} guides 2018 on adjusted operating income only ({g18}), {only}; the release of {day('PR139')} keeps no range of its own and lowers the tax rate behind it ("
                          + Q("PR139", "Prudential now expects the 2018 effective tax rate on adjusted operating income to be approximately 22%, as compared to the 26% expectation provided on December 14, 2017") + ")"),
        gd("PR149", 2018, f"the 8-K of {day('PR138')} gave 2018 on adjusted operating income only; the slides of {day('PR149')} give 2019 on the same basis ({g19}), {only}"),
        gd("PR149", 2019, f"the slides of {day('PR149')} guide 2019 on adjusted operating income only ({g19}), {only}"),
    ]

    q4 = lambda sid, x, q: {"published": pub(sid), "annual": round(4 * x, 2), "source": sid, "note": f"${4 * x:.2f} a year, four times the quarterly ${x:.2f} ({q})"}
    facts["dividends"] += [q4(s, x, Q(s, f"Today the Company announced the declaration of a quarterly dividend of ${x:.2f} per share of Common Stock")) for s, x in (("PR140", 0.90), ("PR152", 1.00), ("PR164", 1.10), ("PR176", 1.15))]
    F["PR187"].quote("the Company is also announcing the declaration of a quarterly dividend of $1.15 per share of Common Stock")

    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(s, q) for s, q in ((x if isinstance(x, tuple) else (sid, x)) for x in qs)])}
    auth = "has authorized the repurchase of up to ${} billion of its outstanding Common Stock during the period from January 1, {} through December 31, {}."
    up = "the Company’s aggregate common stock share repurchase authorization for the full year 2021 is ${} billion."
    facts["capital"] += [
        C("PR146", "the company is no longer a designated financial company: {0}", "the Financial Stability Oversight Council has rescinded the designation of the Company as a nonbank financial company"),
        C("PR150", "the Board {0}", auth.format("2.0", 2019, 2019)),
        C("PR158", "Assurance IQ is to be bought: {0}; {1}", "The merger consideration to be paid at Closing is $1.88 billion in cash and $470 million in restricted Prudential common stock and equity awards.",
          "up to $1.15 billion in a mix of cash and Prudential common stock will be payable in 2023"),
        C("PR159", "Assurance IQ is bought: {0}", "On October 10, 2019, the Company completed its previously announced acquisition of Assurance IQ, Inc."),
        C("PR162", "the Board {0}", auth.format("2.0", 2020, 2020)),
        C("PR166", "the Korean insurance business is to be sold {0}: {1}", "for cash consideration of approximately 2.3 trillion Korean Won, equal to approximately U.S. $1.9 billion at current exchange rates",
          "The Company expects to record an after-tax loss in net income of approximately $300 million as a result of the transaction."),
        C("PR168", "repurchases are on hold: {0}", "The Company temporarily suspended Common Stock repurchases under the existing repurchase authorization beginning April 1, 2020"),
        C("PR171", "the Korean insurance business is sold: {0}", "completed its sale of all of the issued and outstanding capital stock of The Prudential Life Insurance Company of Korea, Ltd."),
        C("PR173", "the company leaves a line of annuities: {0}", "effective December 31, 2020, it will discontinue sales of traditional variable annuities with guaranteed living benefits."),
        C("PR174", "the Taiwanese insurance business is to be sold: {0}", "In August 2020, we entered into a definitive agreement with Taishin Financial Holding Co, Ltd., a Taiwanese financial services provider, to sell Prudential Life Insurance Company of Taiwan Inc."),
        C("PR176", "the Board {0}", auth.format("1.5", 2021, 2021)),
        C("PR179", "the repurchase programme is raised: {0}", up.format("2.0")),
        C("PR181", "the full service retirement business is to be sold {0}; the repurchase programme is raised: {1}", ("PR181r", "for a total transaction value of $3.55 billion"), up.format("2.5")),
        C("PR183", "the Taiwanese insurance business is sold: {0}", "In June 2021, the Company completed the sale of The Prudential Life Insurance Company of Taiwan Inc."),
        C("PR184", "a block of variable annuities is to be sold: {0}", "The sale has a total transaction value of approximately $2.2 billion"),
        C("PR187", "the Board {0}", auth.format("1.5", 2022, 2022)),
    ]
    facts["_doc"] = base["_doc"].replace("gen_pru_2010.py and gen_pru_2014.py", "gen_pru_2010.py, gen_pru_2014.py and gen_pru_2018.py")
    assert facts["_doc"] != base["_doc"]

    # ── the earlier facts are unchanged ──
    for k, x in base.items():
        if isinstance(x, list):
            assert facts[k][:len(x)] == x, (k, "an earlier fact changed")
        elif k == "sources":
            assert all(facts[k][s] == y for s, y in x.items())
        elif k != "_doc":
            assert facts[k] == x, k
    for k in ("history_vintages", "prints", "releases", "dividends", "capital"):
        assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), (k, "publication order")
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_pru.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: " + ", ".join(f"{len(facts[k])} {k}" for k in ("history_vintages", "prints", "releases", "guides", "dividends", "capital", "sources")) + f"; {sum(map(len, G.CHECK.values()))} strings to verify")
    print("the fourth quarters against the 10-Ks' quarterly tables:", GAPS)
    for v in facts["history_vintages"][len(base["history_vintages"]):]:
        print(v["published"], v["fy_label"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["book_value_ps"], v["revenue_usd_b"], v["diluted_shares_m"], v["revenue_basis"])
    for p in prints[len(base["prints"]):]:
        print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "seq_pct", "pf_pct", "ben_bp", "nii_pct", "bvps_pct", "pretax_margin_bp", "eps_q", "eps_q_prior", "op_eps_q", "bvps_now")))


if __name__ == "__main__":
    main()
