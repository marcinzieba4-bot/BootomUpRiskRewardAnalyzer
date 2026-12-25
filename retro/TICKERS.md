# Ticker notes for the retrospective series

Moved word for word from `CLAUDE.md` on 2026-12-22, to keep that file small. `CLAUDE.md` holds the rules every session follows;
this file holds, for each ticker, the range built and its method notes. Read only the paragraphs you need:
`grep -n "^  TICKER (" retro/TICKERS.md` (some early tickers share the first bullet). The details are in `retro/README.md`.

- **Tickers are separate.** Each has its own fact sheet, builder and engine; nothing from one ticker's facts,
  outcomes or findings enters another's models. UNP (2008-2026 so far), LOW (2008-2026 so far), AAPL (2008-2026 so far),
  NKE (2008-2026 so far), AVGO (from its 2009-08-06 listing to 2026-10-30 so far), PEP (2008 to 2026-10-30 so far), MSFT
  (2008 to 2026-10-30 so far), XOM (2008 to 2026-10-30 so far), SHW (2008 to 2026-11-06 so far), WMT (2008 to 2026-11-06 so far), RCL (2008 to 2026-11-06 so far), MAR (2008 to 2026-11-03 so far), BKR (2008 to 2017-06-30, then 2019-02-01 to 2026-11-06 so far), PFE (2008 to 2026-11-04 so far), CMCSA (2008 to 2026-11-06 so far), CAT (2008 to 2026-11-06 so far), BMY (2008 to 2026-11-06 so far), NVDA (2008 to 2026-11-06 so far), F (2008-01-04 to 2026-11-06 so far; 2022-01-07 onward was built first at the owner's request, and dates before 2022 are an early era with its
  own 1997-2006 rule-T thresholds, engine and records) SO (2008-01-04 to 2026-11-13 so far, at the owner's request) CTVA (from its 2019 listing: 2021-02-05 to 2026-09-25), KMI (from its 2011 listing: 2013-01-18 to 2026-11-13 so far) LMT (2008-01-04 to 2026-11-13 so far), MU (2008-01-04 to 2026-11-13 so far), GOOG (2008-01-04 to 2026-11-13 so far), JPM (2008-01-04 to 2026-11-13 so far), V (2009-10-29 to 2026-11-13 so far), SPGI (2008-01-04 to 2026-11-20 so far), CB (2008-01-04 to 2026-11-20 so far), LLY (2008-01-04 to 2026-11-20 so far), UNH (2008-01-04 to 2026-11-20 so far), CRM (2008-01-04 to 2026-11-20 so far), SCHW (2008-01-04 to 2026-11-20 so far), NEE (2008-01-04 to 2026-11-20 so far), NEM (2008-01-04 to 2026-11-27 so far), LYB (from its 2010 share issue: 2012-02-10 to 2026-11-20 so far), CHTR (from its first
  anchoring year: 2019-02-01 to 2026-11-20 so far), FANG (from its first anchoring year: 2014-02-21 to 2026-11-27 so far), TRGP (from its first full year of EPS: 2012-02-24 to 2026-11-27 so far) OKE (2008-01-04 to 2026-11-27 so far), UPS (2008-01-04 to 2026-11-27 so far), HON (2008-01-04 to 2026-11-27 so far), WM (2008-01-04 to 2026-11-27 so far), WFC (2008-01-04 to 2026-11-27 so far), PYPL (from its 2015 listing: 2016-01-29 to 2026-11-27 so far), AXP (2008-01-04 to 2026-11-27 so far), META (from its 2012 listing: 2012-05-18 to 2026-11-27 so far), NFLX (2008-01-04 to 2026-11-27 so far), AMGN (2008-01-04 to 2026-11-27 so far), TMO (2008-01-04 to 2026-11-27 so far), SYK (2008-01-04 to 2026-11-27 so far), MRNA (from its first full year of EPS: 2022-02-25 to 2026-11-27 so far), WMB (2008-01-04 to 2026-11-27 so far), ADBE (2008-01-04 to 2026-11-27 so far), IBM (2008-01-04 to 2026-11-27 so far), INTC (2008-01-04 to 2026-11-27 so far), AMD (2008-01-04 to 2026-11-27 so far), MMM (2008-01-04 to 2026-11-27 so far), PM (from its 2008 listing: 2008-04-04 to 2026-11-27 so far), MNST (2008-01-04 to 2026-11-27 so far), PG (2008-01-04 to 2026-11-27 so far), SBUX (2008-01-04 to 2026-11-27 so far), BMW (from its first reachable annual report: 2016-03-18 to 2026-11-27 so far) DOW (from its 2019 listing: 2019-07-26 to 2026-11-27 so far), VMC (2008-01-04 to 2026-11-27 so far), ETR (2008-01-04 to
  2026-11-27 so far), AWK (from its 2008 listing: 2009-02-27 to 2026-11-27 so far), EIX (2008-01-04 to 2026-11-27 so far), GS (2008-01-04 to 2026-12-04, reduced archive-filing coverage), BAC (2008-01-04 to 2026-12-04, with 69 XBRL and seven EPS-only reduced-data snapshots), BLK (2008-01-04 to 2026-12-04, with 79 labeled retained operating comparisons), MA (2008-01-04 to 2026-12-11), PGR (2008-01-04 to 2026-12-11), C (2008-01-04 to 2026-12-11), FISV (2008-01-04 to 2026-12-11), KKR (from its 2010 listing: 2011-02-24 to 2026-12-11), AEP (2008-01-04 to 2026-12-11), D (2008-01-04 to 2026-12-11), PCG (2008-01-04 to 2026-12-11), VST (from its first positive full year: 2020-02-28 to 2026-12-11), CEG (from its 2022 listing: 2024-02-28 to 2026-12-11), PEG (2008-01-04 to 2026-12-11), DTE (2008-01-04 to 2026-12-11), SRE (2008-01-04 to 2026-12-11), WEC (2008-01-04 to 2026-12-11), DUK (2008-01-04 to 2026-12-11), EXC (2008-01-04 to 2026-12-11), XEL (2008-01-04 to 2026-12-18), IBE (2008-01-04 to 2026-12-11), ISRG (2008-01-04 to 2026-12-11), JNJ (2008-01-04 to 2026-12-18), ABBV (from its 2013 listing: 2013-03-15 to 2026-12-18), ABT (2008-01-04 to 2026-12-18), BSX (2008-01-04 to 2026-12-18), DHR (2008-01-04 to 2026-12-18), MRK (2008-01-04 to 2026-12-18), MS, BRK.B and MRSH (each 2008-01-04 to 2026-12-11) sit in
  `staging/retrospective/` until the owner adds
  them to the archive (retro/README.md, "UNP", "LOW", "AAPL", "NKE", "AVGO", "PEP", "MSFT", "XOM", "SHW", "WMT", "RCL", "MAR", "BKR", "PFE", "CMCSA", "CAT",
  "BMY", "NVDA", "F", "SO", "CTVA", "KMI", "LMT", "MU", "GOOG", "JPM", "V", "SPGI", "CB", "LLY", "UNH", "CRM", "SCHW", "NEE", "NEM", "LYB", "CHTR", "FANG", "TRGP", "OKE", "UPS", "HON", "WM", "MMM", "WFC", "PYPL", "AXP", "META", "NFLX", "AMGN", "TMO", "SYK", "MRNA", "WMB", "ADBE", "IBM", "INTC", "AMD", "PM", "MNST", "PG", "SBUX", "BMW", "DOW", "VMC", "ETR", "AWK", "EIX", "GS", "BAC", "BLK", "MA", "PGR", "C", "FISV", "KKR", "AEP", "D", "PCG", "VST", "CEG", "PEG", "DTE", "SRE", "WEC", "DUK", "EXC", "MS", "BRK.B", "MRSH", "XEL", "IBE", "ISRG", "JNJ", "ABBV", "ABT", "BSX", "DHR", "MRK"). The live `nke_signal_model.py`, `avgo_*.py`, `msft_signal_model.py`, `rcl_signal_model.py`, `wmt_signal_model.py`, `mar_signal_model.py` and `bmy_signal_model.py` (other branches) and `cat_signal_model.py`, `mu_signal_model.py`, `v_signal_model.py`, `spgi_signal_model.py` and `lly_signal_model.py` (other branches) files
  and today's profiles in `data/business_profiles.json` (NVDA's, SO's, V's, SPGI's, CB's, LLY's, UNH's, CRM's and NEE's included) are 2026 analyses: never inputs to a retrospective. AVGO did not trade
  before its IPO, so its series starts at the listing (the listing and bounds rules of method r2). BKR's 2008 to 2017-06-30 dates are Baker
  Hughes Incorporated, listed as BHI: BKR is only the series key (and Yahoo's symbol for the history); the models print BHI. Its dates from
  2019-02-01 are Baker Hughes, a GE company (BHGE, then BKR), a new listing with its own facts and engine: no date between is built, as
  the new company had no full year of EPS before its Q4 2018 release (retro/README.md, "BKR 2018-2021"). SO's P/E windows to 2011-04-01 reach back before the
  2001 Mirant spin-off: by the `distributions` rule those days are priced as traded, with Mirant, against EPS that excludes it
  (retro/README.md, "SO"; the largest call of the series). CTVA (Corteva) has no 2008-2009 dates: neither the company (formed 2018) nor its stock
  (listed 2019-06-03) existed, and DuPont's or Dow's history was not substituted. From the listing its EPS is GAAP (Operating EPS removes
  recurring amortization), so no date precedes the first full year (FY2020, released 2021-02-03), and none follows the 2026-10-01
  reverse spin-off of the seed business (Vylor), after which the only per-share history is pro forma; both gaps are the owner's call
  (retro/README.md, "CTVA"). KMI (Kinder Morgan) has no 2008-2009 dates: no KMI stock traded then (the old KMI went private on
  2007-05-30; today's KMI listed on 2011-02-11), and KMP's or KMR's history was not substituted. From the listing (2013-01-18 to
  2026-11-13 so far) its EPS is GAAP from continuing operations per Class P share; 2011 is excluded (EPS from the February 2011 IPO only),
  so no date precedes the first full year (FY2012, released 2013-01-16); 2015-2017 and 2020 are excluded as distorted (certain items over
  income; the adjusted EPS also removes recurring items), so FY14's $0.89 anchors 2015-2018; KMI guides no revenue, so BASE reads revenue as
  reported; from the 2021 budget KMI guides GAAP net income, which sets current-FY EPS (the per-share figure where stated, else net income
  over the release's diluted shares) (retro/README.md, "KMI", "KMI 2015-2018", "KMI 2019-2022", "KMI 2023-2026"). LMT (Lockheed Martin) EPS is GAAP
  diluted EPS with the unusual items' per-share effects in (no filing publishes a figure without them); FY2002 is excluded (its unusual
  items exceed its earnings, no per-share figure without them), so its history and P/E window start with FY2003; BASE is the fiscal-year
  net sales guide, the segment operating profit guide is display only, and OFFSHORE is read as out of scope (retro/README.md, "LMT").
  From 2010 its EPS is from continuing operations where reported (PAE and EIG divested), releases that republish earlier years restate
  their EPS until a later 10-K (the Q1 2011 revenue-recognition table included), outlook words keep the last numeric range, the year-ago
  backlog stays the year-ago release's (recast tables unused), and CLOUD is read as out of scope (retro/README.md, "LMT 2010-2013").
  From 2014 the same encodings carry Sikorsky (from 2015-11-06) and the IS&GS divestiture (discontinued from the Q3 2016 release): the
  Q4 2016 release restates FY2015's EPS until the FY2016 10-K, whose 2012-2016 exclude IS&GS while 2007-2011 keep it (a seam, as
  published, which sets BEAR from 2017-02-10); ECOMMERCE, STREAMING and ENERGY_TRANSITION are read as out of scope, and the FY2016
  10-K's one mention of cloud computing leaves CLOUD out of scope (retro/README.md, "LMT 2014-2017"). From 2018: FY2017's GAAP EPS
  fails the AAPL test (the Tax Act), so it is the company's figure ($13.33, restated to $13.27 by the Q4 2018 release); 2016 on are on
  ASC 606 from the FY2018 10-K (a seam); the 2018 sales guide is read on the 2017 pro forma base the release states; the 2021 EPS outlook
  is the figure without the pension settlement; EV and CRYPTO are out of scope (retro/README.md, "LMT 2018-2021"). From 2022: GAAP EPS
  throughout, as the company's adjusted EPS also removes recurring mark-to-market items (2021-2023) or results of programs in
  performance (2024); an outlook that includes a booked one-off with no figure without it stands as published (2022's pension settlement,
  2025's program losses); segment profit excludes intangible amortization from 2023, each print against the year-ago quarter as its
  release recasts it; GENAI and GLP1 are out of scope; the last date is 2026-11-13 (retro/README.md, "LMT 2022-2026").
  MU (Micron) EPS is GAAP diluted EPS; FY2003 is a loss and takes the years before it, so the history and the P/E window start with
  FY2004 (2003-08-29); FY2006 is excluded by the mirror test (the $230M sale of NAND designs to Intel and $23M of reimbursements
  against $155M of income without them) and, since FY2007 is a loss, leaves only itself (the "would leave neither" note applied to a
  year that is not the latest, the owner's call); FY2007-FY2009 are losses and gaps, so FY05's $0.29 anchors every 2008-2009 date;
  no filing guides revenue, EPS or a margin, so BASE is the latest quarter's revenue growth; DURABLE (no 10-K calls the business
  cyclical); the listing moves to NASDAQ on 2009-12-30 (retro/README.md, "MU"). From 2010: the 8-K of 2010-03-04 that adjusts the FY2009
  10-K is a vintage of its own; FY2010's $1.85 is kept (the Numonyx gain under the test), FY2011 is excluded by the mirror test (the
  Samsung cross-license gains) and FY2013 by it too (the Elpida gain; a loss without it), FY2012 is a loss, and FY2006 stays a gap, so
  FY10's $1.85 anchors 2010-10-08 to 2013-12-31; the FY2011 and FY2006 readings are the series' largest calls (118 and 152 classes the
  other way) (retro/README.md, "MU 2010-2013"). From 2014: GAAP still (the non-GAAP figures remove recurring items: debt discount
  amortization, currency results, from FY17 stock compensation); FY2014 ($2.54), FY2015 ($2.47) and FY2017 ($4.41) are kept, FY2016 is
  a loss and a gap; the outlook reaches the filings on 8-K slides from 2016-11-29 (two conference updates, then each quarter's guidance
  slide), read against the year-ago quarter (the NVDA level rule, with a dollar plus-or-minus form); guidance given only on the call is not
  a filing (retro/README.md, "MU 2014-2017"). From 2018: GAAP still, and FY2018-FY2021 are all kept ($11.51, $5.51, $2.37, $5.14;
  the company's adjustments are 4-17% of each year's income); the outlook is in filings on the Q2 FY18 slide and in 8-K updates, on the call
  only for the Q3 FY18-Q3 FY19 releases (two 8-Ks that restate the call's range in numbers, 2018-07-05 and 2018-11-28, are read as guides),
  then in each release's Business Outlook from Q4 FY19; the first dividend ($0.10 a quarter) counts from 2021-08-03; spare parts leave
  inventories from Q2 FY21 while the year-ago 10-Qs keep them, a seam in the inventory signal (retro/README.md, "MU 2018-2021"). From 2022:
  254 dates, 2022-01-07 to 2026-11-13 (the last complete week before the 2026-11-18 build), none refused, no builder change; five more
  vintages (the FY2022-FY2026 10-Ks, Item 6 reserved, so three statement years each, the rest carried); GAAP still (the non-GAAP figures
  also remove recurring stock-based compensation and debt discount amortization): FY22 $7.75, FY24 $0.70 (its $200M patent gain under the
  mirror test), FY25 $7.59 and FY26 $74.33 kept, FY2023 ($(5.34)) a loss, excluded ("ex-FY23"), so FY22's $7.75 stands for FY24E; no
  fiscal-year EPS guide (the rollover rule); each release's Business Outlook "$X billion ± $Y million" is BASE against the year-ago quarter
  (the NVDA level rule), the 8-K of 2023-11-28's "Approaching $4.7B" a level, the 8-K of 2025-08-11 a guide of its own and the 8-K of
  2022-08-09's words display only; three Friday prints meet their own close (the AVGO rule); the spare-parts seam ends from Q2 FY22; the
  inventory write-downs, the goodwill impairment, the patent gain and charges and Q4 FY26's 14 weeks stay in as published; dividends $0.115
  from the Q3 FY22 release and $0.15 from the Q2 FY26 release (the 2022-05-12 intention not a declaration); DURABLE to the FY2025 10-K,
  then CYCLICAL on its own "the cyclicality of our business" (label only); GENAI out of scope (AI is Micron's own demand, the NVDA and AVGO
  reading); RICH 155, FAIR 79, CHEAP 20 of 254 dates; verbatim 591/591, controls 58/58, firewall 0 changes at 31 cutoffs; the earlier
  FY2016 loss reading moves 80 classes, the signals at BEAR 86, the guides 35, the non-GAAP EPS 26; built in a new session without opening
  the 2008-2021 outcomes or findings (retro/README.md, "MU 2022-2026").
  GOOG (Google) is the Class A common stock that traded as NASDAQ: GOOG from the 2004-08-19 listing (Yahoo's GOOG series before 2014,
  as traded); the models print only GOOG. EPS is GAAP diluted EPS, except FY2004 at the company's $1.49 before non-recurring items (the
  later non-GAAP figures also remove stock-based compensation, which recurs); FY1999-FY2000 are losses and the first years, so the history
  starts with FY2001's $0.04 and the P/E window at the listing; no filing guides revenue, EPS or a margin (the 10-Ks' words that growth
  will decline are display only), so BASE is the latest quarter's revenue growth; CYCLICAL on the 10-K's own "cyclicality ... in our
  business"; receivables replace inventories among the signals, under rule T over the years the filings report (1999 on, start-up years
  included); a quarter its own 10-Q restates takes the 10-Q's figures from the 10-Q's date (Q3 2008, the Authors Guild settlement)
  (retro/README.md, "GOOG"). From 2010: the filings print millions (stored in thousands); the Q1 2011 10-Q restates the quarter for the
  $500M DOJ charge (the same encoding); Motorola is in the prints as published from Q2 2012 and FY2012 is EPS from continuing operations
  (Motorola Home discontinued); the Q3 2012 release, filed during the session, is dated that day; the decade rolls, so FY2001 and
  FY2002 leave the history; CLOUD is out of scope; each fact's text is scanned for dates, years and quarters after its own publication,
  which found and corrected a leak in two 2008-2009 vintage notes (retro/README.md, "GOOG 2010-2013"). From 2014: the Class C dividend
  is a two-for-one split effective on its record date, 2014-03-27 (Yahoo's split date), each history figure restated on the basis of its
  own filing; Yahoo's GOOG series is the Class C capital stock from that date and EPS is the priced class's (FY2015 $24.34 for Class C,
  which carries the $522M Adjustment Payment; $22.84 for Class A and B); Motorola Mobile is discontinued from the Q1 2014 release, while
  FY2013 keeps it until the FY2014 10-K; Alphabet Inc. is the successor issuer from 2015-10-05; the Q2 2017 EC fine is at the company's
  figure without it (the ACN rule); the 8-K recast of 2016-05-03 is a vintage of its own (display cash flow only); the classes now rest
  mostly on the signals' rule-T bands (retro/README.md, "GOOG 2014-2017"). From 2018: FY2017 stays at GAAP $18.00 because its listed
  one-offs (the Tax Act's $9,857M and the EC fine's $2,736M) fall $69M short of its $12,662M income (the AAPL FY2002 test) and no filing
  publishes the year without them, so BEAR is -35.4%/yr from 2018-02-02 and the tier AVOID on most dates (the series' largest call: 67
  tiers move if FY2017 is excluded); FY2018-FY2020 are GAAP; quarters whose release publishes a figure without an EC fine or the Tax Act
  use it, year-ago quarters included (the ACN rule); RICH on 190 of 209 dates (retro/README.md, "GOOG 2018-2021"). From 2022: the
  20-for-one split is effective on Yahoo's split date, 2022-07-18 (the first split-adjusted trading day); dividends count from the first
  filing that states each rate ($0.20 from 2024-04-26); FY2024-FY2025 EPS is the Class C figure of the 10-K's EPS note ($8.03, $10.80);
  the Q3 2025 EC fine is out of the quarter's operating margin at the company's published 33.9% (EPS stays GAAP); GENAI is on the watch
  list from the FY2023 10-K's competition wording (2024-02-01 on), company-acknowledged, never re-filed (retro/README.md, "GOOG 2022-2026").
  JPM (JPMorgan Chase) is the first bank: revenue is total net revenue on the reported basis (not the managed basis), acquisitions in
  as published (Bear Stearns, Washington Mutual); EPS is diluted EPS from continuing operations (before the 2008 extraordinary gain), at
  the company's figure excluding merger costs where a supplement on the same basis prints it (FY2005 on); FY2002 is excluded by the AAPL
  test (its operating EPS is on an earlier basis), so the history and the P/E window start with FY2003, and FY2004's $1.48 is kept (the
  test passed by $515M): the two largest calls (39 and 33 classes the other way); no filing guides revenue, EPS or a margin, so BASE is
  the latest quarter's revenue growth less the net share issuance (the Bank One merger); the signals are a bank's (net revenue, the
  provision as a share of revenue, the expense gap, nonperforming assets against loans, the pre-tax margin) under rule T over
  1997-2006; two 10-Q restatements of nonperforming assets (Q2 and Q3 2008) and the EPS revision 8-K of 2009-05-29 are dated facts of
  their own; DURABLE; parts of the filings were not read (retro/README.md, "JPM", lists them). From 2010: FY08 is restated to $0.88
  by the Q4 2009 supplement (a `restates` field) and FY09 is $2.32; FY05-FY07 keep the company's pre-revision figures (a seam); the
  supplements print no figure excluding merger costs from Q1 2011, so FY11 $4.48 and FY12 $5.20 are GAAP; Q1 2012 is restated twice
  (its 10-Q for nonperforming assets, the Q2 2012 release for the synthetic credit portfolio; `restated` is a list); dividends $0.25
  (2011-03-18), $0.30 (2012-03-14) and $0.38 only from the first filing that states it as declared (2013-07-12); nine Friday releases
  are dated their own day; BEAR and XBULL are the 2008 trough on every date; FY2004 kept moves 102 of 209 classes, the signals 123
  (retro/README.md, "JPM 2010-2013"). From 2014: GAAP every year (FY13 $4.35, FY14 $5.29, FY15 $6.00, FY16 $6.19;
  two releases print a quarter without significant items, none a full year); the affordable housing accounting (2015-01-01) revises
  2011-2014 from the filing that first prints each figure: FY2014 revenue from the Q4 2015 supplement (`restates_revenue`), 2011-2014
  from the FY2015 10-K, 2010 kept (a seam); the outlooks are components only (net interest income, managed noninterest revenue, adjusted
  expense), so nothing is derived (the MSFT segment rule); each declared dividend ($0.40-$0.56) from the warrant-adjustment or CCAR 8-K
  that first states it, intentions unused; Q3 2015 released after the close (dated 2015-10-14); between a Q4 print and its 10-K the
  history holds eleven years, which holds most of the 13 FAIR dates; RICH on 195 of 208 dates, as BEAR stays FY2008's -80.1%/yr
  (retro/README.md, "JPM 2014-2017"). From 2018: FY2017 is the company's $6.87 excluding significant items (the Tax Act and a
  legal benefit; GAAP $6.31), from the Q4 2017 release in every vintage that holds it; FY2018-FY2020 are GAAP; FY2017 and FY2019 revenue are
  restated from the Q4 supplements that first revise them (`restates_revenue`); the Q3 2020 10-Q restates the quarter's nonperforming
  assets (`restated`); the outlooks stay components (the MSFT segment rule); dividends $0.80 (2018-10-05), $0.90 (2019-10-15), $1.00
  (2021-10-13); FY2008 leaves BEAR on 2018-03-02 (FY2007 leaves the ten years) and the history on 2019-02-27; CRYPTO (live 2020-10-21,
  scoped to banks) joins the watch list from its live date on the 10-K's own cryptocurrency sentence (`crypto_quote`, text only, the SO
  encoding); this batch was decided in the session that wrote the 2008-2017 findings, disclosed (retro/README.md, "JPM 2018-2021") From 2022:
  FY2024 is the company's $18.22 excluding significant items (the Visa gains among them; GAAP $19.75), from the Q4 2024 release in every
  vintage that holds it, as FY2017; FY2021-FY2023 and FY2025 are GAAP; the 10-Ks give three years of selected data from FY2021, so
  earlier years keep the latest 10-K that reported them; FY2020 revenue is restated by the Q4 2021 supplement (`restates_revenue`) and
  Q4 2024's nonperforming assets by the FY2024 10-K (`restated`); First Republic, the Visa and equity gains and the 2024 tax-credit
  accounting are in the figures as published; the outlooks stay components; dividends $1.05 to $1.65, each from the supplement that
  first states it; CRYPTO stays on the watch list on the FY2025 10-K's tokenized-securities and stablecoin words, and GENAI is out of
  scope (its registered scope names no bank); the CRYPTO line names the 10-K in force (a text fix that corrected six 2021 models); the
  last date is 2026-11-13 (retro/README.md, "JPM 2022-2026").
  V (Visa) is the class A common stock, NYSE: V, from its 2008-03-19 listing (prices as traded: the 2015 four-for-one split undone);
  the fiscal year ends on September 30. Of 2008-2009 only 2009-10-29 to 2009-12-31 (10 dates) can be built: Visa U.S.A. was a
  non-stock company, so FY2008 is the first year with EPS, and FY2008 is excluded as a distorted year (the AAPL test: the $1,457M
  covered-litigation reserve exceeds its $804M net income after tax) with no figure excluding only one-offs (the adjusted $2.25 also
  removes recurring step-up amortization: the NKE FY2007, AVGO and PFE rule), so no year is in the history until the Q4 FY09 print
  adds FY2009 (GAAP $3.10); the 32 weeks from the listing and the 52 after the Q4 FY08 print are the owner's call (an EPS anchor, or
  FY2008 at $2.25: that call flips all 10 built dates from RICH to CHEAP or FAIR). EPS is GAAP diluted class A; BASE is the fiscal-year
  net revenue range (FY2010 11-15%, "at the lower end" in the note), the EPS growth bound ("greater than 20%") gives no field, and the
  margin words no step; the bounds rule applies (FY2009 alone); rule T is on Visa U.S.A. 2002-2007 and Visa Inc. 2008 as published,
  nothing pro forma; the signals are revenue, the share of gross revenues kept after client incentives, opex excluding the litigation
  line, receivables and the operating margin; DURABLE, no live theme (retro/README.md, "V"). From 2010: EPS is the company's figure
  excluding only one-offs where published (FY10 $3.91 and FY11 $4.99 without the Visa Europe put-option gains, FY12 $6.20 without the
  $4.1 billion covered-litigation provision and two tax items; FY09 and FY13 GAAP); FY2009's diluted shares are restated to 759M by the
  Q4 FY10 release (`restates`); each outlook field comes from the latest print that gives it in numbers (revenue 11-15% for FY2010 and
  FY2011, FY2012 in words so the latest quarter stands, FY2013 "Around 13%" from Q3 FY13; operating margin "About 60%" for FY2011-FY2013,
  a guided step; EPS "Around 20%" for FY2013 from Q2 FY13, $7.44 on FY12's $6.20, bounds and words otherwise no field); Q3 FY12's
  operating margin excludes the provision as the release does (`op_one_off_m`, year-ago quarters included); the fiscal 2011 net
  presentation and CyberSource are in the growth rates as published; FY2008's exclusion still moves 78 of the 209 classes
  (retro/README.md, "V 2010-2013"). From 2014: the four-for-one split is effective on Yahoo's split date, 2015-03-19 (`splits`, the GOOG
  and NVDA basis helper), each history figure on the basis of its own filing (the Q4 FY15 release restates FY14 to $2.27); EPS is the
  company's figure excluding only one-offs every year (FY14 $9.07, FY15 $2.62, FY16 $2.84, FY17 $3.48: the covered-litigation provision,
  the put-option revaluations, the Visa Europe acquisition items, severance and tax remeasurements, the deferred tax elimination and the
  charitable contribution); revenue ranges in constant dollars feed BASE with their stated currency effect in the bridge only
  (`revenue_fx`; FY2014 10-11% then 9-10%, FY2016 7-8%, the Q3 FY16 Europe increment in the note), nominal ranges convert by their stated
  currency effect (`revenue_nominal`; FY2017 17.0-19.5%, 18.0-20.5%, 22%), the EPS ranges and levels are numbers (FY2014 17.5-18.5% at its
  midpoint, FY2017 "approximately 20%" on the adjusted $2.84); the opex signal leaves out the operating one-offs the releases' adjusted
  expenses exclude (`opex_one_off_m`); Visa Europe is in the prints as published from Q4 FY16; RICH on all 208 dates (retro/README.md,
  "V 2014-2017"). From 2018: EPS is the company's figure excluding only one-offs to FY2019 (FY18 $4.61 without the Tax Act
  items, the covered-litigation provision and the Visa Foundation donation; FY19 $5.44 without the $370M provision) and GAAP from FY2020
  ($4.89, $5.63), as the fiscal 2020 non-GAAP methodology also removes equity investment results and acquired-intangible amortization,
  which recur; the FY2020 10-K's recast FY18-FY19 figures are unused, so FY18-FY19 keep the FY2019 10-K's (a seam that sets BEAR at
  FY2020's -10.1%/yr from 2020-10-29; the largest EPS call of the batch); every outlook is words (FY2018-FY2020) or withdrawn and not
  given (from the Q2 FY20 release: `withdrawn` on a guide, a field only from guides after the year's last withdrawal), so BASE is the
  latest quarter's revenue growth on every date; the March 2020 Item 7.01 8-Ks give no field and are not encoded (text only); each
  vintage holds the ten fiscal years to the latest one (FY2009 leaves with the FY2019 10-K); ASC 606 from FY2019 without restatement (a
  seam); operating one-offs to Q4 FY19 only; CRYPTO (live 2020-10-21, scoped to payments networks) joins the watch list from its live
  date on the 10-Ks' own words (`crypto_quote`, the JPM encoding), with a factor pair that nets to zero from the FY2021 10-K, which names
  Visa's own crypto offering (`crypto_own_quote`); RICH on 199 of 209 dates, FAIR on the 10 after the Q4 FY21 print (retro/README.md,
  "V 2018-2021") From 2022: GAAP EPS every year (FY22 $7.00 to FY26 $12.32; the non-GAAP figures still remove recurring
  investment results and amortization), FY2017-FY2019 kept at the company's figures (the seam, so BEAR stays FY2020's -10.1%/yr; GAAP
  throughout moves 88 classes, the batch's largest EPS call); no outlook in numbers: the Q4 FY23 release's FY2024 table is words, and the
  Q1-Q4 FY24 releases point to an earnings presentation on the website, not filed (`outlook_elsewhere`, quoted in the guide line, no
  field), so BASE is the latest quarter's revenue growth on every date; litigation provisions stay in the margin; dividends $0.45 to $0.78
  from the Q4 releases; CRYPTO stays on the watch list on each 10-K's words, its factor pair only where a 10-K names Visa's own offering
  (FY2025, FY2026), and GENAI is out of scope; the last date is 2026-11-13 (retro/README.md, "V 2022-2026").
  SPGI is The McGraw-Hill Companies, Inc., NYSE: MHP, in 2008-2009 (McGraw Hill Financial from 2013, S&P Global from 2016): SPGI is only
  the series key and Yahoo's symbol, the models print MHP (the BKR encoding), and later McGraw-Hill and S&P names are on the anachronism
  list. Yahoo's 1057:1000 factor of 2026-07-01 is the Mobility Global distribution, not a split: it follows every built date, so Yahoo's
  close times it is the price as traded, and the builder refuses later dates until it is encoded (the `distributions` rule). EPS is diluted
  EPS from continuing operations before the extraordinary item and the cumulative adjustment, from each 10-K's Eleven-Year Financial Review
  (one basis for eleven years); no filing publishes a figure excluding only one-offs on that basis (the FY1998-FY1999 10-Ks' figures
  predate the 2003 restatement), so none is adjusted and none excluded, and 2001's restructuring sets BEAR. The guides: FY2007 in words
  (no field), FY2008 as growth of 3-5% on FY07's $2.94 without the two items the guide excludes ($2.99), then ranges, FY2009 ranges; revenue
  only by segment for 2007-2008 (components: no total derived, so BASE is the latest quarter's reported growth) and consolidated for 2009;
  signals Financial Services and Education revenue, revenue, diluted EPS and the segment margin, as reported; DURABLE (the risk factor
  "Cyclical Nature of Customers' Businesses" is the customers' adoption cycle); no live theme (retro/README.md, "SPGI"). From 2010:
  each year from the latest filing that reports it (the FY2009 eleven-year review, the FY2010 five-year review, the FY2011 and FY2012
  10-Ks' continuing operations without Broadcasting, then without McGraw-Hill Education, and the FY2012 10-K/A of 2013-03-20 as a vintage
  of its own), seams as published (2007 with Education beside 2008 without it sets BEAR from 2013-03-01); EPS is the company's figure
  excluding only one-offs where a release on the same basis prints it (2009 $2.37, 2010 $2.69/$2.68, 2011 $2.91/$2.09, 2012 $2.75),
  GAAP otherwise; releases that republish a year on a new basis restate it until the next 10-K (`restates`); the EPS guides are ranges
  (words keep the range), revenue is never guided in numbers (2013's "high single-digit" is words), so BASE is the latest quarter's
  growth as reported; dividends from each 10-K ($0.235 to $0.28; the 2012 special dividend is not a rate); the Financial Services line
  is the releases' Standard & Poor's (S&P Ratings) and McGraw-Hill Financial (S&P Capital IQ, S&P Dow Jones Indices) less the royalty
  elimination (`fs_parts`); Education is n/r from the Q4 2012 release through `spgi2_engine.py.tmpl`, the None-tolerant copy (the BKR
  `bkr3` encoding); McGraw Hill Financial, Inc. from 2013-05-06 and NYSE: MHFI from 2013-05-14 (`company_names`, `listings`); DURABLE
  (the FY2009-FY2011 10-Ks' "Our education businesses operate in a cyclical environment" is the adoption cycle); this batch was
  decided in the session that wrote the 2008-2009 findings, disclosed (retro/README.md, "SPGI 2010-2013").
  From 2014: McGraw Hill Construction is discontinued and the 8-K of 2014-11-05 recasting FY2013 without it is a vintage of its own (the
  MSFT recast rule); the company's figures excluding only one-offs stand for 2013-2015 (FY2014 $3.88 against GAAP $(1.08), the legal
  settlements); from 2016 the adjusted figures and guides also remove deal-related amortization, which recurs, so FY2016 is GAAP ($7.94),
  the FY2016 guides feed nothing (`eps_guide_amort`, guide line only: FY15's $4.53 stands) and FY2017 uses the GAAP ranges; FY2017's
  "unchanged" reported revenue is 0% (the "flat is 0" rule) and its later words leave it standing; the Financial Services line keeps
  the old scope, with Market Intelligence from its own row inside Market and Commodities Intelligence; a year-ago loss measures EPS growth
  on its absolute value (the CAT rule); S&P Global Inc. from 2016-05-02 and NYSE: SPGI from the S-3 of 2016-06-29 (dated 2016-06-30);
  the 2007-2008 Education seam sets BEAR on every date (the batch's largest call); built in a new session without opening the 2008-2013
  outcomes or findings (retro/README.md, "SPGI 2014-2017").
  From 2018: GAAP every year (FY17 $5.78 with the Tax Act charge, FY18 $7.73, FY19 $8.60, FY20 $9.66); the GAAP ranges are the guides
  (the Kensho and Investor Day 8-Ks of 2018 included), and FY2021 has none until the Q3 2021 release, so FY20's $9.66 stands to 2021-10-22;
  the Investor Day's FY2018 GAAP operating margin guide (44-45%) is method r2's guided margin step from the FY2017 10-K's 43.05%
  (`op_margin_guide`); four segments from Q1 2018, the Financial Services line their Ratings, Market Intelligence and Indices, Corporate
  revenue (Kensho) outside it (`other_k`); the Education seam leaves BEAR on 2018-02-12, after which BEAR is GAAP 2016-2017's -27.2%/yr;
  RICH on 206 of 209 dates; decided in the session that scored 2014-2017, disclosed (retro/README.md, "SPGI 2018-2021").
  From 2022: GAAP every year still (FY21 $12.51 to FY25 $14.66; each 10-K gives three years, Item 6 being reserved); IHS Markit
  (merged 2022-02-28) is in the figures as published, so BASE runs +39-44% on the merger quarters' reported growth (2022's "more than
  40%" and "more than 30%" are bounds, no field); the March 2022 guidance was never filed and the 2022-06-01 suspension is a withdrawal
  (`withdrawn`); from 2023 the GAAP reported revenue ranges feed BASE and the GAAP margin guides are the guided step, as a level on the
  prior year's GAAP margin (2023, 2025) or as the expansion itself (`op_margin_step_bp`, 2024 and 2026); FY2023 and FY2026 have no GAAP
  EPS guide until April and July; the 2026-07-01 Mobility Global spin-off is a distribution (`distributions`, the CMCSA code), the
  history keeping Mobility until a GAAP filing restates it (the pro forma statements add nothing) and FY2026 from the Q2 2026 release's
  continuing-operations guide; GENAI is on the watch list from the FY2023 10-K (text only, the GOOG rule); RICH 163, FAIR 67, CHEAP 25
  of 255 dates; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "SPGI 2022-2026").
  CB is ACE Limited, NYSE: ACE, in 2008-2009 (Chubb Limited from 2016): CB is only the series key and Yahoo's symbol for ACE's history, the
  models print ACE (the BKR and SPGI encoding), and "Chubb Limited" is on the anachronism list. The Chubb Corporation, which traded as CB in
  2008-2009, is a different company and is not this series (its own ticker and a non-Yahoo price source would be the owner's call). The first
  insurer: revenue is total revenues as the statement of operations adds them (realized gains and losses in); EPS is GAAP diluted before the
  cumulative effect, as the company's "income excluding net realized gains (losses)" also removes recurring realized gains and losses (the
  NKE FY2007, AVGO, PFE and V rule; FY08 $3.53 against the company's $7.72, the series' largest call, 52 classes); FY2002 is excluded by
  the AAPL test (the $354M asbestos charge against $100M), so the history and the P/E window start with FY2003, and FY2005 is kept with its
  listed catastrophe and A&E items summed against its realized gains ($976M against $1,029M; charges alone would exclude it, 46 classes);
  the FY2007 "Earnings per Common Share" range is the FY2007E anchor as published, the FY2008 operating income range feeds nothing (the
  SPGI eps_guide_amort rule) and net premiums earned guides are components (the MSFT segment rule), so BASE is the latest quarter's revenue
  growth less net share issuance; fiscal 1996-1998 ended September 30 (the BKR transition rule, rule T only); signals are net premiums
  earned, the combined ratio, investment income, book value per share and the pre-tax margin; CYCLICAL on the 10-Ks' own "historically
  cyclical"; dividends in dollars as each filing states them after the Swiss Continuation; CHEAP 51, FAIR 6, RICH 48 of 105 dates (RICH on
  every date from the Q4 2008 print) (retro/README.md, "CB"). From 2010: GAAP still (FY09 $7.55, FY10 $9.11, FY11 $4.65, FY12 $7.89;
  the company's operating figures also remove realized gains and losses), each year from the latest filing that reports it, with two
  restatements from the release that first prints each (`restates`, now in `build_cb.py`): the two-class method of ASC Topic 260 (FY08
  $3.50 from the Q4 2009 release, FY05-FY08 from the FY2009 10-K) and the deferred acquisition cost accounting adopted 2012-01-01 (FY11
  $4.52 from the Q4 2012 release, FY08-FY11 from the FY2012 10-K), earlier years as first published (seams); the Q1 2012 supplement's
  restated 2011 net income is not made a per-share figure; every guide is operating income per share, so none feeds a field and the last
  full year's GAAP EPS stands; no revenue guide, so BASE is the latest quarter's revenue growth less net issuance (+34.4% on Q4 2009
  against 2008's realized losses); dividends $0.33 to $0.51 from the first filing that states each (the 2011 rate from the Q2 2011 10-Q,
  the 2012 increase from the FY2011 10-K: the meeting 8-Ks give votes only); CYCLICAL, no live theme; FY11's $4.65 makes all 52 dates
  from the Q4 2011 print RICH (the operating basis too; it moves 79 classes, mostly 2011's to RICH); CHEAP 48, FAIR 68, RICH 93 of
  209 dates; decided in the session that scored 2008-2009, disclosed (retro/README.md, "CB 2010-2013"). From 2014: GAAP still (FY13 $10.92,
  FY14 $8.42, FY15 $8.62, FY16 $8.87; the operating figure also removes realized gains and losses and, from 2016, the recurring fair value
  amortization), no restatement; no guide in any filing (the operating ranges end with Q3 2013; run rates and call guidance feed nothing),
  so the last full year's GAAP EPS stands on every date and BASE is the latest quarter's revenue growth less net issuance; the ten years to
  the latest one (FY2003 and the FY2002 note leave with the FY2013 10-K, FY2005 with the FY2015 10-K); The Chubb Corporation, acquired
  2016-01-14, is in the figures as published (BASE +56-75% on Q1-Q4 2016: every one of the 51 CHEAP dates rests on it, the batch's largest
  call; pro forma and "as if" figures unused); Chubb Limited, NYSE: CB, from the 8-K of 2016-01-15 (`company_names`, `listings`, the SPGI
  encoding, now in `build_cb.py`); the P&C combined ratio from the supplement; dividends $0.63 to $0.71, each from the first filing that
  states it; CYCLICAL, no live theme's scope names insurance; a text-only leak in the FY2009-FY2011 vintages' notes (later years' realized
  gains) found and corrected (157 models, one comment line); built in a new session without opening the 2008-2013 outcomes or findings
  (retro/README.md, "CB 2014-2017"). From 2018: GAAP still (FY17 $8.19 with the 2017 Tax Reform's $450M one-time benefit, as no
  filing publishes the year excluding only it; FY18 $8.49, FY19 $9.71, FY20 $7.79 with the $1,193M after-tax COVID-19 charge read as a
  catastrophe loss, which moves 13 classes of 2021); the FY2020 10-K gives three years (Item 6 "Not required."); no guide in any filing; the
  ten-year roll moves BEAR from FY07-FY08 to FY10-FY11 (2018-02-23) and FY13-FY14 (2021-02-26); dividends $0.73 to $0.80 from the Q2
  10-Qs; RICH on 200 of 209 dates (FAIR 3, CHEAP 6 in March-May 2020); decided in the session that scored 2014-2017, disclosed
  (retro/README.md, "CB 2018-2021") From 2022: GAAP still where no filing publishes the year excluding only a one-off (FY21 $19.27, with
  $3,023M of after-tax realized gains, anchors 48 CHEAP dates of 2022; FY22 $12.55; FY25 $25.68); FY23 $19.06 and FY24 $22.56 are the
  company's "Net income excluding tax benefit" (the Bermuda deferred tax benefits; GAAP $21.80 and $22.70, the ACN, UNP 2005, LMT and JPM
  rule; 44 classes); the LDTI restatement (FY21 $19.24, FY22 $12.39) from the Q1 2023 supplement, the first filing that prints it (the
  print-level `restates` of LMT, PFE and CAT, now in `build_cb.py`); market risk benefits in total revenues as the statement adds them;
  Cigna's Asian business (2022-07-01) and Huatai at 100% (2023-07-01) as published, EPS on Chubb net income; no guide in any filing; BEAR
  moves to FY21-FY22 (-34.9%/yr, then -35.6% adjusted); dividends $0.83 to $1.02 from the Q2 10-Qs; CHEAP 82, FAIR 94, RICH 79 of 255
  dates; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "CB 2022-2026").
  LLY (Eli Lilly and Company, NYSE: LLY) EPS is GAAP diluted EPS from continuing operations before extraordinary items and accounting
  changes, each year from the latest filing that reports it (PCS discontinued from the FY1998 10-K; 2005 at $1.83 before its cumulative
  effect): the company's adjusted, pro forma adjusted and pro forma non-GAAP figures also remove acquired in-process research and
  development, which recurs (2001, 2002, 2004, 2007, 2008), and add ICOS and ImClone pro forma, so they are shown only (the NKE FY2007,
  PFE and BMY rule); no year to 2007 is distorted (2004 the near case at 59%), FY2008 ($(1.89), a loss) is excluded as the latest year
  (the BMY FY2015 encoding: its own days leave the window, FY2009 is current from the Q4 2008 print); the FY2007 10-K/A of 2008-10-21
  (balance sheets only) is a vintage of its own; current-FY EPS is the reported range's midpoint (the 8-K of 2008-03-13 included), and a
  range whose midpoint is a loss has no P/E, so the 8-K of 2008-12-11's FY2008 loss guide is read as no numeric guide and FY07's $2.71
  stands (decided here); revenue is guided in words, so BASE is the latest quarter's growth ex-FX as each release states it (Q4 2008's
  "essentially flat" is 0); the PFE signal set with Lilly's own rule-T thresholds, company-wide U.S. and outside-U.S. growth from the
  release from Q4 2008, from each 10-Q's date for Q2 2007-Q3 2008 (`geo_later`, the PEP servings rule) and n/r for Q4 2007; dividends
  from the 10-Ks; DURABLE, no live theme; CHEAP and BUY on all 105 dates, robustness 8 of 8, and no tested encoding moves a class; a
  self-text scan (each fact's words, figures and years in a filing by its own date) caught and corrected a first-draft leak in the
  vintages' notes (retro/README.md, "LLY"). From 2010: the FY2009-FY2012 vintages are GAAP every year ($3.94, $4.58, $3.90, $3.66; 2012's
  only listed benefit, the $.43 Amylin income, is under its EPS without it) and FY2008 stays excluded; revenue is the FY2009 10-K's total
  revenue (EITF 07-1), FY2008's restated from the Q4 2009 release on four dates (`restates_revenue`, the JPM encoding), and 2005 stays at
  $1.83 before its cumulative effect (the FY2009 10-K's $1.81 is after it); the reported EPS ranges are used as published (FY2010's
  "excluding the potential impact of health care reform" until Q1 2010, the Amylin income in FY2012, the exenatide income and 2012's R&D
  tax credit in FY2013; the 8-K of 2012-01-05's FY2011 range on four dates), the non-GAAP ranges shown with their own reason (`adj_why`);
  revenue is guided in words to FY2011 (BASE the latest quarter ex-FX) and in dollars for FY2012-FY2013, read as growth on the last full
  year (`rev_guide_usd_b`, the BMY code: -10.2% to -6.1%, then -0.0% to +3.5%); the mid-term floors through 2014 add nothing; every
  release states the U.S. split; dividends $0.49 from the 10-Ks, repurchases text only; DURABLE, no live theme; CHEAP and BUY on all 209
  dates, which rest on the ten-year window (a five-year one makes 106 dates from 2011-12-30 RICH); decided in the session that scored
  2008-2009, disclosed (retro/README.md, "LLY 2010-2013").
  From 2014: the FY2013-FY2016 vintages are GAAP every year ($4.32, $2.23, $2.26, $2.58; each over half the non-GAAP figure, which also
  removes recurring in-process research and development and, from 2015, amortization), FY2008 still excluded; the reported EPS ranges are
  used as published, one-offs in, the guidance 8-Ks' updates of the current year included (FY2014 $2.15-2.23 from 2015-01-07, FY2015
  $2.28-2.33, FY2016 $2.57-2.67, FY2017 $1.56-1.66), so FY17E falls to $1.78 and $1.61 against a non-GAAP $4.15-4.25 (the CoLucid and
  streamlining charges); revenue is guided in dollars every year, read as growth on the last full year (FY2014 -16.9% to -14.3% after the
  Cymbalta and Evista U.S. expiries); Novartis Animal Health (2015-01-01) in the figures as published; a Friday release (Q4 2014) dates its
  own week; the dividend rates $0.50 and $0.51 from the Q4 2014 and Q4 2015 releases that first state them (LLY's first `dividends`
  facts), $0.52 from the FY2016 10-K; no builder change; DURABLE, no live theme; CHEAP and BUY on the 4 dates of January 2014 (FY13E),
  RICH and AVOID on the 205 from the Q4 2013 print, as the window median stays 12.7x (the 2009-2013 regime holds most of its days) while
  the FY14E-FY17E guides trade at 19-54x; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "LLY 2014-2017").
  From 2018: FY2017 ($(0.19), a loss on the U.S. tax reform charge; $(0.08) from continuing operations) is excluded like FY2008, its days
  out of every window ("ex-FY17"); Elanco Animal Health is consolidated to its 2019 disposition, and the 8-K of 2019-10-24 recasting the
  FY2018 10-K without it is a vintage of its own (2014-2018 from continuing operations, a seam with 2013's animal health that sets BEAR at
  -53.5%); EPS is from continuing operations wherever reported, so the FY2019 guides are the continuing-operations ranges ($4.64-4.76), not
  the reported totals with the Elanco gain ($8.57-8.69, the batch's largest call: 39 classes); the Elanco-free FY2019 revenue guide is read
  against FY2018 with Elanco until the recast (the LOW 2011 and PFE rule; no class either way); the FY2020 10-K has no Item 6, so 2018-2020
  come from its statements (the ACN FY21 rule); the January 2018 dates keep FY17E $1.61; dividends $0.5625-$0.85 from the 10-Ks; the Q1 2018
  release's figures come from its exhibit's text layer (slide images); DURABLE, no live theme; RICH 168, FAIR 39, CHEAP 2 of 209 dates (the
  window's median rising from 12-13x to 23-27x in 2019 as the 2009-2013 regime leaves); decided in the session that scored 2014-2017,
  disclosed (retro/README.md, "LLY 2018-2021").
  From 2022: the FY2021-FY2025 10-Ks are GAAP every year ($6.12, $6.90, $5.80, $11.71, $22.95; Item 6 reserved, three years from each
  statement; the FY2025 10-K's rounded millions replace the earlier exact figures), FY2017 still excluded; the company's non-GAAP measures
  keep acquired IPR&D from Q1 2022 (the 8-K of 2022-04-14) but still remove amortization, so GAAP stands; the reported EPS ranges are used
  as published, acquired IPR&D charges in (FY23E $6.05 after Q3 2023), and FY2026 is guided on a non-GAAP basis only, so FY25's $22.95
  stands (the rollover rule, the BMY FY2024 encoding; a text-only builder change, "non-GAAP only"); revenue guided in dollars every year
  (+18% to +42%), the 8-K of 2025-01-14's "approximately $45.0 billion" a point for FY2024; from Q1 2022 the releases state U.S. revenue to
  $0.01B (then $0.1B), so no million-level identity; dividends $0.98-$1.73 from the 10-Ks; DURABLE, no live theme (GLP1 is Lilly's own
  market); Foundayo and Onswik join the anachronism list; RICH and AVOID on all 156 dates to 2025-01-31, CHEAP and BUY on the 52 of the
  FY2025 guide, CHEAP 35, RICH 5, FAIR 2 in 2026; the CHEAP calls move with the signals at BEAR (59 dates); built in a new session without
  opening the 2008-2021 outcomes or findings (retro/README.md, "LLY 2022-2026").
  UNH (UnitedHealth Group Incorporated, NYSE: UNH), the first health benefits company: EPS is diluted EPS, each year from the latest filing
  that reports it (2002-2006 as the FY2006 10-K restates them for the stock option review under FAS 123R; 2001 and earlier as first
  published, a seam), at the company's figure excluding only one-offs where a filing on the same basis prints it (1998 $1.31 without the
  realignment and other charges, GAAP a loss; 1999 $0.79; 2000 $1.05; FY07 $3.50 without the IRS Section 409A charges; FY08 $2.95 without
  the settlements, severance and the Nevada gain, each from its Q4 release in every vintage), per-share facts restated for the 2000, 2003
  and 2005 splits after their own filing (`splits`, the shared on_basis helper); current-FY EPS is the guide midpoint, at the company's figure
  where a guide is given with and without announced items; revenue is guided in dollars, read as growth on the last full year (no
  next-quarter revenue guide); the Q1 and Q2 2008 outlook schedules' operating margins are method r2's guided step, and the 8-K of
  2008-07-02's is derived from its guided earnings from operations and revenues (decided here); the Q2 2007 print is restated by its 10-Q
  from 2007-08-06 (`restated`); the signals are premiums, the medical care ratio, fees (services and products), the operating cost ratio and
  the operating margin, with UnitedHealth's own rule-T thresholds over 1997-2006; DURABLE (no 10-K calls the business cyclical), no live
  theme; dividends $0.03 a year from the 10-Ks; CHEAP and BUY on all 105 dates, robustness 8 of 8, and no tested encoding moves a class;
  OptumRx, OptumInsight, UnitedHealthcare Community & State, Optum360 and OptumCare join the anachronism list (retro/README.md, "UNH").
  From 2010: GAAP every new year (FY09 $3.24 to FY12 $5.28; no filing prints an EPS excluding one-offs, so 2010's $200M Ingenix
  charges stay in), 2007 and 2008 kept at the company's figures; the reported EPS ranges as published (the Q1-Q3 2011 ranges with the
  estimated Penn Treaty assessment in, no range without it is published); revenue guided in dollars every year ("approaching" a level,
  "to exceed" a bound, no field); the guided margin step from the Q1 2010 schedule (6.6%-7.1%) and derived from the Q1 2011 schedule's
  earnings from operations range and revenue (7.28%, BASE -5.8% for the rest of 2011), none for FY2012-FY2013; the 8-K of 2011-05-23
  (a segment recast) and the preliminary 8-K of 2012-10-09 add nothing; dividend rates $0.50 to $1.12 from the Q2 releases that first
  state them (`dividends`, annual rates passed around the split helper); Amil (2012-10-26) in the figures as published; DURABLE; CLOUD
  (live 2012-10-30) out of scope, every live theme's scope quoted from 2012-11-02 (the CB wording); CHEAP 185, FAIR 24 (from
  2013-07-12, as the window's median falls to 11.4x and the EPP floor to 9x), and no tested encoding moves a class (a five-year window
  moves 154, the signals at BEAR 51); decided in the session that scored 2008-2009, disclosed (retro/README.md, "UNH 2010-2013").
  From 2014: GAAP every new year (FY13 $5.50 to FY16 $7.25), as the releases' adjusted EPS (from Q4 2015) also excludes the recurring
  amortization of acquisition-related intangibles; the GAAP guide ranges as published (the Catamaran costs of 2015 and the exchange losses
  of the 8-K of 2015-11-19 in), the GAAP $7.10-7.30 standing through the Q1 2016 release (adjusted range only); FY2016 is $7.48 in the Q4
  release and $7.25 in the 10-K (the $350M Penn Treaty assessments), and the Q4 2016 print is restated by the 10-K (`restated`, lines as
  its year less the nine months); the Q4 2015 pharmacy fulfillment reclassification is used as each release shows the year-ago quarter;
  revenue guided in dollars every year, Catamaran in as published; no guided margin step; dividend rates $1.50 to $3.00 from the Q2
  releases; DURABLE; the FY2015 and FY2016 10-Ks' "cloud-enabled collaboration" (an OptumInsight offering) leaves CLOUD out of scope
  (`cloud_words`, text only); RICH 192, FAIR 16 (2014-01-10 to 2014-04-11, 2016-02-05, 2016-02-12) against a ten-year median of 11.3x;
  built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "UNH 2014-2017").
  From 2018: GAAP every year (FY17 $10.72 with the $1.22 Tax Reform benefit, as no filing prints a per-share figure excluding only it,
  the batch's EPS call; FY18 $12.19 to FY20 $16.03); the GAAP guide ranges as published ("to approach" a level, the FY2021 ranges with
  the potential COVID-19 effects in, the FY2020 range "maintained" through COVID-19); revenue guided in dollars only in the conference
  outlook releases; no guided margin step; the FY2020 10-K has no selected data, so 2018-2020 come from its statements; 2008 leaves the
  history with the FY2018 10-K, so BEAR is the 0% cap from 2018-02-14 and XBULL the 2015-2017 run (+33.6%/yr); dividend rates $3.60 and
  $4.32 from the Q2 releases, $5.00 and $5.80 from the Q2 10-Qs; DURABLE; the FY2020 10-K no longer names cloud (`cloud_dropped`, text
  only); 53 dates carry a false calendar-year warning (the 0.2081 tax rate); RICH 180, FAIR 22, CHEAP 7 (the window's median rising
  from 11.3x to 18.0x); decided in the session that scored 2014-2017, disclosed (retro/README.md, "UNH 2018-2021").
  From 2022: GAAP every year (FY21 $18.08 to FY25 $13.23; FY2024's $15.51 carries the Brazil sale and the cyberattack costs, which leave
  it above half the year's EPS without them, so no year is distorted, and its -35.0% is BEAR from 2025-01-17); the GAAP guide ranges as
  published, one-offs in ($17.60-18.20 to $15.50-15.75 for FY2024; the January 2024 affirmation without the Brazil sale keeps $26.20-26.70,
  the ACN rule); the 8-K of 2025-05-14 suspends the outlook (`withdrawn`, the SPGI and V encoding, new in this builder), and "at least",
  "greater than" and "more than" are one-sided bounds, no field (`eps_bound`, text only), so FY24's $15.51 and FY25's $13.23 stand until
  the Q2 2026 range; the Q2 2025 schedule's 4.8%-5.0% and the Q4 2025 table's ~5.5% are guided margin steps (BASE -52.6% from 2025-07-30,
  +35.8% from 2026-01-28); revenue guided in dollars to FY2025, FY2026 as a bound; dividend rates from the Q2 10-Qs ($6.60, $7.52, $8.40,
  $9.28) and the Q2 2025 release ($2.21 a quarter); DURABLE, no live theme (GENAI and GLP1 out of scope; the FY2023-FY2025 10-Ks' AI words,
  `ai_words`, text only); 51 dates carry a false calendar-year warning (the 0.2052 tax rate); RICH 158, CHEAP 52, FAIR 45; the adjusted-EPS
  reading moves 65 classes, the suspension 36, the margin steps 36; built in a new session without opening the 2008-2021 outcomes or
  findings (retro/README.md, "UNH 2022-2026").
  CRM (salesforce.com, NYSE: CRM) runs from its 2004-06-23 listing (the window rule; prices as traded, the 2013 four-for-one split undone);
  the fiscal year ends on January 31. EPS is GAAP diluted EPS (the releases print GAAP only from Q4 FY07), except FY2006 at the company's
  $0.181 without the tax valuation allowance reversal and the lease recovery (Q4 FY06 release; GAAP $0.24); fiscal 2000-2003 are losses
  and FY2004 is excluded by the mirror test (its $3,445K lease recovery against $794K of pre-tax income without it), taking the years
  before it, so the history starts with FY2005; FY2007's $0.00 has no P/E (the F rule) and is excluded as the latest year, then a gap;
  current-FY EPS is the fiscal-year GAAP range's midpoint (FY2009's with the InStranet acquisition, whose effect recurs); BASE is the
  next-quarter revenue guide, a dollar range, against the year-ago quarter; no margin guide, no dividend; the signals are subscription and
  support revenue, deferred revenue (current and noncurrent), the gross margin, the opex gap and the operating margin, under rule T over
  fiscal 2002-2007 (start-up years in); DURABLE, no live theme (the 10-Ks' cloud computing words are its own model); FAIR on the 8 dates
  before the Q4 FY08 print, CHEAP on the 97 after, BUY on all 105 (retro/README.md, "CRM"). From 2010: GAAP still (FY10 $0.63, FY11
  $0.47), FY2012's $(0.09) excluded as a loss and the latest year (its days out of the window, "ex-FY07 ex-FY12"; the non-GAAP $1.36
  removes recurring items); every FY2012 range from Q1 FY12 and every FY2013 range is a GAAP loss, which has no P/E, so FY11's $0.47
  stands from 2011-05-20 (the LLY 2008 rule; the last positive range instead moves 40 tiers); the Jigsaw 8-K's EPS effect is not a range,
  so $0.58-0.60 stands to the Q1 FY11 range that includes it (4 classes otherwise); guidance in unfiled press releases (2011-03-30,
  2012-06-04) is unused; a fiscal-year revenue guide stated as growth (`rev_guide_pct`) and the convertible notes (`debt_note`) are
  display only; CLOUD (live 2012-10-30) is out of scope, every live theme's scope quoted from 2012-11-02; RICH 134, CHEAP 19 (to
  2010-05-14), FAIR 4 of 157 dates; decided in the session that scored 2008-2009, disclosed (retro/README.md, "CRM 2010-2012").
  From 2013-02-25 CRM is a **reduced-data batch**: SEC's www.sec.gov refused the session's document downloads (no deliverable contact),
  so the facts are only the 10-Qs' and 10-Ks' XBRL company facts (data.sec.gov), each dated by its filing, flagged `reduced_data`;
  no earnings release, guide, other 8-K or 10-K text is in it, and the models say "not in this fact sheet", never "none given". The
  10-Q or 10-K is the print, Q4 is the fiscal year less nine months, subscription and support is total revenues less professional
  services (the tags change meaning in 2015), the 2013-04-18 four-for-one split comes from the price series' event, FY2013-FY2016
  are GAAP losses (excluded, then gaps), FY2017 is GAAP $0.26, and the current year rests on the last full year (FY11's $0.1175,
  then FY17's $0.26); ECOMMERCE, STREAMING and ENERGY_TRANSITION name no software business; RICH on all 261 dates (robustness 8 of
  8), no tested encoding moves a class; redo it from the filings when they can be downloaded (retro/README.md, "CRM 2013-2017").
  From 2018 the same reduced data: ASC 606 from the FY2019 10-K (FY17 $0.46 and FY18 $0.49 restated, FY2016 and earlier a seam), unearned
  revenue for deferred revenue from Q1 FY19 (Q1-Q3 FY19 against pre-606 balances, a seam), total revenues standing in for subscription
  and support from Q2 FY19 (professional services is tagged only in segment detail), two re-accepted filings dated from their filing
  dates (no later date or accession in any text), FY2019-FY2021 GAAP ($1.43, $0.15, $4.38: no item listed as a one-off in the sheet), EV
  and CRYPTO out of scope; the class follows the last full year's EPS: RICH 115, CHEAP 94 (2019-03-08 to 2020-02-28 on FY19's $1.43,
  2021-03-19 on on FY21's $4.38); FY2021 excluded by the mirror test moves all 42 CHEAP dates of 2021 to RICH, the batch's largest
  call; decided in the session that scored 2013-2017, disclosed (retro/README.md, "CRM 2018-2021").
  From 2022 CRM is **full data again** (`reduced_data.full_from` 2022-01-01: SEC served the documents to a generic client name; facts
  marked `full_data`, CR77-CR108, are read only from that day, so 2008-2021 is unchanged): the releases are the prints (subscription and
  support, unearned revenue from the release's roll-forward); the decade's years face the AAPL FY2002 test and its mirror on the items
  the filings list, so FY2017 and FY2019 (valuation allowance releases), FY2020 (the $166M one-time charge), FY2021 (the IPO gains and the
  $2.0B tax benefit), FY2022 (the strategic investments' $0.93) and FY2023 (restructuring) are excluded and stay gaps, FY2018 and
  FY2024-FY2026 kept; the GAAP EPS guide midpoint; the fiscal-year GAAP operating margin guide is a guided step (new for CRM, the ACN
  rule); dividends from 2024-02-29 ($0.40, $0.416, $0.44 a quarter); Salesforce, Inc. from 2022-04-04; GENAI on the watch list from the
  FY2025 10-K (its competitor list names AI vendors; the MSFT and GOOG rule, text only), GLP1 out of scope; RICH 34, FAIR 13 (2022),
  CHEAP 208 (2022-12-02 on); the one-off readings move up to 47 classes, all before 2023-03-03, the margin step 38; built in a new session
  without opening the 2008-2021 outcomes or findings (retro/README.md, "CRM 2022-2026").
  SCHW (The Charles Schwab Corporation, Nasdaq: SCHW), the first securities broker, is a full-data batch: `www.sec.gov` accepted a plain
  client name (no contact address) in its session. Revenue is net revenues, continuing operations (U.S. Trust discontinued from the FY2006
  10-K; the earlier 10-Ks include it, a seam in rule T); EPS is GAAP diluted EPS from continuing operations (no filing publishes a figure
  excluding one-offs on that basis; Q3 2008's $.04 of securities charges stay in, FY08 $1.06); FY2002 is excluded by the AAPL test ($287M
  of excluded items after tax against $117M of continuing income), so the history and the P/E window start with FY2003; no filing guides
  revenue, EPS or a margin (the 2009 expense goal of cuts of 7 to 8% of 2008's spending is a cost component, unencoded), so the last full
  year's EPS stands and BASE is the latest quarter's revenue growth plus the buyback; the earnings 8-Ks were accepted during the session,
  so each print keeps its day, and the Friday Q4 2008 print dates its own week (the UNP Good Friday rule, "released during the session");
  the signals are net revenue, client assets, the expense gap, daily average revenue trades and the pre-tax margin, from the FY2006 10-K's
  own key metrics, with Schwab's rule-T thresholds over 1997-2006; dividends $0.05 and $0.06 a quarter from the 10-Qs that first state them;
  DURABLE, no live theme; CHEAP and BUY on all 105 dates, and no tested encoding but the signals at BEAR (13 classes) moves a class
  (retro/README.md, "SCHW").
  From 2010: the listing moves to the NYSE on 2010-03-05, as the FY2009 10-K states (`listings`, the PEP encoding); EPS stays GAAP every
  year (FY09 $0.68, FY10 $0.38, FY11 $0.70, FY12 $0.69), as the releases' figures excluding the YieldPlus and other charges are net income
  in dollars, never per share (FY2010 kept at $0.38 is the batch's largest call: a derived $0.65 moves 67 of 209 classes); Q1 2010 is
  restated twice, from the 8-K of 2010-04-20 ($172M reserve) and the Q1 2010 10-Q (`restated`, the JPM encoding, now in `build_schw.py`);
  the Q1 2010 and Q3 2013 outlooks are bounds and words ("at least", "mid-$.70s"), text only (`outlook_words`), and two outlook press
  releases were never filed (unused); optionsXpress (2011) and the 2012 preferred stock as published; from 2012-11-02 the "why" quotes every
  live theme's scope; CHEAP 90, FAIR 48, RICH 71 of 209 dates; decided in the session that scored 2008-2009, disclosed (retro/README.md,
  "SCHW 2010-2013").
  From 2014: GAAP every year (FY13 $0.78, FY14 $0.95, FY15 $1.03, FY16 $1.31), as the Q3 2015 to Q4 2016 releases' "EPS Impact of
  Certain Non-Recurring Items" tables give each item's per-share effect, never an EPS without them (the derived FY15 $0.97 and FY16 $1.30
  move 4 classes, the batch's largest call); from Q3 2014 the earnings 8-Ks are accepted after the close and dated the next trading day,
  and the two that land on a Friday (Q2 2015, Q3 2015) meet that Friday's close (the AVGO and CRM rule, now in `build_schw.py`); no guide in
  a range or a level (the Q1 2015 expense outlook is words, `outlook_words`; the March 2015 press release, the February business updates and
  the CFO commentary were never filed, unused); dividends $0.07 from the Q1 2016 10-Q and $0.08 from the FY2016 10-K; FY2003 and the FY2002
  note leave with the FY2013 10-K; from ECOMMERCE's live date the "why" names each live theme's subject, and the FY2015-FY2016 10-Ks' one
  cloud sentence (an accounting standard) is quoted (`cloud_words`, text only); DURABLE, no live theme; RICH 200, FAIR 8 of 208 dates, as
  BEAR stays FY09-FY10's -44.1%/yr and the ten-year median 24-26x; built in a new session without opening the 2008-2013 outcomes or
  findings (retro/README.md, "SCHW 2014-2017").
  From 2018: GAAP every year (FY17 $1.61 with the tax reform charge's $0.03, FY18 $2.45, FY19 $2.67, FY20 $2.12), as no filing prints an
  EPS excluding only one-offs and the releases' adjusted EPS from Q2 2020 also removes the amortization of acquired intangibles, which
  "will continue in future periods" (the AVGO, PFE and V rule; the adjusted FY20 $2.45 moves 23 classes); TD Ameritrade (2020-10-06),
  USAA's Investment Management Company and Wasmer Schroeder are in the figures as published, pro forma unused, so BASE runs +58% to
  +85%/yr on the four acquisition quarters' reported revenue growth (the batch's largest call: BASE at 0% there moves 50 classes); no
  guide in any filing (the business updates the releases cite were never filed, unused; the merger's year-three accretion and the proxy
  supplement's projections are no guide); revenue trades are not reported from the Q1 2020 release (only DATs, display only), so the
  trades signal is n/r and BASE through `schw2_engine.py.tmpl`, the None-tolerant copy (the BKR and SPGI encoding); dividends $0.10,
  $0.13, $0.17 and $0.18 a quarter from the 10-K or 10-Q that first states each; four Friday prints meet their own Friday; CRYPTO (live
  2020-10-21, scoped to banks) stays off the watch list, as no Schwab 10-K names crypto (text only); DURABLE; CHEAP 135, RICH 42, FAIR 32 of
  209 dates; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "SCHW 2018-2021").
  From 2022: Item 6 is reserved, so each 10-K vintage takes three years from the MD&A overview and the statements of income, earlier
  years from the latest earlier vintage (no restatement); GAAP every year (FY21 $2.83, FY22 $3.50, FY23 $2.54, FY24 $2.99, FY25 $4.65), as
  the releases' adjusted EPS also removes the recurring amortization of acquired intangibles (the adjusted figures move 69 classes, the
  batch's largest call; FY2023 without only its restructuring and integration costs 22); the Q1 2023 breakage fee and the Q4 2023 FDIC
  special assessment stay in; no guide in any filing (the business updates and CFO commentary were never filed, unused; the 2023 cost
  savings are a cost component); the 8-K's acceptance dates each print, though from Q1 2023 the release hosts its business update "this
  morning" (the AVGO Q3 FY11 rule; 1 class), and three Friday prints meet their own Friday; dividends $0.20, $0.22, $0.25, $0.27 and $0.32
  a quarter from the filing that first states each; Forge Global (2026-03-02) as published; DURABLE; CLOUD and GENAI out of scope with the
  10-Ks' own cloud and AI words quoted (`cloud_reading`, `ai_words`, text only), and CRYPTO on the watch list from the FY2025 10-K
  (2026-02-27) on its digital-asset words and Schwab's own planned spot crypto trading (`crypto_quote`, `crypto_own_quote`: the JPM and V
  encodings, a factor pair netting to zero); the last date is 2026-11-20; RICH 122, CHEAP 96, FAIR 37 of 255 dates; built in a new
  session without opening the 2008-2021 outcomes or findings (retro/README.md, "SCHW 2022-2026").
  NEE (FPL Group, Inc., NYSE: FPL; NextEra Energy from 2010) is the series key and Yahoo's symbol; the models print FPL (the SPGI encoding),
  prices as traded (x4 for the 2020 split), the 2005 two-for-one split restating per-share facts published before it (`on_basis`). EPS is
  GAAP diluted before cumulative effects, except 1999 and 2000 at the company's figures excluding only one-offs (FY2002 10-K); every EPS
  guide of 2007-2009 is an adjusted range that also removes the mark-to-market effect of non-qualifying hedges (and OTTI from 2008),
  recurring items, so the guides are display only (the PEP 2008 core rule) and the last full GAAP year stands (FY06 $3.23, FY07 $3.27, FY08
  $4.07); BASE is the latest quarter's revenue as reported; the signals are FPL's energy sales, FPL's net income, revenue, EPS and the
  operating margin under rule T over 1997-2006; DURABLE, no live theme; RICH 53, CHEAP 32, FAIR 20 of 105 dates; the adjusted outlook as
  the anchor moves 21 classes and 39 tiers, the largest call (retro/README.md, "NEE").
  From 2010: NextEra Energy, Inc. from the 8-K of 2010-05-24 (`company_names`) and NYSE: NEE from its announced 2010-06-23 (`listings`,
  the SPGI encoding); six Friday releases date their own weeks; GAAP still (FY09 $3.97 to FY12 $4.56; every guide adjusted, display only),
  2000 at the company's figure in the FY2009 vintage; Q1 2013's EPS keeps the release's total with its discontinued gain (noted); from
  2012-11-02 the "why" quotes every live theme's scope (CLOUD out of scope); RICH 105, CHEAP 74, FAIR 30 of 209 dates (RICH on all 53 of
  2013); the adjusted anchor moves 29 classes and 62 tiers; decided in the session that scored 2008-2009, disclosed (retro/README.md,
  "NEE 2010-2013").
  From 2014: GAAP still (FY13 $4.47 to FY16 $6.25, on net income attributable to NEE; every guide adjusted, display only); FY2013 keeps
  its Maine hydro gain from discontinued operations, as NEE's own rule is EPS before the cumulative effect (the 10-Ks' continuing $4.03,
  then $3.93, display only; 5 classes); three Friday releases date their own weeks; the FY2016 10-K's missing FPL statistics come from the
  Q4 2016 release (`franchise_note`); ENERGY_TRANSITION is on the watch list from 2015-12-18 on the 10-Ks' words on NEER's oil and gas
  production assets and the greenhouse gas limits (the XOM and SO rule, text only); RICH 189, CHEAP 13 (early 2015, on Q4 2014's revenue
  with hedge marks), FAIR 6 of 208 dates; the signals at BEAR move 19 classes; built in a new session without opening the 2008-2013
  outcomes or findings (retro/README.md, "NEE 2014-2017").
  From 2018: GAAP still (FY17 $11.38, then $11.39 restated, with the tax reform and FiberNet gains; FY18 $13.88 with the NEP
  deconsolidation gain; FY19 $7.76; FY20 $1.48 after the split), as the mirror of the AAPL FY2002 test is not met on the company's net
  after-tax lines (FY2018 by $40 million; the 10-K's gross components would meet it) and no filing excludes only the one-offs: the
  batch's largest call (the adjusted $6.70 and $7.70 move 100 classes, every CHEAP and FAIR date); every guide adjusted, display only;
  from the Q4 2017 release no filing tabulates FPL's energy sales or customer accounts, so the signal is n/r through `nee2_engine.py.tmpl`,
  the None-tolerant copy (`nr_engine`, the BKR, SPGI and SCHW encoding; 22 classes at BEAR); the four-for-one split effective 2020-10-27
  is the second `splits` record (prices as traded, earlier per-share facts divided by 4, from the 8-K of 2020-09-14); the FY2020 10-K
  omits Item 6, so 2018-2020 come from its statements; Gulf Power (2019) in the figures as published; five Friday releases date their
  own weeks; ENERGY_TRANSITION stays on the watch list (text only); RICH 109, CHEAP 93 (2018-2019, on the GAAP gains), FAIR 7 of 209 dates;
  built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "NEE 2018-2021").
  From 2022: GAAP still (FY21 $1.81 to FY25 $3.30), as each Q4 release's after-tax one-off items (the hedge and decommissioning-fund
  marks left out as recurring) meet neither the AAPL FY2002 test nor its mirror; the FY2021-FY2025 10-Ks reserve Item 6, so each vintage
  takes three years from its statements; every guide adjusted, display only, the current-year ranges of four Item 7.01 8-Ks (2022-06-14,
  2024-06-11, 2025-12-08, 2026-01-02) included, each quote cut to the current year's range; the Q4 2021 print's year-ago EPS is $0.00, so
  its EPS growth is None (n/m, the F rule) through `nee3_engine.py.tmpl` on its 12 dates; four Friday releases date their own weeks; the
  Dominion Energy merger agreement (8-K of 2026-05-18, not closed by the last date) adds nothing; ENERGY_TRANSITION stays on the watch
  list on the 10-Ks' natural gas and oil words (text only), GENAI and GLP1 out of scope; "XPLR Infrastructure" joins the anachronism list;
  CHEAP 99, RICH 95, FAIR 61 of 255 dates; FY2021-FY2025 at the adjusted EPS moves 121 classes, the batch's largest call; the last date
  is 2026-11-20; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "NEE 2022-2026").
  NEM (Newmont Mining Corporation, NYSE: NEM), the first gold miner, a full-data batch: EPS is GAAP diluted EPS from continuing
  operations before the cumulative effect, each year from the latest filing that reports it, with two 8-K recasts as vintages of their
  own (2007-10-16, Merchant Banking discontinued; 2009-09-15, FSP APB 14-1, FAS 160 and Kori Kollo); 1998-2001 are losses, so FY2001
  takes the years before it and the history and the P/E window start with FY2002 (the MU FY2003 rule); FY2007 ($(2.13), $1,544M of listed
  after-tax charges, no per-share figure without them) is excluded as the latest year, a gap ("ex-FY07"); the releases' adjusted net
  income (FY07 $1.33, FY08 $1.99 in the Q4 2008 release) also removes recurring legacy closure obligations and securities write-downs, so
  GAAP stands (the PEP 2008 core rule); anchors FY06's $1.18, then $1.25 (FY2007 10-K), FY08's $1.82, then $1.80 (recast); the equity
  gold sales, unit-cost and cost-component outlooks are display only (the XOM production and MSFT segment rules), so BASE is the latest
  quarter's revenue growth; signals gold ounces sold, costs applicable to sales per ounce (lower is better), revenue, EPS and the pre-tax
  margin under rule T over 1997-2006 (the old Newmont's 10-Ks, CIK 71824, for 1997-2000); DURABLE, no live theme; CHEAP and BUY on all
  105 dates, as the stock's own 2002-2009 window (median 42-47x on the low 2002-2006 earnings) is the call they rest on; no tested
  encoding moves a class but the signals at BEAR (2) (retro/README.md, "NEM"). From 2010: the FY2009-FY2012 vintages (ten fiscal
  years to the latest; FY2002 and the FY2001 note leave with the FY2012 10-K), GAAP still (FY09 $2.68, FY10 $4.61, FY12 $3.78); FY2011 is
  excluded by the AAPL FY2002 test (the $1,609M Hope Bay write-down and other listed items, $1,668M net, exceed its $502M continuing
  income; the adjusted $4.39 also removes recurring items), as the latest year and then a gap, so FY10's $4.61 stands to 2013-02-15
  ("ex-FY07 ex-FY11"); from Q1 2010 the releases tabulate ounces produced, not sold, so the ounces signal reads consolidated ounces
  produced (`oz_basis`) through `nem2_engine.py.tmpl`, which names it; the Q4 2011 and Q4 2012 releases print the year only, so sales,
  EPS and shares come from the 10-K's quarterly data and pre-tax income is the year less the nine months (`source_10k`); after-close
  releases on a Thursday date the Friday (the AVGO, CRM and SCHW rule); dividends $0.15 to $0.425 a quarter (the gold price-linked policy)
  from the first release that states each as approved, winning over the vintage's; outlooks display only; DURABLE, CLOUD out of scope
  (every live theme's scope quoted from 2012-11-02); CHEAP and BUY on all 209 dates, robustness 8 of 8, and no tested encoding moves a
  class (a five-year window and the signals at BEAR included); built in a new session without opening the 2008-2009 outcomes or
  findings (retro/README.md, "NEM 2010-2013"). From 2014: five more vintages (the FY2013-FY2016 10-Ks and the 8-K of 2014-06-13
  recasting the FY2013 10-K's Items 6-8, a vintage of its own; FY12 $3.78 to $3.76), GAAP still; FY2013 ($(5.06)) and FY2016 ($(0.41))
  are losses and FY2015 ($0.38) fails the AAPL FY2002 test ($314M of listed items against $193M; the FY2011 encoding), each excluded as
  the latest year and then a gap ("ex-FY13 ex-FY15 ex-FY16"), so FY14's $1.10 (then $1.30 as the FY2016 10-K restates it, Batu Hijau
  discontinued; 2007-2011 keep it, a seam) anchors 2015-02-20 on; from Q2 2014 the ounces signal reads consolidated gold ounces sold
  again (the costs applicable to sales reconciliation's denominator, rule T's line) through the original engine; the unfiled dividend cut
  of 2014-02-19 waits for the Q1 2014 release ($0.025, then $0.05 and $0.075); ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of
  scope, the 10-Ks' climate risk factor quoted (`climate_words`, text only); CHEAP 105 (2014-2015), FAIR 6, RICH 98 (2016-2017) of 209
  dates; the adjusted EPS moves 22 classes, a five-year window 22, the signals at BEAR 29, all in 2015; built in a new session without
  opening the 2008-2013 outcomes or findings (retro/README.md, "NEM 2014-2017"). From 2018: five more vintages (the FY2017-FY2020 10-Ks and the
  8-K of 2018-04-26 re-filing the FY2017 10-K's Items 1, 2, 6, 7 and 8, a vintage of its own; FY14 $1.30 to $1.28), the FY2020 10-K's
  three years from its statements (no Item 6), GAAP still; FY2017 ($(0.11), then $(0.14)) is a loss, FY2018 ($0.53) fails the AAPL FY2002
  test ($438M of listed items, every line summed, against $280M) and FY2019 ($3.91) its mirror (the $2,390M Nevada Gold Mines gain; $1,907M
  of net benefits against $970M), each excluded as the latest year and then a gap, so FY14's $1.28 anchors to 2021-02-12 ("ex-FY15 ex-FY16
  ex-FY17 ex-FY18 ex-FY19") and FY2020's $3.31 (kept: its benefits under half its income without them) from 2021-02-19; Goldcorp
  (2019-04-18) and Nevada Gold Mines (2019-07-01) as published, so BASE runs +36-57% on the acquisition quarters; the Q4 2019 and Q2 2020
  prints' year-ago EPS is $0.00, so their EPS growth is None (n/m) through `nem3_engine.py.tmpl`; Newmont Goldcorp Corporation from
  2019-04-22 and Newmont Corporation from 2020-01-07 (`company_names`, the CB encoding); CYCLICAL from the FY2018 10-K's "The metals
  markets are cyclical" (the CB rule); dividends $0.14 to $0.55 a quarter, the 2019 special dividend not a rate; EV and CRYPTO out of
  scope, the FY2020 10-K's crypto words quoted (`crypto_words`, text only); RICH 183, CHEAP 15, FAIR 11 of 209 dates; a five-year window
  moves 58 classes, FY2018 and FY2019 kept at GAAP 48; built in a new session without opening the 2008-2017 outcomes or findings
  (retro/README.md, "NEM 2018-2021"). From 2022: five more vintages (the FY2021-FY2025 10-Ks, Item 6 reserved, so three years from each
  statement of operations; the 10-K/A of 2022-07-28 and the segment recast 8-K of 2023-07-20 change no figure the models read, so neither
  is a vintage), GAAP still; FY2021 ($1.39) fails the AAPL FY2002 test (the Q4 2021 release's $1,262M of listed items, the Yanacocha
  reclamation charges above all, against $1,109M) and FY2022 ($(0.58)) and FY2023 ($(3.00)) are losses, each excluded as the latest year
  and then a gap, so FY20's $3.31 anchors to 2025-02-14, FY24's $2.86 (kept) from 2025-02-21 and FY25's $6.39 (kept) from 2026-02-20; the
  Q4 2023 release came a week before its 10-K, so its preliminary year ($(2.97), a loss) extends the vintage from the print
  (`fy_actual`, the NEE and LYB encoding, new in `build_nem.py`; one date); from Q1 2024 the releases' statements are quarterly columns,
  read by position with the header asserted; from Q4 2025 the costs applicable to sales signal reads the 'Summary of Results' table's
  co-product line (the reconciliation gives the by-product figure only); diluted shares from each release; Newcrest (2023-11-06) and the
  divestitures as published (BASE +24% to +85% on the Newcrest quarters); releases after the close from Q2 2024 (the AVGO, CRM and SCHW
  rule); dividends $0.55 to $0.26 a quarter, $0.25 from the FY2023 10-K; GENAI and GLP1 out of scope, the FY2023-FY2025 10-Ks' AI words
  quoted (`ai_words`, text only); the last date is 2026-11-27 (built after that day's early close, a week past the other 2022-2026
  batches); CHEAP 139, RICH 106, FAIR 11 of 256 dates; FY2021 kept at GAAP moves 108 classes, the adjusted EPS 103-110; built in a new
  session without opening the 2008-2021 outcomes or findings (retro/README.md, "NEM 2022-2026").
  LYB (LyondellBasell Industries N.V., NYSE: LYB) has no 2008-2009 dates: no LYB share existed (the company was formed on 2009-10-15
  and its capital issued on 2010-04-30, at the emergence of LyondellBasell AF's businesses from bankruptcy; the predecessor was private,
  and Lyondell Chemical's NYSE: LYO stock was delisted on the 2007-12-20 Basell acquisition), and neither LYO's nor the predecessor's
  history was substituted. From the share issue (the P/E window from 2010-04-30; Pink Sheets to 2010-10-13, NYSE from 2010-10-14) 2010
  is two periods (the Predecessor to April 30, the Successor after fresh-start accounting) and not a year of EPS, its days out of the
  window ("ex-FY10"), so no date precedes the first full year (FY2011, released Friday 2012-02-10 during the session, which dates its own
  week); the 93 weeks between are the owner's call. The combined 2010 that each 10-K's MD&A prints is a year of revenues (and in rule T),
  never of EPS. EPS is GAAP diluted from continuing operations (the adjusted EPS also removes recurring items: the warrants' mark to
  market, impairments, inventory adjustments); the Q2 2012 release's Berre refinery in discontinued operations restates FY2011 to $4.32
  until the FY2012 10-K (`restates`); no filing guides revenue, EPS or a margin, so the last full year's EPS stands and BASE is the latest
  quarter's revenue growth; signals O&P–Americas and Intermediates & Derivatives operating income (the FY2010 10-K's two largest),
  revenue and two GAAP margins, rule T over the 2007-2011 values the first date's filings report; CYCLICAL on the 10-Ks' own words, no
  live theme; dividends from the first filing that states each interim rate (specials are not a rate); RICH and AVOID on all 100 dates,
  robustness 8 of 8, and no tested encoding moves a class (retro/README.md, "LYB"). From 2014: GAAP still (FY13 $6.76, FY14 $8.00,
  FY15 $9.60, FY16 $9.15), as Table 1's figures "Excluding LCM Impact" remove the lower of cost or market adjustments, which recur
  (23 classes); every year passes the one-off test; still no guide in numbers (each outlook is words); the releases' new table layout
  from Q1 2014 is read by title; the ten fiscal years to the latest one (2006 leaves with the FY2016 10-K), 2010 still the combined
  $38,939M; dividends $0.60-$0.90 a quarter, each from the release that first states it; the annual meetings' repurchase authorities
  display only; CYCLICAL on the 10-Ks' "cyclical and volatile nature" risk factor; ENERGY_TRANSITION on the watch list from 2015-12-18
  through the Refining segment and the 10-Ks' GHG sentence ("could significantly increase our costs or reduce demand for products we
  produce"; text only, the KMI encoding); RICH 183, CHEAP 21, FAIR 5 of 209 dates; the frozen rule-T signals are the largest call (at
  XBULL 129 classes move); built in a new session without opening the 2012-2013 outcomes or findings (retro/README.md, "LYB 2014-2017").
  From 2018: GAAP still (FY17 $12.28 with the U.S. tax reform benefit, as the release gives the items' per-share effect, never an EPS
  without them, and the mirror of the AAPL FY2002 test is not met: $816M of net after-tax benefits against $4,879M; FY18 $12.03, FY19
  $9.60, FY20 $4.25 with the Houston refinery impairment), each Q4 release's net-income figure until its 10-K; from Q1 2018 the releases
  drop the income statement and charges tables, so pre-tax income is income from continuing operations plus the provision from the
  EBITDA reconciliation, the one-off test sums the after-tax items each Q4 release lists, and the four releases with no consolidated
  operating income (Q1-Q2 2018, Q2-Q3 2021) take it from the 10-Q accepted the same Friday during the session (`oi_source`); Advanced
  Polymer Solutions (A. Schulman, from Q3 2018) recasts O&P–Americas, the frozen signals unchanged; still no guide in numbers (the 8-K
  of 2020-04-15's preliminary net income range is no print and no field); the ten fiscal years to the latest one, shares included (the
  2010 count and the combined 2010 leave with the FY2020 10-K); dividends $1.00, $1.05, $1.13 from the releases that first state them;
  EV and CRYPTO out of scope, the 10-Ks' one cloud words quoted (`cloud_quote`, text only), ENERGY_TRANSITION on the watch list on the
  FY2020 10-K's new GHG words; RICH 108, CHEAP 82, FAIR 19 of 209 dates; the frozen signals at XBULL move 71 classes, FY2017 at a derived
  $10.23 45; built in a new session without opening the 2012-2017 outcomes or findings (retro/README.md, "LYB 2018-2021") From 2022:
  GAAP still (FY21 $16.77, FY22 $11.83, FY23 $6.48, FY24 $4.14), as the company's EPS excluding identified items also removes recurring
  write-downs and LCM (26 classes); FY2025 ($(2.48) from continuing operations) is a loss, excluded as the latest year ("ex-FY25"; the MU
  and NEM rule, `eps_gaap`); Item 6 reserved, so each vintage takes three years from its statements, and the EPS history is cut to the ten
  years (new; 10 classes); the FY2025 10-K restates FY23-FY24 without the refining business, discontinued from Q1 2025 (FY24 $4.39), as
  published; no release prints a consolidated operating income, so Q1-Q3 take it from the same-day 10-Q and the Q4 prints' operating
  margin (and Q4 2025's pre-tax margin) is n/r through `lyb2_engine.py.tmpl`, the None-tolerant copy; Q3 2026's year-ago segment quarter
  is the Q3 2025 release's (its tables print none); still no guide in numbers (the 2027 targets are mid-cycle aspirations); dividends
  $1.19-$1.37, then $0.69 from the FY2025 10-K; GENAI and GLP1 out of scope (`ai_quote`), ENERGY_TRANSITION out of scope from the FY2025
  10-K (`refining_exit_quote`); RICH 193, CHEAP 55 (2022, on FY21), FAIR 7 of 255 dates; the last date is 2026-11-20; built in a new
  session without opening the 2012-2021 outcomes or findings (retro/README.md, "LYB 2022-2026").
  CHTR (Charter Communications, Inc., CIK 1091667) is set up in staging with no date built: its fact sheet, generator
  (`retro/generators/chtr/`), gate builder (`retro/build_chtr.py`) and engine (`chtr_engine.py.tmpl`, the cable engine with every
  threshold unset) exist, and the builder refuses every weekly date of 2008-01-04 to 2013-12-31 (314) with its reason
  (`staging/retrospective/CHTR/GATE.md`). Every fiscal year from 1999 to 2013 is a loss per share, so no year anchors a P/E (the F, MU and
  CRM loss rule); 2009 is reported as the Predecessor's eleven months ($12.61, the Plan and fresh start gains) and the Successor's
  December ($0.02), neither a year (the CTVA 2017 rule); from the 2009-11-30 emergence only the Successor's years count (the BKR 2018
  rule); and Yahoo's CHTR series starts on 2010-01-05 (the new Class A, OTC: CCMM, then NASDAQ: CHTR from 2010-09-14), so 2008-2009 has
  no close either (the old Class A was suspended from NASDAQ on 2009-04-07 and cancelled on 2009-11-30). The first buildable date lies
  after 2013 and was not determined; annualizing December 2009 or anchoring on the eleven months would be a new rule, the owner's call
  (retro/README.md, "CHTR", "CHTR 2008-2009"). 2014-2017 cannot be built either, so the gate refuses all 523 weekly dates of
  2008-01-04 to 2017-12-29 (a full-data batch, `gen_chtr_1417.py` appending the FY2014-FY2016 10-Ks and Q4 releases): 2014 $(1.70) and
  2015 $(2.43) are losses (recast to $(1.88) and $(2.68) by the FY2016 10-K for the 0.9042 Parent Merger Exchange Ratio of 2016-05-18,
  which Yahoo's series records no event for and which is recorded, not encoded), and FY2016's $15.94, the only positive year, carries the
  "approximately $3.3 billion" valuation allowance reversal the 10-K calls non-recurring against $222M of income without it, with no
  figure excluding only it, so it is excluded by the mirror of the AAPL FY2002 test (the batch's deciding call: kept, 46 dates of 2017
  would pass; the Q4 2016 release's pro forma $3.91 is unused); a Q4 release's year extends its vintage until the 10-K (`q4_actuals`),
  the later vintages' years are the priced shares' (`priced_issuers`); no guide, no dividend; the engine is unchanged (no signal or rule-T
  value derived); the first buildable date lies after 2017 and was not determined, as FY2017's 2018 filings were not read
  (retro/README.md, "CHTR 2014-2017"). From 2018 (a full-data batch, `gen_chtr_1821.py`): FY2017's $34.09 carries the "approximately
  $9.3 billion" Tax Reform benefit against $595M of income without it, so it is excluded by the mirror test and the 56 weekly dates of
  2018-01-05 to 2019-01-25 are refused; FY2018's GAAP $5.22 (the Q4 2018 release and the FY2018 10-K, the morning of 2019-01-31) is the
  first anchor, so the first built date is 2019-02-01 and 153 dates are built to 2021-12-31; FY2017 not being the latest year once FY2018
  is in, the history and the P/E window start with 2018 (`history_start`; the bounds rule on the first vintage), FY18-FY20 GAAP ($5.22,
  $7.45, $15.40); no guide in numbers (the capex outlooks are words, display only), so BASE is the latest quarter's revenue growth plus
  the net buyback; prices as traded, and the 2016-05-18 Parent Merger Exchange Ratio precedes every day a model reads, so it needs no
  encoding (asserted); the engine has CHTR's own signals (total customer relationships, the first customer line of every release,
  revenue, the Adjusted EBITDA margin, capital intensity, the operating margin) with rule T over the FY2018 10-K's decade, the
  Successor's 2011-2018 changes; DURABLE (the 10-Ks' "seasonal and cyclical variations" are advertising and seasonal-area patterns),
  STREAMING on the watch list from each 10-K's online-video words (the CMCSA encoding); no dividend; RICH 77, CHEAP 66, FAIR 10 of 153
  dates; FY2017 kept at GAAP moves 56 classes, the batch's largest call (retro/README.md, "CHTR 2018-2021"). From 2022: the 10-Ks reserve Item 6, so each vintage takes
  three years from its statements of operations and the earlier years from the latest earlier vintage (`statement_years`,
  `carried_from`); GAAP every year (FY21 $24.47 to FY25 $36.21; no year near the one-off tests); no guide in numbers (the capex outlooks
  are in dollars from 2022, a cost component, display only); Adjusted EBITDA from the releases' reconciliation of non-GAAP measures from Q2
  2022; all 20 prints before the open on a Friday; the Cox Transactions (closed 2026-08-19) in the Q3 2026 actual figures as published,
  pro forma unused, the year-ago customer relationships from the addendum's actual summary (`basis_note`); STREAMING stays on the watch
  list on each 10-K's words, GENAI and GLP1 out of scope (the FY2023-FY2025 10-Ks' AI sentence quoted, `ai_quote`, text only); CHEAP and
  BUY on all 255 dates, and no tested encoding (a five-year window included) moves a class; the last date is 2026-11-20; built in a new
  session without opening the 2019-2021 outcomes or findings (retro/README.md, "CHTR 2022-2026").
  FANG (Diamondback Energy, Inc., CIK 1539838, NASDAQ: FANG) is set up in staging with no date built: its fact sheet, generator
  (`retro/generators/fang/`), gate builder (`retro/build_fang.py`) and engine (`fang_engine.py.tmpl`, the XOM engine with every
  threshold unset and placeholder producer signals) exist, and the builder refuses every weekly date of 2008-01-04 to 2013-12-31 (314)
  with its reason (`staging/retrospective/FANG/GATE.md`). The stock first traded on 2012-10-12 (Yahoo's series starts there), so
  2008-2012-10-05 has no close; the predecessors (Windsor Permian LLC and Windsor UT LLC, controlled by Wexford Capital) were limited
  liability companies with no shares and are never substituted (KMI, CTVA, LYB); and no filing to 2013-12-31 prints a GAAP EPS for any
  full year: the offering documents and the FY2012 10-K print only pro forma per-share figures (2011 $(0.04), 2012 $0.60), which are
  unused (the CTVA and CHTR rule), and FY2012 is a GAAP net loss ($36.5M) whose $54.1M first-day deferred tax charge of the Merger exceeds
  its $18.4M of income before income taxes (the AAPL FY2002 test). The first full year of the company's own EPS is FY2013, in filings
  accepted 2014-02-19 after the close (not read), so the first buildable date lies after 2013-12-31 and was not determined; counting the
  pro forma $0.60 would let 44 dates (2013-03-08 to 2013-12-31) pass the gate, the batch's deciding call and the owner's
  (retro/README.md, "FANG", "FANG 2008-2009"). From 2014 (a full-data batch, `gen_fang_1417.py`): FY2013's GAAP $1.29 (the FY2013 10-K
  and the Q4 2013 release, both after the close on 2014-02-19) is the first anchor, so the 7 dates of 2014-01-03 to 2014-02-14 stay refused
  and 202 are built, 2014-02-21 to 2017-12-29; EPS is GAAP diluted on net income attributable to Diamondback, the one-off test on each Q4
  release's listed items (impairment, debt extinguishment, asset sales) with the non-cash derivative marks read as recurring (the NEE and
  PEP 2008 core rule), so FY13 $1.29 and FY14 $3.64 are kept and FY2015 $(8.74) and FY2016 $(2.20), losses after the full cost ceiling
  impairments, are excluded as the latest year and then gaps ("ex-FY15 ex-FY16"; the adjusted $1.81 and $1.87 also remove the marks), so
  FY14's $3.64 anchors from 2015-02-19; the window runs from the 2012-10-12 listing less 2012 (no GAAP EPS), and the bounds rule covers the
  two-year history; no guide in numbers (production, unit cost and capex outlooks only), so BASE is the latest quarter's revenue growth plus
  the net buyback (share issuance, -17% to -21%/yr); the engine is now the LYB engine with FANG's own signals (oil-equivalent and oil
  production, revenue, LOE per BOE, the pre-tax margin) and rule T over the 2009-2013 changes the FY2013 and FY2012 10-Ks report, the
  Predecessors' years as published; CYCLICAL on the 10-Ks' "The oil and natural gas industry is cyclical", ENERGY_TRANSITION on the watch list
  from 2015-12-18 on the climate legislation risk factor (text only); no dividend; Viper Energy Partners as consolidated; FAIR 104, CHEAP 81,
  RICH 17 and BUY on all 202 dates; the derivative marks call (FY13-FY14 at the adjusted $1.21 and $2.24) moves 75 classes, the losses kept
  at the adjusted figures 56 classes and 63 tiers (retro/README.md, "FANG 2014-2017"). From 2018 (a full-data batch, `gen_fang_1821.py`): FY17 $4.94 and
  FY18 $8.06 are kept (GAAP; the one-off test on each Q4 release's listed items, the derivative and investment revaluation marks read as
  recurring), FY2019 ($1.47) is distorted by the AAPL FY2002 test (the $790M impairment and $56M debt loss against $362M of pre-tax income)
  and FY2020 ($(28.59)) a loss, each excluded as the latest year and then a gap ("ex-FY19 ex-FY20"), so FY18's $8.06 anchors from
  2019-02-21 to the last date; ten fiscal years from each latest filing (the FY2020 10-K reserves Item 6, so three statement years and
  the rest carried); still no guide in numbers, so BASE is the latest quarter's revenue growth plus the net share change; the dividend
  ($0.50 from the Q4 2017 release to $2.00 from Q3 2021, each from the release that first states it); ENERGY_TRANSITION stays on the watch
  list (the FY2020 10-K's Item 1 climate sentence once the risk factor heading is gone), EV and CRYPTO out of scope; Energen, Rattler,
  Guidon and QEP as published; CHEAP and BUY on all 209 dates (2018-01-05 to 2021-12-31); FY2019 kept at GAAP moves 93 classes and 67
  tiers, the batch's deciding call; built in a new session without opening the 2014-2017 outcomes or findings (retro/README.md,
  "FANG 2018-2021"). From 2022 (a full-data batch, `gen_fang_2226.py`): FY21 $12.30 (restated to $12.24 by the two-class method from the
  Q4 2022 release, `prior_eps_gaap`), FY22 $24.61, FY23 $17.34 and FY24 $15.53 are kept (GAAP; the one-off test on each Q4 release's
  listed items, the derivative marks recurring), FY2025 ($5.73) is distorted by the AAPL FY2002 test (the $3,652M Q4 2025 impairment
  against $1,874M) and excluded as the latest year ("ex-FY25"), so FY24's $15.53 anchors from 2025-02-26 to the last date; each 10-K
  reserves Item 6 (three statement years, the rest carried); still no guide in numbers (BASE the latest quarter's revenue growth plus the
  net share change, the Endeavor shares in as published); the base dividend ($2.40 to $4.72, each from the filing that first states it,
  the merger 8-K of 2024-02-12 and the Q1 2026 letter included), the variable dividends not a rate; the Item 2.02 8-Ks without a release
  are no print; ENERGY_TRANSITION stays on the watch list, EV, GENAI and GLP1 out of scope (the 10-Ks' electric vehicle and AI words
  quoted, `ev_quote`, `ai_words`, text only); Rattler, Viper, Endeavor and Double Eagle as published; CHEAP 173, RICH 66, FAIR 17 of 256
  dates; the frozen signals at XBULL move 82 classes, FY2025 kept at GAAP 17 classes and 40 tiers; the last date is 2026-11-27 (built
  after that day's early close, the NEM rule); built in a new session without opening the 2014-2021 outcomes or findings
  (retro/README.md, "FANG 2022-2026").
  TRGP (Targa Resources Corp., NYSE: TRGP) has no 2008-2009 dates: its common stock listed on 2010-12-07 ("No public market currently
  exists for our common stock", the IPO prospectus) and 2008-2009 have no EPS to common shareholders; Targa Resources Partners LP (NYSE:
  NGLS), which TRC controls and consolidates, is a separate listed partnership, and its unit prices and per-unit history were not
  substituted (what TRC's filings consolidate is in as published). From the listing 2010 is a loss per share ($(30.94), the pre-IPO
  recapitalization), excluded with its days out of the window ("ex-FY10"), so no date precedes the first full year (FY2011, $0.74, the Q4
  2011 release of 2012-02-23): the 63 weeks between are the owner's call, and the builder refuses every earlier date with its reason.
  EPS is GAAP diluted (no figure excluding one-offs is published; FY2011 and FY2012 pass the one-off test); no filing guides TRC's revenue,
  EPS or a margin (the outlooks are the Partnership's Adjusted EBITDA and TRC's dividend growth, display only), so BASE is the latest
  quarter's revenue growth plus the buyback; shares from 2011 (2010's 6.5M is pre-conversion); signals the Partnership's Gathering and
  Processing and Logistics and Marketing segment operating margins, revenue and two GAAP margins, rule T over 2007-2011; DURABLE (the
  distribution policy's "seasonal and cyclical factors" read as boilerplate, the CHTR reading), no live theme; RICH 88, FAIR 9, CHEAP 1 of
  98 dates (the GAAP EPS of a general partner's holding company is small against its dividends, so its own short window prices it at
  57-97x); the dividend outlook as BASE and FY2010's pre-IPO share count are the largest calls (10 classes each) (retro/README.md,
  "TRGP", "TRGP 2008-2009", "TRGP from the first full year"). From 2014 (a full-data batch, `gen_trgp_1417.py` appending to the
  2012-2013 sheet, every earlier fact asserted unchanged): GAAP still (FY13 $1.55, FY14 $2.43, FY15 $1.09); FY2015 is kept on the one
  item its release states on TRC's basis (the goodwill impairment's $25.6M against $58.3M; the batch's largest EPS call: 75 classes if
  excluded), and FY2016 ($(1.80); the Q4 2016 release prints only the net loss, so `eps_gaap` None) is a loss, excluded as the latest
  year and then a gap ("ex-FY10 ex-FY16"); the Atlas mergers (2015-02-27) and the buy-in of the Partnership's public common units
  (2016-02-17, 104.5M TRC shares) are in the figures as published, so the buyback reads -23.1%/yr of dilution from the FY2016 10-K; TRC's
  own releases from Q1 2016 print no EPS or shares, which come from each 10-Q (Q4 2016 from the 10-K's quarterly data) from its own date
  (`restated`, the JPM and SCHW encoding), n/r before through `trgp2_engine.py.tmpl`; the 8-K of 2014-10-23 revises 2011-2013 revenues to
  the net basis of NGL buy-sell transactions (`revenue_restatements`, new); the recast 8-K of 2016-05-23 (two segments) is a vintage of
  its own; still no guide in numbers (dividend outlooks display only); ENERGY_TRANSITION out of scope (no reserves or refinery: the BKR
  reading, text only), ECOMMERCE and STREAMING named by no 10-K; CHEAP 107, RICH 61, FAIR 41 of 209 dates; the frozen signals at BEAR move
  96 classes; built in a new session without opening the 2012-2013 outcomes or findings (retro/README.md, "TRGP 2014-2017"). From 2018
  (a full-data batch, `gen_trgp_1821.py` appending to the 2012-2017 sheet, every earlier fact asserted unchanged): FY2017 $(0.31) (with the
  Tax Act benefit), FY2018 $(0.53), FY2019 $(1.44) and FY2020 $(7.26) are losses to common shareholders, each excluded as the latest year
  and then a gap, so FY15's $1.09 is the last full year on every date ("ex-FY16 ex-FY17 ex-FY18 ex-FY19 ex-FY20"); new: from the Q4 2018
  release each release reconciles its Adjusted EBITDA outlook to an estimated GAAP net income attributable to TRC, read as a GAAP earnings
  guide (the KMI 2019-2022 rule): less 4 x the release's quarter's Series A preferred dividends (cash and deemed), over the latest public
  basic share count, a loss guide leaving FY15's $1.09 (FY2019E, the 2020 updates from Q1 2020), so FY2020E $0.329 (11 dates) and FY2021E
  $0.699, $1.522, $1.740, $2.045; the releases print no EPS, so the 10-Qs' (Q4s from the next 10-K's quarterly data; Q4 2020 n/r, the FY2020
  10-K having none); Logistics and Marketing renamed Logistics and Transportation from Q4 2019, the same division; dividends $0.91, then
  $0.10 from the Q1 2020 release; the $500M repurchase program of 2020-10-05 unencoded; EV and CRYPTO out of scope (no 10-K names them),
  ENERGY_TRANSITION still out of scope with each 10-K's splitter and climate words quoted (text only); CHEAP 112, FAIR 57, RICH 40 of 209
  dates; the loss years kept at a pre-tax upper bound without their impairments move 106 classes, the signals at BEAR 80, the preferred
  deduction 55, the earnings-guide reading 14; built in a new session without opening the 2012-2017 outcomes or findings (retro/README.md,
  "TRGP 2018-2021"). From 2022 (a full-data batch, `gen_trgp_2226.py` appending to the 2012-2021 sheet, every earlier fact asserted
  unchanged): Item 6 is reserved, so each vintage takes three years from its statements, and the ten-year rule now cuts the EPS and share
  histories too (no earlier vintage changes); FY2021 $(0.07) is a loss, excluded; FY22 $3.88, FY23 $3.66 (with the $510.1M Grand Prix
  premium on repurchase of noncontrolling interests, 61% of its income), FY24 $5.74 and FY25 $8.49 are GAAP and kept; the estimated net
  income attributable to TRC stays the earnings guide, and new: from the Q1 2022 release (the Series A redeemed in full) the deduction is
  what the latest statement has recorded for the guide's year (deemed dividends, premiums), not 4 x the quarter, so FY22E $5.13 to $4.18,
  FY23E $5.43 to $3.97, FY26E $10.18 to $11.61; the 8-K of 2022-06-17's standalone estimate is a guide; the Q4 prints carry no full year
  (each 10-K is public by the week date; the builder refuses a date between); dividends $0.35 to $1.25 a quarter; DURABLE (no 10-K says
  cyclical), GENAI and GLP1 out of scope with the 10-Ks' AI words quoted (`ai_text`, text only); CHEAP 153, RICH 71, FAIR 32 of 256
  dates; the earnings-guide reading moves 107 classes, the signals at BEAR 103; the last date is 2026-11-27 (built after that day's early
  close); built in a new session without opening the 2012-2021 outcomes or findings (retro/README.md, "TRGP 2022-2026").
  OKE (ONEOK, Inc., NYSE: OKE, CIK 1039684), a full-data batch: EPS is diluted EPS from continuing operations, each year from the latest
  filing that reports it, at the company's figures without the gains on sale for 2005 ($2.53) and 2006 ($2.40) (the FY2006 10-K; the
  ACN rule); FY2001 is excluded by the AAPL FY2002 test on the latest filing that reports it (the FY2005 10-K's $0.36 and $43.5M of
  continuing income against the FY2001 10-K's $72.0M of listed items, the OCC ruling and the Enron bankruptcy), taking the years before
  it, so the history and the P/E window start with FY2002 and the August fiscal years and the 1999 transition period stay out (kept,
  43 classes move: the largest call); current-FY EPS is the midpoint of ONEOK's latest 'net income guidance' range per diluted share
  (13 ranges from the releases and the Item 7.01 guidance 8-Ks; GAAP); no revenue or margin guide, so BASE is the latest quarter's
  revenue growth as reported (commodity revenues: +29-51% in 2008, -29% to -47% in 2009; on net margin 28 classes move); the signals are
  net margin, the Distribution segment's operating income, revenue and two margins, under rule T over 1997-2006 (fiscal 1997-1999 ended
  August 31; calendar 2000 against fiscal 1999, the BKR transition rule); Yahoo's 2012 split and its 2014 ONE Gas factor follow every
  date and are undone (the price as traded), the builder refusing dates from 2012-06-04; ONEOK Partners (NYSE: OKS) is never priced, its
  consolidation in as published; the live `oke_signal_model.py`, OKE's profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json`
  are 2026 analyses, never inputs; DURABLE, no live theme; CHEAP 58, RICH 32, FAIR 15 of 105 dates (retro/README.md, "OKE"). From 2010:
  the Q4 2009 release files no earnings tables, so the quarter comes from the FY2009 10-K's quarterly data (pre-tax income the year less
  the Q3 2009 release's nine months, diluted shares the year's; `source_10k`, the NEM encoding); GAAP EPS from continuing operations every
  new year (FY09 $2.87, FY10 $3.10, FY11 $3.34, FY12 $1.64), the FY2011 10-K restating 2007-2010 for the retail marketing business
  (discontinued, sold 2012-02-01) while 2002-2006 stay as first reported (a seam); from the 2010 guidance ONEOK guides net income in
  dollars, so current-FY EPS is the range's midpoint over the diluted shares of the latest print public on the guide's date (the KMI rule,
  `ni_guide_m`, `shares_print`; words keep the last range); the 2012 two-for-one split is the `splits` record, effective 2012-06-04
  (Yahoo's date; the shared on_basis helper, each history year by its own filing's date, prices as traded), and the builder now refuses
  dates from 2014-02-03 (the ONE Gas factor); the FY2013 range after the energy services wind down ($235-285M, one-time charges in) is used
  as published, no range without them being filed; dividends $0.44 to $0.61, then $0.33 to $0.38 post-split, from the 8-Ks; FY2002 and
  the FY2001 note leave with the FY2012 10-K; CLOUD out of scope (every live theme's scope quoted from 2012-11-02), DURABLE; RICH 168,
  CHEAP 32, FAIR 9 of 209 dates (CHEAP and FAIR all in 2010; RICH on every date of 2011-2013 at 20-50x against a 14-16x median); BASE on
  net margin and the signals at BEAR move 41 classes each, all in 2010; built in a new session without opening the 2008-2009 outcomes or
  findings (retro/README.md, "OKE 2010-2013"). From 2014: the ONE Gas separation (one share for every four, after the close on 2014-01-31)
  is the `distributions` record, Yahoo's 11422:10000 factor of 2014-02-03 undone for the days before it (prices as traded, the window's
  earlier days with ONE Gas, the SO Mirant reading); the history keeps the distribution business until the FY2014 10-K restates 2010-2014
  from continuing operations (2010 $0.66 to 2014 $1.52; 2005-2009 as first reported, a seam that sets BEAR at -52.9%/yr); GAAP every new
  year (FY13 $1.27, FY15 $1.19, FY16 $1.67; listed items under half); from Q1 2014 no release reports a Distribution segment, so that
  signal is n/r and scored at BASE, and from Q4 2015 net margin is revenues less cost of sales and fuel (`cost_m`); ONEOK gives net
  income attributable to ONEOK only in its guidance tables, read as point guides over the latest print's shares (`ni_guide_note`:
  $285M, $316M, $317M, ~$360M), the FY2017 range of 2017-02-02 assumes the pending ONEOK Partners merger (`pro_forma_ni_m`, unused), and
  the Q2 2017 $635-795M divides by that quarter's 214.0M shares (FY17E $3.34; $1.87 on Q3's 383.4M), the merger in as published; dividends
  $0.40 to $0.745; ENERGY_TRANSITION out of scope (no reserves of its own; the TRGP reading, text only), DURABLE; RICH 112, CHEAP 55,
  FAIR 42 of 209 dates (RICH on all of 2014); BASE on net margin moves 77 classes, a five-year window 65, the unrestated 2010-2013 55;
  built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "OKE 2014-2017"). From 2018: the earnings
  releases are slide images with a text layer, read by label and number (`trow`, each match checked word for word); the ONEOK Partners
  merger in the figures as published (FY17 on 299.8M shares, the merger and equity issues read as dilution in BASE); EPS from continuing
  operations each year from the latest filing that reports it (the FY2018-FY2020 Item 6 prints totals, so the statements, 2014-2015 kept);
  FY2017 ($1.29 with the Tax Act) and FY2020 ($1.42 with the impairments) kept at GAAP by the AAPL FY2002 test; current-FY EPS the GAAP
  net income guide over the latest print's shares, per share where stated (2020-2021, the Q3 2021 $3.33 midpoint a point); the Q1 2020
  outlook ($500-900M, impairments in) read as the guide as the release withdraws the February one (1 class otherwise); words and "above
  the midpoints" no field; dividends $0.77 to $0.935; ENERGY_TRANSITION out of scope with ONEOK as the holder of no reserves and the climate-
  demand words quoted (text only), EV and CRYPTO out of scope (no 10-K names them), DURABLE; "Medallion Midstream" joins the anachronism
  list; CHEAP 168, FAIR 40, RICH 1 of 209 dates; no EPS guide moves 96 classes, the signals at BEAR 120; built in a new session without
  opening the 2008-2017 outcomes or findings (retro/README.md, "OKE 2018-2021"). From 2022: Item 6 is reserved, so each 10-K vintage
  takes three years from its statement of income (in millions from the FY2023 10-K, the rounded figures replacing the exact ones), the
  earlier years carried; GAAP every year (FY21 $3.35, FY22 $3.84, FY23 $5.48 with the Medford insurance gain, a net 87 cents under half,
  FY24 $5.17, FY25 $5.42); Magellan (2023-09-25, about 135 million shares), EnLink, Medallion and the 2026 transactions as published, the
  merger shares read as dilution in BASE; current-FY EPS is the stated per-share guide, a range or a midpoint stated alone (a point), the
  FY2025 range from the 8-K of 2025-02-26 (the Q4 2024 release gives none), one-offs in; the Q3 2023 consolidated midpoint ($5.36, Magellan
  closed) is used over the pre-acquisition one, and the Q3 2024 stand-alone midpoint ($5.02) over the consolidated one that assumes the then
  pending Medallion acquisition (the pending-deal rule); dividends $0.955 to $1.07, the 2025 and 2026 increases from the Q4 releases (no
  dividend 8-K); GENAI and GLP1 out of scope (the FY2025 10-K's one AI sentence is its computing policy, text only), the climate risk
  heading quoted for ENERGY_TRANSITION (text only), DURABLE; a digit separator where a positive figure reads as a later year (+2,095bp);
  the last date is 2026-11-27; CHEAP 242, FAIR 14 of 256 dates; built in a new session without opening the 2008-2021 outcomes or
  findings (retro/README.md, "OKE 2022-2026").
  UPS (United Parcel Service, Inc., NYSE: UPS, CIK 1090727), the class B common stock from its 1999-11-10 listing, a full-data batch:
  EPS is diluted EPS, each year from the latest filing that reports it, at the company's figure excluding the non-recurring items it
  lists where a filing prints it (the ACN rule: 1999-2003 from the FY2003 10-K's 'As Adjusted Net Income Data', 1999 $2.04 against
  GAAP $0.77 after the tax assessment charge; FY2007 $4.11 against GAAP $0.36 after the Central States pension withdrawal, from the
  8-K of 2008-02-29 that revised the release's $4.17; FY2008 $3.50 against GAAP $2.94, the Q4 2008 release), GAAP otherwise (1997,
  the Teamsters strike year, $0.81: no listed item); the P/E window runs from the listing (the AVGO rule); each print is dated by its
  8-K's acceptance (the releases were on the wire a day or two earlier; Q3 2007 has no filed release, so its 10-Q is the print), the
  quarter's 'As adjusted' rows where printed; a Q4 release's year extends the vintage until the 10-K (`fy_actual`) and the 2008-02-29
  revision restates Q4 2007 (`restated`); current-FY EPS is the fiscal-year EPS range's midpoint (FY2007 $4.10-4.25, FY2008 $4.30-4.50,
  $3.90-4.20, $3.50-3.70; words keep the range), and FY2009 has none (quarter guides only), so FY08's $3.50 stands; no revenue or margin
  guide, so BASE is the latest quarter's revenue growth plus the buyback; signals U.S. domestic average daily volume, International
  Package operating profit, revenue and two margins under rule T over 1997-2006 (volume from 1998); CYCLICAL on the 10-Ks' "Cyclical and
  seasonal fluctuations in our operating results"; no live theme; the live UPS profile in `data/business_profiles.json` and
  `scripts/quality_classify.py` are 2026 analyses, never inputs (retro/README.md, "UPS"). From 2010: the 8-K of 2012-01-27 (mark-to-market
  pension accounting, applied retrospectively) is a vintage of its own, restating 2007-2010 at the company's adjusted EPS inclusive of the
  change ($4.23, $3.58, $2.13, $3.48; the remeasurement loss read as a one-off, the CAT and F reading), 2004-2006 as first reported (a
  seam); 2009 $2.31, 2010 $3.56, 2011 $4.35, 2012 $4.53 are the Q4 releases' adjusted figures (GAAP $2.14, $3.48, $3.84, $0.83); the EPS
  ranges as published, the pre-announcement 8-Ks of 2010-04-14 and 2013-07-12 included, and two ranges stated as growth on the last
  year's adjusted EPS converted on it (`eps_growth`: 45-50% on $2.31, 6-12% on $4.53), "more than 50%" a bound (words); BASE, the
  dividend, the signals and the window unchanged; CYCLICAL on the FY2009-FY2012 10-Ks' "cyclical changes to the economy and to our
  business"; CLOUD out of scope from 2012-10-30 (every live theme's scope quoted); CHEAP 126, FAIR 44, RICH 39 of 209 dates; a five-year
  window moves 155 classes, no EPS guide 123, the signals at BEAR 113, the recast 2; built in a new session without opening the 2008-2009
  outcomes or findings (retro/README.md, "UPS 2010-2013"). From 2014: the FY2013-FY2016 10-Ks are four more vintages
  (ten fiscal years to the latest; 2004-2006 leave one by one); 2013 $4.57, 2014 $4.75, 2015 $5.43, 2016 $5.75 are the Q4 releases'
  adjusted figures (GAAP $4.61, $3.28, $5.35, $3.87: the mark-to-market losses and the 2014 postretirement transfer charge read as
  one-offs); the EPS ranges as published, and the pre-announcement 8-Ks' single figures for the year just ended ($4.57, $4.75) are point
  guides (`point`, the LLY and OKE rule); the 8-K of 2014-11-13's "Revenue growth 5% to 6% higher than 2014" is BASE on the 2015 dates
  (`guides`, new for UPS; the only fiscal-year revenue guide in numbers); two Friday release 8-Ks filed during the session date their own
  week (the SCHW and LYB rule); ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope, the 10-Ks' e-commerce words quoted as UPS's volume
  source (`ecommerce_quote`, text only); dividends $0.67 to $0.83 a quarter; RICH and AVOID on all 209 dates; 2013-2016 at GAAP moves 48
  classes (all 2017, to FAIR), no other tested call more than 5; built in a new session without opening the 2008-2013 outcomes or
  findings (retro/README.md, "UPS 2014-2017"). From 2018: the FY2017-FY2020 10-Ks are four more vintages; 2017 $6.01 (without the
  mark-to-market loss and the Tax Act benefit; GAAP $5.61), restated to $6.00 by the Q4 2018 release on the accounting standards adopted
  in 2018 ('prior_eps', from its date), 2018 $7.24, 2019 $7.53 and 2020 $8.23 are the Q4 releases' adjusted figures (GAAP $5.51, $5.11,
  $1.54), the transformation strategy costs read as a listed restructuring program (15 classes as recurring) and the UPS Freight
  impairment as a one-off; the FY2018 10-K restates 2014-2017 revenue (ASC 606), 2013 and earlier as first published (a seam); from Q4
  2018 the tables are exhibit 99.2's schedules; the EPS ranges as published (FY2018 $7.03-7.37, FY2019 $7.45-7.75, FY2020 $7.76-8.06),
  the Q1 2020 release's withdrawal leaves FY2020 without a guide (`withdrawn`, new for UPS) and FY2021 has none ('not providing',
  `none_given`, text only), so FY19's $7.53 and FY20's $8.23 stand; the Q2 and Q3 2021 operating margin targets (12.7%, 13.0%) are
  method r2's guided step from FY2020's 10.30% excluding the listed items (`margin_guides`, new; the Q2 basis read as adjusted); a builder
  fix keeps a Q4 print's year out once the ten-year window has passed it (no earlier model moves); EV and CRYPTO out of scope (the FY2019
  10-K's electric vehicle purchase quoted, `ev_quote`; no crypto words, `theme_absent`), ECOMMERCE still out of scope with the
  FY2019-FY2020 10-Ks' e-commerce competitors quoted (text only); "better not bigger" and Roadie join the anachronism list; CHEAP 128,
  RICH 43, FAIR 38 of 209 dates; the signals at BEAR move 70 classes, BASE on volume 59, no EPS guide 51, 2017-2019 at GAAP 42; built in
  a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "UPS 2018-2021"). From 2022: the FY2021-FY2025
  10-Ks are five more vintages, Item 6 reserved, so three years from each statement of income and EPS note (no restatement); 2021
  $12.13, 2022 $12.94, 2023 $8.78, 2024 $7.72 and 2025 $7.16 are the Q4 releases' adjusted figures (GAAP $14.68, $13.20, $7.80, $6.75,
  $6.56: the mark-to-market gains and losses and the transformation strategy costs still read as one-offs; GAAP moves 75 classes, the
  batch's largest EPS call); the fiscal-year revenue guides in dollars are BASE, read as growth on the last full year (`rev_guide_usd_b`,
  the UNH, LLY, HON and MMM rule), and the adjusted operating margin guides the guided step (a point, a range's midpoint, or for FY2026
  derived from guided operating profit over revenue); the Q2 2024 targets excluding the pending Coyote sale are used (the pending-deal
  rule); the Q2 2025 release's "not providing revenue or operating profit guidance" ends the 2025 guide (`withdrawn`); no EPS guide until
  FY2026's points ($7.22, $7.28); the Q3 2026 8-K files the release alone, so that print is read from its own tables, its share count
  carried (`shares_note`); CYCLICAL to the FY2022 vintage, DURABLE from the FY2023 10-K, which no longer names cyclicality (label only);
  GENAI and GLP1 out of scope, the 10-Ks' AI words quoted (`ai_quote`, text only); "Fit to Serve", "Transformation 2.0", "Efficiency
  Reimagined" and "Ground Saver" join the anachronism list; the last date is 2026-11-27; CHEAP 101, RICH 101, FAIR 54 of 256 dates;
  the frozen signals at XBULL move 104 classes, a five-year window 53; built in a new session without opening the 2008-2021 outcomes or
  findings (retro/README.md, "UPS 2022-2026").
  HON (Honeywell International Inc., NYSE: HON, CIK 773840), a full-data batch: EPS is GAAP diluted EPS from continuing operations,
  each year from the latest filing that reports it (2003-2008 at GAAP: each year's repositioning and other charges are under half its
  income, and no annual EPS excluding them is published); FY2002 ($(0.31)) and FY2001 ($(0.12)) are losses with no figure excluding only
  their one-offs (the FY2001 10-K gives a per-share effect only), so FY2002 takes the years before it and the history and the P/E window
  start with FY2003 (the MU and NEM rule; 5-7 years in 2008-2009); current-FY EPS is the midpoint of the latest fiscal-year EPS range or
  point in the releases (the Q4 2007 release's "double digit" growth is words, so FY07's $3.16 stands to the Q1 2008 range; the December
  outlook meetings were not filed; the Q2 2008 range without the Consumables Solutions gain as published); BASE is the fiscal-year sales
  guide in dollars read as growth on the last full year (the UNH and LLY rule), the latest quarter's sales growth where none is given,
  plus the buyback; no margin guide; dividends from the Q1 10-Qs' stated rates; the signals are Aerospace and Automation and Control
  Solutions sales, net sales, the segment margin and the pre-tax margin under rule T over 1998-2006 (the combined company's statements
  start with the FY1999 10-K); Yahoo's five later factors (2016-2026 spin-offs and separations) are undone (the price as traded) and the
  builder refuses dates from 2016-10-03 until they are encoded; CYCLICAL on the 10-Ks' "directly tied to cyclical industry and economic
  conditions" (Aerospace), no live theme; HON's profile in `data/business_profiles.json` and `scripts/quality_classify.py` are 2026
  analyses, never inputs; CHEAP 102, FAIR 2, RICH 1 of 105 dates, BUY on all; the signals at BEAR move 39 classes, the largest call; the
  scans caught and the batch corrected a text-only leak of later years' charges into the 2008 models' notes (retro/README.md, "HON").
  From 2010: the 8-K of 2010-11-16 moves Honeywell to mark-to-market pension accounting, applied retrospectively, and is a vintage of its
  own (the MSFT recast rule); the MTM adjustment is read as a one-off (the CAT 2014-2017 rule), so each year is the company's EPS
  excluding it where a Q4 release prints it, in every later vintage (2009 $2.69, 2010 $3.00, 2011 $4.05 with CPG's discontinued
  operations, as the company's measure, 2012 $4.48), and FY2008 on the restated accounting ($1.08, a $3,290M adjustment against $806M of
  net income) is distorted and takes the years before it, so from 2010-11-16 the history and the P/E window start with FY2009 (a one-year
  history for ten weeks, through `hon2_engine.py.tmpl`, the bounds-rule copy); the guides from then exclude the MTM adjustment (the 8-K's
  ~$2.98 without the anticipated adjustment, the ACN rule); the Q4 2011 release's 2012 words give no field; from Q2 2012 the fiscal-year
  segment margin range is a guided step (new for HON); CPG discontinued from Q2 2011, as published; the Q1 2011 release after the close
  dates 2011-04-21; CLOUD out of scope ("Performance Materials and Technologies" now first seen 2012-01-27); RICH 115, CHEAP 76, FAIR 18
  of 209 dates; FY2008 as a gap only moves 84 classes, the MTM as recurring 77, the signals at BEAR 90; built in a new session without
  opening the 2008-2009 outcomes or findings (retro/README.md, "HON 2010-2013"). From 2014: the company's EPS excluding the MTM
  adjustment still (FY13 $4.97, FY14 $5.56, FY15 $6.10; FY16 $6.60 also without the debt refinancing charge, a one-off announced with
  its guide), FY2008 still distorted, the window 5-9 years of 2009-2017 days; from Q3 2016 the frozen ACS signal reads its two
  successors summed, Home and Building Technologies plus Safety and Productivity Solutions (the release's own realignment sentence); the
  AdvanSix spin-off (one share for every 25, Yahoo's 10000:9947 factor of 2016-10-03) is the `distributions` record, prices as traded,
  and the builder refuses dates from 2018-10-01; 19 guides, among them the 8-Ks of 2016-10-06 and 2017-10-10 and the 7.01 slides of
  2016-10-13 (a sales level); the Q4 2016 release's "reaffirming our 2017 earnings guidance" is words, so FY16's $6.60 stands to the Q1
  2017 range; ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope, the 10-Ks' climate sentence and cloud words quoted (text only);
  "Home and Building Technologies" joins the anachronism list; RICH 192, CHEAP 14, FAIR 3 of 209 dates; the signals at XBULL move 136
  classes, FY2008 as a gap only 63; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "HON 2014-2017"). From 2018: the company's EPS excluding the MTM adjustment and the one-offs each Q4 release lists (FY17 $7.11 without
  the Tax Act charge, $7.15 from the 8-K of 2018-08-23, a vintage of its own for the Bendix asbestos revision; FY18 $8.01, FY19 $8.16,
  FY20 $7.10 without the Garrett receivable charges); the Garrett Motion (1 for 10, 2018-10-01) and Resideo (1 for 6, 2018-10-29)
  spin-offs are `distributions` records, prices as traded, the spun businesses in the history, guides and signals as published (no
  discontinued operations), and the builder refuses dates from 2025-10-30; the Q1 2020 suspension is `withdrawn` (new in `build_hon.py`),
  so FY19's $8.16 stands until the Q3 2020 adjusted range; the history holds the ten fiscal years to the latest one from the FY2018 10-K
  (FY2009 and the FY2008 reading leave with the FY2019 10-K); dividends from the Q3 10-Qs' increase sentences; Nasdaq from 2021-05-11
  (`listings`); DURABLE from the FY2019 10-K, whose risk factors no longer say cyclical (label only); EV and CRYPTO out of scope on the
  10-Ks' words (text only); "Honeywell Building Technologies" joins the anachronism list; RICH 195, CHEAP 11, FAIR 3 of 209 dates; the
  signals at XBULL move 45 classes, a five-year window 31, GAAP throughout 21; built in a new session without opening the 2008-2017
  outcomes or findings (retro/README.md, "HON 2018-2021"). From 2022: the company's EPS excluding the MTM adjustment and the listed
  one-offs to FY2023 (FY21 $8.06, FY22 $8.76, FY23 $9.16), GAAP from FY2024, as the adjusted EPS also removes the recurring amortization
  of acquired intangibles from Q2 2024 (FY24 $8.71, then $7.58 from continuing operations; FY25 $6.94, the FY2025 10-K after a further
  impairment; the release's $7.57 until then); Item 6 reserved, three statement years per 10-K; the guides are the company's adjusted
  ranges to the 8-K of 2024-06-03 (its earlier-basis column), then each reconciliation's GAAP range (FY2026 from Q2 2026 Honeywell
  Technologies' $21.05-21.35 and $21.88-21.93, with the Quantinuum deconsolidation gain, as published), and the guided margin step each
  table's stated expansion from Q2 2024 (`seg_margin_step_bp`); the Automation and Control signal is Building Automation plus Industrial
  Automation from Q1 2024 and Aerospace n/r from Q3 2026 (discontinued); the Solstice spin-off (1 for 4, 2025-10-30) is a
  `distributions` record, and the Honeywell Aerospace spin-off (1 for 2) with the 1-for-2 reverse split of 2026-06-29, one 1907:2000
  factor in Yahoo's series, a `distributions` record with `split_ratio` 0.5 and a `splits` record (`on_basis`, new in `build_hon.py`),
  so BASE reads the Technologies sales guides on FY25's sales with Aerospace (-47%); dividends from the 10-Ks' sentences, $0.70 after the
  split from the Q3 2026 10-Q; DURABLE; GENAI and GLP1 out of scope, the 10-Ks' AI, electric-vehicle and online words quoted (`theme_text`,
  text only); "Honeywell Accelerator", "Aerospace Technologies", "Building Automation", "Energy and Sustainability Solutions", "Process
  Automation and Technology" and "Honeywell Technologies" join the anachronism list; the last date is 2026-11-27; RICH 194, CHEAP 33, FAIR
  29 of 256 dates (CHEAP on every date from 2026-07-02, on the guides with Aerospace, then with the Quantinuum gain); a five-year window
  moves 138 classes, the signals at XBULL 94, the amended adjusted EPS 36, the spin-offs as splits 36; built in a new session without
  opening the 2008-2021 outcomes or findings (retro/README.md, "HON 2022-2026").
  WM (Waste Management, Inc., CIK 823768), the forty-fifth ticker, sits in `staging/retrospective/WM` (2008-01-04 to 2026-11-27 so far),
  a full-data batch: NYSE: WMI to the Q2 2009 release, NYSE: WM from the Q3 2009 release (2009-10-29), the first filing read that names it
  (WM is the series key and Yahoo's symbol; the models print each date's symbol, the BKR, SPGI and CB encoding); Yahoo's series has no
  factor, so its close is the close as traded. EPS is diluted EPS before accounting changes, each year from the latest filing that
  reports it; 1997-2000 are losses, so the history and the P/E window start with FY2001 (the MU rule); FY2006-FY2008 are the company's
  'as adjusted' figures excluding only listed one-offs ($1.81, $2.07, $2.22; the ACN rule), 2001-2005 GAAP (no filing prints a full year
  without its items; FY2001 and FY2005 pass the AAPL FY2002 test and its mirror); every release is before the open and a weekly date
  falls between each Q4 release and its 10-K, so the Q4 print's full year extends the history (`fy_actual`); current-FY EPS is the
  midpoint of the company's projection of adjusted EPS (FY2007's Q3 range derived from the release's own $0.04 reduction; FY2009 has
  none until the Q2 2009 release, so FY08's $2.22 stands); no revenue guide in numbers (the yield and volume outlooks are components),
  so BASE is the latest quarter's revenue growth plus the buyback; FY2008's "approximately 18%" operating margin is a guided step
  (+107bp); the signals are the base business yield, the volume change (both in percent of revenues as published; from Q1 2009 the
  'collection and disposal' yield on total company revenues), revenue and two margins, rule T over 1997-2006 (yield and volume from
  2001); DURABLE, no live theme; the preliminary results 8-Ks of 2008 are no print; WM's profile in `data/business_profiles.json`,
  `scripts/quality_classify.py`, `reports/*.json` and the root `wmb_signal_model.py` (Williams, a different company) are never inputs;
  CHEAP 99, FAIR 4, RICH 2 of 105 dates, BUY on all; the signals at BEAR move 38 classes, FY2001 excluded 21, a five-year window 20
  (retro/README.md, "WM"). From 2010: the FY2009-FY2012 10-Ks are four more vintages (ten fiscal years to the latest; FY2001 and the
  FY2000 note leave with the FY2011 10-K); FY2009-FY2012 are the company's 'as adjusted' figures ($2.00, $2.09, $2.14, $2.08; GAAP
  $2.01, $1.98, $2.04, $1.76), FY2011's Oakleaf results line read as an acquisition-year item; the EPS guides are the adjusted
  ranges as published (the Q3 2012 "would adjust our guidance" $2.08-2.13 included), and the Q3 2010 release's fourth-quarter range
  is no field (the UPS rule), so FY2010's $2.09-2.13 stands; no revenue or margin guide in numbers; from the Q4 2009 release the
  yield is printed only on related business revenues, so the signal is the collection and disposal amount over the year-ago
  quarter's revenues (`cd_yield_m`, reproducing 2009's published column); dividends $0.315 to $0.365 from the Q4 releases; Oakleaf
  (2011-07-28) as published; DURABLE, CLOUD out of scope (every live theme's scope quoted from 2012-10-30); CHEAP 112, FAIR 38,
  RICH 59 of 209 dates (RICH on all 53 of 2013); the signals at BEAR move 123 classes, a five-year window 85, no EPS guide 62; built
  in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "WM 2010-2013").
  From 2014: the FY2013-FY2016 10-Ks are four more vintages (no restatement); FY2013-FY2016 are the company's 'Adjusted net income
  and diluted EPS' ($2.15, $2.48, $2.61, $2.91; GAAP $0.21, $2.79, $1.65, $2.65), the 'Further Adjusted' FY2014 $2.30 unused (it
  removes the divested businesses' recurring earnings); the Wheelabrator sale (December 2014) and Puerto Rico in the figures as
  published; the adjusted ranges are the guides, the Q3 2014 release's full-year "$2.41" a point guide, and words and bounds no field
  (the Q3 2016 "at least $2.91", so $2.83-2.86 stands); no revenue or margin guide in numbers (SG&A and operating EBITDA outlooks
  display only); in Q1-Q4 2015 the yield is derived on the release's own total company base, the year-ago revenues less divestitures
  (`yield_base_m`, like the published volume); dividends $0.375 to $0.425 from the Q4 releases; DURABLE, ECOMMERCE and STREAMING out of
  scope, ENERGY_TRANSITION on the watch list from 2015-12-12 on the 10-Ks' interests in oil and gas producing properties and the
  greenhouse gas risk factor (the NEE rule, text only); RICH and AVOID on all 208 dates (17.5-27.0x against a 16.7-17.4x median), and no
  tested encoding moves a class; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "WM 2014-2017"). From 2018: the FY2017-FY2020 10-Ks are four more vintages (FY2007 leaves with the FY2017 10-K; the FY2020 10-K has no
  Item 6 table, so 2018-2020 from its statements); FY2017-FY2020 are the company's adjusted figures ($3.22, $4.20, $4.40, $4.03; GAAP
  $4.41 with the Tax Act's $529M benefit, $4.45, $3.91, $3.52), FY2017's equity compensation tax benefit read as a listed item (adjusted
  in 2017 only) and the 2019-2020 ERP system costs as a project's one-off; the EPS guides are the adjusted ranges (FY2018 $3.97-4.05 to
  $4.13-4.15, FY2019 $4.28-4.38), and FY2020-FY2021 have none (the Q4 2019 outlook gives none, the Q1 2020 release suspends the guidance,
  text only), so FY19's $4.40 and FY20's $4.03 stand; new: from the Q2 2020 release the total revenue growth ranges feed BASE
  (`rev_growth_guide`: FY2020 -5% to -4% without Advanced Disposal, FY2021 +10.75% to +17.5% with it), the EBITDA margin and
  yield-and-volume outlooks display only; the yield on each release's total company base less divestitures, the Q1 2018 print's from the
  10-Q's date (`yield_later`, the release printing percentages only); dividends $0.465 to $0.575 from the Q4 releases; Advanced Disposal
  (2020-10-30) as published; the Q4 2020 full year read on 2021-02-19; a builder fix (an old Q4 print's year no longer re-enters a
  ten-year history it has left), the 522 earlier models byte-identical; DURABLE; ENERGY_TRANSITION on the watch list on the FY2017 10-K,
  out of scope from the FY2018 10-K after the 2017 sale of the oil and gas interests, EV and CRYPTO out of scope, the 10-Ks' cloud,
  e-commerce and electric vehicle words quoted (text only); RICH on all 209 dates (20.2-41.4x against a 17.4-21.1x median), and no tested
  encoding moves more than 3 classes (a five-year window, the signals at XBULL); 99 false calendar-year warnings (the 0.2062 and 0.2097
  tax rates); built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "WM 2018-2021"). From 2022:
  the FY2021-FY2025 10-Ks are five more vintages, each reserving Item 6, so three statement years each, earlier years carried (no
  restatement); FY2021-FY2025 are the company's adjusted figures ($4.84, $5.59, $6.19, $7.23, $7.50; GAAP $4.29, $5.39, $5.66, $6.81,
  $6.70), the Stericycle transaction and integration costs read as an acquisition's one-off and the 2023-2024 collective bargaining costs
  as a listed one-off; no filing guides EPS, so the last full year's adjusted EPS stands on every date; the revenue guides feed BASE as
  growth ranges or points ("approximately 10%", "about 6%") and, from the 2025 outlook, dollar ranges read as growth on the last full
  year (`rev_guide_usd_b`, `rev_base_usd_b`, the builder re-deriving them), Stericycle (closed 2024-11-04) in as published (+15.8% to
  +16.9% for FY2025); the operating EBITDA margin guides display only; the releases come after the close from Q1 2023 (the AVGO, CRM, SCHW
  and NEM rule) and four Q4 prints' full years are read before their 10-Ks; two volume-row seams as published (renewable energy from Q4
  2021, Healthcare Solutions outside it from Q4 2025); dividends $0.65 to $0.945 from the Q4 releases; DURABLE; GENAI and GLP1 out of
  scope with the 10-Ks' AI words quoted (`ai_words`, text only), ENERGY_TRANSITION still out of scope with the FY2021-FY2022 oil and gas
  customer words quoted; "Recycling Processing and Sales" and "WM Legacy Business" join the anachronism list; the last date is 2026-11-27;
  RICH 239, FAIR 17 of 256 dates; a five-year window moves 71 classes, the signals at XBULL 47, the Stericycle readings 12 each; built in a
  new session without opening the 2008-2021 outcomes or findings (retro/README.md, "WM 2022-2026").
  MMM (3M Company, NYSE: MMM, CIK 66740), a full-data batch: EPS is diluted EPS before the extraordinary item and cumulative effects, each
  year from the latest filing that reports it, at the company's figure excluding special (non-recurring) items where a filing on the same
  basis prints it (1997-2001 from the FY1999 and FY2001 10-Ks' tables, 2005-2008 from the Q4 releases; the ACN rule), 2002-2004 as the
  FY2006 10-K restates them for SFAS 123R; no year meets the one-off tests, so the history and the window run ten full years; the 2003
  two-for-one split halves the per-share facts published before it (`splits`, the shared on_basis helper), and Yahoo's 1196:1000 factor
  of 2024-04-01 (the health care spin-off, recorded as a split) follows every date and is undone (the price as traded), the builder
  refusing dates from 2024-04-01; the three 8-Ks updating a 10-K (2007-05-25, 2008-05-19, 2009-05-13) are vintages of their own; each Q4
  print's full year extends the history until its 10-K; current-FY EPS is the latest EPS range's midpoint, the figure excluding special
  items where a release gives both, the reported FY2007 ranges with their stated gain where it gives one, and FY2008's "minimum 10 percent"
  bounds give no field (FY07's $4.98 stands to the Q3 2008 range); BASE is the FY2007 local-currency sales growth range (adjusted for the
  pharmaceuticals divestiture), then the latest quarter's local-currency sales growth as stated (the LLY rule; the 2009 organic volume
  and currency guides display only); the Q2 and Q3 2008 operating margin ranges are a guided step; signals local-currency sales, EPS and
  the operating margin excluding special items, sales and the price change under rule T over 1997-2006; DURABLE (no 10-K says cyclical),
  no live theme; the live `data/business_profiles.json` profile and `scripts/quality_classify.py` are 2026 analyses, never inputs; CHEAP
  96, FAIR 4, RICH 5 of 105 dates, BUY on all; a five-year window moves 29 classes, the signals at BEAR 31 (retro/README.md, "MMM").
  From 2010: seven more vintages (the FY2009-FY2012 10-Ks and the 8-Ks of 2010-05-17, 2011-05-26 and 2013-05-16 recasting segments, the
  last into five; consolidated figures asserted unchanged); EPS at the company's figure excluding special items where printed (FY09 $4.69,
  FY10 $5.75 without the $84M Medicare Part D tax charge), GAAP for FY11 $5.96 and FY12 $6.32 (no special item); the EPS ranges, "GAAP"
  from the Q4 2009 release, at the figure excluding the Medicare charge in 2010, FY2011's with the recurring pension increase and FY2012's
  Q3 range with the Ceradyne costs as published, words (the 8-K of 2010-03-26) keep the last range; the fiscal-year sales ranges in
  dollars (FY2010-FY2012, from the December outlook 8-Ks, the 8-K of 2009-12-08's FY2010 outlook added to the sheet) read as growth on
  the last full year (`rev_guide_usd_b`, the UNH, LLY and HON rule) until an organic local-currency range (from Q2 2012) replaces them;
  the Q2 2010 sales range in dollars feeds nothing (the ACN FY08 rule); "approximately 22.5 percent" (Q3 2010) and FY2012's ranges are
  guided margin steps, "to exceed" a bound with no step; local-currency sales from Q1 2012 are organic plus acquisitions, the two rows
  the table states; the 8-K of 2013-12-17's $0.855 dividend (the OKE rule); CLOUD out of scope, no 10-K naming cloud (`cloud_note`),
  DURABLE; CHEAP 173 (2010-2012 and early 2013), FAIR 1, RICH 35 (from 2013-05-10) of 209 dates; a five-year window moves 70 classes,
  the signals at BEAR 49, every guide reading none; built in a new session without opening the 2008-2009 outcomes or findings
  (retro/README.md, "MMM 2010-2013"). From 2014: seven more vintages (the FY2013-FY2016 10-Ks and the 8-Ks of 2014-05-15, 2016-05-17 and
  2017-05-04 recasting segments; consolidated figures asserted unchanged); GAAP every new year (FY13 $6.72, FY14 $7.49, FY15 $7.58,
  FY16 $8.16), FY2015 with its Q4 restructuring in, as no filing prints the year's diluted EPS without it, while the Q4 2015 print
  takes the release's quarter figures excluding it ($1.80, 22.1%); 2005-2010 keep the company's figures; the Q1 2016 ASU 2016-09
  benefit and Q2 2017's net divestiture gains stay in as reported; the EPS ranges as published, the figure excluding the restructuring
  where both are given (Q3 2015), the 8-K of 2015-12-15's "approximately $7.55" a point (new in `build_mmm.py`), the FY2017 ranges with
  the divestiture gains, the 8-K of 2015-08-04 and the "top half" of 2017-12-12 words; organic local-currency ranges feed BASE every
  year ("approximately flat" is 0); no margin guide; the 8-K of 2014-12-16's $1.025 dividend (the OKE rule); ECOMMERCE, STREAMING and
  ENERGY_TRANSITION join the live themes, out of scope with the 10-Ks' words read (`theme_note`: no e-commerce or streaming words,
  climate change only as a disaster affecting operations), CLOUD out of scope on the FY2015-FY2016 10-Ks' accounting-standard and
  library-platform cloud words, DURABLE; RICH 208, FAIR 1 (2014-01-31) of 209 dates, and only a five-year window and the signals at
  BEAR or XBULL move a class (1 each); built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "MMM 2014-2017"). From 2018: five more vintages (the FY2017-FY2020 10-Ks and the 8-K of 2018-05-08 recasting the FY2017 10-K for
  ASU No. 2017-07, its operating margin moving and every other consolidated figure asserted unchanged); the company's adjusted EPS from
  each release's and 10-K's reconciliation (FY17 $9.17 without the TCJA, FY18 $10.46 without the TCJA adjustments and the Minnesota
  settlement, FY19 $9.10 without the litigation charges and Venezuela, FY20 $8.74), 3M's special items read as listed one-offs as decided
  in 2008; gains on sale of businesses become a special item in 2020, so FY2019 is $8.88 from the Q4 2020 release (`prior_eps`, the UPS
  encoding) and FY2018 $9.91 from the FY2020 10-K, FY2017 keeping its gains (a seam); the 8-K of 2021-03-22's pension restatement is
  non-GAAP by its own words, not a vintage; the prints at the adjusted figures where a release reconciles the quarter (12 of 16), as
  reported otherwise; the adjusted EPS ranges where a release gives both; the Q3 2019 release's fourth-quarter organic local-currency range
  (-3 to -1%) is method r2's next-quarter BASE input (`q_rev_guide_lc`, new); the Q1 2020 release withdraws the FY2020 outlook
  (`withdrawn`, new: every earlier field of the year void), so FY19's $9.10 stands and BASE follows the latest quarter to the Q4 2020
  print; the 2020 monthly sales 8-Ks are no print, their quarter estimates in dollars no field; the $1.36 dividend from the Q4 2017
  release's exhibit 99.2; four segments from the FY2019 10-K; EV and CRYPTO out of scope (automotive electrification a market 3M serves;
  no crypto words; `ev_note`, `crypto_note`, text only), DURABLE; RICH 158, CHEAP 27, FAIR 24 of 209 dates; a five-year window moves 99
  classes, the signals at XBULL 110, GAAP EPS 33; built in a new session without opening the 2008-2017 outcomes or findings
  (retro/README.md, "MMM 2018-2021"). From 2022: six more vintages (the FY2021-FY2025 10-Ks, Item 6 reserved, so three years from
  each statement of income, and the 8-K of 2022-04-26 updating the FY2021 10-K); GAAP EPS from FY2022 (FY22 $10.18, then $7.07 from
  continuing operations; FY24 $7.26, FY25 $6.00), as the company's adjusted figures from Q1 2022 also remove the recurring net costs for
  significant litigation (then the manufactured PFAS products' results and the Solventum shares' value), 2019-2021 keeping the FY2021
  10-K's previous-basis $8.79, $8.85, $10.12 (FY2020's from the Q4 2021 release, `prior_eps`); FY2023 ($(12.63), the PWS and Combat Arms
  charges) a loss, excluded ("ex-FY23", `eps_excluded`, new in `build_mmm.py`), so FY22's $10.18 anchors 2023-2024; the prints as
  reported through `mmm2_engine.py.tmpl` (the wording copy), EPS growth on a year-ago loss on its absolute value (the CAT rule), the price
  contribution n/r from Q1 2022; the Solventum spin-off (2024-04-01, one share for every four) is the `distributions` record (Yahoo's
  1196:1000 factor undone for the days before it, prices as traded; the history keeps Health Care until the FY2024 10-K); every EPS guide
  from Q3 2022 is adjusted only (`adj_note`, no field: the Q2 2022 GAAP range stands, the UNH 2016 reading), and the adjusted organic sales
  ranges (PFAS products out) feed BASE as the 2007 divestiture-adjusted range, bounds no field (`rev_bound`); dividends $1.49-$1.51, then
  $0.70 from the Q2 2024 10-Q, $0.73, $0.78; GENAI and GLP1 out of scope (`ai_note`, `glp1_note`, text only), DURABLE; "3M eXcellence" and
  "Madison Fire" join the anachronism list; the last date is 2026-11-27; CHEAP 152, RICH 101, FAIR 3 of 256 dates; the adjusted EPS
  guides move 41 classes, the continuing figures from the spin date 26, the signals at BEAR 22; built in a new session without opening
  the 2008-2021 outcomes or findings (retro/README.md, "MMM 2022-2026").
  PYPL (PayPal Holdings, Inc., NASDAQ: PYPL, CIK 1633917), the forty-seventh ticker, sits in `staging/retrospective/PYPL` (2016-01-29 to 2026-11-27 so far), a full-data batch:
  the stock traded regular way from its 2015-07-20 separation from eBay (Yahoo's when-issued days from 2015-07-06 unread), and eBay's
  prices or PayPal's figures as part of eBay are never substituted (the CTVA and KMI rule), so `retro/build_pypl.py`'s gate refuses
  every weekly date of 2008-01-04 to 2016-01-22 (421) with its reason (`staging/retrospective/PYPL/GATE.md`): 394 have no PYPL share,
  27 no full year of PayPal's own EPS (the Form 10 prints combined statements with no historical EPS, its pro forma 2014 $0.31 unused,
  the CTVA, CHTR and FANG rule); the Q4 2015 release (2016-01-27 after the close) first prints one, so 101 dates are built from
  2016-01-29. EPS is GAAP diluted, the pre-separation years on the distributed shares as the 10-Ks publish them (the non-GAAP figures
  also remove recurring stock-based compensation and amortization: the AVGO, PFE, V and CTVA rule); FY2014 ($0.34) is distorted by its
  listed $646M tax item against $419M of net income (the AAPL FY2002 test) and leaves the history with the years before it, so the
  history starts with FY2015's $1.00 (kept at GAAP, the batch's largest call: 55 classes); current-FY EPS is the latest GAAP range's
  midpoint, BASE the next-quarter FX-neutral revenue guide as stated (against a pro forma base) plus the buyback, the fiscal-year dollar
  range the segment bridge, no margin step (non-GAAP margin guides only); signals TPV, active customer accounts, revenue, the
  transaction margin and the GAAP operating margin under rule T over the Form 10's 2010-2014 and 2015; the market statistics run from
  the listing while under a year (the AVGO rule); DURABLE, no live theme (CRYPTO, the one scoped to payments networks, live only from
  2020-10-21); no dividend; CHEAP 54, RICH 44, FAIR 3 (RICH on every date from the Q1 2017 print); the live `pypl_signal_model.py`, any
  PYPL profile in `data/business_profiles.json` and `scripts/quality_classify.py` are 2026 analyses, never inputs (retro/README.md, "PYPL"). From 2018 (a full-data batch,
  `gen_pypl_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none
  refused; GAAP every year (FY17 $1.47, FY18 $1.71, FY19 $2.07, FY20 $3.54), as no year meets the one-off tests on each Q4 release's listed
  items and the strategic investment gains and losses are read as recurring marks (FY2020 at $2.30 without its stated $1.24 moves 6
  classes); each 10-K's five years, FY2015 carried after the FY2020 10-K (`carried_from`); from Q1 2020 the releases are slide images read
  from their text layer, Q1 2020's figures from its same-day 10-Q (`figures_source`); points ('~$3.20') are one-value guides, the 2020 GAAP
  EPS growth guides convert on FY2019's $2.07, the Q1 2020 withdrawal leaves FY19's $2.07 standing to the Q2 2020 print (`withdrawn`), and
  the Q3 and Q4 2021 quarter guides given at spot only are BASE as stated; the 2018 metric redefinition is a seam under the 2016 rule-T
  thresholds; CRYPTO on the watch list from its 2020-10-21 live date on the 10-Ks' competitor words, with a net-zero factor pair from the
  FY2020 10-K, which names PayPal's own crypto service (the V encoding), EV out of scope; "iZettle", "Hyperwallet", "Honey Science" and
  "Paidy" join the anachronism list; RICH 159, FAIR 40, CHEAP 10 of 209 dates; the non-GAAP guide moves 126 classes, the signals at
  XBULL 60; built in a new session without opening the 2016-2017 outcomes or findings (retro/README.md, "PYPL 2018-2021"). From 2022 (a full-data batch,
  `gen_pypl_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the
  last-date rule of the other 2022-2026 batches; no Yahoo factor), none refused; each 10-K reserves Item 6, so three statement years per
  vintage, earlier years carried, the ten fiscal years to the latest one (a builder cut that moves no earlier model); GAAP every year
  (FY21 $3.52 to FY25 $5.41; no year near the one-off tests; the 2024 non-GAAP methodology includes stock-based compensation but still
  removes recurring amortization); the releases are slides to Q4 2023 and HTML tables from Q1 2024, filed before the open from Q1 2024;
  the FY2026 EPS guide in words ('Mid-single digit decline', `eps_words`) gives no field, so FY25's $5.41 stands to the Q3 2026 '~$5.07';
  revenue guides in words (Q2, Q3 2024) or none (from Q4 2024) give no BASE input, and with no fiscal-year revenue guide BASE is the
  latest quarter's FX-neutral growth as stated (`sales_fxn_pct`, 122 dates); the dividend of $0.14 a quarter from the Q3 2025 release
  (`dividends`, new); CRYPTO stays on the watch list with its net-zero factor pair, GENAI and GLP1 out of scope (`ai_quote`, text
  only); "Fastlane", "PayPal Open", "PayPal World" and "agentic commerce" join the anachronism list; CHEAP 238, RICH 15, FAIR 3 of 256
  dates (CHEAP on every date from 2023-02-10, the window's median 36-49x against 7-23x); no tested encoding moves more than 18 classes
  (the signals at XBULL; the non-GAAP guide 16); built in a new session without opening the 2016-2021 outcomes or findings
  (retro/README.md, "PYPL 2022-2026").
  NFLX (Netflix, Inc., Nasdaq: NFLX, CIK 1065280), the fiftieth ticker, sits in `staging/retrospective/NFLX` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served a generic client name on 2026-11-30): the CRM machinery (`build_nflx.py`,
  `nflx_engine.py.tmpl`, `retro/generators/nflx/`) with a calendar fiscal year; prices as traded (Yahoo's 2015 seven-for-one and 2025
  ten-for-one splits undone, x70; the 2004 two-for-one is the `splits` record and precedes every filing a model reads); EPS is GAAP diluted
  (the non-GAAP figures exclude stock-based compensation, which recurs); 1998-2002 are losses and FY2005 is excluded by the mirror of the
  AAPL FY2002 test (its $34,905K deferred tax benefit against $7,122K of net income without it, no GAAP figure without it), taking
  FY2003-FY2004 with it, so the history and the P/E window start with FY2006 (2006-01-01; the listing rule never binds; one year of history
  and the bounds rule to 2008-01-18); current-FY EPS is the fiscal-year GAAP EPS range's midpoint, an unfiled FY2008 update the Q1 2008
  release mentions unused; BASE is the next-quarter revenue guide in dollars against the year-ago quarter; no margin guide, no dividend;
  signals the 10-Ks' key metrics (churn, subscriber acquisition cost, gross margin) with subscriber growth and the operating margin, rule T
  over 1997-2006 as published (start-up years in; churn on four fourth-quarter changes); DURABLE, no live theme (the 10-Ks' VOD and Internet
  delivery words stay in the "why"); the 2009 credit line and senior notes are balance text; Qwikster and House of Cards join the
  anachronism list; CHEAP 76, FAIR 21, RICH 8 of 105 dates, BUY on all; no EPS guide moves 69 classes, the signals at BEAR 62, FY2005 kept
  or a gap 29 (retro/README.md, "NFLX"). From 2010 (a full-data batch, `gen_nflx_1013.py` appending to the 2008-2009 sheet, every earlier
  fact asserted unchanged): the FY2009-FY2012 10-Ks are four more vintages, GAAP every year (FY09 $1.98, FY10 $2.96, FY11 $4.16, FY12 $0.29;
  no year near the one-off tests), FY2005 still excluded with the years before it; FY2011 is the Q4 letter's $4.26 until the 10-K, whose
  $9.0 million settlement restates the Q4 2011 print from 2012-02-13 (`restated`, the JPM and SCHW encoding, new in `build_nflx.py`);
  current-FY EPS is the FY2010 GAAP range's midpoint, then, as the letters from Q4 2010 give no fiscal-year range ("we will be doing less
  calendar year guidance"), the last full year's EPS (the rollover rule; the Q4 2011 letter's FY2012 loss words give no field); the
  next-quarter revenue guide in dollars to Q3 2010, then segment ranges only (no total is stated and none is derived: the MSFT segment rule),
  so BASE is the latest quarter's revenue growth; the FY2010 "annual operating margin of approximately 11%" (management's commentary, a filed
  exhibit 99.2) is a guided step, the later domestic targets components; churn and subscriber acquisition cost are domestic in 2011 and
  n/r from Q1 2012, consolidated subscribers n/r from Q4 2012, through `nflx2_engine.py.tmpl`, the None-tolerant copy; the convertible
  notes, the 2021 notes and the conversion are balance text; DURABLE, CLOUD out of scope on the 10-Ks' own AWS words (text only), STREAMING
  not live; CHEAP 64, FAIR 22, RICH 123 of 209 dates (RICH on all 50 of 2013 on FY12's $0.29); the signals at BEAR move 36 classes, no
  EPS guide in 2010 16; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "NFLX 2010-2013"). From 2014 (a full-data batch, `gen_nflx_1417.py` appending to the 2008-2013
  sheet, every earlier fact asserted unchanged): the FY2013-FY2016 10-Ks are four more vintages, GAAP every year (FY13 $1.85, FY14 $4.32,
  FY15 $0.28, FY16 $0.43; the Q4 2014 and Q4 2015 tax accrual releases under half the year), the ten fiscal years to the latest one (2006
  and the FY2005 note leave with the FY2016 10-K); the seven-for-one split is the second `splits` record, effective on Yahoo's date,
  2015-07-15 (prices as traded, x70 then x10; per-share facts published before it divided by 7 by the shared on_basis helper, now in
  `build_nflx.py`); no fiscal-year guide, so the last full year's EPS stands (the rollover rule; the break-even and operating income words
  and the 2017 revenue bound give no field); the letters' forecast column is streaming-only to Q4 2016 (no total derived, so BASE is the
  latest quarter's revenue growth) and from the Q1 2017 letter a consolidated revenue point (the level rule); the FY2017 "about 7%"
  operating margin target is a guided step (+270bp); the subscriber signal reads the global streaming members from the Q1 2014 letter
  (n/r on Q4 2013) through `nflx3_engine.py.tmpl`; CLOUD, ECOMMERCE, STREAMING (Netflix's own market, the LLY GLP1 reading) and
  ENERGY_TRANSITION out of scope (text only); "Narcos" and "Stranger Things" join the anachronism list; RICH on all 209 dates (96-1,252x
  the last full year's EPS), and only a five-year window moves a class (67); built in a new session without opening the 2008-2013
  outcomes or findings (retro/README.md, "NFLX 2014-2017"). From 2018 (a full-data batch, `gen_nflx_1821.py` appending to the 2008-2017
  sheet, every earlier fact asserted unchanged): the FY2017-FY2020 10-Ks are four more vintages, GAAP every year (FY17 $1.25 with the
  $79.1 million Tax Act charge, under half the year and no figure without it; FY18 $2.68, FY19 $4.13, FY20 $6.08), the ten fiscal years
  to the latest one; no letter gives a fiscal-year EPS or revenue figure, so the last full year's EPS stands (the rollover rule); every
  letter's consolidated next-quarter revenue point is BASE (the level rule: +16% to +41%); each year's operating margin target is a
  guided step (FY2018 10%, then the "10%-11%" range at its midpoint, `op_margin_range`, new, through the "lower end" words; FY2019 13%;
  FY2020 16%, then 18%; FY2021 19%, then 20%); the subscriber signal reads total memberships to Q3 2018 and the summary table's paid
  memberships from Q4 2018 (a seam, `subs_paid`, through `nflx4_engine.py.tmpl`); the 2019-01-02 reclassification of personnel costs into
  cost of revenues is in the gross margin as each letter shows both columns; the $5 billion repurchase authorization of March 2021 and the
  2021 repurchases are capital-return text (`buyback_programs`, new for NFLX); the debt 8-Ks and revolver amendments are balance text;
  DURABLE, every live theme out of scope on the 10-Ks' own words (EV and CRYPTO from their live dates: no 10-K names them; the e-commerce
  competitor sentence quoted, text only); "Bridgerton" and "Squid Game" join the anachronism list; RICH 44 (2018, on FY17's $1.25), FAIR
  10, CHEAP 155 (every date from the Q4 2018 print, the ten-year median 116-131x holding 2012's and 2015-2016's low earnings); a five-year
  window moves 75 classes, no margin step 44, the signals at BEAR or XBULL 38; built in a new session without opening the 2008-2017
  outcomes or findings (retro/README.md, "NFLX 2018-2021"). From 2022 (a full-data batch, `gen_nflx_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule of the other 2022-2026 batches),
  none refused; the FY2021-FY2025 10-Ks reserve Item 6, so each vintage takes three years from its statement of operations, earlier years
  carried, the ten fiscal years to the latest one; GAAP every year (FY21 $11.24, FY22 $9.95, FY23 $12.03, FY24 $19.83, FY25 $2.53 after the
  split; no year near the one-off tests, the Q3 2025 Brazilian tax expense in as reported); the ten-for-one split is the third `splits`
  record, effective on Yahoo's date, 2025-11-17 (per-share facts published before it divided by 10, prices as traded); no fiscal-year EPS
  guide, so the last full year's EPS stands (the rollover rule); every letter's next-quarter revenue point is BASE (+0.9% to +17.3%); each
  year's operating margin target is a guided step (FY2022 19%-20% to FY2026 31.5%, the Q2 2025 F/X-neutral 29.5% as targeted, the FY2026
  figure with the then pending merger's acquisition costs as published); the fiscal-year revenue guides in dollars set the bridge only;
  paid memberships to Q4 2024, n/r from Q1 2025 (the company stops reporting them) through `nflx5_engine.py.tmpl`; the repurchase
  authorizations ($10B, $15B, $25B) and the debt are text; the Warner Bros. Discovery merger (agreed 2025-12-04, terminated 2026-02-27 with
  a $2.8 billion fee to Netflix) is balance text only, never in a figure; DURABLE (the FY2022-FY2025 10-Ks' one "cyclical" is advertising
  spend, the CHTR reading); GENAI and GLP1 out of scope on the 10-Ks' own words (the FY2023-FY2025 generative AI sentences quoted,
  `ai_reading`, text only); "KPop Demon Hunters" joins the anachronism list; CHEAP and BUY on all 256 dates (the ten-year window's median
  48-116x holding 2015-2017's low earnings); only a five-year window moves a class (64); built in a new session without opening the
  2008-2021 outcomes or findings (retro/README.md, "NFLX 2022-2026").
  META (Facebook, Inc., NASDAQ: FB, CIK 1326801), the forty-ninth ticker, from its 2012-05-18 listing (2012-05-18 to 2026-11-27 so far),
  a full-data batch: META is the series key and Yahoo's symbol, the models print Facebook, Inc. and FB (`LISTED_SYMBOL`, the BKR
  encoding); every weekly date before the listing (228, 2008-01-04 to 2012-05-11) is refused, no pre-IPO price standing in (the CTVA and
  KMI rule), and from the listing none is refused (86 built). EPS is GAAP diluted EPS attributable to Class A and Class B common
  stockholders, each year from the latest filing that reports it, the S-1/A's pre-IPO years counting as years of the history (the AVGO
  and GOOG rule; the batch's deciding call: without them no date of 2012-2013 can be built); FY2007-FY2008 are losses and the first
  years, so the history starts with FY2009 ($0.10, $0.28, $0.46); FY2012 ($0.01) is excluded as distorted by the IPO's Pre-2011 RSU
  expense ($1,038M plus $94M of payroll tax against $53M of net income; the non-GAAP $0.53 also removes recurring share-based
  compensation), as the latest year ("ex-FY12", the NKE FY2018 rule); no filing guides revenue, EPS or a margin, so FY11's $0.46 stands
  on every date and BASE is the latest quarter's revenue growth plus the net buyback (the preferred conversion and RSU settlement in as
  published); the P/E window runs from the listing (one trading day on 2012-05-18, volatility n/a there: the AVGO rule); the signals are
  GOOG's with monthly active user growth where GOOG has its receivables gap, under rule T over the S-1/A's 2007-2011 (start-up years in)
  and its two MAU growth rates; DURABLE (a season, not a cycle), CLOUD out of scope; WhatsApp, Oculus, Reality Labs and Meta Platforms join
  the anachronism list; CHEAP 66, FAIR 20 of 86 dates, BUY on all; FY2012 kept at GAAP moves 39 classes, the signals at BEAR 28
  (retro/README.md, "META"). From 2014 (a full-data batch, `gen_meta_1417.py` appending to the 2012-2013 sheet, every earlier fact
  asserted unchanged): 209 dates to 2017-12-29, none refused; FY13 $0.60, FY14 $1.10, FY15 $1.29 and FY16 $3.49 are GAAP and kept (no
  filing lists a one-off; the releases call their non-GAAP exclusions recurring), each Q4 print's year extending the history until its
  10-K, FY2012 still excluded ("ex-FY12"); still no guide, dividend, split or name change (the 2016 Class C stock dividend was proposed
  and withdrawn, never paid); the 8-K of 2016-11-18's $6.0 billion repurchase program is text only (`buyback_programs`, new; 6 false
  calendar-year warnings on its "first quarter of 2017"), the 2017 repurchases reaching BASE through the diluted shares; WhatsApp and
  Oculus as published, the 8-K/A's pro forma unused; ASU 2016-09 (FY2016) and the restated 2016 year-ago quarters as published;
  ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope (no FY2013-FY2016 10-K names the cloud, e-commerce, streaming, climate or
  oil); a text fix names the outlook words' own document (the 2013-02-01 model had named the FY2012 10-K a day early); Cambridge
  Analytica and Libra Association join the anachronism list; FAIR 115, CHEAP 58, RICH 36, BUY on 204 of 209; FY2012 kept at GAAP moves
  128 classes, the signals at XBULL 139 and at BEAR 124; built in a new session without opening the 2012-2013 outcomes or findings
  (retro/README.md, "META 2014-2017") From 2018 (a full-data batch, `gen_meta_1821.py` appending to the 2012-2017 sheet, every
  earlier fact asserted unchanged): 209 dates to 2021-12-31, none refused; FY17 $5.39, FY18 $7.57, FY19 $6.43 and FY20 $10.09 are GAAP and
  kept, as the releases give the Tax Act's, the FTC and Altera charges' and the 2020 tax election's per-share effects only, never an EPS
  without them (derived figures move 37 classes, FY2019 alone 35, the batch's largest EPS call); each vintage holds the ten fiscal years to
  its latest one (FY2009 and FY2010 leave; 1 class); the 2020-2021 outlook commentary is words and cost components (display only), and the
  Q3 2021 release's Q4 range ($31.5-34 billion) is the one guide, BASE against the year-ago quarter (`guides`, new; 3 classes); Meta
  Platforms, Inc. from the 8-K of 2021-10-28 (`company_names`, new), the symbol staying FB (its MVRS sentence an intention); EV and CRYPTO
  out of scope, the 10-Ks' Libra and Diem words quoted (`theme_words`, text only); Calibra, Diem Association, Horizon Worlds and Meta
  Verified join the anachronism list; CHEAP 171, FAIR 28, RICH 10, BUY on all 209; a five-year window moves 66 classes, the signals at
  BEAR 48; a first-draft text leak (later years' one-offs in the FY2017-FY2018 vintages' note) was caught by `retro_tool run` and
  `forward_refs.py` and corrected before any outcome; built in a new session without opening the 2012-2017 outcomes or findings
  (retro/README.md, "META 2018-2021"). From 2022 (a full-data batch, `gen_meta_2226.py` appending to the 2012-2021 sheet, every earlier
  fact asserted unchanged): 256 dates to 2026-11-27 (the last-date rule), none refused, no Yahoo factor; FY21 $13.77, FY22 $8.59, FY23
  $14.87, FY24 $23.86 and FY25 $23.49 are GAAP and kept, as the releases give the 2022-2023 restructuring's, the 2023 legal accrual's and
  the Q3 2025 $15.93 billion income tax charge's per-share or tax-rate effects only, never a year's EPS without them (FY2025 at a derived
  $29.69 moves 37 classes, the batch's largest EPS call); each 10-K reserves Item 6, so three statement years per vintage, earlier years
  carried, the ten fiscal years to the latest one (FY2012, excluded, leaves with the FY2022 10-K); every release's next-quarter total
  revenue range is a `guides` fact, BASE against the year-ago quarter (the expense, capex and tax outlooks display only); NASDAQ: META
  from 2022-06-09, the date the 8-K of 2022-05-31 states (`listings`, new for META); dividends $0.50 a quarter from the Q4 2023 release's
  8-K and $0.525 from the Q1 2025 10-Q, the first filing that states it (`dividends`, new); Facebook MAUs are not reported from Q1 2024,
  so that signal is n/r (BASE) through `meta2_engine.py.tmpl`, the None-tolerant copy (Family DAP display only; DAP in its place moves 18
  classes); the 2026 Class C stock dividend (declared, contingent, unpaid), the METAM preferred stock and the unsettled forward sales are
  text only; GENAI and GLP1 out of scope, the 10-Ks' generative AI, AI-competition and cloud words quoted (`theme_words`, text only);
  Llama, Meta Superintelligence Labs and Founder Alignment Agreement join the anachronism list; FAIR 103, CHEAP 78, RICH 75 of 256 dates;
  the signals at XBULL move 160 classes, a five-year window 90; built in a new session without opening the 2012-2021 outcomes or findings
  (retro/README.md, "META 2022-2026").
  AXP (American Express Company, NYSE: AXP, CIK 4962), the forty-eighth ticker, sits in `staging/retrospective/AXP` (2008-01-04 to 2026-11-27 so far), a full-data batch:
  EPS is GAAP diluted EPS from continuing operations before accounting changes, each year from the latest filing that reports it (1997-2000
  the consolidated company with Ameriprise as first reported, 2001 on from continuing operations, a seam as published; no filing prints a
  figure excluding only one-offs, 1998 kept at GAAP; no year meets the one-off tests, so the window runs ten full years); Yahoo's 10000:8753
  factor of 2005-10-03 (the Ameriprise spin-off) is a `distributions` record, undone for the days before it (prices as traded), and its
  3:1 split of 2000-05-11 stays in (every per-share fact is post-split); each Q4 print extends the history until its 10-K and restates
  the prior year it republishes (`restates`); current-FY EPS is the 8-K of 2008-01-10's FY2007 range ($3.38-3.40), then FY2008's "4 to 6
  percent" growth converted on FY07's $3.39 (the UPS `eps_growth` rule) until the Q2 2008 release withdraws it (`withdrawn`), FY2009 none;
  no revenue or margin guide (billed business and write-off outlooks are components, the long-term targets words), so BASE is the latest
  quarter's revenue growth net of interest expense plus the buyback; signals revenue growth, card billed business growth, the provisions'
  share of revenue, the expense gap and the pre-tax margin, rule T over 1997-2006; dividends $0.15, then $0.18 from the Q4 2007 supplement;
  DURABLE (no 10-K says cyclical), no live theme; Loyalty Partner, Accertify, Centurion Lounge, InAuth and Resy join the anachronism list;
  CHEAP on all 105 dates (BUY 90, ACCUMULATE 8, WATCHLIST 7); the signals at BEAR move 22 classes, a five-year window 15, Yahoo's adjusted
  prices 6, no guide reading any (retro/README.md, "AXP") From 2010 (a full-data batch, `gen_axp_1013.py` appending
  to the 2008-2009 sheet, every earlier fact asserted unchanged): four more vintages (the FY2009-FY2012 10-Ks, ten years each, 2005 on from
  their five-year summaries on the two-class method, the years before from the FY2008 vintage); GAAP from continuing operations (FY09
  $1.54 after the preferred accretion, FY10 $3.35, FY11 $4.09), except FY2012 at the Q4 2012 release's $4.40 excluding the restructuring,
  the Membership Rewards estimation expense and the cardmember reimbursements (GAAP $3.89; the ACN rule, in every vintage that holds the
  year; 33 classes, the batch's largest EPS call); the 2010 prints read across the prospective consolidation of the securitized loans, as
  published (a seam); no guide in numbers in any filing (the 2011-01-19 and 2013-01-10 pre-announcements give a quarter's EPS, no field), so
  the last full year stands and BASE is the latest quarter's revenue growth plus the buyback; dividends $0.20 (8-K of 2012-03-26) and $0.23
  (8-K of 2013-04-30), the capital-plan 8-Ks intentions; DURABLE ("countercyclical" is the capital buffer), CLOUD out of scope from
  2012-10-30 with every live theme's scope quoted (no 10-K names cloud); RICH 65 (50 of 2010, on FY09's $1.54), CHEAP 114 (2011-2012),
  FAIR 30 of 209 dates; a five-year window moves 114 classes, the signals at BEAR 64; a first-draft text leak (later 10-K years in the
  FY2009-FY2011 vintages' "why") was caught by a year scan and corrected before any commit; built in a new session without opening the
  2008-2009 outcomes or findings (retro/README.md, "AXP 2010-2013"). From 2014 (a full-data batch, `gen_axp_1417.py` appending to the 2008-2013
  sheet, every earlier fact asserted unchanged): four more vintages (the FY2013-FY2016 10-Ks; the FY2015 10-K revises 2011-2014 revenues
  for the co-brand partner payments, as published); FY2013 $4.91, FY2015 $5.38 and FY2016 $5.93 are the Q4 releases' EPS excluding their
  listed one-offs (the merchant litigation settlement, the Enterprise Growth charge, the restructuring charges; GAAP $4.88, $5.05, $5.65;
  the ACN rule, in every vintage that holds the year), FY2016's keeping the Costco portfolio gain as the company's figure does, FY2014 GAAP
  $5.56 with its gains and charges; the EPS ranges as published from the Q3 2015 release (FY2015 $5.20-5.35, FY2016 $5.40-5.70 then
  $5.90-6.00, FY2017 $5.60-5.80 then $5.80-5.90), for 2016 the range excluding the restructuring charges where a release gives a GAAP one
  beside it (`basis`), the Q1 2015 "flat to modestly down" words and "at least $5.60" a bound; no revenue guide, so BASE is the latest
  quarter's revenue growth plus the buyback; the business travel joint venture, the partner payments reclassification, the held-for-sale
  co-brand loans and the two gains booked as expense reductions are seams as published; dividends $0.26 to $0.35 from the declaring 8-Ks;
  DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION read as out of scope, each live theme quoted with the vintage's own 10-K words
  (`theme_words`, text only: the FY2013-FY2014 10-Ks' "cloud based accounts" and payment systems "in e-commerce"); "globally integrated
  payments company" joins the anachronism list; RICH 111, FAIR 67, CHEAP 31 of 209 dates; the signals at BEAR move 89 classes, at XBULL
  47, a five-year window 52, the adjusted EPS readings 3; built in a new session without opening the 2008-2013 outcomes or findings
  (retro/README.md, "AXP 2014-2017"). From 2018 (a full-data batch, `gen_axp_1821.py` appending to the 2008-2017 sheet, every earlier
  fact asserted unchanged): four more vintages (the FY2017-FY2020 10-Ks; the revenue recognition standard applied from 2016 as the FY2018
  10-K restates it, 2015 and earlier as first published, a seam; the preliminary quarterly recast 8-K of 2018-03-09 is no vintage);
  FY2017 $5.87 excluding the Tax Act charge (GAAP $2.97, then $2.99), FY2018 GAAP $7.91 until the Q4 2019 release prints $7.33 without
  its discrete tax benefits (from that date, the `prior_eps` reading), FY2019 $8.20 without the Q1 litigation-related charge (the ACN
  rule, in every vintage that holds each year), FY2020 GAAP $3.77 with the COVID-19 reserve builds (a lender's recurring credit cost);
  the EPS ranges as published (FY2018 $6.90-7.30 then $7.30-7.40, "at the high end" words; FY2019 the adjusted $7.85-8.35 beside the GAAP
  range, `basis`; FY2020 $8.85-9.25), the Item 7.01 Investor Update of 2020-03-17 withdrawing the FY2020 outlook (`withdrawn`) and
  guiding Q1 2020 revenue 2-4% FX-adjusted, FY2021 none (FY20's $3.77 stands); new: revenue growth guides feed BASE (`rev_growth`, the
  next quarter's `q_rev_growth` first: FY2018 9-10%, FY2019 8-10%, Q4 2019 8-10%, FY2020 8-10% FX-adjusted; "at least" a bound); the
  earnings 8-Ks before the open from Q1 2019 keep their date; dividends $0.39 (2018-09-25) and $0.43 (2019-09-24); DURABLE (each
  "cyclical" is the countercyclical capital buffer); EV out of scope, CRYPTO on the watch list from 2020-10-21 on the FY2019 and FY2020
  10-Ks' competitor words ("digital currencies ..., blockchain and similar distributed ledger technologies"; `crypto_quote`, the V and
  JPM encoding, text only, no factor pair: no AXP crypto offering); "Kabbage" joins the anachronism list; RICH 104, CHEAP 64, FAIR 41
  of 209 dates (RICH on all of 2021 on FY20's $3.77); the signals at BEAR move 93 classes, FY2017 at GAAP 64, no EPS guide 61, the
  withdrawal unread 23, FY2020 excluded 19; 13 false calendar-year warnings (+2059.8bp); built in a new session without opening the
  2008-2017 outcomes or findings (retro/README.md, "AXP 2018-2021"). From 2022 (a full-data batch, `gen_axp_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule of the other 2022-2026
  batches; no Yahoo factor), none refused; five more vintages (the FY2021-FY2025 10-Ks, Item 6 reserved, so three statement years each,
  earlier years carried, no restatement); GAAP EPS (FY21 $10.02, FY22 $9.85, FY23 $11.21, FY25 $15.38; the Amex Ventures and GBTG book
  value marks read as recurring) except FY2024 at the Q4 2024 release's $13.35 excluding the Accertify gain (GAAP $14.01; the ACN rule);
  the EPS ranges of every release (the Q2 and Q3 2024 ranges with the Accertify gain used as published, the only ranges given; for FY2026
  the Q3 2026 range excluding the GBTG gain beside the GAAP one, `basis`; the Q3 2022 "above" a bound); the fiscal-year revenue growth
  ranges and points feed BASE (`rev_growth`: 18-20% to 9-10%, "around 9 percent" and "10 percent" points); every release before the
  open; dividends $0.52 to $0.95 from the declaring 8-Ks; BEAR FY19-FY20 (-54.0%/yr) on every date; GENAI and GLP1 read as out of scope
  (JPM and V), each 10-K's AI words quoted (`theme_words`, text only; the FY2024 10-K names generative AI as a possible disintermediator),
  CRYPTO stays on the watch list without a factor pair; "premium lifestyle brand" joins the anachronism list; RICH 173, FAIR 50, CHEAP 33
  of 256 dates (RICH on 150 of 152 from 2024); the signals at BEAR move 83 classes, a five-year window 66, no EPS guide 61, FY2020 excluded 59, the batch's EPS readings 0-4; 52 false calendar-year warnings (0.2035); built in a new session without
  opening the 2008-2021 outcomes or findings (retro/README.md, "AXP 2022-2026").
  WFC (Wells Fargo & Company, NYSE: WFC, CIK 72971), the forty-sixth ticker, sits in `staging/retrospective/WFC` (2008-01-04 to 2026-11-27 so far),
  a full-data batch and the second bank: the JPM engine's bank signal set (revenue, credit cost, the expense gap, nonaccrual assets
  against loans, the pre-tax margin) with Wells Fargo's own rule-T thresholds over 1997-2006; revenue is net interest income plus
  noninterest income; EPS is GAAP diluted EPS before the 2002 FAS 142 cumulative effect, each year from the latest filing that reports it
  (no filing prints an EPS excluding one-offs, and no year meets the AAPL FY2002 test); Yahoo's series is Norwest Corporation's stock to the
  1998-11-02 merger, and the 2006-08-14 split is inside the window, so per-share facts published before it are restated by the shared
  on_basis helper (`splits`, `eps_published`, `shares_published`); FY2008 is kept at GAAP ($0.75, then $0.70 from the 8-K of 2009-02-12),
  the credit reserve build read as the provision, a recurring credit cost (the JPM reading; excluded as distorted, 49 classes move, the
  batch's largest call); the Q4 2007 release restates FY2006 to $2.47 (the Visa expense, `restates`); Q4 2008 is restated by that 8-K, the
  FY2008 10-K's quarterly data and the 8-K of 2009-05-11, which revises the FY2008 10-K for FAS 160 and is a vintage of its own (the MSFT
  recast rule); no guide in any filing, so the last full year's EPS stands and BASE is the latest quarter's revenue growth plus the
  buyback, Wachovia (acquired 2008-12-31) in it as published (+96% to +117% in 2009; at 0%, 28 classes move); the preliminary Q1 2009 8-K
  is no print (the WM rule); dividends $0.31, $0.34, then $0.05 from the 8-K of 2009-03-06; DURABLE, no live theme; "Wachovia",
  "Pick-a-Pay" and "Wells Fargo Advisors" join the anachronism list; CHEAP 53, FAIR 29, RICH 23 of 105 dates (CHEAP to 2009-01-23, RICH
  and AVOID from the Q4 2008 print to the Q1 2009 print, FAIR or RICH after it on Wachovia's growth); any WFC profile in
  `data/business_profiles.json` and `scripts/quality_classify.py` are 2026 analyses, never inputs (retro/README.md, "WFC"). From 2010 (a
  full-data batch, `gen_wfc_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): the FY2009-FY2012 10-Ks are
  four more vintages (no restatement of any year; each Q4 release's year and each 10-Q's signal rows equal the later filings, asserted);
  GAAP every year (FY09 $1.75 after $0.76 of TARP preferred dividends, the deemed dividend on redemption included, a per-share effect
  only; FY10 $2.21, FY11 $2.82, FY12 $3.36); no guide in any filing (the $11 billion expense target and the 55-59% efficiency ratio
  range are cost components, quoted in `no_guide`, unencoded), so the last full year stands and BASE is the latest quarter's revenue
  growth plus the buyback (Q4 2009's +139.5% against a quarter without Wachovia, as published; FAS 167 in 2010 as published); seven
  Friday releases date their own week; dividends $0.12 (8-K of 2011-03-18), $0.22 (8-K of 2012-03-13, dated 2012-03-14), $0.25 (FY2012
  10-K) and $0.30 (Q1 2013 10-Q; the release's rate "subject to Board approval" is an intention); the nonperforming-assets total is
  narrower from Q2 2011, each print against its own year-ago column; DURABLE ("cyclically elevated credit costs" read as the economy's
  cycle, label only); CLOUD (live 2012-10-30) read as out of scope, no 10-K naming cloud computing, every live theme's scope quoted from
  2012-11-02 by the builder; RICH 142, CHEAP 62, FAIR 5 of 209 dates (CHEAP where the price sits under the 12x EPP floor, BASE being
  negative or flat); FY2008 as a gap moves 93 classes, the batch's largest call; built in a new session without opening the 2008-2009
  outcomes or findings (retro/README.md, "WFC 2010-2013") From 2014 (a full-data batch, `gen_wfc_1417.py` appending to the 2008-2013 sheet, every earlier fact
  asserted unchanged): the FY2013-FY2016 10-Ks are four more vintages (no restatement of any year); GAAP every year (FY13 $3.89, FY14
  $4.10, FY15 $4.12, FY16 $3.99; the releases give the hedge ineffectiveness and litigation accrual effects per share only); Q4 2015 is
  restated by the 8-K of 2016-02-03 (the FHA accrual: $200 million of expense, FY2015 $4.12 from the release's $4.15) and by the FY2015
  10-K's quarter (`restated`, the 2009 encoding); still no guide in any filing (the supplements' efficiency ratio ranges, expense savings
  and a 2017 tax rate are quoted in `no_guide`, unencoded), so BASE is the latest quarter's revenue growth plus the buyback; GE Capital's
  businesses (2015-2016) in the figures as published; dividends $0.35 and $0.375 from the Q1 10-Qs, $0.38 from the Q2 2016 release and
  $0.39 from the Q2 2017 10-Q (the releases' proposed rates are intentions); eight Friday releases and the Thursday before Good Friday
  2017 date their own week; the CET1 ratio (fully phased-in) replaces Tier 1 from Q2 2015 (`capital_label`, display only); ECOMMERCE
  (e-commerce only as competitors' channel for banking products), STREAMING (no words) and ENERGY_TRANSITION (a lender whose E&P loans
  are secured by reserves, holding none of its own; the batch's theme call) read on each 10-K's words (`theme_text`), all out of scope;
  "Wealth and Investment Management" and "Wells Fargo Clearing Services" join the anachronism list; RICH 200, FAIR 8 of 208 dates (AVOID
  on all); FY2008 as a gap moves 60 classes, the batch's largest call; built in a new session without opening the 2008-2013 outcomes or
  findings (retro/README.md, "WFC 2014-2017"). From 2018 (a full-data batch, `gen_wfc_1821.py` appending to the 2008-2017 sheet, every earlier fact
  asserted unchanged): the FY2017-FY2020 10-Ks are four more vintages (the FY2020 10-K's three summary years, the rest carried; no year
  restated); GAAP (FY17 $4.10, FY18 $4.28, FY19 $4.05), the releases giving per-share effects only; FY2020 ($0.41) is a distorted latest
  year by the AAPL FY2002 test on the items its filings list besides the provision (the $2.2 billion of customer remediation accruals,
  the $1,499 million of restructuring charges and the $950 million securities impairment: $4,649 million before tax against $581 million
  of pre-tax income, about $0.83 a share against $0.41), excluded with its own days ("ex-FY20", the NKE FY2018 rule), so FY19's $4.05
  stands to the last date (the batch's largest call: kept, 42 classes of 2021 move to RICH); Q1 2018 is restated by the 8-K of 2018-04-20
  (the $800 million CFPB/OCC accrual, $0.96) and its 10-Q (`restated`); the ASU 2017-12 and 2021 tax credit accounting revisions of earlier
  quarters are left to each print's own columns; from Q4 2020 the statements are the quarterly supplement's; still no guide in any filing
  (the net interest income and expense outlooks are components, `no_guide`); dividends $0.43, $0.45, $0.51, $0.10 and $0.20, each from the
  filing that first states it as declared; CRYPTO (live 2020-10-21, scoped to banks) on the watch list from its live date on the 10-Ks'
  "technological advances, including digital currencies, may diminish the importance of depository institutions" (`crypto_quote`, the
  JPM encoding, text only), EV and CLOUD out of scope on each 10-K's words (`theme_text`); "Consumer Banking and Lending" joins the
  anachronism list; CHEAP 147, RICH 43, FAIR 19 of 209 dates; the signals at BEAR move 119 classes, FY2008 as a gap 34; built in a new
  session without opening the 2008-2017 outcomes or findings (retro/README.md, "WFC 2018-2021"). From 2022 (a full-data batch, `gen_wfc_2226.py`
  appending to the 2008-2021 sheet, every earlier fact asserted unchanged): the FY2021-FY2025 10-Ks are five more vintages (three years
  each from Table 1 and the statement of income, the rest carried); GAAP every year (FY21 $4.95, then $5.08; FY22 $3.14, then $3.27; FY23
  $4.83, FY24 $5.37, FY25 $6.26), the releases giving listed items' per-share effects only (2022's accruals about $(1.32), under half;
  the Q4 2025 quarter's $1.76 excluding severance a quarter only); two revisions as published, each from the Q4 release that first prints
  it (`restates`, `restates_revenue`: FY2020's revenue from the Q4 2021 release, the 2021 tax-credit accounting; FY2022 from the Q4 2023
  release, ASU 2018-12) and the 10-Ks that republish the earlier years; FY2020 stays excluded, re-tested on the revised $0.43, a gap
  ("ex-FY20" on every date); still no guide in any filing (net interest income and expense outlooks are components, the ROTCE target
  words; `no_guide`), so BASE is the latest quarter's revenue growth plus the buyback; dividends $0.25 (FY2021 annual report) and $0.30 to
  $0.50 from the Q2 10-Qs; twelve Friday releases and the Thursday before Good Friday 2022 date their own week; CRYPTO stays on the watch
  list on the 10-Ks' digital currencies words and the FY2025 10-K's digital assets words (text only, no factor pair), GENAI and GLP1 out
  of scope on each 10-K's words (`theme_text`, the JPM 2022-2026 reading); no anachronism added; the last date is 2026-11-27; RICH 181,
  CHEAP 54, FAIR 21 of 256 dates (BEAR FY21 to FY22, -36.6%/yr, from the Q4 2022 print); FY2020 kept at GAAP moves 36 classes, the
  signals at BEAR 46; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "WFC 2022-2026").
  MRNA (Moderna, Inc., Nasdaq: MRNA, CIK 1682852; EDGAR's former name Moderna Therapeutics, Inc.), the fifty-fourth ticker, sits in `staging/retrospective/MRNA` (2022-02-25 to 2026-11-27 so far; 2008-2021 requested: every date refused).
  A full-data batch (www.sec.gov served `edgar.py`'s generic client name on 2026-12-01), set up as CHTR and FANG were: its fact sheet
  (`retro/facts/MRNA.json`, generated by `retro/generators/mrna/gen_mrna.py`), gate builder (`retro/build_mrna.py`) and engine
  (`mrna_engine.py.tmpl`, the LLY engine with every threshold unset and placeholder signals; it refuses to run), and the builder refuses
  all 731 weekly dates of 2008-01-04 to 2021-12-31 with its reason (`staging/retrospective/MRNA/GATE.md`, 732 lines over four ranges).
  The stock listed on 2018-12-07, so the 571 dates before have no close, and no pre-IPO price or predecessor (Moderna LLC, Moderna
  Therapeutics, Inc.) stands in; every full year any filing to 2021-12-31 reports is a loss per share (2016 $(3.79), 2017 $(4.18) after
  the 1-for-2.18 reverse split of 2018-11-27, 2018 $(4.95), 2019 $(1.55), 2020 $(1.96); the FY2020 10-K reserves Item 6, so 2018-2020
  come from its statement of operations), and the offering documents' pro forma figures are losses too, so the 161 dates with a close
  have no year to anchor a P/E (the loss rule of F, MU, CRM and CHTR); each Q4 release's year extends its vintage until the 10-K (the
  CHTR `q4_actuals` encoding; the Q4 2018 release prints no per-share figure); the 2021 income ($2.84, $9.30, $17.00 diluted for three,
  six and nine months) is in interim periods, not years (the CTVA 2017 rule), so a trailing-twelve-month anchor, which would admit the 35
  dates from 2021-05-07, is a new rule and the owner's call (the batch's deciding call); the FY2021 filings were not read, so the first
  buildable date was not determined; no print, guide, signal or theme event is transcribed; "mRNA-1273", "Moderna COVID-19 Vaccine" and
  "Spikevax" join the anachronism list; verbatim 81/81, forward references 0, self-text 0 misses, controls 20/20, firewall 17 cutoffs
  (0 earlier refusals change); any MRNA profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json`
  are 2026 analyses, never inputs (retro/README.md, "MRNA"). From 2022 (a full-data batch, `gen_mrna_2226.py` appending to the
  2008-2021 sheet, every earlier fact asserted unchanged): 249 dates built, 2022-02-25 to 2026-11-27 (the last-date rule), 7 refused
  (2022-01-07 to 2022-02-18, before the Q4 2021 release's FY2021, the first positive year; the trailing-twelve-month call stays the
  owner's, not adopted); no Yahoo factor; EPS GAAP diluted (no filing prints a figure excluding one-offs): FY21 $28.29 and FY22 $20.12
  kept, FY2023-FY2025 losses excluded as the latest year and then gaps ("ex-FY23 ex-FY24 ex-FY25"), so FY22's $20.12 stands from
  2024-02-23; the history, revenue and shares start with FY2021 (`history_start`, 2016-2020 losses; the MU and NEM cut); each 10-K
  reserves Item 6 (three statement years, the rest carried), each Q4 release's year until its 10-K (`fy_actual`); no EPS or margin guide;
  BASE is the one next-quarter guide (Q2 2023 product sales), else the fiscal-year dollar guide read as growth on the line it names
  (product sales or revenue; decided here), the January 8-Ks' figures for the year just ended as guides (the UPS rule), the Q3 2026
  15-25% growth range, else the latest quarter's revenue growth (Q4 2021 +1,163% on the first dates, Q1 2026 +260%); APA totals,
  "minimum", "at least", half-year figures and "up to 10%" give no field (each with its reason); MRNA's own signals chosen here (revenue,
  grant and collaboration revenue, R&D growth, the opex gap, the pre-tax margin) with rule T over the 2017-2021 changes, start-up years
  in (`rule_t_years`); DURABLE (no 10-K says cyclical; the FY2021 10-K's seasonality quoted), GENAI and GLP1 out of scope (the 10-Ks' AI
  words are Moderna's own tool, `ai_quote`, text only); no dividend, the 2022 buybacks through the share count, the 2025 term loan and
  2026 convertible notes text only; "mRESVIA", "mNEXSPIKE" and "mCOMBRIAX" join the anachronism list; CHEAP 132, RICH 110, FAIR 7 of 249
  dates; verbatim 342/342, forward references 0, self-text 0 misses, model controls 86/86, firewall 0 changes at every cutoff; built in a
  new session without opening any outcome (retro/README.md, "MRNA 2022-2026").
  TMO (Thermo Fisher Scientific Inc., NYSE: TMO, CIK 97745), the fifty-second ticker, sits in `staging/retrospective/TMO` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov served edgar.py's generic client name on 2026-12-01): the registrant is Thermo Electron Corporation,
  renamed at its 2006-11-09 merger with Fisher Scientific, so its own filings carry the years before the merger and Fisher is in the
  figures from 2006-11-09 as published (pro forma unused but where a guide states its growth against pro forma 2006); NYSE: TMO and
  Thermo Fisher's name on every date; Yahoo's series has no split factor after 1996 and books the 2001 Kadant and Viasys spin-offs as
  dividends, so its close is as traded (the builder refuses a new factor); Thermo Electron's fiscal years end on the Saturday nearest
  December 31 through 2002. EPS is GAAP diluted from continuing operations, each year from the latest filing that reports it (the
  company's adjusted EPS also removes the recurring amortization of acquisition-related intangibles: the AVGO, PFE and V rule); the
  one-off test on the items each year's latest Item 6 lists against its income from continuing operations (the OKE FY2001 encoding,
  charges and gains summed) excludes FY1999 ($65.2M against $38.8M), which takes the years before it, so the history and the P/E window
  start with FY2000 (2000-01-02), and keeps FY2001 ($72.3M net against $76.0M; its charges alone would exclude it, 61 classes, the
  largest call) and FY2006 ($160.0M against $166.3M); every EPS guide is adjusted only ("only provided on an adjusted basis"), so no
  guide gives a field and the last full year's GAAP EPS stands on every date (FY06 $0.82, FY07 $1.76, FY08 $2.27, then $2.24 from the 8-K
  of 2009-07-09 recasting the FY2008 10-K for FSP APB No. 14-1, a vintage of its own; the adjusted midpoints move 39 classes); BASE is
  the fiscal-year revenue guide's stated growth (FY2007's over pro forma 2006), less the merger's share issuance read as dilution (19
  classes without it); no margin guide, no dividend; signals organic growth as each release states its components, GAAP EPS growth,
  revenue growth and the GAAP operating and pre-tax margin changes under rule T over 1997-2006 as published; DURABLE, no live theme;
  any TMO profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never
  inputs; CHEAP 66, FAIR 29, RICH 10 of 105 dates (RICH and AVOID on the 5 of January 2008, CHEAP on every date of 2009)
  (retro/README.md, "TMO"). From 2010 (a full-data batch, `gen_tmo_1013.py` appending to the 2008-2009 sheet, every earlier fact
  asserted unchanged): the FY2009-FY2012 10-Ks and the 8-Ks of 2011-07-12 and 2012-08-10 updating the FY2010 and FY2011 10-Ks for
  discontinued operations (Athena Diagnostics and Lancaster Laboratories, then laboratory workstations), each recast a vintage of its own
  (the MSFT recast rule; the segment-only recast of 2013-05-03 not); GAAP EPS from continuing operations every year (FY09 $2.01 to FY12
  $3.43, each restated by the later recasts; no year near the one-off test), every guide still adjusted only, so the last full year's
  GAAP EPS stands on every date; BASE the fiscal-year revenue guide's stated growth, pending deals out as published (Dionex, Phadia, One
  Lambda, Life Technologies); organic growth from the releases' pro forma components (Q2 2011-Q1 2012) and as stated from Q2 2012
  (`organic_stated`); a Q4 print's year keeps the history at ten years (the HON, UPS and WM rule, new in `build_tmo.py`); the first
  dividend, $0.13 a quarter from the FY2011 10-K, then $0.15 from the Q4 2012 release (`dividends`, new); CLOUD out of scope (no 10-K
  names cloud, `cloud_note`, text only), DURABLE; three segments from the FY2011 10-K (display); Patheon joins the anachronism list;
  CHEAP 77, FAIR 81, RICH 51 of 209 dates (RICH on 35 of 2013); the signals at BEAR move 152 classes, the adjusted EPS guides 132, FY2001
  on its charges alone 99; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "TMO 2010-2013"). From 2014 (a full-data batch, `gen_tmo_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): the
  FY2013-FY2016 10-Ks are four more vintages (no restatement; the 2014 and 2017 segment and cash-flow recast 8-Ks change no consolidated
  figure, so not vintages); GAAP EPS from continuing operations every year (FY13 $3.50, FY14 $4.71, FY15 $4.93, FY16 $5.10), FY2014 kept
  by the mirror test on its listed $139.9M net gain on the businesses sold (its $895M gross gains too); every guide still adjusted only
  (from Q3 2016 "does not provide GAAP financial measures on a forward-looking basis"), so the last full year's GAAP EPS stands on every
  date; BASE the fiscal-year revenue guide's stated growth, Life Technologies (2014-02-03), Affymetrix, FEI and Patheon in as published
  (+19.7% to +21.2%/yr in 2014), the FY2015 dollar ranges with no stated growth read on FY2014's revenues (the UNH, LLY and HON rule, new
  in `build_tmo.py`), the opening 2015-2017 guides given on the call unused (those weeks take the latest quarter's organic growth); the
  dividend stays $0.15 a quarter; ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope on the 10-Ks' words (`theme_note`: e-commerce
  is Thermo Fisher's own channel, petroleum a commodity it buys; text only), DURABLE; four segments from the FY2014 10-K (display);
  Olink joins the anachronism list; RICH 193, FAIR 15, CHEAP 1 of 209 dates; the adjusted EPS guides move 172 classes, no buyback term 48,
  the signals at XBULL 43; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "TMO 2014-2017").
  From 2018 (a full-data batch, `gen_tmo_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): the
  FY2017-FY2020 10-Ks are four more vintages (FY2020's Item 6 reserved, so three years from its statement of income, the rest carried;
  whole millions from the FY2017 10-K, rounded figures replacing the exact ones); GAAP EPS from continuing operations every year (FY17
  $5.60 with the $204M tax reform provision, FY18 $7.24, FY19 $9.17 with the Anatomical Pathology gain, FY20 $15.96 with the COVID-19
  response revenue as operating results, as no filing lists it as a one-off), every year kept by the one-off test; every EPS guide still
  adjusted only, so the last full year's GAAP EPS stands on every date; BASE the fiscal-year revenue guide's stated growth (points in
  2021), the call-only opening guides of 2018-2021 unused (those weeks take the latest quarter's organic growth: 51% and 53% in early
  2021), and new: the next-quarter organic growth figures of the 2020 8-Ks (Items 2.02 and 7.01) are method r2's first BASE input
  (`q_rev_guide`, the MMM `q_rev_guide_lc` encoding), an estimate for a quarter just ended read as its guide; the 8-K of 2020-04-06
  withdraws a guide never filed (`withdrawn`, text); dividends $0.17 to $0.26 a quarter from the Q1 10-Qs; EV and CRYPTO out of scope on
  the 10-Ks' words (`ev_note`, `crypto_note`, text only), CLOUD on Core Informatics' cloud-based platforms (an acquired provider);
  CYCLICAL from the FY2019 10-K's "Certain of our businesses operate in industries that may experience periodic, cyclical downturns."
  (label only); The Binding Site joins the anachronism list; RICH 176, CHEAP 25 (2021-02-02 to 2021-07-23), FAIR 8 of 209 dates; the
  adjusted EPS guides move 116 classes, FY2020 excluded 30, the no-guide weeks at 0% 26; built in a new session without opening the
  2008-2017 outcomes or findings (retro/README.md, "TMO 2018-2021"). From 2022 (a full-data batch, `gen_tmo_2226.py` appending to the
  2008-2021 sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused, no
  Yahoo factor; the FY2021-FY2025 10-Ks are five more vintages, each reserving Item 6, so three years from each statement of income, the
  rest carried (no restatement); GAAP EPS every year (FY21 $19.46 with the COVID-19 response revenue as operating results, FY22 $17.63,
  FY23 $15.45, FY24 $16.53, FY25 $17.74; restructuring far under half), every EPS guide still adjusted only, so the last full year's GAAP
  EPS stands on every date; PPD, The Binding Site, CorEvitas, Olink, Solventum's purification and filtration business and Clario in the
  figures as published; organic growth as each release states it (its organic growth table from Q1 2022), Core organic growth display
  only; only the FY2023 and FY2024 guides are filed in numbers, dollar revenues read as growth on the last full year, the FY2023 Core
  organic figures display only (`core_organic`, new); the 2022 weeks keep the 8-K of 2021-09-17's FY2022 point, and the call-only 2025 and
  2026 guides leave the latest quarter's organic growth as BASE; dividends $0.30 to $0.47 a quarter from the Q1 10-Qs; CYCLICAL on every
  vintage; GENAI and GLP1 out of scope on the 10-Ks' words (`ai_note`, `glp1_note`, text only; the FY2025 10-K's AI words are a competitive
  factor and its own tool); Clario joins the anachronism list; RICH 142, CHEAP 84, FAIR 30 of 256 dates; the signals at BEAR move 113
  classes, the adjusted EPS guides 111, at XBULL 93, FY2020-FY2021 excluded 41, a five-year window 41; built in a new session without
  opening the 2008-2021 outcomes or findings (retro/README.md, "TMO 2022-2026").
  AMGN (Amgen Inc., Nasdaq: AMGN, CIK 318154), the fifty-first ticker, sits in `staging/retrospective/AMGN` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-01): the LLY machinery
  (`build_amgn.py`, `amgn_engine.py.tmpl`, `retro/generators/amgn/`); prices as traded (Yahoo's 1999 splits precede every window); EPS is
  GAAP diluted (the company's adjusted EPS also removes stock option expense and the amortization of acquired intangibles, ENBREL's
  above all, which recur: shown only); 2002 ($(1.21), the Immunex in-process R&D) is a loss and takes the years before it, so the
  history and the P/E window start with 2003 (the MU, NEM and HON rule); current-FY EPS is the GAAP range's midpoint from each release's
  reconciliation table; BASE is the fiscal-year total revenue range in dollars read as growth on the last full year (the UNH, LLY and
  HON rule), and the Q1 2007 release's "Revenue guidance is up for review at this time" withdraws the FY2007 range (`rev_withdrawn`,
  decided here), so the 3 dates of FY2007 take Q3 2007's product sales growth ex-FX; every earnings 8-K came after the close, dated the
  next trading day; signals U.S. and international product sales growth, total revenue growth, the gross margin on product sales and
  the pre-tax margin, rule T over 1997-2006 on the 10-Ks' geographic revenues (a disclosed basis difference); DURABLE, no live theme; no
  dividend; 21 later Amgen product names join the anachronism list; CHEAP and BUY on all 105 dates, robustness 8 of 8, and no tested
  encoding moves a class (a ten-year window with 1998-2001 included and the signals at BEAR or XBULL among them); any AMGN profile in
  `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` are 2026 analyses, never inputs (retro/README.md, "AMGN"). From 2010
  (a full-data batch, `gen_amgn_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates,
  2010-01-08 to 2013-12-31, none refused; the FY2009-FY2012 10-Ks are four more vintages, GAAP every year (FY09 $4.51, FY10 $4.79, FY11
  $4.04 with the $780M legal settlement charge, FY12 $5.52; each year's listed charges under half its net income, asserted); the FY2009
  10-K restates 2005-2008 for FSP APB 14-1 as published (2003-2004 keep the FY2008 10-K's, a seam) and the Q4 2009 release's FY2008
  $3.77 extends the history from its date (`restates_eps`, new in `build_amgn.py`); 2002's loss note leaves with the FY2012 10-K; the
  GAAP EPS ranges' midpoints and the dollar total revenue ranges as before, words ("slightly below $15.1 billion", "at the upper end")
  keeping the last range; no release from Q1 2010 states total growth ex-FX, so the no-range fallback reads growth as reported (`ps_pct`;
  never reached); from the Q2 2012 release the year-ago U.S. and ROW split is the year-ago release's own; the 2013 cost of sales
  reclassification read through each print's own columns; the Q2 2011 release came before the open (dated its own Friday); dividends
  $0.28 (Q2 2011 release), $0.36 (FY2011 10-K), $0.47 (Q4 2012 release); CLOUD (live 2012-10-30) out of scope, every live theme's scope
  quoted from 2012-11-02, no 10-K naming cloud; CHEAP 203, FAIR 6 (2013), BUY on all 209; the signals at BEAR move 43 classes, no other
  tested call more than 6; a first-draft text leak (a later 10-K/A's date in the FY2012 10-K's source line) was caught by `retro_tool
  run` and removed before any outcome; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md,
  "AMGN 2010-2013"). From 2014 (a full-data batch, `gen_amgn_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted
  unchanged): 209 dates, 2014-01-03 to 2017-12-29, none refused; the FY2013-FY2016 10-Ks are four more vintages, GAAP every year (FY13
  $6.64, FY14 $6.70 with the restructuring, FY15 $9.06, FY16 $10.24; each year's 'Other' line under half its net income, asserted; no year
  restated), and the 8-K of 2016-10-31 recasting the FY2015 10-K for ASU 2015-03 and ASU 2016-09 is a vintage of its own (the MSFT recast
  rule; only operating cash flow moves, so the displayed free cash flow); the company's adjusted EPS, "non-GAAP" from the Q2 2016 release
  (`eps_adj_label`, new), still removes recurring amortization and stock option expense, shown only; the GAAP EPS ranges' midpoints and
  the dollar total revenue ranges as before, the Q3 2015 release's preliminary FY2016 ranges recorded but never read (the Q4 2015 guide
  comes the same day), and the Item 7.01 8-K of 2017-12-22 (a $6-6.5 billion tax reform expense, words on the GAAP guide) a guide with a
  note only, so the Q3 2017 range stands; dividends $0.61, $0.79, $1.00, $1.15 from each Q4 release; every release after the close;
  ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope, no FY2013-FY2016 10-K containing cloud, e-commerce, streaming, climate or
  greenhouse (asserted; text only); "Amjevita" joins the anachronism list (2016-10-28); RICH 132, FAIR 55, CHEAP 22 of 209 dates; the
  adjusted EPS guides move 158 classes, the batch's largest call, the signals at XBULL 127 and at BEAR 77, a five-year window 63; a
  first-draft forward reference (the "non-GAAP" label dated "from 2016" in the FY2013-FY2014 notes) was caught by `forward_refs.py` and
  fixed before `retro_tool run`; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "AMGN
  2014-2017").
  From 2018 (a full-data batch, `gen_amgn_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209
  dates, 2018-01-05 to 2021-12-31, none refused; the FY2017-FY2020 10-Ks are four more vintages (the 10-K/A of 2020-02-13 adds only the
  auditor's signature: no vintage; no year restated); FY2017 ($2.69) is excluded as distorted by the 2017 Tax Act's $6.1 billion net
  charge against its $1,979 million net income (the AAPL FY2002 test; no figure excluding only it), as the latest year from the Q4 2017
  print and then a gap ("10-yr ex-FY17"); FY18 $12.62, FY19 $12.88, FY20 $12.31 GAAP (the non-GAAP figures still remove the recurring
  amortization of acquired intangibles; each guide now says so, `adj_why`); the GAAP EPS ranges' midpoints and the dollar total revenue
  ranges as before, the Q3 2019 guide without the pending Otezla acquisition and the closing 8-K of 2019-11-21 a guide of its own (Otezla
  in from the close, as published), the 8-K of 2021-03-04's reaffirmation adding nothing; dividends $1.32, $1.45, $1.60 from the Q4
  releases and $1.76 from the FY2020 10-K (the Q4 2020 release's "increased to" states no declaration); EV and CRYPTO out of scope, no
  10-K naming electric vehicles or crypto, and the FY2019-FY2020 10-Ks' one cloud sentence (Amgen's own IT) quoted (`cloud_quote`, text
  only); every release after the close; RICH 208, FAIR 1 of 209 dates; the non-GAAP guides move 109 classes, the signals at XBULL 100, a
  five-year window 26, FY2017 kept at GAAP 1 class and 91 tiers; a first-draft text leak ("the 2017 Tax Act", the 10-K's later name, in
  the Q4 2017 print's note) was caught by `selftext.py` and fixed before `retro_tool run`; built in a new session without opening the
  2008-2017 outcomes or findings (retro/README.md, "AMGN 2018-2021"). From 2022 (a full-data batch, `gen_amgn_2226.py` appending
  to the 2008-2021 sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused,
  no Yahoo factor; AMGN's last range (988 dates in all); the FY2021-FY2025 10-Ks reserve Item 6, so three statement years per vintage, the
  rest carried (no restatement); GAAP every year (FY21 $10.28, FY22 $12.11, FY23 $12.49, FY24 $7.56, FY25 $14.23; the listed charges,
  2021's Five Prime IPR&D among them, under half each year's income, and the BeiGene (BeOne) gains read as recurring equity marks), FY2017
  still excluded ("10-yr ex-FY17"), so BEAR is 2021's -16.5%/yr, then 2024's -39.5%/yr from the Q4 2024 print; the GAAP EPS ranges'
  midpoints and the dollar total revenue ranges as before; the Q4 2021 release gives no 2022 guide (an unfiled Business Review), so FY21's
  $10.28 and Q4 2021's -1.0% product sales growth stand for 11 dates; the Q4 2022 to Q2 2023 guides exclude the pending Horizon
  acquisition, as published, and its closing 8-K of 2023-10-06 is words, so they stand to the Q3 2023 print (the one release before the
  open); Horizon and ChemoCentryx in the figures as published; dividends $1.94 to $2.52 from the 10-Ks (no release states a new rate
  first); DURABLE; GENAI (from the FY2023 10-K, AI in Amgen's own R&D) and GLP1 (Amgen's own obesity candidate, AMG 133 then MariTide:
  read as Amgen's own market, the LLY reading) out of scope, with CLOUD, ENERGY_TRANSITION and EV, each 10-K's words quoted
  (`theme_quotes`, new in `build_amgn.py`, text only); "MariTide" joins the anachronism list; RICH 242, CHEAP 14 (2023-04-28 to
  2023-07-28) of 256 dates; the non-GAAP guides move 200 classes, the signals at XBULL 22, FY2017 kept at GAAP 8, FY2024 excluded 0;
  built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "AMGN 2022-2026").
  SYK (Stryker Corporation, NYSE: SYK, CIK 310764), the fifty-third ticker, sits in `staging/retrospective/SYK` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-01): the MMM machinery (`build_syk.py`,
  `syk_engine.py.tmpl`, `retro/generators/syk/`); Yahoo's two-for-one splits of 2000-05-15 and 2004-05-17 are the `splits` records
  (per-share facts published before each restated, prices as traded; no factor after 2004); EPS is diluted EPS before the extraordinary
  item, from continuing operations where reported, at the company's adjusted figure excluding listed one-offs where a filing on the same
  basis prints it (1998 $.72 and 1999 $.81 without the Howmedica charges, 2004-2006 without purchased in-process research and development
  and the 2005 repatriation tax, FY07 $2.40, FY08 $2.83; the ACN rule), GAAP otherwise (2004 from continuing operations $1.07 in the
  FY2007 and FY2008 vintages, a seam), no year excluded; current-FY EPS is the latest guide's midpoint (points 'will approximate' $2.42,
  $2.40, $2.88, then ranges; the 8-K of 2008-12-19's adjusted $2.82-2.84); BASE is the fiscal-year constant-currency net sales growth range
  (no next-quarter guide; the currency effect in the bridge only); no margin guide; the annual dividend from the 10-Ks, then the 8-K of
  2009-12-03's $0.15 a quarter; every release after the close, the three Thursday releases of 2008 counting from Fridays (the SCHW rule);
  signals constant-currency and reported sales growth, adjusted EPS growth, the gross margin and Orthopaedic Implants constant-currency
  growth, rule T over 1997-2006 (Howmedica's 1999 in as published); DURABLE, no live theme; CHEAP and BUY on all 105 dates, robustness 8 of
  8, and no tested encoding but the signals at BEAR (2 classes) moves a class; the root `syk_signal_model.py`, any SYK profile in
  `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` are 2026 analyses, never inputs (retro/README.md, "SYK"). From 2010 (a full-data batch,
  `gen_syk_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): the FY2009-FY2012 10-Ks are four more
  vintages (no restatement; from the FY2011 10-K rounded millions); EPS is still the company's adjusted figure (FY09 $2.95, FY10 $3.33,
  FY11 $3.72, FY12 $4.07; GAAP $2.77, $3.19, $3.45, $3.39), its restructuring, acquisition and integration, recall and legal items read as
  one-offs as decided in 2008 (no amortization removed in the range; no year near the one-off tests); the January preliminary-results 8-Ks
  (2010-2013) and the 8-K of 2010-12-10 give EPS ranges, their sales no print; FY2012's "double-digit" growth with its stated minimum
  ($4.09) is words and a bound (`eps_words`, no field), so FY11's $3.72 stands on 38 dates to the Q3 2012 range; BASE is the fiscal-year
  constant-currency range, the Q3 2013 organic range read as that year's guide (`rev_basis`, the MMM organic rule); three segments from
  Q1 2011 (Reconstructive, MedSurg, Neurotechnology and Spine), so the Orthopaedic Implants signal is n/r (BASE) through the None-tolerant
  engine; the gross margin as reported, the inventory step-ups in; dividends $0.60 to $1.06 a year, each 10-K's fourth-quarter rate times
  four; two Thursday releases (Q2, Q3 2013) count from Fridays; DURABLE, CLOUD out of scope (no 10-K names cloud; every live theme's scope
  quoted from 2012-11-02), no anachronism added; CHEAP 201, RICH 6, FAIR 2 of 209 dates (RICH and FAIR in November-December 2013, the
  window's median falling to 17.5x); a five-year P/E window moves 50 classes, the largest call, and every other tested encoding 0-8, all in late 2013; built in a new session without opening the 2008-2009 outcomes or findings
  (retro/README.md, "SYK 2010-2013"). From 2014 (a full-data batch, `gen_syk_1417.py` appending to the 2008-2013 sheet, every
  earlier fact asserted unchanged): the FY2013-FY2016 10-Ks are four more vintages; from 2014 the company's adjusted EPS also excludes the
  amortization of intangible assets ("Beginning in 2014 we will also exclude amortization ...", the Q4 2013 release), which recurs, so FY2014
  on are GAAP (the AVGO, PFE, V, SPGI and HON reading) and FY2013 keeps the FY2013 10-K's adjusted $4.23 (a seam); FY2014 ($1.34) fails
  the AAPL FY2002 test ($1,162M of listed one-offs against $515M) and is excluded as the latest year, then a gap ("ex-FY14", `eps_excluded`,
  new in `build_syk.py`), FY2015 $3.78 and FY2016 $4.35 kept; every adjusted range gives no field (`eps_guide_amort`, guide line only), so
  FY13's $4.23 and FY15's $3.78 stand until the GAAP "Expected - Reported" ranges of the releases from Q2 2016 (FY16E $4.65-4.89 to
  $4.28-4.39, FY17E $5.44-5.69 to $5.00-5.15); the 8-K of 2015-01-13's reported FY2014 range fails the same test and gives no field
  (decided here); the quarter's EPS signal as reported from Q1 2014; BASE the fiscal-year organic or constant-currency ranges; Reconstructive
  renamed Orthopaedics (December 2014), Orthopaedic Implants still n/r; Physio-Control and Sage (2016) as published; dividends $1.22 to
  $1.70 a year from the 10-Ks; DURABLE, ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope (no 10-K of FY2013-FY2016 names their words,
  `theme_words_absent`, text only); RICH on all 209 dates (legacy tier BUY 47, AVOID 105); the signals at XBULL move 94 classes, the
  adjusted EPS as history and guides 36; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "SYK 2014-2017"). From 2018 (a full-data batch, `gen_syk_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted
  unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused; the FY2017-FY2020 10-Ks are four more vintages; FY2017 ($2.68) fails the
  AAPL FY2002 test (the Tax Act's $833 million among $1,195 million of listed one-offs against $1,020 million) and is excluded like FY2014
  ("ex-FY14 ex-FY17"); FY2018 $9.34 (with a $1,559 million tax benefit; its net $1,112 million of listed benefits under the $2,441 million
  without them, so the mirror test is not met), FY2019 $5.48 and FY2020 $4.20 are GAAP and kept; the GAAP "Expected - Reported" ranges of
  the Q4 2017 to Q2 2018 releases and the K2M 8-K are the FY2018 guides, and from the Q3 2018 release every EPS guide is adjusted only
  (no field), so the last full year's GAAP EPS stands from 2019; the 8-K of 2020-03-31 withdraws the 2020 guidance and the 2020 releases
  give none (`withdrawn`, new in `build_syk.py`: every earlier field of the year void, BASE the latest quarter); the 2021 organic ranges
  stated "from 2019" are read as growth on 2020 through FY2020's stated organic -4.8% (`rev_stated`, `rev_base_pct`; decided here, no
  class); a year-ago loss measures EPS growth on its absolute value (the CAT rule; Q4 2018, Q2 2021); dividends $1.88 to $2.52 a year
  from the 10-Ks; DURABLE; EV and CRYPTO join the live themes, the 10-Ks' cloud and climate words quoted (`theme_quotes`, text only), no
  anachronism added; RICH 197, FAIR 12 (2019-01-31 to 2019-04-18, on FY18's $9.34) of 209 dates; a five-year window moves 43 classes, the
  signals at XBULL 41, FY2018 excluded 12; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md,
  "SYK 2018-2021"). From 2022 (a full-data batch, `gen_syk_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted
  unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks are five more
  vintages (Stryker still prints Item 6's five years; no restatement); FY21 $5.21, FY22 $6.17, FY23 $8.25, FY24 $7.76 (with the spine
  impairments) and FY25 $8.40 (with $660 million of tax matters) are GAAP and kept, each year's listed one-offs under half its net
  earnings; every EPS guide of the range is adjusted only (no field), so the last full year's GAAP EPS stands on every date; BASE the
  fiscal-year organic ranges (6-8% to 9.8-10.2%; FY2026 8.0-9.5%, then 6.5-7.0% after the March 2026 cybersecurity incident, whose 8-Ks give
  words only), the Inari stub-period sales a component (`acq_quote`, new in `build_syk.py`, text only); Vocera, Inari and the spinal implants
  sale as published; two segments from the Q4 2021 release (Orthopaedic Implants still n/r); the 8-K of 2026-06-26 (segments only) no
  vintage; dividends $2.78 to $3.52 a year from the 10-Ks; DURABLE; GENAI and GLP1 join the live themes, GENAI out of scope on the 10-Ks'
  AI words and GLP1 unrecorded (no 10-K names GLP-1 drugs or obesity: the PEP GLP1 rule), every theme's words quoted (`theme_quotes`, text
  only); "Steri-Shield 8" joins the anachronism list; RICH 243, FAIR 10, CHEAP 3 of 256 dates (the FAIR and CHEAP all in 2026); the
  adjusted EPS as history and guides moves 38 classes, the adjusted ranges read as guides on the GAAP history 245 (a mixed basis), FY2018
  excluded 20, a five-year window 17; a first-draft forward reference (a segment rename named in the 2022-2024 prints' notes) was caught by
  `forward_refs.py` and fixed before any outcome; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "SYK 2022-2026").
  WMB (The Williams Companies, Inc., NYSE: WMB, CIK 107263), the fifty-fifth ticker, sits in `staging/retrospective/WMB` (2008-01-04 to 2026-12-18 so far),
  a full-data batch (www.sec.gov served edgar.py's generic client name on 2026-12-01): the OKE machinery (`build_wmb.py`,
  `wmb_engine.py.tmpl`, `retro/generators/wmb/`) with WM's Q4 full-year extension (`fy_actual`: every release is before the open and a
  weekly date falls between each Q4 release and its 10-K); prices as traded (Yahoo's 2012-01-03 WPX Energy factor follows every date and is
  undone, the builder refusing dates from it; the 2001 Williams Communications factor precedes the window); Williams Partners (WPZ) and
  Williams Pipeline Partners (WMZ) are never priced, their consolidation in as published. EPS is diluted EPS from continuing operations at
  the company's recurring EPS where a filing on the vintage's basis prints it (B2 the power business discontinued, B3 the Venezuela
  operations too; the ACN rule), GAAP otherwise; the figures 'after mark-to-market adjustments' also remove recurring derivative marks and
  are never used (the NEE and PEP 2008 core rule); FY2003 is a loss and FY2004 fails the AAPL FY2002 test on its latest filing ($168.3M of
  listed items after tax against $148.6M; its $0.49 recurring figure is on an earlier basis), so the history and the P/E window start with
  FY2005 (2005 $0.79, 2006 $0.89, 2007 $1.44, 2008 $2.23; on B3 from the 8-K of 2009-08-27, $0.75, $0.55, $1.37, $2.18); five vintages (the
  recast 8-Ks of 2007-10-12, 2009-05-28 and 2009-08-27 each a vintage of its own); current-FY EPS is the midpoint of the latest 'Recurring
  EPS' range on the vintage's basis (the guidance 8-Ks of 2008-06-25, FY2008 $2.31-2.81 and FY2009 $2.08-2.93, and 2009-09-10, FY2009
  $0.73-0.88), else the last full year's, the releases' after-MTM ranges shown only; no revenue or margin guide, so BASE is the latest
  quarter's revenue growth plus the buyback; signals Midstream and E&P segment profit (the FY2006 10-K's two largest), revenue and two
  margins under rule T over 1997-2006; dividends from each release's statement row; DURABLE (no 10-K uses the word cyclical), no live
  theme; WPX Energy, Constitution Pipeline, Ohio Valley Midstream, Access Midstream, Atlantic Sunrise and Northeast Supply Enhancement join
  the anachronism list; the root `wmb_signal_model.py` and any WMB profile in `data/business_profiles.json`, `scripts/quality_classify.py`
  and `reports/*.json` are 2026 analyses, never inputs; CHEAP 81, RICH 23, FAIR 1 of 105 dates (RICH on the 7 FY07E and 16 of the 17
  FY09E $0.805 dates); the after-MTM ranges as guides move 36 classes, FY2004 kept at GAAP 24 (retro/README.md, "WMB"). From 2010 (a full-data batch,
  `gen_wmb_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused; six more vintages (the FY2009-FY2012 10-Ks and the recast 8-Ks of 2010-05-26, segments only, and 2011-06-01, E&P's Arkoma
  operations discontinued, basis B3a; the 2012 10-K/As change no figure read, no vintage); from the Q4 2011 release WPX Energy is
  discontinued (B4); EPS at the company's recurring or adjusted figure before any mark-to-market adjustment where a filing on the
  vintage's basis prints it (B3 2009 $0.90; B4 2010 $0.91, 2011 $1.23, 2012 $1.11), GAAP otherwise (B3a 2008 $2.37, 2009 $0.76; B4
  2007-2009), the Q4 2010 to Q3 2011 adjusted figures also removing the mark-to-market effect (shown only); FY2010 ($(1.87), then
  $(1.86)) is a loss on B3 and B3a, excluded ("ex-FY10", `fy_actual.excluded`, new) until the Q4 2011 release restates it on B4
  (`fy_actual.restates`, new); current-FY EPS the latest range on the vintage's basis in the history's measure (the forecast
  reconciliations' 'Recurring EPS', 'Adjusted EPS before MTM' and 'Adjusted EPS' of 2009-2010, the post-separation 'Adjusted diluted EPS'
  from September 2011; the Q1 2013 midpoint a point), so FY09's B3a $0.76 anchors 2011-06-03 to 2012-02-17; the WPX Energy spin-off (one
  for three, 2011-12-31; Yahoo's 10000:8152 factor of 2012-01-03) is the `distributions` record from the 8-K of 2011-12-01, prices as
  traded; releases after the close from Q1 2011; Midstream segment profit n/r from Q1 2010 and E&P from Q4 2011 (scored at BASE);
  dividends $0.11 to $0.36625 a quarter; DURABLE, CLOUD out of scope (no 10-K names cloud computing); Hillabee, Dalton Expansion and
  Garden State Expansion join the anachronism list; RICH 108, CHEAP 58, FAIR 43 of 209 dates; the signals at BEAR move 45 classes, the
  after-MTM ranges as guides 44, the spin-off as a split 33, the Arkoma basis reading and FY2010 at the after-MTM $1.28 24 each; built
  in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "WMB 2010-2013"). From 2014 (a full-data batch,
  `gen_wmb_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 209 dates, 2014-01-03 to 2017-12-29, none
  refused, no Yahoo factor; seven more vintages (the FY2013-FY2016 10-Ks and the segment recast 8-Ks of 2014-05-22, 2015-05-06 and
  2017-05-25, each a vintage of its own), all on B4 (no new discontinued operation); EPS the company's adjusted diluted EPS (FY13 $0.81,
  FY14 $0.80, then $0.71 from the 8-K of 2015-05-06 vintage as the Q1 2015 release recasts 2014 for the merger and the minimum volume
  commitments, FY15 $0.54, FY16 $0.60; GAAP $0.64, $2.91 with the ACMP remeasurement gain, $(0.76), $(0.57)), so no year is excluded;
  the Q4 2013 and Q1 2014 releases' 2014 and 2015 ranges ($1.00-1.20, $1.35-1.65) stand, as from the Q2 2014 release the guidance tables
  carry no EPS row and no filing withdraws them (the ACN words and MSFT `guide_on_call` reading: FY15E $1.50 through 2015, the batch's
  largest guide call, 45 classes), FY16E and FY17E the last full year's; Access Midstream consolidated from 2014-07-01 and merged into
  Williams Partners 2015-02-02, the Energy Transfer merger (agreed 2015-09-28, terminated 2016-06-29) text only; BASE the latest quarter's
  revenue growth plus the buyback (+27.5% and +29.0% on the ACMP quarters); dividends $0.38 to $0.64, $0.20 from Q3 2016, $0.30 from Q1
  2017; DURABLE; ECOMMERCE and STREAMING name no pipeline business and ENERGY_TRANSITION is out of scope (no reserves of its own; the
  10-Ks' greenhouse gas and connected-reserves words and the FY2015 10-K's directors' cloud and e-commerce words quoted, `theme_quotes`,
  text only); Leidy South, Bluestem Pipeline, Regional Energy Access, Sequent Energy Management, Louisiana Energy Gateway and Southeast
  Supply Enhancement join the anachronism list; RICH 155, CHEAP 31, FAIR 23 of 209 dates; GAAP EPS throughout moves 135 classes, a
  five-year window 69, no EPS guide 45, the signals at BEAR 35; built in a new session without opening the 2008-2013 outcomes or findings
  (retro/README.md, "WMB 2014-2017"). From 2018 (a full-data batch, `gen_wmb_1821.py` appending to the 2008-2017 sheet, every earlier
  fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; six more vintages (the FY2017-FY2020
  10-Ks and the recast 8-Ks of 2018-05-03, ASU 2017-07 and ASU 2016-15, and 2020-05-04, segments only, each a vintage of its own; the
  FY2020 10-K has no Item 6, so three statement years, the rest carried), all on B4; EPS the company's adjusted diluted EPS (FY17 $0.63,
  FY18 $0.79, FY19 $0.99, FY20 $1.10; GAAP $2.62 with the Tax Reform remeasurement, $(0.16), $0.71, $0.17 after the impairments), so no
  year is excluded; three release layouts read by their own tables (the 2018 analyst packages, exhibit 99.2, hold the statements; the
  Q4 2019 and Q4 2020 statements give years only, so those quarters are the year less the nine months); current-FY EPS the midpoint of
  each guidance reconciliation's 'Adjusted diluted earnings per common share' (no filing guides 2018, so FY17's $0.63 stands; FY2019
  $0.89 point, $0.77-1.01, $0.83-1.07; FY2020 $0.95-1.20, standing through COVID-19 as no filing withdraws it; FY2021 $0.99-1.23 to
  $1.24-1.28); Williams Partners' merger into Williams (2018-08-10) in the figures as published, its share issuance read as dilution in
  BASE; dividends $0.30 to $0.41 a quarter from the releases' statements (2018) and the 10-Ks' approved-rate sentences; DURABLE; EV
  and CRYPTO out of scope (no FY2017-FY2020 10-K uses their words, `absent_words`, text only), ENERGY_TRANSITION still out of scope;
  Trace Midstream, NorTex, MountainWest and Socrates join the anachronism list; CHEAP 161, RICH 43, FAIR 5 of 209 dates (RICH on
  every date to 2018-10-26, CHEAP on every date from 2019-02-15); GAAP EPS throughout moves 122 classes, a five-year window 41, the signals at BEAR 40,
  no EPS guide 15; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "WMB 2018-2021"). From 2022 (a full-data batch,
  `gen_wmb_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the
  last-date rule), none refused, no Yahoo factor; six more vintages (the FY2021-FY2025 10-Ks, none with selected financial data, so three
  statement years each, the rest carried, and the segment recast 8-K of 2022-05-02, a vintage of its own), all on B4; EPS the company's
  adjusted diluted EPS (FY21 $1.36, FY22 $1.82, FY23 $1.91, FY24 $1.92, FY25 $2.10; GAAP $1.24, $1.67, $2.68 with the Energy Transfer
  litigation gain, $1.82, $2.14), from continuing operations from 2023 (the litigation-related discontinued charges outside it), no year
  excluded; current-FY EPS the midpoint of each guidance reconciliation's adjusted EPS range, from the Q2 2026 release the 'Midpoint'
  column alone ($2.35, a point, the OKE rule), used as published although it includes the then pending Momentum Midstream acquisition (no
  stand-alone figure; 7 classes); the Q4 releases before the open except Q4 2024's, each Q4 quarter the year less the nine months; share
  counts in millions from the Q3 2025 release; still no revenue or margin guide in numbers (BASE the latest quarter's revenue growth plus
  the buyback); dividends $0.425 to $0.525 a quarter from the 10-Ks and, from Q4 2022, the Q4 releases' "has increased the dividend"
  sentences; Trace, NorTex, MountainWest, the Gulf Coast storage and Momentum (September 2026) as published; DURABLE; GENAI and GLP1 out of
  scope (no 10-K uses generative, GLP-1 or obesity; the FY2024-FY2025 10-Ks' AI, cloud and data center sentences quoted, `ai_words`, text
  only); Gulf of America, Power Innovation, Transmission, Power & Gulf and Momentum Midstream join the anachronism list; CHEAP 141, FAIR 78,
  RICH 37 of 256 dates (CHEAP on all 110 to 2024-02-09); a five-year window moves 151 classes, the signals at BEAR 121, GAAP EPS
  throughout 94, no EPS guide 51; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md,
  "WMB 2022-2026"). Three weeks were added on 2026-12-23 (2026-12-04 RICH, 12-11 FAIR, 12-18 RICH) without a new fact: no 8-K, 10-Q or 10-K
  after 2026-11-20 (README, "WMB December 2026").
  IBM (International Business Machines Corporation, NYSE: IBM, CIK 51143), the fifty-seventh ticker, sits in `staging/retrospective/IBM` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov served edgar.py's generic client name on 2026-12-02): the WMB machinery (`build_ibm.py`,
  `ibm_engine.py.tmpl`, `retro/generators/ibm/`); Yahoo's 1999 two-for-one split falls inside the ten-year window, every per-share fact
  coming from a filing after it (one basis, asserted), and its 1046:1000 Kyndryl factor of 2021-11-04 follows every date and is undone
  (the price as traded), the builder refusing dates from it until encoded; EPS is GAAP diluted from continuing operations, each year from
  the latest filing that reports it (1997 with the disk drive business, 1998-2000 without stock-based compensation, 2001 on restated for
  SFAS 123(R): seams as published), no year meeting the one-off tests on the segment reconciliations' items outside the segments, and the
  8-K of 2009-03-20 revising FY2007-FY2008 for EITF 03-6-1 from its date ($7.15, $8.89); every earnings 8-K after the close, so each print
  counts from the next trading day; current-FY EPS is the latest numeric figure (the Q2 2007 remarks' 14-15% growth converted on FY06's
  $6.06, the Q4 2007 slides' $8.20-8.30), IBM's 'at least $X' expectations being one-sided bounds, display only (the UNH, AXP, SYK and MMM
  reading), so FY08's $8.93, then $8.89, stands for 2009; no revenue or margin guide, so BASE is the latest quarter's revenue growth
  adjusting for currency as stated (the LLY and MMM rule) plus the buyback; signals Global Services and Software revenue growth, revenue
  and two margins under rule T over 1997-2006 on the 10-Ks' statements of earnings; CYCLICAL on the 10-Ks' "cyclical transaction-based
  sales" (label only); OFFSHORE (IT services) on the watch list on every date, company-acknowledged from the FY2008 10-K's Indian
  competitors with a factor pair netting to zero (the ACN encoding); dividends $0.40 to $0.55 a quarter; Kyndryl, Smarter Planet, Watson
  Health and Red Hat OpenShift join the anachronism list; any IBM profile in `data/business_profiles.json`, `scripts/quality_classify.py`
  and `reports/*.json` is a 2026 analysis, never an input; CHEAP and BUY on all 105 dates; a five-year window moves 30 classes, the
  signals at BEAR 9, no guide reading any (retro/README.md, "IBM"). From 2010 (a full-data batch, `gen_ibm_1013.py` appending to
  the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the
  FY2009-FY2012 10-Ks are four more vintages (the FY2009 10-K restates 2005-2008 for FSP EITF 03-6-1, shares from each statement, a
  seam), GAAP every year (FY09 $10.01, FY10 $11.52, FY11 $13.06, FY12 $14.37; the reconciliations' items outside the segments under a
  tenth of pre-tax income), the operating (non-GAAP) EPS from 2011 never used (it removes recurring amortization and retirement
  costs); every expectation of 2010-2013 is 'at least' a figure (bounds, display only), so the one numeric figure, the 2010 roadmap's
  $10 to $11 (the Q3 2009 release, 2009-10-16), is the FY2010 range (FY10E $10.50, no class either way) and FY2011-FY2013 rest on the
  last full year's EPS; BASE the latest quarter's revenue growth adjusting for currency ('flat' is 0) plus the buyback; dividends
  $0.65 to $0.95 a quarter from the Q1 10-Qs; DURABLE from the FY2009 10-K, which no longer calls a business cyclical (label only);
  OFFSHORE company-acknowledged on every date (the 10-Ks' India-based service providers); CLOUD (live 2012-10-30) in scope and on the
  watch list, not acknowledged on the FY2011 10-K (cloud only as IBM's offering), company-acknowledged from the FY2012 10-K ('new
  delivery models may unfavorably impact demand for our other products or services', Amazon.com among the services competitors),
  no factor (the ACN encoding); "Bluemix" joins the anachronism list; CHEAP 191, FAIR 9, RICH 9 of 209 dates; a five-year window
  moves 197 classes, the signals at BEAR 151, the bounds as points 18; built in a new session without opening the 2008-2009 outcomes
  or findings (retro/README.md, "IBM 2010-2013"). From 2014 (a full-data batch, `gen_ibm_1417.py` appending to
  the 2008-2013 sheet, every earlier fact asserted unchanged): 209 dates, 2014-01-03 to 2017-12-29, none refused, no Yahoo factor; the
  FY2013-FY2016 10-Ks are four more vintages; the Microelectronics business is a discontinued operation from the Q3 2014 release (before
  the open, 2014-10-20), so EPS is from continuing operations, the FY2014 10-K restating 2010-2014 while 2005-2009 keep the business (a
  seam), and FY2013's $15.30 enters from the Q3 2014 reconciliation, with its revenue and shares from the Q4 2014 release (`restatements`
  with `why` and `revenue_usd_b`, new); GAAP every year (FY13 $14.94, FY14 $15.59, FY15 $13.60, FY16 $12.39; 2016's items outside the
  segments 15.3% of pre-tax income, the closest to the one-off test); the numeric guides are the Q3 2014 GAAP growth range (0% to -2% on
  $15.30, the UPS `eps_growth` rule) and the 2015 GAAP ranges ($14.35-15.10 to $13.25-14.25), every other expectation a bound ("at least",
  the CFO's "$12.45+"), so FY16's and FY17's estimates are the last full year's; BASE the currency-adjusted growth as stated, adjusting
  for the divested businesses too where the release states it only so (`cc_basis`, Q2 2014-Q3 2015); from Q1 2016 the new segments
  leave Global Services and Software n/r (BASE); dividends $1.10 to $1.50 a quarter from the Q1 10-Qs; DURABLE; OFFSHORE and CLOUD stay
  company-acknowledged, ECOMMERCE, STREAMING and ENERGY_TRANSITION read as out of scope on the 10-Ks' words (`theme_words`, text only);
  no anachronism added; CHEAP 114, RICH 92, FAIR 3 of 209 dates (RICH on all of 2017); the signals at XBULL move 77 classes, at BEAR
  69, a five-year window 36, BASE as reported 35, the bounds as points 20, the successor segments 9; built in a new session without
  opening the 2008-2013 outcomes or findings (retro/README.md, "IBM 2014-2017"). From 2018 (a full-data batch, `gen_ibm_1821.py`
  appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused; the
  FY2017-FY2020 10-Ks are four more vintages (the FY2020 10-K has no five-year comparison, so three statement years, the rest carried;
  ASC 606 without restatement, a seam); GAAP every year (FY17 $6.14 with the $5,475M U.S. tax reform charge, $283M short of the AAPL
  FY2002 test against $5,758M of income, as no filing prints the year without it, the batch's largest EPS call: $11.98 moves 20 classes;
  FY18 $9.51 with $2.23 of tax reform; FY19 $10.57; FY20 $6.13 with the $1.84 structural actions charge), the one-off test now read on the
  items the filings list as one-time (every item outside the segments, 87% of 2020's pre-tax income, kept as a bound); no numeric GAAP
  EPS figure for any year, so the last full year's EPS stands on every date: every expectation is 'at least' a figure, and two filings
  withdraw the year's (the 8-K of 2019-08-02 for Red Hat, the Q1 2020 release for COVID-19; `bound_withdrawals`, new), 2021's revenue
  growth words shown only (`revenue_words`, new); BASE the currency-adjusted growth as stated, to a tenth from Q1 2019, the divested
  businesses where stated only so, the Kyndryl-normalized figure unused; Global Services read again on GTS plus GBS from Q1 2019
  (`GS_RETURNS`), Software n/r; the Kyndryl spin-off (one for five, 2021-11-03; Yahoo's 1046:1000 factor of 2021-11-04) is the
  `distributions` record (new in `build_ibm.py`, the SO, OKE, HON and WMB rule), prices as traded, the history keeping Kyndryl (the 8-K
  of 2021-12-27's unaudited recast article is not a vintage); Red Hat (2019-07-09) as published; dividends $1.57 to $1.64 a quarter from
  the Q1 10-Qs; DURABLE; OFFSHORE and CLOUD stay company-acknowledged (the FY2020 10-K names Infosys, Tata Consulting Services, Wipro and
  HCL; Amazon among the alternative as-a-service providers), EV and CRYPTO read as out of scope on the 10-Ks' words (`theme_words`, text
  only); "Cloud & Cognitive Software" and "Cloud Pak" join the anachronism list; RICH 205, FAIR 3, CHEAP 1 of 209 dates (FAIR and CHEAP
  in March-April 2020); a five-year window moves 25 classes, the bounds as points 4, the signals at BEAR 3; built in a new session
  without opening the 2008-2017 outcomes or findings (retro/README.md, "IBM 2018-2021"). From 2022 (a full-data batch, `gen_ibm_2226.py`
  appending to the 2008-2021 sheet, every earlier fact asserted unchanged; IBM's last range): 256 dates, 2022-01-07 to 2026-11-27 (the
  last-date rule), none refused, no Yahoo factor after Kyndryl; Kyndryl is discontinued from the Q4 2021 release, whose FY2020 $4.38 from
  continuing operations is a `restatements` record until the FY2021 10-K (2019-2021 continuing, 2018 and before with Kyndryl, a seam;
  prices before 2021-11-04 as traded, with Kyndryl); the FY2021-FY2025 10-Ks reserve Item 6 (three statement years each, the rest
  carried); GAAP EPS from continuing operations (FY21 $5.21, FY23 $8.15, FY24 $6.42 with the 2024 pension settlements, FY25 $11.14),
  FY2022 ($1.95) excluded as distorted by its $4.4 billion after-tax pension settlement against $1,783M (the AAPL FY2002 test; `eps_excluded`
  and a Q4 print's `excluded_note`, new in `build_ibm.py`; "10-yr ex-FY22"); no EPS figure or bound in any filing, so the last full
  year's EPS stands; new `guides`: the FY2023 3-5% and FY2026 4-5% constant-currency revenue ranges and the Q2 2025 $16.40-16.75 billion
  next-quarter range are BASE, words ("mid-single digit") and bounds ("at least 5 percent") no field, and the earnings presentations'
  full-year GAAP pre-tax margin change (FY2022 ~5 pts, FY2023 ~12 pts, FY2024 Flat then ~(5 pts) with the pension settlement in) is
  method r2's guided step, measured from the margin of the year whose EPS stands (decided here), FY2025's ">5 pts" a bound; the Software
  signal read again on the Software segment by its label, Global Services n/r; dividends $1.65 to $1.69 a quarter; DURABLE; OFFSHORE and
  CLOUD stay company-acknowledged, GENAI in scope and on the watch list, not acknowledged (AI only as IBM's own offering; text only),
  GLP1 and the others out of scope (`theme_words`); "watsonx", "z17", "Anderon" and "Lightwell" join the anachronism list; RICH 145, FAIR
  98, CHEAP 13 of 256 dates; no margin step moves 95 classes, a five-year window 93, FY2022 kept at GAAP 51, the Kyndryl factor as a split
  20; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "IBM 2022-2026").
  INTC (Intel Corporation, Nasdaq: INTC, CIK 50863), the fifty-eighth ticker, sits in `staging/retrospective/INTC` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-02): the MU machinery (`build_intc.py`,
  `intc_engine.py.tmpl`, `retro/generators/intc/`) with Intel's fiscal year (the last Saturday in December); prices as traded (Yahoo's last
  split factor is 2000-07-31; the builder refuses any other); EPS is GAAP diluted EPS, each year from the latest filing that reports it
  (1997-2001 from the FY2005 10-K's ten-year Item 6), and no year meets the AAPL FY2002 test or its mirror: 2001's goodwill and
  acquisition-related amortization and purchased IPR&D recur in 1998-2003, so 2001 ($0.19) is kept and sets BEAR (-87.4%/yr) and XBULL
  (+111.5%/yr) on every date (excluded: 12 classes, 35 tiers, the batch's EPS call); Q2 2009 at the company's figure excluding only the EC
  fine ($0.18; the ACN rule); no EPS guide, so the last full year's EPS stands (FY06 $0.86, FY07 $1.18, FY08 $0.92); BASE is the next
  quarter's revenue outlook, a dollar range or a figure plus or minus a dollar amount, against the year-ago quarter (the NVDA and MU level
  rule), the 8-Ks of 2008-11-12 and 2009-08-28 and the preliminary Q4 2008 revenue of 2009-01-07 guides of their own; the Q4 2008 and Q1
  2009 releases give no revenue outlook and their internal plans are "not a part of Outlook" (words, display only; no class either way),
  so BASE is the latest quarter's growth there; gross-margin and spending outlooks display only (no margin step); dividends from the board's
  approved rates ($0.1275, $0.14, $0.1575); signals the AVGO, NVDA and MU set with Intel's own rule-T thresholds over 1997-2006; DURABLE (no
  10-K calls the business cyclical), no live theme; Intel Atom, Core i7 and nine later names join the anachronism list; CHEAP 84, FAIR 21 of
  105 dates (BUY 60); a five-year window moves 83 classes, the signals at BEAR 29; any INTC profile in `data/business_profiles.json`,
  `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input (retro/README.md, "INTC"). From 2010 (a full-data
  batch, `gen_intc_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31,
  none refused; the FY2009-FY2012 10-Ks are four more vintages (Item 6's five years, the rest carried); FY2009 is the Q4 2009 release's
  $1.17 excluding the EC fine and the AMD settlement and FY2008 its $1.03 excluding the Clearwire impairment (GAAP $0.77, $0.92; the ACN
  rule, from that release's date, `prior_eps`, new in `build_intc.py`, and in every later vintage), FY10 $2.01 ($2.05 in the release), FY11
  $2.39 and FY12 $2.13 GAAP (the 2011-2012 non-GAAP figures also remove recurring acquisition-related amortization); the FY2010 10-K
  restates Q4 2010 for the chipset design issue's charge (gross margin, operating income, EPS and inventories from its date; `restated`,
  new in `build_intc.py`), the 8-K of 2011-01-31's approximate effect text only; the Q4 2009, Q2 2010 and Q4 2010 prints carry the
  release's figures excluding the AMD settlement or the EC fine; BASE is every release's next-quarter revenue range ("$X billion, plus or
  minus $Y million") and the four 8-K updates (2010-08-27, 2011-01-31, 2011-12-12, 2012-09-07), the GAAP range where a non-GAAP one is
  given; the fiscal-year revenue outlooks display only (words but the withdrawn FY2012 3-5%); dividends $0.18, $0.1812, $0.21 and $0.225
  from the 8-Ks that first state them; DURABLE; CLOUD (live 2012-10-30) out of scope, the 10-Ks naming the cloud as a market Intel's own
  data center products serve (`cloud_quote`, quoted by the builder from the live date, text only); Skylake, Kaby Lake and Mobileye join
  the anachronism list; CHEAP on all 209 dates (BUY 196); a five-year window moves 61 classes, the signals at BEAR 38, FY2008-FY2009 at
  GAAP 20; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "INTC 2010-2013"). From 2014
  (a full-data batch, `gen_intc_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 209 dates, 2014-01-03
  to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more vintages (Item 6's five years, the rest carried; the
  8-K of 2015-06-05 re-filing the FY2014 10-K for new segments only, its Item 6 asserted equal, is no vintage); GAAP every year (FY13
  $1.89, FY14 $2.31, FY15 $2.33, FY16 $2.12 with the 2016 restructuring; each year's restructuring under half its operating income),
  FY2008-FY2009 kept at the company's figures; Altera (2015-12-28), the Intel Security divestiture (2017-04-03) and Mobileye (2017-08-08)
  as published; BASE every release's next-quarter revenue range and three 8-K updates (2014-06-12, 2015-03-12, 2016-09-16), the GAAP
  column where both are given; new: from the Q4 2016 release the fiscal-year GAAP outlook (`fy_guides`), so FY17E is the GAAP EPS guide's
  midpoint ($2.53, $2.56, $2.66, $2.93; the CRM, LLY and HON rule) and the GAAP operating income over the guided revenue ('Flat' as 0%,
  $60B, $61.3B, $62.0B) is method r2's guided margin step (26.4-27.9% from FY16's 21.68%; the UNH derived-margin rule), the guides with
  the then pending Intel Security and Mobileye deals used as published, the non-GAAP columns display only; dividends $0.24, $0.26 and
  $0.2725 from the 8-Ks that first state them; DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope on the 10-Ks' own words
  (no e-commerce or streaming; climate change as a regulatory cost of Intel's own manufacturing; `theme_words`, text only); Habana,
  Gaudi, Alder Lake, Sapphire Rapids, Ponte Vecchio, Moovit, Meteor Lake, Intel 18A and Tower Semiconductor join the anachronism list;
  the INTC 2010-2013 firewall plants, which a merge had placed in the AMD block, are restored to INTC's; CHEAP 63, FAIR 93, RICH 53 of
  209 dates (CHEAP on 36 of 2017 on the guided margin step); the signals at BEAR move 144 classes, a five-year window 107,
  FY2008-FY2009 at GAAP 74, no margin step 48 (the batch's own largest call); built in a new session without opening the 2008-2013 outcomes or
  findings (retro/README.md, "INTC 2014-2017"). From 2018 (a full-data batch, `gen_intc_1821.py` appending to the 2008-2017 sheet, every
  earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four
  more vintages (Item 6's five years read by the header's dates, the rest carried; no history figure restated); GAAP every year (FY17
  $1.99 with the tax reform's $5,444M, under the year's $9,601M net income and no figure excluding only it: the batch's EPS call, 48
  classes at a derived $3.12; FY18 $4.48, FY19 $4.71, FY20 $4.94); current-FY EPS the GAAP EPS guide, "+/- 5%" midpoints and from the Q3
  2018 release "Approximately" points (`eps_point`, new), and the GAAP operating margin the 2018-2020 outlooks state is method r2's
  guided step (`op_margin_stated`, new); the FY2021 outlooks give a gross margin only (no step); the Q1 2020 release's "Intel is not
  providing full-year guidance" read as a withdrawal (`withdrawn`, new in `build_intc.py`), so FY19's $4.71 stands for 13 dates; FY2021 has
  no guide until the 8-K of 2021-03-23 ($4.00 with the VLSI charge, as published); BASE every release's next-quarter GAAP revenue guide,
  points from Q3 2018 (`level_point`, new), the 2021 'to exceed' 8-Ks words; the Q3 2019 guide with the pending modem and IM Flash deals
  used as published; the NAND business in the GAAP figures as published; dividends $0.30 to $0.3475 from the Q4 releases; CYCLICAL from
  the FY2020 10-K's "The on-premises enterprise business experienced cyclical declines" (the TMO rule, label only); CLOUD out of scope on
  the 10-Ks' shift of workloads to the cloud, a shift between Intel's own customers (`cloud_market`, text only), EV and CRYPTO out of
  scope (no 10-K names electric vehicles or cryptocurrency; Mobileye's autonomous driving words quoted); eleven later Intel names (Raptor
  Lake, Sierra Forest and others) join the anachronism list; CHEAP 134, FAIR 50, RICH 25 of 209 dates; the signals at BEAR move 151
  classes, the fiscal-year outlooks unused 74, a five-year window 50; built in a new session without opening the 2008-2017 outcomes or
  findings (retro/README.md, "INTC 2018-2021"). From 2022 (a full-data batch, `gen_intc_2226.py` appending to the 2008-2021 sheet, every
  earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused, no Yahoo factor; INTC's last
  range (988 dates in all); the FY2021-FY2025 10-Ks are five more vintages, Item 6 reserved, so three statement years each, the rest
  carried (no restatement); GAAP diluted EPS (attributable to Intel from FY2022, Mobileye listed 2022-10-26): FY21 $4.86, FY22 $1.94 and
  FY23 $0.40 kept by the one-off tests on each Q4 release's listed lines (the AMD rule; the equity investments' gains, the McAfee sale
  among them, read as recurring: counted as a one-off, FY2022 is excluded and 52 classes move, the batch's largest call); FY2024
  ($(4.38)) and FY2025 ($(0.06)) are losses, excluded as the latest year and then gaps ("ex-FY24 ex-FY25"), so FY23's $0.40 anchors all
  149 dates from 2024-01-26; current-FY EPS the 2022 GAAP "Approximately" points ($3.55 from the Investor Meeting 8-K, $4.19, $2.57,
  $2.00; gross margin only, no step; `nongaap_why`, new), then the rollover rule, as from the Q4 2022 release the outlook gives the next
  quarter only; BASE every release's next-quarter GAAP revenue guide, points to Q2 2022, then ranges as stated (the 8-K of 2024-05-08's
  "below the midpoint" words; the Q4 2025 guide without Altera against a year-ago quarter with it, as published); the NAND and Altera
  deconsolidations, the U.S. government, SoftBank and NVIDIA share purchases and the 2026 offering as published; dividends $0.365, then
  $0.125 derived from the Q1 2023 10-Q, $0 from the Q2 2024 release's suspension; CYCLICAL on every vintage (the 10-Ks' PC and
  semiconductor cycle words, label only); every live theme read on each 10-K's own words and out of scope (`theme_reading`, new), GENAI
  (the FY2025 10-K's customers prioritizing competitors' GPU systems for generative AI) as competition among chip makers, the batch's
  theme call; six later Intel names join the anachronism list; RICH 237, CHEAP 18, FAIR 1 of 256 dates; the 2022 outlooks unused move
  36 classes, the signals at XBULL 33; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md,
  "INTC 2022-2026").
  AMD (Advanced Micro Devices, Inc., NYSE: AMD, CIK 2488), the fifty-ninth ticker, sits in `staging/retrospective/AMD` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-02): the MU machinery
  (`build_amd.py`, `amd_engine.py.tmpl`, `retro/generators/amd/`) with AMD's fiscal calendar (the last Sunday in December to FY2006, the
  last Saturday from FY2007) and calendar-quarter labels; NYSE: AMD and its name on every date; prices as traded (Yahoo's one factor, the
  2000-08-22 split, precedes the window; no dividend); four vintages (the FY2006 and FY2007 10-Ks, the 8-K of 2009-01-09 recasting the
  FY2007 10-K for the Digital Television and Handheld businesses, a vintage of its own, and the FY2008 10-K). EPS is GAAP diluted (from
  continuing operations where reported; the non-GAAP figures also remove recurring ATI amortization, unused); FY2003 is a loss and takes
  the years before it (the MU FY2003 rule), so the history and the P/E window start with FY2004 (2003-12-29); FY2004 $0.25 and FY2005
  $0.40 (then $0.37 as the FY2008 10-K prints it, unexplained, used as published) are kept; FY2006, FY2007 and FY2008 are losses, each
  excluded as the latest year and then a gap, so FY05's EPS anchors all 105 dates (the rollover rule: no EPS guide in any filing); the
  releases guide the next quarter's revenue in words (display only), so BASE is the latest quarter's revenue growth plus the buyback (net
  issuance), except three numeric guides read as dollar levels against the year-ago quarter from its own release (the NVDA level rule):
  the 8-K of 2008-04-07's $1.5 billion estimate for the quarter just ended (the TMO rule), the Q3 2008 release's "roughly flat" (0%, the
  'flat is 0' rule) and the 8-K of 2008-12-04's "approximately 25 percent lower"; no margin guide, no dividend; signals the AVGO, NVDA
  and MU set (revenue, gross margin, the opex and inventory gaps, the operating margin) with AMD's rule-T thresholds over 1997-2006 as
  published (the Spansion and ATI seams in); DURABLE (the 10-Ks' "The semiconductor industry is highly cyclical" is the industry), no
  live theme; GLOBALFOUNDRIES (consolidated from 2009-03-02) and the ATI impairments in the figures as published; GLOBALFOUNDRIES, Ryzen,
  Radeon Instinct, EPYC, Threadripper, Infinity Fabric and RDNA join the anachronism list; CHEAP and BUY on all 105 dates, robustness 8
  of 8; FY2003 a gap only with FY2000's $2.95 kept moves 30 classes (the largest call), no other tested encoding any; any AMD profile in
  `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input; the INTC, IBM
  and ADBE batches are separate (retro/README.md, "AMD"). From 2010 (a full-data batch, `gen_amd_1013.py` appending to the 2008-2009
  sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused; the FY2009-FY2012 10-Ks are four
  more vintages (years their five-year data no longer print carried); GAAP diluted EPS from continuing operations, the one-off tests on
  each Q4 release's listed lines summed: FY2009 ($0.45, the $1,242M Intel settlement) and FY2010 ($0.64, the $325M GLOBALFOUNDRIES
  deconsolidation gain and the $283M Samsung settlement; GLOBALFOUNDRIES' $462M share of results read as recurring) are excluded by the
  mirror test, FY2011 ($0.67; the $492M dilution gain against the impairment and charges, $150M net against $345M) is kept, FY2012
  ($(1.60)) is a loss; FY2006-FY2010 stay gaps (the MU 2010-2013 encoding), so FY05's $0.37 anchors to 2012-01-20 and FY11's $0.67 from
  the Q4 2011 print; GLOBALFOUNDRIES consolidated in 2009, equity method in 2010, cost method from 2011, as published; the next-quarter
  revenue outlook is words to the Q1 2011 release (the Q3 2010 'approximately flat' read as 0%), then a sequential change plus or minus
  an amount read as a range (the NVDA level rule), and the preliminary-results 8-Ks of 2011-01-10 and 2012-10-11 estimate quarters just
  ended (the TMO rule); the unfiled CFO commentary and Analyst Day guidance unused; no dividend; DURABLE, CLOUD (live 2012-10-30) out of
  scope on the FY2011-FY2012 10-Ks' cloud words (AMD's own server market; the builder's theme clause, `cloud_quote`, text only); no
  anachronism added; CHEAP and BUY on all 209 dates; FY2004-FY2005 taken out with the gap years once FY2011 returns moves 54 classes, a
  five-year window 24, no other tested call any; built in a new session without opening the 2008-2009 outcomes or findings
  (retro/README.md, "AMD 2010-2013"). From 2014 (a full-data batch, `gen_amd_1417.py` appending to the 2008-2013 sheet, every earlier
  fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused; the FY2013-FY2016 10-Ks are four more vintages, the ten
  fiscal years to the latest one (FY2004, FY2005 and FY2006 leave one by one), and the builder now cuts a Q4 print's extension the same
  way (the HON, UPS, WM and TMO rule; no earlier model moves); FY2013 ($(0.11)), FY2014 ($(0.53)), FY2015 ($(0.84)) and FY2016 ($(0.60))
  are losses, each excluded as the latest year and then a gap (FY2014's non-GAAP $0.06 also removes recurring amortization: the batch's
  largest call, 92 classes), so FY11's $0.67 anchors every date and stands alone in the history from the Q4 2015 print (the bounds rule);
  every release guides the next quarter's revenue as a sequential change plus or minus an amount (the NVDA level rule), the 8-K of
  2015-07-06's estimate for the quarter just ended a guide (the TMO rule); the CFO commentary, now a filed exhibit 99.2, adds components and
  fiscal-year revenue words and bounds, display only; NASDAQ: AMD from 2015-01-02 (`listings`, the 8-K of 2014-12-09); no dividend;
  ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's own words and out of scope (`theme_reading`, text only), CLOUD as before,
  DURABLE; FreeSync, Carrizo, Radeon Technologies Group and THATIC join the anachronism list; CHEAP 137, RICH 62, FAIR 9 of 208 dates; a
  five-year window and the signals at BEAR move 31 classes each; built in a new session without opening the 2008-2013 outcomes or
  findings (retro/README.md, "AMD 2014-2017"). From 2018 (a full-data batch, `gen_amd_1821.py` appending to the 2008-2017 sheet, every
  earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four
  more vintages (the ten fiscal years to the latest one; 2016-2017 on ASC 606 from the FY2018 10-K, earlier years as first published, a
  seam; the 8-K of 2018-02-27's ASC 606 tables are images, text only); GAAP diluted EPS, the one-off tests on each Q4 release's listed
  reconciliation lines summed: FY2017 ($0.04; the THATIC licensing gain read as recurring), FY2018 ($0.32), FY2019 ($0.30) and FY2020
  ($2.06, with the $1,301M valuation allowance release: $1,233M of net benefits against $1,257M without them, kept by $24M, the AMD
  FY2011 rule; the batch's largest call, 49 classes if excluded on the tax benefit alone) are kept; the Q4 2018 release republishes FY2017
  on ASC 606 as a loss ($(0.03)), a gap from that print (`fy_actual.restates`, new in `build_amd.py`); so FY11's $0.67, then FY17's $0.04
  (from 2018-01-31), FY18's $0.32, FY19's $0.30 and FY20's $2.06 anchor (the rollover rule: no EPS guide); every release guides the next
  quarter's revenue as "approximately $X billion, plus or minus $Y million" (`level_stated`, the NVDA level rule, against the year-ago
  quarter from its own release: the 2018 guides' stated ASC 606 rates display only, a seam, 11 classes), the Q3 2020 release before the
  open; the fiscal-year revenue growth guides (from Q4 2019 in numbers) set the segment bridge only (`fy_revenue`, the ADBE rule); no
  dividend, the 2021 repurchase program text; DURABLE, every live theme out of scope on the 10-Ks' own words, EV (autonomous driving an
  application of AMD's GPUs) and CRYPTO (cryptocurrency mining a source of GPU demand, the NVDA reading) included (`theme_reading`, text
  only); the Xilinx merger (agreed 2020-10-26) text only; Radeon VII, CDNA, AMD Instinct, Infinity Cache, Smart Access Memory, FidelityFX
  and 3D V-Cache join the anachronism list; CHEAP 29, FAIR 36, RICH 144 of 209 dates (RICH on every date from 2018-04-27 to 2021-01-22,
  CHEAP or FAIR on FY20's $2.06 after); FY2020 at a derived $0.99 moves 38 classes, a five-year window 29, the signals at BEAR 28, FY2017
  excluded 12; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "AMD 2018-2021"). From 2022
  (a full-data batch, `gen_amd_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to
  2026-11-27 (the last-date rule), none refused, no Yahoo factor; AMD's last range (987 dates in all); the FY2021-FY2025 10-Ks reserve
  Item 6, so three statement years per vintage, the earlier years carried (no restatement), the ten fiscal years to the latest one;
  GAAP diluted EPS from continuing operations where reported, every year kept by the one-off tests on each Q4 release's listed lines
  (FY21 $2.57, FY22 $0.84 with $521M of Xilinx acquisition costs, FY23 $0.53, FY24 $1.00, FY25 $2.61 with the $853M tax reserve release;
  the non-GAAP figures also remove stock-based compensation and the Xilinx amortization, which recur), so FY20's $2.06, then FY21's to
  FY25's own years anchor (the rollover rule: no EPS guide); the releases' three- to five-column statements read by their header dates;
  Xilinx (2022-02-14), Pensando and ZT Systems (2025-03-31) in the figures as published, ZT Systems' manufacturing business discontinued
  from the Q2 2025 release (sold 2025-10-27); the MI308 export-control charges (~$800M, Q2 2025) and release (~$360M, Q4 2025) stay in, as
  published; every release's next-quarter revenue "approximately $X billion, plus or minus $Y million" is BASE against the year-ago
  quarter (the NVDA level rule; Q3 2026's "plus or minus 3%" the same band in dollars), the 8-K of 2022-10-06's preliminary Q3 2022
  revenue an estimate for a quarter just ended (the TMO rule), the 2022 fiscal-year revenue guides the segment bridge only; the
  repurchases, Xilinx and ZT shares and the OpenAI and Meta warrants reach BASE through the diluted shares only; no dividend; DURABLE;
  GENAI (AMD's own market, the NVDA and AVGO reading) and GLP1 out of scope with the other live themes, each 10-K's words quoted
  (`theme_reading`, text only); Ryzen 7000, Zen 4, Instinct MI300, Zen 5, Ryzen AI, MI300X, MI325X, MI355X, MI450 and AMD Helios join
  the anachronism list; CHEAP 57, FAIR 24, RICH 175 of 256 dates (CHEAP and BUY on all 52 of FY21's $2.57, RICH on all 105 of FY22's
  $0.84 and FY23's $0.53); FY2021-FY2025 at the non-GAAP EPS moves 106 classes, FY2022 excluded 58, a five-year window 34, the signals at
  BEAR 20; a first-draft forward reference (the ZT sale's closing date in the Q2 2025 print's note) was caught by `forward_refs.py` and
  fixed before any outcome; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "AMD 2022-2026").
  ADBE (Adobe Systems Incorporated, Nasdaq: ADBE, CIK 796343), the fifty-sixth ticker, sits in `staging/retrospective/ADBE` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-02): the CRM machinery (`build_adbe.py`,
  `adbe_engine.py.tmpl`, `retro/generators/adbe/`) with Adobe's fiscal calendar (the year ends on the Friday closest to November 30, each
  end from the 10-Ks' headers in `fiscal_calendar.fy_ends`); prices as traded (Yahoo books no split after 2005-05-24), the 2000 and 2005
  two-for-one splits the `splits` records (each history year's EPS on the basis of its own filing); EPS is GAAP diluted EPS, each year from
  the latest filing that reports it, the ten fiscal years to the latest one (a Q4 print's year keeps it at ten), as no year of 1997-2009 is
  near the AAPL FY2002 test or its mirror (at most 25.6% of a year's pre-tax income, 2001) and the non-GAAP figures also remove stock-based
  compensation and the amortization of purchased intangibles, which recur (the CRM rule); FY2009's $0.73 keeps its fourth-quarter tax
  provision, which the release lists only as a non-GAAP reconciling line; current-FY EPS is the fiscal-year GAAP EPS target's midpoint (FY2008
  $1.45-1.51 from the Q1 FY08 release), else the last full year's (no FY2009 or FY2010 EPS target; quarterly EPS targets display only);
  BASE is the next quarter's revenue target in dollars against the year-ago quarter (the CRM level rule), plus the buyback; the fiscal-year
  GAAP operating margin target is the guided step (FY2008 "approximately 30 percent", FY2010 24.0%; the ACN rule), quarterly margin targets
  display only; the preliminary-results 8-Ks of 2008-12-03 and 2009-03-04 are no print (the WM rule), their targets guides; the Omniture
  deal is text until its 2009-10-23 close, then in the figures as published; signals revenue, deferred revenue, the gross margin, the opex
  gap and the operating margin under rule T over 1997-2006; DURABLE, no live theme; no dividend; 14 Adobe product names (Creative Suite 4,
  CS4, CS5, Creative Cloud, Document Cloud, Adobe Firefly and others) join the anachronism list; CHEAP and BUY on 102 dates, RICH and
  AVOID on the 3 of FY2010 (FY09's $0.73 at 50x); robustness 8 of 8 on 93; the signals at BEAR move 42 classes, no other tested call
  any; any ADBE profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never
  inputs (retro/README.md, "ADBE"). From 2010 (a full-data batch, `gen_adbe_1013.py` appending to the 2008-2009 sheet,
  every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused; the FY2009-FY2012 10-Ks are four more
  vintages (no restatement; the years before each 10-K's five-year data carried), GAAP every year (FY09 $0.73, FY10 $1.47, FY11 $1.65,
  FY12 $1.66, FY13 $0.56 from the Q4 FY13 release; no year near the one-off tests, the Creative Cloud transition an operating result);
  the fiscal-year GAAP EPS targets' midpoints (FY2012 $1.70-1.83 to $1.69-1.76, FY2014 "approximately $0.27", a point), none for FY2010,
  FY2011 or FY2013 (the rollover rule); the Q4 FY12 to Q3 FY13 releases file no target, the targets being posted on Adobe's website
  with the prepared remarks (`outlook_elsewhere`, no field: BASE the latest quarter's revenue growth, FY12's $1.66 standing; the batch's
  deciding call), the other releases' next-quarter dollar ranges BASE as before; FY2011's "approximately 27.5 percent" GAAP operating
  margin a guided step; the fiscal calendar gains FY2009-FY2013's year ends, each dated from the Q4 release that first prints it (a
  firewall finding, corrected before any outcome); CLOUD (live 2012-10-30) out of scope, the 10-Ks' own SaaS and cloud-delivery words
  quoted (`cloud_quote`, text only), DURABLE; Digital Publishing Suite, Creative Suite 5.5, CS5.5, Creative Suite 6, Acrobat XI and
  Photoshop CC join the anachronism list; CHEAP 127, FAIR 22, RICH 60 of 209 dates; the signals at BEAR move 69 classes, a five-year
  window 40; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "ADBE 2010-2013"). From 2014 (a
  full-data batch, `gen_adbe_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to
  2017-12-29, none refused; the FY2013-FY2016 10-Ks are four more vintages (no restatement), GAAP every year (FY13 $0.56, FY14 $0.53, FY15
  $1.24, FY16 $2.32, FY17 $3.38 from the Q4 FY17 release; no year near the one-off tests), so BEAR is FY2013's -66.3%/yr on every date;
  the FY2014 10-K revises the Q4 FY14 release ($19.5 million less sales and marketing: FY14 $0.50 to $0.53), and the quarter takes the
  10-K's figures from its date (`restated`, new in `build_adbe.py`; the year less the release's nine months, Note 19's EPS); every release
  of the range but one files no target (`outlook_elsewhere`, no field: BASE the latest quarter's revenue growth, the last full year's EPS),
  FY2014's ~$0.27 of the Q4 FY13 release standing through FY2014, and the Q4 FY16 release's exhibit 99.2 files the FY2017 targets (GAAP EPS
  ~$2.85, a point; Q1 FY17 revenue ~$1.625 billion against the 14-week Q1 FY16; FY2017 revenue ~$6.950 billion, the bridge only); no
  margin step; seven Friday prints date their own week; ECOMMERCE, STREAMING and ENERGY_TRANSITION join OFFSHORE and CLOUD out of scope,
  each read on the vintage 10-K's own words (online commerce its customers do, Adobe Primetime's tools for TV distributors, its offices'
  climate exposure; `theme_words`, text only), DURABLE; Adobe Primetime, Creative Cloud Libraries, Audience Manager, CreativeSync, Adobe
  Portfolio, Adobe Sign, Adobe Spark, Advertising Cloud, Adobe XD, Lightroom CC and Adobe Dimension join the anachronism list; RICH 168,
  CHEAP 28, FAIR 12 of 208 dates (RICH and AVOID on every date to the Q4 FY16 print, on FY14E $0.27 and the low FY14-FY15 EPS); a five-year
  window moves 74 classes, the signals at BEAR 40, the exhibit 99.2 targets unused 30; built in a new session without opening the
  2008-2013 outcomes or findings (retro/README.md, "ADBE 2014-2017"). From 2018 (a full-data batch, `gen_adbe_1821.py` appending to the 2008-2017
  sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused; the FY2017-FY2020 10-Ks are four more
  vintages (ASC 606 from fiscal 2019 by the modified retrospective method, no year restated; the FY2020 10-K's rounded millions replace
  the exact figures, the OKE and LLY rule), GAAP every year (FY17 $3.38, FY18 $5.20, FY19 $6.00, FY20 $10.83 with the $1,360 million of
  non-recurring tax benefits of the intra-entity IP transfers, under half of the year's income without them, FY21 $10.02 from the Q4
  FY21 release); Adobe Inc. from the 8-K of 2018-10-09 (`company_names`, the META encoding, new in `build_adbe.py`), NASDAQ: ADBE
  throughout; the Q1-Q3 FY18 releases file no target (`outlook_elsewhere`, FY17's $3.38 standing), and from the Q4 FY18 release every
  release files its targets: the next quarter's revenue point is BASE (+8.3% to +23.0%), the fiscal-year GAAP EPS points the current-FY
  EPS (FY2019 ~$5.54 on ASC 605, then ~$5.59; FY2020 ~$7.40; FY2021 ~$8.57, then ~$9.13; FY2022 ~$10.25), the revenue targets the bridge
  only; the Q2 FY20 release withdraws the FY2020 targets (`withdrawn`, new in `build_adbe.py`, the SPGI, UNH and MMM encoding), so FY19's
  $6.00 stands on 26 dates; no margin step; nine Friday prints date their own week, the Q4 FY20 and Q4 FY21 releases came before the
  open; Magento, Marketo, Workfront and Frame.io as published; DURABLE; EV and CRYPTO join the live themes, out of scope (no 10-K names
  their words), the Magento commerce words read as a supplier's (`theme_words`, text only); Adobe Scan, Adobe Inc., Premiere Rush, Adobe
  Fresco, Adobe Aero, Photoshop Camera, Journey Optimizer, Substance 3D and Creative Cloud Express join the anachronism list; RICH 94,
  FAIR 74, CHEAP 41 of 209 dates (RICH through FY2018 on FY17's $3.38, on the withdrawal's 26 dates and from 2021-06-18); a five-year
  window moves 127 classes, the signals at BEAR 109, the non-GAAP targets 93, no EPS target 73; a first-draft text leak (the fiscal 2020
  tax benefits in the FY2017-FY2019 vintages' notes) was caught by `forward_refs.py` and fixed before any commit; built in a new session
  without opening the 2008-2017 outcomes or findings (retro/README.md, "ADBE 2018-2021"). From 2022 (a full-data batch, `gen_adbe_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused, no Yahoo factor;
  ADBE's last range (987 dates in all); the FY2021-FY2025 10-Ks reserve Item 6, so three statement years per vintage, the rest carried (no
  restatement); GAAP every year (FY21 $10.02, FY22 $10.10, FY23 $11.82, FY24 $12.36 with the $1,000 million Figma termination fee, 14.8% of
  the year's income without it, FY25 $16.70); the fiscal-year GAAP EPS ranges' midpoints, the FY2024 targets given before the 2023-12-18
  termination standing until the Q2 FY24 update; the next quarter's revenue ranges BASE; new: the fiscal year's GAAP operating margin in
  the filed reconciliation of the targets (FY2025 36.0%, FY2026 36.0% then 35.0%) is the guided margin step (`margin_row`, the ACN rule);
  targets without the pending Figma and Semrush deals used as published, Semrush in the figures from Q2 FY26; GENAI (scoped to software
  seats) on the watch list from the FY2023 10-K (2024-01-17), whose competition risk factor names "companies offering text-to-image
  generative AI technology that may compete directly with our own creative offerings", company-acknowledged with a net-zero factor pair
  (the MSFT, GOOG and CRM rule, new in `build_adbe.py`), off it before (the FY2021-FY2022 10-Ks' AI words are Adobe's own offerings);
  GLP1 and the other live themes out of scope on each 10-K's words (text only); DURABLE; GenStudio, Generative Fill, Generative Expand,
  Generative Credits, Content Credentials, Firefly Video, Acrobat AI Assistant, Firefly Image 3, Semrush and Creative Cloud Pro join the
  anachronism list; CHEAP 249, FAIR 7 of 256 dates; the signals at BEAR move 73 classes, a five-year window 49, the batch's own calls
  (the fee, the margin step, GENAI) 0; a first-draft text leak (the Figma termination in the Q4 FY23 guide's note) was caught by
  `forward_refs.py` and fixed before any commit; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "ADBE 2022-2026").
  PM (Philip Morris International Inc., NYSE: PM, CIK 1413329), the sixtieth ticker, sits in `staging/retrospective/PM` (from its 2008 listing: 2008-04-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-03): the PYPL machinery (`build_pm.py`
  with its gate, `pm_engine.py.tmpl`, `retro/generators/pm/`); Altria distributed PMI on 2008-03-28 and the stock traded regular way from
  2008-03-31 (Yahoo's when-issued days from 2008-03-17 unread), so the 13 weekly dates of 2008-01-04 to 2008-03-28 are refused with their
  reason (`staging/retrospective/PM/GATE.md`) and Altria's history and prices are never substituted; the Form 10/A No. 3's "Adjusted
  Diluted EPS" for 2003-2007 (historical net earnings over the shares Altria used for its diluted EPS, not pro forma; its pro forma $2.75
  unused) counts as PMI's own history (the PYPL reading of pre-separation years on the distributed shares), so the first date is
  2008-04-04 (decided here, the batch's deciding call: counting EPS only from the Q1 2008 release refuses 3 dates); EPS is GAAP diluted
  every year (FY2007 $2.86 recalculated on the distributed shares from the Q1 2008 release, `restatements`; the 2007 adjusted figure is
  pro forma and the 2008 adjusted equals GAAP $3.32), each year from the latest filing that reports it, the 8-K of 2009-02-09 and the
  FY2008 10-K vintages of their own, every year kept by the one-off tests; the first dates' print is the Form 10's 2007 with the 8-K of
  2008-03-11's outlook (12-14% growth on the pro forma $2.78, converted: the TMO stated-growth reading); then each release's EPS range
  (the adjusted 2008 ranges excluding the listed special items, the 2009 ranges with the Colombian charge as published; words keep the
  range, `guide_words`); no revenue or margin guide in numbers (the long-term targets display only), so BASE is the latest period's net
  revenue growth excluding excise taxes and currency, from each release's own currency figures (the NKE and PEP rule), with no buyback
  (PMI's first count of its own is FY2008's); the Q2 2008 print is revised by the 8-K of 2008-07-31 (`restated`); signals shipment
  volume, the gross margin, revenue, the opex gap and the operating margin, rule T over the Form 10's 2003-2007; DURABLE, no live theme
  (OFFSHORE is IT services); dividends $0.46 from the Q2 2008 release (the March intention unused), $0.54, $0.58; IQOS, HeatSticks, HEETS,
  TEREA, VEEV, ZYN, Vectura, Fertin and "smoke-free future" join the anachronism list; RICH 51, CHEAP 41 of 92 dates; the signals at XBULL
  move 51 classes, at BEAR 33, BASE at reported growth 10; the live `pm_signal_model.py`, any PM profile in `data/business_profiles.json`,
  `scripts/quality_classify.py` and `reports/*.json` are 2026 analyses, never inputs (retro/README.md, "PM"). From 2010 (a full-data batch,
  `gen_pm_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused, no Yahoo factor; the audited-statements 8-K filed the afternoon of each Q4 release is a vintage of its own, then the FY2009-FY2012
  10-Ks (ten fiscal years to the latest); GAAP diluted EPS on the two-class method from 2009 (FY08 restated to $3.31; FY09 $3.24, FY10
  $3.92, FY11 $4.85, FY12 $5.17), every year passing the one-off tests on each Q4 release's special items (per-share items from 2011
  converted at the year's diluted shares); current-FY EPS the latest reported range's midpoint as published, and new: a numeric 8-K
  revision of the year's range after the latest print replaces it (`guides`: the 8-Ks of 2010-06-23, 2012-06-21 and 2013-11-20; no class),
  seven reaffirmations in words; BASE the latest quarter's growth excluding currency from each release's schedule plus the net buyback, now
  that PMI's own share counts span years (without it 36 classes move, the batch's largest encoding call); dividends $0.64 to $0.94 from
  the Q3 releases; the $12 billion and $18 billion repurchase programs text (`buyback_programs`); Protabaco (abandoned) and the Mexico
  buy-in (pending) text; DURABLE, CLOUD out of scope on the 10-Ks' words (no "cloud" in any; `theme_reads`, text only), no anachronism
  added; RICH 132, CHEAP 68, FAIR 9 of 209 dates; the signals at XBULL move 100 classes, at BEAR 69; built in a new session without
  opening the 2008-2009 outcomes or findings (retro/README.md, "PM 2010-2013"). From 2014 (a full-data batch, `gen_pm_1417.py` appending to
  the 2008-2013 sheet, every earlier fact asserted unchanged): 209 dates, 2014-01-03 to 2017-12-29, none refused, no Yahoo factor; four
  more audited-statements 8-Ks and the FY2013-FY2016 10-Ks as vintages (from FY2014 the 10-K's own Item 6 and statements, no exhibit 13; no
  year restated); GAAP every year (FY13 $5.26, FY14 $4.76 with the Australia and Netherlands factory closures, FY15 $4.42, FY16 $4.48; each
  year's special items far under the one-off tests; the company's adjusted $5.40 and $5.02 also remove asset impairment and exit costs,
  booked most years, 5 tiers); the reported EPS ranges' midpoints as published, one-offs in (2014's restructuring, 2017's $0.04 tax item;
  20 tiers), four numeric 8-K revisions as guides (the Investor Days of 2014 and 2016, the 2016 Morgan Stanley conference, CAGNY 2017) and
  five reaffirmations as words; the 2017 forecasts' net revenue growth "in excess of" 4-6% and "of over 7%" one-sided bounds, text only
  (`revenue_words`, new), so BASE is the latest quarter's growth excluding currency plus the buyback; from Q4 2013 general corporate
  expenses inside marketing, administration and research costs, from Q1 2016 capitalized labels (read without regard to case); from Q1
  2017 heated tobacco units beside cigarettes in the volume table, the frozen volume signal still the cigarettes' row (both together
  display only, no class); dividends $1.00 to $1.07 from the Q3 releases, repurchases text (a 2014 target of $4.0 billion, none in the
  2015-2017 forecasts); DURABLE; CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope on each 10-K's words (`theme_reads`, text
  only: e-commerce only among PMI's own marketing programs in the FY2016 10-K, climate change as a leaf-cost risk); no anachronism added;
  RICH on all 209 dates, AVOID on 176 (the window from the 2008 listing, median 14.9-16.9x, against 14.5-24.8x), robustness 207 of 209;
  only the signals at XBULL move a class (34), a five-year window none; built in a new session without opening the 2008-2013 outcomes or
  findings (retro/README.md, "PM 2014-2017") From 2018 (a full-data batch, `gen_pm_1821.py` appending to the 2008-2017 sheet, every earlier fact
  asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; no audited-statements 8-K accompanies the Q4
  releases, so each Q4 release's year extends the vintage until its 10-K (the 2008 encoding; the history cut to ten years, new in
  `build_pm.py`), the FY2017-FY2020 10-Ks four more vintages (no EPS or net revenues restated; operating income on ASU 2017-07 from the
  FY2018 10-K); from Q1 2018 the releases' new layout read by row label (revenues including excise taxes, net revenues net of them, the
  quarter left of the label, the currency from the net revenues currency schedule); GAAP every year (FY17 $3.88 with the Tax Cuts and
  Jobs Act items, FY18 $5.08, FY19 $4.61 with the Canadian, RBH, Russia and restructuring charges, FY20 $5.16; each under the one-off
  tests; the adjusted EPS still removes recurring asset impairment and exit costs, so GAAP stands, FY2017's $4.72 removing only the tax
  items the batch's EPS call, 20 classes); the reported EPS forecasts' midpoints and points ('approximately $4.55', 'around $5.08'), the
  8-K revisions replacing them, and new: 'at least' forecasts (all of 2019's, 2020's first) are one-sided bounds with no field
  (`eps_bound`) and the Q1 2020 release withdraws the 2020 forecast (`withdrawn`), so FY18's $5.08 and FY19's $4.61 stand (the rollover
  rule); new: the forecasts' net revenue growth assumptions are BASE where a range or point (`rev_growth`: FY2018 8%, 3-4%, 3%; FY2020
  5% like-for-like; FY2021 4-7% to 6.5-7% organic, the Q2-Q3 2021 'adjusted' as published; 18 classes), bounds and words text; RBH
  deconsolidated (2019-03-22), Fertin and OtiTopic as published, the Altria merger talks text; dividends $1.14 to $1.25 from the Q3
  releases, the 2021 $7 billion repurchase program text; DURABLE; EV and CRYPTO join the themes read on the 10-Ks' words, all out of
  scope; IQOS 3, HEETS Creations, lil SOLID, HEETS Dimensions, IQOS ILUMA and OtiTopic join the anachronism list; RICH 77, CHEAP 76,
  FAIR 56 of 209 dates; the signals at BEAR move 123 classes, no buyback term 37; built in a new session without opening the 2008-2017
  outcomes or findings (retro/README.md, "PM 2018-2021"). From 2022 (a full-data batch, `gen_pm_2226.py` appending to the 2008-2021 sheet, every earlier fact
  asserted unchanged; PM's last range): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused, no Yahoo factor; the
  FY2021-FY2025 10-Ks reserve Item 6, so three statement years per vintage, the rest carried (no restatement); GAAP every year (FY21
  $5.83, FY22 $5.81, FY23 $5.02, FY24 $4.52 with the $2,318M RBH impairment, 43% of its net earnings, kept; FY25 $7.26), the company's
  adjusted EPS removing the recurring amortization of intangibles from 2022 (left out of the one-off tests; 8 classes); the reported
  ranges' midpoints, four numeric 8-K revisions and nine reaffirmations; BASE the forecasts' net revenue growth assumptions as stated
  (organic; 2022's pro forma without Russia and Ukraine, 6 classes; unused 58), and new: the 2022-2023 adjusted operating income margin
  changes in basis points are method r2's guided step on the last full year's GAAP margin (`margin_step_bp`, the HON and SPGI rule; 17
  classes); the schedules in exhibit 99.2 from Q1 2023, net revenues only from Q2 2023 (`excise_note`), the year-ago cigarette volume
  from the year-ago release from Q1 2025 (`vol_note`); Swedish Match (2022-11) in the figures as published, pro forma unused; dividends
  $1.27 to $1.60 from the September 8-Ks, the repurchase program suspended (8-K of 2022-05-11) and none in each forecast; GENAI and GLP1
  read on the 10-Ks' words and out of scope (text only); VEEBA, SENTIA, IQOS ORIGINALS, LEVIA, DELIA, ZYN Ultra and BONDS by IQOS join the
  anachronism list; RICH 212, CHEAP 31, FAIR 13 of 256 dates; the signals at XBULL move 92 classes, the revenue guides unused 58; built in
  a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "PM 2022-2026").
  DOW (Dow Inc., NYSE: DOW, CIK 1751788; EDGAR's former name Dow Holdings Inc.), the sixty-fifth ticker, sits in `staging/retrospective/DOW` (2019-07-26 to 2026-11-27 so far; 2008-01-04 to 2019-07-19 refused),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-03): the MRNA gate-and-model machinery
  (`build_dow.py`, `dow_engine.py.tmpl`, `retro/generators/dow/`); The Dow Chemical Company (CIK 29915, NYSE: DOW until its 2017-08-31
  merger) is a different issuer and its stock, like DowDuPont's, is never substituted (the CTVA rule), so the gate refuses 603 of the 731
  weekly dates of 2008-2021 with their reasons (`staging/retrospective/DOW/GATE.md`): 586 have no DOW close (Yahoo's series starts with
  when-issued trading on 2019-03-20), 2 are when-issued only (regular-way trading began 2019-04-02, the listing and the window's start),
  and 16 have no full year of Dow Inc.'s own EPS (the Form 10's pro forma figures unused, Historical Dow's per-TDCC-share EPS another
  issuer's, the Q1 2019 10-Q none); the first is the 8-K of 2019-07-25 recasting the FY2018 10-K for Dow Inc. (after the close, dated
  2019-07-26), so 128 dates are built from 2019-07-26 (the owner's to revisit). EPS is GAAP diluted from continuing operations (Operating
  EPS removes restructuring and asset charges, which recur, and is pro forma for 2018-2019): FY2017 $(1.88) is a loss and takes 2014-2016
  with it, so the history starts with FY2018 $3.80 (kept); FY2019 $(2.42) is a loss, excluded as the latest year and then a gap
  ("ex-FY19", its days out of the window); FY2020 $1.64 is kept (significant items net $(8)M after tax); three vintages (the recast 8-K,
  the FY2019 and FY2020 10-Ks), each Q4 release's year until its 10-K (`fy_actual`); no guide in numbers (each outlook is words, the
  investor day's Operating EBITDA ambitions no field), so the last full year's EPS stands and BASE is the latest quarter's net sales
  growth plus the net buyback; dividend $0.70 a quarter; signals net sales growth, local price, volume (n/r where a release compares with
  a pro forma year-ago quarter, Q2 2019 to Q1 2020), the gross margin and the pre-tax margin, rule T over the recast 8-K's as-reported
  2015-2018 changes; DURABLE (no filing says cyclical), every live theme out of scope (no reserves or refinery; e-commerce Dow's own
  channel; climate words text only); "Decarbonize and Grow" joins the anachronism list; RICH 98, CHEAP 25, FAIR 5 of 128 dates; FY2019 at
  its pro forma Operating EPS moves 32 classes, the signals at BEAR 29; any DOW profile in `data/business_profiles.json`,
  `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input (retro/README.md, "DOW"). From 2022 (a full-data batch,
  `gen_dow_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the
  last-date rule), none refused, no Yahoo factor; DOW's last range (384 dates built in all); the FY2021-FY2025 10-Ks have no Item 6, so
  three statement years per vintage, the rest carried (no restatement); GAAP diluted EPS, and from FY2021 each year faces the AAPL
  FY2002 test and its mirror on the Q4 release's twelve-month significant items summed after tax (new for DOW): FY21 $8.38, FY22 $6.28
  and FY24 $1.57 kept, FY2023 ($0.82; $1,014M of listed items net against $589M) excluded as distorted and FY2025 ($(3.70)) as a loss
  ("ex-FY23 ex-FY25"), so FY22's $6.28 anchors 2024 and FY24's $1.57 2025-2026 (FY2023 kept on the earlier statement-line test moves 63
  classes, the batch's own largest call; Operating EPS 79); the 8-K of 2024-09-12's "third quarter revenue to be approximately $10.6
  billion" is BASE against the year-ago quarter to the Q3 2024 print (the NVDA level rule, `q_revenue_level`, new; no class either
  way), every other outlook words or cost, cash and 2030 targets (`OUTLOOK_READ`); the dividend $0.35 a quarter from the Q2 2025 10-Q
  (the release says only "adjusting our dividend"); CYCLICAL from the FY2025 10-K's "subject to the cyclical nature of the supply-demand
  balance in the chemical industry" (label only); GENAI (AI as Dow's own tools and as demand for its materials) and GLP1 (no words) out
  of scope with the other live themes, each 10-K's words quoted (`theme_quotes`, text only); "Transform the Waste", "Path2Zero",
  "Decarbia", "Diamond Infrastructure Solutions" and "Transform to Outperform" join the anachronism list; CHEAP 150, FAIR 52, RICH 54 of
  256 dates; the signals at BEAR move 105 classes; built in a new session without opening the 2019-2021 outcomes or findings
  (retro/README.md, "DOW 2022-2026").
  PG (The Procter & Gamble Company, NYSE: PG, CIK 80424), the sixty-second ticker, sits in `staging/retrospective/PG` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-03): the IBM machinery (`build_pg.py`,
  `pg_engine.py.tmpl`, `retro/generators/pg/`) with P&G's fiscal year (it ends on June 30: a day from July 1 belongs to the next fiscal
  year, the MSFT mapping); prices as traded (Yahoo's last factor is the 2004-06-21 two-for-one split, inside the window: every EPS figure
  was published after it, and the FY1998-FY2001 diluted share counts of the pre-split 10-Ks are doubled by the builder; the Folgers
  split-off of November 2008 was an exchange offer, no factor; the builder refuses any new factor); three vintages, each the ten fiscal
  years of its 10-K's eleven-year summary (FY2007, FY2008, and FY2009 from continuing operations, the coffee business out of every year).
  EPS is diluted EPS (from continuing operations once a business is discontinued) at the company's core EPS where a filing on the same
  basis prints it (the ACN rule: core excludes FY2008's significant tax reserve adjustments and the Folgers results, gain and incremental
  restructuring): FY2008 $3.64, then $3.41 from the Q4 FY09 release; FY2009 $3.67, then $3.47 without the pharmaceuticals business from
  the 8-K of 2009-09-10 (`restatements`, the first filing that prints each); the years to FY2007 GAAP (the FY1999-FY2003 core figures
  predate the stock option restatement: the UNP and PEP rule); no year meets the AAPL FY2002 test (FY2001's restructuring is 61% of its
  net earnings), so BEAR is 2001's -21.4%/yr and XBULL the 2001-2003 run; each Q4 release's fiscal year extends the history until its
  10-K (`fy_actual`); current-FY EPS the latest range's midpoint, the figure excluding announced one-offs where a filing gives both (FY2009
  adjusted $3.80-3.87, then core $3.62-3.67; FY2010 core $3.44-3.59 and $3.47-3.59), else as published, one-offs in (the GAAP-only
  FY2009 ranges of 2008-10-29 to 2009-04-30, $4.15-4.38, with the Folgers gain: the batch's largest call, no class either way); BASE
  the next quarter's organic sales growth range (4-6% to Q2 FY09, 2-5%, -3% to 0%, 2-5%), the fiscal year's 2-3% where none (Q3 FY09), the
  8-K of 2008-12-11's "below the four to six percent" words keeping 4-6%; the fiscal-year operating margin change the guided step (FY2008
  +70-100bp to +20-50bp, "20 or more" a bound; FY2009 "flat"; none for FY2010); dividends $0.35, $0.40 (2008-04-09), $0.44 (2009-04-15)
  from the 8-Ks; signals organic sales and organic volume growth (rule T over FY2004-FY2007, the years the 10-Ks state), net sales and the
  gross and operating margins (FY1998-FY2007 from the FY2007 10-K's summary); DURABLE (no 10-K says cyclical), no live theme in scope
  (OFFSHORE is IT services); Dry Max, ProGlide, Tide Pods and Unstopables join the anachronism list; CHEAP and BUY on all 105 dates, robustness 8 of 8, no tested call moving a class but a five-year window (13) and the signals at BEAR (3); any PG
  profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input
  (retro/README.md, "PG") From 2010 (a full-data batch, `gen_pg_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted
  unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; five more vintages (the 8-K of 2010-01-29 recasting the
  FY2009 10-K for the pharmaceuticals sale, a vintage of its own, and the FY2010-FY2013 10-Ks), each 10-K's six-year summary with the
  earlier years carried (seams: the pharmaceuticals business in FY2000-FY2003, the Snacks business in the years before each Snacks-free
  summary); core EPS from each 10-K's three-year core EPS table on its own basis (FY08 $3.26, FY09 $3.47, FY10 $3.67, FY11 $3.95, then
  without Snacks FY10 $3.61, FY11 $3.87, FY12 $3.85, FY13 $4.05), a year with no core figure on the vintage's basis at GAAP from
  continuing operations (FY2008-FY2009 without Snacks, FY2009's $3.43 from the 8-K of 2013-09-04: `restatements`), the European legal,
  impairment and incremental restructuring charges read as the company lists them; current-FY EPS the core range's midpoint (the 8-K of
  2012-02-15's range excluding only the Snacks gain on one date, 2012-02-17), FY2014's 5-7% core growth converted on FY13's $4.05 (the UPS
  `eps_growth` rule); BASE the next quarter's organic range, FY2014's 3-4% from 2013-08-02; no margin guide; the quarter's margins GAAP as
  printed (Q2 FY12's impairment at the -760bp BEAR; the core margins a sensitivity, 1 class); Q1 FY12's statements from its 10-Q (the
  release prints none, `figures_source`); six Friday releases meet their own Friday; dividends $0.4818 to $0.6015 from the April 8-Ks;
  DURABLE; CLOUD out of scope (no 10-K names cloud, `theme_note`, text only); CHEAP 149, RICH 59, FAIR 1 of 209 dates (CHEAP to
  2012-11-02, RICH from 2013-02-01); the signals at XBULL move 60 classes, a five-year window 43, the signals at BEAR 17, the batch's own
  EPS calls 1-12; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "PG 2010-2013"). From 2014
  (a full-data batch, `gen_pg_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 209 dates, 2014-01-03 to
  2017-12-29, none refused, no Yahoo factor (the Duracell transfer to Berkshire Hathaway and the Coty split-off were exchanges, the Folgers
  rule); five more vintages (the FY2014-FY2017 10-Ks and the 8-K of 2015-10-26 recasting the FY2015 10-K for the Beauty Brands, a vintage of
  its own), core EPS from each vintage's own core table (FY14 $4.22, FY15 $4.02, then $3.76 without Beauty, FY16 $3.67, FY17 $3.92), a year
  with no core figure on the vintage's basis at GAAP (FY2010-FY2012 from the FY2015 10-K, FY2012 with its impairments; 15 classes); the
  Pet Care, Batteries and Beauty Brands discontinuations restated from the first filing that prints each year on the new basis (the Q3 FY14
  release's table, the 8-Ks of 2014-06-11, 2014-12-22 and 2015-09-08, the Q2 FY15 release; `restatements`); FY2015-FY2016 core EPS and
  organic sales guided in words (no field; `fy_org_words`, new, display only), so the filings' one numeric EPS figure, the all-in diluted
  growth range, is the year's guide as published (`basis` GAAP with `eps_growth`, new: the 2008 Folgers rule), FY2015's with the Batteries
  impairments, FY2017's 45-55% to 48-50% on $3.69 with the $1.95 Coty gain; core growth converted where numeric (FY2014 5-7% then 3-5%,
  FY2016 down 3-8% then 3-6% on $3.76, FY2018 5-7% on $3.92); BASE the fiscal-year organic range (3-4%, ~2%, 2-3%) or the latest quarter's
  organic growth under the words; no margin step; Q4 FY15's quarter organic sales from its words; dividends $0.6436 to $0.6896; DURABLE;
  ECOMMERCE (the FY2016-FY2017 10-Ks' "compete in growing sales channels and business models, particularly e-commerce"), STREAMING and
  ENERGY_TRANSITION (oil-derived materials an input) read as out of scope on each 10-K's words (`theme_reads`, new, printed once live); no
  anachronism added; RICH 158, CHEAP 51 (fiscal 2017, every one resting on the diluted range with the Coty gain: honouring the core words
  moves all 51, the batch's largest call); verbatim 396/396, controls 79 (0 earlier changes), firewall 0 changes at 35 cutoffs; built in a
  new session without opening the 2008-2013 outcomes or findings (retro/README.md, "PG 2014-2017"). From 2018 (a full-data batch,
  `gen_pg_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none
  refused, no Yahoo factor (the Merck KGaA consumer health purchase was for cash); five more vintages (the FY2018 10-K, the 8-K of
  2018-10-22 recasting it for ASU 2017-07, a vintage of its own as operating income moves, the FY2019 and FY2020 10-Ks, and the FY2021 10-K,
  which omits Item 6, so three statement years and the rest carried); core EPS from each 10-K's reconciliation on the unchanged basis (FY18
  $4.22, FY19 $4.52, FY20 $5.12, FY21 $5.66), FY2013-FY2015 keeping the earlier filings' core figures; FY2019's core $4.52 stands beside a
  GAAP $1.43 (the $8,345 million Gillette Shave Care impairment), the company's figure, so the AAPL FY2002 test does not apply (no class
  either way); every year guided as core EPS growth on the base each release names, converted (FY2018 5-8% then 6-8% on $3.92, FY2019 3-8%
  on $4.22, FY2020 4-9% to 8-11% on $4.52, FY2021 3-7% to 8-10% on $5.12, FY2022 3-6% on $5.66), the diluted ranges beside them; no
  range withdrawn in 2020; BASE the fiscal-year organic ranges ("a solid four percent" a point); no margin step; the quarter margins GAAP
  (Q4 FY19 -4,605bp, Q4 FY20 +5,004bp); dividends $0.7172 to $0.8698 from the April 8-Ks; three Friday releases meet their own Friday;
  DURABLE; EV and CRYPTO join the themes read on each 10-K's words, all out of scope (no 10-K names electric vehicles or crypto; the
  climate words quoted as supply and regulation risks, `theme_reads`, text only); no anachronism added; RICH on all 209 dates (AVOID 170),
  the price 1-49% above the EPP floor; the signals at XBULL move 41 classes, a five-year window 8, core EPS unused 7, FY2019 at GAAP 0;
  built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "PG 2018-2021") From 2022 (a full-data batch, `gen_pg_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused, no Yahoo factor;
  PG's last range (988 dates in all); the FY2022-FY2026 10-Ks omit Item 6, so three statement years per vintage, the rest carried, no seam
  left once FY2012 leaves; core EPS as decided in 2008 (FY22 $5.81 and FY23 $5.90 equal to diluted EPS, no reconciling items, as the
  FY2023 10-K states; FY24 $6.59, FY25 $6.83, FY26 $6.89 without the restructuring, the Gillette impairment and the Glad gain); every core
  growth range converted on the base it names, and new: a diluted-only growth range (FY2023 0-4% on $5.81, FY2024 6-9% on $5.90) is the
  year's guide on a base whose core and diluted figures are equal (`basis_why`, new in `build_pg.py`), the Q3 FY22 "at three percent" a
  point, the Q3 FY25 range stated in dollars ($6.72-6.82) used as stated; BASE the fiscal-year organic ranges ("approximately" a point); no
  margin step, the quarter margins GAAP; organic volume from the summary drivers table where the release prints no other; dividends
  $0.9133 to $1.0885 from the April 8-Ks; DURABLE; GENAI and GLP1 join the live themes, out of scope on each 10-K's words (AI as a technology
  P&G adopts and a cyber risk; no GLP-1 words), STREAMING, ECOMMERCE and ENERGY_TRANSITION as before with the 10-Ks' words quoted
  (`theme_reads`, text only); no anachronism added; RICH on all 256 dates (AVOID 108, WATCHLIST 51, ACCUMULATE 27, BUY 70), the price 2-47%
  above the EPP floor; the signals at XBULL move 148 classes, a five-year window 17, no batch call more than 1; built in a new session
  without opening the 2008-2021 outcomes or findings (retro/README.md, "PG 2022-2026").
  MNST (Hansen Natural Corporation, Nasdaq: HANS, CIK 865752; Monster Beverage Corporation from 2012), the sixty-first ticker, sits in `staging/retrospective/MNST` (2008-01-04 to 2026-11-27),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-03): the NFLX machinery (`build_mnst.py`,
  `mnst_engine.py.tmpl`, `retro/generators/mnst/`) with a calendar fiscal year; MNST is the series key and Yahoo's symbol, the models print
  Hansen Natural Corporation and HANS (`LISTED_SYMBOL`, the BKR encoding; Nasdaq Global Select Market from 2007-07-05); prices as traded
  (Yahoo's 2012, 2016, 2023 and 2026 splits undone, x24; the builder refuses a date on or after a factor it does not encode), the 2005
  two-for-one and 2006 four-for-one splits the `splits` records (each history year's per-share figures on the basis of its own filing); EPS
  is GAAP diluted, each year from the latest filing that reports it, the ten fiscal years to the latest one (1997 $0.016 to 2008 $1.11), the
  FY2006 10-K's stock option restatement of 2002-2005 and the EITF 01-9 net sales revision (1998 on) as published (seams); no year meets the
  one-off test (FY2008's distributor termination obligations, net of recognized deferred revenue, 37.4% of its pre-tax income without
  them, kept at GAAP $1.11: no per-share figure without them is published); no release or 8-K gives a revenue, EPS or margin outlook, so the
  last full year's EPS stands (the rollover rule) and BASE is the latest quarter's net sales growth plus the net buyback (dilution); where a
  release states the quarter's operating income excluding its identified items (Q2-Q4 2007, Q4 2008), the print's operating income and
  expenses exclude them (the ACN rule), the year-ago quarter on the same definition; signals net sales growth, the promotional and other
  allowances' share of gross sales, the gross margin, the operating expense gap and the operating margin under rule T over 1997-2006 (each
  change from the latest 10-K reporting both years); case sales display only; the Q2 releases print no share count (carried); DURABLE, no
  live theme; no dividend, the $200 million repurchase program of 2008-04-25 display only; "Monster Beverage", "Monster Energy Company",
  "Monster Rehab", "Monster Hydro" and "Reign Total Body Fuel" join the anachronism list; the 8-K12B of 2015-06-18 (a possible successor
  issuer) and the 2012 name and split are left for later ranges; RICH 74, FAIR 23, CHEAP 8 of 105 dates; a five-year window moves 75 classes,
  the signals at BEAR 30, FY2008 at a derived $1.86 15, the identified items 0; any MNST or Hansen profile in `data/business_profiles.json`,
  `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input (retro/README.md, "MNST").
  From 2010 (a full-data batch, `gen_mnst_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates,
  2010-01-08 to 2013-12-31, none refused; the FY2009-FY2012 10-Ks are four more vintages (Item 6's five years, the rest carried with
  their own sources, `carried_from`); GAAP every year (FY09 $2.21, FY10 $2.28, then on the post-split basis FY11 $1.53, FY12 $1.86),
  each 10-K's listed termination costs and recognized deferred revenue a net 1.9-2.9% of pre-tax income; Monster Beverage Corporation
  from the 8-K of 2012-01-06 (`company_names`) and Nasdaq: MNST from 2012-01-09 (`listings`, the SPGI, NEE and META encoding, new in
  `build_mnst.py`); the two-for-one split is the third `splits` record, effective on Yahoo's date, 2012-02-16 (x12 from it; on_basis now
  restates the quarterly prints too); every release after the close (dated the next trading day; a Thursday print counts from its
  Friday); still no guide in any filing (the investor meeting slides and the 2013 webcast notice no field, `no_guide`), so the last full
  year's EPS stands and BASE is the latest quarter's net sales growth plus the net buyback; Q4 2009 against the year-ago quarter excluding
  the termination obligations as its release states it (no class either way), the 2013 quarters as reported with their listed currency,
  termination and legal items (no figure without them); five repurchase authorizations display only; DURABLE, CLOUD (live 2012-10-30) out
  of scope as no 10-K contains the word cloud (`cloud_note`, text only); no anachronism added; RICH 137, FAIR 65, CHEAP 7 of 209 dates; a
  five-year window moves 124 classes, the signals at XBULL 78 and at BEAR 72, FY2008 at a derived $1.86 28; built in a new session
  without opening the 2008-2009 outcomes or findings (retro/README.md, "MNST 2010-2013"). From 2014 (a full-data batch, `gen_mnst_1417.py`
  appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused; the
  FY2013-FY2016 10-Ks are four more vintages (the 10-K/As of 2015-04-06 and 2017-04-13 change no figure); GAAP every year (FY13 $1.95,
  FY14 $2.77, FY15 $2.84, FY16 $1.19 after the split; the one-off test on Item 6's footnotes plus each Q4 release's other listed items,
  the Coca-Cola transaction's expenses and $161.5 million gain among them, at most 4.0% net); the 8-K12B of 2015-06-18 makes the holding
  company of the Coca-Cola transaction (formerly New Laser Corporation) the successor issuer under Rule 12g-3(a), with the same name,
  symbol, CIK and file number and one new share for each old share, so the series carries on unchanged (`successor_issuers`, new in
  `build_mnst.py`, text only); the three-for-one split is the fourth `splits` record, effective on Yahoo's date, 2016-11-10 (x4 from it);
  the Coca-Cola transaction (2015-06-12) and American Fruits & Flavors (2016-04-01) in the figures as published, pending deals text, the
  gain on sale inside operating income where the statement puts it (`op_gain_k`); still no guide in any filing, so the last full year's
  EPS stands and BASE is the latest quarter's net sales growth plus the net buyback; the identified items excluded only where a release
  states the operating income without them (Q1, Q2, Q4 2015, Q1, Q2 2016), net sales as reported; gross sales leave the statements from
  Q1 2015 and Item 6 from the FY2015 10-K, so the promotional share reads the adjusted statement's allowances, else the release's stated
  gross sales, else (Q2, Q3 2017, "$1.04 billion") the same-evening 10-Q (`extra_sources`); the Q1 2016 release came before the open
  (dated its own day); ECOMMERCE, STREAMING and ENERGY_TRANSITION read as out of scope on each 10-K's words (`theme_notes`, text only),
  DURABLE; five repurchase authorizations display only; no anachronism added; RICH 194, FAIR 14 of 208 dates (RICH on every date from
  2014-08-08); a five-year window moves 23 classes, the signals at XBULL 20 and at BEAR 14, FY2008 at a derived $1.86 13, the batch's own
  readings 0; verbatim 432/432, controls 44 of 45 (1 inert), firewall 0 changes at 39 cutoffs; built in a new session without opening the
  2008-2013 outcomes or findings (retro/README.md, "MNST 2014-2017"). From 2018 (a full-data batch, `gen_mnst_1821.py`
  appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo
  factor; the FY2017-FY2020 10-Ks are four more vintages (no year restated; ASC 606 from 2018 without restating 2017, as published, each
  2018 release's table without the adoption kept for display); GAAP EPS (FY17 $1.42 with the Tax Act's $41.9 million, FY18 $1.76, FY19
  $2.03), except FY2020 at the company's $2.37 excluding the Non-Recurring Tax Benefit and the Product Returns (the Q4 2020 release, the
  first MNST filing that prints a year excluding one-offs; GAAP $2.64; the ACN rule, in every vintage that holds the year; 24 classes, the
  batch's EPS call); no year near the one-off tests; still no guide in any filing (the 8-K of 2018-01-16's "mid-twenties" tax rate words
  no field), so the last full year's EPS stands and BASE is the latest quarter's net sales growth plus the net buyback (Q2 2020 -0.9% to
  Q2 2021 +33.6%); Q4 2020's operating income excluding the Product Returns ($429.6 million, the release's words), operating expenses as
  reported; gross sales on a print's date as the release states them (to $0.1 million, rounded to $0.01 billion, or none from Q4 2020: the
  promotional signal n/r through `mnst2_engine.py.tmpl`, the None-tolerant copy, on 4 dates), or the 10-Q where it is public that day,
  replaced by the 10-Q's or 10-K's exact figures from its own date (`gross_later`, new in `build_mnst.py`; a Q4 the 10-K's year less the
  nine months; the 2021 10-Qs' "gross billings" leave out deferred revenue, so the signal stays net sales plus the allowances; 0-3
  classes); five repurchase authorizations display only, no dividend; DURABLE; EV and CRYPTO join the live themes, every theme read on
  each 10-K's words and out of scope, the FY2018-FY2020 10-Ks' e-commerce and the FY2019-FY2020 10-Ks' gas-chain electric-vehicle words
  read as channel risks a brand owner bears (the PG reading; the batch's theme call, untested), the cloud words an accounting standard and
  Monster's own IT providers (`theme_notes`, text only); "Caffé Monster" and "Monster MAXX" join the anachronism list; RICH 75, FAIR 93,
  CHEAP 41 of 209 dates (RICH on all 29 from the Q2 2020 print to 2021-02-19, CHEAP on the 13 from the Q2 2021 print); the signals at
  XBULL or BEAR move 127-130 classes, a five-year window 119, FY2020 at GAAP 24, FY2008 at a derived $1.86 20, ASC 606 unadopted 6;
  verbatim 456/456, controls 47 (3 inert, 0 earlier), forward references 0, self-text 0 misses, firewall 0 changes at 38 cutoffs;
  built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "MNST 2018-2021"). From 2022 (a full-data batch, `gen_mnst_2226.py` appending to the
  2008-2021 sheet, every earlier fact asserted unchanged; MNST's last range): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule),
  none refused; the 2023-03-28 and 2026-08-11 two-for-one splits are the fifth and sixth `splits` records, effective on Yahoo's dates (the
  days the 8-Ks of 2023-02-28 and 2026-07-08 name; per-share facts published before each divided by 2, prices as traded); the FY2021-FY2025
  10-Ks reserve Item 6, so three statement years per vintage, the rest carried; GAAP EPS (FY21 $2.57 and FY22 $2.23 before the 2023 split, FY25 $1.94 after it), except FY2023 and FY2024 at the company's $1.56 and $1.62 excluding only their listed one-offs (the Q4 2024 release, the first to
  print full years without them: the Alcohol Brands impairments and inventory reserves, the Hansen Litigation, the Bang transaction items;
  GAAP $1.54, $1.49; the ACN rule), FY2023 restated from that release's date (`fy_actual.restates`, new in `build_mnst.py`; 3 classes, 27
  tiers at GAAP), while FY2025 stays GAAP as the 2025 non-GAAP basis also removes the Alcohol Brands segment's results and retirement-clause
  stock-based compensation, which recur (a seam; the adjusted $2.06 moves 7 classes); the Q3 and Q4 2024 prints' operating income and
  expenses exclude their identified items (the releases' adjusted statements), the 2025-2026 prints as reported; no guide in any filing
  (the slides' GlobalData forecasts and the Q1 2025 year-to-date gross billings estimate no field), so the last full year's EPS stands and
  BASE is the latest quarter's net sales growth plus the net buyback; the Q4 2023 release read from its same-evening 8-K/A (a corrected
  gross profit); gross sales from the 10-Q or 10-K's gross billings table from its own date (`gross_later`, n/r before); CANarchy
  (2022-02-17) and the Bang assets (2023-07-31) as published, the $3.0 billion tender offer (2024) and repurchases text, no dividend;
  DURABLE; GENAI out of scope (the FY2025 10-K's AI shopping agents a channel, its AI tools Monster's own), GLP1 in scope (its scope
  names beverages) but off the watch list as no Monster filing names GLP-1 or weight-loss drugs (the PEP GLP1 rule; text only), the other
  themes as before (`theme_notes`); "The Beast Unleashed", "Reign Storm" and "Monster Tour Water" join the anachronism list; RICH 166, CHEAP
  64, FAIR 26 of 256 dates (CHEAP on 36 of 2022, RICH on all of 2023); the signals at BEAR or XBULL move 82-85 classes, a five-year window
  30; verbatim 557/557, controls 56 (3 inert, 0 earlier), firewall 0 changes at 46 cutoffs; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "MNST 2022-2026").
  SBUX (Starbucks Corporation, Nasdaq: SBUX, CIK 829224), the sixty-third ticker, sits in `staging/retrospective/SBUX` (2008-01-04 to 2026-11-27 so far),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-03): the ADBE
  machinery (`build_sbux.py`, `sbux_engine.py.tmpl`, `retro/generators/sbux/`) with Starbucks' fiscal calendar (the Sunday closest to
  September 30, each year end from the 10-Ks' own words; 53-week fiscal 1999 and 2004 as published); prices as traded (Yahoo's 2015
  split undone, x2; the 2001 and 2005 two-for-one splits are the `splits` records, each history year on its own filing's basis; no
  dividend before 2010); EPS is diluted EPS before the FIN 47 cumulative effect, each year from the latest filing that reports it (the
  FY2004 10-K/A's lease restatement for 2000-2004, 1999 as first reported, a seam), FY2008 and FY2009 at the company's figures excluding
  restructuring and other transformation charges ($0.71 and $0.80 against GAAP $0.43 and $0.52; the ACN rule, the UPS transformation
  reading; GAAP throughout moves 37 classes of 2009, the batch's largest call), no other year near the one-off tests (fiscal 2000's
  Internet-related losses the near case, kept at GAAP); current-FY EPS is the latest fiscal-year EPS range's midpoint after the last
  withdrawal of the field (FY2008 $1.02-1.05, words in January, withdrawn by the preliminary 8-K of 2008-04-24 so FY07's $0.87 stands;
  FY2009 the Q4 FY08 release's comparable store sales scenarios read as a conditional range, $0.71-0.90, withdrawn by the Q1 FY09 release
  so FY08's $0.71 stands, then $0.74-0.75 from Q3 FY09; FY2010 15-20% growth on the stated $0.80); BASE is the fiscal-year revenue growth
  guide (17-18%, 13-14%, ~11%; FY2009 'relatively flat' from the FY2008 10-K, then withdrawn), the 8-K of 2008-04-24's estimate for the
  quarter just ended (the TMO rule) and else the latest quarter's growth; no guided margin step (words, segment components, bounds);
  signals the four growth rates the FY2007 10-K's risk factors name (comparable store sales, n/r where the release gives only "a
  mid-single-digit decline in U.S. comparable store sales"; net revenues; EPS; net new stores) and the operating margin, at the
  company's figures where a release reconciles both quarters, rule T over fiscal 1998-2007; DURABLE (no 10-K says cyclical), no live
  theme; Pike Place Roast, Starbucks Gold Card, Starbucks VIA, My Starbucks Rewards, Reserve Roastery and Mobile Order & Pay join the
  anachronism list; CHEAP and BUY on all 105 dates, robustness 8 of 8, the stock's own 1998-2007 multiples (median 40-43x) far above its
  9.7-27.9x; no other tested call (a five-year window and the signals at BEAR or XBULL included) moves a class; any SBUX profile in
  `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input; the PM, MNST, PG,
  BMW and DOW batches are separate (retro/README.md, "SBUX"). From 2010 (a full-data batch, `gen_sbux_1013.py` appending to the 2008-2009
  sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the FY2010-FY2013
  10-Ks are four more vintages (the earlier years carried); FY2010 $1.28, FY2011 $1.52 and FY2013 $2.26 are the company's figures
  excluding listed one-offs (the restructuring charges; the non-routine gains; the $2,784.1 million Kraft arbitration charge, from the 8-K
  of 2013-11-12, GAAP $0.01 failing the AAPL FY2002 test; the ACN rule, as for 2008-2009), FY2012 GAAP $1.79, and the quarters on that
  basis where a release reconciles both columns; fiscal 2010's 53 weeks as published (the '52-week basis' figures unused); the Kraft
  8-K's restatement is text from its date (`later_notes`, `fy_actual_later`, new in `build_sbux.py`), its figures excluding the charge
  equalling the release's; the fiscal-year EPS ranges' midpoints (FY2010's non-GAAP excluding restructuring); revenue in words to the
  Q2 FY11 release (BASE the latest quarter), then '~10%' and 10-13% ('low teens' and '10% or greater' words and a bound), the Q3 FY12
  release's Q4 FY12 10-12% the first next-quarter guide; new: the consolidated operating margin targets are method r2's guided step
  (`op_margin_guide_pct`, FY2010's non-GAAP 11-12% then 12-13%; `op_margin_step_bp`, +50-100bp, ~+100bp and +150-200bp over the last
  full year from FY2011) and the dividend from the filing that first states each rate (`dividends`, the TMO encoding: $0.10 from the
  8-K of 2010-03-24, $0.13, $0.17, $0.21, $0.26); Teavana in the figures from its 2012-12-31 close; DURABLE; CLOUD (live 2012-10-30)
  out of scope, no FY2010-FY2013 10-K containing the word cloud (text only); Verismo, Starbucks Refreshers and Blonde Roast join the
  anachronism list; CHEAP 198, FAIR 11 (July-October 2013) of 209 dates, BUY 195; a five-year window moves 125 classes, the signals at
  BEAR 69, GAAP throughout 9, no reading of the 2010-2013 filings more; a first-draft forward reference (2011's gains named in the FY2010
  vintage note) was caught by `forward_refs.py` and fixed before any outcome; built in a new session without opening the 2008-2009
  outcomes or findings (retro/README.md, "SBUX 2010-2013").
  From 2014 (a full-data batch, `gen_sbux_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 210 dates,
  2014-01-03 to 2017-12-29, none refused; the FY2014-FY2017 10-Ks are four more vintages (the FY2014 10-K's foodservice fee
  reclassification of fiscal 2012-2013 revenues as published); FY2014 at the company's $2.66 excluding the litigation credit and the Q4
  transactions (the ACN rule, as decided in 2008), GAAP from FY2015 (FY15 $1.82 with the $0.26 Japan gain, FY16 $1.90, FY17 $1.97), as
  the releases' non-GAAP measures then also remove the recurring amortization of the Starbucks Japan intangibles (the AVGO, PFE, V and SYK
  rule; the batch's largest EPS call, 25 classes), no year near the one-off tests; the two-for-one split effective 2015-04-09 (Yahoo's
  date) is the third `splits` record, on_basis now restating prints, Q4 years, guides and dividend rates, and the 8-K of 2015-03-19's
  split-adjusted FY2015 range read x2 before the split (`split_basis`, new); the fiscal-year EPS ranges from the releases, the 10-Ks'
  'View Ahead' and, new, the 10-Qs' outlook sentences, GAAP from FY2015 (FY2017's $2.06-2.10 and $1.96-1.97 come from the 10-Qs, as the
  releases from Q2 FY17 contain no targets: `outlook_elsewhere`, no field, no withdrawal); FY2018 none (a bound), so FY17's $1.97 stands;
  revenue guides as before ('10% or greater', '10%+', 'in excess of' bounds; the 52-week figures for fiscal 2016 and 2017; the FY2015
  range with the then pending Japan deal as published); fiscal 2014's margin steps and fiscal 2015's 'flat' (0bp) the guided step;
  dividends $0.32 (then $0.16 after the split), $0.20, $0.25, $0.30; Starbucks Japan in the figures from Q1 FY15, fiscal 2016 a 53-week
  year, East China and Tazo text; DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's words and out of scope
  (`theme_reads`; the FY2015 10-K's one e-commerce word is Starbucks' own online sales); the releases' "per share now" whitelists BMW's
  SHARE NOW term in 40 models (`LINT_ALLOW`); Teavana Oprah Chai, Starbucks College Achievement Plan, Green Apron Delivery, Princi, Siren
  Retail, Nitro Cold Brew and Upstanders join the anachronism list; CHEAP 68, FAIR 22, RICH 120 of 210 dates (CHEAP to 2015-03, RICH from
  2015-06 but for late 2016); the signals at XBULL move 132 classes, at BEAR 74, a five-year window 72; verbatim 383/383, controls 69/69,
  firewall 0 changes at 32 cutoffs; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "SBUX 2014-2017"). From 2018 (a full-data batch, `gen_sbux_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted
  unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2018-FY2021 10-Ks are four more vintages (the
  FY2021 10-K reserves Item 6: its three statement years, the rest carried; no year restated); GAAP every year (FY18 $3.24, FY19 $2.92,
  FY20 $0.79, FY21 $3.54), as the releases' non-GAAP EPS still removes the recurring amortization of the East China and Japan intangibles;
  FY2018 kept with its East China, Tazo and Taiwan gains (its listed items 44.0% of the year without them, under the mirror test's half:
  the batch's closest EPS call, 14 classes at a derived $2.25); the releases print targets again from Q1 FY18: the GAAP EPS ranges'
  midpoints (FY2018's with the East China gain, FY2021's with the 53rd week's $0.10), the 8-K of 2018-08-28's $0.02-0.03 effect words; the
  8-K of 2020-04-08 withdraws the fiscal 2020 guidance (`withdrawn`), so FY19's $2.92 stands on 9 dates, then the 8-K of 2020-06-10's
  projected fiscal-year column ($0.33-0.73) and the Q3 FY20 range; the Q3 FY20 release's Q4 revenue decline of 10% to 15% is BASE (the
  next-quarter rule); fiscal 2018-2020 revenue growth ranges, then fiscal 2021's dollar ranges read as growth on fiscal 2020's $23,518.0M
  (`rev_guide_usd_b`, new in `build_sbux.py`; 53 weeks against 52, as published) and its GAAP operating margin ranges as a guided level
  (14-15% to ~17%; the batch's largest own call, 52 classes); fiscal 2022's targets on the call only (FY21's $3.54 stands; BASE Q4 FY21's
  14-week +31.3%, as published); consolidated comparable store sales from the highlights' sentence from Q1 FY19; East China (closed
  2017-12-31), the Nestlé Global Coffee Alliance (closed 2018-08-26) and the retail and South Korea sales as published; dividends $0.36,
  $0.41, $0.45, $0.49 from the filing that first states each; DURABLE; CLOUD (each 10-K's one word, Starbucks' own IT systems), ECOMMERCE,
  STREAMING, ENERGY_TRANSITION, EV and CRYPTO read on each 10-K's words and out of scope (`theme_reads`, text only); Global Coffee Alliance,
  Growth at Scale, Starbucks Pickup and Trade Area Transformation join the anachronism list; RICH 98, CHEAP 74, FAIR 37 of 209 dates; the
  signals at XBULL move 86 classes, at BEAR 61; verbatim 435/435, controls 63/63 (0 earlier changes), firewall 0 changes at 35 cutoffs;
  built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "SBUX 2018-2021"). From 2022 (a full-data
  batch, `gen_sbux_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged; SBUX's last range): 256 dates,
  2022-01-07 to 2026-11-27 (the last-date rule), none refused, no Yahoo factor; the FY2022-FY2026 10-Ks reserve Item 6, so three statement
  years per vintage, the rest carried (no restatement); fiscal 2022 at GAAP $2.83 (its non-GAAP measure still removes the East China
  amortization), and from fiscal 2023, the amortization ended and every reconciling line a listed one-off (asserted quarter by quarter), the
  company's non-GAAP figures, the ACN rule decided in 2008 applying again (FY23 $3.54, FY24 $3.31, FY25 $2.13, FY26 $2.72 against GAAP
  $3.58, $3.31, $1.63, $2.21; the prints from Q1 FY23 and the EPS guides likewise; the batch's deciding call, GAAP throughout moving 13
  classes); the fiscal 2022-2024 targets were given on calls only (`outlook_elsewhere`), the Q3 FY22 release's and the 8-K of 2024-10-22's
  suspensions read by the existing `withdrawn` rule, that preliminary 8-K's Q4 FY24 revenue and fiscal 2024 EPS guides of the quarter and
  year just ended (the TMO and UPS rules), so the last full year's EPS stands to the Q1 FY26 release's non-GAAP $2.15-2.40 (then $2.25-2.45,
  $2.55-2.65), fiscal 2026 revenue 'roughly flat' (0%), and fiscal 2027's non-GAAP $3.15-3.25 (GAAP $3.07-3.17 shown), revenue down about
  1% and a non-GAAP operating margin of 13.5% to 14.0% (a guided level); comparable sales to a tenth from Q2 FY26 (a builder check
  widened); the Boyu Capital China joint venture (closed 2026-04-02) and three restructurings in the figures as published; dividends $0.53
  to $0.63 a quarter from the filing that first states each; DURABLE; GENAI out of scope (the 10-Ks' AI words are Starbucks' own tools and
  risks), GLP1 on the watch list, company-acknowledged, from the FY2024 10-K's "use of weight-loss drugs" (the PEP GLP1 rule,
  `glp1_acknowledged`, text only), the other themes out of scope on each 10-K's words; Reinvention Plan, Oleato, Triple Shot Reinvention,
  Back to Starbucks, Green Apron Service and Boyu Capital join the anachronism list; RICH 203, FAIR 34, CHEAP 19 of 256 dates; a
  five-year window moves 70 classes, the signals at XBULL 50 and at BEAR 37; verbatim 658/658, controls 47 (1 inert, 0 earlier changes),
  firewall 0 changes at 35 cutoffs; a first-draft text leak (the fiscal 2023-2026 basis words in the FY2022 vintage's note) was caught by `forward_refs.py`
  and fixed before any outcome; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md,
  "SBUX 2022-2026").
  BMW (Bayerische Motoren Werke Aktiengesellschaft, Xetra: BMW, Yahoo BMW.DE), the sixty-fourth ticker, sits in `staging/retrospective/BMW` (2016-03-18 to 2026-11-27; 2008-2017 requested, then 2018-2021 and 2022-2026),
  the first ticker without SEC filings: its facts come only from the reports BMW Group's Company Reports page lists, downloaded with a
  headless browser, converted with `retro/tools/pdf2text.py` (new) and checked word for word (153/153); each report is dated by BMW's
  own financial calendar and counted from the next Xetra trading day (no report states its time). The page lists nothing before 2015
  and the BMW Group Archive and PressClub cannot be reached here (the 2008-2009 session's BLOCKED.md, folded into the README section),
  so the earliest report with a full year of EPS is the Annual Report 2015 (released 2016-03-16), and the gate refuses all 428 weekly
  dates of 2008-01-04 to 2016-03-11 for data reachability, not method (`GATE.md`); 94 are built. EPS is IFRS EPS of common stock from
  each annual report's in-figures table (2011 €7.45 to 2016 €10.45; 2012 at €7.75, the stock table's €7.77 moves 1 class), no one-off
  listed, so the history and the P/E window start with 2011 and BEAR is the 0% cap (no reachable 2008-2010 EPS: the series' largest
  limit); a Q4 is the annual report's year less the Q3 report's nine months; the outlooks are words except the Automotive EBIT margin
  'between 8 and 10' %, whose midpoint is the guided step (the HON segment-margin rule; no step moves 5 classes, its ends 27-28), so
  the last full year's EPS stands and BASE is the latest quarter's Group revenue growth plus the net share change; signals automobile
  deliveries, Financial Services profit before tax, revenue, the Automotive EBIT margin and the Group pre-tax margin, rule T over the
  Annual Report 2015 (2006-2015 and 2011-2015); weekly dates on Xetra's days, beta vs the S&P 500; DURABLE (no report calls the business
  cyclical), no live theme names a carmaker; the dividend is the annual report's proposal; outcomes stay vs SPY (a euro stock against a
  dollar benchmark: a question for the owner, recorded, the shared method unchanged); `retro/tools/docs_corpus.py` (new) lets
  `selftext.py` read the reports; iX3, BMW i4, BMW iX, YOUR NOW and SHARE NOW join the anachronism list; CHEAP 66, RICH 25, FAIR 3 of 94
  dates; the signals at BEAR move 65 classes; the live `bmw_signal_model.py`, the other European models and any BMW profile are 2026
  analyses, never inputs (retro/README.md, "BMW"). From 2018 (209 dates, 2018-01-05 to 2021-12-30, none refused): the Annual Reports
  2017-2019, the BMW Group Report 2020 and the twelve quarterly reports of 2018-2021, all listed on the Company Reports page, appended to
  the fact sheet (every earlier fact asserted unchanged; verbatim 500/500), each dated by the latest calendar public before it (from 2019
  the annual report's: the quarterly statements carry none), the calendar's own label in the "next print" line; new label-tolerant
  readers for the 2018-2021 layouts; IFRS EPS of common stock throughout (2017 €13.12, then €13.07 restated for IFRS 15, 2018 €10.82,
  then €10.60, 2019 €7.47, 2020 €5.73; the US tax benefit, DriveNow and the €1.4 billion antitrust provision far from the one-off tests),
  so BEAR leaves the 0% cap for 2018's -17.2% (2019-03-21) and 2019's -29.5% (2020-03-19); the guided margin step from the outlook
  table's '2017 adjusted' base (9.2%) in 2018, no step after the Q3 2018 bound 'at least 7' (the MMM rule), the 2021 revised columns
  (7-9%, 9.5-10.5%) as the latest field; the frozen step formula gives BASE about -250%/yr on 2020's 0-3% guide and +65-78%/yr in 2021,
  recorded, not changed (no step moves 53 classes); EV in scope for a carmaker, on the watch list from the BMW Group Report 2020's
  "supply and demand distortions in the transition from conventionally powered vehicles to alternative drivetrain concepts"
  (company-acknowledged, the F encoding, text only), the 2018-2019 reports' conventional-drivetrain regulation words quoted before;
  CRYPTO out of scope; ad hoc announcements are not on the page and unread; YOUR NOW and SHARE NOW re-dated to 2019-05-07; CHEAP 97,
  FAIR 50, RICH 62; the signals at BEAR move 102 classes, no margin step 53, FY2019 without the provision 47; built in a new session
  without opening the 2016-2017 outcomes or findings (retro/README.md, "BMW 2018-2021"). From 2022 (256 dates, 2022-01-07 to 2026-11-27,
  the last-date rule, none refused; BMW's last range): the BMW Group Reports 2021-2025 and the fifteen quarterly reports of Q1 2022 to
  Q3 2026, all listed on the Company Reports page, appended to the fact sheet (every earlier fact asserted unchanged; verbatim 937/937),
  read by new column-aligned readers (`fig3`, `annual3`, `ten_year3`, `phrase`); each dated by the latest annual report's calendar, the
  Report 2024 by the Report 2023's 20 March 2025 though its own calendar says 14 March (the conservative date) and the Report 2025 by its
  own calendar (no earlier one lists it); IFRS EPS of common stock (FY21 €18.77 to FY25 €11.89), FY2022 (€27.31) excluded as distorted
  by the mirror of the AAPL FY2002 test (the tax-neutral €7,649 million BMW Brilliance remeasurement gain against €10,933 million of
  profit without it; no EPS without it published), as the latest year and then a gap, its days out of the window (`eps_excluded`, new;
  23 classes if kept), BMW Brilliance in the figures as published from 2022-02-11; shares issued less those bought back (the 2022-2025
  buybacks); the Automotive EBIT margin ranges read from their own sentences (prose from the Report 2023: 7-9%, 8-10% then 9.0-10.5%,
  8-10% then 6-7%, 5-7% then 5-6%, 4-6% then 1-3%), Q3 2026's "-0.5% to 0.5%" read as no guide as its midpoint is zero (the LLY 2008
  rule; no class), the frozen step's extremes (-66%/yr, -173%/yr) recorded, no step moving 36 classes; DURABLE (no report says
  cyclical); EV stays company-acknowledged on every report's "transition from conventionally powered vehicles" sentence, GENAI (BMW's own
  tool), GLP1 and CRYPTO out of scope (text only); NEUE KLASSE, BMW i5, iX2 and Panoramic iDrive join the anachronism list; CHEAP 163,
  RICH 73, FAIR 20; the signals at BEAR move 51 classes; built in a new session without opening the 2016-2021 outcomes or findings
  (retro/README.md, "BMW 2022-2026").
  AWK (American Water Works Company, Inc., NYSE: AWK, CIK 1410636), the sixty-eighth ticker, sits in `staging/retrospective/AWK` (2009-02-27 to 2026-11-27; 2008-01-04 to 2009-02-20 refused),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-04): the DOW gate-and-model machinery
  (`build_awk.py`, `awk_engine.py.tmpl`, `retro/generators/awk/`); RWE Aqua Holdings GmbH's initial public offering was priced on
  2008-04-22 (the company sold no shares) and the stock first traded on 2008-04-23, the first day of Yahoo's AWK series, so the 16 weekly
  dates before have no close; RWE AG's history and prices are never substituted. The IPO prospectus's per-share history counts as American
  Water's own (2003-2007 on the 160.0 million shares the 2007 split created: $0.26, $0.37, $(1.72), $(0.97), $(2.14)), but 2005-2007 are
  losses with the goodwill impairment charges in and the prospectus states their effect only in dollars (nothing derived), so 2006 takes
  the years before it and 2007 is excluded: no year remains, and the 44 dates of 2008-04-25 to 2009-02-20 are refused
  (`staging/retrospective/AWK/GATE.md`). EPS is diluted EPS from continuing operations at the company's figure excluding the goodwill
  impairment charge where a filing prints it per share (the ACN rule: the releases call it "nonrecurring, noncash"; a goodwill impairment
  alone a listed one-off as in NEM, INTC and SYK, the NEM, LYB and DOW recurring-measure precedents not followed as their measures also
  removed operating items), so the Q4 2008 release (2009-02-25 after the close) gives FY2007 $0.99 and FY2008 $1.10 (GAAP $(2.14),
  $(3.52)) and the first built date is 2009-02-27; read as recurring, GAAP would build no date (the batch's deciding call). No filing
  guides revenue, EPS or a margin, so FY08's $1.10 stands for FY2009E and BASE is the latest quarter's operating revenue growth plus the
  net buyback (none); signals operating revenue growth, the O&M and interest gaps against revenue growth and the operating and pre-tax
  margins excluding the impairment charge, rule T over the prospectus's 2004-2007 changes; dividends $0.20 a quarter from the Q2 2008 10-Q
  (the prospectus's intention unused), $0.21 from the Q2 2009 release; DURABLE (no filing says cyclical), OFFSHORE out of scope; Keystone
  Clearwater and Pivotal Home Solutions join the anachronism list; CHEAP 28, RICH 17 of 45 dates (CHEAP to 2009-07-31, RICH from
  2009-11-10, the price against an 18x window median on FY08's $1.10); the signals at BEAR move 24 classes, at XBULL 17; verbatim
  138/138, controls 14/14, forward references 0, self-text 0 misses, firewall 0 changes at 10 cutoffs; any AWK profile in
  `data/business_profiles.json`, `scripts/quality_classify.py`, `reports/*.json` and the root's live models is a 2026 analysis, never an
  input; the VMC, ETR and EIX batches are separate (retro/README.md, "AWK"). From 2010 (a full-data batch, `gen_awk_1013.py` appending
  to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the
  FY2009-FY2012 10-Ks are four more vintages, their abbreviated Item 6 (five years of revenue, impairment, operating income and
  continuing EPS) completed by each statement of operations' three years, diluted shares carried from the latest earlier vintage
  (`shares_from`); from the FY2011 10-K the years are on continuing operations without the Arizona, New Mexico, Texas, Ohio and Applied
  Water Management businesses, as published; EPS as decided in 2008: FY2009 the Q4 2009 release's $1.25 excluding the goodwill impairment
  charge (GAAP $(1.39)), FY10 $1.53 (then $1.46 continuing), FY11 $1.73, FY12 $2.11 GAAP, the company's 2007-2009 figures kept as first
  printed beside the restated years (a seam; 3 classes), the 2013 slide's adjusted figures (they also remove weather) unused; new: the
  EPS guides, from the company's first (the Q4 2009 release) on, the current year's EPS being the latest numeric range's midpoint
  (`eps_guide`, the CRM, LLY and HON rule; words keep the range): FY2010 $1.30-1.40 to $1.42-1.52 and the 8-K of 2011-02-15's preliminary
  $1.53 (a point, the UPS and WM rule), FY2011 $1.65-1.75 and $1.75-1.82 as published on net income per share without the cessation of
  depreciation, FY2012 $1.90-2.00 "ongoing" and $2.12-2.22 continuing, FY2013 $2.15-2.25 and the adjusted $2.17-2.22 without the
  tender offer charge (GAAP $2.03-2.08 beside it; the ACN, PG and AXP rule); no revenue or margin guide in numbers, so BASE is the
  latest quarter's revenue growth plus the net share change; the Thursday-evening Q2 2012 release dates its own Friday (the AVGO rule,
  now in `build_awk.py`); dividends $0.22 to $0.28 a quarter, the $0.23 from the 8-K slides of 2011-07-18; DURABLE; CLOUD (live
  2012-10-30) out of scope with OFFSHORE, no 10-K naming offshore, outsourcing or cloud (asserted); no anachronism added; CHEAP 119, RICH
  82, FAIR 8 of 209 dates; no EPS guide read moves 109 classes, the signals at BEAR 127, the FY2011 guides unused 29; built in a new
  session without opening the 2008-2009 outcomes or findings (retro/README.md, "AWK 2010-2013"). From 2014 (a full-data batch,
  `gen_awk_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 209 dates, 2014-01-03 to 2017-12-29, none
  refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more vintages (Terratec discontinued from the FY2014 10-K, millions from the
  FY2015 10-K, as published), each carrying the years back to 2008 that Item 6 no longer prints from the latest earlier vintage
  (`carried_from`), and a Q4 print now extends the history only with a year after the vintage's latest (a builder fix: an old Q4
  release's year had re-entered with stale figures in a first draft; the 254 earlier models rebuild byte for byte); EPS at the company's
  figure excluding only listed one-offs as decided in 2008 (FY13 $2.20, then $2.21, without the debt tender offer charge; FY14 $2.43
  without the Freedom Industries chemical spill costs; FY15 $2.64 GAAP; FY16 $2.84 without the Freedom Industries settlement; each
  under half its year, `excluding`); the EPS guides' midpoints as before, the adjusted ranges where a filing gives both (2016 $2.81-2.86
  beside GAAP $2.59-2.64, 2017 $3.00-3.06 beside $3.05-3.11); no revenue or margin guide, so BASE is the latest quarter's revenue growth
  plus the net share change; the prints' margins and O&M as published (the settlement in Q3 2016, the insurance benefit in Q3 2017);
  dividends $0.31 to $0.415 from the Q1 releases; DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION join OFFSHORE and CLOUD, each read
  on the vintage's own words (`theme_reads`, new), all out of scope (Keystone's water services for gas producers a service provider's,
  the BKR and TRGP reading; the cloud words an accounting standard); RICH 206, FAIR 2, CHEAP 1 of 209 dates (19-30x the guide against a
  window median of 17-18x); the signals at XBULL move 68 classes, GAAP EPS throughout 15 (all FY2013's), the prints without their
  one-offs 8; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "AWK 2014-2017"). From 2018
  (a full-data batch, `gen_awk_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05
  to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages (Item 6's five years with the statements'
  three, ASU 2017-07 from the FY2018 10-K as published), and new for AWK, the history holds the ten fiscal years to the latest one (each
  vintage carries exactly ten, the builder cuts to ten; 2008 leaves with the FY2018 10-K; the 463 earlier models byte for byte); EPS at
  the company's figure excluding only listed one-offs as decided in 2008 (FY17 $3.03 without the TCJA re-measurement, the Freedom
  Industries insurance benefit and the parent's debt charge; FY18 $3.30 without the Keystone impairment, the Contract Services Group
  gain, the Freedom recoveries and a TCJA true-up; FY19 $3.61 without the loss on the sale of Keystone; GAAP $2.38, $3.15, $3.43; FY20
  GAAP $3.91, no adjusted figure printed); the EPS guides' midpoints, the adjusted range where every excluded item is a listed one-off
  (2017-2019, beside the GAAP ones), the Q1 2020 release's GAAP $3.85-3.95 over its adjusted $3.79-3.89, which adds back the recurring
  depreciation not recorded on the New York assets held for sale (decided here), FY2021 $4.18-4.28 without the then pending Homeowner
  Services Group sale (the pending-deal rule); no revenue or margin guide, so BASE is the latest quarter's revenue growth plus the net
  share change; the Q3 2018 statement's Keystone impairment line is the frozen definition's impairment charge (added back), every other
  listed item in the prints as published; dividends $0.455 to $0.6025 a quarter from the Q1 releases; DURABLE; EV and CRYPTO join the
  live themes, all seven read on each 10-K's words and out of scope (its only "crypto" is cryptosporidium; `theme_reads`, text only);
  Pivotal and the Keystone sale as published, the New York sale pending; no anachronism added; RICH on all 209 dates (24-45x the guide
  against a ten-year median of 18-25x), and no tested call moves more than 1 class (the signals at XBULL); a first-draft leak (later
  years' company figures in the FY2017 vintage's note) was caught by `selftext.py` and the emission goals' target year by `retro_tool run`,
  both fixed before any outcome; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "AWK
  2018-2021"). From 2022 (a full-data batch, `gen_awk_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged;
  AWK's last range): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks
  print no Item 6 table, so each vintage takes its statements' three years and carries the rest (the MD&A's five-year selected data
  asserted equal), the ten fiscal years to the latest one; from Q4 2021 the statements split "Interest, net" into interest expense and
  interest income, summed back (the HOS seller note's interest in as published); EPS at the company's figure excluding only listed
  one-offs as decided in 2008: FY21 $4.25 before the gain on the Homeowner Services Group sale (GAAP $6.95; the gain over half the year,
  the batch's largest call: GAAP moves 87 classes), FY22 $4.51, FY23 $4.90, FY24 $5.39 GAAP (the weather-normalized figures and those
  excluding the amended HOS note's incremental interest remove recurring items), FY25 $5.74 without the pending Essential Utilities
  merger's transaction costs (GAAP $5.69); the EPS ranges' midpoints, "weather-normalized" read as the normal-weather assumption, the
  2024-2025 ranges with the note's interest (GAAP basis), FY2026's Q3 2025 range ($6.02-6.12, merger costs out) kept, the later adjusted
  2026 ranges, which also leave out the note's interest to its 2026-02-13 repayment, no field (`eps_adjusted_only`, new in
  `build_awk.py`; 0 classes either way); no revenue or margin guide, so BASE is the latest quarter's revenue growth plus the net share
  change; the HOS gain stays in the Q4 2021-Q4 2022 prints' pre-tax margins as published; dividends $0.655 to $0.895 a quarter from the
  Q1 releases; DURABLE; GENAI and GLP1 join the live themes, all nine read on each 10-K's words and out of scope (the FY2021 10-K's one
  "artificial intelligence" a technology American Water adopts, the FY2024-FY2025 cloud words its own systems; `theme_reads`, text only);
  the Essential Utilities merger (agreed 2025-10-27) pending through the range, text only; "Nexus Water Group" joins the anachronism list;
  CHEAP 176, RICH 65, FAIR 15 of 256 dates (RICH through 2022 at 29-41x the guide, CHEAP on every date from 2023-07-28 at 20-28x against
  a ten-year median of 27-28x); the signals at BEAR move 86 classes, no EPS guide 23; verbatim 372/372, controls 58/58, leak scan 0,
  forward references 0, self-text 0 misses, 13 false calendar-year warnings (5.2039); built in a new session without opening the
  2008-2021 outcomes or findings (retro/README.md, "AWK 2022-2026").
  ETR (Entergy Corporation, NYSE: ETR, CIK 65984), the sixty-seventh ticker, sits in `staging/retrospective/ETR` (2008-01-04 to 2026-11-27),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-04): the NEE machinery (`build_etr.py`,
  `etr_engine.py.tmpl`, `retro/generators/etr/`) with EPS guides that carry a field, an excluded first year and the ten-year roll at a Q4
  print; an electric utility holding company with a merchant nuclear business (Non-Utility Nuclear, Entergy Nuclear in the releases); prices
  as traded (Yahoo's 2024-12-13 two-for-one split undone, x2; the builder refuses a split or distribution on or before a date). EPS is the
  company's operational EPS (as-reported less its 'special items') where every special item of the year is a one-off (the ACN rule: 1999
  $2.17, 2000 $3.12, 2001 $3.23, 2002 $3.81, 2003 $4.25, 2005 $4.40, 2007 $5.76, 2008 $6.51, each from the latest Q4 release that prints it),
  GAAP where the operational figure also removes a business's own recurring results (2004 $3.93: Entergy-Koch Trading's and Gulf South's
  earnings; 2006 $5.36: Entergy New Orleans's results in bankruptcy; the WM and PEP 2008 core rules), 1998 GAAP $3.00 (no operational figure
  printed; its sale gains under the mirror test); FY1997 ($1.03) is excluded by the AAPL FY2002 test on earnings applicable to common stock
  (the UK windfall profits tax, the Gulf States reserve and the other listed items, $257.4 million net, against $247.7 million), the first
  year, so the history and the P/E window start with FY1998 (4 dates); current-FY EPS is the latest EPS range's midpoint on a usable basis:
  FY2007 $5.40-5.70 and FY2008 $6.50-6.90 as published (both bases, the announced spin-off expenses left out), FY2009 the as-reported
  $6.56-7.16 (it keeps the spin-off dis-synergies, operating expenses every quarter; the operational range also removes them), then the
  preliminary 8-K of 2009-07-20's $6.00-6.60 with $0.06 of year-to-date spin-off expenses in (no figure without only them published); no
  revenue or margin guide in numbers, so BASE is the latest quarter's operating revenue growth plus the buyback; the quarterly EPS signal
  operational where both quarters' special items are one-offs, as reported otherwise; signals the Utility's retail GWh, Entergy Nuclear's
  average realized price per MWh (the releases' own "most significant" drivers), revenue, EPS and the operating margin under rule T over
  1997-2006 (the price on 2003-2006, the years the 10-Ks print); dividend $0.75 a quarter from the Q2 2007 release's 8-K; the pending
  non-utility nuclear spin-off text only; DURABLE (no 10-K says cyclical), no live theme (the RGGI words stay in the "why"); "Enexus",
  "EquaGen" and "Entergy Wholesale Commodities" join the anachronism list; CHEAP 67, RICH 33, FAIR 5 of 105 dates (RICH and AVOID on all 30
  to 2008-07-25, on FY07E's and FY08E's guidance midpoints at 15-22x against a 12.9-13.4x median; CHEAP on every date from 2008-09-19 to
  2009-12-04); the signals at BEAR move 42 classes, a five-year window 18, no EPS guide 13, GAAP throughout 7, the dis-synergies reading 4,
  FY1997 kept 0; any ETR profile in `data/business_profiles.json`, `scripts/quality_classify.py`, `reports/*.json` and the root's live models
  is a 2026 analysis, never an input; the VMC, AWK and EIX batches are separate (retro/README.md, "ETR"). From 2010 (a full-data batch,
  `gen_etr_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused, no Yahoo factor; four more vintages (the FY2009-FY2012 10-Ks, ten years each, years they no longer print carried from the FY2008
  vintage; the 10-K/A of 2010-02-26 furnishes only XBRL, no vintage); from the Q1 2010 release the "Non-utility nuclear spin-off expenses"
  include the dis-synergies (the release's footnote), so they too remove a recurring cost (`recurring_items`, read by `check_print`) and
  2009 ($6.30) and 2010 ($6.66) stay GAAP in every vintage; 2011 $7.62 and 2012 $6.23 operational (the ITC spin-merge expenses and the
  Vermont Yankee impairment one-offs; the 2011 IRS settlement, $0.80 by the company's table, in both bases, `fy2011_test`); the guides: FY2010
  as reported ($6.15-6.95, then $5.95-6.80 with the unwind charge), FY2011 both bases ($6.35-6.85, then $7.15-7.65), and from 2012 the
  operational ranges where they exclude only one-offs (FY12 $4.85-5.65 from 2012-04-19, FY13 $4.60-5.40; the as-reported ranges with the
  impairment shown only; the ACN rule), the FY2014 range without the pending ITC deal reaching no date; the merchant price on the "EWC Nuclear
  Fleet" row once Entergy Wholesale Commodities prints two (from Q4 2010), the frozen thresholds' basis, each filing's label in the text
  (`price_label`, `biz`); dividend $0.83 from the 8-K of 2010-04-05; the Q1 2010 release during the session; DURABLE, CLOUD out of scope (no
  FY2009-FY2012 10-K contains "cloud", `theme_note`; every live theme's scope quoted from 2012-11-02); the unwound nuclear spin-off and the
  ITC transaction text only; CHEAP 133, RICH 57, FAIR 19 of 209 dates (RICH on 42 of 2012 as revenue and the merchant price fall); the
  signals at BEAR move 104 classes, no EPS guide 75, GAAP throughout 54, a five-year window 45, 2009-2010 operational 8, the as-reported
  2012-2013 ranges 6; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "ETR 2010-2013").
  From 2014 (a full-data batch, `gen_etr_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates,
  2014-01-10 to 2017-12-29 (the week of 2014-01-03 is 2013-12-31's ISO week), none refused, no Yahoo factor; four more vintages (the
  FY2013-FY2016 10-Ks, no year restated); every special item of 2013-2016 read as a one-off, the merchant nuclear plants' closure
  decisions' impairments and the following severance, retention and expensed capital among them (a listed decision's exit costs, the UPS
  and SBUX reading, not the 2009-2010 dis-synergies'), so each year is the operational EPS (2013 $5.36, 2014 $5.83, 2015 $6.00, 2016 $7.11;
  GAAP $3.99, $5.22, $(0.99), $(3.26)); the income tax items the company keeps in both bases stay in, each year tested (`tax_tests`: 2015's
  stated $1.70 and 2016's $1.99 under half the year without them, the 2011 reading); the guides are the consolidated operational ranges
  (FY2014 $4.60-5.40 then $5.55-6.75, FY2015 $5.10-5.90 then $5.50-6.10, FY2016 $4.95-5.75 then $6.60-7.40 and FY2017 $4.75-5.35 then
  $6.80-7.40, the mid-year revisions with the tax items in as published), the Utility, Parent & Other adjusted ranges a component, display
  only; the merchant price read on the "EWC Nuclear Fleet" row as each release labels it (two basis changes, each print against its own
  year-ago column); dividends $0.85, $0.87, $0.89 from the third-quarter 10-Qs; DURABLE, the 10-Ks' one "cyclical" (weather and economic
  conditions) quoted; ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's words (`theme_reads`, new) and out of scope (no
  reserves or refinery of Entergy's own; the CO2-intensity sentence quoted, text only); no anachronism added; RICH 124, CHEAP 43, FAIR 41
  of 208 dates; the signals at BEAR move 72 classes, a five-year window 56, no EPS guide 54, the tax items as one-offs 38, 2013-2014 at GAAP
  29 (2015-2016 at GAAP, losses, untested); built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "ETR 2014-2017"). From 2018 (a full-data batch, `gen_etr_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209
  dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages (no year's revenue or EPS
  restated); 2017 $7.20 and 2018 $7.31 are the operational EPS (GAAP $2.28, $4.63: the tax reform remeasurement and the exit decision's
  impairments and costs one-offs; the tax items in both bases tested, `tax_tests`); from the Q1 2019 release the only non-GAAP measure,
  adjusted EPS, leaves out the whole EWC business ("Total EWC", its own results), the 2004 and 2006 reading, so 2019 $6.30 and 2020 $6.90 are
  GAAP (each year's listed items under the one-off tests, `one_off_tests`; a seam with 2018's operational figure), the prints' EPS as
  reported, and every FY2019-FY2021 guide (adjusted, $5.10-5.50 to $5.90-6.10) display only (`unused`, new in `build_etr.py`), so FY18's
  $7.31, FY19's $6.30 and FY20's $6.90 stand (the rollover rule); the FY2018 operational ranges ($6.25-6.85, then $6.75-7.25 with tax items)
  used; a year-ago loss measures EPS growth on its absolute value (Q4 2019, the CAT rule); the Q4 2018 release's price row repeats the Q3
  2018 release's, used as published; dividends $0.91, $0.93, $0.95 from the Q3 10-Qs and $1.01 from the Q3 2021 release; DURABLE; EV and
  CRYPTO join the themes read on each 10-K's words, all out of scope (`theme_reads`, text only); no anachronism added; RICH on all 209 dates
  (AVOID 202); a five-year window moves 22 classes, 2017-2018 at GAAP 13, the adjusted EPS reading none; built in a new session without
  opening the 2008-2017 outcomes or findings (retro/README.md, "ETR 2018-2021"). From 2022 (a full-data batch, `gen_etr_2226.py` appending
  to the 2008-2021 sheet, every earlier fact asserted unchanged; ETR's last range): 256 dates, 2022-01-07 to 2026-11-27 (the last-date
  rule), none refused; the FY2021-FY2025 10-Ks reserve Item 6, so three statement years per vintage, the rest carried (no restatement);
  2021 GAAP $5.54 and 2022 GAAP $5.37, as their adjusted EPS still removes the EWC business's own results (the 2019-2021 reading), each
  kept by the one-off tests on its listed lines summed with the EWC write-off line (the AMD FY2011, NEM and EIX rule; read gross, 2022's
  benefits would meet the mirror test: not run, disclosed); from 2023, the EWC wind down completed, every adjustment is a listed one-off,
  so each year is the company's adjusted EPS (2023 $6.77, then $3.39 post-split, 2024 $3.65, 2025 $3.91; the ACN rule) and the 2023-2026
  adjusted guides are fields, 2022's display only (`unused`; the batch's deciding call: GAAP from 2023 moves 56 classes); the prints as
  reported where either quarter carries EWC (to Q4 2023, its +809.8% on the IRS audit benefits), adjusted from Q1 2024 (`eps_basis`
  "adjusted", new in `check_print`); the 2-for-1 split effective 2024-12-13 is the `splits` record (the shared on_basis, the guides'
  ranges halved by the builder; prices as traded); the merchant nuclear price n/r from the Q3 2022 print through `etr2_engine.py.tmpl`,
  which must equal `nr_engine(etr_engine.py.tmpl)` (the NEE encoding); dividends $1.07 to $1.20, then $0.64 and $0.68 post-split; DURABLE;
  GENAI (AI as data-center load and a technology risk) and GLP1 (no words) out of scope with the other live themes on each 10-K's words
  (`theme_reads`, text only); no anachronism added; RICH 244, FAIR 12 of 256 dates; a five-year window moves 71 classes, 2021-2022 at the
  adjusted EPS 16; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "ETR 2022-2026").
  EIX (Edison International, NYSE: EIX, CIK 827052), the sixty-ninth ticker, sits in `staging/retrospective/EIX` (2008-01-04 to 2026-11-27),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-04): the WMB
  machinery (`build_eix.py`, `eix_engine.py.tmpl`, `retro/generators/eix/`) for the holding company of Southern California Edison (a
  regulated electric utility) and Edison Mission Group (competitive generation and Edison Capital); SCE's own securities are never priced,
  its consolidation in as published; prices as traded (Yahoo's one factor, the 1993 split, precedes every window). EPS is basic EPS, as the
  company publishes and guides it, at its core EPS (excluding discontinued operations and the items it lists as non-core; core keeps the
  SFAS No. 133 marks, so it excludes only one-offs: the ACN rule), each year from the latest release that prints it (2002 $2.02 to 2008
  $3.84), GAAP otherwise; FY2000 is a loss and FY2001 fails the mirror of the AAPL FY2002 test (SCE's $6.07 PROACT benefit against $7.31),
  so the history and the P/E window start with FY2002 (the largest call: FY2001 kept moves 42 classes); current-FY EPS is the latest core
  range's midpoint (FY2007 $3.24-3.59, FY2008 $3.61-4.01, FY2009 none until the investor presentation 8-K of 2009-03-16, then $2.90-3.20
  and $2.95-3.15), the GAAP ranges shown only; no revenue or margin guide, so BASE is the latest quarter's revenue growth (no buyback: 326
  million shares every year); each Q4 release and its 10-K came the same morning; five Friday releases date their own week; signals SCE's and
  EMG's core earnings, revenue, the operating margin and core EPS under rule T on the 1997-2006 selected data (the energy crisis years in;
  EMG's two FY2006 10-K values); DURABLE, no live theme; dividends $0.29 to $0.31 a quarter; "Edison Energy Group", "Thomas Fire", "Woolsey
  Fire", "Wildfire Fund" and "Pathway 2045" join the anachronism list; RICH 40, CHEAP 40, FAIR 25 of 105 dates; the signals at BEAR move 42
  classes, a five-year window 39, GAAP EPS 35; any EIX profile in `data/business_profiles.json`, `scripts/quality_classify.py` and
  `reports/*.json` and any live EIX model are 2026 analyses, never inputs; the VMC, ETR and AWK batches are separate (retro/README.md, "EIX"). From 2010 (a full-data batch,
  `gen_eix_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages (integrated 10-Ks, Item 6's five years, the ten fiscal years to
  the latest one: FY2002 and the FY2000-FY2001 notes leave with the FY2012 10-K); core EPS as decided in 2008 (2009 $3.25, 2010 $3.48,
  2011 $3.22 with a GAAP continuing loss from EME's impairments, 2012 $3.92); Edison Mission Energy is deconsolidated from its 2012-12-17
  Chapter 11 filing (the 8-K's sentence shown as text from its date, `notes`; pro forma unused) and a discontinued operation from the Q4
  2012 release, which restates FY2011's core to $3.31: the FY2012 vintage holds 2011-2012 without EME and 2003-2010 with it, its 2008-2012
  revenue without it (a seam, as published), and EMG's signal is n/r (BASE) from that print; the core ranges' midpoints (FY2010 $3.15-3.45
  then $3.45-3.60, FY2011 $2.60-2.90 then $2.90-3.00, FY2013 $3.45-3.65, $3.25-3.45 from the San Onofre 8-K of 2013-06-07, $3.60-3.70),
  FY2012 withheld in words until the general rate case decision (`guide_words`, text only), so FY11's $3.22 stands on 52 dates; the Q3
  2011 print from its same-morning 10-Q and the Q4 2010 quarter from the FY2010 10-K's quarterly data (`figures_source`); releases after
  the close from Q4 2011; dividends $0.315 to $0.3375; DURABLE, the FY2011-FY2012 10-Ks' distributed-generation sentences quoted (text
  only), CLOUD out of scope (no 10-K names the cloud); no anachronism added; RICH 138, FAIR 70, CHEAP 1 of 209 dates; no EPS guide moves
  84 classes, the signals at BEAR 71, GAAP throughout 49, the EME seam the other way 19; built in a new session without opening the
  2008-2009 outcomes or findings (retro/README.md, "EIX 2010-2013"). From 2014 (a full-data batch, `gen_eix_1417.py` appending to the
  2008-2013 sheet, every earlier fact asserted unchanged): 209 dates, 2014-01-03 to 2017-12-29, none refused, no Yahoo factor; the
  FY2013-FY2016 10-Ks are four more vintages (the ten fiscal years to the latest one, so 2003 leaves and BEAR moves to 2009's -15.4%/yr);
  core EPS as decided in 2008 (2013 $3.80, 2014 $4.59, 2015 $4.10, 2016 $3.97; GAAP $2.70, $4.38, $3.02 with the $382 million tax repair
  write-off, $3.99), the San Onofre settlement, the write-off, the NEIL recovery and discontinued operations (the EME settlement; EME
  emerged from Chapter 11 on 2014-04-01, `key_tail`) being non-core items the releases list; every release after the close; the core
  ranges' midpoints (FY2014 $3.60-3.80, the Q2 2014 "above the high end" words keeping it, then $4.25-4.35; FY2016 $3.81-4.01 to
  $3.86-3.96; FY2017 $4.04-4.24 to $4.27-4.37), FY2015 withheld in words until SCE's 2015 rate case decision, so FY14's $4.59 stands on 35
  dates, then $3.77-3.87 from the Q3 2015 release, kept by the 8-K of 2015-11-09 (a guide; its basic range with the write-off shown only;
  new: a later numeric guide supersedes a year's guide words); no revenue or margin guide (BASE the latest quarter's revenue growth);
  EMG n/r on every print; dividends $0.355 to $0.5425 a quarter, the Q4 2013 rate from the FY2013 10-K's quarterly data over the
  release's misprinted $0.3350; DURABLE; ECOMMERCE and STREAMING named by no 10-K, ENERGY_TRANSITION out of scope (no reserves or
  refinery; SCE's coal-fired Four Corners interest sold in December 2013; the greenhouse gas risk factor quoted, text only), CLOUD only in
  an accounting standard (FY2015-FY2016); no anachronism added; RICH and AVOID on all 209 dates (14-20x against a 12x ten-year median);
  GAAP EPS throughout moves 34 classes, no other tested call more than 4; built in a new session without opening the 2008-2013 outcomes
  or findings (retro/README.md, "EIX 2014-2017"). From 2018 (a full-data batch, `gen_eix_1821.py` appending to the
  2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the
  FY2017-FY2020 10-Ks are four more vintages (the ten fiscal years to the latest one); from the Q3 2019 release the company's core earnings
  also exclude the amortization of SCE's Wildfire Insurance Fund contributions, an expense of each year of the fund's estimated ten-year
  life, which recurs, so from that release GAAP basic EPS stands (the AVGO, PFE, V, SPGI, HON and SBUX rule; `basis_change`): the history
  keeps core to FY2018 (FY17 $4.50, FY18 $4.15, the 2017/2018 Wildfire/Mudslide Events charges, the San Onofre and Tax Act items listed
  one-offs) and is GAAP from FY2019 (FY19 $3.78, FY20 $1.98, kept by the AAPL FY2002 test with every line summed: $705M of listed one-offs
  against $739M), a seam as published; the prints' SCE earnings and EPS signals are GAAP from Q3 2019 (`basis`, through
  `eix2_engine.py.tmpl`, which names them); the Q3 2019 print's statements are its same-evening 10-Q's (`figures_source`); FY2018 has no
  guide (words, `guide_words`, so FY17's $4.50 stands 53 dates), FY2019's core ranges of the 8-K of 2019-05-28 and the Q2 2019 release are
  fields, and from the Q3 2019 release no range gives one (`no_field`, new: the core range removes the amortization, the basic range "only
  incorporates non-core items" to date), so FY18's $4.15, FY19's $3.78 and FY20's $1.98 stand (the rollover rule); no revenue or margin
  guide (BASE the latest quarter's revenue growth less the 2019-2020 equity issues' dilution); dividends $0.605 to $0.6625, the Q4 rates from
  the 10-Ks' quarterly data from 2019; DURABLE; EV and CRYPTO out of scope (an electric utility serves electric vehicles; no 10-K names
  crypto), ENERGY_TRANSITION, ECOMMERCE, STREAMING and CLOUD as before (`theme_quotes`, text only); no anachronism added; RICH 157, FAIR 32,
  CHEAP 20 of 209 dates (RICH on all 45 of 2021 on FY20's $1.98); core EPS throughout moves 78 classes, a five-year window 60, the signals at
  BEAR 51, the basic ranges as guides 39; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md,
  "EIX 2018-2021"). From 2022 (a full-data batch, `gen_eix_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged; EIX's last range): 256 dates, 2022-01-07 to 2026-11-27 (the last-date rule), none refused,
  no Yahoo factor; the FY2021-FY2025 10-Ks reserve Item 6, so three statement years per vintage, the rest carried (no restatement); the
  Wildfire Insurance Fund amortization stays non-core in every release, so GAAP basic EPS stands and no range gives a field (`no_field`);
  each year faces the AAPL FY2002 test and its mirror on its Q4 release's non-core items less the amortization, all lines summed: FY2021
  ($2.00; $827M of listed one-offs, the 2017/2018 wildfire charges above all, against $759M) and FY2022 ($1.61; $999M against $612M) are
  distorted and excluded (`eps_excluded`, "ex-FY21 ex-FY22", their reasons printed in each model), FY23 $3.12 and FY24 $3.33 kept, FY25
  $11.58 kept by the mirror test (its $2,043M of TKM and Woolsey recoveries net of charges under the $2,416M without them), so FY20's $1.98
  stands for FY2021E-FY2023E (111 dates), then each kept year; no revenue or margin guide (BASE the latest quarter's revenue growth plus the
  net share change); from Q4 2022 the Q4 releases print years only, so those quarters are the year less the Q3 release's nine months
  (`figures_source`); dividends $0.70 to $0.8775 from the Q4 releases' declarations; DURABLE; GENAI (AI named only among cybersecurity
  risks, data centers as grid demand) and GLP1 (no words) out of scope with the other live themes (`theme_quotes`, text only); "Eaton
  Fire" and "Wildfire Recovery Compensation Program" join the anachronism list; RICH 189, CHEAP 43 (all 41 of 2026 on FY25's $11.58), FAIR
  24 of 256 dates; core EPS throughout moves 94 classes, the basic ranges as guides 81, FY2021-FY2022 kept 54, a five-year window 52, FY2025
  excluded 31; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "EIX 2022-2026").
  VMC (Vulcan Materials Company, NYSE: VMC; CIK 1396009, the successor issuer of CIK 103973), the sixty-sixth ticker, sits in `staging/retrospective/VMC` (2008-01-04 to 2026-11-27),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-04): the IBM 2008-2009 machinery
  (`build_vmc.py`, `vmc_engine.py.tmpl`, `retro/generators/vmc/`); the Florida Rock acquisition of 2007-11-16 was made through a new
  holding company (formerly Virginia Holdco, Inc.) that became the successor issuer of the old Vulcan Materials Company (now Legacy
  Vulcan Corp., CIK 103973) under Rule 12g-3, one share for one, NYSE: VMC unchanged, so each date's filings are read from the
  registrant that filed them and the successor's 10-Ks' history counts as Vulcan's own (decided here; `successor_issuers`, text only);
  Florida Rock in the figures as published; Yahoo's one factor, the 1999 three-for-one split inside the window, is the `splits`
  record; EPS is GAAP diluted from continuing operations before cumulative effects (to 2000 with the Chemicals business, a seam), the
  releases' "as adjusted" EPS unused (it also removes the acquisition's interest and shares), and FY2008 is the Q4 2008 release's
  $2.08, the year without only the cement goodwill impairment the FY2008 10-K books (GAAP $(0.02); the ACN rule; at GAAP, a loss
  excluded, 13 classes move, the batch's deciding call); current-FY EPS the latest range's midpoint, the Q3 2007 release's "not
  issuing specific earnings guidance" a withdrawal (`withdrawals`, new for VMC; no class either way), FY2009's ranges from the 8-K of
  2009-06-10 and the Q2 2009 release; no revenue or margin guide (aggregates shipments, price, EBITDA and segment outlooks display
  only), so BASE is the latest quarter's net sales growth plus the buyback; signals aggregates shipments and the freight-adjusted
  aggregates price, net sales and the gross and pre-tax margins, rule T over 1997-2006 (the price on nine stated values); dividends
  $0.46, $0.49, $0.25; CYCLICAL on the 10-Ks' "cyclical swings in construction spending", no live theme in scope; Vulcan Way of
  Selling, Vulcan Way of Operating, Aggregates USA, Wake Stone and Superior Ready Mix join the anachronism list; CHEAP 36 (to
  2008-08-01 and in October-November 2008), RICH 68, FAIR 1 of 105 dates; no EPS guide moves 22 classes; any VMC profile in
  `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input (retro/README.md, "VMC").
  From 2010 (a full-data batch, `gen_vmc_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates,
  2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages (the FY2009 10-K's deferred tax
  correction restates 2008's continuing EPS to $0.03, and its "$2.05 per diluted share" impairment footnote keeps FY2008 at the release's
  $2.08, asserted); GAAP diluted EPS from continuing operations: FY2009 $0.16 kept (its gains on sale a statement line every year, its tax
  benefit from recurring items: no listed one-off; read as the mirror test's benefits, 12 classes, the batch's deciding and largest call),
  FY2010 $(0.80), FY2011 $(0.58) and FY2012 $(0.42) losses with no figure excluding only one-offs, each excluded as the latest year and then
  a gap ("10-yr ex-FY10 ex-FY11 ex-FY12"; `fy_actual` with `excluded`, new in `build_vmc.py`), so FY09's $0.16 stands on all 204 dates
  from the Q4 2009 print; no numeric EPS, revenue or margin guide in any filing of the range (shipments, price and the 2012 EBITDA guidance
  display only), so BASE is the latest quarter's net sales growth plus the buyback; the dividend $0.01 a quarter from the Q3 2011 10-Q;
  CYCLICAL on every vintage; CLOUD out of scope, no FY2011 or FY2012 10-K containing "cloud" (`cloud_note`, text only); Martin Marietta's
  exchange offer and proxy contest text only; no anachronism added; RICH and AVOID on all 209 dates (172-371x FY09's $0.16), robustness 8
  of 8, and no other tested call (a five-year window, the signals at BEAR or XBULL) moves a class; verbatim 240/240, controls 22/22,
  leak scan 0, forward references 0, self-text 0 misses; built in a new session without opening the 2008-2009 outcomes or findings
  (retro/README.md, "VMC 2010-2013"). From 2014 (a full-data batch, `gen_vmc_1417.py` appending to the 2008-2013 sheet, every earlier
  fact asserted unchanged): 209 dates, 2014-01-03 to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more
  vintages; GAAP diluted EPS from continuing operations every year, all kept (FY13 $0.16, its gains on sale read as a recurring statement
  line as 2009's were, the batch's deciding and largest call: excluded by the mirror test, 152 classes move; FY14 $1.56 with the Florida
  cement and concrete sale's gain, its listed items' net $0.65 under the $0.91 without them; FY15 $1.72; FY16 $3.11), as the adjusted EPS
  of the Q4 2015 and Q4 2016 releases also removes real estate gains, business development costs and ASU 2016-09 excess tax benefits,
  which recur (34 classes); no Q1 2015 or Q1 2017 release was filed, so those 10-Qs are the prints (the price as the stated change);
  from the Q3 2014 release the statements print total revenues (net sales plus delivery revenues) and no net sales line, so those prints
  carry `rev_label` and run on `vmc2_engine.py.tmpl` (the line named, nothing else changed), the history's 2010 on at total revenues from
  the FY2014 10-K and 2009 and earlier at net sales (a seam); no EPS figure for a year ahead in 2014-2016 (the rollover rule), and new:
  the 2017 net earnings in each Projected EBITDA midpoint reconciliation ($530M, $430M, $380M) is a GAAP earnings guide over the
  release's diluted shares for the quarter (`ni_guides`, the KMI and TRGP rule; FY17E $3.915, $3.191, $2.82; no class either way); no
  revenue or margin guide (the EBITDA, shipments and price outlooks display only), so BASE is the latest quarter's revenue growth plus
  the buyback; dividends $0.05 to $0.25 a quarter, each from the first filing that states it; CYCLICAL on every vintage; ECOMMERCE,
  STREAMING and ENERGY_TRANSITION read on each 10-K's words and out of scope (no reserves or refining; the climate risk factor quoted,
  `theme_notes`, text only); Aggregates USA (closed after the range) and Polaris (terminated) text only; no anachronism added; FAIR 101,
  RICH 57, CHEAP 51 of 209 dates; a five-year window moves 101 classes, the signals at BEAR 100; built in a new session without opening
  the 2008-2013 outcomes or findings (retro/README.md, "VMC 2014-2017"). From 2018 (a full-data batch, `gen_vmc_1821.py` appending to
  the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the
  FY2017-FY2020 10-Ks are four more vintages (the FY2020 10-K has no selected financial data, so three statement years, the rest carried;
  no year restated); GAAP diluted EPS from continuing operations every year, all kept (FY17 $4.40 with the 2017 tax legislation's
  discrete benefits, its listed net $1.36 under the $3.04 without them, as no filing prints the year without only the tax items: the
  batch's EPS call, 14 classes at the adjusted $3.04; FY18 $3.87, FY19 $4.67, FY20 $4.41); the releases guide "earnings from continuing
  operations of $X to $Y per diluted share" again, the midpoint (`eps_guides`, reiterations included; FY2021's Q1 range "excluding land
  sale gain" as published, 6 classes), the Q1 2020 release withdraws the 2020 guidance (`withdrawals`, so FY19's $4.67 stands) and the
  Q2 2020 words give no number; the net earnings at the Projected EBITDA midpoint over the quarter's diluted shares is read only where a
  release states no per-share range (Q3 2020 $4.555, Q2 2021 $5.018, Q3 2021 $4.792; the per-share figure where stated, the KMI rule,
  now refused together by `build_vmc.py`); the Q1 2018 10-Q is the print (no release filed), accepted during Friday's session, so that
  Friday's model holds it (the SCHW and LYB rule, new in `build_vmc.py`); the 2018 prints' year-ago gross profit recast for ASU 2017-07,
  as published; still no revenue or margin guide in numbers, so BASE is the latest quarter's total revenues growth plus the buyback;
  dividends $0.28 (FY2017 10-K), $0.31, $0.34 and $0.37 (the Q1 10-Qs, the first filings that state them); Aggregates USA (from Q1 2018)
  and U.S. Concrete (2021-08-26) in the figures as published; CYCLICAL on every vintage; EV and CRYPTO read on each 10-K's words and out
  of scope (no 10-K names them; `theme_notes`, text only); no anachronism added; CHEAP 194, FAIR 15 of 209 dates, BUY on all; a five-year
  window moves 65 classes, FY2013 excluded 37, FY2017 at the adjusted EPS 14, the signals at BEAR 3; a first-draft forward reference (the
  Q3 2018 release's preliminary next-year outlook in a display quote) was caught by `forward_refs.py` and left out before any validation
  output; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "VMC 2018-2021") From 2022 (a full-data batch, `gen_vmc_2226.py` appending to
  the 2008-2021 sheet, every earlier fact asserted unchanged; VMC's last range): 256 dates, 2022-01-07 to 2026-11-27 (the last-date
  rule), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks are five more vintages, Item 6 reserved, so three statement years each,
  the rest carried (no restatement; three segments from the FY2024 10-K); GAAP diluted EPS from continuing operations every year, all
  kept (FY21 $5.05, FY22 $4.45, FY23 $7.06, FY24 $6.91, FY25 $8.15), the Adjusted Diluted EPS unused as it also removes gains on sale (19
  classes); no release states a per-share range or withdraws its outlook, and every one reconciles the year's net earnings attributable
  to Vulcan at the Projected (Adjusted) EBITDA midpoint, read as a GAAP earnings guide over the release's diluted shares (`ni_guides`, the
  KMI and TRGP rule as in 2014-2021; FY22E $6.325 to FY26E $8.649; the Q4 2025 reconciliation's $1,220M over its rounded stated range),
  the batch's largest call (no guide moves 144 classes); from the Q4 2021 release the statements print millions, the shipments millions
  of tons from Q2 2023; every release before the open, the Friday Q4 2023 release (2024-02-16) dating its own week (a third same-day
  branch in `build_vmc.py`); no revenue or margin guide in numbers, so BASE is the latest quarter's total revenues growth plus the
  buyback; dividends $0.40 to $0.52 a quarter from each year's Q1 10-Q; CYCLICAL on every vintage; GENAI and GLP1 join the themes read
  on each 10-K's words, out of scope (no generative, GLP-1 or obesity words; the AI words a cybersecurity risk and Vulcan's own use,
  data centers a demand source; `theme_notes`, text only); no anachronism added; CHEAP 205, FAIR 26, RICH 25 of 256 dates; the signals
  at BEAR move 128 classes, a five-year window 30; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "VMC 2022-2026").
  PGR (The Progressive Corporation, NYSE: PGR, CIK 80661), the seventy-fourth ticker, sits in `staging/retrospective/PGR` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-14): the CB insurer
  machinery (`build_pgr.py`, `pgr_engine.py.tmpl`, `retro/generators/pgr/`) with CB's signal set (net premiums earned, the combined ratio,
  investment income, book value per share, the pre-tax margin) and Progressive's own rule-T thresholds over 1997-2006; Progressive files a
  results release every month, and a print is the release of a quarter's last month (Item 2.02, its 'Quarter' columns), the other months'
  releases reporting no quarter and so no print (each read; decided here), the quarter's total revenues, investment income and pre-tax income
  being the year-to-date statement less the previous quarter-end release's (checked against the 10-Qs, 24 of 24); every release filed during
  the session or before the open, so the two Friday prints (2008-10-10, 2009-07-10) date their own week; prices as traded (Yahoo's 2002 and
  2006 splits inside the window precede every built date; every EPS figure from the 10-Ks' Ten Year Summary after both, the older diluted
  share counts restated by the builder, `shares_published`); EPS GAAP diluted (no figure excluding one-offs is published: "We also do not
  provide earnings estimates to the market"; realized gains and losses recur, the CB rule), 2000's $0.05 kept (an underwriting-loss year;
  BEAR -84.8%/yr, XBULL +287%/yr on every date) and FY2008 ($(0.10), the realized losses and impairments) a loss, excluded as the latest
  year, so FY07's $1.65 anchors every date from the Q4 2007 print; no guide in any filing, so BASE is the latest quarter's total revenue
  growth (-37.9% and +66.6%/yr on the 2008-2009 realized losses) plus the buyback; the annual variable dividend ($0.0325, then $0.145, then
  none for 2008), the $2.00 extraordinary dividend of 2007 not a rate (no price factor); DURABLE to the FY2007 vintage, CYCLICAL from the
  FY2008 10-K's "Historically, the auto insurance industry has been known as a cyclical industry" (label only), no live theme; Name Your
  Price, Progressive Home Advantage, American Strategic Insurance and Protective Insurance Corporation join the anachronism list; CHEAP and
  BUY on all 105 dates; a five-year window moves 40 classes, FY2008 at a derived $1.29 13, FY2000 excluded 7, the signals at BEAR or XBULL
  0; verbatim 397/397, controls 16/16 (0 earlier), leak scan 0, forward references 0, firewall 0 changes at 12 cutoffs; the live
  `pgr_signal_model.py` and any PGR profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` are 2026
  analyses, never inputs; the MA, C, FISV and KKR batches are separate (retro/README.md, "PGR"). From 2010 (a full-data batch,
  `gen_pgr_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages (each annual report's Ten Year Summary), the 16 quarter-end
  releases the prints, read as before (36 of 36 derived quarters equal the 10-Qs'); GAAP every year (FY09 $1.57, FY10 $1.61, FY11 $1.59,
  FY12 $1.48), FY2008 still excluded, a gap ("ex-FY08" on every date), 2000's $0.05 kept until the FY2010 10-K (BULL +46.7%/yr and XBULL
  +287.3%/yr from it to 2011-02-25); the FY2012 10-K revises every year's total revenues (fees and other revenues), each year from the
  latest filing that reports it, the releases from Q1 2013 (0 classes either way); still no guide in any filing (the 96 combined ratio
  goal a standing objective), so the last full year's EPS stands and BASE is the latest quarter's revenue growth plus the buyback; the
  annual variable dividends $0.1613 to $0.4072 from the Q4 releases, the $1.00 special dividends of 2010, 2012 and 2013 text only (not a
  rate); CYCLICAL on every vintage; CLOUD (live 2012-10-30) out of scope, every live theme's scope quoted and the FY2011-FY2012 10-Ks'
  "cloud computing" words (a service Progressive buys) read in the "why" (`cloud_quote`, text only, new in `build_pgr.py`); "Snapshot
  Discount" and "ARX Holding" join the anachronism list; CHEAP 78, FAIR 39, RICH 92 of 209 dates (CHEAP on all of 2010, RICH on all of
  2013); a five-year window moves 67 classes, the signals at BEAR 55, FY2000 excluded 19; built in a new session without opening the
  2008-2009 outcomes or findings (retro/README.md, "PGR 2010-2013"). From 2014 (a full-data batch, `gen_pgr_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted
  unchanged): 209 dates, 2014-01-03 to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more vintages (each
  Ten Year Summary, no restatement), the 16 quarter-end releases the prints, read as before (36 of 36 derived quarters equal the 10-Qs');
  GAAP every year (FY13 $1.93, FY14 $2.15, FY15 $2.15, FY16 $1.76), FY2008 still excluded ("ex-FY08"), so BEAR is 2007's -21.4%/yr, then
  2016's -18.1%/yr from the FY2016 10-K; ARX Holding Corp. (agreed 2014-12-16, text until its 2015-04-01 close) in the figures as published,
  EPS after the noncontrolling interest, the Property segment in the bridge from the FY2015 10-K; Q4 2014's 14 weeks as published (11
  classes at 13 weeks); still no guide in any filing; the annual variable dividends $0.4929 to $0.8882 from the Q4 releases; CYCLICAL on
  every vintage; ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's words and out of scope (`theme_reads`, new in
  `build_pgr.py`, text only), the FY2016 10-K's autonomous-vehicle sentence unencoded (no registered theme); RICH 196, FAIR 13 of 209 dates;
  the signals at XBULL move 39 classes; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "PGR 2014-2017"). From 2018 (a full-data batch, `gen_pgr_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted
  unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages (each Ten
  Year Summary; the FY2017 10-K, accepted after the close, counts from 2018-02-28; FY2008 leaves the history with the FY2018 10-K); GAAP
  every year (FY17 $2.72 with the $99.5M Tax Act benefit, FY18 $4.42, FY19 $6.72, FY20 $9.66 with the $1,077.4M policyholder credit
  expense; no year near the one-off tests), per common share after the Series B preferred dividends from 2018, as published; the 16
  quarter-end releases the prints, read as before (36 of 36 derived quarters equal the 10-Qs'); still no guide in any filing; the ARX
  buyout (2020-04-01) and Protective Insurance (2021-06-01) as published, pro forma unused; dividends: the annual variable $1.1247 and
  $2.5140, then, under the policy of 2018-12-07, four times the latest quarterly dividend plus the latest annual dividend ($0.40, $2.65,
  $4.90; decided here, the Ten Year Summary's sums), each from the filing that first states it; CYCLICAL on every vintage; EV and CRYPTO
  join the themes read on each 10-K's words (`theme_reads`), all out of scope (no electric-vehicle or crypto words; the autonomous-vehicle
  risk sentence a risk to auto insurance demand); no anachronism added; RICH 101, CHEAP 85, FAIR 23 of 209 dates (RICH on all of 2018,
  CHEAP from the Q4 2019 print on FY19's $6.72 and FY20's $9.66); a five-year window moves 74 classes, the signals at BEAR 48, revenue as
  net premiums earned 26, FY2017 without the Tax Act benefit 8; built in a new session without opening the 2008-2017 outcomes or findings
  (retro/README.md, "PGR 2018-2021"). From 2022 (a full-data batch, `gen_pgr_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged; PGR's last range): 258 dates, 2022-01-07 to 2026-12-11 (the last complete week before the
  batch began), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks are five more vintages (each Ten Year Summary, whole millions from the
  FY2024 annual report as published), the 20 quarter-end releases the prints, read as before (45 of 45 derived quarters equal the 10-Qs'),
  the readers widened for the 2024 layout (no year-ago month column) and the whole-million releases from the December 2024 results; GAAP every
  year (FY21 $5.66, FY22 $1.18 with the $224.8M ARX goodwill impairment and the realized losses, FY23 $6.58, FY24 $14.40, FY25 $19.23 with the
  $1,224M Florida policyholder credits; no year near the one-off tests), so BEAR is FY21-FY22's -79.2%/yr from the Q4 2022 print; the Series B
  preferred redeemed in February 2024, as published; still no guide in any filing; three Friday prints and the Thursday before Good Friday
  2022 date their own week; dividends under the 2019 policy: $1.90, then $0.40 from the FY2022 10-K (the first filing that states no annual
  dividend for 2022), $1.15, $4.90 and $13.90; CYCLICAL on every vintage; GENAI and GLP1 read on each 10-K's words and out of scope (AI as a
  technology Progressive adopts and is regulated on; no GLP-1 words; `theme_reads`, text only); no anachronism added; RICH 166, CHEAP 64, FAIR
  28 of 258 dates (RICH on all of 2023-2024 on FY22's $1.18 and FY23's $6.58, CHEAP on all of 2026); a five-year window moves 39 classes, the
  signals at BEAR 27, FY2022 excluded 12; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md,
  "PGR 2022-2026").
  KKR (KKR & Co. L.P., NYSE: KKR, CIK 1404912), the seventy-seventh ticker, sits in `staging/retrospective/KKR` (from its 2010 listing: 2011-02-24 to 2026-12-11; 2008-01-04 to 2011-02-18 refused),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-14): the AWK
  gate-and-model machinery (`build_kkr.py`, `kkr_engine.py.tmpl`, `retro/generators/kkr/`); the common units first traded on the NYSE on
  2010-07-15, the first day of Yahoo's KKR series (no split factor), and no KKR security traded on a U.S. exchange before: KKR Private Equity
  Investors (KKR Guernsey, Euronext Amsterdam), KKR Financial Holdings (NYSE: KFN) and the private KKR funds are other issuers, never
  substituted (the KMI and CTVA rule), so the gate refuses the 132 weekly dates before the listing and the 32 after it that have no full year
  of earnings per common unit (the units date from the Transactions of 2009-10-01: the prospectus prints none, its pro forma figures unused,
  and the 2009 period from October 1 is not a year), with their reasons (`staging/retrospective/KKR/GATE.md`); the Q4 2010 release
  (2011-02-23, before the open) prints the first full year, so 150 dates are built from 2011-02-24. EPS is GAAP diluted net income
  attributable to KKR & Co. L.P. per common unit (the series' largest call): economic net income per adjusted unit is before the KKR
  Holdings noncontrolling interests and also removes the recurring non-cash equity-based charges and amortization, so it is unused (11
  classes); no filing lists a one-off, so FY10 $1.62, FY11 $0.01 (lower investment appreciation, recurring marks; kept, the F 2009 and AAPL
  FY2003 near-zero precedent) and FY12 $2.21 stand, FY2011's days at 990-1,900x in the window (excluded instead, 38 classes and 46 tiers);
  no guide in any filing ("we do not intend to provide earnings guidance"), so the last full year's EPS stands and BASE is the latest
  quarter's GAAP fees growth plus the net unit change (KKR Holdings exchanges read as dilution); signals GAAP fees, AUM, fee related
  earnings and FPAUM growth and the fee related earnings margin change, rule T over the listing prospectus's 2006-2009 changes; DURABLE
  (each vintage's one "cyclical" is the investment environment's), OFFSHORE and CLOUD out of scope; distributions the latest declared
  quarter times four; the KFN acquisition (agreed 2013-12-17) pending, text only; "KKR Real Estate Finance Trust", "KKR & Co. Inc." and
  "Global Atlantic" join the anachronism list; CHEAP 97, RICH 51, FAIR 2 of 150 dates; the signals at BEAR move 38 classes; verbatim
  188/188, controls 35/35, leak scan 0, forward references 0, self-text 0 misses, firewall 0 changes at 13 cutoffs; the live
  `kkr_signal_model.py` and any KKR profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` are 2026
  analyses, never inputs (retro/README.md, "KKR"). From 2014 (a full-data batch, `gen_kkr_1417.py` appending to the 2010-2013 sheet, every earlier
  fact asserted unchanged): 209 dates, 2014-01-03 to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more
  vintages (Item 6's five years, EPS and units included), a year from 2010 that Item 6 no longer prints carried from the latest earlier
  vintage (`carried_from`, the AWK and PYPL encoding) so the window keeps every year since the listing; GAAP every year, all kept (FY13
  $2.30, FY14 $1.16, FY15 $1.01 with the Q4 2015 release's $55.5 million non-recurring monitoring fees far under half, FY16 $0.59 per
  common unit after the 2016 Series A and B preferred distributions), FY2011's $0.01 still kept; each release read by its own labels
  ('Fees and Other' from Q1 2015, the segment 'Total Management, Monitoring and Transaction Fees, Net' from Q2 2014) against its own
  year-ago column, the recast figures named (`labels`, `recast`: the KFN segment format of 2014, the FRE and AUM redefinitions of Q4 2015);
  KFN (2014-04-30, all equity) in the figures as published, its units reaching BASE through the diluted count; the 2016-01-01 deconsolidation
  (ASU 2015-02, no restatement) as published, so BASE's GAAP fees growth swings from -44% to +340% on carried interest against consolidated
  year-ago quarters (the frozen rule kept, the batch's largest call: segment fees instead move 73 classes, on 2016-2017 alone 44); the fixed
  $0.16 (then $0.17) distribution policy from the Q3 2015 release (`policy`, text) and the $500 million and $250 million repurchase
  authorizations (`buyback_programs`, new, text); DURABLE (the FY2015 10-K's second "cyclical" is the credit markets'); ECOMMERCE and
  STREAMING out of scope, ENERGY_TRANSITION in scope through the energy funds' oil and natural gas properties but off the watch list as no
  10-K names climate change or carbon (the PEP and MNST GLP1 rule, text only; `theme_reads`); CHEAP 97, RICH 92, FAIR 20 of 209 dates; the
  signals at BEAR move 54 classes, FY2011 excluded 25; verbatim 213/213, controls 42/42, firewall 0 changes at 10 cutoffs; built in a new
  session without opening the 2011-2013 outcomes or findings (retro/README.md, "KKR 2014-2017"). From 2018 (a full-data batch, `gen_kkr_1821.py` appending to the 2010-2017 sheet, every earlier fact
  asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the 2018-07-01 conversion into KKR & Co. Inc.
  is a Rule 12g-3(a) successor registrant with one share of Class A common stock per common unit, the same CIK and NYSE: KKR
  (`successor_issuers`, the MNST 2015 encoding, text only; `company_names` from the 8-K of 2018-07-02), so the price series and the
  per-share history carry on; the FY2017-FY2020 10-Ks are four more vintages (from the FY2018 10-K Item 6's first line is 'Total Revenues',
  read as the history's revenue line as published; the FY2020 10-K has no Item 6, so three statement years, the rest carried); GAAP every
  year, all kept (FY17 $1.95, FY18 $2.06 with the Conversion's $257.1 million tax benefit at 23%, FY19 $3.54, FY20 $3.37; each Q4
  release's listed item tested, `one_off_test`), after-tax ENI and distributable earnings per adjusted share unused (132 classes the
  other way, the batch's largest call), FY2011's $0.01 still kept (71); BASE stays the 'Fees and Other' line by label through ASC 606
  (carried interest out of it from Q1 2018, each release's recast year-ago column); three release layouts read by label, the 2021
  presentations by their one-line-per-slide text layer, and Q1 2021's figures, in slide images with no text layer, read from the images
  and checked against the later 10-Q (`figures_check`, `image_checks`; the print keeps the release's date, 1 class otherwise); Global
  Atlantic (2021-02-01) in the figures as published (`basis_note`); dividends $0.17 to $0.145 a quarter (`kind`), the repurchase
  program's availability raised to $500 million four times (`available_m`); DURABLE; EV and CRYPTO join the themes, all seven read on
  each 10-K's words (`theme_reads`, text only), ENERGY_TRANSITION in scope but off the watch list on climate words naming physical risk
  only; CHEAP 142, FAIR 50, RICH 17 of 209 dates; verbatim 224/224, controls 49/49, firewall 0 changes at 11 cutoffs; built in a new
  session without opening the 2011-2017 outcomes or findings (retro/README.md, "KKR 2018-2021"). From 2022 (a full-data batch, `gen_kkr_2226.py`
  appending to the 2010-2021 sheet, every earlier fact asserted unchanged; KKR's last range): 258 dates, 2022-01-07 to 2026-12-11 (the
  last complete week before 2026-12-14), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks reserve Item 6, so three statement years
  each, the rest carried, and from 2022 the builder holds the ten fiscal years to the latest one (new for KKR; the 2021 models' eleven
  years flagged, not changed); GAAP EPS (FY21 $7.31, then $7.42 with LDTI from the FY2023 10-K; FY23 $4.09, FY24 $3.28, FY25 $2.34, each
  far from the one-off tests), FY2022 ($(1.21), then $(0.79)) a loss, excluded as the latest year and then a gap ("ex-FY22"; the builder's
  cut now only for a history's first years: 51 classes the other way), the distributable earnings and adjusted net income per adjusted
  share unused (104 classes, the batch's largest call); the 2022-05-31 Reorganization's 8-K12B a second successor issuer (text only), the
  KKR Holdings units' exchange into common stock reaching BASE through the diluted count (0 classes); the slide releases read by label,
  BASE's line 'Asset Management (and Strategic Holdings) Fees and Other', the segment slide the Asset Management segment's from Q1 2024
  (three segments); no guide in any filing (the FY2023-FY2025 10-Ks drop the no-guidance sentence, `no_guide_words`); dividends $0.145 to
  $0.195; repurchase increases text (`increase_m`, `auto_increase_m`); GENAI and GLP1 out of scope on each 10-K's words, ENERGY_TRANSITION
  on the watch list from the FY2023 10-K's climate transition risks (company-acknowledged, text only); KJR Management, KKR Group Co. Inc.,
  HealthCare Royalty Partners and Arctos Partners join the anachronism list; RICH 150, CHEAP 96, FAIR 12 (CHEAP on all 96 dates on FY21's
  $7.31, RICH on all 149 from the Q4 2023 print); built in a new session without opening the 2011-2021 outcomes or findings
  (retro/README.md, "KKR 2022-2026").
  MA (MasterCard Incorporated, NYSE: MA, CIK 1141391), the seventy-third ticker, sits in `staging/retrospective/MA` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-14): the V machinery (`build_ma.py`,
  `ma_engine.py.tmpl`, `retro/generators/ma/`) with a calendar fiscal year; prices as traded (Yahoo's 2014-01-22 ten-for-one split undone,
  the builder refusing any split fact until encoded); EPS is diluted EPS on the shares as reclassified at the 2006 IPO, each year from the
  latest filing that reports it, at the company's figure excluding the special items it lists where a filing prints it (the ACN rule:
  FY2005 $2.35, FY2006 $3.37 without the $395M stock donation to the MasterCard Foundation, FY2007 $7.58, FY2008 $9.45 without the
  American Express and Discover settlements; GAAP $1.98, $0.37, $8.00, $(1.95)), GAAP for FY2004 ($1.76); the litigation settlements,
  recorded every year from 2003, read as one-offs as the releases list them (GAAP throughout moves 35 classes, the batch's largest EPS
  call); FY2003 ($(2.90), the U.S. merchant lawsuit) is a loss and takes the years before it, so the history starts with FY2004 (the MU
  rule); the P/E window runs from the 2006-05-25 listing (the AVGO and V rule); no filing guides revenue, EPS or a margin in numbers (the
  presentations' 'thoughts' are words, the 12-15% revenue and 20-30% net income growth objectives multi-year, display only: read as BASE
  they move 23 classes), so the last full year's EPS stands and BASE is the latest quarter's net revenue growth plus the buyback; the
  operating margin and expense signal leave out the special items, as each release's reconciliation does; signals V's set (net revenue
  growth, the net-to-gross share with gross revenues from each 10-Q and the Q4 presentations, `gross_published`, the expense gap, the
  receivables gap, the operating margin) with MasterCard's rule-T thresholds over 1999-2006; DURABLE (no 10-K says cyclical), no live
  theme; dividend $0.15 a quarter; MasterPass, DataCash, Access Prepaid, Mastercard Send and Vocalink join the anachronism list; RICH 11,
  FAIR 49, CHEAP 45 of 105 dates (CHEAP on all 43 from 2008-09-26 to 2009-07-17), BUY 97; the signals at BEAR move 82 classes; verbatim
  212/212, controls 12/12 (0 earlier changes), leak scan 0, self-text 0 misses, firewall 0 changes at 10 cutoffs; any MA profile in
  `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` and the live `ma_signal_model.py` are 2026 analyses,
  never inputs; the PGR, C, FISV and KKR batches are separate (retro/README.md, "MA"). From 2010 (a full-data batch, `gen_ma_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates,
  2010-01-08 to 2013-12-31, none refused, no Yahoo factor before the 2014 split; the FY2009-FY2012 10-Ks are four more vintages (the
  10-K/As change no figure); EPS at the company's figure excluding the special items each Q4 release lists, as decided in 2008 (FY09
  $11.19, FY11 $18.70 without the $770M U.S. merchant litigation provision, FY12 $22.04; GAAP $11.16, $14.85, $21.94), FY2010 GAAP
  $14.05 (no special item), FY2008 revised to $9.41 by the Q4 2009 release for the participating-securities standard (`restates`, new
  in `build_ma.py`), FY2005-FY2007 as first published (a seam); no outlook in numbers: the "Thoughts for" slides list headings only
  (`outlook_headings`, new, no field), the 2011-2013 and 2013-2015 objectives are multi-year, 2010's "at least 20%" a bound and 2013's
  half-year words no field, so the last full year's EPS stands and BASE is the latest quarter's net revenue growth plus the buyback;
  special items leave the margin and expense signals only where a release reconciles them; gross revenues from each 10-Q and the Q4
  presentations' revenue charts (checked against each 10-K), the 2010-10-01 cross-border pricing change a seam as published; dividends
  $0.30 and $0.60 from the FY2011 and FY2012 10-Ks and $1.10 (pre-split) from the 8-K of 2013-12-10, the split declared with it after
  the range; DURABLE, CLOUD out of scope with its scope quoted from its live date; CHEAP 95, FAIR 58, RICH 56 of 209 dates (RICH on
  every date from 2013-05-02); GAAP throughout moves 51 classes, the 2011-2012 provisions as recurring 37, the objectives as BASE 48,
  the signals at BEAR 153; verbatim 279/279, controls 27/27, firewall 0 changes at 22 cutoffs; built in a new session without opening
  the 2008-2009 outcomes or findings (retro/README.md, "MA 2010-2013"). From 2014 (a full-data batch, `gen_ma_1417.py` appending to
  the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused; the ten-for-one split
  is a `splits` record effective on Yahoo's date, 2014-01-22 (`on_basis`, the V encoding, new in `build_ma.py`: per-share facts published
  before it divided by 10, share counts multiplied by 10, prices as traded); the FY2013-FY2016 10-Ks are four more vintages, each the ten
  fiscal years to its latest one (a Q4 print's year keeps it at ten, new for MA); EPS at the company's figure excluding the special items
  each Q4 release lists, as decided in 2008 (FY13 $2.61, FY15 $3.43 with the 2015 pension plan termination read as a listed one-off, FY16
  $3.77; GAAP $2.56, $3.35, $3.69), FY2014 GAAP $3.10 ("There were no Special Items recorded in 2014"), FY2012 $2.20 as the Q4 2013 release
  prints it on the split basis (`restates`); the Q1 2015 presentation's prepaid program management fees revision restates 2013-2014 net
  revenue from its date (`restates_revenue`, the JPM encoding, new; 0 classes); still no outlook in numbers ("Thoughts for" headings to Q1
  2016, then slides posted, not filed: `outlook_elsewhere`, new; the investment community meetings' words and 2016-2018 objectives no
  field), so the last full year's EPS stands and BASE is the latest quarter's net revenue growth plus the buyback; the Q4 2016 release
  prints no gross revenue, so the net-to-gross signal is n/r (BASE) on 2 dates through `ma2_engine.py.tmpl`, the None-tolerant copy, then
  the FY2016 10-K's year less the nine months (`gross_later`, the MNST encoding); Mastercard Incorporated from 2016-09-30
  (`company_names`); dividends $0.11 (split basis), $0.16, $0.19, $0.22 from the 10-Ks that first state them; DURABLE; ECOMMERCE,
  STREAMING and ENERGY_TRANSITION join CLOUD, each read on the vintage's 10-K words and out of scope (`theme_words`, the AXP encoding);
  no anachronism added; RICH 178, FAIR 30 of 208 dates; a five-year window moves 48 classes, GAAP EPS throughout 27, the signals at BEAR
  30; a first-draft text leak (the 2015 pension termination named in the FY2013-FY2014 vintages' note) was flagged by `retro_tool run`'s
  year warning and fixed before any outcome; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "MA 2014-2017"). From 2018 (a full-data batch, `gen_ma_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted
  unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages (the
  FY2020 10-K's three statement years, the rest carried); EPS at the company's figure excluding the special items each Q4 release lists,
  as decided in 2008, while that figure removes only one-offs (FY17 $4.58 without the Tax Act, the Venezuela charge and a provision; FY18
  $6.49 without the litigation provisions, the $654M EC fine among them; GAAP $3.65, $5.60), and GAAP from the Q2 2019 release, whose
  non-GAAP methodology also removes the recurring equity-investment marks (FY19 $7.94, FY20 $6.37; the prints' `eps_basis`; a seam that
  sets BEAR at -19.8%/yr from 2021-01-29); the operating-expense special items still leave the margin and expense signals; ASC 606 from
  2018 without restating 2017 (a seam); each Q4 print's net-to-gross signal n/r until its 10-K (`gross_later`); new: the 8-K of
  2020-02-24's Q1 2020 net revenue growth of 9-10% (currency-neutral, excluding acquisitions) is BASE's next-quarter input (`guides` with
  a `quarter`), its revision in words by the 8-K of 2020-03-24 (with the 2020 outlook suspended) ends it; the posted slides, the 2022-2024
  objectives and the 2020 operating-metrics 8-Ks no field; dividends $0.25 to $0.44 from the 10-Ks; DURABLE; EV joins the themes read as
  out of scope and CRYPTO (scoped to payments networks) is on the watch list from its live date on the 10-Ks' technological-change
  sentence (`crypto_quote`, the V encoding, no factor pair: no own offering named); RICH 206, FAIR 2, CHEAP 1 of 209 dates (the
  non-RICH all in March-April 2020); a five-year window moves 18 classes, FY2017-FY2018 at GAAP 5; a first-draft text leak (the 2019
  methodology change and the EC fine in the FY2017 vintage's note) was flagged by `retro_tool run`'s year warning and fixed before any
  outcome; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "MA 2018-2021"). From 2022 (a full-data batch,
  `gen_ma_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged; MA's last range): 258 dates, 2022-01-07 to
  2026-12-11 (the last complete week before the 2026-12-14 build), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks reserve Item 6,
  so three statement years per vintage, the rest carried (no restatement); GAAP every year (FY21 $8.76 to FY25 $16.52; the non-GAAP
  figures still remove the recurring equity-investment marks; no year near the one-off tests), FY2017-FY2018 keeping the company's
  figures (BEAR -19.8%/yr on every date); no outlook in any filing (`outlook_elsewhere`; the 2025-2027 objectives multi-year words);
  new: from the FY2022 10-K no filing reports gross revenue or rebates (net revenue by payment network and value-added services), so Q4
  2022's quarter comes from the 8-K of 2023-02-14's historical presentation (`gross_later`) and from the Q1 2023 print the net-to-gross
  signal is n/r on every date (`gross_note`, through `ma3_engine.py.tmpl`, `nr3_engine`); dividends $0.49 to $0.87 from the 10-Ks;
  DURABLE; GENAI (Mastercard's own AI) and GLP1 out of scope on each 10-K's words (`theme_words`), CRYPTO on the watch list with the
  factor pair that nets to zero from the FY2021 10-K, which names Mastercard's own crypto programs (`crypto_own_quote`, the V encoding);
  RICH 157, FAIR 56, CHEAP 45 of 258 dates; a five-year window moves 151 classes, the signals at BEAR 90, FY2017-FY2018 at GAAP 51, the
  non-GAAP figures from FY2019 38, the n/r signal at its extremes 6-8; verbatim 464/464, controls 35/35 and 27 more (0 earlier), leak scan
  0, forward references 0, firewall 0 changes at 29 cutoffs; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "MA 2022-2026").
  C (Citigroup Inc., NYSE: C, CIK 831001), the seventy-fifth ticker, sits in `staging/retrospective/C` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-14): the WFC bank machinery
  (`build_c.py`, `c_engine.py.tmpl`, `retro/generators/c/`); C is the series key, matched as such, never as a bare letter; Yahoo's series is
  the registrant's (Travelers Group to the 1998 Citicorp merger), its 1999 and 2000 splits inside the window are `splits` records and its
  2011-05-09 one-for-ten reverse split is undone (x0.1, prices as traded; the builder refuses a later date until it is encoded); the 2002
  Travelers Property Casualty distribution has no Yahoo factor (as traded). EPS is diluted EPS from continuing operations, each year from
  the latest filing that reports it, GAAP: no filing prints a figure excluding one-offs, and FY2007 ($0.72) is kept, its $18.1 billion of
  Q4 sub-prime write-downs and credit costs read as trading results and provisions (the JPM and WFC readings; excluded as distorted, 42
  classes move RICH to CHEAP, the batch's largest call); FY2008 ($(4.72), then $(6.42) after the goodwill 8-K of 2009-02-27) is a loss,
  excluded as the latest year ("ex-FY08"), so FY07's EPS stands for 2009; three 8-Ks recasting a 10-K's statements for discontinued
  operations (2008-08-14, 2009-01-23, 2009-10-13) are vintages of their own (the MSFT recast rule), moving FY07 to $0.68, $0.59 and $0.53;
  the FY2008 10-K's quarterly data restates Q4 2008 (`restated`); no guide in any filing, so BASE is the latest quarter's revenue growth
  plus the buyback; dividends $0.54, $0.32, $0.16, then nil from the 2009-02-27 suspension (the $0.01 of 2009-01-20, first stated after it,
  and the TARP cap left out); the bank signal set with Citigroup's rule-T thresholds over 1997-2006, its insurance and pooling seams as
  published; DURABLE (no 10-K says cyclical), no live theme; "Morgan Stanley Smith Barney", "Citi Holdings", "Special Asset Pool", "Local
  Consumer Lending" and "Regional Consumer Banking" join the anachronism list; CHEAP 54, RICH 51 of 105 dates (CHEAP before the Q4 2007
  print and on every date from the Q4 2008 print; RICH on FY07's $0.72 and $0.68 at 14-41x); verbatim 279/279, controls 19/19 (0 earlier),
  leak scan 0, forward references 0, firewall 0 changes at 17 cutoffs; a first-draft leak (the goodwill 8-K's words on the Q4 2008
  release's year) was refused by `retro_tool run` and fixed before any outcome; the live `c_signal_model.py` and any C profile in
  `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` are 2026 analyses, never inputs; the MA, PGR, FISV
  and KKR batches are separate (retro/README.md, "C"). From 2010 (a full-data batch, `gen_c_1013.py` appending to the 2008-2009 sheet,
  every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused; the FY2009-FY2012 10-Ks and the 8-K of
  2013-08-30 recasting the FY2012 10-K for Credicard (discontinued; a vintage of its own) are five more vintages; GAAP diluted EPS from
  continuing operations, the releases' figures excluding CVA/DVA unused (recurring marks: the NEE and PEP 2008 core rule), no year near
  the AAPL FY2002 test (2012's minority-investment loss and repositioning charges under half its income); FY2009 ($(0.76)) a loss like
  FY2008, so both are excluded, the earlier a gap ("10-yr ex-FY08 ex-FY09"), and FY07's $0.53 anchors 2010; FY10 $0.35, FY11 $3.66
  then $3.59 from the 8-K of 2012-02-09 (the mortgage settlement; `restated`, the FY2011 10-K's quarter from its date), FY12 $2.49 then
  $2.46; the 1-for-10 reverse split effective 2011-05-09 (Yahoo's date) is the third `splits` record (per-share facts published before
  it x10, prints, restatements and dividends included; the builder's restatement scaling is new), and the Q4 2011 release's FY2010 $3.55
  on the new basis restates the 10-K's $0.35 until the FY2011 10-K (`restates`); no guide in any filing (a Basel III capital ratio
  target recorded in `no_guide`), so BASE is the latest quarter's revenue growth plus the buyback (2009-2010 issuance: about -20 to
  -30%/yr); the dividend nil to the Q2 2011 10-Q, then $0.01 a quarter (the 8-K of 2011-03-21 an intention); supplement columns read
  from each page's own header (two layouts); DURABLE (the FY2010-FY2012 10-Ks' only "countercyclical" is the capital buffer); CLOUD
  out of scope from 2012-10-30, no 10-K naming the cloud (`cloud_note`); no anachronism added; RICH 137, CHEAP 72 of 209 dates (CHEAP
  through 2011-04-15, RICH on every date from 2011-12-02, as BEAR stays 2006-2007's -86.9%/yr); a five-year window moves 45 classes,
  FY2007 excluded (the 2008-2009 call) 35, a flat share history 19, the signals at BEAR 12, every encoding of this batch 0; built in a
  new session without opening the 2008-2009 outcomes or findings (retro/README.md, "C 2010-2013"). From 2014 (a full-data batch, `gen_c_1417.py`
  appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused, no Yahoo
  factor; six more vintages (the FY2013-FY2016 10-Ks and the 8-Ks of 2014-06-13, revenues and expenses reclassified, and 2015-05-27, the
  FY2014 10-K re-filed for ASU 2014-01, each a vintage of its own; the 2016 and 2017 re-filings leave the consolidated figures unchanged,
  asserted, not vintages); GAAP diluted EPS from continuing operations every year (FY13 $4.26, then $4.25; FY14 $2.20, its mortgage
  settlement and tax charge $3.9 billion after tax against $7.5 billion of income, under the AAPL FY2002 test; FY15 $5.42; FY16 $4.74),
  FY2008-FY2009 still gaps; Q4 2013 restated by the 8-K of 2014-02-28 (the Banamex fraud, the year only) and the FY2013 10-K's quarter,
  and Q3 2014 by the 8-K of 2014-10-30 (the $600 million legal accruals, which names the lines; `restated`); EDGAR's index lists two of
  those 8-Ks as Item 9.01 alone, so every 9.01-only 8-K of the period was opened, and a full-text search of 2008-2013 found no earlier one
  missed; still no guide in any filing (ROA, ROTCE and efficiency targets, `no_guide`); dividends $0.05, $0.16 and $0.32 a quarter from the
  10-Qs that first state each as declared (the CCAR 8-Ks' increases intentions); ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each
  10-K's words, all out of scope (`theme_text`, the WFC encoding; energy a lender's exposure), CLOUD still out of scope; no anachronism
  added; RICH 196, CHEAP 12 (2016-01-15 to 2016-04-08, on FY15's $5.42) of 208 dates; a flat share history moves 22 classes (the 2009-2010
  recapitalization in the frozen buyback term; a corrected sensitivity also gives 43 for 2010-2013, not 19), FY2014 at a derived $3.49
  11; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "C 2014-2017"). From 2018 (a full-data
  batch, `gen_c_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31,
  none refused, no Yahoo factor; five more vintages (the FY2017-FY2020 10-Ks and the 8-K of 2018-04-09, a revised historical supplement
  restating 2013-2017 revenue for the revenue recognition standard, net income unchanged: a vintage of its own); FY2017 and FY2018 at the
  company's figures excluding the one-time impact of Tax Reform (the ACN rule: FY17 $5.33 on net income from the Q4 2017 release, then
  $5.37 from continuing operations from the FY2017 10-K, GAAP $(2.94), a loss; FY18 $6.65 from the Q4 2018 release, GAAP $6.69), FY19
  $8.04 and FY20 $4.73 GAAP (2020's provisions a lender's credit costs, its listed items small; the WFC reading excluding FY2020 moves 51
  classes, the batch's largest call; FY2017 at GAAP 6); the FY2017 and FY2020 10-Ks restate Q4 2017 (the final Tax Reform charge) and Q4
  2020 (the $390 million of operational losses added after the release) from their dates (`restated`); C's first `guides` fact, the Q3
  2020 call transcript's (8-K of 2020-10-16) FY2020 revenues "roughly flat", read as 0% and BASE's full-year fallback for 12 dates (the
  builder accepts only kind `fy_revenue_growth`; no class either way); dividends $0.45 and $0.51 from the Q3 10-Qs (the CCAR 8-Ks
  intentions); four releases during the session and four Friday releases dating their own week; EV and CRYPTO read on each 10-K's words
  (`theme_text`), EV out of scope, CRYPTO in scope (it names banks) but unacknowledged, off the watch list (the SCHW and FISV reading);
  all 40 9.01-only 8-Ks opened (offering exhibits); no anachronism added; RICH 126, CHEAP 45 (2020-02-28 to 2020-12-31, on FY19's $8.04),
  FAIR 38 of 209 dates; the signals at BEAR move 38 classes, a five-year window 24; built in a new session without opening the 2008-2017
  outcomes or findings (retro/README.md, "C 2018-2021").
  From 2022 (a full-data batch, `gen_c_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged; C's last range):
  258 dates, 2022-01-07 to 2026-12-11 (the last complete week before 2026-12-14), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks
  are five more vintages (each still prints a five-year summary, the rest carried); two reclassifications as published: deposit insurance
  into operating expenses (the FY2021 10-K, 2017-2021, 2012-2016 a seam) and transaction processing fees into contra-revenue (the FY2025
  10-K, 2021-2024), each year's revenue restated from the Q4 release that first prints it (`restates_revenue`, the JPM encoding); the recast
  8-Ks of 2022 (the 2022 segments, the FY2021 10-K under ASC 280), 2024-01-10 and 2026-04-03 hold the consolidated years unchanged
  (asserted), no vintage; GAAP diluted EPS from continuing operations (FY21 $10.14, FY22 $7.11, FY23 $4.04, FY24 $5.95), the releases giving
  quarters only excluding divestiture-related impacts or notable items and the FY2023 10-K's $6.44 also removing a transfer-risk reserve
  build (a lender's credit cost, the C 2020 reading: 4 classes), and FY2025 at the Q4 2025 supplement's $7.97 excluding the Banamex goodwill
  impairment and the AO Citibank loss on sale (GAAP $6.99; the ACN rule, the FY2018 encoding; 0 classes); no guide in any filing (the
  earnings presentations unfiled, exhibit 99.3 the securities list; references to call targets and a RoTCE target quoted in `no_guide`),
  so BASE is the latest quarter's revenue growth plus the buyback on every date; dividends $0.53, $0.56, $0.60 and $0.67 a quarter from the
  Q2 10-Qs (the CCAR 8-Ks intentions); six Friday earnings 8-Ks accepted during the session date their own week (the SCHW rule, new in
  `build_c.py`; 2 classes); CRYPTO on the watch list from the FY2021 10-K's digital asset words (`crypto_quote`, the JPM and WFC encoding,
  text only, no factor pair), GENAI and GLP1 out of scope on each 10-K's words (`theme_text`); the non-accrual page's segment totals from
  Q1 2022; all 41 9.01-only 8-Ks opened (40 offering exhibits, and the Q2 2024 earnings 8-K); "Legacy Franchises", "Personal Banking and
  Wealth Management" and "Legacy Holdings Assets" join the anachronism list; CHEAP 104 (2022-01-14 to 2024-01-05, on FY21's $10.14 and
  FY22's $7.11), RICH 152, FAIR 2 of 258 dates; a five-year window moves 16 classes, the signals at BEAR 3; built in a new session without
  opening the 2008-2021 outcomes or findings (retro/README.md, "C 2022-2026").
  FISV (Fiserv, Inc., Nasdaq: FISV, CIK 798354), the seventy-sixth ticker, sits in `staging/retrospective/FISV` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-14): the VMC machinery (`build_fisv.py`,
  `fisv_engine.py.tmpl`, the TMO signal set, `retro/generators/fisv/`); FISV is the series key, Yahoo's symbol and the listing on every
  built date (a later range prints each date's symbol); prices as traded (Yahoo's x4 for the 2013 and 2018 splits undone; the 2001
  three-for-two split inside the window is the `splits` record, every EPS figure published after it and the 1997-1998 share counts
  restated x1.5; the builder refuses a date on or after the unencoded 2013 factor); EPS is GAAP diluted from continuing operations, each
  year from the latest filing that reports it (the company's adjusted EPS from the Q4 2007 release also removes the recurring
  amortization of acquisition-related intangible assets: the AVGO, PFE, V and TMO rule), no year near the one-off tests (2005's $86.8M
  investment gain, 2008's $0.35 loss on the sale of 51% of Fiserv Insurance); a Q4 release's year extends the history until its 10-K, and
  a filing republishing an earlier year on a new basis replaces it until the next 10-K (`restatements`, new: the Q4 releases' year-ago
  columns, the 8-K of 2009-10-26 recasting 2008 for Loan Fulfillment Solutions); current-FY EPS is FY2007's $2.74-2.82 range (it excludes
  only the insurance segment's one-off charge, the ACN rule; 'low end' words keep it), then the last full year's GAAP EPS, as every
  2008-2009 range is adjusted EPS without the amortization (display only, `adj_eps_guides`); BASE is the adjusted internal revenue growth
  guide, the company's organic measure (next quarter's where given: Q4 2008 1-3%, Q4 2009 0-2%; else the year's: 5-7%, 4-6%, 0-4%, -2 to
  1%; FY2007 in words, so Q3 2007's +1%) plus the buyback; no margin guide, no dividend; signals processing and services revenue growth,
  GAAP EPS growth, revenue growth and the operating and pre-tax margin changes under rule T over 1997-2006 (processing and services from
  1999: eight values); CheckFree (2007-12-03) and the Health, ISS, Insurance and LFS dispositions as published (an EITF 01-14 revenue seam
  in 2000, a restatement seam in BEAR, -18.3%/yr, for three weeks of 2008); DURABLE (the 10-Ks' 'cyclical' names only the clients'
  markets: the SPGI reading), OFFSHORE in scope for its outsourcing and on the watch list, never company-acknowledged (the IBM encoding,
  label only); Popmoney, Zelle, Clover Network and Finxact join the anachronism list; CHEAP and BUY on all 105 dates; a five-year window
  moves 38 classes, the signals at BEAR 58, every batch reading (the FY2007 range, the adjusted ranges as guides, the guide, reported
  revenue as BASE, the restatements) 0; the live `fisv_signal_model.py`, any FISV or FI profile in `data/business_profiles.json`,
  `scripts/quality_classify.py` and `reports/*.json` are 2026 analyses, never inputs; the MA, PGR, C and KKR batches are separate
  (retro/README.md, "FISV") From 2010 (a full-data batch,
  `gen_fisv_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused; the FY2009-FY2012 10-Ks are four more vintages (Item 6's five years and the statements' three, the rest carried,
  `carried_from`); GAAP diluted EPS from continuing operations every year (FY09 $3.04, FY10 $3.34, FY11 $3.40 with the $85M debt
  extinguishment loss, FY12 $4.34; no year near the one-off tests), every EPS range adjusted (amortization removed), display only, so the
  last full year's GAAP EPS stands on every date (the adjusted ranges as guides move 102 classes, the batch's largest call); BASE the
  fiscal-year adjusted internal revenue growth guides (1-3%, 2-4%, 3.0-4.5%, 3-4%, then 'approximately 3 percent', a point), the 2012-2013
  adjusted revenue growth with acquisitions in shown only; the preliminary-results 8-K of 2013-01-14 is no print, its 2012 internal growth
  'at 2 percent' a guide for the year just ended (the TMO and UPS rule); Open Solutions (2013-01-14) and the Club Solutions sale as
  published; the two-for-one split is a `splits` record effective on Yahoo's date, 2013-12-17, marked `per_share_restated` (`on_basis`,
  new in `build_fisv.py`: per-share facts published before it divided by 2, share counts multiplied by 2, prices as traded; the builder
  refuses dates from the 2018-03-20 factor); no dividend; DURABLE (no 10-K says cyclical); OFFSHORE as before, CLOUD (live 2012-10-30)
  read as in scope for Fiserv's hosted processing (data-center outsourcing, the IBM encoding) but not acknowledged, no FY2009-FY2012 10-K
  containing the word cloud (label only); no anachronism added; CHEAP 100, RICH 78, FAIR 31 of 209 dates (CHEAP on all of 2010, RICH on
  46 of 2013); built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "FISV 2010-2013"). From 2014 (a full-data batch,
  `gen_fisv_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none
  refused; the FY2013-FY2016 10-Ks are four more vintages on the 2013 split's basis, carried earlier years restated by `on_basis` from
  their own sources (the builder's basis checks now concern only unmarked splits; no earlier model moves); GAAP diluted EPS every year
  (FY13 $2.44, FY14 $2.99, FY15 $2.99, FY16 $4.15; the StoneRiver gains and the 2015 debt extinguishment loss far under the one-off tests),
  every EPS range adjusted (amortization removed), display only, so the last full year's GAAP EPS stands; BASE the fiscal-year internal
  revenue growth guides (4-4.5%, 5-6%, 5-6%, 4-5%, the third-quarter points 5%, 4%, 4%), named "internal revenue growth" from the Q4 2014
  outlook (its own name in the label); ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's words (`theme_notes`) and out of
  scope, the 'electronic commerce' Fiserv's own payments business (text only); no dividend, no split, no anachronism added; RICH and AVOID
  on all 208 dates (22.6-36.9x against a 19x median); the adjusted EPS guides move 33 classes, every other tested call 0; built in a new
  session without opening the 2008-2013 outcomes or findings (retro/README.md, "FISV 2014-2017"). From 2018 (a full-data batch,
  `gen_fisv_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31,
  none refused; the FY2017-FY2020 10-Ks are four more vintages; the 2018-03-20 two-for-one split is a second `splits` record marked
  `per_share_restated` (on_basis applies both, each figure by its own date; no Yahoo factor left unencoded); GAAP EPS every year, all
  kept (FY17 $5.71, then $2.86, with the Tax Act's $1.28 of benefits, under the mirror test; FY18 $2.87 with the Lending Solutions gain;
  FY19 $1.71 and FY20 $1.40 with the First Data merger costs, under half), every EPS range adjusted (display only), so the last full
  year's GAAP EPS stands, but for the preliminary-results 8-K of 2019-01-16's GAAP $2.87-2.88 for 2018, a guide for the year just ended
  (`how`, new); First Data (2019-07-29) in the figures as published, its shares read as dilution in BASE; BASE the internal revenue
  growth guides (FY2018's "at least 4.5 percent" a bound, no field; FY2019 4.5-5% without the pending First Data, then a combined 6%;
  FY2020 6-8%, withdrawn by the Q1 2020 release: `withdrawals`, new for FISV; FY2021 8-12% to 11%); Q2 2020's EPS printed '—' ($0.00),
  so Q2 2021's EPS growth is None (n/m); OFFSHORE company-acknowledged from the FY2017 10-K, which names Infosys Ltd. among the Financial
  segment's competitors (the IBM reading, a factor pair netting to zero; the FY2014-FY2016 10-Ks named it too, a miss of the 2014-2017
  batch flagged for the owner, not corrected), CLOUD in scope but not acknowledged, EV out of scope and CRYPTO in scope but off the watch
  list (no 10-K names it; `theme_notes`, text only); DURABLE; no anachronism added; RICH 196, FAIR 13 of 209 dates; the adjusted EPS guides move 66 classes, BASE on reported revenue 51, the signals at XBULL 28, a five-year window 25, FY2017 without the Tax Act benefits 13; a
  first-draft text leak (the 2018 split and First Data shares in the FY2017 vintage's notes) was caught by `forward_refs.py` and fixed
  before any outcome; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md, "FISV 2018-2021"). From 2022 (a full-data batch,
  `gen_fisv_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged; FISV's last range, 989 dates in all): 258
  dates, 2022-01-07 to 2026-12-11 (the last complete week before 2026-12-14), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks
  reserve Item 6, so three statement years per vintage, the rest carried; GAAP EPS every year, all kept by the one-off tests on each Q4
  release's listed per-share items net of tax, the amortization lines left in as recurring (FY21 $1.99, FY22 $3.91, FY23 $4.98, FY24 $5.38
  with the WFMS impairment, FY25 $6.34), every EPS range adjusted (display only), so the last full year's GAAP EPS stands; BASE the
  fiscal-year guide of "organic revenue growth, formerly referred to as internal revenue growth" (each label naming it so; FY2022 7-9% to
  FY2026 (1%) to 0%, a negative end in parentheses read by the builder, new), the 8-K of 2023-11-15's preliminary 2024 range a guide (inert)
  and its medium-term 2025-2026 range unused; Q3 2026's $6,452 million goodwill impairment in the print as published; NYSE: FI from
  2023-06-07 and Nasdaq: FISV again from 2025-11-11 (`listings`, each 8-K's Item 3.01; the models print each date's symbol); no dividend;
  DURABLE; OFFSHORE no longer acknowledged from the FY2021 10-K, which names no Indian competitor; GENAI in scope (IT services, the
  OFFSHORE and CLOUD reading) and on the watch list, not acknowledged (AI as Fiserv's own tool and a pace of change; `genai`, label only);
  CRYPTO company-acknowledged from the FY2025 10-K's stablecoin words and its own FIUSD, a net-zero factor pair (the V, MA and PYPL
  encoding, `crypto`, new in `build_fisv.py`); GLP1 and the others out of scope; Clover Capital, CashFlow Central, FIUSD and Project
  Elevate join the anachronism list; CHEAP 126, RICH 84, FAIR 48 of 258 dates (RICH on all of 2022, CHEAP on all of 2026); the adjusted
  EPS guides move 132 classes, the signals at BEAR 101, a five-year window 92; built in a new session without opening the 2008-2021
  outcomes or findings (retro/README.md, "FISV 2022-2026").
  CEG (Constellation Energy Corporation, Nasdaq: CEG, CIK 1868275), the eighty-second ticker, sits in `staging/retrospective/CEG` (from its 2022 listing: 2024-02-28 to 2026-12-11; 2008-01-04 to 2024-02-23 refused),
  set up as CHTR, FANG and MRNA were (a full-data batch: www.sec.gov and data.sec.gov served edgar.py's generic client name on
  2026-12-16): its fact sheet (`retro/facts/CEG.json`, generated by `retro/generators/ceg/gen_ceg.py`), gate builder (`retro/build_ceg.py`)
  and engine (`ceg_engine.py.tmpl`, the ETR engine with every threshold unset and placeholder signals; it refuses to run), and the builder
  refuses all 835 weekly dates of 2008-01-04 to 2023-12-29 with their reasons (`staging/retrospective/CEG/GATE.md`, 836 lines over five
  ranges). Exelon distributed CEG on 2022-02-01; Yahoo's CEG series starts with when-issued trading on 2022-01-19 and regular-way trading
  began on 2022-02-02, so 733 dates have no CEG close and 2 a when-issued close only (not read, the DOW rule); the symbol's earlier issuer,
  Constellation Energy Group, Inc. (NYSE: CEG, CIK 1004440), is another company, no row of its stock is in the series or used, and
  Exelon's and Exelon Generation's histories are not substituted (the CTVA and KMI rule). The 100 dates with a regular-way close have no
  full year of positive EPS of CEG's own shares: the information statements' 2018-2020 and the FY2021 10-K's 2019-2021 are Exelon
  Generation Company, LLC's, net income attributable to its membership interest with no per-share figure (Item 6 "Not Applicable"), the
  FY2022 10-K's and the Q4 2022 release's FY2022 is a loss ($(0.49) diluted), the information statements' pro forma EPS (2020 $1.68, the
  nine months of 2021 $(1.20)) is never used (the CTVA, CHTR, FANG and DOW rule), and the 2022-2023 quarters and year-to-date periods
  ($5.11 for the nine months of 2023) are not years (the CTVA 2017 rule); a trailing-twelve-month anchor, which would admit the 22 dates
  from 2023-08-04, is a new rule and the owner's call (the batch's deciding call), and counting the pro forma EPS would admit 3 dates
  (2022-02-04 to 2022-02-18); the FY2023 filings were not read, so the first buildable date was not determined; no print, guide, dividend,
  signal or theme event is transcribed; "Constellation Energy Corporation" and "Constellation Energy Generation" join the anachronism list;
  verbatim 64/64, forward references 0, self-text 0 misses, controls 14/14, firewall 18 cutoffs (0 earlier refusals change); any CEG
  profile in `data/business_profiles.json`, `scripts/quality_classify.py`, `reports/*.json` and any root signal model are 2026 analyses,
  never inputs; the AEP, D, PCG and VST batches are separate (retro/README.md, "CEG"). From 2024 (a full-data batch, `gen_ceg_2426.py`
  appending to the 2008-2023 sheet, every earlier fact asserted unchanged; CEG's last range): of 154 weekly dates, 2024-01-05 to 2026-12-11
  (the last complete week before the 2026-12-16 build), 146 are built from 2024-02-28 and 8 refused (2024-01-05 to 2024-02-23, the gate's
  2023 refusal), as the Q4 2023 release and the FY2023 10-K (both 2024-02-27) print the first positive year, FY2023 $5.01 diluted; the
  trailing-twelve-month and pro forma alternatives stay the owner's calls, not adopted (a TTM anchor would add the 8 dates); no Yahoo split;
  EPS GAAP diluted, as the Adjusted (non-GAAP) Operating Earnings also remove the unrealized fair value adjustments and the
  decommissioning-related activities, which recur (the NEE marks rule): FY23 $5.01, FY24 $11.89, FY25 $7.40, each kept by the one-off tests on
  its Q4 release's listed items; FY2022 ($(0.49), the first year with a per-share figure) excluded with the years before it, so the history,
  revenue, shares and the P/E window start with FY2023 (the bounds rule on the first dates); each 10-K reserves Item 6 and came the same day as
  its Q4 release; every EPS guide is adjusted operating earnings per share ($7.23-8.03 to $12.50-12.80), display only (`unused`), so the last
  full year's EPS stands; no revenue or margin guide, so BASE is the latest quarter's operating revenue growth plus the net buyback (Q1-Q3
  2026 +64%, +23%, +45% with Calpine); CEG's own signals chosen here (total nuclear generation, operating revenues, O&M lower-is-better, the
  operating and pre-tax margin changes) with rule T over the FY2021-FY2023 10-Ks' 2020-2023 changes (2019 the predecessor's statement in the
  FY2021 10-K, thresholds only), nuclear output rounded to a tenth (a whole percent puts all four at 0), through `ceg_engine.py.tmpl` (the MRNA
  engine copy, replacing the placeholder); DURABLE (no 10-K says cyclical), every live theme read on each 10-K's words and out of scope
  (`theme_reads`; ENERGY_TRANSITION: no reserves or refinery; GENAI: a cyber tool, data-center demand for its own output, its own tool),
  watch list empty; dividends $0.3525, $0.3878, $0.4265 a quarter; the Calpine merger (agreed 2025-01-13) text until its 2026-01-07 completion,
  then in the figures as published; "Crane Clean Energy Center" joins the anachronism list; RICH 84, FAIR 42, CHEAP 20 of 146 dates (RICH on all
  44 of 2024 at 33-57x FY23's $5.01); the adjusted EPS and guides as fields move 71 classes, the signals at BEAR 41, rule T without the 2019
  base 13; built in a new session without opening any CEG outcome (retro/README.md, "CEG 2024-2026").
  VST (Vistra Energy Corp., NYSE: VST, CIK 1692819), the eighty-first ticker, sits in `staging/retrospective/VST` (from its first positive full year: 2020-02-28 to 2026-12-11; 2008-01-04 to 2020-02-21 refused),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-16), set up as
  MRNA, CHTR and FANG were: its fact sheet (`retro/facts/VST.json`, generated by `retro/generators/vst/gen_vst.py`), gate builder
  (`retro/build_vst.py`) and engine (`vst_engine.py.tmpl`, the ETR engine with every threshold unset and placeholder signals; it refuses to
  run), and the builder refuses all 627 weekly dates of 2008-01-04 to 2019-12-31 with their reasons (`staging/retrospective/VST/GATE.md`,
  628 lines over four ranges). Vistra Energy is the company formed when the TCEH debtors of Energy Future Holdings emerged from Chapter 11 on
  2016-10-03 (fresh-start reporting); the Predecessor (TCEH) had no common shares, and no predecessor's history or price stands in (the KMI,
  CTVA, LYB, CHTR and DOW rule). Yahoo's VST series starts on 2016-10-05, so the 458 lines to 2016-09-30 have no close; the stock was quoted
  on the OTCQX U.S. market as VSTE from October 4, 2016 and listed on the NYSE as VST from 2017-05-10, and the OTCQX quotation counts as
  its own trading (the LYB and CHTR reading; moot, as no date passes either way); 11 dates to 2016-12-16 precede its first filing (the S-1
  of 2016-12-23); and no filing to 2019-12-31 prints a full year of positive EPS of Vistra Energy's own shares: the offering documents give
  the Predecessor's periods (no per-share figure) and the Successor's period from 2016-10-03 to 2016-12-31 ($(0.38), not a year: the CTVA
  2017 and CHTR 2009 rule), FY2017 is $(0.59) (the $451 million tax reform write-down and the coal retirement charge in; no per-share figure
  without them is published: Vistra's non-GAAP measures are Adjusted EBITDA and free cash flow) and FY2018 $(0.11) (its Ongoing Operations
  net income a loss too), and the pro forma figures, never used, are losses ($(0.02), $(1.50)); the 10-Qs' 2017 and 2019 income is in
  interim periods, not years, so a trailing-twelve-month anchor, which would admit 53 dates (2017-11-03 to 2018-02-23, 2019-05-03 to
  2019-12-31), is a new rule and the owner's call (the batch's deciding call); the FY2019 filings (2020-02-28) were not read, so the first
  buildable date was not determined; no print, guide, signal or theme event is transcribed; "Vistra Corp.", "Vistra Zero", "Energy Harbor"
  and "Vistra Vision" join the anachronism list; verbatim 78/78, forward references 0, self-text 0 misses, controls 21/21, firewall 0
  changes at 14 cutoffs; any VST profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` and any live
  model are 2026 analyses, never inputs; the AEP, D, PCG and CEG batches are separate (retro/README.md, "VST"). From 2020 (a full-data batch,
  `gen_vst_2023.py` appending to the 2008-2019 sheet, every earlier fact asserted unchanged): 209 dates, 2020-01-03 to 2023-12-29; 8 refused
  (2020-01-03 to 2020-02-21, on the FY2018 10-K's losses, every 2008-2019 refusal unchanged), 201 built from 2020-02-28, the Friday of the
  Q4 2019 release and the FY2019 10-K (both before the open), FY2019 $1.86 the first positive year; the `--ttm` alternative stays the owner's
  call, not adopted; the placeholder engine is replaced by `vst_engine.py.tmpl` (the DOW engine) with Vistra's own signals: Retail and
  generation (Ongoing Operations less Retail) Adjusted EBITDA growth, on a negative year-ago quarter's absolute value (the CAT rule), operating
  revenue growth, the operating and pre-tax margin changes, rule T on the Successor's 2018-2019 changes (two values, the bounds rule; the
  Dynegy merger in as published); four vintages (the FY2019-FY2022 10-Ks, each filed the morning of its Q4 release); GAAP diluted EPS (no
  figure excluding one-offs is published): FY19 $1.86 and FY20 $1.30 kept by the one-off tests on each Q4 release's listed reconciling items
  (hedge marks, the Tax Receivable Agreement and non-cash compensation recurring), FY2021 $(2.69) (Winter Storm Uri) and FY2022 $(3.26)
  losses, excluded ("ex-FY21 ex-FY22"); the history and window from 2019; each guidance reconciliation's consolidated net income range is a
  GAAP earnings guide (the KMI, TRGP, VMC and OKE rule, `ni_guides`): the midpoint less 4 x the latest print's quarterly cumulative preferred
  dividends (the TRGP 2018-2021 rule), over its diluted shares (FY20E $1.76-1.82, FY21E $1.41, FY22E $2.16-2.27, FY23E $2.36-5.88), a loss
  range leaving FY20's $1.30 (2021-04-26 to 2022-02-24, 2022-11-04 to 2023-02-28), the Q4 2020 release's "not able to reaffirm or adjust" words
  keeping the last range (`guide_words`); the releases print no EPS or shares, so each print takes them from the same-morning 10-Q or 10-K (the
  TRGP rule), Q1 2021 (no release) the 10-Q alone, the Q4 quarters the year less the nine months (and Q4 2022's Adjusted EBITDA likewise);
  no revenue or margin guide in numbers, so BASE is the latest quarter's revenue growth plus the buyback; dividends $0.135 to $0.213 a quarter;
  Vistra Corp. from 2020-07-02; repurchases, the Series A and B preferred stock and the pending Energy Harbor acquisition text only; DURABLE
  (the one "countercyclical" is its wholesale-retail hedge); ENERGY_TRANSITION on the watch list, company-acknowledged, on each 10-K's own
  lignite mines and climate risk factor (the SO rule, text only), EV, CRYPTO, CLOUD, GENAI and GLP1 out of scope on the 10-Ks' words; "Winter
  Storm Uri" joins the anachronism list; CHEAP 86, RICH 108, FAIR 7 of 201 dates; no earnings guide moves 47 classes, the signals at XBULL 45,
  FY2020 excluded 33, the preferred deduction 17; verbatim 333/333, model controls 66/66; built in a new session without opening any outcome
  (retro/README.md, "VST 2020-2023"). From 2024 (a full-data batch, `gen_vst_2426.py` appending to the 2008-2023 sheet, every earlier fact
  asserted unchanged; VST's last range): 154 dates, 2024-01-05 to 2026-12-11 (the last complete week before the 2026-12-16 build), none
  refused, no Yahoo factor; the FY2023-FY2025 10-Ks are three more vintages, each filed the evening of its Q4 release (counting from the
  next trading day, the week's model date; no year restated); GAAP diluted EPS, FY23 $3.58, FY24 $7.00 and FY25 $2.18 (its $808M of
  unrealized hedging losses in) each kept by the one-off tests on its Q4 release's listed lines (new: Winter Storm Elliott's PJM penalties,
  ERP costs and insurance income as one-offs, purchase accounting and decommissioning as recurring), FY2021-FY2022 still excluded; new: from
  2024 the 10-Q or 10-K comes after the close, the evening of the release or the next day, so its EPS and diluted shares count from its own
  date (n/r on 3 dates, the shares carried), and the GAAP earnings guides (each guidance reconciliation's consolidated net income less 4 x
  the quarterly preferred dividends) take the latest 10-Q or 10-K public on the guide's date (FY24E $4.68 to $7.23, the standalone range
  without the pending Energy Harbor used as published; FY25E $6.46 to $4.71; FY26E $9.08 to $11.62), the Vistra Vision noncontrolling
  interest left in (disclosed); the dividend from the 10-Qs and 10-Ks ($0.215 to $0.231); Energy Harbor (2024-03-01), the Vistra Vision
  minority interest, Lotus and Cogentrix in the figures as published, the completions closing the pending deals in the text
  (`completed_acquisition`, new); DURABLE; ENERGY_TRANSITION stays on the watch list (text only), GENAI out of scope on the 10-Ks' AI words
  (data-center load for its own output, a technology it adopts; `ai_quote`, the CEG reading, text only), GLP1 and the rest out of scope;
  RICH 117, CHEAP 20, FAIR 17 of 154 dates; no earnings guide moves 38 classes, the signals at BEAR 31, the preferred deduction 13;
  verbatim 257/257, controls 72/72, firewall 19 of 19 cutoffs; built in a new session without opening any outcome (retro/README.md,
  "VST 2024-2026").
  AEP (American Electric Power Company, Inc., NYSE: AEP, CIK 4904), the seventy-eighth ticker, sits in `staging/retrospective/AEP` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-16): the EIX builder for a utility holding
  company with ETR's Q4 extension (`build_aep.py`, `aep_engine.py.tmpl`, `retro/generators/aep/`); the 10-K and 10-Q are combined filings
  with the subsidiary registrants, and only the parent's consolidated figures and per-share data are read (each table asserted under the
  parent's own heading); prices as traded (Yahoo records no AEP factor; the builder refuses a date on or after one). EPS is the company's
  ongoing EPS ("earnings excluding special items") from 2002, each year from the latest release that prints it (2002 $2.86 to 2008 $3.24;
  every special item of 2002-2008 read as a one-off: exits and impairments of the non-core businesses, discontinued operations, accounting
  changes, the Texas and Virginia regulatory charges, the New Source Review and Tractebel settlements, the FERC SIA ruling), 2001 at GAAP
  $2.98 from continuing operations (no earlier release is filed); FY2000 ($0.55) is excluded by the AAPL FY2002 test (the COLI disallowance,
  the CSW merger costs and two write-downs, $559 million after tax against $302 million), taking the years before it, so the history and
  the P/E window start with FY2001; each Q4 release extends the history until its 10-K (`fy_actual`, 4 and 5 dates); current-FY EPS is the
  latest ongoing range's midpoint (AEP gives no GAAP equivalent: FY2007 $2.90-3.00 from the 8-K of 2007-10-09, FY2008 $3.10-3.30 then
  $3.15-3.25, FY2009 $3.00-3.40 from the 8-K of 2008-12-02, $2.75-3.05 from the 8-K of 2009-03-30, $2.90-3.05); no revenue or margin guide,
  so BASE is the latest quarter's revenue growth plus the buyback, read from the release's revenue to $0.1 billion until the 10-Q's (or for
  a Q4 the 10-K's quarterly) statement is public (`stmt`), the operating margin n/r before it (13 dates); signals Utility Operations'
  ongoing earnings and total domestic retail KWH (the releases' tables), revenue, the operating margin and ongoing EPS, rule T on the
  releases' and 10-Ks' 1997-2006 values as published (Utility from 2003, KWH from 2002); dividends from the 10-Qs; DURABLE (no 10-K says
  cyclical), no live theme; "AEP OnSite Partners", "Wind Catcher" and "North Central Wind" join the anachronism list; CHEAP 69, FAIR 20,
  RICH 16 of 105 dates; the signals at BEAR move 56 classes, FY1998-FY2000 kept at GAAP 49, GAAP throughout 43, FY2000 kept 36; verbatim
  179/179, controls 47 (6 inert, 0 earlier), leak scan 0, forward references 0, self-text 0 misses, firewall 0 changes at 20 cutoffs;
  any AEP profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input;
  the D, PCG, VST and CEG batches are separate (retro/README.md, "AEP"). From 2010 (a full-data batch, `gen_aep_1013.py` appending to
  the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the
  FY2009-FY2012 10-Ks are four more vintages, each holding the ten fiscal years to the latest one (new for AEP's vintages; the FY2000 note
  leaves with FY2001 from 2012-01-27, a builder change that moves no earlier model); EPS the company's ongoing EPS as decided in 2008 (2009
  $2.97, 2010 $3.03, 2011 $3.12, 2012 $3.09; GAAP from continuing operations before extraordinary items $2.97, $2.53, $3.25, $2.60), named
  "operating earnings" from the Q2 2012 release (the same measure, `measure` on a guide), every 2009-2013 special item read as a one-off
  (plant retirements and impairments, the Virginia carbon capture disallowance, the 2010 and 2012 restructurings, the 2011 Texas Supreme
  Court stranded-cost decision, the UK windfall tax items); each Q4 print extends the history until its 10-K (4, 4, 5 and 2 dates); the
  ongoing ranges' midpoints (FY2010 $2.80-3.20, then $2.95-3.05; FY2011 $3.00-3.20, then $3.07-3.17; FY2013 $3.05-3.25, then $3.15-3.25),
  and for FY2012 the 2011 releases' "2012 earnings midpoint estimate of $3.25" as a point on 4 dates (the Q4 2011 release's words text
  only, `eps_guide_words`), the 8-K of 2012-02-21's $3.05-3.25, then the Q1 2012 release's withdrawal ("not reaffirming", then "remains
  suspended"; `eps_guide_withdrawals`, new in `build_aep.py`), so FY11's $3.12 stands from 2012-04-20 to the Q4 2012 print; still no revenue
  or margin guide (BASE the latest quarter's revenue growth plus the buyback, the release's rounded revenue until the statement, 25
  dates); Transmission Operations a segment of its own from the Q1 2012 release, each print's Utility signal on its own two columns;
  dividends $0.41 to $0.49 a quarter from the 10-Qs; DURABLE; CLOUD (live 2012-10-30) read as out of scope, both live scopes quoted, no
  AEP 10-K containing cloud or offshore; no anachronism added; RICH 153, FAIR 33, CHEAP 23 of 209 dates (RICH on all 105 of 2012-2013);
  GAAP EPS throughout moves 91 classes, the signals at BEAR 56, at XBULL 38, no EPS guide 20, the FY2012 readings 0; a first-draft forward
  reference (the 2012 rename and later years' items in the FY2009-FY2011 vintages' note) was caught by `forward_refs.py` and fixed before
  any validation output; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "AEP 2010-2013"). From 2014 (a full-data batch,
  `gen_aep_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none
  refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more vintages (the ten fiscal years to the latest one); from the Q1 2014
  release every reconciliation also removes "Mark-to-Market Impact of Economic Hedging Activities", a recurring item (the NEE, WMB, VST and
  CEG reading), so the history is GAAP basic EPS from continuing operations from FY2014 (FY14 $3.34, then $3.24 with the barges
  discontinued; FY15 $4.17 on the Q4 print with the barge gain, then $3.59), 2013 and earlier keeping the company's operating figures (a
  seam), and every operating guide from that release is display only (`unused`, new in `build_aep.py`; the 'estimated earnings per share
  on a GAAP basis' of Q3 2016 to Q3 2017 reflect only special items recorded to date, the EIX `no_field` reading, shown as `gaap_quote`), so
  the last full year's EPS stands (FY13's $3.23, FY14's $3.34, FY15's $4.17 then $3.59), the Q4 2013 release's 2014 range ($3.20-3.40) the
  one field; FY2016 ($1.24; the $1,466.9M merchant generation impairment among $1,332.6M of net listed items against $610.9M) is excluded
  by the AAPL FY2002 test ("ex-FY16", `eps_excluded`, `fy_actual.excluded`); the prints' EPS is GAAP from Q1 2014 (`eps_basis`) and the
  Utility signal the two regulated utility segments (Vertically Integrated plus Transmission & Distribution Utilities) with their retail
  KWH, through `aep2_engine.py.tmpl` (the wording copy); dividends $0.50 to $0.59 from the 10-Qs; DURABLE; ECOMMERCE, STREAMING, OFFSHORE
  and CLOUD out of scope on each 10-K's words (`theme_reads`, new for AEP; the cloud only in ASU 2015-05), ENERGY_TRANSITION on the watch
  list from 2015-12-12 on "SWEPCo also owns and operates a lignite coal mining operation." and the CO2 risk factor (the SO encoding, text
  only); the Q3 2017 release's 2018 GAAP and operating $3.75-3.95 recorded, never current; RICH 207, FAIR 1 of 208 dates (14.4-21.5x
  against a 13.0-13.9x median); the MTM line as a one-off moves 12 classes, no other tested call more than 1; built in a new session
  without opening the 2008-2013 outcomes or findings (retro/README.md, "AEP 2014-2017"). From 2018: the FY2017-FY2020 10-Ks are four more vintages (the ten fiscal years to the latest one; 2008 leaves with the
  FY2018 10-K, so BEAR moves from 2009's -8.3%/yr to 2012's -1.0%/yr); GAAP basic EPS from continuing operations as decided in 2014, as
  every reconciliation still removes the recurring mark-to-market line (FY17 $3.89, FY18 $3.90, FY19 $3.89, FY20 $4.44; each kept by the
  AAPL FY2002 test and its mirror on its Q4 release's listed items, `one_off_tests`), FY2016 still excluded ("10-yr ex-FY16"); every
  operating EPS guide display only (`unused`), the Q4 2017 release's 2018 range too, though its headline says "GAAP and operating" (its
  guidance section reaffirms the operating range with no GAAP equivalent; a field, it moves no class), so the last full year's GAAP EPS
  stands on every date; the Q4 2017 and Q4 2018 prints extend the history until their 10-Ks, the Q4 2019 and Q4 2020 releases came the
  morning of theirs; the FY2020 10-K omits Item 6 and the quarterly data, so its vintage takes the statement of income's three years and
  the Q4 2020 quarter is the year less the Q3 2020 10-Q's nine months (the NEM and PCG reading); dividends $0.62 to $0.74 a quarter, from
  2019 from the 10-Qs' statements of changes in equity; NASDAQ: AEP from 2020-10-01 (the 8-K of 2020-09-15, `listings`); EV and CRYPTO
  read on each 10-K's words and out of scope (no 10-K names electric vehicles or crypto; the builder's theme check now accepts them),
  ENERGY_TRANSITION stays on the watch list on the lignite-mine sentence and the CO2 risk factor's new words (text only), DURABLE; no
  anachronism added; RICH 197, FAIR 11, CHEAP 1 of 209 dates (FAIR and CHEAP only in 2021, on FY20's $4.44 against a window median that
  rises from 13.4x to 17.5x); a five-year window moves 34 classes, every data signal at XBULL 25, every operating guide a field 23, FY2016
  kept 12, the mark-to-market line as a one-off 4; built in a new session without opening the 2008-2017 outcomes or findings
  (retro/README.md, "AEP 2018-2021"). From 2022 (a full-data batch, `gen_aep_2226.py` appending to the 2008-2021 sheet, every earlier
  fact asserted unchanged; AEP's last range): 258 dates, 2022-01-07 to 2026-12-11 (the last complete week before the 2026-12-16 build),
  none refused, no Yahoo factor; the FY2021-FY2025 10-Ks reserve Item 6 and print no quarterly data, so each vintage takes its statement
  of income's three years, the rest carried, and each Q4 quarter is the year less the Q3 10-Q's nine months; every Q4 release came the
  same day as its 10-K (the Q4 2023 pair after the close on 2024-02-26, counting from 2024-02-27), so no Q4 print extends a vintage; the
  8-K of 2023-05-26 recasts only the FY2022 balance sheets (no vintage, asserted); GAAP basic EPS from continuing operations as decided in
  2014, as every reconciliation still removes the recurring mark-to-market line (FY21 $4.97, FY22 $4.51, FY23 $4.26, FY24 $5.60, FY25
  $6.70, the last with the FERC NOLC Order's $480 million benefit; each kept by the one-off tests on its Q4 release's listed items), FY2016
  still excluded ("10-yr ex-FY16"); every operating EPS guide display only (`unused`, the 8-K of 2023-04-17's reaffirmation included), so
  the last full year's GAAP EPS stands on every date; from Q3 2022 the mark-to-market line also carries amounts in Vertically Integrated
  Utilities' column, the frozen Utility signal staying the segments' operating earnings (noted); dividends $0.78 to $0.95 a quarter from
  the 10-Qs; DURABLE; GENAI and GLP1 read on each 10-K's words and out of scope (AI a technology AEP adopts, cryptocurrency operations and
  data centers as load; the builder's theme check now accepts them), ENERGY_TRANSITION on the watch list on the FY2021-FY2022 10-Ks'
  lignite-mine sentence and out of scope from the FY2023 10-K, whose mining operator "previously sold" its lignite (the LYB business-exit
  reading, text only); no anachronism added; RICH 120, FAIR 95, CHEAP 43 of 258 dates; every data signal at BEAR moves 135 classes,
  every operating guide a field 131, the mark-to-market line as a one-off 125, FY2016 kept 121, FY2025 at the operating $5.97 41 (all of
  2026); built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "AEP 2022-2026").
  D (Dominion Resources, Inc., NYSE: D, CIK 715957; EDGAR's current name Dominion Energy, Inc.), the seventy-ninth ticker, sits in `staging/retrospective/D` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-16): the ETR
  machinery (`build_d.py`, `d_engine.py.tmpl`, `retro/generators/d/`); the 10-K is a combined filing with Virginia Electric and Power, so only
  the parent's consolidated figures and per-share data are read; Yahoo's 2-for-1 split of 2007-11-20 precedes every built date and is the
  `splits` record (per-share facts published before it halved by the shared on_basis helper, each history year by its own date; prices as
  traded), the 1992 split before every fact; EPS is the company's operating EPS (GAAP 'adjusted for certain items') where every item it
  excludes is a one-off (the ACN rule: 2000 $3.33 to 2007 $2.56 after the split, each from the latest Q4 release that prints it, FY2006
  restated to $2.53 by the Q4 2007 release, `restates`, new), GAAP for 1997-1999 (no operating figure in any filing; 1999 $2.81 before the
  extraordinary item from the FY2001 statement of income, not the selected data's $1.48 net income per share, 26 classes) and for 2008 ($3.16,
  equal to operating), as the operating measure from the Q1 2008 release leaves out Peoples' and Hope's own earnings (two gas distribution
  subsidiaries held for a pending sale, kept in continuing operations: the ETR 2004 and 2006 reading); no year near the one-off tests, so the
  window runs ten full years; current-FY EPS the latest operating range's midpoint (FY2008 $3.05-3.15 from 2008-01-31), FY2007 none (FY06's
  $2.58), and from the filings that state the Peoples and Hope exclusion for the year (`basis_statements`: the Q1 2008 release for 2008, the
  Q4 2008 release for 2009) no range gives a field, no GAAP range being published, so FY07's $2.56 stands for FY2008 from 2008-05-02 and FY08's
  $3.16 for FY2009 (the rollover rule; the batch's deciding call, 23 classes if the ranges are used as published); no revenue or margin guide,
  so BASE is the latest quarter's operating revenue growth plus the buyback (dilution from the 2000 CNG merger's shares); the prints' EPS
  operating where both quarters' items are one-offs (Q2-Q4 2007), reported otherwise; signals Dominion Generation's and the delivery and
  energy segments' operating earnings (Schedule 1), revenue, EPS and the operating earnings margin under rule T over 1997-2006 (the segments
  on the FY2003-FY2006 10-Ks' 2002-2006 changes); dividends $0.395 a quarter (the 8-K of 2007-10-29, after the split) and $0.4375 (the Q4 2008
  release); DURABLE (no 10-K says cyclical), no live theme (the greenhouse gas words stay in the "why"); "Atlantic Coast Pipeline",
  "Coastal Virginia Offshore Wind" and "Dominion Energy South Carolina" join the anachronism list; CHEAP 78, RICH 27 of 105 dates (RICH on
  January 2008 and 2008-05-02 to 2008-10-03, CHEAP on every date of 2009); the signals at BEAR move 49 classes, 1999 at $1.48 26, GAAP EPS
  throughout 24, the ranges as published 23; any D profile in `data/business_profiles.json`, `scripts/quality_classify.py`,
  `reports/*.json` and the root's live models is a 2026 analysis, never an input; the AEP, PCG, VST and CEG batches are separate
  (retro/README.md, "D"). From 2010 (a full-data batch, `gen_d_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted
  unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages (2008 on
  GAAP from continuing operations from each latest 10-K, Peoples then State Line, Salem Harbor, Brayton Point and Kincaid discontinued as
  published); each year's reconciliation read item by item from the releases' HTML: the decommissioning trusts' net gains read as a
  recurring mark (the NEE 2008-2009 reading) and the operating results of plants marketed for sale but kept in continuing operations
  (Kewaunee from Q1 2011, Brayton Point, Kincaid and Elwood, and the Q4 2012 release's combined plant rows) as a business's own results (the
  Peoples reading), so 2009 is GAAP ($2.46, $2.17 after the 8-K of 2010-02-26, then $2.13, $2.15), 2010 the operating $3.34 (its final list
  all one-offs, the $1.4 billion E&P gain among them; GAAP $5.02 moves 40 classes, the batch's largest EPS call), 2011 GAAP ($2.45, then
  $2.49), and 2012 ($1.01, then $0.57) excluded as distorted by the AAPL FY2002 test ($1,107M of listed one-offs against $581M;
  `eps_excluded` and `fy_actual.excluded`, new in `build_d.py`, "ex-FY12"); every guide an operating range, used until the year's first
  reconciliation with a recurring item (`basis_statements`, now computed: 2011, 2012 and 2013 from each Q1 release, none for 2010), then
  the last full year's EPS (the rollover rule); from Q3 2011 the releases print no revenue, so a print's revenue is its same-day 10-Q's and a
  Q4 print's the next 10-K's quarterly data from that date (`rev_later`, new), n/r before through `d2_engine.py.tmpl` (`nr_engine`), BASE
  from the latest quarter with public revenue; the 8-Ks of 2010-02-26 and 2011-02-14 revise a Q4 release's reported EPS (`revisions`,
  new); dividends $1.83 to $2.25 a year from the Q4 releases; CLOUD (live 2012-10-30) out of scope, no 10-K naming the cloud, DURABLE;
  "Greensville County Power Station" and "Dominion Energy Questar" join the anachronism list; RICH 173, CHEAP 20, FAIR 16 of 209 dates
  (RICH on all 141 from 2011-04-29); the signals at BEAR move 36 classes, operating EPS throughout 33; built in a new session without
  opening the 2008-2009 outcomes or findings (retro/README.md, "D 2010-2013"). From 2014 (a full-data batch, `gen_d_1417.py` appending
  to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused, no Yahoo factor; the
  FY2013-FY2016 10-Ks are four more vintages; each year's final reconciliation read item by item as before (the reconciliations are
  after-tax tables to Q1 2016 and pre-tax tables with a tax line from Q2 2016, read from the HTML), the trusts' net gains still a recurring
  mark and every other item a one-off (the ash pond closure charges, the Questar costs and the organizational design severance among them):
  2013 GAAP ($2.93, then $3.09 from continuing operations), 2014 $3.43, 2015 $3.44 and 2016 $3.80 operating (GAAP $2.24, $3.20, $3.44; the
  Q4 2016 release folds the 2016 trust gains, listed by the Q2 and Q3 releases, into other items, the 2010 reading: 6 classes); 2012 is
  re-tested on the FY2013 10-K's continuing $2.49 and kept (the WFC re-test, 2 classes); the operating guides used until each year's first
  reconciliation with trust gains (2016 from Q2 2016, 2017 from Q1 2017; none for 2014-2015), and the Q4 2014 release (after the close on
  Friday 2015-02-06, dated 2015-02-09) gives no 2015 range (an unfiled analyst meeting), so FY14's $3.43 stands to the Q1 2015 release; a
  print's revenue is the 10-Q's to Q1 2016 (from the 10-Q's own date when later, `rev_later`, n/r before) and the release's own statement
  from Q2 2016; Questar (completed 2016-09-16) in the figures as published, pro forma unused, so BASE carries its revenue in Q4 2016 to Q3
  2017 (BASE at 0% there moves all 17 non-RICH dates, the batch's largest call); the segments renamed Power Delivery, Power Generation and
  Gas Infrastructure from the Q2 2017 release, the same lines (`gen_label`, `segment_note`); Dominion Energy, Inc. from 2017-05-11
  (`company_names`, new in `build_d.py`); dividends $2.40, $2.59, $2.80, $3.02; DURABLE; every live theme read on each 10-K's words
  (`theme_reads`, the ETR encoding), ECOMMERCE and STREAMING out of scope, ENERGY_TRANSITION out of scope on the FY2013-FY2015 10-Ks (no
  reserves of its own, the Marcellus royalty interests no reserves stated) and on the watch list from the FY2016 10-K's Wexpro reserves
  (company-acknowledged, text only; the SO and NEE rule); "Dominion Energy Virginia", "Dominion Energy Midstream" and "Virginia Clean
  Economy Act" join the anachronism list; RICH 191, FAIR 16, CHEAP 1 of 208 dates (RICH on every date to 2017-01-27); a five-year window
  moves 25 classes, the signals at BEAR 17; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "D 2014-2017"). From 2018 (a full-data batch, `gen_d_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged):
  209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages (the FY2020 10-K
  restates 2016-2020 from continuing operations, the gas transmission and storage operations sold to BHE discontinued; 2016 keeps its
  operating $3.80, a seam); every year's reconciliation lists the decommissioning trusts' net gains or losses and from Q1 2020 the
  mark-to-market impact of economic hedging activities, both read as recurring marks, so every year is GAAP (FY17 $4.93, then $4.72 from the
  8-K/A of 2018-02-27 and $4.26 continuing; FY18 $3.74, then $3.19) and each year's operating guide is a field only to its Q1 release
  (`basis_statements`: FY18E $4.025, FY19E $4.225, FY20E $4.425, FY21E $3.85; the 8-K of 2020-07-06's revised 2020 range display only);
  FY2019 (the SCANA charges: $1,999M of listed items after tax against $1,448M) and FY2020 (continuing $1.82: operating $3.54 less $1.82 is
  $1.72 a share of items net of the trusts' and hedging marks' $0.54 of pre-tax gains; the batch's deciding call, the 10-K footnote's partial
  list would keep it, 0 classes) are excluded as distorted ("ex-FY19 ex-FY20"), so FY18's EPS anchors 2019-2021 once each guide is unused;
  each print's revenue from the release's own statement, SCANA (2019-01-01) and the BHE sale as published (BASE +11-33% on the SCANA
  quarters, 34 classes at 0%); from the December 2019 realignment the Generation signal reads Dominion Energy Virginia plus Contracted
  Generation (Contracted Assets from Q3 2020) and the delivery and energy line Gas Transmission & Storage plus Gas Distribution (Gas
  Distribution alone from Q3 2020), Southeast Energy and Dominion Energy South Carolina in neither (`gen_parts`, `infra_parts`, new in
  `build_d.py`; n/r instead moves 0 classes); the prints' EPS from continuing operations from Q3 2020 (`eps_scope`); dividends $3.34 from
  the Q4 2017 release, $3.67, $3.76 and $2.52 from the 10-Ks; EV and CRYPTO out of scope on the 10-Ks' words (the EV words Virginia Power's
  own charging pilot), ENERGY_TRANSITION still on the watch list on each 10-K's Wexpro words (text only); "Chesterfield Energy Reliability
  Center" joins the anachronism list; RICH 127, CHEAP 53, FAIR 29 of 209 dates (CHEAP on all 40 of FY17's $4.72 and all 12 of FY20E, RICH
  on all 52 of 2021); operating EPS throughout moves 81 classes, the guides used all year 65, the signals at BEAR 48; built in a new session
  without opening the 2008-2017 outcomes or findings (retro/README.md, "D 2018-2021"). From 2022 (a full-data batch, `gen_d_2226.py`
  appending to the 2008-2021 sheet, every earlier fact asserted unchanged; D's last range): 258 dates, 2022-01-07 to 2026-12-11 (the
  last complete week before the 2026-12-16 build), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks reserve Item 6, so each vintage
  takes its statement of income's three years and carries the rest (`carried_from`); the releases' reconciliation tables are read from their
  text rows (the HTML layouts vary), every block asserted to sum; every year's reconciliation still leaves the decommissioning trusts' and
  hedging marks out, and from the Q4 2024 release the pension and OPEB plans' mark-to-market, read as recurring too (decided here; the
  verdicts are the same either way), so each year is GAAP from continuing operations (FY21 $3.19, then $2.44; FY23 $2.48, then $2.40; FY24
  $2.20, then $2.09; FY25 $3.47), each faced with the AAPL FY2002 test and its mirror per share on its Q4 release's items, at both ends of
  the marks' unknown tax: FY2022 ($1.08, then $0.41 and $0.22; the Kewaunee sale, the impairments and retirements) excluded as distorted
  ("ex-FY19 ex-FY20 ex-FY22"; kept at GAAP, 58 classes, the batch's deciding call), so FY21's $3.19 stands through 2023 (no 2023 range: the
  business review); each year's operating guide is used to its Q1 release (`basis_statements`: FY22E $4.10, FY24E $2.745 from the investor
  meeting 8-K of 2024-03-01, FY25E $3.40 with RNG 45Z as published, FY26E $3.57), then the last full year's EPS; the gas distribution sales
  to Enbridge (2024) discontinued from the Q3 2023 release, the FY2023 10-K restating 2021-2023 (a seam); from the September 2023
  realignment Generation reads Dominion Energy Virginia plus Contracted Energy and the delivery and energy line has no successor, n/r
  through `d3_engine.py.tmpl` (`nr3_engine`, new); BASE the latest quarter's revenue growth plus the buyback; dividends $2.67 from each 10-K;
  the NextEra Energy merger (agreed 2026-05-15, pending on every date) text only (`pending_deals`, new); GENAI and GLP1 join the themes,
  out of scope on each 10-K's words (AI as cyber risk and load), ENERGY_TRANSITION on the watch list on the FY2021-FY2022 10-Ks' Wexpro words
  and out of scope from the FY2023 10-K (Wexpro under sale, then sold to Enbridge; text only); no anachronism added; RICH 131, CHEAP 120,
  FAIR 7 of 258 dates (CHEAP on all 52 of 2023); operating EPS throughout moves 83 classes, the guides used all year 64, the signals at BEAR
  56, a five-year window 56; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "D 2022-2026").
  PCG (PG&E Corporation, NYSE: PCG, CIK 1004980), the eightieth ticker, sits in `staging/retrospective/PCG` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-16): the EIX machinery (`build_pcg.py`,
  `pcg_engine.py.tmpl`, `retro/generators/pcg/`); the 10-K is combined with Pacific Gas and Electric Company, so PG&E Corporation's
  consolidated figures and per-share data are used, the Utility's own securities never priced; prices as traded (Yahoo's PCG series has no
  split or distribution factor; the builder refuses any). EPS is diluted EPS (the company's measure) at its earnings from operations per
  share where every item impacting comparability is a one-off (the ACN rule: 2004 $2.12 against GAAP $8.97, the Chapter 11 settlement
  regulatory asset gain and the bankruptcy-era interest and costs read as one-offs; 2005 $2.34, 2006 $2.57, 2007 $2.78, 2008 $2.95 without
  the 2001-2004 tax settlement), GAAP from continuing operations for 2001-2003 ($2.80, $4.49, $1.92), whose earnings from operations leave out
  headroom, a recurring result of the frozen-rate years (the ETR 2004/2006 and NEE/PEP core rule); FY2000 ($(9.49)) is a loss and takes the
  years before it, so the history and the P/E window start with FY2001, and the energy crisis and Chapter 11 years' prices set the BEAR P/E
  (4.0-4.4x) on every date; no Q4 print extends a vintage (each 10-K public by the first weekly date after its release; the Friday Q4 2007
  release dates its own week), the Q4 quarters the year less the Q3 release's nine months (`figures_source`); current-FY EPS the midpoint of
  the earnings-from-operations range (FY2007 $2.70-2.80, FY2008 $2.90-3.00, FY2009 $3.15-3.25), the GAAP ranges display only; no revenue or
  margin guide, so BASE is the latest quarter's revenue growth plus the buyback (-8% to -12% in 2009, commodity pass-through); signals the
  Utility's earnings from operations, electric revenue, revenue, the operating margin and EPS from operations under rule T over 1997-2006
  (the crisis, recovery and settlement years in, as published); dividends $0.36, $0.39 from the Q4 2007 release, $0.42 from Q1 2009;
  DURABLE, no live theme; "San Bruno", "Public Safety Power Shutoff", "Camp Fire", "Tubbs Fire", "Kincade Fire", "Fire Victim Trust",
  "Dixie Fire" and "Pacific Generation" join the anachronism list; RICH 63, FAIR 40, CHEAP 2 of 105 dates (AVOID 86); the 2001-2003 years out
  of the window moves 93 classes, the series' largest call, GAAP throughout 98, FY2004 excluded 92; verbatim 223/223, controls 46 (0 earlier),
  leak scan 0, forward references 0, firewall 0 changes at 11 cutoffs; the AEP, D, VST and CEG batches are separate; any PCG profile in `data/business_profiles.json`,
  `scripts/quality_classify.py` and `reports/*.json` is a 2026 analysis, never an input (retro/README.md, "PCG"). From 2010 (a full-data
  batch, `gen_pcg_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31,
  none refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages (the ten fiscal years to the latest one: FY2001 and the
  FY2000 note leave with the FY2011 10-K, 2002 with the FY2012 10-K); EPS at the company's earnings from operations as decided in 2008
  (2009 $3.21, 2010 $3.42, 2011 $3.58, 2012 $3.22; GAAP $3.20, $2.82, $2.10, $1.92), the San Bruno accident's claims and the natural gas
  matters that follow it (unrecovered pipeline safety work the company calls extraordinary, third-party claims, penalties, disallowed
  capital, insurance recoveries) and the Hinkley environmental-related costs read as listed one-offs, as 2009's accelerated gas system work
  was (the batch's deciding call: as recurring, 28 classes); the Q4 2009 release (Friday 2010-02-19, its 10-K after that day's close)
  extends the FY2008 vintage on one date (`fy_actual`, new in `build_pcg.py`); the EFO ranges' midpoints (FY2010 $3.35-3.50, FY2011
  $3.65-3.80 then $3.45-3.60, FY2012 $3.10-3.30, FY2013 $2.55-2.75), the GAAP ranges shown only, a quotation cut before a later year's
  range; no revenue or margin guide (BASE the latest quarter's revenue growth plus the buyback, the share issuance negative); the Utility's
  earnings from operations n/r from the Q1 2013 release (scored at BASE); the dividend $0.455 a quarter from the Q4 2009 release; DURABLE,
  CLOUD out of scope (no 10-K contains the word cloud); nothing added to the anachronism list; RICH 181, FAIR 28 (2011-08-05 to
  2012-02-10) of 209 dates; the 2001-2003 years out of the window move 128 classes, GAAP throughout 48; built in a new session without
  opening the 2008-2009 outcomes or findings (retro/README.md, "PCG 2010-2013"). From 2014 (a full-data batch,
  `gen_pcg_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none
  refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more vintages (the annual report inside the 10-K from FY2014; the 10-K/A of
  2015-02-18 adds exhibits only), the ten fiscal years to the latest one, so every year is from operations (2003 and FY2004's $2.12 leave);
  EPS at the company's earnings from operations as decided in 2008 (2013 $2.72, 2014 $3.50, 2015 $3.12, 2016 $3.76; GAAP $1.83, $3.06,
  $1.79, $2.78), the natural gas matters and the CPUC's San Bruno penalties, the Butte fire's costs net of insurance (read as the San Bruno
  claims were, the batch's deciding call), the GT&S capital disallowance and revenue timing (2015's revenue recorded in 2016), the Diablo
  Canyon disallowance and a derivative litigation benefit all read as listed one-offs; the Q4 2013 and Q4 2014 releases give no range for
  the year in words (`guide_words`, new in `build_pcg.py`, text only), so FY13's $2.72 and FY14's $3.50 stand to the Q3 2014 and Q1 2015
  ranges; the EFO ranges' midpoints (FY2014 $3.45-3.55; FY2015 $3.50-3.70, $2.90-3.10, $3.00-3.10; FY2016 $3.65-3.85; FY2017 $3.55-3.75,
  the Q3 2017 range with its stated wildfire assumption as published), the GAAP ranges shown only; from Q1 2017 the tables run from GAAP
  to EFO (read in either order); no revenue or margin guide (BASE the latest quarter's revenue growth plus the buyback); the Utility's
  figure n/r throughout; each Q4 release's 10-K public by the first weekly date (no `fy_actual`); the Friday Q3 2016 release dates its own
  week; dividends $0.49 (8-K of 2016-05-23), $0.53 (8-K of 2017-05-31, from 2017-06-01) and nil from the 8-K of 2017-12-20's suspension
  (from 2017-12-21), the FY2017 guide standing as no filing withdraws it; DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION join
  OFFSHORE and CLOUD, each read on the vintage 10-K's words (`theme_reads`, new, text only: no e-commerce or streaming words, the FY2015-
  FY2016 cloud words an accounting standard, no reserves or refinery), the watch list empty; "Butte fire" and "Northern California
  wildfires" join the anachronism list; RICH 195, CHEAP 8, FAIR 5 of 208 dates (CHEAP and FAIR only from the Q3 2014 range to 2015-02-06);
  GAAP throughout moves 25 classes, the items as recurring 24, no EPS guide 16, the Butte fire alone 0; built in a new session without
  opening the 2008-2013 outcomes or findings (retro/README.md, "PCG 2014-2017"). From 2018 (a full-data batch, `gen_pcg_1821.py` appending
  to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the
  FY2017-FY2020 10-Ks are four more vintages (the FY2020 10-K's Item 6 "Not applicable.", so three statement years, the rest carried; the
  Part III 10-K/As no vintage); EPS at the company's earnings from operations as decided in 2008 (2017 $3.68, 2018 $4.00 against GAAP
  $(13.25), 2019 $3.93 as non-GAAP core earnings, the same measure renamed, against GAAP $(14.50)), the 2017 and 2018 wildfires' claims,
  the Chapter 11 costs and the enhanced electric asset inspections read as listed one-offs (the San Bruno, Butte fire and 2009 gas work
  readings); from the Q2 2020 release the non-core items hold the amortization of the Wildfire Fund contribution, which recurs (the EIX 2019
  reading), so the prints' EPS is GAAP (`eps_basis`, through `pcg2_engine.py.tmpl`, the GAAP-worded copy) and FY2020 ($(1.05)) is a GAAP
  loss, excluded ("ex-FY20", `eps_excluded`); no EPS range for 2018-2020 until the Q2 2020 release (words, `guide_words`), so FY17's $3.68,
  FY18's $4.00 and FY19's $3.93 stand; from then the GAAP range is the year's guide (`gaap_guides`, the SPGI, SYK and UNH rule) and the
  core range shown only (`core_guides`), a loss midpoint giving no field (the LLY 2008 rule): FY21E $0.14 and $0.08 on 27 dates of
  2021-04-30 to 2021-10-29, FY19's $3.93 otherwise; the Q3 2019 release read from its slides' text layer (`trow`), the Q1 2020 8-K/A's
  revised statement asserted equal; no dividend (suspended from Q4 2017); DURABLE; EV and CRYPTO join the themes read on each 10-K's words,
  all out of scope (EV as load an electric utility serves), the watch list empty; no anachronism added; CHEAP 146, RICH 60, FAIR 3 of 209
  dates (CHEAP on every date of 2018-11-16 to 2021-04-23 at 1.2-7.2x FY17's to FY19's per-share earnings on the old share count, RICH on
  the 27 GAAP-guide dates at 66-149x); the Wildfire Fund amortization as a one-off moves 34 classes, the 2011-2019 non-core items as
  recurring 33, the GAAP ranges unused 27; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md,
  "PCG 2018-2021"). From 2022 (a full-data batch, `gen_pcg_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted
  unchanged; PCG's last range): 258 dates, 2022-01-07 to 2026-12-11 (the last complete week before the 2026-12-16 build), none refused,
  no Yahoo factor; the FY2021-FY2025 10-Ks are five more vintages (Item 6 "Not applicable." then "[RESERVED]", so three statement years
  each, the rest carried; no year restated), the ten fiscal years to the latest one; GAAP still, as every reconciliation and guidance table
  keeps the Wildfire Fund amortization among the non-core items: FY2021 ($(0.05)) a loss, excluded like FY2020 ("ex-FY20 ex-FY21"), FY22
  $0.84, FY23 $1.05, FY24 $1.15 and FY25 $1.18 kept by the one-off tests on each Q4 release's non-core items less the amortization (none
  near either test); the GAAP ranges' midpoints are the guide (FY2022 $0.89-1.23 to FY2025 $1.26-1.32), the investor presentation 8-K of
  2023-11-28's narrowed FY2023 $1.04-1.08 included (read from its slides' text layer), the core ranges shown only; from the Q3 2025
  release the releases guide core EPS only ("unable to provide GAAP guidance", `guide_words`), so the Q2 2025 GAAP range stands for 2025
  (the UNH 2016 and MMM 2022 reading) and FY2026 has no field, FY25's $1.18 standing; releases after the close from Q4 2022 (each counting
  from the next trading day, a Thursday); no revenue or margin guide (BASE the latest quarter's revenue growth plus the buyback); the
  Utility's figure n/r; the dividend reinstated at $0.01 a quarter from the FY2023 10-K, $0.025 from the 8-K of 2024-12-02, $0.05 from the
  FY2025 10-K; DURABLE; GENAI (AI named only among cybersecurity risks, data centers as load) and GLP1 out of scope with the other live
  themes on each 10-K's words (`theme_reads`), the watch list empty; "Mosquito Fire" joins the anachronism list; RICH 218, CHEAP 26, FAIR 14
  of 258 dates (the window's 10th percentile 4.9x on the bankruptcy-era prices and the old share count's per-share earnings); the pre-2022
  per-share years out of the window move 118 classes, a five-year window 68, the GAAP ranges unused 41, the amortization as a one-off 18;
  built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "PCG 2022-2026").
  WEC (Wisconsin Energy Corporation, NYSE: WEC, CIK 783325), the eighty-eighth ticker, sits in `staging/retrospective/WEC` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-16): the AEP
  machinery (`build_wec.py`, `wec_engine.py.tmpl`, `retro/generators/wec/`) for the holding company of Wisconsin Electric and Wisconsin Gas
  (We Energies), Edison Sault and We Power, its consolidated figures and per-share data read, the subsidiaries' securities never priced;
  the Point Beach sale (closed 2007-09-28, its deferred gain returned to customers, the 'Amortization of Gain' line inside operating income)
  as published; prices as traded (Yahoo's 2011-03-02 two-for-one split undone, x2; the 1992 split precedes every window; the builder refuses
  a date within ten years after any other factor). EPS is diluted EPS, each year from the latest filing that reports it (1997-2000 on net
  income with the manufacturing business, 2001 on from continuing operations: seams as published), at the company's adjusted EPS from
  continuing operations for 2004-2006 (2004 $2.13 without the debt redemption and severance costs, 2005 $2.42 and 2006 $2.58 without the
  state tax loss reversals and the Guardian gain; GAAP $1.84, $2.56, $2.64; the ACN rule), GAAP otherwise (1997 $0.54 to 2003 $1.70, 2007
  $2.84, 2008 $3.03), the Q4 2003 release's adjusted 2002-2003 on an earlier basis unused (33 classes the other way); no year meets the
  one-off tests (1997's write-offs, 2000's merger costs and 2002's non-utility charge each under half the year), so the history and the P/E
  window run the full ten years and BEAR is 2000's -29.1%/yr on every date (2000 excluded: 19 classes, 73 tiers); each Q4 release extends
  the history until its 10-K (`fy_actual`, 3 dates each); current-FY EPS is the latest range's midpoint (FY2007 none in a filing, so FY06's
  $2.58; FY2008 $2.80-2.90 from the 8-K of 2008-01-18; FY2009 none until the Q2 2009 release's $3.05-3.15 'remains', so FY08's $3.03 for 25
  dates, then $3.12-3.17 from the 8-K of 2009-12-22; its 2010 range recorded, never current); no revenue or margin guide, so BASE is the
  latest quarter's revenue growth from the release's income statement plus the buyback; signals electric MWh sales (the 10-Q's electric
  utility table, a Q4 the 10-K's year less the nine months, from its own date, n/r before), revenue, the operating and pre-tax margins and
  EPS (Q4 2006's and Q2 2009's quarters at the company's figures without a listed item), rule T over 1997-2006 (the operating margin from
  1998, the pre-tax margin from 1999, the first changes the statements print on the later presentation); dividends from each release's
  quarter ($0.25, $0.27, $0.3375); DURABLE (each 10-K's one 'cyclical' is the real estate investments'), no live theme; "WEC Energy Group"
  and "Badger Hollow" join the anachronism list; RICH 65, FAIR 35, CHEAP 5 of 105 dates; the signals at BEAR move 40 classes, at XBULL 31;
  verbatim 194/194, controls 41 (3 inert, 0 earlier), leak scan 0, forward references 0, self-text 0 misses, firewall 0 changes at 20
  cutoffs; any WEC profile in `data/business_profiles.json`, `scripts/quality_classify.py`, `reports/*.json` and any root signal model is a
  2026 analysis, never an input; the D, DTE, DUK, EXC, PEG and SRE batches are separate (retro/README.md, "WEC"). From 2010 (a full-data batch, `gen_wec_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted
  unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused; the FY2009-FY2012 10-Ks are four more vintages (each year from the latest
  filing that reports it, the years before 2009 restated without Edison Sault, sold in May 2010 and discontinued from the Q2 2010 release, as
  published); GAAP diluted EPS from continuing operations (2009 $3.20, then $3.19; 2010 $3.84; 2011 $2.18 and 2012 $2.35 after the split),
  2004-2006 at the company's adjusted figures as decided in 2008, no release of the range listing a one-off; the 2-for-1 split (Yahoo's
  factor of 2011-03-02) is the `splits` record of the 8-K of 2011-01-21 (build_unp's shared `on_basis`, each vintage year by its own
  `eps_published` and `shares_published`; the builder restates the EPS guides and the GAAP figures shown too; prices as traded), the builder
  accepting a factor in the window only with its record; current-FY EPS the latest range's midpoint, now including the Item 7.01 investor
  presentations' consolidated totals from the presentation that first states each new range (decided here; FY2011 $4.10-4.20, then $2.05-2.10
  to $2.13-2.16 after the split; FY2012 $2.24-2.29 to $2.31-2.33; FY2013 $2.38-2.48 to $2.43-2.48; unused, 18 classes); no revenue or margin
  guide (BASE the latest quarter's revenue growth plus the buyback); dividends from the filing that first states each rate, the 8-Ks of
  2011-01-21 ($0.52 pre-split) and 2013-07-19 ($0.3825) declaring two (`declared`, in force over the next 10-K's year); BEAR -27.3%/yr from
  2010-02-03 and the 0% cap from 2012-02-03; DURABLE; CLOUD (live 2012-10-30) out of scope, no FY2009-FY2012 10-K containing cloud or offshore
  (`cloud_words`, text only); no anachronism added; RICH 88, FAIR 75, CHEAP 46 of 209 dates (RICH on all 49 of FY13E); the signals at BEAR
  move 121 classes, no EPS guide 111, a five-year window 62; built in a new session without opening the 2008-2009 outcomes or findings
  (retro/README.md, "WEC 2010-2013"). From 2014 (a full-data batch, `gen_wec_1417.py` appending to the 2008-2013 sheet, every earlier fact
  asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more vintages;
  WEC Energy Group, Inc. from the closing 8-K of 2015-06-29 (`company_names`), NYSE: WEC throughout; the Integrys acquisition (agreed
  2014-06-22) text while pending (`pending_deals`, `deal_closings`), then in the figures as published (its revenues, shares and WPS's MWh);
  EPS at the company's figure excluding only listed one-offs as decided in 2008 (2013 GAAP $2.51; 2014 $2.65 without the Integrys
  acquisition costs; 2015 GAAP $2.34, then $2.64 from the Q4 2016 release that first prints it, `fy_actual.restates`; 2016 $2.97), the
  stand-alone and legacy figures refused as leaving out Integrys's own results; the presentations' and releases' EPS ranges as before
  (FY2014 $2.53-2.63, $2.58-2.64; FY2016 $2.88-2.94; FY2017 $3.06-3.12), the stand-alone FY2015 $2.67-2.77 used to the close and given no
  field from it (`guide_basis_ends`, the D 2008 basis rule), so FY14's $2.65 stands; no revenue or margin guide, so BASE is the latest
  quarter's revenue growth plus the buyback (+51% to +64% on the four Integrys quarters); dividends $0.39 to $0.52 from the filing that first
  states each rate (presentations and the FY2014 10-K included); DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's
  words and out of scope (no reserves, mine or refinery of its own; the GHG risk factor quoted, `theme_reads`, text only); no anachronism
  added; RICH 141, CHEAP 64, FAIR 3 of 208 dates; BASE at 0% on the Integrys quarters moves 51 classes (every CHEAP date of 2015-11-05 to
  2016-10-21), the signals at BEAR 53; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md,
  "WEC 2014-2017"). From 2018 (a full-data batch, `gen_wec_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted
  unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages (each
  still prints its five-year selected data); EPS at the company's figure excluding only listed one-offs as decided in 2008: 2017 the Q4 2017
  release's $3.14 without the Tax Cuts and Jobs Act's $0.65 deferred tax remeasurement benefit (GAAP $3.79; 11 classes, the batch's EPS
  call), 2018 $3.34, 2019 $3.58 and 2020 $3.79 GAAP (no release lists a one-off), the Q4 2017 and Q4 2018 quarters at the reconciliation's
  figures; BEAR 2015's -0.4%/yr on every date; the EPS ranges and points of every release (FY2018 $3.26-3.30, then $3.32; FY2019 $3.48-3.52
  to $3.51-3.53; FY2020 $3.71-3.75, standing through COVID-19, then $3.74-3.76; FY2021 $3.99-4.03, first in the investor presentation of
  2020-12-08, to $4.05-4.07), "top end of the range" words keeping the range; no revenue or margin guide, so BASE is the latest quarter's
  revenue growth plus the buyback (Q1 2021's +27.6%, February 2021's gas costs, carries every CHEAP and FAIR date of 2021: 10 classes at 0%);
  dividends $0.5525 to $0.6775 from the presentations' 'Annualized based on 1st quarter ... dividend', the 'planning to raise' sentences
  intentions; DURABLE; EV and CRYPTO join the themes read on each 10-K's words, all out of scope, the cloud words quoted as an accounting
  standard and the company's own hosted service contracts (`theme_reads`, `cloud_words`, text only); "ESG Progress Plan" joins the
  anachronism list; RICH 197, CHEAP 8, FAIR 4 of 209 dates; the signals at XBULL move 17 classes, a five-year window 13; built in a new
  session without opening the 2008-2017 outcomes or findings (retro/README.md, "WEC 2018-2021"). From 2022 (a full-data batch, `gen_wec_2226.py`
  appending to the 2008-2021 sheet, every earlier fact asserted unchanged; WEC's last range): 258 dates, 2022-01-07 to 2026-12-11 (the
  last-date rule), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks reserve Item 6, so each vintage takes its income statement's
  three years and carries the rest (`statement_years`, `carried_from`; no year restated); EPS at the company's figure excluding only
  listed one-offs as decided in 2008: 2021 $4.11 and 2022 $4.45 GAAP, 2023 $4.63 without the $0.41 impairment of the Peoples Gas capital
  costs the ICC disallowed (GAAP $4.22), 2024 $4.88 without the $0.06 QIP rider disallowance (GAAP $4.83), 2025 $5.27 without the $0.46
  charge of the QIP and UEA riders settlement (GAAP $4.81): three Illinois charges in three years read as listed one-offs, the batch's
  deciding call (GAAP moves 16 classes); the quarters at the releases' adjusted figures where printed; the EPS ranges' midpoints, the
  adjusted range where a filing gives both (the 8-Ks of 2024-01-08 and 2026-01-05, the Q3 2024 release; `basis`, a guide's own field,
  new in `build_wec.py`), FY2023-FY2026 each first in an investor presentation, FY2024 none for three weeks after the Q4 2023 release
  (FY23's $4.63 stands); no revenue or margin guide, so BASE is the latest quarter's revenue growth plus the buyback (the gas cost
  pass-through in it: 64 classes at 0%); dividends $0.7275 to $0.9525 a quarter from the Q4 releases' declaration sentences; DURABLE;
  GENAI and GLP1 join the themes read on each 10-K's words, all out of scope (AI a technology it adopts, data centers load; the EV
  charging pilots its own; the FY2022 10-K's "offshore pipelines" gas supply; `theme_reads`, text only); "VLC Tariff" joins the
  anachronism list; RICH 152, CHEAP 102, FAIR 4 of 258 dates; the signals at XBULL move 135 classes, at BEAR 102, a five-year window 61;
  built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "WEC 2022-2026").
  DTE (DTE Energy Company, NYSE: DTE, CIK 936340), the eighty-third ticker, sits in `staging/retrospective/DTE` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-16): the D machinery (`build_dte.py`,
  `dte_engine.py.tmpl`, `retro/generators/dte/`) for the holding company of Detroit Edison (an electric utility) and MichCon (a gas utility)
  with non-utility businesses; DTE Energy's consolidated figures and per-share data are used; prices as traded (Yahoo's one factor,
  1175:1000 on 2021-07-01, the DT Midstream spin-off, follows every built date and is undone; the builder refuses a date on or after an
  unencoded factor). Synthetic fuel (Section 29 credits, through 2007) is a business with recurring results, so it enters each year as each
  filing reports it: in continuing operations to the FY2006 10-K, discontinued from the Q4 2007 release and the FY2007 10-K, which restate
  2003-2007, 1998-2002 keeping it (a seam, as published). EPS is GAAP diluted EPS from continuing operations, each year from the latest
  filing that reports it, except 2006 $2.89, 2007 $2.82 and 2008 $2.90 at the company's operating EPS on the synthetic-fuel-free basis,
  whose excluded items are all one-offs (the Antrim and Barnett sales, impairments, disallowances, reserves, the Performance Excellence
  Process costs; the ACN rule); the earlier operating figures also remove synthetic fuel's oil-hedge marks and, without synthetic fuel, a
  business then in continuing operations (the ETR 2004/2006 and D 2008 readings), so the FY2006 vintage is GAAP throughout (2006 $2.45)
  and the later vintages carry 2003-2005 at the restated $1.63, $1.53, $1.55; no year near the one-off tests (2001's merger line $(204)
  million against $332 million), so the window runs ten full years; every release after the close (the Q2 2007 one before the open), so
  each counts from the next trading day, three from a Friday dated that Friday; a Q4 print's year extends the history until the 10-K with
  the year it restates (`fy_actual`, `restates`: FY2006 at $2.89, FY2007's revenue); current-FY EPS the latest operating range's midpoint
  (FY2008 $2.70-3.10, then $2.80-3.20; FY2009 $2.75-3.05, then $3.20-3.40 from the 8-K of 2009-10-19), the 2007 ranges 'excluding synthetic
  fuels' display only by a dated `basis_statements` record (the D encoding), so January 2008 takes FY06's $2.45; no revenue or margin guide
  (BASE the latest quarter's revenue growth plus the buyback); the quarterly EPS signal diluted EPS from continuing operations as reported
  (the quarterly operating figures normalize the tax rate across quarters); signals the Electric Utility segment's reported earnings,
  Detroit Edison's electric sales (GWh), revenue, EPS and the operating margin under rule T over 1997-2006 (the segment and sales on the
  FY2005-FY2006 10-Ks' 2004-2006, the bounds rule); dividend $0.53 a quarter; DURABLE (no 10-K says cyclical), no live theme; "DTE Electric
  Company", "DTE Gas Company", "DT Midstream" and "DTE Vantage" join the anachronism list; CHEAP 92, RICH 10, FAIR 3 of 105 dates (RICH on
  FY06's $2.45 to 2008-03-07, CHEAP from the FY2007 10-K, whose restated 2003-2005 lift the window's median from 14.0x to 16.3x); 2003-2005
  kept with synthetic fuel moves 49 classes (the batch's deciding call), the signals at BEAR 41, no EPS guide 19, GAAP throughout 12;
  verbatim 209/209, controls 45/45 (5 inert), leak scan 0, self-text 0 misses, firewall 0 changes at 14 cutoffs; the root `dtegy_signal_model.py`
  is Deutsche Telekom (Xetra: DTE), and any DTE profile in `data/business_profiles.json`, `scripts/quality_classify.py` and
  `reports/*.json` is a 2026 analysis, never an input; the D, DUK, EXC, PEG, SRE and WEC batches are separate (retro/README.md, "DTE").
  From 2010 (a full-data batch, `gen_dte_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates,
  2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages (the ten fiscal years to the
  latest one; the FY2012 10-K restates 2008-2012 without the unconventional gas business, sold in 2012 and discontinued from the Q4 2012
  release); every adjustment the sixteen releases list is read as a one-off (the Chrysler and GM bad debt reserves, the Detroit Thermal
  settlement, the Performance Excellence Process deferral, the Fermi 1 asset retirement obligation, the Michigan Corporate Income Tax
  enactment, the coke oven gas, coal terminal and petroleum coke items, discontinued operations), so every year is the company's
  operating EPS (2009 $3.30, 2010 $3.60, 2011 $3.73, then $3.75 restated by the Q4 2012 release, 2012 $3.94; FY2008 restated to $2.89 by the
  Q4 2009 release, `restates`) and every operating range is a usable guide (FY2010 $3.35-3.75 to $3.50-3.70, FY2011 $3.40-3.70 to
  $3.50-3.70, FY2012 $3.65-3.95 to $3.80-4.00, FY2013 $3.85-4.15 to $3.95-4.15, the analyst day 8-K of 2013-05-01 included); 2009-2010 keep
  their operating figures with the unconventional gas business (a seam); the November early outlooks for the next year are never current,
  unencoded; releases before the open from Q3 2010 (seven Friday prints date their own day), only the Q4 2010 print extends the history before
  its 10-K; DTE Electric from the Q4 2012 release (`segment_label`, `utility_name`), the 2012 sales analyses' year-ago total without the
  terminated wholesale contract (`gwh_note`); dividends $0.53 to $0.66 a quarter; DURABLE, CLOUD out of scope (no FY2011-FY2012 10-K contains
  "cloud", `theme_note`); CHEAP 101, FAIR 86, RICH 22 of 209 dates; the 2003-2005 synthetic-fuel seam decided in 2008 moves 184 classes, a
  five-year window 187, the signals at BEAR 133, GAAP throughout 44; built in a new session without opening the 2008-2009 outcomes or
  findings (retro/README.md, "DTE 2010-2013").
  From 2014 (a full-data batch, `gen_dte_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates,
  2014-01-10 to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more vintages (no year restated), each accepted
  during the session of its Q4 release's day, so no Q4 print carries its year; from the Q4 2013 release the company's operating earnings
  also exclude "certain mark-to-market adjustments" (the Energy Trading accounting timing of mark to market, a recurring mark: the D, AEP
  and PEG reading), so 2013 on are GAAP diluted EPS (FY13 $3.76, FY14 $5.10, FY15 $4.05, FY16 $4.83; each kept by the one-off tests on its
  listed items, the Shenango closure among them), 2006-2012 keeping the operating figures (a seam), and each year's operating range is a
  field only to its Q1 release (`basis_statements` with `what`, the D computed rule: FY14E $4.30, FY15E $4.60, FY16E $4.925, FY17E $5.305 on
  10-11 dates each), then the last full year's GAAP EPS; the three 8-Ks that change a range (2014-12-09, its quote cut before the next
  year's early outlook; 2015-09-28; 2016-09-26) encoded, early outlooks never current; from Q3 2015 the releases drop the sales analysis,
  so the electric sales come from the same-day 10-Q's "Total DTE Electric Sales and Deliveries" (the Q4s from the same-day 10-K less the
  nine months; `gwh_source`); dividends $0.66 to $0.825 from the releases; the Appalachia gathering acquisition (2016-10-01) as published;
  DURABLE; CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's words and out of scope (no reserves or refinery of its
  own, the Marcellus reserves its shippers'; `theme_reads`, text only), the watch list empty; no anachronism added; RICH 145, FAIR 43, CHEAP
  20 of 208 dates; the signals at BEAR move 63 classes, a five-year window 49, GAAP throughout 46, the ranges as fields all year 39, the
  mark read as a one-off 19; built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "DTE 2014-2017").
  From 2018 (a full-data batch, `gen_dte_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates,
  2018-01-05 to 2021-12-31, none refused; the FY2017-FY2020 10-Ks are four more vintages (no year restated); from the Q4 2017 release the
  releases print no consolidated statements, so a print's reported EPS and Electric segment earnings come from the release and its revenue,
  operating income and diluted shares from the 10-Q accepted the same day during the session, a Q4 from the same-day 10-K less the Q3 10-Q's
  nine months (`figures_source`, new in `build_dte.py`); GAAP every year as decided in 2014 (FY17 $6.32 with the TCJA benefit, FY18 $6.17,
  FY19 $6.31, FY20 $7.08; each kept by the one-off tests, the mark left in), as every release still lists the recurring mark-to-market
  adjustment; each year's operating range a field only to its Q1 release (FY18E $5.78, FY19E $6.15, FY20E $6.61, FY21E $7.07 on 10-12
  dates each), then the last full year's GAAP EPS; the Q2 2020 words keep the range, no 8-K changes one; the DT Midstream spin-off (one for
  two, 2021-07-01, Yahoo's 1175:1000 factor) is a `distributions` record from the 8-K of 2021-06-04 (new in `build_dte.py`), prices as traded,
  the history keeping DT Midstream to the last date (the 8-K/A's pro forma unused), the Q3 2021 EPS from continuing operations; dividends
  from the Q1 10-Qs and the Q3 releases' stated rates ($0.88 to $1.09, then $0.885 after the spin); DURABLE; EV and CRYPTO join the themes,
  all out of scope on each 10-K's words (the cloud an accounting standard's title), the watch list empty; RICH 151, CHEAP 40, FAIR 18 of 209
  dates (CHEAP on 36 of 2021, on Q1-Q2 2021's +25% revenue and the ex-spin price against FY20's EPS with DT Midstream); a five-year window
  moves 49 classes, the mark as a one-off 35, the signals at BEAR 31, the spin-off as a split 16; built in a new session without opening the
  2008-2017 outcomes or findings (retro/README.md, "DTE 2018-2021").
  From 2022 (a full-data batch, `gen_dte_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged; DTE's last
  range, 989 dates in all): 258 dates, 2022-01-07 to 2026-12-11 (the last-date rule), none refused, no Yahoo factor after 2021; the
  FY2021-FY2025 10-Ks print no selected data (Item 6 no longer required, then reserved), so each vintage takes its statement of operations'
  three years and carries the rest; the FY2021 10-K restates 2019-2021 from continuing operations (DT Midstream discontinued: 2019 $5.15, 2020
  $5.45, 2021 $4.10 against the FY2020 10-K's $6.31 and $7.08), 2018 and before keeping DT Midstream, a seam as published (the IBM Kyndryl
  reading) that sets BEAR at 2021's -24.8%/yr (with DT Midstream instead, 114 classes move, the batch's largest call); GAAP diluted EPS from
  continuing operations every year as decided in 2014 (FY22 $5.52, FY23 $6.76 with $231M of mark-to-market gains, FY24 $6.77, FY25 $7.03),
  as every release still lists the recurring mark-to-market adjustment, each year kept by the one-off tests on its Q4 release's listed items
  (2021's DT Midstream debt retirement premiums among them); each year's operating range a field only to its Q1 release (FY22E $5.90, FY23E
  $6.25, FY24E $6.69, FY25E $7.16, FY26E $7.66), then the last full year's GAAP EPS; no revenue or margin guide in numbers, so BASE is the
  latest quarter's revenue growth plus the buyback (Energy Trading's gross revenue in it: +63% in 2022, -45.5% on Q1 2023); the prints'
  statement figures and electric sales from the same-day 10-Qs and 10-Ks, the segment rows parsed by their cells; dividends from the Q1
  10-Qs and the Q4 presentations' annualized rates; the DTE Vantage sale (agreed 2026-11-01) pending on every later date, text only
  (`pending_deals`, new in `build_dte.py`); GENAI and GLP1 out of scope on each 10-K's words (AI only among cybersecurity threats, data
  centers and electric vehicles as load), the watch list empty, DURABLE; the FY2018-FY2020 vintages' year-end cash was found to be DTE
  Electric's (display only, flagged, not changed); FAIR 97, CHEAP 90, RICH 71 of 258 dates; the signals at BEAR move 146 classes, the
  mark-to-market as a one-off 98, a five-year window 83; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "DTE 2022-2026").
  DUK (Duke Energy Corporation, NYSE: DUK, CIK 1326160), the eighty-fourth ticker, sits in `staging/retrospective/DUK` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-16): the D 2008-2009 machinery
  (`build_duk.py`, `duk_engine.py.tmpl`, `retro/generators/duk/`) with the WMB `distributions` encoding; the registrant (formerly Duke
  Energy Holding Corp.) became the parent at the 2006-04-03 Cinergy merger, one share for each old Duke Energy Corporation (CIK 30371)
  share, so by the VMC and MNST successor-issuer reading the price series carries on and the old company's years in its filings count as
  Duke's own (`successor_issuers`, text only); the 10-K is combined with Duke Energy Carolinas, Ohio and Indiana, the parent's consolidated
  figures used; the Spectra Energy spin-off (one-half share each, Yahoo's 10000:5811 factor of 2007-01-03) is the `distributions` record,
  prices as traded, so the window's 2004-2006 days are priced with Spectra (the SO Mirant reading), and Yahoo's 1-for-3 reverse split of
  2012-07-03 follows every date and is undone (the builder refuses dates from it); the 8-K of 2007-10-01 recasting the FY2006 10-K for the
  spin-off is a vintage of its own, so every date reads a Spectra-free history; FY2003 is a loss on that basis ($(0.46)) and takes the years
  before it, so the history and the P/E window start with FY2004 (4-6 years); EPS is the company's ongoing EPS where every item it excludes
  is a one-off (2006 $0.99 from the Q4 2007 release, 2007 $1.25 revised to $1.24 by the 8-K of 2008-02-22, `revisions`), GAAP from
  continuing operations otherwise (2004 $0.64, 2005 $0.92; 2008 $1.01, as from Q1 2008 the adjusted measure also removes the mark-to-market
  of Commercial Power's economic hedges, a recurring mark: the NEE, WMB and AEP reading); current-FY EPS is the employee incentive EPS
  target, a point (FY2007 $1.15, FY2008 $1.27; decided here), until a filing states that its basis removes the marks (`basis_statements`,
  the D 2008 encoding: the Q1 2008 release for 2008, the Q4 2008 release for the $1.20 of 2009), then the last full year's EPS; no revenue
  or margin guide, so BASE is the latest quarter's revenue growth plus the buyback; dividends from the releases (a Q2 release's two
  declarations less the Q1 rate); signals USFE&G segment EBIT, Duke Energy Carolinas GWh sales, revenue, EPS and the pre-tax margin, rule
  T on the recast's Spectra-free 2004-2006 only (two changes each, the bounds rule); DURABLE (the 10-Ks' "stable, less cyclical businesses
  like U.S. Franchised Electric and Gas"), no live theme; "Duke Energy Renewables" and "Duke Energy Florida" join the anachronism list;
  CHEAP 104, RICH 1 of 105 dates, BUY on all; the window from the spin-off only moves 58 classes, the spin-off as a split 45 (the largest
  calls), no other tested call more than 3; verbatim 315/315, controls 29/29, leak scan 0, forward references 0, self-text 0 misses, firewall
  0 changes at 13 cutoffs; any DUK profile in `data/business_profiles.json`, `scripts/quality_classify.py` and `reports/*.json` and any
  root signal model are 2026 analyses, never inputs; the D, DTE, EXC, PEG, SRE and WEC batches are separate (retro/README.md, "DUK"). From 2010 (a
  full-data batch, `gen_duk_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to
  2013-12-31, none refused; the FY2009-FY2012 10-Ks are four more vintages, each carrying the years its five-year data no longer print with
  their own sources and dates (`carried_from`, `eps_published`, `shares_published`; the FY2012 10-K's 2010-2012 pre-tax income and shares from
  its statement of operations); GAAP diluted EPS from continuing operations every new year (FY09 $0.82, FY10 $1.00, FY11 $1.28, FY12 $3.01 after
  the split), as the adjusted measure still removes Commercial Power's economic hedge marks, each year far from the one-off tests on its Q4
  release's special items (`one_off_tests`), 2006-2007 keeping the ongoing figures; every guide an adjusted EPS range (2010 $1.25-1.30 to
  2013 $4.25-4.45) with a `basis_statements` record, so the last full year's GAAP EPS stands on every date; the Q4 2009 8-K, accepted during
  the session of Friday 2010-02-12, dates its own week (the UNP Good Friday rule, now in `build_duk.py`); a year-ago quarterly loss (Q2 2010)
  measures EPS growth on its absolute value (the CAT rule, new); the Progress Energy merger (agreed 2011-01-08, completed 2012-07-02) text
  until it closes, then in the figures as published (BASE +62-70% on four quarters, its shares as dilution); the 1-for-3 reverse split of
  2012-07-03 (approved 2011-08-23, effected by the 8-K of 2012-07-03, public 2012-07-05) is a `splits` record, per-share facts published
  before it x3 and share counts /3 from it, each by its own date (`on_split_basis`, new), prices as traded; from Q1 2012 the segments are
  measured on net income, so the frozen USFE&G EBIT signal is derived from each release's segment operating income plus other income and
  expenses (a governance-cost seam: 2011 $2,422M against the printed $2,604M); revenue, pre-tax and net income from each release's statement
  of operations, a Q4 quarter the year less the nine months; dividends $0.24 to $0.78 a quarter; DURABLE (the FY2011 10-K's "commodity
  cyclical" sentence read as the 2008 one), CLOUD out of scope from 2012-10-30, no 10-K containing "cloud" (`theme_note`, text only); no
  anachronism added; CHEAP 140, RICH 58, FAIR 11 of 209 dates; every signal at BEAR moves 109 classes, the Spectra window reading 99, a
  five-year window 77, the Progress quarters at 0% 38, the adjusted measure 30; built in a new session without opening the 2008-2009
  outcomes or findings (retro/README.md, "DUK 2010-2013"). From 2014 (a full-data batch, `gen_duk_1417.py` appending to the 2008-2013
  sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks
  are four more vintages (Item 6's revenue, continuing EPS and dividends, the statement of operations' last three years of pre-tax income
  and shares, the rest carried), the FY2014 10-K restating 2010-2014 without the Midwest generation business and the FY2016 10-K 2012-2016
  without International Energy (seams), each Q4 release's restated two earlier years from its date (`fy_actual.restates`); GAAP diluted EPS
  from continuing operations every new year (FY13 $3.74, FY14 $3.46, FY15 $4.02, FY16 $3.71), as the adjusted measure removes the economic
  hedges' marks to 2015 and adds back the discontinued Midwest generation business (from Q3 2014) and the International Disposal Group (Q4
  2016), never only one-offs; no year near the one-off tests; the 2014, 2015 and February 2016 adjusted ranges display only (their guidance
  notes name the mark-to-market adjustments), so the last full year's EPS stands, and from the Q1 2016 release, whose measure removes
  special items only, the reaffirmed 2016 range and the 2017 ranges are usable (`measure_note`, new in `build_duk.py`: FY16E $4.60 from
  2016-05-03, FY17E $4.60 then $4.55); the franchise signal reads Regulated Utilities (the renamed USFE&G) from Q4 2013 and Electric plus Gas
  Utilities and Infrastructure from Q4 2016 (`seg_label`, through `duk2_engine.py.tmpl`, the wording copy), Piedmont (2016-10-03) as
  published; the Q4 2016 quarter's revenue the year less the nine months less International Energy's (the FY2016 10-K's $5,577M, asserted);
  Carolinas GWh from the operating statistics from Q4 2015; dividends from the Q3 10-Qs once the releases drop them ($0.795 to $0.89);
  DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K's words and out of scope (no reserves or refinery; coal bought from
  mining operators; `theme_reads`, text only); "International Disposal Group" joins the anachronism list; RICH 153, FAIR 37, CHEAP 18 of 208
  dates; a five-year window moves 65 classes, the signals at BEAR 55, the adjusted EPS throughout 52, every range used as published 40, the
  Spectra distribution as a split 38, the 2016-2017 ranges display only 17; built in a new session without opening the 2008-2013 outcomes or
  findings (retro/README.md, "DUK 2014-2017"). From 2018 (a full-data batch, `gen_duk_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates,
  2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages (the FY2020 10-K's Item 6 "not
  applicable", so 2018-2020 from its statement of operations, the rest carried; no year restated); the company's measure removes special
  items only and every special item of 2017-2020 is a listed one-off (the Tax Act, impairments, rate case and coal ash settlements, severance,
  the Atlantic Coast Pipeline cancellation), so each year from 2017 is its adjusted EPS from the Q4 release (FY17 $4.57, FY18 $4.72, FY19
  $5.06, FY20 $5.12; GAAP $4.37, $3.73, $5.07, $1.71, which at GAAP the AAPL FY2002 test would exclude), the series' 2008 rule, 2016 staying
  GAAP (its adjusted figure adds back International Energy; a seam); the prints carry adjusted EPS from Q1 2018 (op_measure 'special items',
  new in `build_duk.py`), Q4 2017 reported; every guide usable (2018 $4.55-4.85 to 2021 $5.15-5.30, the 8-K of 2021-01-28's 2021 range
  included; basic EPS from 2020, `eps_kind`); the franchise EBIT as published through the ACP and coal ash quarters, Q2 2021's growth on a
  negative year-ago sum's absolute value (`growth`, the CAT rule); dividends $0.9275 to $0.985 from the Q3 10-Qs; the GIC interest in Duke
  Energy Indiana and the preferred stock as published; DURABLE; EV and CRYPTO join the themes read on each 10-K's words, all out of scope (EV
  as load an electric utility serves, the cloud words Duke's own IT, no crypto words, no reserves of its own; `theme_reads`, text only); no
  anachronism added; RICH 164, FAIR 33, CHEAP 12 of 209 dates; the signals at XBULL move 86 classes, at BEAR 45, GAAP throughout from 2017 41,
  a five-year window 33, every guide display only 28; built in a new session without opening the 2008-2017 outcomes or findings
  (retro/README.md, "DUK 2018-2021"). From 2022 (a full-data batch, `gen_duk_2226.py` appending to the 2008-2021 sheet, every earlier fact
  asserted unchanged; DUK's last range): 258 dates, 2022-01-07 to 2026-12-11 (the last date of the other utilities' 2022-2026 ranges), none
  refused, no Yahoo factor; the FY2021-FY2025 10-Ks are five more vintages (Item 6 "not applicable", so three statement years each, the rest
  carried); the company's adjusted EPS every year as decided in 2018-2021 (FY21 $5.24, FY22 $5.27, FY23 $5.56, FY24 $5.90, FY25 $6.31; GAAP
  continuing $4.93, $4.74, $5.35, $5.70, $6.31), as the measure still removes special items only and every special item is a listed one-off
  (2024's Hurricane Helene captive deductible the closest, $0.02); Commercial Renewables is discontinued from the Q4 2022 release, which
  prints FY2021 at $4.99 without it, so that print's full year `restates` FY2021 and the later vintages carry $4.99, FY2017-FY2020 keeping the
  business (a seam that sets BEAR at 2021's -2.5%/yr from 2023-02-10); the prints at adjusted EPS; every adjusted range usable (FY2022
  $5.30-5.60, then $5.20-5.30 excluding the business being sold, read by the UPS and OKE pending-deal rule; FY2023 $5.55-5.75 to FY2026
  $6.70-6.80; "lower half" and "near the top end" words); no revenue or margin guide (BASE the latest quarter's revenue growth plus the
  buyback); eighteen releases filed the evening before their date, the Q3 2022 and Q3 2025 ones dated a Friday and meeting its close (new in
  `build_duk.py`); dividends $1.005 to $1.085 a quarter from the Q3 10-Qs; GIC's and Brookfield's minority interests and the Tennessee gas sale
  as published; DURABLE; GENAI (AI a technology Duke adopts and data-center load) and GLP1 (no words) out of scope with the other live themes
  on each 10-K's words (`theme_reads`, text only); no anachronism added; RICH 159, CHEAP 90, FAIR 9 of 258 dates; the signals at XBULL move
  139 classes, GAAP throughout 97, at BEAR 81, a five-year window 44, every guide display only 43, FY2021 unrestated 9, the Q3 2022 range
  unused 7; built in a new session without opening the 2008-2021 outcomes or findings (retro/README.md, "DUK 2022-2026").
  PEG (Public Service Enterprise Group Incorporated, NYSE: PEG, CIK 788784), the eighty-sixth ticker, sits in `staging/retrospective/PEG` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-16): the AEP machinery (`build_peg.py`,
  `peg_engine.py.tmpl`, `retro/generators/peg/`); the 10-K and 10-Q are combined filings with PSE&G, PSEG Power and PSEG Energy Holdings, so
  only PSEG's consolidated figures and per-share data are read (each statement asserted under PSEG's own heading); Yahoo's 2-for-1 split of
  2008-02-05 is the `splits` record (per-share figures published before it halved and share counts doubled by each one's own publication date,
  `on_basis` with PEG's fields; prices as traded; the builder refuses a factor without a record); EPS is GAAP diluted from continuing
  operations before extraordinary items for 1997-2002, each from the latest 10-K that reports it, 2002 at GAAP $1.94 as the company's $3.70
  ("excluding losses from Argentine investments") also removes the Argentine businesses' own operating loss (the D and ETR reading; the
  listed $368M of charges under the year's $403M, so the AAPL test keeps it; BEAR -47.3%/yr on every date, the deciding call: $3.70 moves 37
  classes), and the company's operating EPS from 2003, each year from the latest release that prints it (2003 $3.72 to 2008 $2.92; the Exelon
  merger costs, the RGE loss, the international sales and 2008's $490M lease transaction reserves read as one-offs; GAAP throughout moves 58
  classes, 2008 alone 35); every earnings 8-K accepted after the close, so each print counts from the next trading day; each Q4 print extends
  the history until its 10-K (`fy_actual`, 3 dates each); current-FY EPS the latest operating range's midpoint (FY2007 $5.15-5.45, FY2008
  $5.60-6.10 = $2.80-3.05, FY2009 $3.00-3.25) until the Q1 2009 release moves the NDT fund's and MTM results out of operating earnings
  (recurring marks: `basis_recurring`, the D rule), so FY08's $2.92 stands from 2009-05-06 (19 classes); no revenue or margin guide, so BASE is
  the latest quarter's revenue growth from the release's consolidating statement of operations plus the buyback; signals PSEG Power's and
  PSE&G's earnings (operating, GAAP from Q1 2009), revenue, the operating margin and EPS (operating, GAAP from Q1 2009: Q2 2009's +290.6% over
  the lease quarter), rule T over 1997-2006 (the subsidiaries on the Q4 2003-2006 releases); dividends from the 10-Qs; DURABLE (no 10-K says
  cyclical), no live theme; "PSEG Long Island", "Energy Strong", "Keys Energy Center", "Clean Energy Future" and "Ocean Wind" join the
  anachronism list; CHEAP 42, FAIR 41, RICH 22 of 105 dates; the signals at BEAR move 58 classes; verbatim 279/279, controls 39 (10 inert,
  0 earlier) and the split control, leak scan 6 hits all arithmetic, forward references 0, self-text 0 misses, firewall 0 changes at 15 cutoffs; any PEG
  profile in `data/business_profiles.json`, `scripts/quality_classify.py`, `reports/*.json` and any root signal model is a 2026 analysis,
  never an input; the D, DTE, DUK, EXC, SRE and WEC batches are separate (retro/README.md, "PEG"). From 2010 (a full-data batch, `gen_peg_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted
  unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages; as PSEG's
  operating earnings from the Q1 2009 release also exclude the NDT fund's and MTM results (recurring marks), each year from 2009 is GAAP
  diluted EPS from continuing operations (FY09 $3.14, FY10 $3.07, FY11 $2.77 with the $173 million lease loss, FY12 $2.51; each kept by the
  one-off tests on its Q4 release's listed items, `one_off_test`), 2003-2008 keeping the company's operating figures (2008 $2.92; a seam, the
  AEP 2014 encoding); every 2010-2013 operating EPS range carries that basis (`basis_recurring`), so none gives a field and the last full
  year's EPS stands on every date; a Q4 print's GAAP year extends the history until its 10-K (`fy_actual`); the consolidating statements read
  by their own header columns (the Energy Holdings/Enterprise column from Q1 2012); most releases accepted during the session, a release
  counting from a Friday dating that Friday's model; the selected data no longer prints PSE&G's revenues, so the bridge reads the segment
  note; dividends $0.3425 to $0.36 a quarter from the 10-Qs; DURABLE; CLOUD (live 2012-10-30) read on each vintage's own 10-K and out of scope
  (no FY2009-FY2012 10-K contains the word cloud; `theme_reads`), OFFSHORE as before (the 10-Ks' offshore wind quoted); no anachronism added;
  CHEAP 102, FAIR 55, RICH 52 of 209 dates; the signals at BEAR move 150 classes, 2008 at GAAP 79, GAAP throughout 68, the guides as fields
  48; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "PEG 2010-2013"). From 2014 (a full-data batch, `gen_peg_1417.py`
  appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused, no Yahoo
  factor; the FY2013-FY2016 10-Ks are four more vintages (share counts in whole millions from the FY2014 10-K, the rounded figures
  replacing the exact ones; dividends declared per share from the selected data); GAAP diluted EPS every year (FY13 $2.45, FY14 $2.99,
  FY15 $3.30, FY16 $1.75), each kept by the AAPL FY2002 test and its mirror applied as the method words them on its Q4 release's listed
  items other than the NDT and MTM lines (FY2016's Hudson/Mercer early retirement and NRG REMA lease charges, $816 million pre-tax as the
  release gives them, against $887 million of income: the batch's closest call, a derived $2.71 moving no class), 2003-2008 keeping the
  company's operating figures; every operating guide still on the NDT/MTM basis (no field), so the last full year's EPS stands on every
  date; each Q4 print's year extends the history until its 10-K (one date each); the subsidiary table becomes "Results by Subsidiary" in
  Q2 2016 and is gone from Q3 2016, when the shares and per-share figures come from the operating earnings reconciliation; releases during
  the session to Q4 2015, before the open from Q1 2016, the Friday releases dating their own week; dividends $0.37 to $0.43 a quarter
  from the 10-Qs; DURABLE; ECOMMERCE, STREAMING and ENERGY_TRANSITION join OFFSHORE and CLOUD, each read on the vintage's own 10-K and
  out of scope (no reserves, mine or refinery of PSEG's own; the climate risk factor heading quoted, text only; the FY2013-FY2014 10-Ks'
  offshore words third parties' wind projects); nothing added to the anachronism list; RICH 164, FAIR 32, CHEAP 12 of 208 dates (RICH on
  every date from 2016-01-15, on FY15's $3.30 against falling revenue, then on FY16's $1.75 at 24-30x); the signals at BEAR move 44
  classes, GAAP throughout 32, a five-year window 31, the guides as fields 22; built in a new session without opening the 2008-2013
  outcomes or findings (retro/README.md, "PEG 2014-2017"). From 2018 (a full-data batch, `gen_peg_1821.py` appending to the 2008-2017
  sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused, no Yahoo factor; the FY2017-FY2020 10-Ks
  are four more vintages (the FY2020 10-K omits Item 6, so three statement years, the rest carried; 2016-2017 revenues restated for the
  revenue recognition standard, as published); GAAP every year (FY17 $3.10 with the $745 million Tax Reform benefit, FY18 $2.83, FY19 $3.33
  with the Keystone and Conemaugh loss, FY20 $3.76), each kept by the one-off tests on its Q4 release's listed items, now run at their most
  adverse bounds as the items are pre-tax beside an after-tax Tax Reform line (FY2017: charges at most $307 million against $1,574 million,
  benefits at most $745 million against $829 million), 2003-2008 keeping the company's operating figures; every operating guide still on the
  NDT/MTM basis (no field; the 8-K of 2021-08-13's Fossil-sale update and the 2021-09-27 investor conference's FY2022 range "exclusive of
  results from Fossil" included), so the last full year's GAAP EPS stands on every date; the Q4 2017 and Q4 2020 prints extend the history
  one Friday each; every release before the open but Q3 2021's; dividends from the 10-Qs, the statement of stockholders' equity's from Q1
  2019 ($0.45 to $0.51 a quarter); PSEG Fossil (sale pending), Solar Source and Keystone/Conemaugh as published; DURABLE; EV and CRYPTO
  join the live themes, all seven read on each 10-K's words and out of scope (PSE&G's own EV charging program, its "Energy Cloud" meters,
  PSEG's own offshore wind interests and the FY2020 10-K's stranded natural gas assets quoted, `theme_reads`, text only); no anachronism
  added; RICH 208, CHEAP 1 (2020-03-20) of 209 dates, as BEAR is FY2016's -47.0%/yr and the window's median 12.6-14.5x; no tested call
  moves more than 3 classes (operating EPS throughout, FY2019 at a derived $3.99, a five-year window); built in a new session without
  opening the 2008-2017 outcomes or findings (retro/README.md, "PEG 2018-2021"). From 2022 (a full-data batch, `gen_peg_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged; PEG's last range): 258 dates, 2022-01-07 to 2026-12-11 (the last date of the other utilities'
  2022-2026 ranges), none refused, no Yahoo factor; the FY2021-FY2025 10-Ks reserve Item 6, so three statement years per vintage, the rest
  carried (no restatement); GAAP diluted EPS, as every release still defines operating earnings without the NDT fund's and MTM results:
  FY2021 ($(1.29), the PSEG Fossil sale's $2.7 billion impairment) a loss, excluded as the latest year and then a gap, its days out of the
  window ("10-yr ex-FY21"; `eps_excluded`, the Q4 print's `excluded`, new in `build_peg.py`), so FY20's $3.76 stands for FY2022E; FY22
  $2.06, FY23 $5.13, FY24 $3.54 and FY25 $4.22 kept by the one-off tests (the MTM swings read as recurring; at operating EPS 36 classes);
  every operating guide on the NDT/MTM basis (no field; used as fields, 87 classes, the batch's largest call); from the Q1 2022 release
  the frozen PSEG Power signal reads the merchant column that holds PSEG Power, "Carbon-Free, Infrastructure & Other (CFIO)", then "PSEG
  Power & Other" (each footnoted "Includes activities at PSEG Power, ..."; as n/r, 12 classes); Q1 2023's EPS growth over Q1 2022's $0.00
  n/m (None, BASE); every release before the open; dividends $0.54 to $0.67 a quarter from the 10-Qs; DURABLE; GENAI (AI as a cyber risk and
  PSEG's own tool, data centers as load) and GLP1 (no words) out of scope with the other seven themes on each 10-K's words (`theme_reads`,
  text only; the FY2024-FY2025 10-Ks' one crypto word "Post-Quantum Cryptography"); no anachronism added; RICH 177, FAIR 62, CHEAP 19 of
  258 dates; the signals at BEAR move 81 classes, a five-year window 79, FY2021 at the operating $3.65 36; built in a new session without
  opening the 2008-2021 outcomes or findings (retro/README.md, "PEG 2022-2026").
  SRE (Sempra Energy, NYSE: SRE, CIK 1032208), the eighty-seventh ticker, sits in `staging/retrospective/SRE` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-16): the PCG
  machinery (`build_sre.py`, `sre_engine.py.tmpl`, `retro/generators/sre/`) for the holding company of San Diego Gas & Electric and
  Southern California Gas (the Sempra Utilities) and Sempra Global (commodities, generation, pipelines and storage, LNG), formed by the
  1998-06-26 pooling of Pacific Enterprises and Enova; Sempra's consolidated figures only (the FY2008 10-K is combined with its
  subsidiaries, whose securities are never priced); prices as traded (Yahoo's 2023-08-22 two-for-one split undone, x2; the builder refuses
  a date on or after an unencoded factor); the P/E window from the stock's first trading day, 1998-06-29 (the AVGO listing rule), the pooled
  1997 in EPS growth and rule T only. EPS is GAAP diluted from continuing operations before extraordinary items and accounting changes,
  each year from the latest filing that reports it (1997 $1.82 to 2008 $4.43), no filing publishing a year excluding one-offs and no year
  meeting the AAPL FY2002 test or its mirror (1998's $85M of business combination expenses against $294M, 2005's energy crisis litigation,
  2006's asset sale gain and Argentine write-down), so the history is the ten fiscal years to the latest one with no gap; current-FY EPS
  the latest GAAP EPS guidance range's midpoint (FY2007 $3.75-3.95, the Q3 2007 "exceed $4" a bound with no field; FY2008 $3.65-3.85 then
  $3.80-4.00; FY2009 $4.35-4.60, each first filed in a release; "on track" words keep it); no revenue or margin guide, so BASE is the latest
  quarter's total revenue growth plus the buyback, the RBS Sempra Commodities joint venture (2008-04-01) and EnergySouth (2008-10-01) in
  the figures as published (BASE -26% to -36%/yr on the 2009 quarters' gas prices and deconsolidation); every earnings 8-K accepted during
  the session, the two on a Friday (2008-05-02, 2009-07-31) dating their own week (the SCHW rule), no Q4 print extending a vintage;
  dividends $0.31, $0.32 (the Q4 2007 release's current rate), $0.35, $0.39; signals the Sempra Utilities' net income (SDG&E plus SoCalGas)
  and revenue, total revenue, the pre-tax margin (the 2008-2009 releases drop operating income) and EPS, rule T over 1997-2006 (the
  utilities' earnings on the business unit tables' 2001-2006); DURABLE (no 10-K says cyclical), no live theme (OFFSHORE is IT services);
  "Sempra U.S. Gas & Power", "Sempra Renewables", "Sempra South American Utilities", "IEnova" and "Sempra Infrastructure" join the
  anachronism list; RICH 70, CHEAP 33, FAIR 2 of 105 dates (RICH on all 40 to 2008-10-03 at 12.7-16.3x against a 10.6-10.8x median,
  CHEAP from 2008-10-10 to 2009-06-05); net income EPS for the history moves 29 classes, the signals at BEAR 35 and at XBULL 26, FY1998 excluded 10;
  verbatim 171/171, controls 34 (3 inert, 0 earlier), leak scan 14 hits (one coincidence), forward references 0, self-text 0 misses; any SRE
  profile in `data/business_profiles.json`, `reports/*.json`, `scripts/quality_classify.py` and any root signal model is a 2026 analysis,
  never an input; the D, DTE, DUK, EXC, PEG and WEC batches are separate (retro/README.md, "SRE"). From 2010 (a full-data batch,
  `gen_sre_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused, no Yahoo factor before 2023; five more vintages (the FY2009-FY2012 10-Ks and the 8-K of 2012-05-11 recasting the FY2011 10-K for
  the deferral method of accounting for investment tax credits, a vintage of its own that restates 2008-2011: 2008 $4.40, 2010 $2.86, 2011
  $5.51), no Q4 print extending a vintage; EPS at the company's adjusted figure where a filing on the vintage's basis prints the year
  excluding only listed one-offs (the ACN rule: 2010 $3.93 and 2011 $4.47 from the Q4 2011 release, without the litigation charge, the RBS
  Sempra Commodities write-down and the Chile and Peru remeasurement gain; 2011 $4.36 and 2012 $4.35 from the Q4 2012 release, without the
  gain and the Rockies Express write-down), GAAP otherwise (2009 $4.52, the write-off's per-share effect only; 2010 $2.98 in the FY2010
  vintage, the Q4 2010 release's $3.61 "excluding the results of Sempra Commodities" leaving out a business's own results; every year of the
  recast vintage and 2010 in the FY2012 vintage, the earlier adjusted figures being on the flow-through basis: the PG and UNP rule); no year
  meets the one-off tests, so BEAR runs from -7.7% to -36.7%/yr (2010's GAAP year); current-FY EPS the latest range's midpoint, the range
  excluding a listed one-off where given (FY2011 and FY2012 $4.00-4.30 without the gain, then the Rockies Express charge and a tax benefit;
  FY2013 $4.30-4.80, then $4.30-4.60 without the SONGS charge, the retroactive rate case benefit in), the GAAP ranges in the quotes, and the
  Q3 2010 release's 2010 range "excluding Sempra Commodities" display only (`basis_statements`, the D 2008 encoding, new in
  `build_sre.py`), so FY09's $4.52 stands for 15 dates; still no revenue or margin guide (BASE the latest quarter's revenue growth plus the
  buyback); the prints' EPS (and in Q2 2013 the California utilities' earnings) at the company's adjusted figures where a release states
  both quarters' (`eps_adj`, `util_adj_m`, new); the first revenue row "Utilities" from Q2 2011 (a seam, as published); dividends $0.39, then
  $0.48, $0.60 and $0.63 from the Q4 releases; DURABLE, CLOUD out of scope (no 10-K or annual report names the cloud, `theme_quotes`, text
  only); no anachronism added; RICH 192, FAIR 16, CHEAP 1 of 209 dates; a five-year window moves 59 classes, no EPS guide 41, the signals at
  XBULL 35, GAAP throughout 28; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "SRE 2010-2013"). From 2014 (a full-data batch,
  `gen_sre_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none
  refused, no Yahoo factor before 2023; the FY2013-FY2016 10-Ks are four more vintages (no restatement but 2015's below); the company's
  adjusted EPS where a filing prints the year excluding only listed one-offs, as decided in 2010-2013 (2013 $4.18 without the SONGS loss and
  the 2012 rate case's retroactive benefit, 2014 $4.71, 2016 $5.05; GAAP $4.01, $4.63, $5.46), but FY2015 at GAAP $5.37 in its own vintage,
  as the Q4 2015 release's adjusted $5.21 also leaves out the LNG liquefaction development expenses, read as business development costs
  that recur (the VMC reading; the batch's deciding call), until the Q4 2016 release revises 2015 to $5.17 with them in (the company keeps
  them in adjusted earnings from 2016); the 2015 ranges, stated without those expenses, are display only from the Q4 2014 release
  (`basis_statements`), so FY14's $4.71 stands for FY2015E, and the 2015 quarters' and Q1 2016's EPS is as reported; the ranges excluding
  listed one-offs otherwise (FY2014 $4.25-4.55, FY2016 $4.80-5.20 then $4.60-5.00, FY2017 $4.85-5.25 then $5.00-5.30), words keeping the
  range; SDG&E's and SoCalGas's adjusted earnings where a release prints either; three Friday prints date their own week; dividends $0.66
  to $0.8225 a quarter from the Q4 releases' annualized rates; the Oncor merger (agreed 2017-08-21) pending, text only; ECOMMERCE, STREAMING
  and ENERGY_TRANSITION read on each 10-K's words (`theme_reads`, new in `build_sre.py`), all out of scope (no reserves or refinery);
  "Sempra LNG & Midstream" joins the anachronism list; RICH and AVOID on all 208 dates (18.6-26.2x the year's EPS against a window median of
  12.5-18.2x), and only a five-year window moves a class (5); built in a new session without opening the 2008-2013 outcomes or findings
  (retro/README.md, "SRE 2014-2017").
  From 2018 (a full-data batch, `gen_sre_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates,
  2018-01-05 to 2021-12-31, none refused, no Yahoo factor before 2023; the FY2017-FY2020 10-Ks (integrated, no exhibit 13) are four more
  vintages, the ten fiscal years to the latest one; the company's adjusted EPS every new year (2017 $5.42 without the TCJA and the wildfire
  write-off, 2018 $5.57, 2019 $6.78, 2020 $8.03 without the South American gain; GAAP $1.01, $3.42, $7.29, $12.88), as every excluded item is
  a listed one-off; Sempra Energy's adjusted earnings keep the South American businesses' results until their 2020 sale, though the FY2019
  and FY2020 10-Ks present them as discontinued (the batch's deciding call: the continuing-operations basis moves 14 classes, GAAP
  throughout 41); BEAR the recast 2010's -36.7%/yr, then 2013's -3.9%/yr from the FY2019 10-K; the adjusted ranges are the guides (FY2018
  $5.30-5.80 to FY2021 $7.50-8.10; the Q2 2019 range's potential wildfire fund charge read as an assumption, no class), and from the Q1 2021
  release, whose adjusted measures also leave out foreign currency, inflation and commodity derivative marks the company "expect[s] to occur
  in future periods" (recurring), the 2021 adjusted ranges are display only (`basis_statements`) and the GAAP ranges the guides (`basis`
  GAAP, new in `build_sre.py`, the PCG 2020, SYK and UNH rule): $7.42-8.02, $7.41-8.01, then $3.01-3.61 with the $1,132 million Aliso Canyon
  charge (9 RICH dates at 37-40x; the marks as one-offs move 10 classes); the 2018-2020 prints' EPS at the adjusted figures, the 2021
  prints' as reported; Oncor (2018-03-09), the 2018-2020 equity and preferred issues, the South American sale, the IEnova exchange offer and
  the KKR minority sale as published; three Friday prints date their own week; dividends $0.895 to $1.10 a quarter from the Q4 releases;
  DURABLE; EV and CRYPTO join the theme reads, out of scope (EV as load SDG&E serves; no crypto words), ENERGY_TRANSITION still out of scope
  with the 10-Ks' natural gas words quoted (text only); no anachronism added; RICH 137, CHEAP 68, FAIR 4 of 209 dates; the signals at BEAR
  move 58 classes, no EPS guide 23; built in a new session without opening the 2008-2017 outcomes or findings (retro/README.md,
  "SRE 2018-2021").
  From 2022 (a full-data batch, `gen_sre_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged; SRE's last range):
  258 dates, 2022-01-07 to 2026-12-11 (the last-date rule), none refused; the two-for-one split effective 2023-08-22 (Yahoo's date) is the
  `splits` record of the Q2 2023 release (new in `build_sre.py`: per-share facts published before it divided by 2 and share counts
  multiplied by 2, each by its own publication date, a vintage's year by its source's; prices as traded); Sempra from the 8-K of 2023-05-16
  (`company_names`, new); the FY2021-FY2025 10-Ks reserve Item 6, so three statement years per vintage, the rest carried; GAAP diluted EPS
  for every year from 2021, as every release's adjusted measure still leaves out the recurring foreign currency, inflation and derivative
  marks (the 2021 reading), 2011-2020 keeping the company's adjusted figures (2020 $8.03, not the Q4 2021 release's revised $8.00); FY2021
  ($4.01) excluded as distorted by the AAPL FY2002 test ($1,292 million of listed after-tax one-offs, the Aliso Canyon litigation above all,
  against $1,254 million; "10-yr ex-FY21"; kept, 52 classes), FY22 $6.62 (then $3.31), FY23 $4.79, FY24 $4.42 and FY25 $2.75 kept; each year's
  unlabelled range used as published until its first basis statement (each Q1 release; for 2026 the 8-K of 2025-12-19), then the GAAP ranges
  with their one-offs in (FY2025 to $2.38-2.78, FY2026 $7.41-8.41 with the sale gains), FY25's $2.75 standing for FY2026E on 10 dates; no
  revenue or margin guide (BASE the latest quarter's revenue growth plus the buyback); the utilities revenue line Table A's natural gas plus
  electric rows, the California utilities' earnings Table D's "Sempra California" from the Q4 2023 release; the ADIA and KKR minority sales of
  SI Partners and the Ecogas sale as published; dividends $1.145 to $0.6575 a quarter from the Q4 releases; DURABLE; GENAI (AI as Sempra's
  own tool and a cyber risk, data centers as load) and GLP1 out of scope with the other themes (`theme_reads`, text only); "Port Arthur LNG
  Phase 2" joins the anachronism list; CHEAP 147, RICH 103, FAIR 8 of 258 dates; the signals at BEAR move 114 classes, no EPS guide 77,
  FY2021 kept 52, a five-year window 47, the marks as one-offs 45; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "SRE 2022-2026").
  EXC (Exelon Corporation, NYSE: EXC, CIK 1109357), the eighty-fifth ticker, sits in `staging/retrospective/EXC` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-16): the AEP
  machinery (`build_exc.py`, `exc_engine.py.tmpl`, `retro/generators/exc/`) for the holding company of Exelon Generation, ComEd and PECO;
  the 10-K is a combined filing with them, so only Exelon's consolidated figures and per-share data are read. Exelon was formed by the
  2000-10-20 merger of Unicom and PECO Energy with PECO as the accounting acquirer, so its 10-Ks tabulate PECO's results as its own and
  Yahoo's EXC series is PECO's stock before the merger (the C and VMC reading); neither reaches a model of this range, as the history
  starts with FY2006 and rule T takes 2002-2006, the combined company's full years (the HON reading), and Unicom's history is never read.
  Prices as traded: Yahoo's 2-for-1 split of 2004-05-06 is the `splits` record, before every per-share fact a model reads (asserted), and
  its 1402:1000 factor of 2022-02-02 follows every date and is undone, the builder refusing a date on or after an unencoded factor. EPS
  is GAAP diluted EPS from continuing operations (FY06 $2.35, FY07 $4.03, FY08 $4.10), as the company's adjusted (non-GAAP) operating
  earnings also remove the recurring mark-to-market of economic hedging, the synthetic fuel investments' own earnings and the nuclear
  decommissioning trust funds' unrealized results (the NEE, AEP and D readings); FY2005 ($1.40, the $1.78 a share impairment of ComEd's
  goodwill) is excluded by the AAPL FY2002 test and takes the years before it, so the history and the P/E window start with FY2006 (a 2.0
  to 4.0-yr window; the bounds rule to the Q4 2007 print); FY2006-FY2008 pass both one-off tests on each Q4 release's listed items; each
  Q4 print extends the history until its 10-K (`fy_actual`, 2 and 3 dates); current-FY EPS is the midpoint of the company's GAAP EPS range
  (FY2007 $4.05-4.20 from the 8-K of 2007-12-19, FY2008 $3.70-4.10 then $3.90-4.30 from the 8-K of 2008-09-04), the adjusted ranges display
  only, and FY2009 has none in any filing (adjusted $4.00-4.30 only), so FY08's $4.10 stands on all 50 FY2009 dates; no revenue or margin
  guide, so BASE is the latest quarter's revenue growth from the release's own consolidating statements plus the buyback; signals
  Generation's nuclear output, ComEd's and PECO's retail deliveries, revenue, the operating margin and GAAP EPS, rule T over the FY2003-FY2006
  10-Ks' 2002-2006 changes; four Friday releases date their own week; dividends $0.44, $0.50 and $0.525 a quarter from the first filing
  that states each; DURABLE, no live theme; the NRG exchange offer (from 2008-10-19) text only; "Future Energy Jobs Act" and "Climate and
  Equitable Jobs Act" join the anachronism list; CHEAP 104, FAIR 1 of 105 dates, BUY on all; FY2001-FY2005 kept at GAAP (window from 2001) moves 39 classes, the adjusted EPS throughout 19, the signals at BEAR 16; verbatim 259/259, controls 37 (6 inert, 0 earlier), leak scan 0, forward
  references 0, self-text 0 misses, firewall 0 changes at 17 cutoffs; any EXC profile in `data/business_profiles.json`, `scripts/quality_classify.py`,
  `reports/*.json` and any live model are 2026 analyses, never inputs; CEG and the D, DTE, DUK, PEG, SRE and WEC batches are separate
  (retro/README.md, "EXC").
  From 2010 (a full-data batch, `gen_exc_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates,
  2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages, the years from 2006 that
  Item 6 no longer prints carried from the latest earlier vintage (`carried_from`); GAAP diluted EPS every year (FY09 $4.09, FY10 $3.87,
  FY11 $3.75, FY12 $1.42), each kept by the one-off tests on its Q4 release's listed lines, the marks and, from 2012, the purchase
  accounting's amortization of the acquired Constellation commodity contract intangibles read as recurring (the AVGO, PFE, V and TMO
  rule; read as a one-off, FY2012 is excluded and 46 classes of 2013 move, the batch's deciding call); no filing of 2010-2013 gives a
  GAAP EPS range (asserted), so the last full year's GAAP EPS stands on every date, the adjusted ranges display only; each Q4 print's
  year until its 10-K (`fy_actual`, 8 dates); no revenue or margin guide, so BASE is the latest quarter's revenue growth plus the
  buyback; the Constellation merger (agreed 2011-04-28) text until its 2012-03-12 completion, then in the figures as published (a BGE
  column in the releases' statements, BASE +25% to +44% on the merger quarters, the share issuance read as dilution), the deliveries
  signal still ComEd and PECO; dividends $0.525, then $0.31 from the Q1 2013 10-Q (the February 2013 policy an intention); DURABLE;
  CLOUD (live 2012-10-30) out of scope, no FY2009-FY2012 10-K containing the word cloud (`theme_note`, text only); nothing added to the
  anachronism list; CHEAP 163 (every date of 2010-2012), FAIR 14, RICH 32 (2013, on FY12's $1.42) of 209 dates; the adjusted EPS moves
  54 classes, the signals at BEAR 45, a five-year window 20; built in a new session without opening the 2008-2009 outcomes or findings
  (retro/README.md, "EXC 2010-2013"). From 2014 (a full-data batch, `gen_exc_1417.py` appending to the 2008-2013 sheet, every earlier fact
  asserted unchanged): 208 dates, 2014-01-10 to 2017-12-29, none refused, no Yahoo factor; the FY2013-FY2016 10-Ks are four more
  vintages, the ten fiscal years to the latest one (2006 and the FY2005 note leave with the FY2016 10-K, whose 2014-2016 shares come from
  its statement); GAAP diluted EPS as decided in 2008 (FY13 $2.00, FY14 $1.88, FY15 $2.54 kept by the one-off tests, the CENG
  non-controlling interest line read as recurring and the PHI financing swaps as a one-off), and FY2016 ($1.22) excluded by the AAPL
  FY2002 test (the PHI merger commitments, the Clinton and Quad Cities retirement charges, the like-kind exchange charge: $1.41 of listed
  one-offs against $2.63), in place as the latest year and then a gap ("10-yr ex-FY16"; `eps_excluded`, `fy_actual.excluded`, new in
  `build_exc.py`), so FY15's $2.54 stands for FY2017 (the batch's deciding call: kept, 25 classes); no GAAP range in any filing (the
  slides' "GAAP to Operating Adjustments" page lists items only), so the last full year's GAAP EPS stands, the adjusted ranges display
  only; CENG's units consolidated from 2014-04-01 (a nuclear-growth seam, 0 classes) and PHI from 2016-03-24 as published (BASE +6% to
  +22% on the PHI quarters, 44 classes); the Q1 2016 release prints no share count, so the 10-Q's from its own date (`shares_later`,
  new); dividends $0.31, then $0.318 from the Q1 2016 10-Q and $0.3275 from the FY2016 10-K; DURABLE; every live theme read on each
  10-K's words (`theme_reads`, new for EXC), ENERGY_TRANSITION on the watch list from 2015-12-12 on the FY2014-FY2015 10-Ks' Upstream
  natural gas and oil properties and climate words (company-acknowledged, text only), out of scope from the FY2016 10-K (sold December
  2016); no anachronism added; RICH 123, FAIR 54, CHEAP 31 of 208 dates; the adjusted EPS moves 89 classes, the signals at BEAR 83;
  built in a new session without opening the 2008-2013 outcomes or findings (retro/README.md, "EXC 2014-2017"). From 2018 (a full-data
  batch, `gen_exc_1821.py` appending to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31,
  none refused, no Yahoo factor; the FY2017-FY2020 10-Ks are four more vintages, the ten fiscal years to the latest one (Item 6 prints no
  share count, so the statements' three years; the FY2020 10-K has no Item 6, so every figure from its statement of operations, ComEd's
  and PECO's from theirs; the FY2018 and FY2019 10-Ks' recasts of 2016-2018 as published); GAAP diluted EPS as decided in 2008, every year
  kept by the one-off tests on its Q4 release's listed lines (from the Q4 2019 release the reconciliation by business unit's per-share
  column): FY17 $3.97 with the Tax Act's $(1.37) remeasurement ($1.30 of net listed benefits under its $2.67 without them; then $3.99 and
  $3.98), FY18 $2.07, FY19 $3.01, FY20 $2.01 (56% of its $3.60 without the plant retirement decisions, impairments and DPA payments, the
  closest test), FY2016 still excluded ("10-yr ex-FY16"); no GAAP range in any filing, so the last full year's GAAP EPS stands on every
  date, the adjusted ranges display only (none withdrawn in 2020); only the Q4 2017 print extends the history (the other 10-Ks public by
  their first weekly date); ComEd's deliveries are not reported in the Q4 2018 to Q3 2019 releases (revenue only, decoupled) or their
  10-K and 10-Q, so the deliveries signal is n/r on those four prints and scores BASE (the engine already None-tolerant; PECO alone moves
  no class), the later rows labelled "Total rate-regulated electric revenues" checked against their customer classes; Nasdaq from
  2019-09-25 (`listings`, the 8-K of 2019-09-13, the AEP encoding); dividends $0.345 to $0.3825 from the 10-Ks; the planned separation of
  Generation (8-K of 2021-02-24) text only while pending (`pending_deals`, new in `build_exc.py`), CEG's facts never read; DURABLE; EV and
  CRYPTO join the themes read on each 10-K's words, all out of scope (EV as load), the watch list empty; no anachronism added; RICH 168,
  CHEAP 25 (23 of them on FY17's $3.97 in 2018), FAIR 16 of 209 dates; FY2016 kept moves 47 classes, FY2017 excluded 45 (at a derived
  $2.67, 40: the batch's deciding call), the adjusted figures 40-42, the signals at BEAR 33; built in a new session without opening the
  2008-2017 outcomes or findings (retro/README.md, "EXC 2018-2021"). From 2022 (a full-data batch, `gen_exc_2226.py` appending to the 2008-2021
  sheet, every earlier fact asserted unchanged; EXC's last range): 258 dates, 2022-01-07 to 2026-12-11 (the last-date rule), none
  refused; the Constellation distribution (one share for every three, 2022-02-01; the 8-K of 2022-01-06 states the terms, from
  2022-01-07) is a `distributions` record for Yahoo's 1402:1000 factor of 2022-02-02 (new in `build_exc.py`, the SO, OKE, HON, WMB, IBM and
  DTE rule), prices as traded, the models from it on `exc2_engine.py.tmpl` (a wording copy: the frozen nuclear signal n/r on every print
  from Q1 2022, scored at BASE); no Q4 2021 release was filed, so the FY2021 10-K (Friday 2022-02-25, during the session, dating its own
  week) is the FY2021 vintage with Generation and the Q4 2021 print (the year less the Q3 2021 release's nine months, ComEd's deliveries
  n/r); the 8-K of 2022-06-30 recasting 2019-2021 without Generation is a vintage of its own (2018 and earlier with Generation, a seam
  that sets BEAR at FY2017-FY2018's -48.0%/yr); GAAP EPS from continuing operations while a year's reconciliation lists the recurring
  hedge marks (FY21 $1.74, then $1.65; FY22 $2.08; FY23 $2.34; FY2021 with Generation kept at 52% of the year without its listed items,
  the closest test), the company's adjusted EPS for FY2024 ($2.50) and FY2025 ($2.77), whose reconciliations list only one-offs (the
  ACN rule); the 2022-2023 adjusted ranges display only (the last full year's GAAP EPS stands), the 2024-2026 ranges the field
  (`adjusted_oneoff`, each introduced with "There are no adjustments between <year> projected GAAP earnings and Adjusted (non-GAAP)
  operating earnings currently."); a print's EPS adjusted where both quarters list only one-offs (from Q1 2025); diluted shares from the
  same day's 10-Q; no revenue or margin guide in numbers; dividends $0.3375 to $0.42 a quarter; DURABLE; GENAI (a cybersecurity risk and
  data-center load) and GLP1 out of scope with the other live themes on each 10-K's words (text only); nothing added to the anachronism
  list; CHEAP 125, FAIR 75, RICH 58 of 258 dates (RICH on all of 2022, CHEAP on all of 2024); the distribution read as a split moves 179
  classes, the batch's largest call, a five-year window 102, the history from 2019 100, adjusted EPS throughout 58; built in a new
  session without opening the 2008-2021 outcomes or findings (retro/README.md, "EXC 2022-2026").
  ISRG (Intuitive Surgical, Inc., Nasdaq: ISRG, CIK 1035267), the ninety-fifth ticker, sits in `staging/retrospective/ISRG` (2008-01-04 to 2026-12-11),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-17): the TMO machinery (`build_isrg.py`,
  `isrg_engine.py.tmpl`, `retro/generators/isrg/`); Yahoo's 1-for-2 reverse split of 2003-07-01 is the `splits` record (every per-share
  figure a model reads published after it), and its three-for-one factors of 2017-10-06 and 2021-10-05 follow every date and are undone
  (x9, prices as traded), the builder refusing a date on or after a factor without a record; EPS is GAAP diluted (the 2006 and Q1 2007
  non-GAAP measures remove stock-based compensation, which recurs: the AVGO, PFE, V and AMGN rule; no filing publishes a year excluding only
  one-offs); every year to 2003 is a loss (1999 $(7.61) to 2003 $(0.41)), so the last loss year takes the years before it (the MU FY2003
  rule) and the history and the P/E window start with FY2004 (2004-01-01; 4-6 years); FY2004 ($0.67) and FY2005 ($2.51, with the $22.2
  million one-time deferred tax benefit, under the mirror test) are kept at GAAP though both were taxed at little or nothing and 2006
  fully, so BEAR is 2006's -24.7% on every date (the batch's largest call: those years out move 58 classes); no EPS guide in any filing
  (the outlook is given on the calls), so the last full year's EPS stands (FY06 $1.89, FY07 $3.70, FY08 $5.12); BASE is the 8-K of
  2009-01-07's preliminary Q4 2008 revenue (+22%, an estimate for the quarter just ended read as its guide: the TMO and AMD rule), then
  its "approximately 15%" 2009 revenue expectation, else the latest quarter's revenue growth as reported, plus the net buyback
  (dilution); no margin guide, no dividend, the $300 million repurchase authorization of 2009-03-05 text only; the Si upgrade revenue
  deferral of Q1 2009 left in the prints as reported (no class either way); signals instruments and accessories, systems and total
  revenue growth and the GAAP operating and gross margin changes, rule T over the 1999-2006 filings as published (start-up years and
  the 2003 Computer Motion merger in); DURABLE (no 10-K contains "cyclical"), no live theme; da Vinci Si, Xi, SP and X, SureForm, Ion
  endoluminal and da Vinci 5 join the anachronism list; RICH 48, FAIR 25, CHEAP 32 of 105 dates (CHEAP from 2008-11-14 to 2009-07-17 but
  for 5 FAIR, RICH on 21 of the 24 from the Q2 2009 print); the signals at XBULL move 50 classes, at BEAR 25, rule T from 2002 11;
  verbatim 171/171, controls 18/18 (0 earlier, 0 inert), leak scan 6 benign hits, forward references 0, self-text 0 misses, firewall 0
  changes at 14 cutoffs; the branch `claude/isrg-valuation-analysis-QebH9`, any ISRG profile in `data/business_profiles.json`,
  `scripts/quality_classify.py`, `reports/*.json` and `reports/*.md`, any root signal model and the GLP1 theme's `hindsight_note` naming
  ISRG are 2026 analyses or hindsight labels, never inputs; the XEL, IBE and ENEL batches are separate (retro/README.md, "ISRG") From 2010 (a full-data batch,
  `gen_isrg_1013.py` appending to the 2008-2009 sheet, every earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none
  refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four more vintages (Item 6's five years, the years back to FY2004 carried with
  their source, `carried_from`; millions and 0.1 million shares from the FY2010 10-K, the rounded figures replacing the exact ones; no
  year restated); GAAP diluted EPS every year (FY09 $5.93, FY10 $9.47, FY11 $12.32, FY12 $15.98, the 2012 discrete tax benefits of $46.5
  million under the mirror test; the Q3 2012 and Q3 2013 prints with their discrete tax benefits as reported); no EPS or revenue guide for
  a year in any filing (the outlook on the calls), so the last full year's EPS stands and BASE is the latest quarter's revenue growth as
  reported (+74.4% on Q1 2010 against the deferral-reduced Q1 2009, -7.2% on Q3 2013), but for the 8-K of 2013-07-08's preliminary Q2
  2013 revenue (+7%, an estimate for the quarter just ended read as its guide, the TMO and AMD rule; one date); the five repurchase
  authorizations and the 2013 accelerated repurchase text only; DURABLE; CLOUD (live 2012-10-30) out of scope, no 10-K containing the
  word cloud (`cloud_note`, the TMO and SYK wording); no anachronism added; FAIR 155, CHEAP 46 (44 of them from 2013-03-08), RICH 8 of 209
  dates; the signals at BEAR move 149 classes, at XBULL 101, a five-year window 39, FY2004-FY2005 out 37, FY2012 without its tax benefits
  14; verbatim 253/253, controls 30/30 (0 earlier changes), leak scan 29 benign hits, forward references 0, self-text 0 misses, firewall 0
  changes at 29 cutoffs; built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "ISRG 2010-2013"). From 2014 (a full-data batch, `gen_isrg_1417.py` appending to the 2008-2013 sheet, every earlier fact asserted unchanged):
  208 dates, 2014-01-10 to 2017-12-29, none refused; the FY2013-FY2016 10-Ks are four more vintages, each the ten fiscal years to the
  latest one, and a Q4 print's year drops the first (FY2004 and the FY2003 loss note leave with the Q4 2014 print; the HON, UPS, WM and
  TMO rule, new in `build_isrg.py`); FY2012 and FY2013 at the Q4 2013 release's $14.84 and $15.88 excluding only the one-time tax benefits
  (the first ISRG filing that prints a year excluding only one-offs: the ACN rule, FY2012 restated from that release's date, `restates`;
  GAAP $15.98 and $16.73), GAAP from FY2014 (FY14 $11.11 with the litigation charges, FY15 $15.54, FY16 $18.73; the non-GAAP measures
  from Q2 2014 also remove share-based compensation and intangible amortization, which recur), every year kept by the one-off tests, so
  BEAR is 2013-2014's -30.0%/yr from the Q4 2014 print; no EPS or revenue guide for a year in any filing (the filed Q1 2014 transcript:
  "we will not be providing a revenue forecast"), so the last full year's EPS stands, and the five preliminary-results 8-Ks' revenue for
  the quarter just ended are that quarter's guide (the TMO and AMD rule), BASE the latest quarter's growth otherwise; the year's
  procedure growth estimates (2014-2017) display only (a volume component, `procedure_growth`); the prints as reported (the Q1 2014 Xi
  trade-out deferral and litigation accrual, the tax benefits, the 2017 excess tax benefits); the three-for-one split effective 2017-10-06
  (Yahoo's date) is the second `splits` record (`on_basis`, prices as traded); repurchases text only, no dividend; DURABLE; ECOMMERCE,
  STREAMING and ENERGY_TRANSITION read on each 10-K's words and out of scope (`theme_note`, text only), CLOUD still out of scope (the FY2015
  10-K's cloud an accounting standard); no anachronism added; RICH 184, CHEAP 16, FAIR 8 of 208 dates; the signals at XBULL move 139
  classes, a five-year window 24, the procedure estimates as revenue guides 19, FY2004-FY2005 out 15, GAAP throughout 12; verbatim 264/264, controls 39/39
  (0 earlier), forward references 0, self-text 0 misses, firewall 0 changes at 37 cutoffs; built in a new session without opening the
  2008-2013 outcomes or findings (retro/README.md, "ISRG 2014-2017"). From 2018 (a full-data batch, `gen_isrg_1821.py` appending
  to the 2008-2017 sheet, every earlier fact asserted unchanged): 209 dates, 2018-01-05 to 2021-12-31, none refused; the FY2017-FY2020
  10-Ks are four more vintages, a year carried from before the 2017 split keeping its own publication date (`eps_published`,
  `shares_published`, so `on_basis` restates it); the FY2018 10-K restates FY2016-FY2017 for ASC 606 (FY17 $5.77 from the Q4 2018
  release's twelve-month statement, its `restates`), FY2015 and earlier as first published (a seam); GAAP EPS every year (FY17 $5.67 with
  the Tax Act's $317.8 million, FY18 $9.49, FY19 $11.54, FY20 $8.82; each year's listed items under the one-off tests, the releases giving
  per-share effects only), FY2012-FY2013 keeping the company's figures; no EPS or revenue guide for a year, so the last full year's EPS
  stands; the four January preliminary 8-Ks' revenue for the quarter just ended are that quarter's guide, the procedure growth estimates
  display only, and the 8-K of 2020-04-08 withdraws the 2020 one (`withdrawn`, display only, new in `build_isrg.py`); Q4 2017's loss
  makes Q4 2018's EPS growth the CAT rule's (display only); the Q2-Q3 2020 Customer Relief Program credits stay in revenue as reported;
  the three-for-one split effective 2021-10-05 is the third `splits` record; the 2020-2021 releases' "Intuitive" read as a brand (the
  registrant's name unchanged); DURABLE, EV and CRYPTO read on the 10-Ks' words and out of scope (`later_theme_note`, text only), the
  FY2020 10-K's "Intuitive cloud" its own systems' connectivity; no anachronism added; RICH 206, FAIR 2, CHEAP 1 of 209 dates (FAIR and
  CHEAP only in March-April 2020); a five-year window moves 9 classes, the signals at XBULL 8, FY2017 without the Tax Act 1; built in a
  new session without opening the 2008-2017 outcomes or findings (retro/README.md, "ISRG 2018-2021").
  From 2022 (a full-data batch, `gen_isrg_2226.py` appending to the 2008-2021 sheet, every earlier fact asserted unchanged; ISRG's last
  range): 258 dates, 2022-01-07 to 2026-12-11 (the last date of the other 2022-2026 ranges), none refused, no Yahoo factor after the 2021
  split; the FY2021-FY2025 10-Ks reserve Item 6, so each vintage takes its statement of income's three years, the rest carried with their
  publication dates (each reprinted year equal to the earlier filing's on the 2021 split basis, asserted); GAAP EPS every year (FY21
  $4.66, FY22 $3.65, FY23 $5.03, FY24 $6.42, FY25 $7.87), each kept by the one-off tests on its Q4 release's listed items (the non-GAAP
  measures still remove recurring share-based compensation, amortization, expensed IP and excess tax benefits), FY2012-FY2013 at the
  company's figures until they leave the ten years, so BEAR is -30.1%/yr to the Q4 2023 print, then 2020's -23.6%; no EPS or revenue guide
  for a year, so the last full year's EPS stands; the five January preliminary 8-Ks' revenue for the quarter just ended are that quarter's
  guide (17%, 7%, 17%, 25%, 19%), BASE the latest quarter's growth otherwise; the procedure growth estimates display only, and from the Q4
  2024 release each release's filed "Financial Outlook" (procedures, a non-GAAP gross margin range, non-GAAP operating expense growth) is
  display only (`cost_outlook`, `procedure_words`, new in `build_isrg.py`: components, no revenue or operating margin guide, so no field);
  the Q3 2026 $450 million antitrust settlement charge and the 2026 IEEPA tariff refunds in the prints as reported; the 2022 repurchase
  authorization and accelerated repurchases and the May 2025 authorization (from the FY2025 10-K) text; the acquisition of the da Vinci and
  Ion distribution businesses text while pending (`deals`, new) and in the figures from 2026-03-01; DURABLE; GENAI out of scope (AI as
  Intuitive's own technology and a cyber risk; `genai_note`), GLP1 read as in scope (its scope's diabetes devices; the 10-Ks' bariatric
  surgery "to treat patients with morbid obesity and its secondary effects, such as diabetes") and on the watch list, company-acknowledged
  with no market read, from the FY2023 10-K's "weight loss drugs have adversely impacted our da Vinci surgical system bariatric procedures"
  (2024-02-02; the PEP and SBUX GLP1 rule, `glp1_acknowledged`, text only), the batch's theme call; no anachronism added; RICH 218, CHEAP
  35, FAIR 5 of 258 dates (CHEAP on 34 of 2026 on FY25's $7.87 at 43-58x against a 59x median); the signals at XBULL move 52 classes, a
  five-year window 46, the procedure estimates as revenue guides 13; built in a new session without opening the 2008-2021 outcomes or
  findings (retro/README.md, "ISRG 2022-2026").
  XEL (Xcel Energy Inc., NYSE: XEL, CIK 72903), the ninety-second ticker, sits in `staging/retrospective/XEL` (2008-01-04 to 2026-12-18),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-17): the WEC
  machinery (`build_xel.py`, `xel_engine.py.tmpl`, `retro/generators/xel/`) for the holding company formed by the 2000 merger of Northern
  States Power and New Century Energies (a pooling, earlier years restated), its consolidated figures and per-share data read, the
  subsidiaries' own filings and securities never used; prices as traded (Yahoo's one factor, the 1998-06-02 split, precedes every
  per-share fact read, asserted; the builder refuses any other). EPS is diluted EPS from continuing operations, each year from the latest
  filing that reports it: NRG Energy (its $3.5 billion 2002 loss, its 2003 Chapter 11 case and Xcel's exit) is in discontinued operations
  from the FY2003 10-K, so no year of the history holds NRG's losses and none is a loss (2002 $1.43; at its GAAP net $(5.77), a loss
  taking the years before it, 25 classes and 81 tiers move: the series' largest EPS call), 1997-1998 keeping NRG as first published (a
  seam that sets BEAR at -29.3%/yr, then 2000's -26.7%); the releases' ongoing EPS also leaves out PSR Investments' recurring COLI
  earnings, so 2006 and 2007 are GAAP ($1.35, $1.35) and 2008 the ongoing $1.45 (its only reconciling item the COLI settlement true-up);
  no year meets the one-off tests (1997's and 2000's merger charges, 2007's COLI settlement under half); the 8-K/A of 2007-12-13
  restating the FY2006 10-K (PSRI back in continuing operations after the Item 4.02 8-K of 2007-12-05) is the FY2006 vintage, and the Q2
  and Q3 2007 prints take their 10-Q/As' figures from 2007-12-14 (`restated`); each Q4 print's year extends the history until its 10-K;
  current-FY EPS the latest range's midpoint (FY2008 $1.45-1.55, then $1.45-1.50; FY2009 $1.45-1.55), the FY2007 range display only from
  the 4.02 8-K as its basis left out PSRI (`display_only_from`, the D encoding), so FY06's $1.35 stands in January 2008; no revenue or
  margin guide, so BASE is the latest quarter's revenue growth plus the buyback (dilution, -3.1% to -3.8%/yr); signals total retail
  electric sales growth (the release's table), revenue, the operating and continuing net margins and EPS, rule T over 1997-2006 (retail
  sales from 1999); dividends from each release's rate ($0.23 to $0.25 a quarter); DURABLE (no 10-K says cyclical), no live theme;
  "Steel for Fuel", "Rush Creek", "Marshall Fire" and "Smokehouse Creek" join the anachronism list; CHEAP 55, RICH 33, FAIR 17 of 105
  dates; the signals at BEAR move 55 classes, no EPS guide 34, a five-year window 34; any XEL profile in `data/business_profiles.json`,
  `scripts/quality_classify.py`, `reports/*.json` and any root signal model is a 2026 analysis, never an input; the IBE, ENEL and ISRG
  batches are separate (retro/README.md, "XEL"). From 2010 (a full-data batch, `gen_xel_1013.py` appending to the 2008-2009 sheet, every
  earlier fact asserted unchanged): 209 dates, 2010-01-08 to 2013-12-31, none refused, no Yahoo factor; the FY2009-FY2012 10-Ks are four
  more vintages (no year restated), each Q4 print's year extending the history until its 10-K (4-5 dates each); EPS at the company's
  ongoing figure where every item of the year's reconciliation is a one-off, as decided in 2008: 2009 $1.50 (the COLI program's legal
  costs; GAAP $1.49), 2010 $1.62 (the COLI settlement, the PSRI IRS adjustment and the Medicare Part D write-off; GAAP $1.61), 2011 GAAP
  $1.72 (no item), 2012 $1.82 (the prescription drug tax benefit restoring the 2010 write-off; GAAP $1.85), FY2008's ongoing $1.45 kept;
  the prints at the release's ongoing EPS where it reconciles both quarters (the 2013 SPS FERC refund of prior periods a one-off), GAAP
  where no item is listed; current-FY EPS the 'ongoing earnings guidance' midpoint, each range used as published (FY2010 $1.55-1.65 to
  FY2013 $1.85-1.95; FY2014 $1.90-2.05 never current), no range narrowed in numbers, the "upper half", "lower half" and "lower end" words
  keeping the range (3 classes the other way); still no revenue or margin guide (BASE the latest quarter's revenue growth plus the
  buyback); dividends $0.24 to $0.28 a quarter from the releases; BEAR from -26.7% to -4.8%/yr as 2000-2004 leave the history; DURABLE
  (no FY2009-FY2012 10-K says cyclical); CLOUD (live 2012-10-30) out of scope, the 10-Ks' only "cloud" the place name St. Cloud, Minnesota
  (`cloud_reading`, quoted, text only), no "offshore"; nothing added to the anachronism list; RICH 165, FAIR 38, CHEAP 6 of 209 dates (RICH
  on every date from 2011-01-28); the signals at BEAR or XBULL move 44 classes each, no EPS guide 31, the 2008 NRG reading 25, GAAP for
  2009-2012 0 (6 tiers); built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "XEL 2010-2013").
  From 2014 (208 dates, 2014-01-10 to 2017-12-29, none refused; `gen_xel_1417.py`): the FY2013-FY2016 10-Ks are four more vintages; EPS the company's
  ongoing 2013 $1.95 (GAAP $1.91, the SPS refund) and 2015 $2.09 (GAAP $1.94, the Monticello loss), 2014 $2.03 and 2016 $2.21 GAAP; every earnings 8-K accepted
  after the close, so counted from the next trading day; each year's range narrowed in numbers by its Q3 release; ECOMMERCE, STREAMING and ENERGY_TRANSITION
  read on each 10-K, out of scope; NYSE throughout (the Nasdaq listing of 2018-01-02 is recorded, never read); RICH 208 of 208, tiers AVOID 186, WATCHLIST 15,
  ACCUMULATE 7; only the signals at XBULL move classes (22) (retro/README.md, "XEL 2014-2017").
  From 2018 (a full-data batch, `gen_xel_1821.py`): 209 dates, 2018-01-05 to 2021-12-31, none refused, Nasdaq: XEL on all; the FY2017-FY2020
  10-Ks are four more vintages in whole millions; EPS the ongoing $2.30 for 2017 (the Tax Act's five cents out; GAAP $2.25), GAAP $2.47,
  $2.64 and $2.79 after it, equal to ongoing; the ranges raised or narrowed in numbers each used from its release; dividends at the 10-Ks'
  exact rates where the releases round them; EV and CRYPTO read, out of scope; RICH 194, FAIR 13, CHEAP 2, all 15 on 2021's +26.0% and
  +18.6% revenue growth, a fuel cost pass-through (at 0% growth all RICH) (retro/README.md, "XEL 2018-2021").
  From 2022, the last range (full data, `gen_xel_2226.py`): 259 dates, 2022-01-07 to 2026-12-18, none refused; five vintages without Item 6; EPS GAAP $2.96
  and $3.17, then the ongoing $3.35, $3.50 and $3.80 for 2023-2025 (a jury verdict and a workforce reduction, an old outage's refunds, the Marshall fire's
  settled claims; GAAP $3.21, $3.44, $3.42; 11 classes); the Q3 2023 release counts from a Friday and meets that close; GENAI and GLP1 read, out of scope;
  CHEAP 133, RICH 109, FAIR 17, the class following each print's signals (149 classes at BEAR, 98 at XBULL); 2026-12-18 CHEAP, BUY, 18.9x FY26E $4.13
  (retro/README.md, "XEL 2022-2026").
  IBE (Iberdrola, S.A., Mercado Continuo: IBE; Yahoo IBE.MC, euros), the ninety-third ticker, sits in `staging/retrospective/IBE` (2008-01-04 to 2026-12-11),
  the second ticker without SEC filings: www.iberdrola.com answered 403 to curl and the headless browser on 2026-12-17, so every fact comes
  from the CNMV's register of Iberdrola's filings (NIF A-48010615): relevant-fact notices with their registration date and time (results
  presentations and reports, the Strategic Plan 2008-2010, IBE-WATCH, the split and Energy East notices; curl reads the document links,
  the listing pages need the headless browser) and the scanned audited accounts (`www.cnmv.es/AUDITA/...`), read by tesseract through
  `retro/generators/ibe/ocr_ibe.py` (new) and checked against the statements' own arithmetic (one OCR digit corrected); the pre-2009 interim
  reports' register links answer an error page (unreachable, unused). The BMW and WEC machinery (`build_ibe.py`, `ibe_engine.py.tmpl`,
  `retro/generators/ibe/`); a notice counts from its registration time (after the 17:30 close, the next trading day), the accounts from the
  next trading day after the later of the register's date and the PDF's creation; the four-for-one split of 2007-10-08 is the `splits`
  record (prices as traded, 2004-2006 per-share facts ÷4). EPS is IFRS EPS from the accounts (basic, equal to diluted); the Spanish-GAAP
  accounts of 1997-2004 print none, so the history and the P/E window start with 2004 (the BMW reading; BEAR the 0% cap); no year near the
  one-off tests. Iberdrola reports cumulative periods, so a quarter is its period less the one before (each as its own document prints it).
  The Q4 2007 presentation prints no EPS, so 2007 enters with the FY2007 accounts (2008-03-17; FY06's €0.461 stands on the four dates
  between); the Q4 2008 report's €0.57 on year-end shares extends the history on one date. Guides: the Strategic Plan's 2010 targets are
  multi-year (display only); the Energy East presentation's 'Confirming 2008 EPS growth: ~25%' (from 2008-09-12) is a point on FY07's
  €0.525, the Q3 2008 'por encima del 27%' a bound (no field), no 2009 figure; no revenue or margin guide, so BASE is the latest quarter's
  revenue growth plus the net share change (ScottishPower, consolidated from 2007-04-23, and Energy East, from 2008-09-16, in as published).
  Signals revenue, gross margin ('Margen Bruto') and net profit growth and the EBIT and pre-tax margin changes, rule T on the IFRS 2005 and
  2006 changes (two values, the bounds rule); dividends €0.26, €0.271, €0.327 a year (the attendance premium excluded); DURABLE, OFFSHORE
  out of scope; outcomes stay vs SPY (the BMW question, for the owner); "Iberdrola Dividendo Flexible", "Avangrid", "Iberdrola Retribución
  Flexible" and "East Anglia One" join the anachronism list; CHEAP 103, FAIR 1, RICH 1 of 105 dates, BUY on all; BASE at 0% on the
  quarters against year-ago quarters without ScottishPower moves 28 classes, the signals at BEAR 25, every guide and EPS-date call 0; any
  IBE profile in `data/business_profiles.json`, `reports/*`, `scripts/quality_classify.py` and any root signal model is a 2026 analysis,
  never an input; the XEL, ENEL and ISRG batches are separate (retro/README.md, "IBE"). From 2010 (209 dates, 2010-01-08 to
  2013-12-31, none refused; every 2008-2009 fact asserted unchanged, the 105 earlier models byte for byte): the CNMV's interim
  financial information register (listaifi) adds the Q1 and Q3 'Informe trimestral' reports, dated by their 'Información financiera
  intermedia' relevant facts; the FY2009 accounts are a scan (OCR, pages 232 and 365, one digit corrected by the arithmetic), FY2010-FY2012
  text; the accounts count from the latest of the register's date, the PDF's creation and, new, its modification (FY2012 from
  2013-03-06; no earlier date moves); EPS each year from the latest accounts (2009 €0.556 then €0.532, 2010 €0.527 then €0.513, 2011
  €0.482 then €0.458, 2012 €0.459: IAS 33 restatements for the later scrip issues, the years before as first published, a seam; Yahoo
  books the scrip rights as dividends, no factor), each Q4 report's year-end-share EPS until the accounts; two revenue seams as published
  (Q4 2009 -35.4%, the FY2010 report's restated 2009); 2010-2012 guided in words and multi-year targets (display only), so the last full
  year's EPS stands; FY2013 from the Q1 2013 presentation's net profit 'Entre 0% y ‐5% vs. 2012' (new `np_growth_range`: the midpoint on
  FY2012's €2,840.7M over the Q1 2013 report's 6,281.184M shares, €0.4409); the remuneration as each results presentation states it, cash
  plus the scrip rights' guaranteed price (€0.326, €0.326, €0.300; 2008's €0.327 to 2011-02-24); the scrip issues, Qatar Holding's share
  issue, the Iberdrola Renovables merger and the 2013 capital reduction text (`capital_notes`), Elektro text until its 2011-04-28 close;
  CLOUD read on the accounts' words and out of scope (`theme_reads`: their one 'Cloud' is a US wind company), DURABLE; CHEAP 174, RICH 30,
  FAIR 5, BUY on all 209; the signals at BEAR move 64 classes, a five-year window 16, no share change in BASE 13, the FY2013 range unused
  5; verbatim 292/292, controls 38 (0 earlier), leak scan 0, forward references 0, self-text 0 misses, firewall 0 changes at 26 cutoffs;
  built in a new session without opening the 2008-2009 outcomes or findings (retro/README.md, "IBE 2010-2013"). From 2014 (208 dates, 2014-01-10 to 2017-12-29, none refused; every
  2008-2013 fact asserted unchanged, the 314 earlier models byte for byte): the same CNMV registers (results reports, the interim
  register's Q1 and Q3 reports, the Q3 2017 one a ZIP whose Spanish PDF is read, presentations, the buyback and deal notices), and the
  FY2013-FY2016 accounts, which now hold the individual and consolidated accounts (the consolidated statement read); EPS each year from
  the latest accounts (2013 €0.405 then €0.396, 2014 €0.366 then €0.359, 2015 €0.381 then €0.368, 2016 €0.421; IAS 33 scrip and 2012's IAS
  19 restatements, seams as published), each Q4 report's year-end-share EPS until the accounts, and new for IBE the ten fiscal years to the
  latest one (2004 leaves with the FY2014 accounts; a Q4 report's year beyond ten drops the earliest, no earlier date changes); the IFRS 11
  (2014 reports) and IFRIC 21 (2015 reports) restatements of the year-ago columns read as each document prints them; FY2013 kept by the
  one-off tests on its listed non-recurring items summed (+397 against the recurring 2.174,4: the revaluation's +1.535 and the impairments'
  -1.174; read gross, the mirror test would exclude it: 0 classes); the recurring net profit has no per-share figure, so IFRS EPS stands;
  guides in net profit: the Investor Day 2014's 2014 'B. Neto ≈2.300' a point (new kind `np_point`, over the Q4 2013 report's year-end
  shares, €0.3686) and the Q1 2016 presentation's '~5%' results growth a point on FY2015's net profit over the Q1 2016 report's shares (new
  kind `np_growth_point`, €0.3975), ended by the H1 2016 bound ('superior a la del EBITDA'), 2015 and 2017 in words, multi-year targets
  display only; remuneration €0.27, €0.27, €0.28, €0.31 for 2013-2016; the buyback programmes text; the UIL Holdings merger (agreed
  2015-02-26, completed 2015-12-16) and Elektro's incorporation into Neoenergia (agreed 2017-06-08, completed 2017-08-24) text until they
  close, then in the figures as published; CLOUD, ECOMMERCE (from the FY2013 accounts' reading), STREAMING and ENERGY_TRANSITION each read
  on the accounts' words and out of scope (no reserves or refinery; coal and gas bought as fuel; Longannet closed), the watch list empty,
  DURABLE; no Yahoo factor, no anachronism added; RICH on all 208 dates (10.3-18.2x the standing EPS against a 12.5-13.0x median), the
  signals at XBULL moving 6 classes and no other tested call any; verbatim 471/471, controls 56 (0 earlier, 0 inert), leak scan 0, forward
  references 0, self-text 0 misses, firewall 0 changes at 25 cutoffs; built in a new session without opening the 2008-2013 outcomes or findings
  (retro/README.md, "IBE 2014-2017"). From 2018 (209 dates, 2018-01-05 to 2021-12-30, none refused; every 2008-2017 fact asserted unchanged, the 522 earlier
  models byte for byte): the same CNMV registers to the relevant-fact register's end on 2020-02-08, then its successors, 'otra información
  relevante' (OIR) and 'información privilegiada' (IP), each notice with its own register number and time; the Q1 and Q3 reports of
  2018-2020 the interim register's Spanish document (`IFI<nreg>_3`); the FY2017-FY2019 accounts text PDFs and the FY2020 accounts the first
  ESEF filing (the consolidated XHTML, tags stripped, dated by the register and the ZIP's timestamps: from 2021-03-01); new: EPS from
  continuing operations (basic), as the accounts from FY2017 present the engineering and construction business apart and print no total
  EPS (2016 €0.423 restated, 2017 €0.478 then €0.458, 2018 €0.475 then €0.455, 2019 €0.534 then €0.520 with the perpetual bonds' interest
  deducted, 2020 €0.552; the years to 2015 as first published, a seam; 12 classes on the total), each Q4 report's year-end-share EPS for
  the one date before the accounts; FY2017 kept by the one-off tests on its listed items' net (+1.544 and -1.445/-1.455; read gross, the
  mirror test would exclude it: 12 classes); the Q1 2018 'cerca de 3.000 M€' a net profit point over the Q1 2018 report's shares
  (€0.4660), 2019 and 2020 guided in words (the last full year's EPS stands), the Q4 2020 presentation's 2021 '3.700-3.800 M EUR' a net
  profit range in euros (new kind `np_range`, its midpoint over the year-end shares, €0.5905); the Q1 2021 report's misprinted BAI rate
  recorded (`MISPRINTED_RATE`); remuneration €0.32, €0.351, €0.40, €0.42; one buyback a year (text); Infigen text until control
  (2020-08-21), Avangrid's PNM Resources merger pending on every later date, the lapsed 2018 Eletropaulo tender unencoded; EV and CRYPTO
  join the themes read on each accounts' words (`THEME_ORDER`), all out of scope (EV as load and its own charging business, blockchain a
  technology it adopts), DURABLE; no Yahoo factor, no anachronism added; RICH 157, FAIR 41, CHEAP 11 (every CHEAP and FAIR date on BASE:
  the +22-24% revenue quarters of 2017-2018 with Neoenergia, and Q2 2021 with the 2021 range); a five-year window moves 58 classes, the
  signals at XBULL 54 and at BEAR 51; verbatim 656/656, controls 61/61 (0 earlier), forward references 0, self-text 0 misses, leak scan 3
  coincidences in byte-identical 2008-2009 models, firewall 0 changes at 28 cutoffs; built in a new session without opening the 2008-2017 outcomes or
  findings (retro/README.md, "IBE 2018-2021"). From 2022 (258 dates, 2022-01-07 to 2026-12-11, the last-date rule, none refused; every 2008-2021 fact
  asserted unchanged, the 731 earlier models byte for byte; IBE's last range): the same CNMV registers (the OIR 'Resultados' notices for
  every quarter, the IP register's Capital Markets Days, deals and the 2025 share issue) and the FY2021-FY2025 accounts, ESEF filings whose
  consolidated XHTML is read from the register's ZIP (`esef_ibe.py`, new, which also reproduces the FY2020 conversion), each from the next
  trading day after the register's date and the ZIP's timestamps; IFRS EPS from continuing operations (basic) as from 2016 (2021 €0.585 to
  2025 €0.845; 2024 €0.840, then €0.590 as the FY2025 accounts restate it with the Mexican business discontinued), each Q4 report's
  year-end-share EPS for the one date before the accounts, no year near the one-off tests; the Q4 2021 presentation's 2022 net profit
  range of 4.000-4.200 M EUR a field (`np_range`, €0.6440, used as published though the 2020 plan had stated it with the then pending PNM
  merger) and the FY2023 presentation's 2024 growth of 5-7% (`np_growth_range`, €0.8017) until the Q1 2024 presentation revises it in
  words; every other guide no field (`no_field`, new, its reason in the model): words, one-sided bounds and figures that leave out
  recurring items (the 2023-2024 Spanish revenue levy, the gains of the yearly asset rotation, from the CMD 2025 the UK capital
  allowances), so the last full year's EPS stands; the 2026 prints read on the reported net profit as the statement splits off Mexico
  (year-ago columns restated); dividends €0.44 to €0.68; the buybacks and the €5,016.6M accelerated placement of July 2025 (no rights, no
  Yahoo factor) text; the Mexican sales, the Avangrid and Neoenergia minority buy-outs and Electricity North West in the figures from the
  filing that states each completed, Caruna pending, PNM ended by its termination (`deal_terminations`, new); GENAI and GLP1 read on the
  accounts' words and out of scope with the others (AI a technology the group adopts, data centres load; 'GLP' is liquefied petroleum
  gas), the later 'cíclic' words read as not the business (`kind_reading_later`), DURABLE; no anachronism added; RICH 186, CHEAP 66, FAIR
  6 (CHEAP and FAIR all in 2022 to 2023-07-21, RICH on every date from 2023-07-28); the signals at XBULL move 61 classes, at BEAR 37, a
  five-year window 18, the 2022 range unused 12; built in a new session without opening the 2008-2021 outcomes or findings
  (retro/README.md, "IBE 2022-2026").
  JNJ (Johnson & Johnson, NYSE: JNJ, CIK 200406), the hundred-and-fifth ticker, sits in `staging/retrospective/JNJ` (2008-01-04 to 2026-12-18),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-21): the AMGN
  machinery (`build_jnj.py`, `jnj_engine.py.tmpl`, `retro/generators/jnj/`) with a dated fiscal calendar (the Sunday nearest December 31,
  each end from its own 10-K); prices as traded (Yahoo's last split 2001-06-13, before every per-share fact, one basis); EPS is GAAP diluted
  from the Exhibit 13 Summaries (1997 $1.01 to 2008 $4.57, ten full years, no year distorted), as the figures excluding special items also
  remove purchased in-process R&D, which recurs; every 2007-2009 EPS guide is on that basis (shown only), so the last full year's GAAP EPS
  stands; BASE the latest quarter's worldwide operational growth plus the buyback; signals U.S., international and total sales growth and
  the gross and pre-tax margin changes, rule T over the FY2006 10-K's 1996-2006 Summary; DURABLE, no live theme; 20 later JNJ product names
  join the anachronism list; CHEAP and BUY on all 105 dates; a five-year window moves 14 classes, the signals at BEAR 13, the guides as
  fields 0; any JNJ profile, report or root signal model is a 2026 analysis, never an input (retro/README.md, "JNJ"). From 2010: 209
  dates to 2013-12-31, none refused (`gen_jnj_1013.py` appends to the sheet); GAAP EPS still (FY09 $4.40 to FY12 $3.86), the guides
  'excluding special items' shown only, as they remove in-process R&D and the litigation items listed every year; Synthes as published;
  dividends from the April 8-Ks; CLOUD out of scope (`theme_reads`, per vintage); CHEAP 107 to 2012-01-20, RICH 102 from the Q4 2011
  print (FY11 $3.49, BEAR -27.0%/yr); the guides as fields move 88 classes (retro/README.md, "JNJ 2010-2013"). From 2014: 208 dates to 2017-12-29, none refused (`gen_jnj_1417.py`
  appends); GAAP EPS still (FY13 $4.81 to FY16 $5.93), the adjusted guides also removing amortization from 2015, shown only; new:
  the sales guides in dollars from the Q4 2015 release feed BASE (the stated operational growth where given, else growth on the last
  year; the 8-K of 2016-01-19's FY2015 range a guide for the year just ended); four live themes out of scope on the 10-Ks' words;
  RICH and AVOID on all 208 dates, BEAR 2011's -27.0%/yr; no tested call moves more than 2 classes (retro/README.md, "JNJ 2014-2017").
  From 2018: 209 dates to 2021-12-31, none refused (`gen_jnj_1821.py`); FY2017 ($0.47, the provisional $13.6 billion tax charge) excluded
  by the AAPL test ("ex-FY17"; kept, 0 classes), FY18-FY20 GAAP; the guides are tables from Q1 2019, operational sales growth as BASE, the
  2021 guides with the COVID-19 vaccine; the 8-K of 2019-10-23 revises the Q3 2019 print (`restated`, new in the builder); EV and CRYPTO
  out of scope; RICH and AVOID on all 209; the adjusted guides as fields move 73 classes (retro/README.md, "JNJ 2018-2021").
  From 2022: 259 dates to 2026-12-18, none refused (`gen_jnj_2226.py`); GAAP EPS still, from continuing operations once Kenvue is
  discontinued (Q3 2023; the exchange offer books no Yahoo factor: no distribution), FY2022 recast by the 8-K of 2023-08-30 from its date
  (`history_restatements`, new); every year kept by the one-off tests (FY2023's talc charges 77% of net); the adjusted guides shown only,
  the operational sales guides BASE; GENAI out of scope, GLP1 in scope off the watch list; RICH 206, FAIR 36, CHEAP 17; the adjusted
  guides as fields move 219 classes, total EPS 100 (retro/README.md, "JNJ 2022-2026").
  ABBV (AbbVie Inc., NYSE: ABBV, CIK 1551152), the hundred-and-first ticker, sits in `staging/retrospective/ABBV` (2013-03-15 to 2026-12-18; 2008-01-04 to 2013-03-08 refused),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-21): the PM machinery (`build_abbv.py`
  with its gate, `abbv_engine.py.tmpl`, `retro/generators/abbv/`); Abbott distributed AbbVie on 2013-01-01 and the stock traded regular way
  from 2013-01-02 (Yahoo's series starts there), Abbott's history and prices never substituted, so 261 dates have no close; the information
  statements print "N/A" historical EPS (pro forma only, unused) and no Q4 2012 release was filed, so 10 more are refused until the FY2012
  10-K (2013-03-15, during the session) prints 2008-2012 EPS on the 1,577 million shares distributed (the PYPL and PM reading; the pro forma
  2011 $2.03 would admit the 10, the owner's call); GAAP EPS, as the adjusted EPS removes recurring amortization and IPR&D (shown only);
  FY12's $3.35, then the GAAP guide midpoints ($2.71, $2.69, $2.55); BASE the operational growth, no buyback, no margin step; DURABLE, no
  theme in scope; RICH and AVOID on all 43 dates (the window is the stock's first year); no tested encoding moves a class; ABT, DHR, MRK,
  JNJ and BSX are separate (retro/README.md, "ABBV"). From 2014: 209 dates, 2014-01-03 to 2017-12-29, none refused; GAAP EPS still (FY13
  $2.56, FY15 $3.13, FY16 $3.63), FY2014 ($1.10) excluded by the AAPL test on the Shire costs after tax ("ex-FY14"; kept, 49 classes); each
  Q4 release's year until its 10-K; the GAAP ranges as published, two 8-K revisions, the Q3 2014 range no field (it fails the test); the
  2014 $19B revenue guide BASE; Pharmacyclics and Stemcentrx as published; RICH 84, FAIR 43, CHEAP 82; built in a new session without
  opening the 2013 outcomes or findings (retro/README.md, "ABBV 2014-2017"). From 2018: 209 dates to 2021-12-31, none refused; GAAP EPS still (FY17 $3.30
  with the Tax Act, FY18 $3.66 with the Stemcentrx impairment, FY19 $5.28, FY20 $2.72), every year kept by the one-off tests, the history the ten
  fiscal years to the latest one; standalone 2020 guides to the Allergan close, then combined; revenue guides ($32B for 2018, 8.0% for 2020) as BASE,
  the reported growth standing in for the five pro forma "comparable operational" quarters (40 classes); EV and CRYPTO out of scope; CHEAP 171, FAIR
  30, RICH 8; built in a new session without opening the 2013-2017 outcomes or findings (retro/README.md, "ABBV 2018-2021"). From 2022:
  259 dates to 2026-12-18, none refused; GAAP EPS still (FY21 $6.45, FY22 $6.63, FY23 $2.72, FY25 $2.36), FY2024 ($2.39) excluded on its
  after-tax one-offs, the emraclidine impairment above all ("ex-FY24"; kept on their net, 0 classes); only the Q4 2021 release guides GAAP
  EPS ($9.26-9.46, standing through 2022's adjusted-only updates), later years adjusted only, so the last full year's GAAP EPS stands (the
  adjusted guides as fields move 237 classes); GENAI and GLP1 out of scope; RICH 207, FAIR 39, CHEAP 13 (retro/README.md, "ABBV 2022-2026").
  ABT (Abbott Laboratories, NYSE: ABT, CIK 1800), the hundred-and-third ticker, sits in `staging/retrospective/ABT` (2008-01-04 to 2026-12-18),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-21): the AMGN and LLY machinery
  (`build_abt.py`, `abt_engine.py.tmpl` with the HON bounds-rule lines, `retro/generators/abt/`); GAAP diluted EPS from continuing
  operations, as the EPS "excluding specified items" also removes recurring in-process R&D, cost reduction and integration costs; 2001 and
  2006 fail the one-off test, so the FY2006 vintage's history is 2002-2005 and from the Q4 2007 print the history and P/E window start
  with 2007 (one to three years, the bounds rule); the GAAP EPS ranges' midpoints, sales guides in words (BASE the latest quarter's growth
  ex-exchange); the Hospira spin-off a `distributions` record, the 2013 AbbVie factor undone and refused from; DURABLE, no live theme;
  CHEAP 104, FAIR 1 of 105 dates; the signals at BEAR move 10 classes, every EPS-basis reading at most 3; any ABT profile or root model is a
  2026 analysis, never an input; ABBV, DHR, MRK, JNJ and BSX are separate (retro/README.md, "ABT"). From 2010: 209 dates to 2013-12-31, none
  refused; the FY2009-FY2012 10-Ks four more vintages, GAAP every year ($3.69, $2.96, $3.01, $3.72; each passes the one-off tests), the GAAP
  EPS ranges as published; the AbbVie separation (2013-01-02) a second `distributions` record, prices as traded, the history keeping AbbVie
  as published while the FY2013 guides are without it; CLOUD out of scope; CHEAP 121, RICH 73, FAIR 15 (RICH on all 50 dates from the Q4
  2012 print); the ongoing EPS moves 38-46 classes; built in a new session without opening the 2008-2009 outcomes (retro/README.md, "ABT 2010-2013"). From 2014:
  209 dates to 2017-12-29, none refused; the FY2013-FY2016 10-Ks restate earlier years without AbbVie, then the Mylan and Zoetis
  businesses (Q4 2013 and Q4 2014 prints `restates`); 2012 re-tested on that basis is distorted by its debt extinguishment loss, so the
  history and window start with 2013 (kept: 147 classes); GAAP still; 2016 ($0.71) distorted, excluded ("ex-FY16"); 2017 BASE the
  reported growth with St. Jude Medical (comparable growth pro forma, shown only); RICH 136, CHEAP 54, FAIR 19 (retro/README.md, "ABT 2014-2017"). From 2018:
  209 dates to 2021-12-31, none refused; GAAP still (FY18 $1.31, FY19 $2.06, FY20 $2.49); 2017 ($0.20, the tax reform charge) is distorted,
  excluded with 2016 left a gap ("would leave neither", the MU reading), then from the Q4 2018 print it takes the years before it, so the
  history and window start with 2018 (gaps only: 91 classes); the Q1 2020 suspension voids the FY2020 guides, "at least" figures are bounds;
  the fiscal-year organic sales guides and else the quarter's organic growth are BASE; CHEAP 130, RICH 64, FAIR 15 (retro/README.md, "ABT 2018-2021").
  From 2022: 259 dates to 2026-12-18, none refused; GAAP still; 2024 ($7.64, the $7.497 billion valuation allowance release) fails the
  mirror test, excluded ("ex-FY24"), then from the Q4 2025 print the history and window start with 2025; 'at least' GAAP figures are
  bounds and from 2025 every EPS guide is adjusted only (no field); organic sales ranges are BASE, those excluding COVID-19 tests and the
  2026 comparable (pro forma, Exact Sciences) ones not; GENAI out of scope, GLP1 in scope off the watch list; CHEAP 161, RICH 51, FAIR 47 (retro/README.md, "ABT 2022-2026").
  BSX (Boston Scientific Corporation, NYSE: BSX, CIK 885725), the hundred-and-sixth ticker, sits in `staging/retrospective/BSX` (2008-01-04 to 2026-12-18),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-21): the AMGN machinery (`build_bsx.py`,
  `bsx_engine.py.tmpl`, `retro/generators/bsx/`); EPS 2002-2005 at the company's EPS excluding net special charges ($0.50, $0.62, $1.63,
  $1.82; purchased R&D read as an acquisition's one-off, the SYK reading, though booked every year: the batch's deciding call, GAAP moves 9
  classes); 2001 a loss taking the years before it (history and window from 2002); 2006-2008 GAAP losses (the adjusted EPS removes recurring
  amortization), each excluded as the latest year and then a gap, so FY05's $1.82 stands to the first filed fiscal-year guide (FY2009 GAAP
  midpoints from 2009-04-21; the 2007-2008 full-year guides were call-only); BASE the next quarter's net sales guide against the year-ago
  quarter, less the Guidant share dilution; the 8-Ks of 2009-02-26 and 2009-11-06 restate prints; DURABLE, no live theme; CHEAP 96, RICH 8,
  FAIR 1 of 105 dates; any BSX profile in `data/business_profiles.json`, `reports/*` and `scripts/quality_classify.py` is a 2026 analysis,
  never an input; ABBV, DHR, ABT, MRK and JNJ are separate (retro/README.md, "BSX"). From 2010 (`gen_bsx_1013.py`): 209 dates to 2013-12-31,
  none refused; FY2009, FY2010 and FY2012 losses excluded, FY2011 kept at GAAP $0.29 (its listed one-offs summed; on its charges alone 52
  classes of 2013 move, the batch's call); the GAAP guide midpoints, a loss guide leaving FY05's $1.82 (40 dates of 2010) or FY11's $0.29;
  three 10-Q restatements; U.S. and international n/r from Q1 2013; CLOUD out of scope; CHEAP 137, RICH 71, FAIR 1; built in a new
  session without opening the 2008-2009 outcomes or findings (retro/README.md, "BSX 2010-2013"). From 2014 (`gen_bsx_1417.py`): 209 dates to
  2017-12-31, none refused; FY2013 and FY2015 losses, FY2014 ($0.20) and FY2016 ($0.25) excluded as distorted by their listed one-offs
  summed (kept, 48 classes of 2017 move, the batch's call), so FY11's $0.29 is the only EPS year from 2016 (`bsx2_engine.py.tmpl`, the bounds
  rule); the GAAP guide midpoints as published, the operational next-quarter ranges from 2016, the releases' stated U.S. or international
  growth as the signals; RICH and AVOID on all 209; built in a new session without opening the 2008-2013 outcomes (retro/README.md, "BSX 2014-2017").
  From 2018 (`gen_bsx_1821.py`): 209 dates to 2021-12-31, none refused; FY2017 ($0.08, the TCJA) excluded by the AAPL test and FY2019
  ($3.33, the $4,102M deferred tax benefit) by its mirror, FY2018 kept at GAAP $1.19, FY2020 a loss; the 2020-03-30 withdrawal (`withdrawn`)
  leaves FY18's $1.19 for 2020; reported-growth quarter guides and the preliminary sales 8-Ks (the TMO rule) as BASE; U.S. and
  international dollars again; EV and CRYPTO out of scope; RICH 200, FAIR 8, CHEAP 1; FY2017 kept moves 188 classes; built in a new
  session without opening the 2008-2017 outcomes (retro/README.md, "BSX 2018-2021").
  From 2022 (`gen_bsx_2226.py`; BSX's last range): 259 dates to 2026-12-18, none refused; Item 6 reserved, so three statement years per
  vintage; FY2022 ($0.45) excluded by the AAPL test on its summed one-offs (kept, 61 classes), FY2021 and FY2023-FY2025 kept at GAAP; the 8-K
  of 2025-05-28's GAAP EPS "not reaffirming" voids that field only (`scope` "eps"), the 2026 guides are adjusted only (`adj_only`, FY25's $1.94
  stands), the 8-K of 2026-09-08 is a withdrawal; GLP1 in scope, off the watch list; RICH 115, CHEAP 87, FAIR 57; built in a new session
  without opening the 2008-2021 outcomes (retro/README.md, "BSX 2022-2026").
  DHR (Danaher Corporation, NYSE: DHR, CIK 313616), the hundred-and-second ticker, sits in `staging/retrospective/DHR` (2008-01-04 to 2026-12-18),
  a full-data batch (www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-21): the TMO machinery (`build_dhr.py`,
  `dhr_engine.py.tmpl`, `retro/generators/dhr/`); four vintages (the FY2006-FY2008 10-Ks and the 8-K of 2007-10-31 recasting FY2006 for the
  power quality sale); the 1998 and 2004 splits are `splits` records, Yahoo's 2010 split and 2016 and 2023 distribution factors undone (dates
  from 2010-06-14 refused until encoded); EPS at the company's adjusted figure, which excludes only listed one-offs (the ACN rule: FY06 $3.24,
  then $3.20 continuing, FY07 $3.83, FY08 $4.23), GAAP otherwise, no year excluded; no guide in any filing (the rollover rule), BASE the latest
  quarter's core growth as stated; signals core growth, EPS growth, sales growth and the operating and net margin changes, rule T over
  1997-2006; CYCLICAL on the 10-Ks' own risk factor (label only), no live theme; Fortive, Envista and Veralto join the anachronism list;
  CHEAP 97, RICH 5, FAIR 3 of 105 dates; the signals at BEAR move 58 classes, a five-year window 25, GAAP EPS 8; any DHR profile, report or
  root signal model is a 2026 analysis, never an input; ABBV, ABT, MRK, JNJ and BSX are separate (retro/README.md, "DHR"). From 2010 (a full-data batch,
  `gen_dhr_1013.py` appending, every earlier fact asserted unchanged): 209 dates to 2013-12-31, none refused; the 2010-06-14 split a third
  `splits` record; five vintages (FY2009-FY2012 10-Ks, the 8-K of 2011-04-21 recasting for Pacific Scientific Aerospace, whose GAAP FY10 $2.58
  with the Apex gain anchors 41 dates: 27 classes the other way); EPS ranges from the Q4 2011 release (FY2012 GAAP, FY2013 adjusted) as
  `guides`; CLOUD out of scope; CHEAP 124, RICH 55, FAIR 30 (retro/README.md, "DHR 2010-2013"). From 2014: 209 dates to 2017-12-29,
  none refused; the Fortive spin-off (Yahoo's 1319:1000 factor of 2016-07-05) is a `distributions` record, prices as traded, the history
  keeping Fortive until the Q4 2016 release and FY2016 10-K restate it (a seam); from the 2015 guidance the adjusted EPS also removes
  amortization, so the GAAP forecast-table ranges are the guides and the history GAAP from FY2015 (FY13 $3.42, FY14 $3.68 adjusted); the
  FY2014-FY2015 core revenue ranges are BASE; RICH 199, FAIR 7, CHEAP 3; the adjusted guides move 45 classes (retro/README.md, "DHR 2014-2017"). From 2018: 209 dates
  to 2021-12-31, none refused; GAAP EPS still (FY17 $3.50 to FY20 $4.89), the GAAP forecast-table ranges the guides; Envista split off by an
  exchange (no factor, discontinued from Q4 2019, the FY2019 10-K a seam) and Cytiva in as published; the 8-K of 2020-04-13 withdraws the 2020
  guidance (`withdrawals`), so FY19's $3.26 and FY20's $4.89 stand; quarter core growth guides first (`q_rev_guides`); EV and CRYPTO out of
  scope; RICH 208, FAIR 1; a five-year window moves 63 classes, the adjusted guides 62 (retro/README.md, "DHR 2018-2021").
  From 2022: 259 dates to 2026-12-18, none refused; GAAP EPS still (FY21 $8.50, FY22 $9.66, FY23 $5.65, FY24 $5.29, FY25 $5.03); no GAAP
  range is filed, and from 2025 the releases' adjusted-only EPS ranges (amortization out) are shown only, so the last full year's EPS stands
  (as fields with the adjusted history, 116 classes); the Veralto spin-off (Yahoo's 1128:1000 factor of 2023-10-02) a second `distributions`
  record, prices as traded; core growth guides in numbers as BASE; GENAI and GLP1 out of scope; RICH 160, CHEAP 85, FAIR 14
  (retro/README.md, "DHR 2022-2026").
  MRK (Merck & Co., Inc., NYSE: MRK, CIK 64978; from the 2009-11-03 Schering-Plough merger the successor registrant CIK 310158), the hundred-and-fourth ticker, sits in `staging/retrospective/MRK` (2008-01-04 to 2026-12-18),
  a full-data batch (www.sec.gov, data.sec.gov and EDGAR full-text search served edgar.py's generic client name on 2026-12-22): the ABT
  machinery (`build_mrk.py`, `mrk_engine.py.tmpl`, `retro/generators/mrk/`); the reverse merger's New Merck (formerly Schering-Plough)
  takes the listed MRK shares one for one under the same name and symbol (`successor_issuers`, the VMC, DUK and MNST reading, text only);
  prices as traded (the 1999 split on one basis with every per-share fact; no Yahoo factor for the 2003 Medco Health spin-off; the 2021
  Organon factor undone, dates from it refused); EPS GAAP diluted from continuing operations, as the non-GAAP figure also removes the
  restructuring costs booked every year; 2007 ($1.49, the Vioxx settlement) fails the AAPL FY2002 test, so from the Q4 2008 print the
  history and window start with 2008 (59 classes if kept, the largest call); GAAP EPS ranges as current-FY EPS, the 12-11-2007 range
  failing the test, the Q2 2008 words and the merger's close read as withdrawals; DURABLE, no live theme; CHEAP 50, RICH 47, FAIR 8 of 105
  dates; any MRK profile, report or root signal model is a 2026 analysis, never an input (retro/README.md, "MRK"). From 2010: 209 dates
  to 2013-12-31, none refused; GAAP still (the non-GAAP also removes recurring purchase accounting, left out of the one-off tests: the
  call), so 2009 (the mirror test: the partnership and Merial gains) and 2010 (the AAPL test) are distorted, gaps until 2011 is kept, then
  the history and window start with 2011; GAAP range midpoints, FY2010's dollar revenue range and "at or near" flat as BASE; RICH 160,
  CHEAP 28, FAIR 21; 2010 kept moves 152 classes (retro/README.md, "MRK 2010-2013"). From 2014: 208 dates to 2017-12-29, none refused;
  GAAP still, every year kept (2014's $4.07 with the Consumer Care gain passes the mirror test on the frozen tax apportionment, the call:
  excluded, 54 classes), the 8-K of 2017-02-23 restating 2016 to $1.41; GAAP range midpoints, the dollar revenue ranges as BASE; four live
  themes out of scope on each 10-K's words; RICH 167, CHEAP 23, FAIR 18; the non-GAAP guides move 187 classes (retro/README.md, "MRK 2014-2017"). From 2018: 209 dates to 2021-12-31, none refused; 2017 ($0.93, the tax reform
  charge and the AstraZeneca charge) distorted by the AAPL test, excluded, then from the Q4 2018 print the history and window start with 2018;
  2018-2020 GAAP kept; GAAP range midpoints, 2021's stated sales growth over the dollar range; the Organon spin-off (2021-06-03, Yahoo's
  1048:1000) a `distributions` record, prices as traded, the history keeping Organon, Q2-Q3 2021 continuing operations; CHEAP 170, RICH 23,
  FAIR 16; the signals at BEAR move 60 classes, the non-GAAP guides 35, 2017 kept 17 (retro/README.md, "MRK 2018-2021"). From 2022: 259 dates to 2026-12-18, none refused; GAAP
  still; the FY2021 10-K restates 2019-2020 to continuing operations and 2020 ($1.78), re-tested on that basis, is distorted (the
  equity marks recurring; kept, 85 classes), so the window starts with 2021; 2023 ($0.14) distorted, then the window from 2024; the
  business development charges the releases list per share count as one-offs; non-GAAP-only outlooks from Q2 2023 give no field (the
  last full year stands); RICH 131, CHEAP 117, FAIR 11 (retro/README.md, "MRK 2022-2026").

## The ELV, VRTX, GILD, SNW, AZN and NOV batch

<!-- ELV notes start -->
  ELV (WellPoint, Inc., NYSE: WLP on these dates; Anthem, Inc. to 2004, later Anthem and Elevance Health; the 107th ticker, in staging):
  105 weeks, 2008-01-04 to 2009-12-31, none refused. ELV is only the series key. A managed-care insurer on the UNH signal set in its own
  terms (premiums, benefit expense ratio, fees, SG&A ratio, operating gain margin); revenue is operating revenue, the guided measure. GAAP
  EPS: the adjusted $5.48 for 2008 also drops realized losses, which recur. FY1999 is distorted, so the history starts with FY2000 (2000-2001 on
  the listing's shares); the window runs from the 2001-10-30 listing. One split, 2005-06-01. No dividend. The FY2009 guide stays at
  $5.06-5.12, without the NextRx gain. Merger shares make the buyback term negative (BASE about -10 to -12%/yr). CHEAP 101, RICH 4, BUY on
  all; FY1999 or the 2000-2001 EPS move 4 classes, the signals at BEAR 25, the adjusted basis none. To extend: a dividend encoding, the
  change of name and symbol (retro/README.md, "ELV").
  2010-2013: 209 more weeks to 2013-12-31 (`gen_elv_2010.py`), still WellPoint (WLP). "At least" EPS guides are bounds, no field, so the last
  year's EPS stands in 2010 and 2013 and to July of 2011 and 2012. FY2009 stays at GAAP $9.88 with the NextRx gain (49.75% of net income, the
  rule's line 50%): the largest call, 39-80 classes. First dividend 2011-02-24 ($1.00 a year, then $1.15, $1.50). Cost of products joins cost
  of drugs in operating gain; CLOUD does not apply. CHEAP 154, RICH 28, FAIR 27; BUY 170, ACCUMULATE 39. Bounds as points move 40 classes,
  the signals 55-64. To extend: check the January-February 2014 filings for restated years; the change of name and symbol.
  2014-2017: 209 more weeks to 2017-12-29 (`gen_elv_2014.py`); Anthem, Inc. (ANTM) from 2014-12-03 (`company_names`). EPS is from continuing
  operations from the FY2013 10-K (1-800 CONTACTS discontinued: 2012 $8.17, 2013 $8.67, 2014 $8.96). 17 EPS guides are bounds, no field.
  `deals` (Cigna among them) are text only; ECOMMERCE, STREAMING, ENERGY_TRANSITION and CLOUD do not apply. RICH 207, FAIR 2; AVOID 175,
  WATCHLIST 20, ACCUMULATE 14: the ten-year median P/E is 10x, the price 10-21x. The signals move at most 52 classes, any other call at most
  5; the adjusted basis moves 110 tiers, FY2009 52-66. The share count of FY2005 turns the buyback term (+9%/yr) on 2015-02-27. To extend:
  test FY2017 for one-off tax-law benefits; EV and CRYPTO need readings. Never run the sensitivities while the firewall runs.
  2018-2021: 209 more weeks to 2021-12-31 (`gen_elv_2018.py`), still Anthem (ANTM). FY2017 stays at GAAP $14.35 (tax benefit 41% of the income
  without it). All 16 EPS guides are bounds, so the last year's EPS stands: the largest call, 35 classes and 77 tiers. The FY2020 revenue guide is
  withdrawn on 2020-04-29 (`withdrawn`). Product revenue (IngenioRx) is in the fee signal, its cost in `drugs_m`. Suits and deals are text only. RICH
  172, FAIR 30, CHEAP 7 (all but 2020 is RICH); AVOID 160, ACCUMULATE 19, WATCHLIST 17, BUY 13. To extend: the 2022 change of name
  and symbol, GENAI and GLP1 readings, the FY2021 10-K's missing five-year table, insurance accounting in 2023.
  2022-2026: 259 more weeks to 2026-12-18 (`gen_elv_2022.py`), the last range; Elevance Health, Inc. (ELV) from 2022-06-29 (`company_names`). 15 of 20 EPS
  guides are bounds, no field: the largest call, 18 classes and 118 tiers (in 2026 FY25's $25.21 stands above "At least $22.00"). Revenue outlooks are words
  from FY2024, no field (14 classes). 2021-2022 EPS are restated for insurance accounting from the FY2023 10-K; no 10-K has a five-year table. SG&A is the
  company's operating expense from 2023. GENAI and GLP1 do not apply (`ai_text`). The CMS notice of 2026 is text only. RICH 185, CHEAP 72 (2024-12-06 to
  2026-04-17), FAIR 2; AVOID 136, BUY 110, WATCHLIST 9, ACCUMULATE 4. To extend: the week of 2026-12-21, then the Q4 2026 release.
<!-- ELV notes end -->

<!-- VRTX notes start -->
  VRTX (Vertex Pharmaceuticals Incorporated, Nasdaq: VRTX, CIK 875320), the hundred-and-eighth ticker, sits in `staging/retrospective/VRTX`:
  565 dates, 2012-02-03 to 2013-12-31 (101) and 2018-02-02 to 2026-12-18 (464); 2008 to 2012-01-27 and 2014-01-03 to 2018-01-26 are refused (`GATE.md`).
  VRTX 2008-2013 (`build_vrtx_2012.py`, its own engine; losses only from 1997 to 2010). **The 101 models rest on an exception
  by the owner (2026-12-22, before any model or outcome): 2011's GAAP $0.14 anchors although the one-off test excludes it** (listed one-offs net to
  a $201.3M benefit; without them a $171.8M loss). VRTX and 2011 only, to 2013-12-31
  (`OWNER_KEEPS_THROUGH`; the owner: "Stop at 2013"); every one says "OWNER EXCEPTION"; `build_vrtx.py --rule` shows the rule without it
  (all 314 refused). Never carry it to another ticker or year.
  The MRNA short-history path: history and window from FY2011, FY2012 a loss (ex-FY12 from 2013-01-30), BASE on the year's revenue guide (INCIVEK
  sales for 2012, total revenue for 2013), VRTX's own rule T (2001-2010). CHEAP 43, FAIR 7, RICH 51. One EPS year carries every price, so the
  classes are weak evidence; the INCIVEK guide's base moves 36 of them. Yahoo has one split (2000) and no dividend
  (retro/README.md, "VRTX", "VRTX 2008-2013"; `FINDINGS.md` is hindsight).
  VRTX 2014-2021 (418 dates): 213 refused to 2018-01-26, 205 built from 2018-02-02. 2011 and 2012 turn positive on continuing operations in the
  FY2014 10-K, and the one-off test excludes both. 2017's $1.04 is the first anchor (its listed one-offs net to a $73.7M benefit: the deciding
  call). 2018's $8.09 is distorted by the $1.5B valuation allowance release, so $1.04 also anchors 2019; then 2019 $4.51 and 2020 $10.29. BASE is
  the fiscal-year product revenue guide. Signals: revenue, product revenue, R&D, opex gap, pre-tax margin (rule T on 2009-2017). CHEAP 135,
  RICH 50, FAIR 20. BULL and XBULL prices from 2020 on are extreme (growth measured from $1.04). Next: `gen_vrtx_2226.py`; the FY2021 10-K is in
  millions without Item 6; read the 10-Ks for GENAI and GLP1 first (retro/README.md, "VRTX 2014-2021"; `FINDINGS.md` is hindsight).
  VRTX 2022-2026 (`gen_vrtx_2226.py`, the last range): 259 dates, 2022-01-07 to 2026-12-18, none refused. EPS 2021 $9.01, 2022 $12.82, 2023 $13.89,
  2025 $15.32; 2024's $(2.08) (Alpine's in-process R&D) is a loss, so a gap, and 2023 anchors to 2026-02-06. The guide is total revenue from 2025.
  R&D includes acquired in-process R&D (one line to Q1 2022). GENAI and GLP1 do not apply: the 10-Ks name AI only as a tool or a cyber risk, GLP-1
  never. CHEAP 140, FAIR 84, RICH 35. The legacy tier is BUY on every date and says nothing (growth from 2017's $1.04). The history's start moves
  the most classes: 143 without 2017 (retro/README.md, "VRTX 2022-2026"; `FINDINGS.md` is hindsight).
<!-- VRTX notes end -->

<!-- GILD notes start -->
  GILD (Gilead Sciences, Inc., Nasdaq: GILD, CIK 882095), the hundred-and-ninth ticker, sits in `staging/retrospective/GILD`
  (2008-01-04 to 2026-12-18, 991 dates, none refused). Builder `retro/build_gild.py`, generators `retro/generators/gild/gen_gild.py`, `gen_gild_2010.py`, `gen_gild_2014.py`.
  EPS is the company's full-year figure for 2002-2006 (it excludes only one-offs; 2003 and 2006 are GAAP losses on acquired research), then
  GAAP from 2007, as its non-GAAP EPS then also removes stock compensation. 2001 is excluded (one-off gains), so history and window start
  with 2002. No filing gives an EPS guide: the last full year's EPS stands and BASE carries the latest quarter's revenue growth ex-currency,
  or a full-year net product sales guide once a filing prints it (Q1 2011, Q1 2013, Q3 2013), read as growth on last year's product sales.
  Per-share facts are stored as printed and restated by the `splits` records (2001, 2002, 2004, 2007, 2013-01-28). FY2008 is $2.06 from
  2010-01-27. CLOUD is read as out of scope (`theme_readings`). 2010-2012 are CHEAP on every date; 2013 is 6 CHEAP, 8 FAIR, 39 RICH, as the
  price outruns FY12's EPS. The builder refuses events, excluded latest years and any live theme without a reading.
  2014-2017: every release prints a product sales guide. The first two of 2014 exclude Sovaldi ('excludes'), so 2013's base leaves it out too; not
  using them moves 13 dates. FY13's $1.81 stands to 2015-02-04, so 2014 is 36 RICH and 16 FAIR; January 2015 is 5 FAIR, then all 152 dates are CHEAP. The
  first dividend ($0.43 a quarter) enters with the FY2014 10-K, the first filing that states it (`dividends`). ECOMMERCE, STREAMING and
  ENERGY_TRANSITION are read as out of scope. In early 2017 BASE growth (the falling guide) is below BEAR's. For 2018: test FY2017 for one-offs (tax
  law, Kite) before it joins the history. Anachronism dates of names from 2014 on are still upper bounds.
  2018-2021 (`gen_gild_2018.py`): FY2017 (Tax Reform) and FY2020 (acquired research) fail the one-off test and are gaps (`eps_excluded`, the NKE rule);
  FY2019 passes narrowly. FY2016's $9.94 stands for 2018, so 2018 is CHEAP throughout (52 classes rest on it). GAAP EPS ranges exist from the Q4 2019 release:
  the midpoint is used, except Q2 2020's (`distorted`) and the loss ranges of Q3 2020 and 2021-01-11, when $4.22 stands. From Q2 2018 antiviral sales by region
  are added up from product lines. 89 CHEAP, 56 FAIR, 64 RICH; variants disagree on 147 dates. EV and CRYPTO are read as out of scope. Build a range in one
  `--weekly` call (yearly calls add partial-week dates). Next: the Q4 2021 release and the other 8-K of 2022-02-01; GENAI and GLP1 need readings.
  2022-2026 (`gen_gild_2022.py`, the last range): 259 dates to 2026-12-18. FY2024 ($0.38, acquired research) is a third gap; FY2022 passes the one-off test by
  $274M (10 classes). GAAP EPS ranges at their midpoint, except April to November 2024 (`distorted`: $4.50 stands) and May to October 2026 (a loss: $6.78
  stands). Liver disease is one antiviral line from Q1 2024, and Livdelzi leaves it in Q1 2026. GENAI and GLP1 are read as out of scope. 10 CHEAP, 10 FAIR,
  239 RICH, all RICH from 2024-03-01; no variant moves a date after 2024-04-19. Next: the Q4 2026 release, with its own one-off test.
  Details, sensitivities and judgement calls: retro/README.md, "GILD". FINDINGS.md and outcomes are hindsight only.
<!-- GILD notes end -->

<!-- SNW notes start -->
  SNW (sanofi-aventis, later Sanofi; Euronext Paris: SAN, Yahoo SAN.PA, euros; CIK 1121404), the hundred-and-tenth ticker, sits in
  `staging/retrospective/SNW` (2008-2026: 991 weekly dates, 2008-01-04 to 2026-12-18, none refused). SNW is the Xetra symbol, the series key
  only. MRK's pharmaceutical machinery on Paris days (`build_snw.py`, `snw_engine.py.tmpl`, `retro/generators/snw/`). IFRS diluted EPS, as the
  company's adjusted EPS also removes recurring Aventis amortization; its outlooks are growth rates of that figure, so the last full
  year's EPS stands. History and window from 2004, the first IFRS year; every year kept, 2005 closely (24 classes if excluded, the largest
  call). Releases count from their own dateline, not the later 6-K. Yahoo's closes before 2022-05-06 carry an unlisted factor of 1.005463,
  corrected in `retro_tool.add_unlisted_factor()` for SAN.PA only; dates from it are refused until encoded. DURABLE, no live theme; CHEAP
  on all 105 dates of 2008-2009. The SNY profile, reports and root models are 2026 analyses, never inputs (retro/README.md, "SNW").
  2010-2013 (`gen_snw_2010.py`, 209 dates): business EPS replaces the adjusted EPS and is shown only; Merial enters sales with the 2011 releases
  and the FY2011 20-F, IAS 19R with the 2013 releases, each date on the figures published by then. The European line is Western Europe from
  Q2 2010 (`eu_label`), the name Sanofi from 2011-05-09, CLOUD read as out of scope on each 20-F's words. CHEAP 138, FAIR 2, RICH 69 (RICH
  from 2012-10-26). 2005 kept is again the largest encoding call (69 classes); a three-year P/E window moves 112. To extend: 2004-2005 roll
  out of the ten years from FY2014, new themes need `theme_reads`, dates from 2022-05-06 stay refused (retro/README.md, "SNW 2010-2013").
  2014-2017 (`gen_snw_2014.py`, 209 dates): RICH on every date (AVOID 206, WATCHLIST 3); only a shorter P/E window (22 classes) or extreme signals move
  any. IAS 19R and IFRIC 21 restate 2011-2013 EPS from the 20-F that does so (2012 €3.68). Animal Health leaves sales from the Q4 2015 release
  (regions from Appendix 1's total without it) but stays in total EPS; VaxServe leaves in 2016. The line is Europe again from Q1 2016. A Q4
  release's year beyond ten drops the earliest. 2017 growth includes acquired businesses. To extend: FY2017's EPS holds the Animal Health
  gain (mirror test), new themes EV and CRYPTO need `theme_reads` (retro/README.md, "SNW 2014-2017").
  2018-2021 (`gen_snw_2018.py`, 209 dates): RICH 161 to 2021-01-29, CHEAP 48 from 2021-02-05, all on FY2020's €9.77, whose Regeneron gain the one-off
  test (net, after tax) keeps at 1.94 times against a limit of 2; excluded, all 48 are RICH. FY2017 is €2.99, the statement's own diluted EPS without
  Animal Health (52 classes on the total), and later years use that line too. FY2019 kept at 0.51 (no class). Consumer Healthcare is a third segment
  from FY2017; the 2020 releases drop Emerging Markets. To extend: test each year net and after tax, FY2021's EPS replaces €9.77 on 2022-02-04, dates
  from 2022-05-06 stay refused, GENAI and GLP1 need `theme_reads` (retro/README.md, "SNW 2018-2021").
  2022-2026 (`gen_snw_2022.py`, 259 dates): CHEAP 91, FAIR 105, RICH 63; RICH/AVOID on 2026-12-18. FY2021's EPS ends the €9.77 anchor on 2022-02-04, but
  FY2020 stays in history and window (99 classes); business EPS moves 163. EUROAPI (2022-05-06) is a `distributions` record. Opella leaves sales from the
  Q4 2024 release, and EPS from FY2025 (€4.03 continuing, €6.37 with the gain: 43 classes, the last date too). FY2022 and FY2024 EPS change between
  release and 20-F. Sales guides in words give no figure; "around 10%" (Q2 2026) gives BASE until words replace it. GENAI and GLP1 out of scope.
  To extend: start after 2026-12-18, FY2026 at the continuing figure, net and after-tax test (retro/README.md, "SNW 2022-2026").
<!-- SNW notes end -->

<!-- AZN notes start -->
  AZN (AstraZeneca PLC, NYSE: AZN, CIK 901832), the hundred-and-eleventh ticker, sits in `staging/retrospective/AZN` (2008-01-04 to 2009-12-31):
  the US line in dollars, one ADS to one ordinary share (Yahoo's 2015 and 2026 factors come later and cancel; each needs a `splits` record when
  it comes into range). The JNJ machinery (`build_azn.py`, `azn_engine.py.tmpl`, `retro/generators/azn/`). Results releases count from their own
  day (07:00 New York), though the monthly 6-K carrying them is filed up to two weeks later. EPS is IFRS diluted as reported, UK GAAP before
  2003, before exceptional items in 1999-2002 and 2004 (2007 $3.73, 2008 $4.20); Core EPS removes recurring amortization, so it and every target
  are shown only and the last full year's EPS stands. The P/E window starts on 1999-04-06 (the Astra-Zeneca merger). BASE: the sales guide at
  constant exchange rates where it is a number (2007 7-8%, 2009 0% until the Q2 release), else the latest quarter's growth. Dividend: the last
  full year's two payments. DURABLE, no live theme; 31 later product names in the anachronism list. CHEAP and BUY on all 105 dates; no single
  call moves a class (retro/README.md, "AZN").
  2010-2013 (209 dates, 2010-01-08 to 2013-12-31; `gen_azn_2010.py`, AZ18-AZ38): EPS $5.19, $5.57, $7.30 (2011, the $1.08 Astra Tech gain in, as
  no published EPS excludes it alone) and $4.98 stand; every target is Core EPS and every sales guide words, so BASE is the latest quarter's growth
  at constant exchange rates (-18% to +7%). 2013 releases restate 2012 quarters for IAS 19 (changes measured within each release). CLOUD out of
  scope. CHEAP on every 2010-2012 date, mostly RICH from 2013-02-01, when FY2012's EPS enters; the five-year window would move 57 classes.
  2014-2017 (209 dates, 2014-01-03 to 2017-12-29; `gen_azn_2014.py`, AZ39-AZ59): EPS $2.04, $0.98, $2.23, $2.76 stand (2014 is just short of the
  distorted-year test); the FY2013 20-F restates 2009-2012 (IAS 19). Two ADSs to one share from 2015-07-27: the `splits` record halves earlier
  per-share facts, and later ones are stored per ADS (share counts doubled). Total Revenue from Q1 2015. "In line with" guides are 0% twice.
  RICH on all 209 dates; the five-year window moves 8, no other call alone but signals at XBULL (5). For 2018 on: README, "AZN 2014-2017".
  2018-2021 (209 dates, 2018-01-05 to 2021-12-31; `gen_azn_2018.py`, AZ60-AZ80): EPS $2.37, $1.70, $1.03, $2.44 per ordinary share, stored per ADS. 2019
  is excluded as distorted from its 20-F on (2020-03-04), not on its release's own figures. No comparative restated. Guides are Core EPS or words, so
  BASE is the latest quarter's growth at constant rates, +48% in Q3 2021 with Alexion in it. Nasdaq from 2020-09-25 (`listings`). RICH on 198 dates,
  FAIR on 4, CHEAP on 7 (from 2021-11-19, resting on that quarter). For 2022 on: README, "AZN 2018-2021".
  2022-2026 (259 dates, 2022-01-07 to 2026-12-18; `gen_azn_2022.py`, AZ81-AZ107): EPS $0.08, $2.11, $3.81, $4.50, $6.54 per ordinary share. 2021 is excluded as
  distorted from its release on (2022-02-10; the builder wraps `on_basis` for the missing EPS); 2022 is kept, a close call. The ordinary share replaces the ADS on
  2026-02-02: a second `splits` record (ratio 0.5), per-share facts per ADS before it and per ordinary share from it. Every guide is in words, so BASE is the latest
  quarter's growth at constant rates, with Alexion and the COVID-19 medicines in it. CHEAP on 97 dates, FAIR on 72, RICH on 90 (2022-11-11 to 2024-02-02 without a
  break); CHEAP and BUY on the last date. Most calls move dozens of classes. The ticker is complete: README, "AZN 2022-2026".
<!-- AZN notes end -->

<!-- NOV notes start -->
  NOV (Novo Nordisk A/S; NOV is its Xetra symbol, never NOV Inc. or Yahoo's "NOV"), the hundred-and-twelfth ticker, sits in
  `staging/retrospective/NOV` (2008-01-04 to 2026-12-18, 991 dates): B shares, Copenhagen, Yahoo NOVO-B.CO in kroner, facts from the 6-Ks of CIK 353278.
  Yahoo's rows need cleaning: rows with no volume carry the last close forward, many doubled, and early 2001 has day and month exchanged. `price_exclusions`
  lists the dropped rows (extend `RANGE_END` first), the P/E window starts 2001-04-05, and outcomes use `retro/generators/nov/outcome_nov.py`, never
  `retro_tool.py outcome`. An announcement counts from its printed date (its call is at 13.00 CET, before the 17:00 close), not its later 6-K.
  EPS is diluted EPS as reported (Danish GAAP to 1999, IFRS from 2000; BEAR is the 0% cap); no EPS is guided, so the last full year's stands and the
  guided operating profit, financial items and tax are shown only. BASE is the outlook's local-currency sales growth. Signals: diabetes care,
  biopharmaceuticals and total sales growth, gross margin, operating margin without the AERx costs. DURABLE, no live theme. The 2007 split has its
  record; the 2014 and 2023 ones need theirs. Details and sensitivities: README, "NOV". FINDINGS.md and outcome.json are hindsight.
  2010-2013 (209 dates, `gen_nov_2010.py`): all outlooks are numeric ranges; every year as reported, FY2010 with the ZymoGenetics gain; CLOUD is out of
  scope by each vintage's `theme_reads`; the no-volume rows of 2010-04-12 and 2010-05-14 are dropped. RICH 199, FAIR 7, CHEAP 3. Pricing on last year's
  EPS is the largest call: deriving it from the outlook would move 84 classes, all toward CHEAP. Next range: the factor of 2014-01-02 needs
  its `splits` record first (README, "NOV 2010-2013").
  2014-2017 (209 dates, `gen_nov_2014.py`): the 5:1 split of 2014-01-02 has its record. FY2015 EPS is DKK 12.58, without the NNIT gain, as the company publishes it
  (reported 13.52; no annual report prints it), and Q1 2015's margin leaves the gain out. From Q2 2015 the segment is 'Diabetes and obesity care' (`dc_name`). The
  Annual Reports 2014-2016 hold stray blanks: `sq()` matches without them. CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope by `theme_reads`. RICH
  157 (all of 2014-2015), CHEAP 50 (from 2016-10-28), FAIR 2. No EPS derived: deriving it would move 22 classes toward CHEAP. Next: EV and CRYPTO (2020) need
  readings, and Yahoo's 2023 factor its record (README, "NOV 2014-2017").
  2018-2021 (209 dates, `gen_nov_2018.py`): every year as reported, FY2015 still DKK 12.58; IFRS 9, 15 and 16 restated nothing. The outlook was also raised between results on 2020-10-08 and 2021-10-29
  (own sources), and Q2 2021 came after the close of 2021-08-04, so it counts from the 5th. Segment names change with Q4 2017, Q4 2018 and Q4 2019 (`dc_name`, `DC_SIGNAL`; `bio_name` 'Biopharm'). Q1 2019's
  margin leaves out the DKK 510M write-down reversal. EV and CRYPTO are out of scope. RICH 165, CHEAP 43 (2019-02-01 to 2019-10-25, March 2020), FAIR 1. A five-year P/E window would move 24 classes, a derived EPS
  8, all toward CHEAP. Next: Yahoo's 2023-09-13 factor needs its record, GENAI and GLP1 their readings (README, "NOV 2018-2021").
  2022-2026 (259 dates, `gen_nov_2022.py`; the last range): the 2:1 split of 2023-09-13 has its record; annual reports now come as exhibit 15.1 of the 20-F. The outlook also changed between results on 2023-04-13, 2023-10-16, 2025-07-29 and 2025-09-10. EPS as reported (FY2025 DKK 23.03; the
  company's adjusted 26.17 also drops amortisation). The 2026 prints use its adjusted sales, gross and operating profit (no 340B reversals, no major impairments), Q3 2025's margin leaves out about DKK 9 billion of transformation costs. Names: 'Rare disease' (Q1 2022), 'Obesity and Diabetes care' (Q4 2025),
  'Obesity and Diabetes' and 'Blood & endocrine disorders' (Q3 2026). GENAI and GLP1 are out of scope: Novo Nordisk makes the GLP-1 medicines. RICH 153 (to December 2024), FAIR 5, CHEAP 101 (from 2025-01-31 on every date; the last is CHEAP, BUY at 11.9x). A derived EPS would move 42 classes, a five-year
  window 13, all toward CHEAP, none on the last dates. CHEAP is against its own ten years: the FY2026 outlook is about flat. FY2026's reported EPS will hold the 340B reversal and needs the one-off test (README, "NOV 2022-2026").
<!-- NOV notes end -->
<!-- FCX notes start -->
  FCX (Freeport-McMoRan Copper & Gold Inc., NYSE: FCX, CIK 831259), the hundred-and-thirteenth ticker, sits in `staging/retrospective/FCX`
  (2008-01-04 to 2026-12-18, 991 dates). Its builder is `retro/build_fcx.py` (the NEM builder), its sheet comes from
  `retro/generators/fcx/gen_fcx.py`. Yahoo's one line is the former Class B stock; prices are x2 for the 2011 split and per-share facts are as
  published before it. EPS is GAAP diluted from continuing operations before
  accounting changes; FY2008 (a loss, whose adjusted figure also removes recurring items) is excluded, so FY07's $7.41 anchors all of 2009.
  Phelps Dodge (2007-03-19) is in revenue and shares as published. No guide is an input: sales volumes are display only and BASE takes the
  quarter's revenue growth. Signals: copper sold, unit net cash cost (in cents), revenue, EPS, pre-tax margin. CYCLICAL from the FY2008 10-K.
  Dividend changes, the suspension of 2008-12-05 included, are dated records. A five-year P/E window would move 27 classes. The outcomes
  and FINDINGS.md are hindsight only.
  2010-2013 is built too (209 dates to 2013-12-31, `gen_fcx_2010.py`): the 2-for-1 split applies from 2011-02-02 (`on_basis`, each year by the
  filing it came from); FY2009-FY2012 are kept at GAAP and FY2008 stays a gap. Supplemental dividends are text, not a rate. Plains and McMoRan
  Exploration are text from 2012-12-05 and in the figures as published from Q2 2013. CLOUD does not apply (no 10-K says "cloud"). A five-year
  window would move 107 classes. For 2014: the name changes in July 2014, and ECOMMERCE goes live on 2015-01-01.
  2014-2017 is built too (209 dates to 2017-12-29, `gen_fcx_2014.py`): FY2014, FY2015 and FY2016 are losses and gaps, so FY13's $2.64 ($2.44 from
  the 8-K of 2016-11-09, a vintage: Tenke Fungurume discontinued) anchors every date from 2014-01-23. The adjusted $1.96 and $0.23 for FY2014 and
  FY2016 would move 57 classes, a five-year window 42. Freeport-McMoRan Inc. from 2014-07-14. Dividend $0.20 from 2015-04-23, suspended 2015-12-09.
  Disposals are text until reported. ENERGY_TRANSITION is on the watch list from 2015-12-18 to 2017-02-17 (oil and gas reserves), then out of scope.
  For 2018: Q4 2017 and the FY2017 10-K are unread; EV and CRYPTO go live in 2020.
  2018-2021 is built too (209 dates to 2021-12-31, `gen_fcx_2018.py`): FY2017 $1.21, FY2018 $1.79 and FY2020 $0.41 are kept, FY2019 is a loss and a gap, so
  FY18 anchors 2020 and FY20 anchors 2021 (all RICH at 63-107x). The 8-K/A of 2019-02-07 revises the Q4 2018 print (`corrects`). `fcx0_engine.py.tmpl` serves the
  one print over a year-ago $0.00. The builder no longer re-applies an old Q4 print whose year has left the vintage. EV and CRYPTO are out of scope (text).
  Dividend $0.20 from 2018-02-07, suspended 2020-03-23, $0.30 from 2021-02-05; the 2022 variable dividend is text. FY2014 and FY2016 at the adjusted figures
  would move 77 classes, BASE on copper sold 49, FY2019's adjusted $0.02 35. For 2022: Q4 2021 and the FY2021 10-K are unread; GENAI and GLP1 need `theme_reads`.
  2022-2026 is built too (259 dates to 2026-12-18, `gen_fcx_2022.py`): FY2021 $2.90, FY2022 $2.39, FY2023 $1.28, FY2024 $1.30 and FY2025 $1.52 are kept, so every date
  from 2024 on is RICH (212 RICH, 28 CHEAP, 19 FAIR). Dividend $0.60 from 2022-01-26, when the variable half was first declared. FCX's 48.76% of PT Freeport Indonesia's
  economics (from 2023), the export licences, the Grasberg Block Cave incident of September 2025 and the 2026 operating-rights memorandum are text (`deals`), no input. GENAI
  and GLP1 are out of scope. Two 8-K exhibits have a scrambled text layer (`scrambled()` in the generator). FY2019 at the adjusted $0.02 would move 56 classes, FY2014 and
  FY2016 at the adjusted figures 40, BASE on copper sold 28, a five-year window 22. For the next range: the Q4 2026 print drops FY2016.
<!-- FCX notes end -->
<!-- LIN notes start -->
  LIN (Praxair, Inc., NYSE: PX, CIK 884905; LIN is the series key, the symbol of its successor from October 2018), the hundred-and-fourteenth ticker, sits in `staging/retrospective/LIN`
  (2008-01-04 to 2009-12-31 so far, 105 dates, none refused): its own fact sheet, generator, builder and engine (MMM's, with Praxair's signals). Every model names Praxair and PX only; Yahoo's LIN closes equal the
  10-Ks' quarter-end closes, with the 2-for-1 split of 2003-12-16 halving earlier per-share facts. EPS is the company's figure without one-offs where printed (1997 $2.57, 2005 $2.50, 2008 $4.20); 2000 and 2001 stay
  GAAP, as no filing prints them without only their charges (9 classes, 49 tiers). Current-year EPS is the guide's midpoint. BASE takes the year's sales guide: growth as published in 2007-2008, dollars read as
  growth in 2009 ($9B, -16.6%). Signals: sales without currency, EPS, sales, operating margin and return on capital changes, thresholds by rule T over 1997-2006 (six years for the first). DURABLE: the 10-Ks call the
  customers' businesses cyclical, not its own. RICH 76, CHEAP 24 (2008-09-26 to 2009-01-29, 2009-02-20 to 03-20), FAIR 5; a five-year window moves 22 classes. Later ranges append with their own
  generator; 2018's accounts need a basis decision (README, "LIN").
  LIN 2010-2013 (2010-01-08 to 2013-12-31, 209 dates, none refused; `gen_lin_2010.py`, README "LIN 2010-2013"): still Praxair, PX. Adjusted EPS from each Q4 release (2009 $3.99, 2010 $4.74, 2011 $5.43, 2012 $5.57); 2005 stays
  $2.50, as the FY2009 10-K's $2.42 also deducts option expense. Sales without currency come from the same day's 10-Q from Q1 2012 (whole percent); Q4 2012 has none ("n/r", 13 dates). The return on capital changes method in
  Q3 2012; each change is within one release. Dollar sales guides are read as growth. CLOUD (2012-10-30) is out of scope: the 10-Ks never use the word. NuCO2 is public from 2013-02-05. CHEAP 100 (2010-2011 mostly), RICH 93
  (all of 2013), FAIR 16; 2010 at GAAP moves 25 classes, a five-year window 30, last year's EPS for the guide 103.
  LIN 2014-2017 (2014-01-03 to 2017-12-29, 209 dates, none refused; `gen_lin_2014.py`, README "LIN 2014-2017"): still Praxair, PX. Adjusted EPS 2013 $5.93, 2014 $6.27, 2015 $5.80, 2016 $5.48. The combination with Linde AG
  is text only (`pending_deals`) from Praxair's own 8-Ks: 2016-12-20, 2017-06-02, 2017-09-28, and the Q3 2017 release; no filing read mentions the ended talks of 2016. No sales outlook after April 2015: that guide stands to 2016-01-22, then
  BASE takes the latest quarter's sales growth without currency. Q4 2016 has none ("n/r", 13 dates; BASE uses Q3 2016's). Q4 2013 and Q4 2014 state the growth itself (`lc_stated`). ECOMMERCE, STREAMING and ENERGY_TRANSITION are read as
  out of scope (`theme_reads`): the 10-Ks name no reserves or refinery of its own. All 209 dates RICH; GAAP EPS moves 23 classes, sales guides without currency 9, a five-year window 8. The Q4 2017 release (2018-01-25) opens the next range.
  LIN 2018-2021 (2018-01-05 to 2021-12-31, 209 dates, none refused; `gen_lin_2018.py`, README "LIN 2018-2021"): Praxair, PX, to 2018-10-30, then Linde plc, NYSE: LIN (CIK 1707925), one share for one; Praxair is the accounting
  acquirer, so its history continues. EPS 2017 $5.85 (without the tax law's charge); FY2018 excluded (one-off gain; "ex-FY18"); 2019 $4.00 and 2020 $4.70 at GAAP, as the adjusted figures also leave out recurring purchase accounting.
  The adjusted EPS ranges are display only (`adj_eps_guide`), so last year's EPS stands. Each print has a `basis`: 2019 compares pro forma with pro forma, 2020 on as reported; Q4 2018 (from the 10-K) is n/r throughout.
  `completed_deals` replaces the pending text at the close. EV and CRYPTO are out of scope. All 209 dates RICH and AVOID; FY2018 at GAAP moves 47 classes, 2019 against Praxair alone 40, the adjusted EPS throughout 2.
  LIN 2022-2026 (2022-01-07 to 2026-12-18, 259 dates, none refused; `gen_lin_2022.py`, README "LIN 2022-2026"): Linde plc, NYSE to 2023-11-06, Nasdaq from 2023-11-07; the holding company of 2023-03-01 keeps name and symbol.
  GAAP EPS (2021 $7.32, 2022 $8.23, 2023 $12.59, 2024 $13.62, 2025 $14.61), last year's standing as the year's; adjusted ranges display only; FY2018 excluded throughout. From Q3 2024 most releases' tables are page pictures: the return
  on capital, the Q4 2024 and Q4 2025 statements and one range were read by eye (pictures pinned by SHA-256). Q4 2021 and Q4 2025 have no currency figure. Q1 2022's 10-Q came after its release's weekly date: `note_before_10q`. GENAI and
  GLP1 out of scope. RICH 140, FAIR 75, CHEAP 44; the median multiple rises from 21x to 33-36x as purchase-accounted years fill the window, so the improvement is mostly the yardstick. Adjusted EPS moves 134 classes, FY2018 at GAAP 119, a
  five-year window 160. Last date 2026-12-18: CHEAP, BUY. The next range needs the Q4 2026 release and FY2026 10-K (segments revised in Q3 2026).
<!-- LIN notes end -->
<!-- PPG notes start -->
  PPG (PPG Industries, Inc., NYSE: PPG, CIK 79879), the hundred-and-fifteenth ticker, sits in `staging/retrospective/PPG` (2008-01-04 to 2026-12-18, 991 dates), a full-data batch: the JNJ machinery with SHW's
  signal set and weights (`build_ppg.py`, `ppg_engine.py.tmpl`, `retro/generators/ppg/`). Yahoo's prices are doubled (the split of 2015-06-15); dates from that split are refused until it has a record.
  EPS is diluted before accounting changes: the company's figures excluding charges in 1998-2002 (2002 is a GAAP loss after the asbestos charge), GAAP from 2003, as the adjusted EPS also removes the asbestos
  settlement's yearly change in value. The automotive glass business leaves continuing operations in Q3 2007 and returns in Q2 2008: each year as the latest public filing reports it (`history_restatements`
  for the 8-K of 2007-11-02, `restates_eps` and `restates_revenue` on the Q4 prints). No fiscal-year guide exists, so the last full year's EPS stands and BASE is the latest quarter's sales growth, less
  currency from the 10-Q's date (`fx_effects`), SigmaKalon's sales included (+35-43% in 2008). Quarter EPS ranges (`quarter_guides`) are shown only. Signals: coatings segments' sales, gross margin, net
  sales, chemicals and optical sales, pre-tax margin. DURABLE; no 10-K says "cyclical". CHEAP 63, RICH 38 (all from 2009-04-17), FAIR 4. On adjusted EPS every RICH date is CHEAP (40 classes, the largest
  call). Next range: extend `gen_ppg.py` (PP1-PP32 keep their ids), read CLOUD (2012-10-30) in the vintage's `theme_reads`, measure EPS growth on Q1 2009's loss, watch the 2013 commodity chemicals
  separation (a distribution may need its record). Details: README, "PPG".
  2010-2013 (209 dates, `gen_ppg_2010.py`, PP33-PP68): from the Q1 2011 release the company's adjusted EPS leaves the asbestos item in, so 2010 is $5.14 (from 2012-01-19) and 2012 $7.94 at its figures;
  2009 stays GAAP $2.03. The commodity chemicals split-off (2013-01-28) was an exchange offer: no distribution, no factor in Yahoo's closes. It leaves the prints with the Q1 2013 release (`optical_only`)
  and the history with the recast 8-K of 2013-07-29, a vintage of its own (2012 $6.44; the 2007-2008 seam stays, BEAR -61%/yr). `fx_words` holds a 10-Q's currency wording without a figure. CLOUD is out of
  scope. RICH 153, FAIR 38, CHEAP 18; the largest calls are 2006-2010 at adjusted EPS (48 classes) and 2009 alone (32). Next range: `gen_ppg_2014.py`, a `splits` record for 2015-06-15, `theme_reads` for
  the 2015 themes, FY2013's one-offs tested on the Q4 2013 release.
  2014-2017 (209 dates, `gen_ppg_2014.py`, PP69-PP97): the split of 2015-06-15 is encoded (`splits`; pre-split per-share facts are halved from that day only, notes included by `halve_text`). Full years are
  the company's figure without listed one-offs where a filing prints one on the vintage's basis (2013 $8.28, 2014 $9.75, 2015 $5.69, 2016 $5.82 against GAAP $2.11), else GAAP. Transitions, flat glass and fiber
  glass leave with the releases of Q1 2014, Q3 2016 and Q2 2017; the last year's EPS stands until a full year is printed without them. No optical segment from Q1 2014: that signal is n/r and scores BASE.
  RICH 109, FAIR 97, CHEAP 3; the 2007-2008 seam is the largest call (198 classes if the years before 2008 were dropped), then GAAP EPS (66). ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope.
  Next range: `gen_ppg_2018.py`; the FY2017 10-K drops 2007 and so the seam; test FY2017's one-offs on the Q4 2017 release; `theme_reads` for EV and CRYPTO (2020).
  2018-2021 (209 dates, `gen_ppg_2018.py`, PP98-PP129): the restated FY2017 10-K/A (2018-06-28) is a vintage of its own, `print_revisions` puts the Q1 2018 10-Q's figures over the release's from that day and
  `notices` shows the 8-K of 2018-05-10; earlier dates keep the figures as first published (0 classes). First fiscal-year `guides`: constant-currency sales for 2019 and 2020, an EPS range for 2019, net sales
  for Q3 2021, withdrawn on 2020-04-28 and 2021-09-07. The 2021 adjusted EPS leaves out amortization, which recurs, so FY20's $5.70 stands all year (17 classes). The 2007-2008 seam left with the FY2017 10-K
  (119 classes, toward CHEAP). CHEAP 135, RICH 58, FAIR 16. EV and CRYPTO out of scope. Next range: `gen_ppg_2022.py`; decide 2021's EPS basis on the Q4 2021 release; `theme_reads` for GENAI and GLP1.
  2022-2026 (259 dates, `gen_ppg_2022.py`, PP130-PP163): 2021 and later are GAAP from continuing operations ($5.93, $4.33, $5.35, $5.72, $6.92), as the company's adjusted EPS leaves out amortization, which recurs,
  and no filing prints the year without one-offs alone (HON's 2024 reading); 2015-2020 stay at the company's figures. That is the largest call: 125 classes with the amortization put back, 141 as printed. The fiscal-year
  ranges are on that basis too, shown only. The U.S. and Canada architectural coatings business leaves with the Q4 2024 release (2025-01-31; 10 classes), which also starts three segments. No selected data from the FY2021
  10-K: three income statement years each. Organic sales in words are shown (`rev_basis`). GENAI and GLP1 out of scope. RICH 134, CHEAP 78, FAIR 47; CHEAP, BUY on 2026-12-18. Next range: `gen_ppg_2027.py`.
<!-- PPG notes end -->
<!-- ECL notes start -->
  ECL (Ecolab Inc., NYSE: ECL, CIK 31462; the hundred-and-sixteenth ticker), 2008-2009: 105 weekly dates, 2008-01-04 to 2009-12-31, none refused. Own fact sheet (`gen_ecl.py`), builder (the
  MMM builder cut down) and engine. EPS is the company's pro forma figure excluding special gains and charges and discrete tax items for 2007 ($1.66) and 2008 ($1.86) and for every range;
  earlier years as the eleven-year summaries restate them (SFAS No. 123R). Sales are guided in words, so BASE takes the latest quarter's fixed-currency growth from the segment table. The next
  quarter's gross margin and SG&A ranges are text only. Yahoo carries the splits of 1998-01-16 and 2003-06-09 and no factor after them; the builder refuses any new one. RICH 5 (January and
  February 2008), CHEAP 100 (all dates from 2008-02-13). Largest calls: every signal at BEAR 45 classes, 2009 on a derived GAAP EPS 17, no EPS guide 17. DURABLE, no live theme.
  2010-2013 (`gen_ecl_2010.py`): 209 dates, 2010-01-08 to 2013-12-31, none refused; CHEAP 160, RICH 45, FAIR 4. From the FY2010 10-K every year's EPS is the summary's adjusted row. Nalco
  (merged 2011-12-01): 2012's sales growth is against the releases' pro forma 2011, margins and EPS as published; Champion (2013-04-10) stays in the growth. Merger shares stay in the net
  buyback. Dividends from the 8-Ks of 2011-12-02 and 2012-12-07; the 8-K of 2013-04-26 (four segments) is a vintage. CLOUD out of scope. Largest calls: every signal at BEAR 123 classes, no
  EPS guide 81, GAAP history and ranges 70, a five-year window 57, 2012 as reported 19.
  2014-2017 (`gen_ecl_2014.py`): 208 dates, 2014-01-10 to 2017-12-29 (2013-12-31 holds the ISO week of 2014-01-03), none refused; RICH 160, CHEAP 41, FAIR 7. EPS stays the company's adjusted
  row; the FY2015 and FY2016 10-Ks print five years, so earlier years keep the latest 10-K that reported them. Champion stays in to its anniversary; 2016's growth is against quarters that hold
  Venezuela. Dividends from the 10-Ks only. ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope from the 10-Ks' words. Largest calls: every signal at XBULL 154 classes, GAAP history 70, every
  signal at BEAR 48, no EPS guide 47, a five-year window 44.
  2018-2021 (`gen_ecl_2018.py`): 209 dates, 2018-01-05 to 2021-12-31, none refused; RICH 208, CHEAP 1 (2020-03-20). Four 8-Ks are vintages of their own: 2018-04-18 (new standards), 2020-04-21
  (segments), 2020-07-24 (2018-2019 without ChampionX) and 2020-09-28 (2017 too); 2016 and earlier keep ChampionX, a seam. The split-off of 2020-06-03 was an exchange of shares: no price factor. The
  8-K of 2020-03-18 withdraws the 2020 range (`withdrawn_quote`), so 2019's EPS stands, then 2020's $4.02 through 2021 (no range). EV and CRYPTO out of scope (`ev_note`, `crypto_note`). Largest calls:
  every signal at XBULL 38 classes, GAAP history 14, a five-year window 4.
  2022-2026 (`gen_ecl_2022.py`): 259 dates, 2022-01-07 to 2026-12-18, none refused; RICH 158, FAIR 81, CHEAP 20; the last date FAIR, WATCHLIST. The 10-Ks print three years; the seam (2016 with
  ChampionX) leaves with FY2026's. 2021 has a growth range on $4.02, 2022 and 2023 no yearly range (last year's EPS stands; a quarter's range is `q_eps`, text only), 2024 on dollar ranges. From
  2026-02-10 organic sales (`q_organic`, else `fy_organic`) and the margin (`margin_step_bp`, `margin_pct`) are guided in numbers and set BASE. Vintages of their own: 2024-03-18 and 2025-03-31
  (segments). Purolite's and Ovivo's first weeks are out of the adjusted EPS. GENAI and GLP1 out of scope (`ai_note`, `glp1_note`). Largest calls: a five-year window 170 classes, GAAP history 124, every
  signal at BEAR 101. Next: from the Q4 2026 release (February 2027) the 2027 guide is current ("upper end of our 5% to 7% target" and a 20% margin, Q3 2026 release, are words for 2027 until then);
  CoolIT's sales enter from Q3 2026; the FY2026 10-K drops 2016; check December 2026's dividend there.
<!-- ECL notes end -->
<!-- BAS notes start -->
  BAS (BASF SE, BASF Aktiengesellschaft to 2008-01-14; Xetra: BAS, Yahoo BAS.DE, euros), the hundred-and-seventeenth ticker, sits in `staging/retrospective/BAS`
  (2008-01-04 to 2026-12-18, 991 dates). No SEC filings: facts come from BASF's own reports (`gen_bas.py --urls` lists them; the finder's dates are wrong, each report prints
  its own day and counts from the next Xetra trading day). EPS is reported EPS from the ten-year summaries: IFRS from 2004, German GAAP before; 2001 is excluded
  (extraordinary income, a loss without it). BASF's adjusted EPS, first printed on 2009-07-30, stays out: it also removes recurring amortization. No EPS is guided, so the
  last full year's stands; BASE is the one sales figure ("close to €58 billion" for 2007), then the latest quarter's sales growth less stated currency points. The 2:1 split of
  2008-06-27 has its record. Signals: Oil & Gas EBIT, Chemicals EBIT, sales, EBIT margin, pre-tax margin. CYCLICAL, no live theme. CHEAP 80 (all of 2008), RICH 19, FAIR 6. A
  five-year P/E window would move 38 classes, IFRS years only 19. The next range is a new `gen_bas_2010.py`; the builder stops at anything not yet encoded (a segment's
  year-ago loss, dividends, events, CLOUD). Details: README, "BAS". FINDINGS.md and outcome.json are hindsight.
  2010-2013 (209 dates, `gen_bas_2010.py`, which runs `gen_bas.py` first and must be used from now on): 2009 is kept at its reported €1.54 (the Ciba and other special items stay under
  the one-off test), so it is the standing EPS until 2011-02-25 (RICH on all 52 dates; 41 classes hinge on it). The 2012 figures restated for IFRS 10/11 and IAS 19 are a vintage from
  2013-03-25. One sales figure ("around €63 billion" for 2010). CLOUD is out of scope. CHEAP 103, RICH 75, FAIR 31. IFRS years only would move 66 classes. The next range is a new
  `gen_bas_2014.py`; ECOMMERCE, STREAMING and ENERGY_TRANSITION need a reading in the vintage's `theme_reads`. Details: README, "BAS 2010-2013".
  2014-2017 (209 dates, `gen_bas_2014.py`, which runs `gen_bas_2010.py` first and must be used from now on): every year kept at reported EPS (€5.27, restated to 5.22 from 2015-03-02; 5.61, 4.34, 4.42).
  BASF's release of 2016-01-27 (impairments, preliminary 2015 sales of €70.4 billion) is a sales figure until the Report 2015. The gas trading disposal stays in sales growth; a segment's growth over a
  year-ago loss is measured on the loss's absolute value (Q4 2016). ENERGY_TRANSITION is live from 2015-12-12 without evidence in BASF's words. RICH 201, FAIR 8; no call moves more than 8 classes.
  The next range is a new `gen_bas_2018.py`; look first for the January 2018 notice of preliminary 2017 figures and for a reclassified Oil & Gas segment. Details: README, "BAS 2014-2017".
  2018-2021 (209 dates, `gen_bas_2018.py`, which runs `gen_bas_2014.py` first and must be used from now on): from 2018-10-29 EPS is the figure from continuing operations (€5.84, 4.29, then 4.26, 2.72), the
  repository's rule, because BASF prints it once oil and gas is discontinued; total EPS would move 113-137 classes. 2020 is a loss and excluded, so €2.72 stands through 2021. Oil & Gas EBIT is n/r (BASE) from Q3 2018.
  Nine BASF releases enter from their own days (preliminary sales, the outlook withdrawn on 2020-04-29); sales outlooks from 2020 are ranges. EV and CRYPTO are live without evidence. RICH 144, FAIR 46, CHEAP 19.
  The next range is a new `gen_bas_2022.py`; GENAI needs a reading in `theme_reads`. Details: README, "BAS 2018-2021".
  2022-2026 (259 dates to 2026-12-18, `gen_bas_2022.py`, which runs `gen_bas_2018.py` first and must be used from now on): 2022 (a loss), 2023 and 2024 (one-off test) are left out, so 2021's €6.05 stands to 2026-02-27,
  then 2025's €1.63. 2024 is the near case (0.465 before tax, 0.493-0.506 after): kept, it would move 52 classes. The 2024 results are a release of 2025-02-28, three weeks before the report; 2024 restated without
  coatings is a vintage from 2025-10-30. EV is on the watch list (BASF expects the decline of its catalysts), GENAI and GLP1 out of scope. CHEAP 210, RICH 42, FAIR 7. BASF's lists of ad hoc and news releases can be
  read in full (address in the README). Details: README, "BAS 2022-2026".
<!-- BAS notes end -->
<!-- SGO notes start -->
  SGO (Compagnie de Saint-Gobain, Euronext Paris: SGO, Yahoo SGO.PA, euros), the hundred-and-eighteenth ticker, sits in `staging/retrospective/SGO` (2008-2009, 105 dates). No SEC filings, and its site is
  not to be worked around: facts come from three French registers (info-financiere.gouv.fr, the AMF's BDIF, the BALO); `retro/generators/sgo/fetch_sgo.py` lists the URLs. In the first, 40 documents have no
  `uin_dat_amf`: filter on `informationdeposee_inf_dat_emt`. EPS is the company's recurring EPS (no disposals, write-downs or glass fines) from each document de référence's ten-year table, on year-end
  shares, years to 2002 divided by 4. Sales are quarterly, results half-yearly: a print carries the latest half published. BASE is the quarter's like-for-like growth where stated, else the reported one. The
  2009 rights issue (2 for 7 at €14) changes neither Yahoo's prices (as traded, checked to the cent) nor EPS (as published), so P/Es from 2009-02-23 read too low. No objective gives a field. The H1 2008
  release is read from a copy in the AMF update of February 2009. DURABLE, then CYCLICAL from the 2008 document (label only). CHEAP 94, FAIR 4, RICH 7. EPS as reported would move 56 classes, the new share
  count 20. Next: the 2009 document may restate EPS for the rights issue; CLOUD needs a reading from 2012-10-30 (README, "SGO").
  2010-2013 (209 dates, 314 in all; `gen_sgo_2010.py` appends, README "SGO 2010-2013"): the ten-year tables of the 2009-2012 documents restate nothing, so 2008's €5.00 stays on
  the shares before the rights issue and 2009's €1.20 on those after it. EPS stays on the shares in issue (from February 2012 the releases print the shares in circulation first).
  H1 2012 restated for IAS 19 enters with the H1 2013 release only. Objectives are all words. Dividends paid in shares, the packaging division and the fine's provision are dated
  notes. CYCLICAL throughout; CLOUD does not apply (no document names it). RICH 181, CHEAP 23, FAIR 5. A three-year window would move 49 classes, EPS as reported 27, 2009 left out
  of the growth rules 22. Yahoo has no bar for 2010-12-31 and 2012-12-31. Next: the 2013 document (IAS 19), the car-glass ruling, ECOMMERCE from 2015-01-01.
  2014-2017 (209 dates, 523 in all; `gen_sgo_2014.py` appends, README "SGO 2014-2017"): the company stops printing EPS on the shares in issue, so from the 2013 results it is recurring net income over the
  count in its January notice (2013 €1.85, 2014 €1.96, 2015 €2.08, 2016 €2.52). Packaging leaves the figures as restated (2014 becomes €1.73 with the 2015 document). Four releases (nine-month 2016, results
  2016, H1 2017, nine-month 2017) are on no register and read on Wendel's site, dated by their dateline, after the close. ECOMMERCE on the watch list from 2015-04-24 (text only); the 5-10% range of October
  2014 for the operating result fills no field. RICH 209, AVOID 209; EPS as reported would move 3 classes, no other call any. Yahoo has no bar for 2015-12-31. 2013-12-31 and 2014-01-03 share a week.
  Next: the 2017 results of 2018-02-22, IFRS 9 and 15, the end of the Sika case, new segments.
  2018-2021 (209 dates, 732 in all; `gen_sgo_2018.py` appends, README "SGO 2018-2021"): 2017 €2.95, 2018 €3.16 (€3.19 under IFRS 16, from the 2019 document), 2019 €3.52, 2020 €2.76. Three releases of 2018 are on no
  register (Wendel, bnains.org; Wendel's `resultats_du_1er_semestre_2018.pdf` is Bureau Veritas, not Saint-Gobain); the Sika sale is read on London's RNS. From the 2019 results the cash measure is EBITDA less financial expense
  and tax. 2018 and 2020 reported EPS is under half the recurring one: kept, on recurring EPS. No dividend from 2020-04-24 to 11-20. EV and CRYPTO do not apply; ECOMMERCE wording changes on 2021-03-19. The text of the 2018 document has a
  broken font map (`q18`). CHEAP 117, FAIR 12, RICH 80; EPS as reported would move 97 classes, a three-year window 45, 2021's growth against 2019 13. 2008 leaves the history on 2019-02-22, 2009 on 2020-02-28.
  Next: the 2021 results of 2022-02-24 (bases H2 2020 and FY2020), the 2021 document (xHTML, AMF D.22-0132), GCP, GENAI and GLP1 readings.
  2022-2026 (259 dates, 991 in all; `gen_sgo_2022.py` appends, README "SGO 2022-2026"): recurring EPS 2021 €5.37, 2022 €6.47, 2023 €6.40, 2024 €6.96, 2025 €6.69. The 2024 results redefine recurring net income (amortisation of acquired
  intangibles, acquisition costs and hyperinflation left out): 2023 becomes €6.75 with the 2024 document, 2022 and before are not restated (a seam); H2 2024 stays on the former definition. The 2023 margin range (9% to 11%) is the first objective to fill a field
  (`margin_pct`), until July 2023; floors do not. Six results or sales releases reached the register late and count from their dateline. Four regions replace the five segments in the 2025 results. ECOMMERCE leaves the watch list on 2024-03-15; GENAI and GLP1 do not
  apply; CYCLICAL kept on new wording. The annual documents are xHTML at the AMF. CHEAP 118, FAIR 43, RICH 98; EPS as reported would move 74 classes, the floors as margins 36, the former definition 24, 2020 left out of the growth measures 21.
  XBULL runs at +53.1% a year from 2023-02-24 (2020 to 2022). Last date 2026-12-18: RICH, ACCUMULATE. Next: the 2026 results of 2027-02-18 (after the close), the sale of the Nordic distribution businesses.
<!-- SGO notes end -->
<!-- CVX notes start -->
  CVX (Chevron Corporation, NYSE: CVX, CIK 93410), the hundred-and-nineteenth ticker, sits in `staging/retrospective/CVX` (2008-01-04 to
  2013-12-31 so far, 105 dates to 2009 and 209 from 2010, none refused), a full-data batch: the XOM machinery (`build_cvx.py`, `cvx_engine.py.tmpl`,
  `retro/generators/cvx/`); Friday pre-open releases meet their own day's close; closes as traded (the 2004 split restates earlier per-share
  facts); 1997-2000 on the combined Chevron and Texaco basis; EPS diluted from continuing operations, the company's operating EPS in
  1999-2002, 1998 ($1.75) and 2004 left at GAAP as no per-share figure without their items is published; no year excluded; no guide in
  numbers, so the last full year's EPS stands and BASE is the latest quarter's reported revenue growth; interim updates (`interim_updates`,
  public the day after an after-the-close 8-K) and 10-K production outlooks are text only; refinery crude input in the place of XOM's
  chemical sales; CYCLICAL, no live theme; CHEAP 104, FAIR 1 (2008-2009); BASE on production growth moves 6 classes, a five-year window 9. The builder
  refuses events, renames and dates with another live theme (ECOMMERCE from 2015-01-01) until encoded. Any CVX profile, report or root signal
  model is a 2026 analysis, never an input (retro/README.md, "CVX").
  2010-2013 (`gen_cvx_2010.py` appends, `sens_cvx_2010.py`): EPS GAAP in 2009-2012, no year excluded; CLOUD out of scope; Atlas, the downstream
  restructuring and disposals, Ecuador, Frade, Richmond and Browse are text only (`company_matters`, to the next 10-K); two updates of 2013 say
  nothing of earnings; FAIR 89, RICH 80, CHEAP 40; keeping 2009 in decides 119 classes, production growth as BASE 77, 2002's treatment 57-75.
  2014-2017 (`gen_cvx_2014.py` appends, `sens_cvx_2014.py`; 209 dates, 2014-01-03 to 2017-12-29, none refused): EPS GAAP in 2013-2015; FY2016, a loss
  with no company figure, excluded (FY15's $2.45 anchors 2016 and 2017; "10-yr ex-FY16"); the interim updates end in July 2014; 10-Q outlook revisions are
  display only; ECOMMERCE and STREAMING out of scope, ENERGY_TRANSITION on the watch list from 2015-12-18 (text only; the builder now refuses from EV,
  2020-01-01); RICH 201, FAIR 8; excluding 2015 too would move 25 classes, 2009 out 10, production growth as BASE 0. The tax law of December 2017 is in no
  filing of the range.
  2018-2021 (`gen_cvx_2018.py` appends, `sens_cvx_2018.py`; 209 dates, 2018-01-05 to 2021-12-31, none refused): the release of 2020-01-31 first publishes EPS without
  special items and currency effects (2019 $6.27, 2018 $8.07), used from that day only; FY2020, a loss on both figures, excluded, so FY19's $6.27 anchors 2020 and 2021; Anadarko, Noble,
  impairments and COVID-19 are text only; ENERGY_TRANSITION stays on the watch list after 2020-08-31 (the Dow evidence names ExxonMobil), EV and CRYPTO not recorded; the
  builder now refuses from GENAI (2022-11-30). RICH 184, CHEAP 23, FAIR 2; the CHEAP dates (from 2021-07-30) come from revenue growth of +178% on the 2020 trough quarter.
  Excluding 2016 decides 79 classes, production growth as BASE 39, GAAP for 2019 18 to 25. Build the range in one `--weekly` call.
  2022-2026 (`gen_cvx_2022.py` appends, `sens_cvx_2022.py`; 259 dates, 2022-01-07 to 2026-12-18, none refused): EPS without special items and currency effects each year ($8.13, $18.83, $13.13,
  $10.05, $7.29); the Q4 2021 release recasts FY2020 to $0.09, so the year returns by `restates` from 2022-01-28 (left out: 50 classes) and makes BEAR about $0 and XBULL $14,492 to $3.1M a share on 256 dates,
  an artefact, uncapped; REG, PDC and Hess are text only, their shares enter with the releases' averages; from Q1 2023 worldwide product sales and refinery inputs are U.S. plus International;
  GENAI, GLP1 and EV not recorded; CHEAP 214, RICH 34, FAIR 11 (last date FAIR, AVOID). 16 dates to 2022-04-22 rest on growth over 2020 quarters (0% there: 15 to RICH); production growth as
  BASE moves 76, 2022 excluded 50, a five-year window 108.
<!-- CVX notes end -->
<!-- PSX notes start -->
  PSX (Phillips 66, NYSE: PSX, CIK 1534701), the hundred-and-twentieth ticker, sits in `staging/retrospective/PSX` (2012-08-02 to 2013-12-31,
  75 dates; 239 earlier weekly dates from 2008 refused, see its GATE.md). Spun off from ConocoPhillips; regular-way trading from 2012-05-01
  (Yahoo's when-issued days from 2012-04-12 are not read). The first date rests on the Q2 2012 release, whose supplemental data prints 2011's
  EPS on the distributed shares; the Form 10's pro forma EPS is unused. EPS is the company's adjusted figure (named special items out) once
  published for a whole year (2011 $5.66 and 2012 $8.46, from 2013-01-30), GAAP before (2011 $7.52) and for 2008-2009; 2010 is excluded
  (impairments). No guide in numbers: the last year's EPS stands and BASE is the latest quarter's reported sales growth. From the FY2012 10-K the
  2009 trough sets BEAR (-82%/yr) and XBULL: leaving 2008-2010 out moves 16 classes. Revenue is sales and other operating revenues, never
  total revenues (asset gains). From Q1 2013 the product sales signal is marketing's line only. CYCLICAL. Keep COP's facts and prices out.
  Method, checks and calls: retro/README.md, "PSX". FINDINGS.md and every outcome.json are hindsight.
  2014-2017 (209 dates, 2014-01-03 to 2017-12-29, all RICH): appended by gen_psx_1417.py. Adjusted EPS each year (2013 $5.89, 2014 $6.62, 2015
  $7.67, 2016 $2.82). PSPI's recast restates 2012 ($8.38) from the Q4 2013 release and 2009 ($0.72) from the FY2013 10-K; its exchange is text.
  Two share counts give a net buyback from 2014-01-30. ENERGY_TRANSITION is on the watch list from 2015-12-18 (text only). BEAR is still the
  2009 trough, which makes every date RICH: leaving it out moves 0 classes alone, 21 with BASE on production growth.
  2018-2021 (209 dates, 2018-01-05 to 2021-12-31; CHEAP 92, RICH 83, FAIR 34): appended by gen_psx_1821.py. Adjusted EPS 2017 $4.38 (GAAP $9.85 holds the
  tax law's benefit), 2018 $11.71, 2019 $8.05; 2020 is a loss on both figures and excluded, so $8.05 stands through 2021. Sales are net of excise
  taxes from 2018 against 2017 with them, as reported. From Q4 2018 CPChem's volumes come from the 10-Q (a Q4's are not reported: BASE). EV is on
  the watch list from the FY2020 10-K (text only). From 2021-08-04 BASE is +95 to +152%/yr, the price rebound from 2020: read those 22 CHEAP
  dates with care. GAAP EPS moves 81 classes. The Phillips 66 Partners merger is pending text in the last models.
  2022-2026 (259 dates, 2022-01-07 to 2026-12-18; CHEAP 144, RICH 100, FAIR 15): appended by gen_psx_2226.py. Adjusted EPS 2021 $5.70, 2022 $18.79, 2023
  $15.81, 2024 $6.15, 2025 $6.44. BASE is still measured against 2020 to 2022-04-22 (16 CHEAP dates). The Q3 2022 release prints no sales: they enter
  on 2022-11-09, so 2022-11-02 reads Q2's. Sales consolidate DCP Midstream from August 2022, production all of WRB from October 2025, as reported. Deals
  are text. GENAI and GLP1 are out of scope. In 2026 2025's $6.44 stands while quarters reach $14.08, so all dates from 2025-01-31 read RICH.
  GAAP EPS moves 92 classes, BASE on production growth 53.
<!-- PSX notes end -->
<!-- COP notes start -->
  COP (ConocoPhillips, NYSE: COP, CIK 1163165), the hundred-and-twenty-first ticker, sits in `staging/retrospective/COP` (2008-01-04 to
  2009-12-31, 105 dates, none refused). Its builder is `retro/build_cop.py` (the FCX builder), its sheet comes from
  `retro/generators/cop/gen_cop.py`. Before 2002-08-30 the filings carry Phillips Petroleum Company (CIK 78214), the accounting acquirer, and so
  do the history and the price line. The 2005 split is applied by filing (`on_basis`); prices are x1.311791 for a Yahoo factor after the range,
  which no model names. EPS is diluted from continuing operations, on the company's own per-share figure without special items where one is
  published: 2001, 2002, 2007 ($9.97, then $9.21) and 2008 ($10.66; GAAP is a loss). No guide is an input: production outlooks and the interim
  updates are display only, and BASE takes the quarter's revenue growth. Signals: E&P production, petroleum products sales, revenue, EPS,
  pre-tax margin. DURABLE. CHEAP on 103 dates, FAIR on 2. A window from 2003 would move 20 classes, GAAP EPS 15.
  The outcomes and FINDINGS.md are hindsight only.
  **2010-2013** (209 dates, `gen_cop_2010.py`; README "COP 2010-2013"): the Phillips 66 spin-off (2012-05-01) is a `distributions` record, prices as traded.
  EPS leaves refining only when restated: 2011 from 2012-07-25 ($5.33), 2009-2011 from the 8-K of 2012-12-03; 2008 is then a loss, so history and window start
  with 2009. 12 dates price without refining over EPS with it (all CHEAP); on 76 the window still pairs prices with refining and EPS without (48 classes on one
  footing). Petroleum products sales n/r from Q2 2012; production from continuing operations from Q4 2012. CLOUD out of scope. RICH 119, CHEAP 59, FAIR 31.
  Next: the Q4 2013 print and the FY2013 10-K; themes from 2015. `build_cop.py` rewords the engine after the spin-off (ENGINE_AFTER, ENGINE_NR), not the template.
  **2014-2017** (209 dates, none refused, `gen_cop_2014.py`; README "COP 2014-2017"): FY2015 and FY2016 are losses on the adjusted figure too and excluded, so FY2014's
  $5.30 is current EPS on 153 dates to 2017-12-29 (stale anchor). The window still pairs prices with refining and EPS without it on every date (72 classes on Yahoo's adjusted
  basis). Dividend cut from 2016-02-04; Cenovus, San Juan, Barnett and the Ecuador award are `deals` text. ENERGY_TRANSITION on the watch list from 2015-12-18; CYCLICAL from the
  FY2016 10-K. CHEAP 135, RICH 48, FAIR 26. Next: the Q4 2017 print and FY2017 10-K (tax law), EV and CRYPTO readings from 2020.
  **2018-2021** (209 dates, none refused, `gen_cop_2018.py`, `pos2rows.py` for the 10-Ks from FY2019; README "COP 2018-2021"): FY2017's adjusted $0.60 ends the FY2014 anchor, so 52 dates trade at 87-131x
  and are RICH (115 classes if FY2017 is excluded); FY2020 is a loss and excluded, FY2019's $3.59 stands on 100 dates. The 8-K of 2020-11-16 is a vintage for the segments only. Concho (closed 2021-01-19) is in
  production, revenue and shares from the Q1 2021 print; BASE runs at +250% and +161% on Q2 and Q3 2021 revenue. The variable return of cash is in no filing of the range. EV and CRYPTO out of scope. RICH 97,
  CHEAP 71, FAIR 41. Next: the Q4 2021 print and FY2021 10-K, the variable return as text (the FANG rule), GENAI and GLP1 readings, window days with refining until 2022-04-30.
  **2022-2026** (259 dates to 2026-12-18, none refused, `gen_cop_2022.py`; README "COP 2022-2026"): FY2021-FY2025 adjusted $6.01, $13.52, $8.77, $7.79, $6.16; FY2020 still excluded. From the Q4 2024 print FY2017's $0.60
  is the first year of the history, so BULL is +44%/yr (90 classes if FY2017 is excluded, 169 on GAAP). 17 dates to 2022-04-29 hold window days with refining and compare with 2020's quarters. The variable return of cash is text, not
  in the rate, until the single $0.78 of 2024-10-31. Surmont and Marathon Oil (closed 2024-11-22, public 2024-11-25) enter with the quarters that hold them. GENAI and GLP1 out of scope. CHEAP 171, FAIR 48, RICH 40; the last date is FAIR,
  WATCHLIST. Next: the Q4 2026 print and the FY2026 10-K; FY2017 leaves with the FY2027 vintage.
<!-- COP notes end -->
<!-- SLB notes start -->
  SLB (Schlumberger Limited, NYSE: SLB, CIK 87347), the hundred-and-twenty-second ticker, sits in `staging/retrospective/SLB` (2008-01-04 to 2009-12-31, 105 dates, none refused),
  a full-data batch: the BKR machinery (`build_slb.py`, `slb_engine.py.tmpl`, `retro/generators/slb/`). Prices as traded (Yahoo SLB); the 2006 split is inside the window, so
  per-share figures printed before it are halved in the sheet; the days before the 1999 Sedco Forex spin-off are priced with that business. EPS is diluted, from continuing
  operations, before charges and credits where the company published that on the 10-K's basis (2003 on), GAAP for 1997-2002; no year excluded. No guide in numbers, so the last
  full year's EPS stands and BASE takes the latest quarter's revenue growth. Signals: North America, outside it, total revenue, the Oilfield Services and pretax margin changes;
  rule T over 1997-2006; the gross margin is not used (the 2002 goodwill write-down sits in cost of goods sold). CYCLICAL on the 10-K's "periodic downturns"; no theme in scope;
  13 later names join the anachronism list. Releases come before the open on Fridays, so each is dated its own day. CHEAP and BUY on all 105 dates; only a five-year window
  moves classes (7). Any SLB profile, report or root signal model is a 2026 analysis, never an input (retro/README.md, "SLB").
  2010-2013 (209 more dates to 2013-12-31, none refused; `gen_slb_2010.py`; retro/README.md, "SLB 2010-2013"): the last full year's EPS before charges ($2.78, $2.86, $3.66, $4.17); 2011 restated to $3.61
  without Distribution from 2013-01-18; Smith International in revenue growth as published from Q3 2010 (40 classes without it); Oilfield Services is the three product groups from Q1 2011; the
  year-ago areas of Q1-Q3 2011 are pro forma on the release day and as reported from the 10-Q (`area_update`, no class moves); the 2013 "double-digit" EPS goal is display only; CLOUD does not
  apply. 186 CHEAP and 23 FAIR (most from September 2013); a five-year window moves 94.
  2014-2017 (209 more dates, 2014-01-03 to 2017-12-29, none refused; `gen_slb_2014.py`; retro/README.md, "SLB 2014-2017"): EPS before charges $4.75, $5.57, $3.37 and $1.14 (2016 is a GAAP loss, kept on the
  company's figure); 2012 restated to $4.01 without Iran from 2014-01-17, 2009-2011 at the only published figures; Cameron in revenue as published from Q2 2016, the fourth product group (0 classes); the one guide in
  numbers, Q1 2016 revenue of about $6.5B, sets BASE on 2016-04-15 (`revenue_guide`); releases of Q2 2014 to Q3 2016 came after the close and count from the Friday; no theme in scope, ENERGY_TRANSITION included.
  35 CHEAP, 44 FAIR, 130 RICH (every date from 2016-01-22); GAAP EPS moves 64, a five-year window 19.
  2018-2021 (209 more dates, 2018-01-05 to 2021-12-31, none refused; `gen_slb_2018.py`; retro/README.md, "SLB 2018-2021"): EPS before charges $1.50, $1.62, $1.47 and $0.68 (2017, 2019 and 2020 are GAAP losses, kept on the
  company's figures; no year excluded, ten usable years at every vintage); the write-downs of 2019 and 2020 enter with the releases that book them; dividend $0.125 a quarter from 2020-04-17; the four Divisions from 2021-01-22;
  businesses sold (OneStim, Sensia) stay in growth as published (0 classes); no guide in numbers ("flat sequential revenue" of 2020-07-24 is words: 3); the Q1 2018 table's "8.38" is a misprint of $0.38; no theme in scope, EV and CRYPTO included.
  38 CHEAP, 56 FAIR, 115 RICH; the four loss years left out move 120, a five-year window 75, the last four quarters' EPS 51, 2020 alone left out 28.
  2022-2026 (259 more dates, 2022-01-07 to 2026-12-18, none refused; `gen_slb_2022.py`; retro/README.md, "SLB 2022-2026"): EPS before charges $1.28, $2.18, $2.98, $3.41 and $2.93; 10-Ks without the five-year table (each gives three years);
  no guide sets a field ("at least $27 billion" of 2022-07-22 is a bound: 6 classes); dividend increases count from the board's approval; the Aker subsea business (Q4 2023) and ChampionX (Q3 2025) stay in growth as published (0 classes);
  Digital reported apart from Q3 2025; SLB Limited from 2025-10-08 (`company_names`); no theme in scope, GENAI and GLP1 included. 210 CHEAP, 34 FAIR, 15 RICH (the last date, 2026-12-18, is CHEAP and BUY): the ten-year window still holds
  2016-2021 at depressed EPS, so the four loss years left out move 88, a five-year window 85, 2016 alone 71, GAAP EPS 51, the last four quarters' EPS 42.
<!-- SLB notes end -->
<!-- DVN notes start -->
  DVN (Devon Energy Corporation, NYSE: DVN, CIK 1090012), the hundred-and-twenty-third ticker, sits in `staging/retrospective/DVN`
  (2008-01-04 to 2009-12-31, 105 dates, none refused). Its builder is `retro/build_dvn.py` (the FCX builder), its sheet comes from
  `retro/generators/dvn/gen_dvn.py`. The 2-for-1 split of November 2004 precedes every fact used. EPS is GAAP diluted from continuing operations;
  the history and P/E window start with FY2003 (FY2001 and FY2002 fail the one-off test on full cost write-downs). FY2008 (a loss) is
  excluded: the company's $9.91 also removes derivative marks and includes discontinued operations. So FY07's $6.97 anchors all of 2009;
  using $9.91 would move 36 classes. No guide is an input: production forecasts are display only and BASE takes the quarter's revenue
  growth, derivative gains and losses in it as published (16 classes without them). Signals: production, lease operating expense per Boe,
  revenue, EPS, pre-tax margin. RICH 77, CHEAP 26, FAIR 2. Next: Q4 2009 and the FY2009 10-K, international operations discontinued.
  Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (2010-01-08 to 2013-12-31, 209 more dates, none refused; `gen_dvn_2010.py`): FY2009 and FY2012 are losses and excluded too, so EPS is
  FY07's ($5.50 after the FY2009 10-K's recast) until February 2011, then FY10's $5.29, then FY11's $5.10 through 2013. CYCLICAL from the FY2009 10-K, on
  its own word. Asset sales, joint ventures and pending deals (Crosstex, GeoSouthern) are text only (`deals`). RICH 103, CHEAP 68, FAIR 38; the
  largest calls: net earnings instead of continuing operations 110 classes, production behind BASE 95, the company's figures for the loss years 73.
  Next: Q4 2013 and the FY2013 10-K, both closings, FY2003 leaving the window, ECOMMERCE's reading.
  2014-2017 (2014-01-03 to 2017-12-29, 209 more dates, none refused; `gen_dvn_2014.py`): FY2013, FY2015 and FY2016 are losses and excluded, so EPS is
  FY11's $5.10 until February 2015, then FY14's $3.91 through 2017 (kept on a close reading of the one-off test, 19 classes). BASE takes revenue as
  published, with EnLink's marketing, derivatives and, from Q3 2016, asset sale gains in it. ENERGY_TRANSITION on the watch list from 2015-12-18. CHEAP
  159, RICH 49, FAIR 1; the largest calls: the company's figures for the loss years 97 classes, production behind BASE 84, product sales 63.
  Next: Q4 2017 and the FY2017 10-K (test for one-offs, look for a change of accounting method), FY2007 leaving the window, EV's and CRYPTO's readings.
  2018-2021 (2018-01-05 to 2021-12-31, 209 more dates, none refused; `gen_dvn_2018.py`): successful efforts from 2018-02-21 turns FY14 into a loss. The one-off test, on all listed
  items and each restated basis, excludes FY17 and FY18; FY19 and FY20 are losses. EPS is FY11's $5.10 in 2018, FY18's $1.52 in 2019 and FY11's again from 2020-02-20, so CHEAP there rests on an
  old year. Continuing operations: EnLink, Canada and Barnett out as each release restates; WPX in from Q1 2021. The rate is the fixed dividend. DURABLE. CHEAP 172, RICH 35, FAIR 2; the largest
  calls: a five-year window 115 classes, core figures 81, FY18 kept 49, the test without fair value changes 41. Next: FY2011 leaves with the FY2021 10-K: test FY2021 or refuse.
  2022-2026 (2022-01-07 to 2026-12-18, 259 more dates, none refused; `gen_dvn_2022.py`): FY2011 leaves with the FY2021 10-K, and FY2021 to FY2025 all pass the one-off test (1.19 to 0.95 times), so EPS is the last
  full year's: FY11 6 dates, FY21 52, FY22 54, FY23 51, FY24 52, FY25 44. The window holds only days from 2021. Grayson Mill and Coterra (closed 2026-05-07) are text until a print has them. DURABLE; GENAI and GLP1 out of scope.
  CHEAP 127, RICH 76, FAIR 56; last date CHEAP, BUY. The largest calls: the test without fair value changes 132 classes (FY17 and FY18 back in), core figures from FY2021 66, production behind BASE 79. From August 2026
  CHEAP rests on Coterra's revenue without its shares: on revenue a share all 20 dates are RICH. Next: test FY2026 for one-offs, the Eagle Ford sale's closing.
<!-- DVN notes end -->
<!-- COST notes start -->
  COST (Costco Wholesale Corporation, Nasdaq: COST, CIK 909832), the hundred-and-twenty-fourth ticker, sits in `staging/retrospective/COST`
  (2008-01-04 to 2026-12-18, 990 dates), built by `retro/build_cost.py` from the sheet that `retro/generators/cost/gen_cost.py` writes.
  - No fiscal-year guide in numbers: current-FY EPS is the last full year's, BASE the latest quarter's net sales growth.
  - EPS at the company's figure without listed non-recurring items: FY99 $1.18, FY05 $2.04, FY07 $2.63 (the largest call, 30 classes); FY08 as reported.
  - The fiscal year ends on the Sunday nearest August 31 (quarters of 12, 12, 12 and 16-17 weeks). Monthly sales releases are never prints.
  - The Q4 FY09 release is not on EDGAR: that print is the FY2009 10-K of 2009-10-16, with comparable sales n/r.
  - Signals: comparable sales, gross margin, net sales, membership fees, operating margin; rule T over fiscal 1998-2007. DURABLE, risk 2.
  - 2010-2013 (209 dates, `gen_cost_2010.py`): EPS as reported ($2.92, $3.30, $3.89, $4.63), every Q4 release on EDGAR, still no guide in numbers.
  - Fiscal 2012 has 53 weeks and fiscal 2011 consolidates Mexico: growth as published. The $7.00 special dividend of 2012 is words, not a rate.
  - CLOUD (from 2012-10-30) is out of scope, read on each 10-K's words (`theme_reads`).
  - 2014-2017 (208 dates, `gen_cost_2014.py`): EPS as reported ($4.65, $5.37, $5.33, $6.08), fiscal 2017 with 53 weeks; every date RICH, moved by hardly any call.
  - ECOMMERCE is on the watch list from 2015-01-02 on each 10-K's competition risk factor (text only); CLOUD, STREAMING and ENERGY_TRANSITION are out of scope.
  - The special dividends of 2015 ($5.00) and 2017 ($7.00) are words, not rates. The Q2 FY14 release counts from its 8-K of 2014-03-14, not its own date.
  - 2018-2021 (209 dates, `gen_cost_2018.py`): EPS as reported ($7.09, $8.26, $9.02, $11.27), tax-law and COVID-19 items left in; every date RICH, no call moves more than 2.
  - EV (2020-01-01, its scope names fuel retail) and CRYPTO (2020-10-21) are out of scope: no 10-K of the range names either. The pandemic enters with the 8-K of 2020-04-17 (words, no field).
  - The FY2021 10-K has no five-year table: fiscal 2019-2021 come from its statement of income. The $10.00 special dividend of 2020 is words, not a rate.
  - 2022-2026 (259 dates, `gen_cost_2022.py`): EPS as reported ($13.14, $14.16, $16.56, $18.21, $20.76), fiscal 2023 with 53 weeks, no 10-K with a five-year table;
    every date RICH, moved only by a five-year P/E window (8) or every signal at XBULL (12). RICH runs unbroken from 2010-09-10; the last date is RICH, AVOID.
  - EV joins ECOMMERCE on the watch list from 2022-10-07 (the FY2022 10-K is the first to name zero-emission vehicle policies; Costco sells gasoline): text only.
  - GENAI (2022-11-30) and GLP1 (2023-08-08) are out of scope, read on each 10-K. The special dividends of 2023 ($15.00) and 2026 ($30.00) are words, not rates.
  - The membership fee increase of September 2024 came on a dividend 8-K (2024-07-10): words, no field, until the Q4 FY24 print.
<!-- COST notes end -->
<!-- KO notes start -->
  KO (The Coca-Cola Company, NYSE; CIK 21344): built 2008-2009, 105 dates (2008-01-04 to 2009-12-31), none refused. `retro/build_ko.py`,
  `retro/generators/ko/`, engine `ko_engine.py.tmpl`. EPS is the company's figure after items impacting comparability from 2002 (each Q4 release),
  GAAP before; no guide in numbers, so the last full year's EPS stands and BASE takes the latest quarter's net revenue growth excluding currency.
  Signals: unit case volume, gross margin, net revenue, SG&A less revenue growth, operating margin after the items. Yahoo's closes carry the 2012
  split: the builder doubles them and refuses dates from 2012-08-13 until a later range encodes it; no model may mention it. The Huiyuan offers are
  text only. CHEAP on every date rests on the ten-year window (a five-year one moves 44 classes). Next range: README, "KO", "Ready to extend".
  2010-2013 built, 209 dates (to 2013-12-31), none refused (`gen_ko_2010.py`, `sens_ko_2010.py`): GAAP EPS and margins from FY2010 / Q4 2010, as the company's
  figures then leave out hedge marks (the PEP 2008 core rule; 27 classes against the company's figures). FY2010's $5.06 keeps the Coca-Cola Enterprises gain, and
  FY2011's fall from it is BEAR from 2012-02-08: CHEAP before, RICH from 2012-03-16. The 2012 split is encoded (`splits`, `on_basis`); two recast 8-Ks are vintages.
  CLOUD is out of scope. Next range: README, "KO 2010-2013", "Ready to extend".
  2014-2017 built, 208 dates (2014-01-10 to 2017-12-29), none refused (`gen_ko_2014.py`, `sens_ko_2014.py`): GAAP throughout (FY13-FY16 $1.90, $1.60, $1.67, $1.49), RICH and AVOID on
  every date; no judgement call moves a class. Outlooks for organic revenue and comparable EPS are display only (`off_basis`, the PEP rule), refranchised bottlers stay in growth (-14% in
  2017), and two segment recasts are vintages (`recast`). ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope (`theme_notes`). Next range: README, "KO 2014-2017", "Ready to extend".
  2018-2021 built, 209 dates (2018-01-05 to 2021-12-31), none refused (`gen_ko_2018.py`, `sens_ko_2018.py`): RICH 187, CHEAP 20, FAIR 2. FY2017 is out of the EPS history (the tax law's
  charge exceeds the year's income), so FY16's $1.49 stands through 2018; then GAAP $1.57 (continuing operations; $1.50 from the recast of 2019-06-28), $2.07, $1.79. The 2019 outlooks guide net
  revenues with acquisitions in: a `revenue_guide`. Organic and comparable outlooks stay display only. Every CHEAP date rests on one quarter's growth carried forward (+18% in 2020, +37% against the
  lockdowns in 2021). All themes are out of scope, EV and CRYPTO included. Next range: README, "KO 2018-2021", "Ready to extend".
  2022-2026 built, 259 dates (2022-01-07 to 2026-12-18), none refused (`gen_ko_2022.py`, `sens_ko_2022.py`): RICH 188, FAIR 37, CHEAP 34; RICH and AVOID on the last date. GAAP throughout (FY21-FY25 $2.25,
  $2.19, $2.47, $2.46, $3.04), FY2017 still out; every outlook is for organic revenue and comparable EPS, display only (taken as the current EPS it moves 183 classes, the range's deciding call). One segment
  recast is a vintage (2025-03-28, Global Ventures ends). GLP1 joins the watch list from the FY2023 10-K (`glp1_company_acknowledged`, text only); GENAI and ECOMMERCE are out of scope. The class turns on one quarter's
  growth carried forward (+20% in 2022, +4% to +9% from 2024). The African bottler's sale (agreed 2025-10-21) is pending on the last date. Extending past 2026: README, "KO 2022-2026", "Ready to extend".
<!-- KO notes end -->
<!-- KMB notes start -->
  KMB (Kimberly-Clark Corporation, NYSE: KMB; Nasdaq from 2025-05-30) covers 2008-01-04 to 2026-12-18 (990 weekly dates) in staging; the PG builder and engine with a
  calendar fiscal year. EPS is the company's adjusted figure (the 2005-2008 strategic cost reduction plan read as one dated one-off; 1997-1999
  excluding unusual items; 2000-2004 as reported from continuing operations, Neenah Paper out). Current-FY EPS is the latest range's midpoint;
  2009's ranges include the severance costs, as published. BASE is the fiscal year's organic sales range, else the latest quarter's net sales
  growth less the release's currency points. Yahoo's 1043:1000 factor of 2014-11-03 is the health care spin-off, a
  `distributions` record: prices stay as traded on both sides of it. The 8-K of 2008-07-14 is a guide, not a print. The classes barely vary in this
  range (CHEAP on 104 dates). Generators in `retro/generators/kmb/`; details in retro/README.md, "KMB". `FINDINGS.md` and `outcome.json` are
  hindsight only.
  2010-2013 (209 dates, `gen_kmb_2010.py`): 2009 EPS as reported (severance in), 2010-2012 the company's adjusted figures; organic growth also leaves
  out the table's acquired and restructuring volume; the gross margin is as reported to Q4 2011 and adjusted from Q1 2012, the first release that
  states it so (11 classes hang on this). CLOUD is read as out of the business. The Health Care spin-off study of 2013-11-15 is in no model. The classes
  go from CHEAP to RICH in September 2011.
  2014-2017 (208 dates, `gen_kmb_2014.py`): the 8-K of 2014-11-05 recasting 2010-2013 without Health Care is a vintage of its own, and the FY2014 EPS
  range from continuing operations is used from it. 2010-2012 keep the adjusted EPS with Health Care, as no filing prints them without it;
  2013 is $5.24 from then. The filings' statements of the spin-off are text (`spin_off_updates`). The 2017 table of causes prints whole points, so net sales
  growth is computed. ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope, each 10-K quoted. Every date is RICH.
  2018-2021 (209 dates, `gen_kmb_2018.py`): the 8-K of 2018-02-22 recasting 2014-2017 is a vintage of its own (no class). EPS is $6.23, $6.61, $6.89 and
  $7.74 for 2017-2020, the 2018 restructuring read as the fifth dated one-off (as reported in every year moves 139 classes). The outlook for 2020 was
  withdrawn on 2020-04-22 (guide kind `withdrawn`): 13 dates stand on 2019's EPS and Q1 2020's organic growth. BEAR is -0.2%/yr, the Health Care seam of
  2013 against 2012. EV and CRYPTO are out of scope. RICH on 177 dates, CHEAP on 19, FAIR on 13; 45 RICH dates carry the BUY tier.
  2022-2026 (259 dates, `gen_kmb_2022.py`): EPS $6.18, $5.63, $6.57, $7.30, $7.53 for 2021-2025; the 2023 guides are growth ranges converted, with a guided margin step
  (`fy_margin`); from 2024 the outlooks are words, so the last full year's EPS stands. The international tissue and professional business leaves net sales with the 8-Ks of
  2025-07-25 and 2025-12-04 and EPS on 2026-08-04 ($6.12 for 2025; 15 classes, the last date's too). Kenvue (completed 2026-11-02) is text only, in no figure (`deal_updates`). GENAI and GLP1 are out of
  scope. RICH on 176 dates, CHEAP on 68, FAIR on 15; 2026-12-18 is RICH, tier WATCHLIST.
<!-- KMB notes end -->
<!-- CL notes start -->
  CL (Colgate-Palmolive Company, NYSE: CL, CIK 21665), the hundred-and-twenty-seventh ticker, sits in `staging/retrospective/CL`: 105 weekly dates,
  2008-01-04 to 2009-12-31, none refused. Own fact sheet (`gen_cl.py`), builder (the ECL builder with Colgate's fields) and engine. EPS is the
  company's figure excluding the 2004 Restructuring Program and a few listed items for 2004-2008, as reported before; 2006 is $3.00 until the Q4 2007
  release prints $2.91 (`prior_eps`). All guidance is in words or a gross margin range (text only), so the last full year's EPS stands and BASE takes
  the latest quarter's organic sales growth (volume excluding divested businesses plus pricing). Yahoo's prices are multiplied back for the 2013 split
  (`LATER_SPLITS`; no model names it); the 10-Ks' price tables are closing prices and match to the cent. Signals: organic sales, volume, net sales, the
  operating and the gross margin. DURABLE, no theme in scope. CHEAP and BUY on all 105 dates, on the ten-year window's 1998-2001 multiples (a
  five-year window moves 54 classes). A later range adds its own generator (`gen_cl_2010.py`) and needs a `splits` record for 2013.
  Details: retro/README.md, "CL"; outcomes and FINDINGS.md are hindsight only.
  2010-2013: 209 more dates (2010-01-08 to 2013-12-31), `gen_cl_2010.py`; none refused. EPS as before ($4.37, $4.84, $5.03, $5.36); from 2013-04-25 the releases'
  growth ranges are converted on 2012's $5.36. From Q3 2011 the organic figure has its own volume column (Sanex; the volume signal keeps it in). The 2013 split is a
  dated `splits` record (effective 2013-05-16), so later per-share facts are on the new basis. Two segment recasts (2013-04-25, 2013-10-24) are vintages with
  `annual_published`. CLOUD is out of scope. RICH 110, CHEAP 93, FAIR 6; tiers BUY 126, WATCHLIST 43, AVOID 32, ACCUMULATE 8. A later range adds
  `gen_cl_2014.py` and needs a reading for ECOMMERCE, STREAMING and ENERGY_TRANSITION as they go live. Details: retro/README.md, "CL 2010-2013".
  2014-2017: 208 more dates (2014-01-10 to 2017-12-29), `gen_cl_2014.py`; none refused. EPS as before ($2.84, $2.93, $2.81, $2.81); a growth range only for 2014,
  words for the other years. From Q1 2016 the volume signal leaves out Venezuela's deconsolidation, as the company's column does; net sales keep it. The 2016-07-28
  recast is a vintage. ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope (`theme_reads`). RICH 208; tiers AVOID 195, WATCHLIST 13. A later range adds
  `gen_cl_2018.py` and needs a reading for EV and CRYPTO as they go live. Details: retro/README.md, "CL 2014-2017".
  2018-2021: 209 more dates (2018-01-05 to 2021-12-31), `gen_cl_2018.py`; none refused. EPS as before ($2.87, $2.97, $2.83, $3.06); growth ranges only in the Q3 2018 and Q3 2020
  releases. From 2019-01-25 BASE takes the year's organic sales range (`organic_guide`); the 2020 one is withdrawn on 2020-05-01 (`withdrawn`), and the latest quarter stands to 2021-01-22.
  The 2018 margins are measured against year-ago quarters restated for ASU 2017-07; no vintage. EV and CRYPTO are out of scope. RICH 209; tiers AVOID 185, WATCHLIST 19,
  ACCUMULATE 5. A later range adds `gen_cl_2022.py` and needs readings for GENAI and GLP1 as they go live. Details: retro/README.md, "CL 2018-2021".
  2022-2026: 259 more dates (2022-01-07 to 2026-12-18), `gen_cl_2022.py`; none refused; 990 dates in all. EPS as before ($3.21, $2.97, $3.23, $3.60, $3.69), without the impairments of 2021, 2022
  and 2025 (GAAP moves 45 classes). BASE takes each year's organic sales range; the Q3 2026 release speaks in words, so 1-4% stands. Growth ranges for EPS in the Q3 2022, Q2-Q3 2024 and Q3 2026
  releases. The ten-year summary is gone from the FY2021 10-K on. Recasts of 2024-10-25 and 2026-03-18 are vintages. GENAI and GLP1 are out of scope. RICH 259; tiers AVOID 136, WATCHLIST 71,
  ACCUMULATE 30, BUY 22; RICH and WATCHLIST on 2026-12-18. Details: retro/README.md, "CL 2022-2026".
<!-- CL notes end -->
<!-- KHC notes start -->
  KHC (The Kraft Heinz Company, CIK 0001637459, Nasdaq, NYSE from 2026-09-14; in staging, 2017-02-17 to 2026-12-18, 514 dates): the stock lists on 2015-07-06. 392 dates before it
  have no share, and 84 after it no full year of positive EPS (2014 and 2015 are losses; pro forma and predecessor figures unused). The Q4 2016
  release prints the first, $2.81. EPS is GAAP (Adjusted EPS removes restructuring and hedge marks, which recur); the history and the P/E window start with
  2016, so BULL and XBULL take BASE's rate (the bounds rule). No guide in numbers: BASE is the quarter's stated growth less currency, and EPS stays 2016's.
  Signals: volume/mix, price, organic growth, gross and operating margin (rule T on two years). ECOMMERCE on the watch list from the FY2016 10-K.
  RICH 46 of 46, but the pro forma 2015 EPS would make them CHEAP: that one call decides the range. `sens_khc.py` measures each call.
  2018-2021 (209 dates, none refused): GAAP stays the basis; FY2017 (tax reform benefit) and FY2018 (a loss) are out of the EPS history, FY2019 is GAAP $1.58
  and FY2020 the company's $2.88, which that year removes only one-offs. 2016's $2.81 ($2.78 restated) anchors to 2020-02-07. CHEAP 193, RICH 16, tier BUY
  throughout; the window's 2016 multiples of 25-32x carry the CHEAP calls, and FY2018 at Adjusted EPS would move 61. Recast vintages: 8-Ks of 2018-03-27 and
  2020-11-13; the FY2018 10-K came late (2019-06-10) with the restatement and is the first filing to state the dividend cut. `sens_khc_1821.py` measures each call.
  2022-2026 (259 dates, none refused): FY2021, FY2024 (a tax benefit) and FY2025 (a loss) are out, FY2022 $1.91 and FY2023 $2.31 GAAP; $2.31 anchors from 2024-02-15 to the end.
  New: the year's organic net sales range is BASE from the Q4 2022 release; Adjusted EPS guides are shown only. CHEAP 200, FAIR 36, RICH 23; 2026-12-18 is CHEAP, tier BUY, but RICH
  on the company's Adjusted basis with its guides. Recast vintages: 8-Ks of 2024-04-17 and 2026-10-07. GLP1 on the watch list from the FY2024 10-K. `sens_khc_2226.py` measures each call.
  Next: the Q4 2026 release and the FY2026 10-K, with the one-off tests on FY2026 (impairments again).
<!-- KHC notes end -->
<!-- TGT notes start -->
  TGT (Target Corporation, NYSE: TGT, CIK 27419), the hundred-and-twenty-ninth ticker, sits in `staging/retrospective/TGT` (2008-01-04 to 2009-12-31, 105 dates,
  none refused). Its builder is `retro/build_tgt.py` (the WMT builder with LOW's fiscal calendar), its sheet comes from `retro/generators/tgt/gen_tgt.py`. Total
  revenues, credit card revenue included, are the growth line; gross margin is on retail sales; the operating margin is EBIT on total revenues. Monthly sales releases
  are text only. EPS is on continuing operations from fiscal 2000; 1997-1999 are before unusual items and include Marshall Field's and Mervyn's, a seam that sets BEAR
  (-16.5%/yr) on every date. $3.60 stands for fiscal 2007 and the 10-K's 8-9% sales growth for fiscal 2008, words notwithstanding; otherwise the last full
  year's EPS and the latest quarter's revenue growth. CHEAP and BUY on all 105 dates; no encoding choice moves a class, a five-year P/E window moves 34. Next: Q4
  FY09 and the FY2009 10-K (its 10-K/A too), when the seam leaves. Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (209 dates to 2013-12-31, none refused; `gen_tgt_2010.py`, "TGT 2010-2013"): the seam leaves on 2010-03-12. EPS stays as reported, because the company's
  adjusted EPS also leaves out the Canadian Segment, an operation; EPS guides are the GAAP ranges, from 2011-08-17. No sales guide in numbers, so BASE takes the latest
  quarter's total revenues, the 14-week Q4 FY12 included. The card receivables' sale enters from its 8-Ks as words. The December 2013 breach is in no filing of the range.
  CHEAP 171, FAIR 3, RICH 35 (every date from 2013-05-23); the adjusted EPS would move 26 classes, a five-year P/E window 108. Next: Q4 FY13 and the FY2013 10-K.
  2014-2017 (208 dates to 2017-12-29, none refused; `gen_tgt_2014.py`, "TGT 2014-2017"): the EPS rule now takes the company's adjusted EPS, which leaves out one-offs only: from the
  fiscal 2014 guide (Canada included) and, from the Q4 FY14 release, on continuing operations; fiscal 2013 stays at the reported $3.07 until the FY2014 10-K and sets BEAR at -32.1%/yr. Sales growth stays as
  reported through the pharmacy sale (December 2015). ECOMMERCE is on the watch list from 2015-01-02 (the WMT encoding). The unfiled guidance cut of January 18, 2017 is in no model until 2017-02-28 (six CHEAP
  dates). RICH 195, CHEAP 9, FAIR 4; reported EPS would move 9 classes, a five-year P/E window 10. Next: Q4 FY17 (14 weeks) and the FY2017 10-K.
  2018-2021 (209 dates to 2021-12-31, none refused; `gen_tgt_2018.py`, "TGT 2018-2021"): two recasts for the new accounting standards are vintages of their own (2018-05-11 and 2018-05-23); total revenue is sales
  plus other revenue, EBIT is operating income less net other expense. Growth stays as published over the extra week: Q4 FY17 +10.0% (first built at +4.4%, corrected on the PEP precedent: ten classes), Q4 FY18 +0.0% (six classes). The fiscal
  2020 guide ($6.70-7.00) is withdrawn from 2020-05-20, the first filing that says so; the last full year's EPS stands from then to the end of 2021, because no later release guides in numbers. EV and CRYPTO
  don't cover it. RICH 191, CHEAP 14, FAIR 4; a five-year P/E window would move 15 classes. Next: Q4 FY21 and the FY2021 10-K.
  2022-2026 (259 dates to 2026-12-18, none refused; `gen_tgt_2022.py`, "TGT 2022-2026"): an operating margin guide in numbers is now the guided margin step (the LOW encoding). "Centered around 6 percent" makes 38 dates
  from 2022-05-19 to 2023-02-24 RICH that would be CHEAP without it; no EPS figure for fiscal 2022, so $13.56 stands. Fiscal 2022's -55.6% sets BEAR from 2023-03-01. One revenue line, net sales, from the Q4 FY24 release. The +1% sales guide of
  fiscal 2025 stands under "a low-single digit decline". The fiscal 2026 EPS guide keeps the tariff refunds, as the company's adjusted EPS does; the five CHEAP dates from 2026-11-19 rest on them. GENAI and GLP1 don't cover it.
  RICH 201, FAIR 44, CHEAP 14; a five-year P/E window would move 71 classes. The last date is CHEAP, ACCUMULATE. All ranges are built (990 dates).
<!-- TGT notes end -->
<!-- MO notes start -->
  MO (Altria Group, Inc., NYSE: MO, CIK 764180), the hundred-and-thirtieth ticker, sits in `staging/retrospective/MO` (105 dates, 2008-01-04 to
  2009-12-31, none refused), a full-data batch on the PM engine (`build_mo.py`, `mo_engine.py.tmpl`, `retro/generators/mo/`). Kraft Foods left the share
  on 2007-04-02 and Philip Morris International on 2008-03-31 (Yahoo: cash of $21.909 and $51.06, no factor), so every annual figure carries its basis:
  the P/E window pairs each day's price as traded with the published EPS of the businesses the share then held, and the growth rules measure each
  year's change inside one basis. Never mix the bases (62 classes move). GAAP diluted EPS from continuing operations; the reported guide where filed,
  else the adjusted one; BASE the latest quarter's revenue growth without excise taxes and currency; signals on PM USA's volume, revenues and income,
  then the company's revenues and operating margin; DURABLE, no live theme. RICH 42, FAIR 41, CHEAP 22. Any MO profile or root model is a 2026
  analysis, never an input; PM is separate (retro/README.md, "MO").
  **2010-2013** (209 dates, 2010-01-08 to 2013-12-31, none refused; `gen_mo_2010.py`) keeps every rule: reported ranges, new ones in 8-Ks from their own
  day, the $490M leveraged lease charge of Q2 2011 left out of BASE's growth only, smokeable products in place of cigarettes in two signals from the
  Q1 2012 print, CLOUD out of scope. RICH 187, FAIR 22. The like-for-like bases decide every class (all CHEAP on mixed bases): keep them.
  **2014-2017** (208 dates, 2014-01-10 to 2017-12-29, none refused; `gen_mo_2014.py`) keeps every rule. Altria guides adjusted EPS only from the Q4 2014
  release, so that range is current-FY EPS. FY2016 ($7.28, $4.61 of it the gain on the AB InBev/SABMiller combination) is out of the history and the
  window from 2017-02-01 (the mirror test); it stays a gap. In early 2017 the window's Kraft Foods days read FY2006 from outside the ten years.
  ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope. RICH 208; the mixed bases would move 88 classes, FY2016 none.
  **2018-2021** (209 dates, 2018-01-05 to 2021-12-31, none refused; `gen_mo_2018.py`) keeps every rule. FY2019 (a GAAP loss of $(0.70) after $8.6 billion of
  JUUL write-downs; the adjusted $4.22 also drops recurring items) is out from 2020-01-30. FY2017 ($5.31, a tax benefit in it) and FY2020 ($2.40) pass
  the tests and stay. The FY2020 guide is withdrawn on 2020-04-30, so FY2018's $3.68 stands for 13 dates. Deals, impairments and the FTC complaint are
  text; EV and CRYPTO out of scope. CHEAP 171, FAIR 23, RICH 15; adjusted guides over a GAAP history decide 112 classes.
  **2022-2026** (259 dates, 2022-01-07 to 2026-12-18, none refused; `gen_mo_2022.py`) keeps every rule. FY2021 ($1.34 after $3.30 of listed charges, mostly the
  Anheuser-Busch InBev impairment) is out from 2022-01-27, so seven of ten years are used; FY2022-FY2025 pass. From 2025-04-29 the adjusted guides also leave out
  amortization (a recast). Acquisition-related items the releases take out of 2025's net revenues are left out of BASE only. Deals, impairments and the NJOY import
  ban are text; GENAI and GLP1 out of scope. CHEAP 201, RICH 32 (all 2026), FAIR 26; on 2026-12-18 RICH, tier AVOID. Adjusted guides over a GAAP history decide 132 classes.
<!-- MO notes end -->
<!-- MDLZ notes start -->
  MDLZ (Kraft Foods Inc., NYSE: KFT, CIK 1103982; MDLZ is the series key and Yahoo's symbol), the hundred-and-thirty-first ticker, sits in
  `staging/retrospective/MDLZ` (2008-01-04 to 2026-12-18, 989 dates; 2012-10-05 refused). Fact sheet `retro/facts/MDLZ.json` from
  `retro/generators/mdlz/gen_mdlz.py`, builder `retro/build_mdlz.py`, engine `retro/templates/mdlz_engine.py.tmpl`. Diluted GAAP EPS from
  continuing operations; the EPS "excluding items" is shown only (it removes the 2004-2008 Restructuring Program's yearly costs). The P/E window
  runs from the listing (2001-06-13). "At least" guides are bounds with no field: the last numeric figure for the year stands, else the last full
  year's EPS. BASE takes the fiscal-year organic guide. Four vintages (the FY2006-FY2008 10-Ks and the recast 8-K of 2009-11-03) and three
  restatement 8-Ks. Yahoo's closes equal the 10-Ks' price tables for 2001-2008: no factor to 2009. The models print no later name, exchange or
  separation. Details and the class counts of each call: `retro/README.md`, "MDLZ". Its FINDINGS.md, SERIES.md and outcomes are hindsight only.
  2010-2013 (208 dates, `gen_mdlz_2010.py`): the company is Mondelēz International, Inc. (NASDAQ: MDLZ) from 2012-10-02. The grocery spin-off of that day is
  not a Yahoo factor ($14.173 as a dividend), so each annual figure carries its basis: the P/E window pairs each day's close with the EPS of the businesses
  the share held, and growth is measured inside one basis (earlier years scaled at FY09). FY08 and FY10 are left out on the basis without the grocery business
  (distorted). Operating or Adjusted EPS guides are shown only, so the last full year's GAAP EPS stands from 2010-02-16; that rule moves 95-103 of the 208
  classes. Details: `retro/README.md`, "MDLZ 2010-2013".
  2014-2017 (208 dates, `gen_mdlz_2014.py`): FY2015 is out of the EPS history (the $4.05 gain on the coffee business transactions in its $4.44: the mirror
  test), its own days leave the P/E window, and FY14's $1.28 stands to 2017-02-07. FY16 stays at $1.05 (0.54 times the EPS without the listed items). The Adjusted
  Operating Income margin guides are shown only (`op_margin`). ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope (`theme_reads`). Every date is RICH and
  AVOID. Details: `retro/README.md`, "MDLZ 2014-2017".
  2018-2021 (209 dates, `gen_mdlz_2018.py`): FY17-FY20 pass the one-off tests at GAAP ($1.91, $2.28, $2.65, $2.47), though the coffee stakes' gains and the Swiss tax
  benefit are in them (138 classes without them). Two 8-Ks restate EPS between 10-Ks (2018-10-17, 2020-07-10), the 8-K of 2018-04-13 is a vintage (operating income),
  and the FY20 outlook is `withdrawn` from 2020-04-29. No risk-factor heading names e-commerce, so the watch list is empty; EV and CRYPTO are read. 123 CHEAP, 65 FAIR,
  21 RICH; Adjusted EPS would move 185 classes. Details: `retro/README.md`, "MDLZ 2018-2021".
  2022-2026 (259 dates, `gen_mdlz_2022.py`): the 10-Ks give three statement years each and no filing restates EPS. FY21-FY25 pass the one-off tests at GAAP ($3.04, $1.96, $3.62,
  $3.42, $1.89), with derivative gains and losses of up to $0.83 a share in them (28 classes). GLP1 names snacks: in scope from 2023-08-08, on the watch list (text only) from the
  FY2023 10-K, the first to name weight-loss drugs; GENAI is out of scope. 136 CHEAP, 18 FAIR, 105 RICH, and the class follows the anchor: Adjusted EPS would move 110. The last date,
  2026-12-18, is RICH and AVOID. The builder refuses dates after `LAST_BUILT` (2026-12-18). Details: `retro/README.md`, "MDLZ 2022-2026".
<!-- MDLZ notes end -->
<!-- OR notes start -->
  OR (L'Oréal S.A., Euronext Paris: OR, Yahoo OR.PA, euros), the hundred-and-thirty-second ticker, sits in `staging/retrospective/OR` (2008-2026, 991 dates). No SEC filings;
  its own site reserves its content against AI training, so facts come from the AMF database, info-financiere.gouv.fr, the BALO and, for five releases, reprints on
  francebourse.com (`retro/generators/or/fetch_or.py`; README "OR"). EPS is diluted before non-recurrent items (€2.98, €3.36, €3.49 for 2006-2008; as reported €3.35, €4.38,
  €3.30); French GAAP to 2003, IFRS from 2004: that seam (-6.5%) sets BEAR on every date. BASE takes the year's like-for-like sales objective (7-8% for 2007; 6-8%, 6%,
  then 4% for 2008), in 2009 the latest quarter's like-for-like growth. Sales and results come in separate releases, six documents a year; the results signals hold
  the latest published half or year. The H1 2008 results release was not reached: 2007's results stand from 2008-08-29 to 2009-02-13 (no class moves).
  CHEAP 101, FAIR 1, RICH 3; BUY on all. A three-year window would move 23 classes, a five-year one 22, IFRS years only 18, EPS as reported 18.
  For the firewall, link `retro/.cache/OR.json` to `OR.PA.json` first. Next: the 2009 results of 2010-02-15 (INFO `CNS/2010/02/FCCNS025389_20100215.pdf`) and the
  2009 document (AMF D.10-0131); exchange gains and losses moved into gross margin in 2009.
  2010-2013 (209 dates, README "OR 2010-2013", `gen_or_2010.py`): EPS €3.42, €4.01, €4.32, €4.91 for 2009-2012 (as reported €3.07, €3.79, €4.08, €4.74), nothing restated. No objective in
  numbers, so BASE is the latest quarter's like-for-like growth throughout. CHEAP 117, FAIR 6, RICH 86 (RICH from 2012-07-27 on). A three-year window moves 123 classes, EPS as reported 119,
  a five-year one 93. Deals, buybacks and the higher dividend of registered holders are dated notes. Yahoo lacks 24 and 31 December of 2010 and 2012. CLOUD read: not named.
  Next: the releases of 2014-02-10 and 2014-02-11 (INFO `2014/02/FCCNS123208_20140210.pdf`, `FCCNS123215_20140211.pdf`), the 2013 document (AMF D.14-0136), ECOMMERCE.
  2014-2017 (209 dates, README "OR 2014-2017", `gen_or_2014.py`): RICH on all (AVOID 182, WATCHLIST 23, ACCUMULATE 4). EPS €5.13, €5.34, €6.18, €6.46 for 2013-2016, with recast vintages from the first release that
  prints each restated year: 2013 without Galderma €4.99 (sales 2014-04-14, EPS 2014-07-31), 2012 €4.73 (2015-02-12), 2016 without The Body Shop €6.41 (2017-07-27). EPS as reported moves 45 classes (2014's €8.39).
  Three releases of 2017 are on no register: reprints on bnains.org and francebourse.com. H2 2017 is measured without The Body Shop in either year. ECOMMERCE, STREAMING, ENERGY_TRANSITION read: none applies.
  Next: the 2017 annual results (February 2018), the 2017 document (AMF D.18-0124); look for reprints where the register has gaps.
  2018-2021 (209 dates, README "OR 2018-2021", `gen_or_2018.py`): RICH on all (AVOID 208, WATCHLIST 1). EPS €6.65, €7.08, €7.74, €7.30 for 2017-2020; 2015 without The Body Shop is €6.08 from 2018-02-08, nothing else is
  restated (IFRS 9, 15, 16 change no reported year). BASE is one quarter's like-for-like growth: -18.8% (Q2 2020) and +33.5% (Q2 2021) moved no class. A three-year window moves 9 classes, a five-year one 2. The dividend cut to
  €3.85 enters on 2020-05-25 (gazette). From July 2021 the Europe zone replaces Western Europe (`weu_name`). Two releases are read in English (government file server), three as reprints (bnains.org). EV, CRYPTO read: no.
  2022-2026 (259 dates, README "OR 2022-2026", `gen_or_2022.py`): RICH 150, CHEAP 82, FAIR 27 (2026-12-18: RICH, AVOID). EPS €8.82, €11.26, €12.08, €12.66, €12.71 for 2021-2025, nothing restated, every document on a register.
  BASE keeps the plain like-for-like rate; the "adjusted" one (IT order phasing, from 2024) is shown beside it (6 classes). The classes are fragile from September 2024: a three-year window moves 144, a five-year one 134, EPS as
  reported 47. Q1 2025 came out after the close before Good Friday, so it is dated 2025-04-22. GENAI, GLP1 read: neither applies. A later range starts from the 2026 annual results (February 2027).
<!-- OR notes end -->
<!-- HAL notes start -->
  HAL (Halliburton Company, NYSE: HAL, CIK 45012), the hundred-and-thirty-third ticker, sits in `staging/retrospective/HAL` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data
  batch on the SLB machinery (`build_hal.py`, `hal_engine.py.tmpl`, `retro/generators/hal/`). Prices as traded; the 2006 split is inside the window, so earlier per-share figures are halved in
  the sheet; KBR left by a share exchange in 2007, so no price factor. EPS is GAAP diluted from continuing operations; 1998 (a loss) is excluded, so history and window start with 1999; 2002 is
  the company's $0.445 before listed items. Recasts enter from the release that prints them (`restates`): 2006 without KBR ($2.07) on 2008-01-30, 2008 at $2.91 instead of $2.17 on 2009-04-22.
  No guide in numbers: the last full year's EPS stands and BASE takes the latest quarter's revenue growth. Signals: revenue in and outside North America and in total, the segment and the operating
  margin; rule T over 1997-2006 on the Energy Services Group (no KBR). The 8-Ks follow the releases by a day or more. CYCLICAL; no theme in scope; 11 later names join the anachronism list. CHEAP
  and BUY on all 105 dates; a three-year window moves 22 classes, a five-year one none. Any HAL profile or report in the repository is a 2026 analysis, never an input (retro/README.md, "HAL").
  2010-2013 (209 dates, README "HAL 2010-2013", `gen_hal_2010.py`): RICH 98, CHEAP 76, FAIR 35. EPS stays GAAP ($1.28, $1.97, $3.26, $2.78 for 2009-2012: no full-year figure without items is published), so the
  $300M Macondo charge stays in 2012 (13 classes, all in 2013) while the quarters use the company's figures without items; both margins do too, the year-ago one from Q3 2010 (`seg_prior_adj_m`, `corp_items_m`).
  The FY2009 10-K recasts 2005 and 2006 ($2.01, $2.04); 1999 leaves the window on 2010-01-28. The last full year's EPS as anchor flips CHEAP to RICH in a week in January 2010; a three-year window moves 35 classes, a
  five-year one 23. Dividend $0.125 from 2013-04-23. CLOUD read: does not apply. SandCastle, PermStim and Battle Red join the anachronism list. A later range starts with the Q4 2013 release (January 2014).
  2014-2017 (208 dates, README "HAL 2014-2017", `gen_hal_2014.py`): RICH 152, CHEAP 38, FAIR 18. From the Q4 2013 release the company publishes full years without items and the section's rule uses them ($3.00, $3.15, $4.02,
  $1.56 for 2012-2015; 72 classes against the reported figures). 2016 is a loss on that figure too ($(0.02)), so it leaves the history and the window (`eps_excluded`) and 2015's $1.56 stays the anchor through 2017. The year-ago
  quarter without items comes from its own release where no table prints it. The Baker Hughes purchase (2014-11-18 to 2016-05-04), an operational update and a guide for one quarter's EPS are display only (`notes`, `quarter_guide`).
  2018-2021 (209 dates, README "HAL 2018-2021", `gen_hal_2018.py`): RICH 123, CHEAP 61, FAIR 25. Full years stay the company's figures without items: $1.22, $1.90, $1.24, $0.65 for 2017-2020, though 2017, 2019 and 2020 are losses as
  reported (107 classes against the reported figures). 2016 stays out: the Q4 2017 release repeats $(0.02). The 2018 revenue standard recasts nothing; Q3 and Q4 2017 operating income is $8M and $4M higher in the 2018 releases (`RECAST`).
  Dividend $0.045 from 2020-07-24 (the 10-Q). A three-year window moves 84 classes, a five-year one 80, the last four quarters' EPS 62. EV and CRYPTO read: neither applies. EarthStar, InnerVue and ExpressFiber join the anachronism list.
  2022-2026 (259 dates to 2026-12-18, README "HAL 2022-2026", `gen_hal_2022.py`): CHEAP 168, RICH 50, FAIR 41. Full years stay the company's figures without items: $1.08, $2.15, $3.13, $2.99, $2.42 for 2021-2025 (113 classes against the
  reported figures). 2016 stays out until the FY2026 figures. The 10-Ks have no five-year table; the software upgrade (SAP S4) stays in, as the company keeps it. Dividend $0.12, $0.16 and $0.17 from the Q4 releases of 2022, 2023 and 2024.
  A three-year window moves 153 classes, a five-year one 101. The early outlook for 2027 (Q3 2026) is display only. GENAI and GLP1 read: neither applies. StrataStar, Hedron, Octiv, Sensori and HyperSteer join the anachronism list.
<!-- HAL notes end -->
<!-- OXY notes start -->
  OXY (Occidental Petroleum Corporation, NYSE: OXY, CIK 797468), the hundred-and-thirty-fourth ticker, sits in `staging/retrospective/OXY`
  (2008-01-04 to 2009-12-31, 105 dates, none refused). Its builder is `retro/build_oxy.py` (the COP builder), its sheet comes from
  `retro/generators/oxy/gen_oxy.py`. The 2-for-1 split of August 2006 lies inside the window; two later Yahoo factors are undone and named in no model.
  EPS is the company's per-share figure without significant items (core results: only one-offs on its lists). The history and P/E window start with
  FY1999 (1997 and 1998 fail the one-off tests, dollars only). 1999's $0.345 is the largest call: 18 classes if excluded, 57 on a later dollar figure.
  FY08's $8.95 anchors 2009. No guide is an input: the filed remarks' production and chemical earnings outlooks are display only; BASE takes net
  sales growth (44 classes on production). Signals: production, chemical net sales, net sales, core EPS, pre-tax margin. DURABLE. RICH 52, CHEAP 40,
  FAIR 13. Next: Q4 2009 and the FY2009 10-K; FY1999 leaves the ten years then, which moves BULL, XBULL and the window's top.
  Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (209 dates, README "OXY 2010-2013", `gen_oxy_2010.py`): RICH 155, FAIR 44, CHEAP 10. FY1999 left the history with the Q4 2009 release. Core EPS $3.78 (2009, $3.92 without
  Argentina from 2011-01-26), $5.72, $8.39, $7.09; no year excluded, no date refused. 2009's trough stands as 2010's earnings (52 RICH dates at 20-26x). A five-year P/E window moves 87 classes,
  GAAP EPS 27. Sales and projects are text (`deals`) until a filing restates the figures or the next 10-K. CLOUD read: out of scope. Next: the Q4 2013 release (2014-01-30), the FY2013 10-K
  (2014-03-03), the strategic review's separations, the Yahoo factor of 2014-12-01 (the builder refuses dates from there until it is encoded) and the themes from 2015.
  2014-2017 (208 dates from 2014-01-10, README "OXY 2014-2017", `gen_oxy_2014.py`): RICH 207, FAIR 1. California Resources (2014-12-01, Yahoo 1.042) and the shares kept (2016-02-25, 1.0017) are `distributions`: prices stay
  as traded, and EPS and net sales leave California from the Q4 2014 release. Core EPS $6.95 (2013, then $5.76), $4.83, $0.12; 2016 is a core loss, $(1.01), and excluded. The $0.12 stays by the rule and is the current EPS on
  100 dates (489-646x, RICH by construction; 31 classes if left out, 46 on a mean, 72 on GAAP). ENERGY_TRANSITION on the watch list from 2015-12-18; ECOMMERCE, STREAMING and CLOUD out of scope. DURABLE. Next: the Q4 2017
  release and the FY2017 10-K (the tax law of December 2017), EV and CRYPTO.
  2018-2021 (209 dates, README "OXY 2018-2021", `gen_oxy_2018.py`): CHEAP 126, RICH 51, FAIR 32. Core or adjusted EPS $0.89 (2017), $5.01, $1.45 (2019, GAAP $(1.22)); 2020 is a loss on the company's own $(3.91) and excluded, so
  $1.45 stands from 2020-02-28 to the end of 2021. From Q3 2019 the company's list also leaves out marks to market (25 classes if 2019 is left out, 6 at $1.60 with them in). FY2015's $0.12 keeps XBULL extreme (34 classes without it). Production
  is that of continuing operations from Q3 2019. Anadarko, its financing, the sales and the warrants of 2020-08-03 (no Yahoo factor) are text. Dividend $0.11 (2020-05-06), then $0.01. EV and CRYPTO out of scope, ENERGY_TRANSITION on the
  watch list, DURABLE. Next: the Q4 2021 release and the FY2021 10-K (a positive 2021 ends FY2019's stand), GENAI and GLP1.
  2022-2026 (259 dates to 2026-12-18, README "OXY 2022-2026", `gen_oxy_2022.py`): CHEAP 199, RICH 37, FAIR 23; the last date is RICH, AVOID. Adjusted EPS $2.55 (2021), $9.35, $3.70, $3.46, $2.21, all profits; 2025 is restated to $1.67 without
  OxyChem from 2026-05-06 (a print's `recast`; 16 classes if not). OxyChem, sold on 2026-01-02, leaves the figures with the Q4 2025 release: the chemical signal is n/r (BASE) on 44 dates. The Q4 2022 release repeats 2020's net sales in its 2021 columns;
  the year-ago quarter comes from the Q4 2021 release. CrownRock (2024-08-01) is text until the Q3 2024 print. GAAP EPS moves 147 classes, a five-year window 84, FY2015's $0.12 left out 48. GENAI and GLP1 out of scope, ENERGY_TRANSITION on the watch
  list, DURABLE. The section across all years is in FINDINGS.md (hindsight). Next: the Q4 2026 release and the FY2026 10-K.
<!-- OXY notes end -->
<!-- VLO notes start -->
  VLO (Valero Energy Corporation, NYSE: VLO, CIK 1035002), the hundred-and-thirty-fifth ticker, sits in `staging/retrospective/VLO` (2008-01-04 to
  2009-12-31, 105 dates, none refused; CHEAP 104, FAIR 1, tier BUY on all). Today's registrant trades from 1997-08-01, before the first P/E window starts.
  EPS is the company's own figure without special items where a filing gives the year (1998 $1.14 and 2003 $5.14 before the splits, 2004 $6.66,
  2005 $6.76, 2006 $8.30 then $8.02, 2007 $7.79, 2008 $5.42), GAAP otherwise. Two splits (2004-10-08, 2005-12-16) halve what was published before
  each; undo Yahoo's 2013 factor and keep it out of every fact and model. No guide of a year in numbers: the last year's EPS stands and BASE is the
  latest quarter's revenue growth less the acquisitions' share growth. Two EPS figures for a quarter (Q1 2008, Q2 2009) are text only. Signals:
  throughput volumes, throughput margin and operating expense per barrel, revenue, pre-tax margin as reported; the regions are text. Q3 2009 takes
  its 10-Q's figures from 2009-11-06. 1999's $0.0625 makes BEAR $0 and XBULL thousands of dollars, so the class says little. CYCLICAL. The builder
  refuses dates after 2026-12-18, guides, events and new themes until encoded. Method, checks and calls: retro/README.md, "VLO". FINDINGS.md and
  every outcome.json are hindsight.
  2010-2013 (209 dates to 2013-12-31, none refused; RICH 99, CHEAP 85, FAIR 25): FY2009 is a loss on the company's own figure ($0.10) and excluded with its days
  from 2010-01-28, so 2008's republished $5.35 stands until FY10's $1.62 (2011-01-27); 2010-2012 are GAAP ($1.62, $3.69, $3.75), no filing giving a figure without their items.
  Delaware City and Paulsboro leave the recast years as each filing prints them. The retail business (CST Brands) is a `distributions` record of 2013-05-02:
  prices as traded, and EPS and revenue to 2012 still hold it, because Valero recast nothing. CLOUD is out of scope. The Q3 2012 release met a closed
  exchange (2012-10-30) and counts from the 31st. The 10-Ks' price tables from 2009 give closes, not intraday extremes. The class follows the EPS anchor.
  2014-2017 (208 dates to 2017-12-29, none refused; RICH 201, FAIR 6, CHEAP 1): FY2013-FY2016 are the company's figures without special items from each Q4 release ($4.42, then
  $4.41; $6.68; $9.24; $3.72). The Aruba refinery leaves 2010-2012 with the FY2014 10-K of 2015-02-26 ($2.07, $4.11, $5.61, GAAP); 2009 stays out. BASE is negative from the Q3 2014
  to the Q3 2016 print, because revenue follows the oil price. ENERGY_TRANSITION is on the watch list from 2015-12-18 (its scope names refining; text only); ECOMMERCE and STREAMING are
  out of scope. Inventory write-downs stay in the pre-tax margin and out of EPS. The VLP segment (2017) is text until a 10-K gives a year with it. Start the build on 2014-01-06.
  2018-2021 (209 dates to 2021-12-31, none refused; RICH 172, CHEAP 30, FAIR 7): 2017-2019 are the company's figures without special items ($4.96, without the tax-law benefit; $7.37, then $7.55 from 2020-01-30;
  $5.70). FY2020 is a loss on the company's own figure ($3.12) and excluded from 2021-01-28, so 2019's $5.70 stands through 2021. The 23 CHEAP dates from 2021-07-30 are an artefact: BASE takes a quarter's +167% and +87% revenue
  rebound. 2008 leaves with the FY2018 10-K, 2009 with FY2019's. VLP has no revenue from customers, so no bridge line; renewable diesel has one from the FY2019 10-K. ENERGY_TRANSITION is not re-filed after 2020-08-31. EV is on the
  watch list from the FY2020 10-K (2021-02-23), CRYPTO out of scope. The 8-K of 2020-04-13 gives Q1 2020 in dollars only and feeds nothing.
  2022-2026 (259 dates to 2026-12-18, the last complete week, none refused; RICH 141, CHEAP 108, FAIR 10; last date RICH, AVOID): the company's figures without special items, $2.81, $29.16, $24.90 (then $24.96 from 2025-01-30), $8.48,
  $10.61. FY2020 never returns: no filing gives it a profit. The class turns with the last full year's EPS (CHEAP from 2023-01-27, RICH from 2025-01-31); on the four latest quarters 84 classes would differ, the last date among them. From
  the FY2021 10-K each vintage has three years of its own. The 2025 impairment of the California refineries is out of EPS and in the Q1 2025 margin; Benicia's end and the agreed Houston purchase are text. GENAI and GLP1 are out of scope (the 10-Ks
  from FY2023 name artificial intelligence as a user of electricity). ENERGY_TRANSITION and EV stay on the watch list. The series is complete: 990 dates from 2008-01-04, closed in FINDINGS.md; an extension starts with the Q4 2026 release.
<!-- VLO notes end -->
<!-- MPC notes start -->
  MPC (Marathon Petroleum Corporation, NYSE: MPC, CIK 1510295), the hundred-and-thirty-sixth ticker, sits in `staging/retrospective/MPC`
  (2011-09-23 to 2013-12-31, 120 dates: RICH 82, FAIR 21, CHEAP 17; 194 earlier weekly dates from 2008 refused, see its GATE.md). Spun off from
  Marathon Oil; regular-way trading from 2011-07-01 (when-issued days not read). The first date rests on the S-4 of 2011-09-21, whose selected data
  prints 2006-2010 EPS on the distributed shares; the Form 10's pro forma EPS is unused. EPS is the company's adjusted figure once published for a
  whole year (2010 $1.87, 2011 $6.72, 2012 $9.79), GAAP before. No guide in numbers: the last year's EPS stands and BASE is the latest quarter's
  reported revenue growth. The 2009 trough sets BEAR (-63%/yr): leaving 2006-2009 out moves 91 classes. The Galveston Bay purchase is in 2013's
  growth as reported (15 classes). Yahoo's 2015 split is undone by the builder and named in no model; encode it for 2014-2017. CYCLICAL. Keep
  Marathon Oil's facts and prices out. Method, checks and calls: retro/README.md, "MPC". FINDINGS.md and every outcome.json are hindsight.
  2014-2017 (2014-01-10 to 2017-12-29, 208 dates: RICH 190, FAIR 18; none refused), built by `gen_mpc_1417.py`: the two-for-one split of 2015-06-11
  is a `splits` record and halves every per-share fact published before it; EPS is adjusted for 2013 ($6.84) and GAAP from 2014 ($4.39, $5.26,
  $2.21 on the split basis), because no later release publishes an adjusted figure; Hess's retail operations and MarkWest are in the growth rates
  as reported (0 classes). Leaving 2006-2009 out moves 116 classes. ENERGY_TRANSITION is on the watch list from 2015-12-18; ECOMMERCE is read as
  out of scope. Details: retro/README.md, "MPC 2014-2017".
  2018-2021 (2018-01-05 to 2021-12-31, 209 dates: CHEAP 119, RICH 60, FAIR 30; none refused), built by `gen_mpc_1821.py`: 2017 GAAP $6.70 with the tax
  law's $2.93 in it (52 classes), 2018 $5.28 then adjusted $6.78 and 2019 adjusted $4.94 from 2020-01-29, 2020 a loss on both figures and left out, so
  $4.94 stands to the end. BASE is reported revenue growth, with Andeavor (from Q4 2018) and 2021's rebound in it (+144%/yr): read the CHEAP dates of
  2019 and late 2021 with care. Speedway is discontinued from 2020-11-02 and sold 2021-05-14 (volumes n/r). EV is on the watch list from 2020-01-03.
  Never build a weekly range across the end of 2013. Details: retro/README.md, "MPC 2018-2021".
  2022-2026 (2022-01-07 to 2026-12-18, 259 dates: RICH 150, CHEAP 108, FAIR 1; none refused; the last range), built by `gen_mpc_2226.py`: adjusted EPS in every
  year from 2021 ($2.45 without the Speedway gain, GAAP $15.24: 62 classes; then $26.16, $23.63, $9.51, $10.70), 2020 still left out. No guide, so the class
  follows the age of last year's EPS: RICH in 2022 on $2.45, CHEAP in 2023-2024 on the best two years, RICH since February 2025. Speedway volumes n/r on every
  date; a renewable diesel segment from Q4 2024; GENAI and GLP1 out of scope. Last date: RICH, AVOID. Details: retro/README.md, "MPC 2022-2026".
<!-- MPC notes end -->
<!-- ENI notes start -->
  ENI (Eni S.p.A., Borsa Italiana: ENI, Yahoo ENI.MI, euros, CIK 1002242), the hundred-and-thirty-seventh ticker, sits in `staging/retrospective/ENI`
  (2008-01-04 to 2009-12-30, 105 dates, none refused): the CVX rules on Milan trading days (`build_eni.py`, `eni_engine.py.tmpl`, `retro/generators/eni/`).
  A release counts from its own dateline, not from the 6-K that collects it; five Friday releases meet that day's close on the company's own words. The FY2001 20-F is
  on paper at EDGAR and read from a university archive. EPS is reported net profit per share: the adjusted figure also removes inventory holding gains, which
  recur. Ten years across Italian GAAP (to 2003) and IFRS, as Eni prints them; no year excluded (2001 holds a €1,994M disposal gain). No guide of
  earnings, sales or margin: the last full year stands, BASE is the quarter's reported sales growth, production outlooks are text. Signals: production, natural
  gas sales, revenue, refining throughputs, pre-tax margin. CYCLICAL, no live theme; CHEAP 80, RICH 17, FAIR 8. Adjusted EPS moves 15 classes, IFRS
  years only 16, BASE on production 23. The firewall needs the link `retro/.cache/ENI.json` to ENI.MI.json. The builder refuses events, splits, renames and
  other live themes until encoded. `eni_signal_model.py` is a 2026 analysis, never an input (retro/README.md, "ENI").
  2010-2013 (209 dates to 2013-12-30, none refused; `gen_eni_2010.py`): from the Q2 2012 release Snam is a discontinued operation, and sales, margins and EPS are those of
  continuing operations (FY2012 €1.16; €2.15 in total, 1 class). The Board's March statements change the Q4 releases' year (`recasts`; FY2009 €1.27 to €1.21). Production
  growth is the company's row net of new gas conversion rates. Matters are text only; CLOUD is out of scope. RICH 121, FAIR 71, CHEAP 17: the EPS anchor falls in
  February 2010 and February 2013. BASE on production moves 83 classes, adjusted EPS 49. The next session needs readings of ECOMMERCE, STREAMING and ENERGY_TRANSITION.
  2014-2017 (208 dates, 2014-01-10 to 2017-12-29, none refused; `gen_eni_2014.py`): FY2014 (special items above the profit), FY2015 and FY2016 (losses) are excluded, so earnings
  of 2013 or 2014 anchor every date from 2014-02-14: €1.42, €0.96 once Saipem and Versalis are discontinued, €0.48 from the 20-F for FY2016, on whose figures FY2014 passes the
  test and returns (41 classes: 35 CHEAP, 6 FAIR if it stayed out). RICH on all 208 dates, AVOID on all. Exploration on the successful-effort method from 2016.
  ENERGY_TRANSITION is on the watch list from 2015-12-18; ECOMMERCE and STREAMING are out of scope. The builder stops when an excluded year would leave the ten. Next: EV,
  CRYPTO and the energy transition's market-pricing date.
  2018-2021 (209 dates, 2018-01-05 to 2021-12-30, none refused; `gen_eni_2018.py`): FY2019 (€0.04, special items above the profit) and FY2020 (a loss with and without them) are excluded, so FY2018's €1.15 anchors
  2019-03-15 to the end of 2021. FY2015 stays out: two rows of the 20-F for FY2017 would leave a derived €0.01 (59 classes). RICH 143, CHEAP 53, FAIR 13; CHEAP from 2021-02-19, on sales growth of up to +99.8% in BASE from
  2021-07-30 (an artefact of the no-guide rule). Refining throughputs of Q1 and Q2 2020 are the releases' comparison without ADNOC Refining (14 classes). From 2020-07-31 the dividend is the €0.36 floor, from 2021-07-30 €0.86, each
  stated by a release. EV is on the watch list from 2020-01-03, CRYPTO out of scope, ENERGY_TRANSITION not re-filed. From the FY2025 history an excluded year (2015) leaves the ten: the builder stops there.
  2022-2026 (259 dates, 2022-01-07 to 2026-12-18, none refused; `gen_eni_2022.py`): FY2021 to FY2025 pass the one-off test (FY2024 nearest: items 89% of the profit, 1 class) and FY2015 leaves the ten years with the FY2025 history.
  CHEAP 111 (all of 2022 and 2023), FAIR 34, RICH 114 (one date in April 2024, then every date from 2024-10-25); the last date is RICH, AVOID. The company's adjusted EPS moves 105 classes, mostly away from RICH. On 51 dates of 2023-2024 the history has no two-year run and XBULL
  is BULL's rate (`eni2_engine.py.tmpl`). The dividend changes with each May meeting's resolution; the €0.46 extraordinary one of 2026 is no part of it. From the Q1 2026 release Plenitude is a discontinued operation, while FY2025's EPS stands with
  it. GENAI and GLP1 are out of scope. The Q4 2026 release will restate FY2025 without Plenitude, a loss on nine months' figures: decide its exclusion then.
<!-- ENI notes end -->
<!-- SHEL notes start -->
  SHEL (Royal Dutch Shell plc, Class A ADR, NYSE: RDS.A on these dates; CIK 1306965, before 2005 Royal Dutch Petroleum, CIK 85486), the
  hundred-and-thirty-eighth ticker, sits in `staging/retrospective/SHEL` (2008-01-04 to 2009-12-31, 105 dates, none refused). SHEL is the series
  key only; models print `LISTED_SYMBOL`. Every per-share fact is on the ADR (two ordinary shares; one Royal Dutch New York share), and the 20-Fs'
  New York price tables prove Yahoo's closes on both sides of the unification. The CVX machinery (`build_shel.py`, `shel_engine.py.tmpl`,
  `retro/generators/shel/`). EPS is diluted from continuing operations: US GAAP 1999-2003, IFRS from 2004; 1999 and 2000 are 60% of the Group's
  dollars over Royal Dutch's shares; 1998 is excluded, so history and window start in 1999. Current-cost-of-supplies EPS and identified items are
  shown only. No numeric guide: the last full year's EPS stands and BASE takes the quarter's revenue growth. Dividend: the latest declaration x 4.
  DURABLE (the 20-Fs' wording), no live theme. CHEAP and BUY on all 105 dates, resting on the long window: five years of prices, or IFRS years
  only, would move 39-40 classes. Three later names in the anachronism list. **2010-2013** (`gen_shel_2010.py`, 209 dates to
  2013-12-31, none refused): same encodings. EPS $4.08, $6.56, $9.94, $8.48. The history is cut to ten years at each Q4 release (1999 left on 2010-02-04).
  2012 stays as first reported (the revised IAS 19 restates only quarters). Deals are text only (`company_matters`); CLOUD out of scope.
  CHEAP 132, RICH 53, FAIR 24: BASE follows one quarter's revenue growth and often sets BULL too; IFRS years only would move 109 classes.
  For 2014-2017 see the end of the README part "SHEL 2010-2013".
  **2014-2017** (`gen_shel_2014.py`, 208 dates, 2014-01-10 to 2017-12-29, none refused): same encodings. EPS $5.20, $4.72, FY2015 excluded as distorted
  ($6.8B of identified items against $1.9B of income), $1.16. 2012 is $8.52 from 2014-01-30 (revised IAS 19). The Q4 2014 release was corrected on 2015-01-30 and
  2015-02-02 (`corrected` in the print). BG and the other deals are text only; ENERGY_TRANSITION on the watch list from 2015-12-18, ECOMMERCE and STREAMING out of
  scope. RICH and AVOID on all 208 dates: the EPS history falls, so BULL lies below the price. Excluding 2016 too would move 24 classes. Build in one --weekly call (a
  build by calendar year adds 2014-12-31). For 2018-2021 see the end of the README part "SHEL 2014-2017".
  **2018-2021** (`gen_shel_2018.py`, 209 dates, 2018-01-05 to 2021-12-31, none refused): same encodings. EPS $3.12, $5.60, $3.90; FY2020 excluded as a loss (the company's
  $1.24 is on the current-cost basis; taking it would move 29 classes), 2015 still out. Contracts reported net from 2020 cut that year's revenue growth, kept as reported (8 classes). The Q2 2019
  report was filed after the close on 2019-08-02 and counts from 2019-08-05. EV on the watch list from 2020-01-03, CRYPTO out, nothing re-filed on 2020-08-31. CHEAP 104, RICH 72, FAIR 33, and fragile:
  the CHEAP and BUY from 2021-07-30 is BASE at +84%/yr on one rebound quarter. Build in one
  --weekly call. Scoring adds the $0.48 dividend of 2022-02-17 that Yahoo lacks (`add_unlisted_dividend`). For 2022-2026 see the end of the README part "SHEL 2018-2021".
  **2022-2026** (`gen_shel_2022.py`, 259 dates, 2022-01-07 to 2026-12-18, none refused; the last range): same encodings. Shell plc from 2022-01-24, symbol SHEL from 2022-02-01 (`company_names`, `listings`).
  EPS $5.14, $11.42, $5.70, $5.06, $6.00, none excluded; 2020 stays out, 2015 leaves with FY2025. Oil products sales have no total from the Q1 2024 release: "n/r", BASE, `shel2_engine.py.tmpl` (138 dates; Marketing volumes instead would move 6
  classes, the last date's among them). 2025-05-02 is a release day (public before the open). ARC Resources and other deals are text only; GENAI and GLP1 out of scope. CHEAP 137, FAIR 88, RICH 34:
  firm in 2022-2023, fragile from 2024. Last date CHEAP and ACCUMULATE. Build in one --weekly call; FINDINGS.md closes with the section across all years.
<!-- SHEL notes end -->
<!-- NOT notes start -->
  NOT (Novartis AG, NYSE: NVS, CIK 1114448; NOT is its Xetra symbol, the series key only), the hundred-and-thirty-ninth ticker, sits in
  `staging/retrospective/NOT` (2008-01-04 to 2026-12-18): 990 weekly dates, none refused. The US line in dollars, one ADS to one share; the ADS split
  of 2000-05-11 has its `splits` record, the 2001 split of the Swiss share changed the ratio only, and Yahoo's later factor is undone. AZN machinery
  (`build_not.py`, `not_engine.py.tmpl`, `retro/generators/not/`). EPS is diluted IFRS EPS of continuing operations (2006 $2.88, 2007 $2.80, 2008 $3.56);
  adjusted or core EPS also removes recurring amortization and is shown only. No EPS figure or sales growth is guided in numbers, so the last full
  year's EPS stands and BASE is the latest quarter's growth in local currencies. History and P/E window from 1999, the first year in dollars.
  Releases count from their own dateline, not the later 6-K. DURABLE, no live theme; 41 later product names in the anachronism list. CHEAP 88, FAIR 12,
  RICH 5; a five-year P/E window moves 35 classes, the largest call. For the firewall, link `retro/.cache/NOT.json` to `NVS.json` first
  (retro/README.md, "NOT"). FINDINGS.md and outcome.json are hindsight.
  2010-2013 (`gen_not_2010.py`, 209 dates; the counts above are 2008-2009's): EPS $3.69, $4.26, $3.78, $3.89 as reported, core EPS shown only. Sales "in line
  with" the year before are a figure, 0% (2012, and 2013 to the Q1 release); other outlooks are words. Alcon (from 2010-08-25) stays in growth. The Q2-Q4 2011
  releases print no regions: both signals "n/r", scored BASE. IAS 19 restates the 2012 quarters only. CLOUD out of scope. CHEAP 128, FAIR 1, RICH 80;
  core EPS moves 44 classes, a five-year window 41.
  2014-2017 (`gen_not_2014.py`, 208 dates): EPS $3.70, $4.31, $2.88, $2.80 as reported, continuing operations. IAS 19 restates 2011-2012 (FY2013 20-F); Vaccines, OTC
  and Animal Health leave the prints with the Q2 2014 release and 2010-2013 with the FY2014 20-F. "Broadly in line with" is 0% (2016, 2017). The FY2016 statements are
  in the annual report 6-K (NT55). ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope. RICH and AVOID on all 208 dates; only the Group's total EPS, with the 2015
  disposal gains, moves classes (52).
  2018-2021 (`gen_not_2018.py`, 209 dates): EPS $3.25, $5.38, $3.08, $3.52 as reported, continuing operations. 2018 keeps the $5.7 billion gain on the GSK joint venture (below the one-off
  test's limit of 2). The Alcon spin-off (2019-04-09) is a `distributions` record: prices as traded, Yahoo's factor undone. Alcon leaves the prints with the Q1 2019 release and 2015-2018
  with the FY2019 20-F. All outlooks in words from 2018-01-25. EV and CRYPTO out of scope; the Roche share sale adds nothing before a results release holds it. RICH 167, CHEAP 33, FAIR 9:
  every CHEAP and FAIR date is in 2019-04-12 to 2020-01-24 and turns RICH without the joint-venture gain.
  2022-2026 (`gen_not_2022.py`, 259 dates): 2021 ($10.63) is excluded, as the $14.6 billion gain on the Roche shares exceeds the year's income without it: 2020's $3.52 stands for 2022, then $3.17, $4.10,
  $5.87, $7.15 as reported. The Sandoz spin-off (2023-10-04) is a `distributions` record with a null `yahoo_ratio` (Yahoo lists no factor, closes as traded). Sandoz leaves the prints with the Q3 2023
  release and 2021-2022 with the FY2023 20-F; from then the bridge uses therapeutic areas. All outlooks in words. The Q4 2024 release came on a Friday before the open, so 2025-01-31 uses it. GENAI and GLP1
  out of scope. RICH 178, FAIR 44, CHEAP 37 (CHEAP only in 2025); 2021 kept as reported moves 86 classes, 2018 without its gain 48. For scoring alone, `fetch_prices` adds the Sandoz distribution
  ($5.304 per ADS) that Yahoo leaves out.
<!-- NOT notes end -->
<!-- RHO notes start -->
  RHO (Roche Holding Ltd, the bearer share on SIX, Yahoo RO.SW, francs): 2008-2026. 2008-2009: 79 dates built, 26 refused (README "RHO", `gen_rho.py`, `build_rho.py`). No SEC reports: KU Leuven's copies
  of the annual reports, reprinted releases (worldpharmanews.com, pharmanews.eu, swiss-press.com), two files of assets.cwp.roche.com, tender offer exhibits on EDGAR. Never assets.roche.com (ai-train=no),
  annualreports.com's PDFs or yumpu.com. Refused: 2008-04-18 to 07-18 (Q1 2008 sales not reached) and 2009-07-24 to 10-09 (H1 2009 results not reached); the gate is `unreached_prints` in the sheet.
  EPS is diluted before the one-offs the company lists, amortisation kept: CHF 9.03, 11.16, 10.28 for 2006-2008, ten years back to 1997; Core EPS is not used. BASE is the latest growth in local currencies,
  for the months of the year so far, as every outlook is words. Results stand at the last ones reached, named so. CHEAP and BUY on all 79; no single call moves a class, a three-year window with every
  signal at BEAR and BASE at 0% moves 34. The bearer share's premium over the non-voting line (55% to 82% in 1997-2002) lifts the medians. Yahoo scales closes before 2000-06-08 by 0.97275 (Givaudan) without
  listing it, and repeats closes on holidays: `load_series` in the builder corrects both.
  2010-2013: 209 dates, none refused (README "RHO 2010-2013", `gen_rho_2010.py`). The company drops EPS "before exceptional items" after 2009: EPS is Core EPS with the amortisation column of its own table put back,
  CHF 11.81, 12.30, 11.90, 13.21 for 2009-2012; 2012 restated to 13.08 on 2013-03-21 (IAS 19). CLOUD read, does not apply. CHEAP on all 209, BUY on 208. The class rests on the ten-year window: a five-year one moves 100
  dates, EPS as reported 34, the non-voting line 12, impairments kept 7. New sources: vanslingerlandt.com (finance reports), marktpuls.ch, assets.cwp.roche.com/imported/en/med-cor-DATE-e.pdf (from 2011, figures only).
  2014-2017: 208 dates, none refused (README "RHO 2014-2017", `gen_rho_2014.py`). EPS as before: CHF 13.88, 13.75, 12.51, 13.49 for 2013-2016. The half-year 2015 results stand at the full year 2014: the release gives no
  amortisation and the report was not reached. CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION read, none applies. CHEAP on 11, FAIR on 10, RICH on 187 (every date from 2015-02-20): the high multiples of 2004-2007 leave the
  window, the price does not move much. A five-year window moves 21 dates, EPS as reported 21, the non-voting line 21, Core EPS 14. New source: www.roche.com's releases (from 2016 on).
  2018-2021: 209 dates, none refused (README "RHO 2018-2021", `gen_rho_2018.py`). EPS as before: CHF 13.99, 16.86, 18.57, 17.70 for 2017-2020; the lower US tax stays in. The half-year 2019 results stand at the full year 2018 (report not
  reached). Six themes read (EV and CRYPTO new), none applies. The repurchase from Novartis (4 November 2021) is text only: no share count of the range leaves the shares out. CHEAP on 4, FAIR on 32, RICH on 173 (every date from
  2020-04-03). The 36 dates off RICH sit near the median and most changes of basis move them; a five-year window moves 83, to spring 2020. The Finance and Half-Year Reports are on assets.cwp.roche.com (search limited to that host).
  2022-2026: 207 dates, 52 refused (README "RHO 2022-2026", `gen_rho_2022.py`): 2024-02-02 to 2025-01-24, because the amortisation of 2023 is in no permitted document before the Finance Report 2024. EPS as before: CHF 18.25, 19.25, 17.74, 17.90,
  18.77 for 2021-2025. Eight themes read (GENAI and GLP1 new), none applies. CHEAP on 61, FAIR on 5, RICH on 141 (every date from 2025-11-14). The CHEAP dates rest on impairments staying out of EPS (as reported 62 classes move). The repurchase enters the count
  with the 2022 results. Yahoo's 10.799 of March 2026 is right: CHF 9.80 and CHF 0.999 of par value repaid. New sources: otcmarkets.com and via.ritzau.dk (the company's own files), pdf.dfcfw.com. Complete to 2026-12-18.
<!-- RHO notes end -->
<!-- TSLA notes start -->
  TSLA (Tesla Motors, Inc., from 2017-02-01 Tesla, Inc., Nasdaq: TSLA, CIK 1318605), the hundred-and-forty-first ticker: 2008-2021 requested,
  49 dates built (2021-01-29 to 2021-12-31), 682 refused (`GATE.md`): no close before 2010-06-29 and every full year to FY2019 a loss per share.
  The Q4 2020 update prints the first positive year (FY2020 GAAP $0.64). Positive non-GAAP years (2013, 2014, 2019) add back stock-based
  compensation, so they anchor nothing (362 more dates otherwise, the deciding call). One year of history: the bounds rules apply. No guide in
  numbers (the 50% average delivery growth has no field), so BASE is the latest quarter's revenue growth. Signals: deliveries, automotive gross
  margin, revenue, operating expense gap, operating margin. The updates' tables are images, transcribed and asserted against the 10-Qs and 10-K.
  DURABLE; EV on the watch list as beneficiary; bitcoin text only. RICH 18, FAIR 25, CHEAP 6, at 908x to 1,910x earnings: read the
  README's caution. Extend with `gen_tsla_2226.py`; the builder stops at the next split until it is encoded (retro/README.md, "TSLA").
  2022-2026 (`gen_tsla_2226.py`): 259 dates, none refused. The three-for-one split of 2022-08-25 is on on_basis(). GAAP EPS in every year: FY2023's
  $5,927M tax benefit is under the year's income without it, so it stays (33 classes if excluded). No guide in numbers; vehicle counts have no field.
  Tables are images to Q1 2023, text after. GENAI joins EV on the watch list (autonomy is Tesla's own product). CHEAP 148, FAIR 17, RICH 94; BUY 209:
  the tiers rest on an uncapped EPS CAGR from FY2020's $0.21 (42 classes, 87 tiers without it), so read them with care. Last date RICH / WATCHLIST.
<!-- TSLA notes end -->
<!-- HD notes start -->
  HD (The Home Depot, Inc., NYSE: HD, CIK 354950), the hundred-and-forty-second ticker, sits in `staging/retrospective/HD` (2008-01-04 to 2009-12-31, 105 dates,
  none refused). Its builder is `retro/build_hd.py` (LOW's signal layout, a Sunday fiscal calendar), its sheet comes from `retro/generators/hd/gen_hd.py`. HD Supply, sold in
  August 2007, stays in the FY2006 vintage as filed; the Q4 FY07 release restates fiscal 2006 to $2.55 and the FY2007 10-K carries 2003 on without it. Percent-change guides
  become dollars on the figure they are measured from; the operating margin guides of 2007 and 2008 are the guided step. EPS and margins leave out the charges the company sets
  apart (fiscal 2008 $1.78, reported $1.37); fiscal 2009's guide is GAAP ($1.27) until the adjusted one of 2009-08-18. Inventory growth is n/r for Q3 and Q4 FY07.
  CHEAP 62, FAIR 11, RICH 32; BUY on 94. A five-year P/E window moves 67 classes, no encoding choice more than 7. Next: Q4 FY09 and the FY2009 10-K
  (from 2010-03-26). Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (209 dates, 2010-01-08 to 2013-12-31, none refused; `gen_hd_2010.py` appends to the sheet). EPS stays the company's figure without its one-offs (2009 $1.66, 2010 $2.03,
  2012 $3.10); the guides are GAAP except the Q3 FY12 release's adjusted $3.03. Fiscal 2010's margin guide is a level (8%), stepped from the reported 7.26%. The 10-year summary ends
  with the FY2009 10-K. Fiscal 2012 has 53 weeks: its sales guides stand as published. CLOUD read: the word is in no filing. CHEAP 18, FAIR 46, RICH 145; BUY 13; RICH and AVOID on every
  date from 2012-06-08. No guided margin step moves 47 classes, the step's base 8. Next: Q4 FY13 (2014-02-25) and the FY2013 10-K (from 2014-03-28).
  2014-2017 (208 dates, 2014-01-10 to 2017-12-29, none refused; `gen_hd_2014.py`). EPS as reported (2014 $4.71, 2015 $5.46, 2016 $6.45): the HD Supply gains and data breach costs have a published size, no
  adjusted year. Guides are GAAP; the ranges of 2015 and early 2016 take their midpoint. The breach 8-K of 2014-09-18 is a guide, the recast 8-K of 2015-08-25 a vintage (`events_from`). ECOMMERCE on the watch
  list from 2015-01-02 in each 10-K's words. RICH 204, FAIR 4; AVOID 192, WATCHLIST 16. A five-year P/E window moves 39 classes, no other encoding choice more than 5. Next: Q4 FY17 and the FY2017 10-K.
  2018-2021 (209 dates, 2018-01-05 to 2021-12-31, none refused; `gen_hd_2018.py`). EPS as reported (2017 $7.29, 2018 $9.73 with a 53rd week, 2019 $10.25, 2020 $11.94). Margin guides are levels (14.5, 14.4, 14.0%). The fiscal 2020 guide is
  suspended on 2020-05-19 (`withdrawn`), fiscal 2021 has words only: the last full year's EPS stands and BASE takes the latest quarter's sales growth, up to +37%/yr. The 2018 quarters' margins compare with the releases' pro forma year-ago
  quarter on ASU 2014-09. HD Supply is named from 2020-11-17. ECOMMERCE stays on the watch list; EV and CRYPTO are not recorded. CHEAP 60, FAIR 24, RICH 125; BUY 64. A five-year P/E window moves 51 classes, no growth assumed without a
  guide 33, the February 2021 words read as a guide 18. Next: Q4 FY21 and the FY2021 10-K.
  2022-2026 (259 dates, 2022-01-07 to 2026-12-18, none refused; `gen_hd_2022.py`; the last range). EPS as reported (2021 $15.53, 2022 $16.69, 2023 $15.11, 2024 $14.91 with a 53rd week, 2025 $14.23): the company's adjusted figures from 2024-08-13 leave out
  only the amortization of acquired intangibles, which recurs. No five-year summary from the FY2021 10-K: its own three years, older ones from the last 10-K that reports them. Guides are percent changes in EPS turned into dollars; fiscal 2022's EPS is
  guided in words only, so $15.53 stands; "approximately flat" is 0%. SRS Distribution enters 2024-05-14, GMS Inc. 2025-08-19, beside the next print. GENAI and GLP1 are out of scope. CHEAP 51, FAIR 6, RICH 202; BUY 98; every date of 2024 and 2025 is
  RICH; 2026-12-18 is RICH, WATCHLIST. A five-year P/E window moves 13 classes, the words read as figures 15, adjusted EPS 2. Complete to 2026-12-18.
<!-- HD notes end -->
<!-- MCD notes start -->
  MCD (McDonald's Corporation, NYSE: MCD, CIK 63908), the hundred-and-forty-third ticker, sits in `staging/retrospective/MCD` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data
  batch from the filings. `retro/build_mcd.py`, `retro/templates/mcd_engine.py.tmpl`, `retro/facts/MCD.json`; `retro/generators/mcd/` regenerates the sheet and holds the controls and sensitivities.
  EPS is diluted, from continuing operations; 1998, 2001, 2002 and 2007 take the company's own figure without one-off items (2007 $3.23, not $1.93: the largest call, 52 classes). 2003-2006 and 2008 stay as
  reported, because the filings give only the size of each item. No release guides EPS, revenue or a margin, so the last full year's EPS stands and BASE is the latest quarter's revenue growth excluding currency,
  which refranchising lowers. Signals: comparable sales, Company-operated margin, revenue and Systemwide sales growth excluding currency, operating margin. The monthly sales releases (8-K) are neither prints
  nor signals; three that speak of a quarter's earnings are shown as text. DURABLE, risk 2, no live theme. The split of 1999-03-08 precedes every per-share source, so nothing is restated.
  CHEAP 81, FAIR 20, RICH 4: RICH only in January 2008, while 2006's $2.30 was the anchor. Details, sensitivities and notes for 2010-2013: retro/README.md, "MCD".
  **2010-2013** (209 dates, none refused; `gen_mcd_2010.py`): EPS as reported in every new year ($4.11, $4.58, $5.27, $5.36), because no filing prints a figure without the listed items; still no guide in
  numbers; three outlook sentences on results as a whole are text; CLOUD is out of scope. RICH 130, FAIR 48, CHEAP 31. Every date from 2012-07-24 is RICH, while 25 dates of 2013 are BUY on the legacy tier: the
  FY2012 10-K drops 2002, so BEAR turns flat. Last year's EPS as the anchor lifts the P/E of a growing company (47 classes). Details: retro/README.md, "MCD 2010-2013".
  **2014-2017** (208 dates, none refused; `gen_mcd_2014.py`): EPS as reported in every new year ($5.55, $4.82, $4.80, $5.44): the filings give 2014's $0.54 and 2015's $0.18 of one-offs in sizes and growth rates, not
  in an EPS. Still no guide in numbers; the 2016 targets (Systemwide sales, operating income) are text. The 8-K of 2015-09-18 recasts the segments and is a vintage for the bridge only. ECOMMERCE, STREAMING and
  ENERGY_TRANSITION are out of scope. RICH on all 208 dates; AVOID 154, BUY 34 (all in 2014), ACCUMULATE 12, WATCHLIST 8. BASE turns negative in late 2014 and late 2017, because selling restaurants cuts revenue.
  Details: retro/README.md, "MCD 2014-2017".
  **2018-2021** (209 dates, none refused; `gen_mcd_2018.py`): from 2017 EPS is the company's own figure without one-off items ($6.66, $7.90, $7.84, $6.05); 2016 stays at $5.44, as no filing prints one for it. The 8-K of
  2019-02-25 recasts the segments (bridge only); "Other revenues" joins total revenues in 2020. The 2020 outlook is withdrawn on 2020-04-08; the 2021 outlook gives growth and margin in words, so there is still no guide in
  numbers. EV and CRYPTO are out of scope. RICH 206, FAIR 2, CHEAP 1 (2020-03-20); AVOID 196. 2020 stays in the history and anchors 2021 (34-44x), and Q2 2021's +49% enters BASE without a cap: those 13 dates are the
  least reliable. Details: retro/README.md, "MCD 2018-2021".
  **2022-2026** (259 dates, none refused, complete to 2026-12-18; `gen_mcd_2022.py`): EPS without one-off items ($9.28, $10.10, $11.94, $11.72, $12.20). The 2023 outlook gives the operating margin as a level ("about 45%", then 46%
  and 47% without restructuring charges), the first guided margin step; other years' margins stay words. The 8-K of 2022-05-16 (Russia) updates the 2022 outlook. The quarters' margin leaves out listed items from Q1 2022; whole millions from 2024.
  GLP1 is on the watch list from 2026-02-12, the first filing that names weight-loss drugs; GENAI is out of scope. RICH 175, FAIR 70, CHEAP 14; AVOID 181, BUY 4; last date FAIR, WATCHLIST. 2020 ($6.05) sets BEAR throughout; without
  it 62 classes move. Details: retro/README.md, "MCD 2022-2026".
<!-- MCD notes end -->
<!-- ABNB notes start -->
  ABNB (Airbnb, Inc., CIK 0001559720, Nasdaq; in staging, 2023-02-16 to 2026-12-18, 201 dates): the stock lists on 2020-12-10. 675 dates before it have no
  close and 114 after it no full year of positive EPS (every year to 2021 is a loss), so all are refused (`GATE.md`). GAAP diluted EPS: 2022 $2.79, 2024 $4.11,
  2025 $4.03. **2023 ($7.24) is out** by the mirror test, on a $2.8 billion valuation allowance release: 105 classes move if it is kept, as a test net of the year's
  charges would. The history and the P/E window start with 2022. No EPS or margin guide: the last kept year stands. BASE is the letter's next-quarter
  revenue growth range, without currency effects where the letter gives them in numbers. Signals: nights booked, average daily rate, revenue, GAAP gross and operating
  margin changes; rule T over 2016-2022, start-up and pandemic years in, so the bands are wide. DURABLE; GENAI on the watch list from the FY2024 10-K.
  The letters' text runs table figures together: the generator reads runs after a label and ties every quarter to its 10-Q. CHEAP 116, RICH 71, FAIR 14.
  Details: retro/README.md, "ABNB". `FINDINGS.md` and the outcomes are hindsight only.
<!-- ABNB notes end -->
<!-- AMZN notes start -->
  AMZN (Amazon.com, Inc., Nasdaq: AMZN, CIK 1018724), the hundred-and-forty-fifth ticker, sits in `staging/retrospective/AMZN` (2008-01-04 to 2009-12-31,
  105 dates, none refused), a full-data batch: the NFLX builder with the MU and NVDA signal set (`build_amzn.py`, `amzn_engine.py.tmpl`, `retro/generators/amzn/`).
  Prices as traded. EPS is GAAP diluted before cumulative effects; 1997-2002 are losses and FY2003 is excluded by the mirror of the AAPL FY2002 test (a $36M currency
  gain in $35.3M of net income), so the history and the P/E window start with FY2004, whose $245M tax benefit falls short of the test and stays (it sets BEAR). No filing
  guides EPS, so the last full year stands; BASE is the next-quarter net sales guide in dollars against the year-ago quarter; the operating income ranges are display only
  and no margin is derived from them; no dividend. Signals: net sales, gross margin, expenses and inventories against net sales, operating margin, under rule T over
  1997-2006 (start-up years in). DURABLE, no live theme. The FY2008 10-K and the Q4 2008 release count from the same day (2009-01-30). CHEAP 46, FAIR 33, RICH 26;
  FY2003 kept moves 59 classes, FY2004 out 33, the guides' low end 37, the signals at BEAR 73. CLOUD needs a reading from 2012-10-30: the company sells the service
  (retro/README.md, "AMZN").
  **2010-2013** (209 dates, 2010-01-08 to 2013-12-31, none refused; `gen_amzn_2010.py`, sources AMZ34-AMZ53): FY2012 is excluded as a loss with no published figure
  without its one-offs (LivingSocial impairments), so FY2011's $1.37 stands through 2013 and the window reads "ex-FY12". Each 10-K counts from the same day as its Q4 release.
  Operating income guides reach into losses (display only); gross profit is net sales less cost of sales. CLOUD is out of scope: Amazon sells the service (AWS), text only.
  CHEAP 29, FAIR 13, RICH 167; every date from 2012-02-02 is RICH. FY2003 kept moves 79 classes, FY2004 out 33, the guides' low end 27, any FY2012 reading 0
  (retro/README.md, "AMZN 2010-2013").
  **2014-2017** (208 dates, 2014-01-10 to 2017-12-29, none refused; `gen_amzn_2014.py`, sources AMZ54-AMZ73): FY2014 is excluded as a loss on any reading, beside FY2012, so FY2013's
  $0.59 stands through January 2016 and the window reads "ex-FY12 ex-FY14". From the Q3 2016 release the guides state their currency effect and BASE leaves it out; the Q4 2017 guide keeps Whole Foods
  Market in. AWS joins the segment lines on 2015-04-24 (a vintage for those lines only). ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope like CLOUD (text only). RICH 204, FAIR 4; 2014's
  days kept at $0.59 move 48 classes, all in 2017, the guides' high end 13 (retro/README.md, "AMZN 2014-2017").
  **2018-2021** (209 dates, 2018-01-05 to 2021-12-31, none refused; `gen_amzn_2018.py`, sources AMZ74-AMZ93): FY2017-FY2020 all stand at GAAP (the $789M tax benefit of 2017 and the $2.3B of equity gains
  of 2020 fall short of the mirror test). Each 10-K counts from the same day as its Q4 release. EV and CRYPTO are out of scope (text only). The FY2018 print moves the EPS from $6.15 to $20.14, and every date
  from 2019-02-01 is CHEAP and BUY against a window that still holds 2013 on $0.59 and 2015 on $1.25: read CHEAP with that in mind. CHEAP 157, FAIR 1, RICH 51; 2014's days kept move 42 classes, the two
  thin years out 23, FY2017 without its tax benefit 5 (retro/README.md, "AMZN 2018-2021").
  **2022-2026** (259 dates, 2022-01-07 to 2026-12-18, none refused; `gen_amzn_2022.py`, sources AMZ94-AMZ119): the 20-for-1 split of 2022-06-06 has the NFLX encoding (`on_basis`; earlier dates keep prices and
  figures as traded and published). FY2022 is excluded as a loss with no published figure without its Rivian losses, so FY2021's $3.24 stands through January 2024 and the window reads "ex-FY22". FY2021 and FY2025 stay at
  GAAP with their equity gains. The 10-Ks have no five-year table. GENAI and GLP1 are out of scope (text only). **All 259 dates are CHEAP and BUY** against a window that holds the thin years 2015-2017, so the class says
  nothing about timing here. FY2022 kept at a derived $1.10 moves 34 classes, the thin years out 15, everything else 0 (retro/README.md, "AMZN 2022-2026").
<!-- AMZN notes end -->
<!-- HLT notes start -->
  HLT (Hilton Worldwide Holdings Inc., NYSE: HLT, CIK 1585689), the hundred-and-forty-sixth ticker, sits in `staging/retrospective/HLT`
  (2014-02-28 to 2017-12-29, 201 dates: CHEAP 168, RICH 25, FAIR 8; 322 earlier weekly dates from 2008 refused, see its GATE.md). Listed on 2013-12-12;
  the prospectus prints no EPS but a pro forma one (unused), so the first anchor is the Q4 2013 release with the FY2013 10-K. EPS is the company's figure
  adjusted for special items from 2012, GAAP for 2011; 2009 (a loss) and 2010 (a debt gain) are out. Current EPS is the guide's midpoint, BASE the next
  quarter's guide of management and franchise fee growth. On 2017-01-04 a 1-for-3 reverse split (`splits`, 1/3) and the Park and Hilton Grand Vacations
  spin-offs (`distributions`) share Yahoo's 1000:2052: only the spin-offs' x1.462 is undone. The EPS history keeps the two businesses after the recast
  of 2017-05-24, as no filing to 2017-12-31 prints a full year's adjusted EPS without them (18 classes). Prices as traded move 31 classes, 2011 in the history 24.
  CYCLICAL on the company's own word; no theme in scope. Keep Hilton Hotels Corporation's facts and prices out. Method, checks and calls:
  retro/README.md, "HLT". FINDINGS.md and every outcome.json are hindsight.
  2018-01-05 to 2021-12-31 adds 209 dates: FAIR 85, RICH 72, CHEAP 52. The Q4 2017 release restates 2016 without the two businesses ($1.16); 2012-2015 keep them, so
  BEAR is the seam's -52.5%/yr (98-100 classes). EPS and guides are GAAP from the new revenue standard (2018), as the adjusted figure then drops recurring items (68).
  The outlook is withdrawn from 2020-03-11 (FY19's $3.04 stands, BASE on the quarter's fees), the dividend suspended from 2020-04-16, FY2020 out as a loss. The CHEAP dates
  from 2021-07-30 are +220% and +93% fee growth on the 2020 trough. EV and CRYPTO are out of scope. See "HLT 2018-2021".
  2022-01-07 to 2026-12-18 adds 259 dates: CHEAP 120, RICH 85, FAIR 54; FAIR, tier ACCUMULATE, on the last. GAAP EPS as before, 2021's $1.46 kept (52 classes). From 2022-05-03 the
  outlook gives EPS, RevPAR and Adjusted EBITDA but no fees, so EPS is its GAAP midpoint and BASE the latest quarter's fee growth. The spin-off seam sets BEAR (-52.5%/yr) until the
  FY2025 10-K drops 2015 (114 classes); the 32 CHEAP dates from 2026-02-12 rest on that exit (43). Dividend and repurchases resumed 2022-05-03; Nasdaq from 2026-11-05. GENAI and
  GLP1 are out of scope. See "HLT 2022-2026".
<!-- HLT notes end -->
<!-- BKNG notes start -->
  BKNG (priceline.com Incorporated, Nasdaq: PCLN on every date built, CIK 1075531; BKNG is only the series key), the hundred-and-forty-seventh
  ticker, sits in `staging/retrospective/BKNG` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data batch on the NFLX machinery
  (`build_bkng.py`, `bkng_engine.py.tmpl`, `retro/generators/bkng/`). GAAP EPS (the pro forma figures exclude recurring items); 1997-2002 are losses
  and FY2005 leaves by the mirror test ($170.5M tax benefit) with FY2003-FY2004, so history and P/E window start with FY2006 (the bounds rule applies).
  Current-FY EPS is the last yearly GAAP range's midpoint (Q3 releases guide the next quarter only; none for FY2009, so FY08's $3.98 stands). BASE
  is the next quarter's revenue growth as the release states it (`growth_stated`). Signals: gross bookings, hotel room nights, gross margin,
  advertising less gross profit growth, operating margin. DURABLE, no live theme. Closes proven against nine closing prices in the 8-Ks. RICH 43,
  FAIR 34, CHEAP 28; the FY2005 reading moves 44-61 classes, the signals at BEAR 46, pro forma EPS 22 (retro/README.md, "BKNG"). **2010-2013**
  (2010-01-08 to 2013-12-31, 209 dates, none refused; `gen_bkng_2010.py`): the FY2009 10-K restates FY2006-FY2008 ($1.61, $3.05, $3.74); FY2009
  stays at $9.88 ($183.3M tax benefit against $306.2M without it); no yearly guide, so the last full year's EPS stands; from the Q3 2010 release the
  bookings and room-night growth are the release's own rates (rounded levels); CLOUD out of scope; repurchase authorizations and KAYAK (from the
  Q2 2013 print) in the text only. RICH 100, FAIR 79, CHEAP 30; the signals at BEAR move 107 classes, the FY2005 reading 55-96, trailing EPS 79,
  FY2009's benefit 42-58. **2014-2017** (2014-01-10 to 2017-12-29, 208 dates, none refused; `gen_bkng_2014.py`): The Priceline Group Inc. from
  2014-04-04 (`company_names`), still PCLN; GAAP EPS $36.11, $45.67, $49.45, $42.65, the last with the $940.7M OpenTable impairment in it (only its per-share
  effect is published); the releases guide gross profit, not revenue, from Q3 2016, so the latest quarter's revenue growth stands in (60 dates); no
  international split from Q1 2016; the four live themes out of scope. RICH 96, FAIR 108, CHEAP 4; the signals at BEAR move 112 classes, trailing EPS 40,
  FY2016 without the impairment 27. **2018-2021** (2018-01-05 to
  2021-12-31, 209 dates, none refused; `gen_bkng_2018.py`): Booking Holdings Inc. from 2018-02-23, BKNG from 2018-03-01; GAAP $46.86 (Tax Act in it), $83.26, $111.82;
  FY2020 ($1.44) excluded as distorted; BASE on the constant-currency revenue guides until the withdrawal of 2020-03-10, then the latest quarter's growth (-84% to
  +243%); no gross profit from Q1 2018, so that signal is n/r and scores BASE; six live themes out of scope. RICH 74, FAIR 1, CHEAP 134; trailing EPS moves 79 classes,
  non-GAAP EPS 68, FY2017 without the Tax Act 55, FY2020 kept 35. **2022-2026** (2022-01-07 to
  2026-12-18, 259 dates, none refused; `gen_bkng_2022.py`): GAAP $28.17, $76.35, $117.40, $172.69, $165.57 (no year meets the one-off tests); no guide in numbers to the Q1 2025
  release, then the constant-currency guides; dividends from 2024-02-23 (`dividends`); the 25-for-one split of 2026-04-06 (`on_basis`); Q3 2026 GAAP with the FTC matter in it; GENAI and GLP1
  out of scope. RICH 57, FAIR 112, CHEAP 90; last date 2026-12-18 CHEAP, tier BUY; FY2021 left out moves 133 classes, the signals at BEAR 133, trailing EPS 124, FY2016-FY2017 without
  their items 101, non-GAAP EPS 67. All 990 dates built; results across all years in `FINDINGS.md` (hindsight).
<!-- BKNG notes end -->
<!-- CMG notes start -->
  CMG (Chipotle Mexican Grill, Inc., NYSE: CMG): 2008-01-04 to 2009-12-31, 105 dates, none refused. README "CMG"; generator `retro/generators/cmg/`.
  Set-up: COST builder and engine with the listing rule; P/E window from the 2006-01-26 listing; prices as traded (Yahoo's later factor undone).
  History from 2004 (2001-2003 were losses). 2005 is the company's $0.66 without a tax valuation allowance release ($1.43 reported).
  No EPS, revenue or margin guide in numbers: last full year's EPS, latest quarter's revenue growth, less net share issuance. Outlook words are display only.
  Signals: comparable restaurant sales, restaurant level margin, revenue, restaurants in operation, operating margin; rule T on 2001-2006.
  CHEAP 91, FAIR 8, RICH 6; BUY on all 105. BULL (+77% to +131%/yr) starts at the first profit, $0.24, and carries most CHEAP calls (a known limitation).
  Every release is after the close: two count on their week's last day (2008-02-15, 2009-10-23). Kind DURABLE, risk 2; no theme live.
  2010-2013: 209 dates, 2010-01-08 to 2013-12-31, none refused; `gen_cmg_2010.py` on top of `gen_cmg.py` (check with the later one). README "CMG 2010-2013".
  EPS as reported ($3.95, $5.64, $6.76, $8.75), 2005 kept at $0.66; still no guide in numbers. Each year from the latest 10-K that reports it (2004: FY2008 10-K).
  The preliminary Q4 2012 results (8-K, public 2013-01-22) are words until the print (`quarter_words`); as fields they would move 2 dates to CHEAP.
  CLOUD (2012-10-30) read on the FY2011 and FY2012 10-Ks: out of scope. Next: ECOMMERCE from 2015-01-01 needs `theme_reads` and `THEMES_READ`.
  RICH 162, CHEAP 29, FAIR 18; BUY 193, ACCUMULATE 16. The tier carries no information: BULL starts at 2004's $0.24.
  2014-2017: 208 dates, 2014-01-10 to 2017-12-29, none refused; `gen_cmg_2014.py` on top of `gen_cmg_2010.py` (check with the latest one). README "CMG 2014-2017".
  EPS as reported ($10.47, $14.13, $15.10, $0.77); FY2016 kept (the ShopHouse charge fails the distortion test). First guide: the $10.00 target for 2017, public 2016-10-26,
  is current-year EPS from 2017-02-03 to the Q4 2017 print, as no filing withdraws it; without it 36 dates move to RICH. Five 8-Ks are words on a quarter.
  ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K: out of scope. FY2016 makes BEAR -94.9% a year and puts P/Es near 500x above the window's 90th percentile.
  RICH 119, FAIR 70, CHEAP 19; BUY 116, ACCUMULATE 64, WATCHLIST 16, AVOID 12. Next: FY2017 one-offs on the Q4 2017 release (public 2018-02-07), EV, CRYPTO.
  2018-2021: 209 dates, 2018-01-05 to 2021-12-31, none refused; `gen_cmg_2018.py` on top of `gen_cmg_2014.py` (check with the latest one). README "CMG 2018-2021".
  EPS: $6.17 for 2017 as reported until the Q4 2018 release (public 2019-02-07) gives $6.81; from the Q2 2018 release the company's figures without its listed one-offs: $9.06, $14.05, $10.73.
  No guide in numbers; the 2020 outlook is withdrawn (words shown). The $10.00 target stands on 5 dates of January 2018. EV and CRYPTO read on each 10-K: out of scope.
  FY2016's $0.77 sets BEAR (-94.9% a year) and, from 2019-02-08, XBULL (+243%); its P/Es near 500x cap the percentile at the 90th. The tier says little.
  RICH 203, FAIR 6; AVOID 200, WATCHLIST 9. Next: the Q4 2021 release (public 2022-02-09), 10-Ks without selected data, a split in 2024, GENAI, GLP1.
  2022-2026: 259 dates, 2022-01-07 to 2026-12-18, none refused; `gen_cmg_2022.py` on top of `gen_cmg_2018.py` (check with the latest one). README "CMG 2022-2026".
  EPS: the company's figures without its listed one-offs ($25.42, $32.78, $44.86, $1.12, $1.17). The 50-for-one split is a `splits` record effective 2024-06-26 (`on_basis`). No guide in numbers.
  GENAI and GLP1 read on each 10-K: out of scope. FY2016's $0.77 is the first of the ten years from 2026-02-05 (BULL +61.8% a year), so the tier is BUY throughout 2026 and says nothing.
  RICH 102, FAIR 83, CHEAP 74; AVOID 108, BUY 71, WATCHLIST 59, ACCUMULATE 21. Last date 2026-12-18: CHEAP, BUY. With FY2026's figures FY2016 leaves the history.
<!-- CMG notes end -->
<!-- DE notes start -->
  DE (Deere & Company, NYSE: DE, CIK 315189), the hundred-and-forty-ninth ticker, sits in `staging/retrospective/DE` (2008-01-04 to 2009-12-31, 105 dates,
  none refused), a full-data batch. Fiscal year to October 31. EPS history: GAAP continuing operations from each 10-K's ten-year table, with 2001, 2002, 2006
  and 2009 at the company's own figures without special items. Current-year EPS is the release's outlook for consolidated GAAP net income over its diluted shares (the KMI and OKE
  rule); a release without a full-year figure leaves the last one standing (August 2008). BASE is the outlook for the next quarter's equipment net sales less the
  currency effect it states. Signals: farm division, construction and forestry and equipment net sales, equipment and pretax margin changes. The split of
  2007-12-04 is halved once in the fact sheet. "Agriculture and turf" replaces the farm line from the Q3 FY2009 release. DURABLE, no theme in scope. Details, tables
  and sensitivities: `retro/README.md`, "DE". `FINDINGS.md` and every `outcome.json` are hindsight labels.
  2010-2013 (209 dates, 2010-01-08 to 2013-12-31, none refused; `gen_de_2010.py`): the company's own figures without one-offs for 2006 ($3.235) and 2009 ($2.84) were found
  in the results slides (Exhibit 99.3) and also corrected in the 2008-2009 models (0 classes, 0 tiers moved). A sales outlook given
  as a range is read at its midpoint; two currency effects come from the slides. August 2010 has no full-year net income outlook again, so May's stands. CLOUD read on each
  10-K: does not apply. CHEAP 174, FAIR 9, RICH 26; BUY 147, ACCUMULATE 22, WATCHLIST 20, AVOID 20. Details: `retro/README.md`, "DE 2010-2013".
  2014-2017 (208 dates, 2014-01-10 to 2017-12-29, none refused; `gen_de_2014.py`): 2014 to 2017 are GAAP, since no filing prints a full-year figure without one-offs. Gains on SiteOne and the
  Wirtgen purchase stay inside the outlooks that include them; a gain the FY2016 10-K says is outside is a note. The fiscal year is 52/53 weeks (fiscal 2014 had 53), stated from the FY2015 10-K: 0 classes.
  CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each 10-K: none applies. CHEAP 34 (all in 2014), FAIR 12, RICH 162 (every date from 2014-11-28); ACCUMULATE 38, BUY 8,
  WATCHLIST 6, AVOID 156. Details: `retro/README.md`, "DE 2014-2017".
  2018-2021 (209 dates, 2018-01-05 to 2021-12-31, none refused; `gen_de_2018.py`): 2018 ($9.39) and 2019 ($9.94) are the company's own figures without the tax-law adjustments, and the FY2018 outlooks are used without them too.
  BASE takes the full year's sales outlook from the Q4 FY2018 release and the latest quarter's sales growth from the Q4 FY2019 one, when only outlooks by division are left (none is added up). The 8-K of 2020-03-23 withdraws the FY2020
  outlook: FY2019's EPS stands for eight dates. From fiscal 2021 two segments replace agriculture and turf: the farm signal is n/r at BASE. The recast 8-K of 2021-03-24 is a vintage. EV and CRYPTO read: neither applies.
  CHEAP 53, FAIR 52, RICH 104; AVOID 99, WATCHLIST 81, ACCUMULATE 26, BUY 3. Details: `retro/README.md`, "DE 2018-2021".
  2022-2026 (259 dates, 2022-01-07 to 2026-12-18, none refused; `gen_de_2022.py`): 2022 to 2026 are GAAP, since no filing prints a full-year figure without the listed items. Outlooks stay by division
  only, so BASE is the latest quarter's equipment sales growth; the Q2 FY2022 outlook includes a $220M gain and the FY2027 one a pension charge, both used as published. CYCLICAL from the FY2024 10-K (2024-12-12),
  the first to call sales of Deere's own equipment cyclical (label only). GENAI and GLP1 read on each 10-K: neither applies. CHEAP 72, FAIR 49, RICH 138 (every date from 2024-11-22); BUY 52,
  ACCUMULATE 45, WATCHLIST 36, AVOID 126. Last date: RICH, AVOID. Details: `retro/README.md`, "DE 2022-2026".
<!-- DE notes end -->
<!-- UBER notes start -->
  UBER (Uber Technologies, Inc., CIK 0001543151, NYSE; in staging, 2026-02-05 to 2026-12-18, 46 dates): the stock lists on 2019-05-10. 592 dates before it have no
  close and 352 after it no usable full year of positive EPS, so all are refused (`GATE.md`). GAAP diluted EPS: losses to 2022 ($0.00 in 2018); 2023 ($0.87, equity
  revaluation gains) and 2024 ($4.56, a $6.4 billion tax release) fail the mirror test; **2025 ($4.73) passes by $31M** ($5,011M of tax release against $5,042M without it).
  Counting a $620M tax benefit (named in the release, its amount only in the 10-K) would refuse 44 of the 46 dates: one switch in the builder. The non-GAAP EPS keeps stock-based compensation in but removes
  amortization, so it is not used. One EPS year: BEAR flat, BULL and XBULL at BASE's rate, no buyback, growth score 0, and the class is the same at any EPS level.
  BASE is the release's constant-currency revenue growth; the outlooks guide gross bookings and non-GAAP EPS only. Signals: trips, gross bookings, revenue, gross and
  GAAP operating margin changes; rule T over 2015-2025, start-up years in. DURABLE; GENAI (scope: mobility) on the watch list in the 10-Ks' words on driverless rivals.
  CHEAP 46, BUY 46. Details: retro/README.md, "UBER". `FINDINGS.md` and the outcomes are hindsight only.
<!-- UBER notes end -->
<!-- DSV notes start -->
  DSV (DSV A/S, Copenhagen: not in the collection; 2008-2009 is on branch claude/dsv-retro-2008-2009 and waits for the owner's decision on its source)
<!-- DSV notes end -->
<!-- FER notes start -->
  FER (Ferrovial, S.A., Madrid; Yahoo FER.MC, euros; CNMV, nif A81939209; in staging, first model 2015-02-26): 2008-01-04 to 2013-12-31, 314 weekly dates, all
  refused, no model; see its GATE.md. Yahoo's closes from 2004-10-27 to 2009-12-04 are Cintra's, not Grupo Ferrovial's, and must never be read; the
  series starts with the merged share on 2009-12-07. FY2009 is a loss; FY2010, FY2011 and FY2012 fail the mirror of the AAPL FY2002 test (one-off
  gains larger than the rest of the year). 2012 is the close call: 46 dates pass only if impairments are netted and the listed derivative gain is
  left out. The next range starts with the FY2013 results of February 2014 and writes the engine with the first date that passes. Open to the
  owner: Grupo Ferrovial's official closes, or 2008-2009 as Cintra. Method, checks and calls: retro/README.md, "FER".
  2014-2017: 60 dates refused to 2015-02-20 (FY2013 fails the one-off test too), 149 built from 2015-02-26, all RICH. EPS history is FY2014 alone (EUR 0.55):
  FY2015 and FY2016 fail the test; FY2016 is the close call (0 classes). BASE is the stated like-for-like sales growth, year to date (54 classes against growth as
  reported). Signals: like-for-like sales, 407 ETR traffic, construction order book, EBITDA and EBIT margins. Yahoo's scrip values equal the company's
  guaranteed prices. `gen_fer.py` then `gen_fer_2014.py`; the firewall needs `ln -sfn FER.MC.json retro/.cache/FER.json`. The next range tests FY2017 first.
  2018-2021: 209 dates, all RICH, none refused. FY2017 (EUR 0.62) passes the one-off test by EUR 14M (1 class, 73 tiers). Services is discontinued from the FY2018 results:
  FY2018 is a loss until the FY2019 accounts (2020-03-05) first print EPS from continuing operations, EUR 0.61; FY2019 (Ausol) and FY2020 (a loss) stay out. FY2014 and FY2017 keep
  the group's EPS, a seam. Q4 2018 uses the whole year. FY2016's exclusion moves 18 classes here. Run `gen_fer_2018.py` after the other two. Next: FY2021, then the change of parent in 2023.
  2022-2026: 259 dates to 2026-12-18, none refused: RICH 220, FAIR 22, CHEAP 17 (all in 2026); the last is FAIR, WATCHLIST. The parent is Ferrovial SE from 2023-06-16 (one share for one, the
  CNMV's nif N0119863I) and Ferrovial N.V. from 2026-04-30; each model prints its date's name. FY2021 (I-66) and FY2024 (Heathrow) are out; FY2022 (EUR 0.32, then 0.16 as restated), FY2023
  (0.60; the SEC filings print 0.44: 28 classes) and FY2025 (1.21; 34 classes) are in. FY2017's EUR 14M margin moves 89 classes here. Yahoo's dividend of 2023-07-05 is net of tax (0.244
  for 0.2871; corrected in the scoring). Run `gen_fer_2022.py` last. The range is closed: the next print is FY2026, February 2027, with an impairment of about EUR 330M announced on New Terminal One.
<!-- FER notes end -->
<!-- EMR notes start -->
  EMR (Emerson Electric Co., NYSE: EMR, CIK 32604), the hundred-and-fifty-third ticker, sits in `staging/retrospective/EMR/`: 105 weekly dates, 2008-01-04 to 2009-12-31, none
  refused. The fiscal year ends on September 30. EPS is diluted EPS from continuing operations; 2001 and 2005 use the company's own figures without a repositioning charge and a
  tax on repatriated earnings. Figures published before the 2-for-1 split of 2006-12-12 are halved once. FY2007 is recast in May 2008 (a motor business leaves).
  Current-year EPS is the midpoint of the latest EPS range; FY2010 has none in 2009. BASE takes the underlying sales range (without currency and deals), and from 2009-11-04 the
  next quarter's range. Operating margin ranges give a guided step against the base each was given on. The monthly order 8-Ks are display only.
  Signals: underlying sales, EPS, net sales, operating margin and pre-tax margin. DURABLE: no 10-K read says "cyclical". Classes: CHEAP 78, RICH 24, FAIR 3.
  Generator `retro/generators/emr/gen_emr.py`, builder `retro/build_emr.py`; details and what to watch for in the next range are in `retro/README.md`, "EMR".
  2010-2013 (`gen_emr_2010.py`): 209 more dates, 2010-01-08 to 2013-12-31, none refused; CHEAP 97, RICH 74, FAIR 38. 2009 is recast in November 2010 (the motors businesses leave).
  2012 ($3.39) and 2013 ($3.54) are the company's figures without goodwill impairments and a tax on repatriated cash; pre-tax margins of the charged periods are taken before the impairment.
  The FY2013 margin guide is an EBIT margin. FY2010's reported-EPS range of 2010-09-09 and the reported-sales range for Q1 FY12 are not used. CLOUD is read on each 10-K: it does not apply.
  2014-2017 (`gen_emr_2014.py`): 208 more dates, 2014-01-10 to 2017-12-29, none refused; RICH 162, CHEAP 34, FAIR 12. The FY2015 EPS ranges hold a $0.75-0.77 divestiture gain and are used as
  published (no range without it): 33 of the CHEAP dates rest on them. 2014 ($3.75), 2015 ($3.17) and 2017 ($2.64) are the company's figures without one-offs. Network Power and the motors, drives and
  power generation businesses leave the figures on 2016-11-01; from the FY2016 10-K 2014 is $3.11 and 2015 $2.81, while 2012 and 2013 stay at $3.39 and $3.54. Next-quarter sales ranges feed BASE in
  2015-2016. New segments from 2016-12-19. CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on each 10-K: none applies.
  2018-2021 (`gen_emr_2018.py`): 209 more dates, 2018-01-05 to 2021-12-31, none refused; RICH 153, FAIR 37, CHEAP 19. FY2018's and FY2019's EPS guides are GAAP. 2018 is $3.38; 2019 to 2021 ($3.69, $3.46, $4.10) and the
  guides of FY2020 and FY2021 are the company's figures without restructuring. From 2021-11-03 its adjusted EPS also leaves out amortization, so FY2022 is guided at the reported $4.21-4.36, without the $0.58 gain added on
  2021-11-16. April 2020 lowers the ranges and withdraws none. 2012 and 2013 stay on the old basis, which now moves 21 classes. EV and CRYPTO are read too: no theme applies.
  2022-2026 (`gen_emr_2022.py`): 259 more dates, 2022-01-07 to 2026-12-18, none refused; RICH 219, CHEAP 33, FAIR 7. The last range. EPS is reported EPS from continuing operations, because the company's adjusted figure also leaves out
  amortization (its basis moves 77 classes). The FY2022 ranges of February to August 2022 hold gains of $0.60, then $1.32, and are used as published: all 33 CHEAP dates rest on them. The climate business leaves on 2022-10-31: 2022 is $3.16; 2021 stays at
  $4.10 (sales recast on 2022-11-29); 2023 is $3.96 from 2024-11-05; 2024 and 2025 are recast on 2026-10-13 (pension accounting). Next-quarter underlying ranges feed BASE. The segments change five times (display only). GENAI and GLP1 are read too: no theme applies.
<!-- EMR notes end -->
<!-- TDG notes start -->
  TDG (TransDigm Group Incorporated, NYSE: TDG, CIK 1260221), the hundred-and-fifty-fourth ticker, sits in `staging/retrospective/TDG` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data
  batch on the HON machinery with AVGO's listing and short-history rules (`build_tdg.py`, `tdg_engine.py.tmpl`, `retro/generators/tdg/`). Listed 2006-03-15, no split; fiscal years end on 30 September.
  EPS is GAAP diluted: the company's adjusted EPS also removes stock-based compensation. FY2006 is excluded (refinancing costs above its net income), so history and window start with FY2007 ($1.83, $2.65,
  $3.23). Anchor: the GAAP EPS guide's midpoint; BASE: the fiscal-year net sales guide in dollars; no margin step from the dollar EBITDA guide. The $7.65 special dividend of October 2009 is text, not a rate.
  Signals: organic and total net sales, the EBITDA As Defined and gross margins, net interest as a share of net sales; rule T over FY2002-FY2007 (organic FY2004-FY2007). CYCLICAL; no theme in scope; seven
  later names join the anachronism list. CHEAP 94, FAIR 4, RICH 7 (from 2009-11-20, when the FY2010 guide of $2.38 replaces $3.21); adjusted EPS throughout moves 7 classes, no EPS guide 41. A later range
  starts with the amended FY2009 filings of February 2010 (read them first: never an input before their date) and the Q1 FY10 release. Any TDG profile in the repository is a 2026 analysis, never an input.
  **2010-2013** (2010-01-08 to 2013-12-31, 209 dates, none refused; `gen_tdg_2010.py`, README "TDG 2010-2013"): the two-class EPS of the FY2009 10-K/A from 2010-02-10 ($1.75, $2.56, $3.10); EPS from continuing
  operations (FY2011 $2.80); FY2013's $2.39 excluded, distorted by $3.11 of dividend equivalents, and the guide of 2013-08-06 set aside by the same test (FY2012's $5.97 stands on 14 dates); special dividends of $12.85 and $22.00
  as text; CLOUD out of scope. RICH 150, CHEAP 37, FAIR 22: the CHEAP dates (2011-11-18 to 2012-11-09) rest on sales guides that include purchases (none stays CHEAP on organic growth); adjusted EPS throughout moves 77 classes.
  A later range adds a generator file the same way, lets the builder take FY2013 as a gap once FY2014 joins, and tests each year and guide for dividend equivalents.
  **2014-2017** (2014-01-03 to 2017-12-29, 209 dates, none refused; `gen_tdg_2014.py`, README "TDG 2014-2017"): FY2014's $3.16 fails the one-off test too ($2.22 of dividend equivalents, $1.58 of refinancing costs), and FY2013 and FY2014
  stay a gap once FY2015 joins (the NKE, XOM and PFE 2023 rule; the ACN FY02 reading would move 101 classes); the guide of 2014-08-05 set aside (14 dates on $5.97); FY2017 $8.45 from continuing operations; FY2007 leaves
  with FY2017 (ten-year cut); special dividends of $25.00, $24.00 and $22.00 as text; ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope. RICH 171, FAIR 37, CHEAP 1; adjusted EPS throughout moves 44 classes.
  A later range tests FY2018 for Tax Act benefits first.
  **2018-2021** (2018-01-05 to 2021-12-31, 209 dates, none refused; `gen_tdg_2018.py`, README "TDG 2018-2021"): FY2018 at the company's $13.65 without the one-time tax benefit, while the FY2018 guides of 2018 keep it as published (38 classes);
  FY2019 $12.94, FY2020 $8.14, FY2021 $10.41, all from continuing operations; Esterline bought (BASE to +44% a year in 2019) and two of its businesses sold; the FY2020 guide withdrawn on 2020-05-05 (LOW and HON 2020 rule), then none for
  FY2021 or FY2022: the last full year's EPS stands and BASE takes the quarter's sales growth; special dividends of $30.00 and $32.50 as text; EV and CRYPTO out of scope. RICH 139, FAIR 38, CHEAP 32; adjusted EPS throughout moves 65 classes.
  A later range starts with the 10-K/A of 2022-01-28 and the Q1 FY22 release.
  **2022-2026** (2022-01-07 to 2026-12-18, 259 dates, none refused; `gen_tdg_2022.py`, README "TDG 2022-2026"): the ticker's last range. FY2021's $10.41 stands to 2022-11-04; then guides again, each with an EBITDA As Defined
  margin the company prints itself, so BASE carries a guided margin step (15 classes). Every year and guide passes the one-off test; FY2013 and FY2014 leave with FY2023 and FY2024, so no gap from 2024-11-08; special dividends of $18.50,
  $35.00, $75.00 and $90.00 as text; GENAI and GLP1 out of scope; no split. FAIR 115, RICH 96, CHEAP 48 (last date CHEAP, tier BUY). The pandemic years' multiples lift the median to 39 times: without them 122 classes move, 102 to RICH.
<!-- TDG notes end -->
<!-- PH notes start -->
  PH (Parker-Hannifin, CIK 76334, NYSE): 2008-01-04 to 2026-12-18, 991 weekly dates in staging, none refused. Fact sheet `retro/facts/PH.json` from
  `retro/generators/ph/gen_ph.py`, builder `retro/build_ph.py`, engine `retro/templates/ph_engine.py.tmpl`. Fiscal year to 30 June, the company's labels. The
  3-for-2 split of 2007-10-02 is converted in the generator (dates before it are refused). EPS from continuing operations at GAAP, but FY2008 the company's
  $5.61 without the litigation reserve; current-year EPS from the guide midpoint in every release. Sales and margins are guided by segment only and not
  summed (the MSFT segment rule), so BASE takes the latest quarter's sales growth. Signals: Industrial North America and International sales, net sales,
  segment and pre-tax margin change, rule T over FY1998-FY2007; orders are shown, not scored. DURABLE (no 10-K says cyclical), no live theme.
  2010-2013 (`gen_ph_2010.py`, README "PH 2010-2013"): from the Q3 FY13 slides (2013-04-25) the company states total sales and segment margin ranges:
  BASE uses them with a guided margin step. The FY2014 EPS guide includes a joint-venture gain until 2013-10-18, when the slides first exclude it ($6.40).
  Climate & Industrial Controls joins the industrial lines from the 8-K of 2013-08-05; the signals take the new line names from the Q1 FY14 print.
  A release accepted during a Friday session dates its own week. CLOUD is out of scope on the 10-Ks' words.
  2014-2017 (`gen_ph_2014.py`, README "PH 2014-2017"): EPS is the company's adjusted figure wherever published: guides from 2014-01-22, history from the
  Q4 FY14 release (2014-08-06), which also first restates FY2013 ($6.33). The guided margin step starts from the last year's margin on the same adjusted
  basis. FY2015 growth ranges are measured on FY2014 sales without the joint venture. Clarcor enters with the Q3 FY17 guide (2017-04-27). Three guidance
  slides are pictures, read by eye (`IMAGE` in the generator). ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope on the 10-Ks' words
  (`THEME_NOTES` in the builder; later themes need a reading first).
  2018-2021 (`gen_ph_2018.py`, README "PH 2018-2021"): the company's adjusted EPS to FY2020; from the Q4 FY20 release (2020-08-06) it also leaves out amortization, so
  the FY2021 guide on, its margin ranges and FY2021 are as reported (the SYK and HON rule), and FY2020 keeps $10.79. The FY2020 guide is withdrawn on 2020-04-30
  (`withdrawn`, the LOW rule: FY2019's $11.85 stands). BEAR moves from FY2009's fall to FY2013's -15.0% on 2018-08-03. LORD and Exotic Metals enter with the guide of
  2019-10-31. LIFO to FIFO on 2021-08-05: year-ago quarters as recast there. EV and CRYPTO out of scope (`ev_note`, `crypto_note`). Build a range in one --weekly call.
  2022-2026 (`gen_ph_2022.py`, README "PH 2022-2026"; the last range): reported EPS and margin ranges throughout. FY2022's $10.09 holds the Meggitt hedge loss
  ($7.79 a share before tax), passes the one-off test and stays: it is the BEAR year from 2022-08-05 (-24.4%) and the base of XBULL from 2024-08-09. Meggitt
  enters with the guide of 2022-11-03, Curtis 2025-11-06, Filtration Group 2026-11-05. No slides from 2025-08-07: totals only, no segment ranges. Dividend
  rates from two 10-Qs and three slide decks, ahead of the release tables. Q1 FY27 segment margin on segment sales (`seg_rev_m`). GENAI and GLP1 out of
  scope (`genai_note`, `glp1_note`). The company's adjusted basis would move 77 classes, all toward CHEAP.
<!-- PH notes end -->
<!-- TT notes start -->
  TT (Ingersoll-Rand, NYSE: IR; TT is the series key, never printed as the listing), the hundred-and-fifty-sixth ticker, sits in `staging/retrospective/TT` (2008-01-04 to 2009-12-31, 105 dates,
  none refused), a full-data batch from three registrants (CIK 1160497, 50485, 1466258): Ingersoll-Rand Company Limited, from 2009-07-01 Ingersoll-Rand plc. EPS is diluted, from continuing operations, each
  year from the latest filing that reports it; 2004-2006 without the businesses sold in 2007 from the 8-K of 2007-12-04; 2008 at the company's $3.34 (GAAP $(8.54), an impairment); 2001 at GAAP $0.45, which sets BEAR at -63%/yr.
  Current-year EPS is the latest guide's midpoint, the FY2008 one with Trane before the purchase closed. BASE is the next quarter's growth as stated, pro forma for Trane from Q4 2008, plus the buyback and a guided margin
  step in 2008; the signals (Climate Control, Industrial, Security, total revenue, operating margin) keep reported growth. The 2005 split halves earlier per-share figures; Yahoo's factors of 2013-12-02 and 2020-03-02
  are undone and dates from the first are refused. DURABLE, no live theme. CHEAP 80, RICH 24 (from 2009-07-24), FAIR 1; no EPS guide moves 35 classes, a three-year window 20. The slides and transcripts in forms 425 are
  filed sources. From 2010 the segments change (8-K of 2010-01-15), which ends the Climate Control signal. Details: retro/README.md, "TT".
  2010-2013 (209 dates, 2010-01-08 to 2013-12-31, none refused): 2009 at the company's $1.65, GAAP $1.47 from the Q4 2010 release; 2008 stays at $3.34 (left out: 56 classes); 2010-2012 without one-offs ($2.35, $2.82, $3.29). The Climate
  Control signal is n/r from the Q4 2009 release (`tt2_engine.py.tmpl`). From October 2011 the guides are in dollars, read on the year-ago quarter as published, Hussmann in. The spin-off of Allegion (2013-12-02) is a `distributions` record; from
  2013-12-06 guide and history are the company's own pro forma figures without it, 2011 left out. CLOUD out of scope. CHEAP 84 (47 of them in 2011), RICH 74, FAIR 51; last date RICH, AVOID. Details: retro/README.md, "TT 2010-2013".
  2014-2017 (209 dates, 2014-01-03 to 2017-12-29, none refused): two segments from the Q4 2013 release, so the Security signal is n/r too (`tt3_engine.py.tmpl`). EPS is the company's own without Allegion and one-offs ($2.57, $2.67, $3.33, $3.73, $4.13 for 2012-2016), 2009 and 2010 GAAP
  ($0.83, $1.49), 2011 out until a slide of 2015-05-13 prints $2.08. From 2015 BASE takes the organic guides; margins are guided on slides filed as images. CYCLICAL from the FY2016 10-K; ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope. RICH 159, FAIR 42, CHEAP 8; last date RICH, AVOID.
  The range rests on 2008 staying at $3.34, with Allegion, beside a 2009 without it: leaving 2008 out moves 170 classes, 120 of them from RICH to CHEAP. It leaves the history with the FY2018 results. Details: retro/README.md, "TT 2014-2017".
  2018-2021 (209 dates, 2018-01-05 to 2021-12-31, none refused): EPS is the company's own without tax-reform items and one-offs ($4.51, $5.61, $6.37 for 2017-2019). 2008 leaves with the Q4 2018 release: BEAR goes from -75% to the 0% cap, BULL starts at 2009's $0.83, and 2018's RICH turns into 2019's CHEAP
  (2008 out: 56 classes; 2009 out: 66). The separation of Industrial (2020-03-02) is a second `distributions` record; from 2020-03-06 the company is Trane Technologies plc, NYSE: TT, and 2017-2019 are the 8-K's figures without Industrial ($4.16 GAAP, $4.15, $4.86), 2016 from the FY2020 10-K ($4.67 GAAP).
  The Industrial signal is n/r from the Q1 2020 release (`tt4_engine.py.tmpl`). FY2020 has no EPS guide, so 2019's figure stands, and its revenue guide is voided when suspended on 2020-05-05 (`withdrawn`, the LOW rule). EV and CRYPTO out of scope. RICH 126, CHEAP 44, FAIR 39; last date RICH, AVOID (all of 2021 RICH). Details: retro/README.md, "TT 2018-2021".
  2022-2026 (259 dates, 2022-01-07 to 2026-12-18, none refused; the last range): EPS is the company's own without one-offs ($6.09, $7.36, $9.04, $11.22, $13.06 for 2021-2025). 2011 leaves with the Q4 2021 release; the seam at 2016 (with Industrial before, without it after) stays until 2015 leaves in January 2026 (14 classes). BEAR is 2017 against
  2016, both GAAP, on every date (-10.9%/yr; 2016 holds the Hussmann gain; left out: 50 classes). BASE takes the organic guides, from February to April 2022 the quarter's growth as reported. No line ends: the same three signals are n/r (`tt4_engine.py.tmpl`). The amortization of a purchased order backlog, taken out from Q1 2026, is read as one-off. DURABLE
  again from the FY2021 10-K, which drops the word cyclical; GENAI and GLP1 out of scope. RICH 176, FAIR 61, CHEAP 22; RICH from 2023-11-02 to 2026-10-23 without a break; last date FAIR, ACCUMULATE. No call moves a class of 2024. Details: retro/README.md, "TT 2022-2026".
<!-- TT notes end -->
<!-- GEV notes start -->
  GEV (GE Vernova Inc., NYSE: GEV, CIK 1996810), the hundred-and-fifty-seventh ticker, has a gate and no models: all 990 weekly dates from
  2008-01-04 to 2026-12-18 are refused under method r2, each with its reason in `staging/retrospective/GEV/GATE.md`. Regular-way trading began on
  2024-04-02 (Yahoo's when-issued days from 2024-03-27 are not read). 2021-2023 are losses, on the company's adjusted net income too. FY2024
  ($5.58) and FY2025 ($17.69) both fail the mirror of the AAPL FY2002 test: gains on business sales and an arbitration refund in 2024, the release of
  the U.S. valuation allowance in 2025. No filing gives a full-year EPS without only those items, and a distorted year can leave the history only
  while another usable year stays in it. FY2024 is the deciding call: kept, 100 dates from 2025-01-24 would pass the gate. The fact sheet holds only
  what decides the gate; no print, guide or signal is transcribed, and the builder (`retro/build_gev.py`) stops at a date that passes. The firewall
  is `retro/generators/gev/firewall_gev.py`, because the shared one needs a sheet with model fields. FY2026 has to pass both tests before a date can be
  built; its first quarter holds a large gain on the Prolec GE purchase. See retro/README.md, "GEV".
<!-- GEV notes end -->
<!-- BA notes start -->
  BA (The Boeing Company, NYSE: BA, CIK 12927), the hundred-and-fifty-eighth ticker, sits in `staging/retrospective/BA` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data batch on
  the LMT machinery (`build_ba.py`, `ba_engine.py.tmpl`, `retro/generators/ba/`). Prices as traded; no split in any window. EPS is diluted from continuing operations, or the company's figure before
  one-offs where it publishes one (2003 $1.90, 2005 $2.39, 2006 $3.62, then $3.83 from 2008-01-30); 1997, a loss, is excluded, so history and window start with 1998; 2008 is GAAP, $3.65. Current-year EPS is
  the midpoint of the GAAP guide in the release's outlook table, BASE the revenue guide against the last full year. The Q3 2008 release (strike) has no table and withdraws nothing, so the range stands; four 8-Ks of
  2009 on charges are words. Signals: contractual backlog, revenue, commercial deliveries, diluted EPS, operating margin; rule T over 1997-2006. CYCLICAL on the 10-K's own word; no theme in scope; six
  later names join the anachronism list. CHEAP and BUY on 94 dates, RICH on the 11 from 2009-10-22, when the guide falls to $1.35-1.55 with the 787 and 747 charges in it: on the guide before them all 11 are CHEAP.
  The next range must test FY2009 for one-offs first. Any BA profile or report in the repository is a 2026 analysis, never an input (retro/README.md, "BA").
  2010-2013: 209 more weekly dates to 2013-12-31, none refused (`gen_ba_2010.py`). FY2009 is excluded as the latest year (charges of $3.58 a share against $1.87; "10-yr ex-FY09"), its revenue and shares stay.
  2011 is the company's $4.81 before a tax settlement; 2010 ($4.46) and 2012 ($5.11) are GAAP. Core EPS, printed from 2013-01-30, leaves out pension cost, which recurs: display only, and the anchor
  stays the GAAP guide (32 classes on the core guide). CLOUD is read as out of scope; the builder refuses dates from 2015-01-01 until the later themes are read. RICH 85, CHEAP 80, FAIR 44:
  CHEAP nearly all of 2012, RICH from May 2013. Half the classes move with the P/E window or the signals (README, "BA 2010-2013").
  2014-2017: 208 more weekly dates to 2017-12-29, none refused (`gen_ba_2014.py`; the older generators now keep later facts). 2013-2016 are GAAP as reported ($5.96, $7.38, $7.44, $7.61): the tanker, 747 and 787 charges
  are under half of each year, and the adjusted figures of the January 2016 slides leave out pension cost too. The anchor stays the GAAP guide, with $3.47 of charges in it from July 2016 (48 classes with 2015's charges added back). Four 8-Ks on
  charges are words. The services segment of the Q3 2017 release is a recast vintage of 2017-10-25 (segment lines only). ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope; the builder refuses dates from 2020 (EV).
  RICH 133, FAIR 70, CHEAP 5 (January and February 2016); 2017 is RICH on all 52 dates, and no tested call moves one after 2017-02-10 (README, "BA 2014-2017"). The tax law of December 2017 enters with the Q4 2017 release, in the next range.
  2018-2021: 209 more weekly dates to 2021-12-31, none refused (`gen_ba_2018.py`). 2017 ($13.43, restated to $13.85 from 2019-01-30) and 2018 ($17.85) are GAAP; the 2018 guide is read on 2017 as restated for the new revenue standard.
  The 2019 range is void from the Q1 2019 release ("does not reflect 737 MAX impacts"), and 2019 and 2020 are excluded as losses, on core EPS too. So 2018's $17.85 is the anchor from 2019-04-25 to the end, and BASE the latest quarter's
  revenue growth. No dividend from 2020-03-23. EV and CRYPTO are out of scope; the builder refuses dates from 2022-11-30 (GENAI). RICH 110, CHEAP 85, FAIR 14; CHEAP in 2020-2021 means cheap against 2018's earnings (78 classes move with
  a derived 2019 EPS, 33 if the 2019 range stood). RICH often comes with tier BUY: the class reads a negative BASE, the tier does not (README, "BA 2018-2021").
  2022-2026: 259 more weekly dates to 2026-12-18, none refused (`gen_ba_2022.py`), the last range. 2021 to 2024 are losses on core EPS too, and 2025's $2.48 holds a gain of $11.83 a share on the Digital Aviation Solutions sale, so all five
  are excluded and 2018's $17.85 is current-year EPS on every date, with 8 usable years in January 2022 and 3 in 2026. No release guides revenue or EPS in numbers. The preliminary quarters, the offerings of October 2024, Spirit AeroSystems and the
  digital sale are words. Boeing Capital leaves the segment lines on 2023-04-26. GENAI and GLP1 are out of scope. CHEAP and BUY on all 259: cheap against 2018's earnings only (47 classes move if 2025 stays at $2.48, 231 with a derived 2019 EPS, none with
  any signal) (README, "BA 2022-2026").
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 523, FAIR 128, RICH 339.
<!-- BA notes end -->
<!-- ETN notes start -->
  ETN (Eaton Corporation, NYSE: ETN, CIK 31277) is in staging for 2008-2009: 105 weekly dates, 2008-01-04 to 2009-12-31, none refused. Calendar year; the EMR
  builder with Eaton's encodings. EPS is GAAP from continuing operations (each 10-K's ten-year summary); the company's operating EPS leaves out integration charges that recur every year,
  so it is display only. Current-year EPS is the midpoint of the net income per share guide. BASE is the company's end-market outlook plus the dollars by which it expects to outgrow
  them; a next-quarter outlook comes first. The Axcelis shares paid on 2000-12-29 are a distribution: Yahoo's 10000:8677 is undone for the days before 2001-01-02. The builder refuses
  dates from 2011-03-01 (Yahoo's next factor). Before extending, read "Extending to 2010 and later" in the README section. FINDINGS.md and every outcome.json are hindsight.
  2010-2013: 209 weekly dates, 2010-01-08 to 2013-12-31, none refused (314 in all). The company is Eaton Corporation plc (CIK 1551182) from 2012-11-30. The builder converts per-share facts
  across the 2-for-1 split of 2011-03-01 (the FY2010 10-K is already on the new basis, `split_basis`) and refuses any other factor in Yahoo's series that the sheet does not hold. 2013's guides are
  operating earnings less the integration charges in dollars, after tax per share. BASE leaves out acquisitions (Cooper Industries) and currency. 2009's EPS sets a BEAR case of -65% a year. Before
  extending, read "Extending to 2014 and later" in the README section.
  2014-2017: 208 weekly dates, 2014-01-10 to 2017-12-29, none refused (522 in all). BASE is the company's organic sales outlook from 2015 (its currency effect sizes the segment bridge only). 2014 stays as reported
  ($3.76, with $.70 of litigation settlements and a gain); Q3 2017 leaves out the gain on the joint venture with Cummins, because the release prints EPS without it alone. The FY2016 10-K has five years, so 2007-2011
  come from the FY2015 one. RICH 194, FAIR 14: BEAR of -65% a year and the shares issued for Cooper weigh on every date. Before extending, read "Extending to 2018 and later" in the README section.
  2018-2021: 209 weekly dates, 2018-01-05 to 2021-12-31, none refused (731 in all). 2017 ($4.65) and 2018 ($5.39) enter without their one-offs, as their Q4 releases publish them; 2019 and 2020 as reported. The company's adjusted EPS
  leaves out deal charges from 2019 and intangible amortization from 2021: display only. 2021's anchor is the net income per share range in each release's reconciliation. The guide of 2020 is withdrawn on 2020-04-30 (`withdrawn`), so
  2019's $5.25 stands to January 2021. EV and CRYPTO are read and not applied. RICH 151, CHEAP 42 (39 of them in 2019, the year 2008 has left the window and 2009 has not), FAIR 16. Build in one run: split at a year end it leaves a stray
  2019-12-31. Before extending, read "Extending to 2022 and later" in the README section.
  2022-2026: 259 weekly dates, 2022-01-07 to 2026-12-18, none refused (990 in all; the last range). BASE is the outlook for the next quarter's organic sales, which every release gives from 2022-02-04 (`q_organic`); the year's outlook sizes the
  segment bridge only. From 2024-04-30 a segment margin range is the guided margin step (`seg_margin`, the HON and PH rule). EPS is as reported, 2021 with the $617M gain on hydraulics; adjusted EPS is display only. The 10-Ks print three years. The FY2025
  statements recast for the Mobility segment are a vintage from 2026-10-19. GENAI, GLP1 and EV are read and not applied. RICH 257, FAIR 2: BEAR is 2020's -34% a year and the P/E stands high in its own ten years throughout, so the class hardly
  separates these dates (a five-year window moves 49). Next in the filings: the Q4 2026 release (February 2027) and the separation of the Mobility segment, which needs its own encoding.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 183, FAIR 73, RICH 734.
<!-- ETN notes end -->
<!-- RTX notes start -->
  RTX (United Technologies Corporation, NYSE: UTX in this range, CIK 101829; RTX is only the series key), the hundred-and-sixtieth ticker, sits in `staging/retrospective/RTX`
  (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data batch (`build_rtx.py`, `rtx_engine.py.tmpl`, `retro/generators/rtx/`). Prices: Yahoo RTX with its one later factor multiplied back; every
  close of 1997-2008 lies inside the quarterly ranges ten annual reports print. The splits of 1999 and 2005 are `splits` records. EPS is diluted from continuing operations as reported, 1997-2008, no year
  excluded; 1999 ($0.825 after $1.1B of charges) sets BEAR in 2008 and starts BULL and XBULL in 2009. Current-year EPS is the releases' range midpoint; BASE is the year's revenue guide in dollars on the last
  full year, else the latest quarter's growth. "More than $60 billion" is a bound, no figure. An 8-K of 2009-03-13 cuts 2009 revenue to $55B and gives no EPS, so $4.65-5.15 stands to 2009-04-17. Signals:
  Carrier, Pratt & Whitney and total revenues, the segment and the pre-tax margin; rule T over 1997-2006. CYCLICAL; no theme in scope; eight later names join the anachronism list. CHEAP 80, RICH 22, FAIR 3;
  BUY on 96 dates, all the RICH ones included. The signals move most classes (17 at BEAR, 25 at XBULL). A later range starts with the Q4 2009 release (2010-01-27), where `STOP` refuses dates. Any 2026
  profile or report on RTX in the repository is never an input (retro/README.md, "RTX"; `FINDINGS.md` is hindsight).
  2010-2013: 209 more dates, 2010-01-08 to 2013-12-31, none refused (`gen_rtx_2010.py` runs `gen_rtx.py` inside; do not run the old one alone). Revenues become net sales with the Q4 2010 release. The 8-K of 2012-03-15 is a
  vintage (2011 from continuing operations, $5.30) and carries the first 2012 guide with Goodrich; before it the guide is the base business alone. The FY2012 10-K recasts 2008-2011. 1999 leaves with the Q4 2009 release; 2009 ($4.12, then
  $4.00) sets BEAR from there on. From Q1 2012 the first signal is UTC Climate, Controls & Security (Carrier with UTC Fire & Security) on Carrier's thresholds. CLOUD out of scope. RICH 98, FAIR 56, CHEAP 55. The signals move 110 classes at
  BEAR and 124 at XBULL; the $0.46 of 2009 charges moves 48. The next range starts with the Q4 2013 release (2014-01-22), where `STOP` now stands.
  2014-2017: 209 more dates, 2014-01-03 to 2017-12-29, none refused (523 in all; `gen_rtx_2014.py` runs the two older generators inside). EPS takes the company's adjusted figure from continuing operations from the Q4 2015 release (2014 $6.46, 2015 $6.30,
  2016 $6.61; reported $6.65, $4.53, $6.13), and the guides from 2016 are on it. Sikorsky: guide with it to 2015-07-17, for continuing operations from 07-22, the $57-58B read on 2014's $65.1B with it until 2016-01-27 (27 dates, BASE -10.5%; the LOW 2011 rule), 2011-2014 recast by the FY2015
  10-K. The Q4 2014 release came after the close. 2009 sets BEAR throughout. Five live themes, none in scope. RICH 207, FAIR 1, CHEAP 1: BASE of 2-5% a year against the 15% hurdle, so the class hardly separates these dates (AVOID 135, WATCHLIST 54, ACCUMULATE 13, BUY 7 do). No call moves more than 9
  classes but every signal at XBULL (87). The next range starts with the Q4 2017 release (2018-01-24), where `STOP` now stands.
  2018-2021: 179 more dates (702 in all) and 30 refused, 2020-04-03 to 2020-10-23 (GATE.md); `gen_rtx_2018.py` runs the older generators inside. UTX to 2020-04-02, then Raytheon Technologies, RTX. Carrier and Otis are two distributions on 2020-04-03, encoded like with like (MO, MDLZ): each close
  over the EPS of the businesses the share held that day, growth inside one basis, earlier years scaled (EPS x0.3676). Without them the years are as reported, from the 8-K of 2020-10-27: 2016 $2.43, 2017 $1.64, 2019 $4.06; 2015 and 2018 fail the one-off test there, 2020 is out ($(2.29); the company's
  $2.73 also strips amortization, as the 2021 guides do, so they are text). No 2020 guide was filed, so none was withdrawn. The Carrier signal is n/r from the Q2 2020 print. RICH 114, CHEAP 54, FAIR 11; AVOID 95, BUY 56. 2019's CHEAP reads Rockwell Collins as growth; 2021's RICH stands on 2019's $4.06.
  Yahoo's factor for the day was too small for returns: `retro_tool.py` restates it to 1.6954. The next range starts with the Q4 2021 release (2022-01-25), where `STOP` now stands; a new vintage without the two businesses needs `basis`.
  2022-2026: 259 more dates (961 in all), 2022-01-07 to 2026-12-18, none refused; `gen_rtx_2022.py` runs the older generators inside. RTX Corporation from 2023-07-17; three segments from the 8-K of 2023-07-25 (a vintage). EPS stays as reported and every guide is the company's adjusted one, so text:
  the last reported year stands ($2.58 through 2022, $3.51 through 2023, $2.23 through 2024, $3.55 through 2025, $4.96 through 2026). 2023, with the powder-metal charge, is 0.56 on the one-off test and stays in; leaving it out moves nothing. The 2023 sales guide is the reported one. Eight usable EPS years on every
  date. GENAI, GLP1 and EV read and not applied. RICH 255, FAIR 4 (September and October 2023); RICH and AVOID on the last date. The class hardly separates these dates: the ten-year window holds the years with Carrier and Otis at half today's multiple. On the company's adjusted basis throughout 5 classes
  move; a window from April 2020 only moves 30. Last range: the next filing is the Q4 2026 release (January 2027), where `STOP` (2026-12-21) has to move.
  *Status 2026-12-24:* 961 weekly dates, 2008-01-04 to 2026-12-18, 30 refused (2020-04-03 to 2020-10-23). CHEAP 190, FAIR 75, RICH 696.
<!-- RTX notes end -->
<!-- SIE notes start -->
  SIE (Siemens AG, Xetra, euros; 2008 to July 2014, 343 weekly dates, 2008-01-04 to 2014-07-25; 179 refused, 2014-08-01 to 2017-12-29). Facts only from its 20-Fs and results 6-Ks (CIK 1135644).
  Fiscal years end on 30 September. EPS is diluted, continuing operations, from the latest 20-F public on the date: German GAAP FY1998, U.S. GAAP FY1999-FY2004, IFRS from
  FY2005. FY2000 and FY2001 use the company's EPS without special items (2.97 and 0.10); the 0.10 is kept by the near-zero rule, so BEAR, XBULL and the size of the gap carry no
  information until it leaves with the Q4 FY2011 release (2011-11-10). FY2008 fails the one-off test and is excluded with its days (53 classes: the largest call), so FY2007's 3.99 stands for
  FY2009; FY2010 uses the outlook of +20% on income from continuing operations (3.40). BASE is the release's revenue growth adjusted for currency and portfolio effects.
  Signals: new orders, segment profit margin (Group profit from Operations, then Total Sectors profit), revenue, gross and pre-tax margins. CHEAP 100, RICH 5.
  Prices: two factors Yahoo does not list are restored in retro_tool.py; the builder stops at the first (2013-07-08) until it is encoded. No SEC filings after 2014-05-16.
  Before the firewall: ln -sfn SIE.DE.json retro/.cache/SIE.json. Method, sources and checks: retro/README.md, "SIE". Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (`gen_sie_2010.py` runs `gen_sie.py` in memory): 209 dates, CHEAP 141, RICH 58, FAIR 10. Current-year EPS is the outlook for income from continuing operations over the
  latest print's shares; words and one-sided bounds ("at least") keep the last figure. Each 20-F recasts the past (Osram, IT business, solar, water, IAS 19R). FY2001-FY2010's
  CAGR makes BULL +52.6% a year from 2010-11-12 to 2011-11-04: read only BASE, the percentile and the class. The four Sectors of 2011-12-02 are a vintage; the OSRAM
  spin-off (2013-07-08) is a distribution, earlier closes as traded; CLOUD is out of scope. The five-year window (52 classes) and FY2008's exclusion (37) move most.
  2014-2017 (`gen_sie_2014.py` runs `gen_sie_2010.py` in memory): 29 dates on the SEC releases of 2014-01-28 and 2014-05-07, all RICH. The FY2014 outlook ("at least 15%") is a bound, so FY2013's 4.80 stands;
  read as a figure (5.84) it would move all 29 classes. From 2014-07-31 the builder refuses every date (GATE.md): the SEC registration ended on 2014-05-16, and the terms of Siemens' own sites, assets.new.siemens.com
  and the files on ctfassets.net included, forbid data mining and AI training use. Don't fetch from them. FCA, LSE, Luxembourg and Unternehmensregister are closed too. Later ranges need a permitted source first.
  *Status 2026-12-24:* 343 weekly dates, 2008-01-04 to 2014-07-25, refused from 2014-08-01 for want of a permitted source; 2018 to 2026 not opened. CHEAP 241, FAIR 10, RICH 92.
<!-- SIE notes end -->
<!-- SU notes start -->
  SU (Schneider Electric SA, Euronext Paris: SU, Yahoo SU.PA, euros; not Suncor), the hundred-and-sixty-second ticker, sits in `staging/retrospective/SU` (2008-2009, 105 dates). No SEC filings:
  facts come from hosts open to robots only, above all DILA's own copy of the French register (`echanges.dila.gouv.fr/OPENDATA/AMF/`), the BALO's PDFs, se.com, bnains.org and automation.com
  (`retro/generators/su/fetch_su.py`). Don't use `fr.ftp.opendatasoft.com` or the register's `/api/`: their robots.txt closes them. **Yahoo hides a factor:** prices before 2007-03-12 are those
  traded divided by 1.012041 (the 2007 rights issue); the builder multiplies it back and checks the annual reports' highs and lows. EPS is diluted as published, French GAAP to 2003, IFRS from 2004; 2001 is the company's own
  €2.23 without the Legrand write-down. Sales are quarterly, results half-yearly: a print carries the latest results on hand. BASE takes the organic sales objective while a range or figure stands (a minimum
  gives no field) plus the guided EBITA margin step, for 2009 on the basis before restructuring costs, which drives BASE to about -50% a year from April 2009 (8 classes). The Q1 2008 release was not reached;
  the gazette of 2008-05-12 stands in (3 dates show older sales, no class moves). Friday releases need a stamp of DILA's index for the hour; 2008-08-01 and 2011-07-29 have none and count from the Monday. CYCLICAL throughout. CHEAP 82, RICH 23 (from 2009-07-31), BUY on all. Next: a `splits` record from the 2011 split's day,
  CLOUD from 2012-10-30, the 2009 report's restatements (README, "SU").
  2010-2013 (209 dates, none refused): RICH 124, FAIR 71, CHEAP 14. The split of 2011-09-02 is a `splits` record (on_basis halves earlier per-share figures). 2009 is €3.43, then €3.31 from the half-year
  report of 2010-07-30, a vintage of its own; its one-offs stay in (no adjusted EPS published). 2012 is the company's €3.73 without its goodwill write-down. Guided EBITA margins step from the basis each objective
  names; sales objectives in words give no field. CLOUD read on the annual reports: does not apply. **2009's -53% sets BEAR throughout** (71 classes hang on it). Yahoo's SU.PA lacks 24 and 31 December 2010 and
  2012. Next: 2014 starts on 2014-01-06; Yahoo's dividends of May 2014 and May 2018 are wrong (€1.87 and €2.20 declared; README, "SU 2010-2013").
  2014-2017 (208 dates, none refused): RICH and AVOID on all 208. 2015 is the company's adjusted €3.73 (€2.46 diluted as reported), 2016 €3.77 and, from March 2016, 2014 €3.51; as reported no class moves. **2009's
  -53% still sets BEAR on every date** (without it 7 classes and 30 tiers move); it leaves with the 2018 results. Margin objectives are steps in points on adjusted EBITA, before currency; words that contradict a range replace it
  (`margin_replaced`, July 2015); the 2017 sales ranges leave out Infrastructure, so they fill no field. The name is Schneider Electric SE from 2014-07-30. ECOMMERCE, STREAMING and ENERGY_TRANSITION are read like CLOUD: none applies.
  From February 2015 to October 2016 the releases are in DILA's folder `BWR`, not `ECO`; three results releases and the yearly accounts from 2014 come from se.com. Build in one `--weekly` run: split at a year's end it adds 2014-12-31.
  2018-2021 (209 dates, none refused; `gen_su_2018.py`): RICH 182, FAIR 14, CHEAP 13 (February to May 2019 and three dates of March and April 2020). EPS is the company's adjusted EPS throughout (2017 €4.26,
  2018 €4.62 and €4.64 from March 2020, 2019 €5.32, 2020 €4.72); as reported 27 classes move. 2009 leaves BEAR on 2019-02-15. Objectives are group ranges, sales and margin both; the suspension of 2020-03-23
  (`withdrawn`) voids February's until July, and no class depends on it. The Q3 2018 release is gone from se.com and DILA lacks July to 25 October 2018: the company's French slides stand in. EV and CRYPTO are read
  like CLOUD: neither applies. Next: 2022 starts on 2022-01-03; 2021 results on 2022-02-17 (README, "SU 2018-2021", "Extending").
  2022-2026 (259 dates, none refused): RICH 248, FAIR 11; AVOID 240, WATCHLIST 17, ACCUMULATE 2; the last date, 2026-12-18, is FAIR and WATCHLIST. Ten adjusted EPS years on every date (2021 €6.13, 2022 €7.11, 2023 €7.26,
  2024 €8.32, 2025 €8.59); no year restated or excluded, the Russia charge of 2022 outside the adjusted EPS. Objectives as before. Largest calls: the P/E window (62 to 94 classes) and the sales objectives (25); as reported 15 classes
  move. The 25 million shares of October 2026 (for PTC) are in no count yet (5 classes). GENAI is a risk factor in the reports from 2023 on (a lack of AI in the company's offers), read as not applicable; GLP1 not named. FY25's
  regions are the four used from 2026. se.com's page "regulatory information, overview" lists every release since 2014 by day. DILA's server stops answering when asked too fast: a few requests at a time (README, "SU 2022-2026").
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 109, FAIR 96, RICH 785.
<!-- SU notes end -->
<!-- AIR notes start -->
  AIR (European Aeronautic Defence and Space Company EADS N.V. in these years, later Airbus; Euronext Paris: EAD, Yahoo AIR.PA, euros), the hundred-and-sixty-third ticker, sits in
  `staging/retrospective/AIR` (2008-2009, 105 dates, none refused). No SEC filings: releases come from the Spanish register (cnmv.es, every results release since 2001 with its minute; entity number
  N0032826J), with annual accounts under /AUDITA/, partly as scans. www.airbus.com is closed (terms read 2026-12-24); both ranges were rebuilt without it. Models print EADS and EAD only; AIR is the series key. Prices from 2001-09-03, checked on the record of 2005.
  EPS is the company's EPS before goodwill and exceptionals for 2001-2003 (€1.00, €0.87, €0.96), as reported from 2004 (€1.50, €2.11, 2008 €1.95). Out: 2000 and 2007 (losses) and 2006 (A380 and A350
  charges of €3.0B against €99M of profit, release no. 22914), so 2005 stands until 2009-03-10. Outlooks (EBIT, a revenue floor, words) fill no field; BASE is the quarter's reported growth. Five quarterly signals: revenue, EBIT
  margin, order book, Airbus deliveries, cash margin. CYCLICAL on the company's words; no live theme. CHEAP 105, BUY 105: one class throughout, and it leans on 2006 being out (kept at €0.12, 62 dates
  turn RICH); a three-year window moves 25, every other call none. `ln -sfn AIR.PA.json retro/.cache/AIR.json` before the firewall. Next: the 2009 results of 2010-03-09 (a loss as reported; read the
  company's own figure first), the 2009 document, CLOUD from 2012-10-30, the name change, the ten-year cut (not yet encoded).
  2010-2013: 209 dates, none refused (README, "AIR 2010-2013"; `gen_air_2010.py` appends). 2009 is out (a loss, €-0.94), so 2008's €1.95 stands to 2011-03-04. The company prints EPS* before one-offs
  from November 2011: 2010 €0.86 (€0.68 to then), 2011 €1.39, 2012 €2.24. Outlook figures are fields (EPS about €0.90, €1.95, €2.50; 2012 revenue around 10%), floors are not. The ten-year cut is encoded; annual
  figures come from the Spanish register only (airbus.com is closed by its terms), so share counts end with 2009; CLOUD read as out of scope. Still EADS and EAD throughout: the new name and symbol (from 2 January 2014) are a note. CHEAP 69, FAIR 14, RICH 126; BUY 61,
  AVOID 126. The turn to RICH in March 2011 is the EPS, not the price: 2010 at an EPS scaled with the EBIT* outlook turns 52 CHEAP dates RICH, EPS as reported in the history moves 85. Next: encode the name change.
  2014-2017: 208 dates, none refused (README, "AIR 2014-2017"; `gen_air_2014.py` appends). Names and symbol AIR by date (`company_names`: Airbus Group, Airbus Group N.V., SE, Airbus SE). The releases stop printing EPS
  before one-offs, so 2013 is €1.85 (€1.86 restated), 2014 €2.99, 2015 €3.43 as reported; 2016 (€1.29, net adjustments of €-1.7B against €995M) is out, so €3.43 stands through 2017. Outlooks are words only (`eps_words`).
  RICH 182, FAIR 26; AVOID 180, WATCHLIST 28. 2016 in or out moves no class; 2006 kept moves 52, EPS of 2010-2012 as reported 46, a three-year window 50. Four themes read as out of scope. Share counts still end with 2009,
  tax with 2010 (no annual accounts on the register). Prices: five printed 20-day averages of openings match to the cent. Next: whether the 2017 release prints adjusted EPS, IFRS 15, the cut that leaves one share count.
  2018-2021: 209 dates, none refused (README, "AIR 2018-2021"; `gen_air_2018.py` appends). 2017 is €3.71 (€3.05 restated for IFRS 15 from 2019-02-14), 2018 €3.94; 2019 (€-1.75) and 2020 (€-1.45) are out, as only an adjusted
  EBIT is printed. **So €3.94 stands from 2019-02-15 to 2021-12-31, 151 dates.** The order book in euros is printed at year-ends only: n/r (BASE) in the quarters. The 2020 outlook and the 2019 dividend are withdrawn on 2020-03-23.
  RICH 180, CHEAP 25, FAIR 4; AVOID 143, BUY 47, WATCHLIST 16, ACCUMULATE 3. Weak: the 13 CHEAP dates of July to October 2021 rest on +70% against the lockdown quarter; class and tier disagree on 22 dates of 2020 (RICH, BUY).
  A three-year window moves 69 classes, EPS scaled with the EBIT outlook 43, no seam at 2013 28. Six themes read as out of scope. From February 2020 the register has two lists, IP and OIR. No share count is left in the ten years.
  Next: 2022 starts on 2022-01-03; the 2021 results end €3.94's stand; GENAI and GLP1 need readings.
  2022-2026: 259 dates, **137 built, 122 refused** (README, "AIR 2022-2026"; `gen_air_2022.py`, GATE.md). The Spanish register ends with the first half of 2022; the Dutch regulator's (www.afm.nl, open, name it as the source) has the
  releases from the full year 2024 on and the annual reports. Refused: 2022-02-18 and 2022-10-28 to 2025-02-14, for nine missing releases. EPS as reported, seven usable years throughout: €5.36 (2021) ends €3.94's stand on 2022-02-23, then
  €5.40, €4.80, €5.36, €6.61; 2016, 2019 and 2020 stay out. The seam at 2013 is gone from 2025. RICH 99, CHEAP 23, FAIR 15; AVOID 81, ACCUMULATE 26, WATCHLIST 20, BUY 10; last date RICH, AVOID. Weak: the 11 CHEAP dates of July to October
  2026 rest on +27.7% in Q2 2026. 2020 kept moves 31 classes, EPS scaled with the EBIT outlook 27, 2016 kept 25, a three-year window 17. GENAI and GLP1 read as out of scope. Q4 2024 has no quarterly deliveries (n/r). Next: `gen_air_2027.py`.
  *Status 2026-12-24:* 868 weekly dates, 2008-01-04 to 2026-12-18, 122 refused (2022-02-18 and 2022-10-28 to 2025-02-14; `GATE.md`). CHEAP 222, FAIR 59, RICH 587.
<!-- AIR notes end -->
<!-- RHM notes start -->
  RHM (Rheinmetall AG, Xetra: RHM, Yahoo RHM.DE, euros), the hundred-and-sixty-fourth ticker, sits in `staging/retrospective/RHM/`. 2008-2009: 105 dates, none refused (README "RHM", `gen_rhm.py`,
  `build_rhm.py`, the BAS builder and engine). No SEC reports: the company's own PDFs on irpages2.eqs.com (its robots.txt answers 503 like every missing address there: read as none) and ad hoc releases on
  rheinmetall.com. Never eqs-news.com (closed to ClaudeBot) or annualreports.com's PDFs. Yahoo's series is the ordinary share throughout (the preference share ended in June 2005); rows without volume are dropped.
  EPS is reported EPS: 1.72, 2.64, 3.19, 3.41, 4.15, 3.89 for 2003-2008. 2002 (the Heimann Systems gain) is excluded and takes the years before it, so history and P/E window start with 2003. An annual report is Q4 print
  and vintage at once; quarters are differences of the cumulative reports. EBIT and sector forecasts are text; only 2007 has a group sales figure. DURABLE; signals: Defence and Automotive EBIT, sales, EBIT margin, Defence backlog.
  CHEAP on 102, FAIR on 3, BUY on all. The weak point: from 2009-05-12 the 2008 EPS stands while the company forecasts an EBIT near zero; scaled with that forecast, all 34 dates turn RICH.
  The Annual Report 2009 restates 2008 to 4.09 and brings a loss for 2009 (-1.60): the next range decides both by the loss-year rules.
  2010-2013: 209 dates, none refused (`gen_rhm_2010.py`, README "RHM 2010-2013"). 2009 (-1.60, a loss; only an operating EBIT without its one-offs) is excluded and stays a gap; 2008's restated 4.09 stands through
  2010, then 4.23, 5.55, 5.00. Every report from March 2010 on gives group sales, which is BASE; EBIT outlooks stay text. The releases of preliminary figures each February are not in the models: no permitted source.
  CHEAP on 202, RICH on 5, FAIR on 2; BUY on 193, ACCUMULATE on 16. Weak points: 2009 kept at our own 1.77 would turn 72 classes, 2013's EPS scaled with the lowered EBIT outlook 42.
  Next: the Annual Report 2013 (2014-03-19; take 2012 as it restates it), the ten-year cut (built in), readings for ECOMMERCE, STREAMING and ENERGY_TRANSITION.
  2014-2017: 208 dates, none refused (`gen_rhm_2014.py`, README "RHM 2014-2017"). 2013 (0.75) and 2014 (0.47) are excluded as distorted: special items above net income, the company's figure without them only before tax.
  They stay gaps, so 2012's 4.55 (5.00 before IAS 19) stands to March 2016, then 3.88 and 4.69. From the Annual Report 2014 the outlooks give a group operating margin: r2's guided step, from the margin of the year whose EPS stands
  (2015: from 2012's 5.7%, not 2014's 3.4%). RICH on 116 (all of 2016 and 2017), CHEAP on 70, FAIR on 22; AVOID 116, BUY 43, ACCUMULATE 32, WATCHLIST 17.
  Weak points: 2013 and 2014 kept as reported would turn 82 dates of 2014-2015 RICH; the 2015 step from 3.4% would turn 33 CHEAP.
  Next: `gen_rhm_2018.py`, the EV reading, and press releases of preliminary figures from 2018-03-01 on rheinmetall.com (an `fy_actual` encoding if one gives EPS).
  2018-2021: 209 dates, none refused (`gen_rhm_2018.py`, README "RHM 2018-2021"). 2020 (-0.62 as reported) stays in at the company's own 5.88 without special items (release of 2021-03-18); 2017-2019 are 5.24, 7.10, 7.77. The release of
  2020-03-02 is a Q4 print before the report (`fy_actual`). The Q1/2020 report voids the outlook; 2021's is measured from the pro forma 2020 it states, without the pistons business. From 2021 Defence is the sum of its three successor divisions.
  EV on the watch list, text only. RICH on 117 (all of 2018 and 2019), FAIR 49, CHEAP 43; AVOID 116, WATCHLIST 48, BUY 25, ACCUMULATE 20. Weak points: 2020 left out would turn 34 dates of 2021 CHEAP, at our own 4.84 39 RICH.
  Build a range in one --weekly run (a split by year adds 2019-12-30). Next: `gen_rhm_2022.py`, the Annual Report 2021 (2022-03-17), GENAI.
  2022-2026: 259 dates to 2026-12-18, none refused (`gen_rhm_2022.py`, README "RHM 2022-2026"). EPS from continuing operations, diluted from 2023: 2020 5.93 (the company's 5.88 goes), then 9.04, 10.64 (later 10.80), 13.02,
  17.83 (16.60 without the civil business), 22.29; 8 to 10 usable years. The company's "pre PPA" and "adjusted" EPS are not used. The pistons and the civil business leave as seams. From the Annual Report 2025 (2026-03-11) no report gives an
  Automotive figure: that signal is n/r. Outlooks changed during a year in 2022, 2023-01, 2025-12 (pro forma, without the civil business) and 2026. RICH on 257, FAIR on 2; AVOID 254, WATCHLIST 5; last date RICH, WATCHLIST.
  Few calls matter: a five-year P/E window moves 31 classes, EPS scaled with the outlooks 15. No report of 2021-2026 reserves its content against data mining or AI (searched 2026-12-24).
  The site prints a release's day in one of two forms by chance (`fetch_rhm.py` asks again). This is the last range.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 417, FAIR 78, RICH 495.
<!-- RHM notes end -->
<!-- ORLY notes start -->
  ORLY (O'Reilly Automotive, Inc., Nasdaq: ORLY, CIK 898173), the hundred-and-sixty-fifth ticker, sits in `staging/retrospective/ORLY` (2008-01-04 to 2026-12-18, 990 dates,
  none refused). Its builder is `retro/build_orly.py` (the TGT builder on a calendar year), its sheet comes from `retro/generators/orly/gen_orly.py`. EPS takes the company's figures without one-off
  items: 2004 $1.09, 2005 $1.41, 2008 $1.64 (reported $1.48), and the guides of 2008-2009 on the same basis. The releases guide EPS and comparable store sales, never total sales, so BASE is the
  latest quarter's sales growth. CSK Auto (closed 2008-07-11) stays in it as published: BASE runs +65% to +82%/yr from Q3 FY08 to Q2 FY09. That call holds 29 classes that comparable store sales
  would make RICH or FAIR. Releases count from EDGAR's acceptance, up to three trading days after the evening they were announced for. No dividend; the share count grows.
  CHEAP and BUY on all 105 dates of 2008-2009. Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (README "ORLY 2010-2013", `gen_orly_2010.py`, 209 dates): EPS and operating margin at the company's figures without one-offs: 2009 $2.26, 2010 $3.05
  (CSK investigation, note gain), 2011 $3.81 (refinancing), 2012 $4.75 as reported. Sales in dollars and operating margin are guided from the Q4 FY10 release (2011-02-23): growth on last
  year's sales and a guided step; before it the latest quarter's growth. Share repurchases since January 2011 are dated text; the ten-year share count still grows. 140 CHEAP, 52 RICH, 17 FAIR.
  2014-2017 (README "ORLY 2014-2017", `gen_orly_2014.py`, 208 dates): EPS as reported ($6.03, $7.34, $9.17, $10.73); no adjusted figure is published. The 2017 guides include the
  tax benefit of share-based pay (without it six classes move). Every release guides sales, margins and EPS. ECOMMERCE is read on each 10-K (`theme_reads`) and stays off the
  watch list: only the FY2016 10-K names online retailers, in its list of competitors and in no risk factor (the LOW rule). 167 RICH, 32 CHEAP (all in 2017), 9 FAIR.
  2018-2021 (README "ORLY 2018-2021", `gen_orly_2018.py`, 209 dates): EPS as reported ($12.67, $16.10, $17.88, $23.53); 2017 includes $0.59 from the tax law, for which no filing prints a
  figure without it (4 classes). The 2020 guide is withdrawn on 2020-04-23 (`withdrawn`, the LOW rule): 2019's EPS and the latest quarter's sales growth stand to February 2021 (17 classes).
  ECOMMERCE is on the watch list from the FY2017 10-K and EV from the FY2020 10-K, on their risk factors (`events`, text only); CRYPTO is out of scope. 75 CHEAP, 73 FAIR, 61 RICH.
  2022-2026 (README "ORLY 2022-2026", `gen_orly_2022.py`, 259 dates to 2026-12-18): EPS as reported ($31.10, $33.44, $38.47, $40.66, then $2.97 after the split). The 15-for-1 split of 2025-06-10
  is a `splits` record: `on_basis` in the builder restates earlier per-share facts from that day; before it, only words. The FY2021-FY2025 10-Ks keep the ten-year table without the share counts
  (`shares_sources`). GENAI and GLP1 are read as out of scope, ECOMMERCE and EV stay on the watch list. 220 RICH, 27 CHEAP, 12 FAIR; the ten-year P/E window is the largest lever (55 classes).
  Next: the week of 2026-12-21, the Q4 FY26 release and the FY2026 10-K; source ids from OR151.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 379, FAIR 111, RICH 500.
<!-- ORLY notes end -->
<!-- ADS notes start -->
  ADS (adidas AG, Xetra: ADS, Yahoo ADS.DE, euros), the hundred-and-sixty-sixth ticker, sits in `staging/retrospective/ADS` (2008-2009; README "ADS",
  `gen_ads.py`, sources AD1-AD10). 35 of 105 weekly dates built, 70 refused: the nine-month 2007, Q1 and half-year 2008 and Q1, half-year and
  nine-month 2009 releases are on no source the rules allow (`GATE.md`; www.adidas-group.com refuses this environment). Sources: the annual reports
  linked on company.adidas.com and ad hoc releases on presseportal.ch. Not used: GlobeNewswire, fashionnetwork.com, ots.at, eqs-news.com. EPS is
  diluted as published, continuing operations for 2004 and 2005: €2.57 (FY07), €3.07 (FY08), per share after the 4-for-1 split of 2006-06-06.
  Outlooks are words and one-sided bounds, no field; the "approaching 10.0%" operating margin of November 2008 is a guided step. BASE is
  currency-neutral sales growth for the year so far. Signals as NKE's: the adidas brand's order backlogs, gross margin, currency-neutral sales,
  inventories less sales, operating margin. CHEAP 26 (every date from 2008-11-07), FAIR 6, RICH 3 (spring 2008).
  2010-2013 (`gen_ads_2010.py`, AD11-AD18, AD60): 53 of 209 dates built, 156 refused (eleven interim releases, two results days). EPS €1.22, 2.71, 3.20
  (€2.93 restated from the Annual Report 2012), 2012 €3.78 before goodwill impairment (€2.52 with it). From 2010 the midpoint of the company's EPS range is the current-year EPS and
  its operating margin the guided step. No order backlog figure since the Annual Report 2009: n/r. RICH 50, FAIR 3: 2009's -60% EPS is every date's BEAR case (without it 18 classes move
  to CHEAP). finanzen.net, onvista.de, investegate.co.uk and hugin.info are closed to us. Outcomes and FINDINGS.md are hindsight only.
  2014-2017 (`gen_ads_2014.py`, AD19-AD59): all 208 dates built, every release on company.adidas.com. EPS without goodwill impairment, from continuing operations: €4.01 (2013; €3.93 restated), 3.05,
  3.54, 4.99. Net income outlooks over the latest diluted count printed are the current-year EPS; sales outlooks in figures (2016, 2017) are BASE's; 'up to' and 'at least' are words. From 2017-07-28
  the outlook is on the business without golf hardware and hockey (sales base €18.483B, margin from 8.40%). RICH 208, AVOID 208: 2009 is still every date's BEAR case. Outcomes are hindsight only.
  2018-2021 (`gen_ads_2018.py`, AD61-AD101): all 209 dates built. EPS €5.29 (2016 restated), 7.00 (without the one-time tax effect), 8.45, 9.70, 2.15; 2020 stays in (a near case of the distorted-year test). The 2020
  outlook is void from 2020-04-15 (`withdrawn`), so €9.70 stands to March 2021; dividend suspended to 2021-02-22. The 2021 outlook is without Reebok (base €18.435B, margin 4.0%). ECOMMERCE on the watch list from the
  Annual Report 2017 (text only). RICH 153, FAIR 47, CHEAP 9; the 34 FAIR and CHEAP dates from May 2021 rest on the margin step of the recovery. Outcomes and FINDINGS.md are hindsight only.
  2022-2026 (`gen_ads_2022.py`, AD102-AD164): all 259 dates built. EPS €2.31 (2020 without Reebok), 7.47, 4.24, 7.46. 2022 (€1.25; €350M of one-off costs after tax against €254M of net income) is a distorted year and 2023 (-€0.67) a loss: both out
  (`eps_excluded`), so €7.47 stands from March 2023 to March 2025 and 8 of 10 years are left. Outlooks from 2023 are operating profit: text. The margin step of autumn 2022 passes -100% (20 dates, no cap; no class). Annual reports whose hosted file is
  newer than the results count from the file (`report_texts`; text only); figures come from the release, fact sheet and supplement. GENAI and GLP1 out of scope, ECOMMERCE on the watch list. RICH 142, CHEAP 67, FAIR 50; the last date is CHEAP, BUY.
  Keeping 2022 moves 43 classes, 2023 35. Outcomes and FINDINGS.md are hindsight only.
  *Status 2026-12-24:* 764 weekly dates, 2008-03-07 to 2026-12-18, 226 refused, all before 2014. CHEAP 102, FAIR 106, RICH 556.
<!-- ADS notes end -->
<!-- MBG notes start -->
  MBG (Daimler AG in these years, DaimlerChrysler AG to October 2007; Xetra: DAI, Yahoo MBG.DE, euros; CIK 1067318), the hundred-and-sixty-seventh ticker, sits in
  `staging/retrospective/MBG` (2008-01-04 to 2009-12-30, 105 dates, none refused), from the company's 20-Fs and 6-Ks (`gen_mbg.py --urls` lists 29), each dated by EDGAR's
  acceptance in Stuttgart time. MBG is only the series key: models print Daimler AG and DAI. EPS is basic EPS from continuing operations: without one-time effects as the company
  printed it for 1997-2002 (2001 at €0.73), U.S. GAAP to 2004, IFRS from 2005. 2003 (a loss) and 2008 (special items take more than half) are excluded, so 2007's €4.67 stands
  through 2009. No EPS is guided; BASE is the 2007 revenue figure (0%), then the latest quarter's growth on the company's adjusted basis. Yahoo's closes need the factor 1.202288
  that `retro_tool.add_unlisted_factor` holds; the closes as traded match the 20-Fs' prices to the cent. Signals: car and truck unit sales, revenue, Cars return on sales,
  Group EBIT margin. CYCLICAL, no live theme. CHEAP 87, RICH 16, FAIR 2. Keeping 2008 at €1.71 would turn all 46 dates from 2009-02-18 to RICH; EPS from net profit
  would move 29. Details: README, "MBG". FINDINGS.md and outcome.json are hindsight.
  2010-2013: 209 more dates (2010-01-08 to 2013-12-30), none refused, all CHEAP (BUY 185, ACCUMULATE 24). `fetch_mbg_2010.py` and `gen_mbg_2010.py` append them. After the
  Form 15F of June 2010 the sources are the company's own sites (annual reports, 2013 fact sheets, and its Italian and Dutch press sites for the releases), used from the
  next Xetra day because they print no hour. 2009 (a loss, also without its special items) is excluded, so 2007's €4.67 stands until 2011-02-17; then €4.28, €5.32, €5.71. Fourth quarters
  of 2010-2012 are the year less its three quarters. CLOUD read as not relevant. Keeping 2008 at €1.71 would move 61 classes, a five-year P/E window 42.
  Next: 2003 leaves the window, the FY2013 EPS holds the gain on EADS shares, and 2012 is restated in the Annual Report 2013. Details: README, "MBG 2010-2013".
  2014-2017: 206 more dates (2014-01-03 to 2017-12-29), `gen_mbg_2014.py` and `fetch_mbg_2014.py`; 2014-02-07, 02-14 and 02-21 refused (GATE.md: no permitted source prints the 2013 EPS before 2014-02-21).
  EPS €6.40 (2013, EADS gain kept: 1.73x, under the test's double), 6.51, 7.87, 7.97; 2012 restated to €6.02. 2015 first at €8.08 (release), €7.87 from 2016-02-19 (fact sheet). Outlooks are words; BASE is the latest
  quarter's growth. CHEAP 153, FAIR 43, RICH 10. 2013 without its special items would move 128 classes, 2008 kept 119, a five-year window 125. Hosted fact sheets can be later than the results day: check the printed
  day and the file's. Next: Q4 2017 on 2018-02-01, two 2017 fact sheets (before and after new IFRS rules), the U.S. tax effect in the 2017 EPS. Details: README, "MBG 2014-2017".
  2018-2021: 209 more dates (2018-01-05 to 2021-12-30), `gen_mbg_2018.py` and `fetch_mbg_2018.py`, none refused. EPS €9.84 (2017), €9.61 from 2018-03-27 (new IFRS rules), 6.78, 3.39 (2020). 2019 is excluded (listed
  diesel and other items take it to 0.29 of what it is without them), so €6.78 stands through 2020. The Daimler Truck spin-off (2021-12-10, about a fifth of EPS) follows the seam: earlier closes as traded, €3.39 stands (0 classes on
  three other readings). Return on sales is that of Cars & Vans from 2020; EV on the watch list from 2021-02-19, CRYPTO out of scope. BASE swings from -29% to +49%. CHEAP 91, RICH 90 (all of 2021), FAIR 28. Keeping 2019 at €2.22
  would move 27 classes. Next: the 2021 results of February 2022, 2020 restated without trucks, the spin-off gain in the 2021 EPS (mirror test), truck unit sales end, the new name. Details: README, "MBG 2018-2021".
  2022-2026: 259 more dates (2022-01-07 to 2026-12-18), `gen_mbg_2022.py` and `fetch_mbg_2022.py`, none refused; the last range. Mercedes-Benz Group AG and MBG from 2022-02-02. EPS from continuing operations: €10.00 (2021, the €9.2B
  spin-off gain outside it), 13.55, 13.46, 10.19, 5.34; nine usable years on every date. The 2022 EPS comes from the results-day presentation until the fact sheet of 2023-03-13. Truck unit sales end with the Q4 2021 print: n/r, scored
  BASE. BASE takes reported growth (no currency figure in the reports). EV on the watch list; GENAI and GLP1 out of scope. CHEAP 176, RICH 60 (to 2022-02-18, August to October 2025, from 2026-02-13), FAIR 23; last date RICH, AVOID.
  2019 kept would move 31 classes, 2025 without its items 21, a five-year window 38, like-with-like at the spin-off 5. Details: README, "MBG 2022-2026". FINDINGS.md closes with all years; it and outcome.json are hindsight.
  *Status 2026-12-24:* 988 weekly dates, 2008-01-04 to 2026-12-18, 3 refused (February 2014). CHEAP 716, FAIR 96, RICH 176.
<!-- MBG notes end -->
<!-- LRCX notes start -->
  LRCX (Lam Research Corporation, CIK 707549, hundred-and-sixty-eighth ticker): 2008-2026, 990 weekly dates (2008-01-04 to 2026-12-18), none refused. `gen_lrcx.py`, `gen_lrcx_2010.py`, `gen_lrcx_2014.py`, `gen_lrcx_2018.py`, `gen_lrcx_2022.py`, `build_lrcx.py`, own rule-T thresholds.
  The fiscal year ends on the last Sunday of June. Closes as traded; the 10-Ks' 80 quarterly highs and lows of FY2000-FY2009 agree within 0.2%.
  The FY2007 10-K came late (2008-04-01) with FY2004-FY2006 restated: before it the FY2006 10-K's history and $2.34 stand, and the releases give no EPS or inventories (`n/r`, scored BASE). A 10-Q's figures replace a print's
  from its own day (`print_revisions`); the 8-K withdrawing the FY1997-FY2005 statements is text (`notes`).
  EPS is GAAP: Lam's "ongoing" figures exist for single quarters only (used for the quarter's margins). FY2003, a loss, takes the years before it, so the history starts with FY2004; FY2009, a loss, leaves only itself, so $3.47 stands through 2009.
  One revenue guide in a filing (2008-12-19, $270-285M); shipments guides are text. Signals: the MU and NVDA set; shipments, deferred revenue and regions display only. CYCLICAL on its own words. No dividend.
  CHEAP and BUY on all 105: BULL is the CAGR from FY2004's trough (59-108% a year). At BASE's rate instead 76 classes move, a history from FY2005 moves 40, a three-year window 27.
  2010-2013 (209 dates): GAAP $2.71, $5.79, $1.35, $0.66. FY2013 passes the one-off test narrowly (51% after tax; 0 classes). From the June 2012 quarter margins are GAAP for both quarters (`margin_basis`): the company's own then leave out
  amortization of acquired intangibles. Novellus (agreed 2011-12-16, closed 2012-06-05) is text, then in the reports; growth to June 2013 includes it. Revenue outlooks from the July 2013 release are guides (year-ago level); CLOUD does not apply.
  CHEAP 123, FAIR 10, RICH 76 (every date from 2012-07-27, when $1.35 replaced $5.79); last date RICH, AVOID. BASE is uncapped in 2010 (+266% a year). A cap of +20% moves 17 classes, the last four quarters' EPS 48, a three-year window 35.
  2014-2017 (208 dates from 2014-01-10): GAAP $3.62, $3.70, $5.22, $9.24, every year kept by the one-off test; the company's full-year $9.98 (Q4 FY17) leaves out amortization, so it is not used. FY2004 leaves the ten years with FY2014.
  A revenue guide in every release sets BASE (-9% to +59% a year). First dividend 2014-04-30 ($0.18 a quarter; $0.30, $0.45, $0.50), each rate from the first filing that states it. The KLA-Tencor agreement (2015-10-21 to 2016-10-06) is text.
  CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION do not apply. CHEAP 28, FAIR 24, RICH 156; last date CHEAP, ACCUMULATE. A five-year window moves 130 classes, a history from FY2010 79, a cap of +20% on BASE 43.
  2018-2021 (209 dates from 2018-01-05): GAAP $13.17, $13.70, $15.10, $26.90, every year kept by the one-off test (FY2018 at 78%, with $641M of tax on the US tax reform). FY2009 leaves the ten years on 2019-08-01.
  ASC 606 from FY2019 without restated years; shipments leave the releases with it. The 8-K of 2020-03-17 withdraws the guide (`withdrawn`): the latest quarter's growth sets BASE to July 2020. Dividend $1.10, $1.15, $1.30, $1.50.
  No theme applies (EV and CRYPTO read in 2020). CHEAP 63, FAIR 41, RICH 105; last date RICH, WATCHLIST. A three-year window moves 91 classes, BULL at BASE's rate 77, FY2013 left out 68, a cap of +20% on BASE 31.
  2022-2026 (259 dates from 2022-01-07 to 2026-12-18; 990 in all, complete): GAAP $32.75, $33.21, $29.00, $4.15, $5.76, every year kept by the one-off test. The 10-for-1 split of 2024-10-03 is a `splits` record (`on_basis`, the ORLY form).
  FY2012 and FY2013 leave the ten years in July 2022 and July 2023. The export rules (Q1 FY23 10-Q) and the workforce cut of January 2023 are text. GENAI and GLP1 do not apply; the FY2026 10-K's sentence on AI and obsolescence is quoted.
  Dividend $1.725, $2.00, $0.23 (after the split), $0.26, $0.33. CHEAP 39, FAIR 24, RICH 196; last date RICH, ACCUMULATE. A three-year window moves 93 classes, a five-year one 50, the last four quarters' EPS 38, BULL at BASE's rate 34.
  Next: Q2 FY22 (January 2022), FY2012 and FY2013 leaving with FY2022 and FY2023, GENAI and GLP1 readings. Details: README, "LRCX" and its parts by range. FINDINGS.md and outcome.json are hindsight.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 358, FAIR 99, RICH 533.
<!-- LRCX notes end -->
<!-- ORCL notes start -->
  ORCL (Oracle Corporation, CIK 1341439; to January 2006 CIK 777676) 2008-2009: 105 dates (2008-01-04 to 2009-12-31), none refused. Fact sheet `retro/facts/ORCL.json` from `retro/generators/orcl/gen_orcl.py`
  (rerun it, never edit the sheet), builder `build_orcl.py`, engine `orcl_engine.py.tmpl`. Fiscal year to May 31, the company's label. NASDAQ on every date; Yahoo's close is the price as traded.
  EPS is GAAP diluted: $0.81 (FY2007), $1.06, $1.09. Non-GAAP EPS also removes stock compensation and amortization: display only. Fiscal 2000 is excluded (gains on Oracle Japan shares, the mirror test), so history and
  window start with fiscal 2001 (June 2000). No filing gives a guide in numbers: the last full year's EPS stands, BASE is the latest quarter's revenue growth in constant currency plus the buyback, no margin step.
  Signals: new licenses, updates and support, total revenue, current deferred revenues, GAAP operating margin. CYCLICAL on the 10-Ks' own words (label only); watch list empty. First dividend 2009-03-19 ($0.05 a quarter).
  BEA and Sun are display-only notes from the first filing. CHEAP 104, FAIR 1; BUY 95, ACCUMULATE 7, WATCHLIST 3. Fiscal 2000 kept would move 37 classes, a five-year window 41, every signal at BEAR 50.
  Next: append to `SRC`, `PRINTS`, `TEN_K`, `WHY`; the Sun purchase closes in January 2010 and the releases' revenue lines change. Details: README, "ORCL". FINDINGS.md and outcome.json are hindsight.
  2010-2013 (209 dates, to 2013-12-31; `gen_orcl_2010.py`): EPS $1.21, $1.67, $1.96, $2.26. Sun's hardware lines are in revenue from the Q3 FY10 print and BASE keeps the bought growth, so BASE is +37% to +51% a year on
  2010-06-25 to 2011-06-17 (without the hardware 36 classes move from CHEAP). CLOUD is on the watch list from 2012-11-02 (text only). The SAP benefit ($306M, Q1 FY13) stays in. The accelerated dividend of December 2012 leaves the rate.
  NYSE from 2013-07-15 (`listings`). CHEAP 204, FAIR 5; BUY 190, ACCUMULATE 19. Next: `gen_orcl_2014.py`; watch the license and cloud line, the 2015 themes (`theme_reads`) and each 10-K's `cloud` words.
  2014-2017 (209 dates, to 2017-12-29; `gen_orcl_2014.py`): EPS $2.38, $2.21, $2.07, $2.21. The license and cloud line is split from the Q4 FY14 print and regrouped at Q4 FY17: signal 1 stays the sum of its successors (`lic_parts`; 0 classes).
  RICH 170, CHEAP 29, FAIR 10; BUY 111, AVOID 56, WATCHLIST 24, ACCUMULATE 18. Non-GAAP EPS as current-year EPS would move 139 classes. MICROS and NetSuite are display-only notes; CLOUD stays on the watch list, the 2015 themes are out of scope.
  Next: `gen_orcl_2018.py`; watch the revenue lines' names, the new revenue standard (restated figures are refused), the tax law of December 2017, and `cloud` and `theme_reads` for each 10-K.
  2018-2021 (209 dates, to 2021-12-31; `gen_orcl_2018.py`): EPS $2.97, $3.08, $4.55 (FY2019-FY2021; the last with a $2.3 billion tax benefit, kept). FY2018 ($0.90) is excluded for the tax law's $7.0 billion charge (`eps_excluded`): FY2017's $2.21 stands to June 2019.
  Cloud services share a line with support from the Q4 FY18 print: signal 1 is licenses alone, signal 2 that line (`lic_scope` "licenses"; 0 classes). FY19 year-ago columns are recast (`recast_note`); the FY2019 10-K restates FY2017 and FY2018. RICH 208, CHEAP 1;
  AVOID 159, WATCHLIST 39, ACCUMULATE 8, BUY 3. Non-GAAP EPS would move 76 classes. Next: `gen_orcl_2022.py`; the one-off test on FY2022 ($4.7 billion litigation charge), Cerner, new revenue lines, GENAI and GLP1 in `theme_reads`.
  2022-2026 (259 dates, to 2026-12-16; `gen_orcl_2022.py`): EPS $2.41, $3.07, $3.71, $4.34, $5.83 (FY2022-FY2026). FY2022's $4.7 billion litigation charge passes the one-off test (0.59) and stays in; it makes BEAR -47%/yr to the end; leaving the year out moves 44 classes.
  From the Q1 FY26 print the statement reports cloud and software: signal 1 stays licenses, signal 2 is cloud plus software support (`sup_parts`; the old line to the dollar). Revenue guides in numbers set BASE: FY26's +15% from 2025-06-13, the next quarter's from 2026-03-12
  (+18-20% to +38-42%). EPS guides are non-GAAP: display only. GENAI is on the watch list from the FY2024 10-K beside CLOUD. RICH 219, CHEAP 34, FAIR 6; AVOID 207, BUY 33, ACCUMULATE 10, WATCHLIST 9. Last date CHEAP, BUY. Non-GAAP EPS would move 76 classes.
  *Status 2026-12-24:* 991 weekly dates, 2008-01-04 to 2026-12-16, none refused. CHEAP 372, FAIR 22, RICH 597.
<!-- ORCL notes end -->
<!-- PANW notes start -->
  PANW (Palo Alto Networks, Inc., CIK 0001327567, New York Stock Exchange, Nasdaq from 2021-10-22; in staging, 2023-08-22 to 2026-12-18, 174 dates): the stock lists on
  2012-07-20. 237 dates before it have no close and 579 after it no full year of positive EPS (losses, and $0.00 for FY2012), so all are refused (`GATE.md`). The fiscal year
  ends on July 31. GAAP diluted EPS: FY2023 $1.28 ($0.64 after the two-for-one split of 2024-12-16) and FY2025 $1.60. **FY2024 is out** by the mirror test (a released
  valuation allowance; 79 classes if kept) and **FY2026** ($0.40) by the one-off test (fair value changes of CyberArk's notes and deal costs; 3 classes, `--keep-2026`).
  The non-GAAP EPS removes share-based compensation, so neither it nor its guides are used. BASE is the release's next-quarter revenue growth range, bought growth included.
  Signals: subscription and support revenue, deferred revenue, gross margin, expense gap, operating margin; rule T over FY2014-FY2023. DURABLE; GENAI on the watch list from
  the FY2026 10-K. RICH 128, CHEAP 39, FAIR 7: RICH turns CHEAP on 2025-08-20 because the anchor goes from $0.64 to $1.60 and BULL's floor to +58.1% a year.
  Details: retro/README.md, "PANW". `FINDINGS.md` and the outcomes are hindsight only.
  *Status 2026-12-24:* 174 weekly dates, 2023-08-22 to 2026-12-18, 816 refused (every date before 2023-08-22). CHEAP 39, FAIR 7, RICH 128.
<!-- PANW notes end -->
<!-- SAP notes start -->
  SAP (SAP AG, Xetra: SAP, Yahoo SAP.DE, euros; CIK 1000184), the hundred-and-seventy-first ticker, sits in `staging/retrospective/SAP` (2008-01-04 to 2026-12-18, 990 weekly dates).
  Facts only from its 20-Fs and results 6-Ks. Calendar years; U.S. GAAP diluted EPS to the FY2009 20-F, then IFRS from FY2006, years printed before the bonus shares of December
  2006 divided by four. Yahoo's closes before 2000-01-03 are a third too high (divided by nine, not twelve): `price_series_fix` corrects them in `build_sap.py` only, retro_tool.py is unchanged.
  No outlook gives EPS, so the last full year's stands. BASE is the outlook for software and software-related service revenue at constant currencies plus the operating margin step; from 2008-10-28 the
  range under the margin outlook serves, and the 2009 restructuring points SAP states are added back. FY2002 is a near case of the one-off test and is kept.
  Signals: software, support, total and services revenue, operating margin. 2008-2009: CHEAP and BUY on all 105 dates, because the ten-year window holds the multiples of 1998-2002: the class says nothing about timing
  (a three-year window moves 23 dates to RICH). Before the firewall: ln -sfn SAP.DE.json retro/.cache/SAP.json. Method, sources and checks: retro/README.md, "SAP". Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (209 dates): the FY2009 20-F (2010-03-26) is the seam, IFRS for FY2006 on and U.S. GAAP before. The TomorrowNow provision stays in EPS both ways (FY2010 EUR 1.52, FY2011 EUR 2.89),
  because SAP prints only its effect a share; the step to FY2011's figure makes 2012 CHEAP (also without TomorrowNow). Operating profit outlooks in euros (2012, 2013) give no margin step; "at least 10%" ends the range (`growth_ends`). A release on a
  weekly date needs evidence of its hour. Announced dividends are `dividends` records; the special EUR 0.35 is no rate. CLOUD is on the watch list from 2012-11-02 (`theme_reads`). CHEAP 149, FAIR 44, RICH 16.
  2014-2017 (208 dates): SAP SE from 2014-07-08 (`company_names`). IFRS EPS as published, no year out (FY2014 litigation, FY2015 restructuring of EUR 621M). From 2015-01-20 the outlook's line is cloud and
  software revenue, without premium support (field `line` on outlooks and prints). Operating profit outlooks in euros: no margin step. ECOMMERCE, STREAMING and ENERGY_TRANSITION are read as out of scope. RICH 150,
  FAIR 42, CHEAP 16; RICH on every date from 2015-10-16, so the class says nothing about timing there. Non-IFRS EPS would move 99 classes, a five-year window 43.
  2018-2021 (209 dates): RICH on every date, so the class says nothing about timing. IFRS EPS as published (EUR 3.35, 3.42, 2.78, 4.35), no year out (FY2019 restructuring of EUR 1.13B, FY2020 equity gains of
  EUR 1.36B) and none restated by IFRS 15 or 16. BASE stays on the cloud and software revenue outlook, cut in April 2020; that of 2020-10-25 prints levels alone, set against the 2019 figure of the same release.
  The Q1 2020 statement prints its tables as page images: `IMAGE` in gen_sap_2018.py holds the rows read by eye. EV and CRYPTO are read as out of scope. A five-year window moves 1 class.
  2022-2026 (259 dates): IFRS EPS from continuing operations (EUR 4.46, 1.94, 3.08, 2.65, 6.10). The release of 2023-04-21 recasts 2022 without Qualtrics (EUR 2.80) and is a vintage of its own; the FY2023 20-F
  restates 2021 (EUR 5.45). No year out, two near the line: FY2021's equity gains are read net of the losses, and FY2024's restructuring gives 50.05%. The Q4 2021 statement prints its tables as page images (`IMAGE` in
  gen_sap_2022.py). GENAI is on the watch list from 2026-02-27, the first 20-F to name AI as a rival. RICH 180, CHEAP 51, FAIR 28; last date FAIR, WATCHLIST. The class follows the EPS anchor: all 31 CHEAP dates of 2022
  rest on the equity gains, and a five-year window moves 35 classes.
  Regenerate the sheet with gen_sap_2022.py, never the four earlier generators without --check. Rebuild earlier ranges one by one: one run over the 2013-2014 seam leaves a stray 2014-01-03.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 321, FAIR 114, RICH 555.
<!-- SAP notes end -->
<!-- CSCO notes start -->
  CSCO (Cisco Systems, Inc., Nasdaq: CSCO, CIK 858877), the hundred-and-seventy-second ticker, sits in `staging/retrospective/CSCO` (2008-01-04 to 2009-12-31, 105 dates,
  none refused), a full-data batch on the INTC machinery (`build_csco.py`, `csco_engine.py.tmpl`, `retro/generators/csco/`). The fiscal year ends on the last Saturday of July; releases
  come after the close. Prices as traded: the last split (2000-03-23) is before the P/E window. EPS is GAAP diluted before the cumulative effect of an accounting change (FY04 $0.70);
  the non-GAAP figures remove share-based compensation and amortization. FY2001 is a loss and takes the years before it, so the history starts with FY2002 and the window on 2001-07-29.
  FY06 on carries share-based compensation, FY02-FY05 do not (a seam as published). The outlook is given on the calls, which are not filed: the last full year's EPS stands ($1.17, $1.31,
  $1.05), BASE is the latest quarter's net sales growth plus the buyback, and three 10-Qs' words on falling revenue are display only. No dividend. Signals: the INTC set, rule T
  over FY1998-FY2007. DURABLE, no live theme. CHEAP and BUY on all 105 dates; a five-year P/E window moves 18 classes and the signals at BEAR 22, all from August 2009; the EPS
  choices move none. Any CSCO profile
  or report in the repository is a 2026 analysis, never an input (retro/README.md, "CSCO"). Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (209 dates to 2013-12-31, none refused; README "CSCO 2010-2013"): GAAP EPS $1.33, $1.17, $1.49, $1.86, every year kept. FY2010 has 53 weeks, as published.
  The segment recast of 2011-03-09 is a vintage of its own (text only). Dividends from 2011-03-21 ($0.06, $0.08, $0.14, $0.17 a quarter, each from the first filing that states
  it). The 10-Q of 2011-05-25's 'relatively flat' is a 0% guide (`yoy_pct`); other 10-Q words stay display only. FY2002 leaves the history with the FY2012 10-K. CLOUD from
  2012-10-30: in scope, on the watch list, not company-acknowledged (text only). CHEAP 207, FAIR 2; BUY 200, ACCUMULATE 9; a five-year window moves 30 classes, the signals at
  BEAR 31. The builder refuses the 2015 themes, splits, restated prints and fiscal-year guides until encoded. Next: the Q2 FY14 release (February 2014), source ids from CSC55.
  2014-2017 (208 dates, 2014-01-10 to 2017-12-29, none refused; README "CSCO 2014-2017"): GAAP EPS $1.49, $1.75, $2.11, $1.90, every year kept (FY14's charges are 15% of pre-tax income).
  From the Q4 FY15 release (2015-08-13) each release states the next quarter's revenue growth as a range: that is BASE; its quarter margins and EPS are display only. Ranges for
  Q2 FY16-Q2 FY17 leave out the video equipment business sold on 2015-11-20, as published. FY2016 has 53 weeks. Dividends $0.19, $0.21, $0.26, $0.29 from each Q2 release. ECOMMERCE,
  STREAMING and ENERGY_TRANSITION out of scope, CLOUD still on the watch list (text only). CHEAP 41, FAIR 85, RICH 82; BUY 35, ACCUMULATE 17, WATCHLIST 74, AVOID 82. Close calls:
  the years without their one-offs move 85 classes, a five-year window 101, the signals at BEAR 108. Next: the Q2 FY18 release (February 2018), source ids from CSC76.
  2018-2021 (209 dates, 2018-01-05 to 2021-12-31, none refused; README "CSCO 2018-2021"): FY2018 ($0.02 after the Tax Act's $10.4 billion charge) is excluded and stays a gap ("ex-FY18"), so
  FY17's $1.90 stands until August 2019; then GAAP $2.61, $2.64, $2.50. Every release gives the next quarter's revenue range (BASE), through 2020 too; from the Q4 FY21 release the GAAP EPS
  guide's midpoint for FY2022 is the current EPS ($2.78, $2.83; `fy_guides`). ASC 606 without restated years; the video software business (sold 2018-10-28) as published; FY2021 has 53 weeks.
  Dividends $0.33, $0.35, $0.36, $0.37 from each Q2 release. EV and CRYPTO out of scope. RICH 193, FAIR 16; AVOID 193, WATCHLIST 14, ACCUMULATE 2; the signals at BEAR move 16 classes, a
  five-year window 11, the quarters' margin guides read as a step 18. Next: the Q2 FY22 release (February 2022), source ids from CSC96.
  2022-2026 (259 dates, 2022-01-07 to 2026-12-18, none refused; README "CSCO 2022-2026"): GAAP EPS $2.82, $3.07, $2.54, $2.55, $3.33, every year kept. Every release guides the next quarter's revenue (BASE; dollars from
  August 2023, read on the reported year-ago quarter) and the year's GAAP EPS (its midpoint is the current EPS; $4.41 for FY27). The FY2025 10-K revises the Q4 FY25 release ($2.61 to $2.55): the print is `restated` from
  2025-09-04. Splunk (closed 2024-03-18) as published. Dividends $0.38 to $0.42 from each Q2 release. GENAI and GLP1 out of scope (text only). RICH 208, FAIR 50, CHEAP 1; AVOID 188, WATCHLIST 45, ACCUMULATE 26; on the last
  date RICH and AVOID. A five-year window moves 88 classes, non-GAAP EPS 73, the quarters' margin guides as a step 68, the signals at BEAR 51. Source ids to CSC120; next print Q2 FY27 (February 2027).
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 354, FAIR 153, RICH 483.
<!-- CSCO notes end -->
<!-- NOW notes start -->
  NOW (ServiceNow, Inc., NYSE: NOW, CIK 1373715), the hundred-and-seventy-third ticker: 2008-2017, 288 dates built (2012-06-29 to 2017-12-29), 234
  refused (no close before the listing; `GATE.md`). The year to June 30, 2011 (GAAP $0.08 diluted) is the only usable year and anchors every date:
  2012-2016 are losses, and the six-month transition period of 2011 is not a year. It is kept although an accounting change added $6.4M to its revenue
  (a change in accounting is not a one-off); on the other reading every date is refused (`--asu-one-off`). The share counts from before the preferred
  stock converted (fiscal 2011, 2012) are left out as not comparable (TRGP's rule, against META's): 227 classes the other way. The P/E window drops
  each loss year, so it restarts every January. BASE is each release's next-quarter total revenue guide, in constant currency where stated; GAAP margin
  guides are below zero and give no step. Signals: CRM's set. DURABLE, no theme in scope. CHEAP 197, FAIR 66, RICH 25; BUY 283: at 302x to 1,630x
  earnings the class only says where the price sits in its own recent range. README, "NOW".
  2018-2021: 209 dates, none refused (`gen_now_2018.py`). $0.08 stands to 2021-01-22, as 2017 and 2018 are losses and 2019's $3.18 fails the mirror
  test (a $574M tax benefit); 2020's $0.59 passes both tests and anchors from 2021-01-29. BASE reads the subscription revenue guide in constant
  currency (total revenue is not guided). The margin step runs only where the guide and the last year's margin are above zero: it lifts BASE to
  +65-97% in 2020 (39 classes). CHEAP 89, FAIR 64, RICH 56; BUY 168.
  2022-2026: 259 dates to 2026-12-18, none refused (`gen_now_2022.py`). 2021, 2022, 2024 and 2025 pass the one-off tests; 2023's $8.42 fails the mirror test
  ($1,050M tax benefit), so 2022's $1.60 stands through 2024. Fiscal 2011 leaves with 2021. The 5-for-1 split of 2025-12-18 is encoded (`splits`,
  `on_basis`). BASE is the subscription guide in constant currency; the margin step runs on every date and is negative from April 2026 (10-11% guided on
  13.74%). GENAI is on the watch list from the FY2024 10-K (text only). CHEAP 238, FAIR 18, RICH 3; BUY 258: the window keeps 2020-2022's 214-958x, so
  CHEAP means far below its own old multiple, not cheap on earnings. Last date CHEAP / BUY ($79.49, 47.6x, below the bear case and the floor).
  *Status 2026-12-24:* 756 weekly dates, 2012-06-29 to 2026-12-18, 234 refused (every date before 2012-06-29). CHEAP 524, FAIR 148, RICH 84.
<!-- NOW notes end -->
<!-- INTU notes start -->
  INTU (Intuit Inc., Nasdaq: INTU, CIK 896878), the hundred-and-seventy-fourth ticker, sits in `staging/retrospective/INTU` (2008-01-04 to 2009-12-31, 105 dates,
  none refused), a full-data batch on the ADBE machinery (`build_intu.py`, `intu_engine.py.tmpl`, `retro/generators/intu/`). The fiscal year ends on July 31. Prices as
  traded: Yahoo matches the 64 quarterly highs and lows and four closes the 10-Ks print; splits 1999-10-01 (3:1) and 2006-07-07 (2:1). EPS is GAAP diluted from
  continuing operations; 1998 and 2001 are losses, 1999, 2000 and 2002 distorted (2002 narrowly), so history and P/E window start with FY2003 (2002-08-01).
  Current-FY EPS is the fiscal-year GAAP range's midpoint (FY2008's includes about $0.08 of discontinued operations, as published); BASE the next quarter's
  revenue range against the same quarter a year before (FY2007's quarters without IDMS); the guidance table's GAAP operating margin row is the guided step
  (none for FY2010). Signals are the ADBE set by rule T over fiscal 1998-2007; units and segment lines are text. No dividend, DURABLE, empty watch list. CHEAP and
  BUY on all 105 dates, robustness 8 of 8. Details and the notes for 2010-2013: README, "INTU".
  **2010-2013** (209 dates, none refused; `gen_intu_2010.py`): the same rules. Three sales recast the history (real estate 2010, Websites 2012, Financial Services and Health
  2013); a guide's year-ago quarter leaves out the business sold (10-K quarterly data, a difference of two printed totals, or the release's own rates until a 10-K prints it).
  Three 8-Ks between releases are guides (February, April and August 2013). Dividend from 2011-08-19; ten-year history from FY2012; CLOUD read as out of scope. CHEAP 177,
  RICH 25, FAIR 7. FY2002's exclusion moves 21 classes here (none in 2008-2009). Details and notes for 2014-2017: README, "INTU 2010-2013".
  **2014-2017** (208 dates, none refused; `gen_intu_2014.py`): the same rules. The FY2015 10-K recasts FY2011-FY2014 without Demandforce, QuickBase and Quicken; FY2015 ($1.45, lowered by ratable
  desktop revenue) is kept, so BEAR is about -51% a year from 2015-08-21. Ranges with a goodwill charge (May 2015, $0.88-0.90), gains on sales or ASU 2016-09 in them are used as published. Two 8-Ks between
  releases are guides (2014-02-12, 2017-02-08). ECOMMERCE, STREAMING and ENERGY_TRANSITION read as out of scope. RICH on all 208 dates, AVOID on 182. A three-year P/E window would move 113.
  Details and notes for 2018-2021: README, "INTU 2014-2017".
  **2018-2021** (209 dates, none refused; `gen_intu_2018.py`): the same rules. FY2017 and FY2018 take the new revenue standard's figures from the Q4 FY18 release (2018-08-24); Q1-Q3 FY19 deferred revenue is
  not comparable. Six 8-Ks between releases are guides; the one of 2020-05-07 withdraws FY2020's, and with no range until 2020-11-20 the last full year's EPS and the latest quarter's growth stand in. RICH 196, FAIR 1,
  CHEAP 12: those (2020-08-27 to 2020-11-13) come from the July 2020 quarter's +82.7% (the moved tax deadline) and are RICH on the full year's growth. EV and CRYPTO read as out of scope. Details and notes for 2022-2026:
  README, "INTU 2018-2021".
  **2022-2026** (259 dates, none refused, the last range; `gen_intu_2022.py`): the same rules. No filing restates a figure; two 8-Ks recast segments (2025-11-20, 2026-11-19: vintages of their own day, display only) and two give
  ranges between releases (2022-02-14, 2022-11-01). GENAI is on the watch list from the FY2023 10-K (text only), never re-filed. RICH 135, CHEAP 81, FAIR 43; the last date (2026-12-18, $277.76) is CHEAP / BUY at 13.7x
  against a 43.6x median: far below its own old multiple. FY2015's fall leaves BEAR on 2024-08-23 (-50.7% to -3.7% a year), a window effect that moves 50 classes to August 2025. Non-GAAP ranges would move 167.
  Details: README, "INTU 2022-2026".
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 375, FAIR 51, RICH 564.
<!-- INTU notes end -->
<!-- QCOM notes start -->
  QCOM (Qualcomm, Nasdaq; fiscal year to the last Sunday in September) **2008-2009** (105 dates, none refused; `gen_qcom.py`): EPS is GAAP diluted from continuing operations (the pro forma
  figures also leave out share-based compensation: display only). FY2001 is a loss and takes the years before it, so the history and the P/E window start with FY2002 (2001-10-01); FY2009's $0.95 is
  kept (the Broadcom settlement and the Korean fine are below the one-off test). Current-FY EPS is the GAAP range's midpoint; from 2009-01-29 to the Q4 FY09 release the company gives no EPS guidance,
  so FY2008's $1.90 stands. BASE is the next quarter's GAAP revenue range against the year-ago quarter; the July 2008 release gives none, so its own growth stands in. No margin is derived from the
  operating income ranges. Signals: the MU, NVDA and LRCX set; MSM shipments, device sales and segments are text. DURABLE, no theme live. Dividend from the first filing that states each rate.
  CHEAP on 96 dates, FAIR on the last 9 (from 2009-11-06, when FY2009's halved EPS becomes the worst year). Largest calls: FY2009 (9 classes), FY2002 kept (15), no derived margin (9).
  Every Q4 print has its 10-K the same evening. The 10-K/A of 2009-12-22 changes no figure. Details: README, "QCOM".
  **2010-2013** (209 dates to 2013-12-31, none refused; `gen_qcom_2010.py`): the FY2011 10-K moves FLO TV to discontinued operations and recasts FY2007-FY2010 ($2.04, $2.01, $1.07, $2.12) from 2011-11-03 only.
  FY2011 is $2.70, FY2012 $3.06 (53 weeks, as published), FY2013 $3.91. GAAP ranges stand as published with discontinued operations in (the PFE rule): the FY2012 ones hold $0.44 of spectrum gain (0 classes without it).
  Ten full years from the FY2012 10-K; FY2002 leaves then. CLOUD is read on each 10-K's words (`cloud_quote`): out of scope. Atheros, the holding structure and the 8-K/A of 2013-07-24 change no figure.
  CHEAP on 206 dates, FAIR 1, RICH 2 (January 2010). Largest calls: FY2002 left out (28 classes), BULL at BASE's rate (26), a three-year window (34); this range's own calls move 0-3.
  **2014-2017** (208 dates to 2017-12-29, none refused; `gen_qcom_2014.py`): FY2014 $4.40, FY2015 $3.22, FY2016 $3.81, FY2017 $1.65 (kept: 52.5% of the EPS without the two fines and the BlackBerry award; 1 class).
  GAAP ranges as published to 2015-10-30: the 8-K of 2015-02-09 puts the $0.58 NDRC charge in fiscal 2015's (35 classes without it). The Q4 FY15 release ends the yearly ranges (`no_year_guide`), so the last full
  year's EPS stands from 2015-11-06 (47 classes on the last four quarters). The April 2017 update is in no filing: not used. Themes read per 10-K (`theme_readings`), all out of scope; QWI is gone from fiscal 2014.
  CHEAP on 105 dates, FAIR 70, RICH 33 (the last 9 from 2017-11-03, at 37-42x FY2017's EPS). Largest calls: a three-year window (142 classes), BULL at BASE's rate (93), non-GAAP EPS (92), FY2009 out (50).
  **2018-2021** (209 dates to 2021-12-31, none refused; `gen_qcom_2018.py`): FY2018 is left out from 2018-11-08 as a distorted latest year ($(3.32); no figure without only the one-offs), its days out of the P/E window ("ex-FY18").
  A royalty error, not ASC 606, revises FY2017 to $1.64 and FY2018 to $(3.39): a vintage from the 10-Q, 2019-01-31. FY2019 $3.59 is kept on the net measure (183%), FY2020 $4.52, FY2021 $7.87. No yearly ranges; the
  8-K of 2018-02-20 estimates fiscal 2019 with NXP in it: void, not used (48 classes). The Apple and Huawei settlements stay in ranges and prints as filed (3 classes). EV and CRYPTO read as out of scope; the 10-Ks from
  FY2019 call the industry cyclical (DURABLE, the AVGO reading). The dividends of 2020 and 2021 are in the 10-Qs only.
  RICH on 199 dates, FAIR 10 (2020-03-20 and from 2021-11-05). Largest calls: FY2017 out too (93 classes), $3.13 for it (53), the 2018 estimate (48), non-GAAP EPS (47), a three-year window (46).
  **2022-2026** (259 dates to 2026-12-18, none refused; `gen_qcom_2022.py`; the last range, 990 dates in all): FY2025 is left out from 2025-11-06 (a $5.7 billion valuation allowance above its net income: $5.01 is 48.6% of the EPS without it),
  FY2024's $8.94 stands; FY2026's $12.70 holds the release of the same allowance and is kept (172%, under the mirror test's 200%): the last seven dates are CHEAP on it and RICH at $7.38. EPS from continuing operations: Veoneer's
  Non-Arriver parts are discontinued in FY2022-FY2024 ($11.41, $6.52, $8.94). No yearly range. Dividend raises are in the April 10-Qs. GENAI and GLP1 read as out of scope; the industry is cyclical, the business is not said to be (DURABLE).
  RICH on 108 dates, CHEAP 102, FAIR 49; the last date is CHEAP and BUY at $168.85, 13.3x. Largest calls: FY2019 at $1.96 (80 classes), non-GAAP EPS (54), BULL at BASE's rate (54), the last four quarters' EPS (53), FY2025 at $12.03 (45).
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 509, FAIR 139, RICH 342.
<!-- QCOM notes end -->
<!-- TXN notes start -->
  TXN (Texas Instruments Incorporated, NYSE, Nasdaq from January 2012: TXN, CIK 97476, hundred-and-seventy-sixth ticker): 2008-2026, 990 weekly dates (2008-01-04 to 2026-12-18), none refused. `gen_txn.py`, `build_txn.py`, own rule-T thresholds.
  Closes as traded; the annual reports' 176 quarterly highs and lows of 1996-2008 agree within 0.05%. All splits precede the P/E window (from 2003).
  EPS is GAAP diluted from continuing operations (Sensors & Controls, sold in 2006, is out). 2001 and 2002, losses, take the years before them, so the history starts with 2003 ($0.60, $0.96, $1.30, $1.69, $1.83, $1.45).
  Quarters use the company's figures without restructuring charges where a release prints them; no full year's EPS without them is published, so 2008 stays at $1.45, the anchor through 2009.
  Every release guides the next quarter's revenue, and a mid-quarter 8-K narrows it: each is a guide from its own day (year-ago level). Quarter EPS ranges and yearly items are text.
  Dividends count when a filing states them as declared ($0.08, $0.10, $0.11, $0.12); the September plans are notes. Signals: the MU and NVDA set; orders and book-to-bill are display only. CYCLICAL on its own words.
  CHEAP and BUY on all 105: BULL is the CAGR from 2003's low (19-41% a year). At BASE's rate instead 38 classes move, the last four quarters' EPS moves 34, a two-year window 26.
  Any TXN profile or report in the repository is a 2026 analysis, never an input (retro/README.md, "TXN").
  2010-2013 (`gen_txn_2010.py`, 209 dates): CHEAP 129, FAIR 20, RICH 60. GAAP EPS $1.15, $2.62, $1.88, $1.51 (2007 and 2008 are $1.82 and $1.44 from the FY2009 10-K); no full year's EPS without the charges is published.
  The 8-K of 2010-01-25 attached the wrong release; that of 2010-01-26 is the source. Quarters are as reported; the adjusted $0.36 of Q4 2012 leaves out amortization too, so it is a note.
  National Semiconductor (closed 2011-09-23) is text and charges. The 8-K of 2013-05-03 recasts segments without Wireless: a vintage for the segment lines, and `notes_since` keeps the notes made after the 10-K.
  Dividends $0.13, $0.17, $0.21, $0.28 as declared; the $0.30 planned in September 2013 is still a note. CLOUD does not apply. The class turns on each Q4 release, when the anchor EPS moves; every 2013 date from 01-24 is RICH.
  The next range starts with the Q4 2013 results (8-K of 2014-01-21); the FY2013 figures drop 2003 from the ten years.
  2014-2017 (`gen_txn_2014.py`, 208 dates): RICH and AVOID on all. GAAP EPS $1.91, $2.57, $2.82, $3.48; no full year's EPS without one-off items is published. The ten years start with 2004 from 2014-01-22.
  One revenue outlook a quarter, in the release: no 8-K narrows it any more. No orders are printed. The 2017 releases restate the year-ago quarters for ASU 2016-09 and 2017-07: compare a release's own two columns.
  Dividends $0.30, $0.34, $0.38 (rows of the Q4 releases) and $0.50 (declared in the Q3 2016 release); the $0.62 planned in September 2017 is still a note. No theme applies (ECOMMERCE, STREAMING and ENERGY_TRANSITION read on the 10-Ks).
  2018-2021 (`gen_txn_2018.py`, 209 dates): RICH 208, FAIR 1 (2019-02-01). GAAP EPS $3.61, $5.59, $5.24, $5.97; 2017 keeps its $0.75 tax charge (a fifth of net income; no full year's EPS without it is published).
  The 8-K of 2018-07-18 gives Q2 2018 revenue and EPS before the statements: a guide of one figure, not a print (one date). The April 2020 outlook is only wider. EV and CRYPTO do not apply.
  Dividends $0.62, $0.77, $0.90, $1.02 from the Q4 releases (the 10-Ks give yearly totals only); the $1.15 planned in September 2021 is still a note. The Lehi factory is text, from the 10-Qs.
  Largest calls: a two-year window 52 classes, three-year 27, the last four quarters' EPS 12, both changed 69. The next range starts with the Q4 2021 results (8-K of 2022-01-25).
  Largest call: the last four quarters' EPS with a two-year window, 13 classes; each alone 3 or 4. The class rests on BASE and BULL growth against the 15% hurdle, also at 17.7 times earnings.
  The next range starts with the Q4 2017 results (8-K of 2018-01-23), which hold the first figures for the tax law of December 2017.
  2022-2026 (`gen_txn_2022.py`, 259 dates): RICH 182, CHEAP 66, FAIR 11; the last date, 2026-12-18, is RICH and AVOID at $299.90, 55.0 times $5.45. GAAP EPS $8.26, $9.41, $7.07, $5.20, $5.45; no EPS without one-off items is published.
  From the FY2021 10-K there is no five-year table: three years a 10-K, earlier years from the latest 10-K that reported them. Costs of the Lehi factory before production are in "restructuring charges/other"; credits for factories lower depreciation (text).
  The agreement to buy Silicon Labs (8-K of 2026-02-04, not closed) outlasts the 10-K of two days later through `notes_since`. Dividends $1.15, $1.24, $1.30, $1.36, $1.42 from the Q4 releases; the $1.52 planned in September 2026 is a note. GENAI and GLP1 do not apply.
  The class turns on the Q4 releases of January 2022 (to CHEAP) and January 2024 (to RICH). Largest calls: the last four quarters' EPS with a two-year window 85 classes, a two-, three- or five-year window 64, 46 or 24, BULL at BASE's rate 61, the last four quarters' EPS 25.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 300, FAIR 32, RICH 658.
<!-- TXN notes end -->
<!-- PLTR notes start -->
  PLTR (Palantir Technologies Inc., CIK 0001321655, New York Stock Exchange, Nasdaq from 2024-11-26; in staging, 2024-02-07 to 2026-12-18, 150 dates): the stock lists on
  2020-09-30. 665 dates before it have no close and 175 after it no full year of positive EPS (FY2018 to FY2022 are losses), so all are refused (`GATE.md`). Calendar years.
  GAAP diluted EPS: FY2023 $0.09, FY2024 $0.19, FY2025 $0.63, all kept. FY2024 holds $131.3M of one-time stock appreciation rights costs; no full-year EPS without them is
  published, so they stay in (13 classes on the derived $0.22). The adjusted EPS removes stock-based compensation, so neither it nor the adjusted guides are used.
  BASE is the release's next-quarter revenue range on the year-ago quarter. Signals: revenue, deferred revenue (without customer deposits), gross margin, expense gap, operating
  margin; rule T over FY2019-FY2023. DURABLE; GENAI is the company's own product and off the watch list. Multiples of 179x to 1,055x rest on last year's small EPS.
  RICH 92, FAIR 57, CHEAP 1: RICH to 2025-11-05, then FAIR as growth guides and the $0.63 anchor lift the model. Tiers use a +111% to +165% slope: read the class.
  Details: retro/README.md, "PLTR". `FINDINGS.md` and the outcomes are hindsight only.
  *Status 2026-12-24:* 150 weekly dates, 2024-02-07 to 2026-12-18, 840 refused (every date before 2024-02-07). CHEAP 1, FAIR 57, RICH 92.
<!-- PLTR notes end -->
<!-- MRVL notes start -->
  MRVL (Marvell Technology Group Ltd., CIK 1058057, hundred-and-seventy-eighth ticker): 2008-2009, 105 weekly dates (2008-01-04 to 2009-12-31), none refused. `gen_mrvl.py`, `build_mrvl.py`, own rule-T thresholds.
  The fiscal year ends on a Saturday near January 31 (fiscal 2008 ended 2008-02-02). Closes as traded; 64 quarterly highs and lows in the 10-Ks of FY2002-FY2009 agree within 0.05%. Both splits (2004, 2006) precede every per-share figure used.
  EPS is GAAP (the company's non-GAAP figures also leave out stock compensation and amortization). The FY2007 10-K, late after the option review, restates the past: FY2004 is a loss and takes the years before it, FY2005 $0.11 and FY2006 $0.32 stand,
  FY2007 and FY2008 are losses and gaps. $0.32 anchors all dates to February 2009, FY2009's $0.23 those from 2009-03-06.
  Four 8-Ks guide the next quarter's revenue (2008-11-03 in stated growth, 2009-01-22, 2009-06-22 and 2009-10-26 in dollars); outlooks given on calls are not guides, sentences in 10-Qs and 10-Ks are display only.
  The 8-K of 2009-06-09 puts a $72M settlement into Q1 FY10 from its own day (`print_revisions`). Signals: the AMD and NVDA set, GAAP margins, start-up years in rule T. DURABLE: the 10-Ks call the industry cyclical. No dividend.
  CHEAP 94, FAIR 6, RICH 5 (December 2009); BUY 100. BULL grows EPS 190.9% a year to February 2009 (FY2005 to FY2006, the only change). A history from FY2006 moves 44 classes, a three-year window 39, BULL at BASE's rate 39, FY2007 at a derived $0.09 27.
  2010-2013 (`gen_mrvl_2010.py`): 209 more dates to 2013-12-31, none refused; 314 in all. FY2010 $0.54, FY2011 $1.34, FY2012 $0.99, FY2013 $0.54 (53 weeks). Restructuring recast into the year-ago cost lines in 2010: each release's own column.
  Numeric revenue guides sit in 10-Ks and 10-Qs too (one as a change on the quarter before, `seq_stated`); from February 2013 every release prints an outlook. First dividend from 2012-05-18 ($0.06 a quarter), repurchase program from August 2010.
  The Carnegie Mellon verdict of December 2012 ($1.17 billion) was never accrued in the range: text only. CLOUD is Marvell's own market. CHEAP 198, RICH 7 (to February 2010), FAIR 4; BUY 202.
  XBULL grows EPS 141.4% a year from March 2011 (FY2009 to FY2011, no cap). A three-year window moves 56 classes, signals at BEAR 43, a history from FY2006 22, trailing EPS 15, BULL at BASE's rate 14, non-GAAP EPS 11.
  2014-2017 (`gen_mrvl_2014.py`): 208 more dates to 2017-12-29, none refused; 522 in all. FY2014 $0.63 ($0.64 in the release), FY2015 $0.84, then $0.93 from continuing operations with the FY2017 10-K. FY2016 is a loss (Carnegie Mellon settlement) and
  FY2017 distorted (listed items of $173.2M against $44.0M of income): both out, so FY2015 anchors every date from 2015-02-20. FY2005 leaves the history with FY2015, FY2006 with FY2016.
  Late reports: Q3 FY16 (preliminary) is the latest print to 2016-07-15, the FY2016 10-K counts from 2016-07-22. The preliminary release of 2015-09-11 has no balance sheet: the inventory signal is not reported (BASE). Year-ago columns are each release's own.
  CHEAP 160, FAIR 32, RICH 16 (13 of them from 2017-10-06 on); BUY 152. BULL at BASE's rate moves 153 classes, a history from FY2010 146, a three-year window 114, signals at BEAR 110, non-GAAP EPS 75, trailing EPS 68, FY2016 at a derived $0.06 62.
  2018-2021 (`gen_mrvl_2018.py`): 209 more dates to 2021-12-31, none refused; 731 in all. The filer is Marvell Technology, Inc. (CIK 1835632) from 2021-04-20: fetch both CIKs; the models print the new name from 2021-04-23.
  FY2018 $0.85 (continuing operations) anchors every date from 2018-03-09: FY2019 and FY2021 are losses, FY2020 ($2.34) is distorted by a $1.12 billion gain and $763.0M of tax benefits. Usable years per vintage: 8, 7, 6, 5.
  The FY2018 10-K recasts FY2014 and FY2015 ($0.82, $1.00). Acquired revenue (Cavium, Inphi) stays in growth and guides. The FY2021 10-K has no five-year table. EV and CRYPTO have no word in the 10-Ks.
  RICH 185, FAIR 19, CHEAP 5 (December 2018); AVOID 182. A three-year window moves 74 classes, trailing EPS 36, FY2016 and FY2017 at derived figures 21, signals at BEAR 19, FY2020 at $2.34 18, FY2018 at $1.02 net 14, no guides 10, non-GAAP EPS 6.
  2022-2026 (`gen_mrvl_2022.py`): 259 more dates to 2026-12-18, none refused; 990 in all, the last range. FY2022 to FY2025 are losses, and FY2026 ($3.07) is distorted by a $1.83 billion gain on the automotive ethernet business: FY2018's $0.85 anchors every date.
  Usable years per vintage: 4, 3, 2, 1, 1, so the bounds rule gives XBULL, then BEAR, then BULL. FY2023 is out although it would be about $0.20 without its three listed items: no company figure says so. Releases print millions from Q1 FY23.
  GENAI is Marvell's own market; the FY2026 10-K also names it as a risk (quoted, out of scope). Lumentum, agreed 2026-11-01, is pending; its S-4's projections are no guides. From 2025 the P/E window holds only FY2018 and the current year's own days.
  RICH 259; AVOID 232, ACCUMULATE 12, WATCHLIST 8, BUY 7 (from 2026-11-06). Last date 2026-12-18: RICH, tier BUY, $175.20, 206x. A three-year window moves 130 classes, FY2020 at $2.34 83, non-GAAP EPS 60, FY2016 and FY2017 at derived figures 53,
  FY2023 at $0.20 16, trailing EPS 11, signals at XBULL 10, FY2026 at $3.07 4.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 457, FAIR 61, RICH 472.
<!-- MRVL notes end -->
<!-- ASML notes start -->
  ASML (ASML Holding N.V., Euronext Amsterdam: ASML, Yahoo ASML.AS, euros; CIK 937966), the hundred-and-seventy-ninth ticker, sits in `staging/retrospective/ASML` (2008-2026, 990 weekly dates, none refused).
  Facts only from its 20-Fs and results 6-Ks (a release counts from its dateline). U.S. GAAP diluted EPS throughout. FY2003, a loss, takes the years before it: history from FY2004, P/E window from 2004-01-01.
  Yahoo's 8:9 factor of 2007-10-01 (nine shares for eight and EUR 2.04 repaid) is undone in `build_asml.py` only (`price_series_fix`): ASML restated no EPS or price for it, and the closes of 2004-2008 then equal the 20-Fs' tables to the cent.
  No outlook gives EPS, so the last full year's stands (EUR 0.74 through 2009). BASE takes the next quarter's net sales as a level, else the year's as a growth rate, else the latest quarter's growth; a one-sided "above" gives no figure
  and ends the old outlook; shipments and gross margins are words. Signals: the MU and LRCX set; net bookings and backlog are shown, not scored. CYCLICAL (label only).
  2008-2009: CHEAP and BUY on 54 dates, RICH on 51 from 2009-01-16, when FY2008's EUR 0.74 replaces EUR 1.44: the class follows the anchor, not the price. Leaving FY2008 out would move 40 classes.
  Before the firewall: ln -sfn ASML.AS.json retro/.cache/ASML.json. Method, sources and checks: retro/README.md, "ASML". Outcomes and FINDINGS.md are hindsight only.
  2010-2013 (209 dates): FY2009, a loss, leaves only itself, so €0.74 stands through 2010, then €2.33, 3.42 and 2.68. The 77-for-100 exchange of 2012-11-26 (€9.18 repaid) is undone like that of 2007
  (`later_price_series_fixes`): the 20-F restates no EPS or price. Outlooks of up to +281% on the year-ago quarter enter BASE uncapped. A year's sales figure beside a one-sided bound is used (Q4 2011).
  CHEAP 113, FAIR 55, RICH 41; BUY 168. A cap at +30% would move 64 classes, a two-year P/E window 110, the exchange left in 23. CLOUD: no 20-F has the word.
  2014-2017 (208 dates): €2.34, 2.72, 3.21 and 3.44, U.S. GAAP as printed (no EPS without Cymer's or HMI's accounting is given). Every release gives the next quarter's sales as a level. The ten-year cut drops FY2004 from 2015-01-21.
  Aims for 2020 (EUR 10 billion, more than EUR 8 a share), bookings and backlog are words. The purchase of HMI closes for the models on 2017-01-18, the first release to say so. The 20-F for 2016 prints early 2016's prices less the dividend: the closes stay as traded.
  RICH 189, FAIR 17, CHEAP 2; AVOID on every date from 2014-06-06: the multiple (22 to 46 times the last full year's EPS) sets the class. A two-year P/E window would move 71 classes, the exchange of 2012 left in 31.
  No 20-F has the words of ECOMMERCE, STREAMING or ENERGY_TRANSITION. gen_asml_2014.py, sens_asml_2014.py.
  2018-2021 (209 dates): €4.91, 6.08, 6.15 and 8.48. ASC 606 restates FY2016 to €3.64 and FY2017 to €4.79 from 2019-01-23, when the release's presentation first prints them (`restates`); no quarter of 2017 is restated, so 2018 is compared with it as printed.
  The update of 2020-03-30 replaces January's outlook; the one withheld on 2020-04-15 gives no figure (`withheld`), so the last quarter's growth stands. Interim dividends from October 2019 state no rate for the year. The backlog leaves the tables in 2018, the price table the 20-F after FY2017.
  RICH 198, FAIR 11; AVOID 195: 25 to 90 times the last full year's EPS. A two-year P/E window would move 61 classes, FY2009 kept 30, the outlooks as words 25. EV and CRYPTO: not in the 20-Fs. gen_asml_2018.py, sens_asml_2018.py.
  2022-2026 (259 dates, the last range, to 2026-12-18): €14.34, 14.13, 19.89, 19.24 and 24.71; still 20-F and 6-K, U.S. GAAP first. Every release gives the next quarter's sales as a level; the year's beside it is words (`year_words`; 55 classes if it came first).
  The results of October 2024 count from their dateline, 2024-10-15 (the close fell 16% that day). Net bookings end with the release of 2026-01-28; they were never a signal. From July 2025 the statements are page images with a text line a page (`flat()`).
  RICH 157, CHEAP 54, FAIR 48; the last date is FAIR, BUY at €1,322.60, 53.5 times €24.71. A P/E window of two to five years would move 87-117 classes, every one toward CHEAP, the outlooks as words 83, the last four quarters' EPS 70.
  GENAI is a demand driver in the 20-Fs, GLP1 is not in them. Mistral AI enters with the release of 2025-10-15. gen_asml_2022.py, sens_asml_2022.py.
  *Status 2026-12-24:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 223, FAIR 131, RICH 636.
<!-- ASML notes end -->
<!-- GE notes start -->
  GE (General Electric Company, CIK 40545), the hundred-and-eightieth ticker, in staging: README section "GE", `gen_ge.py`, `build_ge.py`, `ge_engine.py.tmpl`, `controls_ge.py`, `sens_ge.py`.
  2008-2009 (105 dates, none refused): diluted EPS from continuing operations before accounting changes, from five vintages: the 8-Ks of 2007-10-12, 2008-01-18 and 2008-10-08 restate past years beside the two 10-Ks.
  Every release came before the open on a Friday and dates its own week. "At least $2.42" for 2008 is a bound; 2009 has no company guide, so FY08's $1.78 stands all year (12 classes on the last four quarters' EPS).
  No revenue guide: BASE is the latest quarter's growth. Signals: industrial sales and GECS revenues (the two sides of the statements), total revenues, segment profit on revenues, pre-tax margin.
  Dividend $0.10 a quarter from 2009-03-02, the day the cut counts. DURABLE. Yahoo's four later factors are undone in the builder and never named in a model.
  CHEAP on all 105 dates and BUY on all 105, under the 10th percentile of a window that still holds 1999 to 2001.
  2010-2013 (209 dates, none refused; `gen_ge_2010.py`, `sens_ge_2010.py`): no EPS or revenue guide in numbers, so the last full year's GAAP EPS stands ($1.03, $1.15, $1.23, $1.39). Each 10-K restates past years; the Q4 releases of
  2010-2012 already restate the year before (`restates`). Four 8-Ks recast segments (`segment_recasts`: 2010-02-19, 2010-05-07, 2012-03-19, 2012-12-13). GECS is GECC from the Q1 2012 release (`fin_name`). NBC Universal leaves in 2011 (49% kept) and 2013.
  Dividends enter from the first GE filing, often the next release. CLOUD out of scope; "airline industry is highly cyclical" is a customer, so DURABLE. RICH 166, CHEAP 36, FAIR 7; 2009's fall of 42% sets BEAR (56 classes without it).
  2014-2017 (208 dates, none refused; `gen_ge_2014.py`, `sens_ge_2014.py`): the exit from GE Capital restates past years five times; the 8-Ks of 2015-05-08 and 2015-08-07 are vintages. FY2015 ($0.17 with $7.7 billion of exit charges) is excluded, so
  2014's $0.94 stands for 2016. EPS ranges on other bases (`eps_other`: $1.10-1.20 for 2015, $1.60-1.70 for 2017) are shown, not used: 37 classes at $1.65. From Q4 2014 the releases filed are tables alone. GECC is GE Capital from the Q4 2015 release.
  Synchrony Financial left by exchange, no distribution. No GE filing of the range states the dividend cut of November 2017: $0.24 stands. ECOMMERCE, STREAMING, ENERGY_TRANSITION read, out of scope. RICH 197, CHEAP 7, FAIR 4 (CHEAP from November 2017).
  2018-2021 (209 dates, none refused; `gen_ge_2018.py`, `sens_ge_2018.py`): 2017-2019 are losses and 2020 a profit only through BioPharma; Adjusted EPS also leaves out benefit costs that recur, so all four years are excluded and 2016 stands ($1.00, $0.85 from
  the 8-K of 2018-04-13 on the new revenue standard, $0.74 without Baker Hughes, $5.92 after the reverse split). Ranges for Adjusted EPS are shown (`eps_other`; `withdrawn` 2020-04-09): 72 classes if used. Five usable years remain in 2021.
  Wabtec (2019-02-26, Yahoo 104:100) is a distribution, undone for the days before. The 1-for-8 reverse split of 2021-08-02 is converted in the builder (`on_basis`). The Q2 and Q3 2021 statements come from the 10-Q (`detail_source`).
  Dividend $0.12 from the Q4 2017 release, $0.01 from 2018-10-30. EV and CRYPTO out of scope. CHEAP 201, RICH 5, FAIR 3.
  2022-2026 (259 dates to 2026-12-18, none refused; `gen_ge_2022.py`, `sens_ge_2022.py`): 2021 and 2022 (loss, or distorted: $0.53, $0.97) and 2023 ($5.26 of gains on stakes in $7.98) are excluded, so 2016's $5.92 stands to 2025-01-17, then $6.09 and $8.05
  as reported. Ranges for Adjusted EPS are shown, not used: 140 classes if used, 214 with 2021-2023 at Adjusted EPS. Two to four usable years. GE HealthCare (2023-01-04) and GE Vernova (2024-04-02) are distributions (99 classes if Yahoo's factors stay in).
  Three 8-Ks that print years without a spun-off business are vintages (2023-02-15, 2023-04-25, 2024-04-11). `fin_name` Insurance: the run-off business is the financial side from the Q4 2021 release. `company_names`: "operating as GE Aerospace" from 2024-04-02.
  CYCLICAL from the FY2023 10-K. GENAI and GLP1 out of scope. CHEAP 190, RICH 36, FAIR 33; the last date is RICH, WATCHLIST. SERIES.md, FINDINGS.md and outcomes are hindsight.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 539, FAIR 47, RICH 404.
<!-- GE notes end -->
<!-- DIS notes start -->
  DIS (The Walt Disney Company, NYSE: DIS, CIK 1001039), the hundred-and-eighty-first ticker, sits in `staging/retrospective/DIS` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data
  batch on the HAL machinery (`build_dis.py`, `dis_engine.py.tmpl`, `retro/generators/dis/`). The fiscal year ends on the Saturday closest to 30 September (30 September to fiscal 2004). Yahoo's
  10000:9865 factor of 2007-06-13 is the ABC Radio distribution: undone, so earlier days are as traded (152 quarterly highs and lows match the 10-Ks). EPS is diluted from continuing operations, the
  company's own figure without one-offs where a filing prints it (2000-2002, 2006-2009); fiscal 2001 stays in at $0.63 ($0.11 reported). 2008 is $2.27, then $2.28 from the Q4 FY09 release. No guide in
  numbers: the last full year's EPS stands and BASE takes the latest quarter's revenue growth. Signals: Media Networks, Parks and Resorts and total revenue, the segment margin and that margin after
  corporate costs; rule T over fiscal 1998-2007. The 8-K of 2009-02-03 (Interactive Media) is a vintage that changes segments only. The dividend is declared once a year and enters from the 10-Q. DURABLE;
  no theme in scope; seven later names join the anachronism list. CHEAP and BUY on all 105 dates: no encoding moves a class, a five-year window moves 16, a three-year one 52. Any DIS profile or
  report in the repository is a 2026 analysis, never an input (retro/README.md, "DIS").
  DIS 2010-2013 (2010-01-08 to 2013-12-31, 209 dates, none refused; `gen_dis_2010.py`, `sens_dis_2010.py`): EPS without items 2010 $2.07, 2011 $2.54, 2012 $3.07, 2013 $3.39. Still no guide in numbers; the Lucasfilm
  papers give dilution in words only. The Q4 FY10 8-K came a day after the release and counts from 2010-11-15; Q4 FY10 (-1.3%) has one week fewer and stays as published. The recast 8-K of 2010-02-18 moves nothing.
  Net debt is computed from the balance sheet from Q2 FY13. CLOUD is out of scope (the 10-Ks do not use the word); nine later names join the anachronism list. CHEAP 132, FAIR 42, RICH 35: a five-year window moves
  163, fiscal 2001 11 to 14. The 48 models from 2009-02-05 had a wrong sentence on repurchases, corrected in text only. Outcomes, SERIES.md and FINDINGS.md are hindsight.
  DIS 2014-2017 (2014-01-10 to 2017-12-29, 208 dates, none refused; `gen_dis_2014.py`, `sens_dis_2014.py`): EPS without items 2014 $4.32, 2015 $5.15 (53 weeks, the extra one in Q4, as published), 2016 $5.72, 2017 $5.70. No guide in
  numbers. From June 2015 a dividend for each half of the year: the rate is twice the latest. STREAMING (2015-08-04) is in scope by the releases' own "decline in subscribers": watch list from 2015-08-06, re-filed as DISRUPTION_EXPOSED
  by the ACN rule (P/E at the 30th percentile or lower, or Media Networks revenue below -3%) from 2017-11-10; labels only. Consumer Products and Interactive are one segment from Q1 FY16. BAMTech and the Fox agreement of 2017-12-14 add
  no input. Six later names join the anachronism list. RICH 204, FAIR 4: a five-year window moves 42 classes, the last four quarters' EPS 25, no DIS encoding more than 3. Outcomes, SERIES.md and FINDINGS.md are hindsight.
  DIS 2018-2021 (2018-01-05 to 2021-12-31, 209 dates, none refused; `gen_dis_2018.py`, `sens_dis_2018.py`; CIK 1744489 from 2019-03-20): EPS 2018 $7.08 without items; from fiscal 2019 the company's figure also excludes recurring amortization,
  so 2019 ($6.27, then $6.26) and 2021 ($1.11) are as reported and the loss year 2020 is excluded (the CMCSA and BMY rule; 26 classes at the company's figures). Segment 8-Ks are vintages (2019-01-18, 2021-02-02, 2021-04-05). The signals follow Linear Networks from Q1 FY21
  and the parks, experiences and products segment from Q1 FY19 (`lines` on a print). Growth is as published, 21st Century Fox included (43 classes). Dividend zero from 2020-05-06. STREAMING on the watch list, re-filed on 31 dates; EV and CRYPTO out of scope. RICH 121, CHEAP 59,
  FAIR 29; from 2021-11-12 the P/E on $1.11 is 132-144x, kept as the engine gives it. Build the range in one --weekly call. Outcomes, SERIES.md and FINDINGS.md are hindsight.
  DIS 2022-2026 (2022-01-07 to 2026-12-18, 259 dates, none refused; `gen_dis_2022.py`, `sens_dis_2022.py`): EPS as reported 2022 $1.75, 2024 $2.72, 2025 $6.85, 2026 $5.63; fiscal 2023 ($1.29) is excluded by the one-off test, like 2020. The guides from Q1 FY24 are for the
  company's adjusted EPS, which leaves out recurring amortization: display only (128 classes with them and the company's figures). Releases come before the open from 2024-05-07. The networks' signal reads Linear Networks plus Sports from Q4 FY23, Sports alone from Q1 FY26; the parks' signal Experiences.
  Segment 8-Ks are vintages (2023-10-19, 2026-11-17). Dividend again from 2024-01-17. GENAI and GLP1 out of scope; STREAMING re-filed on 134 dates. RICH 201, CHEAP 58 (from 2025-11-14, when the $6.85 arrives): the EPS basis moves 112 classes, a five-year window 192, and the 53rd week carries the last
  three dates. Four later names join the anachronism list. Outcomes, SERIES.md and FINDINGS.md are hindsight.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 354, FAIR 75, RICH 561.
<!-- DIS notes end -->
<!-- AIG notes start -->
  AIG (American International Group, Inc., NYSE: AIG, CIK 5272), the hundred-and-eighty-second ticker, sits in `staging/retrospective/AIG`
  (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data batch: `build_aig.py` (PGR's insurer builder with C's split handling),
  `aig_engine.py.tmpl` (CB's signal set, AIG's own rule-T thresholds) and `retro/generators/aig/`. A print is the release plus the 10-Q or 10-K
  filed with it, because the releases carry no consolidated revenues. EPS is GAAP before cumulative effects; "adjusted net income" is display only.
  FY2007 is kept at $2.39 with the credit default swap marks in it (18 classes, the largest call); FY2008 is a loss and out. BASE is the quarter's total
  revenue growth, uncapped (-229% to +2,801%; no class moves). Prices are as traded: Yahoo's 1:20 split of 2009-07-01 is undone before it, and earlier
  per-share facts are x20 after it. The government's facility, preferred stock and stake are text (`capital`). DURABLE, no live theme. CHEAP 87, RICH 16, FAIR 2.
  Next range: the Q4 2009 print needs `ytd_sales_pct` (a negative year-ago quarter), and the EPS line needs a decision first (discontinued operations,
  the two-class method). Details: `retro/README.md`, "AIG".
  2010-2013 adds 209 dates (2010-01-08 to 2013-12-31, none refused; `gen_aig_2010.py`, `sens_aig_2010.py`). EPS is the continuing operations line. 2008 and 2009 are losses;
  2010 (the AIA gain) and 2011 (the tax allowance release) are out by the mirror test, so FY07's EPS ($47.80 down to $22.75 through three recasts) anchors every date to 2013-02-15 and FY12's
  $4.44 the rest: CHEAP 163, then RICH 46, a change of anchor, not of price. AIG's own normalized or operating figures would move 41 to 52 classes (not used, the CB rule). Q2 2013 counts from
  its 10-Q. The January 2011 warrants are text; Yahoo books them as an $8.70 dividend, a scoring matter. CLOUD read on the 10-Ks. Next range: the anchor is FY12's $4.44; FY2013's 10-K is unread.
  2014-2017 adds 208 dates (2014-01-10 to 2017-12-29, none refused; `gen_aig_2014.py`, `sens_aig_2014.py`). The anchor is FY12's $4.44, FY13's $6.08, FY14's $5.24, then FY15's $1.65 from 2016-02-23, because FY2016
  ($(0.70)) is a loss; FY2012 becomes $2.04 with the aircraft lessor back in continuing operations and stays narrowly. The releases print no consolidated revenues: a quarter counts from its 10-Q or 10-K (8 dates wait).
  From Q4 2014 the combined ratio is Commercial Insurance's. ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on the 10-Ks (`theme_notes`), none live. RICH 180, CHEAP 28 (all 2014-02-21 to 2015-02-20); no call tested
  moves a class after 2015-10-30. The 2011 share exchange in BASE's trend is the largest call (43 to 67 classes). Next range: FY2017 (Tax Act) and the new General Insurance segment are unread.
  2018-2021 adds 209 dates (2018-01-05 to 2021-12-31, none refused; `gen_aig_2018.py`, `sens_aig_2018.py`). FY2017 (the Tax Act), FY2018 ($0.04, one-offs of $470M over $36M of income) and FY2020 (the Fortitude sale) are out as distorted,
  so FY15's $1.65 anchors every date to 2020-02-21 and FY19's $3.69 the rest. The combined ratio is General Insurance's from the Q4 2017 report. Quarters count from the 10-Q or 10-K, often filed during market hours. The FY2017 vintage starts with
  2008's negative revenues: no revenue CAGR, a flat bridge (display only). The FY2020 10-K has no five-year or quarterly table. The Q3 2021 release prints the earlier year first. EV and CRYPTO are read, none live. RICH 160, CHEAP 31, FAIR 18:
  leaving FY2015 out moves 106 classes, letting any of FY2016-FY2018 in 66. Next range: the anchor is FY19's $3.69; the Q4 2021 release and FY2021 10-K are unread.
  2022-2026 adds 259 dates (2022-01-07 to 2026-12-18, none refused; `gen_aig_2022.py`, `sens_aig_2022.py`). The anchor is FY21's $10.82, FY22's $13.01, FY23's $4.98, then without Corebridge (Life and Retirement) $3.74 from the recast 8-K
  (2024-06-25), FY24's $4.07 and FY25's $5.43. No filing recasts 2021, so $11.95 stays in the history with Corebridge in it: BEAR about -70% a year (pro forma $2.38 unused, 65 classes). FY22 is kept with the Fortitude derivative gain.
  CYCLICAL from the FY2023 10-K ("historically cyclical", the CB and PGR rule; label only). The Investor Day targets of 2025 are not encoded. GENAI and GLP1 are read, none live. RICH 141, CHEAP 108, FAIR 10; the company's adjusted figures
  would move 141 to 170 classes. Last date: CHEAP, WATCHLIST. The series is complete to 2026-12-18.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 417, FAIR 30, RICH 543.
<!-- AIG notes end -->
<!-- HPQ notes start -->
  HPQ (Hewlett-Packard Company, NYSE: HPQ, CIK 47217), the hundred-and-eighty-third ticker, sits in `staging/retrospective/HPQ` (2008-01-04 to 2009-12-31, 105 dates, none refused), a
  full-data batch on the CSCO machinery (`build_hpq.py`, `hpq_engine.py.tmpl`, `retro/generators/hpq/`). The fiscal year ends on October 31; releases come after the close. Prices as traded, equal
  to the ranges the 10-Ks print. EPS is GAAP diluted; the non-GAAP figures remove amortization. FY2002 is a loss and takes the years before it, so history starts with FY2003 and the window on
  2002-11-01; FY2005 ($0.82) stays by $21M. Current-year EPS is the midpoint of the latest GAAP range; BASE is the next quarter's revenue guide, less the currency effect where the filing states it
  (Q1 and Q2 FY09). Three preliminary-results 8-Ks are guides, not prints; the year they guide becomes current with the Q4 release. EDS (August 2008) is in the FY09 guides. Signals: the INTC and CSCO set,
  rule T over FY1998-FY2007. The Q4 FY09 release restates fiscal 2009's quarters (`restated_quarters`). DURABLE; OFFSHORE on the watch list, company-acknowledged. Seven later names join the
  anachronism list. CHEAP and BUY on all 105 dates; a three-year window moves 10 classes, the signals at BEAR 20, all from July 2009. Any HPQ profile or report in the repository is a 2026 analysis,
  never an input (retro/README.md, "HPQ"). Outcomes and FINDINGS.md are hindsight only. A later range starts with the Q1 FY10 release (February 2010).
  2010-2013 (209 dates, none refused; `gen_hpq_2010.py`, `sens_hpq_2010.py`): CHEAP and BUY on all; a three-year window moves 38 classes, a five-year one 13, FY2012 as a fresh start 6, the signals at BEAR 4.
  FY2012 ($(6.41), goodwill impairments) is out by itself and stays a gap: the $4.05 also removes amortization. 'At least $4.27' is a bound ($4.50 stands), a guided loss no guide (FY2011's $3.32 stands).
  No revenue guide from November 2011: the latest quarter's growth stands in. The Q1 FY10 print is revised in March 2010 (`print_revisions`), fiscal 2012's segments recast on 2013-02-21 (a vintage). Dividends
  $0.12, $0.132, $0.1452 from the release that states each. CLOUD on the watch list from 2012-11-02, company-acknowledged. A later range starts with the Q1 FY14 release (February 2014), source ids from HQ73.
  2014-2017 (208 dates, none refused; `gen_hpq_2014.py`, `sens_hpq_2014.py`): CHEAP 117, FAIR 52, RICH 39. The separation of 2015-11-01 (one Hewlett Packard Enterprise share for each share; HP Inc. from 2015-11-06) is a
  distribution: Yahoo's 2202:1000 is undone before 2015-11-02, prices as traded. All 113 dates after it turn RICH if the factor is kept, so read those classes as an effect of the seam. The 8-K of 2016-04-27 restates FY2011-FY2015
  from continuing operations (a vintage; FY2012 returns at $0.90); FY2010 and earlier keep the enterprise businesses, and that step sets BEAR at -66%/yr. GAAP ranges set EPS; no revenue guide. Inventory growth is n/r for
  Q1-Q3 FY16. No theme in scope after the separation. Dividends $0.16, $0.176, $0.124, $0.1327, $0.1393. A later range starts with the Q1 FY18 release (February 2018), source ids from HQ111.
  2018-2021 (209 dates, none refused; `gen_hpq_2018.py`, `sens_hpq_2018.py`): CHEAP 181, FAIR 28, still an effect of the separation: 187 classes move if Yahoo's factor is kept, 161 with a window after it. FY2018's $3.26 stays: its
  $2,270M of net tax adjustments are under the $3,057M without them (on the 10-K's gross $2.8 billion it would go, 22 classes); FY2021's $5.33 stays with the Oracle proceeds. The May 2020 release withdraws the fiscal 2020 outlook
  (`withdrawn`), so FY2019's $2.07 stands. The Xerox offer is text only. EV and CRYPTO out of scope. FY2010 leaves with the Q4 FY20 release: BEAR -66.4 to -36.5%/yr. Dividends $0.1602, $0.1762, $0.1938, $0.25. A later range starts
  with the Q1 FY22 release (February 2022), source ids from HQ144.
  2022-2026 (259 dates to 2026-12-18, none refused; `gen_hpq_2022.py`, `sens_hpq_2022.py`): RICH 160, CHEAP 61, FAIR 38; the last date is RICH and AVOID. The 10-K/A of September 2023 revises FY2020-FY2022 ($1.98, $5.36, $2.98) and is a
  vintage from 2023-09-12. GAAP ranges set EPS; the company's non-GAAP ones would move 163 classes. The Q4 FY26 release guides fiscal 2027 on non-GAAP EPS only (`nongaap_only`, no field), so FY2026's $2.62 stands. The Q3 FY25 release has
  no yearly range, so $2.47 stands. The separation leaves the window at the end of October 2025: 67 classes still move if Yahoo's factor is kept, none after 2025-06-13. FY2021's Oracle proceeds set BEAR (43 classes without the year).
  GENAI and GLP1 out of scope, the 10-Ks' own words on AI quoted. Poly and tariffs stay in the figures. Dividends $0.2625, $0.2756, $0.2894, $0.30, $0.31. Outcomes and FINDINGS.md are hindsight only.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 673, FAIR 118, RICH 199.
<!-- HPQ notes end -->
<!-- MDT notes start -->
  MDT (Medtronic, Inc.; NYSE; CIK 64670; staging, 990 weekly dates 2008-01-04 to 2026-12-18, none refused). Method and checks: `retro/README.md`, "MDT".
  Fact sheet by `retro/generators/mdt/gen_mdt.py` (28 sources), builder and engine after SYK's. The fiscal year ends on the last Friday of April.
  EPS is the company's figure without special, restructuring, litigation and in-process research charges, fiscal 1998 to 2009; reported EPS moves no class.
  Only the release of 2009-11-24 gives an EPS range in numbers ($3.17-3.22, fiscal 2010); before it the last full year stands.
  BASE is the latest quarter's constant-currency growth, then the 5-8% outlook of that release. Q1 FY10 has 14 weeks.
  Signals: constant-currency growth, EPS, sales, gross margin, cardiac rhythm sales. All dates CHEAP and BUY; a three-year window moves 7.
  2010-2013 (209 dates, `gen_mdt_2010.py`, 21 more sources): the company's EPS leaves the convertible-debt interest out in every release, so the basis stays.
  An EPS range is in force on all but the 13 dates of 2011-05-25 to 08-19. The Q3 FY12 release recasts fiscal 2011 without Physio-Control: a vintage of its own day.
  191 CHEAP, 2 FAIR, 16 RICH (from 2013-09-06), BUY throughout; a five-year window moves 83 classes, a three-year window 144.
  2014-2017 (208 dates, `gen_mdt_2014.py`, 22 more sources; Medtronic plc, CIK 1613103, from 2015-01-27): from 2015-06-02 the company's EPS also leaves
  out amortization, so fiscal 2015 on is EPS as reported (2.41, 2.48, 2.89) and later EPS ranges are text only. The seam sets BEAR at -36.9%.
  RICH on all 208 (BUY 39, ACCUMULATE 6, WATCHLIST 10, AVOID 153); only every signal at XBULL moves a class (57). Next: the 2017 tax law in fiscal 2018.
  2018-2021 (209 dates, `gen_mdt_2018.py`, 22 more sources, CIK 1613103 only): EPS as reported (2.27, 3.41, 3.54, 2.66); fiscal 2018 passes the one-off test
  with its tax charge. No GAAP EPS range is filed. Fiscal 2021 has no guide, so BASE is the latest quarter (-24.8% to -1.0%). Growth on a year-ago loss is over its absolute value.
  RICH and AVOID on all 209; a three-year window moves 2 classes. The ten-year median jumps from 16x to 24x in the week of 2019-05-03 (the seam of fiscal 2015).
  2022-2026 (259 dates, `gen_mdt_2022.py`, 30 more sources): EPS as reported (3.73, 2.82, 2.76, 3.61, 3.73), organic outlooks as BASE, no GAAP EPS range. 168 RICH, 66 CHEAP, 25 FAIR;
  the last date is CHEAP and ACCUMULATE. At $81 it is RICH on fiscal 2023's EPS and CHEAP on fiscal 2025's. A three-year window moves 95 classes, the company's own EPS basis 71.
  The seam of fiscal 2015 leaves with the FY2024 10-K (BEAR -36.9% to -24.9%). The MiniMed split-off (2026-10-15) was a share exchange: no `distributions` record, words only.
  GENAI is out of scope; GLP1 is in scope and on the watch list from the FY2024 10-K, which names the makers of these drugs as competitors (text only).
  SERIES.md and FINDINGS.md are hindsight only.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 362, FAIR 27, RICH 601.
<!-- MDT notes end -->
<!-- CVS notes start -->
  CVS (CVS Caremark Corporation, NYSE: CVS, CIK 64803), the hundred-and-eighty-fifth ticker, sits in `staging/retrospective/CVS` (2008-01-04 to 2009-12-31, 105
  dates, none refused). Its builder is `retro/build_cvs.py` (from TGT's), its sheet comes from `retro/generators/cvs/gen_cvs.py`. EPS is the company's comparable
  figure where it publishes one (1997, 1998, 2000, 2001, 2004-2006), else GAAP from continuing operations; 'adjusted EPS' adds back amortization and is not used.
  1997-2001 are halved for the split of June 2005. Only fiscal 2007 ($1.91-1.92) and, from 2009-08-04, fiscal 2009 ($2.41-2.46) have a filed GAAP range; 2008 and
  early 2009 keep the last full year's EPS. No filing guides revenue, so BASE is the latest quarter's reported growth. Caremark (March 22, 2007) stays in it:
  +56-82%/yr to 2008-07-25, and 27 to 29 of those 30 CHEAP dates change class without it. Signals are the LOW layout: the drugstores' same-store sales, the rest for the
  whole company; the year-ago inventory comes from the release of a year earlier. The fiscal year ended on the Saturday nearest December 31 to 2007 and on December 31
  from 2008. The 1997 and 1998 year ends are exceptions the FY1999 10-K dates itself. Details, sensitivities and notes for 2010-2013: retro/README.md, "CVS".
  2010-2013 (209 dates, none refused; `gen_cvs_2010.py` only appends, builder unchanged): GAAP ranges are filed for fiscal 2010 (from 2010-05-04) to 2014. July 2010 cuts only the adjusted
  range, so the GAAP one stands. One-offs stay in GAAP (2009 +$0.12, 2010 +$0.03, 2012 -$0.17); the FY2011 10-K restates 2007-2010 for TheraCom. 190 CHEAP, 14 RICH, 5 FAIR; a five-year P/E
  window moves 96, growth at same-store sales 70. January dates keep the old year's EPS until the Q4 release (five RICH dates in 2012). Next range: ECOMMERCE from 2015 needs a reading and an encoding.
  2014-2017 (208 dates from 2014-01-10, none refused; `gen_cvs_2014.py` only appends): CVS Health Corporation from 2014-09-04. EPS stays GAAP with its one-offs (2014 $3.96, 2015 $4.62, 2016 $4.91); every release gives a GAAP range,
  which falls as debt losses and integration costs are booked. Omnicare (2015-08-18) and Target's pharmacies (2015-12-16) stay in growth: 34 of the 41 CHEAP dates rest on them. The builder puts ECOMMERCE on the watch list from
  2015-01-02 in the 10-Ks' own words (text only). 163 RICH, 41 CHEAP, 4 FAIR; all 52 dates of 2017 read BUY. From the FY2016 10-K the ten years start after the 2007 merger, so the share term turns to a buyback. The agreement to buy
  Aetna (2017-12-03) adds nothing. Next range: the 8-K of 2018-01-04, the Q4 FY17 release (2018-02-08) and the FY2017 10-K (after the close of 2018-02-14); test fiscal 2017 for a Tax Act benefit.
  2018-2021 (209 dates from 2018-01-05, none refused; `gen_cvs_2018.py` only appends): fiscal 2018 is a loss ($0.57 a share after $6.1 billion of goodwill impairments) and leaves the EPS history; 2017 stays at $6.45 with its $1.5
  billion tax benefit. GAAP ranges carry the impairments: the 28 dates on 2018's $1.40-1.50 are RICH (22 change without the impairment). Aetna (closed 2018-11-28) stays in growth and moves no class. From the Q4 FY18 release there are
  total revenues and no gross profit: it is worked out as revenues less cost of products sold and benefit costs. First revenue guides: 2018 in percent, 2019 in dollars; "at least" for 2021 is words. The recast of 2019-08-08 moves display
  lines only. 172 CHEAP, 37 RICH; a five-year window moves 57. Next range: Q4 FY21 release and FY2021 10-K (February 2022), test 2021's impairments; the 2022 ranges of 2021-12-09 are in the sheet.
  2022-2026 (259 dates from 2022-01-07 to 2026-12-18, none refused; `gen_cvs_2022.py` only appends; the series is closed): fiscal 2022 ($3.14 after opioid and long-term care charges) and 2025 ($1.39 after a $5.7 billion goodwill
  impairment) fail the distorted-year test, computed in the generator from each Q4 release, and leave the EPS history (52 classes if kept). "At least" guides are words, the release of 2024-10-18 withdraws, and a guided loss (2025-10-29)
  has no P/E: 2023's $6.47 stands for most of 2024 and 2024's $3.66 for 15 dates. The recast of 2023-05-25 is a vintage of its own day. Signify Health and Oak Street Health stay in growth (no class). GENAI and GLP1 are read as out of scope;
  ECOMMERCE stays on the watch list. The separation announced on 2026-11-04 is a notice in words. 143 CHEAP, 112 RICH, 4 FAIR; a five-year window moves 57; the last date is RICH and AVOID.
  SERIES.md and FINDINGS.md are hindsight only.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 649, FAIR 15, RICH 326.
<!-- CVS notes end -->
<!-- USB notes start -->
  USB (U.S. Bancorp, NYSE: USB, CIK 36104), the hundred-and-eighty-sixth ticker, sits in `staging/retrospective/USB` (2008-01-04 to 2009-12-31,
  105 dates, none refused). Yahoo's series is the Firstar line (Star Banc, Firstar, U.S. Bancorp from the merger of 2001-02-27), not the former
  U.S. Bancorp's; 175 printed prices match it. Revenue is net interest income plus noninterest income as reported (the headline is
  taxable-equivalent). EPS: 1997-1998 at the company's figure without merger items, 1999-2002 GAAP (its figures predate the Piper Jaffray
  restatement), GAAP since: the largest call, 43 classes. No guide in numbers: BASE is the latest quarter's revenue growth plus the buyback term.
  Q3 2007 is restated by the 10-Q/A of 2007-11-21; the Q4 2008 release reclassifies FY2007 revenue. The dividend falls from $0.425 to $0.05 a
  quarter on 2009-03-04. Loans and nonperforming assets include covered assets from Q4 2008. Signals are the bank set; DURABLE, no live theme (the
  builder refuses a theme it has no reading for: CLOUD from 2012-10-30). Extend `retro/generators/usb/gen_usb.py`; details in the README's USB section.
  2010-2013 (2010-01-08 to 2013-12-31, 209 dates, none refused; `gen_usb_1013.py`): GAAP every year; RICH on 184 dates, because BEAR repeats 2001 or 2009 and
  FY2009's $0.97 anchors 2010. FY2008 and FY2009 excluded would move 82 classes. The 2010-09-15 conference's long-term expectations (revenue 7-8%, EPS
  8-10%) name no year: quoted from that day, no input. Dividend $0.125 (2011-03-21), $0.195 (2012-03-14), $0.23 (2013-07-17, when declared; March 2013
  only expects it). CLOUD read as out of scope from 2012-10-30; the builder refuses the 2015 themes until each is read. Details: "USB 2010-2013" in
  the README. SERIES.md and FINDINGS.md are hindsight only.
  2014-2017 (2014-01-10 to 2017-12-29, 208 dates, none refused; `gen_usb_1417.py`): GAAP every year; RICH and AVOID on every date, also without FY2008 and
  FY2009 and with every signal at BEAR or XBULL; the 6-8% long-term expectation as BASE would move 3 classes. Dividend $0.245 (2014-07-16), $0.255
  (2015-07-15), $0.28 (2016-09-15), $0.30 (2017-10-18), each when a filing first states it as declared. ECOMMERCE, STREAMING and ENERGY_TRANSITION read as
  out of scope (`theme_text`). The Tax Act is in no model. The investor day of 2013-09-12 lowered the long-term expectations on a picture slide that
  the 2010-2013 models do not quote (words only, no input). Details: "USB 2014-2017" in the README.
  2018-2021 (2018-01-05 to 2021-12-31, 209 dates, none refused; `gen_usb_1821.py`): RICH 117, CHEAP 85, FAIR 7. FY2017 is the company's $3.42 without notable items
  (GAAP $3.51), the first year a release prints one; FY2018-FY2020 GAAP, the 2020 reserve build kept as recurring cost. The class turns on the EPS history: CHEAP once 2008 leaves
  it (2019-02-22), RICH and AVOID from 2021-01-21 on FY2020's $3.06. Q4 2018 restates FY2017 revenue. Dividend $0.37 (2018-07-18), $0.42 (2019-07-17), $0.46 (2021-10-14). The 2019
  expectations (revenue 5-7%) and the MUFG Union Bank agreement (2021-09-21) are quoted, no input. CRYPTO on the watch list from 2020-10-21, EV out of scope. Details: "USB 2018-2021".
  2022-2026 (2022-01-07 to 2026-12-18, 259 dates, none refused; `gen_usb_2226.py`): CHEAP 125, RICH 93, FAIR 41; the last date is FAIR, WATCHLIST. FY2022 $4.45, FY2023 $4.31 and FY2024 $3.98 are
  the company's figures without notable items (GAAP would move 51 classes); FY2021 and FY2025 GAAP. The release slides guide total revenue in numbers, the first of the series (`guides`): the next quarter
  from 2022-07-15 to 2023-10-18, the year from 2025-01-16; components (2024) set no input. MUFG Union Bank (closed 2022-12-01) lifts BASE to +31%/yr in early 2023; BTIG is in from Q2 2026. BEAR is 2019 to
  2020 throughout. Dividend $0.48 (2022-10-14), $0.49 (2024-01-17), $0.50 (2024-09-12), $0.52 (2025-10-16), $0.54 (2026-10-15). GENAI and GLP1 out of scope, CRYPTO on the watch list. Details: "USB 2022-2026".
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 264, FAIR 100, RICH 626.
<!-- USB notes end -->
<!-- FNMA notes start -->
  FNMA (Fannie Mae, Federal National Mortgage Association, NYSE: FNM on these dates, CIK 310522), the hundred-and-eighty-seventh ticker, sits in `staging/retrospective/FNMA` (2008-01-04 to 2026-12-18,
  990 dates, none refused; first 2008-2009, 105 dates), on the C machinery (`build_fnma.py`, `fnma_engine.py.tmpl`, `retro/generators/fnma/`). All 105 dates are CHEAP and say little: FY2007 and FY2008 are losses, so FY2006's $3.64
  stays the anchor while the stock trades under $2 in conservatorship (69 dates; filter on "in conservatorship"). No rule limits an anchor's age. EPS is GAAP diluted before extraordinary items; the
  history starts with 1998, the first year in a filing on EDGAR; 2001 stands as filed with the non-reliance notice of 2004. Revenue is the releases' net revenues. No guide in numbers: BASE takes the
  latest quarter's revenue growth. Signals: the bank set, with the single-family serious delinquency rate for problem loans. Prices match the 10-Ks' tables for 2002-2008; Yahoo's one split (1996) precedes
  every window. The conservatorship, the listing and Treasury's commitment are `notices`, text only. DURABLE; no theme in scope. A history from 2002 moves 3 classes. A later range starts on 2010-01-04
  (retro/README.md, "FNMA").
  2010-2013 (209 dates, none refused; `gen_fnma_1013.py`, `sens_fnma_1013.py`): 197 CHEAP, 12 RICH. FY2009 to FY2011 are losses, so FY2006's $3.64 stays the anchor to 2013-03-28; from 2013-04-03 it is
  FY2012's $0.24, which the 10-K calls "not available to common stockholders" (a notice; leaving FY2012 out moves 12 classes). NYSE: FNM to 2010-07-02, OTC from 2010-07-09, FNMA from the Q2 2010 release.
  2010 growth rates cross the consolidation of the trusts, as published. Credit costs turn into income from Q2 2012 (`engine_text` swaps words only). CLOUD read, watch list empty. The $50.6B tax benefit of
  Q1 2013 reaches no rule here: a later range tests FY2013 with it. That range starts on 2014-01-06.
  2014-2017 (208 dates, none refused; `gen_fnma_1417.py`, `sens_fnma_1417.py`): 206 RICH, 1 CHEAP, 1 FAIR; they say little. Treasury's dividends leave the common stock a loss in FY2013 to FY2015, so FY2012's $0.24
  anchors to 2017-02-10, then FY2016's $0.01 (P/E 226x to 415x, uncapped). FY2012 out moves 141 classes, EPS before Treasury's dividends 116. FY2013's tax benefit changes nothing: its EPS is a loss. The tax law's charge
  is a notice from 2017-12-22. CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION read (`theme_notes`), watch list empty. The next range starts on 2018-01-01 and tests FY2017's sign; EV and later themes are refused until read.
  2018-2021 (209 dates, none refused; `gen_fnma_1821.py`, `sens_fnma_1821.py`): 73 RICH, 63 FAIR, 73 CHEAP; the class follows the anchor. FY2017 is a loss ($(1.12), a one-time tax charge), so FY2016's $0.01 stands to
  2019-02-08, then FY2018's $0.57 (mostly the $3B capital reserve kept once; leaving it out moves 72 classes) to 2020-02-07, then FY2019's $0.03. FY2020 prints $0.00: no P/E, excluded (the F rule; at $0.0025 45 classes move).
  From 2019 Treasury's liquidation preference rises with net worth and takes the common stock's income without a dividend. XBULL and BEAR are artefacts of the small EPS. EV and CRYPTO read, watch list empty. The next range
  starts on 2022-01-03 and tests FY2021's EPS; GENAI and GLP1 are refused until read.
  2022-2026 (259 dates, none refused; `gen_fnma_2226.py`, `sens_fnma_2226.py`): 154 RICH, 102 CHEAP, 3 FAIR; the class is the price in other words. FY2021's $0.01 anchors from 2022-02-16 to the end (P/E 35x to 1,464x), because FY2022
  to FY2025 print $0.00 (no P/E, the F rule; kept unrounded, 53 classes move). CHEAP under about $0.86, RICH from 2023-12-22. The 2026 quarters print $0.01, $0.03 and $0.18: other comprehensive losses lower Treasury's part, no
  payment (a notice); the FY2026 10-K would replace the anchor. Credit costs are the provision alone from the Q4 2022 print, administrative expenses lose a row from Q4 2024. The letter agreement of 2025-01-02, the capital shortfall
  and the jury verdict of 2023 are notices. GENAI and GLP1 read, watch list empty. No offering or relisting in any filing. This is the last range (retro/README.md, "FNMA 2022-2026").
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 478, FAIR 67, RICH 445.
<!-- FNMA notes end -->
<!-- MET notes start -->
  MET (MetLife, Inc., NYSE: MET, CIK 1099219), the hundred-and-eighty-eighth ticker, sits in `staging/retrospective/MET` (2008-01-04 to 2009-12-31,
  105 dates, none refused), a full-data batch: `build_met.py` (AIG's insurer builder with guides), `met_engine.py.tmpl` (CB's signal set with a benefit
  ratio for the combined ratio, MetLife's own rule-T thresholds) and `retro/generators/met/`. A print is the release alone: it carries the GAAP statement.
  EPS is diluted, from continuing operations, GAAP; operating earnings and the guides on them are text. FY2000 (part-year) and FY2001 (distorted) are out, so
  the history and the P/E window start in 2002. Anchors: FY06's $3.85, FY07's $5.43/$5.44 ($5.22 without the reinsurer from 2008-11-14), $5.06 from the
  2008 net income range (8 dates), FY08's $4.54. A guided 2009 loss has no P/E. Yahoo's later factor is undone (the NOV and LMT rule); no model mentions it.
  DURABLE, no live theme. CHEAP 101, FAIR 4; net income per share instead would move 74 classes, operating earnings 42. The dividend is one annual amount
  (`annual`), so controls run from `controls_met.py`. Next range: test 2009 as a loss year on its own report. Details: `retro/README.md`, "MET".
  2010-2013 (209 dates, none refused; `gen_met_2010.py`): FY2009 is out as a loss, FY2012 as distorted by a goodwill impairment (47 classes hang on it: all RICH if kept). Anchors: FY08's
  $4.54, $3.35 from the 2010 net income range (9 dates), FY10's $2.99, FY11's $6.27, then $5.74 on the 2012 accounting for acquisition costs (vintages of 2012-04-19 and 2012-05-23) to the end
  of 2013. From Q2 2012 a release prints operating lines and adjustments: GAAP lines are their sums, benefits come with policyholder dividends. The dividend is four times the quarterly
  rate from 2013. CLOUD read, watch list empty. CHEAP 197, RICH 12. Next range: from 2014-01-06, test FY2013 on its Q4 release; add `theme_notes`. SERIES.md and FINDINGS.md are hindsight.
  2014-2017 (208 dates, none refused; `gen_met_2014.py`): anchors FY11's $5.74 (5 dates), FY13's $2.91 (52), $5.42 (51), $4.57 (52), FY16's $0.63 (39), then $3.04 without Brighthouse Financial (9). FY2016
  passes the one-off test by a small margin ($636M of one-offs against $697M; 13 classes hang on it). The distribution of 2017-08-04 is a `distributions` record, Yahoo's 1122:1000 undone (0 classes as a split);
  2016 is restated by the supplement of 2017-11-01, 2012-2016 by the 8-K of 2017-11-20, which brings FY2012 back at $1.36. No EPS guide in numbers; ECOMMERCE, STREAMING, ENERGY_TRANSITION read, watch list
  empty. RICH 144, CHEAP 56, FAIR 8. Next range: from 2018-01-01, test FY2017 on its Q4 release (separation losses, Tax Act); a new vintage needs `theme_notes`, `cloud_note` and `without`.
  2018-2021 (209 dates, none refused; `gen_met_2018.py`): anchors FY16's $3.04 (6 dates), FY17's $4.29, then $4.53 (51), FY18's $4.91 (52), FY19's $6.06 (52), FY20's $5.68 (48). Two reserve errors: the Q4 2017
  release revises 2016, the FY2017 10-K 2013-2017 (a vintage each), and Q4 2017 is `restated` from 2018-03-02 and 2018-04-02. FY2017 is kept with its tax benefits (37 classes hang on it). Book value growth is n/r to
  Q2 2018. No EPS guide; the property and casualty sale of 2021 restates nothing. EV and CRYPTO read, watch list empty. CHEAP 176, RICH 24, FAIR 9; read as a split, the distribution of 2017 would move 55.
  Next range: from 2022-01-03, test FY2021 on its Q4 release (a $1.4 billion sale gain); a 10-K now gives three years of figures.
  2022-2026 (259 dates, none refused; `gen_met_2022.py`): anchors FY20's $5.68 (4 dates), FY21's $7.31 (52), FY22's $2.91 (11), then $6.30 on the insurance accounting standard of 2023 (41), FY23's $1.81 (53), FY24's $5.94 (52),
  FY25's $4.71 (46). The standard is two vintages: 2022 from the supplement of 2023-04-17 (37 classes hang on it), 2021 from the FY2023 10-K; Q4 2022 keeps its release. FY2023 is kept at GAAP: $982M of losses on
  a reinsured block against $1,380M of income (36 classes if left out). No EPS guide in numbers. GENAI and GLP1 read, watch list empty. RICH 157, CHEAP 78, FAIR 24; the last date is RICH and AVOID at 19.0x.
  To extend: from 2026-12-21, test FY2026 on its Q4 release; the 2017 distribution leaves the window in August 2027. Details: retro/README.md, "MET 2022-2026".
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 608, FAIR 45, RICH 337.
<!-- MET notes end -->
<!-- BNY notes start -->
  BNY (The Bank of New York Mellon Corporation, NYSE: BK on these dates, CIK 1390777; The Bank of New York Company, CIK 9626, to 2007-07-01), the hundred-and-eighty-ninth
  ticker, sits in `staging/retrospective/BNY` (2008-01-04 to 2009-12-31, 105 dates, none refused; `gen_bny.py`, `build_bny.py`, `sens_bny.py`). Yahoo's series is the Bank of New
  York line, its closes before 2007-07-02 over the merger's 0.9434; 199 printed prices match, and EPS and shares from before the merger are converted at the same ratio. EPS is the
  company's figure without merger expense where a filing prints one, never the one that also drops amortization. FY2008 is $2.38 in the Q4 2008 release (6 dates) and $1.47 from the 10-K
  (2009-03-02): the largest call, 14 classes if $2.38 stood. The merger is in growth as published (+67% to +123% from Q3 2007 to Q2 2008), its shares in the dilution term. No guide in numbers.
  Q3 2009's revenue is negative (securities losses): growth of -141.6% uncapped, the margin n/r at BASE; no class moves on it. Signals are a fee business's (revenue, assets under custody,
  expense gap, servicing fees, margin). Releases count from their 8-K, one or two days after issue. Dividend $0.24, then $0.09 (2009-04-23). DURABLE, no live theme. CHEAP 55, RICH 49,
  FAIR 1. The next range starts on 2010-01-04: test FY2009 as a loss year, add the year-to-date growth rule for Q3 2010, read CLOUD. Details: retro/README.md, "BNY".
  SERIES.md and FINDINGS.md are hindsight only.
  *2010-2013:* 209 dates (2010-01-08 to 2013-12-31), none refused; `gen_bny_2010.py`, `sens_bny_2010.py`. FY2009 (a loss of $(0.93), no company EPS without one-offs) is excluded, so FY08's $1.47
  stands to 2011-01-14. 2003-2008 keep the figures without merger expense that later 10-Ks no longer print (38 classes at GAAP). Q3 2010 compares with negative revenue: nine-month growth of
  +132.6% stands in (13 dates CHEAP for it alone). Q1 2010 is restated by its 10-Q (`restated`). Servicing fees are the sum of three lines from Q1 2011. Lawsuits, deals and the tax ruling are text
  (`notices`). Dividend $0.13 (2011-03-23), $0.15 (2013-04-10). CLOUD read, watch list empty. CHEAP 158, RICH 34, FAIR 17. The next range starts on 2014-01-06: test FY2013's tax charge.
  Details: retro/README.md, "BNY 2010-2013".
  *2014-2017:* 208 dates (2014-01-10 to 2017-12-29), none refused; `gen_bny_2014.py`, `sens_bny_2014.py`. From FY2013 the company prints EPS for the year without the items it names: $2.24
  ($2.28 from the FY2014 10-K), $2.39, $2.85, $3.17. Q4 2014 is adjusted by an 8-K of 2015-02-17 (`restated`, its full year too). Q3 2014's revenue holds $836M of gains: growth +21.9%, then
  -17.8%, as published. The 2015-2017 goals are three-year rates in two cases, so text only (`goals`). Dividend $0.17, $0.19 (2016-07-21), $0.24 (2017-07-20). Four era themes read (`theme_notes`), watch
  list empty. RICH 202, FAIR 5, CHEAP 1; no reading tried moves more than 11. The next range starts on 2018-01-01: test FY2017, read EV and CRYPTO. Details: retro/README.md, "BNY 2014-2017".
  *2018-2021:* 209 dates (2018-01-05 to 2021-12-31), none refused; `gen_bny_2018.py`, `sens_bny_2018.py`. The 10-Ks print yearly EPS at GAAP only, so the company's figure comes from its Q4 releases and stays: $4.21,
  $4.02, $4.01; FY2017 is $3.72 GAAP, then $3.57 from the investor day slides (a vintage of 2018-03-08, `tenk_published`). GAAP from FY2013 would move 53 classes. Q4 2019's revenue holds $790M of net gains: growth +19.2%, then
  -19.6%, as published. Outlook words of 2018 and 2021 are text (`goals`, ended by a `closed` entry). Dividend $0.28 (2018-07-19), $0.31 (2019-07-17), $0.34 (2021-07-15). CRYPTO on the watch list from 2020-10-23, EV read.
  RICH 110, CHEAP 98, FAIR 1. The next range starts on 2022-01-03: the Q4 2021 release drops the three servicing fee lines. Details: retro/README.md, "BNY 2018-2021".
  *2022-2026:* 259 dates (2022-01-07 to 2026-12-18), none refused; `gen_bny_2022.py`, `sens_bny_2022.py`. EPS is the company's figure without notable items, which the 10-Ks print again: $4.14 (GAAP), $4.24 from the
  FY2022 10-K, then $4.59, $5.05 ($5.07 from the FY2024 10-K), $6.03, $7.50; GAAP from FY2013 would move 80 classes. The fee signal reads one line of investment services fees (`fee_line`). Total revenue is guided for 2026
  (`guides`: +5%, then +10-11%), so BASE takes it from 2026-01-13; outlooks of components are text. The supplement of 2024-03-26 is a vintage, Q4 2023 is `restated` twice. The symbol is BNY from the 8-K of 2026-06-12
  (`symbols`). CRYPTO on the watch list, GENAI and GLP1 read. RICH 140, CHEAP 111, FAIR 8; the last date is RICH and AVOID at 18.7x. To extend: test FY2026 on its Q4 release; a 2027 guide needs its own `guides` entry, else
  the UNP rule returns. Details: retro/README.md, "BNY 2022-2026".
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 423, FAIR 32, RICH 535.
<!-- BNY notes end -->
<!-- PNC notes start -->
  PNC (The PNC Financial Services Group, Inc., NYSE: PNC, CIK 713676), the hundred-and-ninetieth ticker, sits in `staging/retrospective/PNC` (2008-01-04 to
  2009-12-31, 105 dates, none refused). 144 printed prices match Yahoo. Revenue is net interest income plus noninterest income as reported. EPS: the company's
  figure excluding named items for 1999 ($3.72), 2006 ($5.06, then $5.08), 2007 ($5.05, then $4.65) and 2008 ($3.68, without the National City provision), GAAP
  otherwise; 2001 excluded (the AAPL FY2002 test), so windows read "ex-FY01". GAAP throughout would move 47 classes. No guide with a field: the quarter EPS range of
  2007-12-12, "low teens", "mid-teens" and "exceed ten percent" are shown (`outlook_words`), no input. BASE is the latest quarter's revenue growth plus the buyback
  term: from 2009-04-24 it holds National City (+94 to +143%/yr), which makes those 37 dates CHEAP and BUY (31 classes at 0%). Each quarter has a news release
  (before the open) and a supplement (later that day; Q1 and Q2 2009 after the close). Dividend $0.63, $0.66 (2008-04-17), $0.10 (2009-03-03). Signals are the bank set;
  DURABLE, no live theme (the builder refuses one it has no reading for: CLOUD from 2012-10-30). CHEAP 67, RICH 29, FAIR 9. Extend
  `retro/generators/pnc/gen_pnc.py`; details in the README's PNC section. SERIES.md and FINDINGS.md are hindsight only.
  **2010-2013** (209 dates to 2013-12-31, `gen_pnc_1013.py`): the servicing business is in discontinued operations from the FY2009 10-K (2010-03-11). EPS: the company's figure on net
  income for 2008 ($3.66), 2009 ($3.45) and 2010 ($6.07), kept through that reclassification; 2011 ($5.64) and 2012 ($5.30) GAAP, because the releases stop printing one. The UNP
  trucking reading would move 67 classes. The 8-K of 2010-01-15 is a vintage; Q2 2010 and Q1 2012 are `restated` by their 10-Qs. Revenue guides in words only. Dividend $0.35, $0.40, $0.44. CLOUD:
  the word is in no 10-K. CHEAP 108, RICH 84, FAIR 17; the first 15 CHEAP dates rest on National City's growth.
  **2014-2017** (208 dates, 2014-01-10 to 2017-12-29, `gen_pnc_1417.py`): 2013-2016 GAAP ($7.39, $7.30, $7.39, $7.30), no release prints an adjusted EPS; 2013 is $7.36 from the Q4 2014 release (tax
  credit accounting). The company's 2006-2010 figures stay: the UNP trucking reading would move 63 classes (dearer), for 2006-2007 alone 79 (cheaper). Revenue guides in words only. Dividend $0.48, $0.51
  (2015-04-02), $0.55, $0.75 (2017-07-13). ECOMMERCE, STREAMING and ENERGY_TRANSITION read on the 10-K in force, out of scope. Slides from July 2016 are pictures, read by eye. RICH 135, FAIR 73, CHEAP 0.
  The next range starts on 2018-01-01: test FY2017 for the Tax Act benefit; read EV and CRYPTO.
  **2018-2021** (209 dates, 2018-01-05 to 2021-12-31, `gen_pnc_1821.py`): 2017 at the company's $8.50 (GAAP $10.36), 2018-2020 GAAP ($10.71, $11.39 then $9.57, $6.36). The 8-K of 2020-08-04 recasts 2015-2019 without BlackRock and is a
  vintage. First revenue guides in numbers, for the year (2020-04-15, 2020-07-15, 2021-07-14, `guides`): they set BASE until the year is reported. Dividend $0.95 (2018-07-13), $1.15, $1.25 (2021-07-14). BBVA USA is in from 2021-06-01. EV and CRYPTO
  read, watch list empty. The UNP trucking reading would move 26 classes, for 2006-2007 alone none. RICH 153, CHEAP 36 (March to July 2020), FAIR 20. The next range starts on 2022-01-03: look for a company figure for 2021; the builder refuses
  any guide but the year's total revenue; read GENAI and GLP1.
  **2022-2026** (259 dates, 2022-01-07 to 2026-12-18, `gen_pnc_2226.py`): the company's figure for 2020-2023 ($6.37, $14.18, $13.96 then $13.85, $14.10), 2024 and 2025 GAAP ($13.74, $16.59). Fourteen decks guide the next quarter's total revenue
  against the quarter before: read over the year-ago quarter it sets BASE, else the year's guide does (`guides`, `q_revenue`). Dividend $1.50 (2022-04-14), $1.55, $1.60, $1.70, $2.00 (2026-07-15). FirstBank is in from Q1 2026. CRYPTO is on the watch list from
  2022-03-04 (text only); GENAI and GLP1 out of scope. GAAP for 2020-2023 would move 63 classes, 2020 left out 55. CHEAP 150 (every date from April 2022 to mid-July 2024), FAIR 57, RICH 52; the last date is CHEAP, ACCUMULATE. Decks of July and October 2022 read by eye.
  All ranges are built (990 dates); FINDINGS.md closes with the section across all years. Hindsight only.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 361, FAIR 176, RICH 453.
<!-- PNC notes end -->
<!-- EBAY notes start -->
  EBAY (eBay Inc., Nasdaq: EBAY, CIK 1065088), the hundred-and-ninety-first ticker, sits in `staging/retrospective/EBAY` (2008-01-04 to 2009-12-31, 105 dates, none refused), a
  full-data batch on the INTU machinery (`build_ebay.py`, `ebay_engine.py.tmpl`, `retro/generators/ebay/`). Listed 1998-09-24; calendar years. Prices as traded: Yahoo matches 157 of 160
  quarterly highs and lows the 10-Ks print; splits 1999, 2000, 2003 and 2005; a later factor is undone. EPS is GAAP diluted before accounting changes. FY2007 is out ("ex-FY07") after the
  $1.39 billion impairment of Skype's goodwill; 1997-2001 stay in at cents a share, so the ten-year median multiple is 63-84x. Current-FY EPS is the fiscal-year GAAP range's midpoint;
  January 2008 runs on $0.20 (the range with the impairment), and 2009 on FY2008's $1.36 (no yearly range). BASE takes the next quarter's revenue range; the guided operating margin
  steps like with like (impairment out). Signals: revenue, merchandise volume, gross margin, operating expenses, operating margin, by rule T over 1997-2006. No dividend,
  DURABLE, empty watch list. CHEAP 102, RICH 3 (January 2008), BUY on all 105. The sale of Skype (November 2009) is text; test its gain in FY2009. README, "EBAY".
  2010-2013 (209 dates, none refused; `gen_ebay_2010.py`): FY2009 ($1.83) and FY2011 ($2.46) stay at GAAP with their Skype gains, because all listed one-off items, charges less
  benefits, are under the income without them; the gain alone would exclude both (3 classes). Yearly GAAP EPS ranges return from the Q4 FY09 release; the July and October 2011 ranges
  hold the gain, and the 8-K of 2012-07-20 updates 2012. 2010's growth is read with Skype in the year-ago quarter. GSI joins on 2011-06-17. CLOUD out of scope. CHEAP 206, FAIR 3, BUY on
  all 209, and the first years' multiples decide it: a five-year P/E window moves 135 classes. README, "EBAY 2010-2013". SERIES.md and FINDINGS.md are hindsight only.
  2014-2017 (208 dates, none refused; `gen_ebay_2014.py`): PayPal's distribution of 2015-07-17 is a distribution, not a split (96 classes); FY2011 on is from continuing operations from
  2016-02-02, with FY2010 and earlier as first reported. Out by the one-off test: FY2014 (tax charge), FY2016 (tax benefit) and, once restated, FY2011. The 2014 ranges hold the charge and
  are used as published ($0.065, about 800x, 38 RICH dates). Growth is the next quarter's dollar range; eBay's yearly 3-5% stands in from the distribution to October 2015. A quarter given again in a later 8-K is
  `print_recasts`; a guide that counts from a later day has `from`. ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope. RICH 96, CHEAP 95, FAIR 17: most classes from August 2015
  on follow the separation and the tax items, not the business. README, "EBAY 2014-2017".
  2018-2021 (209 dates, none refused; `gen_ebay_2018.py`): FY2017 is out for the Tax Act charge; FY2018, FY2019 and FY2020 stay at GAAP (FY2018 a close call in the FY2020 10-K). Three 8-Ks give past quarters without StubHub
  (2020-04-09), Classifieds (2020-10-02) and eBay Korea (2021-07-14): vintages whose years are the sums of their quarters. The 2021 releases guide one quarter alone, so FY2020's $3.54, then $3.46, stands. Dividend from 2019: four
  times the declared quarter (`dividend_annual` on a print). The Adevinta stake is in the price and in no input. EV and CRYPTO out of scope. CHEAP 113, RICH 64, FAIR 32; the window's days with PayPal still set the level
  (133 classes with the distribution read as a split). README, "EBAY 2018-2021".
  2022-2026 (259 dates, none refused; `gen_ebay_2022.py`): FY2021, FY2022 and FY2023 are out by the one-off test: the stake in Adevinta and other investments, marked to market, run through continuing income. The GAAP ranges of
  May to November 2022 are losses: a guided loss has no P/E, so FY2020's $3.46, the last year in the history, stands on 121 dates to October 2024 (no limit in the rules: FCX, GE). From 2023 a year's range comes with the third quarter alone.
  GENAI and GLP1 out of scope, the 10-Ks' AI words quoted; Depop, the job cuts and GameStop's rejected proposal are text. CHEAP 139 (to August 2024), RICH 107 (every date from May 2025), FAIR 13; last date RICH, AVOID. FY2020 out would move
  121 classes, PayPal as a split 57. README, "EBAY 2022-2026".
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 655, FAIR 65, RICH 270.
<!-- EBAY notes end -->
<!-- BIIB notes start -->
  BIIB (Biogen Idec Inc., the former IDEC Pharmaceuticals; Nasdaq; CIK 875045; staging, 100 weekly dates 2008-02-07 to 2009-12-31, 2008-01-04 to 2008-02-01 refused).
  Method and checks: `retro/README.md`, "BIIB". Fact sheet by `retro/generators/biib/gen_biib.py` (22 sources), builder and engine after GILD's.
  EPS is GAAP diluted; the company's non-GAAP EPS removes amortization and option expense, which recur. 2003 is a loss and 2004-2006 fail the one-off test
  (2005 narrowly), so the history and the P/E window start with 2007 and the first five dates have no year to anchor on.
  Current-year EPS is the last GAAP range's midpoint ($2.305, then $2.38 for 2008); a floor ("above $2.80") sets nothing, so FY08's $2.65 stands all 2009.
  BASE is the last revenue growth figure (15-20%, then 20%), in 2009 the latest quarter's reported growth. No dividend, no theme.
  Signals: product revenues, RITUXAN joint business revenues, total revenues, product gross margin, pre-tax margin; the 2003 merger makes the bands very wide.
  99 dates CHEAP, one RICH (2008-07-23), all BUY; every variant that keeps an earlier year reads the same but for that date.
  2010-2013 (209 dates, none refused; `gen_biib_2010.py`, sources BI23-BI47; README "BIIB 2010-2013"): floors to the end of 2011, so the last full year's EPS stands; GAAP ranges
  from 2012, revenue growth figures in 2013. Company actions (restructuring, TYSABRI purchase) are dated text (`company_actions`), no input. CLOUD does not apply. GATE.md: `--gate-md`.
  55 CHEAP, 3 FAIR, 151 RICH (every date from 2011-04-15). Keeping 2004-2006 in the history would move 140 to 154 classes, nearly all to CHEAP: read the variants before using the calls.
  2014-2017 (208 dates, none refused; `gen_biib_2014.py`, sources BI48-BI72; README "BIIB 2014-2017"): every guide is a GAAP EPS range (its midpoint); revenue guides in dollars from 2016 read as growth on the last
  year's reported revenues. Biogen Inc. from 2015-03-30. Bioverativ (hemophilia, distributed 2017-02-01) is a `distributions` record: Yahoo books nothing for it, closes as traded, the history never restated, the 2017 guides
  as reported (like for like: 4 classes). The anti-CD20 line takes its name from Q1 2016. ECOMMERCE, STREAMING and ENERGY_TRANSITION do not apply; the Tax Act enters nothing. 138 CHEAP, 43 FAIR, 27 RICH; CHEAP from
  2015-07-24 to 2017-09-01 on a BULL case of 27% EPS growth a year. Leaving out 2004-2006 moves 53 to 66 classes, none after 2015-07-17. Build in one --weekly range: a cut inside a week leaves a stray date.
  2018-2021 (209 dates, none refused; `gen_biib_2018.py`, sources BI73-BI95; README "BIIB 2018-2021"): GAAP ranges to 2020; the 2021 guides give non-GAAP EPS only (`eps_nongaap_only`, shown), so FY20's $24.80 stands all 2021
  (rollover rule). FY17's $11.92 stays in with the tax charge (63.8% on the one-off test) and sets BEAR at -29.6% a year. Aducanumab (stopped, revived, approved), TECFIDERA's generics and Nightstar are `company_actions` text from the first
  company filing: no 8-K announced the stop of March 2019 or the approval of June 2021. Constant-currency growth in percent is `cc_pct`. EV and CRYPTO do not apply. 207 CHEAP, 2 RICH, all BUY: the multiple (7-20x) against a 18-21x median.
  The 2021 calls rest on the $24.80: the last four quarters' EPS moves 30 classes, the non-GAAP range 25 to 50, nearly all to RICH. No variant moves a class from October 2018 to January 2021.
  2022-2026 (259 dates, none refused; `gen_biib_2022.py`, sources BI96-BI130; README "BIIB 2022-2026"): all twenty releases guide non-GAAP EPS only, so the last full year's GAAP EPS stands each year: $10.40, $20.87, $7.97, $11.18, $8.79.
  FY22 holds the Samsung Bioepis and building gains net of a $917M settlement (127.8% on the one-off test; its gains alone would fail it). Revenues in dollars for 2022, words from 2023 (the latest quarter at constant currency carries
  forward), "flat" (0%) and "flat to increasing 1%" in the second half of 2025. Reata, ADUHELM, LEQEMBI and Apellis are `company_actions` text. GENAI and GLP1 do not apply. 163 RICH, 87 CHEAP, 9 FAIR; last date RICH, AVOID.
  The class turns on each 10-K's day with the anchor year (2022, 2024 and 2026 RICH; 2023 and most of 2025 CHEAP): non-GAAP ranges as EPS move 168 classes, leaving FY22 out 57. BIIB is complete for 2008-2026.
  *Status 2026-12-25:* 985 weekly dates, 2008-02-07 to 2026-12-18; 5 refused (2008-01-04 to 2008-02-01, GATE.md). CHEAP 586, FAIR 55, RICH 344.
<!-- BIIB notes end -->
<!-- APA notes start -->
  APA (Apache Corporation, NYSE: APA, CIK 6769), the hundred-and-ninety-third ticker, sits in `staging/retrospective/APA` (2008-01-04 to
  2009-12-31, 105 dates, none refused), a full-data batch: `gen_apa.py`, `build_apa.py`, `apa_engine.py.tmpl`, `controls_apa.py`, `sens_apa.py`.
  EPS is GAAP diluted before accounting changes, from FY1999 (1998 a loss); the company's adjusted earnings stay out because they also drop a
  recurring currency item. FY2008 is excluded as distorted by its full cost write-down, so FY2007's $8.39 stands as 2009's earnings
  (44-46 classes). BASE runs on the quarter's revenue growth (54 classes on production). Production targets and the 2008 budget are display only.
  Signals: production, lease operating expense per Boe, revenue, EPS, pre-tax margin. Yahoo's three factors all precede the range and its series
  matches the 10-Ks' price tables of 1999-2008. Later ranges: see the end of the README section. `FINDINGS.md` and outcomes are hindsight.
  2010-2013 (209 dates, none refused; `gen_apa_2010.py`, `sens_apa_2010.py`): FY2009 is a loss and excluded, so FY07 stands until the Q4 2010 print; FY2010 to
  FY2012 stay at GAAP. FY2012's $4.92 passes the one-off test at 52% (the line is half), and all 47 dates from 2013-02-15 rest on it: RICH, CHEAP without the
  year. Acquisitions, share issues and sales are `deals`, text only. CLOUD is out of scope; DURABLE stays. Q2 2010's release counts from 2010-07-21.
  2014-2017 (208 dates, none refused; `gen_apa_2014.py`, `sens_apa_2014.py`): EPS from continuing operations (Argentina, Australia out); FY2014 to FY2016 are losses, FY2013 one
  after the change to successful efforts. Two recast 8-Ks are vintages (2014-07-18, 2016-08-05). From 2016-08-05 FY2012's restated $1.00 is the anchor (74 dates, P/E 39-67x): it keeps
  its own filings' one-off verdict (the ENI 2012 rule); left out, 45 classes go to CHEAP. RICH 184, FAIR 15, CHEAP 9. ENERGY_TRANSITION is on the watch list from 2015-12-18.
  2018-2021 (209 dates, none refused; `gen_apa_2018.py`, `sens_apa_2018.py`; two registrants, so `--filings` holds one folder per CIK): FY2017 fails the one-off test on benefits and FY2018 on charges, FY2019 and
  FY2020 are losses, so FY2012's $1.00 is the anchor on every date (FY11's $4.48 instead: 73 classes) and two to four years are usable. The class follows the quarter's revenue growth (+199.0% in Q2 2021). CHEAP 135, RICH 53, FAIR 21; only 79
  dates agree on all variants. The 90 percent dividend cut enters with the proxy statement (2020-04-03), Nasdaq alone on 2020-06-18, the name APA Corporation (CIK 1841666) on 2021-03-02. EV and CRYPTO are out of scope.
  2022-2026 (259 dates to 2026-12-18, none refused; `gen_apa_2022.py`, `sens_apa_2022.py`; the parent's own reports, CIK 1841666): FY2021 to FY2025 all pass the one-off tests at GAAP ($2.59, $11.02, $9.25, $2.27,
  $3.99), so the last full year is the anchor again; FY2023 passes by a hair (1.985 times the year without its benefits, the line is twice): out, 10 classes move and the last date goes from RICH to FAIR. Altus Midstream leaves the
  figures on 2022-02-22, Callon enters them in Q2 2024 (BASE takes its revenue, not its shares: 23 classes). The FY2024 10-K came after its release, which carries the year on 2025-02-28. GENAI and GLP1 are out of scope.
  CHEAP 179, RICH 72 (every date from 2025-08-08), FAIR 8; the last date is RICH, ACCUMULATE. BASE on production moves 67 classes.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 472, FAIR 83, RICH 435.
<!-- APA notes end -->
<!-- FDX notes start -->
  FDX (FedEx Corporation, NYSE: FDX, CIK 1048911), the hundred-and-ninety-fourth ticker, sits in `staging/retrospective/FDX` (2008-01-04 to 2026-12-18, 990 dates, none refused), a full-data batch on the UPS
  machinery (`build_fdx.py`, `fdx_engine.py.tmpl`, `retro/generators/fdx/`). The fiscal year ends on May 31. Prices are as traded by the existing split rule; 60 quarterly high and low pairs of the
  10-Ks match. EPS is the company's own figure without one-off items where a filing prints it (1998-99, 2004, 2006-09): 2007 is $6.48, then $6.67 from the Q4 FY08 release; 2008 $5.83 (GAAP $3.60); 2009
  $3.76 (GAAP $0.31). Current EPS is the midpoint of the latest fiscal-year range; a third-quarter release guides one quarter only, so the year's range stands; fiscal 2010 has none before 2009-12-17.
  BASE takes the latest quarter's revenue growth. Signals: U.S. domestic packages (Express plus Ground), International Priority packages, revenue, U.S. domestic yield, operating margin as reported; rule T
  over fiscal 1998-2007. CYCLICAL; no theme in scope; eight later names join the anachronism list. CHEAP 61, FAIR 4, RICH 40 (every date from 2009-04-03): fiscal 2008-09 at GAAP moves 22 classes, a
  three-year window 14. Outcomes, SERIES.md and FINDINGS.md are hindsight. Any FDX profile or report in the repository is a 2026 analysis, never an input (retro/README.md, "FDX").
  2010-2013 (209 dates to 2013-12-31, none refused; `gen_fdx_2010.py`): fiscal 2011-13 stand at the company's $4.90, $6.59 and $6.23 (GAAP $4.57, $6.41, $4.91), and ranges leave announced items out. Fiscal 2014 is
  guided as growth on $6.23. From the Q1 FY13 release the International Priority signal reads the printed export total, the old line's scope. The Q4 FY12 and FY13 margins use the releases' figures without charges. CLOUD is
  out of scope. CHEAP 97, FAIR 46, RICH 66: every year at GAAP moves 53 classes, the ranges with the announced items 29, a five-year window 41.
  2014-2017 (208 dates to 2017-12-29, none refused; `gen_fdx_2014.py`): the 8-K of 2015-06-12 (mark-to-market pensions) is a vintage; fiscal 2015-16 stand at the company's $8.95 and $10.80 (GAAP $3.65, $6.51),
  2014 at $6.75, then $7.48, then $7.05, 2011-13 on the earlier accounting, 2017 at GAAP $11.07 because the $12.30 also leaves out recurring amortization, with its ranges on the same basis. The packages line
  includes FedEx SmartPost from fiscal 2016. TNT Express's revenue counts as growth in fiscal 2017 (the frozen rule): 52 classes without it. ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope.
  CHEAP 48, FAIR 63, RICH 97: every year at GAAP moves 85 classes, fiscal 2017's higher ranges 18.
  2018-2021 (209 dates to 2021-12-31, none refused; `gen_fdx_2018.py`): fiscal 2018-21 stand at the company's $15.31, $15.52, $9.50 and $18.17 (GAAP $16.79, $2.03, $4.90, $19.45); fiscal 2017 moves from $11.07 to $12.09 on
  2018-06-20, the first figure without its one-offs alone. The recast 8-K of 2018-09-06 (pension presentation) is a vintage. Fiscal 2019's targets of 9% revenue growth and an 8.5% margin (from 7.8%) set BASE until June 2019.
  No range in force: June to September 2019 (words only), March to June 2020 (suspended), July 2020 to March 2021 (none given): the last full year's EPS stands. EV and CRYPTO are out of scope.
  CHEAP 135, FAIR 19, RICH 55: fiscal 2018-21 at GAAP moves 43 classes, every year at GAAP 69, integration expenses as a running cost 19, the fiscal 2019 targets and the suspension none.
  2022-2026 (259 dates to 2026-12-18, none refused; `gen_fdx_2022.py`): fiscal 2022-26 stand at the company's $20.61, $14.96, $17.80, $18.19 and $20.24 (GAAP $14.33, $15.48, $17.21, $16.81, $18.55). The fiscal 2023 range is withdrawn
  from 2022-09-16. Revenue guided alone sets BASE ("approximately flat" is 0%). After the 2024 segment merger the yield stays on priority and deferred packages. FedEx Freight leaves on 2026-06-01 as a distribution (no class against the
  split reading); the June 2026 release guides calendar 2026, and the recast 8-K of 2026-07-21 is a vintage with calendar 2024-25 ($12.18, $14.83) from continuing operations. GENAI and GLP1 are out of scope.
  CHEAP 54, FAIR 24, RICH 181 (RICH, AVOID on the last date): the range's years at GAAP move 16 classes, every year at GAAP 177, the recurring cost programmes 28, a window from the spin-off on 16.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 395, FAIR 156, RICH 439.
<!-- FDX notes end -->
<!-- TRV notes start -->
  TRV (The Travelers Companies, Inc., NYSE: TRV, CIK 86312), the hundred-and-ninety-fifth ticker, sits in `staging/retrospective/TRV` (2008-01-04 to 2009-12-31, 105 dates, none refused), a
  full-data batch: `build_trv.py` (PGR's insurer builder with CB's operating-basis guide), `trv_engine.py.tmpl` (CB's signal set, own rule-T thresholds over 2001-2006) and `retro/generators/trv/`.
  Before the 2004 merger Yahoo's price is St. Paul's share while the 10-Ks tabulate Travelers Property Casualty's earnings, so no earlier price is read. FY2004 is out (merger charges of $1.07B after tax
  over $867M of income), so history and window start with FY2005, which is kept narrowly. EPS is GAAP from continuing operations; operating income per share and every guide on it are display only.
  A short history from a hurricane year makes BULL and XBULL extreme (+52.5% to +100% a year in 2008). DURABLE, no live theme. CHEAP 66, RICH 34, FAIR 5. FY2004 kept would move 36 classes, FY2005
  excluded 33, the operating basis 20. Next range: the FY2009 10-K may restate full-year EPS; CLOUD needs a `theme_reads` entry from 2012-10-30. Details: `retro/README.md`, "TRV".
  **2010-2013** (209 dates, none refused, 314 in all): the FY2009 10-K restates 2005-2008 EPS by one or two cents. No earnings guide after 2010. FY2011's $3.36 is kept: its catastrophe losses exceed its net income
  but recur. It anchors 2012 and its fall is BEAR in 2013. Repurchases and deals (J. Malucelli, The Dominion of Canada) are `capital` text. CYCLICAL on the FY2009 and FY2010 10-Ks only. CLOUD out of scope.
  RICH 131, CHEAP 46, FAIR 32. FY2011 excluded would move 14 classes, FY2005 excluded 75, FY2004 kept 69. Next range: last print Q3 2013, FY2013 10-K unread; the Dominion closing is in no filing yet.
  **2014-2017** (208 dates, none refused, 522 in all): no guide in any filing, so the last full year's EPS stands ($9.74 to $10.88). FY2005 leaves with the FY2015 10-K, and with it the notes on a short history. Two 8-Ks
  recast the segments (2014-09-10, 2017-06-20), each a vintage of its own day. The FY2016 10-K restates 2012-2015 revenues by $12-16M. "Core income" replaces "operating income" from Q1 2017 (display only). DURABLE; four
  themes read, none in scope. RICH 176 (every date from 2014-10-22), FAIR 29, CHEAP 3. FY2004 kept would move 46 classes, FY2005 excluded 21, FY2011 excluded 11. XBULL is the run out of 2011 (+70.3% a year).
  Next range: last print Q3 2017, anchor FY16 $10.28; the FY2017 results and the Tax Act's effect are unread. EV and CRYPTO need `theme_reads`.
  **2018-2021** (209 dates, none refused, 731 in all): no guide, no restated year, no new deal. FY2017's $7.33 is kept at GAAP: the Tax Act's $129M is 6% of its income, and its catastrophes recur. Q2 2020 was a loss
  quarter, no year is one. The preliminary 8-K of 2020-07-14 adds nothing (1 class). EV and CRYPTO read, out of scope. RICH 175, FAIR 28, CHEAP 6 (all six from 2020-03-13 to 2020-05-15). BASE on premium growth would
  move 16 classes, FY2017 excluded 14, FY2011 excluded 10. A wrong item number in 107 models of 2015-2017 was corrected (text only). Next range: last print Q3 2021, anchor FY20 $10.52. FY2011 leaves with the
  FY2021 10-K, and with it BEAR's year, XBULL's run and the sentence on it in `normalization`. GENAI and GLP1 need `theme_reads`.
  **2022-2026** (259 dates to 2026-12-18, none refused, 990 in all): no guide, no restated year. The 10-K has no Item 6 from FY2021, so it gives three years, and year-end book value is the Q4 release's. FY2023's $12.79 is
  kept with its $211M tax benefit (7%); FY2017's fall is BEAR throughout. Corvus (first filing 2024-01-19) and the sale of the Canadian business (2025-05-28; closed 2026-01-02) are text; the sale stays in 2026's growth
  (2 classes). GENAI and GLP1 read, out of scope. RICH 159, FAIR 67, CHEAP 33: the long CHEAP stretches start on the Q4 releases of 2025 and 2026. FY2017 excluded would move 29 classes, core income 24, BASE on premiums 23.
  Last date: RICH, tier AVOID. Last print Q3 2026, anchor FY25 $27.43. The section across all years is in `FINDINGS.md`.
  *Status 2026-12-25:* 990 weekly dates, 2008-01-04 to 2026-12-18, none refused. CHEAP 154, FAIR 161, RICH 675.
<!-- TRV notes end -->
<!-- PRU notes start -->
  PRU (Prudential Financial, Inc., NYSE: PRU, CIK 1137774), the hundred-and-ninety-sixth ticker, sits in `staging/retrospective/PRU` (2008-01-04 to 2009-12-31, 105 dates, none
  refused), a full-data batch: `build_pru.py` (MET's builder), `pru_engine.py.tmpl` (MET's signal set, Prudential's own rule-T thresholds) and `retro/generators/pru/`. The priced Common Stock reflects
  the Financial Services Businesses, so every line is their column of the combining statements; the Closed Block Business (Class B) is left out. EPS is diluted, from continuing operations, GAAP; adjusted
  operating income and all 15 guides, which are on it, are text. A quarter, and the year's EPS, count from the 10-Q or 10-K, because the releases print adjusted revenues only (the AIG rule): 9 dates wait
  and quote the release (`releases`). FY2001 (fourteen days of EPS) is out, so the history and window start in 2002; FY2008 is out as a loss. Anchors: FY06's $6.36 (8 dates), then FY07's $7.58 to the end
  of 2009. Rule T has five values (2002-2006). DURABLE, no live theme. CHEAP and BUY on all 105; no call moves more than 3 classes. The dividend is annual (`annual`; controls in `controls_pru.py`), and no
  filing read states the 2009 one, so $0.58 stands. Yahoo books no split. Next range: from 2010-01-04, test FY2009 for the brokerage joint venture gain (about $1.5 billion after tax, estimated on
  2009-12-15) on its own report, and expect past EPS restated for participating securities. Details: `retro/README.md`, "PRU". SERIES.md and FINDINGS.md are hindsight.
  2010-2013: 209 dates to 2013-12-31, none refused; CHEAP 164, RICH 35, FAIR 10. FY2009 ($7.59) holds two one-off benefits ($1,661M): kept at GAAP until the supplement of 2012-04-26 (a vintage of its own, 2010 and 2011 as sums of
  quarters) restates its income below them, then out. FY2012 stays at $0.91, because its long-term care charge is a yearly assumption review: from 2013-02-26 every class rests on it (counted as a one-off: 32 classes). $32 billion of pension
  transfer premiums in Q4 2012 give BASE +358% on ten dates. Dividend four times the quarterly rate from 2013. CLOUD read: not in the 10-Ks. Next: test 2013 as a loss year on its own 10-K. Details: README, "PRU 2010-2013".
  2014-2017: 208 dates to 2017-12-29, none refused; RICH 100, CHEAP 73, FAIR 35. FY2013 is out as a loss, so FY12's $1.01 stands to 2015-02-20 (RICH on all 59 dates), then $3.20, $12.17 and $9.71: the class follows
  the anchor. The Class B Stock was bought back on 2015-01-02: EPS and every line are the whole company's from Q1 2015, with no recast. Adjusted operating income as the basis would move 197 classes, FY2012 out 95, FY2009
  kept 46. The bull multiple of 26x in 2016-2017 comes from days in 2012 and 2014 at depressed EPS. No theme in scope. Next: test 2017 for the Tax Act on its own 10-K. Details: README, "PRU 2014-2017".
  2018-2021: 209 dates to 2021-12-31, none refused; CHEAP 106, FAIR 55, RICH 48. FY2017 stays at $17.86, because its Tax Act benefit ($2,880M) is less than the $4,983M earned without it: CHEAP on all 52 dates it anchors. FY2020 is out as a
  loss, so FY19's $10.11 stands to the end, 24 months old: kept at about $1.07 (without the loss on the Korean sale) it would turn 40 of the last 45 classes RICH. Adjusted operating income as the basis would move 136 classes. 33 of the 34 CHEAP
  dates of 2021 rest on BASE at +28% to +43% a year, from revenues against the quarters of the pandemic. The 2019 guide ($12.50-13.00) was read on the slide's image: its text holds only the range of an alternative scenario. No guide for 2020 or
  2021. No theme in scope. Next: test 2021 on its own 10-K, and FY2020 again if it is restated. Details: README, "PRU 2018-2021".
  2022-2026: 259 dates to 2026-12-18, none refused; CHEAP 120, RICH 111, FAIR 28; RICH and AVOID on the last date. The class follows the anchor: FY21's $19.51, then $22.40 on the insurance accounting adopted on 2023-01-01 (the supplement of 2023-04-13 is a
  vintage of its own), CHEAP on all 105 dates to 2024-02-16, because FY2022 is out as a loss; then FY23's $6.74 and FY24's $7.50 (RICH 88, FAIR 15) and FY25's $9.99. Adjusted operating income as the basis would move 120 classes. BASE is uncapped on one
  quarter's revenues: at no growth 43 classes turn RICH, and 15 dates from November 2024 carry +136% a year. From 2023 the change in market risk benefits is counted with realized gains, and the change in estimates with policyholders' benefits. The suspension of sales
  in Japan (2026) is text only. No theme in scope. Next: test 2026 on its own 10-K. Details: README, "PRU 2022-2026".
<!-- PRU notes end -->
<!-- GD notes start -->
  GD (General Dynamics Corporation, NYSE: GD, CIK 40533), the hundred-and-ninety-seventh ticker, sits in `staging/retrospective/GD` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data batch on
  the BA and LMT machinery (`build_gd.py`, `gd_engine.py.tmpl`, `retro/generators/gd/`). Calendar year. Prices as traded; per-share figures printed before the 2-for-1 split of 2006-03-27 are halved; 160
  quarterly highs and lows of 1996-2008 match. EPS is diluted from continuing operations, each year from the latest 10-K; 1999-2001 stand at the company's figures before tax benefits ($1.77, $2.015, $2.255).
  Current EPS is the midpoint of the latest filed range (2008: $5.55-5.65, then $6.00-6.05; 2009: $6.70-6.75, $6.00-6.10 from the production-cut 8-K of 2009-03-05, then $6.05-6.15 and $6.15-6.20). BASE takes
  the latest quarter's sales growth, except on the three dates with a 2007 revenue level; growth guided by group is display only. Signals: total backlog (on the definition of the Q4 2006 release), net sales,
  operating earnings, EPS, operating margin; rule T over 1997-2006. CYCLICAL on the 10-K's word for defense spending; no theme in scope; the A-12 litigation is text; nine later names join the anachronism list.
  CHEAP on all 105 dates, BUY on 104: last year's EPS as the anchor moves 11 classes, every signal at BEAR 29, all before mid-September 2008. Outcomes, SERIES.md and FINDINGS.md are hindsight. Any GD profile
  or report in the repository is a 2026 analysis, never an input (retro/README.md, "GD").
  2010-2013 (2010-01-08 to 2013-12-31, 209 more dates, none refused; `gen_gd_2010.py`): 2012 is a loss as reported ($(0.94)) and stands at the company's $6.48 without the charges its Q4 release lists, as
  do that quarter's EPS, operating earnings and margin; net sales stay as reported. The Q4 2011 release guides no EPS, so $6.94 stands for 13 dates. DURABLE from the FY2009 10-K, which drops the word cyclical
  (label only); CLOUD out of scope. CHEAP on 159 dates, RICH on 49 (all from 2013-01-24, when a quarter with sales down 11.7% becomes BASE), FAIR on one; BUY 190, ACCUMULATE 16, WATCHLIST 3. Leaving 2012 out moves
  20 classes, the growth expected by group 11, a five-year P/E window 59.
  2014-2017 (2014-01-10 to 2017-12-29, 208 more dates, none refused; `gen_gd_2014.py`): the Q4 2013 release compares with the Q4 2012 loss on the company's figures ($1.39), 2012 stays at $6.48, and the FY2014 10-K
  restates 2010-2013 for the axle business. Only the July releases of 2015-2017 state an EPS figure, so the last full year's EPS stands on 131 dates. The revenue standard of 2017 restates the year-ago quarters; the history
  keeps $9.08 and $9.87 until a 10-K restates them ($9.29 and $8.64 move no class). ECOMMERCE, STREAMING, ENERGY_TRANSITION and CLOUD are out of scope. RICH on all 208 dates, AVOID on 197 and WATCHLIST on 11: the P/E
  runs from 14x to 22x against a ten-year median near 12.3x. No reading tried moves a class except every signal at its best level (14, to FAIR); a three-year P/E window moves 46 tiers. The Tax Act is in no filing of the range.
  2018-2021 (2018-01-05 to 2021-12-31, 209 more dates, none refused; `gen_gd_2018.py`): 2017 is $9.95, the company's figure without the charge from tax reform ($9.56 as reported); 2015 and 2016 are $9.29 and $8.64 from the FY2017 10-K.
  No filing states an EPS figure ahead, so the last full year's EPS stands. CSRA, bought on 2018-04-03, is in the sales growth BASE takes for the prints of Q2 2018 to Q1 2019 (19.7% to 25.4%): without it 36 classes move, all from 2018-10-25
  to 2019-07-19. Five segments from Q2 2018, four from Q4 2020. EV, CRYPTO and the earlier themes are out of scope. RICH 150, CHEAP 49, FAIR 10; AVOID 111, BUY 66, WATCHLIST and ACCUMULATE 16 each. RICH in 2018 and 2021 is Ratio B and
  the gap (17-23x on most dates against a median of 12-15x), from May 2020 to January 2021 the gap alone, with BUY tiers. A five-year P/E window moves 66 classes, a three-year one 74, the last full year's sales growth for BASE 71.
  2022-2026 (2022-01-07 to 2026-12-18, 259 more dates, none refused; `gen_gd_2022.py`): the last full year's EPS stands until the Q1 2026 10-Q gives a range ($16.45-16.55); the Q3 2026 10-Q (2026-10-30, 8 dates) gives EPS ($17.20-17.30),
  revenue ($56.5-56.8B) and an operating margin around 10.5%, so BASE takes the range and the guided margin step. From FY2021 the 10-Ks print three years, not five; no year needs an adjustment, and 2012 leaves in January 2023. GENAI's scope names
  IT services (17-21% of sales): the 10-Ks name AI only as something the group sells or applies, so no evidence is filed (label only). RICH 253, CHEAP 3, FAIR 3 (all six early in 2025); AVOID 221, WATCHLIST 30, ACCUMULATE 6, BUY 2.
  Ratio B and the gap make 221 dates RICH, the gap alone 32. Every signal at its best level moves 41 classes, a three-year P/E window 20, the last four quarters' EPS 8, the sales expected by segment 5. SERIES.md and FINDINGS.md are hindsight.
<!-- GD notes end -->
<!-- BAX notes start -->
  BAX (Baxter International Inc.; NYSE; CIK 10456; staging, 990 weekly dates 2008-01-04 to 2026-12-18, none refused). Method and checks: `retro/README.md`, "BAX".
  Fact sheet by `retro/generators/bax/gen_bax.py` (27 sources), builder and engine after MDT's. The fiscal year is the calendar year.
  EPS is the company's figure without the special items it lists, 1997 to 2008; the heparin recall stays in. Reported EPS moves 9 classes.
  Every release gives an EPS range for the year (its midpoint is the current EPS) and a sales range excluding currency for the next quarter (BASE).
  Signals: sales and BioScience growth at constant rates, EPS, sales, gross margin. One split (2001); a later Yahoo factor is undone in the builder.
  96 CHEAP, 7 FAIR, 2 RICH, all of the last nine before 2008-10-10. A five-year window moves 37 classes, a three-year one 32.
  Dividend increases enter with the 10-K that first states them (2008-02-27, 2009-02-20).
  2010-2013 (`gen_bax_2010.py`, `BX28`-`BX51`): 209 dates, 206 CHEAP, 1 FAIR, 2 RICH (May and July 2013). The EPS basis holds; an optimization charge is removed every year (0 classes if kept).
  Two quarters of 2010 take their own 10-Q's figures from its date: the infusion-pump recall in sales and cost (2010-05-11) and an impairment (2010-11-04).
  The sales guides of July and October 2013 include Gambro, as published (0 classes without it). Charges stay in sales and margins. CLOUD: not named by the 10-Ks, no watch.
  A three-year window moves 116 classes, a five-year one 60, reported EPS 11, last year's EPS 11.
  2014-2017 (`gen_bax_2014.py`, `BX52`-`BX79`): 208 dates, 88 CHEAP, 18 FAIR, 102 RICH. From 2014 the company's EPS also leaves out amortization, so EPS is as reported, with the GAAP ranges (82 classes on the company's).
  The separation of Baxalta (2015-07-01) is a distribution: Yahoo's 1841:1000 is undone for earlier days (65 classes as a split). The history holds the business until the 8-K of 2015-10-27 (2014) and the FY2015 10-K (2011 on).
  Fiscal 2013, once restated, and 2016 (gains on the retained shares) are out by the one-off test and its mirror; the 2016 ranges are not used, so $0.72 anchors 2016 at 50-68x.
  Classes from July 2015 follow the accounts: in 2017 the multiple lies between two groups of window days and equals its own median. BioScience growth is n/r from the Q3 FY15 release. No later theme is in scope.
  2018-2021 (`gen_bax_2018.py`, `BX80`-`BX111`): 209 dates, 191 CHEAP, 18 FAIR, 0 RICH. EPS stays as reported: $1.30, $2.99, $1.93, $2.13; the GAAP ranges anchor each year, and $1.93 from 2020-03-18 to 07-24, when no guidance was given.
  The restated 2015-2018 ($0.46, $8.96, $1.10, $2.84) enter with the FY2019 10-K on 2020-03-17; from 2020-02-14 the models quote the company's warning on the older statements (0 classes if entered in October 2019).
  Q3 FY19 is a print without EPS (n/r). With no sales range in numbers (April, July and October 2020) BASE takes the latest quarter's growth; in February 2021 the year's range. `notices` hold statements that change no field.
  Classes still follow the accounts: the median of 47-50x comes from 2011-2015 days priced with the distributed business (136 classes on one footing, all before February 2021). 2015 passes the one-off test narrowly once restated (6 classes).
  Hillrom, bought 2021-12-13, is quoted only: no print of the range holds its sales. EV and CRYPTO read and out of scope.
  2022-2026 (`gen_bax_2022.py`, `BX112`-`BX147`): 259 dates, all CHEAP and BUY. EPS as reported: $2.53 for 2021 ($2.01 from the FY2023 10-K), then losses for 2022, 2023, 2024 and 2025, all out. GAAP ranges end in April 2023.
  So fiscal 2021 anchors 193 dates, $2.01 from 2024-02-09 to the end, almost five years old by then. Fiscal 2023, restated to $0.36 without Kidney Care in February 2025, fails the one-off test: kept in, 96 dates turn RICH.
  A guided loss (October 2022) and adjusted-only ranges (from July 2023) leave the last full year standing. The pro forma $0.91 for 2021 without Kidney Care is not used (0 classes). A three-year window moves 70, a five-year one 29.
  BioPharma Solutions (2023) and Kidney Care (2025) were sold for cash: no factor; the label says while the anchor still holds one. Hillrom's sales stay in growth (0 classes).
  From fiscal 2025 growth excluding currency is the company's operational, then organic figure; from February 2026 no quarter is guided. GLP1 is on the watch list under the FY2023 10-K only (text).
<!-- BAX notes end -->
<!-- GLW notes start -->
  GLW (Corning Incorporated, NYSE: GLW, CIK 24741, hundred-and-ninety-ninth ticker): 2008-2026, 990 weekly dates (2008-01-04 to 2026-12-18), none refused. `gen_glw.py`, `gen_glw_2010.py`, `gen_glw_2014.py`, `build_glw.py`, own rule-T thresholds.
  Closes as traded; the annual reports' 48 quarterly highs and lows of 2003-2008 equal Yahoo's to the cent. The split of 2000 precedes the P/E window (from 2006).
  EPS is GAAP diluted from continuing operations: the company's figure excluding special items also removes the asbestos settlement's quarterly change in value, which recurs (the PPG rule, same settlement).
  2005 ($0.38 against $0.86) is distorted and takes the losses of 2001-2004 with it; 2008 ($3.32 against $1.53, valuation allowances released) is distorted by benefits and out from 2009-01-28. History: $1.16 and $1.34.
  $1.34 is the anchor to the end of 2009. Guides: the next quarter's sales in dollars to October 2008 (year-ago level); in 2009 none, so the latest quarter's growth, less currency from its 10-Q's day.
  Signals: the MU and TXN set. Glass volume, prices and equity earnings (half of net income) are display only. DURABLE: no 10-K says "cyclical". The 8-K of 2008-03-31 is a vintage for the segment lines.
  CHEAP 100, FAIR 2, RICH 3, BUY on all. At BASE's rate for BULL 38 classes move; the last four quarters' EPS moves 10; the company's EPS basis moves 5.
  Any GLW profile or report in the repository is a 2026 analysis, never an input (retro/README.md, "GLW").
  2010-2013 (209 dates): the asbestos change stays among the special items every year and the 2013 "core" figures also remove currency, so EPS stays GAAP: $1.28, $2.25, $1.77, $1.15. No year fails a one-off test.
  The 8-K of 2013-04-05 restates 2010-2012 for pension accounting ($2.26, $1.78, $1.09): a vintage from 2013-04-08. No sales guide exists; 2013's growth less currency is that of core net sales (the yen alone).
  Notes of topic `outlook` hold words on the quarter under way and the preliminary Q3 2013 figures. CLOUD read and out of scope. The Samsung agreements of 2013-10-22 are a note: not closed in the range.
  CHEAP 171, FAIR 13, RICH 25 (all FAIR and RICH from 2013-04-12); BUY 170. The company's EPS basis moves 38 classes, the yen left in 11, 2008 at $1.53 16.
  2014-2017 (208 dates): the Korean display venture is consolidated from Q1 2014 and its sales stay in growth (the AVGO rule): all 22 CHEAP dates rest on them. EPS stays GAAP: $1.34, $1.73, $1.00.
  2016 ($3.23 against a core $1.55, a $2,676M untaxed gain on the Dow Corning exchange) is out by the mirror test, so 2015's $1.00 is the anchor to the end of 2017. CHEAP 22, FAIR 53, RICH 133 (every date from 2016-01-27).
  No sales guide. Growth less currency is that of core net sales (yen and won); a fourth quarter, which has no 10-Q, takes its release's figure from the release's day (`stated_in`). Four themes read on every 10-K, all out of scope.
  2018-2021 (209 dates, `gen_glw_2018.py`): 2017 ($(0.66), a loss on the Tax Act's $1,755M, core $1.72) and 2020 ($0.54 against a core $1.39) are out as distorted. GAAP $1.00 (2015) is the anchor to 2019-01-25, then $1.13, $1.07, and $1.07 again through 2021.
  2018 has a full-year sales guide ($11 billion, then $11.3 billion) and 2021 next-quarter guides, all of core sales, each read against core sales a year before (guide field `basis`). 2019 and 2020 have none: the latest quarter's growth less currency.
  RICH and AVOID on all 209, in all eight robustness variants. Bought sales, currency, the guides and the company's EPS move 0 to 2 classes; the last four quarters' core EPS moves 58, a five-year window 46, 2016 at $3.23 52.
  Samsung Display's preferred shares convert in April 2021 (Q2 EPS $(0.42)): 2021's one-off test must weigh it. EV and CRYPTO read and out of scope. The update of 2019-09-16 was never filed.
  2022-2026 (259 dates, `gen_glw_2022.py`): GAAP $1.28, $1.54 and $1.83 (2021, 2022, 2025). 2023 ($0.68 against a core $1.70) and 2024 ($0.58 against $1.96) are out as distorted, every listed item counted: currency is the largest, and on the plain one-offs alone both would stay.
  So $1.54 is the anchor from 2023-02-01 to 2026-01-23, up to 37 months old. Every release guides the next quarter's core sales in dollars, read against the year-ago quarter's; the 8-K of 2024-07-08 is a guide of its own. The company's yen rate moves from 107 to 120 in 2025, its base not recast.
  The 8-Ks of 2025-04-29 and 2026-04-28 recast the segments: vintages for those lines alone. GENAI is a source of demand in the 10-Ks (data-center fiber), so out of scope; GLP1 out of scope. The Springboard plan, display price increases, NVIDIA's warrants and the stock program are text.
  CHEAP 7, FAIR 26, RICH 226 (every date from 2025-05-09; RICH and AVOID on 2026-12-18). Keeping 2023 and 2024 moves 10 classes, the last four quarters' EPS 58, their core EPS 168, a five-year window 88, the company's EPS basis 35.
<!-- GLW notes end -->
<!-- AMAT notes start -->
  AMAT (Applied Materials, Inc., Nasdaq, CIK 6951, two-hundredth ticker) **2008-2009** (105 dates from 2008-01-04, none refused; `gen_amat.py`, `build_amat.py`, own rule-T thresholds). The fiscal year ends on the last Sunday of October.
  EPS: FY2002-FY2004 are the company's own "ongoing" figures ($0.20, $0.13, $0.85: one-off items out, stock pay and amortization in), the other years GAAP; from FY2006 its figure also leaves out stock pay and amortization, so it is not used.
  So FY2003, a GAAP loss, is a usable year and the history holds the full ten (45 classes move if GAAP rules throughout). FY2009, a loss without its one-off items too, leaves only itself: $0.70 stands from November 2008 on.
  The releases print no outlook. Two filings give a next quarter's net sales: the 8-K of 2009-02-02 (early figure) and the call transcript filed on 2009-11-12 (+10% to +25% on the quarter before, `seq_stated`). "More than 30 percent" for fiscal 2010 is words.
  Signals: the MU, LRCX and TXN set, quarters as reported against the release's own year-ago column; new orders, backlog and segments display only. CYCLICAL on its own words. Dividend $0.06 a quarter.
  Closes as traded; the reports' 176 quarterly highs and lows of closes for FY1998-FY2009 agree within 0.03%. The splits of 2000 and 2002 are in `splits`; no figure used needs a factor.
  CHEAP and BUY on all 105: the ten-year median P/E is 25-32x. A two- or three-year window moves 77 and 76 classes, BULL and XBULL at BASE's rate 40. At least one variant is RICH on 28 dates of April to November 2009.
  2010-2013 (209 dates from 2010-01-08, none refused; `gen_amat_2010.py`): GAAP $0.70 (FY2010) and $1.45 (FY2011). FY2012 ($0.09) and FY2013 ($0.21) are distorted by goodwill impairments (16% and 46% of EPS without the listed one-offs,
  after tax) and out: $1.45 stands from November 2011 to the end. From fiscal 2010 the company's figure keeps stock pay in but still leaves out amortization, so it stays unused. Every release prints a next-quarter outlook against the quarter before
  (`seq_stated`; "approximately flat" is 0%, "up slightly" words); fiscal 2012's $9.1-9.5 billion sets the segment bridge only. Dividend $0.07 to $0.10, each from the first filing with the rate. Varian and Tokyo Electron are text. CLOUD out of scope.
  CHEAP on all 209, BUY 197. FY2012 and FY2013 at any figure move 47 to 60 classes, a two-year window 85, one quarter's outlook none.
  2014-2017 (208 dates from 2014-01-10, none refused; `gen_amat_2014.py`): $1.45 stands on the first 44, when it is 26 to 36 months old: CHEAP, and RICH at reported EPS, without one-offs or on four quarters. Then GAAP of each year, all past the one-off test: FY2014 $0.90,
  cut to $0.87 by the 10-K ($34M more tax), FY2015 $1.12, FY2016 $1.54, FY2017 $3.17. The company's figure still leaves out amortization. FY2009, FY2012 and FY2013 stay gaps. Outlooks against the quarter before to August 2016 ("a couple" is two), in dollars from
  2016-11-18 (`level_stated`). Tokyo Electron, ended 2015-04-27, and three buyback programs are text; the segments of August 2016 enter the bridge with the FY2016 10-K. Dividend $0.10 throughout. No later theme applies; CYCLICAL on softer words.
  CHEAP 82, FAIR 33, RICH 93; BUY 48. FY2012 and FY2013 as reported move 129 classes, a two-year window 105, four quarters' EPS 104, BASE at most +20% 42. The variants are split on 115 dates.
  2018-2021 (209 dates from 2018-01-05, none refused; `gen_amat_2018.py`): GAAP of each year, all past the one-off test: FY2018 $3.23 (76% of its EPS without the $1,112M of tax-law charges), FY2019 $2.86, FY2020 $3.92, FY2021 $6.40. A new revenue standard restates
  FY2018 to $2.96 with the Q4 FY19 release (`restated`) and FY2017 to $3.25 with the FY2019 10-K; the fiscal 2019 outlooks are read against year-ago quarters on the old standard. The Q2 FY20 outlook is withdrawn on 2020-03-24 (`withdrawn`) and the Q2 FY20 release has
  none: the latest quarter's growth stands in to 2020-08-07. Kokusai Electric (2019-07-01 to 2021-03-29, a $154M fee) and two buyback programs are text. Dividend $0.20, $0.21, $0.22, $0.24. EV and CRYPTO read, out of scope. The 10-Ks print no price ranges any more.
  CHEAP 77 (all of 2018), FAIR 31, RICH 101 (all of 2021); BUY 101. Four quarters' EPS move 50 classes, the company's figures 46, BULL and XBULL at BASE's rate 45, FY2018 at $4.27 41, a two-year window 44. 2019 is the least certain year.
  2022-2026 (259 dates from 2022-01-07, none refused; `gen_amat_2022.py`): GAAP of each year, all past the one-off test: FY2022 $7.44, FY2023 $8.11, FY2024 $8.61, FY2025 $8.66 (92% of its EPS without $1,090M of tax items and the investment gains), FY2026 $12.62. The gaps of
  FY2012 and FY2013 leave in November 2022 and 2023. Every release prints an outlook in dollars, in a table from Q1 FY25's; the press release of 2022-10-12 revises Q4 FY22's for the export rules, the estimate of 2025-10-02 is text. Subpoenas, the $252.5M export settlement and
  the stake in BE Semiconductor Industries are text. Dividend $0.26, $0.32, $0.40, $0.46, $0.53. GENAI and GLP1 read, out of scope: AI is a source of demand. "Net revenue", later "revenue", is net sales. CHEAP 61 (40 of them in 2022), FAIR 52, RICH 146; BUY 106.
  BULL and XBULL at BASE's rate move 86 classes, a two-year window 83, the company's figures 58, four quarters' EPS 32. The last six dates are FAIR, tier BUY, only because the outlook's +58% runs uncapped in BASE: capped at +20% they are RICH.
<!-- AMAT notes end -->
<!-- STT notes start -->
  STT (State Street Corporation, NYSE: STT, CIK 93751), the two-hundred-and-first ticker, sits in `staging/retrospective/STT` (2008-01-04 to 2009-12-31, 105 dates, none refused;
  `gen_stt.py`, `build_stt.py`, `sens_stt.py`). Yahoo's series is the priced share: 217 printed prices match, every close among them. EPS is the company's operating basis, which leaves out one-off
  items alone in this range: $4.57 for FY2007 (GAAP $3.45), $5.21 then $5.61 for FY2008 (GAAP $3.89, $4.30). The 10-Ks print GAAP only, so the releases' figures stay. The yearly goals for operating revenue and EPS growth
  are guides in numbers on that basis: ranges converted on the base they name, "flat" is 0%, words leave the last range; from 2009-10-20 $4.13-4.17. Signals are GAAP as published (revenue, assets under
  custody, expense gap, servicing fees, margin). Two quarters are restated (`restated`): Q4 2008 by the 8-K of 2009-02-05, Q3 2009 by its 10-Q of 2009-11-06 (a $250M legal provision after the
  release). The $3.7B extraordinary loss of May 2009 is outside the EPS line. Dividend $0.22, $0.23, $0.24, then $0.01 (2009-02-05). DURABLE, no live theme. CHEAP and BUY on all 105 dates: the price is under
  the EPP floor on 92, and no reading tried moves a class. The next range starts on 2010-01-04: test FY2009 and what the operating basis does with the conduits' discount accretion, read CLOUD. Details:
  retro/README.md, "STT". SERIES.md and FINDINGS.md are hindsight only.
  2010-2013 (209 dates, none refused; `gen_stt_2010.py`, `sens_stt_2010.py`): FY2009 is $4.11 on the operating basis of its own release. From FY2010 that basis also leaves out the conduits' discount accretion, a
  recurring item, so EPS is GAAP ($3.09, $3.79, $4.20) and the company's figures and goals are text. No goal in numbers: the last full year's EPS and the latest quarter's revenue growth stand in, but for the early Q2 2010
  revenue figure (two dates). Dividend $0.18, $0.24, $0.26. CLOUD read on the 10-Ks, no effect. CHEAP 121, FAIR 39, RICH 49. The step of 2011-01-20, CHEAP to RICH, is the EPS seam, not the price. The
  company's basis would move 46 classes, a five-year window 97. The next range starts on 2014-01-06: test FY2013, look for goals in numbers, read ECOMMERCE, STREAMING and ENERGY_TRANSITION.
  2014-2017 (208 dates, none refused; `gen_stt_2014.py`, `sens_stt_2014.py`): GAAP every year ($4.62, $4.57, $4.47, $4.97), as each release's operating basis still leaves the accretion out; from the Q1 2017 release
  (2017-04-26) it keeps it in, with no full year printed yet. 2014 has a revenue goal of 3-5% and no EPS goal: it is the forward growth. Later outlooks are components, so text. Q4 2014 is restated on 2015-02-23 (a legal
  accrual); the Q4 2015 release and the FY2015 10-K revise 2011-2014 for expenses wrongly invoiced ($3.77, $4.17, $4.43, $4.53). Dividend $0.30, $0.34, $0.38, $0.42. RICH 206, FAIR 2; GAAP in every year moves 14
  classes, a five-year window 2. The next range starts on 2018-01-01: test FY2017 on the new basis, look for the Tax Act's items and for goals in numbers, read EV and CRYPTO.
  2018-2021 (209 dates, none refused; `gen_stt_2018.py`, `sens_stt_2018.py`): EPS is the company's own again from FY2017: $6.41 on the operating basis (it keeps the accretion in), $6.26 from the Q4 2018 release, then "excluding notable items"
  $7.22 (later $7.21), $6.17, $6.70. The Q1 2019 release and the 8-K of 2019-05-02 are vintages of a change in accounting that revises 2014-2018 (`notices_from`); Q4 2019 is restated on 2020-02-21. No goal in numbers: component outlooks and
  medium-term targets are text. The software company of 2018 is in growth as published (3 classes); the deal of 2021-09-07 is text. Dividend $0.47, $0.52, $0.57. EV out of scope, CRYPTO on the watch list. CHEAP 95, RICH 83, FAIR 31; GAAP moves
  52 classes, the targets as goals 60, a five-year window 55. The next range starts on 2022-01-03: test FY2021, look for the 2021 deal's fate, read GENAI and GLP1.
  2022-2026 (259 dates from 2022-01-07 to 2026-12-18, none refused; `gen_stt_2022.py`, `sens_stt_2022.py`): EPS excluding notable items every year: $7.44, $7.41, $7.66, $8.67, $10.30 (GAAP $7.19, $7.19, $5.58, $8.21, $9.40), each item a one-off by the
  section's rules; repositioning in six years of eight stays read as restructuring. The slides of 2022-03-09 move servicing fees of 2020-2021 (a vintage, no class). No goal in numbers: component outlooks and medium-term targets are text. The 2021 deal
  ended on 2022-11-30. Dividend $0.63, $0.69, $0.76, $0.84, $0.92, from the filing that declares it. GENAI and GLP1 out of scope, CRYPTO on the watch list. Q3 2023's loss on securities distorts growth twice (22 classes). CHEAP 124, RICH 121 (all of
  2026), FAIR 14; last date RICH, AVOID at 15.0x. GAAP moves 60 classes, a five-year window 104, the outlooks as goals 45. The series is complete; the section across all years closes FINDINGS.md.
<!-- STT notes end -->
<!-- TJX notes start -->
  TJX (The TJX Companies, Inc., NYSE: TJX, CIK 109198), the two-hundred-and-second ticker, sits in `staging/retrospective/TJX` (2008-01-04 to 2009-12-31, 105 dates, none refused), a full-data batch on the HD
  machinery (`build_tjx.py`, `tjx_engine.py.tmpl`, `retro/generators/tjx/`). The fiscal year ends on the last Saturday in January and carries that year's number (fiscal 2008 ended 2008-01-26). Prices are as traded by
  the existing split rule; 92 of 96 quarterly high and low readings in the 10-Ks match. EPS is from continuing operations, at the company's figure without one-offs where it prints one: 2008 $1.91, then $1.93 without
  Bob's Stores (reported $1.66, $1.68); 2009 $2.01 ($2.08). Figures that also remove currency effects are not used. Current EPS is the midpoint of the fiscal-year range; none for fiscal 2010 before 2009-08-18, so
  $2.01 stands. Total sales are never guided: BASE takes the latest quarter's net sales growth. Signals: comparable store sales, gross margin, net sales, inventory less sales, operating margin; rule T over fiscal
  1998-2007. BEAR rests on the stock option expense seam at 2002. Inventory growth is n/r from Q3 FY09 to Q2 FY10 (Bob's Stores sold). DURABLE; no theme in scope; five later names join the anachronism list.
  CHEAP 86, FAIR 6, RICH 13: a five-year window moves 16 classes, reported EPS 10. Outcomes, SERIES.md and FINDINGS.md are hindsight. Any TJX profile or report in the repository is a 2026 analysis, never an
  input (retro/README.md, "TJX").
  2010-2013: 209 dates (2010-01-08 to 2013-12-31, none refused; `gen_tjx_2010.py`, `sens_tjx_2010.py`). The year ends on the Saturday nearest to 31 January from fiscal 2010 (fiscal 2013: 2013-02-02, 53 weeks). Two-for-one
  split, first `splits` record: announced 2012-01-06, effective 2012-02-03. EPS and quarterly margins leave out the closing of A.J. Wright: 2011 $3.49 ($3.30), 2012 $1.99 ($1.93). The 53rd week stays in (2013 $2.55).
  Guides are EPS ranges without one-offs; Q4 FY13's +15.1% on 14 weeks stands as reported. BEAR is flat from 2011-02-24. CHEAP 133, FAIR 40, RICH 36: a five-year window moves 88 classes, the 53rd week 17.
  2014-2017: 208 dates (2014-01-10 to 2017-12-29, none refused; `gen_tjx_2014.py`, `sens_tjx_2014.py`). EPS without one-offs: 2014 $2.83 ($2.94, a tax benefit), 2015 $3.16 ($3.15), 2017 $3.53 ($3.46, a debt charge and
  a pension settlement); 2016 $3.33. The charges' own lines are added back to the operating margin (`one_offs_k`). The fiscal 2018 guide keeps its 53rd week ($0.11). ECOMMERCE is on the watch list from 2015-01-02 in each
  10-K's words (the WMT and TGT encoding; text only). RICH 199, CHEAP 9 (2017-06-23 to 2017-08-11, 2017-11-15; not robust): a three-year P/E window moves 123 classes, a five-year one 65, the anchor 9, the 53rd week 4.
  2018-2021: 209 dates (2018-01-05 to 2021-12-31, none refused; `gen_tjx_2018.py`, `sens_tjx_2018.py`). EPS: 2018 $4.04 as reported (the company's $3.85 also drops the 53rd week), 2019 $2.45 ($2.43, a pension charge), 2020 $2.67;
  fiscal 2021 ($0.07, a debt charge larger than its net income, no figure without it) is excluded. Second two-for-one split: named 2018-09-17, effective 2018-11-07. The fiscal 2021 guide is withdrawn from 2020-03-20, so $2.67 stands
  on 94 dates to the end. No dividend from 2020-03-27 to 2021-02-24. Comparable store sales n/r from Q1 FY21. RICH 132, CHEAP 56, FAIR 21. BASE takes the latest quarter's sales growth, -52.5% to +128.8% around the closures: the
  26 CHEAP dates from 2021-05-20 to 2021-11-12 rest on it alone. A five-year window moves 47 classes, the anchor 41, the guides without the tax cut 39.
  2022-2026: 259 dates (2022-01-07 to 2026-12-18, none refused; `gen_tjx_2022.py`, `sens_tjx_2022.py`). EPS: 2022 $2.85 ($2.70, a debt charge), 2023 $3.11 ($2.97, a Russian stake written down), 2024 $3.86 with its 53rd week, 2025 $4.26, 2026 $4.73
  ($4.87, a card-fee settlement); fiscal 2021 stays excluded. $2.67 ends on 2022-02-18. From 2022-05-18 the releases guide the pretax margin: its step from the year before enters BASE (`op_margin_guide_bp`). The fiscal 2027 ranges leave
  out tariff refunds; three quarters take the release's own adjusted gross margin (`gross_margin_published`). Fiscal 2023's comparable store sales are U.S. only. RICH 196, CHEAP 41, FAIR 22; the last date is RICH, WATCHLIST. The 26 CHEAP
  dates to 2022-08-12 rest on growth over closed stores, the 15 from 2023-08-17 on fiscal 2024's margin step and extra week. A three-year window moves 70 classes, fiscal 2021 kept 62, a five-year window 43, no margin step 33.
<!-- TJX notes end -->
<!-- ALL notes start -->
  ALL (The Allstate Corporation, NYSE: ALL, CIK 899051), the two-hundred-and-third ticker, sits in `staging/retrospective/ALL` (2008-01-04 to 2009-12-31, 105 dates, none refused), a
  full-data batch: `build_all.py` (TRV's insurer builder without its merger rules), `all_engine.py.tmpl` (the insurer signal set, own rule-T thresholds over 1997-2006) and
  `retro/generators/all/`. The FY1998-FY2002 annual reports are appendices of the proxy statements. EPS is GAAP diluted before accounting changes; operating income per share is display only. No
  EPS guide exists: the outlook is a combined ratio range (text). FY2005, the hurricane year, is kept at $2.64. FY2008, a loss of $(3.07), is out from 2009-01-29, so FY07's $7.77 anchors all of
  2009: read the 1.9-4.1x multiples of that year as a price against 2007's earnings. Releases come after the close; the Q1 2009 one dates its own Friday. CYCLICAL (label), no live theme. CHEAP 105,
  BUY 105. FY2008 at the company's $3.22 would move 6 classes, a three-year P/E window 16, every signal at either extreme 0. Next range: the FY2009 10-K may restate full-year EPS for the
  share-count rule; CLOUD needs a `theme_reads` entry from 2012-10-30. Details: `retro/README.md`, "ALL".
  **2010-2013** (209 dates to 2013-12-31, none refused; `gen_all_2010.py`): RICH 156, CHEAP 35, FAIR 18. The class follows the EPS year in force: FY09's $1.58 (from 2010-02-11), FY10's $1.71, FY11's
  $1.51 and FY12's $4.68 (from 2013-02-07). FY2008 stays out; the catastrophe years stay in at GAAP. The 8-K of 2012-05-02 restates 2007-2011 for the acquisition-cost rule and is a vintage of its own.
  EPS on operating income would move 115 to 129 classes, the catastrophe years taken out 204. Esurance, Lincoln Benefit Life and the pension charge are text (`capital`, new kind `charge`). CLOUD is read
  out of scope. Next range: test FY2013's one-offs on its own release; ECOMMERCE, STREAMING and ENERGY_TRANSITION need readings. Details: `retro/README.md`, "ALL 2010-2013".
  **2014-2017** (208 dates to 2017-12-29, none refused; `gen_all_2014.py`): RICH 91, FAIR 72, CHEAP 45. The class follows the EPS year in force: FY13's $4.81 (from 2014-02-06), FY14's $6.27, FY15's $5.05 and
  FY16's $4.67 (from 2017-02-02; all of 2017 is RICH on it). No year is restated; FY2008 stays out; FY2013 (net listed losses of $872M) and FY2016 (catastrophes above net income) stay at GAAP. EPS on operating income
  would move 88 to 115 classes, FY2013's items added back 64. SquareTrade, Lincoln Benefit Life's closing and the planned seven segments are text. DURABLE on 104 dates, where the FY2014 and FY2015 10-Ks do not say
  cyclical (label only). Four themes read out of scope. Next range: the Tax Act and the segment recast. Details: `retro/README.md`, "ALL 2014-2017".
  **2018-2021** (209 dates to 2021-12-31, none refused; `gen_all_2018.py`): CHEAP 152, RICH 57. The class follows the EPS year in force without exception: FY17's $8.36 (from 2018-02-08), FY18's $5.96, $5.70 once restated,
  FY19's $14.03 (from 2020-02-05) and FY20's $17.31. The 8-K of 2019-05-16 restates 2014-2018 for the pension change and is a vintage of its own; FY2008 leaves with FY2018's release; FY2017 stays at GAAP with its $506M Tax Act
  benefit. The 2021 prints are continuing operations (life and annuities sold); no filing recasts a full year, so $17.31 stands, and pro formas are unused. National General stays in growth as published (0 classes). EPS on operating
  income would move 74 classes, FY2018 taken out 52. DURABLE on 151 dates (label only). Six themes read out of scope. Next range: FY2021 and the recast of the annual years. Details: `retro/README.md`, "ALL 2018-2021".
  **2022-2026** (259 dates to 2026-12-18, none refused; `gen_all_2022.py`), the last range: CHEAP 209, RICH 30, FAIR 20; last date CHEAP, BUY. FY2022, $(5.22), and FY2023, $(1.20), are out as losses, so FY21's $16.98 from
  continuing operations ($17.03 once restated) anchors 157 dates to 2025-01-31: read those multiples as a price against 2021. FY24's $16.99 follows (from 2025-02-06), then FY25's $38.06 (from 2026-02-05), kept at GAAP with $1,616M of gains
  on two benefits businesses. FY2023's adjusted $0.95 leaves out recurring investment losses (the FY2008 rule); taking it in would move 101 classes, EPS on adjusted net income 107 to 122, FY2024 out 42. No outlook in numbers. DURABLE
  throughout; eight themes read out of scope. Details: `retro/README.md`, "ALL 2022-2026".
<!-- ALL notes end -->
