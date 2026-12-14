#!/usr/bin/env python3
"""
Extend retro/facts/PGR.json with 2022-2026 (retro/README.md, "PGR 2022-2026"), from The Progressive Corporation's own SEC filings
(CIK 80661). PGR's last range.

Reads the sheet gen_pgr_1821.py wrote (2008-2021) and asserts every earlier fact unchanged, then appends, from the filings accepted from
2022-01-01 to 2026-12-11, read exactly as gen_pgr_1821.py reads 2018-2021:
  - the FY2021-FY2025 10-K vintages: each annual report's Ten Year Summary, its statement of income (whole millions from the FY2024
    annual report, as published; a year the statement no longer prints carries its diluted shares from the latest earlier vintage that
    does), its segment table and Items 1 and 1A's words (the business, the cyclical sentences, the 'earnings estimates' sentence, the
    cloud words and each live theme's reading: 'theme_reads', GENAI from 2022-11-30 and GLP1 from 2023-08-08 added);
  - the 20 quarter-end releases (Q4 2021 to Q3 2026) as prints, each Q4 with its full year until the 10-K ('fy_actual'); the releases'
    figures are in whole millions from the December 2024 results and their headline reads 'the month ended ...' from 2024 and 'the month and quarter ended
    ...' from the December 2024 results, the same month and quarter table;
  - the common share dividends, four times the latest declared quarterly dividend plus the latest annual dividend under the policy of
    2018-12-07, each from the filing that first states it (the FY2022 10-K first states that no annual dividend was declared for 2022);
  - the other months' releases (read: no quarter, no print) and the other 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/pgr/gen_pgr_2226.py --filings <dir> [--sheet retro/facts/PGR.json] [--out ...]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pgr_2226.json

<dir> is the edgar.py folder of gen_pgr.py, gen_pgr_1013.py, gen_pgr_1417.py and gen_pgr_1821.py, with the 2022-2026 filings added:
    python3 retro/tools/edgar.py fetch 80661 <dir> --from 2006-10-01 --to 2026-12-11 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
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
sys.path.insert(0, HERE)
import gen_pgr as G  # noqa: E402  (Filing, num, cells, record, CHECK: the 2008-2009 readers, unchanged)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--filings", required=True)
ap.add_argument("--sheet", default=os.path.join(HERE, "..", "..", "facts", "PGR.json"))
ap.add_argument("--out")
A = ap.parse_args()
R = A.filings
ET = ZoneInfo("America/New_York")
FIL = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
F = lambda acc, pat="*", raw=False: G.Filing(R, acc, pat, raw)
norm = G.norm
num, cells = G.num, G.cells

with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
EARLIER = {k: json.dumps(v, sort_keys=True) for k, v in facts.items()}
assert max(p["published"] for p in facts["prints"]) <= "2021-12-31", "the sheet already holds later prints"
sources = facts["sources"]
by_acc = {s["url"].split("/")[-1][:-4]: k for k, s in sources.items()}
sid = {}


def accepted(acc):
    """EDGAR's acceptance time in ET."""
    return dt.datetime.fromisoformat(FIL[acc][1].replace("Z", "+00:00")).astimezone(ET)


AFTER_CLOSE = {}   # no 10-K or quarter-end release of 2022-2026 was accepted after the close (asserted by timing())


def timing(acc, what="8-K"):
    """The 'filed' words and the date a fact gets: a filing accepted before the 16:00 ET close dates its own day; the one accepted
    after it would count from the next trading day (none in 2022-2026; asserted)."""
    t = accepted(acc)
    hm = t.hour * 60 + t.minute
    if hm >= 16 * 60:
        assert acc in AFTER_CLOSE, (acc, t, "accepted after the close: needs the next-trading-day date")
        d = AFTER_CLOSE[acc]
        assert d > t.date().isoformat() and dt.date.fromisoformat(d).weekday() < 5
        return d, f"{what} accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {d}"
    assert acc not in AFTER_CLOSE
    when = "before the open" if hm < 9 * 60 + 30 else "during the session"
    return t.date().isoformat(), f"{what} accepted {t:%Y-%m-%d %H:%M} ET, {when}: public before that day's close"


def add_source(key, acc, title, supports, what="8-K"):
    if acc in by_acc:                                      # a filing the 2008-2013 sheet already cites keeps its id
        sid[key] = by_acc[acc]
        return by_acc[acc]
    pub, filed = timing(acc, what)
    n = f"PG{len(sources) + 1}"
    sources[n] = {"published": pub, "filed": filed.replace(f"{what} ", "") if what == "8-K" else filed.replace(f"{what} ", "").split(": public")[0],
                  "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": supports}
    by_acc[acc] = n
    sid[key] = n
    return n


# ── the 10-Ks (fiscal year: accession) ──
TENK = {2021: "0000080661-22-000046", 2022: "0000080661-23-000006", 2023: "0000080661-24-000007", 2024: "0000080661-25-000007",
        2025: "0000080661-26-000086"}
K = {fy: F(acc, "10-K*") for fy, acc in TENK.items()}
K13 = {fy: F(acc, "EX-13*") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"Progressive FY{fy} 10-K (the annual report, Exhibit 13)",
               "the statements of income, the Ten Year Summary and Items 1 and 1A; history vintage", what="10-K")


def ten_year(fy):
    """{year: {npe, rev, uw, bvps, eps, ni}} and the rows, from the FY annual report's Ten Year Summary (two five-year blocks)."""
    f = K13[fy]
    i = f.index("Ten Year Summary")

    def consecutive(ln):
        m = re.search(r"(\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4})$", ln)
        return bool(m) and [int(x) for x in m.groups()] == list(range(int(m.group(1)), int(m.group(1)) - 5, -1))
    heads = [j for j in range(i, len(f.lines)) if consecutive(f.lines[j])]
    out, rows = {}, []
    for h in heads[:2]:
        hl = f.lines[h]
        G.record(f.files, hl)
        years = [int(y) for y in re.findall(r"\d{4}", hl)[-5:]]
        nxt = next((j for j in heads if j > h), len(f.lines))
        seg = {"npe": r"^Net premiums earned \|", "rev": r"^Total revenues\d? \|", "uw": r"^Total underwriting operations\d? \|",
               "bvps": r"^Book value per (C|c)ommon (S|s)hare\d? \|", "eps": r"^Per (common )?share( - diluted)?\d? \|", "ni": r"^Net income( \(loss\))?( attributable to Progressive)? \|"}
        vals = {}
        for k, rx in seg.items():
            hits = [ln for ln in f.lines[h:nxt] if re.match(rx, ln)]
            assert hits, (fy, k, hl)
            ln = hits[0]
            G.record(f.files, ln)
            if k == "uw":
                v = [num(c.replace("%", "")) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
            else:
                v = [x for x in cells(ln) if x is not None]
            assert len(v) == 5 and None not in v, (fy, k, ln, v)
            vals[k] = v
            rows.append(ln)
        for n_, y in enumerate(years):
            out[y] = {k: vals[k][n_] for k in vals}
    assert sorted(out) == list(range(fy - 9, fy + 1)), (fy, sorted(out))
    return out, rows


N = r"\(?[\d,]+(?:\.\d)?\)?"   # a figure in tenths of millions (to the FY2023 annual report) or whole millions (from FY2024)
TY = {fy: ten_year(fy) for fy in TENK}
SPLIT_NOTE = {}
for fy in TENK:   # no annual report of the range names a stock split (asserted): every year it prints, 2008 on, follows the 2006 split
    assert "stock split" not in K13[fy].flat.lower(), fy
    SPLIT_NOTE[fy] = None


def stmt(fy):
    """The statement of income's three years (latest first): investment income, total revenues, income before income taxes, the
    provision, net premiums earned and the diluted shares."""
    f = K13[fy]
    out, rows = {}, []
    for k, rx in {"nii": rf"^Investment income \| {N} \| {N} \| {N}$",
                  "rev": rf"^Total revenues \| {N} \| {N} \| {N}$",
                  "pti": rf"^Income (\(loss\) )?before income taxes \| {N} \| {N} \| {N}$",
                  "tax": r"^Provision (\(benefit\) )?for income taxes \|",
                  "npe": rf"^Net premiums earned \| \$?{N} \| \$?{N} \| \$?{N}$",
                  "sh": rf"^Total (average )?equivalent (common )?shares( — Diluted| - Diluted| – Diluted)? \| {N} \| {N} \| {N}$",
                  "eps": r"^(Per share\d?|Diluted: (Net income|Earnings) per (common )?share) \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)?$"}.items():
        hits = [ln for ln in f.lines if re.match(rx, ln)]
        if k == "eps":
            hits = hits[-1:]           # the diluted line: the statement's last per-share row (FY2009-FY2010 'Per share1')
        assert hits, (fy, k)
        ln = hits[0]
        G.record(f.files, ln)
        v = [x for x in cells(ln) if x is not None]
        assert len(v) == 3, (fy, k, ln, v)
        out[k] = v
        rows.append(ln)
    return out, rows


ST = {fy: stmt(fy) for fy in TENK}
for fy in TENK:                              # the statement's diluted EPS is the Ten Year Summary's (one basis), asserted
    for i in range(3):
        assert ST[fy][0]["eps"][i] == TY[fy][0][fy - i]["eps"], (fy, i, ST[fy][0]["eps"], TY[fy][0][fy - i])


def why_for(fy):
    f = K[fy]
    biz = f.find(r"Our insurance subsidiaries (provide|write) personal and commercial auto insurance, [^.]*\.")
    noest = f.find(r"We (also )?do not provide earnings estimates to the market and do not comment on earnings estimates by analysts\.")
    cyc = f.find(r"Historically, the auto and property insurance markets have been described as cyclical, with periods of relatively "
                 r"strong profitability being followed by increased pricing competition among insurers\.")
    assert "such cyclicality is currently impacting" not in f.flat, fy     # the second sentence, dropped from the FY2019 10-K (asserted)
    return ("CYCLICAL", f"'{biz}' '{cyc}' (FY{fy} 10-K, Items 1 and 1A): the company's own industry, called cyclical in its own words "
            f"(the CB, XOM and CAT reading, as from the FY2008 10-K), so CYCLICAL (label only); '{noest}'")


def cloud_words(fy):
    """CLOUD (live 2012-10-30) read on the 10-K's own words: each 10-K of the range names cloud computing in its vendor security sentence
    (Progressive buys the services), from the FY2023 10-K also as 'service provider cloud computing' in Item 1C."""
    f = K[fy]
    return f.find(r"(In addition, we seek|Through appropriate risk evaluation, security assessments, and financial due diligence, we seek) "
                  r"to protect the security and confidentiality of [^.]*cloud computing[^.]*\.")


def theme_reads(fy):
    """Every live theme but OFFSHORE and CLOUD read on each 10-K's own words (Items 1, 1A and the annual report), text only, as in
    2014-2021: ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV and CRYPTO; GENAI (live 2022-11-30) and GLP1 (live 2023-08-08) added for
    every vintage of the range (the FY2021 vintage stands on 2022-11-30, the FY2022 vintage on 2023-08-08). No 10-K or annual report of
    the range contains 'e-commerce', 'ecommerce', 'streaming', 'electric vehicle', 'battery', 'crypto', 'bitcoin', 'blockchain', 'digital
    currenc', 'GLP-1', 'obesity' or 'weight loss' (asserted). The AI words: the FY2021 and FY2022 10-Ks name the regulation of insurers'
    'use of artificial intelligence and algorithms'; from the FY2023 10-K a risk factor on Progressive's own development and use of
    generative AI (and from the FY2025 10-K competitors incorporating it faster): AI as a technology the company adopts and is regulated
    on, not a product displacing insurance (GENAI's registered scope: software seats, IT services and BPO hours), so out of scope (the
    AWK, PG and DOW reading)."""
    flat = (K[fy].flat + " " + K13[fy].flat).lower()
    for w in ("e-commerce", "ecommerce", "streaming", "electric vehicle", "battery", "crypto", "bitcoin", "blockchain", "digital currenc",
              "glp-1", "obesity", "weight loss", "weight-loss"):
        assert w not in flat, (fy, w)
    clim = K[fy].find(r"Moreover, climate change may be contributing to the increase in frequency of severe weather events and other "
                      r"natural disasters, how long they last, and how much insured damage they cause, and may change where the events "
                      r"occur\.")
    auto = K[fy].find(r"In addition, because auto insurance constitutes a significant portion of our overall business, we may be more "
                      r"sensitive than other insurers to, and more adversely affected by, trends that could decrease auto insurance rates "
                      r"or reduce demand for auto insurance over time, such as advances in [^.]*\.")
    reg = K[fy].find(r"[^.]*use of artificial intelligence and algorithms[^.]*\.").strip()
    if fy >= 2023:
        gen = K[fy].find(r"Our development and use of new technology, such as generative (and agentic )?artificial intelligence, may present "
                         r"additional risks, may not be successful, and could have a material adverse effect on our business\.")
        ai = f"its AI words are the regulation of insurers' '{reg}' and a risk factor on its own use, '{gen}'"
        if fy >= 2025:
            ai += (", which adds '" + K[fy].find(r"Furthermore, our competitors or other third parties may be able to replace legacy systems, "
                                                 r"incorporate Advanced AI into their products and operations[^.]*\.") + "'")
    else:
        assert "generative" not in flat, fy
        ai = f"its only AI words are the regulation of insurers' '{reg}'"
    return {
        "ECOMMERCE": f"no FY{fy} 10-K word names e-commerce (the 10-K and its annual report contain neither 'e-commerce' nor 'ecommerce'); "
                     "Progressive sells insurance online and by phone as its own direct channel, no physical retail is displaced: out of "
                     "scope (text only)",
        "STREAMING": f"no FY{fy} 10-K word names streaming (the 10-K and its annual report do not contain the word): out of scope (text "
                     "only)",
        "ENERGY_TRANSITION": f"the FY{fy} 10-K's climate words are a cause of insured weather losses ('{clim}'): Progressive holds no oil, "
                             "gas or coal reserves and no refining, so nothing it owns is stranded: out of scope (the TRGP, OKE and AWK "
                             "reading; text only)",
        "EV": f"no FY{fy} 10-K word names electric vehicles or batteries (the 10-K and its annual report contain neither 'electric "
              f"vehicle' nor 'battery'); its vehicle-technology risk is '{auto}', a risk to auto insurance demand from vehicle "
              "technology, not a battery-electric powertrain displacing a product Progressive makes or sells (EV's scope is ICE "
              "powertrains, auto parts suppliers and fuel retail): out of scope (text only)",
        "CRYPTO": f"no FY{fy} 10-K word names crypto assets (the 10-K and its annual report contain none of 'crypto', 'bitcoin', "
                  "'blockchain' or 'digital currency'), and Progressive is no payments network, bank, exchange or remittance business: out "
                  "of scope (text only)",
        "GENAI": f"the FY{fy} 10-K: {ai}: AI is a technology Progressive adopts and is regulated on, and insurance is no software seat, IT "
                 "service or BPO hour (GENAI's scope), so out of scope (the AWK, PG and DOW reading; text only)",
        "GLP1": f"no FY{fy} 10-K word names GLP-1 drugs, obesity or weight loss, and Progressive sells no snack, beverage or medical device "
                "(GLP1's scope): out of scope (text only)",
    }


prev = facts["history_vintages"][-1]
assert prev["fy_label"] == "FY20" and prev["published"] <= "2021-12-31"
vintages = []
for fy in sorted(TENK):
    t, trows = TY[fy]
    s, srows = ST[fy]
    eps, esrc, rev, rsrc, npe_h, sh, ssrc, spub, srow = {}, {}, {}, {}, {}, {}, {}, {}, {}
    excluded = {}
    for y in range(fy - 9, fy + 1):
        e = t[y]["eps"]
        assert e > 0, (fy, y, "no loss year in 2012-2025: FY2008 left the history with the FY2018 10-K")
        eps[str(y)] = e
        esrc[str(y)] = sid[("10-K", fy)]
        rev[str(y)] = round(t[y]["rev"] / 1000, 4)
        rsrc[str(y)] = sid[("10-K", fy)]
        npe_h[str(y)] = round(t[y]["npe"] / 1000, 4)
        if fy - y <= 2:                               # the vintage's own statement of income reports the year
            sh[str(y)], ssrc[str(y)] = s["sh"][fy - y], sid[("10-K", fy)]
            spub[str(y)] = sources[sid[("10-K", fy)]]["published"]
            srow[str(y)] = [ln for ln in srows if re.search("equivalent (common )?shares", ln)][0]
        else:                                         # else the latest earlier vintage's (the latest statement that reports it)
            sh[str(y)], ssrc[str(y)] = prev["diluted_shares_m"][str(y)], prev["shares_sources"][str(y)]
            spub[str(y)], srow[str(y)] = prev["shares_published"][str(y)], prev["shares_rows"][str(y)]
    pti, rv, tax = s["pti"][0], s["rev"][0], s["tax"][0]
    assert abs(rv - t[fy]["rev"]) < 0.05 and abs(s["npe"][0] - t[fy]["npe"]) < 0.05, (fy, rv, t[fy])
    kind, why = why_for(fy)
    f = K13[fy]
    if fy <= 2023:   # the segment note's operating results (revenues: net premiums earned), as in 2008-2021
        j = f.index("Following are the operating results for the years ended December 31")
    else:            # from the FY2024 annual report the segment note no longer tabulates revenues by segment (Property within Personal
                     # Lines): MD&A's growth table of net premiums earned by business, the same lines (display only)
        j = f.index("Net Premiums Earned", f.index("Net Premiums Written", f.index("C. Growth")))
    groups, grows = [], []
    for nm, rx in (("Personal Lines – Agency", rf"^Agency \| {N} \|"), ("Personal Lines – Direct", rf"^Direct \| {N} \|"),
                   ("Commercial", rf"^Commercial (Auto|Lines) \| {N} \|"), ("Property", rf"^Property\d? \| {N} \|"),
                   ("Other indemnity", r"^Other indemnity\d? \| \(?[\d,]*\.?\d\)? \|")):
        ln, v = f.row(rx, j)
        c = [G.num(x) for x in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
        if nm == "Commercial":
            nm = re.match(r"^(Commercial (Auto|Lines))", ln).group(1)
        cur, pri = c[0], c[2]
        groups.append([nm, round(cur / 1000, 4), G.g1(pri, cur) if pri and pri > 0 and cur > 0 else None])
        grows.append(ln)
    rev_note = ("; from the FY2024 annual report the statements and the Ten Year Summary print whole millions, as published (the rounded "
                "figures replacing the earlier tenths, the OKE and LLY rule)" if fy >= 2024 else "")
    norm_txt = (f"GAAP diluted EPS (net income per diluted share), each year from the latest filing that reports it: the FY{fy} 10-K's "
                f"Ten Year Summary for {fy - 9}-{fy} " + (f"('{SPLIT_NOTE[fy]}'), every figure after the splits;" if SPLIT_NOTE[fy] else
                "(every year it prints follows the 2006 split, its last);") + f" the company publishes no EPS "
                "excluding one-offs (its releases list realized gains and losses and impairments as lines only), and no kept year "
                f"of {fy - 9}-{fy} meets the AAPL FY2002 test or its mirror on the items the filings list"
                + "; from 2015 EPS is net income attributable to Progressive per share, after the noncontrolling interest in ARX "
                  "(consolidated from 2015-04-01), and total revenues include ARX, as published"
                + ("; from 2018 EPS is per common share, after the Series B preferred share dividends (the preferred shares issued in "
                   "March 2018), as the statement of income and the Ten Year Summary print it" if fy >= 2018 else "")
                + "; ARX's remaining shares were acquired on 2020-04-01 (no noncontrolling interest after it)"
                + ("; FY2022 carries the $224.8M non-cash goodwill impairment of the ARX reporting unit (Property), a statement line under a "
                   "third of the year's $721.5M net income, kept (no filing prints the year without it)" if fy >= 2022 else "")
                + ("; the Series B preferred shares were redeemed in February 2024, so from then net income is all available to common "
                   "shareholders" if fy >= 2024 else "")
                + ("; FY2025 carries a $1,224M policyholder credit expense (the Florida personal auto credits, a statement line under a "
                   "tenth of the year's pre-tax income), kept" if fy >= 2025 else "") + rev_note)
    vint = {
        "published": sources[sid[("10-K", fy)]]["published"], "sources": [sid[("10-K", fy)]], "company": "The Progressive Corporation",
        "exchange": "NYSE",
        "business_line": ("personal and commercial auto insurance, personal residential and commercial property insurance, general "
                          "liability insurance and other specialty property-casualty insurance (Personal Lines through independent agents "
                          f"and direct, {groups[2][0]}, Property)" + (" (Property within Personal Lines from the FY2024 10-K)" if fy >= 2024
                                                                         else "")),
        "fy_label": f"FY{fy % 100:02d}", "kind": kind, "why": why,
        "eps_normalized": eps, "eps_sources": esrc, "eps_excluded": excluded, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "npe_usd_b": npe_h, "diluted_shares_m": sh, "shares_sources": ssrc,
        "shares_published": spub, "shares_rows": srow,
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_op_margin": round(pti / rv * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income before income taxes ${pti:,.1f}M / total revenues ${rv:,.1f}M (FY{fy} 10-K)",
        "prev_fy_pretax_margin": round(pti / rv * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pti:,.1f}M / total revenues ${rv:,.1f}M (FY{fy} 10-K)",
        "prev_fy_combined_ratio": round(100 - t[fy]["uw"], 1),
        "prev_fy_sales_growth": G.g1(t[fy - 1]["rev"], t[fy]["rev"]), "prev_fy_npe_growth": G.g1(t[fy - 1]["npe"], t[fy]["npe"]),
        "tax_rate": round(tax / pti, 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tax:,.1f}M on pre-tax ${pti:,.1f}M",
        "book_value_ps": t[fy]["bvps"],
        "groups": groups, "groups_basis": f"FY{fy % 100:02d} segment revenues (net premiums earned) by segment (FY{fy % 100:02d} growth)",
        "group_rows": grows, "pe_window_start": None, "fiscal_year": "years ended December 31",
        "normalization": norm_txt, "rows": trows + srows,
    }
    cq = cloud_words(fy)
    if cq:
        vint["cloud_quote"], vint["cloud_doc"] = cq, f"FY{fy} 10-K"
    vint["theme_reads"] = theme_reads(fy)
    vintages.append(vint)
    prev = vint

# ── the quarter-end releases (8-K Item 2.02, Exhibit 99) ──
REL = [  # key, quarter, fy, q, acc, next print (the four 2020-2021 releases: earlier prints, read for the year-ago and previous quarters)
    ("Dec20", None, 2020, 4, "0000080661-21-000006", None),
    ("Mar21", None, 2021, 1, "0000080661-21-000028", None),
    ("Jun21", None, 2021, 2, "0000080661-21-000042", None),
    ("Sep21", None, 2021, 3, "0000080661-21-000051", None),
    ("Dec21", 'Q4 2021', 2021, 4, "0000080661-22-000042", 'Q1 print (March results, mid-April)'),
    ("Mar22", 'Q1 2022', 2022, 1, "0000080661-22-000056", 'Q2 print (June results, mid-July)'),
    ("Jun22", 'Q2 2022', 2022, 2, "0000080661-22-000069", 'Q3 print (September results, mid-October)'),
    ("Sep22", 'Q3 2022', 2022, 3, "0000080661-22-000077", 'Q4 print (December results, late January)'),
    ("Dec22", 'Q4 2022', 2022, 4, "0000080661-23-000002", 'Q1 print (March results, mid-April)'),
    ("Mar23", 'Q1 2023', 2023, 1, "0000080661-23-000019", 'Q2 print (June results, mid-July)'),
    ("Jun23", 'Q2 2023', 2023, 2, "0000080661-23-000034", 'Q3 print (September results, mid-October)'),
    ("Sep23", 'Q3 2023', 2023, 3, "0000080661-23-000047", 'Q4 print (December results, late January)'),
    ("Dec23", 'Q4 2023', 2023, 4, "0000080661-24-000002", 'Q1 print (March results, mid-April)'),
    ("Mar24", 'Q1 2024', 2024, 1, "0000080661-24-000016", 'Q2 print (June results, mid-July)'),
    ("Jun24", 'Q2 2024', 2024, 2, "0000080661-24-000028", 'Q3 print (September results, mid-October)'),
    ("Sep24", 'Q3 2024', 2024, 3, "0000080661-24-000042", 'Q4 print (December results, late January)'),
    ("Dec24", 'Q4 2024', 2024, 4, "0000080661-25-000002", 'Q1 print (March results, mid-April)'),
    ("Mar25", 'Q1 2025', 2025, 1, "0000080661-25-000020", 'Q2 print (June results, mid-July)'),
    ("Jun25", 'Q2 2025', 2025, 2, "0000080661-25-000038", 'Q3 print (September results, mid-October)'),
    ("Sep25", 'Q3 2025', 2025, 3, "0000080661-25-000126", 'Q4 print (December results, late January)'),
    ("Dec25", 'Q4 2025', 2025, 4, "0000080661-26-000071", 'Q1 print (March results, mid-April)'),
    ("Mar26", 'Q1 2026', 2026, 1, "0000080661-26-000173", 'Q2 print (June results, mid-July)'),
    ("Jun26", 'Q2 2026', 2026, 2, "0000080661-26-000262", 'Q3 print (September results, mid-October)'),
    ("Sep26", 'Q3 2026', 2026, 3, "0000080661-26-000367", 'Q4 print (December results, late January)'),
]
MON = {1: "March", 2: "June", 3: "September", 4: "December"}
QW = {1: "first", 2: "second", 3: "third", 4: "fourth"}
D = {}
for key, quarter, fy, q, acc, nxt in REL:
    f = F(acc, "EX-99*")
    head = None
    if quarter:   # 'for March and the first quarter 2014', 'for June 2015' (the table's 'Month | Quarter' columns), 'for September
                  # 2017 and the third quarter of 2017' ('September | Quarter'): the opening table reports the month and the quarter
        head = f.find(rf"today reported the following results for ({MON[q]}( {fy})?( and the {QW[q]} quarter( of)? {fy})?|the month ended "
                      rf"{MON[q]} \d\d, {fy} and the {QW[q]} quarter of {fy}|the month and quarter ended {MON[q]} \d\d, {fy}):")
        tl = [ln for ln in f.lines if re.match(rf"^(Month|{MON[q]}) \| ({QW[q].title()} )?Quarter$", ln)]
        assert tl, (key, "the month and quarter table")
        G.record(f.files, tl[0])
    if quarter:
        add_source(("rel", key), acc, f"Progressive {MON[q]} {fy} results (8-K Item 2.02, Exhibit 99)",
                   f"{quarter}: the month and quarter table, the year-to-date statement of income, book value per share"
                   + ("; the full year" if q == 4 else ""))
    else:
        assert acc in by_acc, (key, "an earlier release the 2014-2017 sheet cites")
        sid[("rel", key)] = by_acc[acc]
    d = {"file": f, "acc": acc, "head": head, "table": tl[0] if quarter else None}
    top = {}
    for k, rx in {"npw": r"^Net premiums written\d? \|", "npe": r"^Net premiums earned \|", "ni": r"^Net income( \(loss\))?( (available|attributable) to Progressive)? \|",
                  "eps": r"^Per share( available to common shareholders)?\d? \|", "cr": r"^Combined ratio \|", "shq": r"^Average (diluted )?equivalent (common )?shares\d? \|"}.items():
        ln, v = f.row(rx)
        if k == "cr":     # the change cells ('| .9 pts.', '| (2.0) pts.', '| 1.3 | pts.', '| (1.0) | pts.') dropped, the ratios left
            ln2 = re.sub(r"\|\s*\(?[\d.]*\d\s*(\|\s*)?\)?\s*(\|\s*)?pts\.", "", ln)
            v = [num(c) for c in ln2.split("|")[1:]]
            if len(v) == 3:   # the January 2024 to November 2024 layout: the month's own column, then the quarter's two
                v = [v[0], None, v[1], v[2]]
        else:
            c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
            if len(c) == 4:   # the same layout: 'Month | Quarter 2024 | 2023 | Change' (no year-ago month column)
                v = [num(c[0]), None, num(c[1]), num(c[2])]
            else:
                v = [num(c[0]), num(c[1]), num(c[3]), num(c[4])]
        # the quarter's two columns are read (the print); the month's prior-year column is absent in the 2024 layout
        assert None not in (v[0], v[2], v[3]) and len(v) == 4, (key, k, ln, v)
        top[k] = (ln, v)
    d["top"] = top
    ytd = {}
    YC = r"( \| \(?\d+\)?| \| NM)?$"   # two years and, to 2023, the change column: the year-to-date statement (the top table and the month's rows differ)
    for k, rx in {"nii": rf"^Investment income \| {N} \| {N}{YC}", "rev": rf"^Total revenues \| {N} \| {N}{YC}",
                  "pti": rf"^Income (\(loss\) )?before income taxes \| {N} \| {N}{YC}",
                  "tax": rf"^Provision (\(benefit\) )?for income taxes \| {N} \| {N}{YC}",
                  "npe": rf"^Net premiums earned \| {N} \| {N}{YC}",
                  "ni": rf"^Net income( \(loss\))? \| {N} \| {N}{YC}"}.items():
        hits = [ln for ln in f.lines if re.match(rx, ln)]
        assert hits, (key, k)
        ln = hits[0]
        G.record(f.files, ln)
        c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
        ytd[k] = (ln, [num(c[0]), num(c[1])])
    d["ytd"] = ytd
    ln, v = f.row(r"^Book value per (common )?share\d? \| \$?[\d.]+$")
    d["bvps"] = (ln, v[0])
    pif = [ln for ln in f.lines if re.match(rf"^Total Personal Auto \| {N} \| {N} \|", ln, re.I)]
    d["pif"] = None
    if pif:
        G.record(f.files, pif[0])
        c = re.sub(r"\s*\|\s*\)", ")", pif[0]).split("|")[1:]
        d["pif"] = (pif[0], num(c[0]), num(c[1]))
    if q == 4 and quarter:
        # the year's diluted EPS and shares: the year-to-date computation of net income per share (its layout changes with the
        # December 2012 release: month, year, prior year in one row); asserted equal to the 10-K that follows (a check: later)
        lab = next(i for i, ln in enumerate(f.lines) if re.match(r"^Total (average )?equivalent (common )?shares - Diluted \|", ln))
        if fy <= 2011:
            yl = [ln for ln in f.lines if re.match(r"^Total equivalent shares \| [\d,]+\.\d \| [\d,]+\.\d \| \(?\d+\)?$", ln)]
            el = [ln for ln in f.lines if re.match(r"^Per share\d? \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)? \| (\(?\d+\)?|NM)$", ln)]
            assert len(yl) == 1 and len(el) == 2, (key, yl, el)          # the basic and the diluted year rows; diluted is the second
            sh_y, eps_y = num(yl[0].split("|")[1]), num(el[1].split("|")[1])
            erow, srow_ = el[1], yl[0]
        else:
            srow_ = f.lines[lab]
            el = [ln for ln in f.lines if re.match(r"^Diluted \| \(?\d*\.\d\d\)? \| \d+\.\d\d \| \d+\.\d\d$", ln)]
            erow = el[0]
            sh_y, eps_y = num(srow_.split("|")[2]), num(erow.split("|")[2])
        G.record(f.files, erow)
        G.record(f.files, srow_)
        d["year_eps"] = (erow, eps_y)
        d["year_sh"] = (srow_, sh_y)
        yl = [ln for ln in f.lines if re.match(r"^Combined ratio( \| [\d.,]+| \| NM){5,} \| [\d.]+$", ln)]   # the companywide column last
        assert len(yl) >= 2, (key, "the supplemental combined ratio rows")
        G.record(f.files, yl[1])
        d["year_cr"] = (yl[1], float(yl[1].split("|")[-1]))
    D[key] = d

order = [r[0] for r in REL]
prints = []
for n_, (key, quarter, fy, q, acc, nxt) in enumerate(REL):
    if quarter is None:
        continue
    d = D[key]
    pk = order[n_ - 1]
    prv = D[pk] if q > 1 else None
    assert prv is None or REL[n_ - 1][3] == q - 1, key
    qv = {}
    for k in ("nii", "rev", "pti"):
        cur, pri = d["ytd"][k][1]
        if prv:
            pc, pp = prv["ytd"][k][1]
            cur, pri = cur - pc, pri - pp
        qv[k] = (round(cur, 1), round(pri, 1))
    pd = D[pk]
    pprev = D[order[n_ - 2]] if REL[n_ - 1][3] > 1 else None
    prev_q_rev = pd["ytd"]["rev"][1][0] - (pprev["ytd"]["rev"][1][0] if pprev else 0)
    yk = f"{MON[q][:3]}{(fy - 1) % 100:02d}"
    bl, bp, bsrc = D[yk]["bvps"][0], D[yk]["bvps"][1], sid[("rel", yk)]
    top = d["top"]
    raw = {"revenue_m": qv["rev"][0], "revenue_prior_m": qv["rev"][1], "revenue_prev_q_m": round(prev_q_rev, 1),
           "npe_m": top["npe"][1][2], "npe_prior_m": top["npe"][1][3], "npw_m": top["npw"][1][2], "npw_prior_m": top["npw"][1][3],
           "cr": top["cr"][1][2], "cr_prior": top["cr"][1][3], "nii_m": qv["nii"][0], "nii_prior_m": qv["nii"][1],
           "pretax_m": qv["pti"][0], "pretax_prior_m": qv["pti"][1], "bvps": d["bvps"][1], "bvps_prior": bp}
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    r1 = lambda x: round(x + 0.0, 1)
    pu = lambda a, b: (b / a - 1) * 100
    pub, tm = timing(acc)
    p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": sid[("rel", key)], "release": pub, "release_time": tm,
         "raw": raw,
         "sales_b": round(raw["revenue_m"] / 1000, 3), "sales_pct": r1(pu(raw["revenue_prior_m"], raw["revenue_m"])),
         "seq_pct": r1(pu(raw["revenue_prev_q_m"], raw["revenue_m"])), "npe_pct": r1(pu(raw["npe_prior_m"], raw["npe_m"])),
         "cr": raw["cr"], "cr_bp": r1((raw["cr"] - raw["cr_prior"]) * 100), "nii_pct": r1(pu(raw["nii_prior_m"], raw["nii_m"])),
         "bvps_pct": r1(pu(raw["bvps_prior"], raw["bvps"])), "pretax_margin": round(pm + 0.0, 2), "pretax_margin_bp": r1((pm - pm0) * 100),
         "npw_pct": r1(pu(raw["npw_prior_m"], raw["npw_m"])), "bvps_now": raw["bvps"],
         "eps_q": top["eps"][1][2], "eps_q_prior": top["eps"][1][3], "op_eps_q": None, "op_eps_q_prior": None,
         "diluted_shares_m": top["shq"][1][2], "next_print": nxt, "bvps_prior_source": bsrc}
    basis = "the quarter's year-to-date statement" if q == 1 else f"the year-to-date statement less the {MON[q - 1]} release's"
    p["sales_note"] = (f"total revenues ${raw['revenue_m']:,.1f}M vs ${raw['revenue_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%; "
                       f"{basis}, both years' columns, net realized gains and losses in)")
    pif_txt = ""
    if d["pif"]:
        pif_txt = f"; Personal Auto policies in force {d['pif'][1]:,.1f}K vs {d['pif'][2]:,.1f}K ({G.g1(d['pif'][2], d['pif'][1]):+.1f}%)"
    p["npe_note"] = (f"net premiums earned ${raw['npe_m']:,.1f}M ({p['npe_pct']:+.1f}%), written ${raw['npw_m']:,.1f}M ({p['npw_pct']:+.1f}%), "
                     f"combined ratio {raw['cr']:.1f} vs {raw['cr_prior']:.1f}{pif_txt}")
    e_lab = ("basic (a net loss: the release discloses basic EPS, diluted being antidilutive)"
             if top["eps"][1][2] < 0 or top["eps"][1][3] < 0 else "diluted")
    fm = lambda x: "$(%.2f)" % -x if x < 0 else "$%.2f" % x
    p["eps_note"] = (f"quarter EPS {fm(p['eps_q'])} vs {fm(p['eps_q_prior'])} ({e_lab}); income before income taxes ${raw['pretax_m']:,.1f}M vs "
                     f"${raw['pretax_prior_m']:,.1f}M, investment income ${raw['nii_m']:,.1f}M ({p['nii_pct']:+.1f}%)")
    p["shares_note"] = (f"{p['diluted_shares_m']:,.1f}M average equivalent shares in the quarter; book value per share ${raw['bvps']:.2f} vs "
                        f"${raw['bvps_prior']:.2f} a year earlier")
    p["rows"] = {"top": [v[0] for v in top.values()], "ytd": [v[0] for v in d["ytd"].values()], "bvps": d["bvps"][0],
                 "ytd_prev": [v[0] for v in prv["ytd"].values()] if prv else [], "bvps_prior": bl, "head": d["head"], "table": d["table"]}
    if key == "Jun22":    # the ARX goodwill impairment, a statement line of the quarter (and of FY2022), in the figures as published
        w = d["file"].find(r"Goodwill impairment \| 224\.8 \| Reflects partial write down of goodwill associated with the ARX Holding "
                           r"Corp\. acquisition\.")
        p["note"] = (f"'{w}' (the month's statement): a non-cash charge in the quarter's pre-tax income as published (no filing prints "
                     "the quarter or the year without it)")
    if key == "Mar24":
        w = d["file"].find(r"Includes the original issuance costs and excise tax related to the preferred share redemption in February "
                           r"2024\.")
        p["note"] = (f"'{w}' (a footnote of the release's per-share computation): the Series B preferred shares were redeemed in "
                     "February 2024, so from then no preferred dividend is deducted and net income is all available to common "
                     "shareholders, as published")
    if key in ("Sep25", "Dec25"):
        w = d["file"].find(r"Policyholder credit expense \| [\d,]+ \| 0")
        p["note"] = (f"'{w}' (the year-to-date statement's row): the Florida personal auto policyholder credits accrued from September "
                     "2025 are an expense line of the statement of income, in the quarter's pre-tax income as published (no figure "
                     "excludes them)")
    if q == 4:
        ytd = d["ytd"]
        eps_y, sh_y = d["year_eps"][1], d["year_sh"][1]
        rv, pt_, tx_ = ytd["rev"][1][0], ytd["pti"][1][0], ytd["tax"][1][0]
        # a check against the 10-K that follows the release (not read by any model before the 10-K's own date)
        s10 = ST[fy][0]
        assert (eps_y, sh_y) == (s10["eps"][0], s10["sh"][0]), (key, eps_y, sh_y, s10["eps"][0], s10["sh"][0])
        assert eps_y > 0
        a_ = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_y,
              "revenue_usd_b": round(rv / 1000, 4), "npe_usd_b": round(ytd["npe"][1][0] / 1000, 4), "diluted_shares_m": sh_y,
              "normalization_note": f"FY{fy % 100:02d} ${eps_y:.2f} diluted from the {quarter} release ({pub}) until the 10-K",
              "op_margin": round(pt_ / rv * 100, 2),
              "op_margin_note": f"FY{fy % 100:02d} income before income taxes ${pt_:,.1f}M / total revenues ${rv:,.1f}M ({quarter} release)",
              "pretax_margin": round(pt_ / rv * 100, 2),
              "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pt_:,.1f}M / total revenues ${rv:,.1f}M ({quarter} release)",
              "sales_growth": G.g1(ytd["rev"][1][1], rv), "npe_growth": G.g1(ytd["npe"][1][1], ytd["npe"][1][0]),
              "book_value_ps": raw["bvps"], "tax_rate": round(tx_ / pt_, 4),
              "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tx_:,.1f}M on pre-tax ${pt_:,.1f}M",
              "combined_ratio": d["year_cr"][1], "cr_row": d["year_cr"][0], "eps_row": d["year_eps"][0], "shares_row": d["year_sh"][0]}
        p["fy_actual"] = a_
    prints.append(p)

# ── identity check: each Q1-Q3 print's derived quarter equals the three-month columns of the 10-Q that follows it (not read by any
# model: the 10-Q is published weeks after the print) ──
TENQ = {"Q1 2022": "0000080661-22-000058", "Q2 2022": "0000080661-22-000071", "Q3 2022": "0000080661-22-000080",
        "Q1 2023": "0000080661-23-000023", "Q2 2023": "0000080661-23-000037", "Q3 2023": "0000080661-23-000049",
        "Q1 2024": "0000080661-24-000018", "Q2 2024": "0000080661-24-000031", "Q3 2024": "0000080661-24-000045",
        "Q1 2025": "0000080661-25-000023", "Q2 2025": "0000080661-25-000051", "Q3 2025": "0000080661-25-000129",
        "Q1 2026": "0000080661-26-000177", "Q2 2026": "0000080661-26-000308", "Q3 2026": "0000080661-26-000379"}
nq = nq_exact = 0
for p in prints:
    if p["quarter"] not in TENQ:
        continue
    f = F(TENQ[p["quarter"]], "10-Q*")
    for k, rx in {"revenue": r"^Total revenues \|", "nii": r"^Investment income \|", "pretax": r"^Income( \(loss\))? before income taxes \|"}.items():
        c = [num(x) for x in re.sub(r"\s*\|\s*\)", ")", f.row(rx)[0]).split("|")[1:]]
        # whole millions from the December 2024 results: a quarter derived from two rounded year-to-date figures may differ from the
        # 10-Q's own rounded quarter by $1 million (counted); in tenths (to 2024) it must be equal
        tol = 1.0 if p["fy"] >= 2025 else 0.05
        dv = max(abs(c[0] - p["raw"][f"{k}_m"]), abs(c[1] - p["raw"][f"{k}_prior_m"]))
        assert dv <= tol + 1e-9, (p["quarter"], k, c, p["raw"])
        nq += 1
        nq_exact += dv < 1e-9

# ── dividends: the annual rate on the common shares, from the filing that first states each declaration ──
# To 2018 the annual variable dividend (the 2007 encoding). The 8-K of 2018-12-12 terminates that policy after the 2018 dividend ('In lieu
# of the annual variable dividend policy, beginning in 2019, the Board expects to declare regular, quarterly common share dividends and,
# on at least an annual basis, consider declaring an additional common share dividend'), an intention with no amount: from then the rate
# is four times the latest declared quarterly dividend plus the latest annual dividend declared under the new policy (decided here; the
# Ten Year Summary's 'Dividends declared per common share' prints the same yearly sums, 2.65 for 2019 and 4.90 for 2020: a check, later).
dividends = []
f = D["Dec21"]["file"]
qd = f.find(r"The Board of Directors declared an annual common share dividend of \$1\.50 per share and a quarterly common share dividend of "
            r"\$0\.10 per share in December 2021")
dividends.append({"published": timing(D["Dec21"]["acc"])[0], "annual": 1.9, "source": sid[("rel", "Dec21")],
                  "note": f"$1.90 a year, four times the $0.10 quarterly dividend plus the $1.50 annual dividend ('{qd}', a footnote of the "
                          "Q4 2021 release); the December 2021 declarations were in no earlier filing"})
f = K13[2022]
qd = f.find(r"The Board decided not to declare an annual-variable dividend for 2022 after assessing our capital position, existing capital "
            r"resources, and expected future capital needs[^.]*\.")
dividends.append({"published": sources[sid[("10-K", 2022)]]["published"], "annual": 0.4, "source": sid[("10-K", 2022)],
                  "note": f"$0.40 a year, four times the $0.10 quarterly dividend and no annual dividend for 2022 ('{qd}', the FY2022 10-K, "
                          "the first filing that states it; the November 2022 results name only the quarterly declaration)"})
f = K13[2023]
qd = f.find(r"Due to our strong capital position, the Board of Directors declared a \$0\.75 per common share annual-variable dividend, "
            r"which was in addition to the quarterly \$0\.10 per common share dividend")
dividends.append({"published": sources[sid[("10-K", 2023)]]["published"], "annual": 1.15, "source": sid[("10-K", 2023)],
                  "note": f"$1.15 a year, four times the $0.10 quarterly dividend plus the $0.75 annual dividend ('{qd}', the FY2023 10-K, "
                          "the first filing that states it)"})
A_DEC24 = "0000080661-24-000049"    # the November 2024 results (Item 7.01): the December 2024 declarations
add_source(("mon", "Nov24"), A_DEC24, "Progressive November 2024 results (8-K Item 7.01, Exhibit 99)",
           "the quarterly ($0.10) and annual ($4.50) common share dividends declared in December 2024")
f = F(A_DEC24, "EX-99*")
qd = f.find(r"As previously disclosed, in December 2024, the Board of Directors declared an annual common share dividend of \$4\.50 per "
            r"share and a quarterly common share dividend of \$0\.10 per share\.")
dividends.append({"published": timing(A_DEC24)[0], "annual": 4.9, "source": sid[("mon", "Nov24")],
                  "note": f"$4.90 a year, four times the $0.10 quarterly dividend plus the $4.50 annual dividend ('{qd}'; no earlier filing "
                          "states it)"})
A_DEC25 = "0000080661-25-000142"    # the November 2025 results (Item 7.01): the December 2025 declarations
add_source(("mon", "Nov25"), A_DEC25, "Progressive November 2025 results (8-K Item 7.01, Exhibit 99)",
           "the quarterly ($0.10) and annual ($13.50) common share dividends declared in December 2025")
f = F(A_DEC25, "EX-99*")
qd = f.find(r"As previously announced, in December 2025, the Board of Directors declared an annual common share dividend of \$13\.50 "
            r"per share and a quarterly common share dividend of \$0\.10 per share\.")
dividends.append({"published": timing(A_DEC25)[0], "annual": 13.9, "source": sid[("mon", "Nov25")],
                  "note": f"$13.90 a year, four times the $0.10 quarterly dividend plus the $13.50 annual dividend ('{qd}'; no earlier "
                          "filing states it)"})
assert [d_["annual"] for d_ in dividends] == [1.9, 0.4, 1.15, 4.9, 13.9]
ln = K13[2025].row(r"^Dividends declared per common share\d? \|")[0]     # a check against the FY2025 Ten Year Summary (read by no model
v = [x for x in cells(ln) if x is not None]                               # before its date)
assert v == [13.9, 4.9, 1.15, 0.4, 1.9], (ln, v)
specials = []    # no special dividend declared in 2022-2026 (the December annual dividends are the policy's own, in the rate)

# ── the other months' releases (8-K Item 7.01): read, no print; and every other 8-K of the range, each with its reason ──
monthly, other = [], []
quarter_accs = {r[4] for r in REL}
for acc, r in sorted(FIL.items(), key=lambda kv: kv[1][1]):
    if r[2] not in ("8-K", "8-K/A") or not ("2022-01-01" <= r[0] <= "2026-12-11") or acc in quarter_accs:
        continue
    fs = glob.glob(os.path.join(R, "eightk", acc, "EX-99*.rows.txt"))
    t = open(fs[0], encoding="utf-8", errors="replace").read() if fs else ""
    # 'for January 2022', 'for the month ended January 31, 2024': a month and the year to date, no quarter
    m = re.search(r"today reported the following results for (the month ended )?([A-Za-z]+ (\d\d, )?\d{4})", norm(t))
    if m and "quarter" not in norm(t)[m.start():m.end() + 30]:
        h = F(acc, "EX-99*").find(r"today reported the following results for (the month ended )?[A-Za-z]+ (\d\d, )?\d{4}")
        monthly.append({"month": m.group(2), "acc": acc, "published": timing(acc)[0], "headline": h})
        continue
    items = r[5]
    k8 = norm(open(glob.glob(os.path.join(R, "eightk", acc, "8-K*.rows.txt"))[0], encoding="utf-8").read())
    why_ = []
    if acc == "0000080661-22-000086":
        why_.append("updated Hurricane Ian loss estimates for the Property business (Item 7.01): an estimate of a quarter's losses already "
                    "reported, no guide for a fiscal year (no field); the losses reach the figures as the releases publish them")
    if acc == "0000080661-26-000310":
        why_.append("a report on the Catastrophe Reinsurance Program (Item 7.01, Exhibit 99, after the close): reinsurance layers and "
                    "retentions, no guided number")
    if "8.01" in items and re.search(r"Senior Notes|Underwriting Agreement|Indenture", k8):
        why_.append("a debt offering (Senior Notes; Item 8.01): no guided number")
    if re.search(r"declared the Company[’']s quarterly common share dividend in the amount of ten cents \(\$0\.10\)", k8):
        why_.append("a quarterly common share dividend of $0.10, the rate already in the dividend (Item 7.01), and the Series B preferred "
                    "dividend where declared (in EPS as published)")
    if acc == "0000080661-23-000047":
        why_.append("(beside the Q3 2023 print) a Series B preferred dividend (Item 7.01), in EPS as published")
    if re.search(r"5\.0[237]", items) or not why_:
        why_.append("officers, directors, votes, bylaws or compensation plans (Items 5.02, 5.03, 5.07): no guided number")
    other.append({"acc": acc, "accepted": f"{accepted(acc):%Y-%m-%d %H:%M} ET", "items": items, "why": "; ".join(why_)})
assert len(monthly) == 39, len(monthly)          # 4 years x 8 months that end no quarter, and 7 of 2026 to October

facts["sources"] = sources
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["dividends"] = facts["dividends"] + dividends
facts["special_dividends"] = facts["special_dividends"] + specials
facts["monthly_releases"] = facts["monthly_releases"] + [{k: v for k, v in m.items() if k != "published"} for m in monthly]
facts["other_8k_2226"] = other
facts["_doc"] = facts["_doc"].replace(" and gen_pgr_1821.py (2018-2021) from", ", gen_pgr_1821.py (2018-2021) and gen_pgr_2226.py (2022-2026) from")
assert "gen_pgr_2226.py" in facts["_doc"]
for k, v in EARLIER.items():                     # every earlier fact unchanged
    if k in ("sources", "history_vintages", "prints", "dividends", "special_dividends", "monthly_releases", "_doc"):
        old = json.loads(v)
        new = facts[k]
        if isinstance(old, dict):
            assert all(json.dumps(new[x], sort_keys=True) == json.dumps(old[x], sort_keys=True) for x in old), k
        elif isinstance(old, list):
            assert [json.dumps(x, sort_keys=True) for x in new[:len(old)]] == [json.dumps(x, sort_keys=True) for x in old], k
    else:
        assert json.dumps(facts[k], sort_keys=True) == v, k
out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_pgr_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(dividends)} dividends, +{len(specials)} specials, "
      f"{len(monthly)} monthly, {len(other)} other 8-Ks; 10-Q identity {nq} of {nq} within rounding ({nq_exact} exact); "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for v in vintages:
    print(v["published"], v["fy_label"], v["kind"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], {k: p[k] for k in ("sales_pct", "seq_pct", "npe_pct", "cr_bp", "nii_pct", "bvps_pct",
                                                           "pretax_margin_bp", "eps_q", "eps_q_prior", "diluted_shares_m")},
          p.get("fy_actual", {}).get("eps_normalized"))
for d_ in dividends:
    print(d_["published"], d_["annual"])
for o in other:
    print(o["accepted"], o["items"], o["why"][:70])
