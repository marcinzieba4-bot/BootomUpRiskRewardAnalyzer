#!/usr/bin/env python3
"""
Extend retro/facts/PGR.json with 2014-2017 (retro/README.md, "PGR 2014-2017"), from The Progressive Corporation's own SEC filings
(CIK 80661).

Reads the sheet gen_pgr_1013.py wrote (2008-2013) and asserts every earlier fact unchanged, then appends, from the filings accepted from
2014-01-01 to 2017-12-31, read exactly as gen_pgr_1013.py reads 2010-2013:
  - the FY2013-FY2016 10-K vintages: each annual report's Ten Year Summary, its statement of income (a year the statement no longer
    prints carries its diluted shares from the latest earlier vintage that does), its segment table (the Property segment from FY2015,
    ARX Holding Corp. consolidated from 2015-04-01 as published) and Items 1 and 1A's words (the business, the cyclical sentences, the
    'earnings estimates' sentence, the cloud words and, for the themes live from 2015, each 10-K's own words: 'theme_reads');
  - the 16 quarter-end releases (Q4 2013 to Q3 2017) as prints, each Q4 with its full year until the 10-K ('fy_actual'); from Q2 2015
    the releases' EPS is net income available (from Q4 2016, attributable) to Progressive per share, after the noncontrolling interest
    in ARX, and their income before income taxes is the consolidated figure, as published;
  - the annual variable dividends, each amount from the Q4 release that first states it;
  - the other months' releases (read: no quarter, no print) and the other 8-Ks, each with the reason it adds nothing (the ARX agreement
    of 2014-12-16 is a pending deal, text until its 2015-04-01 close).

    python3 -I retro/generators/pgr/gen_pgr_1417.py --filings <dir> [--sheet retro/facts/PGR.json] [--out ...]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pgr_1417.json

<dir> is the edgar.py folder of gen_pgr.py and gen_pgr_1013.py, with the 2014-2017 filings added:
    python3 retro/tools/edgar.py fetch 80661 <dir> --from 2006-10-01 --to 2018-03-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
Extending it (2018 on): a gen_pgr_1821.py that reads this sheet, asserts every earlier fact unchanged and appends the later filings; the
Q4 2017 release (2018-01-24) and the FY2017 10-K come first; the December 2017 release (2017-12-13) already states that the 2017 annual
variable dividend's amount will be announced in the year-end release.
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
assert max(p["published"] for p in facts["prints"]) <= "2013-12-31", "the sheet already holds later prints"
sources = facts["sources"]
by_acc = {s["url"].split("/")[-1][:-4]: k for k, s in sources.items()}
sid = {}


def accepted(acc):
    """EDGAR's acceptance time in ET."""
    return dt.datetime.fromisoformat(FIL[acc][1].replace("Z", "+00:00")).astimezone(ET)


def timing(acc, what="8-K"):
    """The 'filed' words and the date a fact gets: every filing of the range was accepted before the 16:00 ET close (asserted)."""
    t = accepted(acc)
    hm = t.hour * 60 + t.minute
    assert hm < 16 * 60, (acc, t, "accepted after the close: needs the next-trading-day date")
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
TENK = {2013: "0000080661-14-000010", 2014: "0000080661-15-000010", 2015: "0000080661-16-000080", 2016: "0000080661-17-000012"}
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
               "bvps": r"^Book value per (C|c)ommon (S|s)hare\d? \|", "eps": r"^Per share\d? \|", "ni": r"^Net income( \(loss\))?( attributable to Progressive)? \|"}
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


TY = {fy: ten_year(fy) for fy in TENK}
SPLIT_NOTE = {}
for fy in TENK:   # the FY2016 annual report no longer names the 2006 split (no 'stock split' in it, asserted): every year it prints, 2007
                  # on, follows the split
    if fy <= 2015:
        SPLIT_NOTE[fy] = K13[fy].find(r"All (\| )?share and per share amounts were adjusted for the [^.]*stock split\.")
        assert "4-for-1" in SPLIT_NOTE[fy] and "3-for-1" not in SPLIT_NOTE[fy], (fy, SPLIT_NOTE[fy])
    else:
        assert "stock split" not in K13[fy].flat.lower(), fy
        SPLIT_NOTE[fy] = None


def stmt(fy):
    """The statement of income's three years (latest first): investment income, total revenues, income before income taxes, the
    provision, net premiums earned and the diluted shares."""
    f = K13[fy]
    out, rows = {}, []
    for k, rx in {"nii": r"^Investment income \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                  "rev": r"^Total revenues \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                  "pti": r"^Income (\(loss\) )?before income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)?$",
                  "tax": r"^Provision (\(benefit\) )?for income taxes \|",
                  "npe": r"^Net premiums earned \| \$?[\d,]+\.\d \| \$?[\d,]+\.\d \| \$?[\d,]+\.\d$",
                  "sh": r"^Total (average )?equivalent shares( — Diluted)? \| [\d,]+\.\d \| [\d,]+\.\d \| [\d,]+\.\d$",
                  "eps": r"^(Per share\d?|Diluted: (Net income|Earnings) per share) \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)?$"}.items():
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
    biz = f.find(r"Our insurance subsidiaries and (mutual insurance company affiliate|affiliates) provide personal [^.]*insurance and related "
                 r"services\.")
    noest = f.find(r"We also do not provide earnings estimates to the market and do not comment on earnings estimates by analysts\.")
    cyc = f.find(r"Historically, the auto (insurance industry has been known as a cyclical industry|and property insurance markets have been "
                 r"(known|described) as cyclical), with periods of relatively strong profitability being followed by increased pricing "
                 r"competition among insurers\.")
    cyc2 = f.find(r"We cannot be certain whether and to what extent such cyclicality is currently impacting the auto (insurance market|or "
                  r"property insurance markets), nor can we predict whether it will do so in the future\.")
    return ("CYCLICAL", f"'{biz}' '{cyc}' '{cyc2}' (FY{fy} 10-K, Items 1 and 1A): the company's own industry, called cyclical in its own "
            "words (the CB, XOM and CAT reading, as from the FY2008 10-K), so CYCLICAL (label only); "
            f"'{noest}'")


def cloud_words(fy):
    """CLOUD (live 2012-10-30) read on the 10-K's own words: each 10-K of the range names 'cloud computing' as a service Progressive buys
    from its vendors (the FY2013-FY2014 10-Ks in the 2010-2013 sentence, the FY2015-FY2016 10-Ks in the security sentence)."""
    f = K[fy]
    if fy <= 2014:
        return f.find(r"We also conduct significant business functions and computer operations using the systems of third-party vendors, "
                      r"which may provide software, data storage, communication, and other computer services to us \(some of which may be "
                      r"referred to as “cloud computing”\)\.")
    assert "We also conduct significant business functions" not in f.flat, fy
    return f.find(r"In addition, we seek to protect the security and confidentiality of information provided to our vendors under “cloud "
                  r"computing” or other arrangements through appropriate risk evaluation, security and financial due diligence, contracts "
                  r"designed to require high security and confidentiality standards, and review of third-party [^.]*\.")


def theme_reads(fy):
    """The themes live from 2015 (ECOMMERCE 2015-01-01, STREAMING 2015-08-04, ENERGY_TRANSITION 2015-12-12), read on each 10-K's own
    words (Items 1, 1A and the annual report), text only: no 10-K of the range contains 'e-commerce' or 'streaming' (asserted); the
    climate words are a cause of insured weather losses, and oil and gas prices a driver of how much people drive: Progressive holds
    no reserves or refining, so ENERGY_TRANSITION is out of scope (the TRGP, OKE and AWK reading)."""
    flat = (K[fy].flat + " " + K13[fy].flat).lower()
    for w in ("e-commerce", "ecommerce", "streaming"):
        assert w not in flat, (fy, w)
    clim = K[fy].find(r"Moreover, changing climate conditions, whether due to an increase in average temperatures \(global climate "
                      r"change\) or other causes, may increase how often severe weather events and other natural disasters occur and how "
                      r"much insured damage they cause\.")
    oil = (K[fy].find(r"changing vehicle usage and driving patterns, (as influenced by|which may be influenced by) oil and gas prices")
           if fy >= 2014 else None)
    return {
        "ECOMMERCE": f"no FY{fy} 10-K word names e-commerce (the 10-K and its annual report contain neither 'e-commerce' nor 'ecommerce'); "
                     "Progressive sells insurance online and by phone as its own direct channel, no physical retail is displaced: out of "
                     "scope (text only)",
        "STREAMING": f"no FY{fy} 10-K word names streaming (the 10-K and its annual report do not contain the word): out of scope (text "
                     "only)",
        "ENERGY_TRANSITION": f"the FY{fy} 10-K's climate words are a cause of insured weather losses ('{clim}')"
                             + (f" and oil and gas prices a driver of how much people drive ('{oil}')" if oil else "")
                             + ": Progressive holds no oil, gas or coal reserves and no refining, so nothing it owns is stranded: out of "
                               "scope (the TRGP, OKE and AWK reading; text only)",
    }


prev = facts["history_vintages"][-1]
assert prev["published"] == "2013-02-26" and prev["fy_label"] == "FY12"
vintages = []
for fy in sorted(TENK):
    t, trows = TY[fy]
    s, srows = ST[fy]
    eps, esrc, rev, rsrc, npe_h, sh, ssrc, spub, srow = {}, {}, {}, {}, {}, {}, {}, {}, {}
    excluded = {}
    for y in range(fy - 9, fy + 1):
        e = t[y]["eps"]
        if e < 0:      # FY2008: a loss, excluded (method r2), a gap once later years are in
            assert y == 2008, (fy, y)
            ni8 = t[y]["ni"]
            excluded[str(y)] = (f"a loss (GAAP $(0.10) a share, net loss ${-ni8:,.1f}M, the FY{fy} 10-K's Ten Year Summary, whose figure "
                                "for the year is basic, diluted being antidilutive): no filing publishes the year excluding its realized "
                                "losses and impairments (realized gains and losses recur, the CB rule), so it is excluded as in the FY2008 "
                                "vintage, a gap once later years are in (the MU and NEM gap reading): its own days stay out of the P/E "
                                "window and growth is measured only between years in the history")
        else:
            eps[str(y)] = e
        esrc[str(y)] = sid[("10-K", fy)]
        rev[str(y)] = round(t[y]["rev"] / 1000, 4)
        rsrc[str(y)] = sid[("10-K", fy)]
        npe_h[str(y)] = round(t[y]["npe"] / 1000, 4)
        if fy - y <= 2:                               # the vintage's own statement of income reports the year
            sh[str(y)], ssrc[str(y)] = s["sh"][fy - y], sid[("10-K", fy)]
            spub[str(y)] = sources[sid[("10-K", fy)]]["published"]
            srow[str(y)] = [ln for ln in srows if "equivalent shares" in ln][0]
        else:                                         # else the latest earlier vintage's (the latest statement that reports it)
            sh[str(y)], ssrc[str(y)] = prev["diluted_shares_m"][str(y)], prev["shares_sources"][str(y)]
            spub[str(y)], srow[str(y)] = prev["shares_published"][str(y)], prev["shares_rows"][str(y)]
    pti, rv, tax = s["pti"][0], s["rev"][0], s["tax"][0]
    assert abs(rv - t[fy]["rev"]) < 0.05 and abs(s["npe"][0] - t[fy]["npe"]) < 0.05, (fy, rv, t[fy])
    kind, why = why_for(fy)
    f = K13[fy]
    j = f.index("Following are the operating results for the years ended December 31")
    groups, grows = [], []
    for nm, rx in (("Personal Lines – Agency", r"^Agency \| [\d,]+\.\d \|"), ("Personal Lines – Direct", r"^Direct \| [\d,]+\.\d \|"),
                   ("Commercial", r"^Commercial (Auto|Lines) \| [\d,]+\.\d \|"), ("Property", r"^Property\d? \| [\d,]+\.\d \|"),
                   ("Other indemnity", r"^Other indemnity\d? \| \(?[\d,]*\.?\d\)? \|")):
        if nm == "Property" and fy <= 2014:
            continue
        ln, v = f.row(rx, j)
        c = [G.num(x) for x in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
        if nm == "Commercial":
            nm = re.match(r"^(Commercial (Auto|Lines))", ln).group(1)
        cur, pri = c[0], c[2]
        groups.append([nm, round(cur / 1000, 4), G.g1(pri, cur) if pri and pri > 0 and cur > 0 else None])
        grows.append(ln)
    rev_note = ""
    norm_txt = (f"GAAP diluted EPS (net income per diluted share), each year from the latest filing that reports it: the FY{fy} 10-K's "
                f"Ten Year Summary for {fy - 9}-{fy} " + (f"('{SPLIT_NOTE[fy]}'), every figure after the splits;" if SPLIT_NOTE[fy] else
                "(every year it prints follows the 2006 split, its last);") + f" the company publishes no EPS "
                "excluding one-offs (its releases list realized gains and losses and impairments as lines only), and no kept year "
                f"of {fy - 9}-{fy} meets the AAPL FY2002 test or its mirror on the items the filings list"
                + "; FY2008 is a loss, excluded (a gap)"
                + ("; from 2015 EPS is net income attributable to Progressive per share, after the noncontrolling interest in ARX "
                   "(consolidated from 2015-04-01), and total revenues include ARX, as published" if fy >= 2015 else "") + rev_note)
    vint = {
        "published": sources[sid[("10-K", fy)]]["published"], "sources": [sid[("10-K", fy)]], "company": "The Progressive Corporation",
        "exchange": "NYSE",
        "business_line": ("personal and commercial auto insurance and other specialty property-casualty insurance (Personal Lines "
                          f"through independent agents and direct, {groups[2][0]})" if fy <= 2014 else
                          "personal and commercial auto insurance, residential property insurance and other specialty property-casualty "
                          f"insurance (Personal Lines through independent agents and direct, {groups[2][0]}, Property)"),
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
        vint["cloud_quote"], vint["cloud_doc"] = cq, f"FY{fy} 10-K, Item 1A"
    vint["theme_reads"] = theme_reads(fy)
    vintages.append(vint)
    prev = vint

# ── the quarter-end releases (8-K Item 2.02, Exhibit 99) ──
REL = [  # key, quarter, fy, q, acc, next print (the four 2013 releases: earlier prints, read for the year-ago and previous quarters)
    ("Dec12", None, 2012, 4, "0001193125-13-016777", None),
    ("Mar13", None, 2013, 1, "0001193125-13-148475", None),
    ("Jun13", None, 2013, 2, "0001193125-13-287784", None),
    ("Sep13", None, 2013, 3, "0000080661-13-000084", None),
    ("Dec13", 'Q4 2013', 2013, 4, "0000080661-14-000003", 'Q1 print (March results, mid-April)'),
    ("Mar14", 'Q1 2014', 2014, 1, "0000080661-14-000019", 'Q2 print (June results, mid-July)'),
    ("Jun14", 'Q2 2014', 2014, 2, "0000080661-14-000033", 'Q3 print (September results, mid-October)'),
    ("Sep14", 'Q3 2014', 2014, 3, "0000080661-14-000045", 'Q4 print (December results, mid-January)'),
    ("Dec14", 'Q4 2014', 2014, 4, "0000080661-15-000003", 'Q1 print (March results, mid-April)'),
    ("Mar15", 'Q1 2015', 2015, 1, "0000080661-15-000023", 'Q2 print (June results, mid-July)'),
    ("Jun15", 'Q2 2015', 2015, 2, "0000080661-15-000037", 'Q3 print (September results, mid-October)'),
    ("Sep15", 'Q3 2015', 2015, 3, "0000080661-15-000052", 'Q4 print (December results, mid-January)'),
    ("Dec15", 'Q4 2015', 2015, 4, "0000080661-16-000068", 'Q1 print (March results, mid-April)'),
    ("Mar16", 'Q1 2016', 2016, 1, "0000080661-16-000093", 'Q2 print (June results, mid-July)'),
    ("Jun16", 'Q2 2016', 2016, 2, "0000080661-16-000113", 'Q3 print (September results, mid-October)'),
    ("Sep16", 'Q3 2016', 2016, 3, "0000080661-16-000125", 'Q4 print (December results, mid-January)'),
    ("Dec16", 'Q4 2016', 2016, 4, "0000080661-17-000004", 'Q1 print (March results, mid-April)'),
    ("Mar17", 'Q1 2017', 2017, 1, "0000080661-17-000023", 'Q2 print (June results, mid-July)'),
    ("Jun17", 'Q2 2017', 2017, 2, "0000080661-17-000047", 'Q3 print (September results, mid-October)'),
    ("Sep17", 'Q3 2017', 2017, 3, "0000080661-17-000063", 'Q4 print (December results, mid-January)'),
]
MON = {1: "March", 2: "June", 3: "September", 4: "December"}
QW = {1: "first", 2: "second", 3: "third", 4: "fourth"}
D = {}
for key, quarter, fy, q, acc, nxt in REL:
    f = F(acc, "EX-99*")
    head = None
    if quarter:   # 'for March and the first quarter 2014', 'for June 2015' (the table's 'Month | Quarter' columns), 'for September
                  # 2017 and the third quarter of 2017' ('September | Quarter'): the opening table reports the month and the quarter
        head = f.find(rf"today reported the following results for {MON[q]}( {fy})?( and the {QW[q]} quarter( of)? {fy})?:")
        tl = [ln for ln in f.lines if re.match(rf"^(Month|{MON[q]}) \| ({QW[q].title()} )?Quarter$", ln)]
        assert tl, (key, "the month and quarter table")
        G.record(f.files, tl[0])
    if quarter:
        add_source(("rel", key), acc, f"Progressive {MON[q]} {fy} results (8-K Item 2.02, Exhibit 99)",
                   f"{quarter}: the month and quarter table, the year-to-date statement of income, book value per share"
                   + ("; the full year" if q == 4 else ""))
    else:
        assert acc in by_acc, (key, "an earlier release the 2008-2009 sheet cites")
        sid[("rel", key)] = by_acc[acc]
    d = {"file": f, "acc": acc, "head": head, "table": tl[0] if quarter else None}
    top = {}
    for k, rx in {"npw": r"^Net premiums written\d? \|", "npe": r"^Net premiums earned \|", "ni": r"^Net income( \(loss\))?( (available|attributable) to Progressive)? \|",
                  "eps": r"^Per share\d? \|", "cr": r"^Combined ratio \|", "shq": r"^Average (diluted )?equivalent shares\d? \|"}.items():
        ln, v = f.row(rx)
        if k == "cr":     # the change cells ('| .9 pts.', '| (2.0) pts.', '| 1.3 | pts.', '| (1.0) | pts.') dropped, the four ratios left
            ln2 = re.sub(r"\|\s*\(?[\d.]*\d\s*(\|\s*)?\)?\s*(\|\s*)?pts\.", "", ln)
            v = [num(c) for c in ln2.split("|")[1:]]
        else:
            c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
            v = [num(c[0]), num(c[1]), num(c[3]), num(c[4])]
        assert None not in v and len(v) == 4, (key, k, ln, v)
        top[k] = (ln, v)
    d["top"] = top
    ytd = {}
    for k, rx in {"nii": r"^Investment income \| [\d,]+\.\d \| [\d,]+\.\d \|", "rev": r"^Total revenues \| [\d,]+\.\d \| [\d,]+\.\d \|",
                  "pti": r"^Income (\(loss\) )?before income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \|",
                  "tax": r"^Provision (\(benefit\) )?for income taxes \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \|",
                  "npe": r"^Net premiums earned \| [\d,]+\.\d \| [\d,]+\.\d \| \(?\d+\)?$",
                  "ni": r"^Net income( \(loss\))? \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \| \(?\d+\)?$|^Net income( \(loss\))? \| \(?[\d,]+\.\d\)? \| \(?[\d,]+\.\d\)? \| NM$"}.items():
        hits = [ln for ln in f.lines if re.match(rx, ln)]
        assert hits, (key, k)
        ln = hits[0]
        G.record(f.files, ln)
        c = re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]
        ytd[k] = (ln, [num(c[0]), num(c[1])])
    d["ytd"] = ytd
    ln, v = f.row(r"^Book value per share\d? \| \$?[\d.]+$")
    d["bvps"] = (ln, v[0])
    pif = [ln for ln in f.lines if re.match(r"^Total Personal Auto \| [\d,]+\.\d \| [\d,]+\.\d \|", ln, re.I)]
    d["pif"] = None
    if pif:
        G.record(f.files, pif[0])
        c = re.sub(r"\s*\|\s*\)", ")", pif[0]).split("|")[1:]
        d["pif"] = (pif[0], num(c[0]), num(c[1]))
    if q == 4 and quarter:
        # the year's diluted EPS and shares: the year-to-date computation of net income per share (its layout changes with the
        # December 2012 release: month, year, prior year in one row); asserted equal to the 10-K that follows (a check: later)
        lab = f.index("Diluted:" if fy <= 2011 else "Total equivalent shares - Diluted")
        if fy <= 2011:
            yl = [ln for ln in f.lines if re.match(r"^Total equivalent shares \| [\d,]+\.\d \| [\d,]+\.\d \| \(?\d+\)?$", ln)]
            el = [ln for ln in f.lines if re.match(r"^Per share\d? \| \(?\.?\d*\.\d\d\)? \| \(?\.?\d*\.\d\d\)? \| (\(?\d+\)?|NM)$", ln)]
            assert len(yl) == 1 and len(el) == 2, (key, yl, el)          # the basic and the diluted year rows; diluted is the second
            sh_y, eps_y = num(yl[0].split("|")[1]), num(el[1].split("|")[1])
            erow, srow_ = el[1], yl[0]
        else:
            srow_ = f.lines[lab]
            el = [ln for ln in f.lines if re.match(r"^Diluted \| \d?\.\d\d \| \d+\.\d\d \| \d+\.\d\d$", ln)]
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
    if key == "Dec14":
        w = d["file"].find(r"Operating results include 5 weeks of activity for December 2014 and 14 weeks for the Fourth Quarter 2014, "
                           r"compared to 4 weeks and 13 weeks for the same periods in 2013\.")
        p["note"] = f"'{w}' (the year 53 weeks against 52 in 2013); the quarter and its growth rates as published"
    if key == "Dec15":
        w = d["file"].find(r"Operating results for the vehicle businesses for 2015 include 52 weeks of activity, compared to 53 weeks in "
                           r"2014\.")
        p["note"] = f"'{w}' (the year-ago fourth quarter had 14 weeks); the quarter and its growth rates as published"
    if key == "Jun15":
        w = d["file"].find(r"We acquired a controlling interest in ARX Holding Corp\. \(ARX\), parent company of American Strategic Insurance "
                           r"\(ASI\) and other subsidiaries, on April 1, 2015\.")
        p["note"] = (f"'{w}' From this quarter the release's figures include ARX (its Property business) and EPS is net income available "
                     "to Progressive per share, after the noncontrolling interest; the growth rates as published, against a year-ago quarter "
                     "without ARX")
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
              "normalization_note": f"FY{fy % 100:02d} ${eps_y:.2f} diluted from the {quarter} release ({pub}) until the 10-K"
                                    + (" (a 53-week year)" if fy == 2009 else ""),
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
TENQ = {"Q1 2014": "0000080661-14-000022", "Q2 2014": "0000080661-14-000035", "Q3 2014": "0000080661-14-000051",
        "Q1 2015": "0000080661-15-000026", "Q2 2015": "0000080661-15-000040", "Q3 2015": "0000080661-15-000058",
        "Q1 2016": "0000080661-16-000097", "Q2 2016": "0000080661-16-000116", "Q3 2016": "0000080661-16-000128",
        "Q1 2017": "0000080661-17-000025", "Q2 2017": "0000080661-17-000052", "Q3 2017": "0000080661-17-000066"}
nq = 0
for p in prints:
    if p["quarter"] not in TENQ:
        continue
    f = F(TENQ[p["quarter"]], "10-Q*")
    for k, rx in {"revenue": r"^Total revenues \|", "nii": r"^Investment income \|", "pretax": r"^Income( \(loss\))? before income taxes \|"}.items():
        c = [num(x) for x in re.sub(r"\s*\|\s*\)", ")", f.row(rx)[0]).split("|")[1:]]
        assert (round(c[0], 1), round(c[1], 1)) == (p["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"]), (p["quarter"], k, c, p["raw"])
        nq += 1

# ── dividends: the latest declared annual amount, from the Q4 release that first states it ──
dividends = []
for key, yr in (("Dec13", 2013), ("Dec14", 2014), ("Dec15", 2015), ("Dec16", 2016)):
    f = D[key]["file"]
    if yr == 2013:   # the release states the 2013 special dividend (text only, 'special_dividends', from 2013-12-11) beside it
        qd = f.find(r"The amount of the special cash dividend is \$1\.00 per common share and the amount of the annual variable dividend "
                     r"is \$\.\d{4} per common share\.")
    else:
        qd = f.find(r"The amount of the annual variable dividend is \$0\.\d{4} per common share, or an estimated \$[\d.]+ million( in the "
                    r"aggregate)?, and is reflected in our \d{4} financial statements\.")
    amt = float(re.search(r"annual variable dividend is \$(0?\.\d{4})", qd).group(1))
    dividends.append({"published": timing(D[key]["acc"])[0], "annual": amt, "source": sid[("rel", key)],
                      "note": f"${amt:.4f} a year, the annual variable dividend for {yr} ('{qd}')"})
assert [d_["annual"] for d_ in dividends] == [0.4929, 0.6862, 0.8882, 0.6808]
specials = []    # no special dividend declared in 2014-2017 (the 2013 one, paid 2014-02-07, is in the 2010-2013 facts)

# ── the other months' releases (8-K Item 7.01): read, no print; and every other 8-K of the range, each with its reason ──
monthly, other = [], []
quarter_accs = {r[4] for r in REL}
for acc, r in sorted(FIL.items(), key=lambda kv: kv[1][1]):
    if r[2] not in ("8-K", "8-K/A") or not ("2014-01-01" <= r[0] <= "2017-12-31") or acc in quarter_accs:
        continue
    fs = glob.glob(os.path.join(R, "eightk", acc, "EX-99*.rows.txt"))
    t = open(fs[0], encoding="utf-8", errors="replace").read() if fs else ""
    m = re.search(r"today reported the following results for ([A-Za-z]+ \d{4})", norm(t))
    if m and "quarter" not in norm(t)[m.start():m.end() + 30]:
        h = F(acc, "EX-99*").find(r"today reported the following results for [A-Za-z]+ \d{4}")
        monthly.append({"month": m.group(1), "acc": acc, "published": timing(acc)[0], "headline": h})
        continue
    items = r[5]
    k8 = norm(open(glob.glob(os.path.join(R, "eightk", acc, "8-K*.rows.txt"))[0], encoding="utf-8").read())
    if acc == "0000080661-14-000057":
        why_ = ("the agreement to acquire about 62% of ARX Holding Corp. (Items 1.01 and 7.01): a pending deal, text until it closes "
                "(no pro forma figure used; ARX is in the figures as the releases publish them from the 2015-04-01 close)")
    elif acc == "0000080661-15-000020":
        why_ = ("the closing of the ARX acquisition on 2015-04-01, the new stockholders' agreement and officer changes (Items 1.01, 5.02 "
                "and 8.01): ARX enters the figures as the releases publish them (from the June 2015 release, the Q2 2015 print)")
    elif acc == "0000080661-14-000012":
        why_ = ("a clarification of a conference call statement on new application growth (Item 7.01): words on growth in applications, "
                "no figure for a fiscal year (no field)")
    elif "1.01" in items:
        why_ = "the line of credit with PNC Bank (Item 1.01): no guided number, no print"
    elif "Loss Reserving" in k8:
        why_ = "the Report on Loss Reserving Practices (Item 7.01): a description of reserving methods, no guided number"
    elif "8.01" in items and re.search(r"Senior Notes|Underwriting Agreement|Indenture", k8):
        why_ = "a debt offering (Senior Notes; Item 8.01): no guided number"
    else:
        why_ = ("officers, directors, votes, bylaws or compensation plans (Items 5.02, 5.03, 5.07, and 7.01 for the 2015-03-10 leadership "
                "changes release, 8.01): no guided number")
    other.append({"acc": acc, "accepted": f"{accepted(acc):%Y-%m-%d %H:%M} ET", "items": items, "why": why_})
assert len(monthly) == 32, len(monthly)          # 4 years x 8 months that end no quarter

facts["sources"] = sources
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["dividends"] = facts["dividends"] + dividends
facts["special_dividends"] = facts["special_dividends"] + specials
facts["monthly_releases"] = facts["monthly_releases"] + [{k: v for k, v in m.items() if k != "published"} for m in monthly]
facts["other_8k_1417"] = other
facts["_doc"] = facts["_doc"].replace("gen_pgr_1013.py (2010-2013) from", "gen_pgr_1013.py (2010-2013) and gen_pgr_1417.py (2014-2017) from")
assert "gen_pgr_1417.py" in facts["_doc"]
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
with open(os.path.join(R, "checklist_pgr_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(dividends)} dividends, +{len(specials)} specials, "
      f"{len(monthly)} monthly, {len(other)} other 8-Ks; 10-Q identity {nq} of {nq}; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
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
