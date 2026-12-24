#!/usr/bin/env python3
"""
Extend retro/facts/ORCL.json (Oracle Corporation, CIK 1341439) with 2014-2017, asserting every 2008-2013 fact unchanged (retro/README.md,
"ORCL 2014-2017"). The readers (sec(), row(), need(), num(), first_quote(), prices()) are gen_orcl.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1341439 DIR/f; python3 retro/tools/edgar.py index 777676 DIR/p
    python3 retro/tools/edgar.py fetch 1341439 DIR/f --from 2013-12-01 --to 2018-01-15 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py fetch 1341439 DIR/f --acc 0001193125-14-329786 0001193125-16-760776
    python3 -I retro/generators/orcl/gen_orcl_2014.py DIR     # -> retro/facts/ORCL.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_orcl_2010.py writes. To rebuild from
nothing, run gen_orcl.py, gen_orcl_2010.py, then this file. Every figure is read from its own row by label. Asserted: the lines of revenue add to total
revenues in every quarter and year; each year-ago quarter and its deferred revenues equal that quarter's own release; the quarters add to the year; each
full year agrees between the release and the 10-K that follows; no year is restated in a five-year table; the one-off tests; the 10-Ks' price tables
equal Yahoo's. Only filings dated to 2017-12-31 are read.

The license line. To the Q3 FY14 release "New software licenses and cloud software subscriptions" is one line. The Q4 FY14 release reports new software
licenses and cloud SaaS and PaaS apart, with the year-ago quarter split the same way; the two add to the old line to the dollar (asserted). The Q4 FY17
release moves PaaS to a line with IaaS. Signal 1 stays the sum of the lines that hold the old one ('lic_parts' on the print): licenses with SaaS and PaaS
to the Q3 FY17 print, licenses with total cloud revenues from the Q4 FY17 print, both columns on the same lines.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_orcl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "b68185e07d74f1c05af912125b1e37f8b2710ecb0910b5d0125dfb7ded9741b1"
RES = "results (8-K)"
SRC = {
    "OC58": ("0001193125-14-104432", "eightk", f"Q3 FY2014 {RES}", "the Q3 FY14 print"),
    "OC59": ("0001193125-14-242424", "eightk", f"Q4 and full-year FY2014 {RES}", "the Q4 FY14 print and the fiscal 2014 figures; the first with cloud revenue lines"),
    "OC60": ("0001193125-14-246160", "eightk", "8-K on the MICROS Systems merger agreement", "the agreed purchase of MICROS Systems"),
    "OC61": ("0001193125-14-251351", "tenk", "FY2014 Form 10-K", "the FY2014 history vintage: fiscal 2010-2014; the listing; the business, competition and cloud sentences"),
    "OC62": ("0001193125-14-329786", "other", "Schedule TO amendment on MICROS Systems", "the tender offer for MICROS Systems: shares accepted for payment"),
    "OC63": ("0001193125-14-345688", "eightk", f"Q1 FY2015 {RES}", "the Q1 FY15 print"),
    "OC64": ("0001193125-14-350291", "tenq", "Q1 FY2015 Form 10-Q", "the purchase of MICROS Systems completed"),
    "OC65": ("0001193125-14-445350", "eightk", f"Q2 FY2015 {RES}", "the Q2 FY15 print"),
    "OC66": ("0001193125-15-095415", "eightk", f"Q3 FY2015 {RES}", "the Q3 FY15 print; the $0.15 quarterly dividend"),
    "OC67": ("0001193125-15-225867", "eightk", f"Q4 and full-year FY2015 {RES}", "the Q4 FY15 print and the fiscal 2015 figures"),
    "OC68": ("0001193125-15-235239", "tenk", "FY2015 Form 10-K", "the FY2015 history vintage: fiscal 2011-2015; the business, competition and cloud sentences"),
    "OC69": ("0001193125-15-321413", "eightk", f"Q1 FY2016 {RES}", "the Q1 FY16 print"),
    "OC70": ("0001193125-15-404914", "eightk", f"Q2 FY2016 {RES}", "the Q2 FY16 print"),
    "OC71": ("0001193125-16-505164", "eightk", f"Q3 FY2016 {RES}", "the Q3 FY16 print"),
    "OC72": ("0001193125-16-623620", "eightk", f"Q4 and full-year FY2016 {RES}", "the Q4 FY16 print and the fiscal 2016 figures"),
    "OC73": ("0001193125-16-628942", "tenk", "FY2016 Form 10-K", "the FY2016 history vintage: fiscal 2012-2016; the business, competition and cloud sentences"),
    "OC74": ("0001193125-16-666792", "eightk", "8-K on the NetSuite merger agreement", "the agreed purchase of NetSuite"),
    "OC75": ("0001193125-16-710982", "eightk", f"Q1 FY2017 {RES}", "the Q1 FY17 print"),
    "OC76": ("0001193125-16-760776", "other", "Schedule TO amendment on NetSuite", "the tender offer for NetSuite: shares accepted for payment"),
    "OC77": ("0001193125-16-794455", "eightk", f"Q2 FY2017 {RES}", "the Q2 FY17 print"),
    "OC78": ("0001193125-16-797253", "tenq", "Q2 FY2017 Form 10-Q", "the purchase of NetSuite completed"),
    "OC79": ("0001193125-17-083638", "eightk", f"Q3 FY2017 {RES}", "the Q3 FY17 print; the $0.19 quarterly dividend"),
    "OC80": ("0001193125-17-209415", "eightk", f"Q4 and full-year FY2017 {RES}", "the Q4 FY17 print and the fiscal 2017 figures; platform services reported with infrastructure services"),
    "OC81": ("0001193125-17-214833", "tenk", "FY2017 Form 10-K", "the FY2017 history vintage: fiscal 2013-2017; the business, competition and cloud sentences"),
    "OC82": ("0001193125-17-285108", "eightk", f"Q1 FY2018 {RES}", "the Q1 FY18 print"),
    "OC83": ("0001193125-17-369491", "eightk", f"Q2 FY2018 {RES}", "the Q2 FY18 print"),
}
RELEASED = {"OC58": "March 18, 2014", "OC59": "June 19, 2014", "OC63": "September 18, 2014", "OC65": "December 17, 2014", "OC66": "March 17, 2015", "OC67": "June 17, 2015", "OC69": "September 16, 2015", "OC70": "December 16, 2015", "OC71": "March 15, 2016", "OC72": "June 16, 2016", "OC75": "September 15, 2016", "OC77": "December 15, 2016", "OC79": "March 15, 2017", "OC80": "June 21, 2017", "OC82": "September 14, 2017", "OC83": "December 14, 2017"}
EXHIBIT = set(RELEASED)      # read in exhibit 99.1
MAIN = {"eightk": "8-K__*.rows.txt", "tenk": "10-K__*.rows.txt", "tenq": "10-Q__*.rows.txt", "other": "SC TO-T_A__*.rows.txt"}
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

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_orcl_2010.py's sheet"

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
PRINTS = [("Q3 FY14", "OC58"), ("Q4 FY14", "OC59"), ("Q1 FY15", "OC63"), ("Q2 FY15", "OC65"), ("Q3 FY15", "OC66"), ("Q4 FY15", "OC67"), ("Q1 FY16", "OC69"), ("Q2 FY16", "OC70"),
          ("Q3 FY16", "OC71"), ("Q4 FY16", "OC72"), ("Q1 FY17", "OC75"), ("Q2 FY17", "OC77"), ("Q3 FY17", "OC79"), ("Q4 FY17", "OC80"), ("Q1 FY18", "OC82"), ("Q2 FY18", "OC83")]
LIC = "New software licenses"
LIC2 = LIC + " and cloud software subscriptions"          # one line to the Q3 FY14 release
SAAS_PAAS = r"Cloud software[- ]as[- ]a[- ]service and platform[- ]as[- ]a[- ]service(?:\(1\))?"
IAAS = r"Cloud infrastructure[- ]as[- ]a[- ]service(?:\(1\))?"
SAAS, PAAS_IAAS, CLOUD = "Cloud software as a service", "Cloud platform as a service and infrastructure as a service", "Total [Cc]loud [Rr]evenues"
HW, SVC = r"(?:Total )?[Hh]ardware (?:[Ss]ystems )?[Rr]evenues", r"(?:Total )?[Ss]ervices [Rr]evenues"
BENEFIT_AGO = {"OC59": "included a net benefit of $269 million due to an acquisition related item"}      # what the release itself says sat in the year-ago quarter's acquisition related line
PART = {     # a growth rate the release expects of cloud SaaS and PaaS alone, a part of revenue: text only
    "OC67": "SaaS and PaaS revenues grew at a 34% constant currency rate in our just completed Q4, but we expect that revenue growth rate to jump to around 60% in constant currency this new fiscal year",
    "OC70": "We grew our SaaS and PaaS revenue 38% in constant dollars this past quarter, and we expect that revenue growth rate to accelerate to nearly 50% in Q3 and close to 60% in Q4",
    "OC72": "Bookings in Q4 were also very strong enabling us to raise our guidance for Q1 SaaS and PaaS revenue growth, which we now expect to be between 75% and 80%"}
NOPLAN = r"(?i)five[- ]year (?:earnings|EPS|growth|plan)|20% (?:per year|EPS growth target)"
by = {p["quarter"]: p for p in sheet["prints"]}
out = sheet["prints"]
growth = lambda a, b: pct(a, b) if a else None


def lines(s, n, era):
    """The revenue lines, total and operating income of a statement, by the lines the report shows: era 1 one license and cloud software line; 2 SaaS and
    PaaS on a line of their own, IaaS on another; 3 SaaS alone, PaaS with IaaS. The lines add to the total."""
    t = {"sup": row(s, "Software license updates and product support", n), "hw": row(s, HW, n), "svc": row(s, SVC, n), "rev": row(s, "Total [Rr]evenues", n), "op": row(s, r"OPERATING INCOME|Operating income", n)}
    if era == 1:
        t["one"] = row(s, LIC2, n)
    elif era == 2:
        t["new"], t["sp"], t["ia"] = row(s, LIC, n), row(s, SAAS_PAAS, n), row(s, IAAS, n)
    else:
        t["new"], t["sa"], t["pi"], t["cl"] = row(s, LIC, n), row(s, SAAS, n), row(s, PAAS_IAAS, n), row(s, CLOUD, n)
    return t


ADD = {1: ("one",), 2: ("new", "sp", "ia"), 3: ("new", "sa", "pi")}       # with support, hardware and services: total revenues
SIG = {1: ("one",), 2: ("new", "sp"), 3: ("new", "cl")}                   # signal 1: the lines that hold the old one
NAMES = {"new": "new licenses", "sp": "cloud software and platform services (SaaS and PaaS)", "ia": "cloud infrastructure services", "cl": "all cloud services", "sa": "cloud software services (SaaS)",
         "pi": "cloud platform and infrastructure services"}
GROUP = {"one": "New licenses and cloud", "new": "New licenses", "sp": "Cloud SaaS and PaaS", "ia": "Cloud IaaS", "sa": "Cloud SaaS", "pi": "Cloud PaaS and IaaS"}


def adds(t, era, cols):
    return all(sum(t[k][i] for k in ADD[era] + ("sup", "hw", "svc")) == t["rev"][i] for i in cols) and (era < 3 or all(t["sa"][i] + t["pi"][i] == t["cl"][i] for i in cols))


def groups(t, era, hw_label, prior):
    return [[GROUP[k], t[k][0], growth(t[k][prior], t[k][0])] for k in ADD[era]] + [["Updates and support", t["sup"][0], growth(t["sup"][prior], t["sup"][0])],
            [hw_label, t["hw"][0], growth(t["hw"][prior], t["hw"][0])], ["Services", t["svc"][0], growth(t["svc"][prior], t["svc"][0])]]


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    era = 1 if (fy, q) < (2014, 4) else 2 if (fy, q) < (2017, 4) else 3
    s = sec(sid, STM, 0, r"RECONCILIATION")
    t = lines(s, 6, era)
    assert adds(t, era, (0, 2)), (sid, "revenues")
    assert all(abs(pct(v[2], v[0]) - v[4]) <= 1.0 for v in t.values()), (sid, "growth in US dollars", t)
    hw, hw_name = [t["hw"][0], 0, t["hw"][2]], "hardware systems" if fy < 2016 else "hardware"
    lic = [sum(t[k][i] for k in SIG[era]) for i in (0, 2)]
    eps = row(s, "Diluted", 2, "^EARNINGS PER SHARE")
    sh = row(s, "Diluted", 2, "^WEIGHTED AVERAGE")[0]
    am, rs = row(s, "Amortization of intangible assets", 1)[0], row(s, "Restructuring", 1)[0]
    aq = row(s, r"Acquisition related(?: and other)?(?: \(\d\))?", 1)[0]
    ng = row(sec(sid, STM), r"DILUTED EARNINGS PER SHARE(?: \(\d+\))?", 4)
    assert ng[0] == eps[0] and ng[2] == eps[1], (sid, ng, eps)
    b = sec(sid, BSH, 0, CFS)
    cash = row(b, "Cash and cash equivalents", 1)[0] + row(b, "Marketable securities", 1)[0]
    debt = row(b, r"Notes payable, current(?: and other current borrowings)?|Notes payable and other borrowings, current", 1)[0] + row(b, r"Notes payable and other non-current borrowings|Notes payable, non-current|Notes payable and other borrowings, non-current", 1)[0]
    dfr = row(b, "Deferred revenues", 1)[0]
    rep = -row(sec(sid, CFS), "Payments for repurchases of common stock", 1)[0]
    need(sid, f"Calif., {RELEASED[sid]}")
    assert not re.search(NOPLAN, TXT[sid]), (sid, "the five-year plan")
    ago = by[f"Q{q} FY{fy % 100 - 1:02d}"]["raw"]      # each year-ago quarter is that quarter's own release
    ago_ia = by[f"Q{q} FY{fy % 100 - 1:02d}"].get("ia_m", 0) if era == 3 else 0      # the first year on the third set of lines
    assert (ago["lic_m"] + ago_ia, ago["sup_m"], ago["rev_m"], ago["op_m"]) == (lic[1], t["sup"][2], t["rev"][2], t["op"][2]), (qn, ago, t)
    assert hw[2] == by[f"Q{q} FY{fy % 100 - 1:02d}"]["hw_m"], (qn, "hardware a year earlier")
    raw = {}
    raw["lic_m"], raw["lic_prior_m"] = lic
    for k in ("sup", "rev", "op"):
        raw[f"{k}_m"], raw[f"{k}_prior_m"] = t[k][0], t[k][2]
    raw["def_m"], raw["def_prior_m"] = dfr, ago["def_m"]
    m = lambda i: t["op"][i] / t["rev"][i] * 100
    qend = "February 29" if (q, fy) == (3, 2016) else QEND[q]
    per = {1: "the first quarter of ", 2: "the first six months of ", 3: "the first nine months of ", 4: ""}[q] + f"FY{fy % 100:02d}"
    aq_txt = f"${aq:,.0f}M acquisition related" if aq >= 0 else f"a net benefit of ${-aq:,.0f}M on the acquisition related line"
    if sid in BENEFIT_AGO:
        aq_txt += f" (a year earlier, the release says, the line '{need(sid, BENEFIT_AGO[sid])}')"
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": dt.datetime.strptime(RELEASED[sid], "%B %d, %Y").date().isoformat(),
         "release_time": f"8-K {SOURCES[sid]['filed']}, so public before the open of {pub(sid)}", "raw": raw,
         "sales_b": round(t["rev"][0] / 1000, 4), "sales_pct": pct(t["rev"][2], t["rev"][0]), "sales_cc_pct": t["rev"][5], "lic_pct": pct(lic[1], lic[0]), "lic_cc_pct": t[SIG[era][0]][5],
         "sup_pct": pct(t["sup"][2], t["sup"][0]), "sup_cc_pct": t["sup"][5], "svc_pct": pct(t["svc"][2], t["svc"][0]), "def_pct": pct(raw["def_prior_m"], dfr),
         "op_margin": round(m(0), 2), "op_margin_bp": round((m(0) - m(2)) * 100 + 0.0, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_non_gaap": ng[1], "eps_non_gaap_prior": ng[3], "hw_m": hw[0], "hw_prior_m": hw[2],
         "items_note": f"operating expenses include ${am:,.0f}M of amortization of intangible assets, {aq_txt} and ${rs:,.0f}M of restructuring",
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{qend}, {fy if q > 2 else fy - 1}", "buyback_note": f"${rep:,.0f}M of common stock repurchased in {per}",
         "outlook": first_quote(sid), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if sid in PART:
        p["part_guide"] = need(sid, PART[sid])
    if era == 1:
        p["lic_line"] = LIC2
    else:                                      # each line: its name, the quarter, a year earlier, growth in constant currency as printed
        p["lic_parts"] = [[NAMES[k], t[k][0], t[k][2], t[k][5]] for k in SIG[era]]
        p["cloud_lines"] = [[NAMES[k], t[k][0], t[k][2], t[k][5]] for k in (("ia",) if era == 2 else ("sa", "pi"))]
        p["lic_scope"] = "cloud software" if era == 2 else "cloud services"
    if era == 2:
        p["ia_m"] = t["ia"][0]
    if fy >= 2016:
        p["hw_name"] = hw_name
    assert abs(p["op_margin_bp"]) < 1100
    if q == 4:
        y = sec(sid, STM, 1, r"RECONCILIATION")
        T = lines(y, 6, era)
        T["pt"], T["tx"] = row(y, "INCOME BEFORE PROVISION FOR INCOME TAXES", 6), row(y, "Provision for income taxes", 6)
        assert adds(T, era, (0, 2)), (sid, "revenues of the year")
        ye, ys = row(y, "Diluted", 2, "^EARNINGS PER SHARE"), row(y, "Diluted", 2, "^WEIGHTED AVERAGE")
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) == 3
        for k in ("sup", "rev", "op"):
            assert abs(sum(x["raw"][k + "_m"] for x in ytd) + t[k][0] - T[k][0]) <= 2, (qn, k, "the quarters add to the year")
        base = sum(x["raw"]["lic_m"] + (x["ia_m"] if era == 3 else 0) for x in ytd) + lic[0]
        assert abs(base - sum(T[k][0] for k in SIG[era])) <= 2, (qn, "licenses and cloud: the quarters add to the year")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(T["rev"][0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(T["rev"][2], T["rev"][0]),
                          "pretax_margin": round(T["pt"][0] / T["rev"][0] * 100, 2), "pretax_margin_note": f"income before provision for income taxes, ${T['pt'][0]:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
                          "tax_rate": r4(T["tx"][0] / T["pt"][0]), "tax_note": f"${T['tx'][0]:,.0f}M on the same income",
                          "groups": groups(T, era, "Hardware systems" if fy < 2016 else "Hardware", 2),
                          "groups_basis": f"FY{fy % 100:02d} revenue by line, $M ({sid})"}
    by[qn] = p
    out.append(p)

# ── dividends: the quarterly rate in force ──
RATE = {"OC58": 0.12, "OC59": 0.12, "OC63": 0.12, "OC65": 0.12, "OC66": 0.15, "OC67": 0.15, "OC69": 0.15, "OC70": 0.15, "OC71": 0.15, "OC72": 0.15, "OC75": 0.15, "OC77": 0.15, "OC79": 0.19, "OC80": 0.19, "OC82": 0.19, "OC83": 0.19}
assert set(RATE) == set(RELEASED)
for sid, x in RATE.items():
    need(sid, f"cash dividend of ${x:.2f} per share of outstanding common stock")
DIV15 = "declared a quarterly cash dividend of $0.15 per share of outstanding common stock, reflecting a 25% increase over the current quarterly dividend of $0.12"
DIV19 = "declared a quarterly cash dividend of $0.19 per share of outstanding common stock, reflecting a 27% increase over the current quarterly dividend of $0.15"
NS_OFFER = "As a result of the satisfaction of the Minimum Condition and each of the other conditions to the Offer, Purchaser has accepted for payment all Shares that were validly tendered and not properly withdrawn pursuant to the Offer."
sheet["dividends"] += [
    {"published": pub("OC66"), "source": "OC66", "quarterly": 0.15, "quote": need("OC66", DIV15), "note": "$0.15 a quarter, raised from $0.12 with the Q3 FY15 results"},
    {"published": pub("OC79"), "source": "OC79", "quarterly": 0.19, "quote": need("OC79", DIV19), "note": "$0.19 a quarter, raised from $0.15 with the Q3 FY17 results"}]

# ── the purchases Oracle's own 8-Ks report, display only: the agreement, the shares accepted in the tender offer, the merger ──
sheet["notes"] += [{"published": pub(s), "source": s, "topic": "deal", "text": x, "quote": need(s, w), **({"ends": True} if e else {})} for s, x, w, e in (
    ("OC60", "the agreed purchase of MICROS Systems", "Merger Subsidiary has agreed to commence a cash tender offer to acquire all of the shares of the Company’s common stock (the “Offer”) for a purchase price of $68.00 per share, net to the holders thereof, in cash", 0),
    ("OC62", "the tender offer for MICROS Systems has succeeded, the merger is to follow", "All conditions to the Offer having been satisfied, Purchaser accepted for payment, and expects to promptly pay for, all Shares properly tendered and not validly withdrawn pursuant to the Offer.", 0),
    ("OC64", "the purchase of MICROS Systems is complete", "On September 8, 2014, we effectuated the merger of MICROS with and into a wholly-owned subsidiary of Oracle pursuant to the terms of the Merger Agreement and applicable Maryland law and MICROS became an indirect, wholly-owned subsidiary of Oracle.", 1),
    ("OC74", "the agreed purchase of NetSuite, partly owned by an entity that Lawrence J. Ellison controls", "Merger Subsidiary has agreed to commence a cash tender offer to acquire all of the shares of the Company’s common stock (the “Offer”) for a purchase price of $109.00 per share, net to the holders thereof, in cash", 0),
    ("OC76", "the tender offer for NetSuite has succeeded, the merger is to follow", NS_OFFER, 0),
    ("OC78", "the purchase of NetSuite is complete", "On November 7, 2016, pursuant to the terms of the tender offer and applicable Delaware law, we accepted and paid for the substantial majority of outstanding NetSuite Shares and effectuated the merger of NetSuite with and into a wholly-owned subsidiary of Oracle and NetSuite became an indirect, wholly-owned subsidiary of Oracle.", 1))]

for sid in RELEASED:
    need(sid, "Oracle Corporation (NYSE: ORCL)")

# ── vintages ──
TEN_K = {"OC61": 2014, "OC68": 2015, "OC73": 2016, "OC81": 2017}
MARKET = "Economic, political and market conditions can adversely affect our business, results of operations and financial condition, including our revenue growth and profitability"
SAAS_ = "companies that offer cloud{0}based SaaS, PaaS, IaaS and DaaS offerings and business process outsourcing (BPO) as competitive alternatives to buying software and hardware."
PRICE = "the increasing prevalence of cloud and SaaS delivery models offered by us and our competitors may unfavorably impact "
DAMP = PRICE + "the pricing of our on-premise enterprise software offerings and our cloud offerings, and has a dampening impact on overall demand for our on-premise software product and service offerings, which has reduced and could continue to reduce our revenues and profitability, at least in the near term"
IT = "Oracle Corporation provides products and services that address all aspects of corporate information technology (IT) environments—{0}, platform and infrastructure"
OWN = "Our Oracle Cloud offerings provide a comprehensive and fully integrated stack of application, platform, compute"
WHY = {   # the business; competing ways to deliver software; what cloud software does to its prices and demand; its own cloud services
    "OC61": ("We are the world’s largest provider of enterprise software and a leading provider of computer hardware products and services that are engineered to work together in the cloud and in the data center.",
             "These vendors include on-premise software companies and companies that offer SaaS or cloud computing and business process outsourcing (BPO) as competitive alternatives to buying software and hardware.",
             PRICE + "pricing in both our on-premise enterprise software business and our cloud business, as well as overall demand for our on-premise software product and service offerings, which could reduce our revenues and profitability",
             "Oracle Cloud is a comprehensive set of cloud offerings that is designed to provide customers and partners with access to application services, platform services and infrastructure services on a subscription basis that we host, manage and support."),
    "OC68": (IT.format("application"), "These vendors include on-premises software companies and " + SAAS_.format(" "),
             PRICE + "the pricing of our on-premises enterprise software offerings and our cloud offerings, and has a dampening impact on overall demand for our on-premises software",
             "Our Oracle Cloud offerings integrate the software, hardware and services on the customers’ behalf in IT environments that we deploy, support and manage for the customer."),
    "OC73": (IT.format("application"), "These vendors include on-premise software companies and " + SAAS_.format("-"), DAMP,
             OWN + " and storage services in all three primary layers of the cloud: Software as a Service (SaaS), Platform as a Service (PaaS) and Infrastructure as a Service (IaaS)."),
    "OC81": (IT.format("applications"), "These vendors include on-premise software companies and " + SAAS_.format("-"), DAMP,
             OWN + ", storage and networking services in all three primary layers of the cloud: Software as a Service (SaaS), Platform as a Service (PaaS) and Infrastructure as a Service (IaaS).")}
# the themes that go live from 2015, read on each 10-K's own words (retro_tool's registry has the dates); all out of scope
CPQ = {"OC68": "to help sales teams, channels, and ecommerce sites sell faster, more easily, and more accurately", "OC73": "to help sales teams, channels and ecommerce sites sell faster, more easily and more accurately"}
CPQ["OC81"] = CPQ["OC73"]
CLIMATE = "the effects of climate change (such as sea level rise, drought, flooding, wildfires and increased storm sensitivity)"


def reads(sid, y):
    doc = f"the FY{y} 10-K"
    low = TXT[sid].lower()
    assert "retail" in low and "e-commerce" not in low and (sid == "OC61") == ("ecommerce" not in low) and low.count("ecommerce") <= 1, sid
    need(sid, "retail")
    out_ = {"ECOMMERCE": f"is out of scope: {doc} names retail only as an industry its products serve" + (" and never uses the word e-commerce" if sid == "OC61" else f", and ecommerce only for one of its own applications ('{need(sid, CPQ[sid])}')")}
    if y >= 2015:
        assert "television" not in low and "broadcast" not in low and "pay-tv" not in low, sid
        out_["STREAMING"] = f"is out of scope: {doc} uses the word only of data ('{need(sid, 'unstructured, streaming and structured data')}')"
        if y == 2015:
            assert "climate change" not in low and "greenhouse" not in low and "carbon" not in low, sid
            out_["ENERGY_TRANSITION"] = f"is out of scope: {doc} names no climate change or greenhouse gas limit, and Oracle holds no oil, gas or coal reserves"
        else:
            out_["ENERGY_TRANSITION"] = f"is out of scope: {doc} names '{need(sid, CLIMATE)}' only as a risk to its operations, and Oracle holds no oil, gas or coal reserves"
    return out_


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
    era = 2 if y <= 2016 else 3
    T = lines(s, 3, era)
    T["pt"], T["tx"] = row(s, "Income before provision for income taxes", 3), row(s, "Provision for income taxes", 3)
    assert adds(T, era, range(3)), (sid, "revenues")
    items = -row(s, "Acquisition related and other", 3)[0] - row(s, "Restructuring", 3)[0]
    pt = T["pt"][0]
    assert 0.5 < pt / (pt - items) < 2 and 0.9 < pt / (pt - items) < 1.1, (y, pt, items)
    test = {k: v for k, v in v0["one_off_test"].items() if k in keep}
    test[str(y)] = {"source": sid, "listed_items_m": items, "pretax_income_m": pt}
    a = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"]
    for k in HIST:                                      # the full year of a Q4 release is the 10-K's that follows
        assert H[k][str(y)] == a[k], (sid, k, H[k][str(y)], a[k])
    grp = groups(T, era, "Hardware systems" if y < 2016 else "Hardware", 1)
    pm, tr = round(pt / T["rev"][0] * 100, 2), r4(T["tx"][0] / pt)
    assert a["pretax_margin"] == pm and a["tax_rate"] == tr and a["groups"] == grp, sid
    assert not any(norm(l) == "Consulting Revenues:" for l in ROWS[sid])
    con, lab = T["svc"][0], "services, consulting among them, were"
    need(sid, "consulting services, enhanced support services and education services" if y <= 2016 else "consulting services, advanced support services and education services")
    assert not re.search(r"(?i)\boff-?shore\b[^.]{0,80}(?:compet|deliver|service)", TXT[sid]), (sid, "offshore")
    biz, saas, price, own = WHY[sid]
    for x in (biz, MARKET, saas, CYC):
        need(sid, x)
    exch = need(sid, "Our common stock is traded on the New York Stock Exchange under the symbol “ORCL")
    fl = f"FY{y % 100:02d}"
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(set(src.values()) - {sid}, key=lambda s: int(s[2:]), reverse=True), "fy_label": fl, "company": "Oracle Corporation",
         "exchange": "NYSE", "symbol": "ORCL", "listing_quote": exch, "business_line": "software and cloud services (database, middleware, applications), hardware and related services",
         **H, "year_sources": src, "normalization": "GAAP diluted EPS, fiscal years to May 31", "pe_window_start": None, "excluded": {}, "one_off_test": test,
         "prev_fy_sales_growth": pct(T["rev"][1], T["rev"][0]), "prev_fy_pretax_margin": pm, "prev_fy_pretax_margin_note": f"income before provision for income taxes, ${pt:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
         "tax_rate": tr, "tax_note": f"${T['tx'][0]:,.0f}M on the same income ({sid})", "groups": grp, "groups_basis": f"{fl} revenue by line, $M ({sid})",
         "consulting_m": con, "consulting_share_pct": round(con / T["rev"][0] * 100, 1), **({"consulting_label": lab} if lab else {}),
         "why": f"CYCLICAL, on the {SRC[sid][2].replace('Form ', '')}'s own words: it speaks of '{CYC}' and says '{MARKET}'. The business: '{biz.rstrip('.')}'; on competing ways to deliver software: '{saas.rstrip('.')}'"}
    v["trigger_tail"] = "Economic conditions\n  'can adversely affect' its 'revenue growth and profitability', by the company's own account."
    v["cloud"] = {"doc": SRC[sid][2].replace("Form ", ""), "risk_quote": saas, "price_quote": need(sid, price), "own_quote": need(sid, own)}
    v["theme_reads"] = reads(sid, y)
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
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
