#!/usr/bin/env python3
"""
Extend retro/facts/SAP.json (SAP AG, Xetra: SAP) with 2010-2013, from its forms 20-F and 6-K (SEC CIK 1000184).

    python3 -I retro/generators/sap/gen_sap_2010.py DIR [--check]        (--urls prints the documents this file adds)

DIR is gen_sap.py's edgar.py download directory with one more fetch:
    python3 retro/tools/edgar.py fetch 1000184 DIR --from 2010-04-02 --to 2014-01-31 --forms 6-K 6-K/A 20-F
gen_sap.py runs first, in memory, and its 2008-2009 facts must be byte for byte the committed ones (BASE_SHA); this file only appends to them.
Its helpers (row, quote, sentence, guide) do the reading: every figure comes from its own labelled row, every rate is computed and every quotation is
asserted in its own filing. Writes DIR/checklist_sap.json for both parts. Later ranges append to this sheet, so keep it byte-stable.
"""
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "ac6c6f4a63e7b3be7f9c1087a2f62c76317e19b6d340a6bcf61c39d0c3af476a"      # sha256 of the sheet gen_sap.py writes
ADD = {     # id: (accession, form, title, main document, exhibit read: "" the form itself)
    "SA23": ("0000950123-10-002753", "6-K", "SAP release on its preliminary 2009 results", "f03234exv99w1.htm", "EX-99.1"),
    "SA24": ("0000950123-10-005937", "6-K", "SAP Q4 2009 results release", "f03245exv99w1.htm", "EX-99.1"),
    "SA25": ("0000950123-10-028310", "20-F", "SAP FY2009 20-F", "f03280e20vf.htm", ""),
    "SA26": ("0000950123-10-039923", "6-K", "SAP Q1 2010 results release", "f03318exv99w1.htm", "EX-99.1"),
    "SA27": ("0000950123-10-068802", "6-K", "SAP Q2 2010 results release", "f03383exv99w1.htm", "EX-99.1"),
    "SA28": ("0000950123-10-097024", "6-K", "SAP Q3 2010 results release", "f03491exv99w1.htm", "EX-99.1"),
    "SA29": ("0000950123-11-002831", "6-K", "SAP release on its preliminary 2010 results", "f03540exv99w1.htm", "EX-99.1"),
    "SA30": ("0000950123-11-005793", "6-K", "SAP Q4 2010 results release", "f03555exv99w1.htm", "EX-99.1"),
    "SA31": ("0000950123-11-026935", "20-F", "SAP FY2010 20-F", "f03567e20vf.htm", ""),
    "SA32": ("0000950123-11-040582", "6-K", "SAP Q1 2011 results release", "f03694exv99w1.htm", "EX-99.1"),
    "SA33": ("0000950123-11-069213", "6-K", "SAP Q2 2011 results release", "f03788exv99w2.htm", "EX-99.2"),
    "SA34": ("0001193125-11-272239", "6-K", "SAP release on its preliminary third quarter 2011 results", "d243808dex991.htm", "EX-99.1"),
    "SA35": ("0001193125-11-283536", "6-K", "SAP Q3 2011 results release", "d247917dex991.htm", "EX-99.1"),
    "SA36": ("0001193125-12-012799", "6-K", "SAP release on its preliminary 2011 results", "d283799dex991.htm", "EX-99.1"),
    "SA37": ("0001193125-12-024274", "6-K", "SAP Q4 2011 results release", "d290278dex991.htm", "EX-99.1"),
    "SA38": ("0001193125-12-076776", "6-K", "SAP release on the dividend for 2011", "d306644dex991.htm", "EX-99.1"),
    "SA39": ("0001193125-12-128394", "20-F", "SAP FY2011 20-F", "d300632d20f.htm", ""),
    "SA40": ("0001193125-12-163488", "6-K", "SAP release on its preliminary first quarter 2012 results", "d334911dex991.htm", "EX-99.1"),
    "SA41": ("0001193125-12-183695", "6-K", "SAP Q1 2012 results release", "d340440dex991.htm", "EX-99.1"),
    "SA42": ("0001193125-12-301375", "6-K", "SAP release on its preliminary second quarter 2012 results", "d378592dex991.htm", "EX-99.1"),
    "SA43": ("0001193125-12-313305", "6-K", "SAP Q2 2012 results release", "d384126dex991.htm", "EX-99.1"),
    "SA44": ("0001193125-12-434328", "6-K", "SAP Q3 2012 results release", "d429730dex991.htm", "EX-99.1"),
    "SA45": ("0001193125-13-013817", "6-K", "SAP release on its preliminary 2012 results", "d468715dex991.htm", "EX-99.1"),
    "SA46": ("0001193125-13-021397", "6-K", "SAP Q4 2012 results release", "d472202dex991.htm", "EX-99.1"),
    "SA47": ("0001193125-13-120941", "20-F", "SAP FY2012 20-F", "d481961d20f.htm", ""),
    "SA48": ("0001193125-13-164506", "6-K", "SAP Q1 2013 results release", "d525784dex991.htm", "EX-99.1"),
    "SA49": ("0001193125-13-293782", "6-K", "SAP Q2 2013 results release", "d570792dex991.htm", "EX-99.1"),
    "SA50": ("0001193125-13-405918", "6-K", "SAP Q3 2013 results release", "d614987dex991.htm", "EX-99.1"),
}
if "--urls" in sys.argv:
    for sid, (acc, _, _, doc, _) in ADD.items():
        print(f"{sid:<5} https://www.sec.gov/Archives/edgar/data/1000184/{acc.replace('-', '')}/{doc}")
    sys.exit()
CHECK = "--check" in sys.argv
g = {"__name__": "gen_sap", "__file__": os.path.join(HERE, "gen_sap.py")}
argv, sys.argv = sys.argv, [g["__file__"], sys.argv[1], "--check"]      # --check: the first part writes nothing but the checklist
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "gen_sap.py no longer writes the 2008-2009 facts byte for byte"
FACTS = json.loads(g["out"])
D, OUT, DAYS, FIXED = g["D"], g["OUT"], g["DAYS"], g["FIXED"]
quote, row, text, norm, sentence, line_index, path = (g[k] for k in ("quote", "row", "text", "norm", "sentence", "line_index", "path"))
pct, yy, dated, accepted, iso = (g[k] for k in ("pct", "yy", "dated", "accepted", "iso"))
FY, SEL, ST, DOCS, url = g["FY"], g["SEL"], g["ST"], g["DOCS"], g["url"]
_cells = g["cells"]
cells = g["cells"] = lambda r: _cells(re.sub(r"–(?=[\d,.])", "-", r))    # from 2012 the filings print minus as an en dash
DOCS.update(ADD)
SOURCES = g["SOURCES"] = FACTS["sources"]
for sid, (acc, form, title, doc, _) in ADD.items():
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url(sid), "supports": ""}
NEXT_DAY = lambda day: next(d for d in DAYS if d > day)

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs of FY2009-FY2012: IFRS selected data (from FY2006), income statements, history vintages
# ══════════════════════════════════════════════════════════════════
F = {"SA25": 2009, "SA31": 2010, "SA39": 2011, "SA47": 2012}
FY.update(F)
g["RANK"].extend(F)
for sid, fy in F.items():
    lo = line_index(sid, r"^SELECTED FINANCIAL DATA: IFRS")
    n = 4 if fy == 2009 else 5                                         # the FY2009 report prints no IFRS figures for 2005 ("N/A")
    years = [str(fy - i) for i in range(n)]
    get = lambda lab, nth=0: row(sid, lab, nth, lo, lo + 40)[0][1:]    # the first figure is the convenience translation into dollars
    s, w = get("Total revenue"), get("Diluted")
    e = get("Diluted in €")
    assert len(s) == len(e) == len(w) == n and all(1 < x < 4 for x in e) and all(1100 < x < 1300 for x in w), (sid, s, e, w)
    SEL[sid] = {"sales": {y: v / 1000 for y, v in zip(years, s)}, "eps_printed": dict(zip(years, e)), "conv": 1, "continuing": False,
                "eps": dict(zip(years, e)), "shares": dict(zip(years, w))}


def statement(sid):
    ls = text(sid).split("\n")
    return next(i for i, l in enumerate(ls) if re.match(r"Software( revenue)? \|", l) and len(cells(l)) == 4 and any(x.startswith("Total operating expenses") for x in ls[i:i + 24]))


def stmt(sid):
    """{year: {software, support, services, sales, op, pretax, tax, net}} of the consolidated income statement (three years, EUR millions)"""
    lo, y0 = statement(sid), FY[sid]
    lab = {"software": "Software( revenue)?", "support": "Support( revenue)?", "services": "Professional services and other service revenue", "sales": "Total revenue",
           "op": "Operating profit", "pretax": "Profit before tax", "tax": "Income tax expense", "net": "Profit after tax"}
    v = {k: row(sid, l, 0, lo, lo + 40)[0][-3:] for k, l in lab.items()}
    return {str(y0 - k): {n: v[n][k] for n in v} for k in range(3)}


for sid, fy in F.items():
    ST[sid] = stmt(sid)
    assert all(ST[sid][str(fy - k)]["sales"] / 1000 == SEL[sid]["sales"][str(fy - k)] for k in range(3)), (sid, ST[sid])

# ── the one-off test, year by year on each report ──
S9, S10, S11, S12 = ST["SA25"]["2009"], ST["SA31"]["2010"], ST["SA39"]["2011"], ST["SA47"]["2012"]


def current(sid, label):
    """The report year's figure of a statement row, third from the end: small figures in brackets are figures here, not note references."""
    lo = statement(sid)
    l = next(x for x in text(sid).split("\n")[lo:lo + 45] if x.split("|")[0].strip() == label)
    quote(sid, l)
    return g["num"](re.sub(r"–", "-", l.split("|")[-3]))


r9 = current("SA25", "Restructuring")
t10 = [current("SA31", x) for x in ("TomorrowNow litigation", "Finance costs TomorrowNow litigation", "Income tax expense TomorrowNow litigation")]
t11 = [current("SA39", x) for x in ("TomorrowNow litigation", "Finance costs TomorrowNow litigation", "Income tax TomorrowNow litigation")]
assert (r9, t10, t11) == (-198, [-981, -12, 377], [717, 8, -281]), (r9, t10, t11)
sentence("SA24", r"negatively impacted the U\.S\. GAAP and Non-GAAP basic earnings per share by €0\.12")
sentence("SA30", r"For the full-year 2010, IFRS basic earnings per share was negatively impacted by €0\.52 \(2009 €0\.03\), resulting from a provision for the TomorrowNow litigation")
net10, net11 = S10["net"] - sum(t10), S11["net"] - sum(t11)
assert S10["net"] / net10 > 0.5 and S11["net"] / net11 < 2
FACTS["one_off_tests"].update({
    "2009": f"restructuring charges of €{-r9:,.0f}M (€0.12 a share in the Q4 2009 release) against profit after tax of €{S9['net']:,.0f}M: kept",
    "2010": f"the TomorrowNow litigation, €{-sum(t10):,.0f}M after tax, against profit after tax of €{S10['net']:,.0f}M: kept (reported profit is {S10['net'] / net10 * 100:.0f}% of the profit without "
            "it; the line is 50%). The Q4 2010 release gives the effect as €0.52 a share, never an EPS without it; the non-IFRS EPS also leaves out acquired intangibles' yearly amortization",
    "2011": f"the reduced TomorrowNow provision, a benefit of €{sum(t11):,.0f}M after tax, against profit after tax of €{S11['net']:,.0f}M: kept (reported profit is {S11['net'] / net11:.2f} times the "
            "profit without it; the line is twice)",
    "2012": f"no listed one-off in profit after tax of €{S12['net']:,.0f}M"})

G4 = [("Software", "Software revenue"), ("Support", "Support revenue"), ("Consulting", "Consulting revenue")]
G = {"SA25": [*G4, ("Training", "Training revenue")], "SA31": G4, "SA39": G4,
     "SA47": [("Software", "Software"), ("Cloud", "Cloud subscriptions and support"), ("Support", "Support"), ("Consulting", "Consulting")]}
CORE = {"SA25": "Our core business is selling licenses for software solutions and related services.",
        "SA31": "Our core business is selling licenses for software solutions and related services",
        "SA39": "Our core business is selling licenses for software solutions and related services",
        "SA47": "We derive our revenue from fees charged to our customers for licensing of our on-premise software products, solutions, and the use of our cloud subscription solutions."}
BUSINESS = {"SA25": "business software, support, consulting and training", "SA31": "business software, support and consulting", "SA39": "business software, support and consulting",
            "SA47": "business software, cloud subscriptions, support and consulting"}
DIVR = {"SA25": r"the Executive Board and the Supervisory Board of SAP AG intend to propose a dividend of € (0\.50) per share", "SA31": r"intend to propose a dividend of €(0\.60) per share",
        "SA39": r"This results in a dividend of €(0\.75) per share", "SA47": r"the Executive Board of SAP AG intends to propose a dividend of €(0\.85) per share"}
sentence("SA39", r"In addition, we propose to reward our shareholders with a special dividend of €0\.35 per share due to the 40th anniversary of SAP")
CLOUD = {     # the report's own words on cloud computing, read when the theme is live (taxonomy_eras.json: 2012-10-30)
    "SA39": {"risk": "New development models and new delivery and licensing models, such as software as a service (SaaS), platform as a service (PaaS), business process outsourcing (BPO), and cloud "
                     "computing, enable competitors to offer integrated packaged solutions that compete with ours.",
             "effect": "This increased competition could result in increased price pressure, cost increases, and loss of market share",
             "offering": "we have diversified from our large enterprise resource planning (ERP) offerings to new products and services, like on-device, cloud, and in-memory computing",
             "risk_short": "'cloud computing' among the models that 'enable competitors to offer integrated packaged solutions that compete with ours'",
             "offering_short": "'new products and services, like on-device, cloud, and in-memory computing'"},
    "SA47": {"risk": "The software industry continues to evolve rapidly and currently is undergoing a significant shift due to innovations in the areas of mobile, Big Data, cloud computing, and social media.",
             "effect": "This could result in increased price pressure, cost increases, and loss of market share",
             "offering": "We generate cloud subscription and support revenue when we provide software and the respective support for delivery in the cloud",
             "risk_short": "the industry 'currently is undergoing a significant shift due to innovations in the areas of mobile, Big Data, cloud computing, and social media'",
             "offering_short": "'cloud subscription and support revenue'"}}


def vintage(sid):
    fy = FY[sid]
    eps, printed, src, sales, shs = g["history"](fy)
    st, st0 = ST[sid][str(fy)], ST[sid][str(fy - 1)]
    lo = statement(sid)
    three = [(n, row(sid, lab, 0, lo, lo + 20)[0][-3:]) for n, lab in G[sid]]
    groups = [[n, round(v[0] / 1000, 3), pct(v[0], v[1])] for n, v in three]
    rest = [st["sales"] - sum(v[0] for _, v in three), st0["sales"] - sum(v[1] for _, v in three)]
    groups.append(["Other", round(rest[0] / 1000, 3), pct(*rest)])
    i_cf = line_index(sid, r"^Net cash flows from operating activities \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
    flow = lambda lab: row(sid, lab, 0, i_cf)[0][-3]
    cfo, capex = flow("Net cash flows from operating activities"), flow("Purchase of intangible assets and property, plant, and equipment")
    buy, cash = -flow("Purchase of treasury shares") + 0.0, flow("Cash and cash equivalents at the end of the period")
    assert cfo > 2000 and -700 < capex < 0 and 0 <= buy < 1100, (sid, cfo, capex, buy)
    div = float(sentence(sid, DIVR[sid]).group(1))
    quote(sid, CORE[sid])
    assert not re.search(r"\bcyclical", text(sid), re.I) and not re.search(r"\boff-?shore", text(sid), re.I), (sid, "read the wording first")
    per = lambda a, b: round(b / a * 100, 2)
    conv = sorted(y for y in src if SEL[src[y]]["conv"] == 4)
    us = sorted(y for y in src if src[y] not in F)
    ifrs = sorted(y for y in src if src[y] in F)
    assert us[-1] == "2005" and ifrs[0] == "2006", (sid, us, ifrs)
    norm_ = (f"diluted earnings per share, each year from the latest 20-F that prints it: IFRS from FY06 (no 20-F to date prints an earlier IFRS year), U.S. GAAP for FY{yy(us[0])}-FY05, from continuing operations "
             "from FY03" + (f"; FY{yy(conv[0])}-FY{yy(conv[-1])} were printed before the bonus shares of December 2006 and are divided by four" if len(conv) > 1 else
                            f"; FY{yy(conv[0])} was printed before the bonus shares of December 2006 and is divided by four" if conv else ""))
    t = DOCS[sid][2]
    note = f"the FY{yy(fy)} dividend proposed to the annual meeting ({t})" + (
        "; the special dividend of €0.35 proposed beside it for the company's 40th anniversary is not a rate" if sid == "SA39" else "")
    reads = {"CLOUD": {"doc": f"FY{fy} 20-F", **CLOUD[sid]}} if sid in CLOUD else {}
    for x in reads.get("CLOUD", {}).values():
        for q in ([x] if not re.search(r"'", x) else re.findall(r"'([^']+)'", x)):
            if not q.endswith("20-F"):
                quote(sid, q)
    return {"published": SOURCES[sid]["published"], "sources": sorted({*src.values(), sid}, key=lambda s: int(s[2:])), "company": "SAP AG", "exchange": "Xetra",
            "listed_symbol": "SAP", "fy_label": f"FY{yy(fy)}", "business_line": BUSINESS[sid], "eps_normalized": eps, "eps_sources": src,
            "eps_as_published": printed, "eps_basis": {y: "IFRS" if y in ifrs else "U.S. GAAP" for y in src}, "excluded_years": {}, "revenue_eur_b": sales,
            "revenue_label": f"total revenue as the latest 20-F prints it: IFRS from FY06, U.S. GAAP for FY{yy(us[0])}-FY05",
            "shares_m": shs, "margin_signal_name": "Operating margin change", "prev_fy_op_margin": per(st["sales"], st["op"]),
            "prev_fy_op_margin_note": f"FY{yy(fy)} IFRS operating profit €{st['op']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_pretax_margin": per(st["sales"], st["pretax"]),
            "prev_fy_pretax_margin_note": f"FY{yy(fy)} profit before tax €{st['pretax']:,.0f}M / total revenue €{st['sales']:,.0f}M ({t})",
            "prev_fy_sales_growth": pct(st["sales"], st0["sales"]), "prev_fy_software_pct": pct(st["software"], st0["software"]),
            "prev_fy_support_pct": pct(st["support"], st0["support"]), "tax_rate": round(-st["tax"] / st["pretax"], 4),
            "tax_note": f"FY{yy(fy)} income tax expense €{-st['tax']:,.0f}M / €{st['pretax']:,.0f}M ({t})", "fcf_label": f"FY{yy(fy)}", "fcf_b": round((cfo + capex) / 1000, 2),
            "fcf_note": f"net cash flows from operating activities €{cfo:,.0f}M less purchases of intangible assets and property, plant and equipment €{-capex:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": div, "dividend_note": note,
            "cash_return_text": f"SAP bought back shares for €{buy / 1000:.2f} billion in {fy}" if buy else f"SAP bought back no shares in {fy}", "groups": groups,
            "groups_basis": f"FY{yy(fy)} revenue by line ({t})", "kind": "DURABLE", "why": f"'{CORE[sid]}' (FY{fy} 20-F); the report does not call its business cyclical",
            "services_share": round(st["services"] / st["sales"] * 100, 1), "theme_reads": reads, "pe_window_start": None, "normalization": norm_, "accounts": "IFRS"}


FACTS["history_vintages"] += [vintage(s) for s in F]

# ══════════════════════════════════════════════════════════════════
# 2. The prints: U.S. GAAP for Q4 2009 (the basis the release leads with and of the report then in force), IFRS from Q1 2010
# ══════════════════════════════════════════════════════════════════
PR = {"SA24": (2009, 4, "January 27, 2010"), "SA26": (2010, 1, "April 28, 2010"), "SA27": (2010, 2, "July 27, 2010"), "SA28": (2010, 3, "October 27, 2010"), "SA30": (2010, 4, "Jan. 26, 2011"),
      "SA32": (2011, 1, "April 28, 2011"), "SA33": (2011, 2, "July 26, 2011"), "SA35": (2011, 3, "October 26, 2011"), "SA37": (2011, 4, "January 25, 2012"), "SA41": (2012, 1, "April 25, 2012"),
      "SA43": (2012, 2, "July 24, 2012"), "SA44": (2012, 3, "October 24, 2012"), "SA46": (2012, 4, "January 23, 2013"), "SA48": (2013, 1, "April 19, 2013"), "SA49": (2013, 2, "July 18, 2013"),
      "SA50": (2013, 3, "October 21, 2013")}


def released(sid, date, next_day=False):
    """The release's own dateline is its date; without evidence of its hour, one made on a weekly date counts from the next trading day."""
    m = re.search(rf"WALLDORF(?:, Germany)? [—–] {re.escape(date)} [—–] ", norm(text(sid)))
    assert m, (sid, date)
    quote(sid, m.group(0).strip())
    day = iso(date.replace("Jan.", "January"))
    assert 0 <= (accepted(DOCS[sid][0]).date() - dt.date.fromisoformat(day)).days <= 4, (sid, "the 6-K came later")
    if next_day:
        SOURCES[sid].update(published=NEXT_DAY(day), filed=f"released {day}, hour not stated: counts from the next trading day; the 6-K came later")
    else:
        SOURCES[sid].update(published=day, filed=f"released {day}, before the 6-K")
    return SOURCES[sid]["published"]


HOURS = {"SA24": r"press conference in Frankfurt today at 10:00 AM \(CET\)", "SA26": r"conference call today at 3:00 PM \(CET\)", "SA27": r"conference call today at 3:00 PM \(CET\)",
         "SA28": r"conference call today at 3:00 PM \(CET\)", "SA30": r"press conference in Frankfurt today at 10:00 AM \(CET\)", "SA32": r"conference call today at 3:00 PM \(CET\)",
         "SA33": r"conference call Wednesday, July 27th at 2:00 PM \(CET\)", "SA35": r"conference call Wednesday, October 26th at 2:00 PM \(CET\)",
         "SA37": r"press conference in Frankfurt today at 10:00 AM \(CET\)", "SA41": r"conference call for financial analysts and media on Wednesday, April 25th at 2:00 PM \(CEST\)",
         "SA43": r"conference call on Tuesday, July 24th at 1:00 PM \(CEST\)", "SA44": r"conference call for financial analysts and investors on Wednesday, October 24th at 2:00 PM \(CET\)",
         "SA46": r"press conference in Walldorf today at 10:00 AM \(CET\)", "SA48": r"conference call for financial analysts and media on Friday, April 19th at 2:00 PM \(CEST\)",
         "SA49": r"conference call for financial analysts and media on Thursday, July 18th at 2:00 PM \(CEST\)",
         "SA50": r"conference call for financial analysts and media on Monday, October 21st at 2:00 PM \(CEST\)"}
PUBLIC = "public by that day's Xetra close"
PRINTS = []
for sid, (fy, q, date) in PR.items():
    d = released(sid, date)
    hour = sentence(sid, HOURS[sid]).group(0)
    us = sid == "SA24"
    lines = text(sid).split("\n")
    # the consolidated income statements: the first software line with the quarter's expenses and at most three figures a row; the year's comes second
    starts = [i for i, l in enumerate(lines) if re.match(r"Software( revenue)? \|", l) and len(cells(l)) <= 3 and any(x.startswith("Research and development") for x in lines[i:i + 25])]
    lo = starts[0]
    head = " ".join(lines[lo - 4:lo])
    assert re.search(r"[Tt]hree months ended", head) and re.search(rf"\| {fy} \| {fy - 1} \| Change ?in %", head), (sid, head)

    def block(lo):
        get = lambda lab: row(sid, lab, 0, lo, lo + 45)[0][:2]
        r = {"software_m": get("Software( revenue)?"), "support_m": get("Support( revenue)?"), "ssrs_m": get("Software and software-related service revenue"),
             "services_m": get("Professional services and other service revenue"), "sales_m": get("Total revenue"), "op_m": get("Operating income" if us else "Operating profit"),
             "pretax_m": get("Income from continuing operations before income taxes" if us else "Profit before tax")}
        e = get(r"EPS from continuing operations — diluted in €" if us else r"Diluted earnings per share, in ?€ ?\*?|Earnings per share(,| –) diluted (\()?in €\)?\*?")
        if us:
            sh = row(sid, r"Weighted average number of shares in millions, treasury stock excluded", 0, lo, lo + 45)[0][0]
        else:
            l = next(x for x in lines[lo:lo + 50] if re.search(r"weighted average number of shares (was|were) ([\d,]+) million", x))
            quote(sid, l)
            sh = float(re.search(r"weighted average number of shares (?:was|were) ([\d,]+) million", l).group(1).replace(",", ""))
        assert 1180 < sh < 1200 and 0 < e[0] < 4, (sid, sh, e)
        return r, e, sh, get("Income taxes" if us else "Income tax expense")

    raw, eps, sh, _ = block(lo)
    # software and software-related service revenue at constant currencies: the last figure of the same quarter's reconciliation row
    l = next(x for x in lines[lo + 60:] if re.match(r"Software and software-related service revenue \|", x) and len(cells(x)) == 11 and cells(x)[0] == raw["ssrs_m"][0]
             and cells(x)[5] == raw["ssrs_m"][1])
    quote(sid, l)
    cc = cells(l)[-1]
    gr = lambda k: pct(*raw[k])
    om = [raw["op_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    pm = [raw["pretax_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    k = next(cells(x)[0] for x in lines[lo:] if re.match(r"Operating margin \(?in %\)? \|", x))
    assert abs(k - om[0]) < 0.06, (sid, k, om)
    nq, nfy = (q + 1, fy) if q < 4 else (1, fy + 1)
    cloud = ""
    if fy >= 2012:
        c = row(sid, "Cloud subscriptions and support", 0, lo, lo + 10)[0][:2]
        cloud = f"cloud subscriptions and support €{c[0]:,.0f}M against €{c[1]:,.0f}M, "
    pr = {"quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {d}",
          "release_time": f"hour of the release not stated; {PUBLIC + ': ' if sid == 'SA48' else ''}{hour}",
          "raw": raw, "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr("sales_m"), "software_pct": gr("software_m"), "support_pct": gr("support_m"),
          "services_pct": gr("services_m"), "ssrs_pct": gr("ssrs_m"), "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "pretax_margin": round(pm[0], 2),
          "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_basis": "diluted, continuing operations" if us else "diluted, IFRS", "shares_m": sh,
          "shares_basis": f"weighted average of the quarter, treasury stock excluded ({DOCS[sid][2]})", "ssrs_cc_pct": cc,
          "ssrs_note": f"software and software-related service revenue {cc:+g}% ({'non-GAAP' if us else 'non-IFRS'}, at constant currencies), as the release prints it ({gr('ssrs_m'):+.1f}% as reported)",
          "factors_note": f"software €{raw['software_m'][0]:,.0f}M against €{raw['software_m'][1]:,.0f}M, {cloud}support €{raw['support_m'][0]:,.0f}M against €{raw['support_m'][1]:,.0f}M, "
                          f"professional services €{raw['services_m'][0]:,.0f}M against €{raw['services_m'][1]:,.0f}M",
          "next_print": f"Q{nq} FY{yy(nfy)} print (the release gives no date)"}
    if q == 4:                                                         # the full year's actuals, until the 20-F
        y2 = starts[1]
        assert re.search(r"[Tt]welve months ended", " ".join(lines[y2 - 4:y2])), sid
        yr, ye, yn, yt = block(y2)
        t, a = DOCS[sid][2], "U.S. GAAP" if us else "IFRS"
        ys, yo, yp = yr["sales_m"], yr["op_m"], yr["pretax_m"]
        o_, p_ = ("operating income", "income from continuing operations before income taxes") if us else ("operating profit", "profit before tax")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{yy(fy)}", "eps_normalized": ye[0], "excluded": None,
                           "normalization_note": f"FY{yy(fy)} €{ye[0]:.2f} diluted, " + ("from continuing operations, U.S. GAAP" if us else "IFRS") + ", as the release prints it",
                           "revenue_eur_b": round(ys[0] / 1000, 3), "shares_m": round(yn, 3), "op_margin": round(yo[0] / ys[0] * 100, 2),
                           "op_margin_note": f"FY{yy(fy)} {a} {o_} €{yo[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "pretax_margin": round(yp[0] / ys[0] * 100, 2),
                           "pretax_margin_note": f"FY{yy(fy)} {p_} €{yp[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "sales_growth": pct(*ys), "software_pct": pct(*yr["software_m"]), "support_pct": pct(*yr["support_m"]), "tax_rate": round(-yt[0] / yp[0], 4),
                           "tax_note": f"FY{yy(fy)} income tax{'es' if us else ' expense'} €{-yt[0]:,.0f}M / €{yp[0]:,.0f}M"}
    PRINTS.append(pr)
FACTS["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 3. The outlooks for the year
# ══════════════════════════════════════════════════════════════════
released("SA23", "January 14, 2010")
released("SA29", "January 13, 2011")
released("SA34", "October 14, 2011", next_day=True)                    # Fridays without an hour: the week's model does not see them
released("SA36", "January 13, 2012", next_day=True)
released("SA40", "April 13, 2012")                                     # a Friday, with that day's call
released("SA42", "July 12, 2012")
released("SA45", "January 15, 2013")
CALL = sentence("SA40", r"will host a conference call for financial analysts and media today at 2:30 pm \(CET\)").group(0)
RNG, GUIDES = g["RNG"], g["GUIDES"]
n0 = len(GUIDES)
g["PRINTS"] += PRINTS                                                  # guide() names an outlook by its quarter


def guide(fy, sid, words, growth=None, margin=None, base=None, item=0.0, note=None, step=False, **more):
    """gen_sap.py's guide(); step: the margin is printed as a rise over the base, so the range is base plus rise."""
    if step:
        sentence(sid, margin)
    g["guide"](fy, sid, words, growth, margin, base, item, note)
    x = GUIDES[-1]
    if sid in ("SA34", "SA36"):
        x["doc"] = f"release of {SOURCES[sid]['filed'][9:19]}"                # its own dateline, not the day it counts from
    if step:
        x["margin"] = [round(base[0] + v, 1) for v in x["margin"]]
    x.update(more)


SSRS = r"software and software-? ?related service revenue (?:\(1\) )?(?:to increase in a range of |growth rate of around )"
B09 = (27.4, "the 2009 non-IFRS operating margin the outlook names", None)
R18 = "restructuring charges that the release puts at 1.8 points of margin"
guide(2009, "SA23", "The Company’s full-year Non-GAAP operating margin at constant currencies exceeded its previously published outlook range of 25.5 — 27.0%.",
      (r"Non-GAAP software and software-related service revenues: approximately €8\.20 billion \(2008: €8\.62 billion\), a decrease of around 5% \(around (5)% at constant currencies\)", -1, -1),
      r"Non-GAAP operating margin: approximately 27\.2% \(2008: 28\.2%\), or approximately (27\.5)% at constant currencies", (28.2, "the 2008 non-GAAP operating margin the release names", None), 1.8,
      note="preliminary figures for the year: software and software-related service revenue about -5% at constant currencies; the margin includes " + R18)
sentence("SA23", r"negatively impacted by €196 million \(1\.8 percentage points\) in restructuring charges")
S = {"SA24": "The Company expects its full-year 2010 Non-IFRS operating margin to be in a range of 30% — 31% at constant currencies (2009: 27.4%).",
     "SA26": "SAP is providing the following outlook for the full-year 2010, which is unchanged from the outlook issued on January 27, 2010",
     "SA27": "SAP’s business, excluding the contribution from Sybase, is expected to contribute 6 — 8 percentage points to this growth.",
     "SA28": "SAP is providing the following outlook for the full-year 2010, which is unchanged from the previous outlook."}
for sid, words in S.items():
    guide(2010, sid, words, (SSRS + rf"{RNG} at constant currencies \(2009: €8\.2 billion\)", 1, 1), rf"full-year 2010 [Nn]on-IFRS operating margin to be in a range of {RNG}", B09,
          note="non-IFRS software and software-related service revenue " + ("+4% to +8% at constant currencies" if sid in ("SA24", "SA26") else "+9% to +11% at constant currencies, Sybase included")
          + "; operating margin 30% to 31%")
    sentence(sid, r"\(2009: 27\.4%\)")
guide(2010, "SA29", "The Company’s full-year 2010 Non-IFRS operating margin at constant currencies at around 30.5% is in line with the Company’s previously published outlook range of 30 — 31%.",
      (SSRS + r"(13)% at constant currencies exceeds its previously published outlook range of 9% — 11%", 1, 1), r"operating margin at constant currencies at around (30\.5)% is in line", B09,
      note="preliminary figures for the year: non-IFRS software and software-related service revenue about +13% at constant currencies, Sybase included")
P11 = r"The Company expects full-year 2011 [Nn]on-IFRS operating profit to be in a range of €4\.45 billion [—–] €4\.65 billion at constant currencies"
M11 = r"operating margin increasing in a range of (0\.5) ?[—–] ?(1\.0) percentage points at constant currencies"
W11 = {"SA30": "The Company expects full-year 2011 Non-IFRS software and software-related service revenue to increase in a range of 10% — 14% at constant currencies (2010: €9.87 billion).",
       "SA32": "SAP is providing the following outlook for the full-year 2011, which is unchanged from its previous outlook reported on January 26, 2011",
       "SA33": "but the Company now expects to reach the high end of the range",
       "SA34": "the Company’s outlook for the full year 2011 remains unchanged from its previous guidance reported on July 26th (except for the IFRS effective tax rate)",
       "SA35": "the Company’s outlook for the full year 2011 remains unchanged from its previous guidance reported on July 26th, 2011 (except for the IFRS effective tax rate)"}
for sid, words in W11.items():
    b = 31.9 if sid == "SA30" else 32.0
    high = sid in ("SA33", "SA34", "SA35")
    guide(2011, sid, words, (SSRS + rf"{RNG} at constant currencies \(2010: €9\.87 billion\)", 1, 1), M11 + rf" \(2010: {str(b).replace('.', chr(92) + '.')}%\)",
          (b, "the 2010 non-IFRS operating margin the outlook names, without share-based pay and restructuring charges as the outlook is", None), step=True,
          note="non-IFRS software and software-related service revenue +10% to +14% at constant currencies" + (" (the high end expected: the range stands, as the words give no new figure)" if high else "")
          + "; the operating margin up 0.5 to 1.0 points")
sentence("SA30", P11)
guide(2011, "SA36", "Our latest operating profit guidance resulted in an expected non-IFRS operating margin increase in a range of 0.5 – 1.0 percentage points at constant currencies.",
      (r"Non-IFRS software and software-related service revenue was €11\.35 billion \(2010: €9\.87 billion\), an increase of 15% \((17)% at constant currencies\)", 1, 1),
      r"Non-IFRS operating margin was 33\.0% \(2010: 32\.0%\), or (33\.1)% at constant currencies", (32.0, "the 2010 non-IFRS operating margin the release names", None),
      note="preliminary figures for the year: non-IFRS software and software-related service revenue +17% at constant currencies")
P12 = r"The Company (?:continues to )?expects? full-year 2012 non-IFRS operating profit to be in a range of €5\.05 billion [—–] €5\.25 billion at constant currencies \(2011: €4\.71 billion\)"
LEVEL = "; the operating profit outlook is a level in euros, and no margin is given or derived"
W12 = {"SA37": "This includes a contribution of up to 2 percentage points from SuccessFactors’ business.", "SA40": "SAP reiterates the following outlook for the full-year 2012",
       "SA41": "SAP reiterates the following outlook for the full-year 2012", "SA43": "SAP reiterates the following outlook for the full-year 2012",
       "SA44": "the Company expects to reach the upper end of the 10.5% – 12.5% non-IFRS software and software-related service revenue growth range (at constant currencies)"}
for sid, words in W12.items():
    more = {"hour": f"{PUBLIC}: SAP '{CALL}'"} if sid == "SA40" else {}
    guide(2012, sid, words, (SSRS + rf"{RNG} at constant currencies \(2011: €11\.35 billion\)", 1, 1),
          note="non-IFRS software and software-related service revenue " + ("+10.5% to +12.5% at constant currencies, SuccessFactors and Ariba included; the upper end is words, so the range stands"
                                                                           if sid == "SA44" else "+10% to +12% at constant currencies, SuccessFactors included") + LEVEL, **more)
    sentence(sid, P12)
    if sid == "SA41":
        guide(2012, "SA42", "The company will report its full second quarter and first half 2012 results on July 24th.", note="preliminary results of one quarter: the April outlook for the year stands")
quote("SA44", "Assuming that the macroeconomic environment does not deteriorate")
guide(2012, "SA45", "At Constant Currencies, Full Year 2012 Non-IFRS Software and Software-Related Service Revenue Increased 13%",
      (r"Full Year 2012 Non-IFRS Software and Software-Related Service Revenue Increased (13)%", 1, 1), r"Non-IFRS operating margin was (31\.8)% at constant currencies, a decrease of 1\.2 percentage points",
      (33.0, "the 2011 non-IFRS operating margin the release names", r"Non-IFRS operating margin was 31\.9% \(2011: 33\.0%\)"),
      note="preliminary figures for the year: non-IFRS software and software-related service revenue +13% at constant currencies, SuccessFactors and Ariba included")
P13 = r"non-IFRS operating profit (?:outlook )?to be in a range of €5\.85 billion – €5\.95 billion at constant currencies \(2012: €5\.21 billion\)"
W13 = {"SA46": "The Company expects full-year 2013 non-IFRS software and software-related service revenue to increase in a range of 11% – 13% at constant currencies (2012: €13.25 billion).",
       "SA48": "SAP reiterates the outlook for the full year 2013, which remains unchanged from the outlook provided on January 23, 2013"}
for sid, words in W13.items():
    guide(2013, sid, words, (SSRS + rf"{RNG} at constant currencies \(2012: €13\.25 billion\)", 1, 1),
          note="non-IFRS software and software-related service revenue +11% to +13% at constant currencies" + LEVEL,
          **({"hour": f"{PUBLIC}: SAP '{sentence(sid, HOURS[sid]).group(0)}'"} if sid == "SA48" else {}))      # a Friday, with that day's call
    sentence(sid, P13)
END = "'at least 10%' is a one-sided bound and gives no range, and the 11% to 13% no longer stands"
guide(2013, "SA49", "SAP remains committed to be a double-digit growth company with at least 10% growth in non-IFRS software and software-related service revenue at constant currencies in full year 2013",
      note=END + LEVEL, growth_ends=True)
sentence("SA49", r"This replaces the previous growth outlook for non-IFRS software and software-related service revenue of 11% – 13% at constant currencies")
guide(2013, "SA50", "The Company expects full year 2013 non-IFRS software and software-related service revenue to increase by at least 10% at constant currencies (2012: €13.25 billion).",
      note="'at least 10%' is a one-sided bound and gives no range" + LEVEL, growth_ends=True)
for sid in ("SA49", "SA50"):
    sentence(sid, P13)
FACTS["guides"] += GUIDES[n0:]

# ══════════════════════════════════════════════════════════════════
# 4. Dividends the Executive Board announced before the 20-F of the year, and the price basis
# ══════════════════════════════════════════════════════════════════
released("SA38", "February 23, 2012")
sentence("SA30", r"SAP Executive Board Will Recommend to the SAP Supervisory Board to Increase the 2010 Dividend by 20% from €0\.50 to €0\.60 Per Share")
sentence("SA38", r"to increase the dividend by 83% from €0\.60 to €1\.10 per share for the fiscal year 2011\. This includes a special dividend of €0\.35 per share")
FACTS["dividends"] += [
    {"published": SOURCES["SA30"]["published"], "source": "SA30", "fy": 2010, "annual": 0.60, "note": "the FY10 dividend the Executive Board will recommend (Q4 2010 release)"},
    {"published": SOURCES["SA38"]["published"], "source": "SA38", "fy": 2011, "annual": 0.75,
     "note": "the FY11 dividend the Executive Board will recommend, €1.10 less the special dividend of €0.35 for the company's 40th anniversary, which is not a rate (release of 2012-02-23)"}]
PB = FACTS["price_basis"]
i47 = line_index("SA47", r"^Annual Highs and Lows")
for y in range(2009, 2013):
    l = next(x for x in text("SA47").split("\n")[i47:i47 + 8] if x.startswith(f"{y} |"))
    quote("SA47", l)
    v = cells(l)[:2]
    c = [x for d_, x in FIXED.items() if d_[:4] == str(y)]
    for a, b in zip((max(c), min(c)), v):
        assert abs(a - b) <= 0.0061, (y, a, b, "the SAP.DE closes do not follow the ordinary share")
    PB["yearly_close_high_low"][str(y)] = {"high": v[0], "low": v[1], "printed": v, "tolerance": 0.0, "source": next(s for s, f_ in F.items() if f_ == y)}
for sid in F:                                                          # each report prints its own year first
    l = next(x for x in text(sid).split("\n") if x.startswith(f"{F[sid]} | ") and cells(x)[:2] == PB["yearly_close_high_low"][str(F[sid])]["printed"])
    quote(sid, l)
    m = sentence(sid, r"On (March \d+, 20\d\d), the closing sales price per ordinary share on the Frankfurt Stock Exchange \(Xetra Trading System\) was € ?([\d.]+\d)")
    d_, v = iso(m.group(1)), float(m.group(2))
    if abs(FIXED[d_] - v) > 0.0061:
        print("note:", d_, "printed", v, "series", round(FIXED[d_], 4))
        continue
    PB["single_closes"][d_] = {"close": v, "source": sid}

for sid in ADD:
    SOURCES[sid]["supports"] = ("selected financial data, income statement, cash flow statement, share prices" if sid in F else "income statement of the quarter, outlook" if sid in PR else
                                {"SA23": "preliminary figures for 2009", "SA29": "preliminary figures for 2010", "SA34": "preliminary results of the third quarter of 2011, outlook",
                                 "SA36": "preliminary figures for 2011", "SA38": "the dividend the Executive Board recommends for 2011", "SA40": "preliminary results of the first quarter of 2012, outlook",
                                 "SA42": "preliminary results of the second quarter of 2012", "SA45": "preliminary figures for 2012"}[sid])
FACTS = {"_doc_2008_2009": FACTS.pop("_doc_2008_2009"), "_doc_2010_2013": "2010-2013 appended by retro/generators/sap/gen_sap_2010.py from the 20-F and 6-K filings of those years; the "
         "2008-2009 facts are unchanged (asserted by hash).", **FACTS}
BASE = json.loads(g["out"])
for k, v in BASE.items():                                              # append only
    if isinstance(v, list):
        assert FACTS[k][:len(v)] == v, k
    elif isinstance(v, dict):
        assert all(FACTS[k][a] == b for a, b in v.items() if k != "price_basis"), k
    else:
        assert FACTS[k] == v, k
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_sap.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"{OUT}: {len(SOURCES)} sources, {len(FACTS['history_vintages'])} vintages, {len(FACTS['prints'])} prints, {len(FACTS['guides'])} outlooks, "
          f"{sum(map(len, g['CHECKLIST'].values()))} quoted lines")
