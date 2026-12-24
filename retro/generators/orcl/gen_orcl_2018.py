#!/usr/bin/env python3
"""
Extend retro/facts/ORCL.json (Oracle Corporation, CIK 1341439) with 2018-2021, asserting every 2008-2017 fact unchanged (retro/README.md,
"ORCL 2018-2021"). The readers (sec(), row(), need(), num(), prices()) are gen_orcl.py's own, taken from its source.

    python3 retro/tools/edgar.py index 1341439 DIR/f; python3 retro/tools/edgar.py index 777676 DIR/p
    python3 retro/tools/edgar.py fetch 1341439 DIR/f --from 2017-12-01 --to 2022-01-10 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/orcl/gen_orcl_2018.py DIR     # -> retro/facts/ORCL.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_orcl_2014.py writes. To rebuild from
nothing, run gen_orcl.py, gen_orcl_2010.py, gen_orcl_2014.py, then this file. Every figure is read from its own row by label. Asserted: the lines of
revenue add to total revenues in every quarter and year; each year-ago quarter equals that quarter's own release (but see "New revenue standard"); the
quarters add to the year; each full year agrees between the release and the 10-K that follows; the one-off tests; the FY2018 10-K's price table equals
Yahoo's and every monthly average price of the shares Oracle bought lies in that month's range. Only filings dated to 2021-12-31 are read.

The lines of revenue. The Q4 FY18 release reports four: cloud services and license support; cloud license and on-premise license; hardware; services. Its
year-ago column proves the regrouping to the dollar: the license line is the old new software licenses ($2,626M), the first line is updates and support with
all cloud services ($4,897M and $1,361M). No later release or report of the range splits it. So signal 1 follows licenses and signal 2 the line that holds
updates and support, both columns on the same lines ('lic_scope': "licenses").

New revenue standard. From the Q1 FY19 release the year-ago columns are recast (Topic 606), without a word on it; the FY2019 10-K restates fiscal 2017 and
2018. A print keeps the release's own two columns; 'recast_note' gives the figure of the older release. Deferred revenues a year earlier are that quarter's
own release's. Each vintage takes a year from the latest 10-K that reports it.

Fiscal 2018. A net charge of $7.0 billion from the tax law of December 2017 is more than the year's net income, and no filing prints an EPS without that
charge alone: the year leaves the EPS history ('eps_excluded'; the r2 rule and the NKE FY2018 encoding). Its revenue and shares stay.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_orcl.py (constants)", "exec"))
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "b105df366ba8064b76334d5981a192e9716e88d465c7483972f09831d3d90026"
RES = "results (8-K)"
VIN = "the business, competition and cloud sentences"
SRC = {
    "OC84": ("0001564590-18-006208", "eightk", f"Q3 FY2018 {RES}", "the Q3 FY18 print, with the charge of the US tax law"),
    "OC85": ("0001564590-18-015818", "eightk", f"Q4 and full-year FY2018 {RES}", "the Q4 FY18 print and the fiscal 2018 figures; the first with cloud services and license support on one line"),
    "OC86": ("0001193125-18-201034", "tenk", "FY2018 Form 10-K", f"the FY2018 history vintage: fiscal 2014-2018; the tax charge; {VIN}"),
    "OC87": ("0001564590-18-023209", "eightk", f"Q1 FY2019 {RES}", "the Q1 FY19 print"),
    "OC88": ("0001564590-18-030992", "eightk", f"Q2 FY2019 {RES}", "the Q2 FY19 print"),
    "OC89": ("0001564590-19-007818", "eightk", f"Q3 FY2019 {RES}", "the Q3 FY19 print; the $0.24 quarterly dividend"),
    "OC90": ("0001564590-19-022864", "eightk", f"Q4 and full-year FY2019 {RES}", "the Q4 FY19 print and the fiscal 2019 figures"),
    "OC91": ("0001564590-19-023119", "tenk", "FY2019 Form 10-K", f"the FY2019 history vintage: fiscal 2015-2019, 2017 and 2018 restated; {VIN}"),
    "OC92": ("0001564590-19-034522", "eightk", f"Q1 FY2020 {RES}", "the Q1 FY20 print"),
    "OC93": ("0001564590-19-045836", "eightk", f"Q2 FY2020 {RES}", "the Q2 FY20 print"),
    "OC94": ("0001564590-20-010464", "eightk", f"Q3 FY2020 {RES}", "the Q3 FY20 print"),
    "OC95": ("0001564590-20-029533", "eightk", f"Q4 and full-year FY2020 {RES}", "the Q4 FY20 print and the fiscal 2020 figures"),
    "OC96": ("0001564590-20-030125", "tenk", "FY2020 Form 10-K", f"the FY2020 history vintage: fiscal 2016-2020; {VIN}"),
    "OC97": ("0001564590-20-043143", "eightk", f"Q1 FY2021 {RES}", "the Q1 FY21 print"),
    "OC98": ("0001564590-20-056722", "eightk", f"Q2 FY2021 {RES}", "the Q2 FY21 print"),
    "OC99": ("0001564590-21-012058", "eightk", f"Q3 FY2021 {RES}", "the Q3 FY21 print, with a one-time tax benefit; the $0.32 quarterly dividend"),
    "OC100": ("0001564590-21-032994", "eightk", f"Q4 and full-year FY2021 {RES}", "the Q4 FY21 print and the fiscal 2021 figures"),
    "OC101": ("0001564590-21-033616", "tenk", "FY2021 Form 10-K", f"the FY2021 history vintage: fiscal 2019-2021; {VIN}"),
    "OC102": ("0001564590-21-047736", "eightk", f"Q1 FY2022 {RES}", "the Q1 FY22 print"),
    "OC103": ("0001564590-21-059893", "eightk", f"Q2 FY2022 {RES}", "the Q2 FY22 print, with a litigation charge"),
    "OC104": ("0001193125-21-362532", "eightk", "8-K on the Cerner merger agreement", "the agreed purchase of Cerner"),
}
RELEASED = {"OC84": "March 19, 2018", "OC85": "June 19, 2018", "OC87": "September 17, 2018", "OC88": "December 17, 2018", "OC89": "March 14, 2019", "OC90": "June 19, 2019", "OC92": "September 11, 2019", "OC93": "December 12, 2019",
            "OC94": "March 12, 2020", "OC95": "June 16, 2020", "OC97": "September 10, 2020", "OC98": "December 10, 2020", "OC99": "March 10, 2021", "OC100": "June 15, 2021", "OC102": "September 13, 2021", "OC103": "December 9, 2021"}
EXHIBIT = set(RELEASED)      # read in exhibit 99.1
MAIN = {"eightk": "8-K__*.rows.txt", "tenk": "10-K__*.rows.txt"}
exec(compile(_part("TXT, ROWS, FILE, CHECK", "PX = prices()"), "gen_orcl.py (readers)", "exec"))


def load(sid):                                 # as gen_orcl.py's, for the forms read here
    if sid not in TXT:
        acc, folder = SRC[sid][:2]
        fs = glob.glob(os.path.join(DIR, ACC[acc][1], folder, acc, "EX-99.1__*.rows.txt" if sid in EXHIBIT else MAIN[folder]))
        assert len(fs) == 1, (sid, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


CITY = lambda sid: "AUSTIN, Texas" if RELEASED[sid][-4:] == "2021" else "REDWOOD SHORES, Calif."


def first_quote(sid):
    """The first sentence the release quotes from an officer (gen_orcl.py's fixed rule), whichever form of opening mark it prints."""
    t = TXT[load(sid)]
    t = t[t.index(CITY(sid)):]
    m = re.search(r"[“\"]([^”\"]+)[”\"]", t)
    return need(sid, re.split(r"(?<=[a-z%\d])\.(?=\s|$)", m[1])[0].rstrip(","))


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_orcl_2014.py's sheet"

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc][0]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    assert t.hour >= 16, (sid, how)             # every filing read here came after the close
    day = min(d for d in DAYS if d > day)
    how += ", after the close: counted from the next trading day"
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
PRINTS = [("Q3 FY18", "OC84"), ("Q4 FY18", "OC85"), ("Q1 FY19", "OC87"), ("Q2 FY19", "OC88"), ("Q3 FY19", "OC89"), ("Q4 FY19", "OC90"), ("Q1 FY20", "OC92"), ("Q2 FY20", "OC93"),
          ("Q3 FY20", "OC94"), ("Q4 FY20", "OC95"), ("Q1 FY21", "OC97"), ("Q2 FY21", "OC98"), ("Q3 FY21", "OC99"), ("Q4 FY21", "OC100"), ("Q1 FY22", "OC102"), ("Q2 FY22", "OC103")]
SAAS, PAAS_IAAS, CLOUD = "Cloud software as a service", "Cloud platform as a service and infrastructure as a service", "Total [Cc]loud [Rr]evenues"
OPINC = r"(?i)OPERATING (?:\(LOSS\) )?INCOME"
EPSH, SHH = r"^(?:\(LOSS\) )?EARNINGS (?:\(LOSS\) )?PER SHARE:", "^WEIGHTED AVERAGE"
ITEM = {     # what the release itself says of a one-off in the quarter: text only, no figure of a model changes with it
    "OC84": ("the provision for income taxes, the release says, '{}'", "includes the impact of the U.S. 2017 Tax Cuts and Jobs Act, which was signed into law during our third quarter of fiscal 2018"),
    "OC99": ("the release says net income 'was impacted by {}'", "a one-time net tax benefit totaling $2.3 billion related to the transfer of certain assets between subsidiaries"),
    "OC103": ("the acquisition related line, the release says, '{}'", "included the impact of litigation related charges totaling $4.7 billion")}
ITEM21 = ", a one-time net tax benefit of $2.3 billion included"
by = {p["quarter"]: p for p in sheet["prints"]}
out = sheet["prints"]
growth = lambda a, b: pct(a, b) if a else None


def lines(s, n, era):
    """The revenue lines, total and operating income of a statement: era 3 licenses, SaaS, PaaS with IaaS, support; 4 licenses, cloud services with support."""
    t = {"hw": row(s, "Hardware(?: revenues)?", n), "svc": row(s, "Services(?: revenues)?", n), "rev": row(s, "Total [Rr]evenues", n)}
    try:
        t["op"] = row(s, OPINC, n)
    except SystemExit:                       # a loss: the release prints no growth rate for it
        t["op"] = row(s, OPINC, 4)
        assert t["op"][0] < 0
    if era == 3:
        t["new"], t["sa"], t["pi"], t["cl"], t["sup"] = row(s, "New software licenses", n), row(s, SAAS, n), row(s, PAAS_IAAS, n), row(s, CLOUD, n), row(s, "Software license updates and product support", n)
    else:
        t["new"], t["sup"] = row(s, "Cloud license and on-premise license", n), row(s, "Cloud services and license support", n)
    return t


def adds(t, era, cols):
    return all(t["new"][i] + t["sup"][i] + t["hw"][i] + t["svc"][i] + (t["cl"][i] if era == 3 else 0) == t["rev"][i] for i in cols)


def groups(t, prior):
    return [[n, t[k][0], growth(t[k][prior], t[k][0])] for n, k in (("Cloud services, support", "sup"), ("Licenses", "new"), ("Hardware", "hw"), ("Services", "svc"))]


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    era = 3 if (fy, q) < (2018, 4) else 4
    s = sec(sid, STM, 0, r"RECONCILIATION")
    t = lines(s, 6, era)
    assert adds(t, era, (0, 2)), (sid, "revenues")
    assert all(abs(pct(v[2], v[0]) - v[4]) <= 1.0 for v in t.values() if len(v) == 6), (sid, "growth in US dollars", t)
    eps, sh = row(s, "Diluted", 2, EPSH), row(s, "Diluted", 2, SHH)[0]
    am, rs = row(s, "Amortization of intangible assets", 1)[0], row(s, "Restructuring", 1)[0]
    aq = row(s, r"Acquisition related and other(?: \(\d\))?", 1)[0]
    ng = row(sec(sid, STM), r"DILUTED (?:\(LOSS\) )?EARNINGS (?:\(LOSS\) )?PER SHARE(?: \(\d+\))?", 4)
    assert ng[0] == eps[0] and ng[2] == eps[1], (sid, ng, eps)
    b = sec(sid, BSH, 0, CFS)
    cash = row(b, "Cash and cash equivalents", 1)[0] + row(b, "Marketable securities", 1)[0]
    debt = row(b, r"Notes payable, current|Notes payable and other borrowings, current", 1)[0] + row(b, "Notes payable and other borrowings, non-current", 1)[0]
    dfr = row(b, "Deferred revenues", 1)[0]
    rep = -row(sec(sid, CFS), "Payments for repurchases of common stock", 1)[0]
    need(sid, f"{CITY(sid)}, {RELEASED[sid]}")
    a_ = by[f"Q{q} FY{fy % 100 - 1:02d}"]             # the year-ago quarter, as that quarter's own release prints it
    ago = a_["raw"]
    parts = {x[0]: x[1] for x in a_.get("lic_parts", [])}
    if qn == "Q3 FY18":
        own = (ago["lic_m"] + a_["ia_m"], ago["sup_m"], ago["rev_m"], ago["op_m"], a_["hw_m"])
        lic = [t["new"][i] + t["cl"][i] for i in (0, 2)]
    else:
        own = (parts.get("new licenses", ago["lic_m"]), ago["sup_m"] + parts.get("all cloud services", 0), ago["rev_m"], ago["op_m"], a_["hw_m"])
        lic = [t["new"][i] for i in (0, 2)]
    now = (lic[1], t["sup"][2], t["rev"][2], t["op"][2], t["hw"][2])
    if fy == 2019:                                    # recast for the new revenue standard: the release's own two columns stand
        assert own != now and abs(now[2] / own[2] - 1) < 0.025 and abs(now[1] / own[1] - 1) < 0.01, (qn, own, now)
    else:
        assert own == now, (qn, own, now)
    raw = {"lic_m": lic[0], "lic_prior_m": lic[1]}
    for k in ("sup", "rev", "op"):
        raw[f"{k}_m"], raw[f"{k}_prior_m"] = t[k][0], t[k][2]
    raw["def_m"], raw["def_prior_m"] = dfr, ago["def_m"]
    m = lambda i: t["op"][i] / t["rev"][i] * 100
    qend = "February 29" if (q, fy) == (3, 2020) else QEND[q]
    per = {1: "the first quarter of ", 2: "the first six months of ", 3: "the first nine months of ", 4: ""}[q] + f"FY{fy % 100:02d}"
    note = f"operating expenses include ${am:,.0f}M of amortization of intangible assets, ${aq:,.0f}M acquisition related and ${rs:,.0f}M of restructuring"
    if sid in ITEM:
        note += "; " + ITEM[sid][0].format(need(sid, ITEM[sid][1]))
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": dt.datetime.strptime(RELEASED[sid], "%B %d, %Y").date().isoformat(),
         "release_time": f"8-K {SOURCES[sid]['filed']}, so public before the open of {pub(sid)}", "raw": raw,
         "sales_b": round(t["rev"][0] / 1000, 4), "sales_pct": pct(t["rev"][2], t["rev"][0]), "sales_cc_pct": t["rev"][5], "lic_pct": pct(lic[1], lic[0]), "lic_cc_pct": t["new"][5],
         "sup_pct": pct(t["sup"][2], t["sup"][0]), "sup_cc_pct": t["sup"][5], "svc_pct": pct(t["svc"][2], t["svc"][0]), "def_pct": pct(raw["def_prior_m"], dfr),
         "op_margin": round(m(0), 2), "op_margin_bp": round((m(0) - m(2)) * 100 + 0.0, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_non_gaap": ng[1], "eps_non_gaap_prior": ng[3], "hw_m": t["hw"][0], "hw_prior_m": t["hw"][2], "hw_name": "hardware", "items_note": note,
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{qend}, {fy if q > 2 else fy - 1}", "buyback_note": f"${rep:,.0f}M of common stock repurchased in {per}",
         "outlook": first_quote(sid), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    if era == 3:
        p["lic_parts"] = [["new licenses", t["new"][0], t["new"][2], t["new"][5]], ["all cloud services", t["cl"][0], t["cl"][2], t["cl"][5]]]
        p["cloud_lines"] = [["cloud software services (SaaS)", t["sa"][0], t["sa"][2], t["sa"][5]], ["cloud platform and infrastructure services", t["pi"][0], t["pi"][2], t["pi"][5]]]
        p["lic_scope"] = "cloud services"
    else:
        p["lic_scope"] = "licenses"
    if fy == 2019:
        p["recast_note"] = f"the release prints the year-ago quarter's total revenue as ${now[2]:,.0f}M, that quarter's own release as ${own[2]:,.0f}M"
    assert abs(p["op_margin_bp"]) < 1100 or sid == "OC103"
    if q == 4:
        y = sec(sid, STM, 1, r"RECONCILIATION")
        T = lines(y, 6, 4)
        pt = row(y, r"INCOME BEFORE (?:BENEFIT FROM \()?PROVISION FOR\)? INCOME TAXES", 6)[0]
        ni = row(y, "NET INCOME", 2)[0]
        tx = pt - ni
        assert abs(row(y, r"(?:Benefit from \(p|P)rovision for\)? income taxes(?: \(\d\))?", 1)[0]) == abs(tx), (sid, "taxes")
        assert adds(T, 4, (0, 2)), (sid, "revenues of the year")
        ye, ys = row(y, "Diluted", 2, EPSH), row(y, "Diluted", 2, SHH)
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) == 3
        for x in ytd:                                  # fiscal 2018's first three quarters on the lines of the year
            z = {k[0]: k[1] for k in x.get("lic_parts", [])}
            x["_y"] = (z.get("new licenses", x["raw"]["lic_m"]), x["raw"]["sup_m"] + z.get("all cloud services", 0), x["raw"]["rev_m"], x["raw"]["op_m"])
        for i, k in enumerate(("new", "sup", "rev", "op")):
            assert abs(sum(x["_y"][i] for x in ytd) + t[k][0] - T[k][0]) <= 3, (qn, k, "the quarters add to the year")
        for x in ytd:
            del x["_y"]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(T["rev"][0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(T["rev"][2], T["rev"][0]),
                          "pretax_margin": round(pt / T["rev"][0] * 100, 2), "pretax_margin_note": f"income before provision for income taxes, ${pt:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
                          "tax_rate": r4(tx / pt), "tax_note": f"${tx:,.0f}M on the same income" if tx > 0 else f"a net benefit of ${-tx:,.0f}M on the same income",
                          "groups": groups(T, 2), "groups_basis": f"FY{fy % 100:02d} revenue by line, $M ({sid})"}
        if fy == 2018:                                 # the one-off test on fiscal 2018's own release, after tax
            CH = need(sid, "For the three months and year ended May 31, 2018, we recorded a charge of $88 million and $7 billion, respectively, related to our preliminary assessment of the one-time effects of the Act")
            assert ni == 3825 and 7000 > ni and ni / (ni + 7000) < 0.5
            p["fy_actual"].update(eps_normalized=None, eps_excluded={"source": sid, "eps_printed": ye[0], "net_income_m": ni, "charge_m": 7000, "quote": CH,
                                  "note": f"its ${ye[0]:.2f} GAAP holds a charge of $7 billion from the US tax law of December 2017, more than the year's net income of ${ni:,.0f}M, and no filing prints an EPS without that charge alone"})
            p["fy_actual"]["tax_note"] += ", that charge included"
        if fy == 2021:                                 # the benefit passes the test and stays in: the label names it
            need(sid, "We recorded a net income tax benefit of $2.3 billion during fiscal 2021")
            p["fy_actual"]["eps_item"] = ITEM21
    by[qn] = p
    out.append(p)

# ── dividends: the quarterly rate in force ──
RATE = {s: 0.19 if s in ("OC84", "OC85", "OC87", "OC88") else 0.24 if pub(s) < "2021-03-11" else 0.32 for s in RELEASED}
for sid, x in RATE.items():
    need(sid, f"quarterly cash dividend of ${x:.2f} per share of outstanding common stock")
DIV = "declared a quarterly cash dividend of ${:.2f} per share of outstanding common stock, reflecting a {}% increase over the current quarterly dividend of ${:.2f}"
sheet["dividends"] += [
    {"published": pub("OC89"), "source": "OC89", "quarterly": 0.24, "quote": need("OC89", DIV.format(0.24, 26, 0.19)), "note": "$0.24 a quarter, raised from $0.19 with the Q3 FY19 results"},
    {"published": pub("OC99"), "source": "OC99", "quarterly": 0.32, "quote": need("OC99", DIV.format(0.32, 33, 0.24)), "note": "$0.32 a quarter, raised from $0.24 with the Q3 FY21 results"}]

# ── the one purchase Oracle's own 8-Ks report in the range, display only ──
sheet["notes"].append({"published": pub("OC104"), "source": "OC104", "topic": "deal", "text": "the agreed purchase of Cerner", "quote": need("OC104",
                       "Merger Subsidiary has agreed to commence a cash tender offer to acquire all of the shares of Cerner’s common stock (the “Offer”) for a purchase price of $95.00 per share, net to the holders thereof, in cash")})
for sid in RELEASED:
    need(sid, "Oracle Corporation (NYSE: ORCL)")

# ── vintages ──
TEN_K = {"OC86": 2018, "OC91": 2019, "OC96": 2020, "OC101": 2021}
MARKET = "Economic, political and market conditions can adversely affect our business, results of operations and financial condition, including our revenue growth and profitability"
RIVALS = "{} compete directly with certain offerings from some of the largest and most competitive companies in the world, including Amazon.com, Inc., Microsoft Corporation"
PRICE = "the increasing prevalence of cloud delivery models offered by us and our competitors may unfavorably impact the pricing of our other cloud and license, hardware and services offerings, "
PRICE19 = PRICE + "and we may also incur increased cloud delivery expenses as we expand our cloud operations and update our infrastructure, all of which could reduce our revenues and/or profitability"
IT19 = "Oracle provides products and services that address enterprise information technology (IT) environments"
OWN19 = "cloud services revenues, which provide customers access to Oracle Cloud applications and infrastructure technologies via cloud-based deployment models"
L18, L20 = RIVALS.format("Our enterprise cloud license and on-premise license, and hardware offerings"), RIVALS.format("Our enterprise cloud, license and hardware offerings")
WHY = {   # the business; its rivals; cloud adoption among what moves its sales; what cloud delivery does to its prices; its own cloud services
    "OC86": ("Oracle Corporation provides products and services that address all aspects of corporate information technology (IT) environments—applications, platform and infrastructure", L18,
             "the adoption of cloud-based IT offerings including SaaS, PaaS and IaaS offerings", PRICE + "in particular our IaaS offerings, which could reduce our revenues and profitability",
             "Our Oracle Cloud offerings provide a comprehensive and fully integrated stack of applications, platform, compute, storage and networking services in all three primary layers of the cloud: Software as a Service (SaaS), Platform as a Service (PaaS) and Infrastructure as a Service (IaaS)."),
    "OC91": (IT19, L18, "the adoption of cloud-based IT offerings including SaaS and IaaS offerings", PRICE19, OWN19),
    "OC96": (IT19, L20, "market adoption of cloud-based IT offerings including SaaS and IaaS offerings", PRICE19, OWN19),
    "OC101": (IT19, L20, "market adoption of cloud-based IT offerings including SaaS and IaaS offerings", PRICE19, OWN19)}
CLIMATE = "the effects of climate change (such as sea level rise, drought, flooding, wildfires and increased storm sensitivity)"
MIX = {2018: "the energy intensity and energy mix for our data center operations", 2019: "the energy intensity and energy mix for our data center operations",
       2020: "the greenhouse gas emissions and energy mix for our data center operations", 2021: "the greenhouse gas emissions and energy mix for our data center operations"}


def reads(sid, y):
    """The themes live by the vintage's dates, on the 10-K's own words (retro_tool's registry has the dates); all out of scope."""
    doc = f"the FY{y} 10-K"
    low = TXT[load(sid)].lower()
    has = lambda w: re.search(w, low) is not None
    need(sid, "retail")
    assert not has(r"e-?commerce") and not has("television|broadcast|pay-tv") and has(r"\bstreaming\b") == (y < 2021), sid
    r = {"ECOMMERCE": f"is out of scope: {doc} names retail only as an industry its products serve and never uses the word e-commerce",
         "STREAMING": f"is out of scope: {doc} " + (f"uses the word only of data ('{need(sid, 'unstructured, streaming and structured data')}')" if y < 2021 else "never uses the word, and Oracle holds no television network"),
         "ENERGY_TRANSITION": f"is out of scope: {doc} names '{need(sid, CLIMATE)}' as a risk to its operations and speaks of '{need(sid, MIX[y])}'; Oracle holds no oil, gas or coal reserves"}
    if y >= 2019:
        assert not has(r"electric vehicle|\bev\b"), sid
        n = len(re.findall(r"\bvehicles?\b", low))
        lease = need(sid, "facilities, data centers and vehicles" if y > 2019 else "facilities, land, data centers and vehicles")
        assert n == {2019: 2, 2020: 2, 2021: 1}[y], (sid, n)
        r["EV"] = f"is out of scope: {doc} names vehicles only among the things Oracle leases ('{lease}')" + (f", and automotive as an industry its applications serve" if y == 2021 else "")
        assert has("automotive") == (y == 2021)
    if y >= 2020:
        assert not has(r"bitcoin|cryptocurrenc|crypto-|digital currenc|virtual currenc"), sid
        need(sid, "blockchain")
        r["CRYPTO"] = f"is out of scope: {doc} names no cryptocurrency, and blockchain only as a technology in its own products; Oracle is no bank, exchange or payments network"
    return r


CYC = "the seasonality and cyclicality of our revenues, expenses and margins"
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
HIST = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
RESTATED = {("OC91", "2017"): (2.24, 37.792, 4217.0), ("OC91", "2018"): (0.85, 39.383, 4238.0)}      # the new revenue standard, as the FY2019 10-K restates the two years
FOOT = {"OC91": "have been retrospectively restated to reflect the adoption of Accounting Standards Update"}
TAXITEM = {2018: ("a net charge of $7.0 billion during fiscal 2018", 7000, "OC86"), 2019: ("During fiscal 2019, we recorded a net benefit of $389 million", -389, "OC91"),
           2021: ("we recorded a $2.3 billion non-recurring net deferred tax benefit during fiscal 2021", -2300, "OC101")}
printed = {}                                           # fiscal 2018's EPS as the latest 10-K prints it
for sid, y in TEN_K.items():
    st = sec(sid, ST, -1, r"^See notes")
    if y < 2021:
        s = sec(sid, r"^Item 6\. (?:\| )?Selected Financial Data", -1, r"^Item 7\.")
        rev, eps, sh = row(s, "Total revenues", 5), row(s, r"Earnings per share ?[-—] ?diluted(?:\(\d\))?", 5), row(s, "Diluted weighted average common shares outstanding", 5)
    else:                                              # the first 10-K without five-year data: the statement's three years
        rev, eps, sh = row(st, "Total revenues", 3), row(st, "Diluted", 3, "^Earnings per share"), row(st, "Diluted", 3, "^Weighted average")
    v0 = sheet["history_vintages"][-1]
    H, src = {k: dict(v0[k]) for k in HIST}, dict(v0["year_sources"])
    for i in range(len(rev)):
        k = str(y - i)
        new = (eps[i], r4(rev[i] / 1000), sh[i])
        if k == "2018":
            printed[k] = eps[i]
        if (sid, k) in RESTATED:
            assert RESTATED[sid, k] == new and need(sid, FOOT[sid]), (sid, k, new)
        else:
            assert k not in H["revenue_usd_b"] or tuple(H[n].get(k) for n in HIST) == ((None if k == "2018" else new[0]),) + new[1:], (sid, k, "restated")
        for n, x in zip(HIST, new):
            if not (k == "2018" and n == "eps_normalized"):
                H[n][k] = x
        src[k] = sid
    keep = [str(n) for n in range(y - 9, y + 1)]
    H, src = {n: {k: v[k] for k in keep if k in v} for n, v in H.items()}, {k: src[k] for k in keep}
    assert set(keep) - set(H["eps_normalized"]) == {"2018"}
    T = lines(st, 3, 4)
    pt, ni = row(st, r"Income before (?:benefit from \()?provision for\)? income taxes", 3)[0], row(st, "Net income", 3)[0]
    tx = pt - ni
    assert abs(row(st, r"(?:Benefit from \(p|P)rovision for\)? income taxes", 3)[0]) == abs(tx)
    assert adds(T, 4, range(3)), (sid, "revenues")
    items = -row(st, "Acquisition related and other", 3)[0] - row(st, "Restructuring", 3)[0]
    assert 0.9 < pt / (pt - items) < 1.1, (y, pt, items)
    test = {k: v for k, v in v0["one_off_test"].items() if k in keep}
    test[str(y)] = {"source": sid, "listed_items_m": items, "pretax_income_m": pt, "net_income_m": ni}
    if y in TAXITEM:                                   # the listed tax items, after tax: under half (a charge) or more than double (a benefit) excludes the year
        words, amount, s_ = TAXITEM[y]
        assert s_ == sid and need(sid, words)
        ratio = ni / (ni + amount)
        test[str(y)].update(tax_item_m=-amount, reported_over_without=round(ratio, 3))
        assert (ratio < 0.5) == (y == 2018) and ratio < 2, (y, ratio)
    a = next(p for p in out if p["quarter"] == f"Q4 FY{y % 100:02d}")["fy_actual"]
    for k in HIST:                                      # the full year of a Q4 release is the 10-K's that follows
        assert H[k].get(str(y)) == a[k], (sid, k, H[k].get(str(y)), a[k])
    grp, pm, tr = groups(T, 1), round(pt / T["rev"][0] * 100, 2), r4(tx / pt)
    assert a["pretax_margin"] == pm and a["tax_rate"] == tr and a["groups"] == grp, (sid, a, grp, pm, tr)
    con = T["svc"][0]
    need(sid, {2018: "consulting services, advanced support services and education services", 2019: "consulting services, advanced customer support services and education services",
               2020: "consulting services, advanced customer services and education services", 2021: "consulting services and advanced customer services"}[y])
    assert not re.search(r"(?i)\boff-?shore\b", TXT[sid]), (sid, "offshore")
    biz, rivals, adoption, price, own = WHY[sid]
    for x in (biz, MARKET, rivals, CYC):
        need(sid, x)
    exch = need(sid, "Our common stock is traded on the New York Stock Exchange under the symbol “ORCL")
    fl, doc = f"FY{y % 100:02d}", SRC[sid][2].replace("Form ", "")
    ex18 = printed["2018"]
    exn = (f"its ${ex18:.2f} GAAP holds a net charge of $7.0 billion from the US tax law of December 2017, more than the year's net income, and no filing prints an EPS without that charge alone")
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(set(src.values()) - {sid}, key=lambda s: int(s[2:]), reverse=True), "fy_label": fl, "company": "Oracle Corporation",
         "exchange": "NYSE", "symbol": "ORCL", "listing_quote": exch, "business_line": "cloud services and software (database, middleware, applications), hardware and related services",
         **H, "year_sources": src, "normalization": f"GAAP diluted EPS, fiscal years to May 31; fiscal 2018 left out: {exn}", "pe_window_start": None, "excluded": {},
         "eps_excluded": {"2018": {"source": "OC86", "eps_printed": ex18, "note": exn}}, "one_off_test": test,
         "prev_fy_sales_growth": pct(T["rev"][1], T["rev"][0]), "prev_fy_pretax_margin": pm, "prev_fy_pretax_margin_note": a["pretax_margin_note"],
         "tax_rate": tr, "tax_note": f"{a['tax_note']} ({sid})", "groups": grp, "groups_basis": f"{fl} revenue by line, $M ({sid})",
         "consulting_m": con, "consulting_share_pct": round(con / T["rev"][0] * 100, 1), "consulting_label": "services, consulting among them, were",
         "why": f"CYCLICAL, on the {doc}'s own words: it speaks of '{CYC}' and says '{MARKET}'. The business: '{biz}'; on its competition: '{rivals}'"}
    v["trigger_tail"] = "Economic conditions\n  'can adversely affect' its 'revenue growth and profitability', by the company's own account."
    v["cloud"] = {"doc": doc, "risk_quote": rivals, "adoption_quote": need(sid, adoption), "price_quote": need(sid, price), "own_quote": need(sid, own)}
    v["theme_reads"] = reads(sid, y)
    if y == 2021:
        v["eps_item"] = {"2021": ITEM21}
    if sid in FOOT:
        v["restated"] = {k: {"eps_printed": n[0], "revenue_usd_b": n[1]} for (s_, k), n in RESTATED.items() if s_ == sid}
    sheet["history_vintages"].append(v)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the FY2018 10-K's quarterly highs and lows of the closes against Yahoo's; later reports print none, only monthly average prices paid ──
pc, off_ = 0, []
s = sec("OC86", r"^Item 5\.", -1, r"^Item 6\.")
for i, lab in enumerate(("Fourth", "Third", "Second", "First")):
    v = row(s, f"{lab} Quarter:?", 4)
    for j, y in ((0, 2018), (2, 2017)):
        qs = [(f"{y}-03-01", f"{y}-05-31"), (f"{y - 1}-12-01", f"{y}-02-29"), (f"{y - 1}-09-01", f"{y - 1}-11-30"), (f"{y - 1}-06-01", f"{y - 1}-08-31")][i]
        c = [PX[d][2] for d in DAYS if qs[0] <= d <= qs[1]]
        for w, z in ((v[j], min(c)), (v[j + 1], max(c))):
            pc += 1
            if abs(z / w - 1) > 0.002:
                off_.append((f"FY{y} {lab} quarter", w, round(z, 2)))
print("price checks:", pc, "off by more than 0.2%:", off_)
assert pc == 16 and not off_
mc, months = [], set()
for f in sorted(glob.glob(os.path.join(DIR, "f", "tenq", "*", "10-Q__*.rows.txt")) + glob.glob(os.path.join(DIR, "f", "tenk", "*", "10-K__*.rows.txt"))):
    for l in open(f, encoding="utf-8"):
        m_ = re.match(r"([A-Z][a-z]+) 1, (20\d\d) ?[—–-][^|]*\| ([\d.]+) \| \$? ?([\d.]+) \|", norm(l))
        if m_ and "2017-12" <= (ym := dt.datetime.strptime(f"{m_[1]} {m_[2]}", "%B %Y").strftime("%Y-%m")) <= "2021-11":
            dd = [d for d in DAYS if d.startswith(ym)]
            lo, hi = min(PX[d][1] for d in dd), max(PX[d][0] for d in dd)
            months.add(ym)
            if not lo <= float(m_[4]) <= hi:
                mc.append((ym, float(m_[4]), round(lo, 2), round(hi, 2)))
print("monthly average prices paid:", len(months), "outside the month's range:", mc)
assert len(months) == 47 and not mc           # every month from December 2017 to November 2021 but May 2020, when none was bought

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
