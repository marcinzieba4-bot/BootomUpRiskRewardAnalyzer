#!/usr/bin/env python3
"""
Extend retro/facts/ORCL.json (Oracle Corporation, CIK 1341439) with 2010-2013, asserting every 2008-2009 fact unchanged (retro/README.md,
"ORCL 2010-2013"). The readers (sec(), row(), need(), num(), first_quote(), prices()) are gen_orcl.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1341439 DIR/f; python3 retro/tools/edgar.py index 777676 DIR/p      # and gen_orcl.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 1341439 DIR/f --from 2010-01-31 --to 2014-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q     # January 2010 is in gen_orcl.py's downloads
    python3 retro/tools/edgar.py fetch 1341439 DIR/f --acc 0001193125-13-282389
    python3 -I retro/generators/orcl/gen_orcl_2010.py DIR     # -> retro/facts/ORCL.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_orcl.py writes. To rebuild from nothing,
run gen_orcl.py, then this file. Every figure is read from its own row by label. Asserted: licenses, support, hardware systems (from the Q3 FY10 release)
and services add to total revenues in every quarter and year; each year-ago quarter and its deferred revenues equal that quarter's own release; the
quarters add to the year; each full year agrees between the release and the 10-K that follows; no year is restated in a five-year table; the one-off
tests; the 10-Ks' price tables equal Yahoo's. Only filings dated to 2013-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_orcl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "2eb80ea71b9f78cd02623daf4bf791075a59e0b8ff82c63f58edb1d21d0484c4"
RES = "results (8-K)"
SRC = {
    "OC31": ("0001193125-10-009519", "eightk", "8-K on the European Commission's approval", "the state of the agreed purchase of Sun Microsystems"),
    "OC32": ("0001193125-10-015241", "eightk", "8-K on the completed purchase of Sun Microsystems", "the purchase of Sun Microsystems completed"),
    "OC33": ("0001193125-10-067110", "eightk", f"Q3 FY2010 {RES}", "the Q3 FY10 print, the first with hardware systems lines"),
    "OC34": ("0001193125-10-133068", "eightk", "8-K on the amended Sun Restructuring Plan", "the estimated further costs of the Sun Restructuring Plan"),
    "OC35": ("0001193125-10-146039", "eightk", f"Q4 and full-year FY2010 {RES}", "the Q4 FY10 print and the fiscal 2010 figures"),
    "OC36": ("0001193125-10-151896", "tenk", "FY2010 Form 10-K", "the FY2010 history vintage: fiscal 2006-2010; the business and competition sentences"),
    "OC37": ("0001193125-10-211428", "eightk", f"Q1 FY2011 {RES}", "the Q1 FY11 print"),
    "OC38": ("0001193125-10-282428", "eightk", f"Q2 FY2011 {RES}", "the Q2 FY11 print"),
    "OC39": ("0001193125-11-076474", "eightk", f"Q3 FY2011 {RES}", "the Q3 FY11 print; the $0.06 quarterly dividend"),
    "OC40": ("0001193125-11-171863", "eightk", f"Q4 and full-year FY2011 {RES}", "the Q4 FY11 print and the fiscal 2011 figures"),
    "OC41": ("0001193125-11-174819", "tenk", "FY2011 Form 10-K", "the FY2011 history vintage: fiscal 2007-2011; the business and competition sentences"),
    "OC42": ("0001193125-11-176479", "eightk", "8-K on the Pillar Data Systems merger agreement", "the agreed purchase of Pillar Data Systems"),
    "OC43": ("0001193125-11-252306", "eightk", f"Q1 FY2012 {RES}", "the Q1 FY12 print"),
    "OC44": ("0001193125-11-255436", "tenq", "Q1 FY2012 Form 10-Q", "the purchase of Pillar Data Systems completed"),
    "OC45": ("0001193125-11-347232", "eightk", f"Q2 FY2012 {RES}", "the Q2 FY12 print"),
    "OC46": ("0001193125-12-123530", "eightk", f"Q3 FY2012 {RES}", "the Q3 FY12 print"),
    "OC47": ("0001193125-12-274031", "eightk", f"Q4 and full-year FY2012 {RES}", "the Q4 FY12 print and the fiscal 2012 figures"),
    "OC48": ("0001193125-12-284007", "tenk", "FY2012 Form 10-K", "the FY2012 history vintage: fiscal 2008-2012; the business, competition and cloud sentences"),
    "OC49": ("0001193125-12-398408", "eightk", f"Q1 FY2013 {RES}", "the Q1 FY13 print"),
    "OC50": ("0001193125-12-489156", "eightk", "8-K on the accelerated dividend", "three of FY13's quarterly dividends, $0.18 in all, paid at once"),
    "OC51": ("0001193125-12-506536", "eightk", f"Q2 FY2013 {RES}", "the Q2 FY13 print"),
    "OC52": ("0001193125-13-117200", "eightk", f"Q3 FY2013 {RES}", "the Q3 FY13 print"),
    "OC53": ("0001193125-13-265781", "eightk", f"Q4 and full-year FY2013 {RES}", "the Q4 FY13 print and the fiscal 2013 figures; the $0.12 quarterly dividend"),
    "OC54": ("0001193125-13-272832", "tenk", "FY2013 Form 10-K", "the FY2013 history vintage: fiscal 2009-2013; the business, competition and cloud sentences"),
    "OC55": ("0001193125-13-282389", "other", "Form 8-A", "the transfer of the listing to the New York Stock Exchange, first trading day there"),
    "OC56": ("0001193125-13-370408", "eightk", f"Q1 FY2014 {RES}", "the Q1 FY14 print"),
    "OC57": ("0001193125-13-477656", "eightk", f"Q2 FY2014 {RES}", "the Q2 FY14 print"),
}
RELEASED = {"OC33": "March 25, 2010", "OC35": "June 24, 2010", "OC37": "September 16, 2010", "OC38": "December 16, 2010", "OC39": "March 24, 2011", "OC40": "June 23, 2011",
            "OC43": "Sept. 20, 2011", "OC45": "Dec. 20, 2011", "OC46": "Mar. 20, 2012", "OC47": "June 18, 2012", "OC49": "September 20, 2012", "OC51": "December 18, 2012",
            "OC52": "March 20, 2013", "OC53": "June 20, 2013", "OC56": "September 18, 2013", "OC57": "December 18, 2013"}
EXHIBIT = set(RELEASED) | {"OC31", "OC32", "OC50"}      # read in exhibit 99.1
MAIN = {"eightk": "8-K__*.rows.txt", "tenk": "10-K__*.rows.txt", "tenq": "10-Q__*.rows.txt", "other": "8-A12B__*.rows.txt"}
exec(compile(_part("TXT, ROWS, FILE, CHECK", "PX = prices()"), "gen_orcl.py (readers)", "exec"))


def load(sid):                                 # as gen_orcl.py's, for the forms read here
    if sid not in TXT:
        acc, folder = SRC[sid][:2]
        fs = glob.glob(os.path.join(DIR, ACC[acc][1], folder, acc, "EX-99.1__*.rows.txt" if sid in EXHIBIT else MAIN[folder]))
        assert len(fs) == 1, (sid, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


exec(compile(_part("def first_quote", "for qn, sid in PRINTS:"), "gen_orcl.py (first_quote)", "exec"))
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet.pop("listings", None)
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_orcl.py's sheet"

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc][0]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END, (sid, day)
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Oracle Corporation, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/1341439/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)

# ── prints ──
STM = r"^CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS"
BSH = r"^CONDENSED CONSOLIDATED BALANCE SHEETS"
CFS = r"^CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS"
QEND = {1: "August 31", 2: "November 30", 3: "February 28", 4: "May 31"}
PRINTS = [("Q3 FY10", "OC33"), ("Q4 FY10", "OC35"), ("Q1 FY11", "OC37"), ("Q2 FY11", "OC38"), ("Q3 FY11", "OC39"), ("Q4 FY11", "OC40"), ("Q1 FY12", "OC43"), ("Q2 FY12", "OC45"),
          ("Q3 FY12", "OC46"), ("Q4 FY12", "OC47"), ("Q1 FY13", "OC49"), ("Q2 FY13", "OC51"), ("Q3 FY13", "OC52"), ("Q4 FY13", "OC53"), ("Q1 FY14", "OC56"), ("Q2 FY14", "OC57")]
LIC = "New software licenses"
LIC2 = LIC + " and cloud software subscriptions"          # the line's name from the Q1 FY13 release; no year-ago figure changes with it
BENEFIT = {     # what the release itself says sits in a quarter's acquisition related line
    "OC49": "included a benefit of $306 million related to certain litigation",
    "OC51": "included a net benefit of $145 million due to an acquisition related item",
    "OC53": "included a net benefit of $269 million due to an acquisition related item"}
BENEFIT_AGO = {"OC56": BENEFIT["OC49"], "OC57": BENEFIT["OC51"]}      # and what it says sat there a year earlier
NOPLAN = r"(?i)five[- ]year (?:earnings|EPS|growth|plan)|20% (?:per year|EPS growth target)"
by = {p["quarter"]: p for p in sheet["prints"]}
out = sheet["prints"]
growth = lambda a, b: pct(a, b) if a else None


def lines(s, lic_label, n):
    """The revenue lines, total, operating income of a statement; licenses, support, hardware systems and services add to the total."""
    t = {"lic": row(s, lic_label, n), "sup": row(s, "Software license updates and product support", n), "svc": row(s, r"Services(?: Revenues| revenues)?", n), "rev": row(s, "Total [Rr]evenues", n),
         "op": row(s, r"OPERATING INCOME|Operating income", n)}
    return t


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    lic_label = LIC2 if (fy, q) >= (2013, 1) else LIC
    s = sec(sid, STM, 0, r"RECONCILIATION")
    t = lines(s, lic_label, 6)
    hw = row(s, "Hardware Systems Revenues", 4)
    hwp, hws = row(s, "Hardware systems products", 4), row(s, "Hardware systems support", 4)
    assert all(hwp[i] + hws[i] == hw[i] and t["lic"][i] + t["sup"][i] + hw[i] + t["svc"][i] == t["rev"][i] for i in (0, 2)), (sid, "revenues")
    assert all(abs(pct(v[2], v[0]) - v[4]) <= 1.0 for v in t.values()), (sid, "growth in US dollars", t)
    eps = row(s, "Diluted", 2, "^EARNINGS PER SHARE")
    sh = row(s, "Diluted", 2, "^WEIGHTED AVERAGE")[0]
    am, rs = row(s, "Amortization of intangible assets", 1)[0], row(s, "Restructuring", 1)[0]
    aq = row(s, r"Acquisition related(?: and other)?(?: \(\d\))?", 1)[0]
    ng = row(sec(sid, STM), r"DILUTED EARNINGS PER SHARE(?: \(\d+\))?", 4)
    assert ng[0] == eps[0] and ng[2] == eps[1], (sid, ng, eps)
    b = sec(sid, BSH, 0, CFS)
    cash = row(b, "Cash and cash equivalents", 1)[0] + row(b, "Marketable securities", 1)[0]
    debt = row(b, "Notes payable, current and other current borrowings", 1)[0] + row(b, "Notes payable and other non-current borrowings", 1)[0]
    dfr = row(b, "Deferred revenues", 1)[0]
    rep = -row(sec(sid, CFS), "Payments for repurchases of common stock", 1)[0]
    need(sid, f"Calif., {RELEASED[sid]}")
    assert not re.search(NOPLAN, TXT[sid]), (sid, "the five-year plan")
    ago = by[f"Q{q} FY{fy % 100 - 1:02d}"]["raw"]      # each year-ago quarter is that quarter's own release
    assert (ago["lic_m"], ago["sup_m"], ago["rev_m"], ago["op_m"]) == tuple(t[k][2] for k in ("lic", "sup", "rev", "op")), (qn, ago, t)
    assert hw[2] == by[f"Q{q} FY{fy % 100 - 1:02d}"].get("hw_m", 0), (qn, "hardware a year earlier")
    raw = {}
    for k in ("lic", "sup", "rev", "op"):
        raw[f"{k}_m"], raw[f"{k}_prior_m"] = t[k][0], t[k][2]
    raw["def_m"], raw["def_prior_m"] = dfr, ago["def_m"]
    m = lambda i: t["op"][i] / t["rev"][i] * 100
    qend = "February 29" if (q, fy) == (3, 2012) else QEND[q]
    per = {1: "the first quarter of ", 2: "the first six months of ", 3: "the first nine months of ", 4: ""}[q] + f"FY{fy % 100:02d}"
    if sid in BENEFIT:
        need(sid, BENEFIT[sid])
    aq_txt = (f"${aq:,.0f}M acquisition related" if aq >= 0 else f"a net benefit of ${-aq:,.0f}M on the acquisition related line" + (f" (the release: it '{BENEFIT[sid]}')" if sid in BENEFIT else ""))
    if sid in BENEFIT_AGO:
        aq_txt += f" (a year earlier, the release says, the line '{need(sid, BENEFIT_AGO[sid])}')"
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": dt.datetime.strptime(RELEASED[sid].replace("Sept.", "September").replace("Dec.", "December").replace("Mar.", "March"), "%B %d, %Y").date().isoformat(),
         "release_time": f"8-K {SOURCES[sid]['filed']}, so public before the open of {pub(sid)}", "raw": raw,
         "sales_b": round(t["rev"][0] / 1000, 4), "sales_pct": pct(t["rev"][2], t["rev"][0]), "sales_cc_pct": t["rev"][5], "lic_pct": pct(t["lic"][2], t["lic"][0]), "lic_cc_pct": t["lic"][5],
         "sup_pct": pct(t["sup"][2], t["sup"][0]), "sup_cc_pct": t["sup"][5], "svc_pct": pct(t["svc"][2], t["svc"][0]), "def_pct": pct(raw["def_prior_m"], dfr),
         "op_margin": round(m(0), 2), "op_margin_bp": round((m(0) - m(2)) * 100 + 0.0, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_non_gaap": ng[1], "eps_non_gaap_prior": ng[3], "hw_m": hw[0], "hw_prior_m": hw[2],
         "items_note": f"operating expenses include ${am:,.0f}M of amortization of intangible assets, {aq_txt} and ${rs:,.0f}M of restructuring",
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{qend}, {fy if q > 2 else fy - 1}", "buyback_note": f"${rep:,.0f}M of common stock repurchased in {per}",
         "outlook": first_quote(sid), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if lic_label == LIC2:
        p["lic_line"] = LIC2
    assert abs(p["op_margin_bp"]) < 1100
    if q == 4:
        y = sec(sid, STM, 1, r"RECONCILIATION")
        T = lines(y, lic_label, 6)
        T["hw"] = row(y, "Hardware Systems Revenues", 4)
        T["pt"], T["tx"] = row(y, "INCOME BEFORE PROVISION FOR INCOME TAXES", 6), row(y, "Provision for income taxes", 6)
        assert all(T["lic"][i] + T["sup"][i] + T["hw"][i] + T["svc"][i] == T["rev"][i] for i in (0, 2)), (sid, "revenues of the year")
        ye, ys = row(y, "Diluted", 2, "^EARNINGS PER SHARE"), row(y, "Diluted", 2, "^WEIGHTED AVERAGE")
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) == 3
        for k in ("lic", "sup", "rev", "op"):
            assert abs(sum(x["raw"][k + "_m"] for x in ytd) + t[k][0] - T[k][0]) <= 2, (qn, k, "the quarters add to the year")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(T["rev"][0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(T["rev"][2], T["rev"][0]),
                          "pretax_margin": round(T["pt"][0] / T["rev"][0] * 100, 2), "pretax_margin_note": f"income before provision for income taxes, ${T['pt'][0]:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
                          "tax_rate": r4(T["tx"][0] / T["pt"][0]), "tax_note": f"${T['tx'][0]:,.0f}M on the same income",
                          "groups": [[n, T[k][0], growth(T[k][2], T[k][0])] for n, k in (("New licenses and cloud" if lic_label == LIC2 else "New licenses", "lic"), ("Updates and support", "sup"),
                                                                                           ("Hardware systems", "hw"), ("Services", "svc"))],
                          "groups_basis": f"FY{fy % 100:02d} revenue by line, $M ({sid})"}
    by[qn] = p
    out.append(p)

# ── dividends: the quarterly rate in force ──
for sid, x in (("OC33", 0.05), ("OC35", 0.05), ("OC37", 0.05), ("OC38", 0.05), ("OC39", 0.06), ("OC40", 0.06), ("OC43", 0.06), ("OC45", 0.06), ("OC46", 0.06), ("OC47", 0.06), ("OC49", 0.06), ("OC53", 0.12), ("OC56", 0.12), ("OC57", 0.12)):
    need(sid, f"cash dividend of ${x:.2f} per share of outstanding common stock")
sheet["dividends"] += [
    {"published": pub("OC39"), "source": "OC39", "quarterly": 0.06, "quote": need("OC39", "declared a quarterly cash dividend of $0.06 per share of outstanding common stock, reflecting a 20% increase over the previous quarter’s dividend of $0.05"),
     "note": "$0.06 a quarter, raised from $0.05 with the Q3 FY11 results"},
    {"published": pub("OC50"), "source": "OC50", "quarterly": 0.06, "quote": need("OC50", "has declared an accelerated second, third and fourth quarter cash dividend totaling $0.18 per share of outstanding common stock"),
     "note": "$0.06 a quarter; FY13's other three dividends are paid in one sum of $0.18, 'in lieu of quarterly dividends', so the rate stands"},
    {"published": pub("OC53"), "source": "OC53", "quarterly": 0.12, "quote": need("OC53", "declared a quarterly cash dividend of $0.12 per share of outstanding common stock, reflecting a 100% increase over the current quarterly dividend of $0.06"),
     "note": "$0.12 a quarter, raised from $0.06 with the Q4 FY13 results"}]
need("OC50", "in lieu of quarterly dividends")

# ── the purchases Oracle's own 8-Ks report, display only ──
sheet["notes"] += [{"published": pub(s), "source": s, "topic": "deal", "text": x, "quote": need(s, w), **({"ends": True} if e else {})} for s, x, w, e in (
    ("OC31", "the agreed purchase of Sun Microsystems", "it had received regulatory approval from the European Commission for its acquisition of Sun Microsystems, Inc.", 0),
    ("OC32", "the purchase of Sun Microsystems is complete", "it had completed its acquisition of Sun Microsystems, Inc.", 1),
    ("OC34", "the Sun Restructuring Plan is extended to Europe and Asia", "Oracle estimates the additional costs related to this Amendment to the Sun Plan will be between $675 million and $825 million, the substantial majority of which will require the outlay of cash.", 1),
    ("OC42", "the agreed purchase of Pillar Data Systems, majority-owned by Oracle's chief executive, for an earn-out", "We do not expect the amount of the Earn-Out or its potential impact will be material to our results of operations or financial position.", 0),
    ("OC44", "the purchase of Pillar Data Systems is complete", "On July 18, 2011, we acquired Pillar Data Systems, Inc. (Pillar Data), a provider of enterprise storage systems solutions.", 1))]

# ── the listing ──
MOVE = need("OC55", "will continue to trade on the NASDAQ Global Select Market until the close of trading on July 12, 2013. As of the opening of trading on July 15, 2013, our common stock will trade on the New York Stock Exchange under the same symbol")
sheet["listings"] = [{"published": pub("OC55"), "effective": "2013-07-15", "source": "OC55", "exchange": "NYSE", "quote": MOVE}]
for sid in ("OC56", "OC57"):
    need(sid, "Oracle Corporation (NYSE: ORCL)")

# ── vintages ──
TEN_K = {"OC36": 2010, "OC41": 2011, "OC48": 2012, "OC54": 2013}
ITEM = {y: a for y, a in ((2010, "OC36"), (2011, "OC41"), (2012, "OC48"), (2013, "OC54"))}
WEAK = "The markets in which we sell our products and services have, at times, experienced weak economic conditions that have negatively affected our revenues."
MARKET = "Economic, political and market conditions can adversely affect our business, results of operations and financial condition, including our revenue growth and profitability"
SAAS = "several companies offer software-as-a-service (SaaS) or cloud computing and business process outsourcing (BPO) as competitive alternatives to buying software and hardware, and customer interest in cloud or SaaS solutions is increasing."
PRICE = "increased distribution of applications through cloud and SaaS providers, may reduce the average price for our products or adversely affect other sales of our products"
WHY = {   # the business, weak economies, competing ways to deliver software; the CLOUD reading (from the FY2012 10-K, the one in force when the theme goes live)
    "OC36": ("We are the world’s largest enterprise software company. As a result of our acquisition of Sun Microsystems, Inc. (Sun) in January 2010, we are also a leading provider of hardware products and services.", WEAK,
             "several companies offer business process outsourcing (BPO) and Software-as-a-Service (SaaS) as competitive alternatives to buying software and hardware, and customer interest in BPO and SaaS solutions is increasing.", None),
    "OC41": ("We are the world’s largest enterprise software company and a leading provider of computer hardware products and services.", WEAK, "customer interest in SaaS or cloud and BPO solutions is increasing.", None),
    "OC48": ("We are the world’s largest provider of enterprise software and a leading provider of computer hardware products and services.", MARKET, SAAS,
             (PRICE, "Oracle Cloud is a family of our cloud-based software subscription offerings that provides access to select Oracle software applications and software platforms on a subscription basis in a secure, standards-based cloud computing environment.")),
    "OC54": ("We are the world’s largest provider of enterprise software and a leading provider of computer hardware products and services that are engineered to work together in the cloud and in the data center.", MARKET, SAAS,
             (PRICE, "Oracle Cloud is a comprehensive set of cloud service offerings that is designed to provide customers and partners with access to application services, social services, platform services and common infrastructure services on a subscription basis that we host, manage and support."))}
CYC = "the seasonality and cyclicality of our revenues, expenses and margins"
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
HIST = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
for sid, y in TEN_K.items():
    s = sec(sid, r"^Item 6\. Selected Financial Data|^Item 6\. \| Selected Financial Data", -1, r"^Item 7\.")
    rev, eps, sh = row(s, "Total revenues", 5), row(s, r"Earnings per share ?[-—] ?diluted", 5), row(s, "Diluted weighted average common shares outstanding", 5)
    v0 = sheet["history_vintages"][-1]
    H, src = {k: dict(v0[k]) for k in HIST}, dict(v0["year_sources"])
    for i in range(5):
        k = str(y - i)
        new = (eps[i], r4(rev[i] / 1000), sh[i])
        assert k not in H["eps_normalized"] or tuple(H[n][k] for n in HIST) == new, (sid, k, "restated")      # no fiscal year is restated
        for n, x in zip(HIST, new):
            H[n][k] = x
        src[k] = sid
    keep = [str(n) for n in range(y - 9, y + 1)]
    H, src = {n: {k: v[k] for k in keep} for n, v in H.items()}, {k: src[k] for k in keep}
    s = sec(sid, ST, -1, r"^See notes")
    T = lines(s, LIC2 if y >= 2013 else LIC, 3)
    T["hw"] = row(s, "Hardware systems revenues", 3)
    T["pt"], T["tx"] = row(s, "Income before provision for income taxes", 3), row(s, "Provision for income taxes", 3)
    assert all(T["lic"][i] + T["sup"][i] + T["hw"][i] + T["svc"][i] == T["rev"][i] for i in range(3)), (sid, "revenues")
    items = -row(s, "Acquisition related and other", 3)[0] - row(s, "Restructuring", 3)[0]
    pt = T["pt"][0]
    assert 0.5 < pt / (pt - items) < 2 and 0.9 < pt / (pt - items) < 1.1, (y, pt, items)
    test = {k: v for k, v in v0["one_off_test"].items() if k in keep}
    test[str(y)] = {"source": sid, "listed_items_m": items, "pretax_income_m": pt}
    a = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"]
    for k in HIST:                                      # the full year of a Q4 release is the 10-K's that follows
        assert H[k][str(y)] == a[k], (sid, k, H[k][str(y)], a[k])
    grp = [[n, T[k][0], growth(T[k][1], T[k][0])] for n, k in (("New licenses and cloud" if y >= 2013 else "New licenses", "lic"), ("Updates and support", "sup"), ("Hardware systems", "hw"), ("Services", "svc"))]
    pm, tr = round(pt / T["rev"][0] * 100, 2), r4(T["tx"][0] / pt)
    assert a["pretax_margin"] == pm and a["tax_rate"] == tr and a["groups"] == grp, sid
    if y <= 2011:                                       # the consulting business's own total in Item 7, while the 10-K prints it
        h = next(i for i, l in enumerate(ROWS[sid]) if norm(l) == "Consulting Revenues:")
        con, lab = row((sid, h, h + 5), "Total revenues", 1)[0], None
        assert con < T["svc"][0]
    else:                                               # later: the services business, consulting included
        assert not any(norm(l) == "Consulting Revenues:" for l in ROWS[sid])
        con, lab = T["svc"][0], "services, consulting among them, were"
        need(sid, "offers consulting services, managed cloud services and education services")
    assert not re.search(r"(?i)\boff-?shore\b[^.]{0,80}(?:compet|deliver|service)", TXT[sid]), (sid, "offshore")
    biz, weak, saas, cloud = WHY[sid]
    for x in (biz, weak, saas, CYC):
        need(sid, x)
    exch = need(sid, "Our common stock is traded on the NASDAQ Global Select Market under the symbol “ORCL”")
    fl = f"FY{y % 100:02d}"
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(set(src.values()) - {sid}, key=lambda s: int(s[2:]), reverse=True), "fy_label": fl, "company": "Oracle Corporation",
         "exchange": "NASDAQ", "symbol": "ORCL", "listing_quote": exch, "business_line": "enterprise software (database, middleware, applications), hardware systems and related services",
         **H, "year_sources": src, "normalization": "GAAP diluted EPS, fiscal years to May 31", "pe_window_start": None, "excluded": {}, "one_off_test": test,
         "prev_fy_sales_growth": pct(T["rev"][1], T["rev"][0]), "prev_fy_pretax_margin": pm, "prev_fy_pretax_margin_note": f"income before provision for income taxes, ${pt:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
         "tax_rate": tr, "tax_note": f"${T['tx'][0]:,.0f}M on the same income ({sid})", "groups": grp, "groups_basis": f"{fl} revenue by line, $M ({sid})",
         "consulting_m": con, "consulting_share_pct": round(con / T["rev"][0] * 100, 1), **({"consulting_label": lab} if lab else {}),
         "why": f"CYCLICAL, on the {SRC[sid][2].replace('Form ', '')}'s own words: it speaks of '{CYC}' and says '{weak.rstrip('.')}'. The business: '{biz.rstrip('.')}'; on competing ways to deliver software: '{saas.rstrip('.')}'"}
    if weak == MARKET:
        v["trigger_tail"] = "Economic conditions\n  'can adversely affect' its 'revenue growth and profitability', by the company's own account."
    if cloud:
        v["cloud"] = {"doc": SRC[sid][2].replace("Form ", ""), "risk_quote": SAAS, "price_quote": need(sid, cloud[0]), "own_quote": need(sid, cloud[1])}
        if sid == "OC54":
            v["cloud"]["more_quote"] = need(sid, "Vendors that offer SaaS, cloud or BPO solutions may persuade our customers not to purchase our on-premise products.")
    sheet["history_vintages"].append(v)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the 10-Ks' quarterly highs and lows of the closes against Yahoo's ──
pc, off_ = 0, []
for sid, y1 in TEN_K.items():
    s = sec(sid, r"^Item 5\.", -1, r"^Item 6\.")
    for i, lab in enumerate(("Fourth", "Third", "Second", "First")):
        v = row(s, f"{lab} Quarter:?", 4)
        for j, y in ((0, y1), (2, y1 - 1)):
            qs = [(f"{y}-03-01", f"{y}-05-31"), (f"{y - 1}-12-01", f"{y}-02-29"), (f"{y - 1}-09-01", f"{y - 1}-11-30"), (f"{y - 1}-06-01", f"{y - 1}-08-31")][i]
            c = [PX[d][2] for d in DAYS if qs[0] <= d <= qs[1]]
            for w, z in ((v[j], min(c)), (v[j + 1], max(c))):
                pc += 1
                if abs(z / w - 1) > 0.002:
                    off_.append((sid, f"FY{y} {lab} quarter", w, round(z, 2)))
print("price checks:", pc, "off by more than 0.2%:", off_)
assert pc == 64 and not off_

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
