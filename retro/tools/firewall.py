#!/usr/bin/env python3
"""
Firewall test: plant fake future facts and prices after CUTOFF, rebuild every archived date before it,
and require byte-identical models. Restores the fact sheet and the price cache afterwards, even on failure.

    python3 retro/tools/firewall.py 2015-01-01
    python3 retro/tools/firewall.py 2008-03-31 UNP          # the UNP series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 LOW          # the LOW series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 AAPL         # the AAPL series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 NKE          # the NKE series in staging/retrospective
    python3 retro/tools/firewall.py 2009-10-01 AVGO         # the AVGO series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 PEP          # the PEP series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 MSFT         # the MSFT series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 XOM          # the XOM series in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 CVX          # the CVX series (Chevron Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 SHW          # the SHW series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 WMT          # the WMT series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 RCL          # the RCL series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 MAR          # the MAR series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 BKR          # the BKR series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 PFE          # the PFE series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 CMCSA        # the CMCSA series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 CAT          # the CAT series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 BMY          # the BMY series in staging/retrospective
    python3 retro/tools/firewall.py 2008-07-01 NVDA         # the NVDA series in staging/retrospective
    python3 retro/tools/firewall.py 2023-01-01 F            # the F series in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 F            # the F early era (2008-2011), also in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SO           # the SO series in staging/retrospective
    python3 retro/tools/firewall.py 2022-01-01 CTVA         # the CTVA series in staging/retrospective (from the 2019 listing)
    python3 retro/tools/firewall.py 2014-01-01 KMI          # the KMI series in staging/retrospective (from the 2011 listing)
    python3 retro/tools/firewall.py 2009-01-01 LMT          # the LMT series in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 MU           # the MU series in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 INTC         # the INTC series (Intel Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 GOOG         # the GOOG series in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 JPM          # the JPM series in staging/retrospective
    python3 retro/tools/firewall.py 2009-11-23 V            # the V series in staging/retrospective (from the Q4 FY09 print)
    python3 retro/tools/firewall.py 2009-01-01 SPGI         # the SPGI series (The McGraw-Hill Companies, MHP) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 CB           # the CB series (ACE Limited, ACE) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 LLY          # the LLY series (Eli Lilly and Company) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 UNH          # the UNH series (UnitedHealth Group) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ECL          # the ECL series (Ecolab Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 ECL          # its 2010-2013 dates (cutoffs at each kind of fact of the range)
    python3 retro/tools/firewall.py 2018-01-01 ECL          # its 2014-2017 dates (cutoffs at each kind of fact and at each new theme)
    python3 retro/tools/firewall.py 2022-01-01 ECL          # its 2018-2021 dates (cutoffs at each recast, the withdrawal and each new theme)
    python3 retro/tools/firewall.py 2026-12-19 ECL          # its 2022-2026 dates (cutoffs at each 10-K, recast, numeric guide and new theme)
    python3 retro/tools/firewall.py 2009-01-01 CRM          # the CRM series (salesforce.com) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SCHW         # the SCHW series (The Charles Schwab Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 NEE          # the NEE series (FPL Group, FPL) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 NEM          # the NEM series (Newmont Mining Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 DVN          # the DVN series (Devon Energy Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2013-01-01 LYB          # the LYB series in staging/retrospective (from the 2010 share issue)
    python3 retro/tools/firewall.py 2013-01-01 TRGP         # the TRGP series in staging/retrospective (from its first full year of EPS)
    python3 retro/tools/firewall.py 2009-01-01 OKE          # the OKE series (ONEOK, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 HON          # the HON series (Honeywell International Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 WM           # the WM series (Waste Management, Inc., WMI then WM) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 MMM          # the MMM series (3M Company) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 LIN          # the LIN series (Praxair, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 TMO          # the TMO series (Thermo Fisher Scientific Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SLB          # the SLB series (Schlumberger Limited) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SYK          # the SYK series (Stryker Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ISRG         # the ISRG series (Intuitive Surgical, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ABT          # the ABT series (Abbott Laboratories) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 MRK          # the MRK series (Merck & Co., Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 GILD         # the GILD series (Gilead Sciences, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 BSX          # the BSX series (Boston Scientific Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 TMO          # its 2010-2013 dates (cutoffs at each print, vintage and dividend of the range)
    python3 retro/tools/firewall.py 2018-01-01 TMO          # its 2014-2017 dates (cutoffs at each print, vintage and live theme of the range)
    python3 retro/tools/firewall.py 2022-01-01 TMO          # its 2018-2021 dates (cutoffs at each print, vintage, guide 8-K, dividend and live theme)
    python3 retro/tools/firewall.py 2026-11-28 TMO          # its 2022-2026 dates (cutoffs at each print, vintage, guide, dividend and live theme)
    python3 retro/tools/firewall.py 2009-01-01 AXP          # the AXP series (American Express Company) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 WFC          # the WFC series (Wells Fargo & Company) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 WMB          # the WMB series (The Williams Companies, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 EIX          # the EIX series (Edison International) in staging/retrospective
    python3 retro/tools/firewall.py 2018-01-01 EIX          # the EIX series, 2010-2017 too (retro/README.md, "EIX 2010-2013", "EIX 2014-2017")
    python3 retro/tools/firewall.py 2022-01-01 EIX          # the EIX series, 2018-2021 too (retro/README.md, "EIX 2018-2021")
    python3 retro/tools/firewall.py 2026-11-28 EIX          # the EIX series, 2022-2026 too (retro/README.md, "EIX 2022-2026")
    python3 retro/tools/firewall.py 2009-01-01 PCG          # the PCG series (PG&E Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SRE          # the SRE series (Sempra Energy) in staging/retrospective
    python3 retro/tools/firewall.py 2022-01-01 SRE          # its 2018-2021 dates (cutoffs at each print, vintage, guide 8-K, basis statement and live theme)
    python3 retro/tools/firewall.py 2026-12-12 SRE          # its 2022-2026 dates (cutoffs at each print, vintage, guide 8-K, basis statement, the name change, the split and live theme)
    python3 retro/tools/firewall.py 2014-01-01 WMB          # the WMB series, 2010-2013 too (retro/README.md, "WMB 2010-2013")
    python3 retro/tools/firewall.py 2018-01-01 WMB          # the WMB series, 2014-2017 too (retro/README.md, "WMB 2014-2017")
    python3 retro/tools/firewall.py 2022-01-01 WMB          # the WMB series, 2018-2021 too (retro/README.md, "WMB 2018-2021")
    python3 retro/tools/firewall.py 2009-01-01 ADBE         # the ADBE series (Adobe Systems Incorporated) in staging/retrospective
    python3 retro/tools/firewall.py 2018-01-01 ADBE         # the ADBE series, 2010-2017 too (retro/README.md, "ADBE 2010-2013", "ADBE 2014-2017")
    python3 retro/tools/firewall.py 2022-01-01 ADBE         # the ADBE series, 2018-2021 too (retro/README.md, "ADBE 2018-2021")
    python3 retro/tools/firewall.py 2026-11-28 ADBE         # the ADBE series, 2022-2026 too (retro/README.md, "ADBE 2022-2026")
    python3 retro/tools/firewall.py 2026-11-28 WMB          # the WMB series, 2022-2026 too (retro/README.md, "WMB 2022-2026")
    python3 retro/tools/firewall.py 2010-01-01 IBM          # the IBM series (International Business Machines) in staging/retrospective
    python3 retro/tools/firewall.py 2022-01-01 IBM          # the IBM series, 2018-2021 too (retro/README.md, "IBM 2018-2021")
    python3 retro/tools/firewall.py 2026-11-28 IBM          # the IBM series, 2022-2026 too (retro/README.md, "IBM 2022-2026")
    python3 retro/tools/firewall.py 2010-01-01 CHTR         # the CHTR gate, and from 2019-02-01 its models (retro/README.md, "CHTR 2008-2009" to "CHTR 2018-2021")
    python3 retro/tools/firewall.py 2009-01-01 UPS          # the UPS series (United Parcel Service, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 NFLX         # the NFLX series (Netflix, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2013-01-01 FANG         # the FANG gate, and from 2014-02-21 its models (retro/README.md, "FANG 2008-2009", "FANG 2014-2017", "FANG 2018-2021", "FANG 2022-2026")
    python3 retro/tools/firewall.py 2016-07-01 PYPL         # the PYPL gate, and from 2016-01-29 its models (retro/README.md, "PYPL")
    python3 retro/tools/firewall.py 2013-01-01 META         # the META series (Facebook, Inc., FB) in staging/retrospective (from the 2012 listing)
    python3 retro/tools/firewall.py 2022-01-01 PYPL         # PYPL's 310 models to 2021-12-31 (retro/README.md, "PYPL 2018-2021")
    python3 retro/tools/firewall.py 2026-11-28 PYPL         # PYPL's 566 models to 2026-11-27 (retro/README.md, "PYPL 2022-2026")
    python3 retro/tools/firewall.py 2019-02-06 VRTX         # the VRTX gate and models (retro/README.md, "VRTX 2014-2021", "VRTX 2022-2026")
    python3 retro/tools/firewall.py 2019-03-14 MRNA         # the MRNA gate, and from 2022-02-25 its models (retro/README.md, "MRNA", "MRNA 2022-2026")
    python3 retro/tools/firewall.py 2022-02-01 CEG          # the CEG gate (Constellation Energy Corporation; every date of 2008-2023 refused; retro/README.md, "CEG"),
                                                            # and from 2024-02-28 its models ("CEG 2024-2026")
    python3 retro/tools/firewall.py 2017-11-03 VST          # the VST gate, and from 2020-02-28 its models (retro/README.md, "VST", "VST 2020-2023")
    python3 retro/tools/firewall.py 2026-12-01 VST          # VST 2024-2026: also a planted completed acquisition, AI words and a 10-Q after its release
    python3 retro/tools/firewall.py 2009-01-01 AMGN         # the AMGN series (Amgen Inc.) in staging/retrospective (2026-11-28: all 988 models to 2026-11-27)
    python3 retro/tools/firewall.py 2009-01-01 AZN          # the AZN series (AstraZeneca PLC) in staging/retrospective (retro/README.md, "AZN")
    python3 retro/tools/firewall.py 2022-01-01 AZN          # AZN 2018-2021: also a planted later move of the listing
    python3 retro/tools/firewall.py 2026-12-19 AZN          # AZN 2022-2026: also a planted Q4 print excluding its year and a later ratio change
    python3 retro/tools/firewall.py 2009-01-01 JNJ          # the JNJ series (Johnson & Johnson) in staging/retrospective (retro/README.md, "JNJ")
    python3 retro/tools/firewall.py 2014-01-01 JNJ          # JNJ 2010-2013: also a planted theme reading for every live theme in the later vintage
    python3 retro/tools/firewall.py 2018-01-01 JNJ          # JNJ 2014-2017: also planted sales guides (dollars and operational growth)
    python3 retro/tools/firewall.py 2022-01-01 JNJ          # JNJ 2018-2021: also a planted later revision of every earlier print
    python3 retro/tools/firewall.py 2026-12-19 JNJ          # JNJ 2022-2026: also a planted later history restatement and a later
                                                            # sales guide in operational growth alone
    python3 retro/tools/firewall.py 2010-01-01 PPG          # the PPG series (PPG Industries, Inc.) in staging/retrospective (retro/README.md, "PPG")
    python3 retro/tools/firewall.py 2014-01-01 PPG          # PPG 2010-2013: also a planted later currency wording and optical-only print
    python3 retro/tools/firewall.py 2018-01-01 PPG          # PPG 2014-2017: also a planted later split ratio, vintage years dated before the split,
                                                            # and a print without a Glass segment
    python3 retro/tools/firewall.py 2022-01-01 PPG          # PPG 2018-2021: also planted guides, a withdrawal, revised prints and notices
    python3 retro/tools/firewall.py 2026-12-19 PPG          # PPG 2022-2026: also a planted guide for organic sales in words
    python3 retro/tools/firewall.py 2009-01-01 AMD          # the AMD series (Advanced Micro Devices, Inc.) in staging/retrospective (retro/README.md, "AMD")
    python3 retro/tools/firewall.py 2010-01-01 PM           # the PM gate, and from 2008-04-04 its models (Philip Morris International Inc.; retro/README.md, "PM")
    python3 retro/tools/firewall.py 2014-01-01 PM           # PM 2010-2013: also a planted 8-K guide revision, repurchase program and theme reading
    python3 retro/tools/firewall.py 2018-01-01 PM           # PM 2014-2017: also planted revenue words, heated tobacco units and the 2015 themes' readings
    python3 retro/tools/firewall.py 2022-01-01 PM           # PM 2018-2021: also a planted 8-K bound with a net revenue growth guide and the EV and CRYPTO readings
    python3 retro/tools/firewall.py 2026-11-28 PM           # PM 2022-2026: also a planted margin step guide, volume and excise notes and the GENAI and GLP1 readings
    python3 retro/tools/firewall.py 2019-07-26 DOW          # the DOW gate, and from 2019-07-26 its models (retro/README.md, "DOW")
    python3 retro/tools/firewall.py 2024-09-12 DOW          # DOW 2022-2026: also a planted revenue level and the vintages' theme words
    python3 retro/tools/firewall.py 2013-03-01 ABBV         # the ABBV gate, and from 2013-03-15 its models (AbbVie Inc.; retro/README.md, "ABBV")
    python3 retro/tools/firewall.py 2020-05-11 ABBV         # ABBV 2018-2021: the same, with a growth guide, its supersession and a closed deal planted
    python3 retro/tools/firewall.py 2025-02-01 ABBV         # ABBV 2022-2026: also GENAI and GLP1 readings and an adjusted-only guide planted
    python3 retro/tools/firewall.py 2015-02-01 ABBV         # ABBV 2014-2017: also a planted full year, revenue guide and deal (retro/README.md, "ABBV 2014-2017")
    python3 retro/tools/firewall.py 2014-01-01 PSX          # the PSX gate, and from 2012-08-02 its models (Phillips 66; retro/README.md, "PSX")
    python3 retro/tools/firewall.py 2018-01-01 PSX          # PSX 2014-2017: also a planted closed deal and the three later theme readings (retro/README.md, "PSX 2014-2017")
    python3 retro/tools/firewall.py 2022-01-01 PSX          # PSX 2018-2021: also EV and CRYPTO readings and a planted closing of the Phillips 66 Partners merger (retro/README.md, "PSX 2018-2021")
    python3 retro/tools/firewall.py 2026-12-19 PSX          # PSX 2022-2026: also GENAI and GLP1 readings and a planted closing of every deal (retro/README.md, "PSX 2022-2026")
    python3 retro/tools/firewall.py 2009-01-01 PG           # the PG series (The Procter & Gamble Company) in staging/retrospective (retro/README.md, "PG")
    python3 retro/tools/firewall.py 2018-01-01 PG           # PG 2014-2017: also planted theme readings, a diluted-only growth range and organic sales words
    python3 retro/tools/firewall.py 2022-01-01 PG           # PG 2018-2021: also planted EV and CRYPTO readings on the later vintage
    python3 retro/tools/firewall.py 2026-11-28 PG           # PG 2022-2026: also planted GENAI and GLP1 readings and a diluted-only range's reading
    python3 retro/tools/firewall.py 2010-01-01 MNST         # the MNST series (Hansen Natural Corporation, HANS) in staging/retrospective (retro/README.md, "MNST")
    python3 retro/tools/firewall.py 2014-01-01 MNST         # MNST 2010-2013 (Monster Beverage Corporation, MNST, from 2012; retro/README.md, "MNST 2010-2013")
    python3 retro/tools/firewall.py 2018-01-01 MNST         # MNST 2014-2017 (the 2015 successor issuer, the 2016 split; retro/README.md, "MNST 2014-2017")
    python3 retro/tools/firewall.py 2022-01-01 MNST         # MNST 2018-2021 (the later gross sales, FY2020 excluding its one-offs; retro/README.md, "MNST 2018-2021")
    python3 retro/tools/firewall.py 2026-11-28 MNST         # MNST 2022-2026 (the 2023 and 2026 splits, FY2023 restated by the Q4 2024 release; retro/README.md, "MNST 2022-2026")
    python3 retro/tools/firewall.py 2010-01-01 SBUX         # the SBUX series (Starbucks Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 SBUX         # the SBUX series (Starbucks Corporation) in staging/retrospective (2010-2013: margin targets, dividends, later notes planted too)
    python3 retro/tools/firewall.py 2018-01-01 SBUX         # the SBUX series (Starbucks Corporation) in staging/retrospective (2014-2017: the split-adjusted guide, outlook-elsewhere words and theme readings planted too)
    python3 retro/tools/firewall.py 2022-01-01 SBUX         # the SBUX series (Starbucks Corporation) in staging/retrospective (2018-2021: the dollar revenue guides, the CLOUD, EV and CRYPTO readings planted too)
    python3 retro/tools/firewall.py 2026-11-28 SBUX         # the SBUX series (Starbucks Corporation) in staging/retrospective (2022-2026: the GENAI and GLP1 readings and a later GLP1 watch planted too)
    python3 retro/tools/firewall.py 2016-01-01 BMW          # the BMW gate, and from 2016-03-18 its models (BMW Group's own reports; retro/README.md, "BMW")
    python3 retro/tools/firewall.py 2010-01-01 IBE          # the IBE series (Iberdrola, S.A.; the CNMV's register; retro/README.md, "IBE"; to 2014-01-01: "IBE 2010-2013"; to 2018-01-01: "IBE 2014-2017"; to 2022-01-01: "IBE 2018-2021"; to 2026-12-12: "IBE 2022-2026")
    python3 retro/tools/firewall.py 2026-12-19 SGO          # the SGO series (Compagnie de Saint-Gobain, Euronext Paris; retro/README.md, "SGO")
    python3 retro/tools/firewall.py 2009-01-01 COST         # the COST series (Costco Wholesale Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 KO           # the KO series (The Coca-Cola Company) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 KMB          # the KMB series (Kimberly-Clark Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 CL           # the CL series (Colgate-Palmolive Company) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 CL           # CL 2010-2013: also an organic volume, a growth range and the CLOUD note
    python3 retro/tools/firewall.py 2018-01-01 CL           # CL 2014-2017: also the readings of ECOMMERCE, STREAMING and ENERGY_TRANSITION
    python3 retro/tools/firewall.py 2022-01-01 CL           # CL 2018-2021: also the yearly organic and net sales ranges, a withdrawal, EV and CRYPTO
    python3 retro/tools/firewall.py 2026-12-19 CL           # CL 2022-2026: also the readings of GENAI and GLP1
    python3 retro/tools/firewall.py 2009-01-01 TGT          # the TGT series (Target Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 MO           # the MO series (Altria Group, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 MO           # its 2010-2013 dates (cutoffs at each print, vintage, guide 8-K, dividend and CLOUD)
    python3 retro/tools/firewall.py 2018-01-01 MO           # its 2014-2017 dates (cutoffs at each source date and theme date)
    python3 retro/tools/firewall.py 2022-01-01 MO           # its 2018-2021 dates (cutoffs at each source date and theme date)
    python3 retro/tools/firewall.py 2026-12-19 MO           # its 2022-2026 dates (cutoffs at each source date and theme date)
    python3 retro/tools/firewall.py 2009-01-01 MDLZ         # the MDLZ series (Kraft Foods Inc., later Mondelēz International, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 OR           # the OR series (L'Oréal S.A.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 HAL          # the HAL series (Halliburton Company) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 OXY          # the OXY series (Occidental Petroleum Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 OXY          # OXY 2010-2013: also a later cloud reading and later sale and purchase texts
    python3 retro/tools/firewall.py 2018-01-01 OXY          # OXY 2014-2017: also later theme readings, a restated revenue and distributions
    python3 retro/tools/firewall.py 2022-01-01 OXY          # OXY 2018-2021: also EV's and CRYPTO's readings and a chemical outlook for the year
    python3 retro/tools/firewall.py 2026-12-19 OXY          # OXY 2022-2026: also GENAI's and GLP1's readings, a recast year and a print without chemicals
    python3 retro/tools/firewall.py 2009-01-01 VLO          # the VLO series (Valero Energy Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 MPC          # the MPC series (Marathon Petroleum Corporation) in staging/retrospective (from its 2011 listing)
    python3 retro/tools/firewall.py 2009-01-01 ENI          # the ENI series (Eni S.p.A.) in staging/retrospective
    python3 retro/tools/firewall.py 2014-01-01 ENI          # ENI 2010-2013: also a planted restatement of the latest year and statements of every matter
    python3 retro/tools/firewall.py 2018-01-01 ENI          # ENI 2014-2017: also a planted reason for each excluded year and planted theme words
    python3 retro/tools/firewall.py 2022-01-01 ENI          # ENI 2018-2021: also a planted reading of EV and of the word cloud
    python3 retro/tools/firewall.py 2026-12-19 ENI          # ENI 2022-2026: also planted words for GENAI and GLP1 and a planted count of the word cloud
    python3 retro/tools/firewall.py 2009-01-01 SHEL         # the SHEL series (Royal Dutch Shell plc, later Shell plc) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 NOT          # the NOT series (Novartis AG) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 RHO          # the RHO series (Roche Holding Ltd) in staging/retrospective
    python3 retro/tools/firewall.py 2022-01-01 TSLA         # the TSLA series (Tesla Motors, Inc.) in staging/retrospective (from its 2010 listing)
    python3 retro/tools/firewall.py 2009-01-01 HD           # the HD series (The Home Depot, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 MCD          # the MCD series (McDonald's Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2026-12-19 ABNB         # the ABNB series (Airbnb, Inc.) in staging/retrospective (from its 2020 listing)
    python3 retro/tools/firewall.py 2009-01-01 AMZN         # the AMZN series (Amazon.com, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2018-01-01 HLT          # the HLT series (Hilton Worldwide Holdings Inc.) in staging/retrospective (from its 2013 listing)
    python3 retro/tools/firewall.py 2009-01-01 BKNG         # the BKNG series (priceline.com Incorporated) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 CMG          # the CMG series (Chipotle Mexican Grill, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 DE           # the DE series (Deere & Company) in staging/retrospective
    python3 retro/tools/firewall.py 2026-12-19 UBER         # the UBER series (Uber Technologies, Inc.) in staging/retrospective (from its 2019 listing)
    python3 retro/tools/firewall.py 2009-01-01 DSV          # the DSV series (DSV A/S) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 FER          # the FER series (Grupo Ferrovial, S.A.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 EMR          # the EMR series (Emerson Electric Co.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 TDG          # the TDG series (TransDigm Group Incorporated) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 PH           # the PH series (Parker-Hannifin Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 TT           # the TT series (Ingersoll-Rand Company Limited) in staging/retrospective
    python3 retro/generators/gev/firewall_gev.py            # GEV (GE Vernova Inc.) has a gate and no models: its own test, not this script
    python3 retro/tools/firewall.py 2009-01-01 BA           # the BA series (The Boeing Company) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ETN          # the ETN series (Eaton Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 RTX          # the RTX series (United Technologies Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SIE          # the SIE series (Siemens Aktiengesellschaft) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SU           # the SU series (Schneider Electric SA) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 AIR          # the AIR series (European Aeronautic Defence and Space Company EADS N.V.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 RHM          # the RHM series (Rheinmetall AG) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ORLY         # the ORLY series (O'Reilly Automotive, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ADS          # the ADS series (adidas-Salomon AG) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 MBG          # the MBG series (DaimlerChrysler AG) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 LRCX         # the LRCX series (Lam Research Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ORCL         # the ORCL series (Oracle Corporation) in staging/retrospective
    python3 retro/tools/firewall.py 2026-12-19 PANW         # the PANW series (Palo Alto Networks, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 SAP          # the SAP series (SAP AG) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 CSCO         # the CSCO series (Cisco Systems, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2022-01-01 NOW          # the NOW series (ServiceNow, Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 INTU         # the INTU series (Intuit Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 QCOM         # the QCOM series (Qualcomm Incorporated) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 TXN          # the TXN series (Texas Instruments Incorporated) in staging/retrospective
    python3 retro/tools/firewall.py 2026-12-19 PLTR         # the PLTR series (Palantir Technologies Inc.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 MRVL         # the MRVL series (Marvell Technology Group Ltd.) in staging/retrospective
    python3 retro/tools/firewall.py 2009-01-01 ASML         # the ASML series (ASML Holding N.V.) in staging/retrospective
    python3 retro/tools/firewall.py 2018-01-01 KHC          # the KHC series (The Kraft Heinz Company) in staging/retrospective (from its 2015 listing)
    python3 retro/tools/firewall.py 2022-01-01 KHC          # KHC 2018-2021: also a planted excluded year, outlook words, a recast vintage and a replacing note
    python3 retro/tools/firewall.py 2026-12-19 KHC          # KHC 2022-2026: also a planted organic guide, repurchase program and move of the listing
    python3 retro/tools/firewall.py 2010-01-01 SNW          # the SNW series (sanofi-aventis, Euronext Paris; retro/README.md, "SNW")
    python3 retro/tools/firewall.py 2010-01-01 BAS          # the BAS series (BASF, Xetra; retro/README.md, "BAS")
    python3 retro/tools/firewall.py 2014-01-01 BAS          # BAS 2010-2013: also a planted reading of CLOUD
    python3 retro/tools/firewall.py 2018-01-01 BAS          # BAS 2014-2017: planted readings of the four live themes
    python3 retro/tools/firewall.py 2022-01-01 BAS          # BAS 2018-2021: also EV and CRYPTO, a planted sales range and a withdrawal
    python3 retro/tools/firewall.py 2026-12-19 BAS          # BAS 2022-2026: also GENAI and GLP1, planted electric-vehicle words
    python3 retro/tools/firewall.py 2009-02-26 AWK          # the AWK gate, and from 2009-02-27 its models (American Water Works Company, Inc.; retro/README.md, "AWK")
    python3 retro/tools/firewall.py 2011-02-23 KKR          # the KKR gate, and from 2011-02-24 its models (KKR & Co. L.P.; retro/README.md, "KKR")
    python3 retro/tools/firewall.py 2018-01-01 KKR          # KKR 2014-2017: also planted labels, recasts, a one-off test, theme readings, a distribution policy and a repurchase program
    python3 retro/tools/firewall.py 2022-01-01 KKR          # KKR 2018-2021: also a basis note, an image note, a no-guidance sentence, a dividend kind, a repurchase availability, a successor registrant
    python3 retro/tools/firewall.py 2026-12-12 KKR          # KKR 2022-2026: also no-guidance words, an energy-transition watch quote, GENAI and GLP1 readings, repurchase increases
    python3 retro/tools/firewall.py 2021-03-01 BMW          # BMW 2018-2021: also a planted outlook base, bound and revision, EV event, EV words and CRYPTO reading
    python3 retro/tools/firewall.py 2024-01-01 BMW          # BMW 2022-2026: also planted GENAI and GLP1 readings and an excluded year in the planted vintage
    python3 retro/tools/firewall.py 2010-01-01 ETR          # the ETR series (Entergy Corporation) in staging/retrospective (retro/README.md, "ETR")
    python3 retro/tools/firewall.py 2010-01-01 FISV         # the FISV series (Fiserv, Inc.) in staging/retrospective (retro/README.md, "FISV")
    python3 retro/tools/firewall.py 2010-01-01 VMC          # the VMC series (Vulcan Materials Company) in staging/retrospective (retro/README.md, "VMC")
    python3 retro/tools/firewall.py 2014-01-01 VMC          # VMC 2010-2013: also a later cloud reading and a later Q4 print whose year is a loss, excluded
    python3 retro/tools/firewall.py 2014-01-01 ETR          # ETR 2010-2013: also planted business rows, price labels and the CLOUD reading
    python3 retro/tools/firewall.py 2018-01-01 VMC          # VMC 2014-2017: also a later net earnings guide, later theme readings and a later print's revenue label
    python3 retro/tools/firewall.py 2018-01-01 ETR          # ETR 2014-2017: also a planted reading of every live theme (theme_reads)
    python3 retro/tools/firewall.py 2010-01-01 AEP          # the AEP series (American Electric Power Company, Inc.) in staging/retrospective (retro/README.md, "AEP")
    python3 retro/tools/firewall.py 2014-01-01 AEP          # AEP 2010-2013, and the cutoffs retro/README.md, "AEP 2010-2013" lists
    python3 retro/tools/firewall.py 2018-01-01 AEP          # AEP 2014-2017: also a GAAP-basis print, a display-only guide, theme readings and a gap
    python3 retro/tools/firewall.py 2022-01-01 AEP          # AEP 2018-2021, and the cutoffs retro/README.md, "AEP 2018-2021" lists
    python3 retro/tools/firewall.py 2026-12-12 AEP          # AEP 2022-2026, and the cutoffs retro/README.md, "AEP 2022-2026" lists
    python3 retro/tools/firewall.py 2010-01-01 WEC          # the WEC series (Wisconsin Energy Corporation) in staging/retrospective (retro/README.md, "WEC")
    python3 retro/tools/firewall.py 2014-01-01 WEC          # WEC 2010-2013 (the 2011 split, the investor presentations' ranges, the declared dividends; retro/README.md, "WEC 2010-2013")
    python3 retro/tools/firewall.py 2018-01-01 WEC          # WEC 2014-2017 (the Integrys acquisition, the name, the FY2015 guide basis, the live themes; retro/README.md, "WEC 2014-2017")
    python3 retro/tools/firewall.py 2022-01-01 WEC          # WEC 2018-2021 (the Tax Act's 2017, the presentations' ranges and dividends, EV and CRYPTO read; retro/README.md, "WEC 2018-2021")
    python3 retro/tools/firewall.py 2026-12-12 WEC          # WEC 2022-2026 (the statement-only vintages, the adjusted 2023-2025, the two-basis ranges, GENAI and GLP1 read; retro/README.md, "WEC 2022-2026")
    python3 retro/tools/firewall.py 2010-01-01 XEL          # the XEL series (Xcel Energy Inc.) in staging/retrospective (retro/README.md, "XEL")
    python3 retro/tools/firewall.py 2014-01-01 XEL          # (XEL 2010-2013) and the cutoffs listed in retro/README.md, "XEL 2010-2013"
    python3 retro/tools/firewall.py 2018-01-01 XEL          # (XEL 2014-2017) and the cutoffs listed in retro/README.md, "XEL 2014-2017"
    python3 retro/tools/firewall.py 2022-01-01 XEL          # (XEL 2018-2021) and the cutoffs listed in retro/README.md, "XEL 2018-2021"
    python3 retro/tools/firewall.py 2026-12-19 XEL          # (XEL 2022-2026) and the cutoffs listed in retro/README.md, "XEL 2022-2026"
    python3 retro/tools/firewall.py 2010-01-01 PEG          # the PEG series (Public Service Enterprise Group Incorporated) in staging/retrospective (retro/README.md, "PEG")
    python3 retro/tools/firewall.py 2014-01-01 PEG          # PEG 2010-2013: also later theme readings, and the cutoffs retro/README.md, "PEG 2010-2013" lists
    python3 retro/tools/firewall.py 2018-01-01 PEG          # PEG 2014-2017: the plant unchanged (the later vintage's five theme readings and one-off test planted), and the cutoffs retro/README.md, "PEG 2014-2017" lists
    python3 retro/tools/firewall.py 2022-01-01 PEG          # PEG 2018-2021: the plant unchanged (the later vintage's seven theme readings and one-off test planted), and the cutoffs retro/README.md, "PEG 2018-2021" lists
    python3 retro/tools/firewall.py 2026-12-12 PEG          # PEG 2022-2026: also a planted excluded year on the later vintage and on the planted print's year, and the cutoffs retro/README.md, "PEG 2022-2026" lists
    python3 retro/tools/firewall.py 2010-01-01 EXC          # the EXC series (Exelon Corporation) in staging/retrospective (retro/README.md, "EXC")
    python3 retro/tools/firewall.py 2014-01-01 EXC          # EXC 2010-2013: also a later vintage's theme reading (CLOUD live), and the cutoffs retro/README.md, "EXC 2010-2013" lists
    python3 retro/tools/firewall.py 2018-01-01 EXC          # EXC 2014-2017: also later theme readings, watch-list words, an excluded year and a later share count, and the cutoffs retro/README.md, "EXC 2014-2017" lists
    python3 retro/tools/firewall.py 2022-01-01 EXC          # EXC 2018-2021: also later EV and CRYPTO readings, a later pending deal and an n/r print, and the cutoffs retro/README.md, "EXC 2018-2021" lists
    python3 retro/tools/firewall.py 2026-12-12 EXC          # EXC 2022-2026: also later GENAI and GLP1 readings, a later distribution, a later guide-basis text, adjusted_oneoff ranges and an n/r, adjusted-basis print, and the cutoffs retro/README.md, "EXC 2022-2026" lists
    python3 retro/tools/firewall.py 2022-01-01 VMC          # VMC 2018-2021: also later readings of the 2020 themes (EV, CRYPTO)
    python3 retro/tools/firewall.py 2010-01-01 C            # the C series (Citigroup Inc.) in staging/retrospective (retro/README.md, "C")
    python3 retro/tools/firewall.py 2014-01-01 C            # C 2010-2013: also a later dividend, a later cloud reading and a later vintage with a planted gap
    python3 retro/tools/firewall.py 2018-01-01 C            # C 2014-2017: also later readings of the 2015 themes (theme_text)
    python3 retro/tools/firewall.py 2022-01-01 C            # C 2018-2021: also later EV and CRYPTO readings and a later full-year revenue guide
    python3 retro/tools/firewall.py 2026-12-12 C            # C 2022-2026: also later GENAI and GLP1 readings and later crypto words (the watch list)
    python3 retro/tools/firewall.py 2022-01-01 ETR          # ETR 2018-2021: also planted EV and CRYPTO readings and a display-only (unused) guide
    python3 retro/tools/firewall.py 2026-11-28 VMC          # VMC 2022-2026: also later readings of the 2022-2023 themes (GENAI, GLP1)
    python3 retro/tools/firewall.py 2026-11-28 ETR          # ETR 2022-2026: also planted GENAI and GLP1 readings and a later print with no merchant price (n/r)
    python3 retro/tools/firewall.py 2010-01-01 PGR          # the PGR series (The Progressive Corporation) in staging/retrospective (retro/README.md, "PGR")
    python3 retro/tools/firewall.py 2026-12-12 PGR          # PGR 2022-2026: also planted GENAI and GLP1 readings
    python3 retro/tools/firewall.py 2010-01-01 ELV          # the ELV series (WellPoint, Inc., NYSE: WLP) in staging/retrospective (retro/README.md, "ELV")
    python3 retro/tools/firewall.py 2018-01-01 ELV          # ELV 2014-2017: also a planted later name and symbol, deal states and cloud words
    python3 retro/tools/firewall.py 2022-01-01 ELV          # ELV 2018-2021: also a planted later withdrawal of every year's revenue guide
    python3 retro/tools/firewall.py 2026-12-19 ELV          # ELV 2022-2026: also planted words on artificial intelligence in a later 10-K
    python3 retro/tools/firewall.py 2010-01-01 MA           # the MA series (MasterCard Incorporated) in staging/retrospective (retro/README.md, "MA")
    python3 retro/tools/firewall.py 2026-12-12 MA           # MA 2022-2026: also planted GENAI and GLP1 readings and a later vintage with no gross revenue
    python3 retro/tools/firewall.py 2010-01-01 D            # the D series (Dominion Resources, Inc.) in staging/retrospective (retro/README.md, "D")
    python3 retro/tools/firewall.py 2018-01-01 D            # D 2014-2017: also planted theme readings, watch-list quotes, 2017 segment names and a later name
    python3 retro/tools/firewall.py 2022-01-01 D            # D 2018-2021: also planted EV and CRYPTO readings, vintage segment names, an excluded year, successor segments and an EPS scope
    python3 retro/tools/firewall.py 2010-01-01 DTE          # the DTE series (DTE Energy Company) in staging/retrospective (retro/README.md, "DTE")
    python3 retro/tools/firewall.py 2014-01-01 DTE          # DTE 2010-2013: also a planted CLOUD reading, utility and segment names and a sales note
    python3 retro/tools/firewall.py 2018-01-01 DTE          # DTE 2014-2017: also planted theme readings, a sales source and a basis statement's 'what'
    python3 retro/tools/firewall.py 2022-01-01 DTE          # DTE 2018-2021: also planted EV and CRYPTO readings, a figures source and a later distribution
    python3 retro/tools/firewall.py 2026-12-12 DTE          # DTE 2022-2026: also planted GENAI and GLP1 readings, a cash note and a later pending deal
    python3 retro/tools/firewall.py 2010-01-01 DUK          # the DUK series (Duke Energy Corporation) in staging/retrospective (retro/README.md, "DUK")
    python3 retro/tools/firewall.py 2018-01-01 DUK          # the DUK series, 2014-2017 too (retro/README.md, "DUK 2014-2017")
    python3 retro/tools/firewall.py 2022-01-01 DUK          # the DUK series, 2018-2021 too (retro/README.md, "DUK 2018-2021")
    python3 retro/tools/firewall.py 2026-12-12 DUK          # the DUK series, 2022-2026 too (retro/README.md, "DUK 2022-2026")

Plants a print, a history vintage, an event per live theme and a company name (UNP: also a guide and a
dividend; LOW and AAPL: also a guide with every guided field; NKE: a guide in words, and futures orders on the last print before
CUTOFF that a filing after it states, the 'futures_later' rule; AVGO: a later guide for every guided quarter; PEP: a display-only guide, and total servings that a filing after CUTOFF
first states on the last print before it, the 'servings_later' rule, and a listing on a new exchange; MSFT: a guide with every guided field, a later
range for every quarter the fact sheet guides, a later withdrawal of every guided year, call-only guidance words and a receivables
caveat; XOM: a guide with a production outlook for every guided year and a dividend, and a later print with outlook words, renamed
volume lines and full-year actuals that exclude its own year and restate every earlier one, and a later vintage that excludes a year; SHW: a guide
with every guided field, a later range for every quarter the fact sheet guides, and a later print that renames every reporting line and restates
every year of the history (the 'restates' field of SHW 2015-2017), and a later withdrawal of every guided field (SHW 2018-2020); WMT: a guide
with every guided field (words and a net sales note included), a later range for every quarter the fact sheet guides, and a later print that
renames every reporting line and restates every year of the history, with operating one-offs, a constant-currency rate and a guide basis
(WMT 2015-2017), and a later withdrawal of every guided field (WMT 2018-2020), with an EPS guide stated as growth, a quarter guide's basis and
the fields of a guide converted from reported growth (WMT 2021-2023); RCL: a guide with every guided field (Net Yields as published and at
constant currency, capacity, the display fields, an EPS guide note), a later range for every quarter the fact sheet guides, and a print
whose Net Yields, Net Cruise Costs, occupancy and raw figures are absurd and which restates every year of the history (the 'restates'
field of RCL 2010-2013), a later withdrawal and a later outlook in words for every guided year, the planted print's full-year actuals
excluding its own year and a later vintage that excludes a year, and APCD and occupancy that a filing after CUTOFF first states on the
last print before it (the 'stats_later' rule of RCL 2018-2021), a later dollar revenue guide for every guided quarter and a later
vintage with an income tax line (RCL 2022-2026); MAR: a guide with every guided field (fiscal-year and next-quarter fee ranges and
percentages, the display, note and words fields), a later range for every quarter the fact sheet guides, and a print whose fees, RevPAR,
occupancy, raw figures and full-year actuals are absurd; BKR: a print whose regional revenues, margins, outlook, rig-count note, raw
figures, pro forma table, basis note and full-year actuals are absurd and whose actuals restate every year, and a later display-only
outlook for every quarter an 8-K guides and the two after the last print, and a later vintage excluding a year (the guide and dividend
every fact sheet with a 'guides' list gets, too), and from the 2017 listing of Baker Hughes, a GE company the same in the new company's
own fields (orders, the segment margin, the work in hand; "era" on the planted print, guides and dividend; BKR 2018-2021); PFE: a
print whose full-year actuals are absurd and which restates every year of the history (the 'restates' field of PFE 2010-2013), a later
withdrawal of every guided field of every guided year and a later reissue of the last print before CUTOFF (PFE 2014-2017), a later
vintage excluding a year (PFE 2018-2021), and a later Q4 print whose full-year actuals exclude its own year (PFE 2022-2026); CMCSA: a
print whose subscribers, margins, capital expenditures, raw figures and full-year actuals are absurd (for the year after the latest
vintage before CUTOFF) and which restates every year of the history (CMCSA 2010-2013), a later guide with every guided field (a range,
the words of a one-sided bound, the label and note); CAT: a print whose Machinery, Engines, sales, margins, profit per share, raw figures
and full-year actuals are absurd (for the year after the latest vintage before CUTOFF), with the 2011 segments' raw figures and basis
(CAT 2010-2013), Energy & Transportation's and Power & Energy's (CAT 2023-2026), restating every year of the history (CAT 2014-2017),
a later vintage of the other kind
with planted segment, normalization and theme-tail notes, a later withdrawal of every guided field (CAT 2018-2022), and a later guide
with every guided
field in both forms (dollar and growth ranges for sales and revenues and for profit per share, their bases, words and notes); BMY: a
print whose net sales, growth excluding foreign exchange, U.S. and international growth, margins, quarter EPS, raw figures and full-year
actuals are absurd (for the year after the latest vintage before CUTOFF) and which restates every year of the history, and a later guide
with every guided field (GAAP and non-GAAP EPS ranges, revenue words, a note), a later vintage excluding a year and a later Q4 print
whose full-year actuals exclude its own year (BMY 2014-2017), the guide with a dollar range, a growth range excluding foreign exchange,
their label and the non-GAAP basis note (BMY 2022-2026); NVDA: a print whose revenue, margins, opex and inventory gaps, quarter EPS,
debt and cash, notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage before CUTOFF, a
later Q4 print whose full-year actuals exclude its own year, a later vintage excluding a year whose per-share figures carry a planted
share basis, and a later guide for every quarter guided before CUTOFF, in numbers and in words (from NVDA 2010-2013, the dollar-level
fields too), the planted print released ahead of a planted outlook (NVDA 2014-2017); F: a print whose wholesales, Ford Credit EBT,
revenue, margins, adjusted and GAAP EPS, notes and raw figures are absurd, a later vintage excluding a year with planted share, margin,
wholesale, dividend, segment and normalization notes, and a later display-only outlook for every year guided before CUTOFF (F 2022-2026); SO: a
print whose retail kWh, electric utilities' net income, revenue, operating margin, EPS on every basis, notes, call words and raw figures are
absurd, with absurd full-year actuals (on a planted EPS basis) for the year after the latest vintage before CUTOFF, and a later vintage with
planted notes and every year on a planted EPS basis (SO 2010-2013), the print with a planted revenue note and website-slides words and the
vintage with planted energy-transition quotes (SO 2014-2017), a planted kWh note and a later vintage's excluded-year notes and watch-list
lead-in (SO 2018-2021), and a later adjusted EPS guide for every year guided before CUTOFF, the cutoff's year and the next, and a
vintage with planted out-of-scope words (SO 2022-2026); CTVA: a print whose organic growth, price, margins, EPS, notes, raw figures and previous-quarter value are absurd,
with absurd full-year actuals for the year after the latest vintage before CUTOFF, a later vintage with planted texts, figures and an
excluded year, and a later net sales guide, a later guide without one and a later display for every year guided before CUTOFF; KMI: a
print whose segment EBDA, revenue, margins, EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the
latest vintage before CUTOFF, segment EBDA that a 10-Q after CUTOFF first states on the last print before it (the 'seg_later' rule), a
later vintage with planted texts, figures and an excluded year, and a later display-only outlook for every year, with a later GAAP
earnings guide in each form for every year (a per-share figure, net income, a percentage on the budget, words; KMI 2019-2022); LMT: a
print whose backlog, net sales, segment operating profit, segment margin, EPS, notes, labels and raw figures are absurd, with absurd
full-year actuals for the year after the latest vintage before CUTOFF, a later guide with every guided field (net sales, EPS and segment
operating profit ranges, cash-from-operations words, a note), and a later vintage whose every quoted text and figure is planted, the
planted print restating every year of the history and the guide with an EPS label (LMT 2010-2013), the later vintage with planted
cloud and climate words for the theme reading (LMT 2014-2017), and the guide with a planted base and the vintage with planted oil
words (LMT 2018-2021), and the vintage with planted severe-weather and artificial-intelligence words (LMT 2022-2026); MU: a
print whose net sales, margins, opex and inventory gaps, quarter EPS, cash, debt, notes and raw figures are absurd, with absurd
full-year actuals for the year after the latest vintage before CUTOFF, a later Q4 print whose full-year actuals exclude its own
year, and a later vintage excluding a year with planted texts, figures, exchange and window start (the guide, dividend and listing
every fact sheet with those lists gets, too); JPM: a print whose net revenue, credit cost, expense and nonperforming-asset gaps,
pre-tax margin, quarter EPS, Tier 1 ratio, notes and raw figures are absurd, with absurd full-year actuals for the year after the
latest vintage before CUTOFF, a later Q4 print excluding its own year, a later 10-Q restatement of the last print before CUTOFF and a
later vintage of the other kind excluding a year with planted texts, figures and window start (the guide, dividend, listing and company
name every fact sheet with those lists gets, too), and from JPM 2014-2017 planted actuals that restate every year's EPS and revenue
('restates', 'restates_revenue'), and from JPM 2018-2021 a later vintage with planted CRYPTO words ('crypto_quote'); V: a print whose
revenues, net-to-gross share, margins, opex and receivables gaps, quarter EPS, cash, debt, notes, raw figures and fiscal-year guide
(range and words) are absurd, with absurd full-year actuals for the year after the latest vintage before CUTOFF, a later Q4 print whose
full-year actuals exclude its own year, and a later vintage excluding a year and readmitting the distorted first year, with planted
texts, figures, listing, exchange and window start (the guide, dividend, listing, split and company name every fact sheet with those
lists gets, too), and from V 2014-2017 planted operating one-offs for the opex signal and a planted guide's currency effect, nominal
range and aside, and from V 2018-2021 a planted withdrawal of every guided year and a later vintage with planted CRYPTO words
('crypto_quote', 'crypto_own_quote'), and from V 2022-2026 planted pointers to an outlook posted on the website ('outlook_elsewhere');
SPGI: a print whose segment revenues, margins, quarter EPS, notes and raw figures are absurd, with absurd full-year actuals for the year
after the latest vintage before CUTOFF, a later guide for every guided year with every field (an EPS range, an EPS growth range on a
planted base, a consolidated revenue range, segment words, words and a note), and a later vintage with planted texts, figures, groups,
cash, dividend and share counts (the guide, dividend, split and company name every fact sheet with those lists gets, too), and from SPGI
2010-2013 the planted print restating every year of the history with a planted third segment and Financial Services parts, revenue
words on every planted guide, a planted risk line on the later vintage and a later listing under a planted symbol, and from SPGI
2014-2017 an amortization-excluding range on every planted guide and planted revenue-catalyst words on the later vintage, and from
SPGI 2018-2021 an operating margin guide on a planted base on every planted guide, and from SPGI 2022-2026 a margin expansion in bp on every
planted guide, a later step-only margin guide on a planted base and a later withdrawal of every guided year; CB: a print whose revenues,
premiums, combined ratio, investment income, book value, margins, quarter EPS, notes and raw figures are absurd, with absurd full-year
actuals for the year after the latest vintage (or Q4 print) before CUTOFF and a later restatement of every year it reports (CB
2010-2013, `restates`; from CB 2022-2026 also on the print itself, the print-level `restates` of LMT), a later Q4 print whose full-year actuals exclude its own year, a later guide for every guided year with every
field (a GAAP EPS range, an operating range, P&C and consolidated premium ranges, words and a note), and a later vintage excluding a year with planted texts, figures, groups, window start and kind (the dividend, listing and
company name every fact sheet with those lists gets, too); LLY: a print whose sales, growth ex-FX, U.S. and outside-U.S. growth,
margins, quarter EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage (or Q4
print) before CUTOFF, a later Q4 print whose full-year actuals exclude its own year, U.S. and outside-U.S. growth that a 10-Q after
CUTOFF first states on the last print before it (`geo_later`, the PEP servings_later rule), a later guide for every guided year with a
reported EPS range, an adjusted range and its reason, words, a dollar revenue range and a note, and a still later loss range (the
loss-guide rule), a later restatement of every year's revenue on the planted full-year actuals (LLY 2010-2013), and a later vintage
excluding a year (the dividend and company name every fact sheet gets, too); UNH: a print whose revenues, premiums, fees, medical care
ratio, operating cost ratio, operating margin, quarter EPS, notes and raw figures are absurd, with absurd full-year actuals for the year
after the latest vintage (or Q4 print) before CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later 10-Q
restatement of the last print before CUTOFF (`restated`), a later guide for every guided year with every field (an EPS range and note, a
GAAP range, a dollar revenue range, a stated margin range, then a margin derived from guided earnings from operations and a still later
loss range, then, UNH 2010-2013, a margin derived from a guided range of earnings from operations, then, UNH 2022-2026, a withdrawal of
every guided year and a one-sided EPS bound with a stated margin), a later annual dividend rate, and a
later vintage excluding a year with planted texts, figures, groups, window start and kind, and from UNH 2014-2017 planted cloud words
(from UNH 2018-2021 also a planted note on their absence, from UNH 2022-2026 planted generative AI words) (the dividend and company
name every fact sheet gets, too); CRM: a print whose revenues, subscription and support and deferred revenue, margins, opex gap, quarter
EPS, notes and raw figures are absurd (from CRM 2010-2012 also its convertible notes), with absurd full-year actuals for the year after
the latest vintage before CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later guide for every quarter and
fiscal year guided before CUTOFF (a next-quarter dollar range, an EPS range with and without an acquisition, a revenue range, from CRM
2010-2012 a revenue growth range, notes), a still later loss range for every guided year,
and a later vintage excluding a year with planted texts, figures, groups, window start and kind, and from CRM 2013-2017 a reduced-data
flag dated after CUTOFF, and from CRM 2022-2026 a planted GAAP operating margin in every later guide, a full-data date after CUTOFF,
planted AI words on the later vintage and a later GENAI event (the dividend, split and company name every fact sheet gets, too); SCHW: a print whose net revenues,
client assets, trades, net new assets, margins, expense gap, quarter EPS, notes and raw figures are absurd, with absurd full-year
actuals for the year after the latest vintage (or Q4 print) before CUTOFF, a later Q4 print whose full-year actuals exclude its own
year, and a later vintage excluding a year with planted texts, figures, client assets, exchange, kind and window start, and from SCHW
2010-2013 a later restatement of the last print before CUTOFF and planted outlook words, and from SCHW 2018-2021 planted daily average
trades (DATs) on the print and an acquisition note on the vintage, and from SCHW 2022-2026 a planted cloud reading, AI words and crypto
words on the vintage (the guide, dividend, listing and company name
every fact sheet with those lists gets, too); GOOG: a print whose revenues, margins, opex and receivables gaps, quarter EPS, cash,
notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage before CUTOFF, a later Q4 print
whose full-year actuals exclude its own year, a later 10-Q restatement of the last print before CUTOFF with absurd figures, and a later
vintage excluding a year with planted texts, figures, outlook words, exchange and window start, every per-share figure on a planted
share basis before every split (GOOG 2014-2017) (the guide, dividend, listing and company name every fact sheet with those lists gets,
too), and from MU 2014-2017 a planted call sentence on the print and a later guide for every
quarter guided before CUTOFF, in numbers and in words, and from MU 2022-2026 the later vintage of the other kind; every
fact sheet with a 'splits' list, SHW's from 2021-2023: a later split on the price data's next split date; LYB: a print whose
segment operating income, revenue, margins, EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the
latest vintage before CUTOFF and a restatement of every year of the history, a later vintage with planted texts, figures, kind and an
excluded year, and a later share repurchase program (from LYB 2022-2026 also a later vintage with the refining business discontinued
and a later Q4 print with n/r margins whose loss year is excluded); OKE: a print whose net margin, Distribution operating income,
revenue, margins, EPS, notes and raw figures are absurd, a later vintage with planted texts, figures, window start and an excluded
year, and a later EPS guide for every year guided before CUTOFF and for the cutoff's year and the next (from OKE 2014-2017 also a point
guide, a pro forma guide, the vintage's theme words, a computed net margin and a later distribution; from OKE 2018-2021 also a
per-share point guide, a net income range with a note, the climate-demand words, the reserves holder and the absent theme words;
from OKE 2022-2026 also the climate risk factor heading, the cloud vendor words and the AI words); HON: a print whose segment sales,
segment and pre-tax margins, EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage
(or Q4 print) before CUTOFF, a later vintage with planted texts, figures, kind, window start and an excluded year, and a later EPS range,
point and sales guide for every year guided before CUTOFF and for the cutoff's year and the next (from HON 2010-2013 also a later
segment margin guide and a later Q4 print restating every year of the history; from HON 2014-2017 also the vintage's climate and
cloud words and a later distribution; from HON 2018-2021 also the vintage's cloud text and online words, a named later
distribution and a later suspension of every guided year's guide; from HON 2022-2026 also the vintage's AI, electric-vehicle and
online words, a later stated margin step and a later split);
WM: a print whose yield, volume,
revenue, margins, EPS, notes and raw figures are absurd, a later vintage with planted texts, figures, window start and an excluded
year, a later EPS guide and a later margin guide for every year guided before CUTOFF and for the cutoff's year and the next, and a
later Q4 print with absurd full-year actuals for the year after the latest vintage before CUTOFF; from WM 2010-2013 also a quarter
guide's note and the collection and disposal yield's amount; from WM 2014-2017 also a guide-words note, a yield base less divestitures,
a later point EPS guide and the vintage's theme words; from WM 2018-2021 also a later revenue growth guide for every such year and the
vintage's later theme words (the sale of the oil and gas interests, cloud, e-commerce and electric vehicle words, the acquisition note);
from WM 2022-2026 also a later dollar revenue guide on the base the history holds and the vintage's oil and gas customer and AI words;
NFLX: a print whose revenues, subscribers, churn, subscriber acquisition cost, margins, quarter EPS, cash, notes and raw figures are
absurd, with absurd full-year actuals for the year after the latest vintage (or Q4 print) before CUTOFF, a later guide for every
quarter and fiscal year guided before CUTOFF (a next-quarter dollar range, an EPS range, a revenue range, notes) and a still later
loss range for every guided year, a later vintage with planted texts, figures, groups, window start, kind and an excluded year, and a
later debt note; from NFLX 2010-2013 also a later margin target, segment-only quarter guide, guidance-policy sentence and cloud
words, and a later restatement of every earlier print; from NFLX 2014-2017 also the vintage's e-commerce and streaming words (the
point revenue forecasts and the FY2017 margin target are planted as the level guides and margin targets above); from NFLX 2018-2021
also a later repurchase fact, a planted margin target range and the vintage's e-commerce competitor words; from NFLX 2022-2026 also the
vintage's streaming, AI and GLP-1 readings and its membership n/r text (a later split cannot be planted: the builder requires every
split to match the price data);
MMM: a print whose local-currency
sales, price, sales, operating margin, EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the latest
vintage before CUTOFF, a later vintage with planted texts, figures, groups, window start and per-year publication dates, a later guide
with every guided field (an EPS range, a bound, a local-currency sales range, a margin range, volume and currency guides and words) and
a later bound-only guide for every guided year, then (MMM 2010-2013) a later sales range in dollars with a margin bound, EPS words and
a quarter's sales note for every guided year, a planted margin basis on the full-year actuals, a planted cloud reading on the vintage and
a later dividend declared in its own 8-K, then (MMM 2014-2017) a planted reading of the later themes on the vintage and a later EPS point
and local-currency point for every guided year, then (MMM 2018-2021) planted EV and CRYPTO readings, a planted restatement of the year
before on the full-year actuals, and a later withdrawal and next-quarter local-currency range for every guided year, then (MMM
2022-2026) planted GENAI and GLP1 readings and a planted excluded year on the vintage, a planted print basis, a later adjusted-basis EPS
note and sales bound for every guided year and a later distribution; TMO: a print whose revenues, organic growth, margins, EPS,
notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage before CUTOFF, a later vintage
with planted texts, figures, groups, window start and an excluded year, a later guide with every field TMO's guides carry for every guided
year and the cutoff's year, and a later dividend (from TMO 2010-2013 in TMO's own encoding, with planted sales and cloud readings
on the vintage and its full-year actuals; from TMO 2014-2017 also a planted reading of the later themes on the vintage and a later dollar
range with no stated growth for every guided year; from TMO 2018-2021 also planted EV and CRYPTO readings and kind on the vintage, and a
later withdrawal and next-quarter organic growth range for every quarter of every guided year; from TMO 2022-2026 also planted GENAI
and GLP1 readings on the vintage and a planted Core organic growth figure on every later guide); AXP: a print
whose revenues, billed business, provisions, expenses, margins, EPS, notes, outlook words and raw figures are absurd, with absurd full-year
actuals for the year after the latest vintage (or Q4 print) before CUTOFF that restate every earlier year, a later vintage with planted
texts, figures, groups, exchange, kind, window start and an excluded year, a later EPS range, EPS growth range and withdrawal for every
guided year (from 2014-2017 also a later range given beside a GAAP one, 'basis'), planted 10-K words for every live theme on the later
vintage ('theme_words'; from 2022-2026 GENAI and GLP1 too, with planted statement years), a later dividend and a later distribution; a CLOUD event
from a later 10-K, as for every live theme); META: a print whose revenue, margins, opex gap, monthly active users, quarter EPS, cash,
notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage (or Q4 print) before CUTOFF, a
later Q4 print whose full-year actuals exclude its own year, and a later vintage of the other kind excluding a year with planted texts,
figures, groups, outlook words, exchange, symbol and window start (the guide, dividend, listing, split and company name every fact
sheet with those lists gets, too); WFC: the JPM plants (a print whose revenue, credit cost, expense and nonperforming-asset
gaps, pre-tax margin, EPS, capital ratio and label, notes and raw figures are absurd, with absurd full-year actuals for the year after the latest
vintage or Q4 print before CUTOFF, a later Q4 print whose full-year actuals exclude its own year and restate every year, a later
restatement of the last print before CUTOFF (with absurd full-year actuals where that print is a Q4), a later outlook read as no guide, and
a later vintage excluding a year with planted texts, a planted 'why' and theme words (from WFC 2018-2021 the EV, CLOUD and digital currencies words too, from WFC 2022-2026 the GENAI and GLP1 words), figures, kind and window start), then (META 2014-2017) a later repurchase program, no mobile user counts and a planted why, then (META 2018-2021) a later next-quarter
revenue guide, outlook commentary, theme reading and company name, then (META 2022-2026) a later dividend rate, listing
symbol and print without monthly active users, all dated after CUTOFF and filled with absurd values, and multiplies every price of the ticker and
the S&P 500 from CUTOFF on by 10; AMGN: the LLY plants (a print whose total revenues, product sales, growth ex-FX, U.S. and
international growth, margins, quarter EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the
latest vintage or Q4 print before CUTOFF that restate every year's revenue, a later Q4 print whose full-year actuals exclude its own
year, a later guide for every guided year with a GAAP and an adjusted EPS range, a dollar revenue range and a note, then a later
withdrawal of its revenue range and a still later loss range, and a later vintage excluding a year with a planted window start;
from AMGN 2010-2013 also a restated prior-year EPS for every year on the planted print, a later Q4 print stating no growth ex-FX,
a later dividend rate and the later vintage's own; from AMGN 2014-2017 a still later guide with a planted adjusted-EPS label, a
words-only guide and a planted recast note and free cash flow on the later vintage; from AMGN 2018-2021 a planted note on what the
non-GAAP figure removes and planted cloud words on the later vintage; from AMGN 2022-2026 planted words for every theme the later
vintage reads); JNJ: the AMGN plants (a print whose sales, operational growth, U.S. and international growth, margins,
quarter EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage or Q4 print before
CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later guide for every guided year with an adjusted EPS
range, a planted quote and note, then a still later GAAP and loss range, a later dividend rate, a later vintage excluding a year with
a planted window start and planted texts, and every fiscal year end whose source is published on or after CUTOFF moved two weeks
earlier, the ADBE plant; from JNJ 2018-2021 a later revision of every earlier print; from JNJ 2022-2026 a later history
restatement of every year with absurd figures and a later sales guide stating the operational growth alone); AZN: the JNJ plants without its fiscal calendar and restatements (a
later print and Q4 print with absurd figures, a later target and sales guide for every guided year, then a still later sales guide in
words, a later year's dividends, a later vintage excluding a year with a planted window start and texts); AMD: the MU plants (a print whose net revenue, margins, opex and inventory gaps, quarter EPS, cash, debt, notes and
raw figures are absurd, with absurd full-year actuals for the year after the latest vintage or Q4 print before CUTOFF, a later Q4
print whose full-year actuals exclude its own year, a later guide for every quarter guided before CUTOFF, as a stated level and in
words, planted words for every guided quarter, and a later vintage excluding a year with planted texts, figures, kind and window
start; from AMD 2010-2013 also planted cloud words on the later vintage; from AMD 2014-2017 planted readings for the themes live
from 2015 on the later vintage; from AMD 2018-2021 a planted restatement of the year before on the planted full year, a later
fiscal-year revenue guide for every year guided before CUTOFF and the cutoff's year and the next, and planted EV and CRYPTO readings;
from AMD 2022-2026 planted GENAI and GLP1 readings); PG: a later vintage whose every text and figure the models quote is planted, a later
EPS range (with a diluted range beside it), organic sales range, net sales range, margin step, margin words, next-quarter organic range and
words for every fiscal year and quarter guided before CUTOFF and the cutoff's and the next, a later restatement of every year, and a later
Q4 print with absurd fiscal-year actuals for the year after the latest vintage (PG 2008-2009), and a later vintage's planted readings of
every registry theme, a diluted-only EPS growth range, organic sales words and EPS words with diluted words beside them (PG 2014-2017), and
the later vintage's planted EV and CRYPTO readings (PG 2018-2021), and its planted GENAI and GLP1 readings and a diluted-only growth
range with a planted reading (PG 2022-2026); MNST: the NFLX plants (a print whose net and gross sales, promotional allowances,
margins, operating expense gap, quarter EPS, cash, investments, notes and raw figures are absurd, with absurd full-year actuals for the
year after the latest vintage or Q4 print before CUTOFF, a later vintage of the other kind with every text and figure the models quote
planted, a later repurchase fact and a later no-guide fact; the generic guide and dividend, which its builder refuses from their
dates; from MNST 2010-2013 the planted vintage's CLOUD reading, a later company name and a later listing with a symbol; from MNST
2014-2017 the planted vintage's readings of every live theme, a later successor issuer and a later 10-Q source on the planted print;
from MNST 2018-2021 the planted vintage's EV and CRYPTO readings and absurd later gross sales on the planted print, public from the planted
date; from MNST 2022-2026 the planted vintage's GENAI and GLP1 readings and the planted print's absurd restatement of the year before its
full-year actuals); MA: the V plants (a print with absurd revenue, gross revenues, special items, margins, gaps, EPS and notes and
absurd full-year actuals for the year after the latest vintage before CUTOFF, planted outlook words for the cutoff's year and the next,
a later Q4 print with absurd actuals for the year after, a later vintage with every text and figure the models quote planted, a planted
listing, window start and kind, an excluded year and the excluded early years readmitted; the generic guide, dividend and listing;
from MA 2014-2017 a planted restatement of every year's net revenue, a planted pointer to slides on the website, a later 10-K's planted
gross revenue on the latest real print, a later name and the later vintage's planted theme words; from MA 2018-2021 a later
next-quarter guide, as a range and as words, for every quarter guided before CUTOFF, and the later vintage's planted EV and CRYPTO words
with a planted own crypto offering); PCG: the EIX plants (a print with absurd revenue, Utility and electric figures, margins, EPS and
notes, a later vintage whose texts, figures, EPS bases, window start and excluded years are planted, a later EPS guide from operations
and a later GAAP display guide for every year guided before CUTOFF and for the cutoff's year and the next; the generic dividend and
listing, and prices from the cutoff multiplied by 10; from PCG 2014-2017 the later vintage's planted theme readings and listing
sentence, later no-guidance words for every year guided before CUTOFF and the next, and a later print with no dividend row; from PCG
2018-2021 the later vintage's EV and CRYPTO readings, a later GAAP range and a later non-GAAP core range for every year guided before
CUTOFF and the next, and a later print whose EPS is GAAP; from PCG 2022-2026 the later vintage's GENAI and GLP1 readings and later
core-only guide words for every year guided before CUTOFF and the next); SRE: the PCG plants (a print with absurd revenue, utilities'
earnings and revenue figures, margins, EPS, notes and raw figures, a later vintage whose texts, figures, window start and excluded years
are planted, a later EPS guide for every year guided before CUTOFF and for the cutoff's year and the next, later guide words and a later
segment range for those years; the generic dividend and listing, and prices from the cutoff multiplied by 10); EXC: a print with absurd revenue, operating income, nuclear
supply, retail deliveries, EPS and notes, with absurd full-year actuals for the year after the latest vintage; a later vintage whose
texts, figures, window start and first excluded year are planted; a later GAAP range with a planted adjusted companion and a later
adjusted-only range for every year guided before CUTOFF and for the cutoff's year and the next; the generic dividend and listing (with
a planted symbol), a later split and prices from the cutoff multiplied by 10; from EXC 2010-2013 also the later vintage's reading of
the live themes' words; from EXC 2018-2021 also its EV and CRYPTO readings, a later pending deal's note and a later print whose
ComEd deliveries are not reported; from EXC 2022-2026 also its GENAI and GLP1 readings, a later distribution, a later guide-basis
text, later adjusted_oneoff ranges and a print with its nuclear supply n/r and its EPS on the adjusted basis; ISRG: a print whose
revenue, instruments and accessories, systems, margins, EPS, notes and raw figures are absurd, with absurd full-year actuals for the year
after the latest vintage before CUTOFF, a later vintage whose texts, figures, groups, window start and first excluded year are planted, a
later fiscal-year revenue guide and next-quarter revenue estimate for every year guided before CUTOFF and for the cutoff's year and the
next, a later repurchase program, and the generic dividend, listing, company name and split (in memory; ISRG 2008-2009); from
ISRG 2010-2013 also the later vintage's cloud reading and capex label; from ISRG 2014-2017 also the later vintage's theme reading, a
restatement of the latest year on the planted print, and a later procedure growth estimate for every guided year and the cutoff's
year and the next; from ISRG 2018-2021 also the later vintage's EV and CRYPTO reading and a later withdrawal of every such year's
estimate; from ISRG 2022-2026 also the later vintage's GENAI and GLP1 readings and GLP1 acknowledgement, the planted procedure estimates'
cost outlooks and words, and a later deal; ABT: a print whose net sales, U.S. and international growth, growth ex-exchange,
margins, EPS, notes and raw figures are absurd, with absurd full-year actuals for the year after the latest vintage (or Q4 print)
before CUTOFF, a later Q4 print whose year is excluded, a later vintage whose texts, figures, groups, window start, excluded and first
excluded years are planted, a later GAAP and specified-items range, words and a still later loss range for every year guided before
CUTOFF and for the cutoff's year and the next, a later distribution, and the generic dividend, company name and split (in memory; ABT
2008-2009); from ABT 2010-2013 also the planted print's 2013 cost lines and the later distribution's business line after it;
GILD: a print whose revenue, U.S. and international antiviral growth, growth ex-exchange, margins, EPS, notes and raw figures are
absurd, with absurd full-year actuals for the year after the latest vintage (or Q4 print) before CUTOFF, a later vintage whose texts,
figures, groups, publication dates, window start and first excluded year are planted, a later guide for the cutoff's year and its
neighbours, and the generic dividend, company name and split (in memory; GILD 2008-2009; from 2010-2013 the guide in its own encoding and a
restated year on the planted Q4 actuals; from 2014-2017 the planted guide leaves a product out, and the later vintage has its own closing words;
from 2018-2021 the planted full year is excluded, the later vintage excludes a year, and the planted guide holds a GAAP EPS range);
BSX: a print whose net sales, U.S. and international sales, margins, EPS, notes, raw
figures and next-quarter guide (with a stated constant-currency range) are absurd, absurd full-year actuals on it, a later Q4
print whose full-year actuals exclude its own year, a later restatement of every print public before CUTOFF, a later vintage
whose every text and figure the models quote is planted (an excluded year and a window start), a later fiscal-year GAAP EPS guide
and net sales range for every guided year and the cutoff's year, and the generic dividend, company name and listing (in memory;
BSX 2008-2009); from BSX 2014-2017 also a later print with stated U.S. and international growth only and a stated operational basis, a
later Q4 print whose year is distorted, and the later vintage's theme readings; from BSX 2018-2021 also a later print with no guide and
one with a guide stated as reported growth, later estimates and withdrawals of the quarters, a later withdrawal and growth guide of every
guided year, and the later vintage's EV and CRYPTO readings; PPG: the JNJ plants without its fiscal calendar and guides (a print whose
sales, coatings and chemicals growth, margins, EPS, notes and raw figures are absurd, with absurd full-year actuals restating every
earlier year; a later Q4 print whose year is excluded; a later currency effect for every quarter and a later EPS range for the quarter
after every print public before CUTOFF; a later history restatement of every year; a later dividend; a later vintage whose texts,
figures, groups, window start, excluded year and theme readings are planted; PPG 2008-2009; from 2010-2013 also later words on
every quarter's currency effect, and the planted print and vintage without the commodity chemicals business; from 2014-2017 also a
later split's ratio, a later vintage's years dated before the split, and a print without a Glass segment; from 2018-2021 also a later
guide with every field (from 2022-2026 organic sales in words too) and then a withdrawal for every year, a later revision of every
print, a later notice and an amended vintage). Run
it on a clean working tree (commit first). Exit code 0 means no model before CUTOFF changed.

Controls (does altering one real input change exactly the dates after its release?) are case by case;
see retro/README.md, "Adding dates".
"""
import copy
import datetime as dt
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
cutoff = sys.argv[1]
TICKER = sys.argv[2].upper() if len(sys.argv) > 2 else "ACN"
FACTS = os.path.join(ROOT, "retro", "facts", f"{TICKER}.json")
CACHE = [os.path.join(ROOT, "retro", ".cache", n) for n in (f"{TICKER}.json", "_GSPC.json")]
OUTDIR = {"ACN": "archive/retrospective/ACN", "UNP": "staging/retrospective/UNP", "LOW": "staging/retrospective/LOW",
          "AAPL": "staging/retrospective/AAPL", "NKE": "staging/retrospective/NKE", "AVGO": "staging/retrospective/AVGO",
          "PEP": "staging/retrospective/PEP", "MSFT": "staging/retrospective/MSFT", "XOM": "staging/retrospective/XOM",
          "SHW": "staging/retrospective/SHW", "WMT": "staging/retrospective/WMT", "RCL": "staging/retrospective/RCL",
          "MAR": "staging/retrospective/MAR", "BKR": "staging/retrospective/BKR",
          "PFE": "staging/retrospective/PFE", "CMCSA": "staging/retrospective/CMCSA", "CAT": "staging/retrospective/CAT",
          "BMY": "staging/retrospective/BMY", "NVDA": "staging/retrospective/NVDA", "F": "staging/retrospective/F",
          "SO": "staging/retrospective/SO", "CTVA": "staging/retrospective/CTVA",
          "KMI": "staging/retrospective/KMI", "LMT": "staging/retrospective/LMT", "MU": "staging/retrospective/MU",
          "INTC": "staging/retrospective/INTC",
          "GOOG": "staging/retrospective/GOOG", "JPM": "staging/retrospective/JPM", "V": "staging/retrospective/V",
          "SPGI": "staging/retrospective/SPGI", "CB": "staging/retrospective/CB",
          "LLY": "staging/retrospective/LLY", "UNH": "staging/retrospective/UNH", "CRM": "staging/retrospective/CRM",
          "SCHW": "staging/retrospective/SCHW",
          "NEE": "staging/retrospective/NEE", "NEM": "staging/retrospective/NEM",
          "FCX": "staging/retrospective/FCX",
          "DVN": "staging/retrospective/DVN",
          "COP": "staging/retrospective/COP",
          "LYB": "staging/retrospective/LYB",
          "CHTR": "staging/retrospective/CHTR", "FANG": "staging/retrospective/FANG",
          "TRGP": "staging/retrospective/TRGP", "OKE": "staging/retrospective/OKE", "UPS": "staging/retrospective/UPS",
          "HON": "staging/retrospective/HON",
          "WM": "staging/retrospective/WM",
          "MMM": "staging/retrospective/MMM",
          "ECL": "staging/retrospective/ECL",
          "LIN": "staging/retrospective/LIN",
          "TMO": "staging/retrospective/TMO",
          "SYK": "staging/retrospective/SYK",
          "PYPL": "staging/retrospective/PYPL",
          "NFLX": "staging/retrospective/NFLX",
          "META": "staging/retrospective/META",
          "AXP": "staging/retrospective/AXP",
          "WFC": "staging/retrospective/WFC",
          "MRNA": "staging/retrospective/MRNA",
          "VRTX": "staging/retrospective/VRTX",
          "VST": "staging/retrospective/VST",
          "AMGN": "staging/retrospective/AMGN",
          "JNJ": "staging/retrospective/JNJ",
          "PPG": "staging/retrospective/PPG",
          "AZN": "staging/retrospective/AZN",
          "ABT": "staging/retrospective/ABT",
          "MRK": "staging/retrospective/MRK",
          "GILD": "staging/retrospective/GILD",
          "ELV": "staging/retrospective/ELV",
          "AMD": "staging/retrospective/AMD",
          "WMB": "staging/retrospective/WMB",
          "IBM": "staging/retrospective/IBM",
          "ADBE": "staging/retrospective/ADBE",
          "PM": "staging/retrospective/PM",
          "DOW": "staging/retrospective/DOW", "ABBV": "staging/retrospective/ABBV",
          "PSX": "staging/retrospective/PSX",
          "PG": "staging/retrospective/PG",
          "MNST": "staging/retrospective/MNST",
          "SBUX": "staging/retrospective/SBUX",
          "BMW": "staging/retrospective/BMW",
          "AWK": "staging/retrospective/AWK",
          "KKR": "staging/retrospective/KKR",
          "ETR": "staging/retrospective/ETR",
          "EIX": "staging/retrospective/EIX",
          "PCG": "staging/retrospective/PCG",
          "SRE": "staging/retrospective/SRE",
          "VMC": "staging/retrospective/VMC",
          "PGR": "staging/retrospective/PGR",
          "MA": "staging/retrospective/MA",
          "C": "staging/retrospective/C",
          "FISV": "staging/retrospective/FISV",
          "CEG": "staging/retrospective/CEG",
          "AEP": "staging/retrospective/AEP",
          "D": "staging/retrospective/D",
          "WEC": "staging/retrospective/WEC",
          "XEL": "staging/retrospective/XEL",
          "DTE": "staging/retrospective/DTE",
          "DUK": "staging/retrospective/DUK",
          "PEG": "staging/retrospective/PEG",
          "EXC": "staging/retrospective/EXC",
          "ISRG": "staging/retrospective/ISRG",
          "BSX": "staging/retrospective/BSX",
          "IBE": "staging/retrospective/IBE",
          "NOV": "staging/retrospective/NOV",
          "SNW": "staging/retrospective/SNW",
          "BAS": "staging/retrospective/BAS",
          "SGO": "staging/retrospective/SGO",
          "SLB": "staging/retrospective/SLB",
          "CVX": "staging/retrospective/CVX",
          "COST": "staging/retrospective/COST",
          "KO": "staging/retrospective/KO",
          "KMB": "staging/retrospective/KMB",
          "CL": "staging/retrospective/CL",
          "KHC": "staging/retrospective/KHC",
          "TGT": "staging/retrospective/TGT",
          "MO": "staging/retrospective/MO",
          "MDLZ": "staging/retrospective/MDLZ",
          "OR": "staging/retrospective/OR",
          "HAL": "staging/retrospective/HAL",
          "OXY": "staging/retrospective/OXY",
          "VLO": "staging/retrospective/VLO",
          "MPC": "staging/retrospective/MPC",
          "ENI": "staging/retrospective/ENI",
          "SHEL": "staging/retrospective/SHEL",
          "NOT": "staging/retrospective/NOT",
          "RHO": "staging/retrospective/RHO",
          "TSLA": "staging/retrospective/TSLA",
          "HD": "staging/retrospective/HD",
          "MCD": "staging/retrospective/MCD",
          "ABNB": "staging/retrospective/ABNB",
          "AMZN": "staging/retrospective/AMZN",
          "HLT": "staging/retrospective/HLT",
          "BKNG": "staging/retrospective/BKNG",
          "CMG": "staging/retrospective/CMG",
          "DE": "staging/retrospective/DE",
          "UBER": "staging/retrospective/UBER",
          "DSV": "staging/retrospective/DSV",
          "FER": "staging/retrospective/FER",
          "EMR": "staging/retrospective/EMR",
          "TDG": "staging/retrospective/TDG",
          "PH": "staging/retrospective/PH",
          "TT": "staging/retrospective/TT",
          "GEV": "staging/retrospective/GEV",
          "BA": "staging/retrospective/BA",
          "ETN": "staging/retrospective/ETN",
          "RTX": "staging/retrospective/RTX",
          "SIE": "staging/retrospective/SIE",
          "SU": "staging/retrospective/SU",
          "AIR": "staging/retrospective/AIR",
          "RHM": "staging/retrospective/RHM",
          "ORLY": "staging/retrospective/ORLY",
          "ADS": "staging/retrospective/ADS",
          "MBG": "staging/retrospective/MBG",
          "LRCX": "staging/retrospective/LRCX",
          "ORCL": "staging/retrospective/ORCL",
          "PANW": "staging/retrospective/PANW",
          "SAP": "staging/retrospective/SAP",
          "CSCO": "staging/retrospective/CSCO",
          "NOW": "staging/retrospective/NOW",
          "INTU": "staging/retrospective/INTU",
          "QCOM": "staging/retrospective/QCOM",
          "TXN": "staging/retrospective/TXN",
          "PLTR": "staging/retrospective/PLTR",
          "MRVL": "staging/retrospective/MRVL",
          "ASML": "staging/retrospective/ASML",
          "DHR": "staging/retrospective/DHR"}[TICKER]
ARCHIVE = os.path.join(ROOT, OUTDIR)
BUILDER = os.path.join(ROOT, "retro", f"build_{TICKER.lower()}.py")
# absurd values for every field the builder reads from a print
PLANT = {"ACN": dict(quarter="Q9 FY99", revenue_lc=-60, margin_bp=-999, fy_eps_guide=[0.1, 0.2], fy_rev_guide_lc=[-40, -30],
                     fy_fx=-50.0, fy_margin_guide=[1, 2], tax_rate=0.9, groups=[["PLANTED", 1, -99]],
                     cash_return_text="PLANTED", dividend_annual=9.99, dividend_note="PLANTED"),
         "UNP": dict(quarter="Q1 2099", fy=2099, commodity_pct=-60, carloads_pct=-60, arc_pct=-60, gtm_per_employee_pct=-60,
                     op_ratio=199.0, op_ratio_pt=99.0, groups=[["PLANTED", 1, -99]], cash_return_text="PLANTED",
                     outlook_short="PLANTED", diluted_shares_m=1.0, cash_b=99.0),
         "LOW": dict(quarter="Q1 FY99", fy=2099, q=1, sales_b=0.01, sales_pct=-60.0, comps_pct=-60.0, gross_margin=1.0,
                     gross_margin_bp=-999, op_margin=-50.0, op_margin_bp=-999, inventory_pct=99.0, inventory_gap_pp=99.0,
                     eps_q=0.01, eps_q_prior=9.99, stores=1, sq_ft_pct=-60.0, cash_return_text="PLANTED",
                     outlook_short="PLANTED", next_print="PLANTED", diluted_shares_m=1.0, cash_b=99.0),
         "AAPL": dict(quarter="Q1 FY99", fy=2099, q=1, sales_b=0.01, sales_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999,
                      op_margin=-50.0, op_margin_bp=-999, mac_units_k=1, mac_units_pct=-60.0, non_mac_pct=-60.0, ipod_units_k=1,
                      ipod_units_pct=-60.0, iphone_units_k=1, eps_q=0.01, eps_q_prior=9.99, deferred_iphone_b=99.0,
                      non_gaap_note="PLANTED", cash_return_text="PLANTED", outlook_short="PLANTED", next_print="PLANTED",
                      diluted_shares_m=1.0, cash_b=99.0, mac_sales_pct=-60.0, iphone_sales_pct=-60.0),
         "NKE": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0,
                     lc_note="PLANTED", futures_pct=-60.0, futures_fx_pp=-99.0, futures_b=0.01, futures_note="PLANTED",
                     futures_fx_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0,
                     pretax_margin_bp=-999.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01,
                     eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, next_print="PLANTED",
                     cash_return_text="PLANTED"),
         "AVGO": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, seq_pct=-60.0,
                      sales_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                      opex_pct=99.0, opex_gap_pp=99.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0,
                      inventory_note="PLANTED", eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", shares_note="PLANTED",
                      diluted_shares_m=1.0, cash_b=99.0, ltd_b=99.0, next_print="PLANTED", cash_return_text="PLANTED",
                      raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, cogs_m=1, cogs_prior_m=1, rd_m=99, rd_prior_m=1,
                               sga_m=99, sga_prior_m=1, op_income_m=-99, op_income_prior_m=99, inventory_m=99, inventory_prior_m=1)),
         "PEP": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED",
                     servings_pct=-60.0, servings_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0,
                     op_margin_bp=-999.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, next_print="PLANTED", cash_return_text="PLANTED",
                     raw=dict(sales_m=1, sales_prior_m=99, cogs_m=1, cogs_prior_m=1, op_m=-99, op_prior_m=99, inventory_m=99,
                              inventory_prior_m=1)),
         "MSFT": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, unearned_b=0.01, unearned_pct=-60.0,
                      receivables_b=99.0, receivables_pct=99.0, receivables_gap_pp=99.0, gross_margin=1.0, gross_margin_bp=-999.0,
                      op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                      cash_b=99.0, next_print="PLANTED", cash_return_text="PLANTED", fx_note="PLANTED", sales_note="PLANTED",
                      unearned_note="PLANTED", receivables_note="PLANTED", lc_pct=-60.0, lc_note="PLANTED", guide_on_call="PLANTED",
                      receivables_caveat="PLANTED",
                      raw=dict(sales_m=1, sales_prior_m=99, cogs_m=1, cogs_prior_m=1, op_m=-99, op_prior_m=99, ar_m=99, ar_prior_m=1,
                               unearned_m=1, unearned_prior_m=99)),
         "F": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                   sales_pct=-60.0, margin=-50.0, margin_prior=50.0, margin_bp=-10000, ws_pct=-60.0, fc_pct=-60.0, eps_q=0.01,
                   eps_q_prior=9.99, eps_pct=-99.9, eps_gaap=-9.99, eps_gaap_prior=9.99, diluted_shares_m=1.0, cash_b=99.0,
                   ws_note="PLANTED", basis_note="PLANTED", q4_note="PLANTED",
                   raw=dict(rev_m=4, rev_prior_m=10, ws_k=4, ws_prior_k=10, fc_ebt_m=4, fc_ebt_prior_m=10)),
         "SO": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                    kwh_pct=-60.0, kwh_wa_pct=-60.0, seg_pct=-60.0, margin=-50.0, margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01,
                    eps_q_prior=9.99, eps_pct=-99.9, eps_basis="GAAP", eps_gaap=0.01, eps_gaap_prior=9.99, eps_ex=0.01, eps_ex_prior=9.99,
                    eps_note="PLANTED", margin_note="PLANTED", seg_note="PLANTED", call_words="PLANTED earnings guidance", shares_m=1.0,
                    next_print="PLANTED", sales_note="PLANTED", slides_words="PLANTED earnings guidance", kwh_note="PLANTED",
                    kwh_adj_pct=-60.0,
                    raw=dict(rev_m=4, rev_prior_m=10, opinc_m=-2, opinc_prior_m=5, seg_m=4, seg_prior_m=10, kwh_m=4, kwh_prior_m=10,
                             ni_m=1, ni_prior_m=99)),
         "CTVA": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seed_org_pct=-60.0, cp_org_pct=-60.0, price_pct=-60.0, vol_pct=-60.0, fx_pct=-60.0, org_pct=-60.0,
                      seed_pct=-60.0, cp_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, sales_note="PLANTED", segments_note="PLANTED",
                      margin_note="PLANTED", eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED", prev_seed_org=[-60.0, "PLANTED"],
                      raw=dict(rev_m=4, rev_prior_m=10, cogs_m=4, cogs_prior_m=1, pti_m=-2, pti_prior_m=5, seed_m=1, seed_prior_m=5,
                               cp_m=3, cp_prior_m=5, cash_m=99000, mkt_sec_m=0,
                               pvc_total={"price_pct": -60.0}, pvc_seed={"org_pct": -60.0}, pvc_cp={"org_pct": -60.0})),
         "CVX": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED before the open", sales_b=0.001, sales_pct=-99.0,
                     pretax_margin=-9900.0, pretax_margin_bp=-1000000.0, production_pct=-99.0, product_sales_pct=-99.0, refinery_pct=-99.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, cash_note="PLANTED",
                     next_print="PLANTED", cash_return_text="PLANTED", production_note="PLANTED", sales_note="PLANTED", capex_note="PLANTED",
                     raw=dict(rev_m=1, rev_prior_m=100, pretax_m=-99, pretax_prior_m=100, oe_kbd=1, oe_prior_kbd=100, pps_kbd=1,
                              pps_prior_kbd=100, ref_kbd=1, ref_prior_kbd=100)),
         "XOM": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, pretax_margin=-50.0,
                     pretax_margin_bp=-999.0, production_pct=-60.0, product_sales_pct=-60.0, chem_pct=-60.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, next_print="PLANTED", cash_return_text="PLANTED",
                     production_note="PLANTED", sales_note="PLANTED", capex_note="PLANTED", outlook_words="PLANTED",
                     pps_label="PLANTED", chem_label="PLANTED",
                     raw=dict(rev_m=1, rev_prior_m=99, pretax_m=-99, pretax_prior_m=99, oe_kbd=1, oe_prior_kbd=99, pps_kbd=1,
                              pps_prior_kbd=99, chem_kt=1, chem_prior_kt=99)),
         "SHW": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, comps_pct=-60.0,
                     consumer_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0, pretax_margin_bp=-999.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                     cash_return_text="PLANTED", comps_note="PLANTED", consumer_note="PLANTED", currency_pp=-50.0,
                     currency_note="PLANTED", acq_note="PLANTED",
                     renames={"Paint Stores Group": "PLANTED", "Consumer Group": "PLANTED", "Global Group": "PLANTED"},
                     raw=dict(ns_k=1, ns_prior_k=99, cogs_k=1, cogs_prior_k=1, pretax_k=-99, pretax_prior_k=99, diluted_shares=1)),
         "WMT": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, comps_pct=-60.0,
                     comps_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                     inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED",
                     diluted_shares_m=1.0, cash_b=99.0, next_print="PLANTED", cash_return_text="PLANTED", period_end="PLANTED",
                     segments=[["PLANTED", 0.01, -99.0]], op_margin_note="PLANTED", lc_pct=-60.0, currency_m=-99999,
                     currency_note="PLANTED",
                     renames={"Wal-Mart Stores": "PLANTED", "Walmart U.S.": "PLANTED", "Sam's Club": "PLANTED", "International": "PLANTED"},
                     raw=dict(ns_m=1, ns_prior_m=99, other_m=1, other_prior_m=1, cogs_m=1, cogs_prior_m=1, sga_m=1, sga_prior_m=1,
                              op_m=0, op_prior_m=98, inv_m=99, inv_prior_m=1, diluted_shares_m=1.0, op_oneoff_m=99, op_oneoff_prior_m=-99)),
         "RCL": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, ny=1.0, ny_prior=99.0, ny_pct=-60.0,
                     ny_cc_pct=-60.0, ny_stated_pct=-60.0, ny_note="PLANTED", ncc=999.0, ncc_prior=1.0, ncc_pct=99.0, ncc_stated_pct=99.0,
                     ncc_note="PLANTED", capacity_pct=-60.0, occupancy=1.0, occupancy_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, next_print="PLANTED",
                     cash_return_text="PLANTED", fuel_note="PLANTED", period_end="PLANTED",
                     raw=dict(rev_k=1, rev_prior_k=99, comm_k=0, comm_prior_k=0, onboard_k=0, onboard_prior_k=0, opex_k=99, opex_prior_k=1,
                              msa_k=1, msa_prior_k=1, opinc_k=-99, opinc_prior_k=99, apcd=1, apcd_prior=99, occ=1.0, occ_prior=99.0,
                              diluted_shares_k=1, cash_k=99)),
         "MAR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, fees_m=1, fees_prior_m=999,
                     fees_pct=-60.0, revpar_pct=-60.0, occupancy=1.0, occupancy_pts=-99.0, occupancy_bp=-9900.0, op_margin=-50.0,
                     op_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0,
                     next_print="PLANTED", cash_return_text="PLANTED", ww_revpar_note="PLANTED", basis_note="PLANTED", period_end="PLANTED",
                     raw=dict(base_m=1, base_prior_m=999, fran_m=0, fran_prior_m=0, inc_m=0, inc_prior_m=0, rev_total_m=1, rev_total_prior_m=99,
                              opinc_m=-99, opinc_prior_m=99, diluted_shares_m=1.0, cash_m=99)),
         "BKR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, na_pct=-60.0, intl_pct=-60.0,
                     gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, cash_note="PLANTED", capex_note="PLANTED", next_print="PLANTED",
                     cash_return_text="PLANTED", sales_note="PLANTED", na_note="PLANTED", intl_note="PLANTED", margin_note="PLANTED",
                     rig_note="PLANTED", outlook=["PLANTED"], period_end="PLANTED", basis_note="PLANTED",
                     pro_forma=dict(rev_m=1, rev_prior_m=99, na_m=1, na_prior_m=99, ind_m=0, ind_prior_m=0),
                     raw=dict(rev_m=1, rev_prior_m=99, cos_m=1, cos_prior_m=1, cosr_m=1, cosr_prior_m=1, rne_m=1, rne_prior_m=1,
                              oi_m=-99, oi_prior_m=99, na_m=1, na_prior_m=99, oilfield_m=1, oilfield_prior_m=99, ind_m=0, ind_prior_m=0,
                              ind_label="PLANTED")),
         "PFE": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, us_pct=-60.0, intl_pct=-60.0,
                     gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED", period_end="PLANTED",
                     release_time="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99, us_m=1, us_prior_m=99,
                              intl_m=1, intl_prior_m=99, diluted_shares_m=1)),
         "BMY": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED",
                     us_pct=-60.0, intl_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0, pretax_margin_bp=-999.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                     cash_return_text="PLANTED", note="PLANTED", period_end="PLANTED", release_time="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99, us_m=1, us_prior_m=99,
                              intl_m=1, intl_prior_m=99, diluted_shares_m=1)),
         "LLY": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED",
                     us_pct=-60.0, intl_pct=-60.0, us_b=None, intl_b=None, geo_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0,
                     pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                     next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED", period_end="PLANTED", release_time="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99, diluted_shares_m=1)),
         "ABT": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED before the open", period_end="PLANTED",
                     sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED", us_pct=-60.0, intl_pct=-60.0, geo_note="PLANTED",
                     gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99, diluted_shares_m=1.0,
                              us_m=1, us_stated_pct=-60.0, intl_m=1, intl_stated_pct=-60.0, total_stated_pct=-99.0, fx_points=-99.0,
                              lc_stated_pct=-60.0, cos_excl_amort_m=0.5, cos_excl_amort_prior_m=0.5, amort_m=0.5,
                              amort_prior_m=0.5),   # (ABT 2010-2013) the 2013 cost lines
                     cos_note="PLANTED"),
         "GILD": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED before the open", period_end="PLANTED",
                      sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_stated=True, lc_note="PLANTED", us_pct=-60.0, intl_pct=-60.0,
                      geo_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0, pretax_margin_bp=-999.0,
                      eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                      cash_return_text="PLANTED",
                      raw=dict(rev_m=2, rev_prior_m=198, product_m=1, product_prior_m=99, cos_m=1, cos_prior_m=1, pretax_m=-99,
                               pretax_prior_m=99, us_m=1, us_prior_m=99, intl_m=1, intl_prior_m=99, fx_m=-99.0, diluted_shares_m=1.0)),
         "MRK": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED before the open", period_end="PLANTED",
                     sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED", us_pct=-60.0, intl_pct=-60.0, geo_note="PLANTED",
                     gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED", cash_return_text="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99, diluted_shares_m=1.0,
                              us_m=1, us_stated_pct=-60.0, intl_m=1, intl_stated_pct=-60.0, total_stated_pct=-99.0, fx_points=-99.0,
                              lc_stated_pct=-60.0)),
         "AMGN": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED",
                      ps_pct=-60.0,   # (AMGN 2010-2013) total product sales growth as reported
                      us_pct=-60.0, intl_pct=-60.0, geo_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0,
                      pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                      next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED", period_end="PLANTED",
                      release_time="PLANTED before the open",
                      raw=dict(rev_m=2, rev_prior_m=198, ps_m=2, ps_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99,
                               us_m=1, us_prior_m=99, intl_m=1, intl_prior_m=99, diluted_shares_m=1)),
         "JNJ": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED",
                     us_pct=-60.0, intl_pct=-60.0, geo_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0,
                     pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                     next_print="PLANTED", cash_return_text="PLANTED", release_time="PLANTED during the session",
                     raw=dict(rev_m=2, rev_prior_m=198, ps_m=2, ps_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99,
                              us_m=1, us_prior_m=99, intl_m=1, intl_prior_m=99, diluted_shares_m=1)),
         "PPG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, coat_pct=-60.0, chem_pct=-60.0,
                     seg_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, pretax_margin=-50.0, pretax_margin_bp=-999.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                     release_time="PLANTED before the open",
                     raw=dict(rev_m=2, rev_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99, coat_m=1, coat_prior_m=99,
                              chem_m=1, chem_prior_m=99, glass_m=0, glass_prior_m=0, diluted_shares_m=1)),
         "AZN": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED",
                     us_pct=-60.0, intl_pct=-60.0, geo_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0,
                     pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                     next_print="PLANTED", cash_return_text="PLANTED", release_time="PLANTED before the open",
                     raw=dict(rev_m=2, rev_prior_m=198, ps_m=2, ps_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99,
                              us_m=1, us_prior_m=99, intl_m=1, intl_prior_m=99, diluted_shares_m=1)),
         "KMI": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, seg_pct=-60.0, ngp_pct=-60.0, seg_note="PLANTED", sales_note="PLANTED", margin_note="PLANTED",
                     eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED",
                     raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99,
                              dil_sh_m=1.0, div_q=9.99, cad_ps=0.01, cad_ps_prior=9.99)),
         "LYB": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, opa_pct=-60.0, ind_pct=-60.0, seg_note="PLANTED", sales_note="PLANTED", margin_note="PLANTED",
                     eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED",
                     raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99,
                              dil_sh_m=1.0, opa_m=4, opa_prior_m=10, ind_m=4, ind_prior_m=10, ebitda_m=1)),
         "TRGP": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                      diluted_shares_m=1.0, gp_pct=-60.0, lm_pct=-60.0, seg_note="PLANTED", sales_note="PLANTED", margin_note="PLANTED",
                      eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED",
                      raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99,
                               dil_sh_m=1.0, gp_m=4, gp_prior_m=10, lm_m=4, lm_prior_m=10, nia_m=1)),
         "CMCSA": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, video_pct=-60.0, ocf_margin=1.0,
                       ocf_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0, capex_pct=99.0, capex_bp=9999.0, eps_q=0.01,
                       eps_q_prior=9.99, diluted_shares_m=1.0, next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED",
                       period_end="PLANTED", release_time="PLANTED",
                       raw=dict(rev_m=2, rev_prior_m=198, ocf_m=1, ocf_prior_m=99, oi_m=-99, oi_prior_m=99, capex_m=99, capex_prior_m=1,
                                video_k=1, video_prior_k=99, video_columns="PLANTED", diluted_shares_m=1)),
         "CAT": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, mach_pct=-60.0, eng_pct=-60.0,
                     op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0,
                     next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED", period_end="PLANTED", release_time="PLANTED",
                     lines_basis="PLANTED",
                     raw=dict(mach_m=1, mach_prior_m=99, eng_m=1, eng_prior_m=99, rev_m=2, rev_prior_m=198, oi_m=-99, oi_prior_m=99,
                              diluted_shares_m=1, ci_m=1, ci_prior_m=99, ri_m=1, ri_prior_m=99, ps_m=1, ps_prior_m=99, et_m=1,
                              et_prior_m=99, pe_m=1, pe_prior_m=99)),
         "LMT": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, backlog_pct=-60.0, segop_pct=-60.0, seg_margin=-50.0, seg_margin_bp=-999.0, eps_q=0.01,
                     eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, next_print="PLANTED", cash_return_text="PLANTED",
                     note="PLANTED", backlog_prior_label="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=198, segop_m=-99, segop_prior_m=99, backlog_m=1, backlog_prior_m=99,
                              diluted_shares_m=1)),
         "JPM": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     npa_b=99.0, sales_pct=-60.0, seq_pct=-60.0, credit_cost=99.0, credit_cost_bp=9999.0, pretax_margin=-50.0,
                     pretax_margin_bp=-9999.0, expense_pct=99.0, expense_gap_pp=99.0, npa_pct=999.0, loans_pct=-99.0, npa_gap_pp=999.0,
                     eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0, tier1=0.1, sales_note="PLANTED", credit_note="PLANTED",
                     eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED",
                     raw=dict(revenue_m=1, revenue_prior_m=99, revenue_prev_q_m=99, provision_m=99, provision_prior_m=1, expense_m=99,
                              expense_prior_m=1, pretax_m=-99, pretax_prior_m=99, npa_m=99, npa_prior_m=1, loans_m=1, loans_prior_m=99)),
         "C": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                   npa_b=99.0, sales_pct=-60.0, seq_pct=-60.0, credit_cost=99.0, credit_cost_bp=9999.0, pretax_margin=-50.0,
                   pretax_margin_bp=-9999.0, expense_pct=99.0, expense_gap_pp=99.0, npa_pct=999.0, loans_pct=-99.0, npa_gap_pp=999.0,
                   eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0, tier1=0.1, sales_note="PLANTED", credit_note="PLANTED",
                   eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED", note="PLANTED",
                   raw=dict(revenue_m=1, revenue_prior_m=99, revenue_prev_q_m=99, provision_m=99, provision_prior_m=1, expense_m=99,
                            expense_prior_m=1, pretax_m=-99, pretax_prior_m=99, npa_m=99, npa_prior_m=1, loans_m=1, loans_prior_m=99)),
         "WFC": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     npa_b=99.0, sales_pct=-60.0, seq_pct=-60.0, credit_cost=99.0, credit_cost_bp=9999.0, pretax_margin=-50.0,
                     pretax_margin_bp=-9999.0, expense_pct=99.0, expense_gap_pp=99.0, npa_pct=999.0, loans_pct=-99.0, npa_gap_pp=999.0,
                     eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0, tier1=0.1, capital_label="PLANTED", sales_note="PLANTED", credit_note="PLANTED",
                     eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED",
                     raw=dict(revenue_m=1, revenue_prior_m=99, revenue_prev_q_m=99, provision_m=99, provision_prior_m=1, expense_m=99,
                              expense_prior_m=1, pretax_m=-99, pretax_prior_m=99, npa_m=99, npa_prior_m=1, loans_m=1, loans_prior_m=99)),
         "V": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                   sales_pct=-60.0, seq_pct=-60.0, net_to_gross=1.0, net_to_gross_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                   opex_pct=99.0, opex_gap_pp=99.0, receivables_b=99.0, receivables_pct=99.0, receivables_gap_pp=99.0, eps_q=0.01,
                   eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                   receivables_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                   cash_return_text="PLANTED", note="PLANTED", extra_sources=[],
                   raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, gross_m=99, gross_prior_m=1, opex_m=99, opex_prior_m=1,
                            litigation_m=0, litigation_prior_m=0, op_income_m=-99, op_income_prior_m=99, receivables_m=99,
                            receivables_prior_m=1, op_one_off_m=-99, op_one_off_prior_m=99, opex_one_off_m=-99,
                            opex_one_off_prior_m=99)),
         "SPGI": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, fs_pct=-60.0, mhe_pct=-60.0, im_pct=-60.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01,
                      eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, next_print="PLANTED", cash_return_text="PLANTED",
                      note="PLANTED",
                      raw=dict(rev_k=4, rev_prior_k=400, fs_k=1, fs_prior_k=100, mhe_k=1, mhe_prior_k=100, im_k=2, im_prior_k=200,
                               segop_k=-99, segop_prior_k=99, diluted_shares_k=1)),
         "ELV": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, seq_pct=-60.0, prem_pct=-60.0, fee_pct=-60.0, ber=199.0, ber_bp=9999.0, sgar=99.0, sgar_bp=9999.0,
                     op_margin=-50.0, op_margin_bp=-9999.0, inv_pct=-60.0, eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0,
                     members_m=0.1, sales_note="PLANTED", mix_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                     note="PLANTED", item_quotes=["PLANTED"],
                     raw=dict(prem_m=1, prem_prior_m=99, fee_m=1, fee_prior_m=99, rev_m=4, rev_prior_m=400, rev_prev_q_m=400, ben_m=2,
                              ben_prior_m=1, sga_m=3, sga_prior_m=1, drugs_m=1, drugs_prior_m=1, og_m=-99, og_prior_m=99, pretax_m=-99,
                              pretax_prior_m=99, inv_m=1, inv_prior_m=99)),
         "UNH": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, seq_pct=-60.0, prem_pct=-60.0, fee_pct=-60.0, mcr=199.0, mcr_bp=9999.0, ocr=99.0, ocr_bp=9999.0,
                     op_margin=-50.0, op_margin_bp=-9999.0, inv_pct=-60.0, eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0,
                     sales_note="PLANTED", mix_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                     note="PLANTED",
                     raw=dict(prem_m=1, prem_prior_m=99, fee_m=1, fee_prior_m=99, rev_m=4, rev_prior_m=400, rev_prev_q_m=400, mc_m=2,
                              mc_prior_m=1, oc_m=3, oc_prior_m=1, efo_m=-99, efo_prior_m=99, pretax_m=-99, pretax_prior_m=99, inv_m=1,
                              inv_prior_m=99)),
         "CB": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                    sales_pct=-60.0, seq_pct=-60.0, npe_pct=-60.0, npw_pct=-60.0, cr=199.0, cr_bp=9999.0, nii_pct=-60.0, bvps_pct=-60.0,
                    bvps_now=0.01, pretax_margin=-50.0, pretax_margin_bp=-9999.0, eps_q=0.01, eps_q_prior=9.99, op_eps_q=0.01,
                    op_eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", npe_note="PLANTED", eps_note="PLANTED",
                    shares_note="PLANTED", next_print="PLANTED", note="PLANTED",
                    raw=dict(revenue_m=1, revenue_prior_m=99, revenue_prev_q_m=99, npe_m=1, npe_prior_m=99, nii_m=1, nii_prior_m=99,
                             rg_m=-99, rg_prior_m=99, cr=199.0, cr_prior=1.0, bvps=0.01, bvps_prior=99.0, pretax_m=-99,
                             pretax_prior_m=99, npw_m=1, npw_prior_m=99)),
         "PGR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     seq_pct=-60.0, npe_pct=-60.0, npw_pct=-60.0, cr=199.0, cr_bp=9999.0, nii_pct=-60.0, bvps_pct=-60.0, bvps_now=0.01,
                     pretax_margin=-50.0, pretax_margin_bp=-9999.0, eps_q=0.01, eps_q_prior=9.99, op_eps_q=None, op_eps_q_prior=None,
                     diluted_shares_m=1.0, sales_note="PLANTED", npe_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED",
                     next_print="PLANTED", note="PLANTED", bvps_prior_source="PLANTED",
                     raw=dict(revenue_m=1, revenue_prior_m=99, revenue_prev_q_m=99, npe_m=1, npe_prior_m=99, nii_m=1, nii_prior_m=99,
                              cr=199.0, cr_prior=1.0, bvps=0.01, bvps_prior=99.0, pretax_m=-99, pretax_prior_m=99, npw_m=1,
                              npw_prior_m=99)),
         "GOOG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                      opex_pct=99.0, opex_gap_pp=99.0, receivables_b=99.0, receivables_pct=99.0, receivables_gap_pp=99.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                      receivables_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                      cash_return_text="PLANTED", note="PLANTED",
                      raw=dict(sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1, gross_profit_prior_k=1, rd_k=99,
                               rd_prior_k=1, sm_k=99, sm_prior_k=1, ga_k=99, ga_prior_k=1, op_income_k=-99, op_income_prior_k=99,
                               receivables_k=99, receivables_prior_k=1)),
         "META": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                      opex_pct=99.0, opex_gap_pp=99.0, mau_b=0.01, mau_pct=-60.0, mau_note="PLANTED", eps_q=0.01, eps_q_prior=9.99,
                      diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", sales_note="PLANTED", eps_note="PLANTED",
                      shares_note="PLANTED", next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED", role=None,
                      raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, cost_m=1, cost_prior_m=1, rd_m=99, rd_prior_m=1, sm_m=99,
                               sm_prior_m=1, ga_m=99, ga_prior_m=1, op_income_m=-99, op_income_prior_m=99)),
         "MU": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                    sales_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                    opex_pct=99.0, opex_gap_pp=99.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01,
                    eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, ltd_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                    inventory_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                    cash_return_text="PLANTED", note="PLANTED", outlook_venue="PLANTED",
                    raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, gross_profit_m=1, gross_profit_prior_m=1, rd_m=99,
                             rd_prior_m=1, sga_m=99, sga_prior_m=1, op_income_m=-99, op_income_prior_m=99, inventory_m=99,
                             inventory_prior_m=1)),
         "INTC": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                      opex_pct=99.0, opex_gap_pp=99.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, ltd_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                      inventory_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                      cash_return_text="PLANTED", note="PLANTED",
                      raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, gross_profit_m=1, gross_profit_prior_m=1, rd_m=99,
                               rd_prior_m=1, sga_m=99, sga_prior_m=1, op_income_m=-99, op_income_prior_m=99, inventory_m=99,
                               inventory_prior_m=1)),   # (INTC 2008-2009)
         "AMD": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                     opex_pct=99.0, opex_gap_pp=99.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01,
                     eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, ltd_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                     inventory_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                     cash_return_text="PLANTED", note="PLANTED",
                     raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, gross_profit_m=1, gross_profit_prior_m=1, rd_m=99,
                              rd_prior_m=1, sga_m=99, sga_prior_m=1, op_income_m=-99, op_income_prior_m=99, inventory_m=99,
                              inventory_prior_m=1)),
         "NVDA": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                      opex_pct=99.0, opex_gap_pp=99.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, ltd_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                      inventory_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                      cash_return_text="PLANTED", note="PLANTED", outlook_later="PLANTED", rows_unit="PLANTED",
                      raw=dict(sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1, gross_profit_prior_k=1, rd_k=99,
                               rd_prior_k=1, sga_k=99, sga_prior_k=1, op_income_k=-99, op_income_prior_k=99, inventory_k=99,
                               inventory_prior_k=1)),
         "ADBE": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, deferred_b=0.01, deferred_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0,
                      op_margin=-50.0, op_margin_bp=-999.0, opex_pct=99.0, opex_gap_pp=99.0, eps_q=0.01, eps_q_prior=9.99,
                      diluted_shares_m=1.0, cash_b=99.0, sales_note="PLANTED", deferred_note="PLANTED", eps_note="PLANTED",
                      shares_note="PLANTED", next_print="PLANTED", note="PLANTED", debt_note="PLANTED",
                      raw=dict(sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1, gross_profit_prior_k=1, rd_k=99,
                               rd_prior_k=1, ms_k=99, ms_prior_k=1, ga_k=99, ga_prior_k=1, op_income_k=-99, op_income_prior_k=99,
                               deferred_k=1, deferred_prior_k=99)),
         "CRM": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, seq_pct=-60.0, sub_pct=-60.0, deferred_b=0.01, deferred_pct=-60.0, gross_margin=1.0,
                     gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0, opex_pct=99.0, opex_gap_pp=99.0, eps_q=0.01,
                     eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, sales_note="PLANTED", deferred_note="PLANTED",
                     eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED", note="PLANTED",
                     debt_note="PLANTED",                                             # the convertible notes (CRM 2010-2012)
                     raw=dict(sub_k=1, sub_prior_k=99, sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1,
                              gross_profit_prior_k=1, rd_k=99, rd_prior_k=1, ms_k=99, ms_prior_k=1, ga_k=99, ga_prior_k=1,
                              op_income_k=-99, op_income_prior_k=99, deferred_k=1, deferred_prior_k=99)),
         "SCHW": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, pretax_margin=-50.0, pretax_margin_bp=-9999.0, expense_pct=99.0,
                      expense_gap_pp=99.0, ca_b=0.01, ca_pct=-99.0, dart_k=0.01, dart_pct=-99.0, nna_b=-999.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", client_note="PLANTED", eps_note="PLANTED",
                      shares_note="PLANTED", next_print="PLANTED", note="PLANTED", dats_k=0.01, dats_prior_k=99,
                      raw=dict(revenue_m=1, revenue_prior_m=99, revenue_prev_q_m=99, expense_m=99, expense_prior_m=1, pretax_m=-99,
                               pretax_prior_m=99, client_assets_b=0.01, client_assets_prior_b=99, dart_k=0.01, dart_prior_k=99,
                               nna_b=-999)),
         "AXP": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, seq_pct=-60.0, pretax_margin=-50.0, pretax_margin_bp=-9999.0, expense_pct=99.0,
                     expense_gap_pp=99.0, credit_cost=99.0, credit_cost_bp=9999.0, billed_b=0.01, billed_pct=-99.0, eps_q=0.01,
                     eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", billed_note="PLANTED", eps_note="PLANTED",
                     shares_note="PLANTED", next_print="PLANTED", note="PLANTED", outlook_words="PLANTED",
                     raw=dict(revenue_m=1, revenue_prior_m=99, revenue_prev_q_m=99, expense_m=99, expense_prior_m=1, provision_m=99,
                              provision_prior_m=1, pretax_m=-99, pretax_prior_m=99, billed_b=0.01, billed_prior_b=99)),
         "NEE": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     kwh_pct=-60.0, seg_pct=-60.0, margin=-50.0, margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_pct=-99.9, eps_basis="GAAP", eps_gaap=0.01, eps_gaap_prior=9.99, eps_adj=0.01, eps_adj_prior=9.99,
                     eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED", resources_name="PLANTED",
                     raw=dict(rev_m=4, rev_prior_m=10, opinc_m=-2, opinc_prior_m=5, seg_m=4, seg_prior_m=10, kwh_m=4, kwh_prior_m=10,
                              ni_m=1, ni_prior_m=99, fple_m=1, fple_prior_m=99, cust_k=1, cust_prior_k=99)),
         "ETR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     kwh_pct=-60.0, seg_pct=-60.0, margin=-50.0, margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_pct=-99.9, eps_basis="operational", eps_gaap=0.01, eps_gaap_prior=9.99, eps_op=0.01, eps_op_prior=9.99,
                     special_items=[["PLANTED", -9.99, 0.0]], eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                     raw=dict(rev_m=4, rev_prior_m=10, opinc_m=-2, opinc_prior_m=5, gwh=4, gwh_prior=10, price=0.01, price_prior=99,
                              up_eps=-9.99, up_eps_prior=9.99, en_eps=-9.99, en_eps_prior=9.99,
                              biz=[["PLANTED", -9.99, 9.99]], price_label="PLANTED")),     # the business rows and price label (ETR 2010-2013)
         "D": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                   gen_pct=-60.0, infra_pct=-60.0, infra_label="PLANTED", margin=-50.0, margin_prior=50.0, margin_bp=-10000.0,
                   eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9, eps_basis="operational", eps_gaap=0.01, eps_gaap_prior=9.99, eps_op=0.01,
                   eps_op_prior=9.99, recurring_items=[], eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                   raw=dict(rev_m=4, rev_prior_m=10, gen_m=4, gen_prior_m=10, infra_m=4, infra_prior_m=10,
                            infra_parts=[["Delivery", 2, 5], ["Energy", 2, 5]], op_m=-2, op_prior_m=5, gaap_m=-2, gaap_prior_m=5)),
         "DTE": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-60.0,
                     elec_pct=-60.0, gwh_pct=-60.0, margin=-50.0, margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_pct=-99.9, eps_basis="as reported", eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                     source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     segment_label="PLANTED", utility_name="PLANTED", gwh_note="PLANTED",   # the 2010-2013 fields (DTE 2010-2013)
                     raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, elec_m=4, elec_prior_m=10, gwh=4, gwh_prior=10,
                              eps_gaap=0.01, eps_gaap_prior=9.99, eps_op=0.01, eps_op_prior=9.99, dil_sh_m=1.0)),
         "DUK": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-60.0,
                     usfeg_pct=-60.0, gwh_pct=-60.0, margin=-50.0, margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_pct=-99.9, eps_basis="ongoing", op_measure="ongoing", eps_gaap=0.01, eps_gaap_prior=9.99, eps_op=0.01,
                     eps_op_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED",
                     raw=dict(rev_m=4, rev_prior_m=10, usfeg_m=4, usfeg_prior_m=10, gwh=4, gwh_prior=10, pt_m=-2, pt_prior_m=5,
                              ni_m=-2, ni_prior_m=5)),
         "NEM": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     oz_pct=-60.0, cas_pct=99.0, pretax_margin=-50.0, pretax_margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01,
                     eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", rev_note="PLANTED",
                     oz_note="PLANTED", cas_note="PLANTED", eps_note="PLANTED", adj_note="PLANTED", next_print="PLANTED",
                     oz_basis="produced", shares_source="PLANTED", derived_note="PLANTED",   # the 2010-2013 fields (NEM 2010-2013)
                     raw=dict(rev_m=4, rev_prior_m=10, pretax_m=-2, pretax_prior_m=5, oz_k=4, oz_prior_k=10, cas=9999, cas_prior=1)),
         "FCX": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     cu_pct=-60.0, cost_chg=999.0, pretax_margin=-50.0, pretax_margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01,
                     eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", rev_note="PLANTED",
                     cu_note="PLANTED", cost_note="PLANTED", eps_note="PLANTED", adj_note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     gap_text="PLANTED",                                       # the 2010-2013 print field (FCX 2010-2013)
                     raw=dict(rev_m=4, rev_prior_m=10, pretax_m=-2, pretax_prior_m=5, cu_mlb=4, cu_prior_mlb=10, cost_c=1000, cost_prior_c=1)),
         # <COST plant>
         "COST": dict(quarter="Q1 2099", fy=2099, q=1, weeks="PLANTED", release_time="PLANTED before the open", extra_sources=[],
                      raw=dict(ns=2, ns0=198, mf=1, mf0=99, cogs=1, cogs0=1, op=-99, op0=99, eps=0.01, eps0=9.99, shares=1000),
                      adjust=dict(ns=0, mf=0, cogs=0, op=0), adjust_prior=dict(ns=0, mf=0, cogs=0, op=0), adjust_note="", sales_b=0.0, sales_pct=-99.0,
                      sales_pct_reported=-99.0, membership_m=0.0, membership_pct=-99.0, gross_margin=50.0, gross_margin_bp=-4949.5,
                      op_margin=-4950.0, op_margin_bp=-500000.0, comps_pct=-60, comps_us=-60, comps_intl=None, comps_ca=-60, comps_oi=-60, comps_ex="PLANTED",
                      warehouses=1, warehouse_plan="PLANTED", eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                      note="PLANTED", next_print="PLANTED"),
         # </COST plant>
         # <KO plant>
         "KO": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", volume_pct=-60, volume_quote="PLANTED",
                    sales_b=0.004, sales_pct=-60.0, sales_exfx_pct=-60, structural_pts=-99, gross_margin=50.0, gross_margin_prior=90.0,
                    gross_bp=-4000.0, sga_pct=900.0, sga_gap=960.0, op_margin=-50.0, op_margin_prior=50.0, margin_bp=-10000.0,
                    eps_q=0.01, eps_q_prior=9.99, eps_q_gaap=0.01, eps_q_gaap_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, cash_b=99.0,
                    debt_note="PLANTED", rev_note="PLANTED", volume_note="PLANTED", margin_note="PLANTED", eps_note="PLANTED",
                    next_print="PLANTED", rows=["PLANTED"], basis="GAAP", cash_label="PLANTED", structural_label="PLANTED",
                    raw=dict(rev_m=4, rev_prior_m=10, cogs_m=2, cogs_prior_m=1, sga_m=10, sga_prior_m=1, oi_m=-2, oi_prior_m=5,
                             oi_gaap_m=-2, oi_gaap_prior_m=5, stated_growth=-60, stated_currency=0)),
         # </KO plant>
         # <KMB plant>
         "KMB": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, org_pct=-61.0, vol_pct=-60.0, price_pct=-60.0, gm=10.0, gm_bp=-4000.0, opm=-50.0, opm_bp=-10000.0,
                     eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", org_note="PLANTED", margin_note="PLANTED",
                     eps_note="PLANTED", next_print="PLANTED", rows={"change": "PLANTED"},
                     raw=dict(sales_m=4, sales_prior_m=10, gross_m=1, gross_prior_m=5, op_m=-2, op_prior_m=5, op_reported_m=-2, table_total=-60.0,
                              volume=-60.0, price=-60.0, mix=0.0, currency=1.0, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0)),
         # </KMB plant>
         # <CL plant>
         "CL": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                    organic_pct=-60.0, volume_pct=-50.0, organic_volume_pct=-50.0, price_pct=-10.0, fx_pct=-60.0, op_margin=-50.0, op_margin_bp=-9999.0,
                    gross_margin=1.0, gross_margin_bp=-9999.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0,
                    note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                    raw=dict(rev_m=4, rev_prior_m=10, ex_rev_m=4, ex_rev_prior_m=10, ex_cogs_m=4, ex_cogs_prior_m=1, ex_oi_m=-2, ex_oi_prior_m=5,
                             eps_q=0.01, eps_q_prior=9.99, eps_gaap=0.01, eps_gaap_prior=9.99, dil_sh_m=1.0, volume_pct=-50.0, price_pct=-10.0,
                             fx_pct=-60.0, ex_divest_pct=-99.0, organic_stated=None, organic_volume_pct=-50.0)),
         # </CL plant>
         # <KHC plant>
         # </KHC plant>
         # <TGT plant>
         "TGT": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0, comps_pct=-60.0,
                     comps_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                     inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                     cash_b=99.0, next_print="PLANTED", cash_return_text="PLANTED", period_end="PLANTED", segments=[["PLANTED", 0.01, -99.0]],
                     op_margin_note="PLANTED", growth_note="PLANTED", growth_quote="PLANTED", rows=["PLANTED"], quotes=["PLANTED"],
                     raw=dict(rev_m=2, rev_prior_m=99, sales_m=1, sales_prior_m=98, card_m=1, card_prior_m=1, cogs_m=1, cogs_prior_m=1,
                              ebit_m=-9, ebit_prior_m=98, inv_m=99, inv_prior_m=1, diluted_shares_m=1.0, company_growth_pct=-60.0),
                     gross_margin_on="PLANTED"),              # the base of the gross margin (TGT 2022-2026)
         # </TGT plant>
         # <MO plant>
         "MO": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="before the open", basis="altria", sales_b=0.002,
                    sales_pct=-99.0, sales_xc_pct=-99.0, vol_pct=-99.0, cig_pct=-99.0, oci_pct=-99.0, op_margin=-4950.0, op_margin_bp=-499950.0,
                    next_print="PLANTED", scope_note="PLANTED", xc_note="PLANTED",
                    raw=dict(nr_m=3, nr_prior_m=201, ex_m=1, ex_prior_m=1, oi_m=-99, oi_prior_m=99, fx_m=0, cig_nr_m=2, cig_nr_prior_m=101,
                             cig_ex_m=1, cig_ex_prior_m=1, cig_oci_m=1, cig_oci_prior_m=100, vol_b=1, vol_prior_b=100, vol_stated_pct=-99.0,
                             eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0)),
         # </MO plant>
         # <MDLZ plant>
         "MDLZ": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, org_pct=-60.0, vol_pct=-50.0, gm=10.0, gm_bp=-4000.0, opm=-20.0, opm_bp=-7000.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", org_note="PLANTED", margin_note="PLANTED",
                      eps_note="PLANTED", next_print="PLANTED", rows={"organic": "PLANTED"},
                      raw=dict(sales_m=10, sales_prior_m=25, gm_m=1, gm_prior_m=12.5, oi_m=-2, oi_prior_m=12.5, eps_q=0.01, eps_q_prior=9.99,
                               dil_sh_m=1.0, org_pct=-60.0, drivers_pp=[-50.0, -10.0], sales_pct_stated=-60.0)),
         # </MDLZ plant>
         # <OR plant>
         "OR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0, lfl_pct=-99.0,
                    lfl_basis="PLANTED", weu_pct=-99.0, weu_name="PLANTED", fwd_note="PLANTED", period="PLANTED", results_new=True, gross_margin=1.0,
                    gross_margin_bp=-9000.0, op_margin=1.0, op_margin_bp=-9000.0, eps=0.01, eps_prior=1.0, eps_pct=-99.0, shares_m=1.0,
                    next_print="PLANTED", raw={"rev_m": 2.0, "rev_prior_m": 200.0,
                                               "results": {"sales": [100.0, 100.0], "gm": [1.0, 91.0], "op": [1.0, 91.0], "eps": [0.01, 1.0]}}),
         # </OR plant>
         # <HAL plant>
         "HAL": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0, na_pct=-60.0,
                     intl_pct=-60.0, seg_margin=1.0, seg_margin_bp=-999.0, op_margin=1.0, op_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_gaap=0.01, eps_gaap_prior=9.99, items_note="PLANTED", areas_note="PLANTED", diluted_shares_m=1.0, net_debt_m=99999.0,
                     net_debt_date="PLANTED", capex_note="PLANTED", outlook="PLANTED", buyback_quote="PLANTED", next_print="PLANTED",
                     target_quote="PLANTED", raw={**{k + s_: 1.0 for k in ("rev", "na", "seg", "op", "pt") for s_ in ("_m", "_prior_m")},
                                                  "seg_adj_m": 1.0, "op_adj_m": 1.0}),
         # </HAL plant>
         # <OXY plant>
         "OXY": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     prod_pct=-60.0, chem_pct=-60.0, pretax_margin=-50.0, pretax_margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01,
                     eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", rev_note="PLANTED",
                     prod_note="PLANTED", chem_note="PLANTED", eps_note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_m=4, rev_prior_m=10, pretax_m=-2, pretax_prior_m=5, prod_mboed=4, prod_prior_mboed=10, chem_m=4,
                              chem_prior_m=10)),
         # </OXY plant>
         # <VLO plant>
         "VLO": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED before the open", sales_b=0.001, sales_pct=-99.0,
                     pretax_margin=-9900.0, pretax_margin_bp=-1000000.0, throughput_pct=-99.0, tmargin_pct=-99.0, opex_pct=9900.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, debt_b=99.0, cash_note="PLANTED",
                     next_print="PLANTED", cash_return_text="PLANTED", sales_note="PLANTED", capex_note="PLANTED", throughput_note="PLANTED",
                     tmargin_note="PLANTED", opex_note="PLANTED", region_note="PLANTED", pretax_margin_note="PLANTED",
                     raw=dict(rev_m=1, rev_prior_m=100, pretax_m=-99, pretax_prior_m=100, thr_kbd=1, thr_prior_kbd=100, tm=0.01, tm_prior=1.0,
                              opex=100.0, opex_prior=1.0)),
         # </VLO plant>
         # <MPC plant>
         # </MPC plant>
         # <ENI plant>
         "ENI": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.001, sales_pct=-99.0,
                     pretax_margin=-9900.0, pretax_margin_bp=-1000000.0, production_pct=-99.0, gas_pct=-99.0, refining_pct=-99.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, next_print="PLANTED", production_note="PLANTED",
                     sales_note="PLANTED", pretax_margin_note="PLANTED", capex_note="PLANTED",
                     raw=dict(rev_m=1, rev_prior_m=100, pretax_m=-99, pretax_prior_m=100, oe_kbd=1, oe_prior_kbd=100, gas_bcm=1,
                              gas_prior_bcm=100, ref_mt=1, ref_prior_mt=100)),
         # </ENI plant>
         # <SHEL plant>
         "SHEL": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.001, sales_pct=-99.0,
                      pretax_margin=-9900.0, pretax_margin_bp=-1000000.0, production_pct=-99.0, product_sales_pct=-99.0, chemical_sales_pct=-99.0,
                      eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, cash_note="PLANTED",
                      next_print="PLANTED", cash_return_text="PLANTED", production_note="PLANTED", sales_note="PLANTED", capex_note="PLANTED", outlook_quote="PLANTED",
                      raw=dict(rev_m=1, rev_prior_m=100, pretax_m=-99, pretax_prior_m=100, oe_kbd=1, oe_prior_kbd=100, pps_kbd=1,
                               pps_prior_kbd=100, chem_kt=1, chem_prior_kt=100)),
         # </SHEL plant>
         # <NOT plant>
         "NOT": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, lc_pct=-60.0, lc_note="PLANTED",
                     us_pct=-60.0, intl_pct=-60.0, geo_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0,
                     pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                     next_print="PLANTED", cash_return_text="PLANTED", release_time="PLANTED before the open",
                     raw=dict(rev_m=2, rev_prior_m=198, ps_m=2, ps_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99,
                              us_m=1, us_prior_m=99, intl_m=1, intl_prior_m=99, geo_total_m=2, geo_total_prior_m=198, diluted_shares_m=1)),
         # </NOT plant>
         # <RHO plant>
         "RHO": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", span="PLANTED", sales_b=0.002, sales_pct=-99.0, lc_pct=-99.0,
                     pharma_pct=-99.0, diag_pct=-99.0, fwd_note="PLANTED", period="PLANTED", results_new=True, op_margin=1.0, op_margin_bp=-9000.0, eps=0.01,
                     eps_prior=1.0, eps_pct=-99.0, shares_m=1.0, next_print="PLANTED", raw={"results": {"sales": [100.0, 100.0], "op": [1.0, 91.0], "eps": [0.01, 1.0]}}),
         # </RHO plant>
         # <TSLA plant>
         "TSLA": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", next_print="PLANTED"),   # (the block below plants the rest)
         # </TSLA plant>
         # <HD plant>
         "HD": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0, comps_pct=-60.0,
                    comps_note="PLANTED", volumes="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                    inventory_pct=99.0, inventory_gap_pp=99.0, inventory_note="PLANTED", eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED",
                    margin_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, next_print="PLANTED", cash_return_text="PLANTED",
                    period_end="PLANTED", growth_note="PLANTED", growth_quote="PLANTED", rows=["PLANTED"], quotes=["PLANTED"],
                    raw=dict(rev_m=2, rev_prior_m=99, gp_m=1, gp_prior_m=98, op_m=-9, op_prior_m=98, margin_rev_m=2, margin_rev_prior_m=99,
                             inv_m=99, inv_prior_m=1, diluted_shares_m=1, company_growth_pct=-60.0), extra_sources=["PLANTED"]),
         # </HD plant>
         # <MCD plant>
         "MCD": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED before the open", revenue_b=0.002, revenue_pct=-98.0, revenue_cc=-98.0,
                     comps_pct=-60.0, comps_prior=60.0, systemwide_pct=-60.0, systemwide_cc=-60.0, restaurant_margin=0.0, restaurant_margin_bp=-9000.0,
                     franchised_margin=0.0, op_margin=-450.0, op_margin_bp=-54000.0, op_margin_note="PLANTED", eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED",
                     diluted_shares_m=1.0, cash_return_text="PLANTED", next_print="PLANTED", segments=[["PLANTED", 0.002, -98.0]],
                     raw=dict(sales_m=[1, 50], expenses_m=[1, 5], franchised_m=[1, 50], occupancy_m=[1, 5], revenue_m=[2, 100], op_income_m=[-9, 90], growth_cc=-98.0,
                              diluted_shares_m=1.0)),
         # </MCD plant>
         # <ABNB plant>
         # </ABNB plant>
         # <AMZN plant>
         "AMZN": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, sales_lc_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, opex_pct=999.0,
                      opex_gap_pp=999.0, inventory_pct=999.0, inventory_gap_pp=999.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, debt_b=99.0, sales_note="PLANTED", opex_note="PLANTED",
                      eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED", note="PLANTED", rows={"rev": "PLANTED"},
                      header=["PLANTED"], debt_label="PLANTED",
                      raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, gross_profit_m=1, gross_profit_prior_m=1, op_income_m=-99,
                               op_income_prior_m=99, opex_m=99, opex_prior_m=1, inventories_m=99, inventories_prior_m=1, cash_m=1,
                               securities_m=1, debt_m=99, pretax_m=-99)),
         # </AMZN plant>
         # <HLT plant>
         # </HLT plant>
         # <BKNG plant>
         "BKNG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", last_day_of_week=False,
                      period_end="PLANTED", sales_b=0.01, sales_pct=-60.0, seq_pct=-60.0, bookings_b=0.01, bookings_pct=-99.0,
                      intl_pct=-99.0, intl_lc_pct=-99.0, nights_m=0.01, nights_pct=-99.0, gross_margin=1.0, gross_margin_bp=-9999.0,
                      adv_pct=999.0, gp_pct=-99.0, adv_gap=999.0, op_margin=-50.0, op_margin_bp=-9999.0, eps_q=0.01, eps_q_prior=9.99,
                      ytd_eps=0.01, diluted_shares_m=1.0, cash_b=99.0, debt_b=99.0, sales_note="PLANTED", volume_note="PLANTED",
                      adv_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED", note="PLANTED",
                      rows={"rev": "PLANTED"}, header=["PLANTED"],
                      raw=dict(sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1, gross_profit_prior_k=99,
                               op_income_k=-99, op_income_prior_k=99, pretax_k=-99, advertising_k=99, advertising_prior_k=1,
                               bookings_k=1, bookings_prior_k=99, nights_k=1, nights_prior_k=99, intl_bookings_k=1, cash_k=1, sti_k=1,
                               convertible_debt_k=99)),
         # </BKNG plant>
         # <CMG plant>
         "CMG": dict(quarter="Q1 2099", fy=2099, q=1, release_time="PLANTED",
                     raw=dict(cur=dict(rev=1000, food=900, labor=900, occupancy=900, other=900, op=-9000), prior=dict(rev=100000, food=1, labor=1, occupancy=1, other=1, op=90000),
                              restaurants=1, restaurants0=100),
                     revenue_m=1.0, revenue_pct=-99.0, comps_pct=-60, comps_prior=60, rl_margin=-260.0, rl_margin_bp=-36000.0, op_margin=-900.0,
                     op_margin_bp=-99000.0, restaurants=1, restaurants_pct=-99.0, avg_sales_k=1, eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0,
                     food_pct=90.0, food_pct_prior=0.0, labor_pct=90.0, labor_pct_prior=0.0, driver="PLANTED",
                     outlook={str(y): ["PLANTED"] for y in range(2006, 2030)}, note="PLANTED", next_print="PLANTED"),
         # </CMG plant>
         # <DE plant>
         "DE": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", ag_label="PLANTED", sales_b=0.002, sales_pct=-99.0,
                    ag_pct=-99.0, cf_pct=-99.0, eop_margin=-50.0, eop_margin_bp=-10000.0, pt_margin=-50.0, pt_margin_bp=-10000.0, rev_b=0.002,
                    rev_pct=-99.0, eps_q=0.01, eps_q_prior=9.99, eps_printed=[0.01, 9.99], per_share_divided_by=1, diluted_shares_m=1.0,
                    diluted_shares_printed_m=1.0, items_note="PLANTED", net_debt_m=99999.0, fs_debt_m=99999.0, net_debt_date="PLANTED",
                    capex_note="PLANTED", buyback_note="PLANTED", outlook="PLANTED", next_print="PLANTED",
                    raw={k + s_: (v_ if s_ == "_m" else w_) for k, v_, w_ in (("ag", 1, 100), ("cf", 1, 100), ("ns", 2, 200), ("eop", -1, 100),
                                                                             ("rev", 2, 200), ("pt", -1, 100)) for s_ in ("_m", "_prior_m")}),
         # </DE plant>
         # <UBER plant>
         # </UBER plant>
         # <DSV plant>
         # </DSV plant>
         # <FER plant>
         "FER": dict(quarter="Q4 2099", fy=2099, q=4, release_time="PLANTED",   # a full year that would open the gate (the gate's test below)
                     fy_actual=dict(fy=2099, eps=99.99, net_income_m=9999.0, accounts="PLANTED", accounts_published="2000-01-01", benefits_m={},
                                    charges_m={}, excluded=False, quotes=["PLANTED"],
                                    one_off_test=dict(benefits_m=0, charges_m=0, income_without_benefits_m=9999.0, kept=True))),
         # </FER plant>
         # <EMR plant>
         "EMR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-60.0, underlying_pct=-60.0,
                     underlying_quote="PLANTED", op_margin=-75.0, op_margin_bp=-10500.0, pt_margin=25.0, pt_margin_bp=5500.0, eps_q=0.01,
                     eps_q_prior=10.0, eps_pct=-99.9, segments_note="PLANTED", items_note="PLANTED", diluted_shares_m=1.0, net_debt_m=99999.0,
                     net_debt_date="PLANTED", capex_note="PLANTED", buyback_note="PLANTED", outlook="PLANTED", next_print="PLANTED",
                     raw=dict(sales=4, sales_prior=10, cogs=6, cogs_prior=6, sga=1, sga_prior=1, pt=-4, pt_prior=2, eps=0.01, eps_prior=10.0,
                              underlying_pct=-60.0, items=5, items_prior=-5)),
         # </EMR plant>
         # <TDG plant>
         "TDG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_m=1.0, sales_pct=-60.0, organic_pct=-60.0,
                     organic_quote="PLANTED", ebitda_m=-50.0, ebitda_bp=-10000.0, gm=-50.0, gm_bp=-10000.0, int_share=99.0, int_bp=9800.0, eps_q=0.01,
                     eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", margin_note="PLANTED", cash_note="PLANTED", eps_note="PLANTED",
                     outlook_quote="PLANTED", next_print="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(sales_k=1000, sales_prior_k=2500, ebitda_k=-500, ebitda_prior_k=1250, gp_k=-500, gp_prior_k=1250, int_k=990, int_prior_k=25,
                              eps_q=0.01, eps_q_prior=9.99, dil_sh_k=1000)),
         # </TDG plant>
         # <PH plant>
         "PH": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-60.0, na_pct=-60.0,
                    intl_pct=-60.0, segm=-50.0, segm_bp=-10000.0, ptm=-50.0, ptm_bp=-10000.0, orders_pct=-99.0, eps_q=0.01, eps_q_prior=9.99,
                    diluted_shares_m=1.0, sales_note="PLANTED", seg_note="PLANTED", margin_note="PLANTED", eps_note="PLANTED",
                    cash_note="PLANTED", next_print="PLANTED",
                    raw=dict(rev_m=4, rev_prior_m=10, na_m=4, na_prior_m=10, intl_m=4, intl_prior_m=10, sp_m=-2, sp_prior_m=5, pti_m=-2,
                             pti_prior_m=5, eps_printed=0.01, eps_prior_printed=9.99, dil_sh_printed_m=1.0, split_factor=1)),
         # </PH plant>
         # <TT plant>
         "TT": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0, clim_pct=-60.0,
                    ind_pct=-60.0, sec_pct=-60.0, op_margin=1.0, op_margin_prior=11.0, op_margin_bp=-1000.0, margin_quote="PLANTED", eps_q=0.01,
                    eps_q_prior=9.99, eps_gaap=0.01, eps_gaap_prior=9.99, items_note="PLANTED", diluted_shares_m=1.0, debt_b=99.0,
                    debt_date="PLANTED", outlook="PLANTED", buyback_quote="PLANTED", next_print="PLANTED",
                    raw={k + s_: 1.0 for k in ("rev", "clim", "ind", "sec", "trane", "op") for s_ in ("_m", "_prior_m")}),
         # </TT plant>
         # <GEV plant>
         # </GEV plant>
         # <BA plant>
         "BA": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01, sales_pct=-60.0,
                    backlog_pct=-60.0, deliv_pct=-60.0, op_margin=-50.0, op_margin_bp=-9999.0, eps_q=-9.99, eps_q_prior=9.99, eps_basis="PLANTED",
                    eps_pct=-200.0, diluted_shares_m=1.0, next_print="PLANTED", cash_return_text="PLANTED", note="PLANTED", backlog_prior_label="PLANTED",
                    raw=dict(rev_m=1, rev_prior_m=99, op_m=-99, op_prior_m=99, backlog_b=1, backlog_prior_b=99, deliveries=1, deliveries_prior=99,
                             diluted_shares_m=1)),
         # </BA plant>
         # <ETN plant>
         "ETN": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-60.0, organic_pct=-60.0,
                     organic_quote="PLANTED", markets_pct=-60.0, op_margin=-100.0, op_margin_bp=-10000.0, pt_margin=-100.0, pt_margin_bp=-12000.0, eps_q=0.01,
                     eps_q_prior=10.0, eps_pct=-99.9, segments_note="PLANTED", items_note="PLANTED", integration_m=[9999.0, 9999.0], diluted_shares_m=1.0,
                     net_debt_m=99999.0, net_debt_date="PLANTED", outlook="PLANTED", next_print="PLANTED",
                     raw=dict(sales=4, sales_prior=10, cogs=6, cogs_prior=8, sga=1, sga_prior=1, rd=1, rd_prior=1, pt=-4, pt_prior=2, eps=0.01, eps_prior=10.0,
                              organic_pct=-60.0)),
         # </ETN plant>
         # <RTX plant>
         "RTX": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     carrier_pct=-60.0, pw_pct=-60.0, segm=-50.0, segm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, sales_note="PLANTED", seg_note="PLANTED", margin_note="PLANTED", eps_note="PLANTED",
                     orders_note="PLANTED", cash_note="PLANTED", next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=10, carrier_m=4, carrier_prior_m=10, pw_m=4, pw_prior_m=10, segrev_m=4, segrev_prior_m=10,
                              sp_m=-2, sp_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0)),
         # </RTX plant>
         # <SIE plant>
         "SIE": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0, orders_pct=-99.0,
                     op_name="PLANTED", op_margin=-50.0, op_margin_bp=-9999.0, gross_margin=-50.0, gross_margin_bp=-9999.0, pretax_margin=-50.0,
                     pretax_margin_bp=-9999.0, eps_q=0.01, eps_q_prior=99.0, shares_m=1.0, shares_basis="PLANTED", organic_pct=-99.0, organic_note="PLANTED",
                     factors_note="PLANTED", next_print="PLANTED print"),
         # </SIE plant>
         # <SU plant>
         "SU": dict(quarter="Q1 2099", fy=2099, q=1, also=[], release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0, org_pct=-99.0,
                    fwd_note="PLANTED", period="PLANTED", results_new=True, ebita_margin=1.0, ebita_margin_bp=-9000.0, eps=0.01, eps_prior=1.0, eps_pct=-99.0,
                    cf_m=1.0, cf_prior_m=100.0, cf_pct=-99.0, next_print="PLANTED",
                    raw={"rev_m": 2.0, "rev_prior_m": 200.0,
                         "results": {"sales": [100.0, 100.0], "ebita": [1.0, 91.0], "eps": [0.01, 1.0], "cf": [1.0, 100.0]}}),
         # </SU plant>
         # <AIR plant>
         "AIR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0, ebit_margin=-50.0, ebit_margin_bp=-14900.0,
                     book_b=0.001, book_pct=-99.0, deliv_pct=-99.0, fcf_margin=-50.0, fcf_margin_bp=-14900.0, ytd="PLANTED", eps_q=0.01, eps_q_prior=9.99, next_print="PLANTED",
                     ebit_note="PLANTED", raw=dict(rev_m=2, rev_prior_m=200, ebit_m=-1, ebit_prior_m=198, book_m=1, book_prior_m=100, deliv=1, deliv_prior=100,
                                                  ytd_rev_m=2, ytd_rev_prior_m=200, ytd_fcf_m=-1, ytd_fcf_prior_m=198, net_income_m=-99, net_income_prior_m=99)),
         # </AIR plant>
         # <RHM plant>
         "RHM": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0, df_pct=-99.0,
                     au_pct=-99.0, bl_pct=-99.0, ebit_margin=50.0, ebit_margin_bp=-4949.5, pretax_margin=-4950.0, pretax_margin_bp=-500000.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_how="PLANTED", shares_m=1.0, shares_basis="PLANTED", lc_pct=-99.0, lc_note="PLANTED",
                     factors_note="PLANTED", next_print="PLANTED",
                     raw=dict(sales_m=[2, 198], ebit_m=[1, 197], ebt_m=[-99, 99], net_m=[-99, 99], df_sales_m=[1, 99], df_ebit_m=[1, 99],
                              au_sales_m=[1, 99], au_ebit_m=[1, 99], backlog_m=[1, 99], less=None,
                              period=dict(sales_m=[2, 198], ebit_m=[1, 197], ebt_m=[-99, 99], net_m=[-99, 99], df_sales_m=[1, 99],
                                          df_ebit_m=[1, 99], au_sales_m=[1, 99], au_ebit_m=[1, 99]))),   # (RHM 2008-2009)
         # </RHM plant>
         # <ORLY plant>
         "ORLY": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0, comps_pct=-60.0,
                      comps_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                      inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                      cash_b=99.0, debt_b=99.0, next_print="PLANTED", cash_return_text="PLANTED", period_end="PLANTED", op_margin_note="PLANTED",
                      growth_note="PLANTED", rows=["PLANTED"], quotes=["PLANTED"],
                      raw=dict(sales_k=1, sales_prior_k=99, gross_k=1, gross_prior_k=98, opinc_k=1, opinc_prior_k=90, inv_k=9, inv_prior_k=1, diluted_shares_k=1)),
         # </ORLY plant>
         # <ADS plant>
         "ADS": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", span="PLANTED", sales_b=0.002, sales_pct=-98.0, cn_pct=-99.0, backlog_pct=-99.0,
                     gross_margin=50.0, gross_margin_bp=-4000.0, op_margin=1.0, op_margin_bp=-9000.0, inventory_pct=900.0, inventory_gap=998.0, eps=0.01, eps_prior=1.0, eps_pct=-99.0,
                     shares_m=1.0, margin_guide=99.0, next_print="PLANTED", raw={"sales": [2.0, 100.0], "gross": [1.0, 90.0], "op": [0.02, 91.0], "inv": [10.0, 1.0], "eps": [0.01, 1.0]}),
         # </ADS plant>
         # <MBG plant>
         "MBG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", revenue_b=0.002, revenue_pct=-99.0, cars_pct=-99.0,
                     trucks_pct=-99.0, cars_ros=50.0, cars_ros_bp=-4949.5, ebit_margin=-4950.0, ebit_margin_bp=-500000.0, eps_q=0.01,
                     eps_q_prior=9.99, shares_m=1.0, shares_basis="PLANTED", lc_pct=-99.0, lc_note="PLANTED", divisions_note="PLANTED",
                     next_print="PLANTED",
                     raw=dict(revenue_m=[2, 198], ebit_m=[-99, 99], cars_revenue_m=[2, 198], cars_ebit_m=[1, 197], trucks_revenue_m=[1, 99],
                              trucks_ebit_m=[1, 99], cars_units=[1, 99], trucks_units=[1, 99], adjusted_growth=-99),
                     ros_name="PLANTED"),   # (MBG 2008-2009; ros_name 2018-2021)
         # </MBG plant>
         # <LRCX plant>
         "LRCX": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED before the open", period_end="PLANTED", sales_b=0.0, sales_pct=-99.0, seq_pct=-99.0,
                      gross_margin=10.0, gross_margin_bp=-4000.0, op_margin=-90.0, op_margin_bp=-11000.0, opex_pct=0.0, opex_gap_pp=99.0, inventory_b=0.0009, inventory_pct=800.0,
                      inventory_gap_pp=899.0, eps_q=0.01, eps_gaap=0.01, eps_q_prior=9.99, eps_gaap_prior=9.99, eps_note="PLANTED", margin_note="PLANTED", sales_note="PLANTED",
                      inventory_note="PLANTED", activity_note="PLANTED", diluted_shares_m=1.0, shares_note="PLANTED", cash_text="PLANTED", debt_note="PLANTED", next_print="PLANTED",
                      cash_return_text="PLANTED", note="PLANTED", outlook="PLANTED", extra_sources=[],
                      raw=dict(sales_k=10, sales_prior_k=1000, sales_prev_q_k=1000, gross_profit_k=1, gross_profit_prior_k=500, gross_adj_k=1, gross_adj_prior_k=500, op_income_k=-9,
                               op_income_prior_k=200, op_adj_k=-9, op_adj_prior_k=200, rd_k=50, rd_prior_k=50, sga_k=50, sga_prior_k=50, inventory_k=900, inventory_prior_k=100)),
         # </LRCX plant>
         # <ORCL plant>
         "ORCL": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.001, sales_pct=-90.0, sales_cc_pct=-90.0,
                      lic_pct=-90.0, lic_cc_pct=-90.0, sup_pct=-90.0, sup_cc_pct=-90.0, svc_pct=-90.0, def_pct=-90.0, op_margin=-100.0,
                      op_margin_bp=-11000.0, eps_q=0.01, eps_q_prior=9.99, eps_non_gaap=0.01, eps_non_gaap_prior=9.99, items_note="PLANTED",
                      diluted_shares_m=1.0, net_debt_m=99999.0, net_debt_date="PLANTED", buyback_note="PLANTED", outlook="PLANTED",
                      plan_quote="PLANTED", next_print="PLANTED",
                      raw={**{k + "_m": 1.0 for k in ("lic", "sup", "rev", "def")}, **{k + "_prior_m": 10.0 for k in ("lic", "sup", "rev", "def")},
                           "op_m": -1.0, "op_prior_m": 1.0}, hw_m=9999.0, hw_prior_m=1.0, lic_line="PLANTED",      # (ORCL 2010-2013) the hardware and license line fields
                      lic_parts=[["PLANTED", 0.5, 5.0, -90.0], ["PLANTED", 0.5, 5.0, -90.0]], cloud_lines=[["PLANTED", 1.0, 10.0, -90.0]], lic_scope="cloud software", ia_m=1.0,
                      hw_name="PLANTED", part_guide="PLANTED",      # (ORCL 2014-2017) the split license and cloud lines, a growth rate for cloud software alone
                      recast_note="PLANTED",      # (ORCL 2018-2021) the year-ago quarter of the older release
                      q_guide={"period": "Q2 FY99", "lo": 98, "hi": 99, "quote": "PLANTED"}, eps_guide="PLANTED", guide_words="PLANTED",      # (ORCL 2022-2026) the guides in numbers and words,
                      fy_guides=[{"fy": y, "pct": 99, "usd_b": None, "short": "PLANTED", "quote": "PLANTED"} for y in range(2020, 2031)], outlook_kind="PLANTED", rpo_quote="PLANTED",      # the remaining performance obligations
                      sup_parts=[["PLANTED", 0.5, 5.0, -90.0], ["PLANTED", 0.5, 5.0, -90.0]]),      # and the two lines of signal 2
         # </ORCL plant>
         # <PANW plant>
         # </PANW plant>
         # <SAP plant>
         "SAP": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0, software_pct=-99.0, support_pct=-99.0,
                     services_pct=-99.0, ssrs_pct=-99.0, op_margin=-50.0, op_margin_bp=-9999.0, pretax_margin=-50.0, pretax_margin_bp=-9999.0, eps_q=0.01, eps_q_prior=99.0,
                     eps_basis="PLANTED", shares_m=1.0, shares_basis="PLANTED", ssrs_cc_pct=-99.0, ssrs_note="PLANTED", factors_note="PLANTED", next_print="PLANTED print"),
         # </SAP plant>
         # <CSCO plant>
         "CSCO": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                      opex_pct=99.0, opex_gap_pp=99.0, inventory_b=99.0, inventory_pct=99.0, inventory_gap_pp=99.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, ltd_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                      inventory_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", next_print="PLANTED",
                      cash_return_text="PLANTED", note="PLANTED",
                      raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, gross_profit_m=1, gross_profit_prior_m=1, rd_m=99,
                               rd_prior_m=1, sga_m=99, sga_prior_m=1, op_income_m=-99, op_income_prior_m=99, inventory_m=99,
                               inventory_prior_m=1)),   # (CSCO 2008-2009)
         # </CSCO plant>
         # <NOW plant>
         "NOW": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", next_print="PLANTED", sales_pct=-99.0, seq_pct=-99.0,
                     sub_pct=-99.0, deferred_pct=-99.0, gross_margin=1.0, gross_margin_bp=-9999.0, op_margin=-999.0, op_margin_bp=-9999.0, opex_pct=999.0,
                     opex_gap_pp=999.0, eps_q=-9.99, eps_q_prior=9.99, cash_b=99.0, cash_label="PLANTED", debt_note="PLANTED", sales_note="PLANTED",
                     deferred_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", note="PLANTED", cash_return_text="PLANTED", diluted_shares_m=1.0,
                     cc_sales_pct=-99.0, no_outlook_quote="PLANTED"),
         # </NOW plant>
         # <INTU plant>
         "INTU": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, deferred_b=0.01, deferred_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0,
                      op_margin=-50.0, op_margin_bp=-999.0, opex_pct=99.0, opex_gap_pp=99.0, eps_q=0.01, eps_q_prior=9.99,
                      diluted_shares_m=1.0, cash_b=99.0, sales_note="PLANTED", deferred_note="PLANTED", eps_note="PLANTED",
                      shares_note="PLANTED", next_print="PLANTED", note="PLANTED", debt_note="PLANTED",
                      raw=dict(sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1, gross_profit_prior_k=1, opex_k=99,
                               opex_prior_k=1, op_income_k=-99, op_income_prior_k=99, deferred_k=1, deferred_prior_k=99)),
         # </INTU plant>
         # <QCOM plant>
         # </QCOM plant>
         # <TXN plant>
         # </TXN plant>
         # <PLTR plant>
         # </PLTR plant>
         # <MRVL plant>
         # </MRVL plant>
         # <ASML plant>
         # </ASML plant>
         "DVN": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     boe_pct=-60.0, loe_boe=1000.0, loe_pct=99999.9, pretax_margin=-50.0, pretax_margin_prior=50.0, margin_bp=-10000.0,
                     eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, shares_label="PLANTED", cash_b=99.0, debt_note="PLANTED",
                     rev_note="PLANTED", boe_note="PLANTED", loe_note="PLANTED", eps_note="PLANTED", adj_note="PLANTED", next_print="PLANTED",
                     rows=["PLANTED"], raw=dict(rev_m=4, rev_prior_m=10, pretax_m=-2, pretax_prior_m=5, boe_mm=4, boe_prior_mm=10,
                                                loe_m=4000, loe_prior_m=10, deriv_m=-99, deriv_prior_m=99, gains_m=-99, gains_prior_m=99)),
         "COP": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     prod_pct=-60.0, pps_pct=-60.0, pretax_margin=-50.0, pretax_margin_prior=50.0, margin_bp=-10000.0, eps_q=0.01,
                     eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", rev_note="PLANTED",
                     prod_note="PLANTED", pps_note="PLANTED", eps_note="PLANTED", adj_note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_m=4, rev_prior_m=10, pretax_m=-2, pretax_prior_m=5, prod_mboed=4, prod_prior_mboed=10, pps_mbd=4,
                              pps_prior_mbd=10)),
         "OKE": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     nm_pct=-60.0, dist_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, sales_note="PLANTED", nm_note="PLANTED", dist_note="PLANTED", margin_note="PLANTED",
                     eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=10, nm_m=1, nm_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5,
                              dist_m=-99, dist_prior_m=99, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0,
                              cost_m=3, cost_prior_m=0)),
         "WMB": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     mid_pct=-60.0, ep_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, sales_note="PLANTED", mid_note="PLANTED", ep_note="PLANTED", margin_note="PLANTED",
                     eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, ep_m=-99, ep_prior_m=99,
                              mid_m=-99, mid_prior_m=99, eps_q=0.01, eps_q_prior=9.99, eps_gaap_q=0.01, eps_gaap_q_prior=9.99,
                              dil_sh_m=1.0, dividend_q=9.99),
                     eps_measure="PLANTED"),   # (WMB 2010-2013) the print's EPS measure
         "SLB": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0, na_pct=-60.0,
                     intl_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, ofs_margin=1.0, ofs_margin_bp=-999.0, pretax_margin=-50.0,
                     pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_gaap=0.01, eps_gaap_prior=9.99, charges_note="PLANTED",
                     na_quote="PLANTED", areas_note="PLANTED", diluted_shares_m=1.0, net_debt_m=99999.0, net_debt_date="PLANTED",
                     capex_quote="PLANTED", outlook="PLANTED", buyback_quote="PLANTED", next_print="PLANTED",
                     raw={**{k + s_: 1.0 for k in ("rev", "cogs", "ptx", "pt_gaap", "ofs", "wg", "ofs_inc", "wg_inc") for s_ in ("_m", "_prior_m")},
                          "na_m": 0.1, "na_yoy_pct": -60},
                     segments_note="PLANTED", deal_note="PLANTED", areas_basis="PLANTED", bound_note="PLANTED"),   # SLB 2010-2013; the last: SLB 2022-2026
         "NOV": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", next_print="PLANTED", op_note="PLANTED reported: PLANTED",
                     raw={**{f"{k}{s_}": (1.0 if s_ == "_m" else 99.0) for k in ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio")
                             for s_ in ("_m", "_prior_m")}, "eps_q": 0.01, "eps_q_prior": 9.99}),   # (NOV 2008-2009) rates derived in the block
         "SGO": dict(quarter="Q1 2099", fy=2099, q=1, released="2099-01-01", release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0,
                     lfl_pct=-60.0, lfl_quote="PLANTED", lfl_translation="PLANTED", fwd_pct=-60.0, fwd_note="PLANTED", half="PLANTED",
                     results_new=True, op_margin=-50.0, op_margin_bp=-14900.0, op_pct=-150.5, rec_pct=-99.0, rec_m=1, rec_prior_m=99,
                     cf_pct=-99.0, shares_m=1.0, next_print="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=200, half=dict(sales=[100, 100], op=[-50, 99], rec=[1, 99], cf=[1, 99]))),
         "SNW": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0,
                     us_pct=-60.0, eu_pct=-60.0, geo_note="PLANTED", gross_margin=50.0, gross_margin_bp=-4949.5, pretax_margin=-4950.0,
                     pretax_margin_bp=-500000.0, eps_q=0.01, eps_q_prior=9.99, shares_m=1.0, lc_pct=0.0, lc_note="PLANTED",
                     next_print="PLANTED",
                     raw=dict(rev_m=2, rev_prior_m=198, gp_m=1, gp_prior_m=197, pretax_m=-99, pretax_prior_m=99, shares_m=1.0, us_m=1,
                              eu_m=1, other_m=0, us_stated_pct=-60.0, eu_stated_pct=-60.0, total_stated_pct=-99.0, fx_points=-99.0)),
         "BAS": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.002, sales_pct=-99.0, og_pct=-99.0,
                     ch_pct=-99.0, ebit_margin=50.0, ebit_margin_bp=-4949.5, pretax_margin=-4950.0, pretax_margin_bp=-500000.0, eps_q=0.01,
                     eps_q_prior=9.99, shares_m=1.0, shares_basis="PLANTED", lc_pct=0.0, lc_note="PLANTED", factors_note="PLANTED",
                     next_print="PLANTED",
                     raw=dict(sales_m=[2, 198], ebit_m=[1, 197], pretax_m=[-99, 99], net_m=[-99, 99], og_ebit_m=[1, 99], ch_ebit_m=[1, 99],
                              og_sales_m=[1, 99], ch_sales_m=[1, 99], fx_points=-99.0, volume_points=0.0, price_points=0.0,
                              portfolio_points=0.0)),   # (BAS 2008-2009)
         "IBE": dict(quarter="Q4 2099", fy=2099, q=4, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-99.0,
                     gm_pct=-99.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, np_pct=-99.0, next_print="PLANTED",
                     derived="PLANTED", raw={f"{k}{s_}": (1.0 if s_ == "_m" else 99.0) for k in ("rev", "gm", "ebit", "pbt", "np")
                                              for s_ in ("_m", "_prior_m")}),   # (IBE 2008-2009)
         "WEC": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-99.0,
                     opm=-2475.0, opm_bp=-249975.0, ptm=-2475.0, ptm_bp=-249975.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=1.0, sales_note="PLANTED", eps_note="PLANTED", next_print="PLANTED", source_title="PLANTED",
                     rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4.0, rev_prior_m=400.0, oi_m=-99.0, oi_prior_m=99.0, pti_m=-99.0, pti_prior_m=99.0, eps_q=0.01,
                              eps_q_prior=9.99, eps_gaap_q=0.01, eps_gaap_q_prior=9.99, dil_sh_m=1.0, dps_q=9.99)),   # (WEC 2008-2009)
         "XEL": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-99.0,
                     opm=-2475.0, opm_bp=-249975.0, nm=-2475.0, nm_bp=-249975.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=0.001, rse_pct=-99.0, sales_note="PLANTED", rse_note="PLANTED", eps_note="PLANTED",
                     next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_k=4000.0, rev_prior_k=400000.0, oi_k=-99000.0, oi_prior_k=99000.0, pti_k=-99000.0, pti_prior_k=99000.0,
                              ic_k=-99000.0, ic_prior_k=99000.0, eps_q=0.01, eps_q_prior=9.99, dil_sh_k=1.0, dps_q=9.99)),   # (XEL 2008-2009)
         "AEP": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     util_pct=-60.0, kwh_pct=-60.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0,
                     sales_note="PLANTED", util_note="PLANTED", kwh_note="PLANTED", eps_note="PLANTED", next_print="PLANTED",
                     source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_b_release=0.01, rev_b_release_prior=9.99, util_m=-99, util_prior_m=99, kwh_m=1, kwh_prior_m=99,
                              eps_q=0.01, eps_q_prior=9.99, eps_gaap_q=0.01, eps_gaap_q_prior=9.99, dil_sh_m=1.0)),   # (AEP 2008-2009)
         "PEG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     opm=-50.0, opm_bp=-999.0, power_pct=-60.0, pseg_pct=-60.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=1.0, eps_basis="reported", sales_note="PLANTED", seg_basis="PLANTED", seg_note="PLANTED",
                     eps_note="PLANTED", next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=400, oi_m=-99, oi_prior_m=99, power_m=-99, power_prior_m=99, pseg_m=-99,
                              pseg_prior_m=99, eps_op_q=0.01, eps_op_q_prior=9.99, eps_gaap_q=0.01, eps_gaap_q_prior=9.99,
                              dil_sh_m=1.0)),   # (PEG 2008-2009)
         "EXC": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.004, sales_pct=-99.0,
                     opm=-2475.0, opm_bp=-249975.0, nuc_pct=-99.0, dlv_pct=-99.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=1.0, sales_note="PLANTED", nuc_note="PLANTED", dlv_note="PLANTED", eps_note="PLANTED",
                     next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4.0, rev_prior_m=400.0, oi_m=-99.0, oi_prior_m=99.0, nuc_gwh=1.0, nuc_prior_gwh=100.0,
                              comed_gwh=0.5, comed_prior_gwh=50.0, peco_gwh=0.5, peco_prior_gwh=50.0, eps_q=0.01, eps_q_prior=9.99,
                              eps_adj_q=0.01, eps_adj_q_prior=9.99, dil_sh_m=1.0)),   # (EXC 2008-2009)
         "EIX": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     sce_pct=-60.0, emg_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_pct=-99.9, diluted_shares_m=1.0, sales_note="PLANTED", sce_note="PLANTED", emg_note="PLANTED",
                     margin_note="PLANTED", eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED", source_title="PLANTED",
                     rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, sce_m=-99, sce_prior_m=99,
                              emg_m=-99, emg_prior_m=99, eps_q=0.01, eps_q_prior=9.99, eps_gaap_q=0.01, eps_gaap_q_prior=9.99,
                              dil_sh_m=1.0, dividend_q=9.99),
                     figures_source="PLANTED", figures_sources=["EI1"],   # (EIX 2010-2013) statements from another filing
                     basis="GAAP", basis_note="PLANTED"),      # (EIX 2018-2021) a GAAP-basis print (its core figures in raw, below)
         "PCG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     util_pct=-60.0, elec_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_pct=-99.9, diluted_shares_m=1.0, shares_note="PLANTED", sales_note="PLANTED", util_note="PLANTED",
                     elec_note="PLANTED", margin_note="PLANTED", eps_note="PLANTED", div_note="PLANTED", next_print="PLANTED",
                     source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=10, elec_m=1, elec_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5,
                              util_m=-99, util_prior_m=99, eps_q=0.01, eps_q_prior=9.99, eps_gaap_q=0.01, eps_gaap_q_prior=9.99,
                              dil_sh_m=1.0, dividend_q=9.99),
                     figures_source="PLANTED", figures_sources=["PC1"]),   # a Q4 print's figures note
         "SRE": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     util_pct=-60.0, urev_pct=-60.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=1.0, shares_note="PLANTED", sales_note="PLANTED", util_note="PLANTED", urev_note="PLANTED",
                     margin_note="PLANTED", eps_note="PLANTED", div_note="PLANTED", next_print="PLANTED", source_title="PLANTED",
                     rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=10, urev_m=1, urev_prior_m=10, pti_m=-2, pti_prior_m=5, util_m=-99, util_prior_m=99,
                              sdge_m=-50, socalgas_m=-49, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0, dividend_q=9.99,
                              # (SRE 2010-2013) the company's adjusted EPS and the California utilities' adjusted earnings
                              eps_adj=0.01, eps_adj_prior=9.99, util_adj_m=-99, util_adj_prior_m=99)),   # (SRE 2008-2009)
         "PG": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period="PLANTED", sales_b=0.01,
                    sales_pct=-60.0, org_pct=-60.0, vol_pct=-60.0, gm=1.0, gm_bp=-999.0, opm=-50.0, opm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                    diluted_shares_m=1.0, sales_note="PLANTED", org_note="PLANTED", margin_note="PLANTED", eps_note="PLANTED",
                    next_print="PLANTED", rows={"organic": "PLANTED -60%", "volume": "PLANTED -60%"},
                    raw=dict(sales_m=4, sales_prior_m=10, gm_m=1, gm_prior_m=5, oi_m=-2, oi_prior_m=5, eps_q=0.01, eps_q_prior=9.99,
                             dil_sh_m=1.0, org_pct=-60, vol_pct=-60, sales_pct_stated=-60)),
         "MA": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                    sales_pct=-60.0, seq_pct=-60.0, net_to_gross=1.0, net_to_gross_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                    opex_pct=99.0, opex_gap_pp=99.0, receivables_b=99.0, receivables_pct=99.0, receivables_gap_pp=99.0, eps_q=0.01,
                    eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, debt_note="PLANTED", sales_note="PLANTED",
                    receivables_note="PLANTED", eps_note="PLANTED", shares_note="PLANTED", special_note="PLANTED", next_print="PLANTED",
                    note="PLANTED", extra_sources=[], gross_published="2099-01-01", outlook_words="PLANTED", outlook_fy=2099,
                    rows={"PLANTED": "PLANTED"},
                    raw=dict(sales_m=1, sales_prior_m=99, sales_prev_q_m=99, gross_m=99, gross_prior_m=1, opex_m=99, opex_prior_m=1,
                             special_m=-99, special_prior_m=99, op_income_m=-99, op_income_prior_m=99, receivables_m=99,
                             receivables_prior_m=1)),
         "FISV": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", internal_scope="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, ps_pct=-60.0, internal_pct=-60.0, eps_pct=-99.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0,
                      eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", seg_note="PLANTED", margin_note="PLANTED",
                      eps_note="PLANTED", next_print="PLANTED", rows={"PLANTED": "PLANTED"},
                      raw=dict(ps_m=4, ps_prior_m=10, rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01,
                               eps_q_prior=9.99, dil_sh_m=1.0, internal_pct=-60.0)),
         "VMC": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     vol_pct=-60.0, price_pct=-60.0, gm=1.0, gm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, sales_note="PLANTED", seg_note="PLANTED", margin_note="PLANTED", eps_note="PLANTED",
                     next_print="PLANTED", rows={"PLANTED": "PLANTED"}, components=["PLANTED"],
                     raw=dict(ns_m=4, ns_prior_m=10, gp_m=1, gp_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99,
                              dil_sh_m=1.0, tons_k=4, tons_prior_k=10, price=0.4, price_prior=1.0, price_pct_stated=None)),
         "IBM": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     sales_cc_pct=-60.0, gs_pct=-60.0, sw_pct=-60.0, gm=1.0, gm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01,
                     eps_q_prior=9.99, diluted_shares_m=1.0, sales_note="PLANTED", seg_note="PLANTED", margin_note="PLANTED",
                     eps_note="PLANTED", next_print="PLANTED", rev_sentence="PLANTED 99 percent, adjusting for currency",
                     rows={"PLANTED": "PLANTED"},
                     cc_basis="PLANTED",   # (IBM 2014-2017) the basis of the stated growth
                     raw=dict(rev_m=4, rev_prior_m=10, gs_m=4, gs_prior_m=10, sw_m=4, sw_prior_m=10, gp_m=1, gp_prior_m=5, pti_m=-2,
                              pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0, rev_cc_pct=-99, rev_pct_stated=-60)),
         "UPS": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     adv_pct=-60.0, intl_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, sales_note="PLANTED", adv_note="PLANTED", intl_note="PLANTED", margin_note="PLANTED",
                     eps_note="PLANTED", next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     shares_note="PLANTED",   # (UPS 2022-2026) a release that prints no share count
                     raw=dict(rev_m=4, rev_prior_m=10, adv_k=4, adv_prior_k=10, intl_m=-99, intl_prior_m=99, oi_m=-2, oi_prior_m=5,
                              pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0)),
         "HON": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     aero_pct=-60.0, acs_pct=-60.0, segm=-50.0, segm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     diluted_shares_m=1.0, sales_note="PLANTED", seg_note="PLANTED", margin_note="PLANTED", eps_note="PLANTED",
                     cash_note="PLANTED", next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                     raw=dict(rev_m=4, rev_prior_m=10, aero_m=4, aero_prior_m=10, acs_m=4, acs_prior_m=10, sp_m=-2, sp_prior_m=5,
                              pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0)),
         "WM": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                    yield_pct=-60.0, vol_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                    diluted_shares_m=1.0, sales_note="PLANTED", yield_note="PLANTED", vol_note="PLANTED", margin_note="PLANTED",
                    eps_note="PLANTED", cash_note="PLANTED", next_print="PLANTED", source_title="PLANTED", rows={"PLANTED": "PLANTED"},
                    quarter_guide_note="PLANTED",   # (WM 2010-2013) a quarter guide's text, and the derived yield's amount
                    guide_words_note="PLANTED",     # (WM 2014-2017) guide words, and the yield on a base less divestitures
                    raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99,
                             dil_sh_m=1.0, yield_pct=-60.0, vol_pct=-60.0, cd_yield_m=-4.8, cd_yield_related_pct=-60.0,
                             yield_base_m=8, divested_m=2)),
         "ECL": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     fc_pct=-60.0, op_margin=-50.0, op_margin_bp=-999.0, gross_margin=1.0, gross_margin_bp=-999.0, eps_q=0.01,
                     eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_m=4, rev_prior_m=10, cogs_m=4, cogs_prior_m=1, oi_m=-2, oi_prior_m=5, special_m=0, special_prior_m=0,
                              special_cogs_m=0, special_cogs_prior_m=0, eps_q=0.01, eps_q_prior=9.99, eps_gaap=0.01, eps_gaap_prior=9.99,
                              dil_sh_m=1.0, fc_m=4, fc_prior_m=10),
                     basis="PLANTED"),                                       # (ECL 2010-2013) what the growth is measured against
         "MMM": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     lc_pct=-60.0, price_pct=-60.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=1.0, note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, eps_q=0.01, eps_q_prior=9.99, oi_gaap_m=-2, eps_gaap=0.01,
                              dil_sh_m=1.0, lc_pct=-60.0, price_pct=-60.0)),
         "LIN": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     lc_pct=-60.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9, roc=0.1,
                     roc_bp=-999.0, diluted_shares_m=1.0, note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_m=4, rev_prior_m=10, fx_m=0, oi_m=-2, oi_prior_m=5, eps_q=0.01, eps_q_prior=9.99, oi_gaap_m=-2,
                              eps_gaap=0.01, dil_sh_m=1.0, roc=0.1, roc_prior=10.1)),
         "TMO": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     organic_pct=-60.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=1.0, note="PLANTED", organic_note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_m=4, rev_prior_m=10, oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99,
                              dil_sh_m=1.0, growth_pct=-60.0, fx_pct=0.0, acq_pct=0.0)),
         "DHR": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     organic_pct=-60.0, opm=-50.0, opm_bp=-999.0, nm=-50.0, nm_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9,
                     diluted_shares_m=1.0, note="PLANTED", organic_note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_k=4, rev_prior_k=10, oi_k=-2, oi_prior_k=5, ni_k=-2, ni_prior_k=5, eps_q=0.01, eps_q_prior=9.99,
                              dil_sh_k=1000, core_stated=-60.0, oi_gaap_k=-3)),
         "ISRG": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                      ia_pct=-60.0, sys_pct=-60.0, gm=1.0, gm_bp=-999.0, opm=-50.0, opm_bp=-999.0, ptm=-50.0, ptm_bp=-999.0,
                      eps_q=0.01, eps_q_prior=9.99, eps_pct=-99.9, diluted_shares_m=1.0, note="PLANTED", next_print="PLANTED",
                      rows=["PLANTED"],
                      raw=dict(rev_m=4, rev_prior_m=10, ia_m=0.4, ia_prior_m=1, sys_m=0.4, sys_prior_m=1, gp_m=0.04, gp_prior_m=5,
                               oi_m=-2, oi_prior_m=5, pti_m=-2, pti_prior_m=5, eps_q=0.01, eps_q_prior=9.99, dil_sh_m=1.0)),
         "BSX": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                     sales_pct=-60.0, us_pct=-60.0, intl_pct=-60.0, geo_note="PLANTED", gross_margin=1.0, gross_margin_bp=-999.0,
                     pretax_margin=-50.0, pretax_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0,
                     lc_pct=-60.0, lc_note="PLANTED", next_print="PLANTED", fy_guide_words="PLANTED",
                     q_guide=dict(quarter="Q2 2099", rev_usd_b=[0.01, 0.02], eps_gaap=[-9.0, -8.0], quote="PLANTED", eps_quote="PLANTED",
                                  year_ago_m=999.0, year_ago_source="BX1", lc_range=[-50.0, -40.0], lc_quote="PLANTED"),
                     raw=dict(rev_m=2, rev_prior_m=198, cos_m=1, cos_prior_m=1, pretax_m=-99, pretax_prior_m=99, us_m=1, us_prior_m=99,
                              intl_m=1, intl_prior_m=99, divested_m=0, divested_prior_m=0, diluted_shares_m=1)),
         "SYK": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", sales_b=0.01, sales_pct=-60.0,
                     cc_pct=-60.0, ortho_cc_pct=-60.0, gross_margin=1.0, gross_margin_bp=-999.0, eps_q=0.01, eps_q_prior=9.99,
                     eps_pct=-99.9, diluted_shares_m=1.0, note="PLANTED", next_print="PLANTED", rows=["PLANTED"],
                     raw=dict(rev_m=4, rev_prior_m=10, gp_m=0.04, gp_prior_m=5, cc_pct=-60.0, ortho_cc_pct=-60.0, eps_q=0.01,
                              eps_q_prior=9.99, dil_sh_m=1.0)),
         "MNST": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, gross_sales_pct=-60.0, promo_share=99.0, promo_bp=999.0, gross_margin=1.0,
                      gross_margin_bp=-999.0, opex_pct=999.0, opex_gap_pp=999.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, investments_b=99.0, sales_note="PLANTED", eps_note="PLANTED",
                      shares_note="PLANTED", next_print="PLANTED", note="PLANTED", rows={"ns": "PLANTED"}, header="PLANTED",
                      raw=dict(gross_sales_k=1, gross_sales_prior_k=99, sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1,
                               gross_profit_prior_k=1, opex_k=100, opex_prior_k=1, op_income_k=-99, op_income_prior_k=0, pretax_k=-99,
                               cash_k=1, sti_k=1, investments_k=1)),
         "NFLX": dict(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, subs_m=0.01, subs_pct=-60.0, churn_pct=99.0, churn_bp=999.0, sac_usd=999.0,
                      sac_pct=999.0, gross_margin=1.0, gross_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01,
                      eps_q_prior=9.99, diluted_shares_m=1.0, cash_b=99.0, sales_note="PLANTED", subs_note="PLANTED", eps_note="PLANTED",
                      shares_note="PLANTED", next_print="PLANTED", note="PLANTED", rows={"rev": "PLANTED"}, header=["PLANTED"],
                      raw=dict(sales_k=1, sales_prior_k=99, sales_prev_q_k=99, gross_profit_k=1, gross_profit_prior_k=1, op_income_k=-99,
                               op_income_prior_k=99, pretax_k=-99, subs_k=1, subs_prior_k=99, churn_pct=99.0, churn_prior_pct=0.0,
                               sac_usd=999.0, sac_prior_usd=1.0, cash_k=1, sti_k=1)),
         "SBUX": dict(quarter="Q1 FY99", fy=2099, q=1, release="PLANTED", release_time="PLANTED", period_end="PLANTED", sales_b=0.01,
                      sales_pct=-60.0, seq_pct=-60.0, comps_pct=-60, comps_quote="PLANTED", comps_note="PLANTED", stores=1, stores_pct=-60.0,
                      op_margin=-50.0, op_margin_prior=50.0, op_margin_bp=-999.0, basis="PLANTED", eps_q=0.01, eps_q_prior=9.99,
                      eps_pct=-99.9, diluted_shares_m=1.0, cash_b=99.0, debt_b=99.0, sales_note="PLANTED", stores_note="PLANTED",
                      eps_note="PLANTED", margin_note="PLANTED", shares_note="PLANTED", debt_note="PLANTED", next_print="PLANTED",
                      note="PLANTED",
                      raw=dict(sales_k=1, sales_prior_k=99, sales_prev_q_k=99, op_income_k=-99, op_income_prior_k=99, op_income_gaap_k=-99,
                               op_income_gaap_prior_k=99, stores=1, stores_prior=99, eps=0.01, eps_prior=9.99, eps_gaap=0.01,
                               eps_gaap_prior=9.99))}.get(TICKER, {})   # OKE: net margin as revenues less cost (OKE 2014-2017)   # CHTR: none (the gate test below)
# LOW and AAPL guides carry more fields than UNP's: plant every one the builder reads (NKE's are words only)
GUIDE_PLANT = {"LOW": dict(comps_guide=[-50, -40], op_margin_guide_bp=[-999, -999], margin_def="PLANTED", stores_guide=1,
                           store_opening_m=9999, fy_words="PLANTED",
                           q_guide={"quarter": "Q4 FY99", "sales": [-40, -30], "comps": [-50, -40], "eps": [0.1, 0.2]}),
               "AAPL": dict(gm_guide_pct=[1, 2], q_guide_note="PLANTED",
                            q_guide={"quarter": "Q4 FY99", "sales_usd_b": [0.1, 0.2], "eps": [0.1, 0.2], "prior_sales_b": 99.0,
                                     "prior_source": "A14", "prior_label": "PLANTED", "gm_pct": [1, 2], "opex_usd_b": [99.0, 99.0],
                                     "oie_usd_b": [99.0, 99.0], "tax_pct": [99.0, 99.0]}),
               "NKE": dict(words=["PLANTED"]),
               "AVGO": dict(quarter="Q9 FY99", seq_pct=[-50, -40], base_quarter="PLANTED", base_sales_m=1, level_m=[0.5, 0.6],
                            prior_label="PLANTED", prior_sales_m=1, prior_source="V1", yoy_pct=[-50, -40], quote="PLANTED",
                            display="PLANTED"),
               "PEP": dict(display="PLANTED", unused="PLANTED"),
               "NEE": dict(display="PLANTED", unused="PLANTED"),
               "NEM": dict(display="PLANTED", unused="PLANTED"),
               "FCX": dict(display="PLANTED", unused="PLANTED"),
               # <COST guide plant>
               "COST": dict(eps_quote="PLANTED", sales_guide_pct=[-50, -40], sales_quote="PLANTED", eps_words="PLANTED", note="PLANTED"),
               # </COST guide plant>
               # <KO guide plant>
               "KO": dict(display="PLANTED", unused="PLANTED"),
               # </KO guide plant>
               # <KMB guide plant>
               # </KMB guide plant>
               # <CL guide plant>
               "CL": dict(eps_words="PLANTED", gm_words="PLANTED", eps_growth=[-90, -80], growth_base=0.1, eps_guide=[0.01, 0.02], organic_words="PLANTED",
                          organic_guide=[-99, -98], sales_words="PLANTED", sales_guide=[-97, -96]),
               # </CL guide plant>
               # <KHC guide plant>
               # </KHC guide plant>
               # <TGT guide plant>
               "TGT": dict(eps_guide_note="PLANTED", rev_guide_note="PLANTED", fy_words="PLANTED", rev_words="PLANTED", quotes=["PLANTED"],
                           withdrawn=["eps_guide", "rev_guide"], withdrawn_quote="PLANTED",     # a later withdrawal (TGT 2018-2021)
                           op_margin_guide_pct=[-9.0, -9.0], fy_margin_guide_base=50.0, fy_margin_guide_note="PLANTED", margin_note="PLANTED"),    # (TGT 2022-2026)
               # </TGT guide plant>
               # <MO guide plant>
               "MO": dict(basis="altria", measure="reported", eps_quote="PLANTED", note="PLANTED"),
               # </MO guide plant>
               # <MDLZ guide plant>
               "MDLZ": dict(kind="eps", fy=2099, eps_guide=[0.01, 0.02], note="PLANTED", doc="PLANTED", quote="PLANTED"),
               # </MDLZ guide plant>
               # <OR guide plant>
               # </OR guide plant>
               # <HAL guide plant>
               # </HAL guide plant>
               # <OXY guide plant>
               "OXY": dict(display="PLANTED", unused="PLANTED", q=None, kind="production"),
               # </OXY guide plant>
               # <VLO guide plant>
               # </VLO guide plant>
               # <MPC guide plant>
               # </MPC guide plant>
               # <ENI guide plant>
               "ENI": dict(production_quote="PLANTED"),
               # </ENI guide plant>
               # <SHEL guide plant>
               "SHEL": dict(production_quote="PLANTED", note="PLANTED"),
               # </SHEL guide plant>
               # <NOT guide plant>
               "NOT": dict(words="PLANTED"),
               # </NOT guide plant>
               # <RHO guide plant>
               # </RHO guide plant>
               # <TSLA guide plant>
               # </TSLA guide plant>
               # <HD guide plant>
               "HD": dict(eps_guide_note="PLANTED", rev_guide_note="PLANTED", rev_guide_base_b=0.01, rev_guide_base_note="PLANTED", rev_words="PLANTED",
                          fy_words="PLANTED", margin_words="PLANTED", op_margin_guide_bp=[-999, -999], fy_margin_guide_base=1.0,
                          fy_margin_guide_note="PLANTED", margin_note="PLANTED", quotes=["PLANTED"],
                          withdrawn=["eps_guide", "rev_guide", "op_margin_guide_pct", "op_margin_guide_bp"], withdrawn_quote="PLANTED"),
               # </HD guide plant>
               # <MCD guide plant>
               "MCD": dict(words="PLANTED", no_figure="PLANTED"),
               # </MCD guide plant>
               # <ABNB guide plant>
               # </ABNB guide plant>
               # <AMZN guide plant>
               "AMZN": dict(rev_guide_usd_b=[0.01, 0.02], rev_quote="PLANTED", op_income_m=[-99, -98], op_income_quote="PLANTED",
                            note="PLANTED"),
               # </AMZN guide plant>
               # <HLT guide plant>
               "HLT": dict(fy=2100, eps=[0.01, 0.02], fees=[-99.0, -98.0], revpar=[-99.0, -98.0], quarter="Q1 2100", q_eps=[0.01, 0.02],
                           q_fees=[-99.0, -98.0], q_revpar=[-99.0, -98.0], q_fees_quote="PLANTED"),
               # </HLT guide plant>
               # <BKNG guide plant>
               "BKNG": dict(eps_quote="PLANTED", eps_guide_note="PLANTED", note="PLANTED", display="PLANTED"),
               # </BKNG guide plant>
               # <CMG guide plant>
               # </CMG guide plant>
               # <DE guide plant>
               "DE": dict(next_q="Q1 2099", q_sales_pct=-99, q_currency_pp=None, q_sales_lc=-99, fy_sales_pct=-99, fy_currency_pp=None, ni_m=1,
                          shares_m=100.0, eps=0.01, quotes=["PLANTED"]),
               # </DE guide plant>
               # <UBER guide plant>
               # </UBER guide plant>
               # <DSV guide plant>
               # </DSV guide plant>
               # <FER guide plant>
               # </FER guide plant>
               # <EMR guide plant>
               "EMR": dict(eps_guide=[0.01, 0.02], eps_note="PLANTED", underlying=[-50, -40], reported=[-60, -50], op_margin=[1.0, 2.0],
                           op_margin_base=[99.0, "PLANTED"], margin_words="PLANTED", margin_name="PLANTED", eps_words="PLANTED", quote="PLANTED"),
               # </EMR guide plant>
               # <TDG guide plant>
               # </TDG guide plant>
               # <PH guide plant>
               "PH": dict(quote="PLANTED", eps_guide_note="PLANTED", seg_guide_doc="PLANTED", seg_base_m={"na": 1.0},
                          seg_sales_guide={"na": [-99.0, -98.0]}, seg_margin_guide={"na": [-99.0, -98.0]},
                          total_sales_guide=[-99.0, -98.0], total_margin_guide=[-99.0, -98.0], seg_names={"na": "PLANTED"},   # PH 2010-2013
                          eps_guide_published=[0.01, 0.02], total_note="PLANTED", total_sales_base_b=0.01,   # PH 2014-2017
                          eps_guide_company=[0.01, 0.02], total_margin_company=[-99.0, -98.0], total_margin_reported=[-99.0, -98.0]),   # PH 2018-2021
               # </PH guide plant>
               # <TT guide plant>
               "TT": dict(also_sources=[], quotes=["PLANTED"], also_quotes={}, eps_note="PLANTED", fy_growth=[-50, -40], fy_growth_note="PLANTED",
                          fy_revenue_b=[0.1, 0.2], trane_revenue_b=0.01, op_margin_step_bp=[-999, -998], op_margin_guide=None, op_margin_scope="PLANTED",
                          q_guide={"quarter": "Q4 2099", "growth": [-60, -50], "basis": "PLANTED"}),
               # </TT guide plant>
               # <GEV guide plant>
               # </GEV guide plant>
               # <BA guide plant>
               "BA": dict(rev_guide_usd_b=[0.1, 0.2], eps_guide=[0.01, 0.02], eps_words="PLANTED", rev_words="PLANTED", cfo_words="PLANTED",
                          deliv_words="PLANTED", note="PLANTED", rev_base_usd_b=0.01, rev_base_note="PLANTED"),
               # </BA guide plant>
               # <ETN guide plant>
               "ETN": dict(eps_guide=[0.01, 0.02], eps_note="PLANTED", op_eps_guide=[0.03, 0.04], markets=[-50, -40], outgrow_m=9999, outgrow_base_m=10.0,
                           reported=[-60, -50], quote="PLANTED"),
               # </ETN guide plant>
               # <RTX guide plant>
               # </RTX guide plant>
               # <SIE guide plant>
               "SIE": dict(words="PLANTED", income_growth=-99.0, income_base_m=1.0, income_quote="PLANTED"),
               # </SIE guide plant>
               # <SU guide plant>
               # </SU guide plant>
               # <AIR guide plant>
               # </AIR guide plant>
               # <RHM guide plant>
               "RHM": dict(doc="PLANTED", words="PLANTED", sales_b=0.01, sales_growth=-99.0, sales_quote="PLANTED", sales_word="PLANTED", op_margin=99.0, op_margin_quote="PLANTED"),
               # </RHM guide plant>
               # <ORLY guide plant>
               "ORLY": dict(eps_guide_note="PLANTED", eps_guide_gaap=[0.1, 0.2], fy_words="PLANTED", rev_guide_usd_b=[0.01, 0.02], op_margin_guide_pct=[1.0, 2.0],
                            gross_margin_guide_pct=[1.0, 2.0], quotes=["PLANTED"]),
               # </ORLY guide plant>
               # <ADS guide plant>
               # </ADS guide plant>
               # <MBG guide plant>
               "MBG": dict(words="PLANTED", doc="PLANTED", revenue_b=0.01, revenue_growth=-99.0, revenue_quote="PLANTED"),   # (MBG 2008-2009)
               # </MBG guide plant>
               # <LRCX guide plant>
               "LRCX": dict(doc="PLANTED", quarter="Q2 FY99", words="PLANTED"),
               # </LRCX guide plant>
               # <ORCL guide plant>
               # </ORCL guide plant>
               # <PANW guide plant>
               # </PANW guide plant>
               # <SAP guide plant>
               "SAP": dict(words="PLANTED", growth=[-99.0, -98.0], growth_quote="PLANTED", margin=[1.0, 2.0], margin_quote="PLANTED", margin_base=99.0,
                           margin_base_note="PLANTED", margin_item_pp=0.0, reading="PLANTED"),
               # </SAP guide plant>
               # <CSCO guide plant>
               "CSCO": dict(quarter="Q9 FY99", words="PLANTED"),   # (CSCO 2008-2009) words only; numeric fields are refused
               # </CSCO guide plant>
               # <NOW guide plant>
               "NOW": dict(rev_k=[1.0, 2.0], cc_growth_pct=[-99.0, -98.0], quote="PLANTED", fy_rev_k=[1.0, 2.0], fy_quote="PLANTED",
                           q_gaap_margin_pct=[-99.0], fy_gaap_margin_pct=[99.0], line="PLANTED", sub_k=[1.0, 2.0], year_ago_sub_k=99999.0,
                           stated_growth_pct=[-99.0, -98.0], cc_basis="PLANTED", fy_sub_k=[1.0, 2.0], fy_year_ago_sub_k=99999.0),
               # </NOW guide plant>
               # <INTU guide plant>
               "INTU": dict(quarter="Q9 FY99", level_stated=True, level_m=[0.5, 0.6], prior_label="PLANTED", prior_sales_m=1,
                            prior_source="IN1", prior_row="PLANTED", yoy_pct=[-99, -98], quote="PLANTED", growth_quote="PLANTED",
                            display="PLANTED", note="PLANTED", rev_guide_m=[1.0, 2.0], rev_quote="PLANTED",
                            op_margin_guide_pct=[-99.0, -98.0], margin_row="PLANTED", op_income_guide_m=[-2.0, -1.0],
                            op_income_quote="PLANTED", eps_quote="PLANTED", eps_guide_note="PLANTED", eps_non_gaap="PLANTED",
                            eps_adjustments="PLANTED",
                            prior_basis="PLANTED"),   # (INTU 2010-2013) the year-ago quarter's basis
               # </INTU guide plant>
               # <QCOM guide plant>
               # </QCOM guide plant>
               # <TXN guide plant>
               # </TXN guide plant>
               # <PLTR guide plant>
               # </PLTR guide plant>
               # <MRVL guide plant>
               # </MRVL guide plant>
               # <ASML guide plant>
               # </ASML guide plant>
               "DVN": dict(display="PLANTED", unused="PLANTED"),
               "COP": dict(display="PLANTED", unused="PLANTED", q=None),
               "ETR": dict(eps_lo=0.01, eps_hi=0.02, display="PLANTED", basis="PLANTED"),
               "D": dict(eps_lo=0.01, eps_hi=0.02, display="PLANTED", basis="PLANTED"),
               "DTE": dict(eps_lo=0.01, eps_hi=0.02, display="PLANTED", basis="PLANTED"),
               "DUK": dict(eps_lo=0.01, eps_hi=0.02, display="PLANTED", basis="PLANTED"),
               "KMI": dict(display="PLANTED", rev_none=True),
               "CVX": dict(production_quote="PLANTED", note="PLANTED"),
               "XOM": dict(production_quote="PLANTED", note="PLANTED"),
               "F": dict(quote="PLANTED", note="PLANTED"),
               "WMT": dict(eps_guide_note="PLANTED", fy_words="PLANTED", rev_guide_note="PLANTED", rev_basis="PLANTED", rev_words="PLANTED",
                           rev_reported=[-50, -40], rev_currency_m=-99999, rev_prior_m=1,
                           q_guide={"quarter": "Q4 FY99", "sales": [-40, -30], "comps": [-50, -40], "eps": [0.1, 0.2],
                                    "sales_basis": "PLANTED", "sales_reported": [-50, -40], "currency_m": -99999, "prior_m": 1}),
               "MAR": dict(note="PLANTED", words="PLANTED", fy_display="PLANTED", eps_guide_note="PLANTED",
                           fy_fees={"level_m": [1, 2], "pct": [-60, -50], "prior_m": 1, "prior_label": "PLANTED", "prior_source": "MA1"},
                           q_guide={"quarter": "Q4 2099", "fees_m": [1, 2], "fees_pct": [-60, -50], "prior_m": 1, "prior_label": "PLANTED",
                                    "prior_source": "MA1", "eps": [0.1, 0.2], "revpar": "PLANTED"}),
               "RCL": dict(note="PLANTED", fy_display="PLANTED", eps_guide_note="PLANTED", fy_rev={"ny": [-50, -40], "ny_cc": [-50, -40], "capacity": -50.0},
                           q_guide={"quarter": "Q4 2099", "ny": [-50, -40], "ny_cc": [-50, -40], "capacity": -50.0, "eps": [0.1, 0.2]}),
               "PFE": dict(rev_guide_usd_b=[0.1, 0.2], eps_adj=[0.1, 0.2], rev_label="PLANTED", note="PLANTED"),
               "BMY": dict(eps_adj=[0.1, 0.2], rev_words="PLANTED", note="PLANTED", rev_guide_usd_b=[0.1, 0.2], rev_guide_pct=[-50, -40],
                           rev_label="PLANTED", adj_why="PLANTED"),
               "CMCSA": dict(rev_guide_pct=[-50, -40], rev_words="PLANTED", rev_label="PLANTED", note="PLANTED"),
               "LLY": dict(eps_adj=[0.1, 0.2], rev_words="PLANTED", note="PLANTED", rev_guide_usd_b=[0.1, 0.2], rev_label="PLANTED",
                           adj_why="PLANTED"),                               # the dollar range and adj_why (LLY 2010-2013)
               "ABT": dict(eps_adj=[0.1, 0.2], eps_quote="PLANTED", eps_adj_quote="PLANTED", adj_why="PLANTED", note="PLANTED"),
               "MRK": dict(eps_adj=[0.1, 0.2], eps_quote="PLANTED", eps_adj_quote="PLANTED"),
               "AMGN": dict(eps_adj=[0.1, 0.2], rev_guide_usd_b=[0.1, 0.2], rev_label="PLANTED", rev_quote="PLANTED", note="PLANTED"),
               "JNJ": dict(eps_adj=[0.1, 0.2], adj_quote="PLANTED", note="PLANTED", rev_guide_usd_b=[0.1, 0.2],
                           rev_lc_pct=[-99.0, -98.0], rev_label="PLANTED", rev_quote="PLANTED"),   # (JNJ 2014-2017) the sales guides
               "BSX": dict(eps_adj=[0.1, 0.2], rev_guide_usd_b=[0.1, 0.2], quote="PLANTED"),
               "AZN": dict(eps_adj=[0.1, 0.2], adj_quote="PLANTED", adj_measure="PLANTED", note="PLANTED", rev_lc_pct=[-99.0, -98.0],
                           rev_label="PLANTED", rev_quote="PLANTED"),
               "CTVA": dict(rev_guide_m=[1, 2], rev_guide_note="PLANTED", display="PLANTED", release_time="PLANTED before the open"),
               "NVDA": dict(quarter="Q9 FY99", seq_pct=[-50, -40], base_quarter="PLANTED", base_sales_m=1, level_m=[0.5, 0.6],
                            prior_label="PLANTED", prior_sales_m=1, prior_source="NV1", yoy_pct=[-50, -40], quote="PLANTED",
                            display="PLANTED", level_stated=True, level_center_m=0.55, level_pm_pct=9.0),
               "INTC": dict(quarter="Q9 2099", level_stated=True, level_m=[0.5, 0.6], prior_label="PLANTED", prior_sales_m=1,
                            prior_source="IC1", yoy_pct=[-50, -40], quote="PLANTED", display="PLANTED"),   # (INTC 2008-2009)
               "SBUX": dict(rev_guide_pct=[-99.0, -98.0], rev_quote="PLANTED", eps_quote="PLANTED", eps_basis="PLANTED", note="PLANTED"),
               "ADBE": dict(quarter="Q9 FY99", level_stated=True, level_m=[0.5, 0.6], prior_label="PLANTED", prior_sales_m=1,
                            prior_source="AD1", prior_row="PLANTED", yoy_pct=[-99, -98], quote="PLANTED", display="PLANTED", note="PLANTED",
                            rev_guide_pct=[-99, -98], rev_quote="PLANTED", op_margin_guide_pct=[-99.0, -98.0], margin_quote="PLANTED",
                            margin_row="PLANTED", eps_quote="PLANTED", eps_guide_note="PLANTED", eps_non_gaap="PLANTED"),
               "CRM": dict(quarter="Q9 FY99", level_stated=True, level_m=[0.5, 0.6], prior_label="PLANTED", prior_sales_m=1,
                           prior_source="CR1", prior_row="PLANTED", yoy_pct=[-99, -98], quote="PLANTED", rev_guide_usd_b=[0.1, 0.2],
                           rev_quote="PLANTED", eps_quote="PLANTED", eps_guide_note="PLANTED", note="PLANTED", display="PLANTED",
                           eps_ex_item={"eps": [0.01, 0.02], "quote": "PLANTED"},
                           op_margin_guide_pct=[-99.0, -98.0], margin_quote="PLANTED"),     # the GAAP margin guide (CRM 2022-2026)
               "NFLX": dict(rev_guide_usd_b=[0.01, 0.02], rev_quote="PLANTED", eps_quote="PLANTED", eps_guide_note="PLANTED",
                            note="PLANTED", display="PLANTED"),
               "LMT": dict(rev_guide_usd_b=[0.1, 0.2], segop_guide_usd_b=[0.1, 0.2], cfo_words="PLANTED", note="PLANTED",
                           eps_label="PLANTED", rev_base_usd_b=0.01, rev_base_label="PLANTED"),   # the stated base (LMT 2018-2021)
               "SPGI": dict(eps_growth=[-99, -98], eps_growth_base=0.01, eps_growth_base_note="PLANTED", eps_guide_note="PLANTED",
                            rev_guide_pct=[-50, -40], seg_words="PLANTED", rev_words="PLANTED", words="PLANTED", note="PLANTED",
                            eps_guide_amort=[0.01, 0.02], eps_guide_amort_note="PLANTED",   # (SPGI 2014-2017)
                            op_margin_guide=[1, 2], op_margin_base=99.0, op_margin_base_note="PLANTED",   # (SPGI 2018-2021)
                            quotes=["PLANTED"]),
               "ELV": dict(eps_guide_note="PLANTED", eps_gaap=[0.01, 0.02], rev_guide_usd_b=[0.1, 0.2], rev_label="PLANTED",
                           quotes=["PLANTED"], note="PLANTED"),
               "UNH": dict(eps_guide_note="PLANTED", eps_gaap=[0.01, 0.02], rev_guide_usd_b=[0.1, 0.2], rev_label="PLANTED",
                           op_margin_guide=[-50.0, -49.0], op_margin_note="PLANTED", quotes=["PLANTED"], note="PLANTED"),
               "CB": dict(eps_guide_note="PLANTED", eps_guide_operating=[0.01, 0.02], eps_guide_operating_note="PLANTED",
                          npe_guide_pc=[-50, -40], npe_guide_cons=[-50, -40], words="PLANTED", quotes=["PLANTED"], note="PLANTED"),
               "ECL": dict(eps_guide_note="PLANTED", rev_words="PLANTED", q_components="PLANTED", quote="PLANTED", no_guide_quote="PLANTED",
                           q_eps="PLANTED", fy_organic=[-50, -40], fy_organic_quote="PLANTED", fy_reported=[-50, -40],      # (ECL 2022-2026)
                           fy_reported_quote="PLANTED", q_organic=[-50, -40], q_organic_quote="PLANTED", q_organic_period="PLANTED",
                           margin_pct=[-50, -49], margin_quote="PLANTED"),
               "MMM": dict(eps_guide_note="PLANTED", eps_bound="PLANTED", rev_guide_lc=[-50, -40], rev_note="PLANTED",
                           op_margin_guide=[-50.0, -49.0], fx_guide=[-50, -40], margin_words="PLANTED", quote="PLANTED",
                           # (MMM 2010-2013) the later guides' new fields
                           op_margin_note="PLANTED", op_margin_bound="PLANTED", eps_words="PLANTED", acq_guide=[-50, -40],
                           q_sales_note="PLANTED", rev_words="PLANTED"),
               "LIN": dict(eps_guide_note="PLANTED", rev_guide_pct=[-50, -40], rev_note="PLANTED", quote="PLANTED",
                           q_eps_guide={"quarter": "Q4 2099", "range": [0.01, 0.02]}),
               "AXP": dict(kind="eps_range", eps_lo=0.1, eps_hi=0.2, note="PLANTED"),
               "TMO": dict(rev_growth=[-50, -40], rev_guide_usd_b=[0.01, 0.02], rev_basis="PLANTED", eps_adj=[0.01, 0.02],
                           adj_note="PLANTED", adj_only_quote="PLANTED", quote="PLANTED",
                           core_organic=[-50, -40]),                     # (TMO 2022-2026) a Core organic growth figure, display
               "DHR": dict(rev_growth=[-50, -40], eps_adj=[0.01, 0.02], quote="PLANTED"),   # DHR has no guide: refused if public
               # (DHR 2010-2013: the fiscal-year EPS ranges are encoded; the DHR block below plants them in that encoding)
               "ISRG": dict(rev_growth=[-50, -40], rev_basis="PLANTED", quote="PLANTED", call_note="PLANTED"),
               "SYK": dict(eps_guide_note="PLANTED", eps_quote="PLANTED", rev_guide_cc=[-50, -40], rev_quote="PLANTED",
                           fx_guide=[-50, -40], fx_quote="PLANTED", prelim_quote="PLANTED", rev_note="PLANTED",
                           # (SYK 2010-2013) EPS words with a bound, and the organic basis of a sales range
                           eps_words="PLANTED", eps_words_note="PLANTED", bound_quote="PLANTED", rev_basis="PLANTED",
                           # (SYK 2014-2017) the amortization-basis range, a distorted reported range and currency words
                           eps_guide_amort=[0.01, 0.02], eps_guide_amort_note="PLANTED", eps_guide_amort_quote="PLANTED",
                           eps_distorted_quote="PLANTED", eps_distorted_note="PLANTED", fx_words_quote="PLANTED",
                           # (SYK 2018-2021) a withdrawal, and a range stated from an earlier base year
                           withdrawn=True, withdrawn_note="PLANTED", withdrawn_quote="PLANTED", rev_stated=[-50, -40],
                           rev_base_pct=-99.0, rev_base_note="PLANTED",
                           # (SYK 2022-2026) an acquisition's sales beside the organic range (text only)
                           acq_quote="PLANTED", acq_note="PLANTED"),
               "CAT": dict(rev_guide_usd_b=[0.1, 0.2], rev_guide_pct=[-50, -40], rev_growth_base_b=0.01, rev_growth_base_note="PLANTED",
                           eps_growth=[-99, -98], eps_growth_base=0.01, eps_growth_base_note="PLANTED", eps_guide_note="PLANTED",
                           rev_words="PLANTED", note="PLANTED"),
               "SHW": dict(fy_words="PLANTED", note="PLANTED",
                           q_guide={"quarter": "Q4 2099", "sales": [-40, -30], "eps": [0.1, 0.2], "words": "PLANTED"}),
               "MSFT": dict(rev_guide_usd_b=[0.1, 0.2], op_income_guide_usd_b=[0.1, 0.2], note="PLANTED", opex_guide_usd_b=[0.1, 0.2],
                            q_guide={"quarter": "Q4 FY99", "sales_usd_b": [0.1, 0.2], "op_income_usd_b": [0.1, 0.2], "eps": [0.1, 0.2],
                                     "eps_words": "PLANTED", "prior_sales_b": 99.0, "prior_source": "MS1", "prior_label": "PLANTED"})}.get(TICKER, {})

git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, check=True).stdout
if git("status", "--porcelain", "retro/facts", OUTDIR).strip():
    sys.exit("commit first: the fact sheet or the archive has uncommitted changes")

later = (dt.date.fromisoformat(cutoff) + dt.timedelta(days=10)).isoformat()
if TICKER == "VRTX":   # the gate's test (the MRNA encoding; retro/README.md, "VRTX"): in memory, a later 10-K vintage and a later Q4 release's
                       # year (positive, with a clean one-off test), a later interim, listing, no-dividend statement and split, and a later
                       # test that clears 2011; every weekly date before CUTOFF must keep its exact refusal, and the planted vintage must
                       # change the gate's result on every date after it until a real later vintage or Q4 release replaces it. The planted
                       # years are losses where the real facts pass the dates after the plant ("VRTX 2014-2021"), so that the control sees it
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_vrtx
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    vrtx, spx = build_vrtx.trading_days("VRTX"), build_vrtx.trading_days("^GSPC")
    g = lambda d, f: build_vrtx.gate(d, f, {k: c for k, c in vrtx.items() if k <= d})
    probe = [d for d in sorted(spx) if d >= later][:1]
    sign = -1 if probe and not g(probe[0], f0) else 1
    yr = lambda y: {"issuer": "PLANTED", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": 0.01,
                    "net_income_m": 99.99, "eps_diluted": 99.99 * sign, "diluted_shares_m": 1.0, "source": "PLANTED"}
    test = lambda y: {"published": later, "source": "PLANTED", "fy": y, "income_m": 99.99, "eps_diluted": 99.99, "lines": [],
                      "one_off_adjustment_m": 0, "income_without_m": 99.99, "distorted": False, "figure_without_published": None}
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99", "periods": {"2099": yr(2099)}})
    f1["q4_actuals"].append({"published": later, "source": "PLANTED", "fy": 2098, "period": yr(2098)})
    f1["one_off_tests"] += [test(2098), test(2099), test(2011)]
    f1["interims"].append({"published": later, "source": "PLANTED", "fy": 2097, "q": 3, "months": 9, "quarter_eps_diluted": 99.99,
                           "ytd_eps_diluted": 99.99, "prior_ytd_eps_diluted": -99.99})
    for k in ("listings", "no_dividend", "splits"):
        f1[k].append({"published": later, "source": "PLANTED", "quote": "PLANTED"})
    ew = lambda r0, r1: build_vrtx.all_weeks(r0, r1, spx, f0["prints"])
    before = ew("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat())
    nxt = min([v["published"] for v in f0["history_vintages"] + f0["q4_actuals"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in ew(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat())
             if d < nxt]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or not after or len(moved) != len(after)
    # ("VRTX 2014-2021") the built models: on disk, every kind of fact the builder reads planted after the cutoff with absurd values, and
    # every price of VRTX and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild byte for byte
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f1)
        f["splits"] = f0["splits"]     # main() asserts Yahoo's split record against the sheet: the planted split stays in the test above
        src = f0["prints"][0]["source"]
        last = copy.deepcopy(next(p for p in f0["prints"] if "product_pct" in p))
        last.update(published=later, source=src, release=later, release_time="PLANTED (after the close)", quarter="Q9 2099", fy=2099, q=4,
                    sales_b=0.001, sales_pct=0.0, product_pct=0.0, rd_pct=0.0, opex_gap_pp=0.0, pretax_margin=100.0, pretax_margin_bp=0.0,
                    next_print="PLANTED", raw={k: 1.0 for k in last["raw"]},
                    fy_actual={"fy": 2099, "eps_gaap": 0.01, "revenue_m": 0.01, "product_m": 0.01, "pretax_m": 0.01, "net_income_m": 0.01,
                               "diluted_shares_m": 1.0, "revenue_usd_b": 0.01, "pretax_margin": 100.0, "sales_growth": 0.0,
                               "groups": [["PLANTED", 1, -99], ["PLANTED", 1, -99]], "distorted": False, "excluded_note": "PLANTED"})
        f["prints"].append(last)
        # ("VRTX 2008-2013") the 2012-2013 models read their own print and vintage fields: planted too
        p12 = copy.deepcopy(next(p for p in f0["prints"] if "other_pct" in p))
        p12.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q8 2099", fy=2099, next_print="PLANTED",
                   raw={k: 1.0 for k in p12["raw"]}, fy_actual={"fy": 2099, "eps_gaap": 0.01})
        f["prints"].append(p12)
        f["history_vintages"].append({**f["history_vintages"][-1], "last_reported": 2098, "competition_quote": "PLANTED", "season_quote": "PLANTED"})
        f["history_vintages"][-1].update(source=src, history_start=1999, eps_normalized={"2099": 0.01}, eps_excluded={"2098": "PLANTED"},
                                         revenue_usd_b={"2099": 0.01}, product_usd_b={"2099": 0.01}, diluted_shares_m={"2099": 1.0},
                                         groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", no_dividend_quote="PLANTED", check_year=2099,
                                         check_net_margin=-99.0, prev_fy_pretax_margin=-99.0, prev_fy_sales_growth=-99.0)
        # a guide for every fiscal year a model can be in, and a test that distorts every kept year
        f["guides"] += [{"published": later, "source": src, "fy": y, "quote": "PLANTED", "field": n == 0, "kind": "fy", "basis": "product_sales",
                         "usd_b": [0.1, 0.2], "why": "PLANTED"} for y in range(2012, 2028) for n in (0, 1)]
        f["one_off_tests"] += [{**test(y), "distorted": True} for y in (2011, *range(2017, 2027))]
        f["events"] += [{"published": later, "source": src, "kind": k, "quote": "PLANTED", "note": "PLANTED"} for k in ("credit", "buyback")]
        # ("VRTX 2022-2026") the end of every credit agreement, and theme words in the planted vintage
        f["events"].append({"published": later, "source": src, "kind": "credit_end", "quote": "PLANTED", "note": "PLANTED", "ends_on": "2018-01-01",
                            "ends": [e["quote"] for e in f0["events"] if e["kind"] == "credit"]})
        f["history_vintages"][-1]["theme_words"] = {"GENAI": "PLANTED", "GLP1": "PLANTED"}
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "MRNA":   # the gate's test (the CHTR and FANG encoding; retro/README.md, "MRNA"): in memory, a later 10-K vintage, a later Q4
                       # release's year, a later interim, a later listing and a later no-dividend statement; the planted vintage's years are
                       # positive where the real facts refuse the dates after the plant and losses where they pass them ("MRNA 2022-2026"), so
                       # that the control sees it; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage
                       # must change the gate's result on the dates after it until a real later vintage replaces it
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_mrna
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    mrna, spx = build_mrna.trading_days("MRNA"), build_mrna.trading_days("^GSPC")
    g = lambda d, f: build_mrna.gate(d, f, {k: c for k, c in mrna.items() if k <= d})
    probe = [d for d in sorted(spx) if d >= later][:1]
    sign = -1 if probe and not g(probe[0], f0) else 1
    yr = lambda y: {"issuer": "PLANTED", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": 0.01,
                    "net_income_m": 99.99, "eps_diluted": 99.99 * sign, "diluted_shares_m": 1.0, "eps_pro_forma": None}
    vs = [v for v in f0["history_vintages"] if v["published"] <= later]
    years = ({k: yr(k) for k in max(vs, key=lambda v: v["published"])["periods"] if k.isdigit()} if vs else {}) | \
        {str(a["fy"]): yr(a["fy"]) for a in f0["q4_actuals"] if a["published"] <= later}
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99",
                                   "periods": {**years, "2099": yr(2099)}})
    f1["q4_actuals"].append({"published": later, "source": "PLANTED", "fy": 2098, "period": yr(2098)})
    f1["interims"].append({"published": later, "source": "PLANTED", "fy": 2097, "q": 3, "months": 9, "quarter_eps_diluted": 99.99,
                           "ytd_eps_diluted": 99.99, "prior_ytd_eps_diluted": -99.99})
    f1["listings"].append({"published": later, "source": "PLANTED", "kind": "listing", "issuer": "PLANTED", "exchange": "PLANTED",
                           "symbol": "PLANTED", "quote": "PLANTED"})
    f1["no_dividend"].append({"published": later, "source": "PLANTED", "quote": "PLANTED"})
    before = build_mrna.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    # the control window ends at the next real 10-K vintage or Q4 release's year, either of which replaces the plant ("MRNA 2022-2026")
    nxt = min([v["published"] for v in f0["history_vintages"] + f0["q4_actuals"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in build_mrna.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d < nxt]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or not after or len(moved) != len(after)
    # (2022-2026, retro/README.md, "MRNA 2022-2026") the built models: on disk, every kind of fact the builder reads planted after the
    # cutoff with absurd values (a print with a full year, a 10-K vintage with its model fields, a guide with a field and one without,
    # an event, a listing, a no-dividend statement), and every price of MRNA and the S&P 500 from the cutoff on times 10; every model
    # dated before the cutoff must rebuild byte for byte with no planted text
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        raw = {k: 1.0 for k in last["raw"]}
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q9 2099", fy=2099, q=4,
                    sales_b=0.001, sales_pct=0.0, other_pct=None, rd_pct=0.0, opex_gap_pp=0.0, pretax_margin=100.0, pretax_margin_bp=0.0,
                    next_print="PLANTED", raw=raw,
                    fy_actual={"fy": 2099, "eps_gaap": 0.01, "revenue_m": 0.01, "product_m": 0.01, "diluted_shares_m": 1.0,
                               "pretax_m": 0.01, "tax_m": 0.0, "net_income_m": 0.01, "rd_m": 1.0, "sga_m": 1.0, "revenue_usd_b": 0.0,
                               "pretax_margin": 100.0, "sales_growth": 0.0,
                               "one_off_test": {"fy": 2099, "pretax_m": 0.01, "listed_charges_m": 0.0, "listed_benefits_m": 0.0,
                                                "eps_gaap": 0.01, "loss": False, "distorted": False, "kept": True, "source": "PLANTED"}})
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff and "eps_normalized" in x),
                              key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99")
        for k in v["periods"]:
            v["periods"][k].update(eps_diluted=0.01, revenue_m=0.01)
        v.update(eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                 product_usd_b={k: 0.01 for k in v["product_usd_b"]}, diluted_shares_m={k: 1.0 for k in v["diluted_shares_m"]},
                 groups=[["PLANTED", 1, -99], ["PLANTED", 1, -99]],
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "no_dividend_quote", "ai_quote", "season_quote",
                                            "groups_basis")},
                 **{k: -99.0 for k in ("prev_fy_pretax_margin", "check_pretax_margin", "tax_rate")})
        f["history_vintages"].append(v)
        f["guides"].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED", "field": True, "kind": "fy",
                            "basis": "revenue", "usd_b": [0.1, 0.2]})
        f["guides"].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED", "field": False, "why": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "kind": "debt", "quote": "PLANTED", "note": "PLANTED"})
        f["listings"].append({"published": later, "source": last["source"], "kind": "listing", "issuer": "PLANTED", "quote": "PLANTED"})
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "CEG":    # (retro/README.md, "CEG") the gate's test (the MRNA encoding): in memory, a later 10-K vintage, a later Q4 release's
                       # year, a later interim, a later listing fact and a later corporate-history sentence; the planted vintage's years are
                       # positive where the real facts refuse the dates after the plant and losses where they pass them ("CEG 2024-2026", the
                       # MRNA 2022-2026 encoding), so that the control sees it; every weekly date before CUTOFF must keep its exact refusal or
                       # pass, and the planted vintage must change the gate's result on every weekly date after it until a real later vintage
                       # or Q4 release's year replaces it
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_ceg
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    cegp, spx = build_ceg.trading_days("CEG"), build_ceg.trading_days("^GSPC")
    g = lambda d, f: build_ceg.gate(d, f, {k: c for k, c in cegp.items() if k <= d})
    probe = [d for d in sorted(spx) if d >= later][:1]
    sign = -1 if probe and not g(probe[0], f0) else 1
    yr = lambda y: {"issuer": "PLANTED", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": 0.01,
                    "net_income_m": 99.99, "net_income_basis": "PLANTED", "eps_diluted": 99.99 * sign, "eps_pro_forma": None}
    vs = [v for v in f0["history_vintages"] if v["published"] <= later]
    years = ({k: yr(k) for k in max(vs, key=lambda v: v["published"])["periods"] if k.isdigit()} if vs else {}) | \
        {str(a["fy"]): yr(a["fy"]) for a in f0["q4_actuals"] if a["published"] <= later}
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99",
                                   "periods": {**years, "2099": yr(2099)}})
    f1["q4_actuals"].append({"published": later, "source": "PLANTED", "fy": 2098, "period": yr(2098)})
    f1["interims"].append({"published": later, "source": "PLANTED", "fy": 2097, "q": 3, "months": 9, "quarter_eps_diluted": 99.99,
                           "prior_quarter_eps_diluted": -99.99, "ytd_eps_diluted": 99.99, "prior_ytd_eps_diluted": -99.99})
    f1["listings"].append({"published": later, "source": "PLANTED", "kind": "listing", "issuer": "PLANTED", "exchange": "PLANTED",
                           "symbol": "PLANTED", "quote": "PLANTED"})
    f1["corporate_history"].append({"published": later, "source": "PLANTED", "quote": "PLANTED"})
    before = build_ceg.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    nxt = min([v["published"] for v in f0["history_vintages"] + f0["q4_actuals"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in build_ceg.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d < nxt]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or not after or len(moved) != len(after)
    # (2024-2026, retro/README.md, "CEG 2024-2026") the built models: on disk, every kind of fact the builder reads planted after the
    # cutoff with absurd values (a print with a full year, a 10-K vintage with its model fields, a guide, a dividend, an event and a
    # listing), and every price of CEG and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild
    # byte for byte with no planted text
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        raw = {k: 1.0 for k in last["raw"]}
        last.update(published=later, release=later, release_time="before the open", quarter="Q4 2099", fy=2099, q=4, source="PLANTED",
                    sales_b=0.001, sales_pct=0.0, gen_pct=0.0, om_pct=0.0, margin=100.0, margin_prior=100.0, margin_bp=0.0,
                    pretax_margin=100.0, pretax_margin_bp=0.0, next_print="PLANTED", raw=raw,
                    fy_actual={"fy": 2099, "fy_label": "FY99", "eps_gaap": 0.01, "revenue_m": 0.01, "revenue_usd_b": 0.0,
                               "diluted_shares_m": 1.0, "margin": -99.0, "check_pretax_margin": -99.0, "tax_rate": 0.9, "gwh": 1.0,
                               "gwh_prior": 1.0, "gen_pct": 0.0, "pretax_m": 0.01, "tax_m": 0.0,
                               "one_off_test": {"basis": "PLANTED", "items": [], "listed_charges_m": 0.0, "listed_benefits_m": 0.0,
                                                "net_income_m": 0.01, "income_without_m": 0.01, "loss": False, "distorted": False,
                                                "kept": True}})
        f["prints"].append(last)
        f["sources"]["PLANTED"] = {"published": later, "filed": "PLANTED", "accession": "PLANTED", "title": "PLANTED", "url": "PLANTED",
                                   "supports": "PLANTED"}
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff and "eps_normalized" in x),
                              key=lambda x: x["published"]))
        v.update(published=later, source="PLANTED", fy_label="FY99")
        for k in v["periods"]:
            v["periods"][k].update(eps_diluted=0.01, revenue_m=0.01)
        v.update(eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                 diluted_shares_m={k: 1.0 for k in v["diluted_shares_m"]}, groups=[["PLANTED", 1, -99], ["PLANTED", 1, -99]],
                 theme_reads={k: "PLANTED" for k in v["theme_reads"]},
                 **{k: "PLANTED" for k in ("normalization", "shares_note", "why", "groups_basis", "business_line", "dividend_note",
                                            "prev_fy_margin_note", "check_pretax_note", "tax_note")},
                 **{k: -99.0 for k in ("prev_fy_margin", "check_pretax_margin", "tax_rate", "prev_fy_sales_growth", "prev_fy_gen_pct",
                                       "cash_b", "dividend_annual")})
        f["history_vintages"].append(v)
        f["guides"].append({"fy": 2099, "published": later, "source": "PLANTED", "doc": "PLANTED", "eps_lo": 0.1, "eps_hi": 0.2,
                            "display": "PLANTED", "basis": "PLANTED", "unused": "PLANTED"})
        f["dividends"].append({"published": later, "source": "PLANTED", "quarterly": 9.99, "note": "PLANTED"})
        f["events"].append({"published": later, "source": "PLANTED", "kind": "acquisition_closed", "quote": "PLANTED", "note": "PLANTED"})
        f["listings"].append({"published": later, "source": "PLANTED", "kind": "listing", "issuer": "PLANTED", "exchange": "PLANTED",
                              "symbol": "PLANTED", "effective": later, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *[d for d in built if d >= build_ceg.MODEL_FROM]], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)

if TICKER == "VST":    # (retro/README.md, "VST", "VST 2020-2023", "VST 2024-2026") the gate's test (the MRNA encoding): in memory, a later history vintage whose
                       # every period is a full year of Vistra Energy's own shares, a later Q4 release's year, a later interim, a later pro
                       # forma figure, a later listing and a later dividend record; the planted years are positive where the real facts
                       # refuse the dates after the plant and losses where they pass them, so that the control sees it; every weekly date
                       # before CUTOFF must keep its exact refusal or pass, and the planted vintage must change the gate's result on the
                       # dates after it until a real later vintage or Q4 year replaces it
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_vst
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    vstp, spx = build_vst.trading_days("VST"), build_vst.trading_days("^GSPC")
    g = lambda d, f: build_vst.gate(d, f, {k: c for k, c in vstp.items() if k <= d})
    probe = [d for d in sorted(spx) if d >= later][:1]
    sign = -1 if probe and not g(probe[0], f0) else 1
    yr = lambda y: {"issuer": build_vst.ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": 0.01,
                    "net_income_m": 99.99, "eps_diluted": 99.99 * sign, "diluted_shares_m": 1.0, "eps_pro_forma": 99.99}
    vs = [v for v in f0["history_vintages"] if v["published"] <= later]
    years = ({k: yr(k) for k in max(vs, key=lambda v: v["published"])["periods"] if k.isdigit()} if vs else {}) | \
        {str(x["fy"]): yr(x["fy"]) for x in f0["q4_actuals"] if x["published"] <= later}
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99",
                                   "periods": {**years, "2098": yr(2098), "2099": yr(2099)}})
    f1["q4_actuals"].append({"published": later, "source": "PLANTED", "fy": 2097, "period": yr(2097)})
    f1["interims"].append({"published": later, "source": "PLANTED", "fy": 2096, "q": 3, "months": 9, "quarter_eps_diluted": 99.99,
                           "ytd_eps_diluted": 99.99, "prior_ytd_eps_diluted": -99.99})
    f1["pro_forma"].append({"published": later, "source": "PLANTED", "period": "PLANTED", "eps_pro_forma": 99.99, "row": "PLANTED"})
    f1["listings"].append({"published": later, "source": "PLANTED", "kind": "listing", "issuer": "PLANTED", "exchange": "PLANTED",
                           "symbol": "PLANTED", "quote": "PLANTED"})
    f1["dividend_record"].append({"published": later, "source": "PLANTED", "kind": "declared", "quote": "PLANTED", "quarterly": 9.99})
    before = build_vst.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    nxt = min([v["published"] for v in f0["history_vintages"] + f0["q4_actuals"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in build_vst.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d < nxt and d in vstp]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or not after or len(moved) != len(after)
    # (2020-2023, retro/README.md, "VST 2020-2023") the built models: on disk, every kind of fact the builder reads planted after the
    # cutoff with absurd values (a print, a 10-K vintage with its model fields, an earnings guide, guide words, a dividend, an event, a
    # company name), and every price of VST and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must
    # rebuild byte for byte with no planted text
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        raw = {k: (1.0 if not isinstance(v, (dict, list)) else v) for k, v in last["raw"].items()}
        raw.update(retail_prior_m=2.0, ongoing_prior_m=5.0, ongoing_m=3.0, eps_q=None, eps_q_prior=None)
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q1 2099", fy=2099, q=1,
                    source="PLANTED", filing_source="PLANTED", raw=raw, next_print="PLANTED")
        last.pop("figures_note", None)
        last.update(sales_b=0.001, sales_pct=0.0, retail_pct=-50.0, gen_pct=-33.3, op_margin=100.0, op_margin_bp=0.0, pretax_margin=100.0,
                    pretax_margin_bp=0.0)
        f["prints"].append(last)
        f["sources"]["PLANTED"] = {"published": later, "filed": "PLANTED (before the open)", "accession": "PLANTED", "title": "PLANTED",
                                   "url": "PLANTED", "supports": "PLANTED"}
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff and "eps_normalized" in x),
                              key=lambda x: x["published"]))
        v.update(published=later, source="PLANTED", fy_label="FY99")
        for k in v["periods"]:
            v["periods"][k].update(eps_diluted=0.01, revenue_m=0.01)
        v.update(eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                 diluted_shares_m={k: 1.0 for k in v["diluted_shares_m"]}, groups=[["PLANTED", 1, -99], ["PLANTED", 1, -99]],
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "groups_basis", "history_start_note",
                                            "countercyclical_quote", "mines_quote", "climate_quote", "ev_quote", "cloud_quote",
                                            "crypto_quote", "ai_quote", "genai_quote")},
                 **{k: -99.0 for k in ("prev_fy_pretax_margin", "check_pretax_margin", "tax_rate")})
        f["history_vintages"].append(v)
        for fy_ in range(2020, 2100):
            f["ni_guides"].append({"fy": fy_, "published": later, "source": "PLANTED", "title": "PLANTED", "kind": "ni_range",
                                   "ni_m": [1.0, 3.0], "row": "PLANTED", "shares_print": "PLANTED", "shares_m": 1000.0, "pref_q_m": 0.0,
                                   "shares_note": "PLANTED", "loss": False})
            f["guide_words"].append({"fy": fy_, "published": later, "source": "PLANTED", "quote": "PLANTED", "why": "PLANTED"})
        f["dividends"].append({"published": later, "source": "PLANTED", "per_share_q": 9.99, "quote": "PLANTED"})
        f["events"] += [{"published": later, "source": "PLANTED", "kind": k, "quote": "PLANTED", "note": "PLANTED"}
                        for k in ("buyback", "preferred", "pending_acquisition")]
        # (2024-2026, retro/README.md, "VST 2024-2026") a completed acquisition closing every real pending one, and a 10-Q dated after
        # its release (the planted print's filing, a day later than the release)
        f["events"] += [{"published": later, "source": "PLANTED", "kind": "completed_acquisition", "quote": "PLANTED", "note": "PLANTED",
                         "closes": e["source"]} for e in f0["events"] if e["kind"] == "pending_acquisition"]
        nxt_day = min([d for d in build_vst.trading_days("^GSPC") if d > later] or [later])
        f["sources"]["PLANTED-10Q"] = {"published": nxt_day, "filed": "PLANTED (after the close)", "accession": "PLANTED",
                                       "title": "PLANTED", "url": "PLANTED", "supports": "PLANTED"}
        last["filing_source"] = "PLANTED-10Q"
        last["raw"].update(eps_q=99.0, dil_sh_m=1.0)
        f["company_names"].append({"published": later, "effective": later, "source": "PLANTED", "company": "PLANTED", "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)

if TICKER == "ABBV":   # (retro/README.md, "ABBV") the gate's test (the DOW and PM encoding): in memory, a later history vintage with a
                       # positive kept year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage
                       # must change the gate's result on the dates after it that the real facts refuse (none, where they already pass).
                       # Then the models: on disk, every kind of fact the builder reads planted after the cutoff with absurd values (a print
                       # with a guide, stated growth and an adjusted EPS, a history vintage, a dividend, a no-dividend intention, a
                       # repurchase program, a theme reading, and the lists the builder refuses until encoded: a guide, guide words, a
                       # restatement, an event and a name), and every price of ABBV and the S&P 500 from the cutoff on times 10; every
                       # model dated before the cutoff must rebuild byte for byte with no planted text
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_abbv
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    abbvp, spx = build_abbv.trading_days("ABBV"), build_abbv.trading_days("^GSPC")
    g = lambda d, f: build_abbv.gate(d, f, {k: c for k, c in abbvp.items() if k <= d})
    v_plant = copy.deepcopy(f0["history_vintages"][-1])
    v_plant.update(published=later, source="PLANTED", fy_label="FY99", eps_normalized={"2099": 99.99}, revenue_usd_b={"2099": 0.01},
                   periods={"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01,
                                     "net_income_m": 99.99, "eps_diluted": 99.99, "eps_pro_forma": None}})
    f1["history_vintages"].append(v_plant)
    before = build_abbv.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    after = [d for d in build_abbv.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if g(d, f0)]                                       # the dates the real facts refuse
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} refused dates after {later} changed")
    gate_bad = bool(changed) or len(moved) != len(after)
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        r = {"ns_m": 5.0, "ns_prior_m": 400.0, "cos_m": 3.0, "cos_prior_m": 1.0, "oi_m": -99.0, "oi_prior_m": 99.0, "pti_m": -99.0,
             "pti_prior_m": 99.0, "ni_m": -99.0, "eps_q": 0.01, "eps_q_prior": 9.99, "dil_sh_m": 1.0, "us_m": 1.0, "us_prior_m": None,
             "intl_m": 4.0, "intl_prior_m": None}
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q4 2099", fy=2099, q=4, raw=r,
                    next_print="PLANTED", xc_note="PLANTED", shares_note="PLANTED", us_pct=-99.0, intl_pct=-99.0, intl_xc_pct=-99.0,
                    sales_xc_pct=-99.0, eps_adjusted=9.99, eps_adjusted_why="PLANTED", **build_abbv.derived(r),
                    guide={"fy": 2100, "eps": [0.01, 0.02], "basis": "diluted", "quotes": ["PLANTED"], "eps_adjusted": [0.03, 0.04],
                           "adj_quote": "PLANTED", "adj_why": "PLANTED", "rev_guide_usd_b": 99.0, "rev_quote": "PLANTED",
                           "rev_guide_pct": 99.0, "rev_superseded": "PLANTED"},   # (ABBV 2018-2021) a growth guide and its supersession
                    fy_actual={"fy": 2099, "eps_gaap": 99.99, "revenue_m": 1.0, "revenue_prior_m": 2.0, "net_income_m": 9.0,
                               "diluted_shares_m": 1.0, "op_margin": -99.0, "pretax_margin": -99.0, "tax_rate": 0.99, "sales_growth": -99.0,
                               "one_off_test": {"kept": True}, "excluded": False})   # (ABBV 2014-2017) a planted full year and revenue guide
        f["prints"].append(last)
        f.setdefault("deals", []).append({"published": later, "source": last["source"], "deal": "PLANTED", "status": "agreed",
                                          "quote": "PLANTED"})
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99", eps_normalized={k: 0.01 for k in v["eps_normalized"]},
                 revenue_usd_b={k: 0.01 for k in v.get("revenue_usd_b", {})}, groups=[["PLANTED", 1, -99]],
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "business_quote", "humira_quote",
                                            "patent_quote", "biosimilar_quote", "lipid_quote", "groups_basis", "fcf_label")},
                 **({"why_quotes": ["PLANTED"], "risk_quotes": ["PLANTED"]} if "why_quotes" in v else {}),
                 **{k: -99.0 for k in ("prev_fy_op_margin", "check_pretax_margin", "tax_rate", "fcf_b", "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED",
                               "note": "PLANTED"})
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        f["theme_reads"].append({"theme": "CLOUD", "published": later, "source": last["source"], "reading": "PLANTED"})
        for th in ("EV", "CRYPTO"):   # (ABBV 2018-2021) the readings of the themes live from 2020
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        for th in ("GENAI", "GLP1"):   # (ABBV 2022-2026) the readings of the themes live from 2022-2023, and an adjusted-only print
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        adj = copy.deepcopy(last)
        adj.update(published=later, release=later, quarter="Q1 2100", fy=2100, q=1,
                   guide={"fy": 2100, "eps": None, "basis": "diluted", "quotes": [], "eps_adjusted": [0.05, 0.06], "adj_quote": "PLANTED",
                          "adj_why": "PLANTED", "adjusted_only": "PLANTED", "none_given": "PLANTED"})
        adj.pop("fy_actual", None)
        f["prints"].append(adj)
        f["deals"].append({"published": later, "source": last["source"], "deal": "PLANTED", "status": "closed", "quote": "PLANTED"})
        for k in ("guides", "guide_words", "restatements", "events", "company_names"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "PSX":    # (retro/README.md, "PSX") the gate's test (the ABBV encoding): in memory, a later history vintage with a
                       # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage
                       # must change the gate's result on the dates after it that the real facts refuse (none, where they already pass).
                       # Then the models: on disk, every kind of fact the builder reads planted after the cutoff with absurd values (a Q4
                       # print with its full year and a restatement of every earlier year, a history vintage with an excluded year, a
                       # dividend, a repurchase program, a deal, theme readings, and the lists the
                       # builder refuses until encoded), and every price of PSX and the S&P 500 from the cutoff on times 10; every
                       # model dated before the cutoff must rebuild byte for byte with no planted text
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_psx
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    psxp, spx = build_psx.trading_days("PSX"), build_psx.trading_days("^GSPC")
    g = lambda d, f: build_psx.gate(d, f, {k: c for k, c in psxp.items() if k <= d})
    v_plant = copy.deepcopy(f0["history_vintages"][-1])
    v_plant.update(published=later, source="PLANTED", fy_label="FY99", eps_normalized={"2099": 99.99}, revenue_usd_b={"2099": 0.01},
                   periods={"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01,
                                     "net_income_m": 99.99, "eps_diluted": 99.99, "eps_pro_forma": None}})
    f1["history_vintages"].append(v_plant)
    before = build_psx.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    after = [d for d in build_psx.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if g(d, f0)]                                       # the dates the real facts refuse
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} refused dates after {later} changed")
    gate_bad = bool(changed) or len(moved) != len(after)
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        r = {k: (1.0 if k.endswith("_m") else 9.0) for k in last["raw"]}
        r.update(ns_m=5.0, ns_prior_m=400.0, pti_m=-99.0, pti_prior_m=99.0, eps_q=0.01, eps_q_prior=9.99, prod=1.0, products=1.0, chem=1.0)
        years = {y for v in f["history_vintages"] for y in v["eps_gaap"]} | {"2011", "2012"}
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q4 2099", fy=2099, q=4, raw=r,
                    next_print="PLANTED", shares_note="PLANTED", products_label="PLANTED", eps_adjusted=9.99,
                    prior_quarter={"quarter": "PLANTED", "prod_pct": -99.0}, **build_psx.derived(r),
                    guide={"fy": 2100, "eps": None, "none_given": "PLANTED", "shown_only": "PLANTED"},
                    fy_actual={"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "revenue_prior_m": 2.0, "net_income_m": 9.0,
                               "diluted_shares_m": 1.0, "pretax_margin": -99.0, "tax_rate": 0.99, "sales_growth": -99.0,
                               "one_off_test": {"kept": True}, "excluded": False, "restates_eps": {y: 0.01 for y in sorted(years)},
                               "note": "PLANTED", "restates_revenue_usd_b": {y: 0.01 for y in sorted(years)}, "revenue_note": "PLANTED",
                               "shares_note": "PLANTED"})
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], also_sources=[], fy_label="FY99", eps_normalized={k: 0.01 for k in v["eps_normalized"]},
                 eps_excluded={"2011": "PLANTED"}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                 diluted_shares_m={"2011": 1.0, "2012": 900.0}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "words_from", "energy_quote", "groups_basis",
                                            "fcf_label", "kind")},
                 **{k: -99.0 for k in ("prev_fy_pretax_margin", "tax_rate", "fcf_b", "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED",
                               "note": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        f["deals"].append({"published": later, "source": last["source"], "deal": "PLANTED", "status": "agreed", "quote": "PLANTED"})
        for deal in sorted({x["deal"] for x in f0["deals"]}):
            f["deals"].append({"published": later, "source": last["source"], "deal": deal, "status": "closed", "quote": "PLANTED"})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED", "doc": "PLANTED",
                                     "refining_quote": "PLANTED", "transition_quote": "PLANTED", "outlets_quote": "PLANTED", "ev_quote": "PLANTED"})
        for k in ("guides", "guide_words", "restatements", "events", "company_names"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "DOW":    # (retro/README.md, "DOW") the gate's test (the MRNA encoding): in memory, a later history vintage with a positive
                       # kept year where the real facts refuse the dates after the plant (none, where they already pass: then it must
                       # leave them passing), and a later gate document; every weekly date before CUTOFF must keep its exact refusal or
                       # pass, and the planted vintage must change the gate's result on the dates after it while the real facts refuse them
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_dow
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    dowp, spx = build_dow.trading_days("DOW"), build_dow.trading_days("^GSPC")
    g = lambda d, f: build_dow.gate(d, f, {k: c for k, c in dowp.items() if k <= d})
    v_plant = copy.deepcopy(f0["history_vintages"][0])
    v_plant.update(published=later, source="PLANTED", fy_label="FY99", climate_quote="PLANTED", feedstock_quote="PLANTED",
                   eps_normalized={"2099": 99.99}, revenue_usd_b={"2099": 0.01}, diluted_shares_m={"2099": 1.0})
    f1["history_vintages"].append(v_plant)
    f1["gate_documents"].append({"published": later, "source": "PLANTED", "kind": "PLANTED", "eps": "PLANTED", "quotes": ["PLANTED"]})
    before = build_dow.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    after = [d for d in build_dow.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d in dowp and d >= f0["listing_date"] and g(d, f0)]       # dates the real facts refuse only for want of a vintage
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} refused dates after {later} changed")
    gate_bad = bool(changed) or len(moved) != len(after)
    # the built models: on disk, every kind of fact the builder reads planted after the cutoff with absurd values (a print with a
    # full year, a history vintage, a dividend, a guide statement), and every price of DOW and the S&P 500 from the cutoff on times
    # 10; every model dated before the cutoff must rebuild byte for byte with no planted text
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        raw = {k: 1.0 for k in last["raw"]}
        raw.update(cogs_m=0.5, cogs_prior_m=0.5)
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q9 2099", fy=2099, q=4,
                    sales_b=0.001, sales_pct=0.0, price_pct=-60.0, volume_pct=-60.0, variance_basis="as reported",
                    variance_note="PLANTED", gross_margin=50.0, gross_margin_bp=0.0, pretax_margin=100.0, pretax_margin_bp=0.0,
                    eps_note="PLANTED", next_print="PLANTED", outlook_words="PLANTED", outlook_figures=["PLANTED"], raw=raw,
                    fy_actual={"fy": 2099, "eps_gaap": 0.01, "revenue_m": 0.01, "pretax_m": 0.01, "net_income_m": 0.01,
                               "diluted_shares_m": 1.0, "cogs_m": 0.01, "tax_m": 0.0, "revenue_usd_b": 0.0, "pretax_margin": 100.0,
                               "one_off_test": {"fy": 2099, "basis": "Reported results", "income_m": 0.01,
                                                "listed_charges_after_tax_m": 0.0, "listed_benefits_after_tax_m": 0.0,
                                                "net_after_tax_m": 0.0, "lines": ["PLANTED"], "eps_gaap": 0.01, "loss": False,
                                                "distorted": False, "kept": True, "source": "PLANTED"}})
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99",
                 eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                 diluted_shares_m={k: 1.0 for k in v["diluted_shares_m"]}, groups=[["PLANTED", 1, -99]],
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "climate_quote", "feedstock_quote",
                                            "groups_basis", "history_start_note", "no_cyclical")},
                 **{k: -99.0 for k in ("prev_fy_pretax_margin", "check_pretax_margin", "tax_rate")})
        if "theme_quotes" in v:     # the 2022-2026 vintages' own words (DOW 2022-2026): planted too
            v.update(theme_quotes={k: "PLANTED" for k in ("ECOMMERCE", "EV", "CLOUD", "GENAI")}, theme_absent=["PLANTED"],
                     durability="CYCLICAL", cyclical_quote="PLANTED")
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": last["source"], "per_share_q": 9.99, "quote": "PLANTED"})
        f["guides"].append({"published": later, "source": last["source"], "fy": int(later[:4]), "field": False, "quote": "PLANTED",
                            "why": "PLANTED"})
        ya = max((p for p in f0["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        f["guides"].append({"published": later, "source": last["source"], "fy": 2099, "field": True, "kind": "q_revenue_level",
                            "quarter": "Q4 2099", "level_b": 99.9, "year_ago_quarter": ya["quarter"], "year_ago_m": ya["raw"]["rev_m"],
                            "year_ago_source": ya["source"], "quote": "PLANTED", "why": "PLANTED"})   # a numeric revenue level (DOW 2022-2026)
        f["company_names"].append({"published": later, "source": last["source"], "company": "PLANTED", "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)

if TICKER == "AWK":    # (retro/README.md, "AWK") the gate's test (the MRNA and DOW encoding): in memory, a later history vintage with a
                       # positive kept year and a later company figure for every year; every weekly date before CUTOFF must keep its exact
                       # refusal or pass, and the planted vintage must make the dates after it pass where the real facts refuse them only
                       # for want of a year of EPS. Models: on disk, every kind of fact the builder reads planted after the cutoff with
                       # absurd values (a print with a full year and a restated year, a vintage, a company figure, a dividend, a guide, a
                       # split, a company name, the impairment words) and every price of AWK and the S&P 500 from the cutoff on times 10;
                       # every model dated before the cutoff must rebuild byte for byte with no planted text. (AWK 2014-2017) The planted
                       # vintage also reads every live theme (`theme_reads`), the planted company figures name what they exclude, and
                       # the planted guides and company figures cover every year to 2018. (AWK 2018-2021) The planted vintage
                       # also reads EV and CRYPTO, the planted print carries an impairment charge, and the planted guides and company
                       # figures cover every year to 2022. (AWK 2022-2026) The planted vintage also reads GENAI and GLP1, the planted
                       # guides include adjusted-only ranges with no field, and the planted guides and company figures cover every year
                       # to 2027
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_awk
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    awkp, spx = build_awk.trading_days("AWK"), build_awk.trading_days("^GSPC")
    g = lambda d, f: build_awk.gate(d, f, {k: c for k, c in awkp.items() if k <= d})
    wk = lambda a, b: build_awk.earnings_weeks(a, b, sorted(spx), f0["prints"])
    f1 = copy.deepcopy(f0)
    v_plant = copy.deepcopy(f0["history_vintages"][0])
    v_plant.update(published=later, source="PLANTED", kind="PLANTED", fy_label="FY99",
                   periods={"2099": {**v_plant["periods"]["2007"], "eps_gaap": 99.99,
                                     "one_off_test": {"loss": False, "distorted": False, "kept": True}}})
    f1["history_vintages"].append(v_plant)
    f1["company_eps"] += [{"fy": y, "eps": 99.99, "eps_gaap": 99.99, "published": later, "source": "PLANTED", "quote": "PLANTED",
                           "excluding": "PLANTED"} for y in range(2003, 2028)]
    before = wk("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat())
    after = [d for d in wk(later, min(build_awk.LAST_BUILT, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat()))
             if d in awkp and g(d, f0)]       # dates the real facts refuse (with a close: only for want of a year of EPS)
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if not g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} refused dates after {later} pass with them")
    gate_bad = bool(changed) or len(moved) != len(after)
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        raw = {k: (1.0 if v is not None else None) for k, v in last["raw"].items()}
        raw.update(rev_m=1.0, rev_prior_m=2.0, om_m=4.0, om_prior_m=1.0, int_m=4.0, int_prior_m=1.0, oi_m=-1.0, oi_prior_m=1.0,
                   imp_m=9.0, imp_prior_m=0.0, pti_m=-1.0, pti_prior_m=1.0, eps_q=0.01, eps_q_prior=9.99, eps_x=0.01,
                   eps_x_prior=9.99, dil_sh_m=1.0, cash_m=99.0)
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q4 2099", fy=2099, q=4,
                    sales_b=0.000001, sales_pct=-50.0, om_gap_pp=350.0, int_gap_pp=350.0, op_margin_x=-100.0, op_margin_x_bp=-15000.0,
                    pretax_margin_x=-100.0, pretax_margin_x_bp=-15000.0, eps_basis="PLANTED", next_print="PLANTED",
                    fy_actual={"fy": 2099, "eps_gaap": 9.99, "eps_company": 9.99, "revenue_m": 0.01, "revenue_usd_b": 0.0,
                               "pretax_m": 0.01, "impairment_m": 0.0, "pretax_x_m": 0.01, "tax_x_m": 0.009, "net_income_x_m": 0.001,
                               "diluted_shares_m": 1.0, "pretax_margin_x": 100.0, "company_basis": "PLANTED", "headline": "PLANTED",
                               "gaap_line": "PLANTED", "restates": {"fy": 2098, "eps_company": 9.99, "eps_gaap": 9.99,
                                                                     "quote": "PLANTED"}})
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], kind="PLANTED", fy_label="FY99", groups=[["PLANTED", 1, -99]],
                 periods={y: {**p, "eps_gaap": 0.01, "revenue_m": 0.01, "diluted_shares_m": 1.0} for y, p in v["periods"].items()},
                 durability_quotes=["PLANTED", "PLANTED", "PLANTED"],
                 theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",
                                                     "GENAI", "GLP1")},
                 **{k: "PLANTED" for k in ("eps_basis", "groups_basis", "revenue_note", "shares_note", "no_cyclical")})
        f["history_vintages"].append(v)
        f["company_eps"] += [{"fy": y, "eps": 0.01, "eps_gaap": 0.01, "published": later, "source": last["source"], "quote": "PLANTED",
                              "excluding": "PLANTED"} for y in range(2003, 2028)]
        f["dividends"].append({"published": later, "source": last["source"], "per_share_q": 9.99, "quote": "PLANTED"})
        f["guides"].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED", "why": "PLANTED"})
        # (AWK 2010-2013) an EPS guide of every year the range builds, with absurd values, and words restating it
        f["guides"] += [{"published": later, "source": last["source"], "fy": y, "kind": k, "field": k != "eps_words",
                         "lo": 0.01, "hi": 0.02, "quote": "PLANTED", "why": "PLANTED"} for y in range(2009, 2028)
                        for k in ("eps_range", "eps_words", "eps_adjusted_only")]
        f["splits"].append({"published": later, "source": last["source"], "effective": later, "ratio": 99, "quote": "PLANTED"})
        f["company_names"].append({"published": later, "source": last["source"], "company": "PLANTED", "quote": "PLANTED"})
        f["impairment_words"]["PLANTED"] = {"source": last["source"], "published": later, "quote": "PLANTED"}
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)

if TICKER == "KKR":    # (retro/README.md, "KKR") the gate's test (the MRNA, DOW and AWK encoding): in memory, a later history vintage with a
                       # positive year of earnings per common unit; every weekly date before CUTOFF must keep its exact refusal or pass, and
                       # the planted vintage must make the dates after it pass where the real facts refuse them only for want of a year of
                       # EPS. Models: on disk, every kind of fact the builder reads planted after the cutoff with absurd values (a print with
                       # a full year, a vintage with its texts, a distribution, a guide, a split, a distribution record, a company name, a
                       # unit repurchase program; from KKR 2014-2017 a print's labels, recasts and one-off test, a vintage's theme readings,
                       # a distribution policy; from KKR 2018-2021 a print's basis note and image-figures note, a vintage's
                       # no-guidance sentence and every theme reading, a dividend's kind, a repurchase availability and a successor
                       # registrant; from KKR 2022-2026 a vintage's no-guidance words and ENERGY_TRANSITION watch quote, the GENAI and
                       # GLP1 readings, a repurchase increase and automatic increase, and a successor's KKR Holdings quote) and
                       # every price of KKR and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild
                       # byte for byte with no planted text
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_kkr
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    kkrp, spx = build_kkr.trading_days("KKR"), build_kkr.trading_days("^GSPC")
    g = lambda d, f: build_kkr.gate(d, f, {k: c for k, c in kkrp.items() if k <= d})
    wk = lambda a, b: build_kkr.earnings_weeks(a, b, sorted(spx), f0["prints"])
    f1 = copy.deepcopy(f0)
    v_plant = copy.deepcopy(f0["history_vintages"][0])
    v_plant.update(published=later, source="PLANTED", kind="PLANTED", fy_label="FY99",
                   periods={"2099": {"revenue_k": 0.01, "ni_k": 0.01, "eps_gaap": 99.99, "diluted_units_m": 1.0}})
    f1["history_vintages"].append(v_plant)
    before = wk("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat())
    after = [d for d in wk(later, min(build_kkr.LAST_BUILT, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat()))
             if d in kkrp and g(d, f0)]       # dates the real facts refuse (with a close: only for want of a year of EPS)
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if not g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} refused dates after {later} pass with them")
    gate_bad = bool(changed) or len(moved) != len(after)
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        raw = dict(fees_k=1.0, fees_prior_k=2.0, ni_k=-1.0, ni_prior_k=1.0, eps_q=0.01, eps_q_prior=9.99, dil_units=1.0, sfees_k=1.0,
                   sfees_prior_k=2.0, fre_k=-1.0, fre_prior_k=1.0, aum_k=1.0, aum_prior_k=2.0, fpaum_k=1.0, fpaum_prior_k=2.0)
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q4 2099", fy=2099, q=4, raw=raw,
                    fees_b=0.0, fees_pct=-50.0, aum_b=0.0, aum_pct=-50.0, fpaum_pct=-50.0, fre_pct=-200.0, fre_margin=-100.0,
                    fre_margin_bp=round((-100.0 - 50.0) * 100, 1), eps_basis="PLANTED", next_print="PLANTED",
                    fy_actual={"fy": 2099, "eps_gaap": 9.99, "revenue_k": 0.01, "ni_k": 0.01, "diluted_units_m": 1.0,
                               "segment_fees": [["PLANTED", 1.0]], "headline": "PLANTED",
                               "one_off_test": {"quote": "PLANTED", "item_m": 9.9, "ni_m": 9.9, "why": "PLANTED"}},
                    labels={"fees": "PLANTED", "sfees": "PLANTED", "ni": "PLANTED"}, recast=["PLANTED"])
        last.update(basis_note="PLANTED", figures_check={"note": "PLANTED", "slides": {}, "figures": {}})   # KKR 2018-2021
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], kind="PLANTED", fy_label="FY99",
                 periods={y: {**p, "revenue_k": 0.01, "eps_gaap": (0.01 if p["eps_gaap"] is not None else None),
                              "diluted_units_m": (1.0 if p["diluted_units_m"] is not None else None)} for y, p in v["periods"].items()},
                 durability_quotes=["PLANTED", "PLANTED", "PLANTED"],
                 theme_reads={k: "PLANTED" for k in build_kkr.READ_BY_VINTAGE | build_kkr.LIVE_READ},
                 **{k: "PLANTED" for k in ("eps_basis", "revenue_note", "shares_note", "no_cyclical", "no_guide_quote")})
        v.update(no_guide_words="PLANTED", et_watch_quote="PLANTED")     # KKR 2022-2026
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": last["source"], "per_unit_q": 9.99, "quote": "PLANTED", "policy": "PLANTED",
                               "kind": "PLANTED"})
        f.setdefault("buyback_programs", []).append({"published": later, "source": last["source"], "authorized_m": 99999,
                                                     "total_m": 99999, "quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "available_m": 99999, "quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "increase_m": 99999, "quote": "PLANTED"})   # 2022-2026
        f["buyback_programs"].append({"published": later, "source": last["source"], "auto_increase_m": 99999, "quote": "PLANTED"})
        f.setdefault("successor_issuers", []).append({"published": later, "source": "PLANTED", "effective": later, "company": "PLANTED",
                                                      "exchange": "PLANTED", "symbol": "PLANTED", "quote": "PLANTED",
                                                      "conversion_quote": "PLANTED", "name_quote": "PLANTED", "note": "PLANTED",
                                                      "holdings_quote": "PLANTED"})
        f["guides"].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED", "why": "PLANTED"})
        f["splits"].append({"published": later, "source": last["source"], "effective": later, "ratio": 99, "quote": "PLANTED"})
        f["distributions"].append({"published": later, "source": last["source"], "effective": later, "quote": "PLANTED"})
        f["company_names"].append({"published": later, "source": last["source"], "company": "PLANTED", "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)

if TICKER == "BMW":   # the gate's test and the models' (the FANG encoding; retro/README.md, "BMW"): BMW's price cache is Yahoo's BMW.DE.
                      # Gate: in memory, a later annual report vintage; every weekly date before CUTOFF must keep its exact refusal or
                      # pass, and where CUTOFF precedes the first reachable report the planted vintage must make the dates after it pass.
                      # Models: on disk, a later print (absurd figures and outlook), a later vintage (absurd history, texts and
                      # dividend) and every BMW.DE and S&P 500 price from CUTOFF on times 10; every model before CUTOFF must rebuild
                      # byte for byte with no planted text. From BMW 2018-2021 the planted outlook also carries a restated base, a bound
                      # and a revision, the planted vintage EV words, and a later EV event and CRYPTO reading are planted; from BMW
                      # 2022-2026 also later GENAI and GLP1 readings and an excluded FY2022 in the planted vintage
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_bmw
    CACHE = [os.path.join(ROOT, "retro", ".cache", n) for n in ("BMW.DE.json", "_GSPC.json")]
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    bmw = build_bmw.trading_days("BMW.DE")
    g = lambda d, f: build_bmw.gate(d, f, {k: c for k, c in bmw.items() if k <= d})
    pv = copy.deepcopy(f0["history_vintages"][0])
    pv.update(published=later, fy_label="FY99", eps_normalized={"2099": 99.99})
    f1["history_vintages"].append(pv)
    f1["prints"].append({"quarter": "Q9 2099", "published": later, "source": "BM1"})
    wk = lambda a, b: build_bmw.weekly_dates(a, b, sorted(bmw), f0["prints"])
    before = wk("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat())
    first = min(v["published"] for v in f0["history_vintages"])
    after = [d for d in wk(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat()) if d < first]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} gate results changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} refused dates after {later} changed")
    gate_bad = bool(changed) or len(moved) != len(after)
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.update(published=later, release=later, release_time="PLANTED", quarter="Q9 2099", fy=2099, q=4, sales_b=0.01,
                    sales_pct=-60.0, deliveries_pct=-60.0, fs_pbt_pct=-60.0, auto_ebit_margin=-50.0, auto_ebit_margin_bp=-999.0,
                    pretax_margin=-50.0, pretax_margin_bp=-999.0, next_print="PLANTED", derived="PLANTED",
                    raw={k: 1.0 for k in last["raw"]},
                    outlook={"fy": 2100, "auto_ebit_margin_range": [-9.0, -8.0], "auto_ebit_margin_quote": "PLANTED",
                             "words": {"pbt": "PLANTED", "deliveries": "PLANTED", "revenues": "PLANTED"}, "margin_words": "PLANTED",
                             "auto_ebit_margin_base": -99.0, "auto_ebit_margin_base_note": "PLANTED",
                             "auto_ebit_margin_bound": -99.0, "auto_ebit_margin_was": "PLANTED"})
        f["prints"].append(last)
        f["events"].append({"id": "PLANTED", "published": later, "source": last["source"], "theme": "EV",
                            "kind": "ev_company_acknowledged", **{k: "PLANTED" for k in ("doc", "heading", "risk_quote", "offering",
                                                                                         "risk_short")}})
        f.setdefault("theme_readings", {}).setdefault("CRYPTO", []).append({"published": later, "source": last["source"],
                                                                            "reading": "PLANTED"})
        for t in ("GENAI", "GLP1"):        # BMW 2022-2026
            f["theme_readings"].setdefault(t, []).append({"published": later, "source": last["source"], "reading": "PLANTED"})
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99",
                 eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_eur_b={k: 0.01 for k in v["revenue_eur_b"]},
                 diluted_shares_m={k: 1.0 for k in v["diluted_shares_m"]}, groups=[["PLANTED", 1, -99]],
                 dividend={"annual": 99.99, "year": 2099, "note": "PLANTED"},
                 eps_excluded={"2022": {"eps": 99.99, "why": "PLANTED"}},
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "business_quote", "cyclical_note",
                                            "fcf_note", "groups_basis", "eps_basis", "ev_quote", "ev_reading")},
                 **{k: -99.0 for k in ("prev_fy_pretax_margin", "prev_fy_auto_ebit_margin", "check_pretax_margin", "tax_rate",
                                        "fcf_b", "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "SGO":   # (retro/README.md, "SGO") the model test (no gate: every weekly date of the range is built). On disk: a later print
                      # with absurd sales, half-year results and notes; a later Q4 print with absurd full-year actuals for the year after
                      # the latest vintage (or Q4 print) before CUTOFF; a later vintage whose every figure and text is planted; a later
                      # objective for every year guided before CUTOFF, the cutoff's year and the next; a later dividend, dated note of
                      # each kind, event, company name, split and distribution; and every SGO.PA and S&P 500 price from CUTOFF on times
                      # ten. Every model before CUTOFF must rebuild byte for byte with no planted text.
    CACHE = [os.path.join(ROOT, "retro", ".cache", n) for n in ("SGO.PA.json", "_GSPC.json")]
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy2(p, b)
    mchanged = mplanted = ["not run"]
    try:
        with open(FACTS, encoding="utf-8") as fh:
            f = json.load(fh)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.pop("fy_actual", None)
        last.update(published=later, **copy.deepcopy(PLANT))
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max({int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"]
                                                           if p.get("fy_actual") and p["published"] < cutoff}) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=y0)
        acts = dict(prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED", prev_fy_rec_margin=-50.0, prev_fy_sales_growth=-60.0,
                    prev_fy_op_growth=-60.0, prev_fy_rec_growth=-60.0, tax_rate=0.99, tax_note="PLANTED", fcf_label="PLANTED", cf_b=999.0,
                    fcf_b=999.0, net_debt_b=999.0, groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        q4["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_eur_b": 0.01, "shares_m": 1.0,
                           "normalization_note": "PLANTED", **acts}
        f["prints"] += [last, q4]
        v = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        v.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", dividend_annual=9.99, **copy.deepcopy(acts))
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("shares_m", 1.0)):
            v[k] = {y: x for y in v0[k]}
        f["history_vintages"].append(v)
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED",
                                "translation": "PLANTED", "margin_pct": [90.0, 95.0]})      # a margin range, as in 2023
        for k in ("fine", "rights", "shares", "packaging", "basis", "sika", "cyber", "portfolio", "writedown", "asbestos"):      # shares, packaging from 2010, three from 2014, the last three from 2018
            f["notes"].append({"kind": k, "published": later, "source": last["source"], "text": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):      # (SGO 2010-2013, 2014-2017, 2018-2021, 2022-2026)
            f.setdefault("theme_reads", []).append({"theme": k, "published": later, "source": last["source"], "applies": True, "text": "PLANTED",
                                                    "searched": "PLANTED", "doc": "PLANTED", "quote": "PLANTED", "translation": "PLANTED",
                                                    "offering": "PLANTED"})
        for k in ("events", "company_names", "splits", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy2(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if mchanged or mplanted else 0)
if TICKER == "SNW":   # (retro/README.md, "SNW") the model test (no gate: every weekly date of the range is built). On disk: a later print
                      # with absurd figures, growth rates, margins, EPS and notes; a later Q4 print with absurd full-year actuals for the
                      # year after the latest vintage (or Q4 print) before CUTOFF; a later vintage whose every figure and text is planted;
                      # a later outlook, with a net sales figure and its withdrawal, for every year guided before CUTOFF, the cutoff's year and the next; a later dividend, event,
                      # company name, split and distribution; and every SAN.PA and S&P 500 price from CUTOFF on times ten. Every model
                      # before CUTOFF must rebuild byte for byte with no planted text.
    CACHE = [os.path.join(ROOT, "retro", ".cache", n) for n in ("SAN.PA.json", "_GSPC.json")]
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy2(p, b)
    mchanged = mplanted = ["not run"]
    try:
        with open(FACTS, encoding="utf-8") as fh:
            f = json.load(fh)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.pop("fy_actual", None)
        last.update(published=later, **copy.deepcopy(PLANT))
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max({int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"]
                                                           if p.get("fy_actual") and p["published"] < cutoff}) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=y0)
        q4["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_eur_b": 0.01, "diluted_shares_m": 1.0,
                           "pretax_margin": -50.0, "gross_margin": 1.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0,
                           "us_pct": -60.0, "eu_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED", "normalization_note": "PLANTED"}
        f["prints"] += [last, q4]
        v = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        v.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", groups=[["PLANTED", 1, -99]],
                 prev_fy_pretax_margin=-50.0, prev_fy_gross_margin=1.0, prev_fy_sales_growth=-60.0, prev_fy_us_pct=-60.0,
                 prev_fy_eu_pct=-60.0, tax_rate=0.99, fcf_b=999.0, cash_b=999.0, dividend_annual=9.99)
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("diluted_shares_m", 1.0)):
            v[k] = {y: x for y in v0[k]}
        f["history_vintages"].append(v)
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "adj_growth": "PLANTED",
                                "adj_quote": "PLANTED", "sales_growth": [-60.0, -60.0], "sales_quote": "PLANTED"})      # (SNW 2022-2026)
            f["guides"].append({**f["guides"][-1], "sales_growth": None, "sales_words": "PLANTED", "sales_withdrawn": True})
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        for k in ("events", "company_names", "splits", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy2(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if mchanged or mplanted else 0)
if TICKER == "BAS":   # (retro/README.md, "BAS") the model test (no gate: every weekly date of the range is built). On disk: a later print
                      # with absurd figures, growth rates, margins, EPS and notes; a later Q4 print with absurd full-year actuals for the
                      # year after the latest vintage (or Q4 print) before CUTOFF; a later vintage whose every figure and text is planted;
                      # a later outlook, with a sales figure, for every year guided before CUTOFF, the cutoff's year and the next; a later dividend,
                      # event, company name, split and distribution; and every BAS.DE and S&P 500 price from CUTOFF on times ten. Every model
                      # before CUTOFF must rebuild byte for byte with no planted text.
    CACHE = [os.path.join(ROOT, "retro", ".cache", n) for n in ("BAS.DE.json", "_GSPC.json")]
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy2(p, b)
    mchanged = mplanted = ["not run"]
    try:
        with open(FACTS, encoding="utf-8") as fh:
            f = json.load(fh)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.pop("fy_actual", None)
        last.update(published=later, **copy.deepcopy(PLANT))
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max({int(y) for y in (*v0["eps_normalized"], *v0["excluded_years"])} | {p["fy_actual"]["fy"] for p in f["prints"]
                                                           if p.get("fy_actual") and p["published"] < cutoff}) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=y0)
        q4["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_eur_b": 0.01, "shares_m": 1.0,
                           "pretax_margin": -50.0, "ebit_margin": 1.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0,
                           "og_pct": -60.0, "ch_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED", "normalization_note": "PLANTED"}
        f["prints"] += [last, q4]
        v = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        v.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", groups=[["PLANTED", 1, -99]],
                 prev_fy_pretax_margin=-50.0, prev_fy_ebit_margin=1.0, prev_fy_sales_growth=-60.0, prev_fy_og_pct=-60.0,
                 prev_fy_ch_pct=-60.0, tax_rate=0.99, fcf_b=999.0, cash_b=999.0, dividend_annual=9.99)
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("shares_m", 1.0)):
            v[k] = {y: x for y in v0[k]}
        v["theme_reads"] = dict.fromkeys(("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"), "PLANTED")   # (BAS 2010-2026) a later report's readings
        v["ev_watch"] = {"doc": "PLANTED", "quote": "PLANTED"}                                       # (BAS 2022-2026)
        f["history_vintages"].append(v)
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "sales_b": 0.01,
                                "sales_growth": -99.0, "sales_quote": "PLANTED", "sales_word": "PLANTED", "sales_range_b": [0.01, 0.01],
                                "sales_range_growth": [-99.0, -99.0], "withdrawn": True})      # (BAS 2018-2021) a range and a withdrawal
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        for k in ("events", "company_names", "splits", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "ratio": 9.0, "name": "PLANTED", "note": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy2(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if mchanged or mplanted else 0)
if TICKER == "IBE":   # (retro/README.md, "IBE") the model test (no gate: every weekly date of the range is built). On disk: a later print
                      # with absurd derived-quarter figures and rates, absurd full-year actuals for the year after the latest vintage (or
                      # Q4 print) before CUTOFF and a planted 'no EPS yet' note; a later vintage whose every figure and text is planted; a
                      # later EPS growth point and a later bound for every year guided before CUTOFF, the cutoff's year and the next; a
                      # later dividend, multi-year target, pending deal and closing, split, company name and event; and every IBE.MC and
                      # S&P 500 price from CUTOFF on times ten. Every model before CUTOFF must rebuild byte for byte with no planted text.
    CACHE = [os.path.join(ROOT, "retro", ".cache", n) for n in ("IBE.MC.json", "_GSPC.json")]
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        with open(FACTS, encoding="utf-8") as fh:
            f = json.load(fh)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.pop("fy_eps_later", None)
        last.update(published=later, source=last["source"], **copy.deepcopy(PLANT))
        r_ = last["raw"]
        last["ytd"] = {"period": "PLANTED", "source": last["source"], **{k: [r_[f"{k}_m"], r_[f"{k}_prior_m"]] for k in ("rev", "gm", "ebit", "pbt", "np")}}
        last.pop("ytd_prev", None)
        last["q"] = 1                       # a planted three months (no previous period), the absurd figures its own
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p_["fy_actual"]["fy"] for p_ in f["prints"]
                                                           if p_.get("fy_actual") and p_["published"] < cutoff}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=max(rep_y) + 1, published=later)
        q4["ytd_prev"] = {"period": "PLANTED", "source": last["source"], **{k: [0.0, 0.0] for k in ("rev", "gm", "ebit", "pbt", "np")}}
        q4["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_eur_b": 0.01, "diluted_shares_m": 1.0,
                           "sales_growth": -60.0, "net_profit_m": 0.01, "normalization_note": "PLANTED"}
        f["prints"] += [last, q4]
        v = copy.deepcopy(v0)
        v.update(published=later, source=last["source"], fy_label="FY99", eps_basis="PLANTED", prev_fy_op_margin=-50.0,
                 check_pretax_margin=-50.0, tax_rate=0.99, prev_fy_sales_growth=-60.0, groups=[["PLANTED", 1, -99]],
                 eps_normalized={y: 0.01 for y in v0["eps_normalized"]}, revenue_eur_b={y: 0.01 for y in v0["revenue_eur_b"]},
                 diluted_shares_m={y: 1.0 for y in v0["diluted_shares_m"]}, eps_published={y: later for y in v0["eps_normalized"]},
                 shares_published={y: later for y in v0["diluted_shares_m"]}, sources=[last["source"]])
        f["history_vintages"].append(v)
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"] += [{"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "growth_point",
                                 "growth_pct": -99.0, "quote": "PLANTED", "note": "PLANTED"},
                                {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "bound",
                                 "quote": "PLANTED", "note": "PLANTED"}]
        f["dividends"].append({"year": 2099, "annual": 99.99, "published": later, "source": last["source"], "note": "PLANTED"})
        f["multi_year_targets"].append({"published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        f["pending_deals"].append({"published": later, "source": last["source"], "note": "PLANTED"})
        f["deal_closings"].append({"published": later, "source": last["source"], "deal": f["pending_deals"][0]["source"], "note": "PLANTED"})
        f["splits"].append({"effective": later, "ratio": 9.0, "published": later, "source": last["source"], "note": "PLANTED"})
        f["company_names"].append({"published": later, "name": "PLANTED", "source": last["source"]})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "kind": "PLANTED"})
        f["listings"].append({"published": later, "effective": later, "exchange": "PLANTED", "symbol": "PLANTED", "note": "PLANTED"})
        # (IBE 2010-2013) a later net profit growth range for every guided year, the cutoff's and the next, a later capital note
        # and a later CLOUD reading
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "np_growth_range",
                                    "low_pct": -99.0, "high_pct": -99.0, "base_np_m": 0.01, "base_source": last["source"],
                                    "shares_m": 1.0, "shares_source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        f.setdefault("capital_notes", []).append({"published": later, "source": last["source"], "note": "PLANTED capital reduction"})
        f.setdefault("theme_reads", []).append({"theme": "CLOUD", "published": later, "source": last["source"], "reading": "PLANTED"})
        # (IBE 2014-2017) a later net profit point and net profit growth point for every guided year, the cutoff's and the next, and
        # a later reading of every theme that goes live in 2015
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"] += [{"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "np_point",
                                 "np_m": 0.01, "shares_m": 1.0, "shares_source": last["source"], "quote": "PLANTED", "note": "PLANTED"},
                                {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "np_growth_point",
                                 "growth_pct": -99.0, "base_np_m": 0.01, "base_source": last["source"], "shares_m": 1.0,
                                 "shares_source": last["source"], "quote": "PLANTED", "note": "PLANTED"}]
        for th in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        # (IBE 2018-2021) a later net profit range in euros for every guided year, the cutoff's and the next, and a later reading
        # of the two themes that go live in 2020 (EV, CRYPTO)
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "np_range",
                                    "low_m": 0.01, "high_m": 0.01, "shares_m": 1.0, "shares_source": last["source"],
                                    "quote": "PLANTED", "note": "PLANTED"})
        for th in ("EV", "CRYPTO"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        # (IBE 2022-2026) a later guide with no field for every guided year, the cutoff's and the next; a later termination of the
        # first pending deal; a later reading of the two themes that go live in 2022-2023 (GENAI, GLP1); and, where the fact sheet's
        # later kind reading is not yet public at CUTOFF, a planted one dated after it
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "no_field",
                                    "quote": "PLANTED", "note": "PLANTED"})
        f.setdefault("deal_terminations", []).append({"published": later, "source": last["source"],
                                                      "deal": f["pending_deals"][0]["source"], "note": "PLANTED"})
        for th in ("GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        if f.get("kind_reading_later", {}).get("published", "9999") >= cutoff:
            f["kind_reading_later"] = {"published": later, "source": last["source"], "reading": "PLANTED"}
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if mchanged or mplanted else 0)
if TICKER == "NOV":   # (retro/README.md, "NOV") the model test on Novo Nordisk (Yahoo NOVO-B.CO; every weekly date of the range is built). On disk:
                      # a later quarter and a later full-year print with absurd figures (the rates derived from them, as the builder checks them),
                      # a later vintage whose every figure and text is planted, a later outlook for every guided year, the cutoff's and the
                      # next, a later dividend, buyback, split, event, company name and listing, and every NOVO-B.CO and S&P 500 price from
                      # CUTOFF on times ten. Every model before CUTOFF must rebuild byte for byte with no planted text.
    CACHE = [os.path.join(ROOT, "retro", ".cache", n) for n in ("NOVO-B.CO.json", "_GSPC.json")]
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        with open(FACTS, encoding="utf-8") as fh:
            f = json.load(fh)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.pop("fy_actual", None)
        last.update(published=later, **copy.deepcopy(PLANT))
        last.update(sales_b=0.001, sales_pct=-99.0, dc_pct=-99.0, bio_pct=-99.0, gross_margin=100.0, gross_margin_bp=0.0, op_margin=100.0, op_margin_bp=0.0, dc_name="PLANTED", bio_name="PLANTED")   # dc_name: from the Q2 2015 print; bio_name: from Q4 2019
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p_["fy_actual"]["fy"] for p_ in f["prints"] if p_.get("fy_actual") and p_["published"] < cutoff}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=max(rep_y) + 1,
                  fy_actual={"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_dkk_b": 0.01, "diluted_shares_m": 1.0,
                             "sales_growth": -60.0, "net_profit_m": 0.01, "normalization_note": "PLANTED"})
        f["prints"] += [last, q4]
        v = copy.deepcopy(v0)
        v.update(published=later, fy_label="FY99", eps_basis="PLANTED", prev_fy_op_margin=-50.0, op_margin_note="PLANTED", check_pretax_margin=-50.0,
                 tax_rate=0.99, prev_fy_sales_growth=-60.0, groups=[["PLANTED", 1, -99]], why="PLANTED",
                 eps_normalized={y: 0.01 for y in v0["eps_normalized"]}, revenue_dkk_b={y: 0.01 for y in v0["revenue_dkk_b"]},
                 diluted_shares_m={y: 1.0 for y in v0["diluted_shares_m"]}, eps_published={y: later for y in v0["eps_normalized"]},
                 shares_published={y: later for y in v0["diluted_shares_m"]},
                 theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")})
        f["history_vintages"].append(v)
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "sales_lc": [-99.0, -98.0], "sales_dkk": [-99.0, -98.0],
                                "kind": "range", "quote": "PLANTED", "components": "PLANTED", "note": "PLANTED"})
        f["dividends"].append({"year": 2099, "annual": 99.99, "published": later, "source": last["source"], "note": "PLANTED"})
        f["buybacks"].append({"published": later, "source": last["source"], "note": "PLANTED"})
        f["splits"].append({"effective": later, "ratio": 9.0, "published": later, "source": last["source"], "note": "PLANTED"})
        f["company_names"].append({"published": later, "name": "PLANTED", "source": last["source"]})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "kind": "PLANTED"})
        f["listings"].append({"published": later, "effective": later, "exchange": "PLANTED", "symbol": "PLANTED", "note": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if mchanged or mplanted else 0)
if TICKER == "FANG":   # the gate's test (the CHTR encoding; retro/README.md, "FANG 2008-2009"): in memory, a later 10-K vintage with a
                       # positive GAAP year (a loss once the real facts already pass the dates after the plant, so that the control still
                       # sees it), a later listing and a later no-dividend statement; every weekly date before CUTOFF must keep its exact
                       # refusal, and the planted vintage must change the gate's result on the dates after it until a real later vintage
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_fang
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    fang, spx = build_fang.trading_days("FANG"), build_fang.trading_days("^GSPC")
    g = lambda d, f: build_fang.gate(d, f, {k: c for k, c in fang.items() if k <= d})
    probe = [d for d in sorted(spx) if d >= later][:1]
    sign = -1 if probe and not g(probe[0], f0) else 1
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99",
                                   "periods": {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12,
                                                        "revenue_m": 0.01, "net_income_m": 99.99, "eps_diluted": 99.99 * sign,
                                                        "eps_pro_forma": None}}})
    f1["listings"].append({"published": later, "source": "PLANTED", "kind": "listing", "issuer": "PLANTED", "exchange": "PLANTED",
                           "symbol": "PLANTED", "quote": "PLANTED"})
    f1["no_dividend"].append({"published": later, "source": "PLANTED", "quote": "PLANTED"})
    before = build_fang.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    nxt = min([v["published"] for v in f0["history_vintages"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in build_fang.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d < nxt]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or not after or len(moved) != len(after)
    # (2014-2017, retro/README.md, "FANG 2014-2017") the built models: on disk, every kind of fact the builder reads planted after the
    # cutoff with absurd values (a print with a full year, a 10-K vintage with its model fields, a guide, a dividend, an event, a
    # listing, a no-dividend statement), and every price of FANG and the S&P 500 from the cutoff on times 10; every model dated before
    # the cutoff must rebuild byte for byte with no planted text
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q9 2099", fy=2099, q=4,
                    sales_b=0.01, sales_pct=-60.0, production_pct=-60.0, oil_pct=-60.0, loe_boe_pct=99.0, pretax_margin=-50.0,
                    pretax_margin_bp=-999.0, next_print="PLANTED", raw={k: 1.0 for k in last["raw"]},
                    fy_actual={"fy": 2099, "eps_gaap": 0.01, "revenue_m": 0.01, "diluted_shares_m": 1.0, "pretax_m": 0.01,
                               "net_income_m": 0.01, "one_off_test": {"fy": 2099, "pretax_m": 0.01, "listed_charges_m": 0.0,
                                                                      "listed_benefits_m": 0.0, "income_attributable_m": 0.01,
                                                                      "eps_gaap": 0.01, "loss": False, "distorted": False,
                                                                      "kept": True, "source": "PLANTED"},
                               "prior_eps_gaap": 0.01})   # (2022-2026, "FANG 2022-2026") a Q4 release's restated prior year
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99")
        for k in v["periods"]:
            v["periods"][k].update(eps_diluted=0.01, revenue_m=0.01)
        if "eps_normalized" in v:
            v.update(eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                     diluted_shares_m={k: 1.0 for k in v["diluted_shares_m"]}, groups=[["PLANTED", 1, -99]],
                     **{k: "PLANTED" for k in ("normalization", "revenue_note", "business_quote", "cyclical_quote", "prices_quote",
                                                "transition_quote", "no_dividend_quote", "fcf_note", "groups_basis",
                                                # (2018-2021, "FANG 2018-2021") the later vintages' own words
                                                "conservation_quote", "fuel_quote", "dividend_quote", "carried_from",
                                                # (2022-2026, "FANG 2022-2026") the electric vehicle words
                                                "ev_quote")},
                     ai_words=["PLANTED"],   # (2022-2026) the 10-Ks' AI words, a list
                     **{k: -99.0 for k in ("prev_fy_pretax_margin", "check_pretax_margin", "tax_rate", "fcf_b")})
        f["history_vintages"].append(v)
        f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2]})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED",
                               "annual": 39.96, "quote": "PLANTED"})   # (2018-2021) the fields build_fang reads
        f["events"].append({"published": later, "source": last["source"], "kind": "PLANTED", "doc": "PLANTED"})
        f["listings"].append({"published": later, "source": last["source"], "kind": "listing", "issuer": "PLANTED", "quote": "PLANTED"})
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "PYPL":   # the gate's test and the models' (the FANG encoding; retro/README.md, "PYPL"): in memory, a later vintage with a
                       # twelve-month year of the opposite sign to the real facts' verdict after the plant, so that the control sees it;
                       # every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must change the gate
                       # on the dates after it until a real later vintage
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_pypl
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    pypl, spx = build_pypl.trading_days("PYPL"), build_pypl.trading_days("^GSPC")
    g = lambda d, f: build_pypl.gate(d, f, {k: c for k, c in pypl.items() if k <= d})
    probe = [d for d in sorted(spx) if d >= later][:1]
    sign = -1 if probe and not g(probe[0], f0) else 1
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99", "eps_basis": "PLANTED",
                                   "periods": {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12,
                                                        "revenue_m": 0.01, "net_income_m": 99.99, "eps_diluted": 99.99 * sign,
                                                        "eps_pro_forma": None}}})
    f1["no_dividend"].append({"published": later, "source": "PLANTED", "quote": "PLANTED"})
    before = build_pypl.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    nxt = min([v["published"] for v in f0["history_vintages"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in build_pypl.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d < nxt]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or not after or len(moved) != len(after)
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        r = {"rev_m": 5.0, "rev_prior_m": 400.0, "te_m": 4.0, "te_prior_m": 1.0, "tl_m": 0.5, "tl_prior_m": 1.0, "oi_m": -99.0,
             "oi_prior_m": 99.0, "pti_m": -99.0, "pti_prior_m": 99.0, "ni_m": -99.0, "eps_q": 0.01, "eps_q_prior": 9.99, "dil_sh_m": 1.0,
             "accounts_m": 1.0, "accounts_prior_m": 100.0, "tpv_m": 1.0, "tpv_prior_m": 100.0}
        tm = lambda rv, t, l: (rv - t - l) / rv * 100
        pc = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
        test = {"fy": 2099, "net_income_m": 0.01, "listed_charges_m": 0.0, "listed_benefits_m": 0.0, "items_m": {}, "eps_gaap": 0.01,
                "loss": False, "distorted": False, "kept": True, "source": "PLANTED"}
        last.update(published=later, release=later, release_time="PLANTED", quarter="Q4 2099", fy=2099, q=4, raw=r, next_print="PLANTED",
                    sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pc(400.0, 5.0), tpv_pct=pc(100.0, 1.0), accounts_pct=pc(100.0, 1.0),
                    txn_margin=round(tm(5.0, 4.0, 0.5), 2), txn_margin_bp=round((tm(5.0, 4.0, 0.5) - tm(400.0, 1.0, 1.0)) * 100, 1),
                    op_margin=round(-99.0 / 5.0 * 100, 2), op_margin_bp=round((-99.0 / 5.0 - 99.0 / 400.0) * 10000, 1),
                    guide={"fy": 2100, "quotes": ["PLANTED"], "eps_gaap": [0.01, 0.02], "fy_rev_fxn": [-50.0, -40.0],
                           "fy_rev_spot": [-50.0, -40.0], "fy_rev_usd_b": [0.01, 0.02], "basis_quote": "PLANTED",
                           "q_guide": {"quarter": "Q1 2100", "rev_fxn": [-50.0, -40.0], "rev_spot": [-50.0, -40.0],
                                       "rev_usd_b": [0.01, 0.02], "eps_gaap": [0.01, 0.02]}},
                    fy_actual={"fy": 2099, "eps_gaap": 0.01, "revenue_m": 0.01, "revenue_prior_m": 99.0, "diluted_shares_m": 1.0,
                               "pretax_m": 0.01, "net_income_m": 0.01, "op_m": -99.0, "te_m": 1.0, "tl_m": 1.0, "revenue_usd_b": 0.0,
                               "pretax_margin": -99.0, "op_margin": -99.0, "sales_growth": -99.0, "tax_rate": 0.99, "fcf_m": -99.0,
                               "one_off_test": test, "prior_year": {"fy": 2098, "eps_gaap": 0.01, "revenue_m": 99.0, "net_income_m": 0.01,
                                                                     "diluted_shares_m": 1.0, "one_off_test": {**test, "fy": 2098}}})
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99", eps_basis="PLANTED")
        for k in v["periods"]:
            v["periods"][k].update(eps_diluted=0.01, revenue_m=0.01)
        v.update(eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                 diluted_shares_m={k: 1.0 for k in v["diluted_shares_m"]}, groups=[["PLANTED", 1, -99]],
                 eps_excluded={k: "PLANTED" for k in v["eps_excluded"]},
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "business_quote", "competition_quote",
                                            "no_dividend_quote", "groups_basis", "cloud_quote", "fcf_label", "listing_quote")},
                 **{k: -99.0 for k in ("prev_fy_op_margin", "prev_fy_txn_margin", "check_pretax_margin", "tax_rate", "fcf_b",
                                        "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "PM":   # the gate's test and the models' (the PYPL encoding; retro/README.md, "PM"): in memory, a later vintage with a
                     # twelve-month year of the opposite sign to the real facts' verdict after the plant, so that the control sees it; every
                     # weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must change the gate on the
                     # dates after it until a real later vintage. Then the models: a later print with absurd figures, guide, revision and
                     # full year, a later vintage, restatement, guide in words and dividend, and prices x10 from CUTOFF; every model dated
                     # before CUTOFF must stay byte-identical with no planted text
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_pm
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    pmd, spx = build_pm.trading_days("PM"), build_pm.trading_days("^GSPC")
    g = lambda d, f: build_pm.gate(d, f, {k: c for k, c in pmd.items() if k <= d})
    probe = [d for d in sorted(spx) if d >= later][:1]
    sign = -1 if probe and not g(probe[0], f0) else 1
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99", "eps_basis": "PLANTED",
                                   "periods": {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12,
                                                        "revenue_m": 0.01, "net_income_m": 99.99, "eps_diluted": 99.99 * sign,
                                                        "eps_pro_forma": None}}})
    before = build_pm.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    nxt = min([v["published"] for v in f0["history_vintages"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in build_pm.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d < nxt and d >= f0["listing"]["first_trading_day"]]
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or not after or len(moved) != len(after)
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        r = {"nr_m": 5.0, "nr_prior_m": 400.0, "ex_m": 1.0, "ex_prior_m": 1.0, "cos_m": 3.0, "cos_prior_m": 1.0, "opex_m": 9.0,
             "opex_prior_m": 1.0, "oi_m": -99.0, "oi_prior_m": 99.0, "pti_m": -99.0, "pti_prior_m": 99.0, "ni_m": -99.0, "eps_q": 0.01,
             "eps_q_prior": 9.99, "dil_sh_m": 1.0, "vol_m": 1.0, "vol_prior_m": 100.0, "fx_m": -50.0}
        d = build_pm.derived(r)
        test = {"fy": 2099, "net_income_m": 0.01, "listed_charges_m": 0.0, "listed_benefits_m": 0.0, "items_m": {}, "eps_gaap": 0.01,
                "loss": False, "distorted": False, "kept": True, "source": "PLANTED"}
        last.update(published=later, release=later, release_time="PLANTED", quarter="Q4 2099", fy=2099, q=4, raw=r, next_print="PLANTED",
                    xc_note="PLANTED", source=last["source"], **d,
                    guide={"fy": 2100, "eps": [0.01, 0.02], "basis": "reported", "quotes": ["PLANTED"], "note": "PLANTED"},
                    restated=[{"published": later, "source": last["source"], "quote": "PLANTED", "raw": r, **d}],
                    guide_words=[{"published": later, "source": last["source"], "quote": "PLANTED"}],
                    fy_actual={"fy": 2099, "eps_gaap": 0.01, "eps_adjusted_quote": "PLANTED", "revenue_m": 0.01, "revenue_prior_m": 99.0,
                               "diluted_shares_m": 1.0, "pretax_m": 0.01, "net_income_m": 0.01, "op_m": -99.0, "revenue_usd_b": 0.0,
                               "pretax_margin": -99.0, "op_margin": -99.0, "sales_growth": -99.0, "tax_rate": 0.99, "fcf_note": "PLANTED",
                               "one_off_test": test, "prior_year": {"fy": 2098, "eps_gaap": 0.01, "revenue_m": 99.0, "net_income_m": 0.01,
                                                                     "diluted_shares_m": 1.0, "one_off_test": {**test, "fy": 2098}}})
        last.pop("figures_source", None)
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99", eps_basis="PLANTED")
        for k in v["periods"]:
            v["periods"][k].update(eps_diluted=0.01, revenue_m=0.01)
        v.update(eps_normalized={k: 0.01 for k in v["eps_normalized"]}, revenue_usd_b={k: 0.01 for k in v["revenue_usd_b"]},
                 diluted_shares_m={"2099": 1.0}, groups=[["PLANTED", 1, -99]],
                 **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "business_quote", "competition_quote",
                                            "challenge_quote", "regulation_quote", "groups_basis", "fcf_label")},
                 **{k: -99.0 for k in ("prev_fy_op_margin", "check_pretax_margin", "tax_rate", "fcf_b", "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        f["restatements"].append({"published": later, "source": last["source"], "fy": 2007, "eps_diluted": 0.01, "quote": "PLANTED",
                                  "why": "PLANTED"})
        f["guide_words"].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED",
                               "note": "PLANTED"})
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        # (PM 2010-2013) a numeric 8-K revision of the year's range, a repurchase program's text and a theme reading
        f.setdefault("guides", []).append({"published": later, "source": last["source"], "fy": int(later[:4]), "eps": [0.01, 0.02],
                                           "basis": "reported", "quotes": ["PLANTED"]})
        f.setdefault("buyback_programs", []).append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        f.setdefault("theme_reads", []).append({"theme": "CLOUD", "published": later, "source": last["source"], "reading": "PLANTED"})
        # (PM 2014-2017) a forecast's revenue words, heated tobacco units in the volume table and the readings of the 2015 themes
        last["guide"]["revenue_words"] = "PLANTED"
        last["raw"] = dict(last["raw"], vol_cig_htu_m=1.0, vol_cig_htu_prior_m=100.0)
        for th in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        # (PM 2018-2021) an 8-K forecast with a one-sided bound and a net revenue growth guide, and the readings of EV and CRYPTO
        f["guides"].append({"published": later, "source": last["source"], "fy": int(later[:4]), "eps": None, "eps_bound": "PLANTED",
                            "basis": "reported", "quotes": ["PLANTED"], "rev_growth": [-40.0, -30.0], "rev_quote": "PLANTED"})
        for th in ("EV", "CRYPTO"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        # (PM 2022-2026) an adjusted operating income margin step guide, the volume and excise notes and the readings of GENAI and GLP1
        last["guide"].update(margin_step_bp=[-900, -800], margin_quote="PLANTED")
        last.update(vol_note="PLANTED", excise_note="PLANTED")
        for th in ("GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "reading": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                dd = json.load(fh)
            rr = dd["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(dd, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
if TICKER == "CHTR":   # no CHTR date is built (retro/README.md, "CHTR 2008-2009"), so the test is the gate's: in memory, a later 10-K
                       # vintage with a positive full year for both issuers, a later listing and a later series start; every weekly date
                       # before CUTOFF must keep its exact refusal, and the planted vintage must change the refusal of the dates after it
    sys.path.insert(0, os.path.join(ROOT, "retro"))
    import build_chtr
    with open(FACTS, encoding="utf-8") as fh:
        f0 = json.load(fh)
    f1 = copy.deepcopy(f0)
    chtr0, spx0 = build_chtr.trading_days("CHTR"), build_chtr.trading_days("^GSPC")
    # (2018-2021) where the real facts already let the dates after the plant pass the gate, the planted vintage holds only losses, so
    # that the control still sees it; before that, a positive year
    probe = [d for d in sorted(spx0) if d >= later][:1]
    sign = -1 if probe and not build_chtr.gate(probe[0], f0, {k: c for k, c in chtr0.items() if k <= probe[0]}) else 1
    yr = lambda who: {"issuer": who, "start": "PLANTED", "end": "PLANTED", "months": 12, "revenue_m": 0.01, "eps_diluted": 99.99 * sign,
                      "eps_continuing": 99.99 * sign, "diluted_shares_m": 1.0}
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "fy_label": "FY99",
                                   "periods": {"2098": yr("Predecessor"), "2099": yr("Successor")}})
    f1["listings"].append({"published": later, "source": "PLANTED", "issuer": "Successor", "exchange": "PLANTED", "symbol": "PLANTED"})
    # (2014-2017, retro/README.md, "CHTR 2014-2017") a later Q4 release with a positive year and a later one-off test that would
    # exclude every year of every vintage: neither may reach a date before the cutoff
    f1.setdefault("q4_actuals", []).append({"published": later, "source": "PLANTED", "fy": 2097,
                                            "period": {**yr("Charter Communications, Inc."), "start": "2097-01-01"}})
    for v in f1["history_vintages"]:
        if v["published"] < cutoff or v["source"] == "PLANTED":
            continue
        v.setdefault("one_off_tests", {})
        for k in v["periods"]:
            v["one_off_tests"].setdefault(k, {"fy": k, "kind": "PLANTED", "income_attributable_m": 1, "items_after_tax_m": 99,
                                              "income_without_m": -98, "distorted": True, "figure_without_published": None,
                                              "item": "PLANTED"})
    chtr, spx = build_chtr.trading_days("CHTR"), build_chtr.trading_days("^GSPC")
    before = build_chtr.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
    nxt = min([v["published"] for v in f0["history_vintages"] if v["published"] > later] + ["9999-12-31"])   # a real later vintage
    after = [d for d in build_chtr.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
             if d < nxt]                                                                                     # replaces the plant
    g = lambda d, f: build_chtr.gate(d, f, {k: c for k, c in chtr.items() if k <= d})
    changed = [d for d in before if g(d, f0) != g(d, f1)]
    moved = [d for d in after if g(d, f0) != g(d, f1)]
    print(f"{len(before)} weekly dates before {cutoff}: {len(changed)} refusals changed by the planted later facts; "
          f"control: {len(moved)} of {len(after)} dates after {later} changed")
    gate_bad = bool(changed) or len(moved) != len(after)
    # (2018-2021, retro/README.md, "CHTR 2018-2021") the built models: on disk, every kind of fact the builder reads planted after the
    # cutoff with absurd values (a print, a vintage with its model fields and a year that would be distorted, the streaming words, a
    # guide, a dividend, a listing, a no-dividend statement), and every price of CHTR and the S&P 500 from the cutoff on times 10; every
    # model dated before the cutoff must rebuild byte for byte with no planted text
    built = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
    if not built:
        print(f"0 models before {cutoff}: the model test does not apply")
        sys.exit(1 if gate_bad else 0)
    backup = tempfile.mkdtemp()
    saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}
    for p, b in saved.items():
        shutil.copy(p, b)
    mchanged = mplanted = ["not run"]
    try:
        f = copy.deepcopy(f0)
        last = copy.deepcopy(max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"]))
        last.update(published=later, release=later, release_time="PLANTED (before the open)", quarter="Q9 2099", sales_b=0.01,
                    sales_pct=-60.0, rel_pct=-60.0, ocf_margin=1.0, ocf_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0,
                    capex_pct=99.0, capex_bp=999.0, eps_q=0.01, eps_q_prior=9.99, diluted_shares_m=1.0, cash_note="PLANTED",
                    next_print="PLANTED", capex_outlook="PLANTED",
                    raw={k: 1.0 for k in last["raw"]})
        f["prints"].append(last)
        v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
        v.update(published=later, source=last["source"], fy_label="FY99")
        for k in v["periods"]:
            v["periods"][k].update(eps_diluted=0.01, revenue_m=0.01, diluted_shares_m=1.0)
        v["periods"]["2099"] = {**v["periods"][max(v["periods"])], "start": "2099-01-01", "end": "2099-12-31"}
        v["one_off_tests"] = {**v.get("one_off_tests", {}), **{k: {"fy": k, "kind": "PLANTED", "income_attributable_m": 1,
                                                                   "items_after_tax_m": 99, "income_without_m": -98, "distorted": True,
                                                                   "figure_without_published": None, "item": "PLANTED"}
                                                               for k in ("2018", "2019", "2020")}}
        if "model" in v:
            v["model"] = {**{k: "PLANTED" for k, x in v["model"].items() if isinstance(x, str)},
                          **{k: -99.0 for k, x in v["model"].items() if isinstance(x, (int, float)) and not isinstance(x, bool)},
                          "groups": [["PLANTED", 1, -99]], "business_quote": "We are a leading broadband connectivity company and cable operator PLANTED."}
        f["history_vintages"].append(v)
        for e in [e for e in f["events"] if e["published"] < cutoff][-1:]:
            f["events"].append({**copy.deepcopy(e), "id": "PLANTED", "published": later, "doc": "PLANTED", "risk_quote": "PLANTED",
                                "risk_short": "PLANTED", "offering": "PLANTED", "offering_short": "PLANTED"})
        f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2]})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["listings"].append({"published": later, "source": last["source"], "issuer": "PLANTED", "exchange": "PLANTED", "symbol": "PLANTED"})
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        f["q4_actuals"].append({"published": later, "source": last["source"], "fy": 2099,
                                "period": {**yr("Charter Communications, Inc."), "start": "2099-01-01"}})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            r = d["chart"]["result"][0]
            for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(r["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *built], check=True, capture_output=True)
        mchanged = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        mplanted = [d for d in built if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(built)} models before {cutoff}: {len(mchanged)} files changed, {len(mplanted)} models contain planted text")
    finally:
        for p, b in saved.items():
            shutil.copy(b, p)
        git("checkout", "--", OUTDIR)
    sys.exit(1 if gate_bad or mchanged or mplanted else 0)
dates = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ARCHIVE, "20*")) if os.path.basename(d) < cutoff)
backup = tempfile.mkdtemp()
changed = planted = ["not run"]
saved = {p: os.path.join(backup, f"{i}.json") for i, p in enumerate([FACTS] + CACHE)}   # two files are named ACN.json
for p, b in saved.items():
    shutil.copy(p, b)
try:
    with open(FACTS, encoding="utf-8") as fh:
        f = json.load(fh)
    last = copy.deepcopy(max(f["prints"], key=lambda p: p["published"] if p["published"] < cutoff else ""))
    last.pop("fy_actual", None)
    last.pop("servings_later", None)
    last.pop("seg_later", None)
    own = set(last)
    last.update(published=later, **PLANT)
    if TICKER == "BKR" and last.get("era"):   # the company listed in 2017: the planted print keeps only that company's fields, absurd
        for k in set(last) - own:
            del last[k]
        last.update(quarter="Q1 2099", fy=2099, q=1, release="PLANTED", sales_b=0.01, sales_pct=-60.0, orders_pct=-60.0, gross_margin=1.0,
                    gross_margin_bp=-999.0, seg_margin=1.0, seg_margin_bp=-999.0, op_margin=-50.0, op_margin_bp=-999.0, eps_q=0.01,
                    eps_q_prior=9.99, eps_note="PLANTED", diluted_shares_m=1.0, cash_b=99.0, cash_note="PLANTED", capex_note="PLANTED",
                    rpo_note="PLANTED", next_print="PLANTED", cash_return_text="PLANTED", sales_note="PLANTED", orders_note="PLANTED",
                    seg_note="PLANTED", margin_note="PLANTED", segments_note="PLANTED", period_end="PLANTED", basis_note="PLANTED",
                    raw=dict(orders_m=1, orders_prior_m=99, rev_m=4, rev_prior_m=400, cor_m=4, cor_prior_m=1, segoi_m=-99, segoi_prior_m=99,
                             oi_m=-99, oi_prior_m=99, ofs_m=1, ofs_prior_m=100, ofe_m=1, ofe_prior_m=100, tps_m=1, tps_prior_m=100,
                             ds_m=1, ds_prior_m=100))
        if "segments" in last:
            last["segments"] = [["PLANTED", 4, 400]]
    f["prints"].append(last)
    if "guides" in f:      # a guide for every fiscal year in the fact sheet, and a dividend
        for y in {g["fy"] for g in f["guides"]} | {2099}:
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2],
                                "rev_guide": [-40, -30], "rev_guide_label": "PLANTED", "volume_guide": [-50, -40], **GUIDE_PLANT})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
    if TICKER == "AAPL":   # a later withdrawal of every field of every guided quarter (the update of 2020-02-17 rule)
        for g in [g for g in f["guides"] if g["published"] < cutoff and "sales_usd_b" in g.get("q_guide", {})]:
            f["guides"].append({"fy": g["fy"], "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "q_guide": {"quarter": g["q_guide"]["quarter"],
                                            "withdrawn": ["sales_usd_b", "eps", "gm_pct", "opex_usd_b", "oie_usd_b", "tax_pct"]}})
    if TICKER == "NKE":    # futures orders that a filing after CUTOFF first states, on the last print before it
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if p0.get("futures_later", {}).get("published", cutoff) >= cutoff:     # a real one public before CUTOFF stays
            p0["futures_later"] = {"published": later, "source": p0["source"], "futures_pct": -60.0, "futures_fx_pp": -99.0,
                                   "futures_b": 0.01, "futures_note": "PLANTED", "futures_fx_note": "PLANTED"}
    if TICKER == "PEP":    # total servings that a filing after CUTOFF first states, on the last print before it (servings_later)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if p0["servings_pct"] is None and p0.get("servings_later", {}).get("published", cutoff) >= cutoff:
            p0["servings_later"] = {"published": later, "source": p0["source"], "pct": -60.0, "note": "PLANTED"}
    if TICKER == "AVGO":   # a later guide for every quarter or fiscal year guided before CUTOFF, with absurd values (the latest guide
                           # for a quarter or year wins), absurd margin levels, and a later withdrawal of every fiscal year guided before it
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            f["guides"].append({**copy.deepcopy(g), "published": later, "doc": "PLANTED", "seq_pct": [-50, -40], "level_m": [0.5, 0.6],
                                "yoy_pct": [-99, -98], "quote": "PLANTED", "display": "PLANTED",
                                **({"op_margin_guide_pct": [1.0, 2.0], "margin_quote": "PLANTED"} if "op_margin_guide_pct" in g else {})})
        for y in sorted({(g["fy"], g["period"]) for g in f["guides"] if g.get("period") and g["published"] < cutoff}):
            f["guides"].append({"fy": y[0], "published": later, "source": last["source"], "doc": "PLANTED", "period": y[1],
                                "withdrawn": True, "quote": "PLANTED", "display": "PLANTED"})
    if "capital_return" in f:      # AAPL: a capital return statement (catalyst 5)
        f["capital_return"].append({"published": later, "source": last["source"], "doc": "PLANTED", "text": "PLANTED"})
    if "splits" in f:      # a split announced after CUTOFF, on a split date of the price data after CUTOFF
        with open(CACHE[0]) as fh:
            r = json.load(fh)["chart"]["result"][0]
        off = r["meta"]["gmtoffset"]
        days = sorted(dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
                      for v in r.get("events", {}).get("splits", {}).values())
        if TICKER in ("NEE", "DHR"):   # (NEE 2018-2021; DHR 2010-2013, the 2010-06-14 split) plant only on a later split date
                                       # without a record
            days = [d for d in days if d not in {s["effective"] for s in f["splits"]}
                    | ({x["effective"] for x in f.get("distributions", [])} if TICKER == "DHR" else set())]   # (DHR 2014-2017)
        f["splits"] += [{"published": later, "source": last["source"], "effective": d, "ratio": 10, "note": "PLANTED"}
                        for d in days if d > later][:1]
    if TICKER == "MSFT":   # a later range for every quarter guided in the fact sheet, with absurd values (the latest guide for a quarter
                           # wins): a later guide may never reach an earlier date
        for q in sorted({g["q_guide"]["quarter"] for g in f["guides"] if "q_guide" in g}):
            f["guides"].append({"fy": 2000 + int(q.split("FY")[1]), "published": later, "source": last["source"], "doc": "PLANTED",
                                "eps_guide": [0.1, 0.2], "q_guide": {**GUIDE_PLANT["q_guide"], "quarter": q}})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):   # and a later withdrawal of every guided year
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": True,
                                "quote": "PLANTED", "opex_guide_usd_b": [0.1, 0.2]})
    if TICKER == "SHW":    # a later range for every quarter guided in the fact sheet, with absurd values (the latest guide for a quarter
                           # wins): a later guide may never reach an earlier date
        for q in sorted({g["q_guide"]["quarter"] for g in f["guides"] if "q_guide" in g}):
            f["guides"].append({"fy": int(q.split()[1]), "published": later, "source": last["source"], "doc": "PLANTED",
                                "eps_guide": [0.1, 0.2], "rev_guide": [-40, -30], "fy_words": "PLANTED",
                                "q_guide": {**GUIDE_PLANT["q_guide"], "quarter": q}})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last.update(restates={y: 0.01 for y in v0["eps_normalized"]}, restates_note="PLANTED")
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):   # and a later withdrawal of every guided field
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "fy_words": "PLANTED",
                                "withdrawn": ["rev_guide", "eps_guide"]})
    if TICKER == "RCL":    # a later range for every quarter guided in the fact sheet, with absurd values (the latest guide for a quarter
                           # wins): a later guide may never reach an earlier date
        # (and a later dollar revenue guide for each, read against a planted year-ago quarter: the 'q_rev' field of RCL 2022-2026)
        for q in sorted({g[k]["quarter"] for g in f["guides"] for k in ("q_guide", "q_rev") if k in g}):
            f["guides"].append({"fy": int(q.split()[1]), "published": later, "source": last["source"], "doc": "PLANTED",
                                "eps_guide": [0.1, 0.2], **{k: v for k, v in GUIDE_PLANT.items() if k != "q_guide"},
                                "q_guide": {**GUIDE_PLANT["q_guide"], "quarter": q},
                                "q_rev": {"quarter": q, "level_b": [0.01, 0.02], "prior_k": 1, "prior_source": last["source"],
                                          "prior_label": "PLANTED", "quote": "PLANTED"}})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last.update(restates={y: 0.01 for y in v0["eps_normalized"]}, restates_note="PLANTED")
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):   # a later withdrawal and outlook in words (RCL 2018-2021)
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn_quote": "PLANTED",
                                "withdrawn": ["eps_guide", "fy_rev", "fy_display", "q_guide", "note"]})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED"})
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if p0.get("stats_later", {}).get("published", cutoff) >= cutoff:     # a real one public before CUTOFF stays
            p0["stats_later"] = {"published": later, "source": p0["source"], "apcd": 1, "apcd_prior": 99, "occ": 1.0, "occ_prior": 99.0,
                                 "capacity_pct": -99.0, "occupancy": 1.0, "occupancy_bp": -9800.0}
        fa = copy.deepcopy(max((p for p in f["prints"] if "fy_actual" in p and p["published"] < cutoff), key=lambda p: p["published"])["fy_actual"])
        fa.update(fy=2099, fy_label="FY99", eps_normalized=None, excluded_note="PLANTED", normalization_note="PLANTED", revenue_usd_b=0.01)
        last.update(fy_actual=fa, no_ny_ncc=True, no_ny_ncc_note="PLANTED", ratio_note="PLANTED", ytd_sales_pct=-99.0, ytd_label="PLANTED")
    if TICKER == "MAR":    # a later range for every quarter guided in the fact sheet, with absurd values (the latest guide for a quarter
                           # wins): a later guide may never reach an earlier date; and absurd full-year actuals on the planted print
        for q in sorted({g["q_guide"]["quarter"] for g in f["guides"] if "q_guide" in g}):
            f["guides"].append({"fy": int(q.split()[1]), "published": later, "source": last["source"], "doc": "PLANTED",
                                "eps_guide": [0.1, 0.2], **{k: v for k, v in GUIDE_PLANT.items() if k != "q_guide"},
                                "q_guide": {**GUIDE_PLANT["q_guide"], "quarter": q}})
        withfy = [p for p in f["prints"] if "fy_actual" in p]           # before the first Q4 print, the earliest one's fields, planted later
        fa = copy.deepcopy(max([p for p in withfy if p["published"] < cutoff] or withfy[:1], key=lambda p: p["published"])["fy_actual"])
        fa.update(fy=2099, fy_label="FY99", eps_normalized=0.01, normalization_note="PLANTED", revenue_usd_b=0.01, revpar_pct=-99.0,
                  op_margin=-99.0, fees_pct=-99.0, tax_note="PLANTED", op_margin_note="PLANTED", doc="PLANTED")
        last["fy_actual"] = fa
    if TICKER == "BKR":    # absurd full-year actuals on the planted print (before the first Q4 print, the earliest one's fields)
        withfy = [p for p in f["prints"] if "fy_actual" in p]
        fa = copy.deepcopy(max([p for p in withfy if p["published"] < cutoff] or withfy[:1], key=lambda p: p["published"])["fy_actual"])
        fa.update(fy=2099, fy_label="FY99", eps_normalized=0.01, normalization_note="PLANTED", revenue_usd_b=0.01, diluted_shares_m=1.0,
                  op_margin=-99.0, op_margin_note="PLANTED", sales_growth=-99.0, na_pct=-99.0, na_note="PLANTED", check_pretax_margin=-99.0,
                  check_pretax_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        fa["restates"] = {y: 0.01 for y in v0["eps_normalized"]}          # and a restatement of every year (BKR 2010-2013)
        if last.get("era"):    # the company listed in 2017: its own full-year fields (BKR 2018-2021)
            for k in ("na_pct", "na_note", "restates", "one_off_test"):
                fa.pop(k, None)
            fa.update(orders_pct=-99.0, orders_note="PLANTED", sales_note="PLANTED", eps_basis="company adjusted", restates_note="PLANTED",
                      restates={y: 0.01 for y in list(v0["eps_normalized"]) + list(v0.get("eps_excluded", {}))})   # every year, the excluded too (BKR 2022-2026)
        last["fy_actual"] = fa
        # a later display-only outlook for every quarter an 8-K guides, and for the quarters after the last print before CUTOFF
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        nxt = [f"Q{(p0['q'] + k - 1) % 4 + 1} {p0['fy'] + (p0['q'] + k - 1) // 4}" for k in (1, 2)]
        for q in sorted({g["quarter"] for g in f["guides"] if "quarter" in g} | set(nxt)):
            f["guides"].append({"fy": int(q.split()[1]), "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q,
                                "display": "PLANTED"})
        if last.get("era"):    # a later fiscal-year revenue guide in dollars for the year of the last print and the next (BKR 2022-2026)
            for y in (p0["fy"], p0["fy"] + 1):
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "rev_guide_m": [1, 2],
                                    "rev_guide_note": "PLANTED"})
        if last.get("era"):    # the planted guides and dividend belong to the company listed in 2017
            for x in f["guides"] + f["dividends"]:
                if x["published"] == later:
                    x["era"] = last["era"]
    if TICKER == "WMT":    # a later range for every quarter guided in the fact sheet, with absurd values (the latest guide for a quarter
                           # wins): a later guide may never reach an earlier date
        for q in sorted({g["q_guide"]["quarter"] for g in f["guides"] if "q_guide" in g}):
            f["guides"].append({"fy": 2000 + int(q.split("FY")[1]), "published": later, "source": last["source"], "doc": "PLANTED",
                                "eps_guide": [0.1, 0.2], "rev_guide": [-40, -30], "eps_guide_note": "PLANTED",
                                "fy_words": "PLANTED", "rev_guide_note": "PLANTED", "rev_basis": "PLANTED",
                                "q_guide": {**GUIDE_PLANT["q_guide"], "quarter": q}})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last.update(restates={y: 0.01 for y in v0["eps_normalized"]}, restates_note="PLANTED")
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):   # and a later withdrawal of every guided field
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn_quote": "PLANTED",
                                "withdrawn": ["rev_guide", "eps_guide", "rev_words"], "fy_words": "PLANTED"})
            # and a still later EPS guide stated as growth on the last full year (WMT 2021-2023)
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_growth": [-99, -98], "eps_growth_note": "PLANTED"})
    if "listings" in f:    # PEP: an exchange change announced and effective after CUTOFF
        f["listings"].append({"published": later, "effective": later, "exchange": "PLANTED", "source": last["source"], "note": "PLANTED"})
    v = copy.deepcopy(max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"]))
    v.update(published=later, why="PLANTED", company="PLANTED")
    v["eps_normalized"] = {**v["eps_normalized"], "2099": 0.01}
    f["history_vintages"].append(v)
    if TICKER == "RCL":    # a later vintage excluding a year (RCL 2018-2021), with a tax line and Net Cruise Costs without Net Yields (RCL 2022-2026)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(tax_rate=0.99, tax_note="PLANTED", other_expense_note="PLANTED", units_note="PLANTED", prev_fy_ny_pct=None,
                 prev_fy_ncc_pct=-99.0)
    if TICKER == "PFE":    # absurd full-year actuals on the planted print, for the year after the latest vintage
        last["fy_actual"] = {"fy": int(max(v["eps_normalized"])), "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99,
                             "tax_note": "PLANTED"}
        # a later print restating every year of the history (the 'restates' field of PFE 2010-2013)
        last["restates"] = {y: {"eps": 0.01, "revenue_usd_b": 0.01} for y in v["eps_normalized"] if y != "2099"}
        last["restates_note"] = "PLANTED"
        last.pop("reissued", None)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}     # a later vintage excluding a year (PFE 2018-2021)
        # a later Q4 print whose full-year actuals exclude its own year (the 'excluded_note' of PFE 2022-2026)
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        q4.pop("restates", None)
        f["prints"].append(q4)
        # a later withdrawal of every guided field of every guided year, with the GAAP-EPS policy words (PFE 2014-2017)
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn_quote": "PLANTED",
                                "eps_none": "PLANTED", "withdrawn": ["eps_guide", "rev_guide_usd_b", "eps_adj"]})
        # a later reissue of the last print before CUTOFF with absurd figures and full-year actuals (the 'reissued' field of PFE 2014-2017)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if p0.get("reissued", {}).get("published", cutoff) >= cutoff:     # a real reissue public before CUTOFF stays
            p0["reissued"] = {"published": later, "source": last["source"], "release_time": "PLANTED", "note": "PLANTED",
                              "raw": {"pretax_m": -99999, "diluted_shares_m": 1}, "pretax_margin": -999.0, "pretax_margin_bp": -99999.0,
                              "eps_q": -9.99, "diluted_shares_m": 1.0,
                              "fy_actual": {"eps_normalized": 0.01, "normalization_note": "PLANTED", "pretax_margin": -50.0,
                                            "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED"}}
    if TICKER == "BMY":    # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF, and a
                           # later print restating every year of the history (the 'restates' field, as for PFE)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        # the year after the latest reported one (an excluded year is reported: BMY 2014-2017's 2015)
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["restates"] = {y: {"eps": 0.01, "revenue_usd_b": 0.01} for y in v0["eps_normalized"]}
        last["restates_note"] = "PLANTED"
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}     # a later vintage excluding a year (BMY 2014-2017)
        # a later Q4 print whose full-year actuals exclude its own year (the 'excluded_note' of BMY 2014-2017, 2015)
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        q4.pop("restates", None)
        f["prints"].append(q4)
    if TICKER == "LLY":    # absurd full-year actuals on the planted print, for the year after the latest vintage (or Q4 print) before
                           # CUTOFF; a later Q4 print whose full-year actuals exclude its own year; U.S. and outside-U.S. growth that a
                           # 10-Q after CUTOFF first states, on the last print before it (geo_later, the PEP servings_later rule); a later
                           # vintage excluding a year; and a still later loss range for every guided year (the loss-guide rule)
        last.pop("geo_later", None)              # the planted print states its own split
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        y0 = max(rep_y) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED",
                             # (LLY 2010-2013) a restatement of every year the latest vintage reports, and the revenue label
                             "restates_revenue": {y: 0.01 for y in v0["revenue_usd_b"]}, "restates_revenue_note": "PLANTED",
                             "revenue_label": "PLANTED"}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if p0.get("us_pct") is None and p0.get("geo_later", {}).get("published", cutoff) >= cutoff:
            p0["geo_later"] = {"published": later, "source": p0["source"], "us_pct": -60.0, "intl_pct": -60.0, "us_b": None, "intl_b": None,
                               "note": "PLANTED"}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-0.2, -0.1], "eps_adj": [0.1, 0.2], "note": "PLANTED",
                                "rev_guide_usd_b": [0.1, 0.2], "rev_label": "PLANTED", "adj_why": "PLANTED"})
    if TICKER == "ABT":    # absurd full-year actuals on the planted print, for the year after the latest vintage (or Q4 print) before
                           # CUTOFF; a later Q4 print whose year is excluded; a later vintage with planted texts, figures, groups, window
                           # start, excluded and first excluded years; later guides (GAAP, specified items, words, a loss range) for every
                           # year guided before CUTOFF and the cutoff's year and the next; a later distribution (ABT 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        y0 = max(rep_y) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED",
                             "revenue_label": "PLANTED"}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98"}
        f["prints"].append(q4)
        v.update(eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, pe_window_start="2098-01-01",
                 eps_first_excluded={"2097": "PLANTED"}, normalization="PLANTED", business_line="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", fcf_b=999.0,
                 fcf_note="PLANTED", cash_b=999.0, cash_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", prev_fy_pretax_margin=-50.0,
                 prev_fy_pretax_margin_note="PLANTED", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for k, extra in enumerate(({"eps_guide": [0.3, 0.4], "eps_adj": [0.5, 0.6], "adj_why": "PLANTED", "eps_quote": "PLANTED"},
                                       {"note": "PLANTED"}, {"eps_guide": [-0.2, -0.1], "note": "PLANTED"})):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1 + k)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", **extra})
        f["distributions"].append({"effective": later, "yahoo_factor": 9.99, "source": last["source"], "kind": "PLANTED", "note": "PLANTED",
                                   "business_line_after": "PLANTED", "business_after_quote": "PLANTED"})   # (ABT 2010-2013)
        # (ABT 2014-2017) the planted print restates every year of the vintage (one excluded), the later Q4 print excludes its own
        # year, the later vintage reads the themes in planted words, and the planted print states a comparable operational growth
        last["fy_actual"]["restates"] = {y: {"eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "note": "PLANTED",
                                             **({"excluded": "PLANTED"} if k == 0 else {})}
                                         for k, y in enumerate(sorted(v0["revenue_usd_b"]))}
        last["raw"]["comparable_op_pct"] = 99.9
        f["prints"][-1]["fy_actual"]["excluded"] = "PLANTED"
        v.update(theme_note="PLANTED")
        # (ABT 2018-2021) later organic sales guides, a later suspension and later 'at least' bounds for every guided year and the
        # cutoff's year and the next; the planted print's organic U.S. and international growth
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for k, extra in enumerate(({"eps_guide": [0.3, 0.4], "rev_guide": [-99.0, -98.0], "rev_quote": "PLANTED"},
                                       {"withdrawn": True, "withdrawn_quote": "PLANTED"},
                                       {"eps_bound": "PLANTED", "eps_adj_bound": "PLANTED"})):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=5 + k)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", **extra})
        last["raw"].update(organic_us_pct=-99.0, organic_intl_pct=-99.0)
        # (ABT 2022-2026) later adjusted-only guides, sales-guide texts, organic ranges, a comparable basis end and margin outlooks for
        # every guided year and the cutoff's year and the next; a later deal of every kind and a later GLP-1 quote; the later vintage's
        # theme readings and carried years; the planted print's comparable growth
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for k, extra in enumerate(({"eps_adj": [0.5, 0.6], "eps_adj_only": "PLANTED", "rev_guide": [-97.0, -96.0], "rev_quote": "PLANTED"},
                                       {"rev_text": "PLANTED", "rev_basis_end": "PLANTED", "margin_text": "PLANTED"})):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=8 + k)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", **extra})
        for kind in ("agreed", "completed", "intention"):
            f.setdefault("deals", []).append({"published": later, "source": last["source"], "kind": kind, "deal": "PLANTED",
                                              "quote": "PLANTED"})
        f.setdefault("theme_quotes", []).append({"published": later, "source": last["source"], "theme": "GLP1", "quote": "PLANTED",
                                                 "reading": "PLANTED"})
        v.update(genai_reading="PLANTED", glp1_reading="PLANTED", carried_from={"2099": "PLANTED"})
        last["raw"].update(comparable_pct=99.9, summary_layout="PLANTED")
    if TICKER == "MRK":    # (the ABT block) absurd full-year actuals on the planted print, for the year after the latest vintage (or
                           # Q4 print) before CUTOFF; a later Q4 print whose year is excluded; a later vintage with planted texts, figures,
                           # groups, window start, excluded and first excluded years; later guides (GAAP, non-GAAP, a distorted range, a
                           # withdrawal, a loss range) for every year guided before CUTOFF and the cutoff's year and the next; a later
                           # pending deal and successor registrant (MRK 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        y0 = max(rep_y) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED",
                             "revenue_label": "PLANTED"}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98", "excluded": "PLANTED"}
        f["prints"].append(q4)
        v.update(eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, pe_window_start="2098-01-01",
                 eps_first_excluded={"2097": "PLANTED"}, normalization="PLANTED", business_line="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", fcf_b=999.0,
                 fcf_note="PLANTED", cash_b=999.0, cash_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", prev_fy_pretax_margin=-50.0,
                 prev_fy_pretax_margin_note="PLANTED", why="PLANTED", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for k, extra in enumerate(({"eps_guide": [0.3, 0.4], "eps_adj": [0.5, 0.6], "eps_quote": "PLANTED"},
                                       {"eps_guide": [0.1, 0.2], "eps_adj": [0.7, 0.8], "distorted": "PLANTED"},
                                       {"withdrawn": "PLANTED"}, {"eps_guide": [-0.2, -0.1], "eps_adj": [0.1, 0.2]})):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1 + k)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", **extra})
        f.setdefault("pending_deals", []).append({"published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        f.setdefault("successor_issuers", []).append({"effective": later, "published": later, "sources": [last["source"]],
                                                      "predecessor": "PLANTED", "successor": "PLANTED",
                                                      "quotes": ["PLANTED", "PLANTED", "PLANTED"], "reading": "PLANTED"})
        # (MRK 2010-2013) later revenue outlooks (dollars, constant currency, a converted decline, words) and one-off test texts for every
        # year guided before CUTOFF and the cutoff's year and the next; a later geography on every earlier print (geo_later) and a later
        # revision of every earlier print and its year (restated); the planted Q4 print restating every year of the vintage; the later
        # vintage citing the planted print in its notes
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for k, extra in enumerate(({"rev_guide_usd_b": [0.1, 0.2], "rev_quote": "PLANTED", "one_off_test": "PLANTED",
                                        "rev_basis_note": "PLANTED"},     # (MRK 2014-2017) a planted basis note
                                       {"rev_growth_lc": [-60.0, -50.0], "rev_note": "PLANTED", "rev_quote": "PLANTED"},
                                       {"rev_growth_nominal": [-70.0, -60.0], "rev_fx_points": -9.0, "rev_growth_lc": [-61.0, -51.0],
                                        "rev_note": "PLANTED", "rev_quote": "PLANTED"},
                                       {"rev_words": "PLANTED"})):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=5 + k)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", **extra})
        for p in [p for p in f["prints"] if p["published"] < cutoff]:
            r = p["raw"]
            if p.get("geo_later") and p["geo_later"]["published"] < cutoff:   # a later split already public stays (Q4 2009's)
                p["restated"] = p.get("restated", [])
            else:
                p["geo_later"] = {"published": later, "source": last["source"], "us_m": r["rev_m"] - 1, "intl_m": 1.0,
                                  "us_prior_m": 1.0, "intl_prior_m": 99.0, "note": "PLANTED",
                                  "us_pct": round(((r["rev_m"] - 1) / 1.0 - 1) * 100, 1), "intl_pct": round((1.0 / 99.0 - 1) * 100, 1)}
            p["restated"] = p.get("restated", []) + [{"published": later, "source": last["source"], "note": "PLANTED",
                                                      "raw": {"pretax_m": -99.0},
                                                      "pretax_margin": round(-99.0 / r["rev_m"] * 100, 2),
                                                      "pretax_margin_bp": round((-99.0 / r["rev_m"] - r["pretax_prior_m"] / r["rev_prior_m"]) * 10000, 1),
                                                      "eps_q": -9.99,
                                                      **({"fy_actual": {"eps_gaap": 0.01, "eps_normalized": 0.01, "normalization_note": "PLANTED",
                                                                        "tax_rate": 0.99, "tax_note": "PLANTED"}} if p.get("fy_actual") else {})}]
        last["fy_actual"]["restates"] = {y: {"eps": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
        v["note_sources"] = [last["source"]]
        # (MRK 2014-2017) the later vintage reading every registered theme with planted words
        v["theme_reads"] = {k: "PLANTED" for k in json.load(open(os.path.join(ROOT, "retro", "taxonomy_eras.json")))["themes"]}
        # (MRK 2018-2021) later stated sales growth and GAAP basis notes for every year guided before CUTOFF and the cutoff's year and
        # the next; a later note on every distribution; a later distribution and a later pending deal it would close
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=9)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "rev_guide_usd_b": [0.1, 0.2], "rev_quote": "PLANTED",
                                "rev_growth_stated": [-80.0, -70.0], "rev_growth_note": "PLANTED", "eps_basis_note": "PLANTED"})
        for x in f.get("distributions", []):
            x["later_notes"] = x.get("later_notes", []) + [{"published": later, "source": last["source"], "note": "PLANTED"}]
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "source": last["source"], "kind": "PLANTED",
                                                  "completed_source": last["source"], "note": "PLANTED", "completed_note": "PLANTED"})
        f["pending_deals"].append({"published": later, "source": last["source"], "quote": "PLANTED", "closed_by_distribution": True,
                                   "note": "PLANTED"})
        # (MRK 2022-2026) later non-GAAP-only outlooks (adj_only) for every year guided before CUTOFF and the cutoff's year and the
        # next; the planted Q4 print restating every second year of the vintage as distorted on a restated basis (with revenue and
        # shares), the others at a planted EPS
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=10)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_adj": [9.1, 9.2], "eps_adj_quote": "PLANTED",
                                "adj_only": "PLANTED", "rev_guide_usd_b": [0.1, 0.2], "rev_quote": "PLANTED"})
        last["fy_actual"]["restates"] = {y: ({"eps": 0.01, "note": "PLANTED", "excluded": "PLANTED", "revenue_usd_b": 0.01,
                                              "diluted_shares_m": 1.0} if int(y) % 2 else {"eps": 0.01, "note": "PLANTED"})
                                         for y in v0["eps_normalized"]}
    if TICKER == "AMGN":   # absurd full-year actuals on the planted print, for the year after the latest vintage (or Q4 print) before
                           # CUTOFF; a later Q4 print whose full-year actuals exclude its own year; a later vintage excluding a year; a
                           # later withdrawal of every guided year's revenue range, then a still later loss range (the loss-guide rule)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        y0 = max(rep_y) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED",
                             "revenue_label": "PLANTED", "restates_revenue": {y: 0.01 for y in v0["revenue_usd_b"]},
                             "restates_revenue_note": "PLANTED",
                             # (AMGN 2010-2013) a restated prior-year EPS for every year of the vintage
                             "restates_eps": {y: 0.01 for y in v0["eps_normalized"]}, "restates_eps_note": "PLANTED"}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later, lc_pct=None)   # (AMGN 2010-2013) no growth ex-FX stated
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(pe_window_start="2098-01-01", eps_first_excluded={"2097": "PLANTED"})
        # (AMGN 2010-2013) a later dividend rate, and the later vintage's own
        v.update(dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED")
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "rev_withdrawn": "PLANTED"})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-0.2, -0.1], "eps_adj": [0.1, 0.2], "note": "PLANTED"})
            # (AMGN 2014-2017) a still later guide with a planted adjusted-EPS label, then a words-only guide (a note, no range)
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-0.3, -0.2], "eps_adj": [0.3, 0.4],
                                "eps_adj_label": "PLANTED", "rev_guide_usd_b": [0.3, 0.4], "rev_label": "PLANTED",
                                "adj_why": "PLANTED"})   # (AMGN 2018-2021) a planted note on what the non-GAAP figure removes
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "note": "PLANTED"})
        v.update(recast_note="PLANTED", fcf_note="PLANTED", fcf_b=999.0)   # (AMGN 2014-2017) the later vintage as a planted recast
        v.update(cloud_quote="PLANTED", cloud_doc="PLANTED")   # (AMGN 2018-2021) the later vintage quoting planted cloud words
        # (AMGN 2022-2026) the later vintage quoting planted words for every theme it reads
        v.update(theme_quotes={k: ["PLANTED", "PLANTED"] for k in ("ENERGY_TRANSITION", "EV", "GENAI", "GLP1")}, theme_doc="PLANTED")
    if TICKER == "JNJ":    # (the AMGN block) absurd full-year actuals on the planted print, for the year after the latest vintage (or Q4
                           # print) before CUTOFF; a later Q4 print whose full-year actuals exclude its own year; a later vintage excluding a
                           # year with a planted window start; a later dividend; a later adjusted range for every guided year, then a still
                           # later GAAP and loss range; every fiscal year end whose source is published on or after CUTOFF moved earlier
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        y0 = max(rep_y) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED",
                             "revenue_label": "PLANTED", "restates_revenue": {y: 0.01 for y in v0["revenue_usd_b"]},
                             "restates_revenue_note": "PLANTED", "restates_eps": {y: 0.01 for y in v0["eps_normalized"]},
                             "restates_eps_note": "PLANTED"}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(pe_window_start="2098-01-01", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED",
                 normalization="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", fcf_b=999.0, fcf_note="PLANTED",
                 cash_b=999.0, cash_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", business_line="PLANTED")
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_adj": [0.3, 0.4], "adj_quote": "PLANTED",
                                "note": "PLANTED", "rev_guide_usd_b": [0.3, 0.4], "rev_lc_pct": [-97.0, -96.0],
                                "rev_label": "PLANTED", "rev_quote": "PLANTED"})   # (JNJ 2014-2017) with a planted sales guide
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-0.2, -0.1], "eps_adj": [0.1, 0.2],
                                "adj_quote": "PLANTED", "rev_guide_usd_b": [0.1, 0.2], "rev_label": "PLANTED", "note": "PLANTED"})
        fc = f["fiscal_calendar"]
        for y, e in list(fc["fy_ends"].items()):
            if f["sources"][fc["fy_end_sources"][y]]["published"] >= cutoff:
                fc["fy_ends"][y] = (dt.date.fromisoformat(e) - dt.timedelta(days=14)).isoformat()
        # (JNJ 2010-2013) the later vintage reading every live theme with planted words, the CLOUD reading among them
        v["theme_reads"] = {k: {"in_scope": False, "acknowledged": False, "reading": "PLANTED"}
                            for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}
        # (JNJ 2018-2021) a later revision ('restated') of every print published before CUTOFF, with absurd figures
        for x in f["prints"]:
            r = x.get("raw", {})
            if x["published"] < cutoff and r.get("rev_m"):
                pre = r["rev_m"] * 0.005
                t1, t0 = pre / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
                x.setdefault("restated", []).append({"published": later, "source": x["source"], "raw": {"pretax_m": pre},
                                                     "pretax_margin": round(t1, 2), "pretax_margin_bp": round((t1 - t0) * 100, 1),
                                                     "eps_q": 9.99, "eps_note": "PLANTED", "note": "PLANTED"})
        # (JNJ 2022-2026) a later history restatement ('history_restatements') of every year of the latest vintage before CUTOFF,
        # with absurd figures, and a still later sales guide stating the operational growth alone (no dollar range)
        f.setdefault("history_restatements", []).append(
            {"published": later, "source": last["source"], "note": "PLANTED",
             "eps_normalized": {y: 0.01 for y in v0["eps_normalized"]}, "revenue_usd_b": {y: 0.01 for y in v0["revenue_usd_b"]},
             "diluted_shares_m": {y: 1.0 for y in v0["diluted_shares_m"]},
             "prev_fy": {"fy": int(max(v0["revenue_usd_b"])), "prev_fy_pretax_margin": -50.0, "prev_fy_pretax_margin_note": "PLANTED",
                         "prev_fy_gross_margin": 1.0, "prev_fy_sales_growth": -60.0, "prev_fy_us_pct": -60.0, "prev_fy_intl_pct": -60.0}})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_adj": [0.5, 0.6], "adj_quote": "PLANTED",
                                "rev_lc_pct": [-95.0, -94.0], "rev_label": "PLANTED", "rev_quote": "PLANTED", "note": "PLANTED"})
    if TICKER == "PPG":    # (the JNJ block) absurd full-year actuals on the planted print, restating every earlier year; a later Q4 print
                           # whose year is excluded; a later currency effect and quarter EPS range for every print public before CUTOFF; a
                           # later history restatement, dividend and vintage (PPG 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "coat_pct": -60.0, "chem_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED",
                             "revenue_label": "PLANTED", "restates_revenue": {y: 0.01 for y in v0["revenue_usd_b"]},
                             "restates_revenue_note": "PLANTED", "restates_eps": {y: 0.01 for y in v0["eps_normalized"]},
                             "restates_eps_note": "PLANTED"}
        last["optical_only"], v["chem_label"] = True, "PLANTED"      # PPG 2010-2013
        last["no_glass"] = True                                      # PPG 2014-2017
        v["eps_published"], v["shares_published"] = ({y: "1990-01-01" for y in v0["eps_normalized"]} for _ in range(2))
        for sp in f["splits"]:
            if sp["published"] >= cutoff:
                sp.update(ratio=99, note="PLANTED")
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(pe_window_start="2098-01-01", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", why="PLANTED",
                 normalization="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", fcf_b=999.0, fcf_note="PLANTED",
                 cash_b=999.0, cash_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", business_line="PLANTED",
                 theme_reads={k: {"in_scope": False, "acknowledged": False, "reading": "PLANTED"}
                              for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")})
        v["amended"] = True                                          # PPG 2018-2021: it would answer an earlier notice
        f.setdefault("notices", []).append({"published": later, "source": last["source"], "doc": "PLANTED", "until_vintage": "amended", "text": "PLANTED"})
        for y in sorted({p["fy"] + k for p in f["prints"] if p["published"] < cutoff for k in (0, 1)}):
            f["guides"].append({"published": later, "source": last["source"], "doc": "PLANTED", "fy": y, "rev_lc": [-95.0, -94.0], "rev_quote": "PLANTED",
                                "rev_words": "PLANTED", "rev_basis": "PLANTED", "eps_guide": [0.01, 0.02], "eps_quote": "PLANTED", "eps_words": "PLANTED",
                                "eps_exam": [0.01, 0.02],
                                **{k: {"quarter": f"Q{q} {y}", "range": [-95.0, -94.0], "quote": "PLANTED", "words": "PLANTED"}
                                   for k, q in (("q_sales", 1), ("volume", 2))}})
            f["guides"].append({"published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(), "source": last["source"], "doc": "PLANTED",
                                "fy": y, "withdrawn": "PLANTED"})
        for p in [p for p in f["prints"] if p["published"] < cutoff]:
            f.setdefault("print_revisions", []).append({"published": later, "source": last["source"], "also": last["source"], "quarter": p["quarter"],
                                                        "fields": {"sales_pct": -99.0, "gross_margin_bp": -999.0, "eps_note": "PLANTED", "note": "PLANTED"}})
            nq = f"Q{p['q'] % 4 + 1} {p['fy'] + (1 if p['q'] == 4 else 0)}"
            f["fx_effects"].append({"quarter": p["quarter"], "published": later, "source": last["source"], "total_pct": -99.0, "fx_pct": 99.0,
                                    "lc_pct": -99.0, "note": "PLANTED", "doc": "PLANTED"})
            f.setdefault("fx_words", []).append({"quarter": p["quarter"], "published": later, "source": last["source"], "words": "PLANTED"})
            f["quarter_guides"].append({"fy": p["fy"], "quarter": nq, "published": later, "source": last["source"], "doc": "PLANTED",
                                        "q_eps": [0.01, 0.02], "basis": "PLANTED", "quote": "PLANTED"})
        f["history_restatements"].append(
            {"published": later, "source": last["source"], "note": "PLANTED",
             "eps_normalized": {y: 0.01 for y in v0["eps_normalized"]}, "revenue_usd_b": {y: 0.01 for y in v0["revenue_usd_b"]},
             "diluted_shares_m": {y: 1.0 for y in v0["diluted_shares_m"]},
             "prev_fy": {"fy": int(max(v0["revenue_usd_b"])), "prev_fy_pretax_margin": -50.0, "prev_fy_pretax_margin_note": "PLANTED",
                         "tax_rate": 0.99, "tax_note": "PLANTED", "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED"}})
    if TICKER == "AZN":    # (the JNJ block) absurd full-year actuals on the planted print, for the year after the latest vintage (or Q4
                           # print) before CUTOFF; a later Q4 print whose full-year actuals exclude its own year; a later vintage excluding a
                           # year with a planted window start; a later year's dividends; a later target and sales guide for every guided
                           # year, then a still later one in words; planted interim dividends and theme readings (AZN 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(pe_window_start="2098-01-01", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", why="PLANTED",
                 normalization="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", fcf_b=999.0, fcf_note="PLANTED",
                 cash_b=999.0, cash_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", business_line="PLANTED",
                 theme_reads={k: {"in_scope": False, "acknowledged": False, "reading": "PLANTED"}
                              for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")})
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98"}
        f["prints"].append(q4)
        for d in f["dividends"]:
            d.setdefault("annual", 9.99)               # the generic planted dividend carries the 'quarterly' key only
        f["dividends"].append({"published": later, "source": last["source"], "annual": 9.99, "note": "PLANTED"})
        f["first_interim_dividends"].append({"published": later, "first_interim": 9.99})
        f.setdefault("listings", []).append({"exchange": "PLANTED", "published": later, "effective": later, "source": last["source"],
                                             "note": "PLANTED"})     # (AZN 2018-2021) a later move of the listing
        gone = copy.deepcopy(q4)               # (AZN 2022-2026) a later Q4 print that excludes its own year, and a later change of ratio
        gone.update(quarter="Q4 2097", fy=2097)
        gone["fy_actual"].update(fy=2097, fy_label="FY97", eps_normalized=None, excluded_note="PLANTED")
        f["prints"].append(gone)
        f["splits"].append({"effective": later, "ratio": 10.0, "published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            for n, x in ((1, {"rev_lc_pct": [-97.0, -96.0], "rev_label": "PLANTED", "rev_quote": "PLANTED"}), (2, {"rev_withdrawn": "PLANTED"})):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=n)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", "eps_adj": [0.3, 0.4], "adj_quote": "PLANTED",
                                    "adj_measure": "PLANTED", "note": "PLANTED", **x})
    if TICKER == "NVDA":   # a later guide for every quarter guided before CUTOFF (the latest guide for a quarter wins), in numbers
                           # and in words, and absurd full-year actuals on the planted print for the year after the latest vintage
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            f["guides"].append({**copy.deepcopy(g), "published": later, "doc": "PLANTED",
                                **({"words": "PLANTED"} if "words" in g else
                                   {"seq_pct": [-50, -40], "level_m": [0.5, 0.6], "yoy_pct": [-99, -98], "quote": "PLANTED", "display": "PLANTED"})})
        for q in sorted({g["quarter"] for g in f["guides"] if g.get("quarter")}):
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)          # a later Q4 print whose full-year actuals exclude its own year (FY2009's encoding)
        q4.update(quarter="Q4 FY98", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
    if TICKER == "MU":     # (MU 2014-2017) a later guide for every quarter guided before CUTOFF (the latest guide for a quarter wins), in
                           # numbers (a valid planted level, so it would reach a model) and in words, and planted words for every guided quarter
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            if "words" in g:
                f["guides"].append({**copy.deepcopy(g), "published": later, "doc": "PLANTED", "words": "PLANTED"})
            else:
                f["guides"].append({**{k: v for k, v in copy.deepcopy(g).items() if k not in ("level_center_m", "level_pm_m", "level_pm_pct")},
                                    "published": later, "doc": "PLANTED", "level_m": [0.5, 0.6], "prior_sales_m": 1.0,
                                    "yoy_pct": [-50.0, -40.0], "quote": "PLANTED", "display": "PLANTED"})
        for q in sorted({g["quarter"] for g in f["guides"] if g.get("quarter")}):
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED"})
    if TICKER == "MU":     # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, and a later Q4 print whose full-year actuals exclude its own year (FY2007-FY2009's encoding)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 FY98", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
    if TICKER == "INTC":   # (INTC 2008-2009) a later guide for every quarter guided before CUTOFF (the latest guide for a quarter wins), in
                           # numbers (a valid planted level, a dollar range and a figure plus or minus a dollar amount, so it would reach a
                           # model) and in words, and planted words for every guided quarter; absurd full-year actuals on the planted print
                           # for the year after the latest vintage (or Q4 print) before CUTOFF, and a later Q4 print excluding its own year
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            if "words" in g:
                f["guides"].append({**copy.deepcopy(g), "published": later, "doc": "PLANTED", "words": "PLANTED"})
            else:
                f["guides"].append({**{k: v for k, v in copy.deepcopy(g).items() if k not in ("level_center_m", "level_pm_m")},
                                    "published": later, "doc": "PLANTED", "level_m": [0.5, 0.6], "prior_sales_m": 1.0,
                                    "yoy_pct": [-50.0, -40.0], "quote": "PLANTED", "display": "PLANTED"})
                f["guides"].append({**copy.deepcopy(g), "published": later, "doc": "PLANTED", "level_center_m": 0.55, "level_pm_m": 0.05,
                                    "level_m": [0.5, 0.6], "prior_sales_m": 1.0, "yoy_pct": [-50.0, -40.0], "quote": "PLANTED",
                                    "display": "PLANTED"})
        for q in sorted({g["quarter"] for g in f["guides"] if g.get("quarter")}):
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        # (INTC 2010-2013) the planted full year restates the year before ('prior_eps'), and every print public before CUTOFF gets a
        # later restatement ('restated') with absurd figures; a restatement already public stays (these lines were written into this
        # block by the INTC 2010-2013 batch and landed in the AMD block below on the merge; restored here by INTC 2014-2017)
        fa["prior_eps"] = {"fy": y0 - 1, "eps": 9.99, "was": v0["eps_normalized"].get(str(y0 - 1)), "source": last["source"],
                           "note": "PLANTED"}
        for p in [p for p in f["prints"] if p["published"] < cutoff and not (p.get("restated") or {}).get("published", "9") <= cutoff]:
            p["restated"] = {"published": later, "source": p["source"], "raw": {"gross_profit_m": 1.0, "op_income_m": -99.0,
                             "inventory_m": 99.0}, "eps_q": 9.99, "gross_margin": 1.0, "gross_margin_bp": -999.0, "op_margin": -50.0,
                             "op_margin_bp": -999.0, "inventory_b": 0.099, "inventory_pct": 99.0, "inventory_gap_pp": 99.0,
                             "note": "PLANTED", "sources": [p["source"]], "rows": ["PLANTED"]}
        # (INTC 2014-2017) a later fiscal-year guide (GAAP EPS and operating income on revenue) for every fiscal year guided before
        # CUTOFF and for the planted years, valid so it would reach a model, with planted rows and a planted pending deal
        for y in sorted({g["fy"] for g in f.get("fy_guides", []) if g["published"] < cutoff} | {y0, 2098}):
            f.setdefault("fy_guides", []).append({
                "fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_center": 0.01, "eps_pm": None,
                "eps_pm_pct": 1.0, "eps_range": [round(0.01 * 0.99, 4), round(0.01 * 1.01, 4)], "eps_row": "PLANTED",
                "op_income_m": 1.0, "op_income_row": "PLANTED", "revenue_m": 100.0, "revenue_row": "PLANTED",
                "revenue_basis": "PLANTED", "op_margin": 1.0, "pending": "PLANTED"})
        # (INTC 2018-2021) for every fiscal year guided before CUTOFF and the planted years: a later 'Approximately' guide with a stated
        # operating margin, a later one with a gross margin only and a planted one-off, and a later withdrawal; and a later point
        # guide ('Approximately') for every quarter guided before CUTOFF, valid so it would reach a model
        for y in sorted({g["fy"] for g in f.get("fy_guides", []) if g["published"] < cutoff} | {y0, 2098}):
            f["fy_guides"].append({
                "fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_center": 0.02, "eps_pm": None,
                "eps_pm_pct": None, "eps_point": True, "eps_range": [0.02, 0.02], "eps_row": "PLANTED", "revenue_m": 100.0,
                "revenue_row": "PLANTED", "revenue_basis": "PLANTED", "op_margin": 2.0, "op_margin_row": "PLANTED",
                "op_margin_stated": True, "pending": "PLANTED"})
            f["fy_guides"].append({
                "fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_center": 0.03, "eps_pm": None,
                "eps_pm_pct": None, "eps_point": True, "eps_range": [0.03, 0.03], "eps_row": "PLANTED", "revenue_m": 100.0,
                "revenue_row": "PLANTED", "revenue_basis": "PLANTED", "op_margin": None, "gross_margin_row": "PLANTED",
                "one_off_in": "PLANTED"})
            f["fy_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": "PLANTED"})
        for g in [g for g in f["guides"] if g["published"] < cutoff and "words" not in g]:
            f["guides"].append({**{k: v for k, v in copy.deepcopy(g).items() if k not in ("level_pm_m", "level_pm_pct")},
                                "published": later, "doc": "PLANTED", "level_point": True, "level_center_m": 0.5, "level_m": [0.5, 0.5],
                                "prior_sales_m": 1.0, "yoy_pct": [-50.0, -50.0], "quote": "PLANTED", "display": "PLANTED"})
        # (INTC 2022-2026) for every fiscal year guided before CUTOFF and the planted years: a later 'Approximately' guide with a gross
        # margin only and its own planted non-GAAP basis ('nongaap_why'); and a later range as stated (no center) for every quarter
        # guided before CUTOFF, valid so it would reach a model
        for y in sorted({g["fy"] for g in f.get("fy_guides", []) if g["published"] < cutoff} | {y0, 2098}):
            f["fy_guides"].append({
                "fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_center": 0.04, "eps_pm": None,
                "eps_pm_pct": None, "eps_point": True, "eps_range": [0.04, 0.04], "eps_row": "PLANTED", "revenue_m": 100.0,
                "revenue_row": "PLANTED", "revenue_basis": "PLANTED", "op_margin": None, "gross_margin_row": "PLANTED",
                "nongaap_why": "PLANTED"})
        for g in [g for g in f["guides"] if g["published"] < cutoff and "words" not in g]:
            f["guides"].append({**{k: v for k, v in copy.deepcopy(g).items() if k not in ("level_pm_m", "level_pm_pct", "level_center_m",
                                                                                            "level_point")},
                                "published": later, "doc": "PLANTED", "level_m": [0.7, 0.8], "prior_sales_m": 1.0,
                                "yoy_pct": [-30.0, -20.0], "quote": "PLANTED", "display": "PLANTED"})
    if TICKER == "AMD":    # (the MU plants) a later guide for every quarter guided before CUTOFF (the latest guide for a quarter wins),
                           # as a valid stated level (so it would reach a model) and in words, and planted words for every guided quarter
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            if "words" in g:
                f["guides"].append({**copy.deepcopy(g), "published": later, "doc": "PLANTED", "words": "PLANTED"})
            else:
                f["guides"].append({**{k: v for k, v in copy.deepcopy(g).items() if k not in ("seq_pct", "base_quarter", "base_sales_m")},
                                    "published": later, "doc": "PLANTED", "level_stated": True, "level_m": [0.5, 0.6],
                                    "prior_sales_m": 1.0, "yoy_pct": [-50.0, -40.0], "quote": "PLANTED", "display": "PLANTED",
                                    "estimate_after_end": "PLANTED"})
        for q in sorted({g["quarter"] for g in f["guides"] if g.get("quarter")}):
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED"})
        # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before CUTOFF, and a later
        # Q4 print whose full-year actuals exclude its own year (FY2006-FY2008's encoding)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        q4s = [p for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff]
        y0 = max([int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]] + [p["fy_actual"]["fy"] for p in q4s]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        # (AMD 2018-2021) the planted full year restates the year before on a new basis ('restates', FY2017 on ASC 606), and a later
        # fiscal-year revenue guide ('fy_revenue') for every year guided before CUTOFF, the cutoff's year and the next; the planted
        # copies of real guides carry planted fiscal-year figures
        fa["restates"] = {str(y0 - 1): {"eps": -9.99, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "excluded_note": "PLANTED",
                                        "note": "PLANTED"}}
        pl = [g for g in f["guides"] if g["published"] == later and "level_m" in g]
        for g in pl:
            if g.get("fy_revenue"):
                g["fy_revenue"] = {"fy": g["fy_revenue"]["fy"], "quote": "PLANTED", "growth_pct": [-50.0, -40.0], "reading": "PLANTED"}
        yrs = {g["fy_revenue"]["fy"] for g in f["guides"] if g.get("fy_revenue")} | {int(cutoff[:4]), int(cutoff[:4]) + 1}
        for y in sorted(yrs) if pl else []:
            f["guides"].append({**copy.deepcopy(pl[-1]), "fy_revenue": {"fy": y, "quote": "PLANTED", "growth_pct": [-50.0, -40.0],
                                                                         "reading": "PLANTED"}})
    if TICKER == "CMCSA":  # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -50.0, "ocf_margin": 1.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "capex_pct": 99.0, "video_pct": -60.0,
                             "video_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED"}
        # a later print restating every year of the history (the 'restates' field of CMCSA 2010-2013)
        last["restates"] = {y: {"eps": 0.01} for y in v0["eps_normalized"]}
        last["restates_note"] = "PLANTED"
    if TICKER == "CAT":    # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF
        # the later vintage of the other kind, with planted segment and normalization notes (CAT 2010-2013)
        v.update(kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL", groups_basis="PLANTED", lines_basis="PLANTED",
                 normalization="PLANTED", why_theme_tail="PLANTED")
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        # a later print restating every year of the history before CUTOFF (the 'restates' field of CAT 2014-2017)
        last["restates"] = {y: {"eps": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
        # a later withdrawal of every guided field of every guided year (the 'withdrawn' field of CAT 2018-2022)
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn_quote": "PLANTED",
                                "note": "PLANTED", "withdrawn": ["eps_guide", "eps_growth", "rev_guide_usd_b", "rev_guide_pct", "rev_words"]})
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -50.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "mach_pct": -60.0, "eng_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        # and a still later guide for every guided year in the growth forms only, so the latest guide in either form is a growth guide
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "rev_guide_pct": [-50, -40], "eps_growth": [-99, -98],
                                "eps_growth_base": 0.01, "eps_growth_base_note": "PLANTED", "rev_growth_base_b": 0.01,
                                "rev_growth_base_note": "PLANTED", "note": "PLANTED"})
    if TICKER == "GOOG":   # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year, and a later 10-Q restatement of the last
                           # print before CUTOFF with absurd figures (a real one public before CUTOFF stays)
        last.pop("restated", None)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if p0.get("restated", {}).get("published", cutoff) >= cutoff:
            p0["restated"] = {"published": later, "source": p0["source"], "raw": dict(PLANT["raw"]),
                              **{k: PLANT[k] for k in ("sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                                                       "op_margin_bp", "opex_pct", "opex_gap_pp", "receivables_pct",
                                                       "receivables_gap_pp", "eps_q", "eps_note", "note")}, "rows": {}}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", cash_b=99.0,
                 dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", outlook_words="PLANTED")
        # (GOOG 2014-2017) every per-share figure of the later vintage on a planted share basis before every split
        v["share_basis"] = {y: "1990-01-01" for y in v["eps_normalized"]}
    if TICKER == "META":   # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year (FY2012's encoding), and a later
                           # vintage excluding a year with planted texts, figures, outlook words, exchange, symbol and window start
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        y0 = max(rep_y) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", cash_b=99.0,
                 dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", listed_symbol="PLANTED", pe_window_start="1990-01-02",
                 outlook_words="PLANTED", kind="CYCLICAL", fy_label="FY99")
        v["revenue_usd_b"] = {**v["revenue_usd_b"], "2098": 0.01}
        v["diluted_shares_m"] = {**v["diluted_shares_m"], "2098": 1.0}
        # (META 2014-2017) a later repurchase program (the 8-K of 2016-11-18's encoding), the planted print without mobile user counts
        # and a planted why with no mobile substitution words
        f["buyback_programs"] = list(f.get("buyback_programs", [])) + [{"published": later, "source": "META1", "quote": "PLANTED"}]
        last["mobile_reported"] = False
        v["why"] = "PLANTED"
        # (META 2018-2021) a later revenue guide for the quarter after the last print before CUTOFF and for every quarter guided in the
        # fact sheet, a later outlook commentary on the planted print, a planted theme reading on the vintage and a later company name
        # in META's own encoding
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        nq = f"Q{p0['q'] % 4 + 1} {p0['fy'] + (1 if p0['q'] == 4 else 0)}"
        for q in sorted({g["quarter"] for g in f["guides"] if "quarter" in g} | {nq}):
            f["guides"].append({"fy": int(q.split()[1]), "published": later, "source": "META1", "quarter": q,
                                "q_rev_guide_usd_b": [0.01, 0.02], "year_ago_q_rev_m": 99999.0, "year_ago_source": "META1",
                                "quote": "PLANTED"})
        last["outlook_note"] = "PLANTED"
        v["theme_words"] = "PLANTED"
        f["company_names"].append({"published": later, "source": "META1", "company": "PLANTED", "quote": "PLANTED",
                                   "symbol_note": "PLANTED"})
        # (META 2022-2026) a later dividend rate, a later listing that names a symbol, the planted print's Family DAP growth, and a
        # later print without Facebook monthly active users (the meta2 engine's None)
        f["dividends"].append({"published": later, "source": "META1", "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED",
                               "doc": "PLANTED"})
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        last["dap_pct"] = -60.0
        p2 = copy.deepcopy(last)
        p2.update(quarter="Q2 2099", fy=2099, q=2, published=later, mau_pct=None, mau_b=None)
        f["prints"].append(p2)
    if TICKER == "JPM":    # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later 10-Q restatement of the last
                           # print before CUTOFF with absurd figures (a real one public before CUTOFF stays), and a later vintage
                           # excluding a year with planted texts, figures and window start
        last.pop("restated", None)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "credit_cost": 99.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        # ('restated' is a list in publication order from JPM 2010-2013; the planted one follows any real one)
        p0["restated"] = list(p0.get("restated", [])) + [
            {"published": later, "source": p0["source"], "raw": dict(PLANT["raw"]),
             **{k: PLANT[k] for k in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp",
                                      "expense_pct", "expense_gap_pp", "npa_b", "npa_pct", "loans_pct", "npa_gap_pp", "credit_note",
                                      "sales_b", "eps_q", "sales_note", "eps_note", "note")}, "rows": {}}]
        # and the planted print's full-year actuals restate every year of the history before CUTOFF (the 'restates' field)
        fa["restates"] = {y: 0.01 for y in v0["eps_normalized"]}
        fa["restates_note"] = "PLANTED"
        # (JPM 2014-2017) and every year's total net revenue (the 'restates_revenue' field)
        fa["restates_revenue"] = {y: 0.01 for y in v0["revenue_usd_b"]}
        fa["restates_revenue_note"] = "PLANTED"
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_credit_cost=99.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL",
                 eps_first_excluded={"1990": "PLANTED"})
        v["crypto_quote"] = "PLANTED"      # (JPM 2018-2021) a later 10-K's cryptocurrency words, the CRYPTO watch-list text
    if TICKER == "WFC":    # (the JPM block) absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later 10-Q restatement of the last
                           # print before CUTOFF with absurd figures (a real one public before CUTOFF stays), and a later vintage
                           # excluding a year with planted texts, figures and window start
        last.pop("restated", None)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "credit_cost": 99.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        # ('restated' is a list in publication order from JPM 2010-2013; the planted one follows any real one)
        p0["restated"] = list(p0.get("restated", [])) + [
            {"published": later, "source": p0["source"], "raw": dict(PLANT["raw"]),
             **{k: PLANT[k] for k in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp",
                                      "expense_pct", "expense_gap_pp", "npa_b", "npa_pct", "loans_pct", "npa_gap_pp", "credit_note",
                                      "sales_b", "eps_q", "sales_note", "eps_note", "note")}, "rows": {}}]
        # and the planted print's full-year actuals restate every year of the history before CUTOFF (the 'restates' field)
        fa["restates"] = {y: 0.01 for y in v0["eps_normalized"]}
        fa["restates_note"] = "PLANTED"
        # (JPM 2014-2017) and every year's total net revenue (the 'restates_revenue' field)
        fa["restates_revenue"] = {y: 0.01 for y in v0["revenue_usd_b"]}
        fa["restates_revenue_note"] = "PLANTED"
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_credit_cost=99.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL",
                 eps_first_excluded={"1990": "PLANTED"})
        # (WFC 2010-2013) a later outlook read as no guide (the 'no_guide' list), and a later vintage whose 'why' names no theme
        f.setdefault("no_guide", []).append({"published": later, "source": p0["source"], "note": "PLANTED"})
        v["why"] = "PLANTED"
        # (WFC 2014-2017) a later vintage's own 10-K words for every live theme ('theme_text'), and full-year actuals with absurd values
        # on the later restatement of the last print before CUTOFF (the 8-K of 2016-02-03 revised a Q4 print's year)
        v["theme_text"] = {k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}
        if "fy_actual" in p0:
            p0["restated"][-1]["fy_actual"] = {**p0["fy_actual"], **{k: fa[k] for k in fa if k not in ("fy", "fy_label")}}
        # (WFC 2018-2021) a later vintage's own 10-K words for EV and CLOUD ('theme_text') and its digital currencies words (the
        # CRYPTO watch-list text, 'crypto_quote')
        v["theme_text"].update({k: "PLANTED" for k in ("EV", "CLOUD")})
        v["crypto_quote"] = "PLANTED"
        # (WFC 2022-2026) a later vintage's own 10-K words for GENAI and GLP1 ('theme_text')
        v["theme_text"].update({k: "PLANTED" for k in ("GENAI", "GLP1")})
    if TICKER == "SCHW":   # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year, and a later vintage excluding a year
                           # with planted texts, figures, client assets and window start
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "sales_growth": -99.0, "client_assets_b": 0.01, "client_assets_growth": -99.0,
              "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_sales_growth=-99.0,
                 prev_fy_client_assets_b=0.01, prev_fy_client_assets_growth=-99.0, prev_fy_nna_b=-999.0, tax_rate=0.99,
                 tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED",
                 pe_window_start="1990-01-02", kind="CYCLICAL", margin_signal_name="PLANTED", eps_first_excluded={"1990": "PLANTED"})
        v["cloud_words"] = "PLANTED"       # (SCHW 2014-2017) a later 10-K's cloud words, the theme clause's text
        v["acquisition_note"] = "PLANTED"  # (SCHW 2018-2021) a later 10-K's acquisition note (TD Ameritrade), the history comment
        # (SCHW 2022-2026) a later 10-K's cloud reading, artificial intelligence words and crypto words (the CRYPTO watch-list text and
        # factor pair)
        v.update(cloud_reading="PLANTED", ai_words=["PLANTED"], crypto_quote="PLANTED", crypto_own_quote="PLANTED")
        # (SCHW 2010-2013) a later restatement of the last print before CUTOFF with absurd figures (a real one public before CUTOFF
        # stays; 'restated' is a list in publication order), and outlook words for every year on the planted prints
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        p0["restated"] = list(p0.get("restated", [])) + [
            {"published": later, "source": p0["source"], "raw": dict(PLANT["raw"]),
             **{k: PLANT[k] for k in ("sales_pct", "seq_pct", "pretax_margin", "pretax_margin_bp", "expense_pct", "expense_gap_pp", "ca_pct",
                                      "dart_pct", "eps_q", "eps_note", "shares_note", "note")}, "rows": {}}]
        for x in (last, q4):
            x.update(outlook_fy=p0["fy"], outlook_words="PLANTED", outlook_reading="PLANTED", eps_words="PLANTED")
    if TICKER == "AXP":    # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, restating every earlier year (the 'restates' encoding); a later vintage with planted texts, figures,
                           # groups, exchange, kind and window start and an excluded year; later EPS growth and withdrawal guides for every
                           # guided year and the year after the latest vintage; a later distribution
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
                             "pretax_margin_note": "PLANTED", "sales_growth": -99.0, "billed_b": 0.01, "billed_growth": -99.0,
                             "tax_rate": 0.99, "tax_note": "PLANTED",
                             "restates": {y: {"eps": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0} for y in v0["eps_normalized"]}}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_sales_growth=-99.0, prev_fy_billed_b=0.01,
                 prev_fy_billed_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL", margin_signal_name="PLANTED",
                 eps_first_excluded={"1990": "PLANTED"})
        for i, y in enumerate(sorted({g["fy"] for g in f["guides"]} | {y0, 2099})):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "kind": "eps_growth", "growth_lo": -99.0, "growth_hi": -98.0, "note": "PLANTED"})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "kind": "withdrawn", "note": "PLANTED"})
            # (AXP 2014-2017) a later EPS range given beside a GAAP one ('basis')
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),
                                "source": last["source"], "kind": "eps_range", "eps_lo": 0.1, "eps_hi": 0.2, "basis": "PLANTED",
                                "note": "PLANTED"})
        # (AXP 2014-2017) the planted vintage quotes every live theme with planted 10-K words
        v["theme_words"] = {k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}
        # (AXP 2018-2021) planted words for EV and a planted crypto quote on the later vintage; later fiscal-year and next-quarter
        # revenue growth guides for every guided year and quarter
        v["theme_words"]["EV"] = "PLANTED"
        v["crypto_quote"] = "PLANTED"
        # (AXP 2022-2026) planted words for GENAI and GLP1 and planted statement-year fields on the later vintage
        v["theme_words"].update(GENAI="PLANTED", GLP1="PLANTED")
        v.update(carried_from="PLANTED", statement_years=[2097, 2098, 2099])
        for i, y in enumerate(sorted({g["fy"] for g in f["guides"]} | {y0, 2099})):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=4)).isoformat(),
                                "source": last["source"], "kind": "rev_growth", "rev_lo": -99.0, "rev_hi": -98.0, "basis": "PLANTED",
                                "note": "PLANTED"})
            for qn in range(1, 5):
                f["guides"].append({"fy": y, "quarter": f"Q{qn} {y}",
                                    "published": (dt.date.fromisoformat(later) + dt.timedelta(days=5)).isoformat(),
                                    "source": last["source"], "kind": "q_rev_growth", "rev_lo": -97.0, "rev_hi": -96.0,
                                    "basis": "PLANTED", "note": "PLANTED"})
        f["distributions"].append({"effective": later, "yahoo_factor": 9.99, "yahoo_ratio": [999, 100], "published": later,
                                   "source": last["source"], "kind": "PLANTED", "name": "PLANTED", "note": "PLANTED"})
    if TICKER == "V":      # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF (its
                           # first excluded year counted: the FY2008 vintage reports FY2008 only), a planted fiscal-year guide for the year
                           # after it, a later Q4 print whose full-year actuals exclude its own year, and a later vintage excluding a year and
                           # readmitting the excluded first year, with planted texts, figures, listing and window start
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {}), *v0.get("eps_first_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "net_to_gross": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED",
              "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED"}
        last["fy_actual"] = fa
        last.pop("guide", None)
        # (V 2010-2013) a planted guide for the year after the planted actuals and for every year guided before CUTOFF, every field in
        # numbers (revenue range, EPS growth, margin) and in words; the planted actuals restate every earlier year's EPS, revenue and shares
        # (V 2014-2017) with a planted currency effect, a nominal range that converts to it and an aside
        last["guides"] = [{"fy": y, "revenue_growth": [-50, -40], "revenue_words": "PLANTED", "eps_growth": -99.0, "eps_words": "PLANTED",
                           "margin": 1.0, "margin_words": "PLANTED", "note": "PLANTED", "revenue_nominal": [-52, -43],
                           "revenue_fx": [-2.0, -3.0], "revenue_basis": "PLANTED", "revenue_aside": "PLANTED"}
                          for y in sorted({y0 + 1} | {g["fy"] for p_ in f["prints"] if p_["published"] < cutoff
                                                      for g in (p_.get("guides") or ([p_["guide"]] if p_.get("guide") else []))})]
        # (V 2018-2021) a planted withdrawal of each of those years ahead of its planted numbers (a field comes from guides after it)
        last["guides"] = [{**g, "revenue_growth": None, "eps_growth": None, "margin": None, "withdrawn": True,
                           "revenue_nominal": None, "revenue_fx": None} for g in last["guides"]] + last["guides"]
        fa["restates"] = {"eps_normalized": {y: 0.01 for y in v0["eps_normalized"]}, "revenue_usd_b": {y: 0.01 for y in v0["revenue_usd_b"]},
                          "diluted_shares_m": {y: 1.0 for y in v0["diluted_shares_m"]}}
        fa["restates_note"] = "PLANTED"
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 FY98", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v["eps_normalized"] = {**v["eps_normalized"], **{y: 0.01 for y in v.get("eps_first_excluded", {})}}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_net_to_gross=1.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", cash_b=99.0,
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED", pe_window_start="2008-03-19",
                 listing="1990-01-02", kind="CYCLICAL", eps_first_excluded={}, margin_signal_name="PLANTED")
        v.update(crypto_quote="PLANTED", crypto_own_quote="PLANTED")      # (V 2018-2021) the CRYPTO watch-list words
        # (V 2022-2026) a planted pointer to an outlook posted on the website, for the cutoff's fiscal year and the next
        last["outlook_elsewhere"] = {"fy": int(cutoff[:4]) + (1 if cutoff[5:7] >= "10" else 0), "words": "PLANTED"}
        q4["outlook_elsewhere"] = {"fy": last["outlook_elsewhere"]["fy"] + 1, "words": "PLANTED"}
    if TICKER == "MA":     # (retro/README.md, "MA"; the V block) absurd full-year actuals on the planted print for the year after the latest
                           # vintage before CUTOFF, planted outlook words for every year from the cutoff's on (a guide in words: no field),
                           # a later Q4 print with absurd full-year actuals for the year after that, and a later vintage with planted texts,
                           # figures, groups, kind, listing and window start, excluding a year and readmitting the excluded early years
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {}), *v0.get("eps_first_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "net_to_gross": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED",
              "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED"}
        # (MA 2010-2013) the planted Q4 actuals restate every year of the latest vintage before CUTOFF (the Q4 2009 encoding), and the
        # planted print's presentation lists planted headings for the cutoff's year (headings only: no field)
        fa["restates"] = {y: {"eps_normalized": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
        last["outlook_headings"] = "PLANTED"
        last["fy_actual"] = fa
        last["outlook_fy"] = int(cutoff[:4])
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=y0, q=4, published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                  outlook_fy=int(cutoff[:4]) + 1)
        q4["fy_actual"] = {**fa, "fy": y0 + 1}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v["eps_normalized"] = {**v["eps_normalized"], **{y: 0.01 for y in v.get("eps_first_excluded", {})}}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_net_to_gross=1.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", cash_b=99.0,
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02",
                 listing="1990-01-02", kind="CYCLICAL", eps_first_excluded={}, margin_signal_name="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        # (MA 2014-2017) the planted print restates every year's net revenue of the latest vintage before CUTOFF ('restates_revenue')
        # and points to slides posted on the website ('outlook_elsewhere'); the latest real print before CUTOFF gets a later 10-K's
        # planted gross revenue ('gross_later'); a later name ('company_names'); the later vintage's planted words on the live themes
        last["restates_revenue"] = {y: 0.01 for y in v0["revenue_usd_b"]}
        last["restates_revenue_note"] = "PLANTED"
        last["outlook_elsewhere"] = "PLANTED"
        # (a real gross_later, Q4 2016's from the FY2016 10-K, is left as it is: replacing it would change the dates after its own date)
        real = max((p for p in f["prints"] if p["published"] < cutoff and "gross_later" not in p), key=lambda p: p["published"])
        real["gross_later"] = {"published": later, "source": real["source"], "gross_m": 99999.0, "gross_prior_m": 1.0,
                               "rows": ["PLANTED"], "note": "PLANTED"}
        f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED", "quote": "PLANTED"})
        v["theme_words"] = {k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}
        # (MA 2018-2021) the later vintage's planted EV words and CRYPTO words with a planted own offering (a factor pair), the planted
        # print on the GAAP basis, and a later next-quarter guide for every quarter guided before CUTOFF and the quarter after the
        # planted print, as a planted range and as planted words (the latest guide for a quarter wins)
        v["theme_words"]["EV"] = "PLANTED"
        v.update(crypto_quote="PLANTED", crypto_own_quote="PLANTED", crypto_note="PLANTED", why_tail_builder=True)
        # (MA 2022-2026) the later vintage's planted GENAI and GLP1 words and no gross revenue (a planted note), and a planted
        # no-gross-revenue note on the planted print
        v["theme_words"].update(GENAI="PLANTED", GLP1="PLANTED")
        v.update(prev_fy_net_to_gross=None, gross_note="PLANTED")
        last["gross_note"] = "PLANTED"
        last["eps_basis"] = "GAAP"
        for q in sorted({g["quarter"] for g in f["guides"] if "quarter" in g and g["published"] < cutoff} | {"Q2 2099"}):
            f["guides"].append({"published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "fy": int(q[3:]),
                                "q_rev_growth": [-99.0, -98.0], "basis": "PLANTED", "quote": "PLANTED", "gaap_words": "PLANTED",
                                "fy_words": "PLANTED", "rows": ["PLANTED"], "note": "PLANTED"})
            f["guides"].append({"published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "fy": int(q[3:]),
                                "q_rev_growth": None, "basis": "PLANTED", "quote": "PLANTED", "words": "PLANTED",
                                "withdrawn_fy": "PLANTED", "rows": ["PLANTED"], "note": "PLANTED"})
    if TICKER == "SPGI":   # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF, a later
                           # guide in the growth form only (so the latest EPS guide is a growth guide on a planted base), and a later
                           # vintage whose every text and figure the models quote is planted (SPGI 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -50.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "fs_pct": -60.0, "mhe_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_growth": [-99, -98], "eps_growth_base": 0.01,
                                "eps_growth_base_note": "PLANTED", "rev_guide_pct": [-50, -40], "note": "PLANTED"})
        v.update(normalization="PLANTED", business_line="PLANTED", exchange="PLANTED", prev_fy_op_margin=-99.0,
                 prev_fy_op_margin_note="PLANTED", prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED",
                 prev_fy_sales_growth=-99.0, prev_fy_fs_pct=-99.0, prev_fy_mhe_pct=-99.0, tax_rate=0.99, tax_note="PLANTED",
                 cash_b=99.0, cash_label="PLANTED", ocf_b=99.0, dividend_annual=9.99, dividend_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]}, revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m_note="PLANTED", key_tail="PLANTED")
        # (SPGI 2010-2013) the planted print restates every year of the latest vintage before CUTOFF, names a planted third segment and
        # builds its Financial Services line from planted parts; every planted guide carries revenue words; the later listing a symbol
        last["restates"] = {y: {"eps": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
        last["im_label"] = "PLANTED"
        last["raw"].update(units="m0", fs_parts={"PLANTED": [1, 100]})
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                g["rev_words"] = "PLANTED"
                # (SPGI 2014-2017) an adjusted range that also removes amortization (display only) on every planted guide
                g.update(eps_guide_amort=[0.01, 0.02], eps_guide_amort_note="PLANTED")
                # (SPGI 2018-2021) a consolidated operating margin guide on a planted base on every planted guide
                g.update(op_margin_guide=[1, 2], op_margin_base=99.0, op_margin_base_note="PLANTED")
                # (SPGI 2022-2026) and the margin guide stated as an expansion in bp
                g.update(op_margin_step_bp=[-999, -999])
        # (SPGI 2022-2026) a later margin guide in the step form only on a planted base, and a later withdrawal of every guided year
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "op_margin_step_bp": [-999, -998], "op_margin_base": 99.0,
                                "op_margin_base_note": "PLANTED", "note": "PLANTED"})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "withdrawn": True, "note": "PLANTED"})
        v["cat4_tail"] = "PLANTED"                        # (SPGI 2014-2017) the later vintage's revenue-catalyst words
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
    if TICKER == "CB":     # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year, and a later vintage excluding a year
                           # with planted texts, figures, groups, window start and kind
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "combined_ratio": 199.0, "sales_growth": -99.0, "npe_growth": -99.0, "tax_rate": 0.99,
              "tax_note": "PLANTED", "book_value_ps": 0.01,
              # (CB 2010-2013) a later restatement of every year the latest vintage before CUTOFF reports
              "restates": {y: 0.01 for y in v0["eps_normalized"]}, "restates_note": "PLANTED"}
        last["fy_actual"] = fa
        # (CB 2022-2026) and a later print-level restatement of every year it reports (the Q1 2023 supplement's LDTI encoding)
        last["restates"] = {y: {"eps": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_combined_ratio=199.0,
                 prev_fy_sales_growth=-99.0, prev_fy_npe_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", book_value_ps=0.01,
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02",
                 kind="DURABLE", eps_first_excluded={"1990": "PLANTED"})
        for x in f.get("listings", []):    # (CB 2014-2017) the planted later listing names a symbol, as the encoded one does
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
    if TICKER == "PGR":    # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later annual dividend, and a later
                           # vintage excluding a year with planted texts, figures, share counts and their publication dates, groups and
                           # kind (PGR 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "combined_ratio": 199.0, "sales_growth": -99.0, "npe_growth": -99.0, "tax_rate": 0.99,
              "tax_note": "PLANTED", "book_value_ps": 0.01}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        f["dividends"].append({"published": later, "source": last["source"], "annual": 9.99, "note": "PLANTED"})
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v["diluted_shares_m"] = {y: 1.0 for y in v["diluted_shares_m"]}
        v["shares_published"] = {y: "1990-01-02" for y in v["shares_published"]}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_combined_ratio=199.0,
                 prev_fy_sales_growth=-99.0, prev_fy_npe_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", book_value_ps=0.01,
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02",
                 kind="CYCLICAL")
        v.update(cloud_quote="PLANTED", cloud_doc="PLANTED")   # (PGR 2010-2013) the 10-K's cloud words the 'why' quotes
        v["theme_reads"] = {k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}
                                                                                    # (PGR 2014-2017, EV and CRYPTO from 2018-2021, GENAI
                                                                                    # and GLP1 from 2022-2026) the 10-K's theme readings
    if TICKER == "ELV":    # (the UNH block) absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print)
                           # before CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later guide and a later loss
                           # range for every guided year, and a later vintage with every text, figure, listing and symbol planted
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "ber": 199.0, "sgar": 99.0, "sales_growth": -99.0, "premium_growth": -99.0,
              "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1, 2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [0.3, 0.4], "eps_guide_note": "PLANTED",
                                "rev_guide_usd_b": [0.3, 0.4], "rev_label": "PLANTED", "quotes": ["PLANTED"]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_guide_note": "PLANTED",
                                "quotes": ["PLANTED"]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),   # (ELV 2010-2013)
                                "source": last["source"], "doc": "PLANTED", "eps_bound": "PLANTED", "note": "PLANTED",     # a one-sided bound
                                "quotes": ["PLANTED"]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=4)).isoformat(),   # (ELV 2018-2021)
                                "source": last["source"], "doc": "PLANTED", "withdrawn": ["rev_guide_usd_b"],              # a withdrawal
                                "withdrawn_quote": "PLANTED", "quotes": ["PLANTED"]})
        v["cloud_text"] = "PLANTED"                                                            # and a later 10-K's cloud text
        v["ai_text"] = "PLANTED"                                                               # and its AI text (ELV 2022-2026)
        f["dividends"][-1]["annual"] = 9.99                                                    # and a later annual rate (ELV 2010-2013)
        f.setdefault("company_names", []).append({"published": later, "name": "PLANTED", "symbol": "PLANTED", "source": last["source"],
                                                  "symbol_source": last["source"], "quotes": ["PLANTED"]})      # (ELV 2014-2017) a later
        for x in {x["deal"] for x in f.get("deals", [])} | {"PLANTED"}:                        # name, a later state of every deal and a
            f.setdefault("deals", []).append({"deal": x, "published": later, "source": last["source"], "note": "PLANTED",   # new one,
                                              "quotes": ["PLANTED"]})
        v["cloud_words"] = "PLANTED"                                                           # and words on cloud in a later 10-K
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", why="PLANTED", company="PLANTED", listed_symbol="PLANTED",
                 listing_quote="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED", prev_fy_pretax_margin=-99.0,
                 prev_fy_pretax_margin_note="PLANTED", prev_fy_ber=199.0, prev_fy_sgar=99.0, prev_fy_sales_growth=-99.0,
                 prev_fy_premium_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", cash_inv_b=0.01, cfo_b=-99.0, debt_to_cap=99.0,
                 dividend_annual=9.99, dividend_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL", margin_signal_name="PLANTED", fy_label="PLANTED")
    if TICKER == "UNH":    # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later Q4 print whose full-year actuals exclude its own year, a later restatement of the last print
                           # before CUTOFF (the 'restated' 10-Q field), later guides with a derived margin (from a point and, UNH
                           # 2010-2013, from a range) and a loss range for every guided year, a later annual dividend rate, and a later
                           # vintage with every text and figure the models quote planted
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "mcr": 199.0, "ocr": 99.0, "sales_growth": -99.0, "premium_growth": -99.0,
              "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        last["restated"] = [{**{k: last[k] for k in ("sales_b", "sales_pct", "seq_pct", "prem_pct", "fee_pct", "mcr", "mcr_bp", "ocr",
                                                     "ocr_bp", "op_margin", "op_margin_bp", "inv_pct", "eps_q", "eps_q_prior",
                                                     "diluted_shares_m", "raw")},
                             "published": later, "source": last["source"], "note": "PLANTED"}]
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        p0.setdefault("restated", []).append({**copy.deepcopy(last["restated"][0])})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [0.3, 0.4], "eps_guide_note": "PLANTED",
                                "rev_guide_usd_b": [0.3, 0.4], "rev_label": "PLANTED", "efo_guide_b": 0.01, "op_margin_note": "PLANTED",
                                "quotes": ["PLANTED"]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_guide_note": "PLANTED",
                                "quotes": ["PLANTED"]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),   # (UNH 2010-2013)
                                "source": last["source"], "doc": "PLANTED", "rev_guide_usd_b": [0.5, 0.6], "rev_label": "PLANTED",
                                "efo_guide_b": [0.01, 0.02], "op_margin_note": "PLANTED", "quotes": ["PLANTED"]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=4)).isoformat(),   # (UNH 2022-2026)
                                "source": last["source"], "doc": "PLANTED", "withdrawn": True, "withdrawn_quote": "PLANTED",
                                "note": "PLANTED", "quotes": ["PLANTED"]})          # a later withdrawal of every guided year,
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=5)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_bound": "PLANTED", "op_margin_guide": [-50.0, -49.0],
                                "op_margin_note": "PLANTED", "note": "PLANTED", "quotes": ["PLANTED"]})   # then a one-sided EPS bound
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_mcr=199.0, prev_fy_ocr=99.0,
                 prev_fy_sales_growth=-99.0, prev_fy_premium_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", cash_inv_b=0.01,
                 cfo_b=-99.0, debt_to_cap=99.0, dividend_annual=9.99, dividend_note="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL",
                 margin_signal_name="PLANTED", fy_label="PLANTED", cloud_words="PLANTED",       # cloud words: UNH 2014-2017
                 cloud_dropped="PLANTED",                                            # and their absence: UNH 2018-2021
                 ai_words="PLANTED")                                                 # the generative AI words: UNH 2022-2026
        f["dividends"][-1]["annual"] = 9.99
    if TICKER == "CRM":    # a later guide for every quarter and fiscal year guided before CUTOFF (the latest guide for a field wins) with
                           # absurd values, then a later loss range for every guided year; absurd full-year actuals on the planted print
                           # for the year after the latest vintage before CUTOFF; a later Q4 print whose full-year actuals exclude its own
                           # year (FY2007's encoding); a later vintage excluding a year, with every text and figure the models quote planted
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            x = {**copy.deepcopy(g), "published": later, "doc": "PLANTED", "note": "PLANTED"}
            if g.get("level_stated"):
                x.update(level_m=[0.5, 0.6], yoy_pct=[-99, -98], quote="PLANTED", display="PLANTED", prior_label="PLANTED")
            if g.get("eps_guide") is not None:
                x.update(eps_guide=[0.01, 0.02], eps_quote="PLANTED", eps_guide_note="PLANTED", eps_ex_item={"eps": [0.01, 0.02], "quote": "PLANTED"})
            if g.get("rev_guide_usd_b") is not None:
                x.update(rev_guide_usd_b=[0.1, 0.2], rev_quote="PLANTED")
            if g.get("rev_guide_pct") is not None:       # a fiscal-year revenue guide stated as growth (CRM 2010-2012)
                x.update(rev_guide_pct=[-99, -98], rev_quote="PLANTED")
            if g.get("op_margin_guide_pct") is not None:  # the fiscal-year GAAP operating margin guide (CRM 2022-2026)
                x.update(op_margin_guide_pct=[-99.0, -98.0], margin_quote="PLANTED")
            f["guides"].append(x)
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_quote": "PLANTED",
                                "eps_guide_note": "PLANTED", "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "sub_growth": -99.0, "tax_rate": 0.99,
              "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 FY98", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0,
                 prev_fy_sub_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", fcf_label="PLANTED",
                 cash_b=99.0, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL", margin_signal_name="PLANTED",
                 fy_label="PLANTED", eps_first_excluded={"1990": "PLANTED"})
        if f.get("reduced_data", {}).get("first_unread", later) >= cutoff:   # (CRM 2013-2017) a reduced-data flag dated after CUTOFF
            f["reduced_data"] = {"first_unread": later, "note": "PLANTED"}
        if f.get("reduced_data", {}).get("full_from", later) >= cutoff:      # (CRM 2022-2026) a full-data date after CUTOFF
            f["reduced_data"] = {**f["reduced_data"], "full_from": later, "full_note": "PLANTED"}
        if "ai_words" in v:                                                  # the 10-K's own AI words (CRM 2022-2026)
            v["ai_words"] = "PLANTED"
        if cutoff > f.get("reduced_data", {}).get("full_from", "9999"):      # the later vintage as a full-data date reads it
            v["full_data"] = True
        if f.get("events") and not [e for e in f["events"] if e["published"] < cutoff]:   # a later GENAI event (CRM 2022-2026)
            e = copy.deepcopy(f["events"][0])
            e.update(published=later, doc="PLANTED", risk_quote="PLANTED", risk_short="PLANTED", offering="PLANTED")
            f["events"].append(e)
    if TICKER == "ADBE":   # (the CRM block) a later guide for every quarter and fiscal year guided before CUTOFF (the latest guide for a
                           # field wins) with absurd values, then a later loss range for every guided year; absurd full-year actuals on the
                           # planted print for the year after the latest vintage before CUTOFF; a later vintage with every text and figure
                           # the models quote planted
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            x = {**copy.deepcopy(g), "published": later, "doc": "PLANTED", "note": "PLANTED"}
            if g.get("level_stated"):
                x.update(level_m=[0.5, 0.6], yoy_pct=[-99, -98], quote="PLANTED", display="PLANTED", prior_label="PLANTED")
            if g.get("eps_guide") is not None:
                x.update(eps_guide=[0.01, 0.02], eps_quote="PLANTED", eps_guide_note="PLANTED", eps_non_gaap="PLANTED", eps_row="PLANTED")
            if g.get("outlook_elsewhere"):      # (ADBE 2010-2013) targets posted on the website, not filed
                x.update(outlook_elsewhere="PLANTED")
                f["guides"].append({"fy": g["fy"], "published": later, "source": g["source"], "doc": "PLANTED", "quarter": g["quarter"],
                                    "level_stated": True, "level_m": [0.5, 0.6], "prior_label": "PLANTED", "prior_sales_m": 1.0,
                                    "prior_source": g["source"], "prior_row": "PLANTED", "yoy_pct": [-50.0, -40.0], "quote": "PLANTED",
                                    "display": "PLANTED", "note": "PLANTED"})
            if g.get("rev_guide_pct") is not None:
                x.update(rev_guide_pct=[-99, -98], rev_quote="PLANTED")
            if g.get("op_margin_guide_pct") is not None:
                x.update(op_margin_guide_pct=[-99.0, -98.0], margin_quote="PLANTED", margin_row="PLANTED")
            f["guides"].append(x)
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_quote": "PLANTED",
                                "eps_guide_note": "PLANTED", "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
                             "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99,
                             "tax_note": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0,
                 tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", fcf_label="PLANTED", dividend_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED", kind="CYCLICAL",
                 margin_signal_name="PLANTED", fy_label="PLANTED", eps_published={**v["eps_published"], "2099": later})
        v["eps_normalized"] = {y: 0.01 for y in v["eps_normalized"]}
        v["revenue_usd_b"] = {**{y: 0.01 for y in v["revenue_usd_b"]}, "2099": 0.01}
        v["diluted_shares_m"] = {**{y: 1.0 for y in v["diluted_shares_m"]}, "2099": 1.0}
        for k in ("cloud_quote", "cloud_trend_quote", "published_note"):       # (ADBE 2010-2013) the 10-K's cloud words
            if k in v:
                v[k] = "PLANTED"
        if "theme_words" in v:                                                  # (ADBE 2014-2017) the 10-K's words on the live themes
            v["theme_words"] = {k: "PLANTED" for k in v["theme_words"]}
        # (ADBE 2014-2017) a restatement not public before CUTOFF made absurd (the FY2014 10-K's revision of Q4 FY14 keeps its date), and a
        # later restatement of every other print public before CUTOFF; the planted print drops its copy's restatement
        last.pop("restated", None)
        for p in [p for p in f["prints"] if p["published"] < cutoff and p.get("quarter") != "Q1 FY99"]:
            r0 = p["raw"]
            if p.get("restated") and p["restated"]["published"] < cutoff:
                continue
            om0 = r0["op_income_prior_k"] / r0["sales_prior_k"] * 100
            p["restated"] = {"published": (p.get("restated") or {}).get("published", later), "source": last["source"],
                             "sources": [last["source"]], "raw": {"ms_k": 9.9e6, "op_income_k": -99.0}, "eps_q": 0.01,
                             "op_margin": round(-99.0 / r0["sales_k"] * 100 + 0.0, 2),
                             "op_margin_bp": round((-99.0 / r0["sales_k"] * 100 - om0) * 100 + 0.0, 1),
                             "opex_pct": 999.0, "opex_gap_pp": 999.0, "note": "PLANTED", "rows": ["PLANTED"]}
        # (ADBE 2018-2021) a later withdrawal of every fiscal year guided before CUTOFF, and a later company name
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": True,
                                "withdrawn_quote": "PLANTED", "note": "PLANTED"})
        f["company_names"].append({"published": later, "source": last["source"], "company": "PLANTED", "quote": "PLANTED",
                                   "symbol_note": "PLANTED"})
        # (ADBE 2022-2026) a later GENAI reading (a 10-K naming AI competitors) and the planted vintage's own AI words
        if "ai_words" in v:
            v["ai_words"] = "PLANTED"
        e0 = next((e for e in f.get("events", []) if e["theme"] == "GENAI"), None)
        if e0:
            e = copy.deepcopy(e0)
            e.update(published=later, doc="PLANTED", heading="PLANTED", risk_quote="PLANTED", rival_quote="PLANTED", offering="PLANTED",
                     offering_short="PLANTED", risk_short="PLANTED")
            f["events"].append(e)
        # (ADBE 2010-2013) every fiscal year end whose source is published on or after CUTOFF moved two weeks earlier
        fc = f["fiscal_calendar"]
        for y, e in list(fc["fy_ends"].items()):
            if f["sources"][fc["fy_end_sources"][y]]["published"] >= cutoff:
                fc["fy_ends"][y] = (dt.date.fromisoformat(e) - dt.timedelta(days=14)).isoformat()
    if TICKER == "SBUX":   # (the ADBE block) a later guide for every fiscal year and quarter guided before CUTOFF with absurd values, then a
                           # later loss range for every guided year and a later withdrawal of every field; absurd full-year actuals on the
                           # planted print for the year after the latest vintage before CUTOFF; a later vintage with every text and figure
                           # the models quote planted; every fiscal year end whose source is published on or after CUTOFF moved
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            x = {**copy.deepcopy(g), "published": later, "doc": "PLANTED", "note": "PLANTED"}
            for k in [k for k in x if k.endswith("_quote")]:
                x[k] = "PLANTED"
            if g.get("eps_guide") is not None:
                x.update(eps_guide=[0.01, 0.02], eps_basis="PLANTED", eps_gaap="PLANTED")
                x.pop("eps_growth", None)
                x.pop("eps_growth_base", None)
            if g.get("rev_guide_pct") is not None:
                x.update(rev_guide_pct=[-99.0, -98.0])
            if g.get("q_rev_growth") is not None:
                x.update(q_rev_growth=[-99.0, -98.0])
            if g.get("op_margin_guide_pct") is not None:      # (SBUX 2010-2013) a margin target level or step
                x.update(op_margin_guide_pct=[-99.0, -98.0])
            if g.get("op_margin_step_bp") is not None:
                x.update(op_margin_step_bp=[-999.0, -998.0])
            if g.get("rev_guide_usd_b") is not None:          # (SBUX 2018-2021) a dollar revenue range on its stated base
                x.update(rev_guide_usd_b=[0.01, 0.02], rev_base_note="PLANTED")
            for k in ("eps_words", "eps_bound", "rev_words", "margin_words", "display", "outlook_elsewhere"):   # (2014-2017: outlook_elsewhere)
                if k in x:
                    x[k] = "PLANTED"
            x.pop("withdrawn", None)
            f["guides"].append(x)
        # (SBUX 2010-2013) a later dividend rate in SBUX's encoding, and a later restatement note on every print and Q4 year public
        # before CUTOFF; the planted print drops the copied print's own notes
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff]
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED"})
        last.pop("later_notes", None)
        last.pop("fy_actual_later", None)
        for p in [p for p in f["prints"] if p["published"] < cutoff and p.get("quarter") != "Q1 FY99"]:
            p["later_notes"] = [n for n in p.get("later_notes", []) if n["published"] < cutoff] + [
                {"published": later, "source": last["source"], "note": "PLANTED"}]
            if p.get("fy_actual"):
                p["fy_actual_later"] = [n for n in p.get("fy_actual_later", []) if n["published"] < cutoff] + [
                    {"published": later, "source": last["source"], "note": "PLANTED"}]
        for q in [p["quarter"] for p in f["prints"] if p["published"] < cutoff and p.get("quarter") != "Q1 FY99"]:   # next quarters
            n, y = int(q[1]), int(q[-2:])
            nq = f"Q{n % 4 + 1} FY{(y + (1 if n == 4 else 0)) % 100:02d}"
            f["guides"].append({"fy": 2000 + y + (1 if n == 4 else 0), "published": later, "source": last["source"], "doc": "PLANTED",
                                "quarter": nq, "q_rev_growth": [-50.0, -40.0], "q_rev_quote": "PLANTED", "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_quote": "PLANTED",
                                "eps_basis": "PLANTED", "note": "PLANTED"})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "withdrawn": ["eps_guide", "rev_guide_pct"],
                                "withdrawn_quote": "PLANTED", "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
                             "pretax_margin_note": "PLANTED", "sales_growth": -99.0, "comps": -99, "stores": 1, "stores_growth": -99.0,
                             "tax_rate": 0.99, "tax_note": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_sales_growth=-99.0, prev_fy_comps=-99,
                 prev_fy_stores=1, prev_fy_stores_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED",
                 fcf_label="PLANTED", dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", kind="CYCLICAL", margin_signal_name="PLANTED", fy_label="PLANTED",
                 listing_quote="PLANTED", published_note="PLANTED", eps_notes={"2099": "PLANTED"},
                 eps_published={**v["eps_published"], "2099": later})
        if "theme_reads" in v:     # (SBUX 2014-2017) the live themes' readings and the reclassification note of the later vintage
            v["theme_reads"] = {k: "PLANTED" for k in v["theme_reads"]}   # (SBUX 2018-2021: CLOUD, EV and CRYPTO too; 2022-2026: GENAI, GLP1)
        v["glp1_acknowledged"] = {"doc": "PLANTED", "risk_quote": "PLANTED", "heading": "PLANTED"}   # (SBUX 2022-2026) the GLP1 watch
        v["reclass_note"] = "PLANTED"
        v["eps_normalized"] = {y: 0.01 for y in v["eps_normalized"]}
        v["revenue_usd_b"] = {**{y: 0.01 for y in v["revenue_usd_b"]}, "2099": 0.01}
        v["diluted_shares_m"] = {**{y: 1.0 for y in v["diluted_shares_m"]}, "2099": 1.0}
        fc = f["fiscal_calendar"]
        for y, e in list(fc["fy_ends"].items()):
            if f["sources"][fc["fy_end_sources"][y]]["published"] >= cutoff:
                fc["fy_ends"][y] = (dt.date.fromisoformat(e) - dt.timedelta(days=14)).isoformat()
    if TICKER == "NFLX":   # a later guide for every quarter and fiscal year guided before CUTOFF (the latest guide for a field wins) with
                           # absurd values, then a later loss range for every guided year; absurd full-year actuals on the planted print
                           # for the year after the latest vintage (or Q4 print) before CUTOFF; a later vintage excluding a year, with
                           # every text and figure the models quote planted; a later debt note
        for g in [g for g in f["guides"] if g["published"] < cutoff and g.get("doc") != "PLANTED"]:
            x = {**copy.deepcopy(g), "published": later, "doc": "PLANTED", "note": "PLANTED", "display": "PLANTED"}
            if g.get("level_stated"):
                x.update(level_m=[0.5, 0.6], yoy_pct=[-99.9, -99.8], quote="PLANTED", prior_label="PLANTED", prior_sales_m=500.0,
                         prior_row="PLANTED")
            if g.get("eps_guide") is not None:
                x.update(eps_guide=[0.01, 0.02], eps_quote="PLANTED", eps_guide_note="PLANTED")
            if g.get("rev_guide_usd_b") is not None:
                x.update(rev_guide_usd_b=[0.1, 0.2], rev_quote="PLANTED")
            if g.get("op_margin_guide") is not None:     # (NFLX 2010-2013) the FY2010 operating margin target
                x.update(op_margin_guide=-99.0, op_margin_quote="PLANTED")
            if g.get("op_margin_range"):                 # (NFLX 2018-2021) a target range
                x.update(op_margin_range=[-99.0, -98.0])
            if g.get("segments_only"):                   # (NFLX 2010-2013) a letter's segment-only quarter guide
                x.update(quote="PLANTED", segment_margin_words="PLANTED", segment_lines=["PLANTED"])
            f["guides"].append(x)
        # (NFLX 2010-2013) a later guidance-policy sentence and a later restatement of every print public before CUTOFF; the planted
        # print, a copy of the latest one, drops that print's own restatement (its figures are planted)
        last.pop("restated", None)
        for x in [x for x in f.get("guidance_policy", []) if x["published"] < cutoff]:
            f["guidance_policy"].append({**x, "published": later, "doc": "PLANTED", "quote": "PLANTED"})
        for p in [p for p in f["prints"] if p["published"] < cutoff and p.get("quarter") != "Q1 2099" and not p.get("restated")]:
            r0 = p["raw"]
            om0 = r0["op_income_prior_k"] / r0["sales_prior_k"] * 100
            p["restated"] = {"published": later, "source": last["source"], "sources": [last["source"]], "raw": {"op_income_k": -99.0, "pretax_k": -99.0},
                             "op_margin": round(-99.0 / r0["sales_k"] * 100 + 0.0, 2),
                             "op_margin_bp": round((-99.0 / r0["sales_k"] * 100 - om0) * 100 + 0.0, 1), "eps_q": 0.01, "note": "PLANTED",
                             "rows": ["PLANTED"]}
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_quote": "PLANTED",
                                "eps_guide_note": "PLANTED", "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        q4s = [p for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff]
        y0 = max([int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]] + [p["fy_actual"]["fy"] for p in q4s]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
                             "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "sub_growth": -99.0,
                             "tax_rate": 0.99, "tax_note": "PLANTED"}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0,
                 prev_fy_sub_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", fcf_label="PLANTED",
                 cash_b=99.0, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL", margin_signal_name="PLANTED",
                 fy_label="PLANTED", eps_first_excluded={"1990": "PLANTED"}, cloud_quote="PLANTED")
        v.update(ecommerce_quote="PLANTED", streaming_quote="PLANTED", subs_basis="PLANTED")    # (NFLX 2014-2017) the theme words
        v.update(ecommerce_competitor_quote="PLANTED")                                           # (NFLX 2018-2021)
        v.update(streaming_reading="PLANTED", ai_reading="PLANTED", glp1_reading="PLANTED",
                 sub_growth_nr="PLANTED")                                                        # (NFLX 2022-2026)
        f.setdefault("buyback_programs", []).append({"published": later, "source": last["source"], "quote": "PLANTED",
                                                     "note": "PLANTED"})                          # (NFLX 2018-2021) a later repurchase fact
        f.setdefault("debt", []).append({"published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
    if TICKER == "MNST":   # (the NFLX plants) absurd full-year actuals on the planted print for the year after the latest vintage (or
                           # Q4 print) before CUTOFF; a later vintage of the other kind with every text and figure the models quote
                           # planted; a later repurchase fact and a later no-guide fact
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        q4s = [p for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff]
        y0 = max([int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]] + [p["fy_actual"]["fy"] for p in q4s]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
                             "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "gross_sales_growth": -99.0,
                             "tax_rate": 0.99, "tax_note": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0,
                 prev_fy_gross_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED",
                 fcf_label="PLANTED", cash_b=99.0, dividend_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED", symbol="PLANTED",
                 pe_window_start="1990-01-02", kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL",
                 margin_signal_name="PLANTED", fy_label="PLANTED")
        f.setdefault("buyback_programs", []).append({"published": later, "source": last["source"], "quote": "PLANTED",
                                                     "note": "PLANTED"})
        f.setdefault("no_guide", []).append({"published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                             "reading": "PLANTED"})
        # (MNST 2010-2013) the planted vintage's CLOUD reading; a later company name and a later listing naming a symbol
        v.update(cloud_note="PLANTED", company="PLANTED")
        f.setdefault("company_names", []).append({"published": later, "source": last["source"], "effective": later,
                                                  "company": "PLANTED", "quote": "PLANTED", "note": "PLANTED"})
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        # (MNST 2014-2017) the planted vintage's readings of every live theme, a later successor issuer, a later 10-Q source on the
        # planted print
        v.update(theme_notes={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",
                                                     "GENAI", "GLP1")},      # (MNST 2022-2026) GENAI and GLP1
                 gross_sales_note="PLANTED")      # (MNST 2018-2021) EV and CRYPTO
        # (MNST 2022-2026) the planted print's absurd restatement of the year before its full-year actuals
        last["fy_actual"].update(restates={str(y0 - 1): 0.01}, restates_note="PLANTED")
        f.setdefault("successor_issuers", []).append({"published": later, "source": last["source"], "effective": later,
                                                      "company": "PLANTED", "exchange": "PLANTED", "symbol": "PLANTED",
                                                      "quote": "PLANTED", "symbol_quote": "PLANTED", "note": "PLANTED"})
        last["extra_sources"] = [last["source"]]
        # (MNST 2018-2021) absurd later gross sales on the planted print, public from the planted date
        last["gross_later"] = {"published": later, "source": last["source"], "gross_sales_k": 2, "gross_sales_prior_k": 50,
                               "rows": ["PLANTED"], "sales_note": "PLANTED"}
    if TICKER == "MU":     # a later vintage excluding a year and readmitting none, with planted texts and figures
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", cash_b=99.0,
                 dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02")
        # (MU 2022-2026) the later vintage of the other kind (the CAT encoding; MU is CYCLICAL from the FY2025 10-K)
        v.update(kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL")
    if TICKER == "INTC":   # (INTC 2008-2009) a later vintage of the other kind excluding a year, with planted texts, figures and window start
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED",
                 dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02",
                 kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL", cloud_quote="PLANTED")   # (INTC 2010-2013) cloud
        v["theme_words"] = {"ENERGY_TRANSITION": "PLANTED", "absent": ["e-commerce", "streaming"]}   # (INTC 2014-2017) theme words
        # (INTC 2018-2021) the later vintage's cloud market words and its streaming, electric-vehicle and crypto readings planted
        v.update(cloud_market="PLANTED")
        v["theme_words"].update(STREAMING="PLANTED", EV="PLANTED", absent=["e-commerce", "electric vehicles", "cryptocurrency",
                                                                           "blockchain"])
        # (INTC 2022-2026) the later vintage reads every theme on its own words ('theme_reading', planted for each theme in the registry)
        v["theme_reading"] = {k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                                      "GLP1", "OFFSHORE")}
    if TICKER == "AMD":    # (the MU plants) a later vintage excluding a year and readmitting none, with planted texts, figures, kind
                           # and window start
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", cash_b=99.0,
                 dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", why="PLANTED",
                 eps_first_excluded={"1990": "PLANTED"})
        v.update(kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL")
        v.update(cloud_quote="PLANTED", cloud_doc="PLANTED")   # (AMD 2010-2013) planted cloud words, read from CLOUD's live date
        # (AMD 2014-2017) planted readings for the themes live from 2015 (ECOMMERCE, STREAMING, ENERGY_TRANSITION)
        v.update(theme_reading={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",   # +AMD 2018-2021
                                                       "GENAI", "GLP1")})                                           # +AMD 2022-2026
    if TICKER == "NVDA":   # a later vintage excluding a year, with every per-share figure on a planted share basis before every split
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v["share_basis"] = {y: "1990-01-01" for y in v["eps_normalized"]}
    if TICKER == "BKR":    # a later vintage excluding a year (BKR 2014-2017: the 2015 and 2016 losses)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
    if TICKER == "F":      # a later vintage excluding a year with planted share and margin notes, and a later display-only guide for every
                           # year guided before CUTOFF (the latest guide for a year wins) (F 2022-2026)
        # the planted print and vintage belong to the era the cutoff's dates are built in (F 2019-2021: the early era's records for 2021
        # carry era "r2008", and each builder reads only its own era's)
        for x in (last, v):
            x.pop("era", None)
            if cutoff < "2022-01-01":
                x["era"] = "r2008"
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(shares_note="PLANTED", prev_fy_margin_note="PLANTED", prev_fy_ws_note="PLANTED", cash_return_text="PLANTED",
                 dividend_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", normalization="PLANTED")
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            f["guides"].append({**copy.deepcopy(g), "published": later, "doc": "PLANTED", "quote": "PLANTED", "note": "PLANTED"})
        if cutoff < "2022-01-01":   # the early era (F 2008-2011): the planted print's full-year actuals exclude its own year, update every
                                    # excluded year's note and readmit every excluded year; the planted vintage readmits none
            ex = v.get("eps_excluded", {})
            last["fy_actual"] = {"fy": 2099, "fy_label": "FY99", "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "pretax_margin": -50.0,
                                 "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "ws_pct": -60.0, "ws_note": "PLANTED",
                                 "tax_rate": 0.9, "tax_note": "PLANTED", "eps_normalized": None, "excluded_note": "PLANTED",
                                 "normalization_note": "PLANTED", "excluded_updates": {y: "PLANTED" for y in ex},
                                 "readmits": {y: 0.01 for y in ex}, "readmit_note": "PLANTED"}
            last["fc_note"] = "PLANTED"
            v.update(why="PLANTED", business_line="PLANTED", tax_note="PLANTED", fcf_b=99.0, fcf_name="PLANTED")
            # (F 2015-2018) a planted cash label, a later adjusted EPS guide for every year guided before CUTOFF and for the next two, and a
            # later restatement of every year of the latest vintage before CUTOFF
            last.update(cash_label="PLANTED", cash_b=99.0)
            for y in sorted({g["fy"] for g in f.get("eps_guides_r2008", []) if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
                f.setdefault("eps_guides_r2008", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                             "eps": [0.01, 0.02], "quote": "PLANTED", "note": "PLANTED"})
            v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
            f.setdefault("restatements_r2008", []).append({"published": later, "source": last["source"], "doc": "PLANTED",
                                                           "years": {y: {"eps": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}})
    if TICKER == "CTVA":   # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF, a later vintage
                           # whose every text and figure the models quote is planted and which excludes a year, and later guides for every
                           # year guided before CUTOFF: one without a net sales range and one with only a display (the latest guide wins)
        last["fy_actual"] = {"fy": int(max(k for k in list(v["eps_normalized"]) + list(v.get("eps_excluded", {})) if k != "2099")) + 1,
                             "fy_label": "FY99", "eps_normalized": 0.01, "excluded_note": None, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
                             "op_margin": -50.0, "op_margin_note": "PLANTED", "sales_growth": -60.0, "seed_growth": -60.0, "cp_growth": -60.0,
                             "seed_org_pct": -60.0, "cp_org_pct": -60.0, "org_pct": -60.0, "check_pretax_margin": -50.0,
                             "check_pretax_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "groups": [["PLANTED", 1, -99]],
                             "groups_basis": "PLANTED", "one_off_test": {"items_after_tax_m": 0, "income_cont_attributable_m": 1,
                                                                         "distorted": False, "row": "PLANTED"}}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_op_margin=-50.0, dividend_annual=9.99, fcf_b=99.0,
                 kind_text="PLANTED", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "display": "PLANTED", "rev_none": "PLANTED"})
    if TICKER == "KMI":    # segment EBDA that a 10-Q after CUTOFF first states, on the last print before it (the PEP servings_later rule),
                           # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, and a later
                           # vintage whose every text and figure the models quote is planted and which excludes a year
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if p0["seg_pct"] is None and p0.get("seg_later", {}).get("published", cutoff) >= cutoff:
            p0["seg_later"] = {"seg_pct": -60.0, "ngp_pct": -60.0, "published": later, "source": p0["source"], "note": "PLANTED"}
        last["fy_actual"] = {"fy": int(max(k for k in list(v["eps_normalized"]) + list(v.get("eps_excluded", {})) if k != "2099")) + 1,
                             "fy_label": "FY99", "eps_normalized": 0.01, "excluded_note": None, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -50.0, "op_margin_note": "PLANTED", "sales_growth": -60.0,
                             "check_pretax_margin": -50.0, "check_pretax_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                             "one_off_test": {"kind": "charges", "items_after_tax_m": 0, "income_attributable_m": 1, "distorted": False,
                                              "note": "PLANTED"}}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_op_margin=-50.0, dividend_annual=9.99, fcf_b=99.0,
                 kind_text="PLANTED", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"},
                 reserves_quote="PLANTED", transition_quote="PLANTED")      # the energy-transition watch-list words (KMI 2015-2018)
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):     # a later GAAP earnings guide in each form (KMI 2019-2022)
            for extra in ({"ni_guide_m": [1.0, 2.0]}, {"ni_budget_m": 1.0, "ni_vs_budget_pct": -99.0, "earnings_words": "PLANTED"}):
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "display": "PLANTED",
                                    "rev_none": True, **extra})
    if TICKER == "LYB":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, the planted
                           # print restating every year of the history (the 'restates' field), a later vintage whose every text and figure
                           # the models quote is planted and which excludes a year, and a later share repurchase program (LYB 2012-2013)
        last["fy_actual"] = {"fy": int(max(k for k in list(v["eps_normalized"]) + list(v.get("eps_excluded", {})) if k != "2099")) + 1,
                             "fy_label": "FY99", "eps_normalized": 0.01, "excluded_note": None, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -50.0, "op_margin_note": "PLANTED", "sales_growth": -60.0,
                             "check_pretax_margin": -50.0, "check_pretax_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                             "one_off_test": {"kind": "charges", "items_after_tax_m": 0, "income_attributable_m": 1, "distorted": False,
                                              "note": "PLANTED"}}
        last["restates"] = {y: {"eps_normalized": 0.01, "revenue_usd_b": 0.01, "note": "PLANTED"} for y in v["eps_normalized"] if y != "2099"}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_op_margin=-50.0, dividend_annual=9.99, fcf_b=99.0,
                 kind_text="PLANTED", kind="PLANTED", revenue_note="PLANTED", fcf_label="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"},
                 refining_quote="PLANTED", transition_quote="PLANTED", tenk_label="PLANTED",   # the watch-list words (LYB 2014-2017)
                 cloud_quote="PLANTED",                                                        # the 10-Ks' cloud words (LYB 2018-2021)
                 ai_quote="PLANTED")                     # the 10-Ks' generative AI words (LYB 2022-2026)
        # (LYB 2022-2026) a second later vintage with the refining business discontinued (ENERGY_TRANSITION out of scope), and a later
        # Q4 print with no operating or pre-tax income (n/r) whose year is a loss, excluded (eps_gaap)
        v2 = copy.deepcopy(v)
        v2.update(refining_exit_quote="PLANTED", tenk_scan=True)
        v2.pop("refining_quote", None)
        v2.pop("transition_quote", None)
        f["history_vintages"].append(v2)
        last2 = copy.deepcopy(last)
        last2.update(quarter="Q4 2099", q=4, opm=None, opm_bp=None, ptm=None, ptm_bp=None,
                     raw={**last["raw"], "oi_m": None, "oi_prior_m": None, "pti_m": None, "pti_prior_m": None})
        last2["fy_actual"] = {**last["fy_actual"], "eps_normalized": None, "eps_gaap": -9.99, "excluded_note": "PLANTED",
                              "op_margin": None, "op_margin_note": None, "check_pretax_margin": None, "check_pretax_note": None,
                              "tax_rate": None, "tax_note": None,
                              "one_off_test": {"kind": "charges", "items_after_tax_m": 9.0, "income_attributable_m": -1,
                                               "distorted": True, "note": "PLANTED"}}
        f["prints"].append(last2)
        f["buyback_programs"].append({"published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED", "text": "PLANTED"})
    if TICKER == "TRGP":   # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted and which excludes a year, and a later
                           # display-only outlook for the planted year and every year guided (TRGP 2012-2013, retro/README.md, "TRGP")
        last["fy_actual"] = {"fy": int(max(k for k in list(v["eps_normalized"]) + list(v.get("eps_excluded", {})) if k != "2099")) + 1,
                             "fy_label": "FY99", "eps_normalized": 0.01, "excluded_note": None, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -50.0, "op_margin_note": "PLANTED", "sales_growth": -60.0,
                             "check_pretax_margin": -50.0, "check_pretax_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                             "one_off_test": {"kind": "charges", "items_after_tax_m": 0, "income_attributable_m": 1, "distorted": False,
                                              "note": "PLANTED"}}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_op_margin=-50.0, fcf_b=99.0, why="PLANTED; no theme in taxonomy_eras.json is live PLANTED",
                 kind_text="PLANTED", kind="PLANTED", revenue_note="PLANTED", fcf_label="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099, int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "rev_none": True, "display": "PLANTED"})
        # (TRGP 2014-2017) a later vintage's theme-clause words (the greenhouse gas, refinery services and splitter quotes), a later
        # restatement of the last print before CUTOFF with absurd figures (a real one public before CUTOFF stays; 'restated' is a list
        # in publication order), and a later revenue revision of every year
        v.update(ghg_quote="PLANTED", refinery_quote="PLANTED", splitter_quote="PLANTED", tenk_label="PLANTED")
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        p0["restated"] = list(p0.get("restated", [])) + [
            {"published": later, "source": p0["source"], "raw": dict(PLANT["raw"]),
             **{k: PLANT[k] for k in ("sales_b", "sales_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m",
                                      "eps_note", "sales_note")}}]
        f.setdefault("revenue_restatements", []).append(
            {"published": later, "source": p0["source"], "revenue_usd_b": {y: 0.01 for y in v["revenue_usd_b"]}, "note": "PLANTED"})
        # (TRGP 2018-2021) a later GAAP earnings guide (an estimated net income attributable to TRC, with planted preferred dividends and
        # share count) for every year guided, the cutoff's year and the next, and the later vintage's own splitter and cloud words
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "rev_none": True, "display": "PLANTED",
                                "ni_trc_est_m": 9999.0, "pref_q_m": [0.1, 0.1], "pref_source": last["source"], "shares_basic_m": 1.0,
                                "shares_source": last["source"], "shares_note": "PLANTED", "ni_row": "PLANTED", "doc": "PLANTED"})
        v.update(splitter_text="PLANTED", cloud_text="PLANTED")
        # (TRGP 2022-2026) a later post-redemption earnings guide (the year's recorded deductions in place of the preferred dividends) for
        # every year guided, the cutoff's year and the next, and the later vintage's own words on artificial intelligence
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "rev_none": True, "display": "PLANTED",
                                "ni_trc_est_m": 8888.0, "deduct_ytd_m": 0.2, "deduct_source": last["source"], "deduct_note": "PLANTED: PLANTED",
                                "shares_basic_m": 2.0, "shares_source": last["source"], "shares_note": "PLANTED", "ni_row": "PLANTED",
                                "doc": "PLANTED"})
        v.update(ai_text="PLANTED")
    if TICKER == "SO":     # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF, and a later
                           # vintage whose every text and figure the models quote is planted (SO 2008-2009)
        last["fy_actual"] = {"fy": int(max(k for k in v["eps_normalized"] if k != "2099")) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "margin": -50.0,
                             "margin_note": "PLANTED", "check_pretax_margin": -50.0, "check_pretax_note": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "sales_growth": -60.0, "kwh_pct": -60.0, "seg_pct": -60.0, "eps_basis": "PLANTED"}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_margin=-50.0, dividend_annual=9.99,
                 eps_bases={y: "PLANTED" for y in v["eps_normalized"]},   # every year on a planted basis (SO 2010-2013)
                 transition_quote="PLANTED", reserves_quote="PLANTED",      # the energy-transition watch-list words (SO 2014-2017)
                 transition_intro="PLANTED", eps_excluded={y: "PLANTED" for y in v.get("eps_excluded", {})},   # (SO 2018-2021)
                 mine_quote="PLANTED", reclaim_quote="PLANTED")      # the out-of-scope reading's words (SO 2022-2026)
        # (SO 2022-2026) a later adjusted EPS guide for every year guided before CUTOFF and for the cutoff's year and the next
        for y in sorted({g["fy"] for g in f.get("eps_guides", []) if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f.setdefault("eps_guides", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                   "eps": [0.01, 0.02], "quote": "PLANTED", "note": "PLANTED"})
    if TICKER == "NEE":    # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted, and a later display-only guide for every
                           # year (NEE 2008-2009); the generic plant's guide carries fields the builder refuses, so it is made display-only
        last["fy_actual"] = {"fy": int(max(k for k in v["eps_normalized"] if k != "2099")) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "margin": -50.0,
                             "margin_note": "PLANTED", "check_pretax_margin": -50.0, "check_pretax_note": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "sales_growth": -60.0, "kwh_pct": -60.0, "seg_pct": -60.0, "customers_k": 1.0,
                             "customers_pct": -60.0}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_margin=-50.0, dividend_annual=9.99,
                 prev_fy_customers_pct=-60.0, eps_published={y: later for y in v["eps_normalized"]},
                 diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]}, shares_published={y: later for y in v["diluted_shares_m"]},
                 reserves_quote="PLANTED", transition_quote="PLANTED",      # the energy-transition watch-list words (NEE 2014-2017)
                 franchise_note="PLANTED")                                  # and the franchise line's note (NEE 2014-2017)
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                for k in ("eps_guide", "rev_guide", "rev_guide_label", "volume_guide"):
                    g.pop(k, None)
        for x in f.get("listings", []):    # the planted later listing names a symbol, as the encoded one does
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
    if TICKER == "ETR":    # (retro/README.md, "ETR") absurd full-year actuals on the planted print, for the year after the latest vintage
                           # before CUTOFF; a later vintage whose every text and figure the models quote is planted, excluding a year; a
                           # later EPS guide with the builder's own fields for every year guided before CUTOFF, the cutoff's year and the
                           # next; the generic plant's guide carries fields the builder refuses, so they are dropped; the planted listing
                           # names a symbol, as the encoded one does
        last["fy_actual"] = {"fy": int(max(k for k in v["eps_normalized"] if k != "2099")) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "margin": -50.0,
                             "margin_note": "PLANTED", "check_pretax_margin": -50.0, "check_pretax_note": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "sales_growth": -60.0, "kwh_pct": -60.0, "seg_pct": -60.0, "price": 0.01, "gwh": 1.0,
                             "price_label": "PLANTED"}           # the price label (ETR 2010-2013)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_margin=-50.0, dividend_annual=9.99, prev_fy_price=0.01,
                 prev_fy_gwh=1.0, prev_fy_kwh_pct=-60.0, prev_fy_seg_pct=-60.0, prev_fy_sales_growth=-60.0, cash_b=99.0, fcf_b=99.0,
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, pe_window_start="2099-01-01",
                 theme_note="PLANTED", price_label="PLANTED", why="PLANTED")   # the CLOUD reading and price label (ETR 2010-2013)
        v["theme_reads"] = {k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",   # each theme's reading (ETR 2014-2017)
                                                   "EV", "CRYPTO",                                             # EV and CRYPTO (ETR 2018-2021)
                                                   "GENAI", "GLP1")}                                           # GENAI and GLP1 (ETR 2022-2026)
        if cutoff >= "2022-01-01":         # (ETR 2022-2026) a later print with no merchant price: the None-tolerant engine's path
            last.update(seg_pct=None, seg_note="PLANTED")
            last["raw"].update(price=None, price_prior=None)
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                for k in ("eps_guide", "rev_guide", "rev_guide_label", "volume_guide"):
                    g.pop(k, None)
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_lo": 0.03, "eps_hi": 0.04,
                                "display": "PLANTED", "basis": "PLANTED", "words": "PLANTED"})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_lo": 0.05, "eps_hi": 0.06,
                                "display": "PLANTED", "basis": "PLANTED", "unused": "PLANTED"})   # a display-only adjusted range (ETR 2018-2021)
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
    if TICKER == "AEP":    # (retro/README.md, "AEP") the planted print's own statement, absurd and public at once; absurd full-year actuals
                           # on it for the year after the latest vintage (or Q4 print) before CUTOFF; every real print's statement first
                           # public on or after CUTOFF made absurd (its 10-Q or 10-K, a fact from after CUTOFF); a later vintage whose every
                           # text and figure the models quote is planted, with a planted window start and first excluded year; a later
                           # ongoing EPS guide for every year guided before CUTOFF, the cutoff's year and the next; the generic plant's
                           # guide is one the builder refuses, so it is dropped; the planted listing names a symbol; a later split
        def _absurd_stmt(st_, pub_):
            st_.update(published=pub_, rev_m=4.0, rev_prior_m=400.0, oi_m=-99.0, oi_prior_m=99.0, note="PLANTED", rows=["PLANTED"])
            st_.update(sales_pct=round((4.0 / 400.0 - 1) * 100 + 0.0, 1), opm=round(-99.0 / 4.0 * 100 + 0.0, 2),
                       opm_bp=round((round(-99.0 / 4.0 * 100 + 0.0, 2) - round(99.0 / 400.0 * 100 + 0.0, 2)) * 100, 1))
        last["stmt"] = dict(last["stmt"], source=last["source"])
        _absurd_stmt(last["stmt"], later)
        for p_ in f["prints"]:
            if p_ is not last and p_["stmt"]["published"] >= cutoff:
                _absurd_stmt(p_["stmt"], p_["stmt"]["published"])
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p_["fy_actual"]["fy"] for p_ in f["prints"]
                                                           if p_.get("fy_actual") and p_["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "sales_growth": -60.0, "normalization_note": "PLANTED"}
        last.update(quarter="Q4 2099", q=4, fy=max(rep_y) + 1)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_first_excluded={"2097": "PLANTED"})
        # (AEP 2014-2017) the planted vintage also reads every live theme, plants the watch-list words and a gap at its latest year
        v.update(theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",
                                                     "EV", "CRYPTO",       # (AEP 2018-2021) EV and CRYPTO read too
                                                     "GENAI", "GLP1")},    # (AEP 2022-2026) GENAI and GLP1 read too
                 reserves_quote="PLANTED", transition_quote="PLANTED",
                 eps_excluded={max(v["eps_normalized"], key=int): "PLANTED"})
        last["eps_basis"] = "GAAP"            # (AEP 2014-2017) the planted print on the GAAP basis (its raw GAAP and EPS figures agree)
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.03, 0.03],
                                    "quote": "PLANTED", "measure": "operating"})       # (AEP 2010-2013) a later point, renamed measure
            f.setdefault("eps_guide_withdrawals", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                              "quote": "PLANTED"})       # (AEP 2010-2013) a later withdrawal
            f.setdefault("eps_guide_words", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                        "quote": "PLANTED"})             # (AEP 2010-2013) later guide words
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.05, 0.05],
                                    "quote": "PLANTED", "measure": "operating", "unused": "PLANTED",
                                    "gaap_quote": "PLANTED"})                            # (AEP 2014-2017) a later display-only guide
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        f.setdefault("splits", []).append({"effective": later, "published": later, "ratio": 9.0, "note": "PLANTED",
                                           "source": last["source"]})
    if TICKER == "XEL":    # (retro/README.md, "XEL") the planted print without the copied restatement and with absurd full-year actuals
                           # for the year after the latest vintage (or Q4 print) before CUTOFF; every real restatement first public on or
                           # after CUTOFF made absurd (a 10-Q/A, a fact from after CUTOFF), and a later absurd restatement of the planted
                           # print; a later vintage whose every text and figure the models quote is planted, with a planted window start; a
                           # later EPS guide for every year guided before CUTOFF, the cutoff's year and the next, and a later basis statement
                           # making every real guide display only; the generic plant's guide is one the builder refuses, so it is dropped;
                           # the planted listing names a symbol; a later split
        def _absurd_restated(p_, pub_, src_):
            p_["restated"] = {"published": pub_, "source": src_, "raw": dict(PLANT["raw"]), "rows": {"PLANTED": "PLANTED"},
                              **{k: PLANT[k] for k in ("sales_b", "sales_pct", "opm", "opm_bp", "nm", "nm_bp", "eps_q",
                                                               "eps_q_prior", "eps_pct", "diluted_shares_m")},
                              "sales_note": "PLANTED", "eps_note": "PLANTED"}
        last.pop("restated", None)
        for p_ in f["prints"]:
            if p_ is not last and p_.get("restated", {}).get("published", "") >= cutoff:
                _absurd_restated(p_, p_["restated"]["published"], p_["restated"]["source"])
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p_["fy_actual"]["fy"] for p_ in f["prints"]
                                                           if p_.get("fy_actual") and p_["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "sales_growth": -60.0, "normalization_note": "PLANTED"}
        last.update(quarter="Q4 2099", q=4, fy=max(rep_y) + 1)
        _absurd_restated(last, (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(), last["source"])
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 one_off_tests={"2099": "PLANTED"},
                 cloud_reading="PLANTED",         # (XEL 2010-2013) the later vintage's own reading of its 10-K's cloud words
                 theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")})   # (XEL 2014-2017)
        v["theme_reads"].update(EV="PLANTED", CRYPTO="PLANTED")                                                          # (XEL 2018-2021)
        v["theme_reads"].update(GENAI="PLANTED", GLP1="PLANTED")                                                         # (XEL 2022-2026)
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]
        for g in f["eps_guides"]:
            if g["published"] < cutoff and "display_only_from" not in g:
                g["display_only_from"] = {"published": later, "source": last["source"], "why": "PLANTED"}
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        f.setdefault("splits", []).append({"effective": later, "published": later, "ratio": 9.0, "note": "PLANTED",
                                           "source": last["source"]})
    if TICKER == "WEC":    # (retro/README.md, "WEC") the planted print's own MWh table, absurd and public at once; absurd full-year actuals
                           # on it for the year after the latest vintage (or Q4 print) before CUTOFF; every real print's MWh table first
                           # public on or after CUTOFF made absurd (its 10-Q or 10-K, a fact from after CUTOFF); a later vintage whose every
                           # text and figure the models quote is planted, with a planted window start; a later EPS guide for every year
                           # guided before CUTOFF, the cutoff's year and the next; the generic plant's guide is one the builder refuses, so
                           # it is dropped; the planted listing names a symbol; a later split
        def _absurd_mwh(m_, pub_):
            m_.update(published=pub_, mwh_k=1.0, mwh_prior_k=100.0, mwh_pct=-99.0, note="PLANTED", rows=["PLANTED"])
        last["mwh"] = dict(last["mwh"], source=last["source"])
        _absurd_mwh(last["mwh"], later)
        for p_ in f["prints"]:
            if p_ is not last and p_["mwh"]["published"] >= cutoff:
                _absurd_mwh(p_["mwh"], p_["mwh"]["published"])
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p_["fy_actual"]["fy"] for p_ in f["prints"]
                                                           if p_.get("fy_actual") and p_["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "sales_growth": -60.0, "normalization_note": "PLANTED"}
        last.update(quarter="Q4 2099", q=4, fy=max(rep_y) + 1)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 one_off_tests={"2099": "PLANTED"}, cloud_words="PLANTED",
                 eps_published={y: "2099-01-01" for y in v["eps_normalized"]},
                 shares_published={y: "2099-01-01" for y in v["diluted_shares_m"]})     # (WEC 2010-2013) the later vintage's basis dates
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED",
                               "declared": True})                               # (WEC 2010-2013) a later declared rate
        # (WEC 2014-2017) the later vintage's own theme readings and key-trigger text, a restatement of every history year on the planted
        # full-year actuals, a later name, a later pending deal (and its close), and a later end of every guided year's guide basis
        v.update(theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}, key_tail="PLANTED")
        v["theme_reads"].update(EV="PLANTED", CRYPTO="PLANTED")         # (WEC 2018-2021) the later vintage's EV and CRYPTO readings
        v["theme_reads"].update(GENAI="PLANTED", GLP1="PLANTED", OFFSHORE="PLANTED")   # (WEC 2022-2026) and its GENAI, GLP1, OFFSHORE
        v.update(statement_years=["2099"], carried_from={"2099": "PLANTED"})          #   readings and its statement years
        last["fy_actual"]["restates"] = {y: {"eps_normalized": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
        f["company_names"].append({"published": later, "name": "PLANTED", "source": last["source"], "note": "PLANTED"})
        f.setdefault("pending_deals", []).append({"published": later, "source": "PLANTED", "note": "PLANTED"})
        for d_ in f.get("pending_deals", []):
            f.setdefault("deal_closings", []).append({"published": later, "source": last["source"], "deal": d_["source"], "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4])}):
            f.setdefault("guide_basis_ends", []).append({"fy": y, "published": later, "source": last["source"], "note": "PLANTED"})
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED", "basis": "PLANTED"})    # (WEC 2022-2026) a planted basis too
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        f.setdefault("splits", []).append({"effective": later, "published": later, "ratio": 9.0, "note": "PLANTED",
                                           "source": last["source"]})
    if TICKER == "PEG":    # (retro/README.md, "PEG") absurd full-year actuals on the planted print for the year after the latest vintage (or
                           # Q4 print) before CUTOFF; a later vintage whose every text and figure the models quote is planted (its years'
                           # publication dates the vintage's, so the split restatement reads them); a later operating EPS guide for every
                           # year guided before CUTOFF, the cutoff's year and the next, and a later guide on a recurring basis for each; the
                           # generic plant's guide is one the builder refuses, so it is dropped; the planted listing names a symbol; a later
                           # split (a record after AS_OF is not read; one on or before it must match Yahoo's factor)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p_["fy_actual"]["fy"] for p_ in f["prints"]
                                                           if p_.get("fy_actual") and p_["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "sales_growth": -60.0, "rows": ["PLANTED"], "normalization_note": "PLANTED"}
        last.update(quarter="Q4 2099", q=4, fy=max(rep_y) + 1)
        yrs = list(v["eps_normalized"])
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_published={y: later for y in yrs}, eps_gaap_published={y: later for y in list(v["eps_gaap"]) + ["2099"]},
                 shares_published={y: later for y in list(v["diluted_shares_m"]) + ["2099"]}, eps_2002_note="PLANTED")
        if "theme_reads" in v:   # (PEG 2010-2013) each live theme's reading on the planted vintage's own words
            v["theme_reads"] = {k: "PLANTED" for k in v["theme_reads"]}
        # (PEG 2022-2026) a planted excluded year on the later vintage, and the planted print's year excluded with a planted reason
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2097": "PLANTED"}
        last["fy_actual"]["excluded"] = "PLANTED"
        for x in ("eps_basis_note", "one_off_test"):
            if x in v:
                v[x] = "PLANTED"
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.03, 0.04],
                                    "quote": "PLANTED", "basis_recurring": "PLANTED"})
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        f.setdefault("splits", []).append({"effective": later, "published": later, "ratio": 9.0, "note": "PLANTED",
                                           "source": last["source"]})
    if TICKER == "EXC":    # (retro/README.md, "EXC") absurd full-year actuals on the planted print for the year after the latest vintage
                           # (or Q4 print) before CUTOFF; a later vintage whose every text and figure the models quote is planted, with a
                           # planted window start and first excluded year; a later GAAP EPS range (with a planted adjusted companion) and a
                           # later adjusted-only range for every year guided before CUTOFF, the cutoff's year and the next; the generic
                           # plant's guide is one the builder refuses, so it is dropped; the planted listing names a symbol; a later split
                           # on a planted date
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p_["fy_actual"]["fy"] for p_ in f["prints"]
                                                           if p_.get("fy_actual") and p_["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "sales_growth": -60.0, "normalization_note": "PLANTED", "rows": ["PLANTED"]}
        last.update(quarter="Q4 2099", q=4, fy=max(rep_y) + 1)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_first_excluded={"2097": "PLANTED"})
        # (EXC 2010-2013) the later encodings: the vintage's reading of the live themes' words (read once CLOUD is live) and its
        # carried years' sources
        v.update(theme_note="PLANTED", carried_from={"2097": "PLANTED"})
        # (EXC 2014-2017) the later vintage also reads every live theme, plants the watch list's own words and a year excluded in place
        # (its latest), and the planted print carries a share count from a later filing and a full year excluded as distorted
        v.update(theme_reads={k: "in scope: PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")},
                 reserves_quote="PLANTED", transition_quote="PLANTED", eps_excluded={max(v["eps_normalized"], key=int): "PLANTED"})
        last["fy_actual"]["excluded"] = "PLANTED"
        last.update(shares_note="PLANTED", shares_later={"published": (dt.date.fromisoformat(last["published"]) + dt.timedelta(days=1)).isoformat(),
                                                         "source": last["source"], "dil_sh_m": 1.0, "note": "PLANTED", "row": "PLANTED"})
        # (EXC 2018-2021) the later vintage also reads EV and CRYPTO; a later pending deal's note; the planted print's ComEd deliveries
        # not reported (both quarters None, the deliveries signal n/r)
        v["theme_reads"].update(EV="in scope: PLANTED", CRYPTO="in scope: PLANTED")
        f.setdefault("pending_deals", []).append({"published": later, "source": last["source"], "kind": "separation", "note": "PLANTED"})
        last["raw"].update(comed_gwh=None, comed_prior_gwh=None)
        last["dlv_pct"] = None
        # (EXC 2022-2026) the later vintage also reads GENAI and GLP1; the planted print's nuclear supply n/r and its EPS on the adjusted
        # basis; a later distribution with planted business and kind texts; a later dated guide-basis text; a later adjusted_oneoff range
        v["theme_reads"].update(GENAI="in scope: PLANTED", GLP1="in scope: PLANTED")
        last["raw"].update(nuc_gwh=None, nuc_prior_gwh=None)
        last.update(nuc_pct=None, eps_basis="adjusted")
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "source": last["source"], "kind": "spin-off",
                                                  "completed_source": last["source"], "note": "PLANTED", "completed_note": "PLANTED",
                                                  "business_line_after": "PLANTED", "kind_text_after": "PLANTED"})
        f.setdefault("eps_guide_basis_2226", []).append({"published": later, "source": last["source"], "text": "PLANTED"})
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "basis": "adjusted_oneoff",
                                    "eps_guide": [0.07, 0.08], "quote": "PLANTED", "gaap_quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "basis": "GAAP",
                                    "eps_guide": [0.01, 0.02], "quote": "PLANTED", "adjusted_shown": [0.03, 0.04],
                                    "adjusted_quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "basis": "adjusted",
                                    "eps_guide": [0.05, 0.06], "quote": "PLANTED"})
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        f.setdefault("splits", []).append({"effective": later, "published": later, "ratio": 9.0, "note": "PLANTED",
                                           "source": last["source"]})
    if TICKER == "D":      # (retro/README.md, "D") absurd full-year actuals on the planted print, for the year after the latest vintage
                           # before CUTOFF, restating every year of that vintage; a later vintage whose every text and figure the models
                           # quote is planted; a later EPS guide with the builder's own fields for every year guided before CUTOFF, the
                           # cutoff's year and the next; a later basis statement for each of those years; the generic plant's guide carries
                           # fields the builder refuses, so they are dropped; the planted listing names a symbol, as the encoded one does
        fy0 = int(max(k for k in v["eps_normalized"] if k != "2099")) + 1
        last["fy_actual"] = {"fy": fy0, "fy_label": "FY99", "eps_normalized": 0.01, "eps_basis": "PLANTED", "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "margin": -50.0, "margin_note": "PLANTED",
                             "sales_growth": -60.0, "gen_pct": -60.0, "infra_pct": -60.0, "gen_m": 1.0, "infra_m": 1.0,
                             "carried_note": "PLANTED",
                             "restates": {"eps": {y: 0.01 for y in v["eps_normalized"] if y != "2099"},
                                          "revenue_usd_b": {y: 0.01 for y in v["revenue_usd_b"]}}}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_margin=-50.0, dividend_annual=9.99, check_pretax_margin=-50.0,
                 tax_rate=0.99, prev_fy_gen_pct=-60.0, prev_fy_infra_pct=-60.0, prev_fy_gen_m=1.0, prev_fy_infra_m=1.0,
                 prev_fy_sales_growth=-60.0, cash_b=99.0, fcf_b=99.0, margin_signal_name="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_published={**v.get("eps_published", {}), "2099": later}, shares_published={**v.get("shares_published", {}), "2099": later})
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                for k in ("eps_guide", "rev_guide", "rev_guide_label", "volume_guide"):
                    g.pop(k, None)
        yrs = sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        for y in yrs:
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_lo": 0.03, "eps_hi": 0.04,
                                "display": "PLANTED", "basis": "PLANTED", "words": "PLANTED"})
            f.setdefault("basis_statements", []).append({"fy": y, "published": later, "source": last["source"], "quote": "PLANTED",
                                                         "note": "PLANTED", "what": "PLANTED"})
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        # (D 2010-2013) the later encodings: the vintage's CLOUD reading, the full year's one-off test note, a later 10-K's revenue for the
        # planted print ('rev_later') and a later 8-K revision of its reported earnings ('revisions')
        v.update(theme_note="PLANTED")
        last["fy_actual"]["test_note"] = "PLANTED"
        last["rev_later"] = {"published": later, "source": last["source"], "rev_m": 4.0, "rev_prior_m": 10.0, "sales_b": 0.004,
                             "sales_pct": -60.0, "margin": -50.0, "margin_prior": 50.0, "margin_bp": -10000.0, "note": "PLANTED"}
        last["revisions"] = [{"published": later, "source": last["source"], "eps_gaap": 0.01, "gaap_m": -2.0, "fy_eps_gaap": 0.01,
                              "fy_gaap_m": -2.0, "note": "PLANTED"}]
        # (D 2014-2017) the vintage's reading of every live theme and the ENERGY_TRANSITION watch-list quotes, the 2017 segment names and
        # rename sentence on the planted print, and a later change of the company's name
        v.update(theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")},
                 reserves_quote="PLANTED", transition_quote="PLANTED")
        last.update(gen_label="PLANTED", segment_note="PLANTED", infra_label="Power Delivery and Gas Infrastructure PLANTED")
        f.setdefault("company_names", []).append({"published": later, "name": "PLANTED", "source": last["source"], "note": "PLANTED"})
        # (D 2018-2021) the vintage's EV and CRYPTO readings, its segment names and an excluded year; the planted print's successor
        # segments ('gen_parts' summing to its Generation earnings), its signal note and EPS scope; the full year excluded as distorted
        v["theme_reads"].update({"EV": "PLANTED", "CRYPTO": "PLANTED"})
        v.update(gen_label="PLANTED", infra_label="PLANTED", eps_excluded={**v.get("eps_excluded", {}), str(fy0 - 1): "PLANTED"})
        last["raw"]["gen_parts"] = [["PLANTED A", 3, 6], ["PLANTED B", 1, 4]]
        last.update(signal_note="PLANTED", eps_scope="PLANTED")
        last["fy_actual"]["excluded"] = "PLANTED"
        # (D 2022-2026) the vintage's GENAI and GLP1 readings and its carried-from map; the planted print's segment in neither signal
        # ('out_parts'); a later pending-deal note (text only)
        v["theme_reads"].update({"GENAI": "PLANTED", "GLP1": "PLANTED"})
        v.update(carried_from={y: "PLANTED" for y in v["eps_normalized"]})
        last["raw"]["out_parts"] = [["PLANTED", 1, 9]]
        f.setdefault("pending_deals", []).append({"published": later, "source": last["source"], "note": "PLANTED"})
    if TICKER == "DTE":    # (retro/README.md, "DTE") absurd full-year actuals on the planted print, for the year after the latest vintage
                           # before CUTOFF, restating every year of that vintage; a later vintage whose every text and figure the models
                           # quote is planted; a later EPS guide with the builder's own fields for every year guided before CUTOFF, the
                           # cutoff's year and the next; a later basis statement for each of those years; the generic plant's guide carries
                           # fields the builder refuses, so they are dropped; the planted listing names a symbol, as the encoded one does
        fy0 = int(max(k for k in v["eps_normalized"] if k != "2099")) + 1
        last["fy_actual"] = {"fy": fy0, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "margin": -50.0, "margin_note": "PLANTED",
                             "sales_growth": -60.0, "elec_pct": -60.0, "gwh_pct": -60.0, "elec_m": 1.0, "gwh": 1.0,
                             "carried_note": "PLANTED", "quote": "PLANTED", "restates_note": "PLANTED",
                             "restates": {"eps": {y: 0.01 for y in v["eps_normalized"] if y != "2099"},
                                          "revenue_usd_b": {y: 0.01 for y in v["revenue_usd_b"]}}}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_margin=-50.0, dividend_annual=9.99, check_pretax_margin=-50.0,
                 tax_rate=0.99, prev_fy_elec_pct=-60.0, prev_fy_gwh_pct=-60.0, prev_fy_elec_m=1.0, prev_fy_gwh=1.0,
                 prev_fy_sales_growth=-60.0, cash_b=99.0, fcf_b=99.0, margin_signal_name="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        v.update(theme_note="PLANTED", utility_name="PLANTED")     # (DTE 2010-2013) the vintage's CLOUD reading and the utility's name
        # (DTE 2014-2017) the vintage's reading of every theme, the print's electric sales source and the basis statement's 'what'
        v["theme_reads"] = {k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}
        last.update(gwh_source=last["source"], gwh_note="PLANTED", fy_note="PLANTED", fy_test="PLANTED")
        # (DTE 2018-2021) the vintage's EV and CRYPTO readings, the print's statement-figures source and note, and a later distribution
        v["theme_reads"].update({"EV": "PLANTED", "CRYPTO": "PLANTED"})
        last.update(figures_source=last["source"], figures_note="PLANTED")
        # (DTE 2022-2026) the vintage's GENAI and GLP1 readings and cash note, and a later pending deal
        v["theme_reads"].update({"GENAI": "PLANTED", "GLP1": "PLANTED"})
        v["cash_note"] = "PLANTED"
        f.setdefault("pending_deals", []).append({"published": later, "source": last["source"], "kind": "PLANTED", "closed": None,
                                                  "note": "PLANTED"})
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "source": last["source"], "kind": "spin-off",
                                                  "note": "PLANTED", "completed_source": last["source"], "completed_note": "PLANTED"})
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                for k in ("eps_guide", "rev_guide", "rev_guide_label", "volume_guide"):
                    g.pop(k, None)
        yrs = sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        for y in yrs:
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_lo": 0.03, "eps_hi": 0.04,
                                "display": "PLANTED", "basis": "PLANTED", "words": "PLANTED"})
            f.setdefault("basis_statements", []).append({"fy": y, "published": later, "source": last["source"], "note": "PLANTED",
                                                         "what": "PLANTED"})      # (DTE 2014-2017) the basis statement's 'what'
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
    if TICKER == "DUK":    # (retro/README.md, "DUK") absurd full-year actuals on the planted print, for the year after the latest
                           # vintage before CUTOFF, restating every year of that vintage; a later 8-K revision of the planted print; a later
                           # vintage whose every text and figure the models quote is planted; a later employee incentive target with the
                           # builder's own fields for every year guided before CUTOFF, the cutoff's year and the next, and a later basis
                           # statement for each; a later dividend (generic), a later listing with a planted symbol, a later distribution and
                           # a later successor-issuer note; the generic plant's guide fields the builder refuses are dropped
        fy0 = int(max(k for k in v["eps_normalized"] if k != "2099")) + 1
        last["fy_actual"] = {"fy": fy0, "fy_label": "FY99", "eps_normalized": 0.01, "eps_basis": "PLANTED", "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "margin": -50.0, "margin_note": "PLANTED",
                             "sales_growth": -60.0, "usfeg_pct": -60.0, "usfeg_m": 1.0, "gwh_pct": -60.0, "carried_note": "PLANTED",
                             "restates": {"eps": {y: 0.01 for y in v["eps_normalized"] if y != "2099"}},
                             "raw": {"PLANTED": "PLANTED"}}
        last["revisions"] = [{"published": later, "source": last["source"], "eps_q": 0.01, "eps_pct": -99.9, "fy_eps": 0.01, "pt_m": -2.0,
                              "margin": -50.0, "margin_bp": -10000.0, "note": "PLANTED"}]
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_margin_note="PLANTED",
                 check_pretax_note="PLANTED", tax_note="PLANTED", dividend_note="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", prev_fy_margin=-50.0, dividend_annual=9.99, check_pretax_margin=-50.0,
                 tax_rate=0.99, prev_fy_usfeg_pct=-60.0, prev_fy_gwh_pct=-60.0, prev_fy_usfeg_m=1.0, prev_fy_sales_growth=-60.0,
                 cash_b=99.0, fcf_b=99.0, fcf_label="PLANTED", margin_signal_name="PLANTED", fy_label="FY99",
                 eps_excluded={"2098": "PLANTED"}, revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                for k in ("eps_guide", "rev_guide", "rev_guide_label", "volume_guide"):
                    g.pop(k, None)
        yrs = sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        for y in yrs:
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_lo": 0.03, "eps_hi": 0.04,
                                "display": "PLANTED", "basis": "PLANTED", "words": "PLANTED"})
            f["basis_statements"].append({"fy": y, "published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        for x in f.get("listings", []):
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
        f["distributions"].append({"effective": later, "yahoo_factor": 9.9, "published": later, "source": last["source"],
                                   "kind": "PLANTED", "note": "PLANTED"})
        f["successor_issuers"].append({"published": later, "source": last["source"], "effective": later, "note": "PLANTED"})
        # (DUK 2010-2013) a later 1-for-3 split record with the builder's own fields; the vintage's carried-year dates, its listing words and
        # its CLOUD reading planted; a later dividend restated by the split rule would show
        f["splits"].append({"effective": later, "ratio": 1 / 3, "per_share_multiplier": 3, "published": later, "source": last["source"],
                            "approved": later, "approved_source": last["source"], "note": "PLANTED"})
        v.update(theme_note="PLANTED", listing_quote="PLANTED", carried_from={y: "PLANTED" for y in v["eps_normalized"]},
                 eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]})
        # (DUK 2014-2017) the planted print names a planted franchise segment (the duk2 wording engine); the vintage's own readings of
        # every live theme and its segment label planted; a later guide for each year above on a measure that removes only special items
        # ('measure_note', usable whatever the basis statements say)
        last["seg_label"] = "PLANTED"
        v.update(theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}, seg_label="PLANTED")
        for y in yrs:
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_lo": 0.05, "eps_hi": 0.06,
                                "display": "PLANTED", "basis": "PLANTED", "words": "PLANTED", "measure_note": "PLANTED"})
        # (DUK 2018-2021) the planted print carries the adjusted-EPS fields and a negative-EBIT note; the vintage's EV and CRYPTO readings
        # planted; a later guide for each year above names a planted EPS kind
        last.update(usfeg_note="PLANTED", eps_gaap_note="PLANTED")
        v["theme_reads"].update(EV="PLANTED", CRYPTO="PLANTED")
        # (DUK 2022-2026) the vintage's GENAI and GLP1 readings planted; the planted print's full year restates the year before it (the
        # Q4 2022 encoding) with a planted figure as well as every year of the vintage
        v["theme_reads"].update(GENAI="PLANTED", GLP1="PLANTED")
        last["fy_actual"]["restates"]["eps"][str(fy0 - 1)] = 0.01
        for y in yrs:
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_lo": 0.07, "eps_hi": 0.08,
                                "display": "PLANTED", "basis": "PLANTED", "words": "PLANTED", "measure_note": "PLANTED",
                                "eps_kind": "PLANTED"})
    if TICKER == "NEM":    # a later vintage whose every text and figure the models quote is planted, excluding a year, and a later
                           # display-only outlook for every year (NEM 2008-2009); the generic plant's guide carries fields the builder
                           # refuses, so it is made display-only
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_margin=-50.0, prev_fy_margin_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_oz_k=1.0, prev_fy_oz_pct=-60.0, prev_fy_cas=9999.0,
                 prev_fy_cas_pct=99.0, franchise_source="PLANTED", dividend_annual=9.99, dividend_note="PLANTED", cash_b=99.0,
                 fcf_b=99.0, fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 margin_signal_name="PLANTED", pe_window_start="2099-01-01", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"},
                 climate_words="PLANTED",   # the ENERGY_TRANSITION reading's 10-K words (NEM 2014-2017)
                 crypto_words="PLANTED", kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL",   # the CRYPTO reading's 10-K words and the kind (NEM 2018-2021)
                 ai_words="PLANTED")                                                                     # the GENAI reading's 10-K words (NEM 2022-2026)
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                for k in ("eps_guide", "rev_guide", "rev_guide_label", "volume_guide"):
                    g.pop(k, None)
        for x in f.get("listings", []):    # the planted later listing names a symbol, as the encoded one does
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
    if TICKER == "FCX":    # absurd full-year actuals on the planted print and on a later Q4 print whose year is excluded; a later vintage whose
                           # every text and figure the models quote is planted, excluding a year; a later display-only outlook for every guided
                           # year and the cutoff's year and the next (the generic plant's guide carries fields the builder refuses); a later
                           # suspension of the dividend; a later split and distribution (FCX 2008-2009); a later deal (FCX 2010-2013)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0["eps_excluded"]]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fya = {"fy_label": "FY99", "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0, "margin_note": "PLANTED", "tax_rate": 0.99,
               "tax_note": "PLANTED", "sales_growth": -60.0, "cu_mlb": 1.0, "cu_pct": -60.0, "cost": 999.0, "cost_chg": 999.0,
               "cost_basis": "PLANTED", "cash_b": 99.0, "fcf_b": 99.0, "fcf_note": "PLANTED", "note": "PLANTED"}
        for k, extra in enumerate(({"eps": 0.01}, {"eps": -9.99, "eps_excluded": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {max(rep_y) + 1 + k}", fy=max(rep_y) + 1 + k, q=4, fy_actual={"fy": max(rep_y) + 1 + k, **fya, **extra})
            f["prints"].append(q4)
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_margin=-50.0, prev_fy_margin_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_cu_mlb=1.0, prev_fy_cu_pct=-60.0, prev_fy_cost=999.0,
                 prev_fy_cost_chg=999.0, franchise_source="PLANTED", cash_b=99.0, fcf_b=99.0, fcf_note="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED", pe_window_start="2099-01-01", why="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v["eps_excluded"], "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"}, note_sources=[last["source"]],
                 kind="DURABLE" if v["kind"] == "CYCLICAL" else "CYCLICAL", cloud_words="PLANTED")    # cloud_words: FCX 2010-2013
        if "theme_reads" in v:     # the live themes' readings and the transition quotes, and a later change of name (FCX 2014-2017)
            v.update(theme_reads={k: "PLANTED" for k in v["theme_reads"]}, reserves_quote="PLANTED", transition_quote="PLANTED")
        f["company_names"] = [n for n in f["company_names"] if n["published"] < cutoff] + [
            {"published": later, "effective": later, "company": "PLANTED", "source": last["source"], "quote": "PLANTED"}]
        f["deals"] = [d for d in f.get("deals", []) if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "status": "PLANTED", "label": "PLANTED", "text": "PLANTED"}]   # (FCX 2010-2013)
        before = [p for p in f["prints"] if p["published"] < cutoff]
        f["prints"].append({**copy.deepcopy(last), "corrects": before[-1]["source"]})     # a later revision of the latest print (FCX 2018-2021)
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "quarterly": q, "note": "PLANTED", "capital": "PLANTED"} for q in (9.99, 0.0)]
        for k in ("splits", "distributions"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "yahoo_factor": 10, "source": last["source"], "note": "PLANTED"})
    if TICKER == "COP":    # absurd full-year actuals on the planted print and on two later Q4 prints, one of them restating the year before and
                           # one with a loss; a later vintage whose every text and figure the models quote is planted, excluding a year; a
                           # later display-only outlook for every guided year and the cutoff's year and the next (the generic plant's guide
                           # carries fields the builder refuses); later dividend records, split, distribution and change of name (COP 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0["eps_excluded"]]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fya = {"fy_label": "FY99", "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0, "margin_note": "PLANTED", "tax_rate": 0.99,
               "tax_note": "PLANTED", "sales_growth": -60.0, "prod": 1.0, "prod_pct": -60.0, "pps": 1.0, "pps_pct": -60.0, "cash_b": 99.0,
               "fcf_b": 99.0, "fcf_note": "PLANTED", "note": "PLANTED", "eps_basis": "PLANTED"}
        for k, extra in enumerate(({"eps": 0.01, "restates": {str(max(rep_y)): 0.02}}, {"eps": -9.99, "eps_excluded": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {max(rep_y) + 1 + k}", fy=max(rep_y) + 1 + k, q=4, fy_actual={"fy": max(rep_y) + 1 + k, **fya, **extra})
            f["prints"].append(q4)
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_margin=-50.0, prev_fy_margin_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_prod=1.0, prev_fy_prod_pct=-60.0, prev_fy_pps=1.0,
                 prev_fy_pps_pct=-60.0, franchise_source="PLANTED", cash_b=99.0, fcf_b=99.0, fcf_note="PLANTED", last_eps_basis="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED", pe_window_start="2099-01-01", why="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v["eps_excluded"], "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"}, note_sources=[last["source"]],
                 kind="DURABLE" if v["kind"] == "CYCLICAL" else "CYCLICAL")
        f["company_names"] = [n for n in f["company_names"] if n["published"] < cutoff] + [
            {"published": later, "effective": later, "company": "PLANTED", "source": last["source"], "quote": "PLANTED"}]
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "quarterly": q, "note": "PLANTED", "capital": "PLANTED"} for q in (9.99, 0.0)]
        for k in ("splits", "distributions"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "yahoo_factor": 10, "source": last["source"], "note": "PLANTED"})
    if TICKER == "DVN":    # absurd full-year actuals on the planted print and on a later Q4 print whose year is excluded; a later vintage whose
                           # every text and figure the models quote is planted, excluding a year; a later display-only forecast for every
                           # guided year and the cutoff's year and the next (the generic plant's guide carries fields the builder refuses); a
                           # later dividend rise and suspension; a later split, distribution, listing and change of name (DVN 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0["eps_excluded"]]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fya = {"fy_label": "FY99", "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0, "margin_note": "PLANTED", "tax_rate": 0.99,
               "tax_note": "PLANTED", "sales_growth": -60.0, "boe": 1.0, "boe_pct": -60.0, "loe": 999.0, "loe_pct": 999.0,
               "cash_b": 99.0, "fcf_b": 99.0, "fcf_note": "PLANTED", "note": "PLANTED"}
        for k, extra in enumerate(({"eps": 0.01}, {"eps": -9.99, "eps_excluded": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {max(rep_y) + 1 + k}", fy=max(rep_y) + 1 + k, q=4, fy_actual={"fy": max(rep_y) + 1 + k, **fya, **extra})
            f["prints"].append(q4)
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_margin=-50.0, prev_fy_margin_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_boe=1.0, prev_fy_boe_pct=-60.0, prev_fy_loe=999.0,
                 prev_fy_loe_pct=999.0, franchise_source="PLANTED", cash_b=99.0, fcf_b=99.0, fcf_note="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED", pe_window_start="2099-01-01", why="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v["eps_excluded"], "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"}, note_sources=[last["source"]],
                 cloud_words="PLANTED",                          # (DVN 2010-2013) CLOUD's reading
                 theme_words={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "EV", "CRYPTO", "GENAI", "GLP1")}, transition_quote="PLANTED",   # (DVN 2014-2017, 2018-2021, 2022-2026) the later themes' readings
                 gap_text="PLANTED",                             # (DVN 2018-2021) why the years of the gap are excluded
                 kind="CYCLICAL" if v["kind"] == "DURABLE" else "DURABLE")
        f["company_names"] = [n for n in f["company_names"] if n["published"] < cutoff] + [
            {"published": later, "effective": later, "company": "PLANTED", "source": last["source"], "quote": "PLANTED"}]
        f["listings"] = [x for x in f["listings"] if x["published"] < cutoff] + [
            {"published": later, "effective": later, "exchange": "PLANTED", "symbol": "PLANTED", "source": last["source"], "note": "PLANTED"}]
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "quarterly": q, "note": "PLANTED", "capital": "PLANTED"} for q in (9.99, 0.0)]
        for k in ("splits", "distributions"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "yahoo_factor": 10, "source": last["source"], "note": "PLANTED"})
        f["deals"] = [x for x in f.get("deals", []) if x["published"] < cutoff] + [
            {"published": later, "source": last["source"], "status": "PLANTED", "text": "PLANTED"}]      # (DVN 2010-2013) a later deal
        # (COP 2010-2013) the later distribution with every text a model quotes, a later separation or disposal text, a later quarterly print
        # restating the history's last year, a later Q4 print restating revenue and the business line, and what a later vintage says of cloud
        f["distributions"][-1].update(kind="PLANTED", of="PLANTED", business_line="PLANTED", why="PLANTED", eps_note="PLANTED")
        f["deals"] = [x for x in f.get("deals", []) if x["published"] < cutoff] + [
            {"published": later, "source": last["source"], "label": "PLANTED", "text": "PLANTED"}]
        new = {"groups": [["PLANTED", 0.01, None]], "groups_basis": "PLANTED", "business_line": "PLANTED"}
        rst = copy.deepcopy(last)
        rst.update(quarter=f"Q2 {max(rep_y) + 1}", fy=max(rep_y) + 1, q=2, fy_restated={"fy": max(rep_y), **fya, "eps": 0.01, **new})
        rst.pop("fy_actual", None)
        f["prints"].append(rst)
        next(p for p in f["prints"] if (p.get("fy_actual") or {}).get("restates") and p["published"] == later)["fy_actual"].update(
            restates_revenue={str(max(rep_y)): 0.02}, **new)
        v["cloud_words"] = "PLANTED"
        # (COP 2014-2017) the theme readings and the watch list's words; EV and CRYPTO (COP 2018-2021); GENAI and GLP1 (COP 2022-2026)
        v.update(theme_reads={k: "in scope PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                                              "GLP1")},
                 reserves_words="PLANTED", transition_quote="PLANTED")
    if TICKER == "WM":     # a later vintage whose every text and figure the models quote is planted, excluding a year; a later EPS guide and a
                           # later margin guide for every year guided before CUTOFF and for the cutoff's year and the next; a later Q4 print
                           # with absurd full-year actuals for the year after the latest vintage before CUTOFF (WM 2008-2009)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"},
                 reserves_quote="PLANTED", ghg_quote="PLANTED", business_line_note="PLANTED",   # (WM 2014-2017) the theme words
                 reserves_sold_quote="PLANTED", cloud_words="PLANTED", ecommerce_words="PLANTED", ev_quote="PLANTED",
                 acquisition_note="PLANTED",                                                 # (WM 2018-2021) the later theme words
                 og_customers_quote="PLANTED", ai_words="PLANTED")                          # (WM 2022-2026) the later theme words
        yrs = sorted({g["fy"] for g in f["eps_guides"] + f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        for y in yrs:
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED", "eps_guide_note": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.03, 0.03],
                                    "quote": "PLANTED"})                  # (WM 2014-2017) a later point guide
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "op_margin_guide": 1.0,
                                "quote": "PLANTED", "note": "PLANTED"})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",   # (WM 2018-2021) a later
                                "rev_growth_guide": [-60.0, -50.0], "quote": "PLANTED", "note": "PLANTED"})  # revenue growth guide
            bv = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
            by = str(y - 1)
            if by in bv["revenue_usd_b"]:      # (WM 2022-2026) a later dollar revenue guide on the base the history holds
                bb = round(bv["revenue_usd_b"][by], 3)
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                    "note": "PLANTED", "rev_guide_usd_b": [round(bb * 0.4, 6), round(bb * 0.5, 6)], "rev_base_usd_b": bb,
                                    "rev_growth_guide": [round((round(bb * 0.4, 6) / bb - 1) * 100, 2),
                                                         round((round(bb * 0.5, 6) / bb - 1) * 100, 2)]})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y4 = max(int(k) for k in v0["eps_normalized"]) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y4}", fy=y4, q=4, fy_actual={
            "fy": y4, "fy_label": "PLANTED", "eps": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0,
            "margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
            "sales_growth": -60.0, "fcf_b": 99.0, "fcf_note": "PLANTED", "cash_return_text": "PLANTED", "rows": ["PLANTED"], "note": "PLANTED"})
        f["prints"].append(q4)
    if TICKER == "OKE":    # a later vintage whose every text and figure the models quote is planted, excluding a year, a later EPS guide for
                           # every year guided before CUTOFF and for the cutoff's year and the next, with absurd ranges (OKE 2008-2009), per share, in net
                           # income and in words, and per-year publication dates for the split helper (OKE 2010-2013)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"})
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
            # a later net income guide over the planted print's shares, and a later guide in words (OKE 2010-2013)
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "ni_guide_m": [1, 2],
                                    "shares_print": last["quarter"], "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": True,
                                    "quote": "PLANTED"})
        v.update(eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]})
        # (OKE 2014-2017) a later point net income guide with its note and a later pro forma guide for every such year, the vintage's
        # theme words, and a later distribution with an absurd factor
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "ni_guide_m": [1, 1],
                                    "ni_guide_note": "PLANTED", "shares_print": last["quarter"], "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "pro_forma_ni_m": [1, 2],
                                    "pro_forma_note": "PLANTED", "quote": "PLANTED"})
        v["theme_quotes"] = {k: "PLANTED" for k in ("ENERGY_TRANSITION_ghg", "ENERGY_TRANSITION_reserves", "CLOUD_words")}
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "source": last["source"], "kind": "PLANTED",
                                                  "note": "PLANTED"})
        # (OKE 2018-2021) a later per-share point guide with its note and a later net income range with a note for every such year, and
        # the vintage's climate-demand words, reserves holder and absent theme words
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.01],
                                    "eps_guide_note": "PLANTED", "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "ni_guide_m": [1, 3],
                                    "ni_guide_note": "PLANTED", "shares_print": last["quarter"], "quote": "PLANTED"})
        v["theme_quotes"]["ENERGY_TRANSITION_demand"] = "PLANTED"
        v.update(theme_holder="PLANTED", theme_absent=["PLANTED"])
        # (OKE 2022-2026) the vintage's climate risk factor heading, cloud vendor words and AI words (text only)
        v["theme_quotes"].update(ENERGY_TRANSITION_esg="PLANTED", CLOUD_vendor="PLANTED", GENAI_words="PLANTED")
    if TICKER == "WMB":    # a later vintage whose every text and figure the models quote is planted, on both bases, excluding a year; a later
                           # recurring EPS guide on each basis and a later display guide for every year guided before CUTOFF and for the
                           # cutoff's year and the next; a later Q4 print with absurd full-year actuals for the year after the latest vintage
                           # (WMB 2008-2009)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 kind_text="PLANTED", pe_window_start="2099-01-01", basis="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"})
        for y in sorted({g["fy"] for g in f["eps_guides"] + f["display_guides"] if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for b in ("B2", "B3", "PLANTED"):
                f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                        "basis": b, "quote": "PLANTED", "basis_quote": "PLANTED"})
            f["display_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                        "quote": "PLANTED", "basis_note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=max(int(y) for y in v0["eps_normalized"]) + 1, q=4, basis=v0["basis"],
                  published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat())
        q4["fy_actual"] = {"fy": q4["fy"], "fy_label": "FY99", "eps": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                           "margin": -50.0, "margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_note": "PLANTED", "tax_rate": 0.99,
                           "tax_note": "PLANTED", "sales_growth": -60.0, "rows": ["PLANTED"], "note": "PLANTED"}
        f["prints"].append(q4)
        f["recurring_eps"].append({"fy": 2099, "basis": "B2", "eps": 0.01, "eps_gaap": 0.01, "source": last["source"], "published": later,
                                   "row": "PLANTED"})
        # (WMB 2010-2013) a later adjusted EPS guide with its own row name on every basis and a point, a later display guide, a later
        # distribution with an absurd factor, a later Q4 print whose full year is excluded and another that restates the prior year on
        # a planted basis, a later recurring figure on each new basis, and the print's EPS measure
        for y in sorted({g["fy"] for g in f["eps_guides"] + f["display_guides"] if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for b in ("B3", "B3a", "B4", "PLANTED"):
                f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.01],
                                        "basis": b, "quote": "PLANTED", "basis_quote": "PLANTED", "label": "PLANTED"})
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "source": last["source"], "kind": "PLANTED",
                                                  "note": "PLANTED"})
        for b in ("B3a", "B4"):
            f["recurring_eps"].append({"fy": 2099, "basis": b, "eps": 0.01, "eps_gaap": 0.01, "source": last["source"],
                                       "published": later, "row": "PLANTED"})
        q4x = copy.deepcopy(q4)
        q4x.update(quarter="Q4 2097", basis="PLANTED", eps_measure="PLANTED",
                   published=(dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat())
        q4x["fy_actual"] = {**q4["fy_actual"], "eps": None, "excluded": "PLANTED",
                            "restates": {str(q4["fy"] - 1): {"eps": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                                                             "note": "PLANTED"}}}
        f["prints"].append(q4x)
        # (WMB 2014-2017) the vintage's own words and the theme words it is read on (greenhouse gas, reserves, cloud, e-commerce)
        v["why"] = "PLANTED"
        v["theme_quotes"] = {k: "PLANTED" for k in ("ENERGY_TRANSITION_ghg", "ENERGY_TRANSITION_reserves", "CLOUD_words",
                                                    "ECOMMERCE_words")}
        # (WMB 2018-2021) the vintage's reading of the EV and CRYPTO words, its statement-years and recast notes
        v["theme_quotes"]["absent_words"] = "PLANTED"
        v.update(statement_years="PLANTED", recast_note="PLANTED")
        # (WMB 2022-2026) the vintage's reading of the GENAI and GLP1 words, its AI, cloud and data center sentences
        v["theme_quotes"].update(genai_words="PLANTED", ai_words=["PLANTED"])
    if TICKER == "EIX":    # a later vintage whose every text and figure the models quote is planted, excluding a year; a later core EPS
                           # guide and a later GAAP display guide for every year guided before CUTOFF and for the cutoff's year and the next
                           # (EIX 2008-2009)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 kind_text="PLANTED", why="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"})
        for y in sorted({g["fy"] for g in f["eps_guides"] + f["display_guides"] if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
            f["display_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                        "quote": "PLANTED", "basis_note": "PLANTED"})
        # (EIX 2010-2013) the later vintage's reading of the cloud words; later guide words for the
        # cutoff's year and the next; a later text note
        v["theme_quotes"] = {"CLOUD_absent": "PLANTED"}
        for y in (int(cutoff[:4]), int(cutoff[:4]) + 1):
            f.setdefault("guide_words", []).append({"fy": y, "published": later, "source": last["source"], "quote": "PLANTED"})
        f.setdefault("notes", []).append({"published": later, "source": last["source"], "until_vintage": "EI0", "text": "PLANTED"})
        # (EIX 2014-2017) the later vintage's reading of ECOMMERCE, STREAMING and ENERGY_TRANSITION, and its key-trigger tail
        v["theme_quotes"].update(ECOMMERCE_STREAMING_absent="PLANTED", ENERGY_TRANSITION_ghg="PLANTED", ENERGY_TRANSITION_coal="PLANTED")
        v["key_tail"] = "PLANTED"
        # (EIX 2018-2021) the later vintage's ENERGY_TRANSITION, EV and CRYPTO readings and one-off test; the planted print's core
        # figures; a later range with no field for every year guided before CUTOFF and for the cutoff's year and the next
        v["theme_quotes"].update(ENERGY_TRANSITION_text="PLANTED", EV_words="PLANTED", CRYPTO_absent="PLANTED")
        v["one_off_test"] = "PLANTED"
        f["prints"][-1]["raw"].update(core_sce_m=-99, core_sce_prior_m=99, core_eps_q=0.01, core_eps_q_prior=9.99)
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.03, 0.04],
                                    "quote": "PLANTED", "no_field": "PLANTED"})
        # (EIX 2022-2026) the later vintage's GENAI and GLP1 readings and a later excluded year with its reason
        v["theme_quotes"].update(GENAI_text="PLANTED", GLP1_absent="PLANTED")
        v["eps_excluded"] = {**{k: "PLANTED" for k in v["eps_excluded"]}, "2096": "PLANTED"}
    if TICKER == "PCG":    # a later vintage whose every text and figure the models quote is planted, excluding a year; a later EPS guide
                           # from operations and a later GAAP display guide for every year guided before CUTOFF and for the cutoff's year
                           # and the next (PCG 2008-2009)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 kind_text="PLANTED", why="PLANTED", pe_window_start="2099-01-01",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]},
                 eps_basis={**{k: "PLANTED" for k in v["eps_basis"]}, "2099": "PLANTED"},
                 eps_rows={**v["eps_rows"], "2099": "PLANTED"},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"})
        for y in sorted({g["fy"] for g in f["eps_guides"] + f["display_guides"] if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
            f["display_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                        "quote": "PLANTED", "basis_note": "PLANTED"})
        # (PCG 2010-2013) the later vintage's cloud reading; a later Q4 print with absurd full-year actuals for the year after the latest
        # vintage before CUTOFF; a later print whose Utility figure is not reported (n/r)
        v["theme_quotes"] = {"CLOUD_absent": "PLANTED"}
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        fy4 = max(int(y) for y in v0["eps_normalized"]) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {fy4}", fy=fy4, q=4, published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                  figures_source="PLANTED", figures_sources=[last["source"]])
        q4["fy_actual"] = {"fy": fy4, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "eps_row": "PLANTED", "eps_basis": "EFO",
                           "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "prev_fy_op_margin": -50.0,
                           "prev_fy_op_margin_note": "PLANTED", "check_pretax_margin": -50.0, "check_pretax_note": "PLANTED",
                           "prev_fy_sales_growth": -60.0, "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED", "tax_rate": 0.99,
                           "tax_note": "PLANTED", "rows": ["PLANTED"]}
        f["prints"].append(q4)
        nr = copy.deepcopy(last)
        nr.update(quarter="Q2 2099", fy=2099, q=2, published=(dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                  util_pct=None, util_note="PLANTED")
        nr.pop("fy_actual", None)
        nr.pop("figures_source", None)
        nr.pop("figures_sources", None)
        nr["raw"] = dict(nr["raw"], util_m=None, util_prior_m=None)
        f["prints"].append(nr)
        # (PCG 2014-2017) the later vintage's theme readings, its first risk factor and listing sentence; later no-guidance words for
        # every year guided before CUTOFF and for the cutoff's year and the next; a later print whose statement prints no dividend row
        v["theme_reads"] = {k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}
        v["listing_quote"] = "PLANTED"
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f.setdefault("guide_words", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                    "quote": "PLANTED"})
        nd = copy.deepcopy(nr)
        nd.update(quarter="Q3 2099", q=3, published=(dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(), div_note="PLANTED")
        nd["raw"] = dict(nd["raw"], dividend_q=None)
        f["prints"].append(nd)
        # (PCG 2018-2021) the later vintage's EV and CRYPTO readings; a later GAAP range (a field) and a later non-GAAP core range (shown
        # only) for every year guided before CUTOFF and for the cutoff's year and the next; a later print whose EPS is GAAP (the pcg2 engine)
        v["theme_reads"].update(EV="PLANTED", CRYPTO="PLANTED")
        for y in sorted({g["fy"] for g in f["eps_guides"] + f.get("gaap_guides", []) if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f.setdefault("gaap_guides", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                    "eps_guide": [0.01, 0.02], "quote": "PLANTED", "why": "PLANTED"})
            f.setdefault("core_guides", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                    "eps_guide": [0.01, 0.02], "quote": "PLANTED", "basis_note": "PLANTED"})
        ng = copy.deepcopy(nd)
        ng.update(quarter="Q1 2099", q=1, published=(dt.date.fromisoformat(later) + dt.timedelta(days=4)).isoformat(), eps_basis="GAAP",
                  eps_note="PLANTED")
        f["prints"].append(ng)
        # (PCG 2022-2026) the later vintage's GENAI and GLP1 readings; later core-only guide words for every year guided before CUTOFF and
        # for the cutoff's year and the next (the 'unable to provide GAAP guidance' releases)
        v["theme_reads"].update(GENAI="PLANTED", GLP1="PLANTED")
        for y in sorted({g["fy"] for g in f.get("gaap_guides", []) + f.get("core_guides", []) if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f.setdefault("guide_words", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                    "quote": "PLANTED"})
    if TICKER == "SRE":    # a later vintage whose every text and figure the models quote is planted, excluding a year; a later EPS guide,
                           # later guide words and a later segment range for every year guided before CUTOFF and for the cutoff's year and
                           # the next (SRE 2008-2009)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_pt_margin=-50.0,
                 check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", prev_fy_sales_growth=-60.0,
                 fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", why="PLANTED", listing_quote="PLANTED",
                 pe_window_start="2099-01-01", pe_window_note="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]}, eps_rows={**v["eps_rows"], "2099": "PLANTED"},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"},
                 # (SRE 2010-2013) the later vintage's cloud reading and recast note
                 theme_quotes={"CLOUD_absent": "PLANTED"}, vintage_note="PLANTED",
                 # (SRE 2014-2017) the later vintage's reading of each theme live from 2015; (SRE 2018-2021) EV and CRYPTO too
                 # (SRE 2022-2026) GENAI and GLP1 too
                 theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                                     "GLP1")})
        # (SRE 2022-2026) a later change of company name
        f["company_names"].append({"published": later, "name": "PLANTED", "source": last["source"], "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["eps_guides"] + f["guide_words"] + f["segment_ranges"] if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED", "note": "PLANTED"})
            # (SRE 2018-2021) a later GAAP range, the guide once a basis statement voids the year's adjusted range
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.03, 0.04],
                                    "quote": "PLANTED", "note": "PLANTED", "basis": "GAAP"})
            # (SRE 2010-2013) a later statement that the year's range leaves a business's results out
            f.setdefault("basis_statements", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                         "quote": "PLANTED", "what": "PLANTED", "note": "PLANTED"})
            f["guide_words"].append({"fy": y, "published": later, "source": last["source"], "quote": "PLANTED"})
            f["segment_ranges"].append({"fy": y, "published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
    if TICKER == "PG":     # a later vintage whose every text and figure the models quote is planted; later guides of every kind for every
                           # fiscal year and quarter guided before CUTOFF and for the cutoff's fiscal year and the next; a later restatement
                           # of every year; a later Q4 print with absurd fiscal-year actuals for the year after the latest vintage (PG 2008-2009)
        f["guides"] = [g for g in f["guides"] if "kind" in g]      # the generic plant's guide: fields this builder refuses (it is never read)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, gross_margin=1.0, fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 kind_text="PLANTED", pe_window_start="2099-01-01", op_margins={y: -50.0 for y in v["eps_normalized"]},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-06-30"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]},
                 theme_note="PLANTED",      # (PG 2010-2013) the later vintage's reading of the live themes
                 # (PG 2014-2017) the later vintage's reading of every registry theme, printed once live; (PG 2018-2021) EV and CRYPTO too;
                 # (PG 2022-2026) GENAI and GLP1 too
                 theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                                     "GLP1")})
        fys = sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        for y in fys:
            base = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"}
            f["guides"] += [{**base, "kind": "eps", "eps_guide": [0.01, 0.02], "basis": "core", "gaap_guide": [0.03, 0.04],
                             "gaap_quote": "PLANTED", "note": "PLANTED"},
                            {**base, "kind": "fy_org", "org_pct": [-99, -98]}, {**base, "kind": "fy_sales", "sales_pct": [-99, -98]},
                            {**base, "kind": "margin", "step_bp": [-9900, -9800], "note": "PLANTED"},
                            {**base, "kind": "margin_words", "why": "PLANTED"},
                            # (PG 2010-2013) a range excluding a gain, EPS words and a growth range on a planted base, the last one read
                            {**base, "kind": "eps", "eps_guide": [0.05, 0.06], "basis": "ex_gain", "gaap_guide": [0.07, 0.08]},
                            {**base, "kind": "eps_words", "why": "PLANTED"},
                            {**base, "kind": "eps", "eps_guide": [0.0105, 0.0107], "basis": "core", "eps_growth": [5, 7],
                             "growth_base": 0.01, "gaap_guide": [0.0214, 0.0218], "gaap_growth": [7, 9], "gaap_base": 0.02,
                             "growth_note": "PLANTED and PLANTED"},
                            # (PG 2014-2017) a diluted-only growth range on a planted base, organic sales words and EPS words with
                            # diluted words beside them
                            {**base, "kind": "eps", "eps_guide": [0.0095, 0.0098], "basis": "GAAP", "eps_growth": [-5, -2],
                             "growth_base": 0.01, "growth_note": "PLANTED", "note": "PLANTED"},
                            # (PG 2022-2026) a diluted-only growth range on a planted base with its planted reading
                            {**base, "kind": "eps", "eps_guide": [0.0092, 0.0093], "basis": "GAAP", "eps_growth": [-8, -7],
                             "growth_base": 0.01, "growth_note": "PLANTED", "basis_why": "PLANTED"},
                            {**base, "kind": "fy_org_words", "why": "PLANTED"},
                            {**base, "kind": "eps_words", "why": "PLANTED", "gaap_words": "PLANTED"}]
            for q in (1, 2, 3, 4):
                qq = f"Q{q} FY{y % 100:02d}"
                f["guides"] += [{**base, "kind": "q_org", "quarter": qq, "org_pct": [-99, -98]},
                                {**base, "kind": "q_words", "quarter": qq, "why": "PLANTED"}]
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        f["restatements"].append({"published": later, "source": last["source"], "eps": {y: 0.01 for y in v0["eps_normalized"]},
                                  "revenue_usd_b": {y: 0.01 for y in v0["revenue_usd_b"]}, "rows": ["PLANTED"], "why": "PLANTED",
                                  "note": "PLANTED"})
        q4 = copy.deepcopy(last)
        fy4 = max(int(y) for y in v0["eps_normalized"]) + 1
        q4.update(quarter=f"Q4 FY{fy4 % 100:02d}", fy=fy4, q=4, published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat())
        q4["fy_actual"] = {"fy": fy4, "fy_label": "FY99", "eps": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                           "margin": -50.0, "margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_note": "PLANTED", "gross_margin": 1.0,
                           "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0, "note": "PLANTED"}
        f["prints"].append(q4)
    if TICKER == "IBM":    # a later vintage whose every text and figure the models quote is planted (its offshore words too); a later EPS
                           # range and growth range and a later 'at least' bound for every year guided before CUTOFF and for the cutoff's
                           # year and the next; a later restatement of every year; a later Q4 print with absurd full-year actuals for the
                           # year after the latest vintage; a later dividend (IBM 2008-2009)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, gross_margin=1.0, fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 kind_text="PLANTED", pe_window_start="2099-01-01",
                 offshore={"competitors": "PLANTED", "own_delivery": "PLANTED", "own_factor": "PLANTED", "rival_factor": "PLANTED",
                           "doc": "PLANTED"},
                 # (IBM 2010-2013) the later vintage's cloud reading (acknowledged, every quote planted) and its kind flipped (label)
                 cloud={"risk_quote": "PLANTED", "competitor_quote": "PLANTED", "offering": "PLANTED", "doc": "PLANTED",
                        "competitor_name": "PLANTED"},
                 # (IBM 2014-2017) the later vintage's reading of the themes live from 2015 (out of scope, text only)
                 # (IBM 2018-2021) EV and CRYPTO read on the later vintage too
                 # (IBM 2022-2026) GLP1 too, the later vintage's GENAI reading and its pre-tax margins by year
                 theme_words={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GLP1")},
                 genai={"doc": "PLANTED", "offering": "PLANTED", "risk_words": "PLANTED", "absent": "PLANTED"},
                 pretax_margins={y: -50.0 for y in v["eps_gaap"]},
                 kind=("CYCLICAL" if v.get("kind") == "DURABLE" else "DURABLE"), why="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]})
        for y in sorted({g["fy"] for g in f["eps_guides"] + f["bound_guides"] if g["published"] < cutoff}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "range",
                                    "eps_guide": [0.01, 0.02], "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "growth",
                                    "growth_pct": [-99, -98], "base_fy": y - 1, "base_eps": 1.0, "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
            f["bound_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "bound": 0.01,
                                      "quote": "PLANTED at least"})
            # (IBM 2018-2021) a later withdrawal of the year's expectation and later revenue words for it
            f.setdefault("bound_withdrawals", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                          "quote": "PLANTED"})
            f.setdefault("revenue_words", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                                      "quote": "PLANTED"})
        # (IBM 2022-2026) later revenue and margin guides for every year guided before CUTOFF and the cutoff's year and the next: a
        # revenue growth range, words, a bound, a margin step and a margin bound; and a later next-quarter revenue range for every
        # quarter of those years
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff and g.get("doc") != "PLANTED"}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            base = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"}
            f["guides"] += [{**base, "kind": "rev_growth", "rev_growth_pct": [-99.0, -98.0]}, {**base, "kind": "rev_words"},
                            {**base, "kind": "rev_bound"}, {**base, "kind": "margin_step", "step_bp": -9900, "step_how": "point"},
                            {**base, "kind": "margin_bound"}]
            for q in (1, 2, 3, 4):
                f["guides"].append({**base, "kind": "q_rev_level", "quarter": f"Q{q} {y}", "rev_usd_b": [0.01, 0.02],
                                    "base_quarter": "PLANTED", "base_rev_m": 1.0, "growth_pct": [-99.0, -98.0]})
        # (IBM 2018-2021) a later distribution (a spin-off on a date after CUTOFF)
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "source": last["source"], "kind": "spin-off",
                                                  "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        f["restatements"].append({"published": later, "source": last["source"], "eps": {y: 0.01 for y in v0["eps_normalized"]},
                                  "diluted_shares_m": {y: 1.0 for y in v0["diluted_shares_m"]}, "rows": ["PLANTED"], "note": "PLANTED",
                                  # (IBM 2014-2017) a later restatement's revenue and its words
                                  "revenue_usd_b": {y: 0.01 for y in v0["revenue_usd_b"]}, "why": "PLANTED"})
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=max(int(y) for y in v0["eps_normalized"]) + 1, q=4,
                  published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat())
        q4["fy_actual"] = {"fy": q4["fy"], "fy_label": "FY99", "eps": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0,
                           "margin_note": "PLANTED", "gross_margin": 1.0, "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                           "note": "PLANTED"}
        f["prints"].append(q4)
    if TICKER == "C":      # (the WFC 2008-2009 block) absurd full-year actuals on the planted print for the year after the latest vintage (or
                           # Q4 print) before CUTOFF, restating every year's EPS and revenue; a later Q4 print whose full-year actuals exclude
                           # its own year (a loss); a later restatement of the last print before CUTOFF with absurd figures (a real one public
                           # before CUTOFF stays); a later vintage excluding a year with planted texts, figures, kind and window start; and
                           # a later split of the price series' basis is not planted (the builder refuses any split it does not encode)
        last.pop("restated", None)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "credit_cost": 99.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED",
              "restates": {y: 0.01 for y in v0["eps_normalized"]}, "restates_note": "PLANTED",
              "restates_revenue": {y: 0.01 for y in v0["revenue_usd_b"]}, "restates_revenue_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98", "eps_normalized": None, "excluded_note": "PLANTED"}
        f["prints"].append(q4)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        p0["restated"] = list(p0.get("restated", [])) + [
            {"published": later, "source": p0["source"], "raw": dict(PLANT["raw"]),
             **{k: PLANT[k] for k in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp",
                                      "expense_pct", "expense_gap_pp", "npa_b", "npa_pct", "loans_pct", "npa_gap_pp", "credit_note",
                                      "sales_b", "eps_q", "sales_note", "eps_note", "note")}, "rows": {}}]
        if "fy_actual" in p0:
            p0["restated"][-1]["fy_actual"] = {**p0["fy_actual"], **{k: fa[k] for k in fa if k not in ("fy", "fy_label")}}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_credit_cost=99.0,
                 prev_fy_sales_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL",
                 eps_first_excluded={"1990": "PLANTED"}, why="PLANTED (OFFSHORE is scoped to IT services)")
        # (C 2010-2013) a later dividend rate, a later vintage's own cloud reading (the CLOUD text once live) and a still later
        # vintage with a planted loss year as a gap before its latest year
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        v["cloud_note"] = "PLANTED"
        # (C 2014-2017) a later vintage's own readings of the 2015 themes (ECOMMERCE, STREAMING, ENERGY_TRANSITION, once live)
        v["theme_text"] = {k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}
        # (C 2018-2021) a later vintage's own readings of the 2020 themes (EV, CRYPTO, once live), and a later full-year revenue
        # guide, C's one guide kind, for every year guided before CUTOFF and for the cutoff's year and the next
        v["theme_text"].update({k: "PLANTED" for k in ("EV", "CRYPTO")})
        # (C 2022-2026) a later vintage's own readings of the 2022-2023 themes (GENAI, GLP1, once live) and its own crypto words, which
        # put CRYPTO on the watch list once live
        v["theme_text"].update({k: "PLANTED" for k in ("GENAI", "GLP1")})
        v["crypto_quote"] = ["PLANTED"]
        for y in sorted({g["fy"] for g in f.get("guides", []) if g["published"] < cutoff and g.get("kind") == "fy_revenue_growth"}
                        | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"published": later, "source": last["source"], "fy": y, "kind": "fy_revenue_growth",
                                "revenue_growth": [-99.0, -98.0], "note": "PLANTED"})
        v2 = copy.deepcopy(v)
        v2["published"] = (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat()
        y2 = max(int(y) for y in v2["eps_normalized"])
        v2["eps_excluded"] = {**v2["eps_excluded"], str(y2 - 1): "PLANTED"}
        v2["eps_normalized"] = {y: e for y, e in v2["eps_normalized"].items() if y != str(y2 - 1)}
        f["history_vintages"].append(v2)
    if TICKER == "VMC":    # a later vintage whose every text and figure the models quote is planted, excluding a year; a later EPS range,
                           # withdrawal and words for every year guided before CUTOFF and for the cutoff's year and the next; a later Q4
                           # print with absurd full-year actuals for the year after the latest vintage; a later split, listing and
                           # successor issuer (VMC 2008-2009); a later vintage's cloud reading and a later Q4 print whose year is a loss,
                           # excluded (VMC 2010-2013); a later net earnings guide for every guided year and the cutoff's year and
                           # the next, later readings of the 2015 themes and a later print naming its revenue line (VMC 2014-2017);
                           # later readings of the 2020 themes (EV, CRYPTO) and a later per-share range, withdrawal and words for the
                           # cutoff's year and the next, from the existing range plants (VMC 2018-2021); later readings of the
                           # 2022-2023 themes (GENAI, GLP1) and a later net earnings guide for the cutoff's year and the next, from the
                           # existing plants (VMC 2022-2026)
        v["theme_notes"] = {k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}
        f.setdefault("ni_guides", [])
        for y in sorted({g["fy"] for g in f["ni_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["ni_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "kind": "ni_point",
                                   "ni_m": 1.0, "shares_m": 999.0, "shares_note": "PLANTED", "quote": "'PLANTED | 1'"})
        pr = copy.deepcopy(last)
        pr.update(quarter="Q2 2099", q=2, rev_label="PLANTED revenues",
                  published=(dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat())
        f["prints"].append(pr)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, gross_margin=1.0, fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 kind_text="PLANTED", pe_window_start="2099-01-01", why="PLANTED", cloud_note="PLANTED",
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]})
        f["guides"] = []           # the generic plant's guide: fields this builder refuses (it is never read)
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            base = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED $0.01 $0.02"}
            f["eps_guides"].append({**base, "kind": "range", "eps_guide": [0.01, 0.02]})
            f["withdrawals"].append(dict(base))
            f["guide_words"].append({"fy": y, "published": later, "source": last["source"], "quote": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=max(int(y) for y in v0["eps_normalized"]) + 1, q=4,
                  published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat())
        q4["fy_actual"] = {"fy": q4["fy"], "fy_label": "FY99", "eps": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0,
                           "margin_note": "PLANTED", "gross_margin": 1.0, "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                           "note": "PLANTED"}
        f["prints"].append(q4)
        q4x = copy.deepcopy(q4)                    # (VMC 2010-2013) a later Q4 print whose full year is a loss, excluded
        q4x.update(quarter="Q4 2097", published=(dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat())
        q4x["fy_actual"] = {**q4x["fy_actual"], "eps": -0.01, "excluded": "PLANTED"}
        f["prints"].append(q4x)
        f["splits"].append({"effective": later, "published": later, "ratio": 9.0, "label": "PLANTED", "note": "PLANTED"})
        f["listings"].append({"symbol": "PLANTED", "exchange": "PLANTED", "published": later, "effective": later, "source": last["source"],
                              "note": "PLANTED"})
        f["successor_issuers"].append({"published": later, "source": last["source"], "quotes": ["PLANTED"], "note": "PLANTED"})
    if TICKER == "FISV":   # (FISV 2008-2009) a later vintage whose every text and figure the models quote is planted (its offshore
                           # reading and kind included); a later EPS range, adjusted range, fiscal-year and next-quarter internal growth
                           # guide and words for every year guided before CUTOFF and for the cutoff's year and the next; a later Q4 print
                           # with absurd full-year actuals for the year after the latest vintage; a later restatement of every year of
                           # the latest vintage; a later split, listing and dividend; (FISV 2010-2013) a planted cloud reading
                           # in the vintage and a later split marked per_share_restated (the on_basis reading); (FISV 2014-2017)
                           # planted ECOMMERCE, STREAMING and ENERGY_TRANSITION readings in the vintage; (FISV 2018-2021) planted
                           # EV and CRYPTO readings, a planted acknowledged offshore reading (its Infosys and own-delivery words), a
                           # later withdrawal for every year guided and the next, and a planted reading ('how') on the later range;
                           # (FISV 2022-2026) planted GENAI and GLP1 readings, a planted GENAI reading ('genai') and a planted crypto
                           # acknowledgment ('crypto', its quote and own offering) in the vintage
        v["cloud"] = {"absent": "PLANTED"}
        v["theme_notes"] = {k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}
        v["genai"] = {"absent": "PLANTED"}
        v["crypto"] = {"quote": "PLANTED", "own_quote": "PLANTED"}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", revenue_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_ps_growth=-60.0, fcf_b=99.0, fcf_label="PLANTED",
                 fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01", why="PLANTED",
                 offshore={"competitors_quote": "PLANTED", "absent": "PLANTED", "infosys": "PLANTED", "own_delivery": "PLANTED"},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]})
        ys = sorted({g["fy"] for g in f["eps_guides"] + f["adj_eps_guides"] + f["rev_guides"] if g["published"] < cutoff}
                    | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        for y in ys:
            b = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED"}
            f["eps_guides"].append({**b, "kind": "range", "eps_guide": [0.01, 0.02], "quote": "PLANTED 0.01 0.02", "basis": "PLANTED",
                                    "how": "PLANTED"})
            f["withdrawals"].append({**b, "quote": "PLANTED"})
            f["adj_eps_guides"].append({**b, "eps_adj": [0.01, 0.02], "quote": "PLANTED $0.01 $0.02", "adj_why": "PLANTED amortization"})
            f["rev_guides"].append({**b, "kind": "fy", "quarter": None, "rev_growth": [-99, -98], "quote": "PLANTED -99 -98",
                                    "basis": "PLANTED"})
            for qn in range(1, 5):
                f["rev_guides"].append({**b, "kind": "next_q", "quarter": f"Q{qn} {y}", "rev_growth": [-97, -96],
                                        "quote": "PLANTED -97 -96", "basis": "PLANTED"})
            for ab in ("eps", "revenue"):
                f["guide_words"].append({"fy": y, "published": later, "source": last["source"], "about": ab, "quote": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0}", fy=y0, q=4, published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat())
        q4["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0,
                           "margin_note": "PLANTED", "pretax_margin": -50.0, "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                           "ps_growth": -60.0, "note": "PLANTED", "prior": {"fy": y0 - 1, "eps": 0.01, "revenue_usd_b": 0.01,
                                                                           "diluted_shares_m": 1.0}}
        f["prints"].append(q4)
        f["restatements"].append({"published": later, "source": last["source"], "doc": "PLANTED", "why": "PLANTED",
                                  "eps": {y: 0.01 for y in v0["eps_normalized"]}, "revenue_usd_b": {y: 0.01 for y in v0["eps_normalized"]},
                                  "diluted_shares_m": {y: 1.0 for y in v0["eps_normalized"]}})
        f["splits"].append({"effective": later, "published": later, "ratio": 9.0, "label": "PLANTED", "note": "PLANTED",
                            "source": last["source"], "per_share_restated": True})
        f["listings"].append({"symbol": "PLANTED", "exchange": "PLANTED", "published": later, "effective": later, "source": last["source"],
                              "note": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
    if TICKER == "UPS":    # a later vintage whose every text and figure the models quote is planted, a later EPS guide (a range and words)
                           # for every year guided before CUTOFF and for the cutoff's year and the next, a later Q4 print with absurd
                           # full-year actuals for the year after the latest vintage, and a later restatement of the last print before
                           # CUTOFF (UPS 2008-2009); a later growth-stated range and a planted 'why' (UPS 2010-2013); a later
                           # point, a later revenue growth guide and planted e-commerce words (UPS 2014-2017); a later withdrawal, a
                           # later 'no guide' statement, a later margin target, planted competitor and electric vehicle words, and a
                           # later Q4 print's restatement of the year before (UPS 2018-2021); a later revenue guide in dollars, margin
                           # range and derived margin, planted AI words and electric vehicle reading, a flipped kind and a planted
                           # shares note (UPS 2022-2026)
        last.pop("restated", None)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"})
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                    "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": True,
                                    "quote": "PLANTED"})
            # (UPS 2010-2013) a later range stated as growth on a base (eps_growth), consistent so the builder's re-derivation passes
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.01],
                                    "eps_growth": {"pct": [1, 2], "base": 0.01, "base_source": last["source"]}, "quote": "PLANTED"})
        v["why"] = "PLANTED"                       # (UPS 2010-2013) the vintage's own words, quoted in the 'why'
        v["ecommerce_quote"] = "PLANTED"           # (UPS 2014-2017) the vintage's e-commerce words, quoted from ECOMMERCE's live date
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]   # the generic plant's guide: fields this builder refuses
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            # (UPS 2014-2017) a later point and a later revenue growth guide, for every year guided before CUTOFF and the next two
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.01],
                                    "point": True, "quote": "PLANTED $0.01"})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "rev_growth_pct": [-99.0, -98.0]})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0}", fy=y0, q=4, published=later)
        q4["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                           "sales_growth": -99.0, "margin": -99.0, "margin_note": "PLANTED", "pretax_margin": -99.0,
                           "pretax_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "note": "PLANTED"}
        q4["fy_actual"]["prior_eps"] = {"fy": y0 - 1, "eps": 0.01, "was": v0["eps_normalized"].get(str(y0 - 1), 0.0), "note": "PLANTED"}
        f["prints"].append(q4)
        # (UPS 2018-2021) a later withdrawal, 'no guide' statement and operating margin target for every year guided before CUTOFF and
        # the next two; planted competitor and electric vehicle words in the later vintage
        f.setdefault("margin_guides", [])
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": True,
                                    "quote": "PLANTED"})
            f["eps_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "none_given": True,
                                    "quote": "PLANTED"})
            f["margin_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                       "quote": "PLANTED 99.0%", "op_margin_pct": 99.0})
        v.update(ecommerce_competitor_quote="PLANTED", ev_quote="PLANTED", theme_absent=["crypto", "blockchain"])
        # (UPS 2022-2026) a later revenue guide in dollars, a later margin range and a later derived margin for every year guided
        # before CUTOFF and the next two; planted AI words and electric vehicle reading, and the vintage's kind flipped (label only)
        for y in sorted({g["fy"] for g in f["eps_guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "rev_guide_usd_b": [0.01, 0.02]})
            f["margin_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                       "quote": "PLANTED 1.0% 2.0%", "op_margin_range": [1.0, 2.0]})
            f["margin_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED",
                                       "quote": "PLANTED", "op_profit_b": 0.01, "revenue_b": 0.02})
        v.update(ai_quote="PLANTED", ev_lead="PLANTED", kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL")
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        p0["restated"] = list(p0.get("restated", [])) + [{"published": later, "source": p0["source"], "eps_q": 0.01,
                                                          "eps_q_prior": 9.99, "note": "PLANTED", "fy_eps": 0.01}]
    if TICKER == "HON":    # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF, a later vintage whose every text and figure the models quote is planted (window start, kind and an
                           # excluded year included), and a later EPS range, EPS point and sales guide, with planted notes, for every year
                           # guided before CUTOFF and for the cutoff's year and the next (HON 2008-2009); the generic plant's guide carries
                           # fields the builder refuses, so it is reduced to the builder's own fields
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "op_margin": -50.0, "op_margin_note": "PLANTED", "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                             "normalization_note": "PLANTED",
                             # (HON 2010-2013) the planted print republishes every year of the history before CUTOFF
                             "restates": {y: {"eps": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", pe_window_start="2099-01-01",
                 kind="DURABLE" if v.get("kind") == "CYCLICAL" else "CYCLICAL",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"},
                 climate_words="PLANTED", cloud_words="PLANTED")    # (HON 2014-2017) the theme readings' 10-K words
        if "cloud_text" in v:   # (HON 2018-2021) the 10-K's cloud uses, quoted; its online words where it has them
            v.update(cloud_text="PLANTED")
        if v.get("online_words"):
            v.update(online_words="PLANTED")
        if "theme_text" in v:   # (HON 2022-2026) the 10-K's AI, electric-vehicle and online words, quoted
            v.update(theme_text={k: ("PLANTED" if isinstance(x, str) else ["PLANTED"] * len(x)) for k, x in v["theme_text"].items()})
        f.setdefault("splits", []).append({"effective": later, "ratio": 0.01, "published": later, "source": last["source"],
                                           "note": "PLANTED"})    # (HON 2022-2026) a later split
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "yahoo_ratio": [999, 100],   # (HON 2014-2017)
                                                  "published": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED",
                                                  "name": "PLANTED"})          # (HON 2018-2021) a named distribution
        keys = ("fy", "published", "source", "doc", "quote", "eps_guide", "eps_guide_note", "rev_guide_usd_b", "note")
        for g in f["guides"]:
            if g.get("doc") == "PLANTED":
                for k in [k for k in g if k not in keys]:
                    g.pop(k)
                g.update(quote="PLANTED", eps_guide_note="PLANTED", rev_guide_usd_b=[0.1, 0.2], note="PLANTED")
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "eps_guide": [0.01, 0.01], "eps_guide_note": "PLANTED", "rev_guide_usd_b": [0.01, 0.01], "note": "PLANTED",
                                "seg_margin_guide": [99.0, 99.0]})          # (HON 2010-2013) a later segment margin guide
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "eps_guide": [0.01, 0.02], "eps_guide_note": "PLANTED", "rev_guide_usd_b": None, "note": "PLANTED"})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "eps_guide": None, "eps_guide_note": None, "rev_guide_usd_b": None, "note": "PLANTED",
                                "withdrawn": True})                         # (HON 2018-2021) a later suspension
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "eps_guide": [0.01, 0.02], "eps_guide_note": "PLANTED", "rev_guide_usd_b": [0.01, 0.01],
                                "note": "PLANTED", "seg_margin_guide": [1.0, 1.0],
                                "seg_margin_step_bp": [-999, -999]})        # (HON 2022-2026) a later stated margin step
        for x in f.get("listings", []):    # the planted later listing names a symbol, as the encoded one does
            if x.get("note") == "PLANTED":
                x["symbol"] = "PLANTED"
    if TICKER == "ECL":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted, and a later guide with every field for every
                           # guided year, the cutoff's year and the next (ECL 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "op_margin": -50.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                             "fc_growth": -60.0, "normalization_note": "PLANTED", "rows": ["PLANTED"]}
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_fc_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", ocf_b=99.0,
                 capex_b=99.0, fcf_b=99.0, fcf_label="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", pe_window_start="2099-01-01", fy_label="FY99", why="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]})
        v["shares_published"]["2099"] = later
        # (ECL 2010-2013) planted texts and growth note on the vintage, a pro forma base for every year's print, a later dividend 8-K
        v.update(trade="PLANTED", key_buyers="PLANTED", cloud_note="PLANTED", fc_growth_note="PLANTED",
                 retail_note="PLANTED", energy_note="PLANTED",     # (ECL 2014-2017) the readings of the later themes
                 ev_note="PLANTED", crypto_note="PLANTED",         # (ECL 2018-2021)
                 ai_note="PLANTED", glp1_note="PLANTED")           # (ECL 2022-2026)
        last["fy_actual"]["fc_growth_note"] = "PLANTED"
        last["pf_base"] = {"fy": last["fy_actual"]["fy"], "rev_b": 0.01, "source": last["source"], "note": "PLANTED", "row": "PLANTED"}
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED", "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "withdrawn_quote": "PLANTED"})     # (ECL 2018-2021) a later withdrawal of every guided year
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02], **GUIDE_PLANT})
    if TICKER == "MMM":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted (with per-year publication dates for the split
                           # helper), and a later bound-only guide for every guided year and the cutoff's year (MMM 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "op_margin": -50.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                             "lc_growth": -60.0, "normalization_note": "PLANTED", "rows": ["PLANTED"]}
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_lc_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", ocf_b=99.0,
                 capex_b=99.0, fcf_b=99.0, fcf_label="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", pe_window_start="2099-01-01", fy_label="FY99",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]})
        v["shares_published"]["2099"] = later
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_bound": "PLANTED", "quote": "PLANTED",
                                "volume_guide": [-50, -40], "margin_words": "PLANTED"})
            # (MMM 2010-2013) then a later sales range in dollars, a margin bound and EPS words for every guided year
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "rev_guide_usd_b": [0.01, 0.02], "op_margin_bound": "PLANTED",
                                "eps_words": "PLANTED", "q_sales_note": "PLANTED", "quote": "PLANTED"})
        last["fy_actual"]["op_margin_note"] = "PLANTED"          # (MMM 2010-2013) the year's margin basis
        v["cloud_note"] = "PLANTED"                              # and the 10-Ks' cloud reading
        v["theme_note"] = "PLANTED"                              # (MMM 2014-2017) the later themes' reading of the 10-Ks
        v["ev_note"] = v["crypto_note"] = "PLANTED"              # (MMM 2018-2021) the EV and CRYPTO readings
        last["fy_actual"]["prior_eps"] = {"fy": last["fy_actual"]["fy"] - 1, "eps": 0.01, "was": 0.01, "note": "PLANTED"}
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            # (MMM 2018-2021) a later withdrawal and a later next-quarter local-currency range for every quarter of every guided year
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=4)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "withdrawn": "PLANTED", "quote": "PLANTED"})
            for qq in (1, 2, 3, 4):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=5)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "q_eps_note": "PLANTED",
                                    "q_rev_guide_lc": {"quarter": f"Q{qq} {y}", "pct": [-50, -50]}})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.01], "eps_guide_note": "PLANTED",
                                "rev_guide_lc": [-50, -50], "rev_note": "PLANTED", "quote": "PLANTED"})   # and a later EPS point
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED", "note": "PLANTED"})
        # (MMM 2022-2026) planted GENAI and GLP1 readings and a planted excluded year on the vintage, a print basis, a later adjusted-basis
        # EPS note and sales bound for every guided year, and a later distribution
        v["ai_note"] = v["glp1_note"] = "PLANTED"
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        last["basis"] = "PLANTED"
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=6)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "adj_note": "PLANTED",
                                "rev_bound": "PLANTED"})
        f.setdefault("distributions", []).append({"effective": later, "yahoo_factor": 9.99, "yahoo_ratio": [999, 100],
                                                  "published": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
    if TICKER == "LIN":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted (with per-year publication dates for the split
                           # helper), and for every guided year and the cutoff's year a later guide in dollars (LIN 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "op_margin": -50.0, "pretax_margin": -50.0,
                             "tax_rate": 0.99, "sales_growth": -60.0, "lc_growth": -60.0, "normalization_note": "PLANTED"}
        v.update(company="PLANTED", business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", prev_fy_pretax_margin=-50.0, tax_rate=0.99, prev_fy_sales_growth=-60.0,
                 prev_fy_lc_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", ocf_b=99.0, capex_b=99.0, fcf_b=99.0,
                 fcf_label="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", why="PLANTED",
                 eps_excluded={"2098": "PLANTED"}, growth_basis="PLANTED",   # (LIN 2018-2021) an excluded year, a growth basis
                 cloud_note="PLANTED",                                 # (LIN 2010-2013) the vintage's CLOUD reading
                 pe_window_start="2099-01-01", fy_label="FY99", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0}, eps_published={y: later for y in v["eps_normalized"]},
                 shares_published={y: later for y in [*v["diluted_shares_m"], "2099"]})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "rev_guide_usd_b": [0.01, 0.02],
                                "eps_guide": [0.01, 0.01], "eps_guide_note": "PLANTED", "rev_note": "PLANTED",
                                "adj_eps_guide": [0.01, 0.02]})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED"})   # (LIN 2010-2013)
        v["theme_reads"] = {k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}   # (LIN 2014-2026) the later
        f.setdefault("pending_deals", []).append({"published": later, "source": last["source"], "note": "PLANTED"})   # themes' readings, a deal text
        f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED"})   # (LIN 2018-2021) a name, a listing, a
        f["listings"].append({"published": later, "effective": later, "source": last["source"], "exchange": "PLANTED", "symbol": "PLANTED"})   # closed deal
        f.setdefault("completed_deals", []).append({"published": later, "effective": later, "source": last["source"], "note": "PLANTED"})
    if TICKER == "TMO":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted, and a later guide for every guided year and the
                           # cutoff's year with only the fields TMO's guides carry (TMO 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "op_margin": -50.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                             "organic_growth": -60.0, "organic_note": "PLANTED", "normalization_note": "PLANTED", "rows": ["PLANTED"],
                             "sales_note": "PLANTED"}
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 sales_note="PLANTED", cloud_note="PLANTED",           # (TMO 2010-2013) the vintages' sales and cloud readings
                 theme_note="PLANTED",                                 # (TMO 2014-2017) the later themes' reading of the 10-Ks
                 ev_note="PLANTED", crypto_note="PLANTED", kind="CYCLICAL",   # (TMO 2018-2021) EV and CRYPTO readings, the kind
                 ai_note="PLANTED", glp1_note="PLANTED",               # (TMO 2022-2026) GENAI and GLP1 readings
                 prev_fy_sales_growth=-60.0, prev_fy_organic_growth=-60.0, prev_fy_organic_note="PLANTED", dividend_annual=9.99,
                 dividend_note="PLANTED", ocf_b=99.0, capex_b=99.0, fcf_b=99.0, fcf_label="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", pe_window_start="2099-01-01", fy_label="FY99",
                 eps_first_excluded={"2098": "PLANTED"},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff or "eps_adj" in g]   # the generic plant's GAAP EPS guide
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),  # (TMO 2014-2017)
                                "source": last["source"], "doc": "PLANTED",   # a dollar range with no stated growth, read on the last year
                                **{k: v for k, v in GUIDE_PLANT.items() if k != "rev_growth"}, "rev_guide_usd_b": [0.03, 0.04]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),  # (TMO 2018-2021)
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "withdrawn": "PLANTED",   # a withdrawal
                                "q_rev_guide": [{"quarter": f"Q{k} {yy}", "pct": [-50, -40], "basis": "PLANTED"}       # and next-quarter
                                                for yy in (y, y + 1) for k in (1, 2, 3, 4)]})                           # organic ranges
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff]   # the generic plant's dividend, in TMO's encoding (a
        f["dividends"].append({"published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(), # rate from 2012, TMO 2010-2013)
                               "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED"})
    if TICKER == "BSX":    # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF; a later Q4 print whose full-year actuals exclude its own year; a later restatement of every print public
                           # before CUTOFF; a later vintage whose texts and figures are planted, excluding a year with a planted window start;
                           # a later fiscal-year GAAP EPS guide and net sales range for every guided year and the cutoff's year (BSX 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fa = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": None, "eps_gaap": -9.99, "excluded_note": "PLANTED",
              "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
              "gross_margin": 1.0, "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED",
              "normalization_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98"}
        f["prints"].append(q4)
        for p in [p for p in f["prints"] if p["published"] < cutoff]:
            p["restated"] = p.get("restated", []) + [{"published": later, "source": p["source"], "pretax_m": -999, "eps_q": -9.99,
                                                      "pretax_margin": -99.0, "pretax_margin_bp": -9999.0, "note": "PLANTED"}]
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED",
                 prev_fy_gross_margin=1.0, prev_fy_sales_growth=-60.0, prev_fy_us_pct=-60.0, prev_fy_intl_pct=-60.0, tax_rate=0.99,
                 tax_note="PLANTED", dividend_annual=9.99, dividend_note="PLANTED", fcf_b=99.0, fcf_label="PLANTED", cash_b=99.0,
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", pe_window_start="2098-01-01",
                 fy_label="FY99", eps_first_excluded={"2097": "PLANTED"}, eps_excluded={**v.get("eps_excluded", {}), "2098": "PLANTED"},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        # (BSX 2010-2013) the later vintage's per-year EPS basis and cloud reading, a later Q4 print whose year is kept, a later
        # share repurchase program and later words on the cutoff year's guide
        v.update(eps_basis={k: "PLANTED" for k in v["eps_normalized"]}, cloud_note="PLANTED")
        q4k = copy.deepcopy(q4)
        q4k.update(quarter="Q4 2097", fy=2097, published=later)
        q4k["fy_actual"] = {**fa, "fy": 2097, "fy_label": "FY97", "eps_normalized": 0.01, "eps_basis": "PLANTED"}
        f["prints"].append(q4k)
        # (BSX 2014-2017) a later print with only a stated U.S. and international growth and a stated operational basis on its guide,
        # a later Q4 print whose year is distorted (its one-off test planted) and the later vintage's theme readings
        gq = copy.deepcopy(last)
        gq.update(quarter="Q2 2099", fy=2099, q=2, published=later, us_pct=-77.0, intl_pct=-77.0,
                  geo_stated={"us_pct": -77.0, "intl_pct": -77.0})
        gq["raw"] = {**gq["raw"], "us_m": None, "us_prior_m": None, "intl_m": None, "intl_prior_m": None}
        gq["q_guide"] = {**gq["q_guide"], "lc_basis": "PLANTED"}
        f["prints"].append(gq)
        q4d = copy.deepcopy(q4)
        q4d.update(quarter="Q4 2096", fy=2096, published=later)
        q4d["fy_actual"] = {**fa, "fy": 2096, "fy_label": "FY96", "one_off_test": {"reading": "PLANTED"}}
        f["prints"].append(q4d)
        v.update(theme_reads={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}, geo_basis="PLANTED")
        # (BSX 2018-2021) a later print with no next-quarter guide and one with a guide stated as reported growth, a later estimate and
        # a later withdrawal for every quarter of the cutoff's year and the next, a later withdrawal of every guided year, and the
        # later vintage's EV and CRYPTO readings
        ng = copy.deepcopy(last)
        ng.update(quarter="Q3 2099", fy=2099, q=3, published=later, q_guide=None, q_guide_none="PLANTED")
        f["prints"].append(ng)
        rg = copy.deepcopy(last)
        rg.update(quarter="Q4 2099", fy=2099, q=3, published=later)
        rg["q_guide"] = {**rg["q_guide"], "rep_range": [-50.0, -40.0], "rep_quote": "PLANTED"}
        rg["q_guide"].pop("lc_range", None)
        f["prints"].append(rg)
        f["q_updates"] = [x for x in f.get("q_updates", []) if x["published"] < cutoff]
        for yy in (int(cutoff[:4]), int(cutoff[:4]) + 1):
            for k in (1, 2, 3, 4):
                f["q_updates"].append({"published": later, "source": last["source"], "quarter": f"Q{k} {yy}", "kind": "estimate",
                                       "lc_point": -55.0, "doc": "PLANTED", "quote": "PLANTED", "basis": "PLANTED"})
                f["q_updates"].append({"published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                       "source": last["source"], "quarter": f"Q{k} {yy}", "kind": "withdrawn", "doc": "PLANTED",
                                       "quote": "PLANTED"})
        v.update(theme_reads={**v["theme_reads"], "EV": "PLANTED", "CRYPTO": "PLANTED"})
        f["buyback_programs"] = [b for b in f.get("buyback_programs", []) if b["published"] < cutoff] + \
            [{"published": later, "source": last["source"], "text": "PLANTED"}]
        f["adds_nothing"] = {**f.get("adds_nothing", {}),
                             "BX999": {"source": last["source"], "quote": "PLANTED", "guide_fy": int(cutoff[:4]), "published": later,
                                       "doc": "PLANTED"}}
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]          # the generic plant's guide carries fields BSX's lack
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02],
                                **GUIDE_PLANT})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-0.2, -0.1], **GUIDE_PLANT})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),  # (BSX 2018-2021)
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "withdrawn": True,       # a withdrawal
                                "rev_guide_pct": [-50.0, -40.0]})                                                       # and a growth guide
        # (BSX 2022-2026) a later adjusted-only guide and a later GAAP EPS non-reaffirmation of every guided year and the cutoff's year
        # and the next, a later print whose next-quarter guide is a decline with adjusted EPS only, and the later vintage's GENAI and
        # GLP1 readings
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=3)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "eps_adj": [9.1, 9.2],
                                "adj_only": True, "rev_guide_pct": [-60.0, -55.0]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=4)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "withdrawn": True, "scope": "eps"})
        dg = copy.deepcopy(last)
        dg.update(quarter="Q1 2100", fy=2100, q=1, published=later)
        dg["q_guide"] = {**(dg["q_guide"] or {}), "quarter": "Q2 2100", "rep_range": [-70.0, -60.0], "rep_quote": "PLANTED",
                         "eps_gaap": None, "eps_adj": [9.1, 9.2], "eps_quote": "PLANTED", "year_ago_m": 1.0, "year_ago_source": last["source"]}
        f["prints"].append(dg)
        v.update(theme_reads={**v["theme_reads"], "GENAI": "PLANTED", "GLP1": "PLANTED"})
    if TICKER == "DHR":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, restating
                           # every year of it, and a later vintage whose every text and figure the models quote is planted (DHR 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "op_margin": -50.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                             "organic_growth": -60.0, "organic_note": "PLANTED", "normalization_note": "PLANTED",
                             "restates": {y: 0.01 for y in v0["eps_normalized"]}}
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_organic_growth=-60.0, prev_fy_organic_note="PLANTED", dividend_annual=9.99,
                 dividend_note="PLANTED", ocf_b=99.0, capex_b=99.0, fcf_b=99.0, fcf_label="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", pe_window_start="2099-01-01", fy_label="FY99",
                 eps_adjusted={"2099": "PLANTED"}, kind="DURABLE",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 shares_published={**v["shares_published"], "2099": later}, eps_published={**v["eps_published"], "2099": later},
                 eps_sources={**v["eps_sources"], "2099": last["source"]})
        last["fy_actual"].update(basis="GAAP", restates_label="PLANTED")        # (DHR 2010-2013) the full year's basis and restate label
        v.update(cloud_note="PLANTED", key_tail="PLANTED\n  PLANTED")         # (DHR 2010-2013) the vintage's cloud reading and key text
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]       # (DHR 2010-2013) a later EPS range for every guided
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):   # year, the cutoff's and the next
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                "eps_guide": [0.01, 0.02], "basis": "GAAP", "gaap_range": [0.03, 0.04], "gaap_row": "PLANTED",
                                "q_eps_note": "PLANTED", "note": "PLANTED",
                                "adj_range": [0.05, 0.06], "adj_row": "PLANTED", "adj_why": "PLANTED"})   # (DHR 2014-2017) shown only
        # (DHR 2014-2017) a later core revenue growth range for every guided year and the cutoff's year and the next, and the later
        # vintage's theme readings
        f["rev_guides"] = [g for g in f.get("rev_guides", []) if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["rev_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                    "core_range": [-50.0, -40.0], "note": "PLANTED"})
        v.update(theme_reads={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",
                                                     "GENAI", "GLP1")})     # (DHR 2022-2026) GENAI and GLP1
        # (DHR 2018-2021) a later core growth guide for every guided quarter and the cutoff's quarters, and a later withdrawal of every
        # guided year and the cutoff's year and the next
        f["q_rev_guides"] = [g for g in f.get("q_rev_guides", []) if g["published"] < cutoff]
        cy = int(cutoff[:4])
        for qq in sorted({g["quarter"] for g in f["q_rev_guides"]} | {f"Q{n} {y}" for y in (cy, cy + 1) for n in (1, 2, 3, 4)}):
            f["q_rev_guides"].append({"quarter": qq, "fy": int(qq[-4:]), "q": int(qq[1]), "published": later, "source": last["source"],
                                      "doc": "PLANTED", "quote": "PLANTED", "core_range": [-50.0, -40.0], "note": "PLANTED"})
        f["withdrawals"] = [w for w in f.get("withdrawals", []) if w["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {cy, cy + 1}):
            f["withdrawals"].append({"fy": y, "published": later, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
        # (DHR 2022-2026) a later adjusted-only EPS range (shown only) for every such guided year and the cutoff's year and the next
        f["adj_only_guides"] = [g for g in f.get("adj_only_guides", []) if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["adj_only_guides"]} | {cy, cy + 1}):
            f["adj_only_guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                         "adj_range": [0.01, 0.02], "adj_why": "PLANTED"})
    if TICKER == "GILD":   # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF; a later vintage whose every text and figure the models quote is planted (with per-year publication
                           # dates for the split helper, a window start and a first excluded year); a later guide, dividend and split
                           # (GILD 2014-2017) the dividend is a quarterly rate that would win over the vintage's
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"]
                                                          if p.get("fy_actual") and p["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_gaap": 0.01, "eps_normalized": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0,
                             "geo_basis": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                             "restates": {str(max(rep_y)): {"eps": 0.01, "note": "PLANTED"}},                    # (GILD 2010-2013)
                             "excluded": "PLANTED", "one_off_test": {"words": "PLANTED"}}                        # (GILD 2018-2021)
        v.update(business_line="PLANTED", normalization="PLANTED", why="PLANTED", geo_basis="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", fcf_b=999.0,
                 fcf_note="PLANTED", cash_b=999.0, cash_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", prev_fy_pretax_margin=-50.0,
                 prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-60.0, prev_fy_us_pct=-60.0,
                 prev_fy_intl_pct=-60.0, pe_window_start="2098-01-01", eps_first_excluded={"2097": "PLANTED"}, key_tail="PLANTED",
                 eps_excluded={"2096": "PLANTED"},                                                              # (GILD 2018-2021)
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_published={y: later for y in v["eps_normalized"]},
                 shares_published={y: later for y in [*v["diluted_shares_m"], "2099"]})
        for y in (int(cutoff[:4]) - 1, int(cutoff[:4]), int(cutoff[:4]) + 1):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "product_sales_guide_m": [1.0, 2.0],
                                "product_sales_quote": "PLANTED", "gross_margin_words": "PLANTED", "eps_impact": "PLANTED", "prior_fy": y - 1,
                                "prior_product_sales_m": 999.0, "prior_source": last["source"],         # (GILD 2010-2013) the guide's encoding
                                "excludes": {"product": "PLANTED", "quote": "PLANTED", "prior_m": 1.0}, "scope_note": "PLANTED",   # (GILD 2014-2017)
                                "eps_guide": [0.01, 0.02], "eps_quote": "PLANTED", "eps_adj": [0.01, 0.02], "excluded_per_share": 9.99})   # (GILD 2018-2021)
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["splits"].append({"effective": later, "published": later, "ratio": 9.0, "source": last["source"], "quote": "PLANTED", "note": "PLANTED"})
    if TICKER == "ISRG":   # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted, a later revenue guide and next-quarter estimate
                           # for every guided year and the cutoff's year and the next, and a later repurchase program (ISRG 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "op_margin": -50.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                             "ia_growth": -60.0, "sys_growth": -60.0, "normalization_note": "PLANTED", "rows": ["PLANTED"],
                             "restates": {str(max(int(y) for y in v0["eps_normalized"])): 0.01}}   # (ISRG 2014-2017)
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_ia_growth=-60.0, prev_fy_sys_growth=-60.0, dividend_annual=9.99,
                 dividend_note="PLANTED", ocf_b=99.0, capex_b=99.0, fcf_b=99.0, fcf_label="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", pe_window_start="2099-01-01", fy_label="FY99",
                 eps_first_excluded={"2098": "PLANTED"},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 cloud_note="PLANTED", capex_label="PLANTED",   # the later vintage's cloud reading and capex label (ISRG 2010-2013)
                 theme_note="PLANTED",                          # and its theme reading (ISRG 2014-2017)
                 later_theme_note="PLANTED",                    # and its EV and CRYPTO reading (ISRG 2018-2021)
                 genai_note="PLANTED", glp1_note="PLANTED",     # and its GENAI and GLP1 readings (ISRG 2022-2026)
                 glp1_acknowledged={"doc": "PLANTED", "source": last["source"], "published": later, "risk_quote": "PLANTED",
                                    "scope_quote": "PLANTED"})
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]          # the generic plant's guide carries fields ISRG's lack
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT,
                                "q_rev_guide": [{"quarter": f"Q{k} {yy}", "pct": [-50, -40], "basis": "PLANTED"}
                                                for yy in (y, y + 1) for k in (1, 2, 3, 4)]})
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),   # (ISRG
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",                         # 2014-2017)
                                "procedure_growth": [-50, -40], "revenue_words": "PLANTED",
                                "cost_outlook": ["PLANTED"], "procedure_words": "PLANTED"})                     # (ISRG 2022-2026)
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),   # (ISRG
                                "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "withdrawn": "PLANTED"})  # 2018-2021)
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff]   # the generic dividend (no ISRG encoding: refused if public)
        f["dividends"].append({"published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                               "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED"})
        f["deals"] = [x for x in f.get("deals", []) if x["published"] < cutoff] + [   # a later deal (ISRG 2022-2026)
            {"published": later, "source": last["source"], "status": "completed", "text": "PLANTED"}]
    if TICKER == "SYK":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later
                           # vintage whose every text and figure the models quote is planted (with per-year publication dates for the split
                           # helper), a later EPS point and sales range for every guided year and the cutoff's year, and a later dividend
                           # (SYK 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "gross_margin": 1.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0,
                             "cc_growth": -60.0, "normalization_note": "PLANTED", "rows": ["PLANTED"]}
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_gross_margin=1.0, prev_fy_gross_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_cc_growth=-60.0, prev_fy_cc_note="PLANTED", dividend_annual=9.99,
                 dividend_note="PLANTED", ocf_b=99.0, capex_b=99.0, fcf_b=99.0, fcf_label="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", pe_window_start="2099-01-01", fy_label="FY99",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]},
                 why="PLANTED", cloud_note="PLANTED", segment_note="PLANTED",   # (SYK 2010-2013) the theme and segment notes
                 # (SYK 2014-2017) the live themes' absent words, the theme note and an excluded year
                 theme_words_absent={k: ["PLANTED"] for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",
                                                              "EV", "CRYPTO",   # (SYK 2018-2021) EV and CRYPTO
                                                              "GENAI", "GLP1")},   # (SYK 2022-2026) GENAI and GLP1
                 theme_note="PLANTED", eps_excluded={"2098": "PLANTED"},
                 theme_quotes={k: "PLANTED" for k in ("CLOUD", "ENERGY_TRANSITION", "EV", "CRYPTO",   # (SYK 2018-2021)
                                                      "GENAI", "GLP1")})   # (SYK 2022-2026)
        last["fy_actual"]["eps_excluded"] = "PLANTED"     # (SYK 2014-2017) the planted year read as excluded
        v["shares_published"]["2099"] = later
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.01], "eps_guide_note": "PLANTED",
                                "eps_quote": "PLANTED", "rev_guide_cc": [-50, -50], "rev_quote": "PLANTED", "fx_guide": [-50, -50],
                                "fx_quote": "PLANTED", "eps_words": "PLANTED", "eps_words_note": "PLANTED", "rev_basis": "PLANTED",
                                "eps_guide_amort": [0.01, 0.01], "eps_guide_amort_note": "PLANTED",   # (SYK 2014-2017)
                                "eps_guide_amort_quote": "PLANTED", "eps_distorted_quote": "PLANTED", "eps_distorted_note": "PLANTED",
                                "withdrawn": True, "withdrawn_note": "PLANTED", "withdrawn_quote": "PLANTED",   # (SYK 2018-2021)
                                "rev_stated": [-50, -50], "rev_base_pct": -99.0, "rev_base_note": "PLANTED",
                                "acq_quote": "PLANTED", "acq_note": "PLANTED"})   # (SYK 2022-2026) an acquisition's sales (text)
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED", "note": "PLANTED"})
    if TICKER == "LMT":    # absurd full-year actuals on the planted print, for the year after the latest vintage before CUTOFF, and a later
                           # vintage whose every text and figure the models quote is planted (LMT 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "op_margin": -50.0,
                             "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "backlog_pct": -60.0,
                             "segop_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_backlog_pct=-60.0,
                 prev_fy_segop_pct=-60.0, tax_rate=0.99, tax_note="PLANTED", cash_b=99.0, cash_label="PLANTED", ocf_b=99.0,
                 dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", cash_words="PLANTED",
                 why_themes=True, cloud_words="PLANTED", climate_words="PLANTED",   # the theme reading's words (LMT 2014-2017)
                 oil_words="PLANTED",                                               # and the oil and gas market (LMT 2018-2021)
                 weather_words="PLANTED", ai_words=["PLANTED"] * 3)                 # the climate and AI words (LMT 2022-2026)
        # a later print restating every year of the history before CUTOFF (the 'restates' field of LMT 2010-2013)
        last["restates"] = {y: {"eps": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
    if TICKER == "SLB":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF, a later vintage
                           # whose every text and figure the models quote is planted (a window start and a theme reading too), later words
                           # for every guided year and the cutoff's, and a later event (SLB 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        last["fy_actual"] = {"fy": max(int(y) for y in v0["eps_normalized"]) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01,
                             "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "sales_growth": -60.0, "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "groups": [["PLANTED", 1, -99]],
                             "groups_basis": "PLANTED", "shares_note": "PLANTED",      # every earlier year restated, later year-ago areas on the public prints (SLB 2010-2013)
                             "restates": {y: {"eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}}
        for p in f["prints"]:
            if p["published"] < cutoff and p.get("area_update", {}).get("published", later) >= cutoff:
                p["area_update"] = {"published": later, "source": last["source"], "na_prior_m": 0.01, "intl_prior_m": 0.01}
        v.update(company="PLANTED", exchange="PLANTED", symbol="PLANTED", business_line="PLANTED", normalization="PLANTED", why="PLANTED",
                 fy_label="FY99", pe_window_start="2099-01-01", prev_fy_sales_growth=-60.0, prev_fy_pretax_margin=-50.0,
                 prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for n in range(1, 5):                            # with an absurd revenue guide for each of the year's quarters (SLB 2014-2017)
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "display": "PLANTED", "bound_note": "PLANTED",
                                    "revenue_guide": {"quarter": f"Q{n} {y}", "revenue_m": 1.0, "prior_m": 99999.0, "prior_source": last["source"]}})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
    if TICKER == "CVX":    # absurd full-year actuals on the planted print and on a later Q4 print whose year is excluded; a later vintage whose
                           # every text and figure the models quote is planted, excluding a year; a later production outlook and interim
                           # update for every year from the cutoff's; a later dividend and split (CVX 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        last["capex_name"] = "PLANTED"         # (CVX 2022-2026)
        for k, extra in enumerate(({"eps_normalized": 0.01}, {"eps_normalized": None, "excluded_note": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {y0 + 1 + k}", fy=y0 + 1 + k, q=4, fy_actual={
                "fy": y0 + 1 + k, "fy_label": "FY99", "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
                "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "production_pct": -60.0,
                "production_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                "restates": {y: 0.01 for y in v0["eps_normalized"]}, **extra})   # and restating every earlier year (CVX 2018-2021)
            f["prints"].append(q4)
        v.update(source=last["source"], business_line="PLANTED", normalization="PLANTED", prev_fy_pretax_margin=-50.0,
                 prev_fy_pretax_margin_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_production_pct=-60.0,
                 prev_fy_production_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 pe_window_start="2099-01-01", dividend_annual=9.99, dividend_note="PLANTED", eps_excluded={"2098": "PLANTED"},
                 eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        # the generic plant's second guide carries fields the builder refuses: outlooks only, for the years guided and the cutoff's and next
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
        f["interim_updates"].append({"quarter": "PLANTED", "published": later, "source": last["source"], "quote": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["splits"].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "note": "PLANTED"})
        v["cloud_words"] = "PLANTED"           # a later 10-K's words on cloud, and a later statement of every company matter (CVX 2010-2013)
        for key in dict.fromkeys([m["key"] for m in f.get("company_matters", [])] + ["PLANTED"]):
            f.setdefault("company_matters", []).append({"key": key, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"})
        v.update(why_theme_tail=True, theme_words={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "CRYPTO", "GENAI", "GLP1")}, ev_words="PLANTED",
                 theme_own_words={"CLOUD": ["PLANTED", "PLANTED"], "GENAI": ["PLANTED"] * 3}, fuel_retail_words="PLANTED")   # a later 10-K's reading of the
        # live themes, and its own words on greenhouse-gas regulation (CVX 2014-2017)
        f["events"].append({"id": last["source"], "published": later, "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged",
                            **{k: "PLANTED" for k in ("doc", "heading", "risk_quote", "risk_short", "offering", "offering_short")}})
    if TICKER == "XOM":    # the excluded-year and restatement fields (XOM 2021-2023): a later vintage excluding a year, and the planted
                           # print's full-year actuals excluding its own year and restating every earlier one
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        fa = copy.deepcopy(max((p for p in f["prints"] if "fy_actual" in p and p["published"] < cutoff), key=lambda p: p["published"])["fy_actual"])
        fa.update(fy=2099, fy_label="FY99", eps_normalized=None, excluded_note="PLANTED", normalization_note="PLANTED", revenue_usd_b=0.01,
                  restates={y: 0.01 for y in v["eps_normalized"] if y != "2099"})
        last["fy_actual"] = fa
    for theme in {e["theme"] for e in f["events"] if e["published"] < cutoff}:
        e = copy.deepcopy(max((e for e in f["events"] if e["theme"] == theme and e["published"] < cutoff), key=lambda e: e["published"]))
        e.update(published=later, doc="PLANTED")
        f["events"].append(e)
    # <COST firewall block>
    if TICKER == "COST":   # a later Q4 print with absurd full-year actuals for the year after the latest one before CUTOFF; a later vintage whose
                           # every text and figure the models quote is planted; a later EPS range, sales guide and words for every year guided
                           # before it and for the cutoff's year and the next two; a later dividend rate; a later split (COST 2008-2009)
        rep_y = {int(y) for x in f["history_vintages"] if x["published"] < cutoff for y in x["eps_normalized"]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=max(rep_y) + 1, q=4, fy_actual={
            "fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
            "normalization_note": "PLANTED", "op_margin": -50.0, "op_margin_note": "PLANTED", "pretax_margin": -50.0,
            "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "comps": -60, "warehouses": 1, "tax_rate": 0.99, "tax_note": "PLANTED"})
        f["prints"].append(q4)
        v.update(exchange="PLANTED", business_line="PLANTED", normalization="PLANTED", published_note="PLANTED", fy_label="FY99",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED", prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_comps=-60, prev_fy_warehouses=1, tax_rate=0.99, tax_note="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", cash_b=99.0, debt_b=99.0, fcf_b=99.0, fcf_note="PLANTED",
                 cash_return_text="PLANTED", margin_signal_name="PLANTED")
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]) + k for k in (0, 1, 2)}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2], **GUIDE_PLANT})
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED"}]
        f["splits"].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "note": "PLANTED"})
        v.update(warehouses_basis="PLANTED", theme_reads={k: "PLANTED" for k in ("CLOUD", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")})   # (COST 2010-2013 to 2022-2026) and a later special dividend
        f["special_dividends"] = [d for d in f.get("special_dividends", []) if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "amount": 9.99, "quote": "PLANTED"}]
    # </COST firewall block>
    # <KO firewall block>
    if TICKER == "KO":     # absurd full-year actuals on a later Q4 print; a later vintage whose every text and figure the models quote is
                           # planted; a later outlook sentence for every year; a later dividend rise and suspension with a planted
                           # repurchase text; a later deal; a later split, distribution, listing and change of name (KO 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {max(rep_y) + 1}", fy=max(rep_y) + 1, q=4,
                  fy_actual={"fy": max(rep_y) + 1, "fy_label": "FY99", "eps": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "margin": -50.0, "margin_note": "PLANTED", "check_pretax_margin": -50.0, "check_note": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "sales_growth": -60.0, "volume": -60, "cash_b": 99.0, "fcf_b": 99.0, "fcf_note": "PLANTED",
                             "note": "PLANTED", "basis": "GAAP", "eps_company": 0.01})      # (2010-2013) the GAAP years' fields
        f["prints"].append(q4)
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_margin=-50.0, prev_fy_margin_note="PLANTED", check_pretax_margin=-50.0,
                 check_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_volume=-60,
                 franchise_source="PLANTED", cash_b=99.0, fcf_b=99.0, fcf_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 margin_signal_name="PLANTED", pe_window_start="2099-01-01", why="PLANTED", one_off_test={"2099": "PLANTED"},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, kind="CYCLICAL" if v["kind"] == "DURABLE" else "DURABLE", cloud_note="PLANTED",
                 eps_basis={y: "GAAP" for y in v["eps_normalized"]}, eps_company={y: 0.01 for y in v["eps_normalized"]},
                 eps_company_sources=dict(v["eps_sources"]),
                 theme_notes={t: "PLANTED" for t in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}, recast=False,
                 eps_excluded={"2099": "PLANTED"})      # (2014-2017; EV, CRYPTO and the excluded year 2018-2021; GENAI and GLP1 2022-2026)
        f["events"].append({"id": last["source"], "published": later, "source": last["source"], "theme": "GLP1", "kind": "glp1_company_acknowledged", "doc": "PLANTED",
                            "heading": "PLANTED", "risk_quote": "PLANTED", "risk_short": "PLANTED", "offering": "PLANTED"})      # (2022-2026)
        f["company_names"] = [n for n in f["company_names"] if n["published"] < cutoff] + [
            {"published": later, "effective": later, "company": "PLANTED", "source": last["source"], "quote": "PLANTED"}]
        f["listings"] = [x for x in f["listings"] if x["published"] < cutoff] + [
            {"published": later, "effective": later, "exchange": "PLANTED", "symbol": "PLANTED", "source": last["source"], "note": "PLANTED"}]
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "off_basis": "PLANTED organic", "revenue_guide": [99, 99],
                                "revenue_fx": [-99, -99], **GUIDE_PLANT})      # (2018-2021) a revenue guide
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "rate_source": last["source"], "quarterly": q, "note": "PLANTED", "capital": "PLANTED"}
            for q in (9.99, 0.0)]
        f["deals"] = [x for x in f["deals"] if x["published"] < cutoff] + [
            {"published": later, "source": last["source"], "status": "PLANTED", "text": "PLANTED"}]
        for k in ("splits", "distributions"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "yahoo_factor": 10, "label": "PLANTED", "source": last["source"], "note": "PLANTED"})
    # </KO firewall block>
    # <KMB firewall block>
    if TICKER == "KMB":    # a later vintage whose every text and figure the models quote is planted; later guides of every kind for every
                           # fiscal year guided before CUTOFF and for the cutoff's fiscal year and the next; a later Q4 print with absurd
                           # full-year actuals for the year after the latest vintage; a later dividend and listing (KMB 2008-2009)
        f["guides"] = [g for g in f["guides"] if "kind" in g]      # the generic plant's guide: fields this builder refuses (it is never read)
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin_note="PLANTED",
                 check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", prev_fy_sales_growth=-60.0,
                 fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", why="PLANTED", pe_window_start="2099-01-01",
                 op_margins={y: -50.0 for y in v["eps_normalized"]}, revenue_usd_b={y: 0.01 for y in v["eps_normalized"]},
                 diluted_shares_m={y: 1.0 for y in v["eps_normalized"]}, eps_gaap={y: 0.01 for y in v["eps_normalized"]},
                 fiscal_year_ends={y: f"{y}-12-31" for y in v["eps_normalized"]},
                 **{k: {y: last["source"] for y in v["eps_normalized"]} for k in ("eps_sources", "revenue_sources", "shares_sources")})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            base = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"}
            f["guides"] += [{**base, "kind": "eps", "eps_guide": [0.01, 0.02], "basis": "adjusted", "note": "PLANTED"},
                            {**base, "kind": "eps", "eps_guide": [0.03, 0.04], "basis": "reported"},
                            {**base, "kind": "fy_org", "org_pct": [-99, -98]}, {**base, "kind": "fy_org_words", "why": "PLANTED"},
                            {**base, "kind": "fy_sales", "sales_pct": [-99, -98], "for_base": "PLANTED"},
                            {**base, "kind": "op_words", "why": "PLANTED"}]
            if cutoff > "2018":
                f["guides"].append({**base, "kind": "withdrawn"})      # (KMB 2018-2021) a later withdrawal of every guided year
        y = max(int(k) for x in f["history_vintages"] if x["published"] < cutoff for k in x["eps_normalized"]) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y}", fy=y, q=4, fy_actual=dict(
            fy=y, fy_label="PLANTED", eps=0.01, eps_gaap=0.01, revenue_usd_b=0.01, diluted_shares_m=1.0, margin=-50.0, margin_note="PLANTED",
            pretax_margin=-50.0, pretax_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", sales_growth=-60.0, note="PLANTED",
            rows=["PLANTED"]))
        f["prints"].append(q4)
        f["dividends"].append({"published": later, "quarterly": 99.0, "source": last["source"], "note": "PLANTED"})
        f["listings"].append({"symbol": "PLANTED", "exchange": "PLANTED", "published": later, "effective": later, "source": last["source"],
                              "note": "PLANTED"})
        # (KMB 2014-2017) a later statement of the spin-off, a later distribution, later theme readings, a later range from continuing operations
        v["theme_reads"] = {k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}
        f["spin_off_updates"].append({"published": later, "source": last["source"], "status": "pending", "text": "PLANTED", "doc": "PLANTED"})
        f["distributions"].append({"effective": later, "yahoo_factor": 9.0, "published": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
        f["guides"] += [dict(g, eps_guide=[0.05, 0.06], basis="continuing") for g in f["guides"] if g["doc"] == "PLANTED" and g.get("basis") == "adjusted"]
        # (KMB 2022-2026) later growth-stated, worded and margin guides for every year, later statements of both deals
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}) if cutoff > "2022" else ():
            base = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"}
            f["guides"] += [{**base, "kind": "eps", "eps_guide": [0.01, 0.02], "basis": "adjusted", "eps_growth": [0, 100], "growth_base": 0.01},
                            {**base, "kind": "eps_words", "why": "PLANTED"}, {**base, "kind": "fy_margin", "margin_step_bp": [-9000, -8000]}]
        f.setdefault("deal_updates", []).extend({"deal": d, "status": st, "published": later, "source": last["source"], "doc": "PLANTED", "text": "PLANTED"}
                                                for d, st in (("Kenvue", "completed"), ("joint venture", "completed"), ("PLANTED", "pending")))
    # </KMB firewall block>
    # <CL firewall block>
    if TICKER == "CL":     # absurd full-year actuals (with the year before restated) on the planted print for the year after the latest
                           # vintage before CUTOFF, a later vintage whose every text and figure the models quote is planted, later words
                           # for every guided year, the cutoff's year and the next, and a later dividend rate (CL 2008-2009);
                           # from CL 2010-2013 the CLOUD note, an organic volume and a growth range too, from CL 2014-2017 the theme readings,
                           # from CL 2018-2021 yearly organic and net sales ranges and a later withdrawal of every guided year
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"])
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "op_margin": -50.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                             "sales_growth": -60.0, "organic_growth": -60.0, "normalization_note": "PLANTED", "rows": ["PLANTED"],
                             "prior_eps": {"fy": y0, "eps": 0.01, "was": v0["eps_normalized"][str(y0)], "note": "PLANTED"}}
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_organic_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED", ocf_b=99.0,
                 capex_b=99.0, fcf_b=99.0, fcf_label="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", pe_window_start="2099-01-01", fy_label="FY99", why="PLANTED", cloud_note="PLANTED",
                 theme_reads={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]})
        v["shares_published"]["2099"] = later
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED", "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_words": "PLANTED", "withdrawn": True})
        f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED"})
        f["listings"].append({"published": later, "effective": later, "source": last["source"], "exchange": "PLANTED", "symbol": "PLANTED"})
        if cutoff <= "2013-05-16" and not [x for x in f["splits"] if x["effective"] == "2013-05-16"]:     # a record on the price data's next factor
            f["splits"].append({"effective": "2013-05-16", "ratio": 2, "source": last["source"], "quote": "PLANTED"})
    # </CL firewall block>
    # <KHC firewall block>
    if TICKER == "KHC":    # (retro/README.md, "KHC") first the gate's test (the PSX encoding): in memory, a later history vintage with a
                           # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must
                           # change the gate's result on the dates after it that the real facts refuse. Then the models: on disk, every kind of
                           # fact the builder reads planted after the cutoff with absurd values (a Q4 print with its full year, a vintage that
                           # rewrites every year, dividends, notes of each kind, readings of every theme, and the lists the builder refuses
                           # until encoded), and every price of KHC and the S&P 500 from the cutoff on times 10; every model dated before the
                           # cutoff must rebuild byte for byte with no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_khc
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        khcp, spx = build_khc.trading_days("KHC"), build_khc.trading_days("^GSPC")
        g = lambda d, x: build_khc.gate(d, x, {k: c for k, c in khcp.items() if k <= d})
        whole = {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01, "eps_diluted": 99.99}}
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "source": "PLANTED", "periods": whole})
        before = build_khc.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        after = [d for d in build_khc.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
                 if len(g(d, f0)) == 1 and "EPS" in g(d, f0)[0]]    # refused by the real facts for want of a year of EPS alone
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if not g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} pass")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(ns_m=5.0, ns_prior_m=400.0, gp_m=-99.0, gp_prior_m=99.0, oi_m=-99.0, oi_prior_m=99.0, eps_q=0.01, eps_q_prior=9.99,
                 stated_pct=-99.0, fx_pp=99.0, organic=-99.0, price=-99.0, volume=-99.0)
        f["prints"].append({
            "quarter": "Q4 2099", "fy": 2099, "q": 4, "published": later, "source": last["source"], "release": later, "release_time": "PLANTED",
            "raw": r, "eps_adjusted": 9.99, "eps_adjusted_prior": 0.01, "shares_note": "PLANTED", "next_print": "PLANTED", "weeks_note": "PLANTED",
            "prior_quarter": {"quarter": "PLANTED", "source": last["source"], "volume_pct": -99.0, "organic_pct": -99.0}, **build_khc.derived(r),
            "guide": {"fy": 2100, "eps": None, "none_given": "PLANTED", "organic": [-99.0, 99.0], "organic_quote": "PLANTED",
                      "eps_adjusted": [0.01, 9.99], "eps_adjusted_quote": "PLANTED"},
            "fy_actual": {"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "net_income_m": 9.0, "diluted_shares_m": 1.0,
                          "pretax_margin": -99.0, "tax_rate": 0.99, "sales_growth": -99.0, "one_off_test": {"kept": True}, "excluded": False,
                          "groups": [["PLANTED", 1, -99]],
                          **{k: "PLANTED" for k in ("groups_basis", "revenue_note", "shares_note", "normalization", "note")}}})
        x = copy.deepcopy(f["prints"][-1])     # and a later Q4 print whose year leaves the EPS history, with outlook words
        x.update(quarter="Q4 2098", fy=2098, guide={"fy": 2099, "eps": None, "none_given": "PLANTED", "words": "PLANTED"})
        x["fy_actual"].update(fy=2098, eps=None, eps_gaap=-9.99, one_off_test={"kept": False}, excluded=True, excluded_note="PLANTED")
        f["prints"].insert(-1, x)
        years = tuple(str(y) for y in range(2014, 2027))
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=last["source"], fy_label="FY99", periods=whole, eps_normalized={y: 0.01 for y in years},
                 eps_gaap={y: 0.01 for y in years}, eps_excluded={"2013": "PLANTED"}, also_sources=[last["source"]], revenue_usd_b={y: 0.01 for y in years},
                 diluted_shares_m={y: 1.0 for y in years}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 one_off_tests={y: {"kept": True} for y in years},
                 kind="PLANTED 10-K", **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "words_from", "groups_basis", "fcf_label")},
                 **{k: 99.0 for k in ("prev_fy_pretax_margin", "tax_rate", "fcf_b", "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED", "note": "PLANTED"})
        for kind in sorted(build_khc.NOTE_KINDS):
            f["notes"].append({"published": later, "source": last["source"], "kind": kind, "text": "PLANTED", "quote": "PLANTED"})
        for n in f0["notes"]:      # and a later note that replaces each earlier one
            f["notes"].append({"published": later, "source": last["source"], "kind": n["kind"], "text": "PLANTED", "quote": "PLANTED", "replaces": n["source"]})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "doc": "PLANTED", "reading": "PLANTED",
                                     "risk_quote": "PLANTED", "effect_quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        for eff in (later, "2015-07-06"):     # a move of the listing made public later, even one that says it took effect long before
            f["exchanges"].append({"published": later, "source": last["source"], "effective": eff, "short": "PLANTED", "name": "PLANTED", "quote": "PLANTED"})
        for k in ("guides", "guide_words", "restatements", "events", "company_names"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </KHC firewall block>
    # <TGT firewall block>
    if TICKER == "TGT":    # absurd full-year actuals on the planted print and on later Q4 prints for the years after the history public before
                           # CUTOFF; a later vintage whose every text and figure the models quote is planted; a later guide for the cutoff's
                           # fiscal years; a later split (TGT 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fya = {"fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
               "op_margin": -50.0, "op_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -60.0, "comps_pct": -60.0, "stores": "PLANTED",
               "tax_rate": 0.99, "tax_note": "PLANTED", "net_interest_b": 99.0, "fcf_b": 99.0, "fcf_note": "PLANTED"}
        last["fy_actual"] = {"fy": 2099, **fya}
        for y in (max(rep_y) + 1, max(rep_y) + 2):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 FY{y % 100:02d}", fy=y, q=4, fy_actual={"fy": y, **fya})
            f["prints"].append(q4)
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2],
                                "rev_guide": [-40, -30], **GUIDE_PLANT})
        v.update(business_line="PLANTED", normalization="PLANTED", margin_signal_name="PLANTED", pe_window_start="2099-01-01", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-60.0, prev_fy_comps=-60.0, prev_fy_stores="PLANTED",
                 tax_rate=0.99, tax_note="PLANTED", net_interest_b=99.0, net_interest_note="PLANTED", cash_b=99.0, fcf_b=99.0, fcf_note="PLANTED",
                 dividend_annual=99.0, dividend_note="PLANTED", cash_return_text="PLANTED", capital_quote="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0}, card_business=not v.get("card_business", True),
                 events_from="2099-01-01")        # a later recast 8-K's own field (TGT 2018-2021)
        if v0.get("why_theme_tail"):                # a later 10-K's words on online retailing (TGT 2014-2017)
            f["events"].append({"id": last["source"], "published": later, "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": "PLANTED", "risk_quote": "PLANTED",
                                "risk_short": "PLANTED", "offering": "PLANTED", "offering_short": "PLANTED"})
    # </TGT firewall block>
    # <MO firewall block>
    if TICKER == "MO":     # on every basis the shares have traded on: a later filing whose five-year review restates every year, a later Q4
                           # release for the year after the latest one public before CUTOFF (restating the year before it, and a year on
                           # another basis), later guides of both measures for every guided year and the cutoff's year and the next, a
                           # later dividend; a later spin-off, deal and distorted one-off test (MO 2008-2009)
        bases = ("with_kraft", "with_pmi", "altria")
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff and x["kind"] == "vintage"), key=lambda x: x["published"])
        ys = sorted({y for x in f["history_vintages"] for y in x["eps_normalized"]} | {"2099"})
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later]
        for b_ in bases:
            f["history_vintages"].append({**copy.deepcopy(v0), "published": later, "source": last["source"], "kind": "vintage", "basis": b_,
                                          "fy_label": "FY99", "doc": "PLANTED", "eps_normalized": {y: 0.01 for y in ys},
                                          "revenue_usd_b": {y: 0.01 for y in ys}, "diluted_shares_m": {y: 1.0 for y in ys},
                                          "op_margin": {y: -99.0 for y in ys}, "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED",
                                          "business_quote": "PLANTED", "competition_quote": "PLANTED", "litigation_quote": "PLANTED",
                                          "regulation_quote": "PLANTED", "check_pretax_margin": -50.0, "tax_rate": 0.99, "fcf_b": 999.0,
                                          "fcf_label": "PLANTED", "prev_fy_op_margin": -99.0, "prev_fy_sales_growth": -99.0})
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        fig = {"eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0}
        for k_, b_ in enumerate(bases):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {y0 + 1}", fy=y0 + 1, q=4, basis=b_, published=(dt.date.fromisoformat(later) + dt.timedelta(days=k_)).isoformat(),
                      fy_actual={"fy": y0 + 1, "fy_label": "FY99", "basis": b_, **fig, "restates": {str(y0): fig}, "op_margin": -99.0,
                                 "sales_growth": -99.0, "pretax_margin": -50.0, "tax_rate": 0.99,
                                 "other_basis": {"basis": bases[k_ - 1], "eps_normalized": {str(y0): 0.01, str(y0 + 1): 0.01}, "row": "PLANTED",
                                                 "revenue_usd_b": {str(y0): 0.01, str(y0 + 1): 0.01}, "revenue_note": "PLANTED"}})
            f["prints"].append(q4)
            f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "basis": b_, "kind": "declared", "quote": "PLANTED"})
            for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
                for m_ in ("adjusted", "reported"):
                    f["guides"].append({"published": later, "source": last["source"], "doc": "PLANTED", "fy": y, "basis": b_, "measure": m_,
                                        "eps_guide": [0.01, 0.02], "eps_quote": "PLANTED", "note": "PLANTED"})
        f["distributions"].append({"published": later, "effective": later, "source": last["source"], "name": "PLANTED", "basis_before": "altria",
                                   "basis_after": "with_kraft", "quote": "PLANTED", "yahoo_cash": 99.0, "last_day_with": "PLANTED"})
        # from MO 2018-2021: a later withdrawal of every guided year's range, and a year distorted by charges
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):
            f["guides"].append({"published": later, "source": last["source"], "doc": "PLANTED", "fy": y, "basis": "altria", "measure": "adjusted",
                                "withdrawn": True, "eps_quote": "PLANTED", "note": "PLANTED"})
        f["one_off_tests"].append({"fy": y0, "basis": "altria", "published": later, "source": last["source"], "listed_items_m": 99.0,
                                   "earnings_m": 1.0, "benefit": False, "distorted": True, "words": "PLANTED"})
        for k_ in ("agreed", "completed"):
            f["deals"].append({"published": later, "source": last["source"], "deal": "PLANTED", "kind": k_, "words": "PLANTED", "quote": "PLANTED"})
        for y_ in {2003, y0 - 1, y0}:          # the last two years from MO 2014-2017, which leaves a year distorted by benefits out
            f["one_off_tests"].append({"fy": y_, "basis": "altria", "published": later, "source": last["source"], "listed_items_m": 99.0,
                                       "earnings_m": 1.0, "benefit": True, "distorted": True, "words": "PLANTED"})
        # from MO 2010-2013: a later repurchase program, a later reading of each theme on every vintage, a later revision of every print's EPS
        f.setdefault("buyback_programs", []).append({"published": later, "source": last["source"], "words": "PLANTED", "quote": "PLANTED"})
        for sid in {x["source"] for x in f["history_vintages"]}:
            for th in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
                f.setdefault("theme_reads", []).append({"published": later, "source": sid, "theme": th, "applies": True, "words": "PLANTED"})
        for p in f["prints"]:
            if p["published"] < cutoff and p.get("revised", {"published": later})["published"] >= cutoff:
                p["revised"] = {"published": later, "source": last["source"], "eps_q": 9.99, "quote": "PLANTED"}
    # </MO firewall block>
    # <MDLZ firewall block>
    if TICKER == "MDLZ":   # a later vintage whose every text and figure the models quote is planted; later guides of every kind for every fiscal
                           # year guided before CUTOFF and for the cutoff's year and the next; a later restatement of every year; a later Q4
                           # print with absurd fiscal-year actuals for the year after the latest vintage; a later dividend and listing (MDLZ 2008-2009); a later spin-off, change of
                           # name and deal, and the guides of the EPS the company adjusts (MDLZ 2010-2013); the guides of every kind on the
                           # share's own basis, the adjusted margin guide, a later 10-K's reading of the live themes and a later excluded year (MDLZ 2014-2017); a later withdrawal of the outlook (MDLZ 2018-2021); a later 10-K's
                           # words on weight-loss drugs, which put GLP1 on the watch list (MDLZ 2022-2026)
        f["guides"] = [g for g in f["guides"] if g.get("kind") != "eps" or g["published"] != later]     # the generic plant is replaced below
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", doc="PLANTED", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, gross_margin=1.0, fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED",
                 kind_text="PLANTED", why="PLANTED", pe_window_start="2099-01-01", op_margins={y: -50.0 for y in v["eps_normalized"]},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_gaap={**v["eps_gaap"], "2099": 0.01}, fiscal_year_ends={**v["fiscal_year_ends"], "2099": "2099-12-31"},
                 eps_sources={**v["eps_sources"], "2099": last["source"]}, revenue_sources={**v["revenue_sources"], "2099": last["source"]},
                 shares_sources={**v["shares_sources"], "2099": last["source"]}, cloud_note="PLANTED",
                 theme_reads={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 glp1_acknowledged={"doc": "PLANTED", "heading": "PLANTED", "risk_quote": "PLANTED"},
                 eps_excluded={**v.get("eps_excluded", {}), "2098": {"eps": 99.0, "why": "PLANTED", "row": "PLANTED"}})
        fys = sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        for y in fys:
            base = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED at least"}
            f["guides"] += [{**base, "kind": "eps", "eps_guide": [0.01, 0.02], "ex_items": [0.03, 0.04], "note": "PLANTED"},
                            {**base, "kind": "fy_org", "org_pct": [-99, -98]},
                            {**base, "kind": "eps_bound", "why": "PLANTED", "level": 99.0, "ex_items": 99.0},
                            {**base, "kind": "org_bound", "why": "PLANTED", "level": 99}]
            for bs in ("with_grocery", "snacks"):
                f["guides"] += [{**base, "basis": bs, "kind": "fy_org", "org_pct": [-99, -98]},
                                {**base, "basis": bs, "kind": "op_eps", "why": "PLANTED", "level": [99.0, 99.0]},
                                {**base, "basis": bs, "kind": "op_margin", "why": "PLANTED", "level": [99.0, 99.0], "base": 1.0},
                                {**base, "basis": bs, "kind": "eps", "eps_guide": [0.01, 0.02], "note": "PLANTED"},
                                {**base, "basis": bs, "kind": "eps_bound", "why": "PLANTED", "level": 99.0},
                                {**base, "basis": bs, "kind": "org_bound", "why": "PLANTED", "level": 99},
                                {**base, "basis": bs, "kind": "withdrawn"}]
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        f["restatements"].append({"published": later, "source": last["source"], "eps": {y: 0.01 for y in v0["eps_normalized"]},
                                  "revenue_usd_b": {y: 0.01 for y in v0["revenue_usd_b"]}, "rows": ["PLANTED"], "why": "PLANTED",
                                  "note": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 99.0, "quote": "PLANTED", "note": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 99.0, "basis": "snacks", "quote": "PLANTED", "note": "PLANTED"})
        f["distributions"].append({"published": later, "effective": later, "source": last["source"], "name": "PLANTED", "terms": "PLANTED",
                                   "basis_before": "snacks", "basis_after": "PLANTED", "yahoo_cash": 99.0, "quote": "PLANTED"})
        f["company_names"].append({"published": later, "effective": later, "source": last["source"], "name": "PLANTED"})
        f.setdefault("deals", []).append({"topic": "PLANTED", "published": later, "source": last["source"], "quote": "PLANTED", "text": "PLANTED"})
        f["listings"].append({"published": later, "effective": later, "source": last["source"], "exchange": "PLANTED", "symbol": "PLANTED",
                              "note": "PLANTED"})
        q4 = copy.deepcopy(last)
        fy4 = max(int(y) for y in {**v0["eps_normalized"], **v0.get("eps_excluded", {})}) + 1
        q4.update(quarter=f"Q4 FY{fy4 % 100:02d}", fy=fy4, q=4, published=(dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat())
        q4["fy_actual"] = {"fy": fy4, "fy_label": "FY99", "eps": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                           "margin": -50.0, "margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_note": "PLANTED", "gross_margin": 1.0,
                           "tax_rate": 0.99, "tax_note": "PLANTED", "sales_growth": -60.0, "note": "PLANTED"}
        f["prints"].append(q4)
    # </MDLZ firewall block>
    # <OR firewall block>
    if TICKER == "OR":     # absurd full-year actuals on a later Q4 print for the year after the latest vintage (or annual results) before CUTOFF; a
                           # later vintage whose every figure and text is planted; a later objective, with a sales range and an EPS sentence, for
                           # every year guided and the cutoff's and next; a later dividend and dated note of each kind; a later event and
                           # distribution (OR 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max({int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}) + 1
        acts = dict(prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED", prev_fy_rec_margin=-50.0, prev_fy_sales_growth=-60.0, prev_fy_op_growth=-60.0,
                    prev_fy_eps_growth=-60.0, tax_rate=0.99, tax_note="PLANTED", fcf_label="PLANTED", cf_b=999.0, fcf_b=999.0, net_debt_b=999.0,
                    groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=y0, fy_actual={"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_eur_b": 0.01, "shares_m": 1.0,
                                                            "normalization_note": "PLANTED", **acts})
        f["prints"].append(q4)
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", dividend_annual=9.99, **copy.deepcopy(acts))
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("shares_m", 1.0)):
            w[k] = {y: x for y in v0[k]}
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "translation": "PLANTED",
                                "sales_lfl_pct": [90.0, 95.0], "eps_words": "PLANTED", "eps_translation": "PLANTED"})
        for k in ("sanofi", "ysl", "loyalty", "salon", "brand", "qmed", "magic", "retail", "mail", "buyback",      # the last eight from OR 2010-2013
                  "nestle", "inneov", "antitrust", "sold", "tax"):      # (OR 2014-2017; the last two from OR 2018-2021)
            f["notes"].append({"kind": k, "published": later, "source": last["source"], "text": "PLANTED"})
        for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):      # (CLOUD from OR 2010-2013, EV and CRYPTO from OR 2018-2021, GENAI and GLP1 from OR 2022-2026)
            f.setdefault("theme_reads", []).append({"theme": k, "published": later, "source": last["source"], "applies": False, "text": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        for k in ("events", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
    # </OR firewall block>
    # <HAL firewall block>
    if TICKER == "HAL":    # absurd full-year actuals and restatements of every year on the planted print, a later vintage whose every text and
                           # figure the models quote is planted (a window start and a theme reading too), a later event, guide and name (HAL 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        vt = dict(prev_fy_sales_growth=-60.0, prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                  groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "sales_growth": -60.0,
                             "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                             "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED"}
        last.update(restates={y: {"eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0} for y in v0["eps_normalized"]},
                    restates_note="PLANTED", restates_vintage=vt)
        v.update(vt, company="PLANTED", exchange="PLANTED", symbol="PLANTED", business_line="PLANTED", normalization="PLANTED", why="PLANTED",
                 fy_label="FY99", pe_window_start="2099-01-01",
                 theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        f["guides"].append({"fy": y0 + 1, "published": later, "source": last["source"], "doc": "PLANTED", "display": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
        f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED"})
        # from 2014: a year excluded as a loss, the reported EPS beside the company's figure, a guide for the next quarter's EPS and the display-only notes
        v["eps_excluded"] = {str(y0 + 1): "PLANTED"}
        last["fy_actual"]["eps_reported"], last["quarter_guide"] = -9.99, "PLANTED"
        for r_ in last["restates"].values():
            r_["eps_reported"] = -9.99
        f.setdefault("notes", []).extend({"published": later, "source": last["source"], "topic": t_, "text": "PLANTED", "quote": "PLANTED", "ends": True} for t_ in ("deal", "quarter"))
    # </HAL firewall block>
    # <OXY firewall block>
    if TICKER == "OXY":    # absurd full-year actuals on the planted print and on two later Q4 prints, one of them restating the year before and
                           # one with a loss; a later vintage whose every text and figure the models quote is planted, excluding a year; a
                           # later display-only outlook for every guided year and the cutoff's year and the next (the generic plant's guide
                           # carries fields the builder refuses); later dividend records, split, distribution and change of name (OXY 2008-2009)
                           # and, for 2010-2013, a later cloud reading and later sale and purchase texts; for 2014-2017, later theme
                           # readings and watch-list words, a restated revenue and a distribution's words; for 2018-2021, EV's
                           # and CRYPTO's readings and a chemical outlook for the year; for 2022-2026, GENAI's and GLP1's
                           # readings, a print that recasts every year public and one without chemical net sales
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0["eps_excluded"]]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fya = {"fy_label": "FY99", "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "margin": -50.0, "margin_note": "PLANTED", "tax_rate": 0.99,
               "tax_note": "PLANTED", "sales_growth": -60.0, "prod": 1.0, "prod_pct": -60.0, "chem": 1.0, "chem_pct": -60.0, "cash_b": 99.0,
               "fcf_b": 99.0, "fcf_note": "PLANTED", "note": "PLANTED", "eps_basis": "PLANTED"}
        for k, extra in enumerate(({"eps": 0.01, "restates": {str(max(rep_y)): 0.02}, "restates_revenue": {str(max(rep_y)): 0.01}}, {"eps": -9.99, "eps_excluded": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {max(rep_y) + 1 + k}", fy=max(rep_y) + 1 + k, q=4, fy_actual={"fy": max(rep_y) + 1 + k, **fya, **extra})
            f["prints"].append(q4)
        v.update(business_line="PLANTED", normalization="PLANTED", prev_fy_margin=-50.0, prev_fy_margin_note="PLANTED", tax_rate=0.99,
                 tax_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_prod=1.0, prev_fy_prod_pct=-60.0, prev_fy_chem=1.0,
                 prev_fy_chem_pct=-60.0, franchise_source="PLANTED", cash_b=99.0, fcf_b=99.0, fcf_note="PLANTED", last_eps_basis="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", margin_signal_name="PLANTED", pe_window_start="2099-01-01", why="PLANTED",
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={**v["eps_excluded"], "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"}, note_sources=[last["source"]],
                 kind="DURABLE" if v["kind"] == "CYCLICAL" else "CYCLICAL")
        f["company_names"] = [n for n in f["company_names"] if n["published"] < cutoff] + [
            {"published": later, "effective": later, "company": "PLANTED", "source": last["source"], "quote": "PLANTED"}]
        f["listings"] = [x for x in f["listings"] if x["published"] < cutoff] + [
            {"published": later, "effective": later, "exchange": "PLANTED", "symbol": "PLANTED", "source": last["source"], "note": "PLANTED"}]
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for kind, q in (("production", None), ("production", 4), ("chemical", None), ("chemical", 4)):
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT, "kind": kind, "q": q})
        f["dividends"] = [d for d in f["dividends"] if d["published"] < cutoff] + [
            {"published": later, "source": last["source"], "quarterly": q, "note": "PLANTED", "capital": "PLANTED"} for q in (9.99, 0.0)]
        for k in ("splits", "distributions"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "yahoo_factor": 10, "source": last["source"], "note": "PLANTED",
                         "of": "PLANTED", "why": "PLANTED", "eps_note": "PLANTED"})
        v.update(cloud_words="PLANTED", theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 transition_quote="PLANTED", reserves_words="PLANTED")
        if cutoff >= "2022-01-01":         # after the copies above, so the later Q4 prints keep theirs
            last.update(chem_pct=None, also_sources=[last["source"]], recast={"eps": {str(y): 0.01 for y in rep_y}, "eps_basis": "PLANTED", "note": "PLANTED"})
            last["raw"].update(chem_m=None, chem_prior_m=None)
        f["deals"] = [d for d in f.get("deals", []) if d["published"] < cutoff] + [{"published": later, "source": last["source"], "text": "PLANTED"}]
    # </OXY firewall block>
    # <VLO firewall block>
    if TICKER == "VLO":    # a later Q4 print with absurd full-year actuals restating every earlier year; a 10-Q changing the figures of the last print
                           # before the cutoff; a later vintage whose every text and figure the models quote is planted; a later interim update, a later
                           # statement of every company matter, a later dividend and split; no guide (the builder refuses one) (VLO 2008-2009); a
                           # later vintage excluding other years, its cloud words, and a later distribution (VLO 2010-2013); its words on the
                           # live themes and on climate rules (VLO 2014-2017); its words on investors, on electric vehicles and on who owns the outlets (VLO 2018-2021);
                           # on lenders, artificial intelligence and obesity drugs (VLO 2022-2026)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in {**v0["eps_normalized"], **v0.get("eps_excluded", {})}] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        last.pop("restated", None)
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0 + 1}", fy=y0 + 1, q=4, fy_actual={
            "fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
            "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "throughput_pct": -60.0, "throughput_note": "PLANTED",
            "tax_rate": 0.99, "tax_note": "PLANTED", "excluded_note": "PLANTED", "restates": {y: 0.01 for y in v0["eps_normalized"]}})
        f["prints"].append(q4)
        f["guides"] = []
        lp = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
        if not lp.get("restated") or lp["restated"]["published"] >= cutoff:
            lp["restated"] = {"published": later, "source": last["source"], "raw": {"pretax_m": -99999.0}, "pretax_margin": -99.0, "pretax_margin_bp": -99999.0,
                              "eps_q": -99.0, "pretax_margin_note": "PLANTED", "eps_note": "PLANTED"}
        v.update(source=last["source"], business_line="PLANTED", normalization="PLANTED", prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED",
                 prev_fy_sales_growth=-60.0, prev_fy_throughput_pct=-60.0, prev_fy_throughput_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 margin_signal_name="PLANTED", pe_window_start="2099-01-01", dividend_annual=9.99, dividend_note="PLANTED",
                 eps_published={y: later for y in v["eps_normalized"]}, shares_published={y: later for y in v["diluted_shares_m"]},
                 revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01}, diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 eps_excluded={"2003": "PLANTED", "2010": "PLANTED"}, cloud_words="PLANTED", why_theme_tail=True,
                 theme_words={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "CRYPTO", "GENAI", "GLP1")}, transition_quote="PLANTED", paris_quote="PLANTED",
                 theme_mentions={"CLOUD": "PLANTED", "GENAI": "PLANTED"}, lenders_quote="PLANTED", sentiment_quote="PLANTED", outlet_quote="PLANTED", ev_quote="PLANTED", ev_order_quote="PLANTED")
        f["interim_updates"].append({"quarter": "PLANTED", "published": later, "source": last["source"], "quote": "PLANTED"})
        for key in dict.fromkeys([m["key"] for m in f["company_matters"]] + ["PLANTED"]):
            f["company_matters"].append({"key": key, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["splits"].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "note": "PLANTED"})
        f.setdefault("distributions", []).append({"published": later, "effective": later, "source": last["source"], "yahoo_factor": 10.0, "of": "PLANTED",
                                                  "business_line": "PLANTED", "why": "PLANTED"})
    # </VLO firewall block>
    # <MPC firewall block>
    if TICKER == "MPC":    # (retro/README.md, "MPC") first the gate's test (the PSX encoding): in memory, a later history vintage with a
                           # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must
                           # change the gate's result on the dates after it that the real facts refuse. Then the models: on disk, every kind of
                           # fact the builder reads planted after the cutoff with absurd values (a Q4 print with its full year and a
                           # restatement of every earlier year, a vintage with an excluded year, a dividend, a repurchase program, deals and
                           # the closing of every real one, a 7-for-1 split, theme readings, and the lists the builder refuses until encoded), and every price
                           # of MPC and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild byte for
                           # byte with no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_mpc
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        mpcp, spx = build_mpc.trading_days("MPC"), build_mpc.trading_days("^GSPC")
        g = lambda d, x: build_mpc.gate(d, x, {k: c for k, c in mpcp.items() if k <= d})
        whole = {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01, "net_income_m": 99.99,
                          "eps_diluted": 99.99, "eps_pro_forma": None}}
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "source": "PLANTED", "periods": whole})
        before = build_mpc.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        after = [d for d in build_mpc.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
                 if g(d, f0)]                                       # the dates the real facts refuse
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if g(d, f0) != g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} changed")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(ns_m=5.0, ns_prior_m=400.0, pti_m=-99.0, pti_prior_m=99.0, eps_q=0.01, eps_q_prior=9.99)
        years = sorted({y for v in f0["history_vintages"] for y in v["eps_gaap"]})
        f["prints"].append({
            "quarter": "Q4 2099", "fy": 2099, "q": 4, "published": later, "source": last["source"], "release": later,
            "release_time": "PLANTED (before the open)", "raw": r, "eps_adjusted": 9.99, "shares_note": "PLANTED", "next_print": "PLANTED",
            "production_note": "PLANTED", "items_note": "PLANTED", "midstream": True, "prior_quarter": {"quarter": "PLANTED", "thru_pct": -99.0}, **build_mpc.derived(r),
            "guide": {"fy": 2100, "eps": None, "none_given": "PLANTED", "shown_only": "PLANTED"},
            "fy_actual": {"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "revenue_prior_m": 2.0, "net_income_m": 9.0,
                          "diluted_shares_m": 1.0, "pretax_margin": -99.0, "tax_rate": 0.99, "sales_growth": -99.0,
                          "one_off_test": {"kept": True}, "excluded": False, "restates_eps": {y: 0.01 for y in years},
                          "restates_revenue_usd_b": {y: 0.01 for y in years}, "note": "PLANTED", "revenue_note": "PLANTED",
                          "shares_note": "PLANTED"}})
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=last["source"], fy_label="FY99", periods=whole, eps_normalized={y: 0.01 for y in years[1:]},
                 eps_gaap={y: 0.01 for y in years}, eps_excluded={years[0]: "PLANTED"}, also_sources=[], revenue_usd_b={y: 0.01 for y in years},
                 diluted_shares_m={"2011": 1.0, "2012": 900.0}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 one_off_tests={y: {"kept": y != years[0]} for y in years},
                 **{k: "PLANTED" for k in ("kind", "normalization", "revenue_note", "shares_note", "words_from", "energy_quote", "groups_basis",
                                            "fcf_label")},
                 **{k: -99.0 for k in ("prev_fy_pretax_margin", "tax_rate", "fcf_b", "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED", "note": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        f["deals"].append({"published": later, "source": last["source"], "deal": "PLANTED", "status": "agreed", "quote": "PLANTED"})
        for deal in sorted({x["deal"] for x in f0["deals"]}):
            f["deals"].append({"published": later, "source": last["source"], "deal": deal, "status": "closed", "quote": "PLANTED"})
        for deal in sorted({x["deal"] for x in f0["deals"]}):           # and a plan that takes the place of every real one
            f["deals"].append({"published": later, "source": last["source"], "deal": "PLANTED PLAN", "status": "planned", "replaces": deal,
                               "quote": "PLANTED"})
        f["splits"].append({"published": later, "source": last["source"], "ratio": 7, "effective": later, "quote": "PLANTED"})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"],
                                     **{k: "PLANTED" for k in ("reading", "doc", "refining_quote", "transition_quote", "ev_quote")}})
        for k in ("guides", "guide_words", "restatements", "events", "company_names"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </MPC firewall block>
    # <ENI firewall block>
    if TICKER == "ENI":    # a later Q4 print with absurd full-year actuals for the year after the latest one public before the cutoff; a later
                           # vintage whose every text and figure the models quote is planted; a later production outlook for every year guided and
                           # for the cutoff's and the next; a later dividend, event and split (ENI 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [int(y) for y in v0.get("eps_excluded", {})] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0 + 1}", fy=y0 + 1, q=4, fy_actual={
            "fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_eur_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
            "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "production_pct": -60.0, "production_note": "PLANTED",
            "tax_rate": 0.99, "tax_note": "PLANTED"})
        f["prints"].append(q4)
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, source=last["source"], sources=[last["source"]], pe_window_start="2099-01-01", prev_fy_pretax_margin=-50.0,
                 prev_fy_sales_growth=-60.0, prev_fy_production_pct=-60.0, tax_rate=0.99, fcf_b=99.0, cash_b=99.0, dividend_annual=9.99,
                 groups=[["PLANTED", 1, -99]], **{k: {y: 0.01 for y in v0[k]} for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m")})
        for k in ("eps_excluded", "theme_words"):          # a later vintage's reasons for excluded years and its theme words (ENI 2014-2017)
            if k in w:
                w[k] = {y: "PLANTED" for y in w[k]}
        if "transition" in w:
            w["transition"] = {"doc": "PLANTED", "risk_quote": "PLANTED", "more": "PLANTED", "sector": "PLANTED"}
        if "ev" in w:                                      # and its reading of EV (ENI 2018-2021; its cloud quotation is planted as a string)
            w["ev"] = {"doc": "PLANTED", "risk_quote": "PLANTED", "stations": "PLANTED"}
        if "cloud_uses" in w:                              # and its count of the word cloud (ENI 2022-2026)
            w["cloud_uses"] = 99
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]      # the generic plant's guides carry fields the builder refuses
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
        f["dividends"].append({"published": later, "source": last["source"], "annual": 9.99, "note": "PLANTED"})
        for k in ("events", "splits"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
        if "recasts" in f:         # a later restatement of the latest year and a later statement of every matter (ENI 2010-2013)
            f["recasts"].append({"fy": y0, "published": later, "source": last["source"], "eps_normalized": 0.01, "revenue_eur_b": 0.01, "normalization_note": "PLANTED",
                                 "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "eps_basis": "PLANTED"})
            for k in sorted({m["key"] for m in f["company_matters"]}):
                f["company_matters"].append({"key": k, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"})
    # </ENI firewall block>
    # <SHEL firewall block>
    if TICKER == "SHEL":   # absurd full-year actuals on two later Q4 prints, one restating every earlier year and one whose year is excluded; a
                           # later vintage whose every text and figure the models quote is planted, name and symbol included; a later production
                           # outlook for every year from the cutoff's; a later dividend and split (SHEL 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        last["capex_name"] = "PLANTED"
        last.pop("corrected", None)                # a planted print carries no correction of the print it was copied from (Q4 2014)
        for k, extra in enumerate(({"eps_normalized": 0.01}, {"eps_normalized": None, "excluded_note": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {y0 + 1 + k}", fy=y0 + 1 + k, q=4, fy_actual={
                "fy": y0 + 1 + k, "fy_label": "FY99", "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
                "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "production_pct": -60.0,
                "production_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                "restates": {y: 0.01 for y in v0["eps_normalized"]}, **extra})
            f["prints"].append(q4)
        v.update(source=last["source"], company="PLANTED", exchange="PLANTED", listed_symbol="PLANTED", kind="PLANTED", business_line="PLANTED",
                 normalization="PLANTED", prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_sales_growth=-60.0,
                 prev_fy_production_pct=-60.0, prev_fy_production_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", fcf_b=99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 margin_signal_name="PLANTED", pe_window_start="2099-01-01", dividend_annual=9.99, dividend_note="PLANTED", dividend_published=later,
                 eps_excluded={"2098": "PLANTED"}, revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0})
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["splits"].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "note": "PLANTED"})
        # SHEL 2010-2013: a later statement of every company matter known before the cutoff, and a new one
        for k in sorted({m["key"] for m in f.get("company_matters", [])}) + ["PLANTED"]:
            f.setdefault("company_matters", []).append({"key": k, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"})
        # SHEL 2014-2017: a later correction of every print known before the cutoff, a later report's words on the energy transition, and theme texts
        v.update(why="PLANTED", why_theme_tail=True, theme_doc="PLANTED", theme_words={k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "CRYPTO", "GENAI", "GLP1")},
                 theme_own_words={"ECOMMERCE": ["PLANTED"] * 3})
        for p in f["prints"]:
            if p["published"] < cutoff:
                p["corrected"] = [c for c in p.get("corrected", []) if c["published"] < cutoff] + [
                    {"published": later, "source": last["source"], "eps_q": 0.01, "eps_note": "PLANTED", "sales_note": "PLANTED",
                     **({"fy_actual": {"eps_normalized": 0.01, "normalization_note": "PLANTED"}} if p.get("fy_actual") else {})}]
        f["events"].append({"published": later, "source": last["source"], "doc": "PLANTED", "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged",
                            **{k: "PLANTED" for k in ("heading", "risk_quote", "risk_short", "offering", "offering_short", "pricing_words")}})
        f["events"].append({"published": later, "source": last["source"], "doc": "PLANTED", "theme": "EV", "kind": "ev_company_acknowledged",
                            "ev_quote": "PLANTED", "retail_quote": "PLANTED", "ev_lead": "PLANTED"})          # and its words on electric vehicles (SHEL 2018-2021)
        # SHEL 2022-2026: a later name and a later listing
        f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED", "quote": "PLANTED"})
        f["listings"].append({"published": later, "effective": later, "source": last["source"], "symbol_source": last["source"], "exchange": "PLANTED", "symbol": "PLANTED",
                              "quote": "PLANTED", "symbol_quote": "PLANTED"})
    # </SHEL firewall block>
    # <NOT firewall block>
    if TICKER == "NOT":    # (the AZN block) absurd full-year actuals on the planted print, for the year after the latest vintage (or Q4
                           # print) before CUTOFF, with a restatement of every year of that vintage's history; a later Q4 print; a later vintage
                           # with planted figures, texts and window start; a later year's dividend; later words for every guided year (NOT 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]}
        rep_y |= {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "gross_margin": 1.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "us_pct": -60.0, "intl_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["restates"] = {y: {"eps_normalized": 0.02, "revenue_usd_b": 0.02} for y in v0["eps_normalized"]}
        last["restates_note"] = "PLANTED"
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(pe_window_start="2098-01-01", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", why="PLANTED",
                 normalization="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", fcf_b=999.0, fcf_note="PLANTED",
                 cash_b=999.0, cash_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", business_line="PLANTED", listed_symbol="PLANTED",
                 theme_reads={k: {"in_scope": False, "acknowledged": False, "reading": "PLANTED"}
                              for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")})
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**last["fy_actual"], "fy": 2098, "fy_label": "FY98"}
        f["prints"].append(q4)
        for d in f["dividends"]:
            d.setdefault("annual", 9.99)               # the generic planted dividend carries the 'quarterly' key only
        f["dividends"].append({"published": later, "source": last["source"], "annual": 9.99, "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            for n in (1, 2):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=n)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", "words": "PLANTED"})
            # (NOT 2010-2013) a later sales guide in numbers, words that withdraw it, and another guide in numbers after them
            for n, extra in ((3, {"rev_lc_pct": [0.0, 0.0], "rev_quote": "in line with PLANTED"}), (4, {"rev_withdrawn": "PLANTED"}),
                             (5, {"rev_lc_pct": [0.0, 0.0], "rev_quote": "in line with PLANTED"})):
                f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=n)).isoformat(),
                                    "source": last["source"], "doc": "PLANTED", "words": "PLANTED", **extra})
        last.update(lc_term="PLANTED currencies", note="PLANTED")
        v["geo_suffix"] = "PLANTED"
        # (NOT 2018-2021) a later distribution whose factor is not in the price data: read before its day, it stops the builder
        f["distributions"].append({"published": later, "effective": later, "yahoo_factor": 9.99, "yahoo_ratio": [999, 100], "source": last["source"],
                                   "kind": "spin-off", "of": "PLANTED", "business_line": "PLANTED",
                                   "note": "PLANTED", "eps_note": "PLANTED", "groups_note": "PLANTED"})
    # </NOT firewall block>
    # <RHO firewall block>
    if TICKER == "RHO":    # a later vintage whose every figure and text is planted; a later outlook for every year guided and the cutoff's and next; a
                           # later dividend and dated note of each kind; a later print that was not reached; a later event and distribution (RHO 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", dividend_annual=9.99, prev_fy_op_margin=-50.0, prev_fy_rec_margin=-50.0,
                 prev_fy_sales_growth=-60.0, prev_fy_op_growth=-60.0, prev_fy_eps_growth=-60.0, tax_rate=0.99, cf_b=999.0, fcf_b=999.0, net_debt_b=999.0,
                 groups=[["PLANTED", 1, -99]])
        for k, x in (("eps_normalized", 0.01), ("revenue_chf_b", 0.01), ("shares_m", 1.0)):
            w[k] = {y: x for y in v0[k]}
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED"})
        for k in ("results", "genentech", "ventana", "tamiflu", "programme", "illumina", "intermune", "foundation", "biosimilars", "ignyta", "taxreform", "flatiron", "spark", "covid", "genmark", "novartis",
                  "telavant", "carmot", "lumiradx", "poseida", "zealand", "usinvest", "certificates", "bio89", "pathai"):      # (the last nine from RHO 2022-2026)
            f["notes"].append({"kind": k, "published": later, "source": last["source"], "text": "PLANTED"})
        for t in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):      # a later reading of the themes (RHO 2010-2021; the last two from RHO 2022-2026)
            f.setdefault("theme_reads", []).append({"theme": t, "published": later, "source": last["source"], "applies": True, "text": "PLANTED", "searched": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        f["unreached_prints"].append({"quarter": "Q2 2098", "published": later, "what": "PLANTED", "evidence": "PLANTED"})
        f.setdefault("nonvoting_names", []).append({"published": later, "source": last["source"], "symbol": "PLANTED", "text": "PLANTED"})      # (RHO 2022-2026)
        for k in ("events", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
    # </RHO firewall block>
    # <TSLA firewall block>
    if TICKER == "TSLA":   # (retro/README.md, "TSLA") first the gate's test (the MRNA encoding): in memory, a later 10-K vintage, a later Q4 release's
                           # year, a later interim, listing, name and no-dividend statement; every weekly date before CUTOFF must keep its exact
                           # refusal or pass, and the planted vintage (its years positive where the real facts refuse the dates after it, losses
                           # where they pass them) must change the gate's result on every date after it until a real vintage or Q4 year replaces
                           # it. Then the models (the KHC encoding): on disk, every kind of fact the builder reads planted after the cutoff with
                           # absurd values, and every price of TSLA and the S&P 500 from the cutoff on times 10; every model dated before the
                           # cutoff must rebuild byte for byte with no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_tsla
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        tsla, spx = build_tsla.trading_days("TSLA"), build_tsla.trading_days("^GSPC")
        g = lambda d, x: build_tsla.gate(d, x, {k: c for k, c in tsla.items() if k <= d})
        probe = [d for d in sorted(spx) if d >= later][:1]
        sign = -1 if probe and not g(probe[0], f0) else 1
        yr = lambda y: {"issuer": "PLANTED", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": 0.01, "eps_diluted": 99.99 * sign,
                        "diluted_shares_m": 1.0, "eps_non_gaap": 99.99}
        vs = [v for v in f0["history_vintages"] if v["published"] <= later]
        years = {k: yr(k) for k in (vs[-1]["periods"] if vs else {}) if k.isdigit()} | \
            {str(a["fy"]): yr(a["fy"]) for a in f0["q4_actuals"] if a["published"] <= later}
        at = len(vs)                                   # the sheet's vintages are in publication order
        f1["history_vintages"].insert(at, {"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY2099", "periods": {**years, "2099": yr(2099)}})
        f1["q4_actuals"].append({"published": later, "source": "PLANTED", "fy": 2098, "period": yr(2098)})
        f1["interims"].append({"published": later, "source": "PLANTED", "fy": 2097, "q": 3, "months": 9, "quarter_eps_diluted": 99.99,
                               "ytd_eps_diluted": 99.99, "prior_ytd_eps_diluted": -99.99})
        f1["listings"].append({"published": later, "source": "PLANTED", "kind": "listing", "quote": "PLANTED"})
        f1["company_names"].append({"published": later, "source": "PLANTED", "name": "PLANTED"})
        f1["no_dividend"].append({"published": later, "source": "PLANTED", "quote": "PLANTED"})
        before = build_tsla.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        nxt = min([v["published"] for v in f0["history_vintages"] + f0["q4_actuals"] if v["published"] > later] + ["9999-12-31"])
        after = [d for d in build_tsla.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx) if d < nxt]
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if g(d, f0) != g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals or passes changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} dates after {later} changed")
        gate_bad = bool(gchanged) or not after or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        src = f0["prints"][0]["source"]
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(rev_m=5.0, rev_prior_m=400.0, auto_cost_m=9.0, op_m=-99.0, eps_q=0.01, eps_q_prior=9.99, deliveries=1, deliveries_prior=99)
        fa = copy.deepcopy(f0["prints"][0]["fy_actual"])
        fa.update(fy=2099, eps_gaap=99.99, revenue_m=1.0, revenue_prior_m=99.0, op_m=-99.0, pretax_m=1.0, tax_m=0.99, diluted_shares_m=1.0,
                  groups_m=[["PLANTED", 1, 99]])
        for q4 in (True, False):
            y = 2099 if q4 else int(cutoff[:4])        # a later Q4 print with its year, and a later print of the cutoff's own year
            f["prints"].append({"quarter": f"Q{4 if q4 else 3} {y}", "fy": y, "q": 4 if q4 else 3, "published": later, "source": src, "release": later,
                                "release_time": "PLANTED", "raw": dict(r), **build_tsla.derived(r), "asp_quote": "PLANTED", "revenue_quote": "PLANTED",
                                "asp_text": "PLANTED", "non_gaap_text": "PLANTED", "cash_label": "PLANTED", "quarter_note": "PLANTED",
                                "next_print": "PLANTED", "prior_quarter": {"quarter": "PLANTED", "source": src, "sales_pct": -99.0},
                                **({"fy_actual": fa} if q4 else {})})
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=src, fy_label="FY2099", periods={**years, "2099": yr(2099)}, eps_normalized={"2020": 0.01, "2099": 0.01},
                 revenue_usd_b={"2020": 0.01, "2099": 0.01}, diluted_shares_m={"2020": 1.0, "2099": 1.0}, groups=[["PLANTED", 1, -99]],
                 words={k: "PLANTED" for k in v["words"]},
                 **{k: "PLANTED" for k in ("normalization", "no_dividend_quote", "groups_basis", "history_start_note")},
                 **{k: -99.0 for k in ("prev_fy_op_margin", "prev_fy_sales_growth", "check_pretax_margin", "tax_rate")})
        f["history_vintages"].append(v)
        for y in {int(cutoff[:4]), 2021, 2099}:
            for about in ("deliveries", "margin", "capex"):
                f["guides"].append({"published": later, "source": src, "fy": y, "quote": "PLANTED", "field": False, "about": about, "why": "PLANTED"})
            f["guides"].append({"published": later, "source": src, "fy": y, "quote": "PLANTED", "field": True, "about": "revenue", "usd_b": [0.1, 0.2],
                                "why": "PLANTED"})
        f["deliveries"].append({"published": later, "source": src, "quarter": "Q4 2099", "fy": 2099, "q": 4, "production": 1, "deliveries": 1,
                                "quote": "PLANTED", "note": "PLANTED"})
        for d in [f0["splits"][0]["effective"], "2020-09-01", later]:    # a later split, even one that says it took effect long before
            f["splits"].append({"published": later, "source": src, "effective": d, "ratio": 10, "label": "PLANTED", "quote": "PLANTED"})
        for k in ("company_names", "listings", "no_dividend", "dividends", "non_gaap_basis"):
            f[k].append({"published": later, "source": src, "name": "PLANTED", "kind": "PLANTED", "quote": "PLANTED", "quarterly": 9.99})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </TSLA firewall block>
    # <HD firewall block>
    if TICKER == "HD":     # absurd full-year actuals on the planted print and on later Q4 prints for the years after the history public before
                           # CUTOFF, each restating the year before it; a later vintage whose every text and figure the models quote is planted;
                           # later guides for the cutoff's fiscal years; a later split (HD 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fya = {"fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
               "op_margin": -50.0, "op_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -60.0, "comps_pct": -60.0, "stores": "PLANTED",
               "tax_rate": 0.99, "tax_note": "PLANTED", "net_interest_b": 99.0}
        last["fy_actual"] = {"fy": 2099, **fya}
        for y in (max(rep_y) + 1, max(rep_y) + 2):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 FY{y % 100:02d}", fy=y, q=4, fy_actual={"fy": y, **fya}, restates={str(y - 1): {"eps_normalized": 0.01, "revenue_usd_b": 0.01}},
                      restates_note="PLANTED")
            f["prints"].append(q4)
        for y in (max(rep_y), max(rep_y) + 1, max(rep_y) + 2):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2],
                                "rev_guide": [-40, -30], **GUIDE_PLANT})
        v.update(business_line="PLANTED", normalization="PLANTED", margin_signal_name="PLANTED", pe_window_start="2099-01-01", prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-60.0, prev_fy_comps=-60.0, prev_fy_stores="PLANTED",
                 tax_rate=0.99, tax_note="PLANTED", net_interest_b=99.0, net_interest_note="PLANTED", fcf_b=99.0, fcf_note="PLANTED", fcf_label="PLANTED",
                 dividend_annual=99.0, dividend_note="PLANTED", cash_return_text="PLANTED", capital_quote="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", exchange="PLANTED", revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]},
                 diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]}, events_from="2099-01-01")      # a later recast 8-K's own field (HD 2014-2017)
        if v0.get("why_theme_tail"):               # a later 10-K's words on online retailers (HD 2014-2017)
            f["events"].append({"id": last["source"], "published": later, "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": "PLANTED", "risk_quote": "PLANTED",
                                "risk_short": "PLANTED", "offering": "PLANTED", "offering_short": "PLANTED"})
    # </HD firewall block>
    # <MCD firewall block>
    if TICKER == "MCD":    # absurd full-year actuals and a restatement of every earlier year on the planted print and on a later Q4 print; a later vintage whose
                           # every text and figure the models quote is planted; a later outlook, words on a quarter, dividend, event and split (MCD 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
                             "op_margin": -50.0, "op_margin_note": "PLANTED", "sales_growth": -60.0, "comps_pct": -60.0, "restaurants": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "net_interest_b": 99.0, "restates_note": "PLANTED",
                             "restates": {y: {"eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0} for y in v0["eps_normalized"]}}
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=y0 + 1, q=4)
        f["prints"].append(q4)
        v.update(exchange="PLANTED", business_line="PLANTED", normalization="PLANTED", published_note="PLANTED", fy_label="FY99", why="PLANTED",
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]}, prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_comps=-60.0, prev_fy_restaurants="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 net_interest_b=99.0, net_interest_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", debt_b=99.0, equity_b=99.0, fcf_b=-99.0,
                 fcf_label="PLANTED", fcf_note="PLANTED")
        for y in (y0, y0 + 1, y0 + 2):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02], "op_margin_guide_pct": [99.0, 99.0], "margin_quote": "PLANTED", "margin_note": "PLANTED", "words": "PLANTED", "no_figure": "PLANTED"})
        f["quarter_words"].append({"quarter": "PLANTED", "q": 4, "fy": 2098, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "kind": "PLANTED", "theme": "OFFSHORE", "doc": "PLANTED"})
        f.setdefault("theme_events", []).append({"published": later, "source": last["source"], "kind": "glp1_company_acknowledged", "theme": "GLP1", "doc": "PLANTED", "heading": "PLANTED", "risk_quote": "PLANTED"})     # (MCD 2022-2026)
    # </MCD firewall block>
    # <ABNB firewall block>
    if TICKER == "ABNB":   # (retro/README.md, "ABNB") first the gate's test (the KHC encoding): in memory, a later history vintage with a
                           # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must
                           # change the gate's result on the dates after it that the real facts refuse. Then the models: on disk, every kind of
                           # fact the builder reads planted after the cutoff with absurd values (two Q4 prints with their full years, one of them
                           # excluded, with a next-quarter guide, a vintage that rewrites every year, a no-dividend statement, a repurchase
                           # program, notes, readings of every theme, and the lists the builder refuses until encoded), and every price of ABNB
                           # and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild byte for byte with
                           # no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_abnb
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        abnbp, spx = build_abnb.trading_days("ABNB"), build_abnb.trading_days("^GSPC")
        g = lambda d, x: build_abnb.gate(d, x, {k: c for k, c in abnbp.items() if k <= d})
        whole = {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01, "eps_diluted": 99.99}}
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "source": "PLANTED", "periods": whole})
        before = build_abnb.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        after = [d for d in build_abnb.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
                 if len(g(d, f0)) == 1 and "EPS" in g(d, f0)[0]]    # refused by the real facts for want of a year of EPS alone
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if not g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} pass")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(rev_m=5.0, rev_prior_m=400.0, cor_m=99.0, cor_prior_m=1.0, oi_m=-99.0, oi_prior_m=99.0, eps_q=0.01, eps_q_prior=9.99,
                 nights_m=0.1, nights_prior_m=99.9, adr=1.11, adr_prior=999.99, cash_m=99999.0, ttm_fcf_m=99999.0)
        words = {k: "PLANTED" for k in ("revenue_note", "shares_note", "normalization", "note")}
        f["prints"].append({
            "quarter": "Q4 2099", "fy": 2099, "q": 4, "published": later, "source": last["source"], "release": later, "release_time": "PLANTED",
            "raw": r, "shares_note": "PLANTED", "next_print": "PLANTED", "nights_name": "PLANTED", **build_abnb.derived(r),
            "prior_quarter": {"quarter": "PLANTED", "source": last["source"], "nights_pct": -99.0},
            "guide": {"fy": 2100, "eps": None, "none_given": "PLANTED", "period": "PLANTED", "revenue_usd_b": [0.01, 0.02], "growth_stated": [-99, -98],
                      "growth_ex_fx": [98, 99], "fx_points": None, "growth": [98, 99], "fx_words": "PLANTED", "quote": "PLANTED",
                      "margin_quote": "PLANTED", "year_quote": "PLANTED"},
            "fy_actual": {"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "net_income_m": 9.0, "diluted_shares_m": 1.0,
                          "pretax_margin": -99.0, "tax_rate": 0.99, "revenue_growth": -99.0, "one_off_test": {"kept": True}, "excluded": False, **words}})
        x = copy.deepcopy(f["prints"][-1])     # and a later Q4 print whose year leaves the EPS history, its guide with currency points
        x.update(quarter="Q4 2098", fy=2098)
        x["guide"].update(fy=2099, growth_ex_fx=None, fx_points=9, growth=[-108, -107])
        x["fy_actual"].update(fy=2098, eps=None, eps_gaap=-9.99, one_off_test={"kept": False}, excluded=True, excluded_note="PLANTED")
        f["prints"].insert(-1, x)
        f["q4_losses"].append({"fy": 2099, "eps": -99.99, "published": later, "source": "PLANTED"})
        years = tuple(str(y) for y in range(2020, 2027))
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=last["source"], fy_label="FY99", periods=whole, eps_normalized={y: 0.01 for y in years},
                 eps_gaap={y: 0.01 for y in years}, eps_excluded={"2019": "PLANTED"}, revenue_usd_b={y: 0.01 for y in years},
                 diluted_shares_m={y: 1.0 for y in years}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 one_off_tests={y: {"kept": True} for y in years},
                 kind="PLANTED 10-K", **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "words_from", "groups_basis")},
                 **{k: 99.0 for k in ("prev_fy_pretax_margin", "tax_rate", "prev_fy_revenue_growth")})
        f["history_vintages"].append(v)
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        for kind in sorted(build_abnb.NOTE_KINDS):
            f["notes"].append({"published": later, "source": last["source"], "kind": kind, "text": "PLANTED", "quote": "PLANTED"})
        for n in f0["notes"]:      # and a later note that replaces each earlier one
            f["notes"].append({"published": later, "source": last["source"], "kind": n["kind"], "text": "PLANTED", "quote": "PLANTED", "replaces": n["source"]})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "doc": "PLANTED", "reading": "PLANTED",
                                     "risk_quote": "PLANTED", "effect_quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        for k in ("guides", "guide_words", "restatements", "events", "company_names", "dividends"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </ABNB firewall block>
    # <AMZN firewall block>
    if TICKER == "AMZN":   # a later guide for every quarter and fiscal year guided before CUTOFF (the latest guide wins) with absurd values;
                           # absurd full-year actuals on the planted print for the year after the latest vintage (or Q4 print) before
                           # CUTOFF; a later vintage excluding a year, with every text and figure the models quote planted
        for g in [g for g in f["guides"] if g["published"] < cutoff and g.get("doc") != "PLANTED"]:
            x = {**copy.deepcopy(g), "published": later, "doc": "PLANTED", "note": "PLANTED", "op_income_m": [-99, -98],
                 "op_income_quote": "PLANTED"}
            if g.get("level_stated"):
                x.update(level_m=[0.5, 0.6], yoy_pct=[-99.9, -99.9], quote="PLANTED", prior_label="PLANTED", prior_sales_m=500.0,
                         prior_row="PLANTED", fx_bp=9999.0, fx_quote="PLANTED", yoy_lc_pct=[-199.9, -199.9])
            else:
                x.update(rev_guide_usd_b=[0.1, 0.2], rev_quote="PLANTED")
            f["guides"].append(x)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        q4s = [p for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff]
        y0 = max([int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]] + [p["fy_actual"]["fy"] for p in q4s]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
                             "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99,
                             "tax_note": "PLANTED"}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", why="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0,
                 tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", fcf_label="PLANTED", dividend_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED",
                 pe_window_start="1990-01-02", kind="CYCLICAL", margin_signal_name="PLANTED", fy_label="PLANTED",
                 eps_first_excluded={"1990": "PLANTED"}, cloud_quote="PLANTED", cloud_doc="PLANTED",
                 ecommerce_quote="PLANTED", streaming_quote="PLANTED", energy_quote="PLANTED",
                 stores_note="PLANTED", ev_note="PLANTED", crypto_quote="PLANTED", energy_note="PLANTED", genai_note="PLANTED",
                 glp1_note="PLANTED")
        for x in f["splits"]:          # a split the sheet dates to CUTOFF or later: another ratio, other words
            if x["effective"] >= cutoff:
                x.update(ratio=99, label="PLANTED", quote="PLANTED", note="PLANTED")
    # </AMZN firewall block>
    # <HLT firewall block>
    if TICKER == "HLT":    # (retro/README.md, "HLT") first the gate's test (the PSX encoding): in memory, a later history vintage with a
                           # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must
                           # change the gate's result on the dates after it that the real facts refuse. Then the models: on disk, every kind of
                           # fact the builder reads planted after the cutoff with absurd values (a Q4 print with its guides, its full year and a
                           # restatement of every earlier year, a vintage with an excluded year, a dividend, a repurchase program, deals and the
                           # closing of every real one, a withdrawal of every year's outlook, a listing on another exchange, a 7-for-1 split, a spin-off with a reverse split, theme readings, and the lists the builder
                           # refuses until encoded), and every price of HLT and the S&P 500 from the cutoff on times 10; every model dated before
                           # the cutoff must rebuild byte for byte with no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_hlt
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        hltp, spx = build_hlt.trading_days("HLT"), build_hlt.trading_days("^GSPC")
        g = lambda d, x: build_hlt.gate(d, x, {k: c for k, c in hltp.items() if k <= d})
        whole = {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01, "net_income_m": 99.99,
                          "eps_diluted": 99.99, "eps_pro_forma": None}}
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "source": "PLANTED", "periods": whole})
        before = build_hlt.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        after = [d for d in build_hlt.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
                 if g(d, f0) and "EPS" in g(d, f0)[0]]              # the dates the real facts refuse for want of a year of EPS
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if g(d, f0) != g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} changed")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(mf_fees_m=5.0, mf_fees_prior_m=400.0, rev_m=5.0, rev_prior_m=400.0, fees_m=5.0, fees_prior_m=400.0, revpar_pct=-99.0, occupancy_pts=-99.0, aebitda_m=-99.0, eps_adj=0.01, eps_adj_prior=9.99)
        years = sorted({y for v in f0["history_vintages"] for y in v["eps_gaap"]})
        f["prints"].append({
            "quarter": "Q4 2099", "fy": 2099, "q": 4, "published": later, "source": last["source"], "release": later,
            "release_time": "PLANTED (before the open)", "raw": r, "shares_note": "PLANTED", "shares_source": last["source"], "next_print": "PLANTED",
            "comparison_note": "PLANTED", "prior_quarter": {"quarter": "PLANTED", "revpar_pct": -99.0}, **build_hlt.derived(r), "guide": copy.deepcopy(GUIDE_PLANT),
            "fy_actual": {"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "diluted_shares_m": 1.0, "adj_net_margin": -99.0,
                          "pretax_margin": -99.0, "sales_growth": -99.0, "one_off_test": {"kept": True}, "excluded": False,
                          "restates_eps": {y: 0.01 for y in years}, "note": "PLANTED"}})
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=last["source"], fy_label="FY99", periods=whole, eps_normalized={y: 0.01 for y in years[1:]},
                 eps_gaap={y: 0.01 for y in years}, eps_excluded={years[0]: "PLANTED"}, eps_basis="GAAP", also_sources=[], revenue_usd_b={y: 0.01 for y in years},
                 diluted_shares_m={y: 1.0 for y in years}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 one_off_tests={y: {"kept": y != years[0]} for y in years},
                 **{k: "PLANTED" for k in ("kind", "normalization", "revenue_note", "shares_note", "words_from", "ota_quote", "sharing_quote", "groups_basis",
                                            "fcf_label", "fcf_note")},
                 **{k: -99.0 for k in ("prev_fy_pretax_margin", "adj_net_margin", "fcf_b", "prev_fy_sales_growth")})
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "annual": 39.96, "quote": "PLANTED", "note": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        f["deals"].append({"published": later, "source": last["source"], "deal": "PLANTED", "status": "agreed", "quote": "PLANTED"})
        for deal in sorted({x["deal"] for x in f0["deals"]}):
            f["deals"].append({"published": later, "source": last["source"], "deal": deal, "status": "closed", "quote": "PLANTED"})
        f["splits"].append({"published": later, "source": last["source"], "ratio": 7, "ratio_text": "PLANTED", "effective": later, "quote": "PLANTED"})
        f["distributions"].append({**copy.deepcopy(f0["distributions"][-1]), "published": later, "effective": later, "name": "PLANTED", "split_ratio": 7})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "doc": "PLANTED", "reading": "PLANTED"})
        for y in range(2014, 2027):    # a later withdrawal of every year's outlook (HLT 2018-2021)
            f["guides"].append({"published": later, "source": last["source"], "doc": "PLANTED", "fy": y, "withdrawn": sorted(build_hlt.GUIDE_FIELDS), "withdrawn_quote": "PLANTED"})
        f.setdefault("listings", []).append({"published": later, "effective": later, "exchange": "PLANTED", "source": last["source"], "quote": "PLANTED"})
        for k in ("guide_words", "restatements", "events", "company_names"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </HLT firewall block>
    # <BKNG firewall block>
    if TICKER == "BKNG":   # (the NFLX plants) a later guide for every quarter and fiscal year guided before CUTOFF with absurd values,
                           # then a later loss range for every guided year; a later guidance-policy sentence; absurd full-year actuals
                           # on the planted print for the year after the latest vintage (or Q4 print) before CUTOFF; a later vintage
                           # excluding a year, with every text and figure the models quote planted
        for g in [g for g in f["guides"] if g["published"] < cutoff and g.get("doc") != "PLANTED"]:
            x = {**copy.deepcopy(g), "published": later, "doc": "PLANTED", "note": "PLANTED", "display": "PLANTED"}
            if g.get("growth_stated"):
                x.update(yoy_pct=[-99.9, -99.8], quote="PLANTED")
            elif g.get("quarter"):      # (2016-2017) a gross profit guide, display only: a table row
                x.update(quote="PLANTED | PLANTED | PLANTED")
            if g.get("eps_guide") is not None:
                x.update(eps_guide=[0.01, 0.02], eps_quote="PLANTED", eps_guide_note="PLANTED")
            if g.get("fy_growth_stated") is not None:      # (2022-2026) a yearly revenue guide in numbers
                x.update(fy_growth_stated=-99.0, fy_quote="PLANTED")
            f["guides"].append(x)
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_quote": "PLANTED",
                                "eps_guide_note": "PLANTED", "note": "PLANTED"})
        f.setdefault("guidance_policy", []).append({"published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED"})
        # (2010-2013) a later repurchase authorization, and a later vintage's reading of a live theme
        f.setdefault("buyback_programs", []).append({"published": later, "source": last["source"], "quote": "PLANTED"})
        v["theme_reads"] = {k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}
        # (2018-2021) a later withdrawal of every quarter guided before CUTOFF, and a later company name
        for q in sorted({g["quarter"] for g in f["guides"] if g.get("quarter") and g["published"] < cutoff}):
            f["guides"].append({"fy": int(q[3:]), "published": (dt.date.fromisoformat(later) + dt.timedelta(days=2)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "quarter": q, "withdrawn": True, "quote": "PLANTED"})
        f.setdefault("company_names", []).append({"published": later, "name": "PLANTED", "source": last["source"], "quote": "PLANTED"})
        # (2022-2026) a later dividend and a later split
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 99.9, "doc": "PLANTED", "note": "PLANTED"})
        f["splits"].append({"published": later, "source": last["source"], "effective": later, "ratio": 7, "label": "PLANTED", "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        q4s = [p for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff]
        y0 = max([int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]] + [p["fy_actual"]["fy"] for p in q4s]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
                             "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "bookings_growth": -99.0,
                             "tax_rate": 0.99, "tax_note": "PLANTED"}
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", company="PLANTED", symbol="PLANTED", exchange="PLANTED",
                 listing_quote="PLANTED", why="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0,
                 prev_fy_sales_growth=-99.0, prev_fy_bookings_growth=-99.0, tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0,
                 fcf_note="PLANTED", fcf_label="PLANTED", dividend_note="PLANTED", cash_return_text="PLANTED",
                 groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", pe_window_start="1990-01-02", kind="CYCLICAL",
                 margin_signal_name="PLANTED", fy_label="PLANTED", eps_first_excluded={"1990": "PLANTED"})
    # </BKNG firewall block>
    # <CMG firewall block>
    if TICKER == "CMG":    # a later Q4 print with absurd full-year actuals for the year after the latest one before CUTOFF; a later vintage whose every
                           # text and figure the models quote is planted; a later capital return and share class; a later split and event (CMG 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", fy=y0 + 1, q=4, fy_actual={
            "fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_m": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
            "op_margin": -50.0, "op_margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "growth": -60.0, "comps": -60,
            "restaurants": 1, "tax_rate": 0.99, "tax_note": "PLANTED"})
        f["prints"].append(q4)
        v.update(company="PLANTED", exchange="PLANTED", business_line="PLANTED", normalization="PLANTED", published_note="PLANTED", fy_label="FY99", why="PLANTED",
                 listing="2099-01-01", eps_first_excluded={"2004": -9.99, "2005": -9.99}, eps_normalized={y: 0.01 for y in v["eps_normalized"]},
                 revenue_usd_m={y: 0.01 for y in v["revenue_usd_m"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]},
                 prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED", prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED",
                 prev_fy_growth=-60.0, prev_fy_comps=-60, prev_fy_restaurants=1, tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", cash_m=9999.0, debt_m=9999.0, fcf_m=-9999.0, margin_signal_name="PLANTED")
        # CMG 2010-2013: also a later cash label and cloud reading, and later words on the fourth quarters from the cutoff's year on
        v.update(cash_label="PLANTED", theme_reads={"CLOUD": "PLANTED"})
        f["quarter_words"] = [x for x in f["quarter_words"] if x["published"] < cutoff] + [
            {"published": later, "source": last["source"], "quarter": f"Q4 {int(cutoff[:4]) + n}", "words": ["PLANTED"]} for n in (-1, 0, 1)]
        # CMG 2014-2017: also a reading of every theme on that vintage, words on the year, and a later EPS guide for each year from the cutoff's on
        v["theme_reads"] = {k: "PLANTED" for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")}
        for x in f["quarter_words"]:
            if x["published"] == later:
                x.update(label="PLANTED", outlook_words=["PLANTED"])
        f["guides"] = [x for x in f["guides"] if x["published"] < cutoff] + [
            {"published": later, "source": last["source"], "fy": int(cutoff[:4]) + n, "eps": 0.01, "quote": "PLANTED"} for n in (-1, 0, 1, 2)]
        # CMG 2018-2021: also the EV and CRYPTO readings, words on the landlord financing, and a later Q4 print that restates the year before it
        v["theme_reads"].update(EV="PLANTED", CRYPTO="PLANTED")
        v["debt_text"] = "PLANTED"
        q4["fy_actual"]["restates_eps"] = {str(y0): 0.01}
        # CMG 2022-2026: also the GENAI and GLP1 readings, words on the year alone, and another ratio on a split published from the cutoff on
        v["theme_reads"].update(GENAI="PLANTED", GLP1="PLANTED")
        f["quarter_words"].append({"published": later, "source": last["source"], "quarter": "Q4 2097", "words": [], "outlook_words": ["PLANTED"]})
        for x in f["splits"]:
            if x["published"] >= cutoff:
                x.update(ratio=10, label="PLANTED", source=last["source"])
        for k in ("capital_returns", "share_classes"):
            f[k] = [x for x in f[k] if x["published"] < cutoff] + [{"published": later, "source": last["source"], "text": "PLANTED"}]
        f["splits"].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "label": "PLANTED", "note": "PLANTED",
                            "approved": {"source": last["source"], "published": later, "quote": "PLANTED"}})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
    # </CMG firewall block>
    # <DE firewall block>
    if TICKER == "DE":     # absurd full-year actuals on a planted Q4 print, a later vintage whose every text and figure the models quote is planted, a
                           # later outlook for every guided year and quarter in the builder's own fields, a later note, event and split (DE 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        vt = dict(fy_label="FY99", prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99], ["PLANTED", 1, -99], ["PLANTED", 1, -99]],
                  groups_basis="PLANTED", equipment_sales_b=0.01)
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0 + 1}", fy=y0 + 1, q=4, fy_actual={"fy": y0 + 1, "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                                                                     "sales_growth": -60.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                                                                     **{k: x for k, x in vt.items() if k != "prev_fy_pretax_margin_note"}})
        f["prints"].append(q4)
        v.update(vt, prev_fy_sales_growth=-60.0, prev_fy_pretax_margin=-50.0, company="PLANTED", exchange="PLANTED", symbol="PLANTED", business_line="PLANTED",
                 normalization="PLANTED", why="PLANTED", eps_normalized={y: 0.01 for y in v["eps_normalized"]},
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]},
                 theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")})
        v.update(kind="DURABLE" if v0.get("kind") == "CYCLICAL" else "CYCLICAL", farm_words="PLANTED")      # a later vintage of the other kind (DE 2022-2026)
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]
        for y, q_ in sorted({(g["fy"], g["next_q"]) for g in f["guides"] if not g.get("withdrawn")}) + [(y0 + 1, "Q1 2099"), (y0 + 2, "Q1 2099")]:
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT, "next_q": q_})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": True, "quote": "PLANTED"})      # a later withdrawal (DE 2018-2021)
        f["notes"].append({"published": later, "source": last["source"], "topic": "quarter", "text": "PLANTED", "quote": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
        f["splits"].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "quote": "PLANTED"})
    # </DE firewall block>
    # <UBER firewall block>
    if TICKER == "UBER":   # (retro/README.md, "UBER") first the gate's test (the KHC encoding): in memory, a later history vintage with a
                           # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must
                           # change the gate's result on the dates after it that the real facts refuse. Then the models: on disk, every kind of
                           # fact the builder reads planted after the cutoff with absurd values (two Q4 prints with their full years, one of them
                           # excluded, with a next-quarter guide, a vintage that rewrites every year, a no-dividend statement, a repurchase
                           # program, notes, readings of every theme, and the lists the builder refuses until encoded), and every price of UBER
                           # and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild byte for byte with
                           # no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_uber
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        uberp, spx = build_uber.trading_days("UBER"), build_uber.trading_days("^GSPC")
        g = lambda d, x: build_uber.gate(d, x, {k: c for k, c in uberp.items() if k <= d})
        whole = {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "eps_diluted": 99.99}}
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "source": "PLANTED", "periods": whole,
                                       "eps_normalized": {"2099": 99.99}, "why_out": {}})
        before = build_uber.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        after = [d for d in build_uber.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
                 if len(g(d, f0)) == 1 and "EPS" in g(d, f0)[0]]    # refused by the real facts for want of a usable year alone
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if not g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} pass")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(rev_m=5.0, rev_prior_m=400.0, cor_m=99.0, cor_prior_m=1.0, oi_m=-99.0, oi_prior_m=99.0, eps_q=0.01, eps_q_prior=9.99, trips_m=0.1,
                 trips_prior_m=99.9, bookings_m=1.11, bookings_prior_m=999.99, revenue_cc=-99.0, cash_b=99999.0, ttm_fcf_m=99999.0)
        words = {k: "PLANTED" for k in ("revenue_note", "shares_note", "normalization", "note", "eps_holds")}
        f["prints"].append({
            "quarter": "Q4 2099", "fy": 2099, "q": 4, "published": later, "source": last["source"], "release": later, "release_time": "PLANTED",
            "raw": r, "shares_note": "PLANTED", "next_print": "PLANTED", "eps_item": "PLANTED", "model_change_quote": "PLANTED", "model_change_points": 99.0, **build_uber.derived(r),
            "prior_quarter": {"quarter": "PLANTED", "source": last["source"], "trips_pct": -99.0},
            "guide": {"fy": 2100, "eps": None, "none_given": "PLANTED", "period": "PLANTED", "bookings_usd_b": [0.01, 0.02], "bookings_cc": [-99, -98],
                      "bookings_quote": "PLANTED", "adj_eps": [0.01, 0.02], "adj_eps_quote": "PLANTED"},
            "fy_actual": {"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "net_income_m": 9.0, "diluted_shares_m": 1.0,
                          "pretax_margin": -99.0, "tax_rate": 0.99, "revenue_growth": -99.0, "one_off_test": {"kept": True}, "excluded": False, **words}})
        x = copy.deepcopy(f["prints"][-1])     # and a later Q4 print whose year leaves the EPS history
        x.update(quarter="Q4 2098", fy=2098)
        x["guide"].update(fy=2099)
        x["fy_actual"].update(fy=2098, eps=None, eps_gaap=-9.99, one_off_test={"kept": False}, excluded=True, excluded_note="PLANTED")
        f["prints"].insert(-1, x)
        f["q4_years"].append({"fy": 2099, "eps": -99.99, "published": later, "source": "PLANTED", "kept": False, "why_out": "PLANTED"})
        years = tuple(str(y) for y in range(2020, 2027))
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=last["source"], fy_label="FY99", periods=whole, eps_normalized={y: 0.01 for y in years},
                 eps_gaap={y: 0.01 for y in years}, eps_excluded={"2019": "PLANTED"}, why_out={"2019": "PLANTED"}, revenue_usd_b={y: 0.01 for y in years},
                 diluted_shares_m={y: 1.0 for y in years}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 one_off_tests={y: {"kept": True} for y in years},
                 kind="PLANTED 10-K", **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "eps_holds", "words_from", "groups_basis")},
                 **{k: 99.0 for k in ("prev_fy_pretax_margin", "tax_rate", "prev_fy_revenue_growth")})
        f["history_vintages"].append(v)
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        for kind in sorted(build_uber.NOTE_KINDS):
            f["notes"].append({"published": later, "source": last["source"], "kind": kind, "text": "PLANTED", "quote": "PLANTED"})
        for n in f0["notes"]:      # and a later note that replaces each earlier one
            f["notes"].append({"published": later, "source": last["source"], "kind": n["kind"], "text": "PLANTED", "quote": "PLANTED", "replaces": n["source"]})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "doc": "PLANTED", "reading": "PLANTED",
                                     "risk_quote": "PLANTED", "effect_quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        for k in ("guides", "guide_words", "restatements", "events", "company_names", "dividends"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </UBER firewall block>
    # <DSV firewall block>
    # </DSV firewall block>
    # <FER firewall block>
    if TICKER == "FER":    # (retro/README.md, "FER") the gate's test (the KHC encoding), in memory: the later full year planted above, with a
                           # positive EPS and nothing against it, a later rewriting of every earlier year as an ordinary one, and every price
                           # from the cutoff on times 10. Every weekly date before CUTOFF must keep its exact refusal, and every date with a
                           # close of the merged share from the plant on that the real facts refuse must pass. Then the models (FER
                           # from 2015): on disk, every kind of fact the builder reads planted after the cutoff with absurd values (a Q4
                           # print with its year and its accounts' later figures, accounts that rewrite every year, flexible dividends,
                           # buyback programmes, notes that replace each earlier one, readings of every theme, a new name of the
                           # parent, a new stake, and the lists the builder
                           # refuses until encoded), and every price of FER.MC and the S&P 500 from the cutoff on times 10; every model
                           # dated before the cutoff must rebuild byte for byte with no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_fer
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        for x in f0["prints"]:
            f["prints"].append({**copy.deepcopy(last), "fy": x["fy"], "fy_actual": {**copy.deepcopy(last["fy_actual"]), "fy": x["fy"]}})
        days, px = build_fer.market()
        px1 = {d: c * (10 if d >= cutoff else 1) for d, c in px.items()}
        g = lambda d, x, q: build_fer.gate(d, x, {k: c for k, c in q.items() if k <= d})
        before = build_fer.weeks("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), days, f0)
        after = [d for d in build_fer.weeks(max(later, build_fer.LISTING), build_fer.LAST_READ, days, f0) if later <= build_fer.LAST_READ
                 and g(d, f0, px)] if later <= build_fer.LAST_READ else []
        gchanged = [d for d in before if g(d, f0, px) != g(d, f, px1)]
        moved = [d for d in after if not g(d, f, px1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} pass")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f, k = copy.deepcopy(f0), last["source"]
        test = dict(benefits_m=0, charges_m=0, income_without_benefits_m=9.0, kept=True)
        two = {x + "_ytd": [0.01, 9999.0] for x in ("sales", "rbe", "re", "np")}
        for fy, kept in ((2098, False), (2099, True)):         # a later year that leaves the EPS history, then one that stays
            f["prints"].append({
                "quarter": f"Q4 {fy}", "fy": fy, "q": 4, "published": later, "source": k, "release": later, "release_time": "PLANTED", "next_print": "PLANTED",
                "raw": {"months": 12, **two, "before": {**{x: [0.001, 1.0] for x in two}, "source": k}, "order_book": 1.0, "order_book_prior": 9999.0,
                        "traffic_pct": -99.0, "comparable_pct": None},
                "accounts_later": {"published": later, "source": k, "comparable_pct": -99.0, "traffic_pct": -99.0},
                "fy_actual": {"fy": fy, "eps": 99.99, "net_income_m": 9.0, "accounts": k, "accounts_published": later, "benefits_m": {}, "charges_m": {},
                              "one_off_test": {**test, "kept": kept}, "release_test": {**test, "kept": kept}, "excluded": not kept, "excluded_note": "PLANTED",
                              "excluded_note_release": "PLANTED", "revenue_m": 1.0, "sales_growth": -99.0, "pretax_margin": -99.0, "tax_rate": 0.99, "quotes": [],
                              "restates_revenue": {str(y): 0.01 for y in range(2014, 2024)}, "restates_margin": [-99.0, 0.99],
                              "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED"},
                "also_sources": [k]})
        for x in f["prints"]:       # and later accounts' figures for each print whose own accounts are not public at the cutoff
            if x["published"] < cutoff and x.get("accounts_later", {}).get("published", "") >= cutoff:
                x["accounts_later"].update(comparable_pct=-99.0, traffic_pct=-99.0, source=k)
        ys = [str(y) for y in range(2009, 2027)]
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=k, also_sources=[k], kind="FY2099 PLANTED", eps_normalized={y: 0.01 for y in ys}, eps_excluded={"2008": "PLANTED"},
                 one_off_tests={y: test for y in ys}, revenue_b={y: 0.01 for y in ys}, shares_m={y: 1.0 for y in ys}, groups=[["PLANTED", 1, -99]],
                 why_quotes=["PLANTED"], fy_label="FY99", **{x: "PLANTED" for x in ("normalization", "revenue_note", "shares_note", "groups_basis", "words_from", "ocf_label", "business")},
                 **{x: 99.0 for x in ("prev_fy_sales_growth", "prev_fy_pretax_margin", "tax_rate", "ocf_b", "net_cash_b")})
        f["history_vintages"].append(v)
        f["dividends"].append({"published": later, "source": k, "amount": 9.99, "ex_date": later, "annual": 99.9, "quote": "PLANTED", "note": "PLANTED", "kind": "cash", "parts": [k]})
        f["buyback_programs"].append({"published": later, "source": k, "text": "PLANTED", "quote": "PLANTED"})
        for x in f0["notes"] or [{"source": k}]:
            f["notes"].append({"published": later, "source": k, "kind": "offer", "text": "PLANTED", "quote": "PLANTED", "replaces": x["source"]})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": k, "doc": "PLANTED", "reading": "PLANTED"})
        f["company_names"].append({"published": later, "source": k, "ratio_source": k, "name": "PLANTED", "isin": "PLANTED", "text": "PLANTED", "quote": "PLANTED"})
        f["stakes"].append({"published": later, "source": k, "text": "PLANTED", "quote": "PLANTED"})
        for x in ("events", "restatements", "guides", "splits"):
            f[x].append({"published": later, "source": k, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for n, ts in enumerate(rr["timestamp"]):
                            if ts >= ts_cut and arr[n] is not None:
                                arr[n] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [x for x in git("status", "--porcelain", OUTDIR).splitlines() if x.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </FER firewall block>
    # <EMR firewall block>
    if TICKER == "EMR":    # absurd full-year actuals on the planted print, a later vintage whose every text and figure the models quote is planted,
                           # later recasts of every year, later guides for every guided year and the cutoff's year and the next (a next-quarter
                           # range for each quarter too), later orders and deal notes, a later dividend, event and change of name (EMR 2008-2026)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        vt = dict(prev_fy_sales_growth=-60.0, prev_fy_op_margin=-50.0, prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99,
                  tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "sales_growth": -60.0, "op_margin": -50.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED", "eps_gaap": 99.0, "eps_basis": "PLANTED"}
        v.update(vt, company="PLANTED", exchange="PLANTED", symbol="PLANTED", business_line="PLANTED", normalization="PLANTED", why="PLANTED",
                 fy_label="FY99", pe_window_start="2099-01-01",
                 theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        for y in v0["eps_normalized"]:
            f["recasts"].append({"published": later, "source": last["source"], "fy": int(y), "eps_normalized": 0.01, "revenue_usd_b": 0.01,
                                 "diluted_shares_m": 1.0, "note": "PLANTED", "vintage": dict(vt, business_line="PLANTED")})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
            for qq in (1, 2, 3, 4):
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                    "q_underlying": {"quarter": f"Q{qq} FY{y % 100:02d}", "pct": [-50, -40]}})
        for t_ in ("orders", "deal"):
            f["notes"].append({"published": later, "source": last["source"], "topic": t_, "text": "PLANTED", "quote": "PLANTED", "ends": False})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED", "note": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
    # </EMR firewall block>
    # <TDG firewall block>
    if TICKER == "TDG":    # absurd full-year actuals on the planted print for the year after the latest vintage before CUTOFF; a later vintage whose
                           # every text and figure the models quote is planted; a later guide with every field for every year guided before CUTOFF,
                           # the cutoff's year and the next two; a later capital event (TDG 2008-2009); a later excluded year, a guide set aside,
                           # a 10-Q organic figure, a special dividend and a CLOUD reading (TDG 2010-2013); readings of the themes live from 2015 (TDG 2014-2017);
                           # a withdrawn guide and readings of EV and CRYPTO (TDG 2018-2021); a margin guide and readings of GENAI and GLP1 (TDG 2022-2026)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {int(y) for y in v0["eps_excluded"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        last["fy_actual"] = {"fy": max(rep_y) + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.001, "diluted_shares_m": 1.0,
                             "op_margin": -50.0, "op_margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "sales_growth": -60.0, "normalization_note": "PLANTED"}
        v.update(business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", prev_fy_sales_growth=-60.0,
                 dividend_annual=9.99, dividend_note="PLANTED", fcf_m=-99.0, fcf_label="PLANTED", fcf_note="PLANTED", debt_text="PLANTED",
                 groups=[["PLANTED", 1]], groups_basis="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED", why="PLANTED",
                 pe_window_start="2099-01-01", kind="DURABLE", eps_first_excluded={"2097": "PLANTED"},
                 eps_normalized={**v["eps_normalized"], "2099": 0.01}, revenue_usd_b={**v["revenue_usd_b"], "2099": 0.001},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0}, eps_excluded={**v["eps_excluded"], "2098": "PLANTED"}, aftermarket_pct=99,
                 capital_from="1900-01-01")
        last["organic_later"] = {"published": later, "source": last["source"], "pct": 99.0, "quote": "PLANTED"}
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]
        y0 = int(cutoff[:4])
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {y0, y0 + 1, y0 + 2}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "eps_guide": [0.01, 0.02],
                                "eps_guide_note": "PLANTED", "rev_guide_usd_b": [0.001, 0.002], "display": "PLANTED", "adj_eps_guide": [0.01, 0.02],
                                "margin_guide": 1.0, "margin_quote": "PLANTED"})
            f["guides"].append({**f["guides"][-1], "eps_guide": None, "eps_void": "PLANTED", "eps_as_published": [0.01, 0.02]})
            f["guides"].append({**f["guides"][-2], "eps_guide": None, "rev_guide_usd_b": None, "adj_eps_guide": None, "margin_guide": None, "withdrawn": True})
        f.setdefault("special_dividends", []).append({"published": later, "source": last["source"], "amount": 99.0, "month": "PLANTED"})
        for t in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f.setdefault("theme_readings", []).append({"theme": t, "published": later, "source": last["source"], "reading": "PLANTED", "why": "PLANTED"})
        f["capital"].append({"published": later, "filed": "PLANTED", "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
    # </TDG firewall block>
    # <PH firewall block>
    if TICKER == "PH":     # absurd full-year actuals on the planted print and on a later Q4 print for the year after the latest one public,
                           # a later vintage whose every text and figure the models quote is planted (kind and window start included), a
                           # later guide in the builder's own fields for every guided year, and a later listing and event (PH 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "gaap_eps": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "sales_growth": -60.0, "op_margin": -50.0, "op_margin_note": "PLANTED", "pretax_margin": -50.0,
                             "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED", "normalization_note": "PLANTED",
                             "eps_restated": {str(y0): 0.02}}   # PH 2014-2017: an earlier year restated by a later release
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 FY{(y0 + 1) % 100:02d}", fy=y0 + 1, q=4)
        f["prints"].append(q4)
        v.update(company="PLANTED", business_line="PLANTED", normalization="PLANTED", shares_note="PLANTED", why="PLANTED", kind="CYCLICAL",
                 kind_text="PLANTED", fy_label="FY99", pe_window_start="2099-01-01", prev_fy_sales_growth=-60.0, prev_fy_op_margin=-50.0,
                 prev_fy_op_margin_note="PLANTED", check_pretax_margin=-50.0, check_pretax_note="PLANTED", tax_rate=0.99, tax_note="PLANTED",
                 fcf_label="PLANTED", fcf_b=99.0, fcf_note="PLANTED", cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]],
                 groups_basis="PLANTED", dividend_annual=9.99, dividend_note="PLANTED", margin_signal_name="PLANTED", cloud_note="PLANTED",
                 ecommerce_note="PLANTED", streaming_note="PLANTED", transition_note="PLANTED",   # PH 2014-2017
                 ev_note="PLANTED", crypto_note="PLANTED",   # PH 2018-2021
                 genai_note="PLANTED", glp1_note="PLANTED",   # PH 2022-2026
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]   # the generic plant's guide: fields this builder refuses
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {y0 + 1, y0 + 2}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.01, 0.02], **GUIDE_PLANT})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "withdrawn": True})   # PH 2018-2021
            f["guides"].append({k: x for k, x in f["guides"][-2].items() if k not in ("seg_sales_guide", "seg_margin_guide", "seg_base_m")})   # PH 2022-2026: totals only
        q4["raw"] = {**q4["raw"], "seg_rev_m": 1}   # PH 2022-2026: segment sales apart from net sales
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED", "note": "PLANTED"})   # PH 2022-2026: a rate of its own filing
        f["listings"].append({"published": later, "effective": later, "exchange": "PLANTED", "symbol": "PLANTED", "source": last["source"], "note": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
    # </PH firewall block>
    # <TT firewall block>
    if TICKER == "TT":     # absurd full-year actuals on a later Q4 print that restates every earlier year; a later vintage whose every text and
                           # figure the models quote is planted; a later guide with every field for every guided year, the cutoff's year and
                           # the next, one for each quarter of those years; a later name, dividend, split and event (TT 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        texts = dict(sales_growth=-60.0, op_margin=-50.0, op_margin_note="PLANTED", pretax_margin=-50.0, pretax_margin_note="PLANTED")
        more = dict(fy_label="FY99", tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        for k in ("restates", "restates_note"):
            last.pop(k, None)
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0 + 1}", fy=y0 + 1, q=4, fy_actual={"fy": y0 + 1, "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                                                                     "eps_note": "PLANTED", **texts, **more},
                  restates={y: {"eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0} for y in v0["eps_normalized"]}, restates_note="PLANTED")
        f["prints"].append(q4)
        v.update({"prev_fy_" + k: x for k, x in texts.items()}, **more, business_line="PLANTED", normalization="PLANTED", why="PLANTED", doc="PLANTED",
                 theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 eps_normalized={y: 0.01 for y in v["eps_normalized"]}, revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]},
                 diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        ys = sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1})
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff] + [
            {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2],
             **{**GUIDE_PLANT, "q_guide": {"quarter": f"Q{q} {y}", "growth": [-60, -50], "basis": "PLANTED"}}} for y in ys for q in (1, 2, 3, 4)]
        f["company_names"] = [x for x in f["company_names"] if x["published"] < cutoff] + [
            {"published": later, "source": last["source"], "company": "PLANTED", "symbol": "PLANTED", "exchange": "PLANTED", "quote": "PLANTED"}]
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
        # (TT 2010-2013) a later year left out of the EPS history and a later distribution of shares
        v["eps_excluded"] = {str(y0): "PLANTED"}
        v["kind"] = "PLANTED"                      # (TT 2014-2017) the kind of a later 10-K
        v["company_kind"] = "PLANTED"              # (TT 2018-2021) what the company is, and a later withdrawal of every guided year
        f["guides"] += [{**g, "withdrawn": "PLANTED", "doc": "PLANTED"} for g in f["guides"] if g["published"] == later and g["q_guide"]["quarter"].startswith("Q4")]
        f["distributions"] = [x for x in f.get("distributions", []) if x["published"] < cutoff] + [
            {"published": later, "source": last["source"], "effective": later, "yahoo_factor": 9.0, "shares_per_share": "PLANTED", "quote": "PLANTED", "note": "PLANTED"}]
    # </TT firewall block>
    # <GEV firewall block>
    # </GEV firewall block>
    # <BA firewall block>
    if TICKER == "BA":     # absurd full-year actuals and restatements of every year on the planted print, a later vintage whose every text and
                           # figure the models quote is planted (a window start too), later words on the guide of every guided year, a later
                           # dividend, event and split (BA 2008-2009); an excluded year, a reading of CLOUD and the
                           # sentence on orders in the later vintage (BA 2010-2013); a reading of every theme live to 2017 (BA 2014-2017)
                           # and to 2021, a restated revenue, and a withdrawal that voids every guide of the year (BA 2018-2021);
                           # a reading of GENAI and GLP1 and the words on the check's margin (BA 2022-2026)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in {**v0["eps_normalized"], **v0.get("eps_excluded", {})}] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        vt = dict(prev_fy_op_margin=-50.0, prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_sales_growth=-60.0,
                  prev_fy_backlog_pct=-60.0, prev_fy_deliv_pct=-60.0, tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "eps_reported": -9.99, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "normalization_note": "PLANTED", "op_margin": -50.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0,
                             "backlog_pct": -60.0, "deliv_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED", "groups": [["PLANTED", 1, -99]],
                             "groups_basis": "PLANTED", "check_words": "PLANTED"}
        last["restates"] = {y: {"eps": 0.01, "revenue_usd_b": 0.01, "note": "PLANTED"} for y in v0["eps_normalized"]}
        v.update(vt, company="PLANTED", exchange="PLANTED", business_line="PLANTED", normalization="PLANTED", why="PLANTED", fy_label="FY99",
                 pe_window_start="2099-01-01", prev_fy_op_margin_note="PLANTED", cash_b=99.0, cash_label="PLANTED", cash_words="PLANTED", ocf_b=99.0,
                 cash_return_text="PLANTED", key_tail="PLANTED", theme_reads=dict.fromkeys(("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"), "PLANTED"), check_words="PLANTED",
                 eps_excluded={str(y0 - 1): "PLANTED"}, revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        for y in range(int(cutoff[:4]) - 1, int(cutoff[:4]) + 3):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": True, "note": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
        f["splits"].append({"published": later, "effective": later, "ratio": 10, "source": last["source"]})
    # </BA firewall block>
    # <ETN firewall block>
    if TICKER == "ETN":    # absurd full-year actuals on the planted print, a later vintage whose every text and figure the models quote is planted,
                           # later recasts of every year, later guides for every guided year and the cutoff's year and the next (a next-quarter
                           # outlook for each quarter too), a later deal note, dividend, event and change of name (ETN 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        vt = dict(prev_fy_sales_growth=-60.0, prev_fy_op_margin=-50.0, prev_fy_pretax_margin=-50.0, prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99,
                  tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "sales_growth": -60.0, "op_margin": -50.0, "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "tax_rate": 0.99,
                             "tax_note": "PLANTED", "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED"}
        v.update(vt, company="PLANTED", exchange="PLANTED", symbol="PLANTED", business_line="PLANTED", normalization="PLANTED", why="PLANTED",
                 fy_label="FY99", pe_window_start="2099-01-01", buyback_note="PLANTED",
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        for y in v0["eps_normalized"]:
            f["recasts"].append({"published": later, "source": last["source"], "fy": int(y), "eps_normalized": 0.01, "revenue_usd_b": 0.01,
                                 "diluted_shares_m": 1.0, "note": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
            for qq in (1, 2, 3, 4):
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED",
                                    "q_markets": {"quarter": f"Q{qq} FY{y % 100:02d}", "pct": [-50, -40]}})
        f["notes"].append({"published": later, "source": last["source"], "topic": "deal", "text": "PLANTED", "quote": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "quote": "PLANTED", "note": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
        # (ETN 2010-2013) a later split of 50 for 1 said to be effective since the start of the cutoff's year, and later sales outlooks without acquisitions
        f["splits"].append({"published": later, "source": last["source"], "effective": cutoff[:4] + "-01-03", "ratio": 50, "quote": "PLANTED", "note": "PLANTED"})
        for y in (int(cutoff[:4]), int(cutoff[:4]) + 1):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "core_m": 99999,
                                "core_base_m": 1.0, "core_note": "PLANTED"})
        # (ETN 2014-2017) later outlooks for organic sales and currency, and a later end of an agreed deal
        for y in (int(cutoff[:4]), int(cutoff[:4]) + 1):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "organic": [-50, -40],
                                "fx": -40, "fx_note": "PLANTED"})
        f["notes"].append({"published": later, "source": last["source"], "topic": "deal", "text": "PLANTED", "quote": "PLANTED", "ends": True})
        # (ETN 2018-2021) a later withdrawal of every field it can name, a later effect of deals on sales, a later EPS name and ends of every named deal
        for y in (int(cutoff[:4]), int(cutoff[:4]) + 1):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "withdrawn": ["eps_guide", "organic", "fx", "deals"]})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "organic": [-50, -40], "deals": -40,
                                "deals_note": "PLANTED", "eps_guide": [0.01, 0.02], "eps_note": "PLANTED", "eps_name": "PLANTED", "op_eps_guide": [0.03, 0.04],
                                "op_words": ["PLANTED", "PLANTED"]})
        for k in sorted({x["deal"] for x in f["notes"] if "deal" in x} | {"PLANTED"}):
            f["notes"].append({"published": later, "source": last["source"], "topic": "deal", "deal": k, "text": "PLANTED", "quote": "PLANTED", "ends": k != "PLANTED"})
        # (ETN 2022-2026) later outlooks for organic sales in every next quarter, a later segment margin range and a later total segment margin
        for x in (v, last["fy_actual"]):
            x["segment_margin" if x is last["fy_actual"] else "prev_fy_segment_margin"] = 99.0
        for y in (int(cutoff[:4]), int(cutoff[:4]) + 1):
            for qq in (1, 2, 3, 4):
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "organic": [-50, -40], "seg_margin": [1.0, 2.0],
                                    "q_organic": {"quarter": f"Q{qq} FY{y % 100:02d}", "pct": [-60, -50]}})
    # </ETN firewall block>
    # <RTX firewall block>
    if TICKER == "RTX":    # absurd full-year actuals on the planted print for the year after the latest vintage or Q4 print, a later vintage whose
                           # every text and figure is planted, and a later EPS range, point and revenue figure for every guided year, a later
                           # listing, name, split, distribution and event (RTX 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        yt = dict(tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        last["fy_actual"] = {"fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
                             "op_margin": -50.0, "op_margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_margin_note": "PLANTED",
                             "sales_growth": -60.0, "normalization_note": "PLANTED", "shares_note": "PLANTED",      # (RTX 2010-2013) the later fields too
                             "restates": {str(y): {"eps": 0.01, "revenue_usd_b": 0.01, "note": "PLANTED"} for y in range(y0 - 9, y0 + 1)}, **yt}
        last.update(carrier_name="PLANTED", shares_from={"source": last["source"], "quarter": "PLANTED"})
        v.update(revenue_note="PLANTED", cloud_reading="PLANTED", theme_readings={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")})      # (RTX 2014-2026) the last
        v.update(yt, company="PLANTED", exchange="PLANTED", symbol="PLANTED", business_line="PLANTED", normalization="PLANTED", why="PLANTED",
                 fy_label="FY99", doc="PLANTED", shares_note="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED",
                 check_pretax_margin=-50.0, check_pretax_note="PLANTED", prev_fy_sales_growth=-60.0, dividend_annual=9.99, dividend_note="PLANTED",
                 fcf_b=99.0, fcf_label="PLANTED", fcf_note="PLANTED", cash_return_text="PLANTED", margin_signal_name="PLANTED", kind_text="PLANTED",
                 pe_window_start="2099-01-01", kind="DURABLE", revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]},
                 diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]}, eps_excluded={str(y0 + 1): "PLANTED"})
        f["guides"] = [g for g in f["guides"] if g.get("doc") != "PLANTED"]
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            for eps_, rev_ in (([0.01, 0.02], [0.1, 0.2]), ([0.01, 0.01], None), (None, [0.01, 0.01])):
                f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "more_quotes": ["PLANTED"],
                                    "eps_guide": eps_, "eps_guide_note": "PLANTED", "rev_guide_usd_b": rev_, "note": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        f["listings"].append({"published": later, "effective": later, "source": last["source"], "exchange": "PLANTED", "symbol": "PLANTED", "note": "PLANTED"})
        f["company_names"].append({"published": later, "effective": later, "source": last["source"], "company": "PLANTED", "business_line": "PLANTED", "kind_text": "PLANTED", "note": "PLANTED"})
        f["splits"].append({"effective": later, "ratio": 0.01, "published": later, "source": last["source"], "note": "PLANTED"})
        f["distributions"].append({"kind": "spin-off", "name": "PLANTED", "effective": later, "published": later, "source": last["source"], "shares_per_share": 9.99,
                                   "joint_yahoo_factor": 9.99, "note": "PLANTED"})
        for y in (int(cutoff[:4]), int(cutoff[:4]) + 1):      # (RTX 2018-2021) an adjusted-only range
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "quote": "PLANTED", "more_quotes": [], "eps_guide": None,
                                "eps_guide_note": None, "rev_guide_usd_b": None, "note": "PLANTED", "adj_only": [0.01, 0.02]})
        f["events"].append({"published": later, "source": last["source"], "theme": "OFFSHORE", "doc": "PLANTED"})
    # </RTX firewall block>
    # <SIE firewall block>
    if TICKER == "SIE":    # later Q4 prints with absurd full-year actuals for the year after the latest one public before the cutoff, in the history and
                           # left out of it; a later vintage whose every text and figure the models quote is planted; a later outlook with a growth
                           # figure for every year guided and for the cutoff's and the next; a later dividend, event, name, split and distribution
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in (*v0["eps_normalized"], *v0["excluded_years"])] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        for k, excl in enumerate((None, {"source": last["source"], "note": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 {y0 + 1 + k}", fy=y0 + 1 + k, q=4, fy_actual={
                "fy": y0 + 1 + k, "fy_label": "FY99", "eps_normalized": 0.01, "excluded": excl, "revenue_eur_b": 0.01, "shares_m": 1.0,
                "normalization_note": "PLANTED", "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "op_margin": -50.0, "sales_growth": -60.0,
                "orders_pct": -60.0, "income_m": 1.0, "tax_rate": 0.99, "tax_note": "PLANTED", "dividend_annual": 9.99, "dividend_note": "PLANTED"})
            f["prints"].append(q4)
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, sources=[last["source"]], pe_window_start="2099-01-01", prev_fy_pretax_margin=-50.0, prev_fy_op_margin=-50.0,
                 prev_fy_sales_growth=-60.0, prev_fy_orders_pct=-60.0, tax_rate=0.99, fcf_b=99.0, cash_b=99.0, dividend_annual=9.99,
                 excluded_years={"2098": {"source": last["source"], "note": "PLANTED"}}, groups=[["PLANTED", 1, -99]],
                 theme_reads=dict.fromkeys(("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"), "PLANTED"),
                 **{k: {y: 0.01 for y in v0[k]} for k in ("eps_normalized", "revenue_eur_b", "shares_m")})
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]      # the generic plant's guides carry fields the builder refuses
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "reading": "PLANTED",
                                "income_lo_m": 1.0, "income_hi_m": 1.0, "income_quote": "PLANTED"})      # (SIE 2010-2013) an outlook in euros
        f["dividends"].append({"published": later, "source": last["source"], "annual": 9.99, "note": "PLANTED"})
        for k in ("events", "splits", "distributions"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
        f["events"].append({"published": later, "source": last["source"], "theme": None, "kind": "share buyback", "text": "PLANTED"})      # (SIE 2010-2013)
    # </SIE firewall block>
    # <SU firewall block>
    if TICKER == "SU":     # absurd full-year actuals on a later Q4 print for the year after the latest vintage (or annual results) before CUTOFF; a
                           # later vintage whose every figure and text is planted; later objectives, one with an organic sales range and an EBITA
                           # margin and one with their minimums, for every year guided and the cutoff's and next; a later dividend, a later dated note
                           # of each kind, a later event and distribution (SU 2008-2009), later split and CLOUD reading (SU 2010-2013)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max({int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}) + 1
        acts = dict(prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED", profit_name="PLANTED", prev_fy_net_margin=-50.0, prev_fy_sales_growth=-60.0,
                    prev_fy_op_growth=-60.0, prev_fy_eps_growth=-60.0, tax_rate=0.99, tax_note="PLANTED", fcf_label="PLANTED", cf_b=999.0, fcf_b=999.0,
                    debt_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=y0, fy_actual={"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_eur_b": 0.01, "shares_m": 1.0,
                                                            "normalization_note": "PLANTED", **acts})
        f["prints"].append(q4)
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", dividend_annual=9.99, **copy.deepcopy(acts))
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("shares_m", 1.0)):
            w[k] = {y: x for y in v0[k]}
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            g = {"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "translation": "PLANTED"}
            f["guides"].append({**g, "org_pct": [90.0, 95.0], "margin_pct": [90.0, 90.0], "margin_base": 1.0, "margin_base_note": "PLANTED",
                                "margin_base_source": last["source"]})
            f["guides"].append({**g, "org_bound": 90.0, "margin_bound": 90.0})
        for k in ("apc", "impairment", "scrip", "areva", "telvent", "invensys", "disposal", "aveva", "asco", "solar", "buyback", "ige", "india", "rib", "osisoft",
                  "software", "convertible"):
            f["notes"].append({"kind": k, "published": later, "source": last["source"], "text": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        for k in ("events", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
        # (SU 2010-2013) a later split and a later CLOUD reading
        f["splits"].append({"published": later, "source": last["source"], "effective": later, "ratio": 10, "label": "PLANTED", "note": "PLANTED"})
        f["theme_reads"].append({"theme": "CLOUD", "published": later, "source": last["source"], "applies": True, "text": "PLANTED", "searched": "PLANTED"})
        # (SU 2014-2017) a later company name, later readings of the other themes, a later objective in words that replaces a margin range
        f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED", "note": "PLANTED"})
        for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"):
            f["theme_reads"].append({"theme": k, "published": later, "source": last["source"], "applies": True, "text": "PLANTED", "searched": "PLANTED"})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "translation": "PLANTED", "margin_replaced": True})
        # (SU 2018-2021) a later suspension of every guided year's objectives, later EV and CRYPTO readings
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "translation": "PLANTED", "withdrawn": True})
        for k in ("EV", "CRYPTO"):
            f["theme_reads"].append({"theme": k, "published": later, "source": last["source"], "applies": True, "text": "PLANTED", "searched": "PLANTED"})
        # (SU 2022-2026) a later dated note of each kind added there, later GENAI and GLP1 readings
        for k in ("russia", "antitrust", "ecoact", "bentley", "planon", "motivair", "starcharge", "leadership", "cognite", "shelly", "ptc"):
            f["notes"].append({"kind": k, "published": later, "source": last["source"], "text": "PLANTED"})
        for k in ("GENAI", "GLP1"):
            f["theme_reads"].append({"theme": k, "published": later, "source": last["source"], "applies": True, "text": "PLANTED", "searched": "PLANTED"})
    # </SU firewall block>
    # <AIR firewall block>
    if TICKER == "AIR":    # (retro/README.md, "AIR") a later Q4 print with absurd full-year actuals for the year after the latest one before CUTOFF; a later
                           # vintage whose every figure and text is planted; a later outlook for every year guided before CUTOFF, the cutoff's year and the
                           # next; a later dividend, dated note of each kind, event, split and distribution; every price from CUTOFF on times ten (cache link, README)
        acts = dict(prev_fy_ebit_margin=-50.0, prev_fy_ebit_margin_note="PLANTED", prev_fy_sales_growth=-60.0, prev_fy_ebit_m=-999.0, prev_fy_ebit_prior_m=999.0,
                    check_net_margin=-50.0, check_net_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", cash_label="PLANTED", net_cash_b=999.0, fcf_b=999.0,
                    groups=[["PLANTED", 1, -99]], groups_basis="PLANTED")
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max({int(y) for y in v0["revenue_eur_b"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=y0, fy_actual={"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "eps_source": last["source"], "revenue_eur_b": 0.01,
                                                            "shares_m": 1.0, "normalization_note": "PLANTED", **acts})
        f["prints"].append(q4)
        v.update({k: "PLANTED" for k, x in v.items() if isinstance(x, str) and k not in ("published", "pe_window_start")})
        v.update(sources=[last["source"]], pe_window_start="2098-01-01", dividend_annual=9.99, eps_excluded={}, **copy.deepcopy(acts))
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("shares_m", 1.0)):
            v[k] = {y: x for y in v0[k]}
        f["guides"] = [g for g in f["guides"] if g["published"] != later]      # the generic plant's guides carry fields this builder refuses
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "translation": "PLANTED", "eps": 0.01, "rev_growth": -99.0})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "translation": "PLANTED", "withdrawn": True})      # (AIR 2018-2021)
        for k in ("a400m", "a380", "a350", "deals", "bae", "governance", "buyback", "name", "restructuring", "policy", "a320", "a330", "dassault", "launchers", "portfolio", "compliance",
                  "bombardier", "management", "accounting", "covid", "tariffs", "sanctions", "space", "suppliers", "targets"):      # (AIR 2010-2013) and a later first
            # figure without one-offs for every year of the history, a later reading of CLOUD, a later printed price
            f["notes"].append({"kind": k, "published": later, "source": last["source"], "text": "PLANTED", **({"capital": "PLANTED"} if k == "buyback" else {})})
        for y in v0["eps_normalized"]:
            f["prints"].append({**copy.deepcopy(last), "eps_restated": {"fy": int(y), "eps": 0.01, "replaces": "", "note": "PLANTED", "revenue_eur_b": 0.01}})
        for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):      # (AIR 2014-2017) every theme, a later name, wording on the cycle, business line and printed average
            f["theme_reads"].append({"theme": k, "published": later, "source": last["source"], "applies": True, "text": "PLANTED"})
        f["company_names"] = [x for x in f["company_names"] if x["published"] != later] + [{"published": later, "effective": "2000-01-01", "source": last["source"], "name": "PLANTED", "listed_symbol": "PLANTED"}]
        f["kind_reads"].append({"published": later, "source": last["source"], "why": "PLANTED"})
        f["business_lines"].append({"published": later, "source": last["source"], "text": "PLANTED"})
        for k in ("price_averages_2014_2017", "price_averages_2018_2021"):
            f[k].append({"last_day": "2009-12-30", "days": 20, "field": "open", "value": 0.01, "published": later})
        f["prints"].append({**copy.deepcopy(last), "book_b": None, "book_pct": None, "book_note": "PLANTED"})      # (AIR 2018-2021) a later release without an order book in euros
        f["prints"].append({**copy.deepcopy(last), "deliv_pct": None, "deliv_note": "PLANTED", "prev_sales": [-99.0, "PLANTED"]})      # (AIR 2022-2026) one without the quarter's deliveries, a later
        f["refused"].append({"from": later, "before": "2100-01-01", "why": "PLANTED", "reopens": "PLANTED"})      # refused stretch and a later printed close
        f["price_points_2022_2026"].append({"day": "2009-12-31", "field": "close", "value": 0.01, "published": later})
        f["price_points_2010_2013"].append({"day": "2009-12-31", "field": "close", "value": 0.01, "published": later})
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        for k in ("events", "splits", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
    # </AIR firewall block>
    # <RHM firewall block>
    if TICKER == "RHM":    # a later Q4 print; a later vintage whose every figure and text is planted, for the vintage's own years and the next one; a
                           # later outlook with a group sales figure for every year guided and the cutoff's and next; a later event of each kind (RHM 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 2098", q=4, fy=y0)
        q4["fy_actual"] = dict(fy=y0, fy_label="PLANTED", eps_normalized=0.01, revenue_eur_b=0.01, sales_growth=-99.0, ebit_margin=-50.0, op_margin=0.1, groups=[["PLANTED", 1, -99]],
                               groups_basis="PLANTED", normalization_note="PLANTED")      # (RHM 2018-2021)
        f["prints"].append(q4)
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", groups=[["PLANTED", 1, -99]], dividend_annual=9.99,
                 excluded_years={"2005": {"source": last["source"], "note": "PLANTED"}}, prev_fy_pretax_margin=-50.0, prev_fy_ebit_margin=-50.0,
                 prev_fy_sales_growth=-60.0, prev_fy_df_pct=-60.0, prev_fy_au_pct=-60.0, prev_fy_bl_pct=-60.0, tax_rate=0.99, fcf_m=99999.0, cash_m=99999.0)
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("shares_m", 1.0)):
            w[k] = {**{y: x for y in v0[k]}, str(y0): x}
        w["operating_margin"] = {"by_year": {y: 0.1 for y in w["eps_normalized"]}, "note": "PLANTED"}      # (RHM 2014-2017)
        w["ev_watch"] = dict(doc="PLANTED", quote="PLANTED", view="PLANTED")      # (RHM 2018-2021)
        w.update(civil_out=True, shares_note="PLANTED")      # (RHM 2022-2026)
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], **GUIDE_PLANT, "withdrawn": ["sales", "op_margin"], "withdrawn_quote": "PLANTED",
                                "op_margin_base": 1.0, "sales_base_b": 0.02, "base_note": "PLANTED"})      # the pro forma base: (RHM 2022-2026)
        for k in ("capital_events", "strategy_events", "splits", "distributions"):
            f.setdefault(k, []).append({"published": later, "effective": later, "source": last["source"], "ratio": 9.0, "text": "PLANTED", "note": "PLANTED"})
    # </RHM firewall block>
    # <ORLY firewall block>
    if TICKER == "ORLY":   # absurd full-year actuals on the planted print and on later Q4 prints for the years after the history public before
                           # CUTOFF; a later vintage whose every text and figure the models quote is planted; a later guide for the cutoff's
                           # fiscal years; a later step of the CSK Auto purchase (ORLY 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep_y = {int(y) for y in v0["eps_normalized"]} | {p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        fya = {"fy_label": "FY99", "eps_normalized": 0.01, "eps_gaap": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED",
               "op_margin": -50.0, "op_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -60.0, "comps_pct": -60.0, "stores": "PLANTED",
               "tax_rate": 0.99, "tax_note": "PLANTED", "other_expense_b": 99.0, "fcf_b": 99.0, "fcf_note": "PLANTED"}
        last["fy_actual"] = {"fy": 2099, **fya}
        for y in (max(rep_y) + 1, max(rep_y) + 2):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 FY{y % 100:02d}", fy=y, q=4, fy_actual={"fy": y, **fya})
            f["prints"].append(q4)
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_guide": [0.1, 0.2], **GUIDE_PLANT})
        v.update(business_line="PLANTED", normalization="PLANTED", why="PLANTED", prev_fy_op_margin=-50.0, prev_fy_op_margin_note="PLANTED", prev_fy_gross_margin=1.0,
                 prev_fy_sales_growth=-60.0, prev_fy_comps=-60.0, prev_fy_stores="PLANTED", tax_rate=0.99, tax_note="PLANTED", other_expense_b=99.0,
                 other_expense_note="PLANTED", cash_b=99.0, fcf_b=99.0, fcf_note="PLANTED", cash_return_text="PLANTED", capital_quotes=["PLANTED"],
                 groups=[["PLANTED", 1, "PLANTED"]], groups_basis="PLANTED", exchange="PLANTED", revenue_usd_b={**v["revenue_usd_b"], "2099": 0.01},
                 diluted_shares_m={**v["diluted_shares_m"], "2099": 1.0},
                 theme_reads={k: "PLANTED" for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},      # a later 10-K's theme readings (2014-2026)
                 shares_sources={}, eps_sources={})
        f.setdefault("splits", []).append({"published": later, "effective": later, "ratio": 9.0, "label": "PLANTED", "source": last["source"], "quote": "PLANTED"})      # a later split (2022-2026)
        for k in ("ECOMMERCE", "EV"):              # a later 10-K's risk factors on a live theme, and a later withdrawal of the guide (2018-2021)
            f["events"].append({"published": later, "source": last["source"], "theme": k, "kind": f"{k.lower()}_company_acknowledged", "doc": "PLANTED", "risk_quote": "PLANTED", "risk_short": "PLANTED",
                                "offering": "PLANTED", "offering_short": "PLANTED"})
        f["guides"].append({"fy": max(rep_y) + 1, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": True, "fy_words": "PLANTED", "quotes": ["PLANTED"]})
        f["deal"].append({"published": later, "source": last["source"], "text": "PLANTED", "quotes": ["PLANTED"]})
        f.setdefault("capital", []).append({"published": later, "source": last["source"], "text": "PLANTED", "quotes": ["PLANTED"]})      # a later repurchase authorization (2010-2013)
    # </ORLY firewall block>
    # <ADS firewall block>
    if TICKER == "ADS":    # a later vintage whose every figure and text is planted; a later outlook for every year guided and the cutoff's and next; a
                           # later dividend and dated note of each kind; a later print that was not reached; a later event and distribution (ADS 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", dividend_annual=9.99, prev_fy_op_margin=-50.0, prev_fy_net_margin=-50.0,
                 prev_fy_sales_growth=-60.0, prev_fy_op_growth=-60.0, prev_fy_eps_growth=-60.0, tax_rate=0.99, cf_b=999.0, fcf_b=999.0, net_debt_b=999.0,
                 groups=[["PLANTED", 1, -99]])
        for k, x in (("eps_normalized", 0.01), ("revenue_eur_b", 0.01), ("shares_m", 1.0)):
            w[k] = {y: x for y in v0[k]}
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "eps": [99.0, 99.0], "op_margin": [99.0, 99.0],
                                "sales_cn": [99.0, 99.0], "sales_base_b": 999.0, "op_margin_base": 1.0, "op_margin_base_note": "PLANTED"})      # the last four: ADS 2014-2017
        for y in (int(cutoff[:4]) - 1, int(cutoff[:4])):      # an outlook that the company can no longer give (ADS 2018-2021)
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "withdrawn": True})
        for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):      # (ADS 2014-2017; EV, CRYPTO and the watch list: 2018-2021; the last two: 2022-2026)
            f["theme_reads"].append({"theme": k, "published": later, "source": last["source"], "applies": False, "text": "PLANTED",
                                     **({"watch": {"doc": "PLANTED", "risk": "PLANTED", "offering": "PLANTED"}} if k == "ECOMMERCE" else {})})
        for k in ("prelim", "buyback", "reebok", "next_year", "ashworth", "bond", "shares", "goodwill", "india", "chelsea", "rockport", "golf", "hockey", "perimeter", "deal",
                  "tax", "trademark", "supply", "leases", "corona", "loan", "reebok_sale", "yeezy", "russia", "oneoff", "ceo", "tariff"):
            f["notes"].append({"kind": k, "published": later, "source": last["source"], "text": "PLANTED"})
        f.setdefault("report_texts", []).append({"published": later, "source": last["source"], "why": "PLANTED"})      # a later annual report's words (ADS 2022-2026)
        f["dividends"].append({"published": later, "source": last["source"], "annual": 99.99, "note": "PLANTED"})
        f["unreached_prints"].append({"quarter": "Q2 2098", "published": later, "released": later, "what": "PLANTED", "evidence": "PLANTED"})
        for k in ("events", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
    # </ADS firewall block>
    # <MBG firewall block>
    if TICKER == "MBG":    # a later vintage, for the year after the latest one before CUTOFF, whose every figure and text is planted; a later
                           # outlook with a revenue figure and later preliminary figures for every year guided before CUTOFF, the cutoff's year
                           # and the next; a later event, company name and distribution
        y0 = max(int(y) for y in (*v["eps_normalized"], *v["excluded_years"]) if y != "2099") + 1
        v.update({k: "PLANTED" for k, x in v.items() if isinstance(x, str)})
        v.update(published=later, sources=[last["source"]], pe_window_start="2098-01-01", groups=[["PLANTED", 1, -99]], prev_fy_ebit_margin=-50.0,
                 prev_fy_revenue_growth=-60.0, prev_fy_cars_pct=-60.0, prev_fy_trucks_pct=-60.0, tax_rate=0.99, fcf_b=999.0, cash_b=999.0,
                 dividend_annual=9.99, excluded_years={}, **{k: {str(y0): 0.01} for k in ("eps_normalized", "eps_as_reported", "revenue_eur_b", "shares_m")})
        for y in sorted({g["fy"] for g in f["guides"] if g["published"] < cutoff} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], **GUIDE_PLANT})
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "preliminary": "PLANTED"})
        for k in ("events", "company_names", "distributions"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "name": "PLANTED", "note": "PLANTED"})
        if f.get("theme_readings"):    # (MBG 2010-2013) a later reading of each theme read before
            for t in sorted({r["theme"] for r in f["theme_readings"]}):
                f["theme_readings"].append({"theme": t, "published": later, "source": last["source"], "text": "PLANTED"})
        if "refused" in f:    # (MBG 2014-2017) a later refusal, a later ad hoc notice, and a later report of the latest quarter before CUTOFF
            f["refused"].append({"from": later, "before": "2099-12-31", "why": "PLANTED", "reopens": "PLANTED"})
            f["guides"].append({"fy": int(cutoff[:4]), "published": later, "source": last["source"], "doc": "PLANTED", "words": "PLANTED", "notice": "PLANTED"})
            q = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: p["published"])
            f["prints"].append({**last, "quarter": q["quarter"], "fy": q["fy"], "q": q["q"], "published": later})
        if any(r["theme"] == "EV" for r in f["theme_readings"]):    # (MBG 2018-2021) a later EV reading for the watch list, and a spin-off made public later
            f["theme_readings"].append({"theme": "EV", "published": later, "source": last["source"], "text": "PLANTED", "acknowledged": True, "doc": "PLANTED",
                                        "risk_quote": "PLANTED", "risk_short": "PLANTED"})
            f["distributions"].insert(0, {"published": later, "effective": "2018-01-02", "source": last["source"], "sources": [last["source"]], "name": "PLANTED",
                                          "note": "PLANTED", "business_line": "PLANTED"})
        if "distribution_notes" in f:    # (MBG 2022-2026) a later report's words on the spin-off, and a later name with its symbol
            f["distribution_notes"].append({"published": later, "source": last["source"], "sources": [last["source"]], "name": "Daimler Truck", "note": "PLANTED"})
            f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED", "listed_symbol": "PLANTED"})
    # </MBG firewall block>
    # <LRCX firewall block>
    if TICKER == "LRCX":   # absurd full-year actuals on the planted print, on a later Q4 print for the year after the latest one public before CUTOFF and on
                           # one that excludes its own year; a later vintage whose every text and figure the models quote is planted, excluding a year;
                           # a later guide in dollars and one in words for every quarter guided and for the quarter after the latest print; a later
                           # revision of every print public before CUTOFF; a later note on each topic; a later event, split and dividend (LRCX 2008-2009; company actions and the CLOUD reading 2010-2013;
                           # the readings of the themes of 2015 2014-2017;
                           # a withdrawn guide, and the readings of the themes of 2020, 2018-2021;
                           # a split with every field, announced or in effect later, and the readings of GENAI and GLP1, 2022-2026)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in [*v0["eps_normalized"], *v0["eps_excluded"]]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff]) + 1
        fa = {"fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED",
              "pretax_margin": -99.0, "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        for y, extra in ((y0, {}), (2098, {"eps_normalized": None, "excluded_note": "PLANTED"})):
            q4 = copy.deepcopy(last)
            q4.update(quarter=f"Q4 FY{y % 100:02d}", fy=y, q=4, fy_actual={"fy": y, **fa, **extra})
            f["prints"].append(q4)
        public_ = [p for p in f["prints"] if p["published"] < cutoff]
        lp = max(public_, key=lambda p: p["published"])
        nxt_ = f"Q{lp['q'] % 4 + 1} FY{(lp['fy'] + (lp['q'] == 4)) % 100:02d}"
        for q in sorted({g["quarter"] for g in f["guides"] if g["published"] < cutoff} | {nxt_}):
            f["guides"].append({"fy": y0, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED"})
            f["guides"].append({"fy": y0, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "withdrawn": "PLANTED"})
            f["guides"].append({"fy": y0, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "level_stated": True, "level_k": [10, 20], "prior_label": "PLANTED",
                                "prior_sales_k": 1000, "prior_source": last["source"], "yoy_pct": [-99.0, -98.0], "quote": "PLANTED", "display": "PLANTED"})
        for p in public_:
            f["print_revisions"].append({**{k_: x for k_, x in last.items() if k_ not in ("quarter", "fy", "q", "release_time", "extra_sources")}, "quarter": p["quarter"], "published": later})
        for t_ in ("history", "buyback", "action"):
            f["notes"].append({"published": later, "source": last["source"], "topic": t_, "text": "PLANTED"})
        for k_ in ("events", "splits", "dividends"):
            f[k_].append({"published": later, "effective": later, "source": last["source"], "ratio": 7.0, "quarterly": 9.99, "note": "PLANTED"})
        f["splits"].append({"published": later, "effective": "2099-01-01", "source": last["source"], "ratio": 7, "label": "PLANTED", "quote": "PLANTED", "in_effect": {"published": later, "source": last["source"], "quote": "PLANTED"}})
        v.update({k_: "PLANTED" for k_, x in v.items() if isinstance(x, str) and k_ not in ("published", "pe_window_start")})
        v.update(kind="DURABLE", theme_reads={k_: "PLANTED" for k_ in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")}, prev_fy_op_margin=-99.0, prev_fy_pretax_margin=-99.0, prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0, tax_rate=0.99, fcf_b=-99.0, dividend_annual=9.99,
                 groups=[["PLANTED", 1, -99]], pe_window_start="1990-01-02", eps_excluded={**v["eps_excluded"], "2098": "PLANTED"}, eps_first_excluded={"2097": "PLANTED"},
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
    # </LRCX firewall block>
    # <ORCL firewall block>
    if TICKER == "ORCL":    # a second later print, a Q4 with absurd full-year actuals for the year after the latest one public; a later vintage whose
                            # every text and figure the models quote is planted; a later dividend, purchase note, event, guide, split and name (ORCL 2008-2009)
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 FY98", fy=y0 + 1, q=4, published=later,
                  fy_actual={"fy": y0 + 1, "fy_label": "FY98", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0, "sales_growth": -60.0,
                             "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "tax_rate": 0.99, "tax_note": "PLANTED",
                             "groups": [["PLANTED", 1, -99]], "groups_basis": "PLANTED"})
        f["prints"].append(q4)
        v.update(company="PLANTED", exchange="PLANTED", symbol="PLANTED", business_line="PLANTED", normalization="PLANTED", why="PLANTED", fy_label="FY98",
                 pe_window_start="2098-06-01", consulting_share_pct=99.0, prev_fy_sales_growth=-60.0, prev_fy_pretax_margin=-50.0,
                 prev_fy_pretax_margin_note="PLANTED", tax_rate=0.99, tax_note="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED",
                 theme_reads={k: "PLANTED" for k in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")},
                 revenue_usd_b={y: 0.01 for y in v["revenue_usd_b"]}, diluted_shares_m={y: 1.0 for y in v["diluted_shares_m"]})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 99.99, "note": "PLANTED"})
        f["notes"].append({"published": later, "source": last["source"], "topic": "deal", "text": "PLANTED", "quote": "PLANTED"})
        for k in ("events", "guides", "splits"):
            f[k].append({"published": later, "effective": later, "source": last["source"], "fy": y0 + 1, "doc": "PLANTED", "note": "PLANTED", "ratio": 2.0})
        # ORCL 2010-2013: the vintage's words on cloud software, its trigger and share labels; a later change of listing
        v.update(cloud={k: "PLANTED" for k in ("doc", "risk_quote", "more_quote", "price_quote", "own_quote")}, trigger_tail="PLANTED", consulting_label="PLANTED")
        f.setdefault("listings", []).append({"published": later, "effective": later, "source": last["source"], "exchange": "PLANTED", "quote": "PLANTED"})
        # ORCL 2018-2021: the words on cloud adoption, a one-off named in the EPS label, an excluded year
        v["cloud"]["adoption_quote"] = "PLANTED"
        v.update(eps_item={str(y): "PLANTED" for y in range(y0 - 9, y0 + 2)}, eps_excluded={"2098": {"source": last["source"], "eps_printed": 9.99, "note": "PLANTED"}})
        q4["fy_actual"]["eps_item"] = "PLANTED"
        # ORCL 2022-2026: the words on rivals' AI; a later note on shares sold and one on the outlook
        v["genai"] = {k: "PLANTED" for k in ("doc", "field_quote", "risk_quote", "own_quote")}
        f["notes"] += [{"published": later, "source": last["source"], "topic": k, "text": "PLANTED", "quote": "PLANTED", "ends": True} for k in ("financing", "outlook")]
    # </ORCL firewall block>
    # <PANW firewall block>
    if TICKER == "PANW":   # (retro/README.md, "PANW") first the gate's test (the KHC encoding): in memory, a later history vintage with a
                           # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must
                           # change the gate's result on the dates after it that the real facts refuse. Then the models: on disk, every kind of
                           # fact the builder reads planted after the cutoff with absurd values (two Q4 prints with their full years, one of them
                           # excluded, with a next-quarter guide, a vintage that rewrites every year, a no-dividend statement, a repurchase
                           # program, a split, notes, readings of every theme, and the lists the builder refuses until encoded), and every price of PANW
                           # and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild byte for byte with
                           # no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_panw
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        panwp, spx = build_panw.trading_days("PANW"), build_panw.trading_days("^GSPC")
        g = lambda d, x: build_panw.gate(d, x, {k: c for k, c in panwp.items() if k <= d})
        whole = {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01, "eps_diluted": 99.99}}
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "source": "PLANTED", "periods": whole})
        before = build_panw.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        after = [d for d in build_panw.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
                 if len(g(d, f0)) == 1 and "EPS" in g(d, f0)[0]]    # refused by the real facts for want of a year of EPS alone
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if not g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} pass")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(rev_m=5.0, rev_prior_m=400.0, sub_m=1.0, sub_prior_m=399.0, gross_m=1.0, gross_prior_m=399.0, opex_m=99.0, opex_prior_m=1.0, oi_m=-99.0,
                 oi_prior_m=99.0, deferred_m=1.0, deferred_prior_m=999.0, eps_q=0.01, eps_q_prior=9.99, cash_m=99999.0, notes_m=99999.0)
        words = {k: "PLANTED" for k in ("revenue_note", "shares_note", "normalization", "note")}
        f["prints"].append({
            "quarter": "Q4 2099", "fy": 2099, "q": 4, "published": later, "source": last["source"], "release": later, "release_time": "PLANTED",
            "raw": r, "shares_note": "PLANTED", "next_print": "PLANTED", "rpo_b": 999.9, "rpo_pct": -99, **build_panw.derived(r),
            "prior_quarter": {"quarter": "PLANTED", "source": last["source"], "sub_pct": -99.0},
            "guide": {"fy": 2100, "eps": None, "none_given": "PLANTED", "period": "PLANTED", "revenue_usd_b": [0.01, 0.02], "growth": [98, 99],
                      "quote": "PLANTED", "year_revenue_usd_b": [0.01, 0.02], "year_growth": [98, 99], "year_quote": "PLANTED",
                      "non_gaap_quote": "PLANTED", "non_gaap_excludes": "PLANTED"},
            "fy_actual": {"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "net_income_m": 9.0, "diluted_shares_m": 1.0,
                          "pretax_margin": -99.0, "tax_rate": 0.99, "revenue_growth": -99.0, "one_off_test": {"kept": True}, "excluded": False, "groups": [["PLANTED", 1, -99]],
                          "groups_basis": "PLANTED", **words}})
        x = copy.deepcopy(f["prints"][-1])     # and a later Q4 print whose year leaves the EPS history
        x.update(quarter="Q4 2098", fy=2098)
        x["guide"].update(fy=2099, growth=[-108, -107])
        x["fy_actual"].update(fy=2098, eps=None, eps_gaap=-9.99, one_off_test={"kept": False}, excluded=True, excluded_note="PLANTED")
        f["prints"].insert(-1, x)
        f["q4_losses"].append({"fy": 2099, "eps": -99.99, "published": later, "source": "PLANTED"})
        years = tuple(str(y) for y in range(2023, 2029))
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=last["source"], fy_label="FY99", periods=whole, eps_normalized={y: 0.01 for y in years},
                 eps_gaap={y: 0.01 for y in years}, eps_excluded={"2030": "PLANTED"}, revenue_usd_b={y: 0.01 for y in years},
                 diluted_shares_m={y: 1.0 for y in years}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 one_off_tests={y: {"kept": True} for y in years},
                 kind="PLANTED 10-K", **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "words_from", "groups_basis")},
                 **{k: 99.0 for k in ("prev_fy_pretax_margin", "tax_rate", "prev_fy_revenue_growth")})
        f["history_vintages"].append(v)
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        for kind in sorted(build_panw.NOTE_KINDS):
            f["notes"].append({"published": later, "source": last["source"], "kind": kind, "text": "PLANTED", "quote": "PLANTED"})
        for n in f0["notes"]:      # and a later note that replaces each earlier one
            f["notes"].append({"published": later, "source": last["source"], "kind": n["kind"], "text": "PLANTED", "quote": "PLANTED", "replaces": n["source"]})
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "doc": "PLANTED", "reading": "PLANTED",
                                     "risk_quote": "PLANTED", "effect_quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        f["splits"].append({"ratio": 7, "label": "PLANTED", "effective": later, "published": later, "source": last["source"], "quote": "PLANTED"})
        for k in ("guides", "guide_words", "restatements", "events", "company_names", "dividends"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </PANW firewall block>
    # <SAP firewall block>
    if TICKER == "SAP":    # a later Q4 print with absurd full-year actuals for the year after the latest one public before the cutoff; a later vintage whose
                           # every text and figure the models quote is planted; a later outlook with every figure for each year guided and for the
                           # cutoff's and the next; a later dividend, event, name, split and distribution
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max([int(y) for y in v0["eps_normalized"]] + [p["fy_actual"]["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff])
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0 + 1}", fy=y0 + 1, q=4, fy_actual={
            "fy": y0 + 1, "fy_label": "FY99", "eps_normalized": 0.01, "excluded": None, "normalization_note": "PLANTED", "revenue_eur_b": 0.01, "shares_m": 1.0,
            "op_margin": -50.0, "op_margin_note": "PLANTED", "pretax_margin": -50.0, "pretax_margin_note": "PLANTED", "sales_growth": -60.0, "software_pct": -60.0,
            "support_pct": -60.0, "tax_rate": 0.99, "tax_note": "PLANTED"})
        f["prints"].append(q4)
        w = {k: ("PLANTED" if isinstance(x, str) else x) for k, x in copy.deepcopy(v0).items()}
        w.update(published=later, sources=[last["source"]], pe_window_start="2099-01-01", prev_fy_op_margin=-50.0, prev_fy_pretax_margin=-50.0, prev_fy_sales_growth=-60.0,
                 prev_fy_software_pct=-60.0, prev_fy_support_pct=-60.0, tax_rate=0.99, fcf_b=99.0, cash_b=99.0, dividend_annual=9.99, services_share=99.0,
                 excluded_years={}, groups=[["PLANTED", 1, -99]], accounts="IFRS",
                 theme_reads={"CLOUD": {k: "PLANTED" for k in ("doc", "risk", "effect", "offering", "risk_short", "offering_short")}}, **{k: {y: 0.01 for y in v0[k]} for k in ("eps_normalized", "revenue_eur_b", "shares_m")})
        f["history_vintages"] = [x for x in f["history_vintages"] if x["published"] != later] + [w]
        f["guides"] = [g for g in f["guides"] if g["published"] < cutoff]      # the generic plant's guides carry fields the builder refuses
        for y in sorted({g["fy"] for g in f["guides"]} | {int(cutoff[:4]), int(cutoff[:4]) + 1}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", **GUIDE_PLANT})
        f["dividends"].append({"published": later, "source": last["source"], "fy": 2099, "annual": 9.99, "note": "PLANTED"})
        f["company_names"].append({"published": later, "source": last["source"], "name": "PLANTED"})
        for k in ("events", "splits", "distributions"):
            f[k].append({"published": later, "effective": later, "ratio": 10, "in_price_series": True, "source": last["source"], "kind": "PLANTED", "note": "PLANTED"})
    # </SAP firewall block>
    # <CSCO firewall block>
    if TICKER == "CSCO":   # (CSCO 2008-2009) planted words for every quarter a model can look ahead to, in the builder's own form, so a leak
                           # would reach a model; absurd full-year actuals on the planted print for the year after the latest vintage (or
                           # Q4 print) before CUTOFF, and a later Q4 print; a later vintage of the other kind with planted texts and figures
        for q in sorted({f"Q{n} FY{y:02d}" for y in range(8, 30) for n in (1, 2, 3, 4)}):
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED"})
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED",
                                "yoy_pct": [-99.0, -99.0]})      # (CSCO 2010-2013) words read as growth
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED",
                                "yoy_pct": [-99.0, -98.0], "row": "PLANTED", "display": "PLANTED", "basis": "PLANTED"})   # (CSCO 2014-2017) a range
            f["guides"].append({"fy": 2099, "published": later, "source": last["source"], "doc": "PLANTED", "quarter": q, "words": "PLANTED",
                                "yoy_pct": [-99.0, -98.0], "row": "PLANTED billion", "display": "PLANTED", "usd_b": [0.01, 0.02],
                                "year_ago_m": 1000.0})           # (CSCO 2022-2026) a range in dollars
        # (CSCO 2022-2026) a later filing revising every earlier print (the FY2025 10-K's encoding)
        for p in f["prints"]:
            if p["published"] < cutoff:
                p["restated"] = p.get("restated", []) + [{
                    "published": later, "sources": [last["source"]], "note": "PLANTED", "inventory_note": "PLANTED", "eps_q": -99.0,
                    "raw": {"gross_profit_m": 1.0, "op_income_m": -99.0, "inventory_m": 1.0}, "gross_margin": -99.0, "gross_margin_bp": -99.0,
                    "op_margin": -99.0, "op_margin_bp": -99.0, "inventory_b": 0.01, "inventory_pct": -99.0, "inventory_gap_pp": -99.0}]
        # (CSCO 2018-2021) a fiscal-year guide for every year a model can price, in the builder's own form
        for y in range(2008, 2030):
            f.setdefault("fy_guides", []).append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "eps_range": [98.0, 100.0],
                                                  "eps_center": 99.0, "eps_quote": "PLANTED", "revenue_row": "PLANTED",
                                                  "revenue_yoy_pct": [-99.0, -98.0], "display": "PLANTED"})
        # (CSCO 2010-2013) a later dividend, in the builder's own form
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "doc": "PLANTED", "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in [*v0["eps_normalized"], *v0.get("eps_excluded", {})]) + 1
        fa = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "revenue_usd_b": 0.01, "diluted_shares_m": 1.0,
              "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED", "pretax_margin": -99.0,
              "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0, "tax_rate": 0.99, "tax_note": "PLANTED"}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter="Q4 FY98", fy=2098, q=4, published=later)
        q4["fy_actual"] = {**fa, "fy": 2098, "fy_label": "FY98"}
        f["prints"].append(q4)
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2098": "PLANTED"}
        v.update({k: "PLANTED" for k, x in v.items() if isinstance(x, str) and k not in ("published", "pe_window_start", "kind")})
        v.update(prev_fy_op_margin=-99.0, prev_fy_pretax_margin=-99.0, prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0, tax_rate=0.99,
                 fcf_b=-99.0, dividend_annual=9.99, groups=[["PLANTED", 1, -99]], pe_window_start="1990-01-02", kind="CYCLICAL",
                 eps_first_excluded={"1990": "PLANTED"},
                 cloud={"doc": "PLANTED", "change": "PLANTED", "offering": "PLANTED"},   # (CSCO 2010-2013) a later vintage's cloud words
                 theme_words={"doc": "PLANTED", "absent": ["PLANTED"], "video": "PLANTED", "video_lead": "PLANTED",
                              "climate": "PLANTED", "climate_lead": "PLANTED", "ai": "PLANTED", "vehicle": "PLANTED"})   # (CSCO 2014-2017) and its words on the 2015 themes
    # </CSCO firewall block>
    # <NOW firewall block>
    if TICKER == "NOW":    # (retro/README.md, "NOW") the gate's test, in memory: a later vintage whose history holds only losses; every weekly date
                           # before CUTOFF keeps its exact refusal or pass, and the planted vintage must refuse the built dates after it. Then
                           # absurd full-year actuals for the year after the latest vintage or Q4 release, a later Q4 print, a later vintage
                           # that rewrites every year and text, and a later guide for the current quarter and every quarter guided
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_now
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        now, spx = build_now.load_series("NOW"), build_now.load_series("^GSPC")
        cut = lambda d: {k: c for k, c in now.items() if k <= d}
        f1 = copy.deepcopy(f0)
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "doc": "PLANTED", "eps_normalized": {}})
        f1["history_vintages"].sort(key=lambda x: x["published"])
        for x in f1["prints"]:                    # the usable years a Q4 release prints (the gate reads them too)
            x.get("fy_actual", {}).pop("one_off_test", None)
        nxt = min([x["published"] for x in f0["history_vintages"] if x["published"] > later] + ["9999-12-31"])
        g = lambda d, x: build_now.gate(d, x, cut(d))
        weekly = build_now.dates_of("2008-01-01", build_now.LAST_BUILT, f0, now, spx)
        moved = [d for d in weekly if d < cutoff and g(d, f0) != g(d, f1)]
        ctl = [d for d in weekly if later <= d < nxt]
        print(f"gate: {sum(d < cutoff for d in weekly)} weekly dates before {cutoff}, {len(moved)} changed; control: {sum(bool(g(d, f1)) for d in ctl)} of "
              f"{len(ctl)} dates after {later} refused")
        assert not moved and all(g(d, f1) for d in ctl), "the gate test fails"
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        rep = {int(y) for y in [*v0["eps_normalized"], *v0["eps_excluded"]]} | {p["fy"] for p in f["prints"] if p.get("fy_actual") and p["published"] < cutoff}
        y0 = max(rep) + 1
        texts = {k: "PLANTED" for k in ("prev_fy_op_margin_note", "prev_fy_pretax_margin_note", "tax_note", "groups_basis")}
        nums = {"prev_fy_op_margin": -99.0, "prev_fy_pretax_margin": -99.0, "prev_fy_gross_margin": 1.0, "prev_fy_sales_growth": -99.0, "tax_rate": 0.99}
        fa = {"fy": y0, "fy_label": "FY99", "eps_gaap": -9.99, "excluded_note": "PLANTED", "revenue_usd_b": 0.01, "prior_revenue_usd_b": 0.01,
              "diluted_shares_m": 1.0, "shares_comparable": True, "groups": [["PLANTED", 1, -99]], "sub_k": 1.0, "normalization": "PLANTED",
              "restates": {"fy": y0 - 1, "revenue_usd_b": 0.01, "eps_gaap": -9.99, "excluded_note": "PLANTED", "revenue_note": "PLANTED"}, **texts, **nums}
        last["fy_actual"] = fa
        q4 = copy.deepcopy(last)
        q4.update(quarter=f"Q4 {y0}", fy=y0, q=4)
        f["prints"].append(q4)
        v.update(doc="PLANTED", fy_label="FY99", eps_normalized={"2011": 9.99, "2098": 9.99}, eps_excluded={"2099": "PLANTED"}, normalization="PLANTED",
                 eps_first_excluded={"2010": "PLANTED"}, revenue_usd_b={y: 0.01 for y in ("2011", "2012", "2098")}, revenue_note="PLANTED",
                 diluted_shares_m={"2011": 9999.0, "2098": 1.0}, shares_note="PLANTED", business_line="PLANTED", exchange="PLANTED", listed_symbol="PLANTED",
                 kind="CYCLICAL", dividend_annual=9.99, dividend_note="PLANTED", cash_return_text="PLANTED", cfo_b=99.0, cfo_label="PLANTED",
                 pe_window_start="1990-01-02", groups=[["PLANTED", 1, -99]], margin_signal_name="PLANTED", sub_k=1.0, **texts, **nums)
        p0 = max((p for p in f["prints"] if p["published"] < cutoff), key=lambda p: (p["published"], p["fy"], p["q"]))
        nq = f"Q{p0['q'] % 4 + 1} {p0['fy'] + (1 if p0['q'] == 4 else 0)}"
        for q in sorted({x["quarter"] for x in f["guides"] if "quarter" in x} | {nq}):
            f["guides"].append({"published": later, "source": last["source"], "quarter": q, "fy": int(q.split()[1]), "q": int(q[1]), "year_ago_rev_k": 99999.0,
                                **GUIDE_PLANT})
        # (NOW 2022-2026) a later 10-K's AI words, a later repurchase statement, a later split and the later vintage's own fields
        f["events"].append({"published": later, "source": last["source"], "theme": "GENAI", "kind": "genai_company_acknowledged", "text": "PLANTED", "doc": "PLANTED",
                            "heading": "PLANTED", "risk_quote": "PLANTED", "offering": "PLANTED"})
        f.setdefault("buybacks", []).append({"published": later, "source": last["source"], "text": "PLANTED"})
        f["splits"].append({"published": later, "effective": later, "source": last["source"], "ratio": 99, "label": "PLANTED", "quote": "PLANTED"})
        v.update(ai_words="PLANTED", ai_read="PLANTED", why="PLANTED", eps_sources={}, shares_sources={}, excluded_sources={})
    # </NOW firewall block>
    # <INTU firewall block>
    if TICKER == "INTU":   # (the ADBE block) a later guide for every quarter and fiscal year guided before CUTOFF with absurd values, then a
                           # still later loss range for every guided year; absurd full-year actuals on the planted print for the year after the
                           # latest vintage before CUTOFF; a later vintage with every text and figure the models quote planted
        # (INTU 2010-2013) also a later restatement of every guided quarter's year-ago figure, a later dividend and the later vintage's cloud words
        for g in [g for g in f["guides"] if g["published"] < cutoff]:
            g["prior_updates"] = [*g.get("prior_updates", []), {"published": later, "source": last["source"], "prior_sales_m": 1.0,
                                                                "prior_row": "PLANTED", "prior_basis": "PLANTED"}]
            x = {**copy.deepcopy(g), "published": later, "doc": "PLANTED", "note": "PLANTED", "level_m": [0.5, 0.6], "yoy_pct": [-99, -98],
                 "quote": "PLANTED", "growth_quote": "PLANTED", "display": "PLANTED", "prior_label": "PLANTED", "eps_guide": [0.01, 0.02],
                 "eps_quote": "PLANTED", "eps_guide_note": "PLANTED", "eps_non_gaap": "PLANTED", "eps_adjustments": "PLANTED",
                 "rev_guide_m": [1.0, 2.0], "rev_quote": "PLANTED", "op_income_guide_m": [-2.0, -1.0], "op_income_quote": "PLANTED",
                 "op_margin_guide_pct": [-99.0, -98.0], "margin_row": "PLANTED", "prior_basis": "PLANTED"}
            f["guides"].append(x)
        for y in sorted({g["fy"] for g in f["guides"]} | {2099}):
            f["guides"].append({"fy": y, "published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(),
                                "source": last["source"], "doc": "PLANTED", "eps_guide": [-2.0, -1.0], "eps_quote": "PLANTED",
                                "eps_guide_note": "PLANTED", "note": "PLANTED"})
        f["dividends"].append({"published": later, "source": last["source"], "quarterly": 9.99, "note": "PLANTED"})
        v0 = max((x for x in f["history_vintages"] if x["published"] < cutoff), key=lambda x: x["published"])
        y0 = max(int(y) for y in v0["eps_normalized"]) + 1
        last["fy_actual"] = {"fy": y0, "fy_label": "FY99", "eps_normalized": 0.01, "eps_total": 0.01, "revenue_usd_b": 0.01,
                             "diluted_shares_m": 1.0, "normalization_note": "PLANTED", "op_margin": -99.0, "op_margin_note": "PLANTED",
                             "pretax_margin": -99.0, "pretax_margin_note": "PLANTED", "gross_margin": 1.0, "sales_growth": -99.0,
                             "tax_rate": 0.99, "tax_note": "PLANTED"}
        v.update(normalization="PLANTED", business_line="PLANTED", prev_fy_op_margin=-99.0, prev_fy_op_margin_note="PLANTED",
                 prev_fy_pretax_margin=-99.0, prev_fy_pretax_margin_note="PLANTED", prev_fy_gross_margin=1.0, prev_fy_sales_growth=-99.0,
                 tax_rate=0.99, tax_note="PLANTED", fcf_b=-99.0, fcf_note="PLANTED", fcf_label="PLANTED", dividend_note="PLANTED",
                 cash_return_text="PLANTED", groups=[["PLANTED", 1, -99]], groups_basis="PLANTED", exchange="PLANTED", kind="CYCLICAL",
                 margin_signal_name="PLANTED", fy_label="PLANTED", offshore_quote="PLANTED", published_note="PLANTED",
                 cloud_quote="PLANTED", cloud_doc="PLANTED", cloud_rival_quote="PLANTED", dividend_annual=9.99, pe_window_start="2099-01-01", eps_published={**v["eps_published"], "2099": later},
                 # (INTU 2014-2017) the later vintage's words on the themes live from 2015; (2018-2021) on climate change and on payments
                 # (INTU 2022-2026) on Intuit's own use of crypto technology, climate risk and AI, and the 10-K a recast vintage belongs to
                 theme_words={"ECOMMERCE": "PLANTED", "ENERGY_TRANSITION": "PLANTED", "CRYPTO": "PLANTED", "CRYPTO_OWN": "PLANTED", "CLIMATE_RISK": "PLANTED"},
                 ai_words="PLANTED", tenk_published=later)
        # (INTU 2022-2026) later GENAI words: one of the planted vintage, one that claims to belong to the vintage in force before CUTOFF
        ev = dict(source=last["source"], theme="GENAI", kind="genai_company_acknowledged", doc="PLANTED", heading="PLANTED", risk_quote="PLANTED",
                  offering="PLANTED", risk_short="PLANTED")
        f["events"] += [{"published": later, **ev}, {"published": (dt.date.fromisoformat(later) + dt.timedelta(days=1)).isoformat(), **ev}]
        # (INTU 2018-2021) a later withdrawal of every guided year, words about its ranges, and an earlier year the planted print restates
        for y in sorted({g["fy"] for g in f["guides"]}):
            f["guides"].append({"fy": y, "published": later, "source": last["source"], "doc": "PLANTED", "withdrawn": True,
                                "withdrawn_quote": "PLANTED", "fy_words": "PLANTED"})
        last["fy_actual"].update(restates={str(y0 - 1): {"eps_normalized": 0.01, "revenue_usd_b": 0.01}}, restates_note="PLANTED")
        v["eps_normalized"] = {y: 0.01 for y in v["eps_normalized"]}
        v["revenue_usd_b"] = {**{y: 0.01 for y in v["revenue_usd_b"]}, "2099": 0.01}
        v["diluted_shares_m"] = {**{y: 1.0 for y in v["diluted_shares_m"]}, "2099": 1.0}
    # </INTU firewall block>
    # <QCOM firewall block>
    # </QCOM firewall block>
    # <TXN firewall block>
    # </TXN firewall block>
    # <PLTR firewall block>
    if TICKER == "PLTR":   # (retro/README.md, "PLTR") first the gate's test (the KHC encoding): in memory, a later history vintage with a
                           # positive year; every weekly date before CUTOFF must keep its exact refusal or pass, and the planted vintage must
                           # change the gate's result on the dates after it that the real facts refuse. Then the models: on disk, every kind of
                           # fact the builder reads planted after the cutoff with absurd values (a Q4 print with its full year and guide, a
                           # vintage that rewrites every year, a no-dividend statement, a repurchase program, readings of every theme, a move of
                           # the listing if the real one is not yet public, and the lists the builder refuses until encoded), and every price of
                           # PLTR and the S&P 500 from the cutoff on times 10; every model dated before the cutoff must rebuild byte for byte
                           # with no planted text
        sys.path.insert(0, os.path.join(ROOT, "retro"))
        import build_pltr
        with open(FACTS, encoding="utf-8") as fh:
            f0 = json.load(fh)
        f1 = copy.deepcopy(f0)
        pltrp, spx = build_pltr.trading_days("PLTR"), build_pltr.trading_days("^GSPC")
        g = lambda d, x: build_pltr.gate(d, x, {k: c for k, c in pltrp.items() if k <= d})
        whole = {"2099": {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01, "eps_diluted": 99.99}}
        f1["history_vintages"].append({**copy.deepcopy(f0["history_vintages"][-1]), "published": later, "source": "PLANTED", "periods": whole})
        before = build_pltr.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), spx)
        after = [d for d in build_pltr.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), spx)
                 if len(g(d, f0)) == 1 and "EPS" in g(d, f0)[0]]    # refused by the real facts for want of a year of EPS alone
        gchanged = [d for d in before if g(d, f0) != g(d, f1)]
        moved = [d for d in after if not g(d, f1)]
        print(f"{len(before)} weekly dates before {cutoff}: {len(gchanged)} refusals changed by the planted later facts; "
              f"control: {len(moved)} of {len(after)} refused dates after {later} pass")
        gate_bad = bool(gchanged) or len(moved) != len(after)
        if not dates:
            print(f"0 models before {cutoff}: the model test does not apply")
            sys.exit(1 if gate_bad else 0)
        f = copy.deepcopy(f0)
        r = {k: 1.0 for k in f0["prints"][0]["raw"]}
        r.update(rev_m=5.0, rev_prior_m=400.0, gross_m=1.0, gross_prior_m=399.0, opex_m=99.0, opex_prior_m=1.0, oi_m=-99.0,
                 oi_prior_m=99.0, deferred_m=1.0, deferred_prior_m=999.0, eps_q=0.01, eps_q_prior=9.99, cash_m=99999.0, deposits_m=99999.0, deposits_prior_m=99999.0)
        words = {k: "PLANTED" for k in ("revenue_note", "shares_note", "normalization", "note")}
        f["prints"].append({
            "quarter": "Q4 2099", "fy": 2099, "q": 4, "published": later, "source": last["source"], "release": later, "release_time": "PLANTED",
            "raw": r, "shares_note": "PLANTED", "next_print": "PLANTED", "deferred_prior_source": last["source"], "quarter_note": "PLANTED", **build_pltr.derived(r),
            "prior_quarter": {"quarter": "PLANTED", "source": last["source"], "revenue_pct": -99.0},
            "guide": {"fy": 2100, "eps": None, "none_given": "PLANTED", "period": "PLANTED", "revenue_usd_m": [1.0, 2.0], "year_ago_m": 100.0,
                      "year_ago_source": last["source"], "growth": [-99.0, -98.0], "quote": "PLANTED", "year_revenue_usd_m": [1.0, 2.0],
                      "year_growth": [-99.0, -98.0], "year_quote": "PLANTED", "us_commercial_quote": "PLANTED", "non_gaap_quote": "PLANTED", "gaap_words": "PLANTED"},
            "fy_actual": {"fy": 2099, "eps": 99.99, "eps_gaap": 99.99, "revenue_m": 1.0, "net_income_m": 9.0, "diluted_shares_m": 1.0,
                          "pretax_margin": -99.0, "tax_rate": 0.99, "revenue_growth": -99.0, "one_off_test": {"kept": True}, "excluded": False, **words}})
        f["q4_losses"].append({"fy": 2099, "eps": -99.99, "published": later, "source": "PLANTED"})
        years = tuple(str(y) for y in range(2023, 2029))
        v = copy.deepcopy(f0["history_vintages"][-1])
        v.update(published=later, source=last["source"], fy_label="FY99", periods=whole, eps_normalized={y: 0.01 for y in years},
                 eps_gaap={y: 0.01 for y in years}, eps_excluded={"2030": "PLANTED"}, revenue_usd_b={y: 0.01 for y in years},
                 diluted_shares_m={y: 1.0 for y in years}, groups=[["PLANTED", 1, -99]], why_quotes=["PLANTED"],
                 one_off_tests={y: {"kept": True} for y in years},
                 kind="PLANTED 10-K", **{k: "PLANTED" for k in ("normalization", "revenue_note", "shares_note", "words_from", "groups_basis")},
                 **{k: 99.0 for k in ("prev_fy_pretax_margin", "tax_rate", "prev_fy_revenue_growth")})
        f["history_vintages"].append(v)
        f["no_dividend"].append({"published": later, "source": last["source"], "quote": "PLANTED"})
        if f0["listing"]["moved"]["published"] >= cutoff:
            f["listing"]["moved"].update(exchange="PLANTED", quote="PLANTED")
        for th in ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"):
            f["theme_reads"].append({"theme": th, "published": later, "source": last["source"], "doc": "PLANTED", "reading": "PLANTED",
                                     "risk_quote": "PLANTED", "effect_quote": "PLANTED"})
        f["buyback_programs"].append({"published": later, "source": last["source"], "text": "PLANTED", "quote": "PLANTED"})
        for k in ("guides", "guide_words", "restatements", "events", "company_names", "dividends", "notes"):
            f[k].append({"published": later, "source": last["source"], "fy": 2099, "quote": "PLANTED"})
        with open(FACTS, "w", encoding="utf-8") as fh:
            json.dump(f, fh, indent=1)
        ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
        for c in CACHE:
            with open(c) as fh:
                d = json.load(fh)
            rr = d["chart"]["result"][0]
            for blk in rr["indicators"].get("quote", []) + rr["indicators"].get("adjclose", []):
                for arr in blk.values():
                    if isinstance(arr, list):
                        for i, t in enumerate(rr["timestamp"]):
                            if t >= ts_cut and arr[i] is not None:
                                arr[i] *= 10
            with open(c, "w") as fh:
                json.dump(d, fh)
        subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
        changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
        planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
        print(f"{len(dates)} models before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
        sys.exit(1 if gate_bad or changed or planted else 0)
    # </PLTR firewall block>
    # <MRVL firewall block>
    # </MRVL firewall block>
    # <ASML firewall block>
    # </ASML firewall block>
    f.setdefault("company_names", []).append({"published": later, "name": "PLANTED", "source": last["source"]})
    with open(FACTS, "w", encoding="utf-8") as fh:
        json.dump(f, fh, indent=1)
    ts_cut = dt.datetime.fromisoformat(cutoff).timestamp()
    for c in CACHE:
        with open(c) as fh:
            d = json.load(fh)
        r = d["chart"]["result"][0]
        for blk in r["indicators"].get("quote", []) + r["indicators"].get("adjclose", []):
            for arr in blk.values():
                if isinstance(arr, list):
                    for i, t in enumerate(r["timestamp"]):
                        if t >= ts_cut and arr[i] is not None:
                            arr[i] *= 10
        with open(c, "w") as fh:
            json.dump(d, fh)
    subprocess.run([sys.executable, BUILDER, *dates], check=True, capture_output=True)
    changed = [l for l in git("status", "--porcelain", OUTDIR).splitlines() if l.strip()]
    planted = [d for d in dates if "PLANTED" in open(os.path.join(ARCHIVE, d, "model.py"), encoding="utf-8").read()]
    print(f"{len(dates)} dates before {cutoff}: {len(changed)} files changed, {len(planted)} models contain planted text")
finally:
    for p, b in saved.items():
        shutil.copy(b, p)
    git("checkout", "--", OUTDIR)
sys.exit(1 if changed or planted else 0)
