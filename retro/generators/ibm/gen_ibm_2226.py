#!/usr/bin/env python3
"""Extend retro/facts/IBM.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_ibm.py and its later batches (whose row readers it imports): each raw figure is read from its own
labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are read. The
converted tables carry empty zero-width cells ('| ​'): rows are matched on the line without them and recorded as printed. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py fetch 51143 <dir> --from 2022-01-01 --to 2026-11-27 --forms 8-K 10-K 10-K/A 8-K/A 10-Q

    python3 -I retro/generators/ibm/gen_ibm_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/IBM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ibm_2226.json

--facts-in is the 2008-2021 sheet gen_ibm_1821.py writes (default: retro/facts/IBM.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "IBM 2022-2026".
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "retro"))
import gen_ibm as G  # noqa: E402  (the row readers and the checklist)
import retro_tool  # noqa: E402

_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
A = _ap.parse_args()
R = os.path.abspath(A.filings)
ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-11-27"
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("IBM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "IBM.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
g1, mg = G.g1, (lambda x, r: round(x / r * 100 + 0.0, 2))
usd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
ZW = "​"


def clean(ln):
    """A row without the converter's empty zero-width cells (for matching and reading; the row is recorded as printed)."""
    return re.sub(r"\s*\|\s*" + ZW + r"(?=\s*\||\s*$)", "", ln).replace(ZW, "").strip()


class F(G.Filing):
    def __init__(self, acc, pattern="*.rows.txt", drop_xml=True):
        super().__init__(R, acc, pattern)
        if drop_xml:
            self.files = [x for x in self.files if "/XML__" not in x]
            self.text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in self.files)
            self.lines = self.text.split("\n")
        self.clines = [clean(x) for x in self.lines]

    def crow(self, regex, start=0, nth=0, stop=None):
        """The nth row at or after line `start` whose cleaned text matches; returns (raw row, cleaned row, numbers)."""
        hits = [i for i in range(start, stop or len(self.lines)) if re.match(regex, self.clines[i])]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        i = hits[nth]
        G.record(self.files, self.lines[i])
        return self.lines[i], self.clines[i], G.nums(self.clines[i])

    def cindex(self, regex, start=0):
        for i in range(start, len(self.clines)):
            if re.match(regex, self.clines[i]):
                return i
        raise AssertionError((self.acc, "marker not found", regex))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when, f"{t:%Y-%m-%d %H:%M}"


sources = {}
sid = {}


def add_source(key, acc, title, supports):
    n = f"IB{len(old['sources']) + len(sources) + 1}"
    day, when, _ = pub(acc)
    sources[n] = {"published": day, "filed": when, "title": title, "url": G.acc_url(acc), "supports": supports}
    sid[key] = n
    return n


# ── the 10-Ks (Exhibit 13, the annual report; Items 1 and 1A in the 10-K document). Item 6 is reserved in every one, so each vintage
# takes three years from its statement of earnings (the FY2020 vintage's rule) ──
TENK = {2021: "0001558370-22-001584", 2022: "0001558370-23-002376", 2023: "0000051143-24-000012", 2024: "0000051143-25-000015",
        2025: "0000051143-26-000010"}
K = {fy: F(acc, "EX-13__*.rows.txt") for fy, acc in TENK.items()}
W = {fy: F(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"IBM FY{fy} 10-K (Exhibit 13, the annual report; Items 1 and 1A)",
               "history vintage: the statement of earnings (three years; Item 6 reserved), the segment revenue table, the statement of "
               "cash flows, the one-time items; the 'why', the competitors, the cloud words and the live themes' words")


def statement(fy):
    """The 10-K's consolidated income statement: {line: (row, [fy, fy-1, fy-2])}."""
    f = K[fy]
    i0 = max(i for i, c in enumerate(f.clines) if re.fullmatch(r"(\d+ \| )?(\d+)?Consolidated Income Statement(International Business "
                                                                 r"Machines Corporation and Subsidiary Companies)?", c))
    ih = f.cindex(rf"^For the year ended December 31: \| Notes \| {fy} \| {fy - 1} \|( \* \|)? {fy - 2}", i0)
    assert ih - i0 < 10, fy
    G.record(f.files, f.lines[ih])
    out = {}
    for k, rx in {"rev": r"^Total revenue \|", "gp": r"^Gross profit \|",
                  "pti": r"^Income from continuing operations before income taxes \|",
                  "tax": r"^Provision for/\(benefit from\) income taxes( \(\d\))? \|", "inc": r"^Income from continuing operations \|",
                  "eps": r"^Continuing operations \|", "shares": r"^Assuming dilution \| [\d,]{11,}"}.items():
        ln, _, v = f.crow(rx, ih)
        assert len(v) == 3, (fy, k, ln)
        out[k] = (ln, v if k != "shares" else [x / 1e6 for x in v])
    return out


ST = {fy: statement(fy) for fy in TENK}
for fy in list(TENK)[1:]:                         # each year as the earlier 10-K reports it, where they overlap (no restatement)
    for j in (1, 2):
        for k in ("rev", "eps", "pti", "inc"):
            assert ST[fy][k][1][j] == ST[fy - 1][k][1][j - 1], (fy, k, j, ST[fy][k][1][j], ST[fy - 1][k][1][j - 1])
old_v = old["history_vintages"][-1]
assert old_v["fy_label"] == "FY20"
# the FY2021 10-K restates 2019-2020 from continuing operations (Kyndryl discontinued); 2018 and before keep the FY2020 vintage's (a seam)
assert (ST[2021]["eps"][1][1], ST[2021]["eps"][1][2]) == (4.38, 8.00) and old_v["eps_normalized"]["2020"] == 6.13


def cash(fy):
    f = K[fy]
    i0 = min(i for i, c in enumerate(f.clines) if re.match(r"^(\d+ \| )?(\d+)?Consolidated Statement of Cash Flows", c))
    ol, _, ov = f.crow(r"^Net cash provided by operating activities \| [\d,]+ \|", i0)
    pl, _, pv = f.crow(r"^Payments for property, plant and equipment \|", i0)
    sl, _, sv = f.crow(r"^Investment in software \|", i0)
    rep = [c for c in f.clines[i0:i0 + 80] if re.match(r"^Common stock repurchases \|", c)]
    bv = G.nums(re.sub(r"\| —(?= \||$)", "| 0", rep[0])) if rep else [0, 0, 0]
    return ol, ov, pl, pv, sl, sv, bv


SEGS = ["Software", "Consulting", "Infrastructure", "Financing"]


def groups(fy):
    """Segment revenues from the 10-K's segment revenue table (the first 'Segment | year | year-1 | change' row of each)."""
    f = K[fy]
    out, rws = [], []
    for nm in SEGS:
        hits = [i for i, c in enumerate(f.clines) if re.match(rf"^{nm} \| \$?[\d,]{{3,}} \| \$?[\d,]{{3,}} \|( \* \|)? \(?[\d.]+\)?%", c)]
        assert hits, (fy, nm)
        i = hits[0]
        v = G.nums(f.clines[i])
        G.record(f.files, f.lines[i])
        out.append([nm, round(v[0] / 1000, 3), g1(v[1], v[0])])
        rws.append(f.lines[i])
    tot = sum(x[1] for x in out)
    assert 0.97 < tot / (ST[fy]["rev"][1][0] / 1000) < 1.01, (fy, tot, "the segment revenues are not the revenue table")
    return out, rws


# ── the one-off check (the AAPL FY2002 test and its mirror) on the items the filings list as one-time, after tax, against income from
# continuing operations, each year from the latest filing that reports it ──
ONE = {}
ONE[2020] = K[2021].quote("Includes a $1.5 billion pre-tax charge for structural actions in the fourth quarter resulting in an impact to "
                          "diluted earnings per share from continuing operations of ($1.33).")
ONE[2022] = K[2022].quote("Includes a one-time, non-cash, pre-tax pension settlement charge of $5.9 billion ($4.4 billion net of tax) "
                          "resulting in an impact of ($4.84) to diluted earnings per share from continuing operations")
ONE[2024] = K[2024].quote("The company recognized a one-time, non-cash, pre-tax pension settlement charge of $2.7 billion ($2.0 billion "
                          "net of tax) in the third quarter of 2024")
ONE["2024w"] = K[2023].quote("We recognized a pre-tax gain on the sale of The Weather Company assets of approximately $240 million at "
                             "closing.")
ONE["2024n"] = K[2025].quote("2024 includes the impact of pension settlement charges of $3.1 billion.")
ONE[2025] = K[2025].quote("The 2025 tax benefit was primarily driven by the resolution of certain tax audit matters.")
INC = {fy - j: ST[fy]["inc"][1][j] for fy in TENK for j in range(3)}
assert INC[2022] == 1783 and 4400 > INC[2022]              # 2022: the settlement's $4,400M after tax exceeds $1,783M: distorted
assert 2400 < INC[2024] / 2 and INC[2020] > 0 and 4.38 / (4.38 + 1.33) > 0.5
LISTED = {2019: "no item listed as one-time in the FY2021 10-K (from continuing operations)",
          2020: f"the $1.5 billion pre-tax charge for structural actions, $1.33 a share, against $4.38 (77% of the $5.71 without it): "
                f"'{ONE[2020]}'",
          2021: "no item listed as one-time",
          2023: "no item listed as one-time",
          2024: (f"the U.S. and non-U.S. pension settlement charges, $3.1 billion pre-tax ($2.4 billion net of tax, the Q4 2024 "
                 f"release), against ${INC[2024]:,.0f}M of income from continuing operations, the gain on The Weather Company assets "
                 f"(about $240 million pre-tax) on the other side: '{ONE[2024]}'"),
          2025: (f"a tax benefit 'primarily driven by the resolution of certain tax audit matters' (no amount stated as one-time; the "
                 f"operating tax rate of 13.5 percent against the GAAP (2.3) percent puts it near $1.7 billion), under half of the "
                 f"${INC[2025]:,.0f}M of income from continuing operations")}
EXCL22 = ("FY2022 ($1.95 from continuing operations) is excluded as a distorted year: its one-time, non-cash pension settlement charge, "
          "$5.9 billion pre-tax and $4.4 billion net of tax ($4.84 a share), exceeds its $1,783M of income from continuing operations "
          "(the AAPL FY2002 test); no filing prints the year's EPS excluding only it (the operating EPS also removes the recurring "
          "amortization and retirement-related costs), so the year leaves the EPS history and its own days leave the P/E window "
          "('ex-FY22'; the NKE FY2018 and AMGN FY2017 rule)")


def one_off_note(vfy):
    return ("the items each year's filings list as one-time, after tax, against income from continuing operations: "
            + "; ".join(f"{y} {LISTED[y]}" for y in sorted(LISTED) if vfy - 2 <= y <= vfy or (y < vfy - 2 and y >= 2019))
            + (f". {EXCL22}" if vfy >= 2022 else ". No year meets the AAPL FY2002 test or its mirror"))


# ── the vintages' words: the 'why' (no 10-K calls a business cyclical), the competitors (OFFSHORE), the cloud, GENAI (live 2022-11-30)
# and the out-of-scope themes (ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, CRYPTO, GLP1 from 2023-08-08) on each 10-K's own words ──
model = {fy: ("Our hybrid cloud platform and AI technology support clients’ digital transformations and helps them reimagine critical "
              "workflows, at scale, and modernize applications to increase agility, drive innovation and create operational "
              "efficiencies.") for fy in TENK}
risk = {fy: ("Downturn in Economic Environment and Client Spending Budgets Could Impact the Company’s Business: If overall demand for "
             "IBM’s products and solutions decreases, whether due to general economic conditions, or a shift in client buying patterns, "
             "the company’s revenue and profit could be impacted.") for fy in TENK}
risk[2021] = ("Downturn in Economic Environment and Client Spending Budgets Could Impact the Company’s Business: If overall demand for "
              "IBM’s products and solutions decreases, whether due to general economic conditions, including those associated with the "
              "COVID-19 pandemic, or a shift in client buying patterns, the company’s revenue and profit could be impacted.")
competitors = {
    2021: "We compete with broad-based competitors including: Accenture, Capgemini, India-based service providers, management consulting "
          "firms, the consulting practices of public accounting firms, and many companies that primarily focus on local markets or "
          "niche service areas.",
    2022: "Our broad-based competitors include: Accenture, Capgemini, India-based service providers, management consulting firms, the "
          "consulting practices of public accounting firms, engineering service providers, and many companies that primarily focus on "
          "local markets or niche service areas.",
    2025: "Our competitors include global firms such as Accenture, Capgemini, India-based service providers, management consulting "
          "firms, the consulting practices of public accounting firms, engineering service providers, and niche specialists."}
competitors[2023] = competitors[2024] = competitors[2022]
own = {2021: "We differentiate from other providers, as our breadth and depth of expertise enables us to take different technologies "
             "and bring them together to solve the most pressing business issues of our clients.",
       2025: "Our competitive position is supported by industry expertise; hybrid cloud, data, and AI capabilities; and the use of IBM "
             "technology and ecosystem partners to deliver solutions aligned to clients’ strategic priorities."}
for fy in (2022, 2023, 2024):
    own[fy] = ("We differentiate from other providers by bringing together incumbency with enterprises, deep expertise in technology, "
               "industries and business processes, a broad go-to-market reach including an ecosystem of partners and alliances, and a "
               "strong focus on innovation.")
own_factor = {fy: "Consulting's breadth and depth of expertise across technologies among IBM's own advantages" for fy in TENK}
own_factor[2025] = "Consulting's industry expertise and hybrid cloud, data and AI capabilities among IBM's own advantages"
rival_factor = {fy: "India-based service providers named among Consulting's competitors" for fy in TENK}
delivery = {fy: "Additionally, emerging business and delivery models may unfavorably impact demand and profitability for our other "
                "products or services." for fy in TENK}
alt = {2021: "Further, as-a-Service providers, such as Amazon, Google and Microsoft are leveraging innovation in technology and service "
             "delivery to compete with traditional providers and to offer new routes to market for server and storage systems."}
alt[2022] = ("Further, cloud service providers are leveraging innovation in technology and service delivery to compete with "
             "traditional providers and to offer new routes to market for server and storage systems.")
alt[2023] = alt[2024] = alt[2025] = ("Further, cloud service providers are leveraging innovation in technology and service delivery to compete with traditional "
             "providers and to offer additional routes to market for server and storage systems.")
sw_comp = {2021: "The principal competitors in this segment include Alphabet Inc. (Google), Amazon.com, Inc. (Amazon), BMC, Broadcom, "
                 "Cisco Systems, Inc. (Cisco), Informatica, Microsoft Corporation (Microsoft), Oracle Corporation (Oracle), Palo Alto "
                 "Networks, Salesforce, SAP, Splunk and VMware.",
           2022: "The principal competitors in this segment include: Alphabet (Google), Amazon, BMC, Broadcom, Cisco Systems, Informatica, "
                 "Microsoft, Oracle, Palo Alto Networks, Salesforce, SAP, Splunk and VMware.",
           2023: "The principal competitors in this segment include: Alphabet (Google), Amazon, BMC, Broadcom, Informatica, Microsoft, "
                 "Oracle, Palo Alto Networks, Salesforce, SAP and Splunk.",
           2024: "The principal competitors in this segment include: Alphabet (Google), Amazon, BMC, Broadcom, Informatica, Microsoft, "
                 "Oracle, Salesforce, SAP and Splunk.",
           2025: "The principal competitors in this segment include: Alphabet (Google), Amazon, BMC, Broadcom, Microsoft, Oracle, "
                 "Salesforce, SAP and Splunk, a CISCO Company."}
climate = {fy: ("We do not expect climate change or compliance with environmental laws and regulations focused on climate change to have "
                "a disproportionate effect on the company or its financial position, results of operations and competitive position.")
           for fy in (2021, 2022, 2023, 2024)}
climate[2023] = ("expect climate change or compliance with environmental laws and regulations focused on climate change to have a "
                 "disproportionate effect on the company or its financial position, results of operations and competitive position.")
climate[2025] = ("We do not expect climate change or compliance with environmental laws and regulations focused on climate change or "
                 "environmental protection to have a disproportionate effect on the company or its financial position, results of "
                 "operations and competitive position.")
crypto_w = {fy: "the loss of access to critical data or systems through ransomware, crypto mining, destructive attacks or other means"
            for fy in TENK}
ai_own = {2021: "IBM has been moving into areas, including those that incorporate or utilize hybrid cloud, artificial intelligence, "
                "quantum and other disruptive technologies, in which it can differentiate itself through responsible innovation, by "
                "leveraging its investments in R&D and attracting a successful developer ecosystem.",
          2022: "IBM has moved into areas, including those that incorporate or utilize hybrid cloud, artificial intelligence, quantum "
                "and other disruptive technologies, in which it can differentiate itself through responsible innovation, by leveraging "
                "its investments in R&D and attracting a successful developer ecosystem.",
          2023: "IBM has moved into areas, including those that incorporate or utilize hybrid cloud, AI (including generative AI), "
                "quantum and other disruptive technologies, in which it can differentiate itself through responsible innovation, by "
                "leveraging its investments in R&D and attracting a successful developer ecosystem.",
          2024: "IBM has moved into areas, including those that incorporate or utilize hybrid cloud, AI and generative AI, quantum and "
                "other disruptive technologies, in which it can differentiate itself through responsible innovation, by leveraging its "
                "investments in R&D and attracting a successful developer ecosystem.",
          2025: "IBM has moved into areas, including those that incorporate or utilize hybrid cloud, AI, quantum and other disruptive "
                "technologies, in which it can differentiate itself through responsible innovation, by leveraging its investments in "
                "R&D and attracting a successful developer ecosystem."}
ai_risk = {2024: "As stated more comprehensively and in context of several risk factors throughout this Item 1A., this increasing mix "
                 "and application of AI-based technologies may impact IBM’s ongoing efforts to maintain and increase its market share "
                 "and its profit margins or harm IBM’s reputation if the company does not continue to be recognized as an AI leader with "
                 "strong governance processes.",
           2025: "As stated more comprehensively and in context of several risk factors throughout this Item 1A., if the company does not "
                 "continue to be recognized as an AI leader with strong governance processes or if our AI technologies do not work as "
                 "intended or produce unexpected outcomes, IBM’s ongoing efforts to maintain and increase its market share and its "
                 "profit margins, its reputation, and its competitiveness could be harmed."}
COUNTS = {"generative": {2021: 0, 2022: 0, 2023: 1, 2024: 6, 2025: 0}}
theme_words, genai = {}, {}
for fy in TENK:
    w = W[fy]
    lo = w.text.lower()
    assert "cyclical" not in lo, (fy, "a 10-K that calls a business cyclical")
    for s in [model[fy], risk[fy], competitors[fy], own[fy], delivery[fy], alt[fy], sw_comp[fy], climate[fy], crypto_w[fy], ai_own[fy]] + \
            ([ai_risk[fy]] if fy in ai_risk else []):
        w.quote(s)
    for word in ("offshore", "off-shore", "e-commerce", "ecommerce", "streaming", "fossil", "oil and gas", "greenhouse",
                 "electric vehicle", "bitcoin", "digital currenc", "cryptocurrenc", "glp-1", "obesity", "replaced by ai"):
        assert word not in lo, (fy, word)
    assert lo.count("crypto") == 1 and lo.count("generative") == COUNTS["generative"][fy], fy
    theme_words[fy] = {
        "ECOMMERCE": f"the FY{fy} 10-K never uses the word e-commerce, and IBM sells no goods through physical retail, malls, grocery "
                     "or distribution",
        "STREAMING": f"the FY{fy} 10-K never uses the word streaming, and IBM owns no linear TV network or pay-TV bundle",
        "ENERGY_TRANSITION": (f"the FY{fy} 10-K names no greenhouse gas limit, fossil fuel or oil and gas; its climate risk factor is a "
                              f"cost to IBM's own operations: '{climate[fy]}'; IBM holds no oil, gas or coal reserves and no refining"),
        "EV": f"the FY{fy} 10-K never names electric vehicles, and IBM makes no ICE powertrains or auto parts and sells no fuel",
        "CRYPTO": (f"the FY{fy} 10-K names no digital currency or cryptocurrency (its one 'crypto' is a means of attack on IBM's "
                   f"systems: '{crypto_w[fy]}'); IBM runs no payments network, bank, exchange or remittance business"),
        "GLP1": (f"the FY{fy} 10-K never names GLP-1 drugs or obesity, and IBM sells no snacks, beverages or sleep-apnea, diabetes or "
                 "cardio devices")}
    genai[fy] = {"doc": f"FY{fy} 10-K", "offering": ai_own[fy],
                 "risk_words": ai_risk.get(fy),
                 "absent": (f"the FY{fy} 10-K names AI only as IBM's own offering and strategy ('{ai_own[fy]}')"
                            + (f" and as a risk to IBM's standing as an AI leader ('{ai_risk[fy]}')" if fy in ai_risk else "")
                            + ", never as a substitute that reduces demand for IBM's software or services")}

# ── history vintages: each year from the latest filing by the vintage's 10-K that reports it, the ten fiscal years to the latest one;
# the years before the 10-K's three come from the latest earlier vintage ──
prev = copy.deepcopy(old["history_vintages"][-1])
vintages = []
for fy in TENK:
    src = sid[("10-K", fy)]
    st = ST[fy]
    yrs = {fy - j: (st["eps"][1][j], st["rev"][1][j]) for j in range(3)}
    eps, rev, esrc, sh, ssrc = {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        k = str(y)
        if y in yrs:
            eps[k], rev[k], esrc[k] = yrs[y][0], round(yrs[y][1] / 1000, 3), src
        else:
            eps[k], rev[k], esrc[k] = prev["eps_gaap"][k], prev["revenue_usd_b"][k], prev["eps_sources"][k]
        if fy - y <= 2:
            sh[k], ssrc[k] = round(st["shares"][1][fy - y], 3), src
        else:
            sh[k], ssrc[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
    excluded = {"2022": EXCL22} if fy >= 2022 else {}
    norm = {k: v for k, v in eps.items() if k not in excluded}
    rv, gv, ptv, tv = st["rev"][1], st["gp"][1], st["pti"][1], st["tax"][1]
    ol, ov, pl, pv, sl, sv, bv = cash(fy)
    gr, grows = groups(fy)
    spans = []
    allsrc = {**old["sources"], **sources}
    for y in sorted(esrc):
        t = allsrc[esrc[y]]["title"].split(" (")[0].replace("IBM ", "the ")
        if spans and spans[-1][2] == t:
            spans[-1][1] = y
        else:
            spans.append([y, y, t])
    seam = ("; 2019-2021 from continuing operations as the FY2021 10-K restates them (Kyndryl discontinued from the 2021-11-03 "
            "separation), 2018 and before with Kyndryl as first reported, a seam as published; 2010-2014 from continuing operations as the "
            "FY2014 10-K restates them (the Microelectronics business discontinued), the years before with it; each 10-K reserves Item 6, "
            "so the three years of its statement of earnings, the rest carried")
    v = {
        "published": sources[src]["published"], "sources": [src], "company": "International Business Machines Corporation",
        "exchange": "NYSE", "symbol": "IBM",
        "business_line": "software (Red Hat included), consulting, infrastructure and financing",
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": norm, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": excluded, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": dict(esrc), "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": round(ptv[0] / rv[0] * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes "
                                  f"${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M (FY{fy} 10-K), the pre-tax margin",
        "pretax_margins": {str(fy - j): round(ptv[j] / rv[j] * 100, 2) for j in range(3)},
        "check_pretax_margin": round(ptv[0] / rv[0] * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M",
        "tax_rate": round(tv[0] / ptv[0], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tv[0]:,.0f}M / pre-tax income ${ptv[0]:,.0f}M",
        "prev_fy_sales_growth": g1(rv[1], rv[0]), "gross_margin": round(gv[0] / rv[0] * 100, 2),
        "normalization": "GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                         + "; ".join(f"{a}-{b} {t}" if a != b else f"{a} {t}" for a, b, t in spans)
                         + seam + "); " + one_off_note(fy),
        "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it)",
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE",
        "kind_text": "An IT services, software and systems company",
        "why": (f"'{model[fy]}' '{risk[fy]}' (the FY{fy} 10-K); no 10-K of FY2009-FY{fy} calls a business cyclical, so the kind is "
                "DURABLE (label only; the HON and UPS rule)"),
        "offshore": {"competitors": competitors[fy], "own_delivery": own[fy], "own_factor": own_factor[fy],
                     "rival_factor": rival_factor[fy], "doc": f"FY{fy} 10-K"},
        "cloud": {"risk_quote": delivery[fy], "competitor_quote": f"{sw_comp[fy]}' '{alt[fy]}", "offering": model[fy],
                  "competitor_name": "Amazon", "competitor_role": "Software segment competitors",
                  "doc": f"FY{fy} 10-K"},
        "genai": genai[fy],
        "theme_words": theme_words[fy],
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the 10-K's segment table)", "group_rows": grows,
        "fcf_b": round((ov[0] + pv[0] + sv[0]) / 1000, 2), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less payments for property, plant and equipment "
                    f"${-pv[0]:,.0f}M and investment in software ${-sv[0]:,.0f}M (the statement of cash flows)",
        "cash_return_text": (f"common stock repurchases ${-bv[0]:,.0f}M in {fy} (the statement of cash flows)" if bv[0] else
                             f"no common stock repurchases in {fy} (the statement of cash flows: repurchases for tax withholdings only)"),
        "rows": {"revenue": st["rev"][0], "gross_profit": st["gp"][0], "pretax": st["pti"][0], "tax": st["tax"][0], "cfo": ol,
                 "capex": pl, "software": sl, "shares": st["shares"][0], "eps": [st["eps"][0]], "income": st["inc"][0]},
    }
    vintages.append(v)
    prev = v

# ── the quarterly releases (8-K Item 2.02, the release with its comparative financial results); revenue growth at constant currency
# as the release's highlights state it. From Q4 2021 the segments are Software, Consulting, Infrastructure and Financing: the Software
# signal is read on the Software segment by its own label, Global Services is n/r (no Global Technology Services or Global Business
# Services row) ──
CUR = "currency"
REL = [("Q4 2021", 2021, 4, "0001558370-22-000384", 6.5, 8.6, CUR,
        "Revenue of $16.7 billion, up 6.5 percent, up 8.6 percent at constant currency (including about 3.5 points from incremental "
        "external sales to Kyndryl)"),
       ("Q1 2022", 2022, 1, "0001558370-22-005584", 8, 11, CUR,
        "Revenue of $14.2 billion, up 8 percent, up 11 percent at constant currency (over 5 points from incremental sales to Kyndryl)"),
       ("Q2 2022", 2022, 2, "0001558370-22-010793", 9, 16, CUR,
        "Revenue of $15.5 billion, up 9 percent, up 16 percent at constant currency (about 5 points from sales to Kyndryl)"),
       ("Q3 2022", 2022, 3, "0001558370-22-015079", 6, 15, CUR,
        "Revenue of $14.1 billion, up 6 percent, up 15 percent at constant currency (about 5 points from sales to Kyndryl)"),
       ("Q4 2022", 2022, 4, "0001558370-23-000529", 0, 6, CUR, "Revenue of $16.7 billion, flat, up 6 percent at constant currency"),
       ("Q1 2023", 2023, 1, "0001558370-23-006218", 0.4, 4.4, CUR, "Revenue of $14.3 billion, up 0.4 percent, up 4.4 percent at constant currency"),
       ("Q2 2023", 2023, 2, "0000051143-23-000010", -0.4, 0.4, CUR, "Revenue of $15.5 billion, down 0.4 percent, up 0.4 percent at constant currency"),
       ("Q3 2023", 2023, 3, "0000051143-23-000026", 4.6, 3.5, CUR, "Revenue of $14.8 billion, up 4.6 percent, up 3.5 percent at constant currency"),
       ("Q4 2023", 2023, 4, "0000051143-24-000004", 4, 3, CUR, "Revenue of $17.4 billion, up 4 percent, up 3 percent at constant currency"),
       ("Q1 2024", 2024, 1, "0000051143-24-000018", 1, 3, CUR, "Revenue of $14.5 billion, up 1 percent, up 3 percent at constant currency"),
       ("Q2 2024", 2024, 2, "0000051143-24-000033", 2, 4, CUR, "Revenue of $15.8 billion, up 2 percent, up 4 percent at constant currency"),
       ("Q3 2024", 2024, 3, "0000051143-24-000043", 1, 2, CUR, "Revenue of $15.0 billion, up 1 percent, up 2 percent at constant currency"),
       ("Q4 2024", 2024, 4, "0000051143-25-000005", 1, 2, CUR, "Revenue of $17.6 billion, up 1 percent, up 2 percent at constant currency"),
       ("Q1 2025", 2025, 1, "0000051143-25-000026", 1, 2, CUR, "Revenue of $14.5 billion, up 1 percent, up 2 percent at constant currency"),
       ("Q2 2025", 2025, 2, "0000051143-25-000048", 8, 5, CUR, "Revenue of $17.0 billion, up 8 percent, up 5 percent at constant currency"),
       ("Q3 2025", 2025, 3, "0000051143-25-000061", 9, 7, CUR, "Revenue of $16.3 billion, up 9 percent, up 7 percent at constant currency"),
       ("Q4 2025", 2025, 4, "0000051143-26-000004", 12, 9, CUR, "Revenue of $19.7 billion, up 12 percent, up 9 percent at constant currency"),
       ("Q1 2026", 2026, 1, "0000051143-26-000036", 9, 6, CUR, "Revenue of $15.9 billion, up 9 percent, up 6 percent at constant currency"),
       ("Q2 2026", 2026, 2, "0000051143-26-000077", 1, 1, "reported",
        "Year/Year | 1% | (1)% | (1.0) | Pts | (5)% | (0.9) | Pts | (1)% | (2)%"),
       ("Q3 2026", 2026, 3, "0000051143-26-000093", 5, 6, CUR, "Revenue of $17.1 billion, up 5 percent, up 6 percent at constant currency")]
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 print (late January)", 4: "Q1 print (late April)"}
prints = []
for quarter, fy, q, acc, rep, cc, basis, sentence in REL:
    f = F(acc, "EX-99.1__*.rows.txt")
    day, when, acc_t = pub(acc)
    src = add_source(("rel", quarter), acc, f"IBM {quarter} results (8-K Item 2.02, the release)",
                     f"{quarter}: revenue (and its growth at constant currency), Software segment revenue, gross profit, income from "
                     "continuing operations before income taxes, diluted EPS from continuing operations and shares"
                     + (", the full year" if q == 4 else "") + "; the full-year expectations")
    i0 = f.cindex(r"^COMPARATIVE FINANCIAL RESULTS")
    i1 = min(i for i, c in enumerate(f.clines) if i > i0 and ("BALANCE SHEET" in c or "STATEMENT OF FINANCIAL POSITION" in c))
    assert not [c for c in f.clines[i0:i1] if re.match(r"^(Global Technology Services|Global Business Services) \| [\d,]+", c)], quarter
    rows, v = {}, {}
    for k, rx in {"sw": r"^Software \| [\d,]+ \| [\d,]+", "rev": r"^TOTAL REVENUE \|", "gp": r"^GROSS PROFIT \|"}.items():
        rows[k], _, v[k] = f.crow(rx, i0, stop=i1)
    hit = [i for i in range(i0, i1) if re.match(r"^INCOME(/\(LOSS\))? FROM CONTINUING OPERATIONS BEFORE INCOME TAXES \|", f.clines[i])]
    if hit:
        rows["pti"], _, v["pti"] = f.crow(r"^INCOME(/\(LOSS\))? FROM CONTINUING OPERATIONS BEFORE INCOME TAXES \|", i0, stop=i1)
    else:
        j = next(i for i in range(i0, i1) if re.match(r"^BEFORE INCOME TAXES \| \(?[\d,]+\)? \|", f.clines[i]))
        assert re.fullmatch(r"INCOME(/\(LOSS\))? FROM CONTINUING OPERATIONS", f.clines[j - 1]), quarter
        rows["pti"] = f.lines[j - 1].strip() + " " + f.lines[j]
        G.record(f.files, f.lines[j - 1])
        G.record(f.files, f.lines[j])
        v["pti"] = G.nums(f.clines[j])
    rows["tax"], _, v["tax"] = f.crow(r"(?i)^Provision for[^|]*income taxes( \(\d\))? \|", i0, stop=i1)
    rows["inc"], _, v["inc"] = f.crow(r"^INCOME(/\(LOSS\))? FROM CONTINUING OPERATIONS \| \(?[\d,]", i0, stop=i1)
    ie = next(i for i in range(i0, i1) if f.clines[i].upper().startswith("EARNINGS"))
    rows["eps"], _, v["eps"] = f.crow(r"(?i)^CONTINUING OPERATIONS \| \(?\$?\(?\d+\.\d\d\)? \|", ie, stop=i1)
    assert f.clines[f.lines.index(rows["eps"], ie) - 1].upper().startswith("ASSUMING DILUTION"), quarter
    iw = next(i for i in range(i0, i1) if f.clines[i].upper().startswith("WEIGHTED-AVERAGE NUMBER"))
    rows["shares"], _, v["shares"] = f.crow(r"(?i)^ASSUMING DILUTION \| [\d,]+\.\d", iw, stop=i1)
    for k in ("rev", "gp", "pti", "tax", "eps", "shares", "sw"):
        assert len(v[k]) == (4 if q > 1 else 2), (quarter, k, v[k])
    if basis == "reported":       # (Q2 2026) the release states no total revenue growth at constant currency
        line = f.crow(r"^Year/Year \| 1% \| \(1\)%", 0)[0]
        assert clean(line) == sentence
        sentence = line
        assert not re.search(r"(?i)revenue of \$[\d.]+ billion, (up|down|flat)", f.text), quarter
    else:
        sentence = f.quote(sentence)
        ccs = f"{abs(cc):g}"
        assert (cc == 0 and "flat" in sentence) or re.search(rf"(?<![\d.]){re.escape(ccs)}( percent|%|\))", sentence), (quarter, cc)
    raw = {"rev_m": v["rev"][0], "rev_prior_m": v["rev"][1], "gs_m": None, "gs_prior_m": None,
           "sw_m": v["sw"][0], "sw_prior_m": v["sw"][1],
           "gp_m": v["gp"][0], "gp_prior_m": v["gp"][1], "pti_m": v["pti"][0],
           "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0],
           "rev_cc_pct": cc, "rev_pct_stated": rep}
    nd = 0 if float(rep).is_integer() else 1
    assert round(raw["rev_m"] / raw["rev_prior_m"] * 100 - 100, nd) == rep, (quarter, "the stated growth and the table differ")
    assert "after the close" in when, quarter
    rel_time = f"8-K accepted {acc_t} ET, after the close: counts from {day}, public before its open"
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day, "release_time": rel_time, "raw": raw,
         "rows": {k: rows[k] for k in ("sw", "rev", "gp", "pti", "eps", "shares")}, "rev_sentence": sentence,
         "cc_basis": basis,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": g1(raw["rev_prior_m"], raw["rev_m"]) + 0.0, "sales_cc_pct": float(cc),
         "gs_pct": None, "sw_pct": g1(raw["sw_prior_m"], raw["sw_m"]),
         "gm": mg(raw["gp_m"], raw["rev_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["rev_m"]) - mg(raw["gp_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["rev_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"], "next_print": NEXT[q]}
    cc_txt = "flat" if cc == 0 else f"{cc:+g}%"
    p["sales_note"] = (f"revenue from continuing operations ${raw['rev_m']:,.0f}M vs ${raw['rev_prior_m']:,.0f}M a year earlier "
                       + (f"({rep:+g}% as reported, {cc_txt} at constant currency, the release)" if basis == CUR else
                          f"({rep:+g}% as reported; the release states no total growth at constant currency)"))
    p["seg_note"] = (f"Software (the segment by its own label; the year-ago quarter as the release shows it) ${raw['sw_m']:,.0f}M vs "
                     f"${raw['sw_prior_m']:,.0f}M; Global Services not reported (the segments are Software, Consulting, Infrastructure "
                     "and Financing)")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), income before income taxes ${raw['pti_m']:,.0f}M, a "
                        f"{p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    p["eps_note"] = f"diluted {fmt(raw['eps_q'])} vs {fmt(raw['eps_q_prior'])} (continuing operations)"
    if q == 4:
        yr = {k: v[k][2] for k in ("rev", "gp", "pti", "tax", "eps", "shares", "inc")}
        yrp = {k: v[k][3] for k in ("rev", "gp", "pti", "tax", "eps", "shares", "inc")}
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["rev"] / 1000, 3),
             "diluted_shares_m": yr["shares"], "margin": mg(yr["pti"], yr["rev"]),
             "margin_note": f"FY{fy % 100:02d} income before income taxes ${yr['pti']:,.0f}M / revenue ${yr['rev']:,.0f}M ({quarter} release), "
                            "the pre-tax margin",
             "gross_margin": mg(yr["gp"], yr["rev"]), "tax_rate": round(yr["tax"] / yr["pti"], 4),
             "tax_note": f"FY{fy % 100:02d} provision for income taxes ${yr['tax']:,.0f}M / pre-tax income ${yr['pti']:,.0f}M ({quarter} release)",
             "sales_growth": g1(yrp["rev"], yr["rev"]),
             "note": f"the {quarter} release's full year: diluted EPS ${yr['eps']:.2f} from continuing operations, revenue "
                     f"${yr['rev']:,.0f}M, {yr['shares']:,.1f}M diluted shares (GAAP; the 10-K replaces them)"}
        if fy == 2022:      # distorted: the pension settlement charge exceeds the year's income from continuing operations
            ps = f.quote("GAAP results include the impact of a one-time, non-cash pension settlement charge in the third quarter of $5.9 "
                         "billion ($4.4 billion net of tax)")
            assert yr["inc"] == 1783 and 4400 > yr["inc"]
            a["excluded_note"] = (f"{EXCL22}; the {quarter} release: '{ps}', against income from continuing operations of "
                                  f"${yr['inc']:,.0f}M")
        p["fy_actual"] = a
        if fy in ST:                                  # the release's year equals its 10-K's
            assert (yr["eps"], yr["rev"]) == (ST[fy]["eps"][1][0], ST[fy]["rev"][1][0]), (quarter, yr)
        if fy == 2021:      # the year-ago twelve months from continuing operations: FY2020 restated (Kyndryl discontinued)
            assert (yrp["eps"], yrp["rev"], yrp["shares"]) == (4.38, 55179, 896.6)
            restate20 = {"published": day, "source": src, "eps": {"2020": yrp["eps"]}, "diluted_shares_m": {"2020": yrp["shares"]},
                         "revenue_usd_b": {"2020": round(yrp["rev"] / 1000, 3)},
                         "rows": [rows["eps"], rows["rev"], rows["shares"]],
                         "note": "the Q4 2021 release's year-ago twelve-month column, from continuing operations",
                         "why": ("FY20 $4.38, revenue $55,179M and 896.6M diluted shares from continuing operations as the Q4 2021 "
                                 "release's twelve-month columns restate them (Kyndryl discontinued; the years before keep it, a seam as "
                                 "published)")}
    prints.append(p)

# ── guides: no filing gives a GAAP EPS figure or bound for any year of 2022-2026 (the expectations are revenue growth at constant
# currency and free cash flow). Revenue: words (the mid-single digit model), bounds ('at least', 'more than') and two numeric ranges
# (FY2023 3-5%, FY2026 4-5%), and one next-quarter range in dollars (Q2 2025). Margin: the GAAP pre-tax margin's year-to-year change
# for the full year, in the CFO's presentation materials (Item 7.01 or 2.02 exhibits), reconciling the operating (non-GAAP) margin
# expectation: a point or 'Flat' is a guided step, '>' a bound ──
rel_acc = {x[0]: x[3] for x in REL}
guides = []


def guide(kind, fy, key, acc, doc, quote, **kw):
    s = sid.get(key) or add_source(key, acc, f"IBM {doc} (8-K)", f"the FY{fy} expectations ({kind})")
    g = {"fy": fy, "published": sources[s]["published"], "source": s, "doc": doc, "kind": kind, "quote": F(acc).quote(quote)}
    g.update(kw)
    guides.append(g)


RW = [("Q1 2022", 2022, "rev_words", "Revenue growth: The company now expects constant currency revenue growth at the high end of the "
       "mid-single digit range."),
      ("Q2 2022", 2022, "rev_words", "Revenue growth: The company continues to expect constant currency revenue growth at the high end "
       "of its mid-single digit model."),
      ("Q3 2022", 2022, "rev_words", "Revenue Growth: The company now expects constant currency revenue growth above its mid-single "
       "digit model."),
      ("Q4 2022", 2023, "rev_words", "Revenue Growth: The company expects constant currency revenue growth consistent with its "
       "mid-single digit model."),
      ("Q1 2023", 2023, "rev_growth", "Revenue: The company expects constant currency revenue growth of three percent to five percent."),
      ("Q2 2023", 2023, "rev_growth", "Revenue: The company continues to expect constant currency revenue growth of three percent to "
       "five percent."),
      ("Q3 2023", 2023, "rev_growth", "Revenue: The company continues to expect constant currency revenue growth of three percent to "
       "five percent."),
      ("Q4 2023", 2024, "rev_words", "Revenue: The company expects constant currency revenue growth consistent with its mid-single digit "
       "model."),
      ("Q1 2024", 2024, "rev_words", "Revenue: The company continues to expect constant currency revenue growth consistent with its "
       "mid-single digit model."),
      ("Q2 2024", 2024, "rev_words", "Revenue: The company continues to expect constant currency revenue growth consistent with its "
       "mid-single digit model."),
      ("Q3 2024", 2024, "rev_words", "Revenue: The company expects fourth-quarter constant currency revenue growth consistent with the "
       "third quarter."),
      ("Q4 2024", 2025, "rev_bound", "Revenue: The company expects full-year constant currency revenue growth of at least 5 percent."),
      ("Q1 2025", 2025, "rev_bound", "Revenue: The company continues to expect full-year constant currency revenue growth of at least 5 "
       "percent."),
      ("Q2 2025", 2025, "rev_bound", "Revenue: The company continues to expect constant currency revenue growth of at least 5 percent."),
      ("Q3 2025", 2025, "rev_bound", "Revenue: The company now expects constant currency revenue growth of more than 5 percent."),
      ("Q4 2025", 2026, "rev_bound", "Revenue: The company expects full-year constant currency revenue growth of more than 5 percent."),
      ("Q1 2026", 2026, "rev_bound", "Revenue: The company continues to expect full-year constant currency revenue growth of more than 5 "
       "percent."),
      ("Q2 2026", 2026, "rev_growth", "Revenue: The company now expects full-year constant currency revenue growth in the range of "
       "four-to-five percent."),
      ("Q3 2026", 2026, "rev_growth", "Revenue: The company continues to expect full-year constant currency revenue growth in the range "
       "of four-to-five percent.")]
for quarter, fy, kind, qt in RW:
    kw = {"rev_growth_pct": [3.0, 5.0] if fy == 2023 else [4.0, 5.0]} if kind == "rev_growth" else {}
    if kind == "rev_growth":
        assert ("three percent to five percent" if fy == 2023 else "four-to-five percent") in qt
    if kind == "rev_bound":
        assert re.search(r"(at least|more than) 5 percent", qt)
    guide(kind, fy, ("rel", quarter), rel_acc[quarter], f"{quarter} release", qt, **kw)
# the next quarter's revenue in dollars (Q1 2025 release), against the year-ago quarter from its own release (the NVDA level rule)
q2_24 = next(p for p in prints if p["quarter"] == "Q2 2024")
lo, hi = 16.40, 16.75
guide("q_rev_level", 2025, ("rel", "Q1 2025"), rel_acc["Q1 2025"], "Q1 2025 release",
      "The company expects second-quarter revenue to be in the range of $16.40 billion to $16.75 billion.", quarter="Q2 2025",
      rev_usd_b=[lo, hi], base_quarter="Q2 2024", base_rev_m=q2_24["raw"]["rev_m"],
      growth_pct=[round((lo * 1000 / q2_24["raw"]["rev_m"] - 1) * 100, 1), round((hi * 1000 / q2_24["raw"]["rev_m"] - 1) * 100, 1)])
assert q2_24["raw"]["rev_m"] == 15770
# the full-year GAAP pre-tax margin change (the reconciliation of the operating pre-tax margin expectation; GAAP first)
MG = [("0001558370-22-000384", "Q4 2021 release, Exhibit 99.3 (the earnings presentation)", 2022, 500, "point",
       "Pre-tax Income Margin Yr/Yr Expectation B/(W) B/(W) 1Q 2022 Full Year 2022 4 to 5 pts ~5 pts 2 to 3 pts ~4 pts"),
      ("0001558370-23-000608", "8-K of 2023-01-26 (Item 7.01, the earnings presentation)", 2023, 1200, "point",
       "FY 2023 ~12 pts ~0.5 pts"),
      ("0001558370-23-006321", "8-K of 2023-04-20 (Item 7.01, the earnings presentation)", 2023, 1200, "point",
       "Pre-tax Income Margin Yr/Yr 12 pts 0.5 pts ~ * ~"),
      ("0000051143-23-000015", "8-K of 2023-07-20 (Item 7.01, the earnings presentation)", 2023, 1200, "point",
       "Pre-tax Income Margin Yr/Yr 12 pts 0.5 pts"),
      ("0000051143-23-000028", "8-K of 2023-10-26 (Item 7.01, the earnings presentation)", 2023, 1200, "point",
       "Pre-tax income margin Yr/Yr 12 pts 0.5 pts"),
      ("0000051143-24-000007", "8-K of 2024-01-25 (Item 7.01, the earnings presentation)", 2024, 0, "flat",
       "Pre-tax income margin Yr/Yr Flat 0.5Pts"),
      ("0000051143-24-000021", "8-K of 2024-04-25 (Item 7.01, the earnings presentation)", 2024, 0, "flat",
       "Pre-tax income margin Yr/Yr Flat 0.5 Pts"),
      ("0000051143-24-000035", "8-K of 2024-07-25 (Item 7.01, the earnings presentation)", 2024, 0, "flat",
       "Pre-tax income margin Yr/Yr Flat >0.5 pts"),
      ("0000051143-24-000045", "8-K of 2024-10-24 (Item 7.01, the earnings presentation)", 2024, -500, "point",
       "Pre-tax income margin Yr/Yr ~(5 pts) ~1 pts"),
      ("0000051143-25-000007", "8-K of 2025-01-30 (Item 7.01, the earnings presentation)", 2025, None, "bound",
       "FY 2025 >5 pts >0.5 pts"),
      ("0000051143-25-000031", "8-K of 2025-04-24 (Item 7.01, the earnings presentation)", 2025, None, "bound",
       "FY 2025 >5 pts* >0.5 pts"),
      ("0000051143-25-000051", "8-K of 2025-07-24 (Item 7.01, the earnings presentation)", 2025, None, "bound",
       "Pre-tax income margin Yr/Yr >5 pts ~1 pt"),
      ("0000051143-25-000063", "8-K of 2025-10-23 (Item 7.01, the earnings presentation)", 2025, None, "bound",
       "Pre-tax income margin Yr/Yr >6 pts >1 pt")]
for acc, doc, fy, step, how, qt in MG:
    key = ("rel", "Q4 2021") if acc == rel_acc["Q4 2021"] else ("pres", acc)
    if key not in sid:
        add_source(key, acc, f"IBM {doc}", f"the FY{fy} GAAP pre-tax income margin expectation (year to year)")
    f = F(acc)
    assert "GAAP" in f.text and "Pre-tax" in f.text
    ctx = f.text[max(0, f.text.index(qt) - 2000):f.text.index(qt) + len(qt) + 300]
    assert re.search(r"Reconciliation of (Operating |tax rate and )?[Pp]re ?- ?tax", ctx), (acc, "no reconciliation")
    if acc != "0001558370-22-000384":
        assert re.search(r"GAAP Operating \(non-GAAP\)|GAAP Operating \(Non-GAAP\)|Operating GAAP \(non-GAAP\)", ctx), acc
    guide("margin_step" if how != "bound" else "margin_bound", fy, key, acc, doc, qt,
          **({"step_bp": step, "step_how": how} if how != "bound" else {}))
q24 = F("0000051143-24-000045").quote("Includes the impact of a one-time, non-cash pension settlement charge of $2.7B ($2.0B net of tax) in "
                                      "the third quarter of 2024")
guides[-5]["note"] = f"GAAP, the third-quarter pension settlement in, as published (no GAAP figure without it): '{q24}'"
assert guides[-5]["step_bp"] == -500

# ── dividends: the quarterly rate from the first filing that states it ──
dividends = []
for acc, rate, qt, doc in [
        ("0001558370-22-005983", 1.65, "On April 26, 2022, the company announced that the Board of Directors approved an increase in the "
                                       "quarterly dividend to $1.65 per common share.", "Q1 2022 10-Q"),
        ("0001558370-23-006656", 1.66, "On April 25, 2023, the company announced that the Board of Directors approved an increase in the "
                                       "quarterly dividend to $1.66 per common share.", "Q1 2023 10-Q"),
        ("0000051143-24-000025", 1.67, "On April 30, 2024, the company announced that the Board of Directors approved an increase in the "
                                       "quarterly dividend to $1.67 per common share.", "Q1 2024 10-Q"),
        ("0000051143-25-000035", 1.68, "On Tuesday, April 29, 2025, IBM announced that its board of directors approved an increase in the "
                                       "regular quarterly cash dividend to $1.68 per common share.", "8-K of 2025-04-29 (Item 8.01)"),
        ("0000051143-26-000036", 1.69, "The IBM board of directors declared an increase in the regular quarterly cash dividend to $1.69 "
                                       "per common share", "Q1 2026 release")]:
    t = F(acc)
    key = ("rel", "Q1 2026") if doc == "Q1 2026 release" else ("div", acc)
    s = sid.get(key) or add_source(key, acc, f"IBM {doc}", "the quarterly dividend rate")
    dividends.append({"published": sources[s]["published"], "quarterly": rate, "source": s,
                      "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t.quote(qt)}'"})
assert [d["published"] for d in dividends] == sorted(d["published"] for d in dividends)

# ── text only: the preliminary second-quarter 2026 letter (8-K of 2026-07-14, Items 2.02 and 7.01) is no print (the WM and ADBE rule):
# 'selected preliminary' results, 'our final results could be slightly different' ──
pre = "0000051143-26-000070"
F(pre).quote("This morning we are releasing selected preliminary second-quarter 2026 financial results.")
F(pre).quote("We are still working to close our financial reporting for the quarter and our final results could be slightly different.")
assert pub(pre)[0] == "2026-07-14"

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for IBM retrospectives (retro/build_ibm.py): International Business Machines Corporation (NYSE: IBM). "
               "Generated by retro/generators/ibm/gen_ibm.py (2008-2009), gen_ibm_1013.py (2010-2013), gen_ibm_1417.py (2014-2017), "
               "gen_ibm_1821.py (2018-2021) and gen_ibm_2226.py (2022-2026) from the company's SEC filings; do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["restatements"] += [restate20]
new["guides"] += guides
new["dividends"] += dividends
for k, v in old.items():
    if k == "_doc":
        continue
    if isinstance(v, list):
        assert new[k][:len(v)] == v, (k, "an earlier fact changed")
    elif isinstance(v, dict) and k == "sources":
        assert all(new[k][i] == x for i, x in v.items()), k
    else:
        assert new[k] == v, k
out = A.out or os.path.join(REPO, "retro", "facts", "IBM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_ibm_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +1 restatement, +{len(guides)} guides, +{len(dividends)} dividends, "
      f"+{len(sources)} sources; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["sales_cc_pct"], p["sw_pct"], p["gm_bp"], p["ptm_bp"], p["eps_q"],
          p["diluted_shares_m"], p.get("fy_actual", {}).get("eps", ""), "EXCL" if "excluded_note" in p.get("fy_actual", {}) else "")
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["eps_excluded"].keys(), v["pretax_margins"], v["groups"])
for g in guides:
    print(g["fy"], g["published"], g["kind"], {k: g[k] for k in g if k in ("rev_growth_pct", "growth_pct", "step_bp")})
print(INC)
